#!/usr/bin/env python3
"""STEPT1ao: span-cover plant + head-truncate side by side.

    uv run pytest tests/test_span_cover.py -q
    uv run python scripts/prove_span_cover.py --fixture-only
    uv run python -m data_io.check
    # year inventory (user):
    # uv run python scripts/prove_span_cover.py --year 1780
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from data_io import load, save_semi_structured
from formulation.emergent_medoid_cliff import (
    DEFAULT_FORMULA_TOKENS,
    opening_window,
)
from formulation.phrases_5gram_profile import normalize_phrase
from formulation.span_cover import (
    DEFAULT_N_TOKENS,
    LOGICAL_NAME,
    METRICS_NAME,
    SAMPLE_NAME,
    STEP_ID,
    aggregate_cover,
    cover_windows,
    fixture_scenario_gates,
    known_surfaces,
    load_fixture_windows,
    uncovered_sample,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--fixture-only",
        action="store_true",
        help="Run fixture cover + gates; do not write",
    )
    p.add_argument(
        "--year",
        type=int,
        default=None,
        help="Cover openings from resolutions_flat for this year",
    )
    p.add_argument(
        "--cap",
        type=int,
        default=0,
        help="Max distinct opening norms (0 = uncapped)",
    )
    p.add_argument("--n-tokens", type=int, default=DEFAULT_N_TOKENS)
    p.add_argument("--formula-tokens", type=int, default=DEFAULT_FORMULA_TOKENS)
    p.add_argument(
        "--sample-cap",
        type=int,
        default=40,
        help="Max uncovered sample rows to write/print (plant mode)",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _text_col(df) -> str:
    for cand in ("resolutions_text", "text", "resolution_text"):
        if cand in df.columns:
            return cand
    raise KeyError(
        "resolutions_flat needs a text column "
        f"(tried resolutions_text/text/resolution_text); got {list(df.columns)}"
    )


def windows_from_year(
    year: int,
    *,
    cap: int,
    n_tokens: int,
) -> list[dict[str, Any]]:
    """Distinct opening norms for a year (freq-weighted inventory)."""
    from collections import Counter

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

    counts: Counter[str] = Counter()
    examples: dict[str, str] = {}
    for rid, raw in zip(
        flat[id_col].astype(str),
        flat[text_col].astype(str),
        strict=False,
    ):
        head = opening_window(raw, n_tokens=n_tokens)
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if cap > 0 and norm not in counts and len(counts) >= cap:
            continue
        counts[norm] += 1
        examples.setdefault(norm, head)

    rows: list[dict[str, Any]] = []
    for i, (norm, freq) in enumerate(counts.most_common()):
        rows.append(
            {
                "window_id": f"y{year}_{i:05d}",
                "arm": "year",
                "source": f"resolutions_flat:{year}",
                "freq": int(freq),
                "window_text": examples.get(norm, norm),
                "window_norm": norm,
            }
        )
    return rows


def _dual_cover(
    windows: list[dict[str, Any]],
    *,
    n_tokens: int,
    formula_tokens: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    surfaces = known_surfaces()
    plant = cover_windows(
        windows,
        n_tokens=n_tokens,
        formula_tokens=formula_tokens,
        cover_mode="plant",
        surfaces=surfaces,
    )
    head = cover_windows(
        windows,
        n_tokens=n_tokens,
        formula_tokens=formula_tokens,
        cover_mode="head_truncate",
    )
    return plant, head, surfaces


def _freq_weighted(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for r in rows:
        freq = max(1, int(r.get("freq") or 1))
        for _ in range(freq):
            out.append(r)
    return out


def _print_metrics(label: str, metrics: dict[str, Any]) -> None:
    print(
        f"  [{label}] "
        f"windows={metrics['n_windows']} tokens={metrics['n_tokens']} "
        f"F={metrics['frac_formula']:.3f} "
        f"S={metrics['frac_slot']:.3f} "
        f"U={metrics['frac_uncovered']:.3f} "
        f"rows_U={metrics['frac_rows_has_uncovered']:.3f}"
    )
    for arm, detail in (metrics.get("by_arm") or {}).items():
        print(
            f"    arm={arm}: n={detail['n_rows']} "
            f"F={detail['frac_formula']:.3f} "
            f"S={detail['frac_slot']:.3f} "
            f"U={detail['frac_uncovered']:.3f}"
        )


def _print_side_by_side(
    plant_m: dict[str, Any],
    head_m: dict[str, Any],
) -> None:
    print(
        "  delta plant−head: "
        f"F={plant_m['frac_formula'] - head_m['frac_formula']:+.3f} "
        f"S={plant_m['frac_slot'] - head_m['frac_slot']:+.3f} "
        f"U={plant_m['frac_uncovered'] - head_m['frac_uncovered']:+.3f}"
    )


def _print_gates(rows: list[dict[str, Any]], mode: str) -> tuple[int, int]:
    gates = fixture_scenario_gates(rows, cover_mode=mode)
    n_pass = sum(1 for g in gates if g["pass"])
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {mode}/{g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    return n_pass, len(gates)


def _merge_score_rows(
    plant: list[dict[str, Any]],
    head: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    by_id = {str(r.get("window_id") or ""): r for r in head}
    out: list[dict[str, Any]] = []
    for r in plant:
        h = by_id.get(str(r.get("window_id") or ""), {})
        out.append(
            {
                "window_id": r.get("window_id"),
                "source": r.get("source"),
                "arm": r.get("arm"),
                "freq": r.get("freq"),
                "window_text": r.get("window_text"),
                "window_norm": r.get("window_norm"),
                "masked": r.get("masked"),
                "mask_fired": r.get("mask_fired"),
                "n_tokens": r.get("n_tokens"),
                # plant (durable)
                "n_formula": r.get("n_formula"),
                "n_slot": r.get("n_slot"),
                "n_uncovered": r.get("n_uncovered"),
                "has_slot": r.get("has_slot"),
                "has_uncovered": r.get("has_uncovered"),
                "formula_text": r.get("formula_text"),
                "slot_text": r.get("slot_text"),
                "uncovered_text": r.get("uncovered_text"),
                "planted_ids": r.get("planted_ids"),
                "tokens": r.get("tokens"),
                "labels": r.get("labels"),
                # head-truncate alongside
                "n_formula_head": h.get("n_formula"),
                "n_slot_head": h.get("n_slot"),
                "n_uncovered_head": h.get("n_uncovered"),
                "has_uncovered_head": h.get("has_uncovered"),
                "formula_text_head": h.get("formula_text"),
                "uncovered_text_head": h.get("uncovered_text"),
                "labels_head": h.get("labels"),
            }
        )
    return out


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.fixture_only:
        windows = load_fixture_windows()
        plant, head, surfaces = _dual_cover(
            windows,
            n_tokens=args.n_tokens,
            formula_tokens=args.formula_tokens,
        )
        plant_m = aggregate_cover(
            plant,
            n_tokens=args.n_tokens,
            formula_tokens=args.formula_tokens,
            cover_mode="plant",
        )
        head_m = aggregate_cover(
            head,
            n_tokens=args.n_tokens,
            formula_tokens=args.formula_tokens,
            cover_mode="head_truncate",
        )
        print(
            f"{STEP_ID} fixture span-cover side-by-side "
            f"(n_tokens={args.n_tokens} formula_tokens={args.formula_tokens} "
            f"surfaces={len(surfaces)})"
        )
        _print_metrics("plant", plant_m)
        _print_metrics("head_truncate", head_m)
        _print_side_by_side(plant_m, head_m)
        sample = uncovered_sample(plant, cap=args.sample_cap)
        print(f"  uncovered sample (plant) n={len(sample)}")
        for s in sample[:8]:
            print(
                f"    {s.get('window_id')}: F|{s.get('formula_text')}| "
                f"U|{s.get('uncovered_text')}|"
            )
        p_ok, p_n = _print_gates(plant, "plant")
        h_ok, h_n = _print_gates(head, "head_truncate")
        print(f"gates plant {p_ok}/{p_n}; head {h_ok}/{h_n}")
        return 0 if p_ok == p_n and h_ok == h_n else 1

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
        print(f"{STEP_ID}: no openings for year={args.year}", file=sys.stderr)
        return 1

    plant, head, surfaces = _dual_cover(
        windows,
        n_tokens=args.n_tokens,
        formula_tokens=args.formula_tokens,
    )
    plant_w = _freq_weighted(plant)
    head_w = _freq_weighted(head)
    plant_m = aggregate_cover(
        plant_w,
        year=args.year,
        n_tokens=args.n_tokens,
        formula_tokens=args.formula_tokens,
        cover_mode="plant",
    )
    head_m = aggregate_cover(
        head_w,
        year=args.year,
        n_tokens=args.n_tokens,
        formula_tokens=args.formula_tokens,
        cover_mode="head_truncate",
    )
    n_res = sum(int(r.get("freq") or 1) for r in plant)
    for m in (plant_m, head_m):
        m["n_distinct_windows"] = len(plant)
        m["n_windows"] = n_res
        m["n_surfaces"] = len(surfaces)

    print(
        f"{STEP_ID} year={args.year} side-by-side "
        f"cap={args.cap or 'uncapped'} distinct={len(plant)}"
    )
    _print_metrics("plant", plant_m)
    _print_metrics("head_truncate", head_m)
    _print_side_by_side(plant_m, head_m)
    sample = uncovered_sample(plant, cap=args.sample_cap)
    print(f"  uncovered sample (plant) n={len(sample)} (cap={args.sample_cap})")
    for s in sample[:12]:
        print(
            f"    freq={s.get('freq')} F|{str(s.get('formula_text'))[:40]}| "
            f"U|{str(s.get('uncovered_text'))[:50]}|"
        )

    if args.no_write:
        return 0

    score_rows = _merge_score_rows(plant, head)
    save_semi_structured(
        [plant_m, head_m],
        logical_name=METRICS_NAME,
        script=__file__,
        description=(
            f"{STEP_ID} span-cover plant+head metrics side-by-side "
            f"year={args.year}"
        ),
    )
    save_semi_structured(
        score_rows,
        logical_name=LOGICAL_NAME,
        script=__file__,
        description=(
            f"{STEP_ID} per-opening plant labels + head_* columns "
            f"year={args.year}"
        ),
    )
    save_semi_structured(
        sample,
        logical_name=SAMPLE_NAME,
        script=__file__,
        description=(
            f"{STEP_ID} capped plant uncovered sample year={args.year}"
        ),
    )
    print(
        f"wrote {METRICS_NAME} (2) + {LOGICAL_NAME} ({len(score_rows)}) "
        f"+ {SAMPLE_NAME} ({len(sample)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
