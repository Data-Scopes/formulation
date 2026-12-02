"""STEPT_graph_a: year-tagged markdown (+ HTML/PDF) hinge-graph report."""

from __future__ import annotations

import html
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd


def _pct(x: float | None, *, digits: int = 0) -> str:
    if x is None:
        return "?"
    return f"{100.0 * float(x):.{digits}f}%"


def _enrich_edges(dag: dict[str, Any], n_resolutions: int) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for e in dag.get("edges") or []:
        n = int(e.get("n_adjacent") or 0)
        p = e.get("p_adjacent")
        p_f = float(p) if p is not None else None
        out.append(
            {
                "from_id": str(e.get("from_id")),
                "to_id": str(e.get("to_id")),
                "n": n,
                "p": p_f,
                "y": (n / n_resolutions) if n_resolutions else None,
            }
        )
    out.sort(key=lambda r: -r["n"])
    return out


def _select_overview(
    edges: list[dict[str, Any]],
    *,
    y_min: float = 0.045,
    p_min: float = 0.20,
    n_min: int = 80,
) -> list[dict[str, Any]]:
    keep: list[dict[str, Any]] = []
    for e in edges:
        y = e.get("y") or 0.0
        p = e.get("p") or 0.0
        if y >= y_min or (p >= p_min and e["n"] >= n_min):
            keep.append(e)
    return keep


def cover_frame(cover: dict[str, Any]) -> pd.DataFrame:
    rows = [
        ("0 hits", cover.get("frac_hits_0")),
        ("1 hit", cover.get("frac_hits_1")),
        ("≥2 hits", cover.get("frac_hits_ge2")),
        ("path in DAG", cover.get("frac_path_in_dag")),
    ]
    return pd.DataFrame(
        [{"band": band, "fraction": frac, "pct": _pct(frac, digits=2)} for band, frac in rows]
    )


def edges_frame(edges: list[dict[str, Any]], *, cap: int | None = None) -> pd.DataFrame:
    rows = edges if cap is None else edges[:cap]
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["from_id", "to_id", "n", "p", "y", "edge"])
    df = df.copy()
    df["edge"] = df["from_id"].astype(str) + " → " + df["to_id"].astype(str)
    cols = ["edge", "from_id", "to_id", "n", "p", "y"]
    return df[cols]


def _ordered_ids(row: dict[str, Any]) -> list[str]:
    raw = row.get("ordered_ids")
    if raw is None:
        return []
    if isinstance(raw, str):
        # tolerate accidental stringified lists
        return [p for p in raw.strip("[]").replace("'", "").split(",") if p.strip()]
    return [str(x) for x in raw]


def outflow_frame(
    dag: dict[str, Any],
    src: str,
    n_resolutions: int,
    *,
    min_y: float = 0.005,
) -> pd.DataFrame:
    """Out-edges from ``src`` with p|src and year share y."""
    rows: list[dict[str, Any]] = []
    for e in dag.get("edges") or []:
        if str(e.get("from_id")) != src:
            continue
        n = int(e.get("n_adjacent") or 0)
        p = e.get("p_adjacent")
        p_f = float(p) if p is not None else None
        y = (n / n_resolutions) if n_resolutions else None
        if y is not None and y < min_y:
            continue
        rows.append(
            {
                "from_id": src,
                "to_id": str(e.get("to_id")),
                "n": n,
                "p": p_f,
                "y": y,
            }
        )
    rows.sort(key=lambda r: -r["n"])
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["to_id", "n", "p", "y", "pct_of_src", "pct_of_year"])
    out_sum = float(df["n"].sum())
    # include thin residue as share of all out-edges from src
    all_n = sum(
        int(e.get("n_adjacent") or 0)
        for e in (dag.get("edges") or [])
        if str(e.get("from_id")) == src
    )
    df = df.copy()
    df["pct_of_src"] = df["n"] / all_n if all_n else None
    df["pct_of_year"] = df["y"]
    return df[["to_id", "n", "p", "y", "pct_of_src", "pct_of_year"]]


