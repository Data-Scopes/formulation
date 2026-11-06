"""STEPT_decision_d bake houdende gates."""

from __future__ import annotations

from formulation.bake_houdende import (
    bake_gates,
    bake_houdende_into_candidates,
    houdende_candidate_row,
)
from formulation.mid_band import BAKED_MID_CARRIERS, CANONIC_HOUDENDE, mask_mid_slots
from formulation.opener_candidates import find_row, load_candidates, validate_rows


def test_houdende_row_validates() -> None:
    rows = load_candidates(from_fixture=True)
    if not any(r.get("candidate_id") == "houdende" for r in rows):
        rows = rows + [houdende_candidate_row()]
    validate_rows(rows)
    row = find_row(rows, "houdende")
    assert row["status"] == "named"
    assert row["canonic"] == CANONIC_HOUDENDE


def test_bake_idempotent_and_gates() -> None:
    base = load_candidates(from_fixture=True)
    once = bake_houdende_into_candidates(base)
    twice = bake_houdende_into_candidates(once)
    assert sum(1 for r in twice if r["candidate_id"] == "houdende") == 1
    gates = bake_gates(twice)
    assert all(g["pass"] for g in gates), gates


def test_mask_and_baked_constant() -> None:
    assert CANONIC_HOUDENDE in BAKED_MID_CARRIERS
    assert mask_mid_slots("houdende, dat den vyand") == "houdende [slot]"
