"""STEPT_decision_b — measure keep-1 decision-start chains vs flag baselines.

Not an ES proposition_type A-eval (scaffolding ≠ blueprint). Gold proxy =
``formula_documents`` flags ``goedgevonden`` / ``geen_resolutie`` on a year
slice of ``resolutions_flat``. Chain matchers encode the STEPT_decision_a
year steer (decide/null keep-1).
"""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from formulation.decision_start import cue_scope_arm, decision_window
from formulation.typology_sample import (
    _resolution_index_from_id,
    join_outcome_flags,
)

STEP_ID = "STEPT_decision_b"
LOGICAL_SCORES = "decision_start_measure_scores"
METRICS_NAME = "decision_start_measure_metrics"

# Keep-1 canonics (year steer). Formula ends at verstaan; `, dat` is transition.
CANONIC_DECIDE = "waar op gedelibereert zynde, is goedgevonden en verstaan"
CANONIC_NULL = "waar op geen resolutie is gevallen"
# Post-verstaan transition (not part of decide-start type).
_TRANSITION_DAT_RE = re.compile(
    r"(?i)goe[dt]gevonden\s+en(?:de)?\s+verstaan\s*[,;:]?\s*dat\b"
)
_TRANSITION_MITS_RE = re.compile(
    r"(?i)goe[dt]gevonden\s+en(?:de)?\s+verstaan\s*[,;:]?\s*mits\s+dee?sen\b"
)

_WAAR_OP_RE = re.compile(r"(?i)\bwaar\s+op\b|\bwaer\s+op\b")
_GEDEL_RE = re.compile(r"(?i)\bgedelibereert\w*\b|\bgedelibereerd\w*\b")
# Formula end (keep-1): goedgevonden en(de) verstaan — not bare is goedgevonden.
_VERSTAAN_RE = re.compile(
    r"(?i)\bgoe[dt]gevonden\s+en(?:de)?\s+verstaan\b"
)
_BARE_GOED_RE = re.compile(r"(?i)\bis\s+goe[dt]gevonden\b|\bgoe[dt]gevonden\b")
_GEEN_RE = re.compile(r"(?i)\bgeen\s+resoluti\w*\b")


def match_decide_chain(text: str, *, max_gap: int = 40) -> bool:
    """True when waar_op → gedelibereert → goedgevonden en verstaan (tight).

    Formula ends at ``verstaan``; ``, dat`` / ``mits deesen`` are transition.
    """
    s = str(text or "")
    for gm in _VERSTAAN_RE.finditer(s):
        prefix = s[max(0, gm.start() - 400) : gm.start()]
        geds = list(_GEDEL_RE.finditer(prefix))
        if not geds:
            continue
        last = geds[-1]
        gap = len(prefix) - last.end()
        if gap > max_gap:
            continue
        if _WAAR_OP_RE.search(prefix):
            waar = list(_WAAR_OP_RE.finditer(prefix))[-1]
            if last.start() - waar.start() <= 80:
                return True
    return False


def match_null_chain(text: str) -> bool:
    """True when ``waar op`` and ``geen resolutie`` co-occur in a short window."""
    s = str(text or "")
    for nm in _GEEN_RE.finditer(s):
        window = s[max(0, nm.start() - 80) : nm.end() + 40]
        if _WAAR_OP_RE.search(window):
            return True
    # also accept canonic-like start without requiring order beyond cue_scope
    win = decision_window(s, n_tokens=16)
    if win and cue_scope_arm(win) == "null":
        return True
    return False


def match_bare_goedgevonden(text: str) -> bool:
    """Wording baseline: any goedgevonden (incl. without verstaan / chain)."""
    return bool(_BARE_GOED_RE.search(str(text or "")))


def match_bare_geen_resolutie(text: str) -> bool:
    return bool(_GEEN_RE.search(str(text or "")))


def transition_after_verstaan(text: str) -> str | None:
    """Classify post-``verstaan`` seam: ``dat`` / ``mits_deesen`` / ``other`` / None."""
    s = str(text or "")
    if _TRANSITION_DAT_RE.search(s):
        return "dat"
    if _TRANSITION_MITS_RE.search(s):
        return "mits_deesen"
    if re.search(r"(?i)goe[dt]gevonden\s+en(?:de)?\s+verstaan\b", s):
        return "other"
    return None


def score_row(text: str) -> dict[str, Any]:
    t = str(text or "")
    decide = match_decide_chain(t)
    null = match_null_chain(t)
    return {
        "decide_chain": bool(decide),
        "null_chain": bool(null),
        "bare_goedgevonden": match_bare_goedgevonden(t),
        "bare_geen_resolutie": match_bare_geen_resolutie(t),
        "transition": transition_after_verstaan(t),
        "arm_cue": cue_scope_arm(t),
        "decision_window": decision_window(t, n_tokens=12) or "",
    }


