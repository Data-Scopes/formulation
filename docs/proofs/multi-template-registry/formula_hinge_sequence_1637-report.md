# Hinge composition graph — 1637

**Stem:** `formula_hinge_sequence_1637`  
**n resolutions:** 2019  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 231 / 121

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## Cover

| band | pct |
|---|---:|
| 0 hits | 9.56% |
| 1 hit | 8.22% |
| ≥2 hits | 82.22% |
| path in DAG | 82.22% |

Edge labels = **p** = P(next|current). Tables also show **y** = n / year size.

## Overview DAG (colored routes)

Graphviz orthogonal layout (`splines=ortho`), band ranks open → mid → decide → after → end.

Edges with y ≥ 4.5% or (p ≥ 20% and n ≥ 80).

| Color | Route |
|-------|-------|
| Red | null: missive → advertentie → waar_op → geen_resolutie → END |
| Blue | decide: missive → houdende → waar_op → goedgevonden → END |
| Green | requeste mid / versoeken |
| Purple | after goedgevonden arms |
| Grey | other overview edges |

![Overview DAG 1637 (TB)](../../../output/formula_hinge_sequence_1637-ortho-colored-tb.png)

*Overview DAG 1637 (TB)*

![Overview DAG 1637 (LR)](../../../output/formula_hinge_sequence_1637-ortho-colored-lr.png)

*Overview DAG 1637 (LR)*

### Overview edges

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 933 | 0.71 | 0.46 |
| goedgevonden → END | 522 | 0.43 | 0.26 |
| spine_requeste_van → waar_op | 403 | 0.53 | 0.20 |
| spine_houdende → waar_op | 272 | 0.55 | 0.13 |
| missive → spine_houdende | 253 | 0.43 | 0.13 |
| decision_positive → END | 245 | 0.60 | 0.12 |
| goedgevonden → decision_positive | 230 | 0.19 | 0.11 |
| in_handen → END | 208 | 0.66 | 0.10 |
| goedgevonden → in_handen | 194 | 0.16 | 0.10 |
| EMPTY → END | 193 | 1.00 | 0.10 |
| geen_resolutie → END | 187 | 0.65 | 0.09 |
| waar_op → END | 185 | 0.14 | 0.09 |
| missive → advertentie | 158 | 0.27 | 0.08 |
| advertentie → geen_resolutie | 153 | 0.79 | 0.08 |
| requeste → waar_op | 122 | 0.51 | 0.06 |
| spine_requeste_van → END | 101 | 0.13 | 0.05 |
| spine_resolutie_van → waar_op | 81 | 0.35 | 0.04 |

## Decide seam DAG (`waar_op` →)

Skim (default), medium, and full detail: ``{stem}-waar-op-after.svg``, ``-waar-op-after-medium.svg``, ``-waar-op-after-detail.svg``.

![Decide seam DAG — 1637](../../../output/formula_hinge_sequence_1637-waar-op-after.png)

*Decide seam DAG — 1637*

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1637](../../../output/formula_hinge_sequence_1637-decide-dist-seam.png)

*Seam next after waar_op — 1637*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| goedgevonden | 933 | 0.71 | 0.71 | 0.46 |
| END | 185 | 0.14 | 0.14 | 0.09 |
| decision_positive | 41 | 0.03 | 0.03 | 0.02 |
| decision_negative | 34 | 0.03 | 0.03 | 0.02 |
| in_handen | 32 | 0.02 | 0.02 | 0.02 |
| decision_deferred | 23 | 0.02 | 0.02 | 0.01 |
| spine_resolutie_van | 18 | 0.01 | 0.01 | 0.01 |
| geen_resolutie | 14 | 0.01 | 0.01 | 0.01 |
| spine_requeste_van | 14 | 0.01 | 0.01 | 0.01 |

![After goedgevonden — 1637](../../../output/formula_hinge_sequence_1637-decide-dist-after.png)

*After goedgevonden — 1637*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 522 | 0.43 | 0.43 | 0.26 |
| decision_positive | 230 | 0.19 | 0.19 | 0.11 |
| in_handen | 194 | 0.16 | 0.16 | 0.10 |
| spine_requeste_van | 60 | 0.05 | 0.05 | 0.03 |
| spine_resolutie_van | 43 | 0.04 | 0.04 | 0.02 |
| requeste | 31 | 0.03 | 0.03 | 0.02 |
| spine_houdende | 29 | 0.02 | 0.02 | 0.01 |
| waar_op | 27 | 0.02 | 0.02 | 0.01 |
| decision_negative | 17 | 0.01 | 0.01 | 0.01 |
| ontfangen | 15 | 0.01 | 0.01 | 0.01 |
| decision_deferred | 14 | 0.01 | 0.01 | 0.01 |
| spine_requeste_gesonden | 13 | 0.01 | 0.01 | 0.01 |

![Polarity among waar_op hits — 1637](../../../output/formula_hinge_sequence_1637-decide-dist-polarity.png)

*Polarity among waar_op hits — 1637*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 1012 | 0.77 | 0.50 |
| geen_resolutie only | 26 | 0.02 | 0.01 |
| both | 57 | 0.04 | 0.03 |
| neither (waar_op only / other) | 221 | 0.17 | 0.11 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 933 | 0.71 | 0.46 |
| goedgevonden → END | 522 | 0.43 | 0.26 |
| spine_requeste_van → waar_op | 403 | 0.53 | 0.20 |
| spine_houdende → waar_op | 272 | 0.55 | 0.13 |
| missive → spine_houdende | 253 | 0.43 | 0.13 |
| decision_positive → END | 245 | 0.60 | 0.12 |
| goedgevonden → decision_positive | 230 | 0.19 | 0.11 |
| in_handen → END | 208 | 0.66 | 0.10 |
| goedgevonden → in_handen | 194 | 0.16 | 0.10 |
| EMPTY → END | 193 | 1.00 | 0.10 |
| geen_resolutie → END | 187 | 0.65 | 0.09 |
| waar_op → END | 185 | 0.14 | 0.09 |
| missive → advertentie | 158 | 0.27 | 0.08 |
| advertentie → geen_resolutie | 153 | 0.79 | 0.08 |
| requeste → waar_op | 122 | 0.51 | 0.06 |
| spine_requeste_van → END | 101 | 0.13 | 0.05 |
| missive → waar_op | 89 | 0.15 | 0.04 |
| spine_resolutie_van → waar_op | 81 | 0.35 | 0.04 |
| spine_requeste_van → spine_houdende | 80 | 0.11 | 0.04 |
| decision_negative → END | 75 | 0.63 | 0.04 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1637 --stem formula_hinge_sequence_1637 --report
# optional: --pdf
```
