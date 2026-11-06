# STEPT_decision_f — Bake mid + after spine lefts (NOTES)

**Status:** bake + fixture re-cliff **PASS** (2026-10-28). Year remask owed.  
**Guide:** [`plans/steps/STEPT_decision_f-bake-spine-lefts.md`](../../../plans/steps/STEPT_decision_f-bake-spine-lefts.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_f*.

```bash
uv run pytest tests/test_mid_band.py tests/test_after_decision.py tests/test_bake_spine_lefts.py -q
uv run python scripts/bake_spine_lefts.py
uv run python scripts/prove_mid_band.py --fixture-only
uv run python scripts/prove_after_decision.py --fixture-only
uv run python -m data_io.check
# year:
# uv run python scripts/prove_mid_band.py --year 1780 --cap 400
# uv run python scripts/prove_after_decision.py --year 1780 --cap 400
```

## Lefts baked

| Place | Canonic | Mask |
|-------|---------|------|
| mid | `houdende` | `houdende [slot]` |
| mid | `waarbij` (+ `waerby`) | `waarbij [slot]` |
| mid | `resolutie van` | whole key → `resolutie van [slot]` (not HHM-specific) |
| mid | `requeste van` | whole key → `requeste van [slot]` |
| after | `mits deesen te` | `mits deesen te [slot]` |
| after | `dat copie van de voorschreeve` | `… voorschreeve [slot]` |

Superseded: `volgens_resolutie_van` dropped. Shared hook: `apply_left_slots`.

## Fixture re-cliff

**mid:** KEEP-1 `houdende [slot]` (freq 405). Park `waarbij [slot]` (95) — cliff keep-1; waarbij pooled (was split waarbij/waerby).

**after mits:** KEEP-1 `mits deesen te [slot]` (freq **314**, was keep-4 infinitives).

**after dat:** fixture keep still refuse-shaped (no `copie` in fixture soup); year left earns the dispatch pool.

## Call

1. Bake **accepted** — one step, both bands; mits infinitives + committeeren names collapse under left.
2. Next = year remask re-cliff + skim. Clear chat before further left naming.
