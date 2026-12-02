#!/usr/bin/env python3
"""One plain-language figure of a year's resolution building blocks (light; no recompute).

    uv run python scripts/draw_plain_hinge_figure.py --year 1780

Reads output/formula_hinge_sequence_<year>.xlsx (written by prove_hinge_graph.py --stem).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from formulation.hinge_graph_draw import render_plain_overview


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--year", type=int, default=1780)
    p.add_argument("--out-dir", type=Path, default=Path("output"))
    p.add_argument("--n-min", type=int, default=30)
    args = p.parse_args(argv)

    stem = f"formula_hinge_sequence_{args.year}"
    xlsx = args.out_dir / f"{stem}.xlsx"
    x = pd.ExcelFile(xlsx)
    nodes = pd.read_excel(x, "nodes").to_dict("records")
    edges = pd.read_excel(x, "edges").to_dict("records")
    n_total = int(pd.read_excel(x, "cover")["n_resolutions"].iloc[0])
    written = render_plain_overview(
        edges, nodes, year=args.year, n_total=n_total, out_stem=args.out_dir / f"{stem}-plain", n_min=args.n_min
    )
    for fmt, path in written.items():
        print(f"wrote {fmt} → {path}")


if __name__ == "__main__":
    main()
