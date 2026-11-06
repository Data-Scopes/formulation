"""STEPT_decision_g/h/i/j/k/l — shared frame lefts → slot-soup cliff (mid + after).

1. Propose / use baked **frame** lefts (``apply_left_slots``).
2. Extract **fills** after the matching left.
3. Cliff-medoid the fill soup (execution / mid-content formulas).

Same machine for both bands; only baked lefts + auto-safe rules differ.
STEPT_decision_h/i: durable after **slot** lefts in ``BAKED_AFTER_SLOT_LEFTS``.
STEPT_decision_j: human skim xlsx of ``dat_slot`` parks (not the jsonl).
STEPT_decision_k: human skim xlsx of ``mits_deesen_slot`` parks.
STEPT_decision_l: human **role** skim of ``mits_deesen_slot`` (decision vs sequel).
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Sequence

import pandas as pd

from formulation.after_decision import (
    ARMS as AFTER_ARMS,
    BAKED_AFTER_LEFTS,
    mask_after_slots,
)
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
    apply_left_slots,
    arm_metrics,
    run_arm,
)
from formulation.mid_band import (
    ARM as MID_ARM,
    BAKED_MID_LEFTS,
    CANONIC_HOUDENDE,
    CANONIC_REQUESTE_VAN,
    CANONIC_RESOLUTIE_VAN,
    CANONIC_WAARBIJ,
    CANONIC_WAERBY,
    mask_mid_slots,
)
from formulation.phrases_5gram_profile import normalize_phrase

STEP_ID = "STEPT_decision_g"
LOGICAL_SLOT_MEDOIDS = "spine_slot_medoids"
LOGICAL_SLOT_METRICS = "spine_slot_metrics"
LOGICAL_LEFT_CANDIDATES = "spine_left_candidates"

# STEPT_decision_j/k — after slot park skims (human surface; jsonl = machine-only).
SKIM_STEP_ID = "STEPT_decision_j"
SKIM_XLSX_NAME = "spine_dat_parks_skim_xlsx"
DAT_SLOT_ARM = "dat_slot"
MITS_SKIM_STEP_ID = "STEPT_decision_k"
MITS_SKIM_XLSX_NAME = "spine_mits_parks_skim_xlsx"
MITS_SLOT_ARM = "mits_deesen_slot"
ROLE_SKIM_STEP_ID = "STEPT_decision_l"
ROLE_SKIM_XLSX_NAME = "spine_mits_role_skim_xlsx"
SKIM_COLUMNS = (
    "human_steer",
    "human_note",
    "kept",
    "rank",
    "freq",
    "cluster_size",
    "rel_gap_to_next",
    "cliff_cut_rank",
    "medoid_id",
    "medoid_norm",
    "medoid_text",
    "n_variants",
    "variant_sample",
    "arm",
)
ROLE_SKIM_COLUMNS = (
    "human_role",
    "human_steer",
    "human_note",
    "kept",
    "rank",
    "freq",
    "cluster_size",
    "rel_gap_to_next",
    "cliff_cut_rank",
    "medoid_id",
    "medoid_norm",
    "medoid_text",
    "n_variants",
    "variant_sample",
    "arm",
)

# STEPT_decision_h/i: year-1780 after slot-soup lefts (exec + OCR + dat-dispatch).
# Longer multi-token forms first conceptually; apply_left_slots sorts by length.
BAKED_AFTER_SLOT_LEFTS: tuple[str, ...] = (
    "consenteeren in",
    "consentirin in",  # OCR sibling
    "versoeken den",
    "versoeken de",
    "lasten den",
    "lasten de",
    "requeste gesonden",  # STEPT_decision_i: dat-dispatch KEEP
    "missive gesteld",  # STEPT_decision_i: dat-dispatch KEEP
    "committeeren",
    "eligeeren",
    "versoeken",  # STEPT_decision_i: bare extra (after multi-token)
    "lasten",  # STEPT_decision_i: bare extra (after multi-token)
)

DEFAULT_MIN_SUPPORT = 5
DEFAULT_MIN_NEXT_TYPES = 2
DEFAULT_MAX_PREFIX_TOKENS = 4
DEFAULT_MAX_ITERS = 8
DEFAULT_MAX_FILLS_PER_ITER = 4
DEFAULT_SLOT_FORMULA_TOKENS = 3

_SLOT = "[slot]"
# Closed-class preps after ``dat`` (not articles den/de — those are content).
_DAT_PREPS = frozenset(
    {"aan", "van", "in", "te", "ten", "ter", "tot", "by", "bij"}
)
_AFTER_AUTO_EXACT = frozenset(
    {
        "dat copie van",
        "mits deesen",
        "mits deesen te",
        "dat aan",
        "dat van",
        "dat in",
        "dat te",
        "dat ten",
        "dat ter",
        "dat tot",
    }
)
_MID_AUTO_EXACT = frozenset(
    {
        CANONIC_HOUDENDE,
        CANONIC_WAARBIJ,
        CANONIC_WAERBY,
        CANONIC_RESOLUTIE_VAN,
        CANONIC_REQUESTE_VAN,
        "resolutien van",
        "op de requeste van",
        "de requeste van",
    }
)
# Execution / content heads that auto-safe as *slot* lefts (second pass).
_SLOT_AUTO_VERBS = frozenset(
    {
        "consentiren",
        "consenteeren",
        "versoeken",
        "committeeren",
        "lasten",
        "eligeeren",
        "accordeeren",
        "authoriseeren",
        "authoriseren",
        "interineeren",
        "advertentie",
        "versoek",
        "afgewezen",
        "geconvenieert",
        "gerescribeert",
        "gesonden",
        "gesteld",
    }
)


def tokenize(text: str) -> list[str]:
    return [t for t in normalize_phrase(text).split() if t]


def _freq(row: dict[str, Any]) -> int:
    try:
        return max(1, int(row.get("freq") or 1))
    except (TypeError, ValueError):
        return 1


def _raw_text(row: dict[str, Any]) -> str:
    return str(row.get("window_text") or row.get("window_norm") or "")


def baked_lefts_for_band(band: str) -> tuple[str, ...]:
    if band == "after":
        return tuple(BAKED_AFTER_LEFTS)
    if band == "mid":
        # Include ref canonics as lefts for extract (mask collapses whole key).
        return (
            *BAKED_MID_LEFTS,
            CANONIC_RESOLUTIE_VAN,
            CANONIC_REQUESTE_VAN,
            "resolutien van",
            "op de requeste van",
            "de requeste van",
        )
    raise ValueError(f"unknown band {band!r}")


def is_auto_safe_frame_left(left: str, *, band: str) -> bool:
    n = normalize_phrase(left)
    if not n:
        return False
    if band == "mid":
        return n in _MID_AUTO_EXACT or n in {
            CANONIC_HOUDENDE,
            CANONIC_WAARBIJ,
            CANONIC_RESOLUTIE_VAN,
            CANONIC_REQUESTE_VAN,
        }
    # after
    if n in _AFTER_AUTO_EXACT:
        return True
    toks = n.split()
    if len(toks) == 2 and toks[0] == "dat" and toks[1] in _DAT_PREPS:
        return True
    if n.startswith("mits deesen") and len(toks) <= 3:
        if len(toks) == 2:
            return True
        if len(toks) == 3 and toks[2] in _DAT_PREPS | {"te"}:
            return True
    if n == "dat copie van" or (
        n.startswith("dat copie van") and len(toks) <= 4
    ):
        return True
    return False


def is_auto_safe_slot_left(left: str) -> bool:
    toks = normalize_phrase(left).split()
    if not toks:
        return False
    return toks[0].lower() in _SLOT_AUTO_VERBS or normalize_phrase(left) in _SLOT_AUTO_VERBS


def propose_frame_lefts(
    windows: Sequence[dict[str, Any]],
    *,
    band: str,
    already: Sequence[str] | None = None,
    min_support: int = DEFAULT_MIN_SUPPORT,
    min_next_types: int = DEFAULT_MIN_NEXT_TYPES,
    max_prefix_tokens: int = DEFAULT_MAX_PREFIX_TOKENS,
) -> list[dict[str, Any]]:
    """Prefixes with support + next-token variety → frame-left candidates."""
    baked = baked_lefts_for_band(band)
    applied = {
        normalize_phrase(x)
        for x in (*(already or ()), *baked)
        if str(x).strip()
    }

    stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"support": 0, "next": Counter(), "example": "", "arm": ""}
    )

    for w in windows:
        toks = tokenize(_raw_text(w))
        if len(toks) < 2:
            continue
        f = _freq(w)
        arm = str(w.get("arm") or band)
        max_l = min(int(max_prefix_tokens), len(toks) - 1)
        for L in range(1, max_l + 1):
            pref = " ".join(toks[:L])
            nxt = toks[L]
            bucket = stats[pref]
            bucket["support"] = int(bucket["support"]) + f
            bucket["next"][nxt] += f
            bucket["arm"] = arm
            if not bucket["example"]:
                bucket["example"] = " ".join(toks[: min(12, len(toks))])

    out: list[dict[str, Any]] = []
    for pref, st in stats.items():
        pref_n = normalize_phrase(pref)
        if not pref_n or pref_n in applied:
            continue
        if any(pref_n.startswith(a + " ") or pref_n == a for a in applied):
            continue
        sup = int(st["support"])
        next_c: Counter[str] = st["next"]
        n_types = len(next_c)
        if sup < int(min_support) or n_types < int(min_next_types):
            continue
        out.append(
            {
                "kind": "frame_left",
                "band": band,
                "arm": st.get("arm") or band,
                "mask_left": pref_n,
                "support": sup,
                "n_next_types": n_types,
                "top_next": next_c.most_common(3),
                "example": st["example"],
                "auto_safe": is_auto_safe_frame_left(pref_n, band=band),
                "action": "add_extra_left",
            }
        )

    out.sort(
        key=lambda c: (
            0 if c.get("auto_safe") else 1,
            -len(str(c.get("mask_left") or "").split()),
            -int(c.get("support") or 0),
            str(c.get("mask_left") or ""),
        )
    )
    pruned: list[dict[str, Any]] = []
    kept: list[str] = []
    for c in out:
        left = str(c["mask_left"])
        if any(left == s or left.startswith(s + " ") for s in kept):
            continue
        if any(s.startswith(left + " ") for s in kept):
            continue
        pruned.append(c)
        kept.append(left)
    return pruned


def fill_auto_safe(
    candidates: Sequence[dict[str, Any]],
    *,
    min_support: int = DEFAULT_MIN_SUPPORT,
    max_fills: int = DEFAULT_MAX_FILLS_PER_ITER,
    predicate: Callable[[dict[str, Any]], bool] | None = None,
) -> list[dict[str, Any]]:
    pred = predicate or (lambda c: bool(c.get("auto_safe")))
    picked: list[dict[str, Any]] = []
    for c in candidates:
        if not pred(c):
            continue
        if int(c.get("support") or 0) < int(min_support):
            continue
        picked.append(dict(c))
        if len(picked) >= max_fills:
            break
    return picked


def apply_left_fills(
    fills: Sequence[dict[str, Any]],
    *,
    extra_lefts: list[str],
) -> list[dict[str, Any]]:
    applied: list[dict[str, Any]] = []
    seen = {normalize_phrase(x) for x in extra_lefts}
    for f in fills:
        left = normalize_phrase(str(f.get("mask_left") or ""))
        if not left or left in seen:
            continue
        extra_lefts.append(left)
        seen.add(left)
        applied.append({**f, "applied": True})
    return applied


def iterate_frame_lefts(
    windows: Sequence[dict[str, Any]],
    *,
    band: str,
    min_support: int = DEFAULT_MIN_SUPPORT,
    min_next_types: int = DEFAULT_MIN_NEXT_TYPES,
    max_prefix_tokens: int = DEFAULT_MAX_PREFIX_TOKENS,
    max_iters: int = DEFAULT_MAX_ITERS,
    max_fills_per_iter: int = DEFAULT_MAX_FILLS_PER_ITER,
) -> dict[str, Any]:
    extra_lefts: list[str] = []
    iterations: list[dict[str, Any]] = []
    stop = "exhaust"
    last_cands: list[dict[str, Any]] = []

    for i in range(int(max_iters)):
        cands = propose_frame_lefts(
            windows,
            band=band,
            already=extra_lefts,
            min_support=min_support,
            min_next_types=min_next_types,
            max_prefix_tokens=max_prefix_tokens,
        )
        last_cands = cands
        fills = fill_auto_safe(
            cands, min_support=min_support, max_fills=max_fills_per_iter
        )
        applied = apply_left_fills(fills, extra_lefts=extra_lefts)
        iterations.append(
            {
                "iter": i,
                "n_candidates": len(cands),
                "n_applied": len(applied),
                "applied_lefts": [a.get("mask_left") for a in applied],
            }
        )
        if not applied:
            stop = "stall" if cands else "exhaust"
            break
    else:
        stop = "max_iters"

    all_lefts = list(baked_lefts_for_band(band)) + list(extra_lefts)
    return {
        "step": STEP_ID,
        "band": band,
        "stop": stop,
        "extra_lefts": list(extra_lefts),
        "all_lefts": all_lefts,
        "iterations": iterations,
        "stall_queue": [c for c in last_cands if not c.get("auto_safe")],
        "last_candidates": last_cands,
    }


def extract_slot_fill(
    text: str,
    lefts: Sequence[str],
) -> tuple[str, str] | None:
    """Return (left, fill) for the longest matching left; None if no fill."""
    s = normalize_phrase(text)
    if not s.strip():
        return None
    ordered = sorted(
        {normalize_phrase(x) for x in lefts if str(x).strip()},
        key=lambda x: (-len(x.split()), x),
    )
    for left in ordered:
        if not left or left not in s:
            continue
        # Match left at a token boundary, take the tail after it.
        m = re.search(rf"(?i)\b{re.escape(left)}\b\W*(.*)$", s)
        if not m:
            continue
        fill = normalize_phrase(m.group(1) or "")
        if not fill or fill == _SLOT:
            continue
        return left, fill
    return None


def slot_windows_from_frames(
    windows: Sequence[dict[str, Any]],
    lefts: Sequence[str],
) -> list[dict[str, Any]]:
    """Build fill-soup rows from raw windows cut on frame lefts."""
    buckets: dict[tuple[str, str], dict[str, Any]] = {}
    for w in windows:
        raw = _raw_text(w)
        hit = extract_slot_fill(raw, lefts)
        if hit is None:
            continue
        left, fill = hit
        arm = f"{w.get('arm') or 'x'}_slot"
        key = (arm, fill)
        f = _freq(w)
        if key not in buckets:
            buckets[key] = {
                "window_id": f"slot_{len(buckets):04d}",
                "arm": arm,
                "source": str(w.get("source") or "slot"),
                "freq": f,
                "window_text": fill,
                "window_norm": fill,
                "frame_left": left,
                "parent_id": w.get("window_id"),
            }
        else:
            buckets[key]["freq"] = int(buckets[key]["freq"]) + f
    return list(buckets.values())


def mask_slot_fill(
    text: str,
    *,
    extra_lefts: Sequence[str] | None = None,
    band: str | None = "after",
) -> str:
    """Light second-pass mask: known verb/content head → ``head [slot]``.

    STEPT_decision_h: ``BAKED_AFTER_SLOT_LEFTS`` always apply on after band
    (and when band is omitted). Mid keeps auto-verb / extra only.
    """
    s = normalize_phrase(text)
    if not s.strip():
        return s
    lefts: list[str] = []
    if band in (None, "after"):
        lefts.extend(BAKED_AFTER_SLOT_LEFTS)
    lefts.extend(extra_lefts or ())
    # Single-token verb heads from auto list (discovery residual).
    lefts.extend(sorted(_SLOT_AUTO_VERBS, key=lambda x: (-len(x), x)))
    hit = apply_left_slots(s, lefts)
    return hit if hit is not None else s


def run_slot_soup(
    slot_windows: Sequence[dict[str, Any]],
    *,
    band: str,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_SLOT_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
    extra_slot_lefts: Sequence[str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Cliff per slot arm (``{frame_arm}_slot``)."""
    tagged: list[dict[str, Any]] = []
    arms: set[str] = set()
    for w in slot_windows:
        row = dict(w)
        arm = str(row.get("arm") or f"{band}_slot")
        arms.add(arm)
        raw = str(row.get("window_text") or "")
        row["window_norm"] = mask_slot_fill(
            raw, extra_lefts=extra_slot_lefts, band=band
        )
        row["arm"] = arm
        tagged.append(row)

    by_arm: dict[str, list[dict[str, Any]]] = {}
    for arm in sorted(arms):
        by_arm[arm] = run_arm(
            tagged,
            arm,
            distance_threshold=distance_threshold,
            formula_tokens=formula_tokens,
            min_keep=min_keep,
            max_keep=max_keep,
            min_rel_gap=min_rel_gap,
        )
    return by_arm


