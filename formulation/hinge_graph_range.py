"""Multi-year hinge-graph compare from year-tagged report tables.

Expects ``output/formula_hinge_sequence_<year>-report-tables.xlsx``
(written by ``prove_hinge_graph.py --report``). Does not recompute years.
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import pandas as pd

DEFAULT_STEM_PREFIX = "formula_hinge_sequence"


def tables_path(year: int, *, out_dir: Path, stem_prefix: str = DEFAULT_STEM_PREFIX) -> Path:
    return Path(out_dir) / f"{stem_prefix}_{year}-report-tables.xlsx"


def load_year_tables(
    year: int,
    *,
    out_dir: Path = Path("output"),
    stem_prefix: str = DEFAULT_STEM_PREFIX,
) -> dict[str, pd.DataFrame]:
    path = tables_path(year, out_dir=out_dir, stem_prefix=stem_prefix)
    if not path.is_file():
        raise FileNotFoundError(
            f"missing {path}; run: "
            f"uv run python scripts/prove_hinge_graph.py --year {year} "
            f"--stem {stem_prefix}_{year} --report --no-canonical"
        )
    xl = pd.ExcelFile(path)
    return {name: pd.read_excel(path, sheet_name=name) for name in xl.sheet_names}


def _cover_row(year: int, cover: pd.DataFrame) -> dict[str, Any]:
    by = {str(r["band"]): r for _, r in cover.iterrows()}
    def frac(band: str) -> float | None:
        row = by.get(band)
        if row is None:
            return None
        v = row.get("fraction")
        return float(v) if v is not None and pd.notna(v) else None

    return {
        "year": year,
        "frac_hits_0": frac("0 hits"),
        "frac_hits_1": frac("1 hit"),
        "frac_hits_ge2": frac("≥2 hits") or frac(">=2 hits"),
        "frac_path_in_dag": frac("path in DAG"),
    }


def _seam_shares(year: int, seam: pd.DataFrame, targets: tuple[str, ...]) -> dict[str, Any]:
    row: dict[str, Any] = {"year": year}
    if seam is None or seam.empty:
        for t in targets:
            row[f"y_{t}"] = None
            row[f"p_{t}"] = None
        return row
    by = {str(r["to_id"]): r for _, r in seam.iterrows()}
    for t in targets:
        r = by.get(t)
        row[f"y_{t}"] = float(r["pct_of_year"]) if r is not None and pd.notna(r.get("pct_of_year")) else 0.0
        row[f"p_{t}"] = float(r["p"]) if r is not None and pd.notna(r.get("p")) else None
    return row


def build_compare_frames(
    years: list[int],
    *,
    out_dir: Path = Path("output"),
    stem_prefix: str = DEFAULT_STEM_PREFIX,
) -> tuple[dict[str, pd.DataFrame], list[str]]:
    """Return compare frames + warnings (e.g. duplicate tables across years)."""
    warnings: list[str] = []
    loaded: dict[int, dict[str, pd.DataFrame]] = {}
    fingerprints: dict[str, list[int]] = {}
    for y in years:
        tabs = load_year_tables(y, out_dir=out_dir, stem_prefix=stem_prefix)
        loaded[y] = tabs
        # fingerprint seam to catch copy-paste stem mistakes
        seam = tabs.get("seam_waar_op")
        if seam is not None and not seam.empty:
            fp = "|".join(
                f"{r.to_id}:{int(r.n)}" for r in seam.sort_values("n", ascending=False).itertuples()
            )
            fingerprints.setdefault(fp, []).append(y)
    for fp, ys in fingerprints.items():
        if len(ys) > 1:
            warnings.append(
                f"identical seam_waar_op tables for years {ys} — "
                "likely a bad stem overwrite; re-run prove for those years"
            )

    cover_rows = [_cover_row(y, loaded[y]["cover"]) for y in years]
    seam_targets = ("goedgevonden", "geen_resolutie", "END", "in_handen", "decision_positive")
    seam_rows = [
        _seam_shares(y, loaded[y].get("seam_waar_op", pd.DataFrame()), seam_targets)
        for y in years
    ]

    after_long: list[dict[str, Any]] = []
    for y in years:
        after = loaded[y].get("after_goedgevonden", pd.DataFrame())
        if after is None or after.empty:
            continue
        for r in after.itertuples(index=False):
            after_long.append(
                {
                    "year": y,
                    "to_id": str(r.to_id),
                    "n": int(r.n),
                    "p": float(r.p) if pd.notna(r.p) else None,
                    "pct_of_year": float(r.pct_of_year) if pd.notna(r.pct_of_year) else None,
                    "pct_of_src": float(r.pct_of_src) if pd.notna(r.pct_of_src) else None,
                }
            )

    pol_long: list[dict[str, Any]] = []
    for y in years:
        pol = loaded[y].get("polarity", pd.DataFrame())
        if pol is None or pol.empty:
            continue
        for r in pol.itertuples(index=False):
            pol_long.append(
                {
                    "year": y,
                    "bucket": str(r.bucket),
                    "n": int(r.n),
                    "pct_of_waar_op": float(r.pct_of_waar_op)
                    if pd.notna(r.pct_of_waar_op)
                    else None,
                    "pct_of_year": float(r.pct_of_year) if pd.notna(r.pct_of_year) else None,
                }
            )

    frames = {
        "cover_by_year": pd.DataFrame(cover_rows),
        "seam_by_year": pd.DataFrame(seam_rows),
        "after_goedgevonden_long": pd.DataFrame(after_long),
        "polarity_long": pd.DataFrame(pol_long),
    }
    return frames, warnings


def render_range_charts(
    frames: dict[str, pd.DataFrame],
    out_stem: Path,
) -> dict[str, Path]:
    import matplotlib.pyplot as plt

    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}

    cover = frames["cover_by_year"].sort_values("year")
    if not cover.empty:
        fig, ax = plt.subplots(figsize=(7.5, 4))
        for col, label in (
            ("frac_path_in_dag", "path in DAG"),
            ("frac_hits_0", "0 hits"),
            ("frac_hits_1", "1 hit"),
        ):
            if col in cover.columns:
                ax.plot(cover["year"], cover[col], marker="o", label=label)
        ax.set_ylabel("fraction of year")
        ax.set_xlabel("year")
        ax.set_title("Cover across years")
        ax.legend()
        ax.set_ylim(0, 1.05)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        p = out_stem.parent / f"{out_stem.name}-cover.png"
        fig.savefig(p, dpi=140, bbox_inches="tight")
        fig.savefig(p.with_suffix(".pdf"), bbox_inches="tight")
        plt.close(fig)
        written["cover_png"] = p

    seam = frames["seam_by_year"].sort_values("year")
    ycols = [c for c in seam.columns if c.startswith("y_")]
    if not seam.empty and ycols:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        bottom = None
        colors = {
            "y_goedgevonden": "#2471A3",
            "y_geen_resolutie": "#C0392B",
            "y_END": "#7F8C8D",
            "y_in_handen": "#8E44AD",
            "y_decision_positive": "#7D3C98",
        }
        years = seam["year"].tolist()
        for col in ycols:
            vals = seam[col].fillna(0.0).tolist()
            label = col[2:]
            ax.bar(
                years,
                vals,
                bottom=bottom,
                label=label,
                color=colors.get(col, "#5D6D7E"),
                width=8,
            )
            bottom = vals if bottom is None else [a + b for a, b in zip(bottom, vals, strict=True)]
        ax.set_ylabel("share of year (stacked)")
        ax.set_xlabel("year")
        ax.set_title("Decide seam outflows (waar_op →)")
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        p = out_stem.parent / f"{out_stem.name}-seam.png"
        fig.savefig(p, dpi=140, bbox_inches="tight")
        fig.savefig(p.with_suffix(".pdf"), bbox_inches="tight")
        plt.close(fig)
        written["seam_png"] = p

    after = frames["after_goedgevonden_long"]
    if not after.empty:
        # top destinations by mean year share
        top = (
            after.groupby("to_id", as_index=False)["pct_of_year"]
            .mean()
            .sort_values("pct_of_year", ascending=False)
            .head(6)["to_id"]
            .tolist()
        )
        pivot = (
            after[after["to_id"].isin(top)]
            .pivot_table(index="year", columns="to_id", values="pct_of_year", aggfunc="sum")
            .fillna(0.0)
            .sort_index()
        )
        fig, ax = plt.subplots(figsize=(8, 4.5))
        pivot.plot(ax=ax, marker="o")
        ax.set_ylabel("share of year")
        ax.set_xlabel("year")
        ax.set_title("After goedgevonden arms (top by mean y)")
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        p = out_stem.parent / f"{out_stem.name}-after.png"
        fig.savefig(p, dpi=140, bbox_inches="tight")
        fig.savefig(p.with_suffix(".pdf"), bbox_inches="tight")
        plt.close(fig)
        written["after_png"] = p

    return written


def write_compare_xlsx(path: Path, frames: dict[str, pd.DataFrame]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, df in frames.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)
    return path


def write_compare_html(
    path: Path,
    *,
    years: list[int],
    frames: dict[str, pd.DataFrame],
    figure_paths: dict[str, Path],
    warnings: list[str],
) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    def _tbl(df: pd.DataFrame) -> str:
        if df.empty:
            return "<p><em>empty</em></p>"
        return df.to_html(index=False, float_format=lambda x: f"{x:.3f}", border=0, classes="df")

    def _fig(key: str, caption: str) -> str:
        p = figure_paths.get(key)
        if p is None or not Path(p).is_file():
            return ""
        return (
            f'<figure><img src="{html.escape(Path(p).name)}" alt="{html.escape(caption)}"/>'
            f"<figcaption>{html.escape(caption)}</figcaption></figure>"
        )

    warn_html = ""
    if warnings:
        items = "".join(f"<li>{html.escape(w)}</li>" for w in warnings)
        warn_html = f'<div class="warn"><strong>Warnings</strong><ul>{items}</ul></div>'

    yr = ",".join(str(y) for y in years)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hinge graph range {html.escape(yr)}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; max-width: 1100px; color: #222; }}
  table.df {{ border-collapse: collapse; margin: 0.8rem 0 1.5rem; font-size: 0.9rem; }}
  table.df th, table.df td {{ border: 1px solid #ccc; padding: 0.35rem 0.6rem; }}
  table.df th {{ background: #f4f4f4; }}
  table.df td:nth-child(n+2) {{ text-align: right; font-variant-numeric: tabular-nums; }}
  img {{ max-width: 100%; height: auto; border: 1px solid #ddd; }}
  .warn {{ background: #fff6e5; border: 1px solid #e6c87a; padding: 0.8rem 1rem; margin: 1rem 0; }}
  .note {{ color: #555; }}
  code {{ font-size: 0.9em; }}
</style>
</head>
<body>
<h1>Hinge composition — year range</h1>
<p>Years: <code>{html.escape(yr)}</code>. Built from year-tagged <code>*-report-tables.xlsx</code>
(no year recompute).</p>
{warn_html}
<h2>Cover</h2>
{_fig("cover_png", "Cover across years")}
{_tbl(frames["cover_by_year"])}
<h2>Decide seam (waar_op →)</h2>
<p class="note">Stacked bars = share of year (<code>pct_of_year</code>).</p>
{_fig("seam_png", "Seam outflows")}
{_tbl(frames["seam_by_year"])}
<h2>After goedgevonden</h2>
{_fig("after_png", "After arms")}
{_tbl(frames["after_goedgevonden_long"])}
<h2>Polarity</h2>
{_tbl(frames["polarity_long"])}
<h2>Rebuild years (heavy)</h2>
<pre>for y in {' '.join(str(y) for y in years)}; do
  uv run python scripts/prove_hinge_graph.py --year $y \\
    --stem formula_hinge_sequence_$y --report --no-canonical
done
uv run python scripts/prove_hinge_graph_range.py --years {yr}
</pre>
</body>
</html>
"""
    path.write_text(doc, encoding="utf-8")
    return path
