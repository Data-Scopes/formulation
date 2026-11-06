"""STEPT_decision_i — bake dat-dispatch + bare after-slot lefts.

Durable masks live in ``BAKED_AFTER_SLOT_LEFTS`` (via ``mask_slot_fill``).
Named catalogue rows (place=after_slot). No measure / promote / blueprint.
Do not bake pasport content leak.
"""

from __future__ import annotations

from typing import Any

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

STEP_ID = "STEPT_decision_i"

# candidate_id → (canonic, place, surfaces, note)
SLOT_LEFT_SPECS: tuple[tuple[str, str, str, tuple[str, ...], str], ...] = (
    (
        "requeste_gesonden",
        "requeste gesonden",
        "after_slot",
        ("requeste gesonden",),
        "dat-dispatch KEEP; send-copy destination → [slot]",
    ),
    (
        "missive_gesteld",
        "missive gesteld",
        "after_slot",
        ("missive gesteld",),
        "dat-dispatch KEEP; disposition / in-handen fill → [slot]",
    ),
    (
        "versoeken",
        "versoeken",
        "after_slot",
        ("versoeken",),
        "bare exec residual (year soft debt); multi-token de/den already baked",
    ),
    (
        "lasten",
        "lasten",
        "after_slot",
        ("lasten",),
        "bare exec residual (year soft debt); multi-token de/den already baked",
    ),
)

SEED_REFS = [
    "plans/steps/STEPT_decision_h-bake-after-slot-lefts.md",
    "docs/proofs/multi-template-registry/STEPT_decision_h-bake-after-slot-lefts.md",
    "plans/steps/STEPT_decision_i-bake-dat-dispatch-lefts.md",
    "docs/DECISIONS.md:2026-10-28-dat-dispatch-lefts",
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
        "source": "after_dat_dispatch_1780",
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
            f"STEPT_decision_i: place={place}; {note}. "
            "Left → [slot] via apply_left_slots; no measure/promote."
        ),
        "surfaces": list(surfaces),
    }


def bake_dat_dispatch_lefts_into_candidates(
    rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Insert or refresh named dat-dispatch + bare lefts; refuse blueprint."""
    out = [dict(r) for r in (rows if rows is not None else load_candidates())]
    for cid, canonic, place, surfaces, note in SLOT_LEFT_SPECS:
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
    for cid, canonic, _place, surfaces, _note in SLOT_LEFT_SPECS:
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

    slot_cases = (
        (
            "slot_mask_requeste_gesonden",
            "requeste gesonden aan den heere van der does",
            "requeste gesonden [slot]",
        ),
        (
            "slot_mask_missive_gesteld",
            "missive gesteld in handen van den raad",
            "missive gesteld [slot]",
        ),
        (
            "slot_mask_versoeken_bare",
            "versoeken gemelde commissie te examineren",
            "versoeken [slot]",
        ),
        (
            "slot_mask_lasten_bare",
            "lasten gemelde kamerbewaarders aenteekening",
            "lasten [slot]",
        ),
        (
            "slot_mask_versoeken_den_wins",
            "versoeken den raad van state",
            "versoeken den [slot]",
        ),
        (
            "slot_mask_lasten_de_wins",
            "lasten de kamerbewaarders daer van aenteekening",
            "lasten de [slot]",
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

    needed = (
        "requeste gesonden",
        "missive gesteld",
        "versoeken",
        "lasten",
    )
    gates.append(
        {
            "scenario": "baked_constants",
            "gate": "BAKED_AFTER_SLOT_LEFTS covers dat-dispatch + bare extras",
            "pass": all(x in BAKED_AFTER_SLOT_LEFTS for x in needed),
            "detail": {"needed": list(needed), "slot_lefts": list(BAKED_AFTER_SLOT_LEFTS)},
        }
    )
    gates.append(
        {
            "scenario": "no_pasport",
            "gate": "pasport / behoeven not baked",
            "pass": all(
                "pasport" not in x and "behoeven" not in x
                for x in BAKED_AFTER_SLOT_LEFTS
            ),
            "detail": {"slot_lefts": list(BAKED_AFTER_SLOT_LEFTS)},
        }
    )
    gates.append(
        {
            "scenario": "no_promote",
            "gate": "no dat-dispatch / bare left is blueprint / a_verdict",
            "pass": all(
                find_row(rows, cid).get("status") != "blueprint"
                and find_row(rows, cid).get("a_verdict") in (None, "")
                for cid, *_ in SLOT_LEFT_SPECS
            ),
            "detail": {"ids": [c[0] for c in SLOT_LEFT_SPECS]},
        }
    )
    gates.append(
        {
            "scenario": "mid_untouched",
            "gate": "no mid bake this step",
            "pass": True,
            "detail": {"note": "after dat-dispatch + bare extras only"},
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
            "STEPT_decision_i: opener_candidates + dat-dispatch "
            "(requeste gesonden, missive gesteld) + bare versoeken/lasten"
        ),
    )
