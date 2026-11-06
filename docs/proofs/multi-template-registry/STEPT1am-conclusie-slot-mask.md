# STEPT1am — Conclusie `[slot]` mask (NOTES)

**Status:** **done** (2026-10-27) — mask + year re-cliff + named.  
**Guide:** [`plans/steps/STEPT1am-conclusie-slot-mask.md`](../../../plans/steps/STEPT1am-conclusie-slot-mask.md)  
**Prior:** [`STEPT1al-bubble-up-widen.md`](STEPT1al-bubble-up-widen.md)

```bash
uv run pytest tests/test_emergent_medoid_cliff.py tests/test_bubble_up_widen.py -q
uv run python scripts/prove_bubble_up_widen.py --year 1780
uv run python -m data_io.check
```

## Intent

STEPT1al year conclusie keep-11 was party/procureur sprawl. Mask `(op )?de conclusie van …` → `… van [slot]` (and `in handen van …`) on **cluster keys only**. Re-cliff; name `conclusie_handen`.

## Gates

| Gate | Result |
|------|--------|
| Unit party collapse | **PASS** |
| Widen fixture | **PASS** (conclusie kept 3→1) |
| Year 1780 conclusie kept ≤3 | **PASS** — kept **1** (freq **56**, size 2) |
| Name `conclusie_handen` | **PASS** — canonic `Op de Conclusie van` (`status=named`) |

## Year before → after

| | before (STEPT1al) | after mask (STEPT1am) |
|--|------------------:|----------------------:|
| conclusie n_medoids | 16 | **1** |
| conclusie kept | 11 | **1** |
| top | party-splintered | one cluster; key `de conclusie van [slot]`; variants mostly `OP de Conclusie van …` |

Voordracht/residual unchanged vs STEPT1al (still 3 / 2 kept).

## Call

1. Conclusie skeleton **named** — no measure/promote this step.
2. Next: **span-cover as iterative approach** — [`STEPT1an`](STEPT1an-span-cover-iter0.md) = iteration 0; or voordracht naming.
3. Clear the chat before the next step.