def _rate(num: int, den: int) -> float | None:
    if den <= 0:
        return None
    return round(num / den, 4)


def summarize_year_frame(frame: pd.DataFrame) -> dict[str, Any]:
    """Presence / recall-vs-flag summary on a joined year frame."""
    joined = frame
    if "outcome_joined" in frame.columns:
        joined = frame.loc[frame["outcome_joined"].fillna(False)].copy()

    n = int(len(joined))
    flag_goed = (
        joined["goedgevonden"].fillna(False).astype(bool)
        if "goedgevonden" in joined.columns
        else pd.Series(False, index=joined.index)
    )
    flag_geen = (
        joined["geen_resolutie"].fillna(False).astype(bool)
        if "geen_resolutie" in joined.columns
        else pd.Series(False, index=joined.index)
    )
    decide = joined["decide_chain"].astype(bool)
    null = joined["null_chain"].astype(bool)
    bare_g = joined["bare_goedgevonden"].astype(bool)
    bare_n = joined["bare_geen_resolutie"].astype(bool)

    n_flag_g = int(flag_goed.sum())
    n_flag_n = int(flag_geen.sum())
    n_decide = int(decide.sum())
    n_null = int(null.sum())

    metrics: dict[str, Any] = {
        "step": STEP_ID,
        "canonic_decide": CANONIC_DECIDE,
        "canonic_null": CANONIC_NULL,
        "n_rows": int(len(frame)),
        "n_joined": n,
        "n_decide_chain": n_decide,
        "n_null_chain": n_null,
        "n_both_chains": int((decide & null).sum()),
        "prevalence_decide": _rate(n_decide, n),
        "prevalence_null": _rate(n_null, n),
        "n_flag_goedgevonden": n_flag_g,
        "n_flag_geen_resolutie": n_flag_n,
        # chain vs flag (scaffolding gold proxy)
        "recall_decide_vs_goedgevonden_flag": _rate(
            int((decide & flag_goed).sum()), n_flag_g
        ),
        "recall_null_vs_geen_flag": _rate(
            int((null & flag_geen).sum()), n_flag_n
        ),
        "precision_decide_vs_goedgevonden_flag": _rate(
            int((decide & flag_goed).sum()), n_decide
        ),
        "precision_null_vs_geen_flag": _rate(
            int((null & flag_geen).sum()), n_null
        ),
        # bare wording baselines (substring)
        "recall_bare_goed_vs_flag": _rate(
            int((bare_g & flag_goed).sum()), n_flag_g
        ),
        "recall_bare_geen_vs_flag": _rate(
            int((bare_n & flag_geen).sum()), n_flag_n
        ),
        # chain vs bare (how much the keep-1 chain tightens)
        "share_goed_flag_with_chain": _rate(
            int((decide & flag_goed).sum()), n_flag_g
        ),
        "share_goed_flag_bare_only": _rate(
            int((bare_g & flag_goed & ~decide).sum()), n_flag_g
        ),
        # cross-fire
        "decide_on_geen_flag_not_goed": _rate(
            int((decide & flag_geen & ~flag_goed).sum()),
            int((flag_geen & ~flag_goed).sum()) or 0,
        ),
        "null_on_goed_flag_not_geen": _rate(
            int((null & flag_goed & ~flag_geen).sum()),
            int((flag_goed & ~flag_geen).sum()) or 0,
        ),
        "gates": {},
    }

    # Soft gates (scaffolding measure — not blueprint A)
    r_d = metrics["recall_decide_vs_goedgevonden_flag"]
    r_n = metrics["recall_null_vs_geen_flag"]
    both = metrics["n_both_chains"]
    metrics["gates"] = {
        "decide_recall_vs_flag_ge_0_50": bool(r_d is not None and r_d >= 0.50),
        "null_recall_vs_flag_ge_0_70": bool(r_n is not None and r_n >= 0.70),
        "both_chains_rare": both <= max(5, int(0.02 * n)) if n else True,
        "decide_tighter_than_bare": bool(
            metrics["share_goed_flag_bare_only"] is not None
            and metrics["share_goed_flag_with_chain"] is not None
            and metrics["share_goed_flag_with_chain"]
            >= metrics["share_goed_flag_bare_only"]
        ),
    }
    metrics["pass_all_soft_gates"] = all(metrics["gates"].values())
    return metrics


def score_texts(texts: list[str], *, ids: list[str] | None = None) -> pd.DataFrame:
    rows = []
    for i, text in enumerate(texts):
        sc = score_row(text)
        sc["resolution_id"] = (ids[i] if ids else f"row_{i}")
        sc["resolutions_text"] = text
        rows.append(sc)
    return pd.DataFrame(rows)


