# STEPT_decision_c — Mid-band inventory (cue-bounded bubble-up)

**Goal:** Inventory what sits **between known opener and decision start** via the same cliff-medoid bubble-up as STEPT_decision_a — **not** a mid-resolution typology. Window = after opener (optional short `van` slot skip to a mid carrier) → before `waar_op` / `goedgevonden` / `geen_resolutie`.
**Done when:** fixture gates green; NOTES filled; datasets registered; `data_io.check` clean; `PLAN.md` + milestone + DECISIONS updated.
**Prior:** [`STEPT_decision_b-decision-start-measure.md`](STEPT_decision_b-decision-start-measure.md) soft gates PASS; seams locked.

## Constraint (locked)

- **Cue-bounded window only** — opener end (or start) → decision-start cue. Empty mid counted, not cliffed.
- **Inventory ≠ typology** — do **not** mint mid formula types, resolution kinds, or ES `proposition_type` labels from kept medoids this step.
- Single soup arm ``mid``. No hinge-ledger / STEPT1aj scoring.
- Do **not** typology after-decision polarity (`, dat` / `mits deesen` tails wait).
- Do **not** mutate `formula_templates` / `opener_candidates` / blueprints.
- `human_steer` / `human_note` blank until a later steer step.

## You do

```bash
uv run pytest tests/test_mid_band.py -q
uv run python scripts/prove_mid_band.py --fixture-only
uv run python -m data_io.check
# optional capped year smoke (user runs):
# uv run python scripts/prove_mid_band.py --year 1780 --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_c-mid-band-inventory.md`](../../docs/proofs/multi-template-registry/STEPT_decision_c-mid-band-inventory.md).

## Eval gates (NOTES)

1. Kept ≥1 and ≤5; top ≈ mid carrier (`houdende` / `waarbij` / kin).
2. Kept medoids lack decision-start cues (`waar op` / `goedgevonden` / `geen resolutie`).
3. Medoid ids tagged `mid_*`; no auto-steer.
4. Full-text extraction: missive skips van-slot to `houdende`; decision cue required.
5. Optional year smoke: same shape, not a typology claim.

## After this step

Human steer on kept mid medoids via **`mid_band_skim_xlsx`** (name / park / merge) — not the jsonl. Or open after-decision polarity. Clear the chat before the next step.
