"""STEPT_decision_f — bake mid + after spine lefts into candidates.

Durable masks live in ``BAKED_MID_LEFTS`` / ``BAKED_AFTER_LEFTS`` (via
``apply_left_slots``). This module persists named catalogue rows
(place=mid / place=after). No measure / promote / blueprint.
"""

from __future__ import annotations

from typing import Any

from formulation.after_decision import (
    BAKED_AFTER_LEFTS,
    LEFT_DAT_COPIE_VOORS,
    LEFT_MITS_DEESEN_TE,
    mask_after_slots,
)
from formulation.mid_band import (
    BAKED_MID_CARRIERS,
    BAKED_MID_LEFTS,
    CANONIC_HOUDENDE,
    CANONIC_REQUESTE_VAN,
    CANONIC_RESOLUTIE_VAN,
    CANONIC_WAARBIJ,
    mask_mid_slots,
)
from formulation.opener_candidates import (
    OpenerCandidatesError,
    find_row,
    load_candidates,
    save_candidates,
    validate_rows,
)

STEP_ID = "STEPT_decision_f"

# Superseded narrow left (STEPT_decision_f first bake).
_SUPERSEDED_IDS = frozenset({"volgens_resolutie_van"})

# candidate_id → (canonic, place, seed note fragment)
SPINE_LEFT_SPECS: tuple[tuple[str, str, str, str], ...] = (
    (
        "houdende",
        CANONIC_HOUDENDE,
        "mid",
        "mid carrier (containing); already STEPT_decision_d",
    ),
    (
        "waarbij",
        CANONIC_WAARBIJ,
        "mid",
        "mid carrier (whereby); OCR waerby → waarbij",
    ),
    (
        "resolutie_van",
        CANONIC_RESOLUTIE_VAN,
        "mid",
        "mid resolution-ref; date/tail → [slot]; not HHM/volgens-specific",
    ),
    (
        "requeste_van",
        CANONIC_REQUESTE_VAN,
        "mid",
        "mid requeste-ref; party → [slot]; op de / de frames collapse",
    ),
    (
        "mits_deesen_te",
        LEFT_MITS_DEESEN_TE,
        "after",
        "after transition carrier; infinitive+args → [slot]",
    ),
    (
        "dat_copie_voorschreeve",
        LEFT_DAT_COPIE_VOORS,
        "after",
        "after dat dispatch family; doc/addressee tails → [slot]",
    ),
)

SEED_REFS = [
    "plans/steps/STEPT_decision_e-after-decision-inventory.md",
    "docs/proofs/multi-template-registry/STEPT_decision_e-after-decision-inventory.md",
    "plans/steps/STEPT_decision_f-bake-spine-lefts.md",
    "docs/DECISIONS.md:2026-10-28-spine-lefts",
]


def spine_left_row(
    candidate_id: str,
    canonic: str,
    place: str,
    note: str,
) -> dict[str, Any]:
    return {
        "candidate_id": candidate_id,
        "canonic": canonic,
        "es_proposition_type": None,
        "source": "spine_lefts_1780",
        "status": "named",
        "operating_cut": None,
        "recall": None,
        "fp_rate": None,
        "n_cloud_accepted": None,
        "n_empty_support": None,
        "empty_delta": None,
        "n_present": None,
        "n_proto_cores": None,
        "a_verdict": None,
        "promote_verdict": None,
        "comparison_year": 1780,
        "measured_at": None,
        "wired_at": None,
        "proposed_promote_at": None,
        "seed_refs": list(SEED_REFS),
        "notes": (
            f"STEPT_decision_f: place={place}; {note}. "
            "Left → [slot] via apply_left_slots; no measure/promote."
        ),
        "surfaces": [canonic],
    }


