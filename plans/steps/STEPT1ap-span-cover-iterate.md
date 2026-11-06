# STEPT1ap — Span-cover iterate until stall / exhaust

**Goal:** Partly supervised iterative machine: **list candidates → fill safe ones → re-cover → re-candidate** until **exhaust** or **stall**. Human only for the stall queue (true naming / park). No type minting.
**Done when:** unit + fixture iterate green; NOTES with candidate lists + fill log + stop reason; year optional (user); `data_io.check` clean.
**Prior:** [`STEPT1ao-span-cover-plant-surfaces.md`](STEPT1ao-span-cover-plant-surfaces.md). Approach: [`DECISIONS.md`](../../docs/DECISIONS.md) 2026-10-27 *Span-cover is iterative*.

## Rhythm (locked)

```
cover → list candidates → fill auto-safe → re-cover → re-list
         ↑__________________________________________|
stop when exhaust | stall | max_iters
```

## Constraint (locked)

- **Auto-fill (`auto_safe`):** (1) `van [slot]` when planted formula ends in `van` *or* uncovered starts with `van` after a planted formula; (2) known OCR surface aliases of existing canonics (e.g. `gehoort`→`gehoord`). Support ≥ min_n.
- **Stall queue (human):** new naming (voordracht / memorie / …), refuse/park, unknown OCR. Not filled automatically.
- No blueprint promote, no measure adapter, no EM/DAG, no `MatchedText` port.
- Iterate on **plant**; final print may still show head side by side.

## Stop

| Reason | Meaning |
|--------|---------|
| `exhaust` | no uncovered rows, or candidate list empty of auto-safe above min support |
| `stall` | only human candidates left, or top fill moved U by &lt; min_delta |
| `max_iters` | hit cap (safety) |

## You do

```bash
uv run pytest tests/test_span_cover.py tests/test_span_cover_iterate.py -q
uv run python scripts/prove_span_cover_iterate.py --fixture-only
# user year:
# uv run python scripts/prove_span_cover_iterate.py --year 1780
uv run python -m data_io.check
```

Fill: [`docs/proofs/multi-template-registry/STEPT1ap-span-cover-iterate.md`](../../docs/proofs/multi-template-registry/STEPT1ap-span-cover-iterate.md).

## Eval gates (NOTES)

1. Fixture: ≥1 auto `van_slot` apply; stop ∈ {exhaust, stall}; U drops or human queue non-empty.
2. Unit: advies/rapport-style planted+party → proposal; apply → party becomes slot.
3. No opener rename / template mint.
4. Year (user): iteration log + final F/S/U plant‖head + stall queue sample.

## After this step

Human works the stall queue (name / OCR surface / park) → re-run iterate; or stop. Clear the chat before the next step.
