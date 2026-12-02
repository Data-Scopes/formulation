"""STEPT_graph_a: read-only peer lexicon from republic-classification FormulaNode v2.

Phrases / variants / distractors only. No auto-mint into formula_templates.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from data_io import load_jsonl

LOGICAL_NAME = "classification_formula_nodes"
FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tests"
    / "fixtures"
    / "classification_formula_nodes.jsonl"
)

# Static map: classification source_name → formulation hinge_id (or null).
# Unmapped nodes stay peer witnesses only.
SOURCE_TO_HINGE: dict[str, str | None] = {
    "gedelibereert_hinge": "waar_op",
    "deliberatie_hinge": "waar_op",  # na(e) voorgaende deliberatie = wording of waar_op
    "goedgevonden": "goedgevonden",
    "geen_resolutie_gevallen": "geen_resolutie",
    "consent": "decision_positive",
    "committeren": "decision_positive",
    "geaccordeert": "decision_positive",
    "affgeslagen": "decision_negative",
    "is_opgehouden": "decision_deferred",
    "referral_missive": "in_handen",
    "referral_requeste": "in_handen",
    "notification_only": None,
    "hebben_gedeputeerden": None,
    "hebben_hoogmogende": None,
    "geresolveert": None,
}

# place_band / move / layer defaults when hinge_id is known
HINGE_BAND_HINTS: dict[str, tuple[str, str, str]] = {
    "waar_op": ("decision", "decide", "scaffolding"),
    "goedgevonden": ("decision", "decide", "scaffolding"),
    "geen_resolutie": ("decision", "null", "scaffolding"),
    "in_handen": ("referral", "refer", "scaffolding"),
    "decision_positive": ("decision", "decide", "carrier"),
    "decision_negative": ("decision", "decide", "carrier"),
    "decision_deferred": ("decision", "decide", "carrier"),
}

REQUIRED_COLUMNS = (
    "source_name",
    "level",
    "phrase",
    "variants",
    "distractors",
    "standalone",
    "parent_name",
    "hinge_id",
    "place_band",
    "move",
    "layer",
    "mapping_status",
)


def _walk_nodes(
    node: Any,
    *,
    parent_name: str | None,
    out: list[dict[str, Any]],
    seen: set[str],
) -> None:
    name = str(node.name)
    if name in seen:
        # Same branch object may appear under multiple hinges; keep first walk,
        # still record alternate parents in a later pass if needed.
        return
    seen.add(name)
    hinge_id = SOURCE_TO_HINGE.get(name, None)
    if name not in SOURCE_TO_HINGE:
        hinge_id = None
        mapping_status = "unmapped"
    elif hinge_id is None:
        mapping_status = "unmapped"
    else:
        mapping_status = "mapped"
    place_band = move = layer = None
    if hinge_id and hinge_id in HINGE_BAND_HINTS:
        place_band, move, layer = HINGE_BAND_HINTS[hinge_id]
    out.append(
        {
            "source_name": name,
            "level": str(node.level),
            "phrase": str(node.phrase),
            "variants": list(node.variants or []),
            "distractors": list(node.distractors or []),
            "standalone": bool(node.standalone),
            "parent_name": parent_name,
            "hinge_id": hinge_id,
            "place_band": place_band,
            "move": move,
            "layer": layer,
            "mapping_status": mapping_status,
        }
    )
    for child in getattr(node, "children", []) or []:
        _walk_nodes(child, parent_name=name, out=out, seen=seen)


def extract_from_tree(
    roots: list[Any],
    standalone_nodes: list[Any],
) -> list[dict[str, Any]]:
    """Flatten FormulaNode v2 roots + standalones into peer rows."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for root in roots:
        _walk_nodes(root, parent_name=None, out=out, seen=seen)
    for node in standalone_nodes:
        # Standalone may already have been walked as a child; skip dupes.
        if str(node.name) in seen:
            continue
        _walk_nodes(node, parent_name=None, out=out, seen=seen)
    return out


