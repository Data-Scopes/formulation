"""Unit tests for STEPT1al multi-pocket bubble-up widen."""

from __future__ import annotations

from formulation.emergent_medoid_cliff import (
    MEDOID_COLUMNS,
    STEP_ID_WIDEN,
    WIDEN_POCKETS,
    load_widen_fixture_windows,
    pocket_metrics,
    pocket_scope_empty,
    propose_kept_opener_pockets,
    run_pockets,
    widen_scenario_gates,
)
from formulation.opener_candidates import load_fixture_candidates


def test_pocket_scope_empty() -> None:
    assert (
        pocket_scope_empty("DE Heer praesideerende heeft voorgedragen den stand")
        == "voordracht"
    )
    assert (
        pocket_scope_empty("OP de Conclusie van eisch van den eischer gestelt")
        == "conclusie"
    )
    assert (
        pocket_scope_empty("Houdende advertentie dat den magistraat van")
        == "residual"
    )
    assert pocket_scope_empty("Ontfangen een missive van den Heer") is None
    assert (
        pocket_scope_empty("IS ter Vergaderinge geleesen de Requeste") is None
    )


def test_widen_fixture_gates() -> None:
    windows = load_widen_fixture_windows()
    assert {w["arm"] for w in windows} == set(WIDEN_POCKETS)
    by_pocket = run_pockets(windows)
    for pocket in WIDEN_POCKETS:
        rows = by_pocket[pocket]
        assert rows
        for r in rows:
            assert set(MEDOID_COLUMNS) <= set(r.keys())
            assert r["arm"] == pocket
            assert r["human_steer"] is None

    metrics = pocket_metrics(by_pocket, windows)
    assert len(metrics) == len(WIDEN_POCKETS)
    assert all(m["step"] == STEP_ID_WIDEN for m in metrics)

    gates = widen_scenario_gates(by_pocket)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_propose_kept_refuses_blueprint_overwrite() -> None:
    windows = load_widen_fixture_windows()
    by_pocket = run_pockets(windows)
    existing = load_fixture_candidates()
    bp_ids = {
        r["candidate_id"] for r in existing if r.get("status") == "blueprint"
    }
    proposed, refused = propose_kept_opener_pockets(by_pocket, existing)
    assert proposed
    assert all(r["status"] == "pocket" for r in proposed)
    assert all(r.get("canonic") is None for r in proposed)
    assert bp_ids.isdisjoint({r["candidate_id"] for r in proposed})
    merged_ids = {r["candidate_id"] for r in existing} | {
        r["candidate_id"] for r in proposed
    }
    # Blueprints still present; propose did not drop them.
    assert bp_ids <= merged_ids
    # Re-propose against merged should refuse collisions.
    _, refused2 = propose_kept_opener_pockets(
        by_pocket, list(existing) + proposed
    )
    assert refused2
    assert all(r["reason"] == "id_exists" for r in refused2)
