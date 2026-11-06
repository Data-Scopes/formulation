# STEPT1ap — Span-cover iterate until stall / exhaust (NOTES)

**Status:** **done** (code + fixture + year 1780 2026-10-27).  
**Guide:** [`plans/steps/STEPT1ap-span-cover-iterate.md`](../../../plans/steps/STEPT1ap-span-cover-iterate.md)  
**Prior:** [`STEPT1ao`](STEPT1ao-span-cover-plant-surfaces.md).

```bash
uv run pytest tests/test_span_cover_iterate.py -q
uv run python scripts/prove_span_cover_iterate.py --fixture-only
uv run python scripts/prove_span_cover_iterate.py --year 1780
uv run python -m data_io.check
```

## Intent

Partly supervised machine: **list → fill auto-safe → re-cover → re-list** until stall/exhaust. Human = stall queue only.

## Gates

| Gate | Result |
|------|--------|
| Fixture auto-apply + stop | **PASS** — stop=`stall`; U 0.730→**0.312** |
| Unit van_slot → slot | **PASS** |
| Zero-gain revert + continue | **PASS** |
| No mint | **PASS** |
| Year 1780 | **PASS** — stop=`stall`; U **0.297→0.107**; plant beats head (U 0.107 vs 0.244, ΔU **−0.137**) |

## Year 1780 iterate log (distinct 1849 / weighted 2796)

| iter | fill | U |
|-----:|------|--:|
| 0 | `… geleesen de requeste van` (n=585) | 0.166 |
| 1 | `op de requeste van` (n=136) | 0.126 |
| 2 | `is gehoord het rapport van` (n=34) | 0.118 |
| 3 | `geleesen het advis van` (n=32) | 0.109 |
| 4 | OCR `gehoort het rapport` (n=27) | 0.107 |
| 5–6 | skip zero-gain / auto exhausted | 0.107 |

**Side-by-side final:** plant F/S/U = 0.289 / **0.603** / **0.107** ‖ head U **0.244**.

**Applied (bake candidates):** same four `van` lefts + `gehoort het rapport` OCR surface as fixture.

### Stall queue (14; human name/park)

| n | head |
|--:|------|
| 25 | `is ter vergaderinge geleesen een memorie` |
| 13 | `by resumtie gedelibereert zynde op het` |
| 13 | `is ter vergadering geleesen de requeste` (OCR/spelling vs `vergaderinge`) |
| 7 | `de griffier fagel heeft ter vergaderinge` |
| 6 | `op de memorie van den heere` |
| 5 | resumtie / praeside et praesentibus … |
| ≤4 | exhibeert OCR; bare party tails; `s ter vergaderinge…` (leading-letter drop) |

Wrote `span_cover_iterate_metrics` + `span_cover_iterate_candidates` (14).

## Call

1. Year iterate **works** — auto van/OCR cut U by ~2/3 vs STEPT1ao plant baseline; plant now **below** head U (polarity holding).
2. Next: **bake** done in [`STEPT1aq`](STEPT1aq-bake-span-cover-lefts.md); stall queue (memorie / resumtie / vergadering spelling / griffier) remains.
3. Clear the chat before the next step.
