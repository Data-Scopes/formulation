"""STEPT_decision_e — after-decision polarity inventory (cue-bounded bubble-up).

Window = near-transition head **after** ``goedgevonden en verstaan`` +
transition (``, dat`` / ``, mits deesen``). Dual arms by transition path.
Discovery acts as if prior polarity pockets / surface cues do not exist
(compare later). No mint / blueprint promote.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from formulation.emergent_medoid_cliff import (
    DEFAULT_DISTANCE_THRESHOLD,
    DEFAULT_MAX_KEEP,
    DEFAULT_MIN_KEEP,
    DEFAULT_MIN_REL_GAP,
    MEDOID_COLUMNS,
    apply_left_slots,
    arm_metrics,
    mask_opening_slots,
    run_arm,
)
from formulation.phrases_5gram_profile import normalize_phrase

STEP_ID = "STEPT_decision_e"
LOGICAL_NAME = "after_decision_medoids"
METRICS_NAME = "after_decision_metrics"
SKIM_XLSX_NAME = "after_decision_skim_xlsx"

ARMS = ("dat", "mits_deesen")
ARM_SET = frozenset(ARMS)

DEFAULT_AFTER_FORMULA_TOKENS = 10
DEFAULT_AFTER_WINDOW_TOKENS = 12

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "after_decision_windows.jsonl"
)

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

_TOKEN_RE = re.compile(r"\S+")
_SLOT = "[slot]"

# STEPT_decision_f/g: transition frame lefts (fill → slot soup).
# Longer lefts win via apply_left_slots sort (mits deesen te ≻ mits deesen).
LEFT_MITS_DEESEN_TE = "mits deesen te"
LEFT_MITS_DEESEN = "mits deesen"
LEFT_DAT_COPIE_VAN = "dat copie van"
LEFT_DAT_COPIE_VOORS = "dat copie van de voorschreeve"  # legacy alias
LEFT_DAT_AAN = "dat aan"
LEFT_DAT_VAN = "dat van"
LEFT_DAT_IN = "dat in"
LEFT_DAT_TEN = "dat ten"  # STEPT_decision_h: year frame extra
BAKED_AFTER_LEFTS: tuple[str, ...] = (
    LEFT_DAT_COPIE_VOORS,
    LEFT_DAT_COPIE_VAN,
    LEFT_MITS_DEESEN_TE,
    LEFT_MITS_DEESEN,
    LEFT_DAT_AAN,
    LEFT_DAT_VAN,
    LEFT_DAT_IN,
    LEFT_DAT_TEN,
)

# Decide formula end (seam).
_VERSTAAN_RE = re.compile(
    r"(?i)\bgoe[dt]gevonden\s+en(?:de)?\s+verstaan\b"
)
# Transition into after-decision (dominant / secondary).
_TRANSITION_DAT_RE = re.compile(
    r"(?i)goe[dt]gevonden\s+en(?:de)?\s+verstaan\s*[,;:]?\s*(dat)\b"
)
_TRANSITION_MITS_RE = re.compile(
    r"(?i)goe[dt]gevonden\s+en(?:de)?\s+verstaan\s*[,;:]?\s*"
    r"(mits\s+dee?sen)\b"
)

# Light addressee slot only (combination mass); do not plant polarity types.
_MASK_NAAR_GESTUURT_RE = re.compile(
    r"\b(naar)\s+\S.+?(\s+gestuu?rt\b)",
    re.I,
)

_DECIDE_LEAK_RE = re.compile(
    r"(?i)\b(?:goe[dt]gevonden|verstaan|waar\s+op|waer\s+op|"
    r"geen\s+resoluti)\w*\b"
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


def find_transition(text: str) -> tuple[str, int, int] | None:
    """Return (arm, cue_char_start, verstaan_end) for the first verstaan+transition.

    ``arm`` ∈ {dat, mits_deesen}. Cue start is the first char of ``dat`` /
    ``mits deesen`` (after optional comma).
    """
    s = str(text or "")
    # (arm, cue_start, match_start) — earliest match_start wins.
    candidates: list[tuple[str, int, int]] = []
    m_dat = _TRANSITION_DAT_RE.search(s)
    if m_dat is not None:
        candidates.append(("dat", m_dat.start(1), m_dat.start()))
    m_mits = _TRANSITION_MITS_RE.search(s)
    if m_mits is not None:
        candidates.append(("mits_deesen", m_mits.start(1), m_mits.start()))
    if not candidates:
        return None
    arm, cue_start, _mstart = min(candidates, key=lambda t: t[2])
    vm = _VERSTAAN_RE.search(s)
    verstaan_end = vm.end() if vm is not None else cue_start
    return arm, cue_start, verstaan_end


def after_decision_bounds(text: str) -> dict[str, Any] | None:
    """Locate transition; return arm + token slice from cue forward."""
    hit = find_transition(text)
    if hit is None:
        return None
    arm, cue_start, verstaan_end = hit
    norm = normalize_phrase(text)
    # Re-find on normalized text for token alignment.
    hit_n = find_transition(norm)
    if hit_n is None:
        # Fall back to raw offsets on original (rare normalize drift).
        tail = str(text or "")[cue_start:]
        toks = _TOKEN_RE.findall(tail)
        return {
            "arm": arm,
            "verstaan_end": verstaan_end,
            "cue_start": cue_start,
            "n_after_tokens": len(toks),
            "empty": len(toks) == 0,
            "after_tokens": toks,
            "norm": normalize_phrase(text),
        }
    arm_n, cue_n, ver_n = hit_n
    tail = norm[cue_n:]
    toks = tokenize(tail)
    return {
        "arm": arm_n,
        "verstaan_end": ver_n,
        "cue_start": cue_n,
        "n_after_tokens": len(toks),
        "empty": len(toks) == 0,
        "after_tokens": toks,
        "norm": norm,
    }


def after_decision_window(
    text: str,
    *,
    n_tokens: int = DEFAULT_AFTER_WINDOW_TOKENS,
) -> tuple[str, str] | None:
    """Return (arm, window_text) from transition cue, or None."""
    bounds = after_decision_bounds(text)
    if bounds is None or bounds["empty"]:
        return None
    n = max(1, int(n_tokens))
    win = " ".join(bounds["after_tokens"][:n])
    if not win.strip():
        return None
    return str(bounds["arm"]), win


def mask_after_slots(text: str) -> str:
    """Baked after lefts → ``left [slot]``; then naar-gestuurt / opening lefts.

    STEPT_decision_f: ``mits deesen te`` / ``dat copie van de voorschreeve``.
    Same ``apply_left_slots`` hook as mid / openings. No polarity-type plant.
    """
    s = normalize_phrase(text)
    if not s.strip():
        return s
    hit = apply_left_slots(s, BAKED_AFTER_LEFTS)
    if hit is not None:
        return hit
    s2, n = _MASK_NAAR_GESTUURT_RE.subn(rf"\1 {_SLOT}\2", s, count=1)
    if n:
        return normalize_phrase(s2)
    # Share in_handen / van lefts already baked for openings.
    return mask_opening_slots(s)


def prepare_window_row(
    *,
    window_id: str,
    arm: str,
    window_text: str,
    freq: int = 1,
    source: str = "fixture",
) -> dict[str, Any]:
    """Normalize + light-mask an after-decision window for cliff input."""
    raw = str(window_text or "").strip()
    masked = mask_after_slots(raw)
    return {
        "window_id": window_id,
        "arm": arm,
        "source": source,
        "freq": int(freq),
        "window_text": raw,
        "window_norm": normalize_phrase(masked),
    }


def run_after_decision_arms(
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_AFTER_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> dict[str, list[dict[str, Any]]]:
    """Cliff-medoid per transition arm."""
    tagged = []
    for w in windows:
        row = dict(w)
        arm = str(row.get("arm") or "")
        if arm not in ARM_SET:
            continue
        if "window_norm" in row:
            row["window_norm"] = mask_after_slots(
                str(row.get("window_norm") or row.get("window_text") or "")
            )
        tagged.append(row)
    return {
        arm: run_arm(
            tagged,
            arm,
            distance_threshold=distance_threshold,
            formula_tokens=formula_tokens,
            min_keep=min_keep,
            max_keep=max_keep,
            min_rel_gap=min_rel_gap,
        )
        for arm in ARMS
    }


def after_decision_metrics(
    by_arm: dict[str, list[dict[str, Any]]],
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    n_no_transition: int = 0,
    n_other_transition: int = 0,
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
        m["spine"] = "after_decision"
        m["n_no_transition"] = int(n_no_transition)
        m["n_other_transition"] = int(n_other_transition)
        out.append(m)
    return out


def after_decision_skim_rows(
    by_arm: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Flatten dual-arm medoids for Excel skim; steer/note blank."""
    out: list[dict[str, Any]] = []
    for arm in ARMS:
        for r in by_arm.get(arm) or []:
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
                    "arm": r.get("arm") or arm,
                }
            )
    out.sort(
        key=lambda r: (
            0 if r["arm"] == "dat" else 1,
            0 if r["kept"] else 1,
            int(r["rank"]),
        )
    )
    return out