def polarity_frame(
    sequences: list[dict[str, Any]] | None,
    n_resolutions: int,
) -> pd.DataFrame:
    """Co-presence of decide vs null among resolutions that hit ``waar_op``."""
    if not sequences:
        return pd.DataFrame(columns=["bucket", "n", "pct_of_waar_op", "pct_of_year"])
    counts = {
        "goedgevonden only": 0,
        "geen_resolutie only": 0,
        "both": 0,
        "neither (waar_op only / other)": 0,
    }
    n_wo = 0
    for s in sequences:
        ids = set(_ordered_ids(s))
        if "waar_op" not in ids:
            continue
        n_wo += 1
        has_g = "goedgevonden" in ids
        has_n = "geen_resolutie" in ids
        if has_g and has_n:
            counts["both"] += 1
        elif has_g:
            counts["goedgevonden only"] += 1
        elif has_n:
            counts["geen_resolutie only"] += 1
        else:
            counts["neither (waar_op only / other)"] += 1
    rows = []
    for bucket, n in counts.items():
        rows.append(
            {
                "bucket": bucket,
                "n": n,
                "pct_of_waar_op": (n / n_wo) if n_wo else None,
                "pct_of_year": (n / n_resolutions) if n_resolutions else None,
            }
        )
    return pd.DataFrame(rows)


def decide_path_frames(
    *,
    dag: dict[str, Any],
    n_resolutions: int,
    sequences: list[dict[str, Any]] | None = None,
    min_y: float = 0.005,
) -> dict[str, pd.DataFrame]:
    """Seam / after-decide distributions for report + notebook."""
    return {
        "seam_waar_op": outflow_frame(dag, "waar_op", n_resolutions, min_y=min_y),
        "after_goedgevonden": outflow_frame(
            dag, "goedgevonden", n_resolutions, min_y=min_y
        ),
        "after_geen_resolutie": outflow_frame(
            dag, "geen_resolutie", n_resolutions, min_y=0.001
        ),
        "polarity": polarity_frame(sequences, n_resolutions),
    }


def render_decide_path_charts(
    frames: dict[str, pd.DataFrame],
    out_stem: Path,
    *,
    year: int | None = None,
) -> dict[str, Path]:
    """Bar charts for seam + after-goedgevonden; return png(/pdf) paths."""
    import matplotlib.pyplot as plt

    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}

    palette = {
        "goedgevonden": "#2471A3",
        "geen_resolutie": "#C0392B",
        "END": "#7F8C8D",
        "decision_positive": "#7D3C98",
        "in_handen": "#8E44AD",
        "spine_mits_deesen_te": "#9B59B6",
        "spine_dat_ten": "#6C3483",
        "spine_dat_copie_voorschreeve": "#5B2C6F",
        "spine_requeste_gesonden": "#A569BD",
        "goedgevonden only": "#2471A3",
        "geen_resolutie only": "#C0392B",
        "both": "#D35400",
        "neither (waar_op only / other)": "#95A5A6",
    }

    def _colors(labels: list[str]) -> list[str]:
        return [palette.get(lab, "#5D6D7E") for lab in labels]

    def _barh(df: pd.DataFrame, *, title: str, value_col: str, path: Path) -> Path:
        view = df.copy()
        if view.empty:
            fig, ax = plt.subplots(figsize=(7, 2))
            ax.text(0.5, 0.5, "empty", ha="center")
            ax.axis("off")
        else:
            view = view.sort_values(value_col, ascending=True)
            labels = [str(x) for x in view["to_id" if "to_id" in view.columns else "bucket"]]
            vals = view[value_col].astype(float).tolist()
            fig, ax = plt.subplots(figsize=(8, max(2.2, 0.35 * len(labels) + 1.2)))
            ax.barh(labels, vals, color=_colors(labels))
            ax.set_xlabel(value_col.replace("_", " "))
            ax.set_title(title)
            ax.set_xlim(0, max(vals) * 1.15 if vals else 1)
            for i, v in enumerate(vals):
                ax.text(v + max(vals) * 0.01, i, f"{v:.1%}", va="center", fontsize=9)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
        fig.tight_layout()
        png = path.with_suffix(".png")
        fig.savefig(png, dpi=140, bbox_inches="tight")
        pdf = path.with_suffix(".pdf")
        fig.savefig(pdf, bbox_inches="tight")
        plt.close(fig)
        return png

    yr = f" ({year})" if year is not None else ""
    seam = frames.get("seam_waar_op")
    if seam is not None:
        p = _barh(
            seam,
            title=f"Decide seam: next after waar_op{yr} (share of year)",
            value_col="pct_of_year",
            path=out_stem.parent / f"{out_stem.name}-seam",
        )
        written["decide_seam_png"] = p
        written["decide_seam_pdf"] = p.with_suffix(".pdf")

    after = frames.get("after_goedgevonden")
    if after is not None:
        p = _barh(
            after,
            title=f"After goedgevonden{yr} (share of year)",
            value_col="pct_of_year",
            path=out_stem.parent / f"{out_stem.name}-after",
        )
        written["decide_after_png"] = p
        written["decide_after_pdf"] = p.with_suffix(".pdf")

    pol = frames.get("polarity")
    if pol is not None and not pol.empty:
        # reuse barh with bucket column
        view = pol.rename(columns={"bucket": "to_id"})
        p = _barh(
            view,
            title=f"Polarity among waar_op hits{yr} (share of year)",
            value_col="pct_of_year",
            path=out_stem.parent / f"{out_stem.name}-polarity",
        )
        written["decide_polarity_png"] = p
        written["decide_polarity_pdf"] = p.with_suffix(".pdf")

    return written


