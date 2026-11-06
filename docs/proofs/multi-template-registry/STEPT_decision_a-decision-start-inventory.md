# STEPT_decision_a — Decision-start inventory + cliff (NOTES)

**Status:** fixture prove **PASS**; year-1780 smoke **filled** (2026-10-27); steer below.  
**Guide:** [`plans/steps/STEPT_decision_a-decision-start-inventory.md`](../../../plans/steps/STEPT_decision_a-decision-start-inventory.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-27 *Typology spine = decision-start first* + *STEPT_decision_a*.

```bash
uv run pytest tests/test_decision_start.py -q
uv run python scripts/prove_decision_start.py --fixture-only
uv run python -m data_io.check
# optional:
# uv run python scripts/prove_decision_start.py --year 1780 --cap 400
```

## Intent

Growth spine reoriented: **decision start** before mid (opening→decision) and after-decision. Method = same bubble-up cliff as STEPT1ak, scoped to decision cues. Arms: **decide** vs **null** (null wins over bare waar_op). Hinge ledger / STEPT1aj = comparison later. No mint.

## Fixture gates

| Scenario | Gate | Result |
|----------|------|--------|
| `decide_recovers` | kept≥1 ≤5; top ≈ waar_op / goedgevonden | **PASS** (kept=2) |
| `null_recovers` | kept≥1 ≤5; top carries geen resolutie | **PASS** (kept=1) |
| `arms_separate` | both arms; medoid_id prefix | **PASS** |
| `null_not_swallowed` | kept decide lacks geen resolutie | **PASS** |
| `no_auto_steer` | human_steer blank | **PASS** |

## Cliff cuts + medoid sample

### Decide (cliff_cut_rank=2)

| rank | kept | freq | size | medoid_norm |
|-----:|:----:|-----:|-----:|-------------|
| 1 | KEEP | 215 | 2 | waar op is goedgevonden en verstaan dat den suppliant |
| 2 | KEEP | 135 | 2 | is goedgevonden en verstaan dat den raed van state |
| 3 | park | 40 | 1 | na voorgaende deliberatie is goedgevonden en verstaan |
| … | park | … | … | gedelibereert / bare goedgevonden |

en/ende merge worked. Two kept decide shapes (waar_op-led vs bare is goedgevonden) — steer fodder, not a fail.

### Null (cliff_cut_rank=1)

| rank | kept | freq | size | medoid_norm |
|-----:|:----:|-----:|-----:|-------------|
| 1 | KEEP | 245 | 3 | waar op geen resolutie is gevallen |
| 2 | park | 70 | 1 | geen resolutie is gevallen noch vereischt |
| … | park | … | … | advertentie tail / vereischende |

## Year smoke 1780 (`--cap 400`)

### Decide (auto cliff_cut_rank=1; 58 medoids)

| rank | kept | freq | size | medoid_norm (trunc) |
|-----:|:----:|-----:|-----:|---------------------|
| 1 | KEEP | 476 | 24 | waar op gedelibereert zynde, is goedgevonden en verstaan, dat … |
| 2 | park | 225 | 4 | waar op gedelibereert zynde, **hebben de heeren** gedeputeerden … |
| 3 | park | 69 | 4 | goedgevonden en verstaan, dat ten behoeve van den suppliant … |
| 4 | park | 27 | 1 | waar op gedelibereert, en by haar hoog mog. verklaart zynde … |
| 5 | park | 26 | 3 | goedgevonden en verstaan, dat gesteld sal worden in handen van [slot] |
| … | park | ≤4 | … | pasport / reekening / … content tails |

### Null (auto cliff_cut_rank=1; 6 medoids)

| rank | kept | freq | size | medoid_norm (trunc) |
|-----:|:----:|-----:|-----:|---------------------|
| 1 | KEEP | 395 | 4 | waar op geen resolutie is gevallen. |
| 2–5 | park | 1 | 1 | same + **next-resolution bleed** (griffier / ntfangen missive / …) |
| 6 | park | 1 | 1 | gevassen (OCR) |

Null cliff is almost a step function (gap 0.997). Park mass is window overrun past `.`, not typology.

## Deliverables

| Logical name | Role |
|--------------|------|
| `decision_start_medoids` | cliff medoids + kept; human_steer blank |
| `decision_start_metrics` | per-arm summary |

## Steer (year) — **locked keep-1 / keep-1**

| Arm | Call |
|-----|------|
| **null** | **keep-1** accepted. Truncate windows at sentence `.` later (bleed fix), not a new type. |
| **decide** | **keep-1 only** — `waar op gedelibereert zynde, is goedgevonden…` (476). One chain: ~77% of year goedgevonden hits have near `gedelibereert` (usually just `zynde,` between); bare goedgevonden parks = mid-chain window or no-near-gedel, not a second type. |
| **decide r02** | Park — `… hebben de heeren gedeputeerden` is a different move; **not** promoted this step (stay inventory). |
| **decide r04** | Park — HHM `verklaart zynde` → welkom/sessie (appointment), not goedgevonden. |
| **decide parks r03+** | Post-`verstaan` tails — see seam below. |

## Seam (locked)

Decide-start formula **ends** at `goedgevonden en verstaan`. What follows is **transition → decision proper**, not more decide-type:

| Transition (1780, n=1637) | Share | Role |
|---------------------------|------:|------|
| `, dat …` | 0.765 | into decision proper (accept / decline / defer / …) |
| `, mits deesen te …` | 0.171 | hereby-infinitive path (versoeken / consentiren / …) |
| other | ~0.06 | residual |

After-decision typology = spine stage 3, after this seam.

## Call

1. Year steer = **decide keep-1 / null keep-1**; seam = end at `verstaan`.
2. Next measure should score the **formula** (through `verstaan`), not the `, dat` tail. Clear chat before next step.
