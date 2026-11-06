# STEPT1aq — Bake STEPT1ap span-cover lefts (+ OCR)

**Goal:** Persist year-1780 iterate wins so plant cover does not forget them: four `… van` slot lefts + rapport `gehoort` OCR surface. No type mint; stall queue stays human.
**Done when:** unit + fixture green; NOTES list baked lefts/surfaces; iterate fixture stalls on name queue without rediscovering baked van/OCR; `data_io.check` clean.
**Prior:** [`STEPT1ap-span-cover-iterate.md`](STEPT1ap-span-cover-iterate.md).

## Constraint (locked)

- Bake only STEPT1ap auto-safe year fills:
  - `is ter vergaderinge geleesen de requeste van`
  - `op de requeste van`
  - `is gehoord het rapport van`
  - `geleesen het advis van`
  - OCR sibling left `is gehoort het rapport van` + opener `surfaces` on `rapport_gehoord`
- Durable via `BAKED_SLOT_LEFTS` in `mask_opening_slots` + fixture opener surfaces.
- Do **not** mint memorie / resumtie / griffier / vergadering-spelling from the stall queue.
- Iterate machine still discovers *new* unbaked `van_slot` / OCR aliases.

## You do

```bash
uv run pytest tests/test_span_cover.py tests/test_span_cover_iterate.py tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_span_cover_iterate.py --fixture-only
uv run python -m data_io.check
```

Fill: [`docs/proofs/multi-template-registry/STEPT1aq-bake-span-cover-lefts.md`](../../docs/proofs/multi-template-registry/STEPT1aq-bake-span-cover-lefts.md).

## Eval gates (NOTES)

1. Unit: each baked left → `[slot]` without `extra_lefts=`.
2. Unit: `gehoort` OCR window plants + slots; not listed as `ocr_surface` candidate.
3. Fixture iterate: stop ∈ {stall, exhaust}; stall queue has memorie/resumtie; no rediscovery of baked advies/rapport/requeste van lefts.
4. No opener rename / template mint / stall-queue naming.

## After this step

Human stall queue (name/park) → re-run iterate; or stop. Clear the chat before the next step.
