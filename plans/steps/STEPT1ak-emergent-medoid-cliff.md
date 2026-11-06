# STEPT1ak — Emergent medoid + relative-gap cliff (dual-arm POC)

**Goal:** Fixture-first prove of bubble-up discovery: scoped openings → `char_wb` cluster → medoids → relative-gap cliff → human steer. Two arms (known missive / unknown voordracht). No EM, no composition-DAG, no auto-mint.
**Done when:** fixture gates green; NOTES with cliff cuts + medoid samples; steer fields blank for human; `data_io.check` clean.
**Guide (deferred brief):** [`plans/deferred/T1-emergent-medoid-cliff-prove.md`](../deferred/T1-emergent-medoid-cliff-prove.md)

## Constraint (locked)

- Dual arm, separate soups — not one mixed cluster.
- Hand hinge ledger / STEPT1aj skim = **comparison only** (optional later); not the scoring target.
- `human_steer` / `human_note` stay blank until human fill.
- Do **not** write `formula_templates` or hinge ledger.

## You do

```bash
uv run pytest tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_emergent_medoid_cliff.py --fixture-only
uv run python -m data_io.check
# optional capped year smoke (user runs):
# uv run python scripts/prove_emergent_medoid_cliff.py --year 1780 --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT1ak-emergent-medoid-cliff.md`](../../docs/proofs/multi-template-registry/STEPT1ak-emergent-medoid-cliff.md).

## Eval gates (NOTES)

1. Known arm: missive variants merge; kept ≤3; top medoid recognisable as ontfangen+missive/brief.
2. Unknown arm: 1–5 kept; at least one voordracht-ish medoid.
3. Arms separate; no auto-steer.
4. Optional year smoke: same shape, not a typology claim.

## After this step

Human steer call (keep / merge / split / park) per arm → then decide whether to open a wider year run or park full EM/DAG. Clear the chat before the next step.
