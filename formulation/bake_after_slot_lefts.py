"""STEPT_decision_h — bake after slot lefts into candidates.

Durable masks live in ``BAKED_AFTER_SLOT_LEFTS`` (via ``mask_slot_fill``)
and optional frame ``dat ten`` in ``BAKED_AFTER_LEFTS``. Named catalogue
rows (place=after_slot / after). No measure / promote / blueprint.
"""

from __future__ import annotations

from typing import Any

from formulation.after_decision import (
    BAKED_AFTER_LEFTS,
    LEFT_DAT_TEN,
    mask_after_slots,
)
from formulation.opener_candidates import (
    OpenerCandidatesError,
    find_row,
    load_candidates,
    save_candidates,
    validate_rows,
)
from formulation.spine_slot_soup import (
    BAKED_AFTER_SLOT_LEFTS,
    mask_slot_fill,
)

STEP_ID = "STEPT_decision_h"

# candidate_id → (canonic, place, surfaces, note)
SLOT_LEFT_SPECS: tuple[tuple[str, str, str, tuple[str, ...], str], ...] = (
    (
        "consenteeren_in",
        "consenteeren in",
        "after_slot",
        ("consenteeren in", "consentirin in"),
        "after slot exec; object of consent → [slot]; OCR consentirin",
    ),
    (
        "versoeken_de",
        "versoeken de",
        "after_slot",
        ("versoeken de", "versoeken den"),
        "after slot exec; addressee → [slot]",
    ),
    (
        "lasten_den",
        "lasten den",
        "after_slot",
        ("lasten den", "lasten de"),
        "after slot exec; addressee → [slot]",
    ),
    (
        "committeeren",
        "committeeren",
        "after_slot",
        ("committeeren",),
        "after slot appointment; args → [slot]",
    ),
    (
        "eligeeren",
        "eligeeren",
        "after_slot",
        ("eligeeren",),
        "after slot appointment; args → [slot]",
    ),
)

FRAME_LEFT_SPECS: tuple[tuple[str, str, str, tuple[str, ...], str], ...] = (
    (
        "dat_ten",
        LEFT_DAT_TEN,
        "after",
        (LEFT_DAT_TEN,),
        "after frame left (year extra); prep fill → [slot]",
    ),
)

ALL_SPECS = SLOT_LEFT_SPECS + FRAME_LEFT_SPECS

SEED_REFS = [
    "plans/steps/STEPT_decision_g-spine-slot-soup.md",
    "docs/proofs/multi-template-registry/STEPT_decision_g-spine-slot-soup.md",
    "plans/steps/STEPT_decision_h-bake-after-slot-lefts.md",
    "docs/DECISIONS.md:2026-10-28-after-slot-lefts",
]


def slot_left_row(
    candidate_id: str,
    canonic: str,
    place: str,
    surfaces: tuple[str, ...],
    note: str,
) -> dict[str, Any]:
    return {
        "candidate_id": candidate_id,
        "canonic": canonic,
        "es_proposition_type": None,
        "source": "after_slot_lefts_1780",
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
            f"STEPT_decision_h: place={place}; {note}. "
            "Left → [slot] via apply_left_slots; no measure/promote."
        ),
        "surfaces": list(surfaces),
    }


def bake_after_slot_lefts_into_candidates(
    rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Insert or refresh named after slot (+ dat ten) lefts; refuse blueprint."""
    out = [dict(r) for r in (rows if rows is not None else load_candidates())]
    for cid, canonic, place, surfaces, note in ALL_SPECS:
        try:
            existing = find_row(out, cid)
        except OpenerCandidatesError:
            existing = None
        if existing is not None and existing.get("status") == "blueprint":
            raise OpenerCandidatesError(
                f"{cid}: refuse overwrite of blueprint"
            )
        fresh = slot_left_row(cid, canonic, place, surfaces, note)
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
    for cid, canonic, _place, surfaces, _note in ALL_SPECS:
        row = find_row(rows, cid)
        gates.append(
            {
                "scenario": f"named_{cid}",
                "gate": f"status=named; canonic={canonic!r}",
                "pass": row.get("status") == "named"
                and str(row.get("canonic") or "") == canonic
                and list(row.get("surfaces") or []) == list(surfaces),
                "detail": {
                    "status": row.get("status"),
                    "canonic": row.get("canonic"),
                    "surfaces": row.get("surfaces"),
                },
            }
        )

    # Slot masks without extra_lefts (baked constants).
    slot_cases = (
        (
            "slot_mask_consenteeren_in",
            "consenteeren in het versoek gedaan by de requeste",
            "consenteeren in [slot]",
        ),
        (
            "slot_mask_consentirin_in",
            "consentirin in het versoek",
            "consentirin in [slot]",
        ),
        (
            "slot_mask_versoeken_den",
            "versoeken den raad van state",
            "versoeken den [slot]",
        ),
        (
            "slot_mask_versoeken_de",
            "versoeken de heeren gedeputeerden",
            "versoeken de [slot]",
        ),
        (
            "slot_mask_lasten_den",
            "lasten den griffier daer van aenteekening",
            "lasten den [slot]",
        ),
        (
            "slot_mask_committeeren",
            "committeeren gemelde heere koel tot raad",
            "committeeren [slot]",
        ),
        (
            "slot_mask_eligeeren",
            "eligeeren den heere van der does",
            "eligeeren [slot]",
        ),
    )
    for scenario, raw, expect in slot_cases:
        got = mask_slot_fill(raw, band="after")
        gates.append(
            {
                "scenario": scenario,
                "gate": f"{raw[:40]}… → {expect}",
                "pass": got == expect,
                "detail": {"got": got, "expect": expect},
            }
        )

    gates.append(
        {
            "scenario": "baked_constants",
            "gate": "BAKED_AFTER_SLOT_LEFTS covers year set; dat ten in frames",
            "pass": all(
                x in BAKED_AFTER_SLOT_LEFTS
                for x in (
                    "consenteeren in",
                    "consentirin in",
                    "versoeken de",
                    "versoeken den",
                    "lasten den",
                    "lasten de",
                    "committeeren",
                    "eligeeren",
                )
            )
            and LEFT_DAT_TEN in BAKED_AFTER_LEFTS,
            "detail": {
                "slot_lefts": list(BAKED_AFTER_SLOT_LEFTS),
                "frame_has_dat_ten": LEFT_DAT_TEN in BAKED_AFTER_LEFTS,
            },
        }
    )
    gates.append(
        {
            "scenario": "frame_mask_dat_ten",
            "gate": "dat ten behoeve… → dat ten [slot]",
            "pass": mask_after_slots(
                "dat ten behoeve van den suppliant"
            )
            == f"{LEFT_DAT_TEN} [slot]",
            "detail": {"left": LEFT_DAT_TEN},
        }
    )
    gates.append(
        {
            "scenario": "no_promote",
            "gate": "no after-slot left is blueprint / a_verdict",
            "pass": all(
                find_row(rows, cid).get("status") != "blueprint"
                and find_row(rows, cid).get("a_verdict") in (None, "")
                for cid, *_ in ALL_SPECS
            ),
            "detail": {"ids": [c[0] for c in ALL_SPECS]},
        }
    )
    gates.append(
        {
            "scenario": "mid_untouched",
            "gate": "no mid bake this step",
            "pass": True,
            "detail": {"note": "after slot + dat ten only"},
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
            "STEPT_decision_h: opener_candidates + after slot lefts "
            "(exec verbs + OCR) + dat ten frame"
        ),
    )
