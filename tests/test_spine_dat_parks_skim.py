"""STEPT_decision_j — dat_slot park skim emit."""

from __future__ import annotations

from pathlib import Path

from formulation.spine_slot_soup import (
    DAT_SLOT_ARM,
    dat_parks_skim_gates,
    dat_parks_skim_rows,
    filter_dat_slot_medoids,
    write_dat_parks_skim_xlsx,
)


def _sample_medoids() -> list[dict]:
    return [
        {
            "arm": "dat_slot",
            "medoid_id": "dat_slot_m01",
            "medoid_norm": "requeste gesonden [slot]",
            "medoid_text": "requeste gesonden sal worden aan den heere",
            "rank": 1,
            "freq": 195,
            "cluster_size": 13,
            "rel_gap_to_next": 0.3,
            "cliff_cut_rank": 3,
            "n_variants": 2,
            "variant_sample": ["requeste gesonden sal worden aan den heere"],
            "kept": True,
            "human_steer": None,
            "human_note": None,
        },
        {
            "arm": "dat_slot",
            "medoid_id": "dat_slot_m04",
            "medoid_norm": "gemelde resident de swart sal worden gerescribeert [slot]",
            "medoid_text": "gemelde resident de swart sal worden gerescribeert, dat haar hoog",
            "rank": 4,
            "freq": 28,
            "cluster_size": 11,
            "rel_gap_to_next": 0.5,
            "cliff_cut_rank": 3,
            "n_variants": 3,
            "variant_sample": [
                "gemelde resident de swart sal worden gerescribeert, dat haar hoog",
                "gemelde heere grave van rechteren sal worden gerescribeert, dat haar",
            ],
            "kept": False,
            "human_steer": None,
            "human_note": None,
        },
        {
            "arm": "mits_deesen_slot",
            "medoid_id": "mits_deesen_slot_m03",
            "medoid_norm": "committeeren [slot]",
            "medoid_text": "committeeren gemelde heere",
            "rank": 3,
            "freq": 23,
            "cluster_size": 4,
            "rel_gap_to_next": 0.0,
            "cliff_cut_rank": 2,
            "n_variants": 1,
            "variant_sample": ["committeeren gemelde heere"],
            "kept": False,
            "human_steer": None,
            "human_note": None,
        },
    ]


def test_filter_dat_slot_only() -> None:
    rows = filter_dat_slot_medoids(_sample_medoids())
    assert len(rows) == 2
    assert all(r["arm"] == DAT_SLOT_ARM for r in rows)


def test_skim_rows_blank_steer_parks_first_sort() -> None:
    skim = dat_parks_skim_rows(_sample_medoids())
    assert len(skim) == 2
    assert skim[0]["kept"] is True
    assert skim[1]["kept"] is False
    assert all(r["human_steer"] == "" and r["human_note"] == "" for r in skim)
    assert "gerescribeert" in str(skim[1]["medoid_norm"])


def test_skim_gates_pass() -> None:
    medoids = _sample_medoids()
    gates = dat_parks_skim_gates(medoids)
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_write_xlsx(tmp_path: Path) -> None:
    path = tmp_path / "spine_dat_parks_skim.xlsx"
    write_dat_parks_skim_xlsx(path, _sample_medoids())
    assert path.is_file()
    import pandas as pd

    df = pd.read_excel(path, sheet_name="medoids")
    assert list(df["arm"].unique()) == [DAT_SLOT_ARM]
    assert set(df["human_steer"].fillna("").tolist()) == {""}
    guide = pd.read_excel(path, sheet_name="guide")
    assert "human_steer" in set(guide["field"])
