#!/usr/bin/env python3
"""STEPT_decision_f: bake mid + after spine lefts; remask; re-cliff fixtures.

    uv run pytest tests/test_mid_band.py tests/test_after_decision.py \\
        tests/test_bake_spine_lefts.py -q
    uv run python scripts/bake_spine_lefts.py
    uv run python scripts/prove_mid_band.py --fixture-only
    uv run python scripts/prove_after_decision.py --fixture-only
    uv run python -m data_io.check
    # year remask re-cliff (user runs):
    # uv run python scripts/prove_mid_band.py --year 1780 --cap 400
    # uv run python scripts/prove_after_decision.py --year 1780 --cap 400
"""

from __future__ import annotations

import argparse
import json
import sys

from formulation.bake_spine_lefts import (
    STEP_ID,
    bake_gates,
    bake_spine_lefts_into_candidates,
    save_baked,
)
from formulation.opener_candidates import load_candidates


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Bake into fixture-loaded rows; print gates; do not write",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    base = load_candidates(from_fixture=args.fixture_only)
    rows = bake_spine_lefts_into_candidates(base)
    gates = bake_gates(rows)
    n_pass = sum(1 for g in gates if g["pass"])
    print(f"{STEP_ID} bake mid+after spine lefts")
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    print(f"gates {n_pass}/{len(gates)}")
    if n_pass != len(gates):
        return 1
    if args.fixture_only or args.no_write:
        return 0
    save_baked(rows, script=__file__)
    print(f"wrote opener_candidates (+ spine lefts); n={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
