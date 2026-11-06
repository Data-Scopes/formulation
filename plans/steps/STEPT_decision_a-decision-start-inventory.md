# STEPT_decision_a — Decision-start inventory + cliff

**Goal:** Lock the typology spine (**decision start → mid → after**) and ship a fixture-first bubble-up inventory of **decision-start** windows: cue locate → provisional arm (`decide` / `null`) → cliff-medoid. No auto-mint; hinge ledger stays comparison-only; mid-body and after-decision polarity wait.
**Done when:** fixture gates green; NOTES filled; datasets registered; `data_io.check` clean; `PLAN.md` + milestone + DECISIONS updated.
**Spine:** After this, mid (opening→decision) then after-decision — separate steps.

## Constraint (locked)

- **Order:** (1) decision start → (2) between opening and decision → (3) after decision.
- Arms this step: **`decide`** (waar_op / goedgevonden) and **`null`** (geen resolutie). `null` wins when both cues sit in the window.
- Do **not** score against the hinge ledger / STEPT1aj skim.
- Do **not** typology mid-body or after-decision polarity (`afgewezen`, approve→Naar Y…) here.
- Do **not** mutate `formula_templates` or mint blueprints.
- `human_steer` / `human_note` blank until a later steer step.
- Opening span-cover work stays useful inventory; it is not the growth spine.

## You do

```bash
uv run pytest tests/test_decision_start.py -q
uv run python scripts/prove_decision_start.py --fixture-only
uv run python -m data_io.check
# optional capped year smoke (user runs):
# uv run python scripts/prove_decision_start.py --year 1780 --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_a-decision-start-inventory.md`](../../docs/proofs/multi-template-registry/STEPT_decision_a-decision-start-inventory.md).

## Eval gates (NOTES)

1. Decide arm: kept ≥1 and ≤5; top ≈ waar_op / goedgevonden.
2. Null arm: kept ≥1 and ≤5; top carries geen resolutie.
3. Arms separate; null not swallowed into decide.
4. No auto-steer.
5. Optional year smoke: same shape, not a typology claim.

## After this step

Human steer on kept medoids (keep / merge / split / park) → then either year widen or open mid-body cover. Clear the chat before the next step.
