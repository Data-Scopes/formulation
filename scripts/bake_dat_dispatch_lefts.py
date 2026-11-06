#!/usr/bin/env python3
"""STEPT_decision_i: bake dat-dispatch + bare after-slot lefts.

    uv run pytest tests/test_spine_slot_soup.py \\
        tests/test_bake_after_slot_lefts.py \\
        tests/test_bake_dat_dispatch_lefts.py tests/test_after_decision.py -q
    uv run python scripts/bake_dat_dispatch_lefts.py
    uv run python scripts/prove_spine_slot_soup.py --fixture-only
    uv run python -m data_io.check
    # year remask re-cliff (user runs):
    # uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
"""

from __future__ import annotations

import argparse
import json
import sys

from formulation.bake_dat_dispatch_lefts import (
    STEP_ID,
    bake_dat_dispatch_lefts_into_candidates,
    bake_gates,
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
    rows = bake_dat_dispatch_lefts_into_candidates(base)
    gates = bake_gates(rows)
    n_pass = sum(1 for g in gates if g["pass"])
    print(f"{STEP_ID} bake dat-dispatch + bare extras")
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
    print(f"wrote opener_candidates (+ dat-dispatch lefts); n={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
