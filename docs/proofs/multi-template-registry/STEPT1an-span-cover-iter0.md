# STEPT1an — Span-cover iteration 0 (NOTES)

**Status:** **done** (code + fixture 2026-10-27); year baseline owed (user).  
**Guide:** [`plans/steps/STEPT1an-span-cover-iter0.md`](../../../plans/steps/STEPT1an-span-cover-iter0.md)  
**Approach:** [`DECISIONS.md`](../../DECISIONS.md) 2026-10-27 *Span-cover is iterative*.

```bash
uv run pytest tests/test_span_cover.py -q
uv run python scripts/prove_span_cover.py --fixture-only
# uv run python scripts/prove_span_cover.py --year 1780
uv run python -m data_io.check
```

## Intent

Baseline cover under today’s masks. Inventory uncovered. Stop. Further masks/names = later iterations.

## Gates

| Gate | Result |
|------|--------|
| Unit formula / slot / uncovered | **PASS** |
| Fixture fracs + residual uncovered | **PASS** — F 0.608 / S 0.329 / U 0.063; residual U 0.182 |
| Year 1780 baseline + sample | *owed* (user) |
| No mask mutation | **PASS** (reuses `mask_opening_slots` only) |

## Fixture cover (n=9 windows)

| Arm | F | S | U | rows with U |
|-----|--:|--:|--:|------------:|
| missive | 0.400 | 0.600 | 0.000 | 0.000 |
| conclusie | 0.350 | 0.650 | 0.000 | 0.000 |
| voordracht | 0.882 | 0.059 | 0.059 | 0.500 |
| residual | 0.818 | 0.000 | 0.182 | 1.000 |

Uncovered sample (fixture): residual advertentie/memorie/deliberatie tails past formula-head; voordracht `ingebragt` row leaks one token past head.

## Caveat (locked)

**Default polarity:** everything is unmarked / nothing until positively determined otherwise — `formula` and `slot` are earned marks. Iter 0 = mask + formula-head truncate (cheap prove); head-truncate invents structure and is **not** durable. Precedent: attendance_lists mark → unmatched → mark more (`MatchedText` **not** ported). Next upgrade: plant known surfaces as spans; uncovered = gaps (= the research object). See DECISIONS 2026-10-27 *Span-cover is iterative*.

## Call

1. Iter 0 landed — cover evidence path ready; no new masks/names.
2. User year 1780 → fill baseline shares + uncovered sample into this NOTES (read as inventory under the caveat above).
3. Next iteration landed as [`STEPT1ao`](STEPT1ao-span-cover-plant-surfaces.md) (plant surfaces). Further: steer one mask/name → re-cover, or voordracht naming.
4. Clear the chat before the next step.
