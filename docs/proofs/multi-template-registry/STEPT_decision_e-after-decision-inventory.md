# STEPT_decision_e — After-decision polarity inventory (NOTES)

**Status:** fixture **PASS** + year-1780 smoke **done** (2026-10-28). Steer owed on skim.  
**Guide:** [`plans/steps/STEPT_decision_e-after-decision-inventory.md`](../../../plans/steps/STEPT_decision_e-after-decision-inventory.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_e*.  
**Prior:** STEPT_decision_d baked `houdende`; seam = decide ends at `verstaan`; transition `, dat` / `, mits deesen`.

```bash
uv run pytest tests/test_after_decision.py -q
uv run python scripts/prove_after_decision.py --fixture-only
uv run python -m data_io.check
# year (done):
# uv run python scripts/prove_after_decision.py --year 1780 --cap 400
# human skim (do not read the jsonl):
# uv run python scripts/prove_after_decision.py --skim-only
```

**Human reading surface:** `after_decision_skim_xlsx` (`output/after_decision_skim.xlsx`). Pipeline jsonl = machine-only.

## Intent

Cue-bounded bubble-up on the band **after decide transition**. Same cliff as decision_a / mid-band. Transition seams cut the window; they do **not** pre-name polarity types. Prior cues (`afgewezen`, approve→Naar Y…) = compare later. No mint.

## Fixture gates

| Scenario | Gate | Result |
|----------|------|--------|
| `dat_recovers` | kept≥1 ≤5; no verstaan leak | **PASS** (kept=1; fixture `afgewezen`-shaped) |
| `mits_recovers` | kept≥1 ≤5; top carries mits / infinitive | **PASS** (kept=4) |
| `arms_separate` | medoid_id `dat_*` / `mits_deesen_*` | **PASS** |
| `no_decide_leak` | kept lack goedgevonden / verstaan / waar_op | **PASS** |
| `no_auto_steer` | human_steer blank | **PASS** |

## Year 1780 (`--cap 400`)

| Metric | Value |
|--------|------:|
| n_windows (dat / mits) | 230 / 124 (354 total) |
| n_no_transition / n_other | 1252 / 70 |
| dat n_medoids / n_kept | 110 / **1** |
| mits n_medoids / n_kept | 66 / **5** |

### dat KEEP-1

`dat copie van de voorschreeve requeste gesonden sal worden aan den heere…` (freq **198**, size 17).

**Not** the fixture refuse shape. Year mass = **send-copy / dispatch** of the requeste. Related parks (do not plant prior pockets): pasport; missive-copy → in handen; in handen van parthy; declaratie+requeste gesonden; antidotaal ter griffie; gerescribeert; resolutie-copy gesonden.

### mits_deesen KEEP-5

| rank | freq | surface (head) |
|-----:|-----:|----------------|
| 1 | 46 | `mits deesen te consenteeren in het versoek gedaan by de requeste…` |
| 2 | 46 | `mits deesen te consenteeren in het voorsz versoek, en dat…` |
| 3 | 44 | `mits deesen te versoeken de heeren gedeputeerden van de provincien…` |
| 4 | 28 | `mits deesen te versoeken den raad van staate…` |
| 5 | 18 | `mits deesen te lasten de kamerbewaarders…` |

Infinitive band holds (OCR `consenteeren`). r01/r02 = near-duplicate consenteeren clusters (requeste vs voorsz versoek + continuation). Parks thin: interineeren / accordeeren / toe te leggen / committeeren.

### Vs prior polarity cues (compare later only)

Year keep did **not** surface `afgewezen` or `Naar Y gestuurt` as cliff heads. Those remain comparison anchors, not naming frame.

## Proposed steer (human confirm on skim)

| Arm | Steer | What |
|-----|-------|------|
| **dat** keep-1 | **name** (or slot-mask then re-cliff) | canonic sketch: `dat copie … gesonden sal worden aan` — addressee → `[slot]` (same cutoff as `naar [slot] gestuurt` / mid `houdende`) |
| **dat** parks | park / residual | pasport, in-handen, gerescribeert, antidotaal — inventory; merge/name only if skim says so |
| **mits** r01–r02 | **merge** → name | `mits deesen te consenteeren` (+ versoek `[slot]`) |
| **mits** r03–r04 | **name** (or merge under versoeken + Y `[slot]`) | `mits deesen te versoeken` — province / Raad van State = addressee slot |
| **mits** r05 | **name** or park | `mits deesen te lasten` — thinner; skim call |
| prior cues | compare later | `afgewezen` / Naar-Y / afgehandeld te worden — not this keep set |

## Call

1. Year shape **accepted as inventory** — dat = dispatch/copie-gesonden mass; mits = consenteeren / versoeken / lasten infinitives.
2. Fill `after_decision_skim_xlsx` (name / merge / park). Optional next: bake named + `aan [slot]` / versoek-addressee masks → re-cliff. Clear chat before bake step.
