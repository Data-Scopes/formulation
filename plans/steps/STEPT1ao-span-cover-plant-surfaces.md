# STEPT1ao — Span-cover: plant known surfaces

**Goal:** Upgrade cover so `formula` marks come only from **planted known surfaces** (blueprint / named opener canonics) plus **named `[slot]` masks**. Uncovered = gaps. Keep STEPT1an **head-truncate side by side** (same windows, both fracs) — plant is the durable steer inventory; head stays for contrast, not a hidden flag.
**Done when:** unit + fixture plant *and* head gates green; NOTES with side-by-side fracs on fixture (+ year if user runs); `data_io.check` clean; no new masks/names.
**Prior:** [`STEPT1an-span-cover-iter0.md`](STEPT1an-span-cover-iter0.md). Approach: [`DECISIONS.md`](../../docs/DECISIONS.md) 2026-10-27 *Span-cover is iterative*.

## Constraint (locked)

- Surfaces = `opener_candidates` with `status ∈ {blueprint, named}` and non-null `canonic` (split on `+`).
- Masks = existing `mask_opening_slots` only (skeleton → formula; replaced tail → slot).
- Default polarity: unmarked until positively marked. Do **not** invent a formula prefix.
- Do **not** add masks, rename openers, mint templates, or port `MatchedText`.
- Hinge scaffolding canonics stay out of the plant set this step (opener catalogue only).

## You do

```bash
uv run pytest tests/test_span_cover.py -q
uv run python scripts/prove_span_cover.py --fixture-only
# user year inventory (plant + head side by side):
# uv run python scripts/prove_span_cover.py --year 1780
uv run python -m data_io.check
```

Fill: [`docs/proofs/multi-template-registry/STEPT1ao-span-cover-plant-surfaces.md`](../../docs/proofs/multi-template-registry/STEPT1ao-span-cover-plant-surfaces.md).

## Eval gates (NOTES)

1. Unit: missive/conclusie masks still → formula+slot; residual with no surface → **all uncovered** (no head invent).
2. Unit: blueprint canonic substring (e.g. `Op de Requeste` / `gehoord het rapport`) → planted `formula`; trailing party/noise → uncovered until a mask exists.
3. Fixture plant: residual U ≫ legacy; mask arms still slot-clean.
4. No mask/registry mutation.

## After this step

Steer from uncovered sample (one mask or one naming call) → re-cover; or voordracht naming. Clear the chat before the next step.
