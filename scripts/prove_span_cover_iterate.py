#!/usr/bin/env python3
"""STEPT1ap: span-cover iterate — list → fill auto-safe → re-candidate.

    uv run pytest tests/test_span_cover_iterate.py -q
    uv run python scripts/prove_span_cover_iterate.py --fixture-only
    # uv run python scripts/prove_span_cover_iterate.py --year 1780
    uv run python -m data_io.check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from data_io import save_semi_structured
from formulation.span_cover import DEFAULT_N_TOKENS, aggregate_cover, cover_windows
from formulation.span_cover_iterate import (
    DEFAULT_MAX_ITERS,
    DEFAULT_MIN_DELTA_U,
    DEFAULT_MIN_SUPPORT,
    ITERATE_CANDIDATES_NAME,
    ITERATE_METRICS_NAME,
    STEP_ID,
    fixture_iterate_gates,
    iterate_cover,
)

ITERATE_FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "span_cover_iterate_windows.jsonl"
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only", action="store_true")
    p.add_argument("--year", type=int, default=None)
    p.add_argument("--cap", type=int, default=0)
    p.add_argument("--n-tokens", type=int, default=DEFAULT_N_TOKENS)
    p.add_argument("--min-support", type=int, default=DEFAULT_MIN_SUPPORT)
    p.add_argument("--min-delta-u", type=float, default=DEFAULT_MIN_DELTA_U)
    p.add_argument("--max-iters", type=int, default=DEFAULT_MAX_ITERS)
    p.add_argument("--max-fills-per-iter", type=int, default=1)
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _print_result(result: dict[str, Any]) -> None:
    print(
        f"{STEP_ID} stop={result['stop_reason']} n_iters={result['n_iters']} "
        f"extra_lefts={len(result.get('extra_lefts') or [])} "
        f"extra_surfaces={len(result.get('extra_surfaces') or [])}"
    )
    for it in result.get("iterations") or []:
        fills = it.get("fills") or []
        fill_s = ",".join(
            f"{f.get('kind')}:{str(f.get('key') or '')[:40]}" for f in fills
        ) or "-"
        print(
            f"  iter={it['iter']} "
            f"F={it['frac_formula']:.3f} S={it['frac_slot']:.3f} "
            f"U={it['frac_uncovered']:.3f} "
            f"auto={it['n_auto_candidates']} human={it['n_human_candidates']} "
            f"fill=[{fill_s}] "
            f"dU_after={it.get('delta_u_after_fill')}"
        )
        listed = it.get("candidates_listed") or []
        if listed and it["iter"] == 0:
            print("  candidates (iter0, top):")
            for c in listed[:8]:
                print(
                    f"    {'AUTO' if c.get('auto_safe') else 'HUMAN'} "
                    f"{c.get('kind')} n={c.get('support')} "
                    f"|{str(c.get('key') or '')[:60]}|"
                )
    fm = result.get("final_metrics") or {}
    print(
        f"  final plant F={fm.get('frac_formula', 0):.3f} "
        f"S={fm.get('frac_slot', 0):.3f} "
        f"U={fm.get('frac_uncovered', 0):.3f}"
    )
    stall = result.get("stall_queue") or []
    print(f"  stall_queue n={len(stall)}")
    for c in stall[:8]:
        print(
            f"    HUMAN {c.get('kind')} n={c.get('support')} "
            f"|{str(c.get('uncovered_head') or '')[:60]}|"
        )
    if result.get("extra_lefts"):
        print("  applied mask_lefts:")
        for left in result["extra_lefts"]:
            print(f"    |{left}|")
    if result.get("extra_surfaces"):
        print("  applied ocr surfaces:")
        for s in result["extra_surfaces"]:
            print(f"    |{s.get('surface_norm')}|")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.fixture_only:
        windows = _load_jsonl(ITERATE_FIXTURE)
        result = iterate_cover(
            windows,
            n_tokens=args.n_tokens,
            min_support=args.min_support,
            min_delta_u=args.min_delta_u,
            max_iters=args.max_iters,
            max_fills_per_iter=args.max_fills_per_iter,
        )
        _print_result(result)
        gates = fixture_iterate_gates(result)
        n_pass = sum(1 for g in gates if g["pass"])
        for g in gates:
            status = "PASS" if g["pass"] else "FAIL"
            print(f"  [{status}] {g['scenario']}: {g['gate']}")
            print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
        print(f"gates {n_pass}/{len(gates)}")
        return 0 if n_pass == len(gates) else 1

    if args.year is None:
        print(f"{STEP_ID}: pass --fixture-only or --year YYYY", file=sys.stderr)
        return 1

    # Inline year builder (same contract as prove_span_cover).
    from collections import Counter

    from data_io import load
    from formulation.emergent_medoid_cliff import opening_window
    from formulation.phrases_5gram_profile import normalize_phrase

    flat = load("resolutions_flat")
    if "year" in flat.columns:
        flat = flat.loc[flat["year"] == args.year]
    text_col = next(
        c
        for c in ("resolutions_text", "text", "resolution_text")
        if c in flat.columns
    )
    counts: Counter[str] = Counter()
    examples: dict[str, str] = {}
    for raw in flat[text_col].astype(str):
        head = opening_window(raw, n_tokens=args.n_tokens)
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if args.cap > 0 and norm not in counts and len(counts) >= args.cap:
            continue
        counts[norm] += 1
        examples.setdefault(norm, head)
    windows = [
        {
            "window_id": f"y{args.year}_{i:05d}",
            "arm": "year",
            "source": f"resolutions_flat:{args.year}",
            "freq": int(freq),
            "window_text": examples.get(norm, norm),
            "window_norm": norm,
        }
        for i, (norm, freq) in enumerate(counts.most_common())
    ]
    if not windows:
        print(f"{STEP_ID}: no openings for year={args.year}", file=sys.stderr)
        return 1

    result = iterate_cover(
        windows,
        n_tokens=args.n_tokens,
        min_support=args.min_support,
        min_delta_u=args.min_delta_u,
        max_iters=args.max_iters,
        max_fills_per_iter=args.max_fills_per_iter,
    )
    print(
        f"{STEP_ID} year={args.year} cap={args.cap or 'uncapped'} "
        f"distinct={len(windows)}"
    )
    _print_result(result)

    # Side-by-side final plant vs head (same windows; plant uses applied extras).
    plant_rows = result["final_rows"]
    head_rows = cover_windows(
        windows, n_tokens=args.n_tokens, cover_mode="head_truncate"
    )

    def _weighted(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for r in rows:
            for _ in range(max(1, int(r.get("freq") or 1))):
                out.append(r)
        return out

    plant_m = aggregate_cover(
        _weighted(plant_rows), year=args.year, cover_mode="plant"
    )
    head_m = aggregate_cover(
        _weighted(head_rows), year=args.year, cover_mode="head_truncate"
    )
    print(
        f"  side-by-side final: plant U={plant_m['frac_uncovered']:.3f} "
        f"head U={head_m['frac_uncovered']:.3f} "
        f"ΔU={plant_m['frac_uncovered'] - head_m['frac_uncovered']:+.3f}"
    )

    if args.no_write:
        return 0

    metrics_row = {
        "step": STEP_ID,
        "year": args.year,
        "stop_reason": result["stop_reason"],
        "n_iters": result["n_iters"],
        "extra_lefts": result["extra_lefts"],
        "extra_surfaces": result["extra_surfaces"],
        "iterations": result["iterations"],
        "final_plant": {
            k: plant_m[k]
            for k in (
                "frac_formula",
                "frac_slot",
                "frac_uncovered",
                "n_windows",
                "n_tokens",
            )
        },
        "final_head": {
            k: head_m[k]
            for k in (
                "frac_formula",
                "frac_slot",
                "frac_uncovered",
                "n_windows",
                "n_tokens",
            )
        },
        "n_stall_queue": len(result.get("stall_queue") or []),
        "min_support": args.min_support,
        "min_delta_u": args.min_delta_u,
        "max_iters": args.max_iters,
    }
    save_semi_structured(
        [metrics_row],
        logical_name=ITERATE_METRICS_NAME,
        script=__file__,
        description=f"{STEP_ID} iterate metrics year={args.year}",
    )
    save_semi_structured(
        result.get("stall_queue") or [],
        logical_name=ITERATE_CANDIDATES_NAME,
        script=__file__,
        description=(
            f"{STEP_ID} stall queue (human name/park) after iterate "
            f"year={args.year}"
        ),
    )
    print(
        f"wrote {ITERATE_METRICS_NAME} + {ITERATE_CANDIDATES_NAME} "
        f"({len(result.get('stall_queue') or [])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
