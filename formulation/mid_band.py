"""STEPT_decision_c — mid-band inventory (cue-bounded bubble-up).

Window = near-decision suffix of the prefix before the first decision-start
cue (``waar_op`` / ``goedgevonden`` / ``geen_resolutie``). No opener /
blueprint / prior-phrase plant — discovery acts as if that catalogue does not
exist (compare later).

Cluster keys: ``houdende`` (+ optional ``,`` / ``dat`` / content tail) →
``houdende [slot]`` so the carrier combination can bubble.

Not a mid-resolution typology; no hinge-ledger scoring; no after-decision
polarity; no mint / blueprint promote.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from formulation.decision_start import find_decision_cue
from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
    MEDOID_COLUMNS,
    apply_left_slots,
    arm_metrics,
    run_arm,
)
from formulation.phrases_5gram_profile import normalize_phrase

STEP_ID = "STEPT_decision_c"
LOGICAL_NAME = "mid_band_medoids"
METRICS_NAME = "mid_band_metrics"
SKIM_XLSX_NAME = "mid_band_skim_xlsx"
ARM = "mid"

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
ARMS = (ARM,)
ARM_SET = frozenset(ARMS)

# Near-decision combination length (suffix before decision cue).
DEFAULT_MID_FORMULA_TOKENS = 8
DEFAULT_MID_WINDOW_TOKENS = 16

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "mid_band_windows.jsonl"
)

_TOKEN_RE = re.compile(r"\S+")
_SLOT = "[slot]"
# STEPT_decision_d / f: named mid carriers + residual lefts → [slot].
CANONIC_HOUDENDE = "houdende"
CANONIC_WAARBIJ = "waarbij"
# OCR sibling of waarbij (fixture / year).
CANONIC_WAERBY = "waerby"
# General ref anchors (not HHM-/volgens-specific): whole key → canonic [slot].
CANONIC_RESOLUTIE_VAN = "resolutie van"
CANONIC_REQUESTE_VAN = "requeste van"
# Surface lefts that trigger the canonic (plural / opener frames).
_RESOLUTIE_VAN_LEFTS: tuple[str, ...] = (
    "resolutien van",
    "resolutie van",
)
_REQUESTE_VAN_LEFTS: tuple[str, ...] = (
    "op de requeste van",
    "de requeste van",
    "requeste van",
)
BAKED_MID_CARRIERS: tuple[str, ...] = (CANONIC_HOUDENDE, CANONIC_WAARBIJ)
# Carriers + OCR; ref anchors applied separately (collapse to canonic).
BAKED_MID_LEFTS: tuple[str, ...] = (
    CANONIC_HOUDENDE,
    CANONIC_WAARBIJ,
    CANONIC_WAERBY,
)
_HOUDENDE_RE = re.compile(r"(?i)\bhoudende\b")
_WAARBIJ_RE = re.compile(r"(?i)\b(?:waarbij|waerby)\b")
_DECISION_LEAK_RE = re.compile(
    r"(?i)\b(?:waar\s+op|waer\s+op|goe[dt]gevonden|geen\s+resoluti)\w*\b"
)


def tokenize(text: str) -> list[str]:
    return [t for t in normalize_phrase(text).split() if t]


def load_fixture_windows(
    path: Path | None = None,
) -> list[dict[str, Any]]:
    p = path or FIXTURE_PATH
    rows: list[dict[str, Any]] = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _token_char_spans(norm: str) -> list[tuple[str, int, int]]:
    return [(m.group(0), m.start(), m.end()) for m in _TOKEN_RE.finditer(norm)]


def _decision_token_index(norm: str) -> int | None:
    hit = find_decision_cue(norm)
    if hit is None:
        return None
    _, start = hit
    spans = _token_char_spans(norm)
    for i, (_tok, a, _b) in enumerate(spans):
        if a >= start:
            return i
        if a <= start < _b:
            return i
    return None


def mid_band_bounds(text: str) -> dict[str, Any] | None:
    """Prefix before first decision-start cue (no opener catalogue)."""
    norm = normalize_phrase(text)
    if not norm.strip():
        return None
    toks = tokenize(norm)
    if not toks:
        return None
    dec_i = _decision_token_index(norm)
    if dec_i is None:
        return None
    mid_toks = toks[:dec_i]
    cue = find_decision_cue(norm)
    return {
        "decision_cue": None if cue is None else cue[0],
        "token_left": 0,
        "token_right": dec_i,
        "n_mid_tokens": len(mid_toks),
        "empty": len(mid_toks) == 0,
        "mid_tokens": mid_toks,
        "norm": norm,
    }


def mid_band_window(
    text: str,
    *,
    n_tokens: int = DEFAULT_MID_WINDOW_TOKENS,
) -> str | None:
    """Window before the decision cue (None if empty).

    If a baked mid carrier (``houdende`` / ``waarbij``) occurs in the prefix,
    take from that token through the cue. Else take the near-decision suffix
    of ``n_tokens`` (other combinations can still bubble).
    """
    bounds = mid_band_bounds(text)
    if bounds is None or bounds["empty"]:
        return None
    mid_toks = list(bounds["mid_tokens"])
    for i, tok in enumerate(mid_toks):
        if _HOUDENDE_RE.search(tok) or _WAARBIJ_RE.search(tok):
            return " ".join(mid_toks[i:])
    n = max(1, int(n_tokens))
    return " ".join(mid_toks[-n:])


def mask_mid_slots(text: str) -> str:
    """Baked mid lefts → ``left [slot]`` (cluster keys only).

    Carriers: ``houdende`` / ``waarbij``. Refs: any ``resolutie(n) van`` /
    ``(op de )?requeste van`` collapses the **whole** key to the short canonic
    (``resolutie van [slot]`` / ``requeste van [slot]``) so HHM/volgens /
    party frames do not fake types.
    """
    s = normalize_phrase(text)
    if not s.strip():
        return s
    # Ref anchors first — drop prefix scaffolding (volgens / by / op de…).
    if apply_left_slots(s, _RESOLUTIE_VAN_LEFTS) is not None:
        return normalize_phrase(f"{CANONIC_RESOLUTIE_VAN} {_SLOT}")
    if apply_left_slots(s, _REQUESTE_VAN_LEFTS) is not None:
        return normalize_phrase(f"{CANONIC_REQUESTE_VAN} {_SLOT}")
    hit = apply_left_slots(s, BAKED_MID_LEFTS)
    if hit is not None:
        # Canonicalise OCR waerby → waarbij on the left token.
        if hit.startswith(f"{CANONIC_WAERBY} "):
            return normalize_phrase(f"{CANONIC_WAARBIJ} {_SLOT}")
        return hit
    return s


def prepare_window_row(
    *,
    window_id: str,
    window_text: str,
    freq: int = 1,
    source: str = "fixture",
    decision_cue: str | None = None,
) -> dict[str, Any]:
    """Normalize + houdende-slot mask a mid window for cliff input."""
    raw = str(window_text or "").strip()
    masked = mask_mid_slots(raw)
    return {
        "window_id": window_id,
        "arm": ARM,
        "source": source,
        "freq": int(freq),
        "window_text": raw,
        "window_norm": normalize_phrase(masked),
        "decision_cue": decision_cue,
    }


def run_mid_band(
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_MID_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> list[dict[str, Any]]:
    """Cliff-medoid on the mid soup (single arm)."""
    tagged = []
    for w in windows:
        row = dict(w)
        row["arm"] = ARM
        # Ensure cluster sees houdende [slot] even if fixture omitted mask.
        if "window_norm" in row:
            row["window_norm"] = mask_mid_slots(
                str(row.get("window_norm") or row.get("window_text") or "")
            )
        tagged.append(row)
    return run_arm(
        tagged,
        ARM,
        distance_threshold=distance_threshold,
        formula_tokens=formula_tokens,
        min_keep=min_keep,
        max_keep=max_keep,
        min_rel_gap=min_rel_gap,
    )


def mid_band_metrics(
    rows: Sequence[dict[str, Any]],
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    n_empty_mid: int = 0,
    n_no_decision: int = 0,
) -> list[dict[str, Any]]:
    m = arm_metrics(
        rows,
        arm=ARM,
        n_windows=len(windows),
        distance_threshold=distance_threshold,
        step=STEP_ID,
    )
    m["spine"] = "mid_band"
    m["n_empty_mid"] = int(n_empty_mid)
    m["n_no_decision"] = int(n_no_decision)
    return [m]


def mid_band_skim_rows(rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten medoids for Excel skim; steer/note blank for human fill."""
    out: list[dict[str, Any]] = []
    for r in rows:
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
                "arm": r.get("arm") or ARM,
            }
        )
    out.sort(key=lambda r: (0 if r["kept"] else 1, int(r["rank"])))
    return out


