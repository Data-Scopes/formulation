"""STEPT_decision_l — mits_deesen_slot role skim emit."""

from __future__ import annotations

from pathlib import Path

from formulation.spine_slot_soup import (
    MITS_SLOT_ARM,
    ROLE_SKIM_COLUMNS,
    mits_role_skim_gates,
    mits_role_skim_rows,
    write_mits_role_skim_xlsx,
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
            "human_role": None,
            "human_steer": None,
            "human_note": None,
        },
        {
            "arm": "mits_deesen_slot",
            "medoid_id": "mits_deesen_slot_m02",
            "medoid_norm": "versoeken de [slot]",
            "medoid_text": "versoeken de heeren gecommitteerden",
            "rank": 2,
            "freq": 77,
            "cluster_size": 8,
            "rel_gap_to_next": 0.0,
            "cliff_cut_rank": 2,
            "n_variants": 2,
            "variant_sample": ["versoeken de heeren"],
            "kept": True,
            "human_role": None,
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
            "human_role": None,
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
            "human_role": None,
            "human_steer": None,
            "human_note": None,
        },
    ]


def test_role_skim_rows_blank_role() -> None:
    skim = mits_role_skim_rows(_sample_medoids())
    assert len(skim) == 3
    assert all(r["arm"] == MITS_SLOT_ARM for r in skim)
    assert list(skim[0].keys()) == list(ROLE_SKIM_COLUMNS)
    assert all(
        r["human_role"] == ""
        and r["human_steer"] == ""
        and r["human_note"] == ""
        for r in skim
    )
    assert skim[0]["kept"] is True
    assert skim[2]["kept"] is False


def test_role_skim_gates_pass() -> None:
    gates = mits_role_skim_gates(_sample_medoids())
    failed = [g for g in gates if not g["pass"]]
    assert not failed, failed


def test_write_role_xlsx(tmp_path: Path) -> None:
    path = tmp_path / "spine_mits_role_skim.xlsx"
    write_mits_role_skim_xlsx(path, _sample_medoids())
    assert path.is_file()
    import pandas as pd

    df = pd.read_excel(path, sheet_name="medoids")
    assert list(df.columns)[:3] == ["human_role", "human_steer", "human_note"]
    assert list(df["arm"].unique()) == [MITS_SLOT_ARM]
    guide = pd.read_excel(path, sheet_name="guide")
    assert "human_role" in set(guide["field"])
    assert "decision" in set(guide["field"])