def extract_from_sibling_repo(
    classification_root: Path | None = None,
) -> list[dict[str, Any]]:
    """Import build_tree_v2 from a local republic-classification checkout.

    Stubs ``duckdb`` (pipeline import-time dep) so formulation need not
    install it just to refresh the phrase fixture.
    """
    import importlib.util
    import sys
    import types

    root = classification_root or (
        Path(__file__).resolve().parents[2] / "republic-classification"
    )
    vocab = root / "scripts" / "vocab_building"
    if not vocab.is_dir():
        raise FileNotFoundError(f"classification vocab_building not found: {vocab}")
    sys.path.insert(0, str(vocab))
    stubbed = "duckdb" not in sys.modules
    if stubbed:
        sys.modules["duckdb"] = types.ModuleType("duckdb")
    try:
        spec = importlib.util.spec_from_file_location(
            "run_formula_pipeline_peer",
            vocab / "run_formula_pipeline.py",
        )
        if spec is None or spec.loader is None:
            raise ImportError("cannot load run_formula_pipeline")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        roots, standalone = mod.build_tree_v2()
        return extract_from_tree(roots, standalone)
    finally:
        if str(vocab) in sys.path:
            sys.path.remove(str(vocab))
        if stubbed:
            sys.modules.pop("duckdb", None)


def annotate_row(row: dict[str, Any]) -> dict[str, Any]:
    """Ensure mapping fields from SOURCE_TO_HINGE."""
    name = str(row.get("source_name") or "")
    hinge_id = SOURCE_TO_HINGE.get(name) if name in SOURCE_TO_HINGE else None
    if name not in SOURCE_TO_HINGE:
        mapping_status = "unmapped"
        hinge_id = None
    elif hinge_id is None:
        mapping_status = "unmapped"
    else:
        mapping_status = "mapped"
    place_band = move = layer = None
    if hinge_id and hinge_id in HINGE_BAND_HINTS:
        place_band, move, layer = HINGE_BAND_HINTS[hinge_id]
    out = {
        "source_name": name,
        "level": row.get("level"),
        "phrase": row.get("phrase"),
        "variants": list(row.get("variants") or []),
        "distractors": list(row.get("distractors") or []),
        "standalone": bool(row.get("standalone")),
        "parent_name": row.get("parent_name"),
        "hinge_id": hinge_id,
        "place_band": place_band,
        "move": move,
        "layer": layer,
        "mapping_status": mapping_status,
    }
    return out


def load_peer_rows(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or FIXTURE_PATH
    return [annotate_row(r) for r in load_jsonl(p)]


# "in deliberatie geleijt/geleyt/geleit" opens a deliberation; not a waar_op wording.
_EXCLUDED_PEER_SURFACE_RE = re.compile(r"\bin\s+deliberatie\s+gele", re.I)


def surfaces_for_hinge(
    rows: list[dict[str, Any]],
    hinge_id: str,
) -> list[str]:
    """Unique phrase+variants mapped to hinge_id (not distractors)."""
    out: list[str] = []
    seen: set[str] = set()
    for r in rows:
        if r.get("hinge_id") != hinge_id:
            continue
        for s in [r.get("phrase"), *(r.get("variants") or [])]:
            if not s:
                continue
            if _EXCLUDED_PEER_SURFACE_RE.search(str(s)):
                continue
            key = str(s).casefold()
            if key in seen:
                continue
            seen.add(key)
            out.append(str(s))
    return out


def write_fixture(
    rows: list[dict[str, Any]],
    path: Path | None = None,
) -> Path:
    p = path or FIXTURE_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(annotate_row(r), ensure_ascii=False) + "\n")
    return p


def validate_peer_rows(rows: list[dict[str, Any]]) -> list[str]:
    problems: list[str] = []
    if not rows:
        problems.append("empty peer lexicon")
    names: set[str] = set()
    for r in rows:
        name = str(r.get("source_name") or "")
        if not name:
            problems.append("row missing source_name")
            continue
        if name in names:
            problems.append(f"duplicate source_name {name}")
        names.add(name)
        if not r.get("phrase"):
            problems.append(f"{name}: missing phrase")
        ms = r.get("mapping_status")
        if ms not in {"mapped", "unmapped"}:
            problems.append(f"{name}: bad mapping_status {ms!r}")
        if ms == "mapped" and not r.get("hinge_id"):
            problems.append(f"{name}: mapped without hinge_id")
        if ms == "unmapped" and r.get("hinge_id"):
            problems.append(f"{name}: unmapped but hinge_id set")
    return problems


__all__ = [
    "LOGICAL_NAME",
    "FIXTURE_PATH",
    "SOURCE_TO_HINGE",
    "extract_from_tree",
    "extract_from_sibling_repo",
    "load_peer_rows",
    "surfaces_for_hinge",
    "write_fixture",
    "validate_peer_rows",
    "annotate_row",
]
