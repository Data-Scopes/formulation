#!/usr/bin/env python3
"""STEPT_decision_a: decision-start cue locate + dual-arm cliff (fixture-first).

    uv run pytest tests/test_decision_start.py -q
    uv run python scripts/prove_decision_start.py --fixture-only
    uv run python -m data_io.check
    # optional capped year smoke (user runs):
    # uv run python scripts/prove_decision_start.py --year 1780 --cap 400
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from typing import Any

from data_io import load, save_semi_structured
from formulation.decision_start import (
    ARMS,
    DEFAULT_DECISION_FORMULA_TOKENS,
    DEFAULT_DECISION_WINDOW_TOKENS,
    LOGICAL_NAME,
    METRICS_NAME,
    STEP_ID,
    cue_scope_arm,
    decision_arm_metrics,
    decision_window,
    fixture_scenario_gates,
    load_fixture_windows,
    prepare_window_row,
    run_decision_arms,
)
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
)
from formulation.phrases_5gram_profile import normalize_phrase


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Run fixture dual-arm prove; print gates; do not write",
    )
    p.add_argument(
        "--year",
        type=int,
        default=None,
        help="Optional decision-window smoke from resolutions_flat year",
    )
    p.add_argument(
        "--cap",
        type=int,
        default=400,
        help="Max windows per arm for --year smoke (default 400)",
    )
    p.add_argument(
        "--n-tokens",
        type=int,
        default=DEFAULT_DECISION_WINDOW_TOKENS,
        help=f"Decision window token length (default {DEFAULT_DECISION_WINDOW_TOKENS})",
    )
    p.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
    )
    p.add_argument(
        "--formula-tokens",
        type=int,
        default=DEFAULT_DECISION_FORMULA_TOKENS,
        help=(
            "Tokens in clustering key "
            f"(default {DEFAULT_DECISION_FORMULA_TOKENS}; keep geen resolutie)"
        ),
    )
    p.add_argument("--min-rel-gap", type=float, default=DEFAULT_MIN_REL_GAP)
    p.add_argument("--min-keep", type=int, default=DEFAULT_MIN_KEEP)
    p.add_argument("--max-keep", type=int, default=DEFAULT_MAX_KEEP)
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _print_arm(arm: str, rows: list[dict[str, Any]]) -> None:
    kept = [r for r in rows if r.get("kept")]
    cut = rows[0]["cliff_cut_rank"] if rows else 0
    print(
        f"  {arm}: n_medoids={len(rows)} n_kept={len(kept)} "
        f"cliff_cut_rank={cut}"
    )
    for r in rows[:8]:
        flag = "KEEP" if r["kept"] else "park"
        print(
            f"    {flag:4} r{r['rank']:02d} freq={r['freq']:4} "
            f"gap={r['rel_gap_to_next']:.3f} size={r['cluster_size']} "
            f"| {str(r['medoid_norm'])[:60]}"
        )


def windows_from_year(year: int, *, cap: int, n_tokens: int) -> list[dict[str, Any]]:
    """Cue-scoped decision windows from resolutions_flat (lightweight smoke)."""
    df = load("resolutions_flat")
    if "year" in df.columns:
        slice_df = df.loc[df["year"] == year]
    else:
        slice_df = df
    for cand in ("resolutions_text", "text", "resolution_text"):
        if cand in slice_df.columns:
            text_col = cand
            break
    else:
        raise KeyError(
            "resolutions_flat needs a text column "
            f"(tried resolutions_text/text/resolution_text); got {list(slice_df.columns)}"
        )

    counts: dict[str, Counter[str]] = {arm: Counter() for arm in ARMS}
    examples: dict[str, dict[str, str]] = {arm: {} for arm in ARMS}
    for raw in slice_df[text_col].astype(str):
        arm = cue_scope_arm(raw)
        if arm is None:
            continue
        head = decision_window(raw, n_tokens=n_tokens)
        if not head:
            continue
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if sum(counts[arm].values()) >= cap and norm not in counts[arm]:
            continue
        counts[arm][norm] += 1
        examples[arm].setdefault(norm, head)
        if all(sum(c.values()) >= cap for c in counts.values()):
            break

    rows: list[dict[str, Any]] = []
    for arm in ARMS:
        for i, (norm, freq) in enumerate(counts[arm].most_common()):
            if sum(1 for r in rows if r["arm"] == arm) >= cap:
                break
            rows.append(
                prepare_window_row(
                    window_id=f"{arm}_{i:04d}",
                    arm=arm,
                    window_text=examples[arm].get(norm, norm),
                    freq=int(freq),
                    source=f"resolutions_flat:{year}",
                )
            )
    return rows


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.fixture_only:
        windows = load_fixture_windows()
        by_arm = run_decision_arms(
            windows,
            distance_threshold=args.distance_threshold,
            formula_tokens=args.formula_tokens,
            min_keep=args.min_keep,
            max_keep=args.max_keep,
            min_rel_gap=args.min_rel_gap,
        )
        print(
            f"{STEP_ID} fixture dual-arm prove "
            f"(dist_thr={args.distance_threshold} "
            f"formula_tokens={args.formula_tokens} "
            f"min_rel_gap={args.min_rel_gap})"
        )
        for arm in ARMS:
            _print_arm(arm, by_arm[arm])
        gates = fixture_scenario_gates(by_arm)
        n_pass = sum(1 for g in gates if g["pass"])
        for g in gates:
            status = "PASS" if g["pass"] else "FAIL"
            print(f"  [{status}] {g['scenario']}: {g['gate']}")
            print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
        print(f"gates {n_pass}/{len(gates)}")
        if n_pass != len(gates):
            return 1
        if not args.no_write:
            metrics = decision_arm_metrics(
                by_arm, windows, distance_threshold=args.distance_threshold
            )
            all_rows: list[dict[str, Any]] = []
            for arm in ARMS:
                all_rows.extend(by_arm[arm])
            save_semi_structured(
                metrics,
                logical_name=METRICS_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_a fixture decision-start cliff metrics "
                    "(decide / null)"
                ),
            )
            save_semi_structured(
                all_rows,
                logical_name=LOGICAL_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_a fixture decision-start medoids; "
                    "human_steer blank"
                ),
            )
            print(
                f"wrote {METRICS_NAME} + {LOGICAL_NAME} "
                f"({len(all_rows)} medoid rows)"
            )
        return 0

    if args.year is None:
        print(
            f"{STEP_ID}: pass --fixture-only or --year YYYY",
            file=sys.stderr,
        )
        return 1

    windows = windows_from_year(
        args.year, cap=args.cap, n_tokens=args.n_tokens
    )
    if not windows:
        print(f"{STEP_ID}: no cue-scoped decision windows", file=sys.stderr)
        return 1

    by_arm = run_decision_arms(
        windows,
        distance_threshold=args.distance_threshold,
        formula_tokens=args.formula_tokens,
        min_keep=args.min_keep,
        max_keep=args.max_keep,
        min_rel_gap=args.min_rel_gap,
    )
    print(f"{STEP_ID} year={args.year} cap={args.cap}")
    for arm in ARMS:
        _print_arm(arm, by_arm[arm])

    metrics = decision_arm_metrics(
        by_arm, windows, distance_threshold=args.distance_threshold
    )
    all_rows: list[dict[str, Any]] = []
    for arm in ARMS:
        all_rows.extend(by_arm[arm])

    if args.no_write:
        return 0

    save_semi_structured(
        metrics,
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            "STEPT_decision_a decision-start cliff-medoid metrics "
            "(decide / null arms)"
        ),
    )
    save_semi_structured(
        all_rows,
        logical_name=LOGICAL_NAME,
        script=__file__,
        description=(
            "STEPT_decision_a decision-start medoids + cliff kept; "
            "human_steer blank"
        ),
    )
    print(f"wrote {METRICS_NAME} + {LOGICAL_NAME} ({len(all_rows)} medoid rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
