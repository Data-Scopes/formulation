# STEPT_decision_k — Skim mits_deesen_slot parks (after slot soup)

**Goal:** Emit a human **xlsx skim** of year-1780 **`mits_deesen_slot`** medoids from `spine_slot_medoids` (parks = triage; kept = cliff contrast). Steer = name / park / merge / split / undecided. Focus parks under keep-2: `committeeren`, `lasten de`, `eligeeren`, plus thin content. No bake / measure / promote / blueprint this step.
**Done when:** `spine_mits_parks_skim_xlsx` registered; emit gates green; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean. Human fill may complete in this chat or the next.
**Prior:** [`STEPT_decision_j-dat-parks-skim.md`](STEPT_decision_j-dat-parks-skim.md) reviewed (no bake); after slot bake (h/i) complete.

## Constraint (locked)

- Skim **`mits_deesen_slot` only** — dat parks already skimmed in j.
- **Parks first**; kept (`consenteeren in` / `versoeken de`) = contrast.
- **Baked ≠ KEEP:** `committeeren` / `lasten` / `eligeeren` are already in `BAKED_AFTER_SLOT_LEFTS` but sit under cliff keep-2 — park here is not a remask miss; naming would be a typology call.
- Act as if prior polarity typology **does not exist** while naming.
- Do **not** bake / mutate templates / promote blueprints.
- Human surface = **xlsx**; jsonl = machine-only.
- Blank `human_steer` = not reviewed.

## `human_steer` vocabulary

| Value | Meaning |
|-------|---------|
| `name` | Durable formula / left / canonic sketch in `human_note` |
| `park` | Leave under cliff; not a naming target now |
| `merge` | Same as another medoid — put target in `human_note` |
| `split` | Too wide / mixed — note proposed cut |
| `undecided` | Reviewed, no call yet |
| *(blank)* | Not reviewed |

## You do

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_spine_mits_parks_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-mits-only
uv run python -m data_io.check
```

Prerequisite: year after remask `spine_slot_medoids` on disk.

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_k-mits-parks-skim.md`](../../docs/proofs/multi-template-registry/STEPT_decision_k-mits-parks-skim.md).

## Eval gates (NOTES)

1. Skim rows = `mits_deesen_slot` only; dat excluded.
2. ≥1 park; steer/note blank on emit; guide documents vocab + baked-note.
3. No bake / template / blueprint mutation.
4. Reading surface = `spine_mits_parks_skim_xlsx` (not the jsonl).

## After this step

Human fills skim → bake named lefts if any, or stop after-slot ladder / hinge compare. Clear the chat before the next step.
