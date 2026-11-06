#!/usr/bin/env python3
"""STEPT1al: multi-pocket empty-band bubble-up widen.

    uv run pytest tests/test_bubble_up_widen.py tests/test_emergent_medoid_cliff.py -q
    uv run python scripts/prove_bubble_up_widen.py --fixture-only
    uv run python -m data_io.check
    # year (user; needs composition_unknown_scores empty + resolutions_flat):
    # uv run python scripts/prove_bubble_up_widen.py --year 1780
    # optional propose kept → opener_candidates pockets:
    # uv run python scripts/prove_bubble_up_widen.py --year 1780 --propose-openers
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from typing import Any

from data_io import load, save_semi_structured
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_FORMULA_TOKENS,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
    LOGICAL_NAME,
    METRICS_NAME,
    STEP_ID_WIDEN,
    WIDEN_POCKETS,
    load_widen_fixture_windows,
    opening_window,
    pocket_metrics,
    pocket_scope_empty,
    propose_kept_opener_pockets,
    run_pockets,
    widen_scenario_gates,
)
from formulation.opener_candidates import (
    LOGICAL_NAME as OPENER_LOGICAL,
    load_candidates,
    save_candidates,
    validate_rows,
)
from formulation.phrases_5gram_profile import normalize_phrase


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Run multi-pocket fixture prove; print gates; do not write",
    )
    p.add_argument(
        "--year",
        type=int,
        default=None,
        help="Empty-band openings from composition_unknown_scores + resolutions_flat",
    )
    p.add_argument(
        "--cap",
        type=int,
        default=0,
        help="Max distinct norms per pocket (0 = uncapped; default 0)",
    )
    p.add_argument("--n-tokens", type=int, default=16)
    p.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
    )
    p.add_argument("--formula-tokens", type=int, default=DEFAULT_FORMULA_TOKENS)
    p.add_argument("--min-rel-gap", type=float, default=DEFAULT_MIN_REL_GAP)
    p.add_argument("--min-keep", type=int, default=DEFAULT_MIN_KEEP)
    p.add_argument("--max-keep", type=int, default=DEFAULT_MAX_KEEP)
    p.add_argument(
        "--propose-openers",
        action="store_true",
        help="Append kept medoids as new opener_candidates pocket rows (canonic null)",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _print_pocket(pocket: str, rows: list[dict[str, Any]]) -> None:
    kept = [r for r in rows if r.get("kept")]
    cut = rows[0]["cliff_cut_rank"] if rows else 0
    print(
        f"  {pocket}: n_medoids={len(rows)} n_kept={len(kept)} "
        f"cliff_cut_rank={cut}"
    )
    for r in rows[:8]:
        flag = "KEEP" if r["kept"] else "park"
        print(
            f"    {flag:4} r{r['rank']:02d} freq={r['freq']:4} "
            f"gap={r['rel_gap_to_next']:.3f} size={r['cluster_size']} "
            f"| {str(r['medoid_norm'])[:60]}"
        )


def _text_col(df) -> str:
    for cand in ("resolutions_text", "text", "resolution_text"):
        if cand in df.columns:
            return cand
    raise KeyError(
        "resolutions_flat needs a text column "
        f"(tried resolutions_text/text/resolution_text); got {list(df.columns)}"
    )


def windows_from_empty_year(
    year: int,
    *,
    cap: int,
    n_tokens: int,
) -> list[dict[str, Any]]:
    """Pocket-scoped openings from composition-unknown empty band + flat text."""
    from formulation.empty_band import load_empty_universe

    empty = load_empty_universe(year=year)
    flat = load("resolutions_flat")
    if "year" in flat.columns:
        flat = flat.loc[flat["year"] == year]
    text_col = _text_col(flat)
    id_col = "id" if "id" in flat.columns else None
    if id_col is None:
        for cand in ("resolution_id", "doc_id"):
            if cand in flat.columns:
                id_col = cand
                break
    if id_col is None:
        raise KeyError("resolutions_flat needs an id column")

    id_to_text = {
        str(i): str(t)
        for i, t in zip(
            flat[id_col].astype(str),
            flat[text_col].astype(str),
            strict=False,
        )
    }

    counts: dict[str, Counter[str]] = {p: Counter() for p in WIDEN_POCKETS}
    examples: dict[str, dict[str, str]] = {p: {} for p in WIDEN_POCKETS}
    for rid in empty["id"].astype(str):
        raw = id_to_text.get(rid)
        if not raw:
            continue
        pocket = pocket_scope_empty(raw)
        if pocket is None:
            continue
        head = opening_window(raw, n_tokens=n_tokens)
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if cap > 0 and norm not in counts[pocket] and len(counts[pocket]) >= cap:
            continue
        counts[pocket][norm] += 1
        examples[pocket].setdefault(norm, head)

    rows: list[dict[str, Any]] = []
    for pocket in WIDEN_POCKETS:
        for i, (norm, freq) in enumerate(counts[pocket].most_common()):
            rows.append(
                {
                    "window_id": f"{pocket}_{i:04d}",
                    "arm": pocket,
                    "source": f"empty_band:{year}",
                    "freq": int(freq),
                    "window_text": examples[pocket].get(norm, norm),
                    "window_norm": norm,
                }
            )
    return rows


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.fixture_only:
        windows = load_widen_fixture_windows()
        by_pocket = run_pockets(
            windows,
            distance_threshold=args.distance_threshold,
            formula_tokens=args.formula_tokens,
            min_keep=args.min_keep,
            max_keep=args.max_keep,
            min_rel_gap=args.min_rel_gap,
        )
        print(
            f"{STEP_ID_WIDEN} fixture multi-pocket prove "
            f"(dist_thr={args.distance_threshold} "
            f"formula_tokens={args.formula_tokens} "
            f"min_rel_gap={args.min_rel_gap})"
        )
        for pocket in WIDEN_POCKETS:
            _print_pocket(pocket, by_pocket[pocket])
        gates = widen_scenario_gates(by_pocket)
        n_pass = sum(1 for g in gates if g["pass"])
        for g in gates:
            status = "PASS" if g["pass"] else "FAIL"
            print(f"  [{status}] {g['scenario']}: {g['gate']}")
            print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
        print(f"gates {n_pass}/{len(gates)}")

        if args.propose_openers:
            existing = load_candidates(from_fixture=True)
            proposed, refused = propose_kept_opener_pockets(
                by_pocket, existing, comparison_year=1780
            )
            print(f"propose: +{len(proposed)} pocket rows; refused={len(refused)}")
            for ref in refused[:8]:
                print(f"  refuse {json.dumps(ref, ensure_ascii=False)}")
            merged = list(existing) + proposed
            validate_rows(merged)
            # sanity: blueprints untouched
            bp_before = {
                r["candidate_id"]
                for r in existing
                if r.get("status") == "blueprint"
            }
            bp_after = {
                r["candidate_id"]
                for r in merged
                if r.get("status") == "blueprint"
            }
            assert bp_before == bp_after, (bp_before, bp_after)
            print("propose blueprint ids unchanged: PASS")
        return 0 if n_pass == len(gates) else 1

    if args.year is None:
        print(
            f"{STEP_ID_WIDEN}: pass --fixture-only or --year YYYY",
            file=sys.stderr,
        )
        return 1

    windows = windows_from_empty_year(
        args.year, cap=args.cap, n_tokens=args.n_tokens
    )
    if not windows:
        print(f"{STEP_ID_WIDEN}: no pocket-scoped empty windows", file=sys.stderr)
        return 1

    by_pocket = run_pockets(
        windows,
        distance_threshold=args.distance_threshold,
        formula_tokens=args.formula_tokens,
        min_keep=args.min_keep,
        max_keep=args.max_keep,
        min_rel_gap=args.min_rel_gap,
    )
    print(f"{STEP_ID_WIDEN} year={args.year} cap={args.cap or 'uncapped'}")
    for pocket in WIDEN_POCKETS:
        _print_pocket(pocket, by_pocket.get(pocket) or [])

    metrics = pocket_metrics(
        by_pocket, windows, distance_threshold=args.distance_threshold
    )
    all_rows: list[dict[str, Any]] = []
    for pocket in WIDEN_POCKETS:
        all_rows.extend(by_pocket.get(pocket) or [])

    if args.no_write:
        return 0

    save_semi_structured(
        metrics,
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            f"{STEP_ID_WIDEN} multi-pocket cliff-medoid metrics "
            "(voordracht / conclusie / residual)"
        ),
    )
    save_semi_structured(
        all_rows,
        logical_name=LOGICAL_NAME,
        script=__file__,
        description=(
            f"{STEP_ID_WIDEN} emergent medoids by empty pocket; "
            "human_steer blank"
        ),
    )
    print(f"wrote {METRICS_NAME} + {LOGICAL_NAME} ({len(all_rows)} medoid rows)")

    if args.propose_openers:
        existing = load_candidates(from_fixture=False)
        proposed, refused = propose_kept_opener_pockets(
            by_pocket, existing, comparison_year=args.year
        )
        print(f"propose: +{len(proposed)} pocket rows; refused={len(refused)}")
        for ref in refused[:12]:
            print(f"  refuse {json.dumps(ref, ensure_ascii=False)}")
        if proposed:
            merged = list(existing) + proposed
            save_candidates(
                merged,
                script=__file__,
                description=(
                    f"{STEP_ID_WIDEN} opener_candidates + emergent pocket proposes"
                ),
            )
            print(f"wrote {OPENER_LOGICAL} ({len(merged)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
