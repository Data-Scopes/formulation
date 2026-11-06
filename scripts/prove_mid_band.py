#!/usr/bin/env python3
"""STEPT_decision_c: mid-band cue-bounded bubble-up inventory (fixture-first).

    uv run pytest tests/test_mid_band.py -q
    uv run python scripts/prove_mid_band.py --fixture-only
    uv run python -m data_io.check
    # optional capped year smoke (user runs):
    # uv run python scripts/prove_mid_band.py --year 1780 --cap 400
    # human skim (jsonl is not for reading):
    # uv run python scripts/prove_mid_band.py --skim-only
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from data_io import load, resolve, save_semi_structured
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
)
from formulation.mid_band import (
    ARM,
    DEFAULT_MID_FORMULA_TOKENS,
    DEFAULT_MID_WINDOW_TOKENS,
    LOGICAL_NAME,
    METRICS_NAME,
    SKIM_XLSX_NAME,
    STEP_ID,
    fixture_scenario_gates,
    load_fixture_windows,
    mid_band_bounds,
    mid_band_metrics,
    mid_band_window,
    prepare_window_row,
    run_mid_band,
    write_mid_band_skim_xlsx,
)
from formulation.phrases_5gram_profile import normalize_phrase


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Run fixture mid-band prove; print gates; do not write",
    )
    p.add_argument(
        "--year",
        type=int,
        default=None,
        help="Optional mid-band smoke from resolutions_flat year",
    )
    p.add_argument(
        "--cap",
        type=int,
        default=400,
        help="Max distinct mid norms for --year smoke (default 400)",
    )
    p.add_argument(
        "--n-tokens",
        type=int,
        default=DEFAULT_MID_WINDOW_TOKENS,
        help=f"Mid window token length (default {DEFAULT_MID_WINDOW_TOKENS})",
    )
    p.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
    )
    p.add_argument(
        "--formula-tokens",
        type=int,
        default=DEFAULT_MID_FORMULA_TOKENS,
        help=f"Clustering key tokens (default {DEFAULT_MID_FORMULA_TOKENS})",
    )
    p.add_argument("--min-rel-gap", type=float, default=DEFAULT_MIN_REL_GAP)
    p.add_argument("--min-keep", type=int, default=DEFAULT_MIN_KEEP)
    p.add_argument("--max-keep", type=int, default=DEFAULT_MAX_KEEP)
    p.add_argument(
        "--skim-xlsx",
        action="store_true",
        help="Write mid_band_skim_xlsx from current medoid rows (or load existing)",
    )
    p.add_argument(
        "--skim-only",
        action="store_true",
        help="Only write skim xlsx from saved mid_band_medoids (no re-cliff)",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _write_skim(
    rows: list[dict[str, Any]],
    *,
    metrics: dict[str, Any] | None = None,
) -> None:
    path = Path(resolve(SKIM_XLSX_NAME))
    write_mid_band_skim_xlsx(path, rows, metrics=metrics)
    print(f"wrote {SKIM_XLSX_NAME} → {path} ({len(rows)} rows)")


def _print_rows(rows: list[dict[str, Any]]) -> None:
    kept = [r for r in rows if r.get("kept")]
    cut = rows[0]["cliff_cut_rank"] if rows else 0
    print(
        f"  {ARM}: n_medoids={len(rows)} n_kept={len(kept)} "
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


def windows_from_year(year: int, *, cap: int, n_tokens: int) -> tuple[
    list[dict[str, Any]],
    int,
    int,
]:
    """Cue-bounded mid windows from resolutions_flat (lightweight smoke)."""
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

    counts: Counter[str] = Counter()
    examples: dict[str, str] = {}
    meta: dict[str, dict[str, Any]] = {}
    n_empty = 0
    n_no_decision = 0
    for raw in slice_df[text_col].astype(str):
        bounds = mid_band_bounds(raw)
        if bounds is None:
            n_no_decision += 1
            continue
        if bounds["empty"]:
            n_empty += 1
            continue
        head = mid_band_window(raw, n_tokens=n_tokens)
        if not head:
            n_empty += 1
            continue
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if sum(counts.values()) >= cap and norm not in counts:
            continue
        counts[norm] += 1
        examples.setdefault(norm, head)
        meta.setdefault(
            norm,
            {"decision_cue": bounds.get("decision_cue")},
        )
        if sum(counts.values()) >= cap and len(counts) >= cap:
            break

    rows: list[dict[str, Any]] = []
    for i, (norm, freq) in enumerate(counts.most_common()):
        if len(rows) >= cap:
            break
        info = meta.get(norm) or {}
        rows.append(
            prepare_window_row(
                window_id=f"mid_{i:04d}",
                window_text=examples.get(norm, norm),
                freq=int(freq),
                source=f"resolutions_flat:{year}",
                decision_cue=info.get("decision_cue"),
            )
        )
    return rows, n_empty, n_no_decision


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.skim_only:
        rows = list(load(LOGICAL_NAME))
        if not rows:
            print(f"{STEP_ID}: {LOGICAL_NAME} empty", file=sys.stderr)
            return 1
        try:
            metrics_rows = list(load(METRICS_NAME))
        except Exception:
            metrics_rows = []
        meta = metrics_rows[0] if metrics_rows else {"n_medoids": len(rows)}
        _write_skim(rows, metrics=meta if isinstance(meta, dict) else None)
        return 0

    if args.fixture_only:
        windows = _fixture_window_rows()
        rows = run_mid_band(
            windows,
            distance_threshold=args.distance_threshold,
            formula_tokens=args.formula_tokens,
            min_keep=args.min_keep,
            max_keep=args.max_keep,
            min_rel_gap=args.min_rel_gap,
        )
        print(
            f"{STEP_ID} fixture mid-band prove "
            f"(dist_thr={args.distance_threshold} "
            f"formula_tokens={args.formula_tokens} "
            f"min_rel_gap={args.min_rel_gap})"
        )
        _print_rows(rows)
        gates = fixture_scenario_gates(rows)
        n_pass = sum(1 for g in gates if g["pass"])
        for g in gates:
            status = "PASS" if g["pass"] else "FAIL"
            print(f"  [{status}] {g['scenario']}: {g['gate']}")
            print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
        print(f"gates {n_pass}/{len(gates)}")
        if n_pass != len(gates):
            return 1
        if not args.no_write:
            metrics = mid_band_metrics(
                rows, windows, distance_threshold=args.distance_threshold
            )
            save_semi_structured(
                metrics,
                logical_name=METRICS_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_c fixture mid-band cliff metrics "
                    "(cue-bounded inventory)"
                ),
            )
            save_semi_structured(
                rows,
                logical_name=LOGICAL_NAME,
                script=__file__,
                description=(
                    "STEPT_decision_c fixture mid-band medoids; "
                    "human_steer blank"
                ),
            )
            print(
                f"wrote {METRICS_NAME} + {LOGICAL_NAME} "
                f"({len(rows)} medoid rows)"
            )
            if args.skim_xlsx:
                _write_skim(
                    rows,
                    metrics=metrics[0] if metrics else None,
                )
        return 0

    if args.year is None:
        print(
            f"{STEP_ID}: pass --fixture-only, --year YYYY, or --skim-only",
            file=sys.stderr,
        )
        return 1

    windows, n_empty, n_no_decision = windows_from_year(
        args.year, cap=args.cap, n_tokens=args.n_tokens
    )
    if not windows:
        print(f"{STEP_ID}: no cue-bounded mid windows", file=sys.stderr)
        return 1

    rows = run_mid_band(
        windows,
        distance_threshold=args.distance_threshold,
        formula_tokens=args.formula_tokens,
        min_keep=args.min_keep,
        max_keep=args.max_keep,
        min_rel_gap=args.min_rel_gap,
    )
    print(
        f"{STEP_ID} year={args.year} cap={args.cap} "
        f"n_windows={len(windows)} n_empty_mid={n_empty} "
        f"n_no_decision={n_no_decision}"
    )
    _print_rows(rows)

    if args.no_write:
        return 0

    metrics = mid_band_metrics(
        rows,
        windows,
        distance_threshold=args.distance_threshold,
        n_empty_mid=n_empty,
        n_no_decision=n_no_decision,
    )
    save_semi_structured(
        metrics,
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            "STEPT_decision_c mid-band cliff-medoid metrics "
            "(cue-bounded inventory; not typology)"
        ),
    )
    save_semi_structured(
        rows,
        logical_name=LOGICAL_NAME,
        script=__file__,
        description=(
            "STEPT_decision_c mid-band medoids + cliff kept; "
            "human_steer blank"
        ),
    )
    print(f"wrote {METRICS_NAME} + {LOGICAL_NAME} ({len(rows)} medoid rows)")
    # Year inventory always emits skim xlsx — jsonl is machine-facing only.
    _write_skim(rows, metrics=metrics[0] if metrics else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
