# STEPT1ao — Span-cover plant known surfaces (NOTES)

**Status:** **done** (code + fixture + year 1780 2026-10-27).  
**Guide:** [`plans/steps/STEPT1ao-span-cover-plant-surfaces.md`](../../../plans/steps/STEPT1ao-span-cover-plant-surfaces.md)  
**Prior:** [`STEPT1an`](STEPT1an-span-cover-iter0.md). Approach: [`DECISIONS.md`](../../DECISIONS.md) 2026-10-27 *Span-cover is iterative*.

```bash
uv run pytest tests/test_span_cover.py -q
uv run python scripts/prove_span_cover.py --fixture-only
uv run python scripts/prove_span_cover.py --year 1780
uv run python -m data_io.check
```

## Intent

Plant known surfaces as the durable cover; keep STEPT1an head-truncate **side by side** on the same windows (contrast, not a buried flag). Uncovered under plant = research object.

## Gates

| Gate | Result |
|------|--------|
| Mask arms still formula+slot (both modes) | **PASS** |
| Plant: no-surface residual → all uncovered | **PASS** |
| Head: residual past formula-head → uncovered | **PASS** |
| Blueprint substring plants formula | **PASS** (unit: requeste_op_de / rapport) |
| Fixture side-by-side | **PASS** — plant F 0.304 / S 0.329 / U **0.367**; head F 0.608 / U 0.063; ΔU **+0.304**; residual plant U **1.000** vs head 0.182 |
| Year 1780 | **PASS** (inventory) — plant F 0.269 / S 0.434 / U **0.297**; head F 0.321 / U 0.244; ΔU **+0.052** (distinct 1849 / weighted 2796) |
| No mask mutation | **PASS** |

## Fixture cover (n=9; 8 surfaces) — plant ‖ head

| Arm | plant F/S/U | head F/S/U |
|-----|-------------|------------|
| missive | 0.400 / 0.600 / 0.000 | same (mask) |
| conclusie | 0.350 / 0.650 / 0.000 | same (mask) |
| voordracht | 0.529 / 0.059 / 0.412 | 0.882 / 0.059 / 0.059 |
| residual | 0.000 / 0.000 / **1.000** | 0.818 / 0.000 / 0.182 |

## Year 1780 (plant ‖ head)

| Mode | F | S | U | rows_U |
|------|--:|--:|--:|------:|
| plant | 0.269 | 0.434 | 0.297 | 0.392 |
| head_truncate | 0.321 | 0.434 | 0.244 | 0.391 |
| Δ (plant−head) | −0.052 | 0 | **+0.052** | ~0 |

Year ΔU is small vs fixture: masks already cover much of the year mass; plant mainly refuses invented formula on residual / short-of-mask tails.

**Plant uncovered sample pockets (steer inventory):**

| Pocket | Pattern |
|--------|---------|
| **Party after planted `… van`** | `geleesen het advis van` ‖ `'s lands advocaten…`; `is gehoord het rapport van` ‖ `de heeren …`; long requeste ‖ `van den/jean/…` |
| **OCR / surface miss** | bare `is gehoort het rapport…` (no plant; spelling) |
| **No surface** | `is ter vergaderinge geleesen een memorie…`; `by resumtie gedelibereert…` |

Wrote `span_cover_metrics` (2) + `span_cover_scores` (1849) + `span_cover_uncovered_sample` (40).

## Call

1. Year inventory filled — plant uncovered is dominated by **party tails after advies/rapport/requeste van**, then OCR `gehoort`, then memorie / resumtie.
2. **Preferred next steer (one step):** add `[slot]` masks for advies / rapport / requeste `van …` (mirror missive/conclusie) → re-cover. Alternate: name voordracht; or park OCR `gehoort` as surface variant.
3. Clear the chat before the next step.
