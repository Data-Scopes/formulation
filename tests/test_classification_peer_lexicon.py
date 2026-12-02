"""STEPT_graph_a: peer lexicon fixture gates."""

from __future__ import annotations

from formulation.classification_peer_lexicon import (
    FIXTURE_PATH,
    load_peer_rows,
    surfaces_for_hinge,
    validate_peer_rows,
)


def test_fixture_loads_and_validates() -> None:
    assert FIXTURE_PATH.is_file()
    rows = load_peer_rows()
    assert len(rows) >= 10
    assert validate_peer_rows(rows) == []


def test_mapped_and_unmapped_present() -> None:
    rows = load_peer_rows()
    mapped = [r for r in rows if r["mapping_status"] == "mapped"]
    unmapped = [r for r in rows if r["mapping_status"] == "unmapped"]
    assert mapped
    assert unmapped
    names = {r["source_name"] for r in rows}
    assert "goedgevonden" in names
    assert "consent" in names
    assert "affgeslagen" in names


def test_surfaces_for_decision_positive() -> None:
    rows = load_peer_rows()
    surfaces = surfaces_for_hinge(rows, "decision_positive")
    joined = " ".join(s.casefold() for s in surfaces)
    assert "consenteeren" in joined or "consenteren" in joined
    assert "accordeeren" in joined or "geaccordeert" in joined


def test_every_row_has_phrase() -> None:
    for r in load_peer_rows():
        assert r["phrase"]
        if r["mapping_status"] == "mapped":
            assert r["hinge_id"]
        else:
            assert r["hinge_id"] is None


def test_deliberatie_hinge_maps_to_waar_op_without_geleijt() -> None:
    from formulation.classification_peer_lexicon import SOURCE_TO_HINGE

    assert SOURCE_TO_HINGE["deliberatie_hinge"] == "waar_op"
    surf = [s.casefold() for s in surfaces_for_hinge(load_peer_rows(), "waar_op")]
    assert "na voorgaende deliberatie" in surf
    assert not any(s.startswith("in deliberatie gele") for s in surf)
