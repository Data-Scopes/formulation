"""STEPT_graph_a: hinge+spine node inventory, sequence matrix, first DAGs, cover.

Node set = hinge ledger (with surfaces) + named spine opener_candidates
+ provisional afgewezen/versoeken. Peer lexicon enriches surfaces only.
No harvest soup. No auto-mint.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from formulation.boundary.tfidf_windows import POC_YEAR, tokenize
from formulation.classification_peer_lexicon import (
    load_peer_rows,
    surfaces_for_hinge,
)
from formulation.formula_hinge_ledger import (
    FIXTURE_PATH as HINGE_FIXTURE_PATH,
    default_seed_rows,
    load_fixture_rows,
)
from formulation.formula_sequence_matrix import (
    END_ID,
    EMPTY_ID,
    ROW_SUM_EPS,
    _find_surface,
    build_probabilistic_matrix,
)
from formulation.opener_candidates import load_candidates

DEFAULT_YEAR = POC_YEAR
DEFAULT_MIN_EDGE_N = 5
STEP_ID = "STEPT_graph_a"

LOGICAL_MATRIX = "formula_hinge_sequence_matrix"
LOGICAL_METRICS = "formula_hinge_sequence_metrics"
LOGICAL_NODES = "formula_hinge_sequence_nodes"
LOGICAL_SCORES = "formula_hinge_sequence_scores"
LOGICAL_DAG = "formula_hinge_sequence_dag"
LOGICAL_COVER = "formula_hinge_sequence_cover"
LOGICAL_XLSX = "formula_hinge_sequence_xlsx"
LOGICAL_GAP_XLSX = "formula_hinge_sequence_gap_xlsx"

# waar_op = deliberation only. Bare "WAAR op" is a shared lead-in (also opens
# "WAAR op geen resolutie is gevallen") and is NOT a surface of any hinge.
WAAR_OP_WORDINGS: dict[str, tuple[str, ...]] = {
    "waar_op_gedelibereert": (
        "WAAR op gedelibereert",
        "Waer op gedelibereert",
        "waarop gedelibereert",
        "waerop gedelibereert",
        "WAAR op gedelibereert zynde",
        "Waer op gedelibereert sijnde",
        "WAAR op gedelibereert zijnde",
        "Waer op gedelibereert synde",
        "WAAR op gedelibereerdt zynde",
    ),
    "na_voorgaende_deliberatie": (
        "na voorgaande deliberatie",
        "na voorgaende deliberatie",
        "nae voorgaende deliberatie",
        "naer voorgaende deliberatie",
        "naar voorgaande deliberatie",
        "na deliberatie",
        "nae deliberatie",
        "naer deliberatie",
    ),
}
_WAAR_OP_BARE = frozenset({"waar op", "waer op", "waarop", "waerop"})
_WAAR_OP_WORDING_BY_SURFACE: dict[str, str] = {
    s.casefold(): g for g, ss in WAAR_OP_WORDINGS.items() for s in ss
}

# welkom_sessie = appointment: takes seat and/or is welcomed (STEPT_graph_a3).
# Verb forms only; nouns (verwellekominge, welkomst, ...) are not surfaces.
WELKOM_SESSIE_WORDINGS: dict[str, tuple[str, ...]] = {
    "sessie_genomen": (
        "sessie genomen",
        "sessie genoomen",
        "sesie genomen",
    ),
    "welcome": (
        # c-spelling (1580s–1690s)
        "verwillecompt",
        "verwillecomt",
        "verwellecomt",
        "verwillecomen",
        "verwillecommen",
        "verwellecomen",
        "verwellecompt",
        "verwillecoomen",
        "verwellecommen",
        "verwelcomen",
        "verwelcompt",
        "verwillecamt",
        "verwellecamt",
        # k-spelling (1690s–1795)
        "verwelkomt",
        "verwellekomt",
        "verwellekomen",
        "verwelkomen",
        "verwelkoomen",
        "verwellekoomen",
        "verwelkoomt",
        "verwellekoomt",
        "verwelkommen",
        "verwellekamt",
    ),
}

HINGE_WORDINGS: dict[str, dict[str, tuple[str, ...]]] = {
    "waar_op": WAAR_OP_WORDINGS,
    "welkom_sessie": WELKOM_SESSIE_WORDINGS,
}
_WORDING_BY_SURFACE: dict[str, dict[str, str]] = {
    hid: {s.casefold(): g for g, ss in table.items() for s in ss}
    for hid, table in HINGE_WORDINGS.items()
}


# c-spelling welcome (pre-1700) is an ordinary diplomatic act (ambassadors, princes):
# only an appointment with a cue in the same resolution — *aengenaem* within 12 words
# before the welcome, or *sessie … genomen* with ≤2 words between (STEPT_graph_a3 reading
# check: 3/40 c-welcomes without sessie were appointments).
WELKOM_C_SPELLING: frozenset[str] = frozenset(
    s.casefold() for s in WELKOM_SESSIE_WORDINGS["welcome"] if "c" in s
)
_WELKOM_C_CUE_RE = re.compile(
    r"\ba[ae]ng[ae]na[ae]m\w*(?:\W+\w+){0,12}?\W+verw[ei]ll?e?c[ao]o?m"
    r"|\bsess?ie(?:\s+\S+){0,2}\s+geno{1,2}men\b"
)
CONDITIONAL_SURFACES: dict[str, tuple[frozenset[str], re.Pattern[str]]] = {
    "welkom_sessie": (WELKOM_C_SPELLING, _WELKOM_C_CUE_RE),
}

def hinge_wording(hinge_id: str, surface: str) -> str | None:
    """Wording group of a hit surface for hinges that record wordings, else None."""
    if hinge_id == "waar_op":
        return waar_op_wording(surface)
    table = _WORDING_BY_SURFACE.get(hinge_id)
    if table is None:
        return None
    return table.get(str(surface).casefold().strip())


# Lead-in forms that belong to the null decision, not to waar_op.
GEEN_RESOLUTIE_LEADIN_SURFACES: tuple[str, ...] = (
    "waar op geen resolutie is gevallen",
    "waer op geen resolutie en is gevallen",
    "waarop geen resolutie is gevallen",
)


def waar_op_wording(surface: str) -> str:
    """Wording group of a waar_op surface (table first, then a conservative guess)."""
    key = str(surface).casefold().strip()
    if key in _WAAR_OP_WORDING_BY_SURFACE:
        return _WAAR_OP_WORDING_BY_SURFACE[key]
    if "deliberatie" in key and "gedelibereer" not in key:
        return "na_voorgaende_deliberatie"
    return "waar_op_gedelibereert"


# Mits decision-role grant + assignment (STEPT_decision_l); canonic null on pocket.
DECISION_POSITIVE_SEED: tuple[str, ...] = (
    "consenteeren",
    "consenteeren in",
    "corsenteeren",
    "accordeeren",
    "approbeeren",
    "committeeren",
    "lasten",
    "lasten de",
    "lasten den",
    "eligeeren",
    "gelasten",
    "authoriseeren",
    "toe te leggen",
    "vast te stellen",
    "suppleeren",
    "mits desen te consenteren",
    "mits deesen te consenteeren",
)

PROVISIONAL_NODES: dict[str, dict[str, Any]] = {
    "afgewezen": {
        "surfaces": (
            "afgewezen",
            "afgewesen",
            "affgeslagen",
            "afgeslagen",
            "aff te slaen",
            "af te slaan",
        ),
        "place_band": "decision",
        "move": "decide",
        "layer": "carrier",
        "provisional": True,
        "notes": "STEPT_graph_a provisional; peer affgeslagen + Phase 4.1 deny anchors",
    },
    "versoeken": {
        "surfaces": (
            "versoeken",
            "versoeken de",
            "versoeken den",
            "te versoeken",
            "te verzoeken",
            "te versoucken",
        ),
        "place_band": "decision",
        "move": "decide",
        "layer": "carrier",
        "provisional": True,
        "notes": "STEPT_graph_a provisional; mits defer / possible sequel — not locked",
    },
}

# Named spine candidate_ids to include when present (place mid/after/after_slot).
SPINE_PLACE_RE = re.compile(r"place\s*=\s*(mid|after_slot|after)\b", re.I)

BLUEPRINT_HINGE_IDS = frozenset(
    {
        "missive",
        "requeste",
        "requeste_op_de",
        "advies",
        "rapport",
        "welkom_sessie",
    }
)


def _uniq_surfaces(*groups: list[str] | tuple[str, ...]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for group in groups:
        for s in group:
            if not s or not str(s).strip():
                continue
            key = str(s).casefold()
            if key in seen:
                continue
            seen.add(key)
            out.append(str(s).strip())
    return out


def seeded_decision_positive_surfaces(
    peer_rows: list[dict[str, Any]] | None = None,
) -> list[str]:
    peer = peer_rows if peer_rows is not None else load_peer_rows()
    return _uniq_surfaces(
        DECISION_POSITIVE_SEED,
        surfaces_for_hinge(peer, "decision_positive"),
    )


def apply_hinge_surface_seeds(
    hinge_rows: list[dict[str, Any]],
    *,
    peer_rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Return hinge rows with surfaces filled for polarity / scaffolding.

    Does not set canonic on pockets. Mutates copies only.
    """
    peer = peer_rows if peer_rows is not None else load_peer_rows()
    pos_surfaces = seeded_decision_positive_surfaces(peer)
    out: list[dict[str, Any]] = []
    for raw in hinge_rows:
        row = dict(raw)
        hid = str(row.get("hinge_id") or "")
        existing = list(row.get("surfaces") or [])
        if hid == "decision_positive":
            row["surfaces"] = _uniq_surfaces(existing, pos_surfaces)
            note = str(row.get("human_note") or "")
            tag = "STEPT_graph_a: mits grant+assignment + peer consent/committeren/geaccordeert surfaces"
            if tag not in note:
                row["human_note"] = f"{note}; {tag}".strip("; ")
        elif hid == "decision_negative":
            row["surfaces"] = _uniq_surfaces(
                existing,
                surfaces_for_hinge(peer, "decision_negative"),
                ("afgewezen", "affgeslagen"),
            )
        elif hid == "decision_deferred":
            row["surfaces"] = _uniq_surfaces(
                existing,
                surfaces_for_hinge(peer, "decision_deferred"),
            )
        elif hid in {"goedgevonden", "geen_resolutie", "waar_op", "in_handen"}:
            canonic = row.get("canonic")
            peer_s = surfaces_for_hinge(peer, hid)
            extra: tuple[str, ...] = ()
            if hid == "waar_op":
                extra = tuple(s for ss in WAAR_OP_WORDINGS.values() for s in ss)
            elif hid == "geen_resolutie":
                extra = GEEN_RESOLUTIE_LEADIN_SURFACES
            merged = _uniq_surfaces(
                existing,
                [canonic] if canonic else [],
                peer_s,
                extra,
            )
            if hid == "waar_op":
                merged = [m for m in merged if m.casefold().strip() not in _WAAR_OP_BARE]
            row["surfaces"] = merged
        elif hid == "welkom_sessie":
            row["surfaces"] = _uniq_surfaces(
                existing,
                [str(row["canonic"])] if row.get("canonic") else [],
                tuple(s for ss in WELKOM_SESSIE_WORDINGS.values() for s in ss),
            )
        elif row.get("canonic"):
            row["surfaces"] = _uniq_surfaces(existing, [str(row["canonic"])])
        out.append(row)
    return out


