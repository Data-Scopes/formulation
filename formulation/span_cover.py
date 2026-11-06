"""STEPT1ao — span-cover by planting known surfaces (+ named masks).

Label opening tokens as ``formula`` / ``slot`` / ``uncovered``. Default polarity:
unmarked until positively marked. Formula marks come from planted blueprint/named
opener canonics and from named ``mask_opening_slots`` skeletons. Uncovered = gaps.
Legacy STEPT1an formula-head truncate remains available as ``cover_mode="head_truncate"``.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

from formulation.emergent_medoid_cliff import (
    DEFAULT_FORMULA_TOKENS,
    mask_opening_slots,
    opening_window,
)
from formulation.opener_candidates import load_candidates
from formulation.phrases_5gram_profile import normalize_phrase

LOGICAL_NAME = "span_cover_scores"
METRICS_NAME = "span_cover_metrics"
SAMPLE_NAME = "span_cover_uncovered_sample"
STEP_ID = "STEPT1ao"
FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "span_cover_windows.jsonl"
)

_SLOT = "[slot]"
DEFAULT_N_TOKENS = 16
LABELS = ("formula", "slot", "uncovered")
COVER_MODES = ("plant", "head_truncate")
DEFAULT_COVER_MODE = "plant"
_PLANT_STATUSES = frozenset({"blueprint", "named"})

COVER_COLUMNS = (
    "window_id",
    "source",
    "arm",
    "window_text",
    "window_norm",
    "masked",
    "mask_fired",
    "cover_mode",
    "tokens",
    "labels",
    "planted_ids",
    "n_tokens",
    "n_formula",
    "n_slot",
    "n_uncovered",
    "has_slot",
    "has_uncovered",
    "uncovered_text",
    "formula_text",
    "slot_text",
)


def tokenize(text: str) -> list[str]:
    return [t for t in normalize_phrase(text).split() if t]


def _join(toks: Sequence[str]) -> str:
    return " ".join(toks)


def known_surfaces(
    candidates: Sequence[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Blueprint / named opener canonics as plantable token sequences.

    Canonics that contain ``+`` (bag composition) are split into parts.
    Longer token sequences are listed first for greedy planting.
    """
    rows = list(candidates) if candidates is not None else load_candidates(from_fixture=True)
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        status = str(row.get("status") or "").strip().lower()
        if status not in _PLANT_STATUSES:
            continue
        canonic = row.get("canonic")
        if canonic is None or not str(canonic).strip():
            continue
        cid = str(row.get("candidate_id") or row.get("template_id") or status)
        parts = [p.strip() for p in str(canonic).split("+") if p.strip()]
        surfaces = list(row.get("surfaces") or [])
        for surf in surfaces:
            s = str(surf or "").strip()
            if s and s not in parts:
                parts.append(s)
        for i, part in enumerate(parts):
            toks = tokenize(part)
            if not toks:
                continue
            key = tuple(toks)
            if key in seen:
                continue
            seen.add(key)
            sid = cid if len(parts) == 1 else f"{cid}#{i}"
            out.append(
                {
                    "surface_id": sid,
                    "candidate_id": cid,
                    "tokens": toks,
                    "n_tokens": len(toks),
                    "surface_norm": _join(toks),
                }
            )
    out.sort(key=lambda s: (-int(s["n_tokens"]), str(s["surface_id"])))
    return out


def _find_subseq(hay: Sequence[str], needle: Sequence[str], start: int = 0) -> int:
    n = len(needle)
    if n == 0 or n > len(hay) - start:
        return -1
    for i in range(start, len(hay) - n + 1):
        if list(hay[i : i + n]) == list(needle):
            return i
    return -1


def plant_surfaces(
    tokens: Sequence[str],
    labels: list[str],
    surfaces: Sequence[dict[str, Any]],
) -> list[str]:
    """Mark uncovered spans that match known surfaces as formula (longest first)."""
    planted: list[str] = []
    n = len(tokens)
    occupied = [lab != "uncovered" for lab in labels]
    for surf in surfaces:
        needle = list(surf["tokens"])
        m = len(needle)
        if m == 0 or m > n:
            continue
        pos = 0
        while True:
            i = _find_subseq(tokens, needle, pos)
            if i < 0:
                break
            if any(occupied[i : i + m]):
                pos = i + 1
                continue
            for j in range(i, i + m):
                labels[j] = "formula"
                occupied[j] = True
            planted.append(str(surf["surface_id"]))
            pos = i + m
    return planted


