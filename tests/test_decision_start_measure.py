"""Unit tests for STEPT_decision_b decision-start measure."""

from __future__ import annotations

from formulation.decision_start_measure import (
    CANONIC_DECIDE,
    CANONIC_NULL,
    fixture_smoke_frame,
    match_decide_chain,
    match_null_chain,
    summarize_year_frame,
    transition_after_verstaan,
)


def test_decide_chain_requires_verstaan_and_waar_gedel() -> None:
    full = (
        "WAAR op gedelibereert zynde, is goedgevonden en verstaan, dat den suppliant"
    )
    assert match_decide_chain(full)
    assert transition_after_verstaan(full) == "dat"
    # bare goedgevonden without chain → False
    assert not match_decide_chain(
        "is goedgevonden en verstaan, dat ten behoeve van den suppliant"
    )
    # mits transition still counts as decide formula through verstaan
    mits = (
        "WAAR op gedelibereert zynde, is goedgevonden en verstaan, "
        "mits deesen te consentiren"
    )
    assert match_decide_chain(mits)
    assert transition_after_verstaan(mits) == "mits_deesen"


def test_null_chain() -> None:
    assert match_null_chain("WAAR op geen resolutie is gevallen.")
    assert not match_null_chain(
        "WAAR op gedelibereert zynde, is goedgevonden en verstaan, dat x"
    )


def test_fixture_smoke_summary() -> None:
    frame = fixture_smoke_frame()
    assert frame.loc[frame.resolution_id == "d1", "decide_chain"].iloc[0]
    assert not frame.loc[frame.resolution_id == "d2", "decide_chain"].iloc[0]
    assert frame.loc[frame.resolution_id == "n1", "null_chain"].iloc[0]
    assert not frame.loc[frame.resolution_id == "a1", "decide_chain"].iloc[0]
    m = summarize_year_frame(frame)
    assert m["canonic_decide"] == CANONIC_DECIDE
    assert m["canonic_null"] == CANONIC_NULL
    assert m["n_decide_chain"] >= 1
    assert m["n_null_chain"] >= 1
