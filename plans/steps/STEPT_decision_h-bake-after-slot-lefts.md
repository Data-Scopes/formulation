# STEPT_decision_h — Bake after slot lefts (remask → re-cliff)

**Goal:** Persist year-1780 after **slot-soup** lefts (exec verbs + OCR spellings) into durable `BAKED_AFTER_SLOT_LEFTS` + named catalogue rows; optionally bake frame `dat ten`; remask → re-cliff. No mid bake. No measure / promote / blueprint.
**Done when:** bake gates green; after fixture slot-soup re-cliff PASS under baked masks; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean.
**Prior:** [`STEPT_decision_g-spine-slot-soup.md`](STEPT_decision_g-spine-slot-soup.md) year skim.

## Lefts (locked this step)

| Kind | Left / canonic | Slot cuts |
|------|----------------|-----------|
| slot | `consenteeren in` (+ OCR `consentirin in`) | object of consent |
| slot | `versoeken de` (+ `versoeken den`) | addressee / raad… |
| slot | `lasten den` (+ `lasten de`) | addressee |
| slot | `committeeren` | appointment args |
| slot | `eligeeren` | appointment args |
| frame (optional) | `dat ten` | behoeve / prep fill |

Do **not** bake mid; do **not** bake content leakage (`behoeven…pasport`).

## Constraint (locked)

- Same `apply_left_slots` hook as openings / spine frames.
- Baked lefts always apply in `mask_slot_fill` (after band); propose must not rediscover them.
- No polarity-type mint / blueprint / measure.
- Year remask optional (user runs); fixture gates required.

## You do

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_bake_after_slot_lefts.py tests/test_after_decision.py -q
uv run python scripts/bake_after_slot_lefts.py
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python -m data_io.check
# year remask re-cliff (user):
# uv run python scripts/prove_spine_slot_soup.py --year 1780 --band after --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_h-bake-after-slot-lefts.md`](../../docs/proofs/multi-template-registry/STEPT_decision_h-bake-after-slot-lefts.md).

## Eval gates (NOTES)

1. Each after slot left named in `opener_candidates`; masks → `left [slot]` without `extra_lefts`.
2. `dat ten` in `BAKED_AFTER_LEFTS`; frame mask collapses fill.
3. After fixture slot soup still recovers exec verbs (committeeren / consent / versoeken / lasten).
4. Slot propose does not rediscover baked lefts as new extras.
5. No blueprint / a_verdict on these ids.

## After this step

Year after remask skim (name / park further slot lefts). Clear the chat before the next step.
