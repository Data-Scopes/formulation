# STEPT_decision_j — Skim dat_slot parks (NOTES)

**Status:** emit **PASS** + human review **recorded** (2026-10-28); **no bake / name call**.  
**Guide:** [`plans/steps/STEPT_decision_j-dat-parks-skim.md`](../../../plans/steps/STEPT_decision_j-dat-parks-skim.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_j*.  
**Prior:** [`STEPT_decision_i`](STEPT_decision_i-bake-dat-dispatch-lefts.md) year remask.

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_spine_dat_parks_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-only
uv run python -m data_io.check
```

**Human reading surface:** `spine_dat_parks_skim_xlsx`. Pipeline jsonl = machine-only.

## Intent

After-slot bake (i) locked dat-dispatch KEEP (`requeste gesonden` / `missive gesteld`) and cleared bare extras. Remaining **`dat_slot` parks** still carry combination mass — skim before any further bake. Mits parks stay out of this workbook.

## Emit gates

| Scenario | Gate | Result |
|----------|------|--------|
| `dat_slot_only` | skim rows are dat_slot only | **PASS** |
| `parks_present` | ≥1 park | **PASS** |
| `no_auto_steer` | human_steer / human_note blank | **PASS** |

## Year 1780 queue (from on-disk `spine_slot_medoids`)

| Band | n_kept | n_park |
|------|-------:|-------:|
| `dat_slot` | 3 | 33 |

### KEEP (contrast — already baked / known leak)

| rank | freq | norm |
|-----:|-----:|------|
| 1 | 195 | `requeste gesonden [slot]` |
| 2 | 121 | pasport / behoeven… (content leak — do not bake) |
| 3 | 75 | `missive gesteld [slot]` |

### Parks to steer first (focus from i call)

| rank | freq | norm (head) |
|-----:|-----:|-------------|
| 4 | 28 | `… gerescribeert [slot]` |
| 5 | 14 | `de voorsz resolutie gesonden [slot]` |
| 6 | 14 | `… gepermitteert…` |
| 7 | 8 | OCR `gereseribeert` sibling |
| 10 | 4 | `de voorsz memorie gesteld [slot]` |

## Human review (notes only — `human_steer` blank)

No `name` / `park` / `merge` / `split` fills. Free-text notes (8 rows):

| rank | freq | note gist |
|-----:|-----:|-----------|
| 2 | 121 | pasport KEEP more resilient as `paspo[o]rt in behoorlijke forma sal worden` (still content — not bake) |
| 4 | 28 | pattern sketch: `[slot] sal worden gerescribeert, dat [slot]` |
| 7 / 23 / 26 / 27 | 8–1 | same / variant of r04 (OCR `gereseribeert` / geschreeven siblings) |
| 18 / 19 | 1 | thin `in conformiteit van` |

**Read:** gerescribeert looks like a real dispatch-reply skeleton with person + body slots, but **no naming/bake decision** this step. Pasport resilience note = future mask hint only. Thin conformiteit parks stay noise.

## Call

1. Review **closed without bake** — dat parks stay parked under the cliff.
2. Optional next: open **mits parks skim**, or stop after-slot ladder / hinge compare. Clear chat before next step.
