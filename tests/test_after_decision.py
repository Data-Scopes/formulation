"""Unit tests for STEPT_decision_e after-decision polarity inventory."""

from __future__ import annotations

from formulation.after_decision import (
    ARMS,
    after_decision_bounds,
    after_decision_window,
    fixture_scenario_gates,
    load_fixture_windows,
    mask_after_slots,
    run_after_decision_arms,
)
from formulation.emergent_medoid_cliff import MEDOID_COLUMNS


def _window_rows() -> list[dict]:
    return [w for w in load_fixture_windows() if "window_text" in w]


def _full_rows() -> list[dict]:
    return [w for w in load_fixture_windows() if "full_text" in w]


def test_dat_window_after_verstaan() -> None:
    full = next(r for r in _full_rows() if r["full_id"] == "full_dat_afgewezen")
    hit = after_decision_window(full["full_text"], n_tokens=10)
    assert hit is not None
    arm, win = hit
    assert arm == "dat"
    assert win.lower().startswith("dat")
    assert "afgewezen" in win.lower()
    assert "goedgevonden" not in win.lower()
    bounds = after_decision_bounds(full["full_text"])
    assert bounds is not None
    assert bounds["arm"] == "dat"


def test_mits_window() -> None:
    full = next(
        r for r in _full_rows() if r["full_id"] == "full_mits_consentiren"
    )
    hit = after_decision_window(full["full_text"], n_tokens=8)
    assert hit is not None
    arm, win = hit
    assert arm == "mits_deesen"
    assert "mits" in win.lower()
    assert "consentiren" in win.lower()


def test_null_has_no_after() -> None:
    full = next(r for r in _full_rows() if r["full_id"] == "full_null_no_after")
    assert after_decision_window(full["full_text"]) is None
    assert after_decision_bounds(full["full_text"]) is None


def test_naar_gestuurt_slot_mask() -> None:
    masked = mask_after_slots(
        "dat deselve sal worden naar den raad van state gestuurt voor advies"
    )
    assert "naar [slot] gestuurt" in masked
    assert "raad van state" not in masked


def test_mits_deesen_te_left_slots_infinitive() -> None:
    assert (
        mask_after_slots("mits deesen te consentiren in het versoek")
        == "mits deesen te [slot]"
    )
    assert (
        mask_after_slots(
            "mits deesen te committeeren gemelde heere c. koel tot raad"
        )
        == "mits deesen te [slot]"
    )


def test_fixture_gates_pass() -> None:
    windows = _window_rows()
    assert {w["arm"] for w in windows} == set(ARMS)
    by_arm = run_after_decision_arms(windows)
    gates = fixture_scenario_gates(by_arm)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
    for arm in ARMS:
        rows = by_arm[arm]
        assert rows
        assert all(k in rows[0] for k in MEDOID_COLUMNS)
        assert all(r.get("human_steer") in (None, "") for r in rows)
        kept = [r for r in rows if r.get("kept")]
        assert kept