def bake_spine_lefts_into_candidates(
    rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Insert or refresh named spine lefts; refuse blueprint overwrite."""
    out = [dict(r) for r in (rows if rows is not None else load_candidates())]
    # Drop superseded narrow resolutie left.
    out = [
        r
        for r in out
        if str(r.get("candidate_id") or "") not in _SUPERSEDED_IDS
    ]
    for cid, canonic, place, note in SPINE_LEFT_SPECS:
        try:
            existing = find_row(out, cid)
        except OpenerCandidatesError:
            existing = None
        if existing is not None and existing.get("status") == "blueprint":
            raise OpenerCandidatesError(
                f"{cid}: refuse overwrite of blueprint"
            )
        fresh = spine_left_row(cid, canonic, place, note)
        if existing is None:
            out.append(fresh)
        else:
            for key in (
                "canonic",
                "status",
                "source",
                "notes",
                "surfaces",
                "seed_refs",
                "comparison_year",
                "es_proposition_type",
            ):
                existing[key] = fresh[key]
    validate_rows(out)
    return out


def bake_gates(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    gates: list[dict[str, Any]] = []
    for cid, canonic, _place, _note in SPINE_LEFT_SPECS:
        row = find_row(rows, cid)
        gates.append(
            {
                "scenario": f"named_{cid}",
                "gate": f"status=named; canonic={canonic!r}",
                "pass": row.get("status") == "named"
                and str(row.get("canonic") or "") == canonic,
                "detail": {
                    "status": row.get("status"),
                    "canonic": row.get("canonic"),
                },
            }
        )

    gates.append(
        {
            "scenario": "mid_mask_houdende",
            "gate": "houdende advertentie… → houdende [slot]",
            "pass": mask_mid_slots("houdende advertentie van den stand")
            == "houdende [slot]",
            "detail": {"lefts": list(BAKED_MID_LEFTS)},
        }
    )
    gates.append(
        {
            "scenario": "mid_mask_waarbij",
            "gate": "waarbij / waerby → waarbij [slot]",
            "pass": mask_mid_slots("waarbij den suppliant versoekt")
            == "waarbij [slot]"
            and mask_mid_slots("waerby den suppliant versoekt dispensatie")
            == "waarbij [slot]",
            "detail": {"carriers": list(BAKED_MID_CARRIERS)},
        }
    )
    gates.append(
        {
            "scenario": "mid_mask_resolutie_van",
            "gate": "any … resolutie(n) van DATE → resolutie van [slot]",
            "pass": mask_mid_slots(
                "volgens haar hoog mog. resolutie van den 25 february 1723"
            )
            == f"{CANONIC_RESOLUTIE_VAN} [slot]"
            and mask_mid_slots(
                "vervat in haar hoog mog. resolutien van den 10 augusty 1651"
            )
            == f"{CANONIC_RESOLUTIE_VAN} [slot]"
            and mask_mid_slots(
                "gerequireert by haar hoog mogende resolutie van den 23 maart"
            )
            == f"{CANONIC_RESOLUTIE_VAN} [slot]",
            "detail": {"canonic": CANONIC_RESOLUTIE_VAN},
        }
    )
    gates.append(
        {
            "scenario": "mid_mask_requeste_van",
            "gate": "op de / de requeste van PARTY → requeste van [slot]",
            "pass": mask_mid_slots(
                "op de requeste van isaac joachim levy, woonende te amsterdam"
            )
            == f"{CANONIC_REQUESTE_VAN} [slot]"
            and mask_mid_slots(
                "de requeste van a. j. van schenk, directeur"
            )
            == f"{CANONIC_REQUESTE_VAN} [slot]",
            "detail": {"canonic": CANONIC_REQUESTE_VAN},
        }
    )
    gates.append(
        {
            "scenario": "after_mask_mits",
            "gate": "mits deesen te VERB… → mits deesen te [slot]",
            "pass": mask_after_slots(
                "mits deesen te committeeren gemelde heere c. koel tot raad"
            )
            == f"{LEFT_MITS_DEESEN_TE} [slot]",
            "detail": {"lefts": list(BAKED_AFTER_LEFTS)},
        }
    )
    gates.append(
        {
            "scenario": "after_mask_dat_copie",
            "gate": "dat copie van de voorschreeve … → left [slot]",
            "pass": mask_after_slots(
                "dat copie van de voorschreeve requeste gesonden sal worden "
                "aan den heere"
            )
            == f"{LEFT_DAT_COPIE_VOORS} [slot]",
            "detail": {"left": LEFT_DAT_COPIE_VOORS},
        }
    )
    gates.append(
        {
            "scenario": "no_promote",
            "gate": "no spine left is blueprint / a_verdict",
            "pass": all(
                find_row(rows, cid).get("status") != "blueprint"
                and find_row(rows, cid).get("a_verdict") in (None, "")
                for cid, *_ in SPINE_LEFT_SPECS
            ),
            "detail": {"ids": [c[0] for c in SPINE_LEFT_SPECS]},
        }
    )
    gates.append(
        {
            "scenario": "superseded_dropped",
            "gate": "volgens_resolutie_van removed from queue",
            "pass": all(
                str(r.get("candidate_id") or "") not in _SUPERSEDED_IDS
                for r in rows
            ),
            "detail": {"superseded": sorted(_SUPERSEDED_IDS)},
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
            "STEPT_decision_f: opener_candidates + mid/after spine lefts "
            "(general resolutie/requeste van)"
        ),
    )
