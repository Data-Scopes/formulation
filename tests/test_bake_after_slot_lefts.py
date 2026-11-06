"""STEPT_decision_h bake after slot lefts."""

from __future__ import annotations

from formulation.after_decision import BAKED_AFTER_LEFTS, LEFT_DAT_TEN
from formulation.bake_after_slot_lefts import (
    ALL_SPECS,
    bake_after_slot_lefts_into_candidates,
    bake_gates,
)
from formulation.opener_candidates import load_candidates
from formulation.spine_slot_soup import (
    BAKED_AFTER_SLOT_LEFTS,
    mask_slot_fill,
    propose_frame_lefts,
    run_band_pipeline,
)
from formulation.after_decision import load_fixture_windows as load_after


def test_bake_gates_on_fixture_queue() -> None:
    base = load_candidates(from_fixture=True)
    rows = bake_after_slot_lefts_into_candidates(base)
    twice = bake_after_slot_lefts_into_candidates(rows)
    ids = [r["candidate_id"] for r in twice]
    for cid, *_ in ALL_SPECS:
        assert ids.count(cid) == 1
    gates = bake_gates(twice)
    assert all(g["pass"] for g in gates), gates


def test_baked_slot_lefts_without_extra() -> None:
    assert "consenteeren in" in BAKED_AFTER_SLOT_LEFTS
    assert "committeeren" in BAKED_AFTER_SLOT_LEFTS
    assert LEFT_DAT_TEN in BAKED_AFTER_LEFTS
    assert (
        mask_slot_fill(
            "consenteeren in het versoek gedaan by de requeste",
            band="after",
        )
        == "consenteeren in [slot]"
    )
    assert (
        mask_slot_fill("eligeeren den heere van der does", band="after")
        == "eligeeren [slot]"
    )


def test_mid_band_skips_after_baked_multi_token() -> None:
    # After uses baked ``versoeken den``; mid only auto-verb ``versoeken``.
    raw = "versoeken den raad van state"
    assert mask_slot_fill(raw, band="after") == "versoeken den [slot]"
    assert mask_slot_fill(raw, band="mid") == "versoeken [slot]"


def test_propose_does_not_rediscover_baked() -> None:
    wins = [w for w in load_after() if "window_text" in w]
    result = run_band_pipeline(wins, band="after", min_support=3)
    baked = {x for x in BAKED_AFTER_SLOT_LEFTS}
    extras = {str(x) for x in (result.get("slot_extra_lefts") or [])}
    assert not (extras & baked), extras & baked
    # Candidates marked already should also exclude baked exacts.
    for c in result.get("slot_candidates") or []:
        left = str(c.get("mask_left") or "")
        assert left not in baked


def test_propose_frame_lefts_honours_already_baked() -> None:
    fills = [
        {
            "window_id": "s1",
            "arm": "mits_deesen_slot",
            "freq": 10,
            "window_text": "consenteeren in het versoek",
            "window_norm": "consenteeren in het versoek",
        },
        {
            "window_id": "s2",
            "arm": "mits_deesen_slot",
            "freq": 8,
            "window_text": "consenteeren in het voorsz",
            "window_norm": "consenteeren in het voorsz",
        },
    ]
    cands = propose_frame_lefts(
        fills,
        band="after",
        already=list(BAKED_AFTER_SLOT_LEFTS),
        min_support=2,
        min_next_types=2,
        max_prefix_tokens=2,
    )
    lefts = {str(c.get("mask_left") or "") for c in cands}
    assert "consenteeren in" not in lefts
