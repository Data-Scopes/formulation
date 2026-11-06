"""Unit tests for STEPT_decision_c mid-band cue-bounded inventory."""

from __future__ import annotations

from formulation.mid_band import (
    ARM,
    fixture_scenario_gates,
    load_fixture_windows,
    mask_mid_slots,
    mid_band_bounds,
    mid_band_window,
    run_mid_band,
)
from formulation.emergent_medoid_cliff import MEDOID_COLUMNS


def _window_rows() -> list[dict]:
    return [w for w in load_fixture_windows() if "window_text" in w]


def _full_rows() -> list[dict]:
    return [w for w in load_fixture_windows() if "full_text" in w]


def test_near_decision_suffix_before_cue() -> None:
    full = next(r for r in _full_rows() if r["full_id"] == "full_missive")
    win = mid_band_window(full["full_text"], n_tokens=10)
    assert win is not None
    assert "houdende" in win.lower()
    assert "waar op" not in win.lower()
    bounds = mid_band_bounds(full["full_text"])
    assert bounds is not None
    assert bounds["decision_cue"] == "waar_op"
    assert bounds["token_left"] == 0


def test_houdende_content_slot_mask() -> None:
    assert mask_mid_slots("houdende advertentie van den stand") == "houdende [slot]"
    assert mask_mid_slots("houdende, dat den vyand was aengerukt") == "houdende [slot]"
    assert mask_mid_slots("houdende, advertentie.") == "houdende [slot]"
    assert mask_mid_slots("waarbij den suppliant versoekt") == "waarbij [slot]"
    assert mask_mid_slots("waerby den suppliant versoekt") == "waarbij [slot]"


def test_resolutie_requeste_ref_collapse() -> None:
    assert (
        mask_mid_slots(
            "volgens haar hoog mog. resolutie van den 25 february 1723"
        )
        == "resolutie van [slot]"
    )
    assert (
        mask_mid_slots(
            "vervat in haar hoog mog. resolutien van den 10 augusty 1651"
        )
        == "resolutie van [slot]"
    )
    assert (
        mask_mid_slots(
            "op de requeste van isaac joachim levy, woonende te amsterdam"
        )
        == "requeste van [slot]"
    )


def test_requeste_near_decision() -> None:
    full = next(r for r in _full_rows() if r["full_id"] == "full_requeste")
    win = mid_band_window(full["full_text"], n_tokens=8)
    assert win is not None
    assert mid_band_bounds(full["full_text"])["decision_cue"] in {
        "waar_op",
        "geen_resolutie",
    }


def test_empty_mid_when_decision_at_startish() -> None:
    full = next(r for r in _full_rows() if r["full_id"] == "full_empty_mid")
    bounds = mid_band_bounds(full["full_text"])
    assert bounds is not None
    assert bounds["decision_cue"] == "waar_op"


def test_no_decision_cue_returns_none() -> None:
    assert (
        mid_band_window(
            "Ontfangen een missive van den heer X houdende advertentie"
        )
        is None
    )


def test_fixture_gates_pass() -> None:
    windows = _window_rows()
    assert {w["arm"] for w in windows} == {ARM}
    rows = run_mid_band(windows)
    gates = fixture_scenario_gates(rows)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
    kept = [r for r in rows if r.get("kept")]
    assert kept
    assert "houdende" in str(kept[0]["medoid_norm"])
    assert "[slot]" in str(kept[0]["medoid_norm"])
    assert all(k in rows[0] for k in MEDOID_COLUMNS)
    assert all(r.get("human_steer") in (None, "") for r in rows)
