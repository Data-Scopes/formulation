# STEPT_decision_c — Mid-band inventory (NOTES)

**Status:** fixture + year-1780 **rerun PASS** (2026-10-27).  
**Guide:** [`plans/steps/STEPT_decision_c-mid-band-inventory.md`](../../../plans/steps/STEPT_decision_c-mid-band-inventory.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-27 *STEPT_decision_c* + *act as if prior typology does not exist* + houdende `[slot]`.  
**Prior:** STEPT_decision_b soft gates PASS; spine mid = near-decision suffix before decision cue.

```bash
uv run pytest tests/test_mid_band.py -q
uv run python scripts/prove_mid_band.py --fixture-only
uv run python -m data_io.check
# optional:
# uv run python scripts/prove_mid_band.py --year 1780 --cap 400
# human skim (do not read the jsonl):
# uv run python scripts/prove_mid_band.py --skim-only
```

**Human reading surface:** `mid_band_skim_xlsx` (`output/mid_band_skim.xlsx`). Pipeline `mid_band_medoids.jsonl` is machine-facing only (DECISIONS 2026-10-27).

## Intent

Cue-bounded bubble-up on the band **after known opener → before decision start**. Same cliff as STEPT1ak / decision_a. Seams (opener inventory + decide/null) cut the window; they do **not** pre-name mid formulas. No mint; hinge ledger comparison later.

## Fixture gates

| Scenario | Gate | Result |
|----------|------|--------|
| `mid_recovers` | kept≥1 ≤5; top carries houdende (slot-cut) | **PASS** (kept=1; `houdende [slot]`, freq 405) |
| `no_decision_leak` | kept lack decision cues | **PASS** |
| `arm_tagged` | medoid_id `mid_*` | **PASS** |
| `no_auto_steer` | human_steer blank | **PASS** |

## Cliff cuts + medoid sample (fixture)

KEEP `houdende [slot]` (freq 405) — advertentie / `, dat` / other tails pooled. Parks: waarbij / bygevoegde / geexhibeert / …

## Year 1780 (`--cap 400`, rerun)

| Metric | Value |
|--------|------:|
| n_windows | 326 |
| n_empty_mid / n_no_decision | 4 / 123 |
| n_medoids / n_kept | 126 / **1** |
| KEEP | `houdende [slot]` **freq 796** (gap 0.99) |

No opener plant; decision cue = right bound; from first `houdende` (else near-decision suffix). Skim: `mid_band_skim_xlsx`.

## Steer (skim filled 2026-10-28)

| Steer | What |
|-------|------|
| **name** | keep-1 → canonic **`houdende`** (containing; content `[slot]`) |
| **residual / compare later** | resolution-reference parks (`volgens … resolutie van [date]` kin) + requeste-reference parks — do not mint |
| park / note only | seam-leak into decision |

## Call

1. Rerun + steer **accepted** — `houdende` named; ref-shaped residuals held for later comparison.
2. Bake done in [STEPT_decision_d](STEPT_decision_d-bake-houdende.md). Next = after-decision. Clear chat before next step.
