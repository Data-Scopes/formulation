# STEPT1aq — Bake STEPT1ap span-cover lefts (+ OCR) (NOTES)

**Status:** **done** (2026-10-27).  
**Guide:** [`plans/steps/STEPT1aq-bake-span-cover-lefts.md`](../../../plans/steps/STEPT1aq-bake-span-cover-lefts.md)  
**Prior:** [`STEPT1ap`](STEPT1ap-span-cover-iterate.md).

```bash
uv run pytest tests/test_span_cover.py tests/test_span_cover_iterate.py tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_span_cover_iterate.py --fixture-only
uv run python -m data_io.check
```

## Intent

Year iterate fills were session-local `extra_lefts` / `extra_surfaces`. Bake them so plant cover starts where STEPT1ap finished.

## Baked

| Kind | Value |
|------|--------|
| left | `is ter vergaderinge geleesen de requeste van` |
| left | `op de requeste van` |
| left | `is gehoord het rapport van` |
| left | `geleesen het advis van` |
| left | `is gehoort het rapport van` (OCR sibling) |
| surface | `rapport_gehoord.surfaces` += `IS gehoort het rapport van`, `gehoort het rapport` |

Wiring: `BAKED_SLOT_LEFTS` in `mask_opening_slots`; OCR via opener fixture surfaces → `known_surfaces`.

## Gates

| Gate | Result |
|------|--------|
| Unit baked lefts → slot | **PASS** |
| OCR gehoort plant+slot | **PASS** |
| Fixture iterate stalls on name queue | **PASS** — no rediscovery of baked van/OCR |
| Unbaked van still discoverable | **PASS** (custom memorie probe) |
| No mint | **PASS** |

## Call

1. Cover polarity holds — baked lefts earn formula+slot; residuals stay uncovered until named.
2. Next: **stall queue** → done as park in [`STEPT1ar`](STEPT1ar-stall-queue-park.md).
3. Clear the chat before the next step.
