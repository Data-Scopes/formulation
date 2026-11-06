# STEPT_decision_k — Skim mits_deesen_slot parks (NOTES)

**Status:** emit **PASS** + human review **recorded** (2026-10-28); **no bake** — band is a **mix**, not one type.  
**Guide:** [`plans/steps/STEPT_decision_k-mits-parks-skim.md`](../../../plans/steps/STEPT_decision_k-mits-parks-skim.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_k*.  
**Prior:** [`STEPT_decision_j`](STEPT_decision_j-dat-parks-skim.md) reviewed (no bake).

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_spine_mits_parks_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-mits-only
uv run python -m data_io.check
```

**Human reading surface:** `spine_mits_parks_skim_xlsx`. Pipeline jsonl = machine-only.

## Intent

After-slot bake locked mits KEEP (`consenteeren in` / `versoeken de`) and baked exec lefts (`committeeren` / `lasten` / `eligeeren`) as masks. Remaining **`mits_deesen_slot` parks** under keep-2 still need a human call before any further bake. Dat parks closed in j without bake.

## Emit gates

| Scenario | Gate | Result |
|----------|------|--------|
| `mits_slot_only` | skim rows are mits_deesen_slot only | **PASS** |
| `parks_present` | ≥1 park | **PASS** |
| `no_auto_steer` | human_steer / human_note blank | **PASS** |

## Year 1780 queue (from on-disk `spine_slot_medoids`)

| Band | n_kept | n_park |
|------|-------:|-------:|
| `mits_deesen_slot` | 2 | 22 |

### KEEP (contrast — already baked)

| rank | freq | norm |
|-----:|-----:|------|
| 1 | 90 | `consenteeren in [slot]` |
| 2 | 77 | `versoeken de [slot]` |

### Parks to steer first

| rank | freq | norm (head) | note |
|-----:|-----:|-------------|------|
| 3 | 23 | `committeeren [slot]` | already baked left; under keep-2 |
| 4 | 22 | `lasten de [slot]` | already baked left |
| 5 | 11 | `eligeeren [slot]` | already baked left |
| 6 | 9 | toe te leggen / extraordinaris… | content-ish |
| 7 | 5 | `interineeren [slot]` | |
| 9 | 3 | OCR `corsenteeren in` | variant of KEEP |

## Human review — structural read (no bake)

`human_steer` blank. Sparse notes: `accordeeren` / `approbeeren` as leaner heads; `lasten en te authoriseeren` ≈ lasten; one incomplete addressee stump.

**Main call (user):** the `mits_deesen_slot` soup is a **mix of two roles**, not one catalogue pocket:

| Role | Examples in this band | Sense |
|------|----------------------|--------|
| **Decision** | `consenteeren`, `accordeeren`, `approbeeren`, `persisteeren`, `verklaaren dat…` | the SG decision / stance itself |
| **Sequel action** | `versoeken`, `committeeren`, `lasten`, `eligeeren`, `toe te leggen`, `interineeren`, `gelasten`… | follow-on execution / referral / appointment after decide |

Cliff KEEP already spans both (`consenteeren` = decision; `versoeken` = sequel). Parks continue the same mix. **Do not bake or mint one “mits type”** from this soup — any next cut must separate decision vs sequel (or leave mixed as inventory).

## Call

1. Review **closed without bake** — mix recorded; mits parks stay under the cliff.
2. Next: [STEPT_decision_l](STEPT_decision_l-mits-role-skim.md) — role skim (mechanism first; human labels). Clear chat before that step.
