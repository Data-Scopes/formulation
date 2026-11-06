"""Multi-year hinge compare frames."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from formulation.hinge_graph_range import build_compare_frames, write_compare_xlsx


def test_build_compare_frames_detects_duplicate_seam(tmp_path: Path) -> None:
    for y in (1700, 1710):
        path = tmp_path / f"formula_hinge_sequence_{y}-report-tables.xlsx"
        cover = pd.DataFrame(
            [
                {"band": "0 hits", "fraction": 0.01, "pct": "1%"},
                {"band": "1 hit", "fraction": 0.02, "pct": "2%"},
                {"band": "≥2 hits", "fraction": 0.97, "pct": "97%"},
                {"band": "path in DAG", "fraction": 0.97, "pct": "97%"},
            ]
        )
        seam = pd.DataFrame(
            [
                {
                    "to_id": "goedgevonden",
                    "n": 100,
                    "p": 0.5,
                    "y": 0.4,
                    "pct_of_src": 0.5,
                    "pct_of_year": 0.4,
                },
                {
                    "to_id": "geen_resolutie",
                    "n": 80,
                    "p": 0.4,
                    "y": 0.3,
                    "pct_of_src": 0.4,
                    "pct_of_year": 0.3,
                },
            ]
        )
        with pd.ExcelWriter(path, engine="openpyxl") as w:
            cover.to_excel(w, sheet_name="cover", index=False)
            seam.to_excel(w, sheet_name="seam_waar_op", index=False)
            pd.DataFrame().to_excel(w, sheet_name="after_goedgevonden", index=False)
            pd.DataFrame().to_excel(w, sheet_name="polarity", index=False)

    frames, warnings = build_compare_frames([1700, 1710], out_dir=tmp_path)
    assert len(frames["cover_by_year"]) == 2
    assert any("identical seam" in w for w in warnings)
    write_compare_xlsx(tmp_path / "out.xlsx", frames)
    assert (tmp_path / "out.xlsx").is_file()
