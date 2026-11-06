"""Unit tests for STEPT1ap span-cover iterate (list → fill → re-candidate)."""

from __future__ import annotations

import json
from pathlib import Path

from formulation.span_cover import cover_opening, known_surfaces
from formulation.span_cover_iterate import (
    apply_fills,
    fill_auto_safe,
    fixture_iterate_gates,
    iterate_cover,
    list_candidates,
)


FIXTURE = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "span_cover_iterate_windows.jsonl"
)


def _load_windows() -> list[dict]:
    rows = []
    for line in FIXTURE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def test_list_candidates_stall_queue_after_bake() -> None:
    """STEPT1aq: baked van lefts → fixture stalls on name_needed only."""
    windows = _load_windows()
    from formulation.span_cover import cover_windows

    rows = cover_windows(windows, cover_mode="plant")
    cands = list_candidates(rows, min_support=3)
    kinds = {c["kind"] for c in cands}
    assert "name_needed" in kinds
    # Baked advies/rapport/requeste van tails should not reappear as auto fills.
    van = [c for c in cands if c["kind"] == "van_slot" and c["above_min_support"]]
    assert not any(
        "advis van" in c["mask_left"]
        or "rapport van" in c["mask_left"]
        or "requeste van" in c["mask_left"]
        for c in van
    )


def test_baked_advies_slot_without_iterate() -> None:
    """STEPT1aq: ``geleesen het advis van`` is durable — no extra_lefts needed."""
    text = "geleesen het Advis van mrs. P. van der Goes ende consorten"
    cov = cover_opening(text)
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "advis van" in cov["formula_text"]
    assert not cov["has_uncovered"]


def test_ocr_gehoort_no_longer_auto_candidate() -> None:
    """STEPT1aq: OCR surface baked into opener → covered, not listed."""
    from formulation.span_cover import cover_windows

    rows = cover_windows(
        [
            {
                "window_id": "ocr",
                "arm": "rapport",
                "freq": 4,
                "window_text": (
                    "IS gehoort het rapport van de Heeren van Lynden tot Hemmen"
                ),
            }
        ],
        cover_mode="plant",
    )
    assert rows[0]["has_slot"]
    assert not rows[0]["has_uncovered"]
    cands = list_candidates(rows, min_support=1)
    ocr = [c for c in cands if c["kind"] == "ocr_surface"]
    assert not ocr


def test_iterate_fixture_stalls_on_name_queue() -> None:
    """After bake, fixture should stall with memorie/resumtie queue, no rediscovery."""
    windows = _load_windows()
    result = iterate_cover(windows, min_support=3, max_iters=8)
    assert result["stop_reason"] in {"exhaust", "stall", "max_iters"}
    assert result["n_iters"] >= 1
    stall = result.get("stall_queue") or []
    assert stall, result
    assert any(
        "memorie" in str(c.get("uncovered_head") or "")
        or "resumtie" in str(c.get("uncovered_head") or "")
        for c in stall
    )
    gates = fixture_iterate_gates(result)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_iterate_still_discovers_unbaked_van_slot() -> None:
    """Machine still fills novel ``… van`` lefts not in BAKED_SLOT_LEFTS."""
    from formulation.span_cover import cover_windows

    # Custom planted surface (not baked) so van_slot discovery still exercises.
    custom = [
        {
            "surface_id": "probe",
            "candidate_id": "probe",
            "tokens": ["geleesen", "de", "memorie"],
            "n_tokens": 3,
            "surface_norm": "geleesen de memorie",
        }
    ]
    windows = [
        {
            "window_id": "m1",
            "arm": "memorie",
            "freq": 5,
            "window_text": "geleesen de memorie van den raadpensionaris van holland",
        }
    ]
    rows = cover_windows(windows, cover_mode="plant", surfaces=custom)
    assert rows[0]["has_uncovered"]
    cands = list_candidates(rows, min_support=1)
    fills = fill_auto_safe(cands, min_support=1, max_fills=1)
    assert fills and fills[0]["kind"] == "van_slot"
    lefts: list[str] = []
    surfs: list[dict] = []
    apply_fills(fills, extra_lefts=lefts, extra_surfaces=surfs)
    after = cover_opening(windows[0]["window_text"], surfaces=custom, extra_lefts=lefts)
    assert after["has_slot"]
    assert "geleesen de memorie van" in lefts[0]


def test_known_surfaces_unchanged_by_iterate_import() -> None:
    s = known_surfaces()
    assert any(x["candidate_id"] == "missive_ontfangen" for x in s)
