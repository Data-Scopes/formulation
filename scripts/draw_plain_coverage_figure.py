#!/usr/bin/env python3
"""One plain-language figure: how much of each year the 1780-built phrase set still recognises.

    uv run python scripts/draw_plain_coverage_figure.py --years 1780,1750,1720,1680,1637

Light: reads output/formula_hinge_sequence_<year>.xlsx (cover + edges sheets); no recompute.
Left: per-year split of resolutions (whole route / one phrase / nothing recognised).
Right: per-hinge share by year, so you can see which phrases fade going back in time.
"""

from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from formulation.hinge_graph_draw import PLAIN_COLUMNS, PLAIN_LABELS, _plain_band, plain_node_counts

TEXT = "#191919"
TEXT_2 = "#666666"
BANDS = (
    # column, label, colour
    ("n_path_in_dag", "Whole route recognised", "#1757ac"),
    ("n_hits_1", "Only one phrase recognised", "#84b9f3"),
    ("n_hits_0", "Nothing recognised", "#f47230"),
)
SEQ = LinearSegmentedColormap.from_list(
    "blue", ["#ffffff", "#cce3fd", "#9dc8f7", "#519ced", "#2370cd", "#0e3d7e"]
)
PRINT_YEAR = 1705
COLUMN_TITLE = {band: title for band, title, *_ in PLAIN_COLUMNS}

CAPTION = (
    "The phrase set was built on the resolutions of 1780. This figure shows how well it still "
    "recognises the resolutions of earlier years. Left: each bar is one year, split into "
    "resolutions where a whole route of phrases was recognised from start to finish, resolutions "
    "where only one phrase was found, and resolutions where none was found; numbers are the share "
    "of that year's resolutions, with the number of resolutions in brackets. Right: each row is "
    "one hinge (a phrase where a resolution turns), each column a year; the darker the cell, the "
    "more often the phrase occurs, as a share of that year's resolutions (a dash: not found). "
    "Read in time order, about four in five resolutions are recognised in 1637 and 1680, nine in "
    "ten in 1720, and nearly all from 1750 on. One phrase can occur more than once in a resolution, so a "
    "cell can in principle pass 100%. The thick line marks 1705: before it the resolutions are handwritten "
    "and read by handwriting recognition, from then on they are printed. Earlier formulas are often the same "
    "formulas in other words or older spelling, and handwritten volumes have more transcription errors, so a "
    "lower share means the 1780 wording was not found, not that the formula was absent. The 1780 phrase set is "
    "itself not yet complete, and very common phrases such as 'goedgevonden' say little about which kind of "
    "resolution it is."
)


def load_year(out_dir: Path, year: int) -> tuple[dict, dict[str, int]]:
    x = pd.ExcelFile(out_dir / f"formula_hinge_sequence_{year}.xlsx")
    cover = pd.read_excel(x, "cover").iloc[0].to_dict()
    counts = plain_node_counts(pd.read_excel(x, "edges").to_dict("records"))
    return cover, counts


