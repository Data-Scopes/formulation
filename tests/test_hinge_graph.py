"""STEPT_graph_a: hinge matrix / DAG / cover gates."""

from __future__ import annotations

from formulation.classification_peer_lexicon import load_peer_rows
from formulation.formula_hinge_ledger import load_fixture_rows, validate_ledger
from formulation.hinge_graph import (
    apply_hinge_surface_seeds,
    build_node_catalog,
    cover_report,
    dag_from_matrix,
    fixture_matrix,
    seeded_decision_positive_surfaces,
)


def test_decision_positive_surfaces_seeded() -> None:
    surfaces = seeded_decision_positive_surfaces()
    joined = " ".join(s.casefold() for s in surfaces)
    assert "consenteeren" in joined or "consenteren" in joined
    assert "committeeren" in joined or "committeren" in joined


def test_hinge_fixture_has_positive_surfaces_and_validates() -> None:
    rows = apply_hinge_surface_seeds(load_fixture_rows())
    pos = next(r for r in rows if r["hinge_id"] == "decision_positive")
    assert pos.get("canonic") in (None, "")
    assert pos.get("surfaces")
    # validate_ledger ignores extra surfaces field
    base = [{k: v for k, v in r.items() if k != "surfaces"} for r in rows]
    assert validate_ledger(base) == []


def test_node_catalog_has_provisional_and_no_harvest() -> None:
    nodes = build_node_catalog(
        hinge_rows=apply_hinge_surface_seeds(load_fixture_rows()),
        peer_rows=load_peer_rows(),
        candidates=[],
        include_provisional=True,
    )
    ids = {n["node_id"] for n in nodes}
    assert "goedgevonden" in ids
    assert "decision_positive" in ids
    assert "afgewezen" in ids
    assert "versoeken" in ids
    assert not any(str(i).startswith("harvest_") for i in ids)
    assert any(n.get("provisional") for n in nodes)


def test_fixture_matrix_gates() -> None:
    matrix, sequences, nodes = fixture_matrix()
    assert matrix.get("row_sum_ok") is True
    assert matrix.get("n_resolutions") == 6
    assert any(s["ordered_ids"] for s in sequences)
    # multi-node path present
    assert any(len(s["ordered_ids"]) >= 2 for s in sequences)
    dag = dag_from_matrix(matrix, min_n=1)
    assert dag["n_edges"] >= 1
    cover = cover_report(sequences, dag)
    assert cover["frac_hits_ge2"] is not None
    assert cover["frac_path_in_dag"] is not None
    assert nodes
