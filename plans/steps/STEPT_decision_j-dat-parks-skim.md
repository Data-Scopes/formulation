# STEPT_decision_j — Skim dat_slot parks (after slot soup)

**Goal:** Emit a human **xlsx skim** of year-1780 **`dat_slot`** medoids from `spine_slot_medoids` (parks = triage queue; kept = cliff contrast). Steer vocabulary = name / park / merge / split / undecided. Focus pockets from STEPT_decision_i call: `gerescribeert`, `resolutie gesonden`. No bake / measure / promote / blueprint this step.
**Done when:** `spine_dat_parks_skim_xlsx` registered; emit gates green; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean. Human fill may complete in this chat or the next.
**Prior:** [`STEPT_decision_i-bake-dat-dispatch-lefts.md`](STEPT_decision_i-bake-dat-dispatch-lefts.md) year remask PASS; after slot bake complete.

## Constraint (locked)

- Skim **`dat_slot` only** — mits parks are a separate fork.
- **Parks first** for steer; kept rows stay as contrast (dispatch KEEP already baked in i).
- Act as if prior phrase typology / polarity pockets **do not exist** while naming.
- Do **not** bake lefts, mutate `formula_templates`, or promote blueprints.
- Human surface = **xlsx** (`spine_dat_parks_skim_xlsx`); jsonl = machine-only.
- Blank `human_steer` = not reviewed. Prefer undecided over a wrong merge.
- Content leakage (`pasport` KEEP) stays **not bake** unless steer explicitly says otherwise.

## `human_steer` vocabulary

| Value | Meaning |
|-------|---------|
| `name` | Durable formula / left / canonic sketch in `human_note` |
| `park` | Leave under cliff; not a naming target now |
| `merge` | Same as another medoid — put target id/norm in `human_note` |
| `split` | Too wide / mixed function — note proposed cut |
| `undecided` | Reviewed, no call yet |
| *(blank)* | Not reviewed |

## You do

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_spine_dat_parks_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-only
uv run python -m data_io.check
```

Prerequisite on disk: year after remask `spine_slot_medoids` (from STEPT_decision_i). Re-emit after a fresh year run with `--skim-xlsx` if needed.

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_j-dat-parks-skim.md`](../../docs/proofs/multi-template-registry/STEPT_decision_j-dat-parks-skim.md).

## Eval gates (NOTES)

1. Skim rows = `dat_slot` only; mits excluded.
2. ≥1 park row; steer/note blank on emit; guide sheet documents vocabulary.
3. No bake / template / blueprint mutation.
4. Human reading surface named as `spine_dat_parks_skim_xlsx` (not the jsonl).

## After this step

Human fills skim → next chat bakes named lefts (if any) or parks further / opens mits parks. Clear the chat before the next step.
