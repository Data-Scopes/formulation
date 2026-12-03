#!/usr/bin/env python3
"""STEPT_graph_a: peer surfaces → hinge matrix → first DAGs → cover.

    uv run python scripts/prove_hinge_graph.py --fixture-only
    uv run python scripts/prove_hinge_graph.py --year 1780
    uv run python scripts/prove_hinge_graph.py --year 1750 --stem hinge_graph_1750 --report

Year-tagged Excel/report go under output/ (and docs/proofs/... for --report).
Canonical data_io logical names are still written unless --no-canonical.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Any

from data_io import resolve, save_semi_structured
from formulation.hinge_graph import (
    DEFAULT_MIN_EDGE_N,
    DEFAULT_YEAR,
    LOGICAL_COVER,
    LOGICAL_DAG,
    LOGICAL_GAP_XLSX,
    LOGICAL_MATRIX,
    LOGICAL_METRICS,
    LOGICAL_NODES,
    LOGICAL_SCORES,
    LOGICAL_XLSX,
    STEP_ID,
    cover_report,
    dag_from_matrix,
    fixture_matrix,
    gap_sample_rows,
    mermaid_from_dag,
    run_year_hinge_matrix,
    write_hinge_fixture_with_surfaces,
    write_hinge_xlsx,
)
from formulation.hinge_graph_draw import write_report_figures
from formulation.hinge_graph_report import (
    build_report_markdown,
    export_markdown_pdf,
    render_decide_path_charts,
    report_frames,
    write_report_html,
    write_report_markdown,
    write_report_tables_xlsx,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only", action="store_true")
    p.add_argument("--year", type=int, default=DEFAULT_YEAR)
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--min-edge-n", type=int, default=DEFAULT_MIN_EDGE_N)
    p.add_argument("--no-write", action="store_true")
    p.add_argument("--no-xlsx", action="store_true")
    p.add_argument(
        "--stem",
        type=str,
        default=None,
        help="Basename for year-tagged Excel/report (default: formula_hinge_sequence_<year>)",
    )
    p.add_argument(
        "--report",
        action="store_true",
        help="Write markdown + HTML report (proportions + colored ortho Graphviz)",
    )
    p.add_argument(
        "--pdf",
        action="store_true",
        help="Also pandoc the markdown report to PDF (embeds Graphviz PNGs)",
    )
    p.add_argument(
        "--no-canonical",
        action="store_true",
        help="Skip writing fixed data_io logical names (only stem paths)",
    )
    p.add_argument(
        "--seed-hinge-fixture",
        action="store_true",
        help="Rewrite tests/fixtures/formula_hinge_candidates.jsonl with seeded surfaces",
    )
    return p.parse_args(argv)


def _default_stem(year: int) -> str:
    return f"formula_hinge_sequence_{year}"


def _metrics_row(matrix: dict[str, Any], dag: dict[str, Any], cover: dict[str, Any]) -> dict[str, Any]:
    return {
        "step": STEP_ID,
        "year": matrix.get("year"),
        "n_resolutions": matrix.get("n_resolutions"),
        "n_empty": matrix.get("n_empty"),
        "frac_empty": matrix.get("frac_empty"),
        "row_sum_ok": matrix.get("row_sum_ok"),
        "n_edges": matrix.get("n_edges"),
        "n_nodes": matrix.get("n_nodes"),
        "n_catalog_nodes": matrix.get("n_catalog_nodes"),
        "n_provisional": matrix.get("n_provisional"),
        "limit": matrix.get("limit"),
        "dag_min_n": dag.get("min_n"),
        "dag_n_edges": dag.get("n_edges"),
        "dag_n_nodes": dag.get("n_nodes"),
        "frac_hits_0": cover.get("frac_hits_0"),
        "frac_hits_1": cover.get("frac_hits_1"),
        "frac_hits_ge2": cover.get("frac_hits_ge2"),
        "frac_path_in_dag": cover.get("frac_path_in_dag"),
        "frac_caps_any": cover.get("frac_caps_any"),
        "frac_caps_waar": cover.get("frac_caps_waar"),
        "mermaid": mermaid_from_dag(dag),
    }


def _write_canonical(
    matrix: dict[str, Any],
    sequences: list[dict[str, Any]],
    nodes: list[dict[str, Any]],
    dag: dict[str, Any],
    cover: dict[str, Any],
    *,
    texts_by_id: dict[str, str] | None,
    write_xlsx: bool,
) -> None:
    save_semi_structured([_metrics_row(matrix, dag, cover)], logical_name=LOGICAL_METRICS, script=__file__)
    save_semi_structured(list(matrix.get("edges") or []), logical_name=LOGICAL_MATRIX, script=__file__)
    save_semi_structured(nodes, logical_name=LOGICAL_NODES, script=__file__)
    save_semi_structured(
        [
            {
                "id": s["id"],
                "year": s.get("year"),
                "n_hits": s.get("n_hits"),
                "ordered_ids": s.get("ordered_ids"),
                "waar_op_wording": s.get("waar_op_wording"),
                "welkom_sessie_wording": s.get("welkom_sessie_wording"),
                "caps_marks": s.get("caps_marks"),
                "is_empty": s.get("is_empty"),
            }
            for s in sequences
        ],
        logical_name=LOGICAL_SCORES,
        script=__file__,
    )
    save_semi_structured([dag], logical_name=LOGICAL_DAG, script=__file__)
    save_semi_structured([cover], logical_name=LOGICAL_COVER, script=__file__)
    if write_xlsx:
        xlsx_path = Path(resolve(LOGICAL_XLSX))
        write_hinge_xlsx(xlsx_path, matrix, dag, cover, nodes)
        print(f"wrote {LOGICAL_XLSX} → {xlsx_path}")
        if texts_by_id is not None:
            import pandas as pd

            gap_path = Path(resolve(LOGICAL_GAP_XLSX))
            gap_path.parent.mkdir(parents=True, exist_ok=True)
            gaps = gap_sample_rows(sequences, texts_by_id)
            pd.DataFrame(gaps).to_excel(gap_path, index=False)
            print(f"wrote {LOGICAL_GAP_XLSX} → {gap_path} ({len(gaps)} rows)")


def _write_stem_artifacts(
    stem: str,
    matrix: dict[str, Any],
    sequences: list[dict[str, Any]],
    nodes: list[dict[str, Any]],
    dag: dict[str, Any],
    cover: dict[str, Any],
    *,
    texts_by_id: dict[str, str] | None,
    write_xlsx: bool,
    write_report: bool,
    write_pdf: bool,
    sequences_for_report: list[dict[str, Any]] | None = None,
) -> None:
    out_dir = Path("output")
    out_dir.mkdir(parents=True, exist_ok=True)
    year = int(matrix.get("year") or DEFAULT_YEAR)

    if write_xlsx:
        xlsx_path = out_dir / f"{stem}.xlsx"
        write_hinge_xlsx(xlsx_path, matrix, dag, cover, nodes)
        print(f"wrote stem xlsx → {xlsx_path}")
        if texts_by_id is not None:
            import pandas as pd

            gap_path = out_dir / f"{stem}_gap.xlsx"
            gaps = gap_sample_rows(sequences, texts_by_id)
            pd.DataFrame(gaps).to_excel(gap_path, index=False)
            print(f"wrote stem gap xlsx → {gap_path} ({len(gaps)} rows)")
        # If canonical xlsx exists and stem differs, also keep a copy note
        canon = Path(resolve(LOGICAL_XLSX))
        if canon.is_file() and canon.resolve() != xlsx_path.resolve():
            pass

    if write_report:
        n_res = int(matrix.get("n_resolutions") or 0)
        figures = write_report_figures(
            dag=dag,
            n_resolutions=n_res,
            out_dir=out_dir,
            stem=stem,
            nodes=nodes,
        )
        frames = report_frames(
            dag=dag,
            cover=cover,
            n_resolutions=n_res,
            sequences=sequences_for_report,
        )
        decide_figs = render_decide_path_charts(
            frames,
            out_dir / f"{stem}-decide-dist",
            year=year,
        )
        figures.update(decide_figs)
        for key, path in sorted(figures.items()):
            print(f"wrote figure {key} → {path}")
        tables_xlsx = out_dir / f"{stem}-report-tables.xlsx"
        write_report_tables_xlsx(tables_xlsx, frames)
        print(f"wrote report tables xlsx → {tables_xlsx}")
        md_path = (
            Path("docs/proofs/multi-template-registry") / f"{stem}-report.md"
        )
        body = build_report_markdown(
            year=year,
            matrix=matrix,
            dag=dag,
            cover=cover,
            stem=stem,
            figure_paths=figures,
            md_path=md_path,
            frames=frames,
        )
        write_report_markdown(md_path, body)
        print(f"wrote report md → {md_path}")
        html_path = out_dir / f"{stem}-report.html"
        write_report_html(
            html_path,
            title=f"Hinge graph {year}",
            year=year,
            matrix=matrix,
            dag=dag,
            cover=cover,
            stem=stem,
            figure_paths=figures,
            frames=frames,
            nodes=nodes,
        )
        print(f"wrote report html → {html_path}")
        if write_pdf:
            pdf_path = out_dir / f"{stem}-report.pdf"
            try:
                export_markdown_pdf(md_path, pdf_path)
                print(f"wrote report pdf → {pdf_path}")
            except Exception as exc:  # noqa: BLE001
                print(f"pdf export failed ({exc}); use HTML for diagrams")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.seed_hinge_fixture:
        path = write_hinge_fixture_with_surfaces()
        print(f"seeded hinge fixture → {path}")

    if args.fixture_only:
        matrix, sequences, nodes = fixture_matrix()
        texts_by_id = None
        min_n = 1
        year = int(matrix.get("year") or DEFAULT_YEAR)
    else:
        matrix, sequences, nodes, texts_by_id = run_year_hinge_matrix(
            year=args.year,
            limit=args.limit,
        )
        min_n = int(args.min_edge_n)
        year = int(args.year)

    dag = dag_from_matrix(matrix, min_n=min_n)
    cover = cover_report(sequences, dag)
    stem = args.stem or _default_stem(year)

    print(
        f"{STEP_ID} year={matrix.get('year')} n={matrix.get('n_resolutions')} "
        f"empty={matrix.get('frac_empty')} edges={matrix.get('n_edges')} "
        f"dag_edges={dag.get('n_edges')} path_frac={cover.get('frac_path_in_dag')}"
    )
    print(
        f"  hits 0/1/>=2: {cover.get('frac_hits_0')} / "
        f"{cover.get('frac_hits_1')} / {cover.get('frac_hits_ge2')}"
    )
    print(f"  row_sum_ok={matrix.get('row_sum_ok')} catalog_nodes={matrix.get('n_catalog_nodes')}")
    print(f"  stem={stem}")

    if args.no_write:
        return 0

    if not args.no_canonical:
        _write_canonical(
            matrix,
            sequences,
            nodes,
            dag,
            cover,
            texts_by_id=texts_by_id,
            write_xlsx=not args.no_xlsx,
        )

    # Always write year-tagged stem when not fixture, or when --stem/--report set
    if (not args.fixture_only) or args.stem or args.report:
        _write_stem_artifacts(
            stem,
            matrix,
            sequences,
            nodes,
            dag,
            cover,
            texts_by_id=texts_by_id,
            write_xlsx=not args.no_xlsx,
            write_report=bool(args.report),
            write_pdf=bool(args.pdf),
            sequences_for_report=sequences,
        )
        # Copy canonical xlsx to stem if stem write skipped xlsx but canonical exists
        if not args.no_xlsx and not args.fixture_only:
            stem_xlsx = Path("output") / f"{stem}.xlsx"
            if not stem_xlsx.is_file() and Path(resolve(LOGICAL_XLSX)).is_file():
                shutil.copy2(resolve(LOGICAL_XLSX), stem_xlsx)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
