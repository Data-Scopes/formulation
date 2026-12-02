"""Colored ortho Graphviz drawing for hinge overview DAG."""

from __future__ import annotations

from pathlib import Path

from formulation.hinge_graph_draw import (
    band_for,
    _edge_penwidth,
    render_ortho_colored,
    select_overview_edges,
    select_waar_op_medium_edges,
    select_waar_op_skim_edges,
    select_waar_op_subgraph_edges,
    write_waar_op_after_figures,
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


def test_select_waar_op_skim_no_mid_back_edges() -> None:
    dag = {
        "edges": [
            {"from_id": "waar_op", "to_id": "goedgevonden", "n_adjacent": 80, "p_adjacent": 0.49},
            {"from_id": "goedgevonden", "to_id": "spine_requeste_van", "n_adjacent": 60, "p_adjacent": 0.05},
            {"from_id": "spine_requeste_van", "to_id": "waar_op", "n_adjacent": 50, "p_adjacent": 0.15},
            {"from_id": "goedgevonden", "to_id": "END", "n_adjacent": 70, "p_adjacent": 0.35},
        ]
    }
    keep = select_waar_op_skim_edges(dag, n_resolutions=1000)
    ends = {(a, b) for a, b, *_ in keep}
    assert ("goedgevonden", "spine_requeste_van") not in ends
    assert ("waar_op", "goedgevonden") in ends


def test_select_waar_op_subgraph_forward_only() -> None:
    dag = {
        "edges": [
            {"from_id": "missive", "to_id": "advertentie", "n_adjacent": 100, "p_adjacent": 0.5},
            {"from_id": "advertentie", "to_id": "waar_op", "n_adjacent": 90, "p_adjacent": 0.9},
            {"from_id": "waar_op", "to_id": "goedgevonden", "n_adjacent": 80, "p_adjacent": 0.49},
            {"from_id": "waar_op", "to_id": "geen_resolutie", "n_adjacent": 50, "p_adjacent": 0.31},
            {"from_id": "goedgevonden", "to_id": "in_handen", "n_adjacent": 40, "p_adjacent": 0.11},
            {"from_id": "in_handen", "to_id": "END", "n_adjacent": 35, "p_adjacent": 0.81},
            {"from_id": "geen_resolutie", "to_id": "END", "n_adjacent": 48, "p_adjacent": 0.97},
        ]
    }
    keep = select_waar_op_subgraph_edges(dag, n_resolutions=1000)
    ends = {(a, b) for a, b, *_ in keep}
    assert ("missive", "advertentie") not in ends
    assert ("waar_op", "goedgevonden") in ends
    assert ("goedgevonden", "in_handen") in ends
    assert ("in_handen", "END") in ends


def test_medium_between_skim_and_detail() -> None:
    dag = {
        "edges": [
            {"from_id": "waar_op", "to_id": "goedgevonden", "n_adjacent": 80, "p_adjacent": 0.49},
            {"from_id": "waar_op", "to_id": "geen_resolutie", "n_adjacent": 50, "p_adjacent": 0.31},
            {"from_id": "waar_op", "to_id": "END", "n_adjacent": 40, "p_adjacent": 0.2},
            {"from_id": "goedgevonden", "to_id": "END", "n_adjacent": 70, "p_adjacent": 0.35},
            {"from_id": "goedgevonden", "to_id": "in_handen", "n_adjacent": 40, "p_adjacent": 0.16},
            {"from_id": "in_handen", "to_id": "END", "n_adjacent": 35, "p_adjacent": 0.81},
            {"from_id": "goedgevonden", "to_id": "spine_mits_deesen_te", "n_adjacent": 30, "p_adjacent": 0.13},
            {"from_id": "spine_mits_deesen_te", "to_id": "END", "n_adjacent": 25, "p_adjacent": 0.9},
            {"from_id": "missive", "to_id": "waar_op", "n_adjacent": 100, "p_adjacent": 0.5},
        ]
    }
    skim = select_waar_op_skim_edges(dag, 1000)
    med = select_waar_op_medium_edges(dag, 1000, min_n=3, min_y=0.001)
    detail = select_waar_op_subgraph_edges(dag, 1000, min_n=3)
    assert len(skim) <= len(med) <= len(detail)
    assert ("missive", "waar_op") not in {(a, b) for a, b, *_ in med}


def test_write_waar_op_after_figures(tmp_path: Path) -> None:
    dag = {
        "edges": [
            {"from_id": "waar_op", "to_id": "goedgevonden", "n_adjacent": 80, "p_adjacent": 0.49},
            {"from_id": "waar_op", "to_id": "geen_resolutie", "n_adjacent": 50, "p_adjacent": 0.31},
            {"from_id": "goedgevonden", "to_id": "END", "n_adjacent": 60, "p_adjacent": 0.35},
            {"from_id": "geen_resolutie", "to_id": "END", "n_adjacent": 48, "p_adjacent": 0.97},
        ]
    }
    paths = write_waar_op_after_figures(
        dag=dag, n_resolutions=1000, out_dir=tmp_path, stem="proof"
    )
    assert paths["waar_op_after_svg"].is_file()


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
