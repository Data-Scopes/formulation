"""STEPT_decision_a — decision-start inventory + cliff (bubble-up).

Locate decision-start cues in resolution text → provisional arm
(``decide`` / ``null``) → short window from cue → reuse cliff-medoid soup.
No hinge-ledger scoring; no after-decision polarity; no mid-body typology.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Sequence

from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
    MEDOID_COLUMNS,
    arm_metrics,
    opening_window,
    run_arm,
)
from formulation.phrases_5gram_profile import normalize_phrase

STEP_ID = "STEPT_decision_a"
LOGICAL_NAME = "decision_start_medoids"
METRICS_NAME = "decision_start_metrics"
ARMS = ("decide", "null")
ARM_SET = frozenset(ARMS)

# Decision windows need enough tokens that ``geen resolutie`` survives the head.
DEFAULT_DECISION_FORMULA_TOKENS = 10
DEFAULT_DECISION_WINDOW_TOKENS = 12

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "decision_start_windows.jsonl"
)

_WAAR_OP_RE = re.compile(r"(?i)\bwaar\s+op\b|\bwaer\s+op\b")
_GOEDGEVONDEN_RE = re.compile(
    r"(?i)\bis\s+goe[dt]gevonden\b|\bgoe[dt]gevonden\s+en(?:de)?\s+verstaan\b"
)
_GEEN_RESOLUTIE_RE = re.compile(r"(?i)\bgeen\s+resoluti\w*\b")

_CUE_FINDERS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("waar_op", _WAAR_OP_RE),
    ("goedgevonden", _GOEDGEVONDEN_RE),
    ("geen_resolutie", _GEEN_RESOLUTIE_RE),
)

_TOKEN_RE = re.compile(r"\S+")

_MASK_NAAR_GESTUURT_RE = re.compile(
    r"\b(naar)\s+\S.+?(\s+gestuu?rt\b)",
    re.I,
)
_MASK_IN_HANDEN_VAN_RE = re.compile(
    r"\b(in\s+handen\s+van)\s+\S.*$",
    re.I,
)
_SLOT = "[slot]"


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


def find_decision_cue(text: str) -> tuple[str, int] | None:
    """Return (cue_id, char_start) for the earliest decision-start cue."""
    s = str(text or "")
    best: tuple[str, int] | None = None
    for cue_id, pat in _CUE_FINDERS:
        m = pat.search(s)
        if m is None:
            continue
        start = m.start()
        if best is None or start < best[1]:
            best = (cue_id, start)
    return best


def decision_window(
    text: str,
    *,
    n_tokens: int = DEFAULT_DECISION_WINDOW_TOKENS,
) -> str | None:
    """Token window starting at the first decision-start cue."""
    hit = find_decision_cue(text)
    if hit is None:
        return None
    _, start = hit
    tail = str(text or "")[start:]
    toks = _TOKEN_RE.findall(tail)
    if not toks:
        return None
    return " ".join(toks[: max(1, n_tokens)])


def cue_scope_arm(text: str) -> str | None:
    """Provisional family: ``null`` wins over bare ``waar_op`` / goedgevonden.

    Locked repair rule (DECISIONS harvest artefacts): ``waar op`` + ``geen
    resolutie`` → null-decision family; bare decide cues → decide.
    """
    win = decision_window(text, n_tokens=24)
    if win is None:
        win = str(text or "")
    if not str(win).strip():
        return None
    if _GEEN_RESOLUTIE_RE.search(win):
        return "null"
    if _GOEDGEVONDEN_RE.search(win) or _WAAR_OP_RE.search(win):
        return "decide"
    return None


def mask_decision_slots(text: str) -> str:
    """Replace referral addressee tails in decision windows (cluster key only)."""
    s = normalize_phrase(text)
    if not s.strip():
        return s
    s2, n = _MASK_NAAR_GESTUURT_RE.subn(rf"\1 {_SLOT}\2", s, count=1)
    if n:
        return normalize_phrase(s2)
    s2, n = _MASK_IN_HANDEN_VAN_RE.subn(rf"\1 {_SLOT}", s, count=1)
    if n:
        return normalize_phrase(s2)
    return s


def prepare_window_row(
    *,
    window_id: str,
    arm: str,
    window_text: str,
    freq: int = 1,
    source: str = "fixture",
) -> dict[str, Any]:
    """Normalize + light-mask a decision window for cliff input."""
    raw = str(window_text or "").strip()
    masked = mask_decision_slots(raw)
    return {
        "window_id": window_id,
        "arm": arm,
        "source": source,
        "freq": int(freq),
        "window_text": raw,
        "window_norm": normalize_phrase(masked),
    }


def run_decision_arms(
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_DECISION_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> dict[str, list[dict[str, Any]]]:
    """Cliff-medoid per arm. Windows must already carry ``arm`` ∈ {decide, null}."""
    return {
        arm: run_arm(
            windows,
            arm,
            distance_threshold=distance_threshold,
            formula_tokens=formula_tokens,
            min_keep=min_keep,
            max_keep=max_keep,
            min_rel_gap=min_rel_gap,
        )
        for arm in ARMS
    }


def decision_arm_metrics(
    by_arm: dict[str, list[dict[str, Any]]],
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for arm in ARMS:
        rows = by_arm.get(arm) or []
        n_win = sum(1 for w in windows if str(w.get("arm") or "") == arm)
        m = arm_metrics(
            rows,
            arm=arm,
            n_windows=n_win,
            distance_threshold=distance_threshold,
            step=STEP_ID,
        )
        m["spine"] = "decision_start"
        out.append(m)
    return out


def fixture_scenario_gates(
    by_arm: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Hard gates for the decision-start fixture soup."""
    gates: list[dict[str, Any]] = []
    decide = by_arm.get("decide") or []
    null = by_arm.get("null") or []
    decide_kept = [r for r in decide if r.get("kept")]
    null_kept = [r for r in null if r.get("kept")]

    top_d = str(decide_kept[0]["medoid_norm"]) if decide_kept else ""
    decide_ok = bool(decide_kept) and (
        "goedgevonden" in top_d or "waar op" in top_d or "waer op" in top_d
    )
    gates.append(
        {
            "scenario": "decide_recovers",
            "gate": "kept≥1; top ≈ waar_op / goedgevonden",
            "pass": decide_ok and len(decide_kept) <= 5,
            "detail": {"n_kept": len(decide_kept), "top": top_d[:80]},
        }
    )

    top_n = str(null_kept[0]["medoid_norm"]) if null_kept else ""
    null_ok = bool(null_kept) and "geen resoluti" in top_n
    gates.append(
        {
            "scenario": "null_recovers",
            "gate": "kept≥1; top carries geen resolutie",
            "pass": null_ok and len(null_kept) <= 5,
            "detail": {"n_kept": len(null_kept), "top": top_n[:80]},
        }
    )

    gates.append(
        {
            "scenario": "arms_separate",
            "gate": "both arms non-empty; no cross-tag medoid_id",
            "pass": bool(decide)
            and bool(null)
            and all(str(r["medoid_id"]).startswith("decide_") for r in decide)
            and all(str(r["medoid_id"]).startswith("null_") for r in null),
            "detail": {"n_decide": len(decide), "n_null": len(null)},
        }
    )

    decide_leak = any(
        "geen resoluti" in str(r.get("medoid_norm") or "") for r in decide_kept
    )
    gates.append(
        {
            "scenario": "null_not_swallowed",
            "gate": "kept decide medoids lack geen resolutie",
            "pass": not decide_leak,
            "detail": {
                "decide_kept_norms": [
                    str(r["medoid_norm"])[:60] for r in decide_kept
                ],
            },
        }
    )

    blank = all(
        r.get("human_steer") in (None, "")
        for rows in (decide, null)
        for r in rows
    )
    gates.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer blank",
            "pass": blank,
            "detail": {"columns": list(MEDOID_COLUMNS)},
        }
    )
    return gates
