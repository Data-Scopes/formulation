"""Unit tests for STEPT1ao span-cover (plant surfaces + legacy head)."""

from __future__ import annotations

from formulation.emergent_medoid_cliff import DEFAULT_FORMULA_TOKENS
from formulation.span_cover import (
    aggregate_cover,
    cover_opening,
    cover_windows,
    fixture_scenario_gates,
    known_surfaces,
    load_fixture_windows,
)


def test_missive_party_tail_is_slot() -> None:
    cov = cover_opening(
        "Ontfangen een missive van den Heere Grave van Welderen, haar"
    )
    assert cov["cover_mode"] == "plant"
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert not cov["has_uncovered"]
    assert "missive van" in cov["formula_text"]
    assert "welderen" in cov["slot_text"]
    assert all(lab in ("formula", "slot") for lab in cov["labels"])


def test_conclusie_party_tail_is_slot() -> None:
    cov = cover_opening(
        "OP de Conclusie van eisch van Matthys Hendrik van Son"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert not cov["has_uncovered"]
    assert cov["formula_text"].startswith("op de conclusie van")
    assert "matthys" in cov["slot_text"] or "eisch" in cov["slot_text"]


def test_in_handen_is_slot() -> None:
    cov = cover_opening("In handen van de Heeren Gedeputeerden van Holland")
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert cov["formula_text"] == "in handen van"


def test_no_surface_residual_all_uncovered() -> None:
    cov = cover_opening(
        "Houdende advertentie dat den magistraat van Middelburg heeft geresolveert"
    )
    assert not cov["mask_fired"]
    assert cov["has_uncovered"]
    assert cov["n_formula"] == 0
    assert cov["n_uncovered"] == cov["n_tokens"]
    assert "advertentie" in cov["uncovered_text"]


def test_legacy_head_truncate_still_available() -> None:
    cov = cover_opening(
        "Houdende advertentie dat den magistraat van Middelburg heeft geresolveert",
        cover_mode="head_truncate",
    )
    assert cov["n_formula"] == DEFAULT_FORMULA_TOKENS
    assert cov["has_uncovered"]
    assert "advertentie" in cov["formula_text"]


def test_blueprint_requeste_op_de_van_is_slot() -> None:
    """STEPT1aq: baked ``op de requeste van`` cuts party as slot."""
    cov = cover_opening(
        "Op de Requeste van den suppliant is goedgevonden en verstaan"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "requeste" in cov["formula_text"]
    assert "suppliant" in cov["slot_text"] or "den" in cov["slot_text"]


def test_rapport_canonic_party_is_slot() -> None:
    """STEPT1aq: baked ``is gehoord het rapport van`` → party slot."""
    cov = cover_opening(
        "IS gehoord het rapport van de Heeren Gedeputeerden van Zeeland"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "rapport" in cov["formula_text"]
    assert "zeeland" in cov["slot_text"] or "heeren" in cov["slot_text"]
    assert not cov["has_uncovered"]


def test_gehoort_ocr_surface_plants_and_slots() -> None:
    """STEPT1aq: OCR gehoort surface + baked left."""
    cov = cover_opening(
        "IS gehoort het rapport van de Heeren van Lynden tot Hemmen"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "rapport" in cov["formula_text"]
    assert not cov["has_uncovered"]


def test_requeste_geleesen_van_is_slot() -> None:
    cov = cover_opening(
        "IS ter Vergaderinge geleesen de Requeste van den commandeerenden officier"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "requeste" in cov["formula_text"]


def test_praeses_name_mid_slot_keeps_suffix_formula() -> None:
    cov = cover_opening(
        "DE Heer Quarles, ter Vergaderinge praesideerende, heeft voorgedragen"
    )
    assert cov["mask_fired"]
    assert cov["has_slot"]
    assert "quarles" in cov["slot_text"]
    assert "ter vergaderinge" in cov["formula_text"]
    assert "voorgedragen" in cov["formula_text"]


def test_known_surfaces_from_opener_fixture() -> None:
    surfs = known_surfaces()
    assert surfs
    ids = {s["candidate_id"] for s in surfs}
    assert "missive_ontfangen" in ids
    assert "conclusie_handen" in ids
    assert "voordracht" not in ids  # pocket, null canonic
    # appointment bag splits on +
    assert any(s["candidate_id"] == "appointment_installation" for s in surfs)


def test_fixture_gates_pass_plant() -> None:
    windows = load_fixture_windows()
    rows = cover_windows(windows)
    assert len(rows) == len(windows)
    metrics = aggregate_cover(rows)
    assert metrics["cover_mode"] == "plant"
    assert metrics["n_windows"] == len(windows)
    assert metrics["frac_uncovered"] > 0.0
    assert metrics["frac_slot"] > 0.0
    gates = fixture_scenario_gates(rows)
    assert gates
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_fixture_gates_pass_legacy() -> None:
    windows = load_fixture_windows()
    rows = cover_windows(windows, cover_mode="head_truncate")
    gates = fixture_scenario_gates(rows, cover_mode="head_truncate")
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
