"""STEPT_decision_f bake mid+after spine lefts."""

from __future__ import annotations

from formulation.after_decision import BAKED_AFTER_LEFTS, mask_after_slots
from formulation.bake_spine_lefts import (
    SPINE_LEFT_SPECS,
    bake_gates,
    bake_spine_lefts_into_candidates,
)
from formulation.mid_band import BAKED_MID_LEFTS, mask_mid_slots
from formulation.opener_candidates import load_candidates


def test_bake_gates_on_fixture_queue() -> None:
    base = load_candidates(from_fixture=True)
    rows = bake_spine_lefts_into_candidates(base)
    twice = bake_spine_lefts_into_candidates(rows)
    ids = [r["candidate_id"] for r in twice]
    for cid, *_ in SPINE_LEFT_SPECS:
        assert ids.count(cid) == 1
    gates = bake_gates(twice)
    assert all(g["pass"] for g in gates), gates


def test_baked_left_constants() -> None:
    assert "mits deesen te" in BAKED_AFTER_LEFTS
    assert "houdende" in BAKED_MID_LEFTS
    assert mask_after_slots("mits deesen te lasten de kamerbewaarders") == (
        "mits deesen te [slot]"
    )
    assert mask_mid_slots("waarbij den suppliant") == "waarbij [slot]"
