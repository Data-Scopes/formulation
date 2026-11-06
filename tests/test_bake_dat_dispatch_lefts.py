"""STEPT_decision_i bake dat-dispatch + bare after-slot lefts."""

from __future__ import annotations

from formulation.bake_dat_dispatch_lefts import (
    SLOT_LEFT_SPECS,
    bake_dat_dispatch_lefts_into_candidates,
    bake_gates,
)
from formulation.opener_candidates import load_candidates
from formulation.spine_slot_soup import (
    BAKED_AFTER_SLOT_LEFTS,
    mask_slot_fill,
    run_band_pipeline,
)
from formulation.after_decision import load_fixture_windows as load_after


def test_bake_gates_on_fixture_queue() -> None:
    base = load_candidates(from_fixture=True)
    rows = bake_dat_dispatch_lefts_into_candidates(base)
    twice = bake_dat_dispatch_lefts_into_candidates(rows)
    ids = [r["candidate_id"] for r in twice]
    for cid, *_ in SLOT_LEFT_SPECS:
        assert ids.count(cid) == 1
    gates = bake_gates(twice)
    assert all(g["pass"] for g in gates), gates


def test_dat_dispatch_and_bare_masks() -> None:
    assert "requeste gesonden" in BAKED_AFTER_SLOT_LEFTS
    assert "missive gesteld" in BAKED_AFTER_SLOT_LEFTS
    assert "versoeken" in BAKED_AFTER_SLOT_LEFTS
    assert "lasten" in BAKED_AFTER_SLOT_LEFTS
    assert (
        mask_slot_fill(
            "requeste gesonden aan den heere van der does",
            band="after",
        )
        == "requeste gesonden [slot]"
    )
    assert (
        mask_slot_fill(
            "missive gesteld in handen van den raad",
            band="after",
        )
        == "missive gesteld [slot]"
    )
    # Multi-token still wins over bare.
    assert (
        mask_slot_fill("versoeken den raad van state", band="after")
        == "versoeken den [slot]"
    )
    assert (
        mask_slot_fill("versoeken gemelde commissie", band="after")
        == "versoeken [slot]"
    )


def test_propose_does_not_rediscover_dat_or_bare() -> None:
    wins = [w for w in load_after() if "window_text" in w]
    result = run_band_pipeline(wins, band="after", min_support=3)
    baked = {
        "requeste gesonden",
        "missive gesteld",
        "versoeken",
        "lasten",
    }
    extras = {str(x) for x in (result.get("slot_extra_lefts") or [])}
    assert not (extras & baked), extras & baked
