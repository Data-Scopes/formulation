# STEPT1an — Span-cover iteration 0 (baseline inventory)

**Goal:** Land the first cut of the **iterative span-cover approach**: label 1780 (or fixture) openings as `formula` / `slot` / `uncovered` under the *current* mask set; write a baseline inventory + sample of uncovered. No new masks, no naming, no driver loop machinery.
**Done when:** unit + fixture cover green; NOTES with cover fracs + uncovered sample; `data_io.check` clean; approach recorded in DECISIONS + conceptual overview.
**Prior:** [`STEPT1am-conclusie-slot-mask.md`](STEPT1am-conclusie-slot-mask.md). Approach: [`DECISIONS.md`](../../docs/DECISIONS.md) 2026-10-27 *Span-cover is iterative*.

## Approach (locked — not this step’s build)

Cover → inventory uncovered → human steer (mask / name / park) → re-cover. **Later steps** are further iterations (one mask or one naming call each). Do **not** ship a full propose-driver this step.

## Constraint (locked)

- Labels from current `mask_opening_slots` + formula-head fallback only.
- Do **not** add masks, rename openers, or mint templates.
- Do **not** build an opener-style multi-phase driver.
- Human skim of uncovered = NOTES / sample only.
- EM / composition-DAG / measure adapters stay parked.

## You do

```bash
# (implement in this step when coding starts)
uv run pytest tests/test_span_cover.py -q
uv run python scripts/prove_span_cover.py --fixture-only
# user year baseline:
# uv run python scripts/prove_span_cover.py --year 1780
uv run python -m data_io.check
```

Fill: [`docs/proofs/multi-template-registry/STEPT1an-span-cover-iter0.md`](../../docs/proofs/multi-template-registry/STEPT1an-span-cover-iter0.md).

## Eval gates (NOTES)

1. Unit: conclusie / missive party tails → `slot`; skeleton → `formula`; no-mask past head → `uncovered`.
2. Fixture: cover fracs reported; uncovered non-empty on residual-ish rows.
3. Year (user): baseline `formula`/`slot`/`uncovered` shares + capped uncovered sample — inventory, not a typology claim.
4. No mask/registry mutation this step.

## After this step

Next iteration (fresh chat): year baseline if owed → prefer **plant known surfaces as spans** (uncovered = gaps; attendance_lists epistemology, no `MatchedText` port) *or* one mask/name steer → re-cover. Voordracht naming remains an alternate fork. Clear the chat before the next step.
