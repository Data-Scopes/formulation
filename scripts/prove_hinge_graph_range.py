#!/usr/bin/env python3
"""Compare hinge-graph report tables across years (light; no year recompute).

    # after per-year reports exist:
    uv run python scripts/prove_hinge_graph_range.py --years 1720,1750,1780

    # build each year first (heavy; user terminal):
    for y in 1720 1750 1780; do
      uv run python scripts/prove_hinge_graph.py --year $y \\
        --stem formula_hinge_sequence_$y --report --no-canonical
    done
"""

from __future__ import annotations

import argparse
from pathlib import Path

from formulation.hinge_graph_range import (
    DEFAULT_STEM_PREFIX,
    build_compare_frames,
    render_range_charts,
    write_compare_html,
    write_compare_xlsx,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--years",
        type=str,
        required=True,
        help="Comma-separated years, e.g. 1720,1750,1780",
    )
    p.add_argument("--out-dir", type=Path, default=Path("output"))
    p.add_argument("--stem-prefix", type=str, default=DEFAULT_STEM_PREFIX)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    years = [int(x.strip()) for x in args.years.split(",") if x.strip()]
    if len(years) < 2:
        raise SystemExit("need at least two years")
    years = sorted(years)
    frames, warnings = build_compare_frames(
        years, out_dir=args.out_dir, stem_prefix=args.stem_prefix
    )
    for w in warnings:
        print("WARN:", w)

    lo, hi = years[0], years[-1]
    tag = f"{args.stem_prefix}_range-{lo}-{hi}"
    out_dir = Path(args.out_dir)
    charts = render_range_charts(frames, out_dir / f"{tag}-compare")
    for k, path in sorted(charts.items()):
        print(f"wrote {k} → {path}")
    xlsx = write_compare_xlsx(out_dir / f"{tag}-compare.xlsx", frames)
    print(f"wrote xlsx → {xlsx}")
    html = write_compare_html(
        out_dir / f"{tag}-compare.html",
        years=years,
        frames=frames,
        figure_paths=charts,
        warnings=warnings,
    )
    print(f"wrote html → {html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
