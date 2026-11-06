"""STEPT_decision_d — bake named mid carrier ``houdende`` into candidates.

Shared human catalogue = ``opener_candidates`` (place noted as mid).
Mask already lives in ``mid_band.mask_mid_slots``; this step persists the name.
"""

from __future__ import annotations

from typing import Any

from formulation.mid_band import BAKED_MID_CARRIERS, CANONIC_HOUDENDE, mask_mid_slots
from formulation.opener_candidates import (
    OpenerCandidatesError,
    find_row,
    load_candidates,
    save_candidates,
    validate_rows,
)

STEP_ID = "STEPT_decision_d"
CANDIDATE_ID = "houdende"

HOUDENDE_SEED_REFS = [
    "plans/steps/STEPT_decision_c-mid-band-inventory.md",
    "docs/proofs/multi-template-registry/STEPT_decision_c-mid-band-inventory.md",
    "plans/steps/STEPT_decision_d-bake-houdende.md",
    "docs/DECISIONS.md:2026-10-28-houdende-steer",
]


def houdende_candidate_row(
    *,
    n_empty_support: int = 796,
) -> dict[str, Any]:
    """Named mid-band carrier row (not an opener blueprint)."""
    return {
        "candidate_id": CANDIDATE_ID,
        "canonic": CANONIC_HOUDENDE,
        "es_proposition_type": None,
        "source": "mid_band_1780",
        "status": "named",
        "operating_cut": None,
        "recall": None,
        "fp_rate": None,
        "n_cloud_accepted": None,
        "n_empty_support": int(n_empty_support),
        "empty_delta": None,
        "n_present": None,
        "n_proto_cores": None,
        "a_verdict": None,
        "promote_verdict": None,
        "comparison_year": 1780,
        "measured_at": None,
        "wired_at": None,
        "proposed_promote_at": None,
        "seed_refs": list(HOUDENDE_SEED_REFS),
        "notes": (
            "STEPT_decision_d: mid-band carrier (containing); content → [slot]. "
            "Place=mid (not opener). Resolution/requeste-ref skim residuals = "
            "compare later. No measure/promote this step."
        ),
        "surfaces": [CANONIC_HOUDENDE],
    }


def bake_houdende_into_candidates(
    rows: list[dict[str, Any]] | None = None,
    *,
    n_empty_support: int = 796,
) -> list[dict[str, Any]]:
    """Insert or refresh named ``houdende``; refuse overwrite of blueprints."""
    out = [dict(r) for r in (rows if rows is not None else load_candidates())]
    try:
        existing = find_row(out, CANDIDATE_ID)
    except OpenerCandidatesError:
        existing = None
    if existing is not None and existing.get("status") == "blueprint":
        raise OpenerCandidatesError(
            f"{CANDIDATE_ID}: refuse overwrite of blueprint"
        )
    fresh = houdende_candidate_row(n_empty_support=n_empty_support)
    if existing is None:
        out.append(fresh)
    else:
        # Refresh name/canonic/notes; keep any future evidence fields if present.
        for key in (
            "canonic",
            "status",
            "source",
            "notes",
            "surfaces",
            "seed_refs",
            "n_empty_support",
            "comparison_year",
            "es_proposition_type",
        ):
            existing[key] = fresh[key]
    validate_rows(out)
    return out


def bake_gates(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    row = find_row(rows, CANDIDATE_ID)
    gates: list[dict[str, Any]] = []
    gates.append(
        {
            "scenario": "named_canonic",
            "gate": "status=named; canonic=houdende",
            "pass": row.get("status") == "named"
            and str(row.get("canonic") or "") == CANONIC_HOUDENDE,
            "detail": {
                "status": row.get("status"),
                "canonic": row.get("canonic"),
            },
        }
    )
    gates.append(
        {
            "scenario": "slot_mask",
            "gate": "houdende advertentie… → houdende [slot]",
            "pass": mask_mid_slots("houdende advertentie van den stand")
            == "houdende [slot]",
            "detail": {"baked": list(BAKED_MID_CARRIERS)},
        }
    )
    gates.append(
        {
            "scenario": "no_promote",
            "gate": "a_verdict/promote_verdict blank; not blueprint",
            "pass": row.get("status") != "blueprint"
            and row.get("a_verdict") in (None, "")
            and row.get("promote_verdict") in (None, ""),
            "detail": {
                "a_verdict": row.get("a_verdict"),
                "promote_verdict": row.get("promote_verdict"),
            },
        }
    )
    gates.append(
        {
            "scenario": "baked_constant",
            "gate": "BAKED_MID_CARRIERS contains houdende",
            "pass": CANONIC_HOUDENDE in BAKED_MID_CARRIERS,
            "detail": {"carriers": list(BAKED_MID_CARRIERS)},
        }
    )
    return gates


def save_baked(
    rows: list[dict[str, Any]],
    *,
    script: str,
) -> None:
    save_candidates(
        rows,
        script=script,
        description=(
            "STEPT_decision_d: opener_candidates + named mid carrier houdende"
        ),
    )