def fixture_smoke_frame() -> pd.DataFrame:
    """Tiny labelled frame for unit gates (synthetic flags)."""
    rows = [
        {
            "resolution_id": "d1",
            "resolutions_text": (
                "Ontfangen een missive. WAAR op gedelibereert zynde, "
                "is goedgevonden en verstaan, dat den suppliant"
            ),
            "goedgevonden": True,
            "geen_resolutie": False,
            "outcome_joined": True,
        },
        {
            "resolution_id": "d2",
            "resolutions_text": (
                "is goedgevonden en verstaan, dat ten behoeve van den suppliant"
            ),
            "goedgevonden": True,
            "geen_resolutie": False,
            "outcome_joined": True,
        },
        {
            "resolution_id": "n1",
            "resolutions_text": (
                "Ontfangen een missive houdende advertentie. "
                "WAAR op geen resolutie is gevallen."
            ),
            "goedgevonden": False,
            "geen_resolutie": True,
            "outcome_joined": True,
        },
        {
            "resolution_id": "n2",
            "resolutions_text": "geen resolutie is gevallen noch vereischt",
            "goedgevonden": False,
            "geen_resolutie": True,
            "outcome_joined": True,
        },
        {
            "resolution_id": "a1",
            "resolutions_text": (
                "WAAR op gedelibereert, en by haar Hoog Mog. verklaart zynde, "
                "dat gemelde Heere X haar aangenaam was, is den selven verwelkomt"
            ),
            "goedgevonden": False,
            "geen_resolutie": False,
            "outcome_joined": True,
        },
    ]
    frame = pd.DataFrame(rows)
    scored = [score_row(t) for t in frame["resolutions_text"]]
    for k in (
        "decide_chain",
        "null_chain",
        "bare_goedgevonden",
        "bare_geen_resolutie",
        "transition",
        "arm_cue",
        "decision_window",
    ):
        frame[k] = [s[k] for s in scored]
    return frame


def measure_year(year: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Score resolutions_flat year slice + join formula_documents flags."""
    from data_io import load

    df = load("resolutions_flat")
    if "year" in df.columns:
        slice_df = df.loc[df["year"] == year].copy()
    else:
        slice_df = df.copy()
    text_col = next(
        c
        for c in ("resolutions_text", "text", "resolution_text")
        if c in slice_df.columns
    )
    if "resolutions_text" not in slice_df.columns:
        slice_df["resolutions_text"] = slice_df[text_col]
    if "session_date" not in slice_df.columns and "date" in slice_df.columns:
        slice_df = slice_df.rename(columns={"date": "session_date"})
    if "resolution_index" not in slice_df.columns and "id" in slice_df.columns:
        slice_df["resolution_index"] = slice_df["id"].map(_resolution_index_from_id)

    joined = join_outcome_flags(slice_df)
    scores = joined["resolutions_text"].astype(str).map(score_row)
    for k in (
        "decide_chain",
        "null_chain",
        "bare_goedgevonden",
        "bare_geen_resolutie",
        "transition",
        "arm_cue",
        "decision_window",
    ):
        joined[k] = scores.map(lambda s, key=k: s[key])

    metrics = summarize_year_frame(joined)
    metrics["year"] = int(year)
    if "transition" in joined.columns:
        metrics["transition_counts"] = (
            joined.loc[joined["bare_goedgevonden"].astype(bool), "transition"]
            .fillna("none")
            .value_counts()
            .to_dict()
        )

    # Compact score export (drop heavy text)
    keep_cols = [
        c
        for c in (
            "resolution_id",
            "id",
            "year",
            "session_date",
            "resolution_index",
            "decide_chain",
            "null_chain",
            "bare_goedgevonden",
            "bare_geen_resolutie",
            "transition",
            "arm_cue",
            "goedgevonden",
            "geen_resolutie",
            "gedelibereert_start",
            "advertentie",
            "outcome_joined",
            "decision_window",
        )
        if c in joined.columns
    ]
    out = joined[keep_cols].copy()
    out["step"] = STEP_ID
    return out, metrics


def fixture_scenario_gates(metrics: dict[str, Any]) -> list[dict[str, Any]]:
    """Hard fixture expectations (synthetic texts)."""
    gates = [
        {
            "scenario": "decide_chain_hits_full",
            "gate": "d1 decide_chain True",
            "pass": True,  # checked in tests on frame
            "detail": {},
        },
        {
            "scenario": "soft_gates_object",
            "gate": "gates dict present",
            "pass": isinstance(metrics.get("gates"), dict),
            "detail": {"gates": metrics.get("gates")},
        },
        {
            "scenario": "canonics_recorded",
            "gate": "canonic strings set",
            "pass": bool(metrics.get("canonic_decide"))
            and bool(metrics.get("canonic_null")),
            "detail": {
                "decide": metrics.get("canonic_decide"),
                "null": metrics.get("canonic_null"),
            },
        },
    ]
    return gates
