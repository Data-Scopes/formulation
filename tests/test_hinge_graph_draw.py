"""Colored ortho Graphviz drawing for hinge overview DAG."""

from __future__ import annotations

from pathlib import Path

from formulation.hinge_graph_draw import (
    band_for,
    _edge_penwidth,
    render_ortho_colored,
    select_overview_edges,
)


def test_edge_penwidth_scales_with_p() -> None:
    thin = float(_edge_penwidth(0.1, on_route=True))
    thick = float(_edge_penwidth(0.9, on_route=True))
    assert thick > thin
    grey = float(_edge_penwidth(0.9, on_route=False))
    assert grey <= thick


def test_band_for_end_and_open() -> None:
    assert band_for("END") == "end"
    assert band_for("missive") == "open"
    assert band_for("spine_houdende") == "mid"
    assert band_for("waar_op") == "decide"


def test_select_overview_respects_y_cut() -> None:
    dag = {
        "edges": [
            {"from_id": "a", "to_id": "b", "n_adjacent": 200, "p_adjacent": 0.5},
            {"from_id": "c", "to_id": "d", "n_adjacent": 10, "p_adjacent": 0.1},
        ]
    }
    keep = select_overview_edges(dag, n_resolutions=1000)
    assert ("a", "b", 0.5, 0.2, 200) in keep
    assert all(t[0] != "c" for t in keep)


def test_render_ortho_colored_writes_png(tmp_path: Path) -> None:
    edges = [
        ("missive", "advertentie", 0.56, 0.1, 100),
        ("advertentie", "waar_op", 0.87, 0.1, 90),
        ("waar_op", "geen_resolutie", 0.4, 0.05, 80),
        ("geen_resolutie", "END", 0.97, 0.05, 80),
    ]
    out = tmp_path / "proof"
    written = render_ortho_colored(edges, out, rankdir="TB", formats=("png",), legend=True)
    assert "png" in written
    assert written["png"].is_file()
    assert written["png"].stat().st_size > 500