def slot_soup_metrics(
    by_arm: dict[str, list[dict[str, Any]]],
    slot_windows: Sequence[dict[str, Any]],
    *,
    band: str,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for arm, rows in sorted(by_arm.items()):
        n_win = sum(1 for w in slot_windows if str(w.get("arm") or "") == arm)
        m = arm_metrics(
            rows,
            arm=arm,
            n_windows=n_win,
            distance_threshold=distance_threshold,
            step=STEP_ID,
        )
        m["spine"] = "slot_soup"
        m["band"] = band
        out.append(m)
    return out


def run_band_pipeline(
    windows: Sequence[dict[str, Any]],
    *,
    band: str,
    min_support: int = DEFAULT_MIN_SUPPORT,
    formula_tokens: int = DEFAULT_SLOT_FORMULA_TOKENS,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> dict[str, Any]:
    """Frame iterate → extract fills → slot cliff."""
    frame = iterate_frame_lefts(
        windows, band=band, min_support=min_support
    )
    lefts = frame["all_lefts"]
    slots = slot_windows_from_frames(windows, lefts)
    # Second pass: propose lefts on fills (verb heads).
    already_slot = (
        list(BAKED_AFTER_SLOT_LEFTS) if band == "after" else []
    )
    slot_propose = propose_frame_lefts(
        slots,
        band=band,
        already=already_slot,
        min_support=max(2, min_support // 2),
        min_next_types=2,
        max_prefix_tokens=2,
    )
    # Re-tag auto_safe for slot verbs.
    for c in slot_propose:
        c["auto_safe"] = is_auto_safe_slot_left(str(c.get("mask_left") or ""))
        c["kind"] = "slot_left"
    slot_extra: list[str] = []
    apply_left_fills(
        fill_auto_safe(slot_propose, min_support=2, max_fills=8),
        extra_lefts=slot_extra,
    )
    by_arm = run_slot_soup(
        slots,
        band=band,
        formula_tokens=formula_tokens,
        distance_threshold=distance_threshold,
        extra_slot_lefts=slot_extra,
    )
    return {
        "band": band,
        "frame": frame,
        "slot_windows": slots,
        "slot_extra_lefts": slot_extra,
        "slot_candidates": slot_propose,
        "by_arm": by_arm,
        "metrics": slot_soup_metrics(
            by_arm, slots, band=band, distance_threshold=distance_threshold
        ),
    }


def fixture_gates_after(result: dict[str, Any]) -> list[dict[str, Any]]:
    """After fixture: mits frame + slot soup recovers committeeren/consentiren."""
    gates: list[dict[str, Any]] = []
    slots = result.get("slot_windows") or []
    by_arm = result.get("by_arm") or {}
    mits_slots = [w for w in slots if "mits" in str(w.get("arm") or "")]
    gates.append(
        {
            "scenario": "after_mits_slot_fills",
            "gate": "mits windows yield slot fills",
            "pass": len(mits_slots) >= 1,
            "detail": {"n_mits_slot": len(mits_slots)},
        }
    )
    kept_norms = [
        str(r.get("medoid_norm") or "")
        for rows in by_arm.values()
        for r in rows
        if r.get("kept")
    ]
    blob = " ".join(kept_norms).lower()
    hit = any(
        v in blob
        for v in (
            "committeeren",
            "consentiren",
            "consenteeren",
            "versoeken",
            "lasten",
        )
    )
    gates.append(
        {
            "scenario": "after_exec_bubbles",
            "gate": "kept slot medoid carries exec verb (appoint/consent/…)",
            "pass": hit,
            "detail": {"kept_norms": kept_norms[:8]},
        }
    )
    return gates


def fixture_gates_mid(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Mid fixture: houdende fills → advertentie / content bubble."""
    gates: list[dict[str, Any]] = []
    slots = result.get("slot_windows") or []
    by_arm = result.get("by_arm") or {}
    houdende_fills = [
        w
        for w in slots
        if str(w.get("frame_left") or "").startswith("houdende")
    ]
    gates.append(
        {
            "scenario": "mid_houdende_fills",
            "gate": "houdende windows yield slot fills",
            "pass": len(houdende_fills) >= 1,
            "detail": {"n": len(houdende_fills)},
        }
    )
    kept_norms = [
        str(r.get("medoid_norm") or "")
        for rows in by_arm.values()
        for r in rows
        if r.get("kept")
    ]
    blob = " ".join(kept_norms).lower()
    hit = "advertentie" in blob or "[slot]" in blob
    gates.append(
        {
            "scenario": "mid_content_bubbles",
            "gate": "kept slot medoid carries advertentie / slotted content",
            "pass": bool(kept_norms) and hit,
            "detail": {"kept_norms": kept_norms[:8]},
        }
    )
    return gates


def filter_dat_slot_medoids(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep ``dat_slot`` arm only (STEPT_decision_j skim queue)."""
    return [r for r in rows if str(r.get("arm") or "") == DAT_SLOT_ARM]


def dat_parks_skim_rows(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Flatten ``dat_slot`` medoids for Excel skim; steer/note blank.

    Parks are the triage queue; kept rows stay as cliff contrast.
    """
    out: list[dict[str, Any]] = []
    for r in filter_dat_slot_medoids(rows):
        variants = r.get("variant_sample") or []
        if isinstance(variants, list):
            var_s = " | ".join(str(v)[:80] for v in variants[:5])
        else:
            var_s = str(variants)
        out.append(
            {
                "human_steer": r.get("human_steer") or "",
                "human_note": r.get("human_note") or "",
                "kept": bool(r.get("kept")),
                "rank": int(r.get("rank") or 0),
                "freq": int(r.get("freq") or 0),
                "cluster_size": int(r.get("cluster_size") or 0),
                "rel_gap_to_next": float(r.get("rel_gap_to_next") or 0.0),
                "cliff_cut_rank": int(r.get("cliff_cut_rank") or 0),
                "medoid_id": r.get("medoid_id"),
                "medoid_norm": r.get("medoid_norm"),
                "medoid_text": r.get("medoid_text"),
                "n_variants": int(r.get("n_variants") or 0),
                "variant_sample": var_s,
                "arm": r.get("arm") or DAT_SLOT_ARM,
            }
        )
    out.sort(key=lambda r: (0 if r["kept"] else 1, int(r["rank"])))
    return out


def write_dat_parks_skim_xlsx(
    path: Path | str,
    rows: Sequence[dict[str, Any]],
    *,
    metrics: Sequence[dict[str, Any]] | None = None,
) -> Path:
    """Human-readable ``dat_slot`` park skim workbook (steer columns blank)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(dat_parks_skim_rows(rows), columns=list(SKIM_COLUMNS))
    guide = pd.DataFrame(
        [
            {
                "field": "human_steer",
                "values": "name | park | merge | split | undecided",
                "note": "Inventory only — prior catalogue / polarity = compare later",
            },
            {
                "field": "human_note",
                "values": "free text",
                "note": "Canonic sketch / merge target / why park",
            },
            {
                "field": "kept",
                "values": "True = cliff keep; False = park by sieve",
                "note": "Steer parks first (gerescribeert / resolutie gesonden…); kept = contrast",
            },
            {
                "field": "arm",
                "values": DAT_SLOT_ARM,
                "note": "After-slot dat fills only; mits parks are a separate fork",
            },
            {
                "field": "principle",
                "values": "combination mass → bubble → name",
                "note": "Act as if prior phrase typology does not exist; no bake this step",
            },
        ]
    )
    meta_rows: list[dict[str, str]] = []
    for m in metrics or []:
        if str(m.get("arm") or "") not in ("", DAT_SLOT_ARM) and "dat" not in str(
            m.get("arm") or ""
        ):
            continue
        for k, v in m.items():
            meta_rows.append(
                {"arm": str(m.get("arm") or ""), "key": k, "value": str(v)}
            )
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="medoids", index=False)
        guide.to_excel(writer, sheet_name="guide", index=False)
        if meta_rows:
            pd.DataFrame(meta_rows).to_excel(
                writer, sheet_name="metrics", index=False
            )
    return path


def dat_parks_skim_gates(
    rows: Sequence[dict[str, Any]],
    skim_rows: Sequence[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Emit gates for STEPT_decision_j (no bake / no auto-steer)."""
    skim = list(skim_rows) if skim_rows is not None else dat_parks_skim_rows(rows)
    gates: list[dict[str, Any]] = []
    arms = {str(r.get("arm") or "") for r in skim}
    gates.append(
        {
            "scenario": "dat_slot_only",
            "gate": "skim rows are dat_slot only",
            "pass": bool(skim) and arms == {DAT_SLOT_ARM},
            "detail": {"n": len(skim), "arms": sorted(arms)},
        }
    )
    n_park = sum(1 for r in skim if not r.get("kept"))
    gates.append(
        {
            "scenario": "parks_present",
            "gate": "at least one park row (triage queue)",
            "pass": n_park >= 1,
            "detail": {"n_park": n_park, "n_kept": len(skim) - n_park},
        }
    )
    blank = all(
        (r.get("human_steer") in (None, ""))
        and (r.get("human_note") in (None, ""))
        for r in skim
    )
    gates.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer / human_note blank on emit",
            "pass": blank,
            "detail": {"n": len(skim)},
        }
    )
    return gates


def filter_mits_slot_medoids(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep ``mits_deesen_slot`` arm only (STEPT_decision_k skim queue)."""
    return [r for r in rows if str(r.get("arm") or "") == MITS_SLOT_ARM]


def mits_parks_skim_rows(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Flatten ``mits_deesen_slot`` medoids for Excel skim; steer/note blank.

    Parks are the triage queue; kept rows stay as cliff contrast.
    Baked exec lefts may still appear as parks under keep-2.
    """
    out: list[dict[str, Any]] = []
    for r in filter_mits_slot_medoids(rows):
        variants = r.get("variant_sample") or []
        if isinstance(variants, list):
            var_s = " | ".join(str(v)[:80] for v in variants[:5])
        else:
            var_s = str(variants)
        out.append(
            {
                "human_steer": r.get("human_steer") or "",
                "human_note": r.get("human_note") or "",
                "kept": bool(r.get("kept")),
                "rank": int(r.get("rank") or 0),
                "freq": int(r.get("freq") or 0),
                "cluster_size": int(r.get("cluster_size") or 0),
                "rel_gap_to_next": float(r.get("rel_gap_to_next") or 0.0),
                "cliff_cut_rank": int(r.get("cliff_cut_rank") or 0),
                "medoid_id": r.get("medoid_id"),
                "medoid_norm": r.get("medoid_norm"),
                "medoid_text": r.get("medoid_text"),
                "n_variants": int(r.get("n_variants") or 0),
                "variant_sample": var_s,
                "arm": r.get("arm") or MITS_SLOT_ARM,
            }
        )
    out.sort(key=lambda r: (0 if r["kept"] else 1, int(r["rank"])))
    return out


def write_mits_parks_skim_xlsx(
    path: Path | str,
    rows: Sequence[dict[str, Any]],
    *,
    metrics: Sequence[dict[str, Any]] | None = None,
) -> Path:
    """Human-readable ``mits_deesen_slot`` park skim workbook."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(mits_parks_skim_rows(rows), columns=list(SKIM_COLUMNS))
    guide = pd.DataFrame(
        [
            {
                "field": "human_steer",
                "values": "name | park | merge | split | undecided",
                "note": "Inventory only — prior catalogue / polarity = compare later",
            },
            {
                "field": "human_note",
                "values": "free text",
                "note": "Canonic sketch / merge target / why park",
            },
            {
                "field": "kept",
                "values": "True = cliff keep; False = park by sieve",
                "note": "Steer parks first (committeeren / lasten / eligeeren…); kept = contrast",
            },
            {
                "field": "arm",
                "values": MITS_SLOT_ARM,
                "note": "After-slot mits fills only; dat parks = STEPT_decision_j",
            },
            {
                "field": "baked_note",
                "values": "committeeren / lasten / eligeeren already in BAKED_AFTER_SLOT_LEFTS",
                "note": "Park under keep-2 ≠ missing bake; naming = typology call, not remask",
            },
            {
                "field": "principle",
                "values": "combination mass → bubble → name",
                "note": "Act as if prior phrase typology does not exist; no bake this step",
            },
        ]
    )
    meta_rows: list[dict[str, str]] = []
    for m in metrics or []:
        arm = str(m.get("arm") or "")
        if arm not in ("", MITS_SLOT_ARM) and "mits" not in arm:
            continue
        for k, v in m.items():
            meta_rows.append(
                {"arm": arm, "key": k, "value": str(v)}
            )
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="medoids", index=False)
        guide.to_excel(writer, sheet_name="guide", index=False)
        if meta_rows:
            pd.DataFrame(meta_rows).to_excel(
                writer, sheet_name="metrics", index=False
            )
    return path


def mits_parks_skim_gates(
    rows: Sequence[dict[str, Any]],
    skim_rows: Sequence[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Emit gates for STEPT_decision_k (no bake / no auto-steer)."""
    skim = list(skim_rows) if skim_rows is not None else mits_parks_skim_rows(rows)
    gates: list[dict[str, Any]] = []
    arms = {str(r.get("arm") or "") for r in skim}
    gates.append(
        {
            "scenario": "mits_slot_only",
            "gate": "skim rows are mits_deesen_slot only",
            "pass": bool(skim) and arms == {MITS_SLOT_ARM},
            "detail": {"n": len(skim), "arms": sorted(arms)},
        }
    )
    n_park = sum(1 for r in skim if not r.get("kept"))
    gates.append(
        {
            "scenario": "parks_present",
            "gate": "at least one park row (triage queue)",
            "pass": n_park >= 1,
            "detail": {"n_park": n_park, "n_kept": len(skim) - n_park},
        }
    )
    blank = all(
        (r.get("human_steer") in (None, ""))
        and (r.get("human_note") in (None, ""))
        for r in skim
    )
    gates.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer / human_note blank on emit",
            "pass": blank,
            "detail": {"n": len(skim)},
        }
    )
    return gates


def mits_role_skim_rows(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Flatten ``mits_deesen_slot`` medoids for role skim; role/steer blank.

    Primary call = ``human_role`` (decision | sequel | content | undecided).
    Naming via ``human_steer`` stays secondary / later.
    """
    out: list[dict[str, Any]] = []
    for r in filter_mits_slot_medoids(rows):
        variants = r.get("variant_sample") or []
        if isinstance(variants, list):
            var_s = " | ".join(str(v)[:80] for v in variants[:5])
        else:
            var_s = str(variants)
        out.append(
            {
                "human_role": r.get("human_role") or "",
                "human_steer": r.get("human_steer") or "",
                "human_note": r.get("human_note") or "",
                "kept": bool(r.get("kept")),
                "rank": int(r.get("rank") or 0),
                "freq": int(r.get("freq") or 0),
                "cluster_size": int(r.get("cluster_size") or 0),
                "rel_gap_to_next": float(r.get("rel_gap_to_next") or 0.0),
                "cliff_cut_rank": int(r.get("cliff_cut_rank") or 0),
                "medoid_id": r.get("medoid_id"),
                "medoid_norm": r.get("medoid_norm"),
                "medoid_text": r.get("medoid_text"),
                "n_variants": int(r.get("n_variants") or 0),
                "variant_sample": var_s,
                "arm": r.get("arm") or MITS_SLOT_ARM,
            }
        )
    out.sort(key=lambda r: (0 if r["kept"] else 1, int(r["rank"])))
    return out


def write_mits_role_skim_xlsx(
    path: Path | str,
    rows: Sequence[dict[str, Any]],
    *,
    metrics: Sequence[dict[str, Any]] | None = None,
) -> Path:
    """Human-readable ``mits_deesen_slot`` role skim workbook."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(mits_role_skim_rows(rows), columns=list(ROLE_SKIM_COLUMNS))
    guide = pd.DataFrame(
        [
            {
                "field": "human_role",
                "values": "decision | sequel | content | undecided",
                "note": "Human last — blank on emit; agent proposals stay out of this sheet",
            },
            {
                "field": "decision",
                "values": "mechanism: SG stance after mits deesen",
                "note": "Witnesses e.g. consenteeren / accordeeren / approbeeren — not a closed list",
            },
            {
                "field": "sequel",
                "values": "mechanism: follow-on action after decide",
                "note": "Witnesses e.g. versoeken / committeeren / lasten / eligeeren",
            },
            {
                "field": "content",
                "values": "thin / non-head fill",
                "note": "Not clearly decision or sequel mechanism",
            },
            {
                "field": "human_steer",
                "values": "name | park | merge | split | undecided",
                "note": "Secondary — blank unless merge/OCR twin; no naming this step",
            },
            {
                "field": "human_note",
                "values": "free text",
                "note": "Why this mechanism / merge target — not a canonic name",
            },
            {
                "field": "kept",
                "values": "True = cliff keep; False = park by sieve",
                "note": "Cliff mass = mechanism evidence; KEEP already spans both mechanisms",
            },
            {
                "field": "arm",
                "values": MITS_SLOT_ARM,
                "note": "After-slot mits fills only; dual soup deferred",
            },
            {
                "field": "principle",
                "values": "mechanism → human label → name later",
                "note": "No bake / no auto-role / no single mits type this step",
            },
        ]
    )
    meta_rows: list[dict[str, str]] = []
    for m in metrics or []:
        arm = str(m.get("arm") or "")
        if arm not in ("", MITS_SLOT_ARM) and "mits" not in arm:
            continue
        for k, v in m.items():
            meta_rows.append({"arm": arm, "key": k, "value": str(v)})
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="medoids", index=False)
        guide.to_excel(writer, sheet_name="guide", index=False)
        if meta_rows:
            pd.DataFrame(meta_rows).to_excel(
                writer, sheet_name="metrics", index=False
            )
    return path


def mits_role_skim_gates(
    rows: Sequence[dict[str, Any]],
    skim_rows: Sequence[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Emit gates for STEPT_decision_l (no bake / no auto-role)."""
    skim = list(skim_rows) if skim_rows is not None else mits_role_skim_rows(rows)
    gates: list[dict[str, Any]] = []
    arms = {str(r.get("arm") or "") for r in skim}
    gates.append(
        {
            "scenario": "mits_slot_only",
            "gate": "skim rows are mits_deesen_slot only",
            "pass": bool(skim) and arms == {MITS_SLOT_ARM},
            "detail": {"n": len(skim), "arms": sorted(arms)},
        }
    )
    gates.append(
        {
            "scenario": "rows_present",
            "gate": "at least one mits_deesen_slot row",
            "pass": len(skim) >= 1,
            "detail": {"n": len(skim)},
        }
    )
    blank = all(
        (r.get("human_role") in (None, ""))
        and (r.get("human_steer") in (None, ""))
        and (r.get("human_note") in (None, ""))
        for r in skim
    )
    gates.append(
        {
            "scenario": "no_auto_role",
            "gate": "human_role / human_steer / human_note blank on emit",
            "pass": blank,
            "detail": {"n": len(skim)},
        }
    )
    return gates


