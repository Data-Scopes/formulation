#!/usr/bin/env python3
"""STEPT_graph_a: refresh classification_formula_nodes fixture from sibling repo.

    uv run python scripts/export_classification_peer_lexicon.py
    uv run python scripts/export_classification_peer_lexicon.py --write-scratch
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from data_io import save_semi_structured
from formulation.classification_peer_lexicon import (
    LOGICAL_NAME,
    extract_from_sibling_repo,
    validate_peer_rows,
    write_fixture,
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--classification-root",
        type=Path,
        default=None,
        help="Path to republic-classification checkout",
    )
    p.add_argument(
        "--write-scratch",
        action="store_true",
        help=f"Also save_semi_structured to {LOGICAL_NAME}",
    )
    p.add_argument("--fixture-only", action="store_true", help="Alias: write fixture only")
    args = p.parse_args(argv)

    try:
        rows = extract_from_sibling_repo(args.classification_root)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 1
    problems = validate_peer_rows(rows)
    if problems:
        for x in problems:
            print(f"FAIL: {x}", file=sys.stderr)
        return 1
    path = write_fixture(rows)
    print(f"wrote fixture n={len(rows)} → {path}")
    mapped = sum(1 for r in rows if r.get("mapping_status") == "mapped")
    print(f"mapped={mapped} unmapped={len(rows) - mapped}")
    if args.write_scratch and not args.fixture_only:
        save_semi_structured(
            rows,
            logical_name=LOGICAL_NAME,
            script=__file__,
        )
        print(f"wrote scratch {LOGICAL_NAME}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