def report_frames(
    *,
    dag: dict[str, Any],
    cover: dict[str, Any],
    n_resolutions: int,
    overview_cap: int = 40,
    top_cap: int = 20,
    y_min: float = 0.045,
    p_min: float = 0.20,
    n_min: int = 80,
    sequences: list[dict[str, Any]] | None = None,
) -> dict[str, pd.DataFrame]:
    edges = _enrich_edges(dag, n_resolutions)
    overview = _select_overview(edges, y_min=y_min, p_min=p_min, n_min=n_min)
    frames = {
        "cover": cover_frame(cover),
        "overview": edges_frame(overview, cap=overview_cap),
        "top_edges": edges_frame(edges, cap=top_cap),
        "all_dag_edges": edges_frame(edges, cap=None),
    }
    frames.update(
        decide_path_frames(dag=dag, n_resolutions=n_resolutions, sequences=sequences)
    )
    return frames


def write_report_tables_xlsx(path: Path, frames: dict[str, pd.DataFrame]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, df in frames.items():
            sheet = name[:31]
            df.to_excel(writer, sheet_name=sheet, index=False)
    return path


def _df_markdown(df: pd.DataFrame, *, cols: list[str] | None = None) -> str:
    """Markdown table without tabulate dependency."""
    view = df if cols is None else df[cols]
    if view.empty:
        return "_(empty)_"
    headers = [str(c) for c in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" if i == 0 else "---:" for i, _ in enumerate(headers)) + "|",
    ]
    for row in view.itertuples(index=False):
        cells: list[str] = []
        for v in row:
            if isinstance(v, float):
                cells.append(f"{v:.2f}" if pd.notna(v) else "?")
            elif v is None or (isinstance(v, float) and pd.isna(v)):
                cells.append("?")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _df_html(df: pd.DataFrame, *, cols: list[str] | None = None, float_fmt: str = "%.2f") -> str:
    view = df if cols is None else df[cols]
    if view.empty:
        return "<p><em>empty</em></p>"
    return view.to_html(
        index=False,
        escape=True,
        float_format=(lambda x: float_fmt % x) if float_fmt else None,
        border=0,
        classes="df",
    )


def _rel_to(from_path: Path, to_path: Path) -> str:
    return Path(os.path.relpath(Path(to_path).resolve(), start=Path(from_path).resolve().parent)).as_posix()


def build_report_markdown(
    *,
    year: int,
    matrix: dict[str, Any],
    dag: dict[str, Any],
    cover: dict[str, Any],
    stem: str,
    figure_paths: dict[str, Path] | None = None,
    md_path: Path | None = None,
    frames: dict[str, pd.DataFrame] | None = None,
) -> str:
    n = int(matrix.get("n_resolutions") or 0)
    frames = frames or report_frames(dag=dag, cover=cover, n_resolutions=n)
    figures = figure_paths or {}
    md_anchor = Path(md_path) if md_path else Path(f"{stem}-report.md")

    def _img(key: str, caption: str) -> list[str]:
        path = figures.get(key)
        if path is None or not Path(path).is_file():
            return []
        rel = _rel_to(md_anchor, path)
        return [f"![{caption}]({rel})", "", f"*{caption}*", ""]

    lines = [
        f"# Hinge composition graph — {year}",
        "",
        f"**Stem:** `{stem}`  ",
        f"**n resolutions:** {n}  ",
        f"**DAG cut:** k ≥ {dag.get('min_n')}  ",
        f"**Catalog nodes:** {matrix.get('n_catalog_nodes')}  ",
        f"**Matrix edges / DAG edges:** {matrix.get('n_edges')} / {dag.get('n_edges')}",
        "",
        "Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).",
        "",
        "## Cover",
        "",
        _df_markdown(frames["cover"], cols=["band", "pct"]),
        "",
        "Edge labels = **p** = P(next|current). "
        "Tables also show **y** = n / year size.",
        "",
        "## Overview DAG (colored routes)",
        "",
        "Graphviz orthogonal layout (`splines=ortho`), band ranks "
        "open → mid → decide → after → end.",
        "",
        "Edges with y ≥ 4.5% or (p ≥ 20% and n ≥ 80).",
        "",
        "| Color | Route |",
        "|-------|-------|",
        "| Red | null: missive → advertentie → waar_op → geen_resolutie → END |",
        "| Blue | decide: missive → houdende → waar_op → goedgevonden → END |",
        "| Green | requeste mid / versoeken |",
        "| Purple | after goedgevonden arms |",
        "| Grey | other overview edges |",
        "",
    ]
    lines.extend(_img("tb_png", f"Overview DAG {year} (TB)"))
    lines.extend(_img("lr_png", f"Overview DAG {year} (LR)"))
    lines.extend(
        [
            "### Overview edges",
            "",
            _df_markdown(frames["overview"], cols=["edge", "n", "p", "y"]),
            "",
            "## Decide seam DAG (`waar_op` →)",
            "",
            "Skim (default), medium, and full detail: ``{stem}-waar-op-after.svg``, "
            "``-waar-op-after-medium.svg``, ``-waar-op-after-detail.svg``.",
            "",
        ]
    )
    lines.extend(_img("waar_op_after_png", f"Decide seam DAG — {year}"))
    lines.extend(
        [
            "## Decide path distribution",
            "",
            "Mass split at the decide seam (`waar_op`) and after `goedgevonden`. "
            "**p** = P(next|current); **y** / pct_of_year = share of year.",
            "",
        ]
    )
    lines.extend(_img("decide_seam_png", f"Seam next after waar_op — {year}"))
    if "seam_waar_op" in frames:
        lines.extend(
            [
                "### Seam (`waar_op` → next)",
                "",
                _df_markdown(
                    frames["seam_waar_op"],
                    cols=["to_id", "n", "p", "pct_of_src", "pct_of_year"],
                ),
                "",
            ]
        )
    lines.extend(_img("decide_after_png", f"After goedgevonden — {year}"))
    if "after_goedgevonden" in frames:
        lines.extend(
            [
                "### After `goedgevonden`",
                "",
                _df_markdown(
                    frames["after_goedgevonden"],
                    cols=["to_id", "n", "p", "pct_of_src", "pct_of_year"],
                ),
                "",
            ]
        )
    lines.extend(_img("decide_polarity_png", f"Polarity among waar_op hits — {year}"))
    if "polarity" in frames and not frames["polarity"].empty:
        lines.extend(
            [
                "### Polarity (co-presence in same resolution)",
                "",
                _df_markdown(
                    frames["polarity"],
                    cols=["bucket", "n", "pct_of_waar_op", "pct_of_year"],
                ),
                "",
            ]
        )
    lines.extend(
        [
            "## Top edges (all DAG)",
            "",
            _df_markdown(frames["top_edges"], cols=["edge", "n", "p", "y"]),
            "",
            "## Rebuild",
            "",
            "```bash",
            f"uv run python scripts/prove_hinge_graph.py --year {year} --stem {stem} --report",
            "# optional: --pdf",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def write_report_markdown(path: Path, body: str) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def _inline_svg(path: Path) -> str:
    raw = Path(path).read_text(encoding="utf-8")
    raw = re.sub(r"<\?xml[^?]*\?>", "", raw)
    raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.I)
    return raw.strip()


def _surface_catalog_html(
    nodes: list[dict[str, Any]],
    *,
    focus_ids: set[str] | None = None,
) -> str:
    from formulation.hinge_graph_draw import surface_lookup

    surfaces = surface_lookup(nodes)
    ids = sorted(focus_ids & set(surfaces) if focus_ids else surfaces.keys())
    blocks: list[str] = [
        '<h2 id="surfaces">Node surfaces</h2>',
        '<p class="note">Click a node in the TB SVG (or open a row). '
        "Hover shows a surface preview.</p>",
    ]
    for nid in ids:
        surfs = surfaces.get(nid) or []
        if not surfs:
            continue
        items = "".join(f"<li><code>{html.escape(s)}</code></li>" for s in surfs)
        blocks.append(
            f'<details class="surf" id="surf-{html.escape(nid)}">'
            f"<summary><code>{html.escape(nid)}</code> "
            f"<span class='note'>({len(surfs)})</span></summary>"
            f"<ul>{items}</ul></details>"
        )
    return "\n".join(blocks)


def write_report_html(
    path: Path,
    *,
    title: str,
    year: int,
    matrix: dict[str, Any],
    dag: dict[str, Any],
    cover: dict[str, Any],
    stem: str,
    figure_paths: dict[str, Path] | None = None,
    frames: dict[str, pd.DataFrame] | None = None,
    nodes: list[dict[str, Any]] | None = None,
) -> Path:
    """HTML report: clickable TB SVG + pandas tables + surface catalog."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = int(matrix.get("n_resolutions") or 0)
    frames = frames or report_frames(dag=dag, cover=cover, n_resolutions=n)
    figures = figure_paths or {}

    def _fig(key: str, caption: str) -> str:
        p = figures.get(key)
        if p is None or not Path(p).is_file():
            return ""
        rel = Path(p).name
        return (
            f'<figure><img src="{html.escape(rel)}" alt="{html.escape(caption)}"/>'
            f"<figcaption>{html.escape(caption)}</figcaption></figure>"
        )

    tb_svg = figures.get("tb_svg")
    if tb_svg is not None and Path(tb_svg).is_file():
        dag_tb = (
            '<figure class="svg-fig">'
            f"{_inline_svg(Path(tb_svg))}"
            "<figcaption>TB (click a node → surfaces below)</figcaption></figure>"
        )
    else:
        dag_tb = _fig("tb_png", "TB")
    dag_figs = dag_tb + _fig("lr_png", "LR")
    waar_op_svg = figures.get("waar_op_after_svg")
    if waar_op_svg is not None and Path(waar_op_svg).is_file():
        waar_op_dag = (
            '<figure class="svg-fig">'
            f"{_inline_svg(Path(waar_op_svg))}"
            f"<figcaption>Decide seam DAG — <strong>skim</strong> (labels = <strong>p</strong>). "
            f"Also: <code>{html.escape(stem)}-waar-op-after-medium.svg</code>, "
            f"<code>{html.escape(stem)}-waar-op-after-detail.svg</code></figcaption></figure>"
        )
    else:
        waar_op_dag = _fig("waar_op_after_png", "Decide seam DAG (waar_op →)")
    seam_fig = _fig("decide_seam_png", "Seam: next after waar_op")
    after_fig = _fig("decide_after_png", "After goedgevonden")
    pol_fig = _fig("decide_polarity_png", "Polarity among waar_op hits")

    focus_ids: set[str] = set()
    if "overview" in frames and not frames["overview"].empty:
        focus_ids |= set(frames["overview"]["from_id"].astype(str))
        focus_ids |= set(frames["overview"]["to_id"].astype(str))
    surf_html = (
        _surface_catalog_html(nodes or [], focus_ids=focus_ids or None)
        if nodes
        else ""
    )

    seam_tbl = (
        _df_html(
            frames["seam_waar_op"],
            cols=["to_id", "n", "p", "pct_of_src", "pct_of_year"],
            float_fmt="%.3f",
        )
        if "seam_waar_op" in frames
        else ""
    )
    after_tbl = (
        _df_html(
            frames["after_goedgevonden"],
            cols=["to_id", "n", "p", "pct_of_src", "pct_of_year"],
            float_fmt="%.3f",
        )
        if "after_goedgevonden" in frames
        else ""
    )
    pol_tbl = (
        _df_html(
            frames["polarity"],
            cols=["bucket", "n", "pct_of_waar_op", "pct_of_year"],
            float_fmt="%.3f",
        )
        if "polarity" in frames and not frames["polarity"].empty
        else "<p class='note'>Polarity needs sequence scores (re-run prove or load scores in notebook).</p>"
    )

    meta = (
        f"<p><strong>Stem:</strong> <code>{html.escape(stem)}</code><br/>"
        f"<strong>n resolutions:</strong> {n}<br/>"
        f"<strong>DAG cut:</strong> k ≥ {html.escape(str(dag.get('min_n')))}<br/>"
        f"<strong>Catalog nodes:</strong> {html.escape(str(matrix.get('n_catalog_nodes')))}<br/>"
        f"<strong>Matrix edges / DAG edges:</strong> "
        f"{html.escape(str(matrix.get('n_edges')))} / {html.escape(str(dag.get('n_edges')))}<br/>"
        f"Tables Excel: <code>{html.escape(stem)}-report-tables.xlsx</code></p>"
    )

    route_legend = """
<table class="legend">
<thead><tr><th>Color</th><th>Route</th></tr></thead>
<tbody>
<tr><td>Red</td><td>null: missive → advertentie → waar_op → geen_resolutie → END</td></tr>
<tr><td>Blue</td><td>decide: missive → houdende → waar_op → goedgevonden → END</td></tr>
<tr><td>Green</td><td>requeste mid / versoeken</td></tr>
<tr><td>Purple</td><td>after goedgevonden arms</td></tr>
<tr><td>Grey</td><td>other overview edges</td></tr>
</tbody>
</table>
"""

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; max-width: 1100px; color: #222; }}
  h1, h2, h3 {{ font-weight: 600; }}
  figure {{ margin: 1.5rem 0; }}
  img {{ max-width: 100%; height: auto; border: 1px solid #ddd; }}
  figcaption {{ color: #555; font-size: 0.9rem; margin-top: 0.4rem; }}
  table.df, table.legend {{ border-collapse: collapse; margin: 0.8rem 0 1.5rem; font-size: 0.9rem; }}
  table.df th, table.df td, table.legend th, table.legend td {{
    border: 1px solid #ccc; padding: 0.35rem 0.6rem; text-align: left;
  }}
  table.df th, table.legend th {{ background: #f4f4f4; }}
  table.df td:nth-child(n+2) {{ text-align: right; font-variant-numeric: tabular-nums; }}
  code {{ font-size: 0.9em; }}
  .note {{ color: #555; }}
  .svg-fig svg {{ max-width: 100%; height: auto; border: 1px solid #ddd; }}
  .svg-fig a {{ cursor: pointer; }}
  details.surf {{ margin: 0.4rem 0; padding: 0.35rem 0.6rem; border: 1px solid #e0e0e0; border-radius: 4px; }}
  details.surf[open], details.surf:target {{ border-color: #2471A3; background: #f7fbfe; }}
  details.surf ul {{ margin: 0.4rem 0 0.2rem 1.2rem; }}
</style>
</head>
<body>
<h1>{html.escape(title)}</h1>
{meta}
<h2>Cover</h2>
{_df_html(frames["cover"], cols=["band", "pct"])}
<p class="note">Edge labels = <strong>p</strong> = P(next|current). Tables also show <strong>y</strong> = n / year size.</p>
<h2>Overview DAG (colored routes)</h2>
<p>Graphviz orthogonal layout (<code>splines=ortho</code>), band ranks open → mid → decide → after → end.</p>
<p>Edges with y ≥ 4.5% or (p ≥ 20% and n ≥ 80). <strong>Click a TB node</strong> for catalog surfaces.</p>
{route_legend}
{dag_figs}
{surf_html}
<h3>Overview edges</h3>
{_df_html(frames["overview"], cols=["edge", "n", "p", "y"])}
<h2>Decide seam DAG (<code>waar_op</code> →)</h2>
<p class="note">Forward reachability from the decide cue: seam split and after-decision arms (no opening/mid).</p>
{waar_op_dag}
<h2>Decide path distribution</h2>
<p class="note">Mass split at the decide seam (<code>waar_op</code>) and after <code>goedgevonden</code>.
<strong>p</strong> = P(next|current); pct_of_year = share of year.</p>
<h3>Seam (<code>waar_op</code> → next)</h3>
{seam_fig}
{seam_tbl}
<h3>After <code>goedgevonden</code></h3>
{after_fig}
{after_tbl}
<h3>Polarity (co-presence)</h3>
{pol_fig}
{pol_tbl}
<h2>Top edges (all DAG)</h2>
{_df_html(frames["top_edges"], cols=["edge", "n", "p", "y"])}
<script>
(function () {{
  function openTarget() {{
    var id = location.hash.slice(1);
    if (!id) return;
    var el = document.getElementById(id);
    if (el && el.tagName === "DETAILS") {{
      el.open = true;
      el.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
    }}
  }}
  window.addEventListener("hashchange", openTarget);
  openTarget();
}})();
</script>
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")
    return path


def export_markdown_pdf(
    md_path: Path,
    pdf_path: Path,
    *,
    engine: str = "xelatex",
) -> Path:
    """Pandoc markdown → PDF (embeds linked PNG figures)."""
    import subprocess
    import tempfile

    md_path = Path(md_path)
    pdf_path = Path(pdf_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    raw = md_path.read_text(encoding="utf-8")
    safe = (
        raw.replace("→", "->")
        .replace("≥", ">=")
        .replace("≤", "<=")
        .replace("—", "--")
        .replace("–", "-")
    )
    with tempfile.NamedTemporaryFile(
        "w", suffix=".md", delete=False, encoding="utf-8"
    ) as tmp:

        def _abs_img(m: re.Match[str]) -> str:
            alt, link = m.group(1), m.group(2)
            target = (md_path.parent / link).resolve()
            return f"![{alt}]({target.as_posix()})"

        safe = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _abs_img, safe)
        tmp.write(safe)
        tmp_path = Path(tmp.name)
    try:
        cmd = [
            "pandoc",
            str(tmp_path),
            "-o",
            str(pdf_path),
            f"--pdf-engine={engine}",
            "-V",
            "geometry:margin=0.8in",
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    finally:
        tmp_path.unlink(missing_ok=True)
    return pdf_path
