#!/usr/bin/env python3
"""STEPT_decision_b: measure keep-1 decide/null chains vs formula_documents flags.

    uv run pytest tests/test_decision_start_measure.py -q
    uv run python scripts/eval_decision_start_measure.py --fixture-only
    # year measure (user runs; joins flags ~97% on 1780 sample):
    # uv run python scripts/eval_decision_start_measure.py --year 1780
    uv run python -m data_io.check
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from data_io import save_semi_structured
from formulation.decision_start_measure import (
    LOGICAL_SCORES,
    METRICS_NAME,
    STEP_ID,
    fixture_smoke_frame,
    measure_year,
    summarize_year_frame,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Synthetic smoke; write metrics/scores from fixture",
    )
    p.add_argument(
        "--year",
        type=int,
        default=None,
        help="Score resolutions_flat year + join formula_documents flags",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _print_metrics(m: dict[str, Any]) -> None:
    print(f"{STEP_ID} year={m.get('year', 'fixture')}")
    print(
        f"  joined={m.get('n_joined')} decide={m.get('n_decide_chain')} "
        f"null={m.get('n_null_chain')} both={m.get('n_both_chains')}"
    )
    print(
        f"  recall_decide|goed_flag={m.get('recall_decide_vs_goedgevonden_flag')} "
        f"recall_null|geen_flag={m.get('recall_null_vs_geen_flag')}"
    )
    print(
        f"  precision_decide|flag={m.get('precision_decide_vs_goedgevonden_flag')} "
        f"precision_null|flag={m.get('precision_null_vs_geen_flag')}"
    )
    print(
        f"  share_flag_with_chain={m.get('share_goed_flag_with_chain')} "
        f"bare_only={m.get('share_goed_flag_bare_only')}"
    )
    if m.get("transition_counts"):
        print(f"  transition_counts={m['transition_counts']}")
    gates = m.get("gates") or {}
    for k, v in gates.items():
        print(f"  [{'PASS' if v else 'FAIL'}] {k}")
    print(f"  pass_all_soft_gates={m.get('pass_all_soft_gates')}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.fixture_only:
        frame = fixture_smoke_frame()
        metrics = summarize_year_frame(frame)
        metrics["year"] = None
        metrics["source"] = "fixture"
        _print_metrics(metrics)
        if not args.no_write:
            rows = frame.drop(
                columns=["resolutions_text"], errors="ignore"
            ).to_dict(orient="records")
            for r in rows:
                r["step"] = STEP_ID
            save_semi_structured(
                [metrics],
                logical_name=METRICS_NAME,
                script=__file__,
                description="STEPT_decision_b fixture decision-start measure metrics",
            )
            save_semi_structured(
                rows,
                logical_name=LOGICAL_SCORES,
                script=__file__,
                description="STEPT_decision_b fixture decision-start measure scores",
            )
            print(f"wrote {METRICS_NAME} + {LOGICAL_SCORES}")
        return 0 if metrics.get("pass_all_soft_gates") else 1

    if args.year is None:
        print(
            f"{STEP_ID}: pass --fixture-only or --year YYYY",
            file=sys.stderr,
        )
        return 1

    scores, metrics = measure_year(args.year)
    _print_metrics(metrics)
    if args.no_write:
        return 0

    save_semi_structured(
        [metrics],
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            f"STEPT_decision_b year={args.year} decide/null chain "
            "vs formula_documents flags"
        ),
    )
    # Cap score rows in JSONL via records (year can be large — still OK for 1780)
    save_semi_structured(
        scores.to_dict(orient="records"),
        logical_name=LOGICAL_SCORES,
        script=__file__,
        description=(
            f"STEPT_decision_b year={args.year} per-id chain/transition/flag scores"
        ),
    )
    print(
        f"wrote {METRICS_NAME} + {LOGICAL_SCORES} "
        f"({len(scores)} score rows)"
    )
    print(json.dumps({k: metrics[k] for k in ("gates", "pass_all_soft_gates")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
