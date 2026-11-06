"""Unit tests for STEPT1ak emergent medoid + relative-gap cliff POC."""

from __future__ import annotations

from formulation.emergent_medoid_cliff import (
    MEDOID_COLUMNS,
    cluster_key,
    cue_scope_arm,
    dual_arm_metrics,
    fixture_scenario_gates,
    load_fixture_windows,
    mask_opening_slots,
    opening_window,
    relative_gap_cliff,
    run_dual_arms,
)


def test_relative_gap_cliff_first_gap_above_floor() -> None:
    # First gap ≥ 0.5 is after rank 2 (90→10); deeper tail gap ignored.
    cut, gaps = relative_gap_cliff(
        [100, 90, 10, 9, 1], min_keep=1, max_keep=5, min_rel_gap=0.5
    )
    assert cut == 2
    assert gaps[1] == (90 - 10) / 90
    assert gaps[-1] == 0.0


def test_relative_gap_cliff_flat_keeps_min() -> None:
    cut, _ = relative_gap_cliff([10, 10, 10], min_keep=1, max_keep=3)
    assert cut == 1


def test_opening_window_and_cue_scope() -> None:
    text = "Ontfangen een missive van den Heer X en verder lang vervolg"
    assert opening_window(text, n_tokens=4) == "Ontfangen een missive van"
    assert cue_scope_arm(text) == "known"
    assert (
        cue_scope_arm("DE Heer praeses heeft voorgedragen den stand van saecken")
        == "unknown"
    )
    assert cue_scope_arm("IS ter Vergaderinge geleesen de Requeste") is None


def test_mask_opening_slots_cuts_addressee() -> None:
    assert (
        mask_opening_slots(
            "ontfangen een missive van den heere grave van welderen, haar"
        )
        == "ontfangen een missive van [slot]"
    )
    assert (
        mask_opening_slots("ontfangen een missive van den commissaris van deurs")
        == "ontfangen een missive van [slot]"
    )
    assert cluster_key(
        "ontfangen een missive van den heere grave van welderen"
    ) == cluster_key("ontfangen een missive van den consul de hochepied")
    assert (
        mask_opening_slots(
            "de heer quarles, ter vergaderinge praesideerende, heeft voorgedragen"
        )
        == "de heer [slot] ter vergaderinge praesideerende, heeft voorgedragen"
    )


def test_mask_conclusie_van_cuts_party_tail() -> None:
    """STEPT1am: litigant tails after conclusie van are slots, not types."""
    a = "op de conclusie van eisch van matthys hendrik van son, hendriksz."
    b = "op de conclusie van versoek om obedientie en declaratoir, mitsgaders"
    c = "de conclusie van antwoord op de clausule van relief, van exceptie"
    assert mask_opening_slots(a) == "op de conclusie van [slot]"
    assert mask_opening_slots(b) == "op de conclusie van [slot]"
    assert mask_opening_slots(c) == "de conclusie van [slot]"
    assert cluster_key(a) == cluster_key(b)
    assert cluster_key(a) != cluster_key(c)  # op de vs bare de kept distinct
    assert (
        mask_opening_slots("in handen van de heeren gedeputeerden van holland")
        == "in handen van [slot]"
    )


def test_baked_slot_lefts_cut_party_without_extra() -> None:
    """STEPT1aq: year iterate wins are durable builtins."""
    assert (
        mask_opening_slots(
            "is ter vergaderinge geleesen de requeste van den commandeerenden officier"
        )
        == "is ter vergaderinge geleesen de requeste van [slot]"
    )
    assert (
        mask_opening_slots("op de requeste van heynsbergen en roering")
        == "op de requeste van [slot]"
    )
    assert (
        mask_opening_slots(
            "is gehoord het rapport van de heeren brantsen en andere"
        )
        == "is gehoord het rapport van [slot]"
    )
    assert (
        mask_opening_slots("geleesen het advis van mrs. p. van der goes")
        == "geleesen het advis van [slot]"
    )
    assert (
        mask_opening_slots(
            "is gehoort het rapport van de heeren van lynden tot hemmen"
        )
        == "is gehoort het rapport van [slot]"
    )


def test_fixture_dual_arm_gates() -> None:
    windows = load_fixture_windows()
    assert {w["arm"] for w in windows} == {"known", "unknown"}
    by_arm = run_dual_arms(windows)
    for arm, rows in by_arm.items():
        assert rows
        for r in rows:
            assert set(MEDOID_COLUMNS) <= set(r.keys())
            assert r["arm"] == arm
            assert r["human_steer"] is None
            assert isinstance(r["kept"], bool)

    metrics = dual_arm_metrics(by_arm, windows)
    assert len(metrics) == 2
    assert all(m["step"] == "STEPT1ak" for m in metrics)
    assert all(m["human_steer_blank"] for m in metrics)

    gates = fixture_scenario_gates(by_arm)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed
