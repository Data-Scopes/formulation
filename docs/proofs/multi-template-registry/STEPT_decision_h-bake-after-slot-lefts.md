# STEPT_decision_h — Bake after slot lefts (NOTES)

**Status:** bake + fixture + year 1780 remask **PASS** (2026-10-28).  
**Guide:** [`plans/steps/STEPT_decision_h-bake-after-slot-lefts.md`](../../../plans/steps/STEPT_decision_h-bake-after-slot-lefts.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_h*.  
**Prior:** [`STEPT_decision_g`](STEPT_decision_g-spine-slot-soup.md) year skim.

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_bake_after_slot_lefts.py tests/test_after_decision.py -q
uv run python scripts/bake_after_slot_lefts.py
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
uv run python -m data_io.check
```

## Lefts baked

| Kind | Canonic | Surfaces / OCR | Mask |
|------|---------|----------------|------|
| slot | `consenteeren in` | + `consentirin in` | `… in [slot]` |
| slot | `versoeken de` | + `versoeken den` | `… de(n) [slot]` |
| slot | `lasten den` | + `lasten de` | `… den [slot]` |
| slot | `committeeren` | — | `committeeren [slot]` |
| slot | `eligeeren` | — | `eligeeren [slot]` |
| frame | `dat ten` | — | `dat ten [slot]` |

Wiring: `BAKED_AFTER_SLOT_LEFTS` in `mask_slot_fill(band=after)`; `dat ten` in `BAKED_AFTER_LEFTS`. Named in `opener_candidates` (place=after_slot / after). No mid bake. No blueprint.

## Fixture remask re-cliff

| Band | Result |
|------|--------|
| after | gates **2/2**; `slot_extra_lefts=[]` (no rediscovery); KEEP consentirin / versoeken / **committeeren** / lasten |
| mid | gates **2/2** unchanged (advertentie [slot]) |

## Year 1780 remask (`--band after --cap 400`)

Gates **2/2**. Frame stall, `extra_lefts=[]` (`dat ten` held). `n_slot_windows=255`.

| Arm | KEEP | Park (slotted) |
|-----|------|----------------|
| `mits_deesen_slot` | `consenteeren in [slot]` 90; `versoeken de [slot]` 77 | `committeeren [slot]` 23; `lasten de [slot]` 22; `eligeeren [slot]` 11 |
| `dat_slot` | `requeste gesonden [slot]` 195; pasport leak 121; `missive gesteld [slot]` 75 | gerescribeert / voorsz resolutie gesonden / … |

`slot_extra_lefts=['versoeken', 'lasten']` — bare single-token rediscovery only (multi-token forms already baked; bare heads already in `_SLOT_AUTO_VERBS`). Soft debt, not a miss.

**Read:** Bake earned — mits keeps are now durable slotted canons; appointments still sit just below keep-2 (same cliff as g, not missing). Dat KEEP = dispatch (`… gesonden` / `gesteld`) + known pasport content leak (do not bake).

## Call

1. Year remask **accepted** — after exec bake holds.
2. Optional next: name/bake dat-side dispatch heads (`requeste gesonden`, `missive gesteld`) **or** bake bare `versoeken`/`lasten` to clear extras **or** stop. Clear chat before next step.
