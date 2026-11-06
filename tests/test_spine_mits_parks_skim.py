"""STEPT_decision_k — mits_deesen_slot park skim emit."""

from __future__ import annotations

from pathlib import Path

from formulation.spine_slot_soup import (
    MITS_SLOT_ARM,
    filter_mits_slot_medoids,
    mits_parks_skim_gates,
    mits_parks_skim_rows,
    write_mits_parks_skim_xlsx,
)


def _sample_medoids() -> list[dict]:
    return [
        {
            "arm": "mits_deesen_slot",
            "medoid_id": "mits_deesen_slot_m01",
            "medoid_norm": "consenteeren in [slot]",
            "medoid_text": "consenteeren in het versoek gedaan by de requeste",
            "rank": 1,
            "freq": 90,
            "cluster_size": 10,
            "rel_gap_to_next": 0.1,
            "cliff_cut_rank": 2,
            "n_variants": 2,
            "variant_sample": ["consenteeren in het versoek"],
            "kept": True,
            "human_steer": None,
            "human_note": None,
        },
        {
            "arm": "mits_deesen_slot",
            "medoid_id": "mits_deesen_slot_m03",
            "medoid_norm": "committeeren [slot]",
            "medoid_text": "committeeren gemelde heere koel tot raad",
            "rank": 3,
            "freq": 23,
            "cluster_size": 4,
            "rel_gap_to_next": 0.0,
            "cliff_cut_rank": 2,
            "n_variants": 2,
            "variant_sample": ["committeeren gemelde heere"],
            "kept": False,
            "human_steer": None,
            "human_note": None,
        },
        {
            "arm": "dat_slot",
            "medoid_id": "dat_slot_m04",
            "medoid_norm": "gerescribeert [slot]",
            "medoid_text": "gemelde resident sal worden gerescribeert",
            "rank": 4,
            "freq": 28,
            "cluster_size": 5,
            "rel_gap_to_next": 0.5,
            "cliff_cut_rank": 3,
            "n_variants": 1,
            "variant_sample": ["gemelde resident sal worden gerescribeert"],
            "kept": False,
            "human_steer": None,
            "human_note": None,
        },
    ]


def test_filter_mits_slot_only() -> None:
    rows = filter_mits_slot_medoids(_sample_medoids())
    assert len(rows) == 2
    assert all(r["arm"] == MITS_SLOT_ARM for r in rows)


def test_skim_rows_blank_steer() -> None:
    skim = mits_parks_skim_rows(_sample_medoids())
    assert len(skim) == 2
    assert skim[0]["kept"] is True
    assert skim[1]["kept"] is False
    assert "committeeren" in str(skim[1]["medoid_norm"])
    assert all(r["human_steer"] == "" and r["human_note"] == "" for r in skim)


def test_skim_gates_pass() -> None:
    gates = mits_parks_skim_gates(_sample_medoids())
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_write_xlsx(tmp_path: Path) -> None:
    path = tmp_path / "spine_mits_parks_skim.xlsx"
    write_mits_parks_skim_xlsx(path, _sample_medoids())
    assert path.is_file()
    import pandas as pd

    df = pd.read_excel(path, sheet_name="medoids")
    assert list(df["arm"].unique()) == [MITS_SLOT_ARM]
    guide = pd.read_excel(path, sheet_name="guide")
    assert "baked_note" in set(guide["field"])
