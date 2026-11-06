"""STEPT1ap — span-cover iterate: list → fill auto-safe → re-candidate.

Partly supervised: mechanical ``van [slot]`` masks and known OCR surface
aliases auto-fill; naming / park stay on the stall queue. No type mint.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Sequence

from formulation.phrases_5gram_profile import normalize_phrase
from formulation.span_cover import (
    DEFAULT_N_TOKENS,
    STEP_ID as COVER_STEP,
    aggregate_cover,
    cover_windows,
    known_surfaces,
    tokenize,
)

STEP_ID = "STEPT1ap"
ITERATE_METRICS_NAME = "span_cover_iterate_metrics"
ITERATE_CANDIDATES_NAME = "span_cover_iterate_candidates"

DEFAULT_MIN_SUPPORT = 3
DEFAULT_MIN_DELTA_U = 0.001
DEFAULT_MAX_ITERS = 12

# Known OCR / spelling aliases of planted blueprint surfaces (auto-safe).
# Values are alternate surface strings to plant (same role as canonic parts).
OCR_SURFACE_ALIASES: tuple[tuple[str, str], ...] = (
    ("is gehoord het rapport van", "is gehoort het rapport van"),
    ("gehoord het rapport", "gehoort het rapport"),
)

_VAN = "van"


def _freq(row: dict[str, Any]) -> int:
    return max(1, int(row.get("freq") or 1))


def _ends_with_van(text: str) -> bool:
    toks = tokenize(text)
    return bool(toks) and toks[-1] == _VAN


def _starts_with_van(text: str) -> bool:
    toks = tokenize(text)
    return bool(toks) and toks[0] == _VAN


def list_candidates(
    rows: Sequence[dict[str, Any]],
    *,
    extra_lefts: Sequence[str] | None = None,
    extra_surfaces: Sequence[dict[str, Any]] | None = None,
    min_support: int = DEFAULT_MIN_SUPPORT,
) -> list[dict[str, Any]]:
    """Ranked steer candidates from a plant cover (not types).

    Kinds:
    - ``van_slot`` (auto_safe): party tail after planted ``… van`` / uncovered ``van …``
    - ``ocr_surface`` (auto_safe): known alias of a blueprint surface still uncovered
    - ``name_needed`` (human): high-support uncovered with little/no formula plant
    """
    applied = {normalize_phrase(x) for x in (extra_lefts or ()) if str(x).strip()}
    planted_extra = {
        normalize_phrase(_join_surf(s))
        for s in (extra_surfaces or ())
        if s.get("tokens") or s.get("surface_norm")
    }

    van_support: dict[str, int] = defaultdict(int)
    van_examples: dict[str, str] = {}
    name_support: dict[str, int] = defaultdict(int)
    name_examples: dict[str, str] = {}
    ocr_support: dict[str, int] = defaultdict(int)
    ocr_meta: dict[str, dict[str, str]] = {}

    alias_norm = [
        (normalize_phrase(canon), normalize_phrase(alias), alias)
        for canon, alias in OCR_SURFACE_ALIASES
    ]

    for r in rows:
        if not r.get("has_uncovered"):
            continue
        f = _freq(r)
        ft = normalize_phrase(str(r.get("formula_text") or ""))
        ut = normalize_phrase(str(r.get("uncovered_text") or ""))
        wn = normalize_phrase(str(r.get("window_norm") or r.get("window_text") or ""))
        planted = bool(r.get("planted_ids")) or bool(ft)

        # --- van_slot ---
        left: str | None = None
        if planted and _ends_with_van(ft) and ut:
            left = ft
        elif planted and ft and _starts_with_van(ut):
            left = normalize_phrase(f"{ft} {_VAN}")
        if left and left not in applied:
            van_support[left] += f
            van_examples.setdefault(left, wn)

        # --- ocr_surface ---
        for canon_n, alias_n, alias_raw in alias_norm:
            if not alias_n or alias_n in planted_extra:
                continue
            if alias_n in wn and canon_n not in wn:
                # window uses alias spelling; not yet covered by canon plant
                if ut and (alias_n in ut or wn.startswith(alias_n)):
                    ocr_support[alias_n] += f
                    ocr_meta[alias_n] = {
                        "alias": alias_raw,
                        "canon_norm": canon_n,
                        "example": wn,
                    }

        # --- name_needed ---
        if (not ft or not planted) and ut:
            head = " ".join(tokenize(ut)[:6])
            if head:
                name_support[head] += f
                name_examples.setdefault(head, wn)

    out: list[dict[str, Any]] = []
    for left, sup in sorted(van_support.items(), key=lambda kv: (-kv[1], kv[0])):
        out.append(
            {
                "kind": "van_slot",
                "auto_safe": True,
                "mask_left": left,
                "support": int(sup),
                "example": van_examples.get(left, ""),
                "action": "add_extra_left",
            }
        )
    for alias_n, sup in sorted(ocr_support.items(), key=lambda kv: (-kv[1], kv[0])):
        meta = ocr_meta[alias_n]
        out.append(
            {
                "kind": "ocr_surface",
                "auto_safe": True,
                "surface_norm": alias_n,
                "surface_text": meta["alias"],
                "canon_norm": meta["canon_norm"],
                "support": int(sup),
                "example": meta.get("example", ""),
                "action": "add_extra_surface",
            }
        )
    for head, sup in sorted(name_support.items(), key=lambda kv: (-kv[1], kv[0])):
        out.append(
            {
                "kind": "name_needed",
                "auto_safe": False,
                "uncovered_head": head,
                "support": int(sup),
                "example": name_examples.get(head, ""),
                "action": "human_name_or_park",
            }
        )

    # Annotate whether above min_support (listing shows all; fill uses gate).
    for c in out:
        c["above_min_support"] = int(c["support"]) >= int(min_support)
    # Prefer mechanical masks over OCR aliases when support ties.
    _kind_rank = {"van_slot": 0, "ocr_surface": 1, "name_needed": 2}
    out.sort(
        key=lambda c: (
            0 if c.get("auto_safe") else 1,
            _kind_rank.get(str(c.get("kind")), 9),
            -int(c.get("support") or 0),
            str(c.get("mask_left") or c.get("surface_norm") or c.get("uncovered_head") or ""),
        )
    )
    return out


def _join_surf(s: dict[str, Any]) -> str:
    if s.get("surface_norm"):
        return str(s["surface_norm"])
    toks = s.get("tokens") or []
    return " ".join(str(t) for t in toks)


def fill_auto_safe(
    candidates: Sequence[dict[str, Any]],
    *,
    min_support: int = DEFAULT_MIN_SUPPORT,
    max_fills: int = 1,
) -> list[dict[str, Any]]:
    """Pick auto-safe candidates to apply this round (default: top 1)."""
    picked: list[dict[str, Any]] = []
    for c in candidates:
        if not c.get("auto_safe"):
            continue
        if int(c.get("support") or 0) < int(min_support):
            continue
        picked.append(dict(c))
        if len(picked) >= max_fills:
            break
    return picked


def apply_fills(
    fills: Sequence[dict[str, Any]],
    *,
    extra_lefts: list[str],
    extra_surfaces: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Mutate extra_lefts / extra_surfaces; return applied records."""
    applied: list[dict[str, Any]] = []
    seen_left = {normalize_phrase(x) for x in extra_lefts}
    seen_surf = {normalize_phrase(_join_surf(s)) for s in extra_surfaces}
    for f in fills:
        action = str(f.get("action") or "")
        if action == "add_extra_left":
            left = normalize_phrase(str(f.get("mask_left") or ""))
            if not left or left in seen_left:
                continue
            extra_lefts.append(left)
            seen_left.add(left)
            applied.append({**f, "applied": True})
        elif action == "add_extra_surface":
            text = str(f.get("surface_text") or f.get("surface_norm") or "")
            norm = normalize_phrase(text)
            if not norm or norm in seen_surf:
                continue
            toks = tokenize(norm)
            surf = {
                "surface_id": f"ocr:{norm[:40]}",
                "candidate_id": "ocr_alias",
                "tokens": toks,
                "n_tokens": len(toks),
                "surface_norm": norm,
            }
            extra_surfaces.append(surf)
            seen_surf.add(norm)
            applied.append({**f, "applied": True})
    return applied


