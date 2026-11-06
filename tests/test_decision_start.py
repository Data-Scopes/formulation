"""Unit tests for STEPT_decision_a decision-start inventory + cliff."""

from __future__ import annotations

from formulation.decision_start import (
    ARMS,
    cue_scope_arm,
    decision_window,
    find_decision_cue,
    fixture_scenario_gates,
    load_fixture_windows,
    mask_decision_slots,
    run_decision_arms,
)
from formulation.emergent_medoid_cliff import MEDOID_COLUMNS


def test_find_and_window_from_full_text() -> None:
    text = (
        "Ontfangen een missive van den heer X houdende advertentie "
        "WAAR op is goedgevonden en verstaan dat"
    )
    cue = find_decision_cue(text)
    assert cue is not None
    assert cue[0] == "waar_op"
    win = decision_window(text, n_tokens=8)
    assert win is not None
    assert win.lower().startswith("waar op")
    assert cue_scope_arm(text) == "decide"


def test_null_wins_over_waar_op() -> None:
    text = "WAAR op geen resolutie is gevallen houdende advertentie"
    assert cue_scope_arm(text) == "null"
    assert decision_window(text, n_tokens=6) is not None


def test_mask_naar_gestuurt_slot() -> None:
    assert (
        mask_decision_slots(
            "is goedgevonden en verstaan naar den raed van state gestuurt"
        )
        == "is goedgevonden en verstaan naar [slot] gestuurt"
    )


def test_fixture_gates_pass() -> None:
    windows = load_fixture_windows()
    assert {w["arm"] for w in windows} == set(ARMS)
    by_arm = run_decision_arms(windows)
    gates = fixture_scenario_gates(by_arm)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
    for arm in ARMS:
        rows = by_arm[arm]
        assert rows
        assert all(k in rows[0] for k in MEDOID_COLUMNS)
        assert all(r.get("human_steer") in (None, "") for r in rows)
