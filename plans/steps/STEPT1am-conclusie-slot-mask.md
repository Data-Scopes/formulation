# STEPT1am — Conclusie `[slot]` mask → re-cliff → name

**Goal:** Cut litigant/procureur tails after `(op )?de conclusie van` on cluster keys so STEPT1al’s keep-11 collapses toward the useful skeleton; re-cliff 1780 conclusie pocket; name canonic into `conclusie_handen` if keep is small and top is recognisable. No mint / no measure adapter / no EM.
**Done when:** unit + widen fixture green; NOTES with before/after cliff on 1780 conclusie; `conclusie_handen` named (or explicit park); `data_io.check` clean.
**Prior:** [`STEPT1al-bubble-up-widen.md`](STEPT1al-bubble-up-widen.md) steer.

## Constraint (locked)

- Mask on **cluster key only** (display `medoid_text` / `medoid_norm` stay raw).
- Skeleton kept: `Op de Conclusie van` / `de Conclusie van` — tails after `van` → `[slot]`.
- Optional sibling: `in handen van …` → `in handen van [slot]` (same pocket family).
- Do **not** auto-promote or add a measure adapter this step.
- Span-cover probe = **later** step (not this one).

## You do

```bash
uv run pytest tests/test_emergent_medoid_cliff.py tests/test_bubble_up_widen.py -q
uv run python scripts/prove_bubble_up_widen.py --fixture-only
# user re-cliff:
# uv run python scripts/prove_bubble_up_widen.py --year 1780
uv run python -m data_io.check
```

Name (after year looks clean), e.g. via driver / fixture:

```bash
# only if cliff keep ≤3 and top is conclusie-van skeleton:
# uv run python scripts/run_opener_candidates_driver.py \
#   --name conclusie_handen --canonic "Op de Conclusie van" --seed-from-fixture
```

Fill: [`docs/proofs/multi-template-registry/STEPT1am-conclusie-slot-mask.md`](../../docs/proofs/multi-template-registry/STEPT1am-conclusie-slot-mask.md).

## Eval gates (NOTES)

1. Unit: two party-different conclusie openings share one `cluster_key`.
2. Fixture widen still PASS; conclusie kept ≪ pre-mask party sprawl.
3. Year 1780 conclusie: cliff kept ≤3 (prefer 1–2); top ≈ conclusie-van skeleton.
4. `conclusie_handen` → `named` with canonic `Op de Conclusie van` (or record park if year fails).

## After this step

**Span-cover as iterative approach** (locked) — first cut = [`STEPT1an-span-cover-iter0.md`](STEPT1an-span-cover-iter0.md). Alternate fork: voordracht naming. Clear the chat before the next step.
