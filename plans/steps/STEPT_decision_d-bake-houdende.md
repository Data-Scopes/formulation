# STEPT_decision_d — Bake named mid carrier `houdende`

**Goal:** Persist the STEPT_decision_c skim steer: canonic **`houdende`** (containing; content → `[slot]`) into the candidates queue as `status=named`, and lock the durable mid mask constant. Resolution/requeste-reference residuals stay compare-later. No measure / promote / blueprint.
**Done when:** fixture + live `opener_candidates` carry named `houdende`; unit gates green; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean.
**Prior:** [`STEPT_decision_c-mid-band-inventory.md`](STEPT_decision_c-mid-band-inventory.md) steer.

## Constraint (locked)

- Canonic = `houdende`. Gloss = containing; tails after carrier = `[slot]` (already in `mask_mid_slots`).
- Do **not** mint resolution/requeste-ref residuals; do **not** attach to missive/opener typology (compare later).
- Do **not** measure / A-eval / promote / wire `ACCEPTED_TYPE_IDS`.
- Candidates queue row may live in `opener_candidates` (shared human catalogue) with notes marking **place = mid**.

## You do

```bash
uv run pytest tests/test_mid_band.py tests/test_bake_houdende.py -q
uv run python scripts/bake_houdende.py
uv run python -m data_io.check
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_d-bake-houdende.md`](../../docs/proofs/multi-template-registry/STEPT_decision_d-bake-houdende.md).

## Eval gates (NOTES)

1. `houdende` row exists with `status=named`, canonic `houdende`.
2. `mask_mid_slots("houdende advertentie…")` → `houdende [slot]`.
3. `BAKED_MID_CARRIERS` lists `houdende`.
4. No blueprint / measure fields filled for this id.

## After this step

After-decision polarity (`, dat` / `mits deesen`), or mid re-cliff with residual refs still parked. Clear the chat before the next step.