def write_after_decision_skim_xlsx(
    path: Path | str,
    by_arm: dict[str, list[dict[str, Any]]],
    *,
    metrics: list[dict[str, Any]] | None = None,
) -> Path:
    """Human-readable after-decision medoid workbook (steer columns blank)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(
        after_decision_skim_rows(by_arm), columns=list(SKIM_COLUMNS)
    )
    guide = pd.DataFrame(
        [
            {
                "field": "human_steer",
                "values": "name | park | merge | split | undecided",
                "note": "Inventory only — prior polarity cues = compare later",
            },
            {
                "field": "human_note",
                "values": "free text",
                "note": "Canonic sketch / merge target / why park",
            },
            {
                "field": "arm",
                "values": "dat | mits_deesen",
                "note": "Transition path after goedgevonden en verstaan",
            },
            {
                "field": "principle",
                "values": "combination mass → bubble → name",
                "note": "Act as if prior polarity typology does not exist",
            },
        ]
    )
    meta_rows: list[dict[str, str]] = []
    for m in metrics or []:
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


def fixture_scenario_gates(
    by_arm: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Hard gates for the after-decision fixture soup (inventory, not typology)."""
    gates: list[dict[str, Any]] = []
    dat = by_arm.get("dat") or []
    mits = by_arm.get("mits_deesen") or []
    dat_kept = [r for r in dat if r.get("kept")]
    mits_kept = [r for r in mits if r.get("kept")]

    top_d = str(dat_kept[0]["medoid_norm"]) if dat_kept else ""
    dat_ok = bool(dat_kept) and not _DECIDE_LEAK_RE.search(top_d)
    # Prefer recoverable polarity mass (afgewezen kin) without requiring it.
    gates.append(
        {
            "scenario": "dat_recovers",
            "gate": "kept≥1 ≤5; top lacks decide-start cues",
            "pass": dat_ok and len(dat_kept) <= 5,
            "detail": {"n_kept": len(dat_kept), "top": top_d[:80]},
        }
    )

    top_m = str(mits_kept[0]["medoid_norm"]) if mits_kept else ""
    mits_ok = bool(mits_kept) and "mits deesen te" in top_m and "[slot]" in top_m
    gates.append(
        {
            "scenario": "mits_recovers",
            "gate": "kept≥1 ≤5; top = mits deesen te [slot]",
            "pass": mits_ok and len(mits_kept) <= 5,
            "detail": {"n_kept": len(mits_kept), "top": top_m[:80]},
        }
    )

    gates.append(
        {
            "scenario": "arms_separate",
            "gate": "both arms non-empty; medoid_id prefixed by arm",
            "pass": bool(dat)
            and bool(mits)
            and all(str(r["medoid_id"]).startswith("dat_") for r in dat)
            and all(
                str(r["medoid_id"]).startswith("mits_deesen_") for r in mits
            ),
            "detail": {"n_dat": len(dat), "n_mits": len(mits)},
        }
    )

    leak = any(
        _DECIDE_LEAK_RE.search(str(r.get("medoid_norm") or ""))
        for rows in (dat_kept, mits_kept)
        for r in rows
    )
    gates.append(
        {
            "scenario": "no_decide_leak",
            "gate": "kept medoids lack goedgevonden / verstaan / waar_op",
            "pass": not leak,
            "detail": {
                "dat_kept": [str(r["medoid_norm"])[:60] for r in dat_kept],
                "mits_kept": [str(r["medoid_norm"])[:60] for r in mits_kept],
            },
        }
    )

    blank = all(
        r.get("human_steer") in (None, "")
        for rows in (dat, mits)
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
