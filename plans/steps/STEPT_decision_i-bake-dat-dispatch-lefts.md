# STEPT_decision_i — Bake dat-dispatch heads + bare extras (remask → re-cliff)

**Goal:** Persist year-1780 after **dat-slot** dispatch KEEP heads (`requeste gesonden`, `missive gesteld`) and clear soft-debt bare extras (`versoeken`, `lasten`) into durable `BAKED_AFTER_SLOT_LEFTS` + named catalogue rows; remask → re-cliff. No pasport bake. No mid bake. No measure / promote / blueprint.
**Done when:** bake gates green; after fixture slot-soup re-cliff PASS; propose does not rediscover bare versoeken/lasten or the dispatch heads; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean.
**Prior:** [`STEPT_decision_h-bake-after-slot-lefts.md`](STEPT_decision_h-bake-after-slot-lefts.md) year remask.

## Lefts (locked this step)

| Kind | Left / canonic | Slot cuts |
|------|----------------|-----------|
| slot (dat-dispatch) | `requeste gesonden` | addressee / destination after send |
| slot (dat-dispatch) | `missive gesteld` | in-handen / disposition fill |
| slot (bare extra) | `versoeken` | residual when no `de`/`den` article |
| slot (bare extra) | `lasten` | residual when no `de`/`den` article |

Do **not** bake mid; do **not** bake content leakage (`pasport` / behoeven…). Longer multi-token forms from STEPT_decision_h (`versoeken de`/`den`, `lasten de`/`den`) stay and win by length.

## Constraint (locked)

- Same `apply_left_slots` hook; baked lefts always apply in `mask_slot_fill` (after band).
- Propose must not rediscover these as `slot_extra_lefts`.
- No polarity-type mint / blueprint / measure.
- Year remask optional (user runs); fixture gates required.

## You do

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_bake_after_slot_lefts.py \
  tests/test_bake_dat_dispatch_lefts.py tests/test_after_decision.py -q
uv run python scripts/bake_dat_dispatch_lefts.py
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python -m data_io.check
# year remask re-cliff (user):
# uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_i-bake-dat-dispatch-lefts.md`](../../docs/proofs/multi-template-registry/STEPT_decision_i-bake-dat-dispatch-lefts.md).

## Eval gates (NOTES)

1. Each left named in `opener_candidates` (place=after_slot); masks → `left [slot]`.
2. `requeste gesonden` / `missive gesteld` / bare `versoeken` / `lasten` in `BAKED_AFTER_SLOT_LEFTS`.
3. After fixture slot soup still recovers exec verbs (committeeren / consent / versoeken / lasten).
4. Slot propose does not rediscover these lefts as extras.
5. No blueprint / a_verdict on these ids; pasport not baked.

## After this step

Year after remask skim (confirm extras cleared; dat KEEP = slotted dispatch). Clear the chat before the next step.
