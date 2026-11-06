# STEPT_decision_l — Mits role skim (NOTES)

**Status:** emit **PASS** + human review **recorded** (2026-10-28); **no bake / no naming**.  
**Guide:** [`plans/steps/STEPT_decision_l-mits-role-skim.md`](../../../plans/steps/STEPT_decision_l-mits-role-skim.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_l*.  
**Prior:** [`STEPT_decision_k`](STEPT_decision_k-mits-parks-skim.md) — mix decision×sequel; no bake.

```bash
uv run pytest tests/test_spine_mits_role_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-mits-role-only
uv run python -m data_io.check
```

**Human reading surface:** `spine_mits_role_skim_xlsx` (filled). Pipeline jsonl = machine-only.  
**Polarity:** mechanism first; **classification human** — agent proposals were non-authoritative and were **overruled** on the assignment pocket.

## Intent

k showed `mits_deesen_slot` as a mix. This step labeled each medoid’s mechanism in `human_role` before any naming or dual soup.

## Emit gates

| Scenario | Gate | Result |
|----------|------|--------|
| `mits_slot_only` | skim rows are mits_deesen_slot only | **PASS** (n=24) |
| `rows_present` | ≥1 row | **PASS** |
| `no_auto_role` | human_role / steer / note blank on emit | **PASS** |

## Year 1780 queue

| Band | n | human_role mass |
|------|--:|-----------------|
| `mits_deesen_slot` | 24 | decision 14 · unsure 7 · sequel 2 · defer 1 |

## Human review — mechanism call (authoritative)

Human vocab used in sheet (not forced to guide list): `decision` | `sequel` | `unsure` | `defer`.

### Main correction vs agent proposals

Agent had tagged `committeeren` / `lasten` / `eligeeren` (and kin) as **sequel**. Human: these are **`decision` in the form of an assignment** — the SG decides *by* charging / instructing / electing. Not a separate sequel layer after decide.

| Role | n | Mass / sense |
|------|--:|--------------|
| **decision** | 14 | Stance **and** assignment-form decisions (`consenteeren`, `accordeeren`, `approbeeren`, `committeeren`, `lasten`, `eligeeren`, toe-te-leggen, `gelasten`, …) |
| **defer** | 1 | KEEP `versoeken de` — not clear from formulas alone; may also be sequels |
| **sequel** | 2 | Thin only: addressee stump (r14, note unclear); `penningen` (r16) |
| **unsure** | 7 | `interineeren`, `verklaaren`/`verklaeren` cluster, `persisteeren` (persist after appeal; usually negative for appellant), OCR noise |

### Row notes worth keeping

| rank | role | note / steer |
|-----:|------|----------------|
| 2 | `defer` | steer: not completely clear; may also be sequels |
| 3–5 | `decision` | steer: decision in the form of an assignment |
| 13 | `unsure` | persist in prior decision after appeal; usually negative for appellant; content of prior not in fill |
| 15 | `decision` | `approbeeren` ≈ `consenteeren` |
| 17 | `decision` | same as lasten/authorise (r12) |
| 19 | `decision` | same as eligeeren (r5) |
| 21 | `unsure` | noise |

## Call

1. Review **closed** — no bake / no naming / no dual soup this step.
2. Durable takeaway: **assignment verbs after `mits deesen` are still decisions** (decide-by-assigning), not a sequel arm. True `sequel` mass is thin on this year skim; `versoeken` stays **deferred**.
3. Optional next (later chat): name within locked `decision` pocket; revisit `defer`/`unsure`; or stop after-slot ladder. Clear chat before next step.