def write_hinge_fixture_with_surfaces(
    path: Path | None = None,
    *,
    peer_rows: list[dict[str, Any]] | None = None,
) -> Path:
    """Persist seeded surfaces onto the hinge fixture (canonic still null on pockets)."""
    import json

    p = path or HINGE_FIXTURE_PATH
    rows = apply_hinge_surface_seeds(default_seed_rows(), peer_rows=peer_rows)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return p


def _spine_named_nodes(
    candidates: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    rows = candidates if candidates is not None else load_candidates(from_fixture=False)
    out: list[dict[str, Any]] = []
    for r in rows:
        status = str(r.get("status") or "")
        if status not in {"named", "accepted_a", "wired", "blueprint", "measured"}:
            continue
        notes = str(r.get("notes") or "")
        if not SPINE_PLACE_RE.search(notes):
            # houdende / after_slot lefts always note place=; skip pure openers
            # already covered by hinge from_blueprint.
            continue
        cid = str(r["candidate_id"])
        surfaces = list(r.get("surfaces") or [])
        canonic = r.get("canonic")
        if canonic:
            surfaces = _uniq_surfaces(surfaces, [str(canonic)])
        if not surfaces:
            continue
        m = SPINE_PLACE_RE.search(notes)
        place = m.group(1) if m else "spine"
        out.append(
            {
                "node_id": f"spine_{cid}",
                "role": "spine",
                "surfaces": surfaces,
                "place_band": place,
                "move": None,
                "layer": "carrier",
                "provisional": False,
                "hinge_id": None,
                "source": "opener_candidates",
                "notes": notes[:200],
            }
        )
    return out


def build_node_catalog(
    *,
    hinge_rows: list[dict[str, Any]] | None = None,
    peer_rows: list[dict[str, Any]] | None = None,
    candidates: list[dict[str, Any]] | None = None,
    include_provisional: bool = True,
) -> list[dict[str, Any]]:
    """Holdable matrix nodes (no harvest)."""
    peer = peer_rows if peer_rows is not None else load_peer_rows()
    if hinge_rows is None:
        try:
            hinge_rows = load_fixture_rows()
        except Exception:
            hinge_rows = default_seed_rows()
    hinge_rows = apply_hinge_surface_seeds(hinge_rows, peer_rows=peer)

    nodes: list[dict[str, Any]] = []
    for r in hinge_rows:
        hid = str(r.get("hinge_id") or "")
        surfaces = list(r.get("surfaces") or [])
        if r.get("canonic"):
            surfaces = _uniq_surfaces(surfaces, [str(r["canonic"])])
        # Skip empty pockets (conditional still null canonic + no surfaces)
        if not surfaces:
            continue
        # Prefer hinge id as node; skip polarity if we also have provisional
        # with same surface mass — keep both when distinct ids.
        nodes.append(
            {
                "node_id": hid,
                "role": "hinge",
                "surfaces": surfaces,
                "place_band": r.get("place_band"),
                "move": r.get("move"),
                "layer": r.get("layer"),
                "provisional": False,
                "hinge_id": hid,
                "status": r.get("status"),
                "source": "formula_hinge_candidates",
                "notes": r.get("human_note"),
            }
        )

    if include_provisional:
        for nid, meta in PROVISIONAL_NODES.items():
            # If hinge pocket already carries these surfaces, still keep
            # provisional as its own node for readable edges.
            nodes.append(
                {
                    "node_id": nid,
                    "role": "provisional",
                    "surfaces": list(meta["surfaces"]),
                    "place_band": meta["place_band"],
                    "move": meta["move"],
                    "layer": meta["layer"],
                    "provisional": True,
                    "hinge_id": None,
                    "source": "STEPT_graph_a",
                    "notes": meta["notes"],
                }
            )

    nodes.extend(_spine_named_nodes(candidates))

    # Dedup by node_id (first wins)
    seen: set[str] = set()
    uniq: list[dict[str, Any]] = []
    for n in nodes:
        nid = str(n["node_id"])
        if nid in seen:
            continue
        seen.add(nid)
        uniq.append(n)
    return uniq


def _hit_for_node(text: str, node: dict[str, Any]) -> dict[str, Any] | None:
    tokens = tokenize(text)
    best: tuple[int, int, str] | None = None
    conditional = CONDITIONAL_SURFACES.get(str(node.get("node_id")))
    cue_ok: bool | None = None
    for surface in node.get("surfaces") or []:
        if conditional is not None and str(surface).casefold() in conditional[0]:
            if cue_ok is None:
                cue_ok = conditional[1].search(str(text).casefold()) is not None
            if not cue_ok:
                continue
        span = _find_surface(tokens, str(surface))
        if span is None:
            continue
        if best is None or span[0] < best[0] or (
            span[0] == best[0] and (span[1] - span[0]) > (best[1] - best[0])
        ):
            best = (span[0], span[1], str(surface))
    if best is None:
        return None
    hit = {
        "formula_id": str(node["node_id"]),
        "role": node.get("role"),
        "start_idx": best[0],
        "end_idx": best[1],
        "surface": best[2],
        "provisional": bool(node.get("provisional")),
    }
    wording = hinge_wording(str(node["node_id"]), best[2])
    if wording is not None:
        hit["wording"] = wording
    return hit


def ordered_hits_for_text(
    text: str,
    nodes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    for node in nodes:
        hit = _hit_for_node(text, node)
        if hit is not None:
            hits.append(hit)
    hits.sort(key=lambda h: (int(h["start_idx"]), -int(h["end_idx"])))
    # Greedy non-overlap: keep earlier / longer
    kept: list[dict[str, Any]] = []
    last_end = -1
    for h in hits:
        if int(h["start_idx"]) < last_end:
            continue
        kept.append(h)
        last_end = int(h["end_idx"])
    return kept


_CAPS_STRIP = "\"'\u2018\u2019\u201c\u201d()[]{},.;:!?"


def print_caps_marks(text: str) -> list[tuple[int, str]]:
    """Sentence-initial all-caps tokens (>=2 letters): print attention signal.

    Layout feature only (absent in handwriting); never formula evidence.
    Returns (token_index, token) with token_index in ``tokenize`` indexing.
    """
    tokens = tokenize(text)
    marks: list[tuple[int, str]] = []
    prev_ends_sentence = True
    for i, tok in enumerate(tokens):
        core = tok.strip(_CAPS_STRIP)
        letters = [c for c in core if c.isalpha()]
        if (
            prev_ends_sentence
            and len(letters) >= 2
            and core == core.upper()
            and all(c.isalpha() or c in "-'" for c in core)
        ):
            marks.append((i, core))
        prev_ends_sentence = tok.rstrip("\"'\u2018\u2019\u201c\u201d)]}").endswith(
            (".", ";", ":", "!", "?")
        )
    return marks


def caps_metrics(sequences: list[dict[str, Any]]) -> dict[str, float | None]:
    """Per-year share of resolutions with >=1 mark / with a WAAR|WAER mark."""
    n = len(sequences)
    if n == 0:
        return {"frac_caps_any": None, "frac_caps_waar": None}
    any_n = sum(1 for s in sequences if s.get("caps_marks"))
    waar_n = sum(
        1
        for s in sequences
        if any(str(t).upper() in {"WAAR", "WAER"} for _, t in (s.get("caps_marks") or []))
    )
    return {"frac_caps_any": any_n / n, "frac_caps_waar": waar_n / n}


def build_sequences(
    texts: Any,
    nodes: list[dict[str, Any]],
    *,
    year: int = DEFAULT_YEAR,
) -> list[dict[str, Any]]:
    sequences: list[dict[str, Any]] = []
    records = texts.to_dict(orient="records") if hasattr(texts, "to_dict") else list(texts)
    for r in records:
        rid = str(r.get("id") or r.get("resolution_id") or "")
        text = str(r.get("resolutions_text") or r.get("text") or "")
        hits = ordered_hits_for_text(text, nodes)
        sequences.append(
            {
                "id": rid,
                "year": year,
                "n_hits": len(hits),
                "ordered_ids": [h["formula_id"] for h in hits],
                "hits": hits,
                "waar_op_wording": next(
                    (h.get("wording") for h in hits if h["formula_id"] == "waar_op"),
                    None,
                ),
                "welkom_sessie_wording": next(
                    (h.get("wording") for h in hits if h["formula_id"] == "welkom_sessie"),
                    None,
                ),
                "caps_marks": print_caps_marks(text),
                "is_empty": len(hits) == 0,
            }
        )
    return sequences


def node_meta_from_catalog(nodes: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    meta: dict[str, dict[str, Any]] = {}
    for n in nodes:
        nid = str(n["node_id"])
        surfaces = n.get("surfaces") or []
        meta[nid] = {
            "role": n.get("role"),
            "surface": surfaces[0] if surfaces else None,
            "source": n.get("source"),
            "pocket": n.get("hinge_id"),
            "notes": n.get("notes"),
            "provisional": bool(n.get("provisional")),
            "place_band": n.get("place_band"),
        }
    meta[EMPTY_ID] = {
        "role": "sentinel",
        "surface": None,
        "source": "sentinel",
        "pocket": None,
        "notes": "no hinge/spine hits",
    }
    meta[END_ID] = {
        "role": "sentinel",
        "surface": None,
        "source": "sentinel",
        "pocket": None,
        "notes": "after last hit",
    }
    return meta


def fixture_texts() -> list[dict[str, Any]]:
    return [
        {
            "id": "g1",
            "resolutions_text": (
                "Ontfangen een missive van den Resident, houdende advertentie. "
                "WAAR op gedelibereert zynde is goedgevonden ende verstaen, "
                "mits deesen te consenteeren in het versoek."
            ),
        },
        {
            "id": "g2",
            "resolutions_text": (
                "Op de Requeste van Jan, IS ter Vergaderinge geleesen de Requeste. "
                "is goedgevonden en verstaan, dat copie van de voorschreve requeste "
                "gestelt sal werden in handen van de Raaden van State."
            ),
        },
        {
            "id": "g3",
            "resolutions_text": (
                "Ontfangen een Missive houdende advertentie. "
                "Waer op geen resolutie is gevallen."
            ),
        },
        {
            "id": "g4",
            "resolutions_text": (
                "goedgevonden ende verstaen, mits desen te committeren den Heere X, "
                "en te versoeken de Heeren Gedeputeerden."
            ),
        },
        {
            "id": "g5",
            "resolutions_text": "Lorem ipsum without formula cues.",
        },
        {
            "id": "g6",
            "resolutions_text": (
                "is goedgevonden en verstaan, dat het versoek afgewezen sal werden."
            ),
        },
    ]


def fixture_matrix(
    *,
    include_provisional: bool = True,
) -> dict[str, Any]:
    nodes = build_node_catalog(
        hinge_rows=default_seed_rows(),
        candidates=[],  # fixture: no live spine dependency
        include_provisional=include_provisional,
    )
    # Minimal spine for fixture
    nodes.append(
        {
            "node_id": "spine_houdende",
            "role": "spine",
            "surfaces": ["houdende"],
            "place_band": "mid",
            "move": None,
            "layer": "carrier",
            "provisional": False,
            "hinge_id": None,
            "source": "fixture",
            "notes": "place=mid",
        }
    )
    sequences = build_sequences(fixture_texts(), nodes, year=DEFAULT_YEAR)
    meta = node_meta_from_catalog(nodes)
    matrix = build_probabilistic_matrix(sequences, node_meta=meta, year=DEFAULT_YEAR)
    matrix["step"] = STEP_ID
    matrix["n_catalog_nodes"] = len(nodes)
    return matrix, sequences, nodes


def run_year_hinge_matrix(
    *,
    year: int = DEFAULT_YEAR,
    limit: int | None = None,
    include_provisional: bool = True,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], dict[str, str]]:
    from formulation.formula_type_presence import load_year_slice

    texts = load_year_slice(year)
    if limit is not None:
        texts = texts.head(int(limit)).copy()
    try:
        candidates = load_candidates(from_fixture=False)
    except Exception:
        candidates = load_candidates(from_fixture=True)
    nodes = build_node_catalog(
        candidates=candidates,
        include_provisional=include_provisional,
    )
    sequences = build_sequences(texts, nodes, year=year)
    meta = node_meta_from_catalog(nodes)
    matrix = build_probabilistic_matrix(sequences, node_meta=meta, year=year)
    matrix["step"] = STEP_ID
    matrix["limit"] = limit
    matrix["n_catalog_nodes"] = len(nodes)
    matrix["n_provisional"] = sum(1 for n in nodes if n.get("provisional"))
    texts_by_id = {
        str(r["id"]): str(r.get("resolutions_text") or "")
        for r in texts.to_dict(orient="records")
    }
    return matrix, sequences, nodes, texts_by_id


def dag_from_matrix(
    matrix: dict[str, Any],
    *,
    min_n: int = DEFAULT_MIN_EDGE_N,
) -> dict[str, Any]:
    """Weighted DAG: edges with n_adjacent >= min_n, excluding END self-noise."""
    edges_in = list(matrix.get("edges") or [])
    kept: list[dict[str, Any]] = []
    for e in edges_in:
        n = int(e.get("n_adjacent") or 0)
        if n < int(min_n):
            continue
        a = str(e.get("from_id") or e.get("from") or "")
        b = str(e.get("to_id") or e.get("to") or "")
        if not a or not b:
            # STEPT1z uses from_formula / to_formula
            a = str(e.get("from_formula") or "")
            b = str(e.get("to_formula") or "")
        if b == EMPTY_ID:
            continue
        kept.append(
            {
                "from_id": a,
                "to_id": b,
                "n_adjacent": n,
                "p_adjacent": e.get("p_adjacent"),
                "from_role": e.get("from_role"),
                "to_role": e.get("to_role"),
            }
        )
    node_ids = sorted({e["from_id"] for e in kept} | {e["to_id"] for e in kept})
    return {
        "step": STEP_ID,
        "min_n": int(min_n),
        "n_edges": len(kept),
        "n_nodes": len(node_ids),
        "nodes": node_ids,
        "edges": kept,
    }


def mermaid_from_dag(dag: dict[str, Any], *, max_edges: int = 40) -> str:
    edges = sorted(
        dag.get("edges") or [],
        key=lambda e: -int(e.get("n_adjacent") or 0),
    )[:max_edges]
    lines = ["flowchart LR"]
    for e in edges:
        a = re.sub(r"[^A-Za-z0-9_]", "_", str(e["from_id"]))
        b = re.sub(r"[^A-Za-z0-9_]", "_", str(e["to_id"]))
        n = int(e.get("n_adjacent") or 0)
        lines.append(f'  {a}["{e["from_id"]}"] -->|{n}| {b}["{e["to_id"]}"]')
    return "\n".join(lines)


def cover_report(
    sequences: list[dict[str, Any]],
    dag: dict[str, Any],
) -> dict[str, Any]:
    edge_set = {
        (str(e["from_id"]), str(e["to_id"])) for e in (dag.get("edges") or [])
    }
    n = len(sequences)
    bands = Counter()
    path_ok = 0
    residual: list[dict[str, Any]] = []
    for seq in sequences:
        ids = list(seq.get("ordered_ids") or [])
        k = len(ids)
        if k == 0:
            bands["0"] += 1
        elif k == 1:
            bands["1"] += 1
        else:
            bands["ge2"] += 1
        realized = False
        if k >= 2:
            for i in range(k - 1):
                if (ids[i], ids[i + 1]) in edge_set:
                    realized = True
                    break
            # also allow last → END if that edge kept
            if (ids[-1], END_ID) in edge_set:
                realized = True
        if realized:
            path_ok += 1
        elif k >= 1:
            residual.append(
                {
                    "id": seq.get("id"),
                    "n_hits": k,
                    "ordered_ids": ids,
                    "reason": "hits_but_no_kept_dag_edge" if k >= 2 else "single_hit",
                }
            )
    return {
        "step": STEP_ID,
        "n_resolutions": n,
        "n_hits_0": bands["0"],
        "n_hits_1": bands["1"],
        "n_hits_ge2": bands["ge2"],
        "frac_hits_0": round(bands["0"] / n, 4) if n else None,
        "frac_hits_1": round(bands["1"] / n, 4) if n else None,
        "frac_hits_ge2": round(bands["ge2"] / n, 4) if n else None,
        "n_path_in_dag": path_ok,
        "frac_path_in_dag": round(path_ok / n, 4) if n else None,
        "n_residual": len(residual),
        "residual_sample": residual[:50],
        "dag_min_n": dag.get("min_n"),
        "dag_n_edges": dag.get("n_edges"),
        **_caps_round(caps_metrics(sequences)),
    }


def _caps_round(m: dict[str, float | None]) -> dict[str, float | None]:
    return {k: (round(v, 4) if v is not None else None) for k, v in m.items()}


def gap_sample_rows(
    sequences: list[dict[str, Any]],
    texts_by_id: dict[str, str],
    *,
    cap: int = 40,
) -> list[dict[str, Any]]:
    """Thin-cover / empty sample for human xlsx."""
    empty = [s for s in sequences if s.get("is_empty")]
    thin = [s for s in sequences if int(s.get("n_hits") or 0) == 1]
    rows: list[dict[str, Any]] = []
    for band, bucket in (("empty", empty), ("thin", thin)):
        for s in bucket[: cap // 2]:
            rid = str(s.get("id"))
            text = texts_by_id.get(rid, "")
            rows.append(
                {
                    "band": band,
                    "id": rid,
                    "n_hits": s.get("n_hits"),
                    "ordered_ids": " > ".join(s.get("ordered_ids") or []),
                    "text_trunc": (text[:280] + "…") if len(text) > 280 else text,
                }
            )
    return rows


def write_hinge_xlsx(
    path: Path,
    matrix: dict[str, Any],
    dag: dict[str, Any],
    cover: dict[str, Any],
    nodes: list[dict[str, Any]],
) -> Path:
    import pandas as pd

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    edges = list(matrix.get("edges") or [])
    # wide P
    p_adj = matrix.get("P_adjacent") or {}
    cols = list(matrix.get("columns") or [])
    p_rows = []
    for frm, dist in p_adj.items():
        row = {"from": frm}
        for c in cols:
            row[c] = dist.get(c, 0.0)
        p_rows.append(row)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame(p_rows).to_excel(writer, sheet_name="P_adjacent", index=False)
        pd.DataFrame(edges).to_excel(writer, sheet_name="edges", index=False)
        pd.DataFrame(nodes).to_excel(writer, sheet_name="nodes", index=False)
        pd.DataFrame(dag.get("edges") or []).to_excel(
            writer, sheet_name="dag_edges", index=False
        )
        pd.DataFrame([cover]).to_excel(writer, sheet_name="cover", index=False)
        pd.DataFrame(cover.get("residual_sample") or []).to_excel(
            writer, sheet_name="residual", index=False
        )
    return path


__all__ = [
    "STEP_ID",
    "DEFAULT_YEAR",
    "DEFAULT_MIN_EDGE_N",
    "LOGICAL_MATRIX",
    "LOGICAL_METRICS",
    "LOGICAL_NODES",
    "LOGICAL_SCORES",
    "LOGICAL_DAG",
    "LOGICAL_COVER",
    "LOGICAL_XLSX",
    "LOGICAL_GAP_XLSX",
    "seeded_decision_positive_surfaces",
    "apply_hinge_surface_seeds",
    "write_hinge_fixture_with_surfaces",
    "build_node_catalog",
    "build_sequences",
    "fixture_matrix",
    "run_year_hinge_matrix",
    "dag_from_matrix",
    "mermaid_from_dag",
    "cover_report",
    "gap_sample_rows",
    "write_hinge_xlsx",
]