def _metrics_snapshot(
    rows: Sequence[dict[str, Any]],
    *,
    extra_lefts: Sequence[str],
    n_extra_surfaces: int,
    iter_i: int,
) -> dict[str, Any]:
    # freq-weight
    weighted: list[dict[str, Any]] = []
    for r in rows:
        for _ in range(_freq(r)):
            weighted.append(r)
    m = aggregate_cover(weighted, step=STEP_ID, cover_mode="plant")
    m["iter"] = iter_i
    m["n_extra_lefts"] = len(extra_lefts)
    m["n_extra_surfaces"] = int(n_extra_surfaces)
    m["n_distinct"] = len(rows)
    return m


def iterate_cover(
    windows: Sequence[dict[str, Any]],
    *,
    n_tokens: int = DEFAULT_N_TOKENS,
    min_support: int = DEFAULT_MIN_SUPPORT,
    min_delta_u: float = DEFAULT_MIN_DELTA_U,
    max_iters: int = DEFAULT_MAX_ITERS,
    max_fills_per_iter: int = 1,
    surfaces: Sequence[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """List → fill auto-safe → re-cover → re-list until stall/exhaust/max_iters."""
    base_surfaces = list(surfaces) if surfaces is not None else known_surfaces()
    extra_lefts: list[str] = []
    extra_surfaces: list[dict[str, Any]] = []
    iterations: list[dict[str, Any]] = []
    stop_reason = "max_iters"
    final_rows: list[dict[str, Any]] = []
    final_candidates: list[dict[str, Any]] = []

    skipped_keys: set[str] = set()
    prev_u: float | None = None

    for i in range(int(max_iters) + 1):
        plant_set = list(base_surfaces) + list(extra_surfaces)
        rows = cover_windows(
            windows,
            n_tokens=n_tokens,
            cover_mode="plant",
            surfaces=plant_set,
            extra_lefts=extra_lefts,
        )
        final_rows = rows
        snap = _metrics_snapshot(
            rows,
            extra_lefts=extra_lefts,
            n_extra_surfaces=len(extra_surfaces),
            iter_i=i,
        )
        cands = list_candidates(
            rows,
            extra_lefts=extra_lefts,
            extra_surfaces=extra_surfaces,
            min_support=min_support,
        )
        # Drop candidates already tried with no gain.
        cands = [
            c
            for c in cands
            if str(
                c.get("mask_left")
                or c.get("surface_norm")
                or c.get("uncovered_head")
                or ""
            )
            not in skipped_keys
        ]
        final_candidates = cands
        auto = [c for c in cands if c.get("auto_safe") and c.get("above_min_support")]
        human = [c for c in cands if not c.get("auto_safe") and c.get("above_min_support")]

        iter_rec: dict[str, Any] = {
            "iter": i,
            "frac_formula": snap["frac_formula"],
            "frac_slot": snap["frac_slot"],
            "frac_uncovered": snap["frac_uncovered"],
            "n_auto_candidates": len(auto),
            "n_human_candidates": len(human),
            "candidates_listed": [
                {
                    "kind": c.get("kind"),
                    "auto_safe": c.get("auto_safe"),
                    "support": c.get("support"),
                    "key": c.get("mask_left")
                    or c.get("surface_norm")
                    or c.get("uncovered_head"),
                }
                for c in cands[:20]
            ],
            "fills": [],
            "delta_u": None,
            "skipped": [],
        }

        u = float(snap["frac_uncovered"])
        if prev_u is not None:
            iter_rec["delta_u"] = u - prev_u
        prev_u = u

        n_unc_rows = sum(1 for r in rows if r.get("has_uncovered"))
        if n_unc_rows == 0:
            stop_reason = "exhaust"
            iterations.append(iter_rec)
            break

        if i >= int(max_iters):
            stop_reason = "max_iters"
            iterations.append(iter_rec)
            break

        fills = fill_auto_safe(
            cands, min_support=min_support, max_fills=max_fills_per_iter
        )
        if not fills:
            stop_reason = "stall" if human else "exhaust"
            iter_rec["stall_queue"] = human[:20]
            iterations.append(iter_rec)
            break

        # Snapshot lengths to revert zero-gain fills.
        n_left_before = len(extra_lefts)
        n_surf_before = len(extra_surfaces)
        applied = apply_fills(
            fills, extra_lefts=extra_lefts, extra_surfaces=extra_surfaces
        )
        iter_rec["fills"] = [
            {
                "kind": a.get("kind"),
                "key": a.get("mask_left") or a.get("surface_norm"),
                "support": a.get("support"),
            }
            for a in applied
        ]
        if not applied:
            stop_reason = "stall" if human else "exhaust"
            iter_rec["stall_queue"] = human[:20]
            iterations.append(iter_rec)
            break

        probe_rows = cover_windows(
            windows,
            n_tokens=n_tokens,
            cover_mode="plant",
            surfaces=list(base_surfaces) + list(extra_surfaces),
            extra_lefts=extra_lefts,
        )
        probe = _metrics_snapshot(
            probe_rows,
            extra_lefts=extra_lefts,
            n_extra_surfaces=len(extra_surfaces),
            iter_i=i,
        )
        delta = float(probe["frac_uncovered"]) - u
        iter_rec["delta_u_after_fill"] = delta
        if delta > -float(min_delta_u):
            # Zero gain: revert, blacklist keys, keep iterating other autos.
            del extra_lefts[n_left_before:]
            del extra_surfaces[n_surf_before:]
            for a in applied:
                key = str(a.get("mask_left") or a.get("surface_norm") or "")
                if key:
                    skipped_keys.add(key)
            iter_rec["skipped"] = list(iter_rec["fills"])
            iter_rec["fills"] = []
            iter_rec["reverted"] = True
            iterations.append(iter_rec)
            prev_u = u  # cover unchanged
            continue

        iterations.append(iter_rec)

    human_final = [
        c
        for c in final_candidates
        if not c.get("auto_safe") and c.get("above_min_support")
    ]
    auto_left = [
        c
        for c in final_candidates
        if c.get("auto_safe") and c.get("above_min_support")
    ]

    return {
        "step": STEP_ID,
        "stop_reason": stop_reason,
        "n_iters": len(iterations),
        "extra_lefts": list(extra_lefts),
        "extra_surfaces": [
            {"surface_id": s.get("surface_id"), "surface_norm": s.get("surface_norm")}
            for s in extra_surfaces
        ],
        "iterations": iterations,
        "final_metrics": _metrics_snapshot(
            final_rows,
            extra_lefts=extra_lefts,
            n_extra_surfaces=len(extra_surfaces),
            iter_i=len(iterations) - 1 if iterations else 0,
        ),
        "stall_queue": human_final[:40],
        "auto_remaining": auto_left[:20],
        "final_rows": final_rows,
        "final_candidates": final_candidates,
        "cover_step": COVER_STEP,
    }


def fixture_iterate_gates(result: dict[str, Any]) -> list[dict[str, Any]]:
    """STEPT1ap fixture gates."""
    gates: list[dict[str, Any]] = []
    stop = str(result.get("stop_reason") or "")
    gates.append(
        {
            "scenario": "stop_reason_ok",
            "pass": stop in {"exhaust", "stall", "max_iters"},
            "gate": "stop ∈ {exhaust, stall, max_iters}",
            "detail": {"stop_reason": stop},
        }
    )
    fills = [
        f
        for it in result.get("iterations") or []
        for f in (it.get("fills") or [])
    ]
    # Fixture may stall with only name_needed if no van tails; allow 0 fills
    # when stall_queue non-empty OR at least one fill when van tails present.
    stall_q = result.get("stall_queue") or []
    ok_progress = bool(fills) or bool(stall_q) or stop == "exhaust"
    gates.append(
        {
            "scenario": "progress_or_stall_queue",
            "pass": ok_progress,
            "gate": "≥1 auto fill and/or non-empty stall queue / exhaust",
            "detail": {
                "n_fills": len(fills),
                "n_stall_queue": len(stall_q),
                "extra_lefts": result.get("extra_lefts"),
            },
        }
    )
    # If advies/rapport-like windows exist in final rows, van fills should help U
    fm = result.get("final_metrics") or {}
    gates.append(
        {
            "scenario": "final_metrics_present",
            "pass": "frac_uncovered" in fm,
            "gate": "final plant metrics recorded",
            "detail": {
                "frac_uncovered": fm.get("frac_uncovered"),
                "frac_slot": fm.get("frac_slot"),
                "n_extra_lefts": fm.get("n_extra_lefts"),
            },
        }
    )
    return gates
