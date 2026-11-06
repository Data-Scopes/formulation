# STEPT_decision_i — Bake dat-dispatch heads + bare extras (NOTES)

**Status:** bake + fixture + year 1780 remask **PASS** (2026-10-28).  
**Guide:** [`plans/steps/STEPT_decision_i-bake-dat-dispatch-lefts.md`](../../../plans/steps/STEPT_decision_i-bake-dat-dispatch-lefts.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_i*.  
**Prior:** [`STEPT_decision_h`](STEPT_decision_h-bake-after-slot-lefts.md) year remask.

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_bake_after_slot_lefts.py \
  tests/test_bake_dat_dispatch_lefts.py tests/test_after_decision.py -q
uv run python scripts/bake_dat_dispatch_lefts.py
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
uv run python -m data_io.check
```

## Lefts baked

| Kind | Canonic | Surfaces | Mask |
|------|---------|----------|------|
| slot | `requeste gesonden` | — | `requeste gesonden [slot]` |
| slot | `missive gesteld` | — | `missive gesteld [slot]` |
| slot | `versoeken` | — | `versoeken [slot]` |
| slot | `lasten` | — | `lasten [slot]` |

Wiring: extend `BAKED_AFTER_SLOT_LEFTS` in `mask_slot_fill(band=after)`. Named in `opener_candidates` (place=after_slot). Multi-token `versoeken de`/`den` and `lasten de`/`den` still win by length. No mid bake. No pasport. No blueprint.

## Fixture remask re-cliff

| Band | Result |
|------|--------|
| after | gates **2/2**; `slot_extra_lefts=[]`; KEEP consentiren / versoeken / committeeren / lasten |
| mid | gates **2/2** unchanged (advertentie [slot]) |

Bake gates **14/14**.

## Year 1780 remask (`--band after --cap 400`)

Gates **2/2**. Frame stall, `extra_lefts=[]`. `n_slot_windows=255`. **`slot_extra_lefts=[]`** — bare soft debt cleared.

| Arm | KEEP | Park (slotted) |
|-----|------|----------------|
| `dat_slot` | `requeste gesonden [slot]` 195; pasport leak 121; `missive gesteld [slot]` 75 | gerescribeert / voorsz resolutie gesonden / … |
| `mits_deesen_slot` | `consenteeren in [slot]` 90; `versoeken de [slot]` 77 | `committeeren [slot]` 23; `lasten de [slot]` 22; `eligeeren [slot]` 11 |

**Read:** Dat-dispatch bake holds — KEEP heads are durable slotted canons. Pasport still content leak (correctly not baked). Mits unchanged from h (appointments park just under keep-2). Bare extras gone from propose.

## Call

1. Year remask **accepted** — dat-dispatch + bare bake holds.
2. Optional next: stop (spine after slot bake complete) **or** skim dat parks (gerescribeert / resolutie gesonden). Clear chat before next step.
