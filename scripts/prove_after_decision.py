#!/usr/bin/env python3
"""STEPT_decision_e: after-decision cue-bounded bubble-up inventory (fixture-first).

    uv run pytest tests/test_after_decision.py -q
    uv run python scripts/prove_after_decision.py --fixture-only
    uv run python -m data_io.check
    # optional capped year smoke (user runs):
    # uv run python scripts/prove_after_decision.py --year 1780 --cap 400
    # human skim (jsonl is not for reading):
    # uv run python scripts/prove_after_decision.py --skim-only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from data_io import load, resolve, save_semi_structured
from formulation.after_decision import (
    ARMS,
    DEFAULT_AFTER_FORMULA_TOKENS,
    DEFAULT_AFTER_WINDOW_TOKENS,
    LOGICAL_NAME,
    METRICS_NAME,
    SKIM_XLSX_NAME,
    STEP_ID,
    after_decision_metrics,
    after_decision_window,
    fixture_scenario_gates,
    load_fixture_windows,
    prepare_window_row,
    run_after_decision_arms,
    write_after_decision_skim_xlsx,
)
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
)
from formulation.phrases_5gram_profile import normalize_phrase

_VERSTAAN_RE = re.compile(
    r"(?i)\bgoe[dt]gevonden\s+en(?:de)?\s+verstaan\b"
)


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
        help="Optional after-decision smoke from resolutions_flat year",
    )
    p.add_argument(
        "--cap",
        type=int,
        default=400,
        help="Max distinct norms per arm for --year smoke (default 400)",
    )
    p.add_argument(
        "--n-tokens",
        type=int,
        default=DEFAULT_AFTER_WINDOW_TOKENS,
        help=f"After window token length (default {DEFAULT_AFTER_WINDOW_TOKENS})",
    )
    p.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
    )
    p.add_argument(
        "--formula-tokens",
        type=int,
        default=DEFAULT_AFTER_FORMULA_TOKENS,
        help=f"Clustering key tokens (default {DEFAULT_AFTER_FORMULA_TOKENS})",
    )
    p.add_argument("--min-rel-gap", type=float, default=DEFAULT_MIN_REL_GAP)
    p.add_argument("--min-keep", type=int, default=DEFAULT_MIN_KEEP)
    p.add_argument("--max-keep", type=int, default=DEFAULT_MAX_KEEP)
    p.add_argument(
        "--skim-xlsx",
        action="store_true",
        help="Write after_decision_skim_xlsx from current medoid rows",
    )
    p.add_argument(
        "--skim-only",
        action="store_true",
        help="Only write skim xlsx from saved after_decision_medoids",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _flatten(by_arm: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for arm in ARMS:
        out.extend(by_arm.get(arm) or [])
    return out


def _write_skim(
    by_arm: dict[str, list[dict[str, Any]]],
    *,
    metrics: list[dict[str, Any]] | None = None,
) -> None:
    path = Path(resolve(SKIM_XLSX_NAME))
    write_after_decision_skim_xlsx(path, by_arm, metrics=metrics)
    n = sum(len(by_arm.get(a) or []) for a in ARMS)
    print(f"wrote {SKIM_XLSX_NAME} → {path} ({n} rows)")


def _print_arm(arm: str, rows: list[dict[str, Any]]) -> None:
    kept = [r for r in rows if r.get("kept")]
    cut = rows[0]["cliff_cut_rank"] if rows else 0
    print(
        f"  {arm}: n_medoids={len(rows)} n_kept={len(kept)} "
        f"cliff_cut_rank={cut}"
    )
    for r in rows[:10]:
        flag = "KEEP" if r["kept"] else "park"
        print(
            f"    {flag:4} r{r['rank']:02d} freq={r['freq']:4} "
            f"gap={r['rel_gap_to_next']:.3f} size={r['cluster_size']} "
            f"| {str(r['medoid_norm'])[:60]}"
        )


def _fixture_window_rows() -> list[dict[str, Any]]:
    return [w for w in load_fixture_windows() if "window_text" in w]


def windows_from_year(
    year: int, *, cap: int, n_tokens: int
) -> tuple[list[dict[str, Any]], int, int]:
    """Cue-bounded after windows from resolutions_flat (lightweight smoke)."""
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

    counts: dict[str, Counter[str]] = {a: Counter() for a in ARMS}
    examples: dict[str, dict[str, str]] = {a: {} for a in ARMS}
    n_no_transition = 0
    n_other = 0
    for raw in slice_df[text_col].astype(str):
        hit = after_decision_window(raw, n_tokens=n_tokens)
        if hit is None:
            if _VERSTAAN_RE.search(raw):
                n_other += 1
            else:
                n_no_transition += 1
            continue
        arm, head = hit
        if arm not in ARMS:
            n_other += 1
            continue
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        c = counts[arm]
        if sum(c.values()) >= cap and norm not in c:
            continue
        c[norm] += 1
        examples[arm].setdefault(norm, head)
        if sum(c.values()) >= cap and len(c) >= cap:
            # This arm is full; keep scanning other arm.
            if all(
                sum(counts[a].values()) >= cap and len(counts[a]) >= cap
                for a in ARMS
            ):
                break

    rows: list[dict[str, Any]] = []
    for arm in ARMS:
        for i, (norm, freq) in enumerate(counts[arm].most_common()):
            if i >= cap:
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
    return rows, n_no_transition, n_other


def _by_arm_from_flat(
    rows: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    return {
        arm: [r for r in rows if str(r.get("arm") or "") == arm]
        for arm in ARMS
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.skim_only:
        rows = list(load(LOGICAL_NAME))
        if not rows:
            print(f"{STEP_ID}: {LOGICAL_NAME} empty", file=sys.stderr)
            return 1
        by_arm = _by_arm_from_flat(rows)
        try:
            metrics_rows = list(load(METRICS_NAME))
        except Exception:
            metrics_rows = []
        _write_skim(
            by_arm,
            metrics=metrics_rows if metrics_rows else None,
        )
        return 0

    cliff_kw = dict(
        distance_threshold=args.distance_threshold,
        formula_tokens=args.formula_tokens,
        min_keep=args.min_keep,
        max_keep=args.max_keep,
        min_rel_gap=args.min_rel_gap,
    )

    if args.fixture_only:
        windows = _fixture_window_rows()
        by_arm = run_after_decision_arms(windows, **cliff_kw)
        print(
            f"{STEP_ID} fixture after-decision prove "
            f"(dist_thr={args.distance_threshold} "
            f"formula_tokens={args.formula_tokens} "
            f"min_rel_gap={args.min_rel_gap})"
        )
        for arm in ARMS:
            _print_arm(arm, by_arm.get(arm) or [])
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
            metrics = after_decision_metrics(
                by_arm,
                windows,
                distance_threshold=args.distance_threshold,
            )
            flat = _flatten(by_arm)
            save_semi_structured(
                metrics,
                logical_name=METRICS_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_e fixture after-decision cliff metrics "
                    "(cue-bounded inventory)"
                ),
            )
            save_semi_structured(
                flat,
                logical_name=LOGICAL_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_e fixture after-decision medoids; "
                    "human_steer blank"
                ),
            )
            print(
                f"wrote {METRICS_NAME} + {LOGICAL_NAME} "
                f"({len(flat)} medoid rows)"
            )
            if args.skim_xlsx:
                _write_skim(by_arm, metrics=metrics)
        return 0

    if args.year is None:
        print(
            f"{STEP_ID}: pass --fixture-only, --year YYYY, or --skim-only",
            file=sys.stderr,
        )
        return 1

    windows, n_no, n_other = windows_from_year(
        args.year, cap=args.cap, n_tokens=args.n_tokens
    )
    if not windows:
        print(f"{STEP_ID}: no cue-bounded after windows", file=sys.stderr)
        return 1

    by_arm = run_after_decision_arms(windows, **cliff_kw)
    print(
        f"{STEP_ID} year={args.year} cap={args.cap} "
        f"n_windows={len(windows)} n_no_transition={n_no} "
        f"n_other_transition={n_other}"
    )
    for arm in ARMS:
        _print_arm(arm, by_arm.get(arm) or [])

    if args.no_write:
        return 0

    metrics = after_decision_metrics(
        by_arm,
        windows,
        distance_threshold=args.distance_threshold,
        n_no_transition=n_no,
        n_other_transition=n_other,
    )
    flat = _flatten(by_arm)
    save_semi_structured(
        metrics,
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            "STEPT_decision_e after-decision cliff-medoid metrics "
            "(cue-bounded inventory; not typology)"
        ),
    )
    save_semi_structured(
        flat,
        logical_name=LOGICAL_NAME,
        script=__file__,
        description=(
            "STEPT_decision_e after-decision medoids + cliff kept; "
            "human_steer blank"
        ),
    )
    print(f"wrote {METRICS_NAME} + {LOGICAL_NAME} ({len(flat)} medoid rows)")
    _write_skim(by_arm, metrics=metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