def hinge_rows(nodes: list[dict]) -> list[str]:
    order = {band: i for i, (band, *_r) in enumerate(PLAIN_COLUMNS)}
    hinges = [str(r["node_id"]) for r in nodes if str(r.get("role")) == "hinge"]
    return sorted(hinges, key=lambda h: (order.get(_plain_band(h), 99), list(PLAIN_LABELS).index(h)))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--years", default="1637,1680,1720,1750,1780")
    p.add_argument("--out-dir", type=Path, default=Path("output"))
    args = p.parse_args(argv)
    years = sorted(int(y) for y in args.years.split(","))  # chronological
    data = {y: load_year(args.out_dir, y) for y in years}
    nodes = pd.read_excel(args.out_dir / f"formula_hinge_sequence_{years[-1]}.xlsx", "nodes").to_dict("records")
    rows = hinge_rows(nodes)

    plt.rcParams.update({"font.family": "Helvetica", "font.size": 10, "text.color": TEXT})
    fig = plt.figure(figsize=(16, 11.5))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1], height_ratios=[1, 0.16], wspace=0.62, hspace=0.12,
                          left=0.115, right=0.9, top=0.83, bottom=0.03)
    fig.text(0.03, 0.955, "The further back in time, the less the 1780 wording is found", fontsize=19, weight="bold")
    fig.text(0.03, 0.925, f"Phrase set built on {years[-1]}, applied to {', '.join(map(str, years))}", fontsize=12, color=TEXT_2)

    n_hand = sum(1 for y in years if y < PRINT_YEAR)  # handwritten (HTR) before print

    # --- left: one stacked bar per year -------------------------------------------------
    ax = fig.add_subplot(gs[0, 0])
    ypos = list(range(len(years)))[::-1]  # first year on top
    for y, yp in zip(years, ypos):
        cover, _ = data[y]
        n = int(cover["n_resolutions"])
        left = 0.0
        small: list[str] = []
        for col, label, colour in BANDS:
            k = int(cover[col])
            w = 100.0 * k / n
            ax.barh(yp, w, left=left, height=0.62, color=colour, edgecolor="white", linewidth=2)
            if w >= 6:
                txt_col = "white" if colour != "#84b9f3" else TEXT
                ax.text(left + w / 2, yp, f"{w:.0f}%\n({k:,})", ha="center", va="center", fontsize=9.5, color=txt_col)
            else:
                small.append(f"{label.lower()}: {w:.1f}% ({k:,})")
            left += w
        if small:
            ax.text(100, yp - 0.36, "  ·  ".join(small), ha="right", va="top", fontsize=8.5, color=TEXT_2)
        ax.text(-2, yp + 0.08, f"{y}", ha="right", va="center", fontsize=13, weight="bold")
        ax.text(-2, yp - 0.2, f"{n:,} resolutions", ha="right", va="center", fontsize=8.5, color=TEXT_2)
    if 0 < n_hand < len(years):
        yline = len(years) - n_hand - 0.5
        ax.axhline(yline, color=TEXT, linewidth=2.2, xmin=-0.02, clip_on=False)
        ax.text(100, yline + 0.04, "handwritten above · printed from 1705 below", ha="right", va="bottom",
                fontsize=9, color=TEXT, weight="bold")
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.75, len(years) - 0.25)
    ax.set_yticks([])
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], color=TEXT_2)
    ax.xaxis.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.set_title("How many resolutions are recognised", loc="left", fontsize=13, weight="bold", pad=34)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in BANDS]
    ax.legend(handles, [l for _, l, _ in BANDS], loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3,
              frameon=False, fontsize=9.5, handlelength=1.2, columnspacing=1.4)
    ax.annotate("later years", xy=(-23, -0.45), xytext=(-23, len(years) - 0.8), xycoords="data",
                arrowprops={"arrowstyle": "->", "color": TEXT_2}, rotation=90, ha="center", va="top",
                fontsize=9, color=TEXT_2, annotation_clip=False)

    # --- right: hinge × year share ----------------------------------------------------------
    hx = fig.add_subplot(gs[0, 1])
    mat = [[100.0 * data[y][1].get(h, 0) / int(data[y][0]["n_resolutions"]) for y in years] for h in rows]
    hx.imshow(mat, cmap=SEQ, vmin=0, vmax=100, aspect="auto")
    for i, h in enumerate(rows):
        for j, y in enumerate(years):
            k = data[y][1].get(h, 0)
            v = mat[i][j]
            if k == 0:
                s = "–"
            else:
                s = f"{v:.0f}%" if v >= 1 else f"{v:.1f}%"
                s += f"\n({k:,})"
            hx.text(j, i, s, ha="center", va="center", fontsize=7.5, color="white" if v >= 55 else TEXT)
    labels = []
    for h in rows:
        name, dutch = PLAIN_LABELS[h]
        labels.append(f"{name}\n{dutch}")
    hx.set_yticks(range(len(rows)), labels, fontsize=8.8, linespacing=1.25)
    hx.set_xticks(range(len(years)), [str(y) for y in years], fontsize=11, weight="bold")
    hx.xaxis.tick_top()
    hx.tick_params(length=0, pad=8)
    for sp in hx.spines.values():
        sp.set_visible(False)
    hx.set_xticks([j + 0.5 for j in range(len(years) - 1)], minor=True)
    hx.set_yticks([i + 0.5 for i in range(len(rows) - 1)], minor=True)
    hx.grid(which="minor", color="white", linewidth=2)
    # column-group brackets (how it opens / about / decision / follows)
    prev = None
    for i, h in enumerate(rows):
        band = _plain_band(h)
        if band != prev:
            if i:
                hx.axhline(i - 0.5, color=TEXT_2, linewidth=1.2)
            hx.text(len(years) - 0.4, i - 0.45, COLUMN_TITLE.get(band, ""), fontsize=8.5, color=TEXT_2,
                    style="italic", va="top", ha="left", clip_on=False)
            prev = band
    hx.set_title("How often each hinge's 1780 wording is found", loc="left", fontsize=13, weight="bold", pad=34)
    if 0 < n_hand < len(years):
        hx.axvline(n_hand - 0.5, color=TEXT, linewidth=2.2)
        hx.text(n_hand - 0.5, len(rows) - 0.35, "printed from 1705", ha="left", va="top", fontsize=9, color=TEXT,
                weight="bold", clip_on=False)
        hx.text(n_hand - 0.5, len(rows) - 0.35, "handwritten  ", ha="right", va="top", fontsize=9, color=TEXT,
                weight="bold", clip_on=False)

    # --- caption ------------------------------------------------------------------------------
    cap = fig.add_subplot(gs[1, :])
    cap.axis("off")
    cap.text(0, 1, "\n".join(textwrap.wrap(CAPTION, 205)), va="top", ha="left", fontsize=10, color=TEXT, linespacing=1.5)

    stem = args.out_dir / f"formula_hinge_sequence_coverage-{years[0]}-{years[-1]}-plain"
    for ext in ("png", "pdf", "svg"):
        fig.savefig(f"{stem}.{ext}", dpi=150 if ext == "png" else None, facecolor="white")
        print(f"wrote {ext} → {stem}.{ext}")


if __name__ == "__main__":
    main()