def write_mid_band_skim_xlsx(
    path: Path | str,
    rows: Sequence[dict[str, Any]],
    *,
    metrics: dict[str, Any] | None = None,
) -> Path:
    """Human-readable mid-band medoid workbook (steer columns blank)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(mid_band_skim_rows(rows), columns=list(SKIM_COLUMNS))
    guide = pd.DataFrame(
        [
            {
                "field": "human_steer",
                "values": "name | park | merge | split | undecided",
                "note": "Inventory only — prior catalogue = compare later",
            },
            {
                "field": "human_note",
                "values": "free text",
                "note": "Canonic sketch / merge target / why park",
            },
            {
                "field": "kept",
                "values": "True = cliff keep; False = park by sieve",
                "note": "Steer kept first; parks are contrast",
            },
            {
                "field": "principle",
                "values": "combination mass → bubble → name",
                "note": "Act as if prior phrase typology does not exist",
            },
        ]
    )
    meta_rows = [{"key": k, "value": str(v)} for k, v in (metrics or {}).items()]
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="medoids", index=False)
        guide.to_excel(writer, sheet_name="guide", index=False)
        if meta_rows:
            pd.DataFrame(meta_rows).to_excel(writer, sheet_name="metrics", index=False)
    return path


def fixture_scenario_gates(
    rows: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Hard gates for the mid-band fixture soup (inventory, not typology)."""
    gates: list[dict[str, Any]] = []
    kept = [r for r in rows if r.get("kept")]
    top = str(kept[0]["medoid_norm"]) if kept else ""

    # After houdende [slot] mask, keep should be the carrier combination.
    midish = bool(kept) and "houdende" in top
    gates.append(
        {
            "scenario": "mid_recovers",
            "gate": "kept≥1 ≤5; top carries houdende (slot-cut)",
            "pass": midish and len(kept) <= 5,
            "detail": {"n_kept": len(kept), "top": top[:80]},
        }
    )

    leak = any(
        _DECISION_LEAK_RE.search(str(r.get("medoid_norm") or "")) for r in kept
    )
    gates.append(
        {
            "scenario": "no_decision_leak",
            "gate": "kept medoids lack decision-start cues",
            "pass": not leak,
            "detail": {
                "kept_norms": [str(r["medoid_norm"])[:60] for r in kept],
            },
        }
    )

    gates.append(
        {
            "scenario": "arm_tagged",
            "gate": "all medoid_id start with mid_",
            "pass": bool(rows)
            and all(str(r["medoid_id"]).startswith("mid_") for r in rows),
            "detail": {"n_medoids": len(rows)},
        }
    )

    blank = all(r.get("human_steer") in (None, "") for r in rows)
    gates.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer blank",
            "pass": blank,
            "detail": {"columns": list(MEDOID_COLUMNS)},
        }
    )
    return gates
