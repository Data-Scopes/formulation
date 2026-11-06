"""Emergent medoid + relative-gap cliff (STEPT1ak POC + STEPT1al widen).

Scoped openings → char_wb TF-IDF → agglomerative clusters → medoids →
relative-gap freq sieve. Human steers; no auto-mint / no EM / no DAG.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from formulation.phrases_5gram_profile import normalize_phrase

LOGICAL_NAME = "emergent_formula_medoids"
METRICS_NAME = "emergent_formula_medoid_metrics"
FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "emergent_medoid_cliff_windows.jsonl"
)
WIDEN_FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "bubble_up_widen_windows.jsonl"
)

STEP_ID = "STEPT1ak"
STEP_ID_WIDEN = "STEPT1al"
ARMS = frozenset({"known", "unknown"})
# STEPT1al empty-band pockets (separate soups).
WIDEN_POCKETS: tuple[str, ...] = ("voordracht", "conclusie", "residual")
WIDEN_POCKET_SET = frozenset(WIDEN_POCKETS)

ANALYZER = "char_wb"
NGRAM_RANGE = (3, 5)
SUBLINEAR_TF = True

# Cosine distance = 1 - sim. Average-linkage cut for variant merge.
# Prefix keys (formula heads) are closer than full windows with name slots.
DEFAULT_DISTANCE_THRESHOLD = 0.45
DEFAULT_FORMULA_TOKENS = 6
# Cliff: first relative gap ≥ min_rel_gap (else argmax); floored/capped.
DEFAULT_MIN_REL_GAP = 0.50
DEFAULT_MIN_KEEP = 1
DEFAULT_MAX_KEEP = 12

MEDOID_COLUMNS = (
    "arm",
    "medoid_id",
    "medoid_text",
    "medoid_norm",
    "cluster_size",
    "freq",
    "rank",
    "kept",
    "rel_gap_to_next",
    "cliff_cut_rank",
    "n_variants",
    "variant_sample",
    "human_steer",
    "human_note",
)

# Pocket cue scopes for STEPT1al empty-band widen (openings only).
_CONCLUSIE_RE = re.compile(
    r"(?i)\bconclusi\w*\b|\bin\s+handen\b|\bter\s+handen\b"
)
_BLUEPRINT_OPENER_RE = re.compile(
    r"(?i)\b(?:ontfang\w*\b.*\b(?:missiv\w*|missiue|brieff?)"
    r"|requeste|rekest|geleesen het advis|gehoord het rapport"
    r"|is gehoord het rapport)\b"
)

_TOKEN_RE = re.compile(r"\S+")
_SLOT = "[slot]"

# Light slot masks on clustering keys only (display text stays raw).
# Addressee after missive/brief + van → [slot]
_MASK_MISSIVE_VAN_RE = re.compile(
    r"\b((?:missiv\w*|missiue|brieff?|brieven)\s+van)\s+\S.*$",
    re.I,
)
# Conclusie opener: (op )?de conclusie van PARTY… → … van [slot] (STEPT1am)
_MASK_CONCLUSIE_VAN_RE = re.compile(
    r"\b((?:op\s+)?de\s+conclusi\w*\s+van)\s+\S.*$",
    re.I,
)
# Referral sibling in same pocket family: in handen van NAME… → … van [slot]
_MASK_IN_HANDEN_VAN_RE = re.compile(
    r"\b(in\s+handen\s+van)\s+\S.*$",
    re.I,
)
# Named president: de heer NAME… ter vergaderinge → de heer [slot] ter vergaderinge
_MASK_HEER_PRAESES_RE = re.compile(
    r"\b(de\s+heer(?:en)?)\s+.+?(\s+ter\s+vergaderinge\b)",
    re.I,
)
# Provincial frame: … van de provincie van Holland… → … van de provincie [slot]
_MASK_PROVINCIE_RE = re.compile(
    r"\b(van\s+de\s+provincie)\s+van\s+\S.*$",
    re.I,
)

# STEPT1aq: year-1780 STEPT1ap auto-fills baked durable (party tails → [slot]).
# Longer lefts first so nested prefixes do not steal the match.
BAKED_SLOT_LEFTS: tuple[str, ...] = (
    "is ter vergaderinge geleesen de requeste van",
    "is gehoord het rapport van",
    "is gehoort het rapport van",  # OCR sibling of gehoord
    "geleesen het advis van",
    "op de requeste van",
)

# Cue scopes for optional year-slice smoke (not presence models).
_KNOWN_MISSIVE_RE = re.compile(
    r"(?i)\bontfang\w*\b.*\b(?:missiv\w*|missiue|brieff?)\b"
    r"|\b(?:missiv\w*|missiue|brieff?)\b.*\bontfang\w*\b"
)
_UNKNOWN_VOORDRACHT_RE = re.compile(
    r"(?i)\b(?:voorgedragen|ingebragt|ingebracht|voordracht)\b"
)
_KNOWN_OPENER_EXCLUDE_RE = re.compile(
    r"(?i)\b(?:ontfang\w*\b.*\b(?:missiv\w*|missiue|brieff?)"
    r"|requeste|rekest|geleesen het advis|gehoord het rapport)\b"
)


def make_vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        analyzer=ANALYZER,
        ngram_range=NGRAM_RANGE,
        sublinear_tf=SUBLINEAR_TF,
        min_df=1,
    )


def load_fixture_windows(
    path: Path | None = None,
) -> list[dict[str, Any]]:
    p = path or FIXTURE_PATH
    rows: list[dict[str, Any]] = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def load_widen_fixture_windows(
    path: Path | None = None,
) -> list[dict[str, Any]]:
    return load_fixture_windows(path or WIDEN_FIXTURE_PATH)


def windows_for_arm(
    windows: Sequence[dict[str, Any]],
    arm: str,
) -> list[dict[str, Any]]:
    """Filter windows tagged ``arm`` (STEPT1ak dual-arm or STEPT1al pocket)."""
    out: list[dict[str, Any]] = []
    for w in windows:
        if str(w.get("arm") or "") != arm:
            continue
        text = str(w.get("window_text") or w.get("text") or "").strip()
        if not text:
            continue
        out.append(
            {
                "arm": arm,
                "window_text": text,
                "window_norm": normalize_phrase(
                    str(w.get("window_norm") or text)
                ),
                "freq": int(w.get("freq") or 1),
                "source": str(w.get("source") or "fixture"),
                "window_id": str(w.get("window_id") or ""),
            }
        )
    return out


def opening_window(text: str, *, n_tokens: int = 16) -> str:
    toks = _TOKEN_RE.findall(str(text or ""))
    return " ".join(toks[: max(1, n_tokens)])


def formula_head(
    text: str,
    *,
    n_tokens: int = DEFAULT_FORMULA_TOKENS,
) -> str:
    """Short prefix used when no slot mask fires."""
    return opening_window(text, n_tokens=n_tokens)


def apply_left_slots(
    text: str,
    lefts: Sequence[str],
) -> str | None:
    """If a baked left matches, return ``left [slot]`` (longest left first).

    Shared spine hook (openings / mid / after): carrier ends at the left;
    variable filler → ``[slot]`` on cluster keys only.
    """
    s = normalize_phrase(text)
    if not s.strip():
        return None
    ordered: list[str] = []
    seen: set[str] = set()
    for left in lefts:
        left_n = normalize_phrase(str(left or ""))
        if not left_n or left_n in seen:
            continue
        seen.add(left_n)
        ordered.append(left_n)
    ordered.sort(key=lambda x: (-len(x.split()), x))
    for left_n in ordered:
        if left_n not in s:
            continue
        # \W+ allows ``houdende, dat`` as well as ``houdende advertentie``.
        pat = re.compile(rf"\b({re.escape(left_n)})\W+\S.*$", re.I)
        s2, n = pat.subn(rf"\1 {_SLOT}", s, count=1)
        if n:
            return normalize_phrase(s2)
    return None


def mask_opening_slots(
    text: str,
    *,
    extra_lefts: Sequence[str] | None = None,
) -> str:
    """Replace variable addressee / name tails with ``[slot]`` (clustering key only).

    Matches the mental model ``ontfangen een missive van [A,B,C]`` → cutoff of
    A/B/C as one slot, not separate formula types. STEPT1am: same for
    ``(op )?de conclusie van …`` and ``in handen van …``.

    ``extra_lefts`` (STEPT1ap): normalized formula prefixes that already end at
    the slot boundary (typically ``… van``); first match wins after builtins.
    ``BAKED_SLOT_LEFTS`` (STEPT1aq) always apply before call-site extras.
    """
    s = normalize_phrase(text)
    if not s.strip():
        return s
    s2, n = _MASK_MISSIVE_VAN_RE.subn(rf"\1 {_SLOT}", s, count=1)
    if n:
        return normalize_phrase(s2)
    s2, n = _MASK_CONCLUSIE_VAN_RE.subn(rf"\1 {_SLOT}", s, count=1)
    if n:
        return normalize_phrase(s2)
    s2, n = _MASK_IN_HANDEN_VAN_RE.subn(rf"\1 {_SLOT}", s, count=1)
    if n:
        return normalize_phrase(s2)
    s2, n = _MASK_HEER_PRAESES_RE.subn(rf"\1 {_SLOT}\2", s, count=1)
    if n:
        return normalize_phrase(s2)
    s2, n = _MASK_PROVINCIE_RE.subn(rf"\1 {_SLOT}", s, count=1)
    if n:
        return normalize_phrase(s2)
    hit = apply_left_slots(s, (*BAKED_SLOT_LEFTS, *(extra_lefts or ())))
    return hit if hit is not None else s


def cluster_key(
    text: str,
    *,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
) -> str:
    """Clustering key: slot-mask a short opening window; else formula-head truncate."""
    win = opening_window(
        normalize_phrase(text),
        n_tokens=max(int(formula_tokens), 16),
    )
    masked = mask_opening_slots(win)
    if _SLOT in masked:
        return masked
    return formula_head(masked, n_tokens=formula_tokens)


def cue_scope_arm(text: str) -> str | None:
    """Lightweight year-slice filter: known missive vs unknown voordracht."""
    head = opening_window(text, n_tokens=24)
    if _KNOWN_MISSIVE_RE.search(head):
        return "known"
    if _UNKNOWN_VOORDRACHT_RE.search(head) and not _KNOWN_OPENER_EXCLUDE_RE.search(
        head
    ):
        return "unknown"
    return None


def pocket_scope_empty(text: str) -> str | None:
    """Tag an empty-band opening into a STEPT1al pocket (separate soups).

    Order: voordracht → conclusie → residual. Known blueprint openers are
    excluded from residual (sanity — they should not dominate empty residual).
    Returns None when the opening is a blueprint cue (skip).
    """
    head = opening_window(text, n_tokens=24)
    if _UNKNOWN_VOORDRACHT_RE.search(head):
        return "voordracht"
    if _CONCLUSIE_RE.search(head):
        return "conclusie"
    if _BLUEPRINT_OPENER_RE.search(head) or _KNOWN_MISSIVE_RE.search(head):
        return None
    if _KNOWN_OPENER_EXCLUDE_RE.search(head):
        return None
    return "residual"


def relative_gap_cliff(
    freqs: Sequence[float],
    *,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> tuple[int, list[float]]:
    """Return cliff cut rank (1-based inclusive keep) + per-rank rel gaps.

    Ranked freqs must already be descending. Relative gap at i (0-based) is
    ``(f[i] - f[i+1]) / f[i]``; last item has gap 0.

    Prefer the **first** gap ≥ ``min_rel_gap`` in ``[min_keep, max_keep]``;
    else argmax gap in that band. Flat series → ``min_keep``.
    """
    n = len(freqs)
    if n == 0:
        return 0, []
    gaps: list[float] = []
    for i in range(n):
        if i + 1 >= n:
            gaps.append(0.0)
            continue
        f = float(freqs[i])
        nxt = float(freqs[i + 1])
        gaps.append(0.0 if f <= 0 else (f - nxt) / f)

    lo = max(1, min(min_keep, n))
    hi = max(lo, min(max_keep, n))
    for rank in range(lo, hi + 1):
        if gaps[rank - 1] >= float(min_rel_gap):
            return rank, gaps
    best_rank = lo
    best_gap = -1.0
    for rank in range(lo, hi + 1):
        g = gaps[rank - 1]
        if g > best_gap:
            best_gap = g
            best_rank = rank
    if best_gap <= 0:
        return lo, gaps
    return best_rank, gaps


def _as_dense(X) -> np.ndarray:
    if hasattr(X, "toarray"):
        return np.asarray(X.toarray(), dtype=float)
    return np.asarray(X, dtype=float)


def _cluster_labels(
    X,
    *,
    distance_threshold: float,
) -> np.ndarray:
    dense = _as_dense(X)
    n = dense.shape[0]
    if n == 1:
        return np.array([0], dtype=int)
    if n == 2:
        sim = float(cosine_similarity(dense[0:1], dense[1:2])[0, 0])
        if (1.0 - sim) <= distance_threshold:
            return np.array([0, 0], dtype=int)
        return np.array([0, 1], dtype=int)
    model = AgglomerativeClustering(
        n_clusters=None,
        metric="cosine",
        linkage="average",
        distance_threshold=float(distance_threshold),
    )
    return model.fit_predict(dense)


def _medoid_index(
    indices: Sequence[int],
    X,
    freqs: Sequence[int],
    norms: Sequence[str],
) -> int:
    """Prefer highest freq; tie-break closest to cluster mean; then lex."""
    idxs = list(indices)
    if len(idxs) == 1:
        return idxs[0]
    best = idxs[0]
    best_key: tuple[Any, ...] | None = None
    dense = _as_dense(X)
    centroid = dense[list(idxs)].mean(axis=0)
    for i in idxs:
        vec = dense[i]
        denom = float(np.linalg.norm(vec) * np.linalg.norm(centroid))
        dist = 1.0 if denom <= 0 else 1.0 - float(np.dot(vec, centroid) / denom)
        key = (-int(freqs[i]), dist, norms[i], i)
        if best_key is None or key < best_key:
            best_key = key
            best = i
    return best


def cluster_medoids(
    windows: Sequence[dict[str, Any]],
    *,
    arm: str,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
) -> list[dict[str, Any]]:
    """Cluster opening windows; return one medoid row per cluster (pre-cliff).

    Vectorizes ``formula_head`` prefixes so name/slot tails do not split variants.
    ``arm`` is the soup tag (STEPT1ak known/unknown or STEPT1al pocket id).
    """
    if not str(arm or "").strip():
        raise ValueError("arm/pocket tag must be non-empty")
    if not windows:
        return []

    # Collapse exact cluster-key duplicates first (sum freq).
    buckets: dict[str, dict[str, Any]] = {}
    for w in windows:
        full = normalize_phrase(str(w.get("window_norm") or w.get("window_text") or ""))
        if not full.strip():
            continue
        key = cluster_key(full, formula_tokens=formula_tokens)
        freq = int(w.get("freq") or 1)
        text = str(w.get("window_text") or full)
        b = buckets.get(key)
        if b is None:
            buckets[key] = {
                "cluster_key": key,
                "window_norm": full,
                "window_text": text,
                "freq": freq,
                "variants": [text],
            }
        else:
            b["freq"] += freq
            if text not in b["variants"]:
                b["variants"].append(text)

    items = list(buckets.values())
    keys = [it["cluster_key"] for it in items]
    freqs = [int(it["freq"]) for it in items]
    texts = [it["window_text"] for it in items]
    norms = [it["window_norm"] for it in items]

    vec = make_vectorizer()
    X = _as_dense(vec.fit_transform(keys))
    labels = _cluster_labels(X, distance_threshold=distance_threshold)

    by_label: dict[int, list[int]] = defaultdict(list)
    for i, lab in enumerate(labels):
        by_label[int(lab)].append(i)

    medoids: list[dict[str, Any]] = []
    for lab, members in sorted(by_label.items(), key=lambda kv: kv[0]):
        mi = _medoid_index(members, X, freqs, keys)
        cluster_freq = int(sum(freqs[j] for j in members))
        variants: list[str] = []
        for j in members:
            for v in items[j]["variants"]:
                if v not in variants:
                    variants.append(v)
        # cluster_size = distinct formula heads merged (not raw window rows)
        medoids.append(
            {
                "arm": arm,
                "cluster_id": int(lab),
                "medoid_text": texts[mi],
                "medoid_norm": norms[mi],
                "cluster_key": keys[mi],
                "cluster_size": len(members),
                "freq": cluster_freq,
                "n_variants": len(variants),
                "variant_sample": variants[:5],
                "human_steer": None,
                "human_note": None,
            }
        )
    medoids.sort(key=lambda r: (-int(r["freq"]), str(r["medoid_norm"])))
    return medoids


def apply_cliff(
    medoids: Sequence[dict[str, Any]],
    *,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> list[dict[str, Any]]:
    """Rank medoids, compute relative-gap cliff, set kept + ids."""
    ranked = sorted(
        (dict(m) for m in medoids),
        key=lambda r: (-int(r["freq"]), str(r["medoid_norm"])),
    )
    freqs = [float(r["freq"]) for r in ranked]
    cut_rank, gaps = relative_gap_cliff(
        freqs,
        min_keep=min_keep,
        max_keep=max_keep,
        min_rel_gap=min_rel_gap,
    )
    out: list[dict[str, Any]] = []
    for i, row in enumerate(ranked):
        rank = i + 1
        arm = str(row["arm"])
        row["medoid_id"] = f"{arm}_m{rank:02d}"
        row["rank"] = rank
        row["rel_gap_to_next"] = float(gaps[i]) if i < len(gaps) else 0.0
        row["cliff_cut_rank"] = int(cut_rank)
        row["kept"] = rank <= cut_rank
        row.pop("cluster_id", None)
        row.pop("cluster_key", None)
        out.append({k: row.get(k) for k in MEDOID_COLUMNS})
    return out


def run_arm(
    windows: Sequence[dict[str, Any]],
    arm: str,
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> list[dict[str, Any]]:
    scoped = windows_for_arm(windows, arm)
    medoids = cluster_medoids(
        scoped,
        arm=arm,
        distance_threshold=distance_threshold,
        formula_tokens=formula_tokens,
    )
    return apply_cliff(
        medoids,
        min_keep=min_keep,
        max_keep=max_keep,
        min_rel_gap=min_rel_gap,
    )


def run_dual_arms(
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> dict[str, list[dict[str, Any]]]:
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
        for arm in ("known", "unknown")
    }


def run_pockets(
    windows: Sequence[dict[str, Any]],
    pockets: Sequence[str] = WIDEN_POCKETS,
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    formula_tokens: int = DEFAULT_FORMULA_TOKENS,
    min_keep: int = DEFAULT_MIN_KEEP,
    max_keep: int = DEFAULT_MAX_KEEP,
    min_rel_gap: float = DEFAULT_MIN_REL_GAP,
) -> dict[str, list[dict[str, Any]]]:
    """STEPT1al: one cliff-medoid run per pocket (separate soups)."""
    return {
        pocket: run_arm(
            windows,
            pocket,
            distance_threshold=distance_threshold,
            formula_tokens=formula_tokens,
            min_keep=min_keep,
            max_keep=max_keep,
            min_rel_gap=min_rel_gap,
        )
        for pocket in pockets
    }


def arm_metrics(
    rows: Sequence[dict[str, Any]],
    *,
    arm: str,
    n_windows: int,
    distance_threshold: float,
    step: str = STEP_ID,
) -> dict[str, Any]:
    kept = [r for r in rows if r.get("kept")]
    cut = int(rows[0]["cliff_cut_rank"]) if rows else 0
    return {
        "step": step,
        "arm": arm,
        "n_windows": int(n_windows),
        "n_medoids": len(rows),
        "n_kept": len(kept),
        "cliff_cut_rank": cut,
        "distance_threshold": float(distance_threshold),
        "vectorizer": {
            "analyzer": ANALYZER,
            "ngram_range": list(NGRAM_RANGE),
            "sublinear_tf": SUBLINEAR_TF,
        },
        "top_kept": [
            {
                "medoid_id": r["medoid_id"],
                "freq": r["freq"],
                "medoid_norm": r["medoid_norm"],
                "cluster_size": r["cluster_size"],
            }
            for r in kept[:8]
        ],
        "human_steer_blank": all(r.get("human_steer") is None for r in rows),
    }


def dual_arm_metrics(
    by_arm: dict[str, list[dict[str, Any]]],
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    step: str = STEP_ID,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for arm, rows in by_arm.items():
        n_win = sum(1 for w in windows if str(w.get("arm") or "") == arm)
        out.append(
            arm_metrics(
                rows,
                arm=arm,
                n_windows=n_win,
                distance_threshold=distance_threshold,
                step=step,
            )
        )
    return out


def pocket_metrics(
    by_pocket: dict[str, list[dict[str, Any]]],
    windows: Sequence[dict[str, Any]],
    *,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    return dual_arm_metrics(
        by_pocket,
        windows,
        distance_threshold=distance_threshold,
        step=STEP_ID_WIDEN,
    )


def fixture_scenario_gates(
    by_arm: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Named PASS/FAIL rows for the dual-arm fixture prove."""
    rows: list[dict[str, Any]] = []

    known = by_arm.get("known") or []
    known_kept = [r for r in known if r.get("kept")]
    known_top = known_kept[0]["medoid_norm"] if known_kept else ""
    missive_ok = ("ontfangen" in known_top or "ontfang" in known_top) and (
        "missiv" in known_top or "brief" in known_top
    )
    rows.append(
        {
            "scenario": "known_missive_recovers",
            "gate": "kept≤3 and top medoid looks like ontfangen+missive/brief",
            "pass": bool(known_kept)
            and len(known_kept) <= 3
            and missive_ok,
            "detail": {
                "n_kept": len(known_kept),
                "top": known_top,
                "cliff_cut_rank": known[0]["cliff_cut_rank"] if known else 0,
            },
        }
    )

    unknown = by_arm.get("unknown") or []
    unk_kept = [r for r in unknown if r.get("kept")]
    voord_hit = any(
        re.search(r"voorgedragen|ingebragt|ingebracht|voordracht", r["medoid_norm"])
        for r in unk_kept
    )
    rows.append(
        {
            "scenario": "unknown_voordracht_bubbles",
            "gate": "1–5 kept; at least one voordracht-ish medoid",
            "pass": 1 <= len(unk_kept) <= 5 and voord_hit,
            "detail": {
                "n_kept": len(unk_kept),
                "kept_norms": [r["medoid_norm"] for r in unk_kept],
            },
        }
    )

    rows.append(
        {
            "scenario": "arms_separate",
            "gate": "no medoid_id crosses arms; both arms non-empty",
            "pass": bool(known)
            and bool(unknown)
            and all(r["arm"] == "known" for r in known)
            and all(r["arm"] == "unknown" for r in unknown),
            "detail": {"n_known": len(known), "n_unknown": len(unknown)},
        }
    )

    all_rows = known + unknown
    rows.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer / human_note always null",
            "pass": all(
                r.get("human_steer") is None and r.get("human_note") is None
                for r in all_rows
            ),
            "detail": {"n": len(all_rows)},
        }
    )

    # Variants should merge on known arm: more windows than kept medoids.
    n_known_win = sum(
        1
        for w in load_fixture_windows()
        if w.get("arm") == "known"
    )
    rows.append(
        {
            "scenario": "known_variant_merge",
            "gate": "cluster collapses missive spelling/surface variants",
            "pass": n_known_win >= 4
            and len(known_kept) < n_known_win
            and any(int(r["cluster_size"]) >= 2 for r in known_kept),
            "detail": {
                "n_windows": n_known_win,
                "n_kept": len(known_kept),
                "max_cluster_size": max(
                    (int(r["cluster_size"]) for r in known_kept), default=0
                ),
            },
        }
    )

    return rows


