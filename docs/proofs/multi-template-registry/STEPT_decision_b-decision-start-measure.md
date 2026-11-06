# STEPT_decision_b — Decision-start measure (NOTES)

**Status:** **PASS** (year 1780, 2026-10-27).  
**Guide:** [`plans/steps/STEPT_decision_b-decision-start-measure.md`](../../../plans/steps/STEPT_decision_b-decision-start-measure.md)  
**Prior:** STEPT_decision_a keep-1/keep-1 + seam (`verstaan` end; `, dat` / `mits deesen` transition).

```bash
uv run pytest tests/test_decision_start_measure.py -q
uv run python scripts/eval_decision_start_measure.py --fixture-only
uv run python scripts/eval_decision_start_measure.py --year 1780
uv run python -m data_io.check
```

## Intent

Measure scaffolding presence of keep-1 chains vs `formula_documents` flags. Not blueprint A.

| Id | Canonic (through formula end) |
|----|-------------------------------|
| decide | `waar op gedelibereert zynde, is goedgevonden en verstaan` |
| null | `waar op geen resolutie is gevallen` |

## Year 1780

| Metric | Value |
|--------|------:|
| n_joined | 2685 |
| n_decide_chain | 1044 |
| n_null_chain | 737 |
| both_chains | 5 |
| recall_decide \| goed_flag | **0.647** |
| recall_null \| geen_flag | **0.871** |
| precision_decide \| flag | 0.924 |
| precision_null \| flag | 0.924 |
| share_flag_with_chain / bare_only | **0.647** / 0.262 |
| soft gates | **all PASS** |

### Transitions (among bare-goedgevonden hits)

| Class | n |
|-------|--:|
| `dat` | 1218 |
| `mits_deesen` | 256 |
| `other` | 70 |
| `none` | 10 |

## Reading

- Null chain is the cleaner flag match (R 0.87 / P 0.92).
- Decide chain recovers ~65% of `goedgevonden` flag; ~26% of flag mass is bare/no-chain (mid-window or no near `gedel`) — expected under keep-1 tightness, not a fail.
- Cross-fire tiny (both=5). Transitions confirm seam: `, dat` dominates; `mits deesen` secondary.

## Call

1. Soft-gate measure **accepted** — scaffolding presence locked; still ≠ blueprint A.
2. Next = mid-body, or after-decision polarity on `, dat` / `mits deesen` tails. Clear chat before next step.
