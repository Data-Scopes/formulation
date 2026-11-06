# STEPT_decision_e — After-decision polarity inventory (cue-bounded bubble-up)

**Goal:** Inventory what sits **after the decide transition** (`, dat` / `, mits deesen`) via the same cliff-medoid bubble-up as STEPT_decision_a/c — **not** an outcome typology from prior polarity pockets. Window = after `goedgevonden en verstaan` → transition cue → near-transition head. Dual arms by transition path.
**Done when:** fixture gates green; NOTES filled; datasets registered; `data_io.check` clean; `PLAN.md` + milestone + DECISIONS updated.
**Prior:** [`STEPT_decision_d-bake-houdende.md`](STEPT_decision_d-bake-houdende.md); seam locked (decide ends at `verstaan`; `, dat` / `, mits deesen` = transition).

## Constraint (locked)

- **Cue-bounded window only** — left = end of `goedgevonden en verstaan`; right = near-transition suffix of N tokens. No mid / opener plant.
- **Arms:** ``dat`` vs ``mits_deesen`` (transition path). ``other`` / no-verstaan counted, not cliffed.
- **Inventory ≠ typology** — do **not** mint accept / decline / defer / refer types; do **not** score against hinge polarity pockets (`decision_positive` / `_negative` / …) or surface cues (`afgewezen`, `Naar Y gestuurt`, …). Prior cues = **compare later**.
- Act as if prior phrase typology / blueprints **do not exist** while discovering.
- Light slot cut only where addressee tails fake types (`naar [slot] gestuurt`); do **not** slot-cut mits infinitives (verb = polarity surface).
- Do **not** mutate `formula_templates` / mint blueprints.
- `human_steer` / `human_note` blank until a later steer step; human skim = **xlsx**, not jsonl.

## You do

```bash
uv run pytest tests/test_after_decision.py -q
uv run python scripts/prove_after_decision.py --fixture-only
uv run python -m data_io.check
# optional capped year smoke (user runs):
# uv run python scripts/prove_after_decision.py --year 1780 --cap 400
# human skim:
# uv run python scripts/prove_after_decision.py --skim-only
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_e-after-decision-inventory.md`](../../docs/proofs/multi-template-registry/STEPT_decision_e-after-decision-inventory.md).

## Eval gates (NOTES)

1. ``dat`` arm: kept ≥1 and ≤5; top is post-``dat`` content (no ``verstaan`` leak).
2. ``mits_deesen`` arm: kept ≥1 and ≤5; top carries ``mits deesen`` / infinitive.
3. Arms separate; medoid ids tagged ``dat_*`` / ``mits_deesen_*``.
4. No auto-steer.
5. Optional year smoke: same shape, not a typology claim.

## After this step

Human steer on kept after medoids via **`after_decision_skim_xlsx`** (name / park / merge) — not the jsonl. Clear the chat before the next step.