def _mask_labels(tokens: Sequence[str], masked: str) -> list[str] | None:
    """Apply named-mask skeleton/slot labels; None if mask did not fire."""
    if _SLOT not in masked:
        return None
    left, _, right = masked.partition(_SLOT)
    n_left = len(tokenize(left))
    n_right = len(tokenize(right))
    n = len(tokens)
    n_left = min(n_left, n)
    n_right = min(n_right, max(0, n - n_left))
    n_slot = max(0, n - n_left - n_right)
    return (
        ["formula"] * n_left
        + ["slot"] * n_slot
        + ["formula"] * n_right
    )


def cover_opening(
    text: str,
    *,
    n_tokens: int = DEFAULT_N_TOKENS,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    cover_mode: str = DEFAULT_COVER_MODE,
    surfaces: Sequence[dict[str, Any]] | None = None,
    extra_lefts: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Token-label one opening.

    ``plant`` (default): named masks + planted known surfaces; rest uncovered.
    ``head_truncate`` (legacy STEPT1an): masks, else first ``formula_tokens`` formula.
    ``extra_lefts``: STEPT1ap iterate-applied ``… van`` slot anchors.
    """
    mode = str(cover_mode or DEFAULT_COVER_MODE).strip().lower()
    if mode not in COVER_MODES:
        raise ValueError(f"cover_mode must be one of {COVER_MODES}, got {cover_mode!r}")

    win = opening_window(str(text or ""), n_tokens=max(1, int(n_tokens)))
    norm = normalize_phrase(win)
    tokens = tokenize(norm)
    masked = mask_opening_slots(win, extra_lefts=extra_lefts)
    mask_fired = _SLOT in masked
    planted_ids: list[str] = []

    if not tokens:
        labels: list[str] = []
    elif mode == "head_truncate":
        mask_labs = _mask_labels(tokens, masked)
        if mask_labs is not None:
            labels = mask_labs
        else:
            n_f = min(max(1, int(formula_tokens)), len(tokens))
            labels = ["formula"] * n_f + ["uncovered"] * (len(tokens) - n_f)
    else:
        # plant: start unmarked; masks earn formula/slot; surfaces earn formula.
        labels = ["uncovered"] * len(tokens)
        mask_labs = _mask_labels(tokens, masked)
        if mask_labs is not None:
            labels = mask_labs
        plant_set = (
            list(surfaces) if surfaces is not None else known_surfaces()
        )
        planted_ids = plant_surfaces(tokens, labels, plant_set)

    counts = Counter(labels)
    formula_toks = [t for t, lab in zip(tokens, labels, strict=True) if lab == "formula"]
    slot_toks = [t for t, lab in zip(tokens, labels, strict=True) if lab == "slot"]
    unc_toks = [t for t, lab in zip(tokens, labels, strict=True) if lab == "uncovered"]
    return {
        "window_text": win,
        "window_norm": norm,
        "masked": masked,
        "mask_fired": mask_fired,
        "cover_mode": mode,
        "tokens": tokens,
        "labels": labels,
        "planted_ids": planted_ids,
        "n_tokens": len(tokens),
        "n_formula": int(counts["formula"]),
        "n_slot": int(counts["slot"]),
        "n_uncovered": int(counts["uncovered"]),
        "has_slot": bool(counts["slot"]),
        "has_uncovered": bool(counts["uncovered"]),
        "formula_text": _join(formula_toks),
        "slot_text": _join(slot_toks),
        "uncovered_text": _join(unc_toks),
    }


def cover_row(
    window: dict[str, Any],
    *,
    n_tokens: int = DEFAULT_N_TOKENS,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    cover_mode: str = DEFAULT_COVER_MODE,
    surfaces: Sequence[dict[str, Any]] | None = None,
    extra_lefts: Sequence[str] | None = None,
) -> dict[str, Any]:
    text = str(window.get("window_text") or window.get("text") or "")
    cov = cover_opening(
        text,
        n_tokens=n_tokens,
        formula_tokens=formula_tokens,
        cover_mode=cover_mode,
        surfaces=surfaces,
        extra_lefts=extra_lefts,
    )
    return {
        "window_id": str(window.get("window_id") or ""),
        "source": str(window.get("source") or "fixture"),
        "arm": str(window.get("arm") or ""),
        "freq": int(window.get("freq") or 1),
        **cov,
    }


def load_fixture_windows(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or FIXTURE_PATH
    rows: list[dict[str, Any]] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def cover_windows(
    windows: Sequence[dict[str, Any]],
    *,
    n_tokens: int = DEFAULT_N_TOKENS,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    cover_mode: str = DEFAULT_COVER_MODE,
    surfaces: Sequence[dict[str, Any]] | None = None,
    extra_lefts: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    plant_set = surfaces
    if cover_mode == "plant" and plant_set is None:
        plant_set = known_surfaces()
    return [
        cover_row(
            w,
            n_tokens=n_tokens,
            formula_tokens=formula_tokens,
            cover_mode=cover_mode,
            surfaces=plant_set,
            extra_lefts=extra_lefts,
        )
        for w in windows
        if str(w.get("window_text") or w.get("text") or "").strip()
    ]


def aggregate_cover(
    rows: Sequence[dict[str, Any]],
    *,
    step: str = STEP_ID,
    year: int | None = None,
    n_tokens: int = DEFAULT_N_TOKENS,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    cover_mode: str | None = None,
) -> dict[str, Any]:
    """Token + row cover fracs (inventory, not a typology claim)."""
    n_rows = len(rows)
    n_tok = sum(int(r["n_tokens"]) for r in rows)
    n_formula = sum(int(r["n_formula"]) for r in rows)
    n_slot = sum(int(r["n_slot"]) for r in rows)
    n_unc = sum(int(r["n_uncovered"]) for r in rows)
    n_mask = sum(1 for r in rows if r.get("mask_fired"))
    n_row_slot = sum(1 for r in rows if r.get("has_slot"))
    n_row_unc = sum(1 for r in rows if r.get("has_uncovered"))
    by_arm: dict[str, Counter[str]] = {}
    for r in rows:
        arm = str(r.get("arm") or "all") or "all"
        c = by_arm.setdefault(arm, Counter())
        c["rows"] += 1
        c["tokens"] += int(r["n_tokens"])
        c["formula"] += int(r["n_formula"])
        c["slot"] += int(r["n_slot"])
        c["uncovered"] += int(r["n_uncovered"])
        c["mask_fired"] += int(bool(r.get("mask_fired")))
        c["has_uncovered"] += int(bool(r.get("has_uncovered")))

    def _frac(num: int, den: int) -> float:
        return float(num) / float(den) if den else 0.0

    mode = cover_mode
    if mode is None and rows:
        mode = str(rows[0].get("cover_mode") or DEFAULT_COVER_MODE)

    return {
        "step": step,
        "year": year,
        "cover_mode": mode or DEFAULT_COVER_MODE,
        "n_windows": n_rows,
        "n_tokens": n_tok,
        "n_formula": n_formula,
        "n_slot": n_slot,
        "n_uncovered": n_unc,
        "frac_formula": _frac(n_formula, n_tok),
        "frac_slot": _frac(n_slot, n_tok),
        "frac_uncovered": _frac(n_unc, n_tok),
        "n_mask_fired": n_mask,
        "frac_rows_mask_fired": _frac(n_mask, n_rows),
        "frac_rows_has_slot": _frac(n_row_slot, n_rows),
        "frac_rows_has_uncovered": _frac(n_row_unc, n_rows),
        "n_tokens_window": int(n_tokens),
        "formula_tokens": int(formula_tokens),
        "by_arm": {
            arm: {
                "n_rows": int(c["rows"]),
                "frac_formula": _frac(int(c["formula"]), int(c["tokens"])),
                "frac_slot": _frac(int(c["slot"]), int(c["tokens"])),
                "frac_uncovered": _frac(int(c["uncovered"]), int(c["tokens"])),
                "frac_rows_has_uncovered": _frac(
                    int(c["has_uncovered"]), int(c["rows"])
                ),
            }
            for arm, c in sorted(by_arm.items())
        },
    }


def uncovered_sample(
    rows: Sequence[dict[str, Any]],
    *,
    cap: int = 40,
) -> list[dict[str, Any]]:
    """Capped inventory of openings with uncovered tokens."""
    out: list[dict[str, Any]] = []
    for r in rows:
        if not r.get("has_uncovered"):
            continue
        out.append(
            {
                "window_id": r.get("window_id"),
                "arm": r.get("arm"),
                "source": r.get("source"),
                "freq": r.get("freq"),
                "window_norm": r.get("window_norm"),
                "formula_text": r.get("formula_text"),
                "uncovered_text": r.get("uncovered_text"),
                "planted_ids": r.get("planted_ids"),
                "n_uncovered": r.get("n_uncovered"),
                "n_tokens": r.get("n_tokens"),
            }
        )
        if len(out) >= cap:
            break
    return out


def fixture_scenario_gates(
    rows: Sequence[dict[str, Any]],
    *,
    cover_mode: str | None = None,
) -> list[dict[str, Any]]:
    """Fixture gates for plant (default) or legacy head_truncate."""
    by_id = {str(r.get("window_id") or ""): r for r in rows}
    mode = cover_mode
    if mode is None and rows:
        mode = str(rows[0].get("cover_mode") or DEFAULT_COVER_MODE)
    mode = str(mode or DEFAULT_COVER_MODE).lower()
    gates: list[dict[str, Any]] = []

    missive = by_id.get("m01")
    if missive is not None:
        ok = (
            missive.get("has_slot")
            and not missive.get("has_uncovered")
            and "missive van" in str(missive.get("formula_text") or "")
            and bool(missive.get("slot_text"))
        )
        gates.append(
            {
                "scenario": "missive_party_slot",
                "pass": bool(ok),
                "gate": "party tail → slot; skeleton → formula",
                "detail": {
                    "formula_text": missive.get("formula_text"),
                    "slot_text": missive.get("slot_text"),
                },
            }
        )

    conclusie = by_id.get("c01")
    if conclusie is not None:
        ok = (
            conclusie.get("has_slot")
            and not conclusie.get("has_uncovered")
            and "conclusie van" in str(conclusie.get("formula_text") or "")
        )
        gates.append(
            {
                "scenario": "conclusie_party_slot",
                "pass": bool(ok),
                "gate": "conclusie party tail → slot",
                "detail": {
                    "formula_text": conclusie.get("formula_text"),
                    "slot_text": conclusie.get("slot_text"),
                },
            }
        )

    residual = by_id.get("r01")
    if residual is not None:
        if mode == "head_truncate":
            ok = (
                not residual.get("mask_fired")
                and residual.get("has_uncovered")
                and int(residual.get("n_formula") or 0) == DEFAULT_FORMULA_TOKENS
            )
            gate = "no-mask past formula-head → uncovered"
        else:
            ok = (
                not residual.get("mask_fired")
                and residual.get("has_uncovered")
                and int(residual.get("n_formula") or 0) == 0
                and int(residual.get("n_uncovered") or 0)
                == int(residual.get("n_tokens") or 0)
            )
            gate = "no known surface → all uncovered (no head invent)"
        gates.append(
            {
                "scenario": "residual_uncovered_polarity",
                "pass": bool(ok),
                "gate": gate,
                "detail": {
                    "formula_text": residual.get("formula_text"),
                    "uncovered_text": residual.get("uncovered_text"),
                    "n_formula": residual.get("n_formula"),
                    "cover_mode": mode,
                },
            }
        )

    metrics = aggregate_cover(rows, cover_mode=mode)
    unc_ok = float(metrics["frac_uncovered"]) > 0.0 and int(
        metrics.get("by_arm", {}).get("residual", {}).get("n_rows") or 0
    ) > 0
    res_frac = float(
        metrics.get("by_arm", {}).get("residual", {}).get("frac_uncovered") or 0.0
    )
    # Under plant, residual should be mostly/all uncovered.
    res_ok = res_frac > 0.0 if mode == "head_truncate" else res_frac >= 0.9
    gates.append(
        {
            "scenario": "fixture_uncovered_nonempty",
            "pass": unc_ok and res_ok,
            "gate": (
                "fixture cover fracs; residual uncovered > 0"
                if mode == "head_truncate"
                else "fixture cover fracs; residual uncovered ≥ 0.9 under plant"
            ),
            "detail": {
                "frac_formula": metrics["frac_formula"],
                "frac_slot": metrics["frac_slot"],
                "frac_uncovered": metrics["frac_uncovered"],
                "residual_frac_uncovered": res_frac,
                "cover_mode": mode,
            },
        }
    )
    return gates
