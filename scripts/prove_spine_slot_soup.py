#!/usr/bin/env python3
"""STEPT_decision_g/j/k/l: frame → slot-soup cliff; dat/mits parks + role skim.

    uv run pytest tests/test_spine_slot_soup.py \\
      tests/test_spine_dat_parks_skim.py tests/test_spine_mits_parks_skim.py \\
      tests/test_spine_mits_role_skim.py -q
    uv run python scripts/prove_spine_slot_soup.py --fixture-only
    uv run python -m data_io.check
    # year (user):
    # uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
    # STEPT_decision_j — dat parks skim (do not read the jsonl):
    # uv run python scripts/prove_spine_slot_soup.py --skim-only
    # STEPT_decision_k — mits parks skim:
    # uv run python scripts/prove_spine_slot_soup.py --skim-mits-only
    # STEPT_decision_l — mits role skim (decision vs sequel):
    # uv run python scripts/prove_spine_slot_soup.py --skim-mits-role-only
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from data_io import load, resolve, save_semi_structured
from formulation.after_decision import (
    ARMS as AFTER_ARMS,
    after_decision_window,
    load_fixture_windows as load_after_fixture,
)
from formulation.emergent_medoid_cliff import DEFAULT_DISTANCE_THRESHOLD
from formulation.mid_band import (
    ARM as MID_ARM,
    load_fixture_windows as load_mid_fixture,
    mid_band_bounds,
    mid_band_window,
)
from formulation.phrases_5gram_profile import normalize_phrase
from formulation.spine_slot_soup import (
    DAT_SLOT_ARM,
    DEFAULT_SLOT_FORMULA_TOKENS,
    LOGICAL_LEFT_CANDIDATES,
    LOGICAL_SLOT_MEDOIDS,
    LOGICAL_SLOT_METRICS,
    MITS_SKIM_STEP_ID,
    MITS_SKIM_XLSX_NAME,
    MITS_SLOT_ARM,
    ROLE_SKIM_STEP_ID,
    ROLE_SKIM_XLSX_NAME,
    SKIM_STEP_ID,
    SKIM_XLSX_NAME,
    STEP_ID,
    dat_parks_skim_gates,
    dat_parks_skim_rows,
    fixture_gates_after,
    fixture_gates_mid,
    mits_parks_skim_gates,
    mits_parks_skim_rows,
    mits_role_skim_gates,
    mits_role_skim_rows,
    run_band_pipeline,
    write_dat_parks_skim_xlsx,
    write_mits_parks_skim_xlsx,
    write_mits_role_skim_xlsx,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only", action="store_true")
    p.add_argument("--year", type=int, default=None)
    p.add_argument(
        "--band",
        choices=("after", "mid", "both"),
        default="both",
        help="Which band to run (default both)",
    )
    p.add_argument("--cap", type=int, default=400)
    p.add_argument(
        "--formula-tokens",
        type=int,
        default=DEFAULT_SLOT_FORMULA_TOKENS,
    )
    p.add_argument(
        "--distance-threshold",
        type=float,
        default=DEFAULT_DISTANCE_THRESHOLD,
    )
    p.add_argument(
        "--skim-xlsx",
        action="store_true",
        help="Also write spine_dat_parks_skim_xlsx from after dat_slot medoids",
    )
    p.add_argument(
        "--skim-only",
        action="store_true",
        help="STEPT_decision_j: only write dat parks skim from saved spine_slot_medoids",
    )
    p.add_argument(
        "--skim-mits-only",
        action="store_true",
        help="STEPT_decision_k: only write mits parks skim from saved spine_slot_medoids",
    )
    p.add_argument(
        "--skim-mits-role-only",
        action="store_true",
        help="STEPT_decision_l: only write mits role skim from saved spine_slot_medoids",
    )
    p.add_argument("--no-write", action="store_true")
    return p.parse_args(argv)


def _write_dat_parks_skim(
    medoids: list[dict[str, Any]],
    *,
    metrics: list[dict[str, Any]] | None = None,
) -> int:
    skim = dat_parks_skim_rows(medoids)
    gates = dat_parks_skim_gates(medoids, skim_rows=skim)
    n_pass = sum(1 for g in gates if g["pass"])
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    print(f"{SKIM_STEP_ID} gates {n_pass}/{len(gates)}")
    if n_pass != len(gates):
        return 1
    path = Path(resolve(SKIM_XLSX_NAME))
    write_dat_parks_skim_xlsx(path, medoids, metrics=metrics)
    n_park = sum(1 for r in skim if not r.get("kept"))
    print(
        f"wrote {SKIM_XLSX_NAME} → {path} "
        f"({len(skim)} rows; {n_park} parks; arm={DAT_SLOT_ARM})"
    )
    return 0


def _write_mits_parks_skim(
    medoids: list[dict[str, Any]],
    *,
    metrics: list[dict[str, Any]] | None = None,
) -> int:
    skim = mits_parks_skim_rows(medoids)
    gates = mits_parks_skim_gates(medoids, skim_rows=skim)
    n_pass = sum(1 for g in gates if g["pass"])
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    print(f"{MITS_SKIM_STEP_ID} gates {n_pass}/{len(gates)}")
    if n_pass != len(gates):
        return 1
    path = Path(resolve(MITS_SKIM_XLSX_NAME))
    write_mits_parks_skim_xlsx(path, medoids, metrics=metrics)
    n_park = sum(1 for r in skim if not r.get("kept"))
    print(
        f"wrote {MITS_SKIM_XLSX_NAME} → {path} "
        f"({len(skim)} rows; {n_park} parks; arm={MITS_SLOT_ARM})"
    )
    return 0


def _write_mits_role_skim(
    medoids: list[dict[str, Any]],
    *,
    metrics: list[dict[str, Any]] | None = None,
) -> int:
    skim = mits_role_skim_rows(medoids)
    gates = mits_role_skim_gates(medoids, skim_rows=skim)
    n_pass = sum(1 for g in gates if g["pass"])
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    print(f"{ROLE_SKIM_STEP_ID} gates {n_pass}/{len(gates)}")
    if n_pass != len(gates):
        return 1
    path = Path(resolve(ROLE_SKIM_XLSX_NAME))
    write_mits_role_skim_xlsx(path, medoids, metrics=metrics)
    n_park = sum(1 for r in skim if not r.get("kept"))
    print(
        f"wrote {ROLE_SKIM_XLSX_NAME} → {path} "
        f"({len(skim)} rows; {n_park} parks; arm={MITS_SLOT_ARM}; "
        f"human_role blank)"
    )
    return 0


def _print_result(band: str, result: dict[str, Any]) -> None:
    frame = result.get("frame") or {}
    print(
        f"  frame stop={frame.get('stop')} "
        f"extra_lefts={frame.get('extra_lefts')} "
        f"n_slot_windows={len(result.get('slot_windows') or [])}"
    )
    print(f"  slot_extra_lefts={result.get('slot_extra_lefts')}")
    by_arm = result.get("by_arm") or {}
    for arm, rows in sorted(by_arm.items()):
        kept = [r for r in rows if r.get("kept")]
        print(f"  {arm}: n_medoids={len(rows)} n_kept={len(kept)}")
        for r in rows[:8]:
            flag = "KEEP" if r.get("kept") else "park"
            print(
                f"    {flag:4} r{r['rank']:02d} freq={r['freq']:4} "
                f"| {str(r['medoid_norm'])[:70]}"
            )


def _after_fixture_windows() -> list[dict[str, Any]]:
    return [w for w in load_after_fixture() if "window_text" in w]


def _mid_fixture_windows() -> list[dict[str, Any]]:
    return [w for w in load_mid_fixture() if "window_text" in w]


def _after_year_windows(year: int, *, cap: int) -> list[dict[str, Any]]:
    df = load("resolutions_flat")
    slice_df = df.loc[df["year"] == year] if "year" in df.columns else df
    text_col = next(
        c
        for c in ("resolutions_text", "text", "resolution_text")
        if c in slice_df.columns
    )
    counts: dict[str, Counter[str]] = {a: Counter() for a in AFTER_ARMS}
    examples: dict[str, dict[str, str]] = {a: {} for a in AFTER_ARMS}
    for raw in slice_df[text_col].astype(str):
        hit = after_decision_window(raw)
        if hit is None:
            continue
        arm, head = hit
        if arm not in AFTER_ARMS:
            continue
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        c = counts[arm]
        if sum(c.values()) >= cap and norm not in c:
            continue
        c[norm] += 1
        examples[arm].setdefault(norm, head)
    rows: list[dict[str, Any]] = []
    for arm in AFTER_ARMS:
        for i, (norm, freq) in enumerate(counts[arm].most_common()):
            if i >= cap:
                break
            # Keep raw text for slot extract (not pre-masked).
            rows.append(
                {
                    "window_id": f"{arm}_{i:04d}",
                    "arm": arm,
                    "source": f"resolutions_flat:{year}",
                    "freq": int(freq),
                    "window_text": examples[arm].get(norm, norm),
                    "window_norm": norm,
                }
            )
    return rows


def _mid_year_windows(year: int, *, cap: int) -> list[dict[str, Any]]:
    df = load("resolutions_flat")
    slice_df = df.loc[df["year"] == year] if "year" in df.columns else df
    text_col = next(
        c
        for c in ("resolutions_text", "text", "resolution_text")
        if c in slice_df.columns
    )
    counts: Counter[str] = Counter()
    examples: dict[str, str] = {}
    for raw in slice_df[text_col].astype(str):
        if mid_band_bounds(raw) is None:
            continue
        head = mid_band_window(raw)
        if not head:
            continue
        norm = normalize_phrase(head)
        if not norm.strip():
            continue
        if sum(counts.values()) >= cap and norm not in counts:
            continue
        counts[norm] += 1
        examples.setdefault(norm, head)
    rows: list[dict[str, Any]] = []
    for i, (norm, freq) in enumerate(counts.most_common()):
        if i >= cap:
            break
        rows.append(
            {
                "window_id": f"mid_{i:04d}",
                "arm": MID_ARM,
                "source": f"resolutions_flat:{year}",
                "freq": int(freq),
                "window_text": examples.get(norm, norm),
                "window_norm": norm,
            }
        )
    return rows


def _flatten_medoids(by_arm: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for arm in sorted(by_arm):
        for r in by_arm[arm]:
            row = dict(r)
            row["band"] = arm.rsplit("_slot", 1)[0] if "_slot" in arm else arm
            out.append(row)
    return out


def _run_one(
    band: str,
    windows: list[dict[str, Any]],
    *,
    args: argparse.Namespace,
    write: bool,
) -> int:
    if not windows:
        print(f"{STEP_ID} {band}: no windows", file=sys.stderr)
        return 1
    result = run_band_pipeline(
        windows,
        band=band,
        formula_tokens=args.formula_tokens,
        distance_threshold=args.distance_threshold,
    )
    print(f"{STEP_ID} band={band} n_windows={len(windows)}")
    _print_result(band, result)
    gates = (
        fixture_gates_after(result)
        if band == "after"
        else fixture_gates_mid(result)
    )
    n_pass = sum(1 for g in gates if g["pass"])
    for g in gates:
        status = "PASS" if g["pass"] else "FAIL"
        print(f"  [{status}] {g['scenario']}: {g['gate']}")
        print(f"         {json.dumps(g['detail'], ensure_ascii=False)}")
    print(f"gates {n_pass}/{len(gates)}")
    if n_pass != len(gates):
        return 1
    if not write:
        return 0
    flat = _flatten_medoids(result.get("by_arm") or {})
    # Tag band on metrics/candidates
    metrics = list(result.get("metrics") or [])
    for m in metrics:
        m["band"] = band
    cands = list(result.get("frame", {}).get("last_candidates") or [])
    cands.extend(result.get("slot_candidates") or [])
    for c in cands:
        c["band"] = band
    save_semi_structured(
        metrics,
        logical_name=LOGICAL_SLOT_METRICS,
        script=__file__,
        description=f"STEPT_decision_g {band} slot-soup metrics",
    )
    save_semi_structured(
        flat,
        logical_name=LOGICAL_SLOT_MEDOIDS,
        script=__file__,
        description=f"STEPT_decision_g {band} slot-soup medoids",
    )
    save_semi_structured(
        cands,
        logical_name=LOGICAL_LEFT_CANDIDATES,
        script=__file__,
        description=f"STEPT_decision_g {band} frame+slot left candidates",
    )
    print(
        f"wrote {LOGICAL_SLOT_METRICS} + {LOGICAL_SLOT_MEDOIDS} + "
        f"{LOGICAL_LEFT_CANDIDATES} ({len(flat)} medoids)"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.skim_only or args.skim_mits_only or args.skim_mits_role_only:
        medoids = list(load(LOGICAL_SLOT_MEDOIDS))
        if not medoids:
            if args.skim_mits_role_only:
                step = ROLE_SKIM_STEP_ID
            elif args.skim_mits_only:
                step = MITS_SKIM_STEP_ID
            else:
                step = SKIM_STEP_ID
            print(f"{step}: {LOGICAL_SLOT_MEDOIDS} empty", file=sys.stderr)
            return 1
        try:
            metrics_rows = list(load(LOGICAL_SLOT_METRICS))
        except Exception:
            metrics_rows = []
        metrics = metrics_rows if metrics_rows else None
        if args.skim_mits_role_only:
            return _write_mits_role_skim(medoids, metrics=metrics)
        if args.skim_mits_only:
            return _write_mits_parks_skim(medoids, metrics=metrics)
        return _write_dat_parks_skim(medoids, metrics=metrics)

    bands = (
        ("after", "mid")
        if args.band == "both"
        else (args.band,)
    )
    write = not args.no_write

    if args.fixture_only:
        rc = 0
        for band in bands:
            wins = (
                _after_fixture_windows()
                if band == "after"
                else _mid_fixture_windows()
            )
            rc |= _run_one(band, wins, args=args, write=write)
        return rc

    if args.year is None:
        print(
            f"{STEP_ID}: pass --fixture-only, --year YYYY, "
            f"--skim-only, --skim-mits-only, or --skim-mits-role-only",
            file=sys.stderr,
        )
        return 1

    rc = 0
    for band in bands:
        wins = (
            _after_year_windows(args.year, cap=args.cap)
            if band == "after"
            else _mid_year_windows(args.year, cap=args.cap)
        )
        rc |= _run_one(band, wins, args=args, write=write)
    if rc == 0 and args.skim_xlsx:
        try:
            medoids = list(load(LOGICAL_SLOT_MEDOIDS))
            metrics_rows = list(load(LOGICAL_SLOT_METRICS))
        except Exception as exc:
            print(f"{SKIM_STEP_ID}: load for skim failed: {exc}", file=sys.stderr)
            return 1
        rc |= _write_dat_parks_skim(medoids, metrics=metrics_rows)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
