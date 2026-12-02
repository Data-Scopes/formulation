"""STEPT_graph_a: hinge matrix / DAG / cover gates."""

from __future__ import annotations

from formulation.classification_peer_lexicon import load_peer_rows
from formulation.formula_hinge_ledger import (
    default_seed_rows,
    load_fixture_rows,
    validate_ledger,
)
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


# --- STEPT_graph_a2: surface fixes ---------------------------------------


def _nodes():
    return build_node_catalog(
        hinge_rows=apply_hinge_surface_seeds(load_fixture_rows()),
        peer_rows=load_peer_rows(),
        candidates=[],
        include_provisional=True,
    )


def _hits(text: str):
    from formulation.hinge_graph import ordered_hits_for_text

    return ordered_hits_for_text(text, _nodes())


def test_waar_op_geen_resolutie_is_not_waar_op() -> None:
    ids = [h["formula_id"] for h in _hits(
        "Ontfangen een missive houdende advertentie. WAAR op geen resolutie is gevallen."
    )]
    assert "geen_resolutie" in ids
    assert "waar_op" not in ids


def test_waar_op_gedelibereert_wording() -> None:
    hits = _hits("WAAR op gedelibereert zynde, IS goedgevonden en verstaan")
    ids = [h["formula_id"] for h in hits]
    assert ids.index("waar_op") < ids.index("goedgevonden")
    wo = next(h for h in hits if h["formula_id"] == "waar_op")
    assert wo["wording"] == "waar_op_gedelibereert"


def test_na_voorgaende_deliberatie_wording() -> None:
    hits = _hits("OP de Requeste van N. IS na voorgaande deliberatie goedgevonden en verstaan")
    ids = [h["formula_id"] for h in hits]
    assert ids.index("waar_op") < ids.index("goedgevonden")
    wo = next(h for h in hits if h["formula_id"] == "waar_op")
    assert wo["wording"] == "na_voorgaende_deliberatie"


def test_in_deliberatie_geleijt_is_not_waar_op() -> None:
    assert "waar_op" not in [h["formula_id"] for h in _hits("is de saecke in deliberatie geleijt")]


def test_waar_op_inside_sentence_is_not_waar_op() -> None:
    assert "waar_op" not in [
        h["formula_id"] for h in _hits("het Tractement waar op hy by haar Hoog Mog. Resolutie")
    ]


def test_print_caps_marks() -> None:
    from formulation.hinge_graph import print_caps_marks

    m = print_caps_marks("Ontfangen een missive. WAAR op gedelibereert zynde, IS goedgevonden.")
    assert [t for _, t in m] == ["WAAR"]  # IS is mid-sentence here
    m2 = print_caps_marks("OP de Requeste van N. IS na voorgaande deliberatie goedgevonden")
    assert [t for _, t in m2] == ["OP", "IS"]
    m3 = print_caps_marks("Waar op gedelibereert zynde, is goedgevonden. Daar na is het zo.")
    assert m3 == []


def test_seeded_ledger_has_no_bare_waar_op() -> None:
    for rows in (
        apply_hinge_surface_seeds(load_fixture_rows()),
        apply_hinge_surface_seeds(default_seed_rows()),
    ):
        wo = next(r for r in rows if r["hinge_id"] == "waar_op")
        assert "waar op" not in {s.casefold().strip() for s in wo["surfaces"]}
        assert any("na voorgaende deliberatie" == s.casefold() for s in wo["surfaces"])
