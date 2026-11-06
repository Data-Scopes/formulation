# STEPT1ak — Emergent medoid + relative-gap cliff (NOTES)

**Status:** fixture prove **PASS** (2026-10-27); **steer recorded** (known keep-1 / unknown 2 types).  
**Guide:** [`plans/steps/STEPT1ak-emergent-medoid-cliff.md`](../../../plans/steps/STEPT1ak-emergent-medoid-cliff.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-27 *STEPT1ak dual-arm cliff-medoid* + *Growth edge = bubble-up*.

```bash
uv run pytest tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_emergent_medoid_cliff.py --fixture-only
uv run python -m data_io.check
# optional:
# uv run python scripts/prove_emergent_medoid_cliff.py --year 1780 --cap 400
```

## Intent

Limited dual-arm POC: **known** (`missive_ontfangen`-like openings) sanity-checks recovery; **unknown** (STEPT1u **voordracht** pocket) tests discovery. Settings: `char_wb` 3–5 on **formula head** (6 tokens), agglomerative cosine-distance thr **0.45**, cliff = first relative freq gap ≥ **0.50**. No auto-mint / no EM / no DAG.

## Fixture gates

| Scenario | Gate | Result |
|----------|------|--------|
| `known_missive_recovers` | kept≤3; top ≈ ontfangen+missive/brief | **PASS** (kept=1) |
| `unknown_voordracht_bubbles` | 1–5 kept; voordracht-ish | **PASS** (kept=2) |
| `arms_separate` | both arms; no cross-tag | **PASS** |
| `no_auto_steer` | human fields null | **PASS** |
| `known_variant_merge` | cluster_size≥2 on a kept medoid | **PASS** (size=2) |

## Cliff cuts + medoid sample

### Known (cliff_cut_rank=1)

| rank | kept | freq | size | medoid_norm |
|-----:|:----:|-----:|-----:|-------------|
| 1 | KEEP | 150 | 2 | ontfangen een missive van den heer |
| 2 | park | 45 | 1 | ontfangen eene missive van den raed |
| 3 | park | 22 | 1 | ontfangen een brief van den ambassadeur |
| … | park | … | … | missiue / brieven / noise |

Spelling merge worked (`ontfangen`/`ontfanghen`). Cliff parks `eene missive` and `brief`/`brieven` as separate medoids — steer fodder (merge vs split), not a fail.

### Unknown (cliff_cut_rank=2)

| rank | kept | freq | size | medoid_norm |
|-----:|:----:|-----:|-----:|-------------|
| 1 | KEEP | 68 | 2 | de heer praesideerende heeft voorgedragen |
| 2 | KEEP | 37 | 2 | gedeputeerden van holland hebben ingebragt |
| 3 | park | 4 | 1 | is gehoort de voordracht van den raad |
| … | park | … | … | deliberatie / memorie noise |

Two bubbles: praeses-`voorgedragen` vs provincial-`ingebragt` — matches STEPT1u “surface-varied” reading.

## Human steer (2026-10-27)

| Arm | Call | Note |
|-----|------|------|
| known | **keep-1 only** | Park `eene missive` / `brief` / `brieven` / noise — do not absorb into the ontfangen+missive head this round |
| unknown | **2 types for now** | Keep praeses-`voorgedragen` and provincial-`ingebragt` as separate; park thin `voordracht` / deliberatie / memorie |

No auto-mint; no blueprint / hinge ledger write from this steer.

## Year smoke (1780, cap=400, cue-scoped)

### Before slot mask

| Arm | n_medoids | cliff | kept | Top |
|-----|----------:|------:|-----:|-----|
| known | 40 | 1 | 1 | missive… (freq 600); parked still missive+addressee |
| unknown | 15 | 1 | 1 | provincial gedeputeerden (88); praeses fragmented |

### After slot mask (re-run)

| Arm | n_medoids | cliff | kept | Top |
|-----|----------:|------:|-----:|-----|
| known | 3 | 1 | 1 | missive… **freq 840** size 5; OCR junk parked (freq 1) |
| unknown | 12 | 1 | 1 | provincial gedeputeerden (69, size 4) |

Unknown **r02** (parked): `de heer … ter vergaderinge praesideerende…` **freq 23, size 12** — the second type from steer, now pooled by `[slot]`, but first rel-gap ≥ 0.50 fires at 69→23 (0.667) so cliff keep-1 still parks it.

**vs steer:** known keep-1 **stronger**. Unknown merge **works** (praeses pooled as r02); automatic cliff still keep-1.

**Call (2026-10-27):** accept **auto keep-1** on year smoke — do not soften the cliff; do not human-override keep-2. Fixture steer “2 types” stays a characterisation note; year cliff is the operating sieve. Slot variants remain variants under `[slot]`, not extra kept types. No mint.

## Slot cutoff (conclusion)

Variable fillers after the formula (A/B/C) are **not** types — they cut off. Mask on **cluster key only** (display raw):

- `(missive|brief|…)\s+van …` → `… van [slot]`
- `de heer NAME… ter vergaderinge` → `de heer [slot] ter vergaderinge`
- `van de provincie van …` → `van de provincie [slot]`

## Next

Sister handoff done. **STEPT1al** multi-pocket widen opened (fixture done; year owed). EM/DAG stays parked. Clear the chat before the next step.
