"""STEPT_decision_g shared frame → slot-soup."""

from __future__ import annotations

from formulation.after_decision import load_fixture_windows as load_after
from formulation.mid_band import load_fixture_windows as load_mid
from formulation.spine_slot_soup import (
    extract_slot_fill,
    fixture_gates_after,
    fixture_gates_mid,
    run_band_pipeline,
    slot_windows_from_frames,
)


def _after_wins():
    return [w for w in load_after() if "window_text" in w]


def _mid_wins():
    return [w for w in load_mid() if "window_text" in w]


def test_extract_mits_te_fill() -> None:
    hit = extract_slot_fill(
        "mits deesen te committeeren gemelde heere koel tot raad",
        ["mits deesen te", "mits deesen"],
    )
    assert hit is not None
    left, fill = hit
    assert left == "mits deesen te"
    assert fill.startswith("committeeren")


def test_extract_houdende_fill() -> None:
    hit = extract_slot_fill(
        "houdende advertentie van den stand",
        ["houdende", "waarbij"],
    )
    assert hit is not None
    assert hit[0] == "houdende"
    assert "advertentie" in hit[1]


def test_after_pipeline_fixture_gates() -> None:
    result = run_band_pipeline(_after_wins(), band="after", min_support=3)
    assert result["slot_windows"]
    gates = fixture_gates_after(result)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_mid_pipeline_fixture_gates() -> None:
    result = run_band_pipeline(_mid_wins(), band="mid", min_support=3)
    assert result["slot_windows"]
    # houdende → advertentie fills present
    fills = slot_windows_from_frames(
        _mid_wins(), ["houdende", "waarbij", "waerby"]
    )
    assert any("advertentie" in str(w.get("window_text") or "") for w in fills)
    gates = fixture_gates_mid(result)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
