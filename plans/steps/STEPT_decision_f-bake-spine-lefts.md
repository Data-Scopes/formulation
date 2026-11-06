# STEPT_decision_f — Bake mid + after spine lefts (remask → re-cliff)

**Goal:** One bake covering **both** bands: persist earned **left → `[slot]`** carriers into durable constants + candidates queue, then remask and re-cliff. Reuses `apply_left_slots` (same hook as openings / `BAKED_SLOT_LEFTS`). No measure / promote / blueprint.
**Done when:** bake gates green; mid + after fixture cliffs PASS under new masks; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean.
**Prior:** [`STEPT_decision_e-after-decision-inventory.md`](STEPT_decision_e-after-decision-inventory.md) year steer; mid residuals from [`STEPT_decision_c`](STEPT_decision_c-mid-band-inventory.md) / [`STEPT_decision_d`](STEPT_decision_d-bake-houdende.md).

## Lefts (locked this step)

| Place | Left / canonic | Slot cuts |
|-------|----------------|-----------|
| mid | `houdende` | content (already d) |
| mid | `waarbij` (+ OCR `waerby`) | content |
| mid | **`resolutie van`** (any `resolutie(n) van`) | date / ref tail; HHM/volgens prefix dropped |
| mid | **`requeste van`** (any `(op de )?requeste van`) | party; opener frame dropped |
| after | `mits deesen te` | infinitive + args (committeeren names, …) |
| after | `dat copie van de voorschreeve` | doc-kind + send/handen tails |

## Constraint (locked)

- Do **not** invent new entropy finders — feed lefts into existing `apply_left_slots`.
- Do **not** mint polarity types / blueprints; prior cues remain compare-later.
- Year re-cliff optional (user runs); fixture gates required.

## You do

```bash
uv run pytest tests/test_mid_band.py tests/test_after_decision.py tests/test_bake_spine_lefts.py -q
uv run python scripts/bake_spine_lefts.py
uv run python scripts/prove_mid_band.py --fixture-only
uv run python scripts/prove_after_decision.py --fixture-only
uv run python -m data_io.check
# year remask re-cliff (user):
# uv run python scripts/prove_mid_band.py --year 1780 --cap 400
# uv run python scripts/prove_after_decision.py --year 1780 --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_f-bake-spine-lefts.md`](../../docs/proofs/multi-template-registry/STEPT_decision_f-bake-spine-lefts.md).

## Eval gates (NOTES)

1. Each spine left named in `opener_candidates`; masks → `left [slot]`.
2. Mid fixture: houdende keep; waarbij pools under `waarbij [slot]`.
3. After fixture: mits keep top = `mits deesen te [slot]`.
4. No blueprint / a_verdict on these ids.

## After this step

Year skim under remask (name / park further lefts). Clear the chat before the next step.