def widen_scenario_gates(
    by_pocket: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Named PASS/FAIL rows for the STEPT1al multi-pocket fixture prove."""
    rows: list[dict[str, Any]] = []
    pockets = list(WIDEN_POCKETS)

    non_empty = all(bool(by_pocket.get(p)) for p in pockets)
    rows.append(
        {
            "scenario": "pockets_non_empty",
            "gate": "each widen pocket has ≥1 medoid row",
            "pass": non_empty,
            "detail": {p: len(by_pocket.get(p) or []) for p in pockets},
        }
    )

    separate = True
    for p, meds in by_pocket.items():
        if any(str(r.get("arm") or "") != p for r in meds):
            separate = False
            break
    rows.append(
        {
            "scenario": "pockets_separate",
            "gate": "no medoid_id crosses pockets; tags match soup",
            "pass": separate and non_empty,
            "detail": {"pockets": pockets},
        }
    )

    all_rows = [r for meds in by_pocket.values() for r in meds]
    rows.append(
        {
            "scenario": "no_auto_steer",
            "gate": "human_steer / human_note always null",
            "pass": all(
                r.get("human_steer") is None and r.get("human_note") is None
                for r in all_rows
            ),
            "detail": {"n": len(all_rows)},
        }
    )

    voord = [r for r in (by_pocket.get("voordracht") or []) if r.get("kept")]
    voord_merge = any(int(r["cluster_size"]) >= 2 for r in voord)
    voord_hit = any(
        re.search(r"voorgedragen|ingebragt|ingebracht|voordracht", r["medoid_norm"])
        for r in voord
    )
    rows.append(
        {
            "scenario": "voordracht_kept_merge",
            "gate": "≥1 kept voordracht medoid with cluster_size≥2",
            "pass": bool(voord) and voord_merge and voord_hit,
            "detail": {
                "n_kept": len(voord),
                "kept_norms": [r["medoid_norm"] for r in voord],
            },
        }
    )

    conc = [r for r in (by_pocket.get("conclusie") or []) if r.get("kept")]
    conc_top = conc[0]["medoid_norm"] if conc else ""
    conc_ok = bool(
        re.search(r"conclusi|handen", conc_top, re.I)
    )
    rows.append(
        {
            "scenario": "conclusie_top_kept",
            "gate": "top kept conclusie looks conclusie/handen-ish",
            "pass": bool(conc) and conc_ok,
            "detail": {"n_kept": len(conc), "top": conc_top},
        }
    )

    resid = [r for r in (by_pocket.get("residual") or []) if r.get("kept")]
    resid_top = resid[0]["medoid_norm"] if resid else ""
    blueprint_leak = bool(
        resid
        and (
            _BLUEPRINT_OPENER_RE.search(resid_top)
            or _KNOWN_MISSIVE_RE.search(resid_top)
        )
    )
    rows.append(
        {
            "scenario": "residual_not_blueprint_top",
            "gate": "residual top kept is not a missive/requeste/rapport cue",
            "pass": bool(resid) and not blueprint_leak,
            "detail": {"n_kept": len(resid), "top": resid_top},
        }
    )

    return rows


def propose_kept_opener_pockets(
    by_pocket: dict[str, list[dict[str, Any]]],
    existing: Sequence[dict[str, Any]],
    *,
    comparison_year: int = 1780,
    source: str = "bubble_up_widen",
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Build new ``status=pocket`` opener rows from kept medoids.

    Returns ``(proposed_rows, refused)``. Refuses when ``candidate_id`` already
    exists at blueprint / accepted_a / measured / wired / named (any non-parked
    collision). Existing pocket ids with the same id are skipped (no overwrite).
    """
    protected = frozenset(
        {
            "blueprint",
            "accepted_a",
            "measured",
            "wired",
            "named",
            "pocket",
            "parked",
            "rejected",
            "merged",
        }
    )
    by_id = {
        str(r.get("candidate_id") or ""): r
        for r in existing
        if r.get("candidate_id")
    }
    proposed: list[dict[str, Any]] = []
    refused: list[dict[str, Any]] = []
    for pocket, meds in by_pocket.items():
        for r in meds:
            if not r.get("kept"):
                continue
            mid = str(r.get("medoid_id") or "")
            cid = f"emergent_{mid}" if mid else f"emergent_{pocket}_m01"
            if cid in by_id:
                status = str(by_id[cid].get("status") or "")
                refused.append(
                    {
                        "candidate_id": cid,
                        "reason": "id_exists",
                        "existing_status": status,
                    }
                )
                continue
            # Also refuse if a blueprint shares the same medoid_norm as canonic.
            norm = str(r.get("medoid_norm") or "").strip()
            clash = False
            for ex in existing:
                if str(ex.get("status") or "") not in (
                    "blueprint",
                    "accepted_a",
                    "wired",
                    "measured",
                ):
                    continue
                can = str(ex.get("canonic") or "").strip().lower()
                if can and norm and can == norm:
                    refused.append(
                        {
                            "candidate_id": cid,
                            "reason": "canonic_clash_blueprint",
                            "existing_id": ex.get("candidate_id"),
                        }
                    )
                    clash = True
                    break
            if clash:
                continue
            if str(by_id.get(cid, {}).get("status") or "") in protected - {
                "parked",
                "rejected",
            }:
                continue
            proposed.append(
                {
                    "candidate_id": cid,
                    "canonic": None,
                    "es_proposition_type": (
                        pocket if pocket in ("voordracht", "conclusie") else None
                    ),
                    "source": source,
                    "status": "pocket",
                    "operating_cut": None,
                    "recall": None,
                    "fp_rate": None,
                    "n_cloud_accepted": None,
                    "n_empty_support": int(r.get("freq") or 0),
                    "empty_delta": None,
                    "n_present": None,
                    "n_proto_cores": None,
                    "a_verdict": None,
                    "promote_verdict": None,
                    "comparison_year": int(comparison_year),
                    "measured_at": None,
                    "wired_at": None,
                    "proposed_promote_at": None,
                    "seed_refs": [
                        "plans/steps/STEPT1al-bubble-up-widen.md",
                        f"emergent_formula_medoids:{mid}",
                    ],
                    "notes": (
                        f"STEPT1al kept medoid pocket={pocket} "
                        f"norm={norm[:80]!r}; human must name canonic"
                    ),
                }
            )
    return proposed, refused
