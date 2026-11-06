# STEPT_decision_b — Measure keep-1 decision-start chains

**Goal:** Measure the STEPT_decision_a keep-1 canonics (decide / null) as **scaffolding presence** against `formula_documents` flags — not an ES proposition_type A-eval. Formula ends at `goedgevonden en verstaan`; classify `, dat` / `mits deesen` transition (after-decision is out of scope).
**Done when:** fixture gates green; year metrics written (user run); NOTES filled; manifest + `PLAN.md` updated; `data_io.check` clean.
**Prior:** [`STEPT_decision_a-decision-start-inventory.md`](STEPT_decision_a-decision-start-inventory.md) steer keep-1/keep-1 + seam lock.

## Constraint (locked)

- **Not** blueprint A / not ES `proposition_type` gold (scaffolding ≠ type).
- Decide matcher = `waar_op` → `gedelibereert` → `goedgevonden en verstaan` (tight). Ends at `verstaan`.
- Null matcher = `waar_op` + `geen resolutie`.
- Transition classes recorded; do **not** typology accept/decline/defer here.
- Do **not** mint / promote / wire `ACCEPTED_TYPE_IDS`.
- Flag join via `(session_date, resolution_index)` (~97% on 1780 sample).

## You do

```bash
uv run pytest tests/test_decision_start_measure.py -q
uv run python scripts/eval_decision_start_measure.py --fixture-only
uv run python -m data_io.check
# year (user runs):
# uv run python scripts/eval_decision_start_measure.py --year 1780
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_b-decision-start-measure.md`](../../docs/proofs/multi-template-registry/STEPT_decision_b-decision-start-measure.md).

## Soft gates (NOTES)

1. Decide recall vs `goedgevonden` flag ≥ 0.50 (chain is tighter than bare).
2. Null recall vs `geen_resolutie` flag ≥ 0.70.
3. Both-chains rare.
4. Share of goed-flag with chain > bare-only remainder.

## After this step

Judge year numbers; then mid-body or after-decision (`, dat` polarity). Clear the chat before the next step.
