# STEPT_decision_d — Bake `houdende` (NOTES)

**Status:** **PASS** (2026-10-28).  
**Guide:** [`plans/steps/STEPT_decision_d-bake-houdende.md`](../../../plans/steps/STEPT_decision_d-bake-houdende.md)  
**Prior:** STEPT_decision_c skim steer — name `houdende`; resolutie/requeste-ref residual = compare later.

```bash
uv run pytest tests/test_mid_band.py tests/test_bake_houdende.py -q
uv run python scripts/bake_houdende.py
uv run python -m data_io.check
```

## Intent

Persist named mid carrier **`houdende`** (containing; content `[slot]`) into the shared candidates queue. No measure/promote. Residual ref parks stay compare-later.

## Gates

| Gate | Result |
|------|--------|
| named canonic | **PASS** (`status=named`, canonic `houdende`) |
| slot mask | **PASS** (`houdende advertentie…` → `houdende [slot]`) |
| no promote | **PASS** |
| BAKED_MID_CARRIERS | **PASS** (`houdende`) |

## Call

1. Bake **accepted** — `houdende` durable named; place=mid; no A/promote.
2. Next = after-decision polarity (`, dat` / `mits deesen`), or residual-ref compare later. Clear chat before next step.
