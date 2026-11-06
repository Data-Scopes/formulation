"""Decide-path distribution frames for hinge report."""

from __future__ import annotations

from pathlib import Path

from formulation.hinge_graph_report import (
    decide_path_frames,
    outflow_frame,
    polarity_frame,
    render_decide_path_charts,
)


def _dag() -> dict:
    return {
        "edges": [
            {"from_id": "waar_op", "to_id": "goedgevonden", "n_adjacent": 50, "p_adjacent": 0.5},
            {"from_id": "waar_op", "to_id": "geen_resolutie", "n_adjacent": 30, "p_adjacent": 0.3},
            {"from_id": "waar_op", "to_id": "END", "n_adjacent": 20, "p_adjacent": 0.2},
            {"from_id": "goedgevonden", "to_id": "END", "n_adjacent": 25, "p_adjacent": 0.5},
            {
                "from_id": "goedgevonden",
                "to_id": "decision_positive",
                "n_adjacent": 25,
                "p_adjacent": 0.5,
            },
            {"from_id": "geen_resolutie", "to_id": "END", "n_adjacent": 30, "p_adjacent": 1.0},
        ]
    }


def test_outflow_frame_seam() -> None:
    df = outflow_frame(_dag(), "waar_op", 100, min_y=0.01)
    assert list(df["to_id"]) == ["goedgevonden", "geen_resolutie", "END"]
    assert abs(float(df.loc[0, "pct_of_year"]) - 0.5) < 1e-9


def test_polarity_frame() -> None:
    seqs = [
        {"ordered_ids": ["waar_op", "goedgevonden"]},
        {"ordered_ids": ["waar_op", "geen_resolutie"]},
        {"ordered_ids": ["waar_op", "goedgevonden", "geen_resolutie"]},
        {"ordered_ids": ["missive"]},
    ]
    df = polarity_frame(seqs, 4)
    by = dict(zip(df["bucket"], df["n"], strict=True))
    assert by["goedgevonden only"] == 1
    assert by["geen_resolutie only"] == 1
    assert by["both"] == 1


def test_render_decide_charts(tmp_path: Path) -> None:
    frames = decide_path_frames(
        dag=_dag(),
        n_resolutions=100,
        sequences=[{"ordered_ids": ["waar_op", "goedgevonden"]}],
    )
    written = render_decide_path_charts(frames, tmp_path / "dist", year=1780)
    assert written["decide_seam_png"].is_file()
    assert written["decide_after_png"].is_file()
    assert written["decide_polarity_png"].is_file()
