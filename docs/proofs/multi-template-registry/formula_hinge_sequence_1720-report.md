# Hinge composition graph — 1720

**Stem:** `formula_hinge_sequence_1720`  
**n resolutions:** 3173  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 220 / 105

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## Cover

| band | pct |
|---|---:|
| 0 hits | 1.80% |
| 1 hit | 7.50% |
| ≥2 hits | 90.70% |
| path in DAG | 90.70% |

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

![Overview DAG 1720 (TB)](../../../output/formula_hinge_sequence_1720-ortho-colored-tb.png)

*Overview DAG 1720 (TB)*

![Overview DAG 1720 (LR)](../../../output/formula_hinge_sequence_1720-ortho-colored-lr.png)

*Overview DAG 1720 (LR)*

### Overview edges

| edge | n | p | y |
|---|---:|---:|---:|
| missive → advertentie | 1152 | 0.69 | 0.36 |
| geen_resolutie → END | 1075 | 0.97 | 0.34 |
| advertentie → geen_resolutie | 1022 | 0.84 | 0.32 |
| waar_op → END | 578 | 0.32 | 0.18 |
| in_handen → END | 566 | 0.88 | 0.18 |
| spine_houdende → waar_op | 496 | 0.45 | 0.16 |
| waar_op → goedgevonden | 456 | 0.25 | 0.14 |
| missive → spine_houdende | 413 | 0.25 | 0.13 |
| spine_requeste_van → spine_houdende | 413 | 0.73 | 0.13 |
| spine_houdende → spine_resolutie_van | 335 | 0.30 | 0.11 |
| waar_op → in_handen | 331 | 0.18 | 0.10 |
| requeste_op_de → waar_op | 241 | 0.80 | 0.08 |
| spine_resolutie_van → waar_op | 198 | 0.34 | 0.06 |
| spine_dat_ten → END | 191 | 0.83 | 0.06 |
| goedgevonden → END | 189 | 0.38 | 0.06 |
| decision_positive → END | 160 | 0.39 | 0.05 |
| decision_positive → waar_op | 153 | 0.37 | 0.05 |
| goedgevonden → in_handen | 149 | 0.30 | 0.05 |
| spine_resolutie_van → requeste_op_de | 144 | 0.24 | 0.05 |
| spine_missive_gesteld → in_handen | 84 | 0.93 | 0.03 |

## Decide seam DAG (`waar_op` →)

Skim (default), medium, and full detail: ``{stem}-waar-op-after.svg``, ``-waar-op-after-medium.svg``, ``-waar-op-after-detail.svg``.

![Decide seam DAG — 1720](../../../output/formula_hinge_sequence_1720-waar-op-after.png)

*Decide seam DAG — 1720*

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1720](../../../output/formula_hinge_sequence_1720-decide-dist-seam.png)

*Seam next after waar_op — 1720*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 578 | 0.32 | 0.32 | 0.18 |
| goedgevonden | 456 | 0.25 | 0.25 | 0.14 |
| in_handen | 331 | 0.18 | 0.18 | 0.10 |
| spine_dat_ten | 138 | 0.08 | 0.08 | 0.04 |
| decision_positive | 122 | 0.07 | 0.07 | 0.04 |
| spine_missive_gesteld | 58 | 0.03 | 0.03 | 0.02 |
| afgewezen | 42 | 0.02 | 0.02 | 0.01 |
| spine_resolutie_van | 32 | 0.02 | 0.02 | 0.01 |
| welkom_sessie | 26 | 0.01 | 0.01 | 0.01 |

![After goedgevonden — 1720](../../../output/formula_hinge_sequence_1720-decide-dist-after.png)

*After goedgevonden — 1720*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 189 | 0.38 | 0.39 | 0.06 |
| in_handen | 149 | 0.30 | 0.31 | 0.05 |
| spine_dat_ten | 51 | 0.10 | 0.10 | 0.02 |
| decision_positive | 40 | 0.08 | 0.08 | 0.01 |
| spine_missive_gesteld | 24 | 0.05 | 0.05 | 0.01 |
| afgewezen | 23 | 0.05 | 0.05 | 0.01 |

![Polarity among waar_op hits — 1720](../../../output/formula_hinge_sequence_1720-decide-dist-polarity.png)

*Polarity among waar_op hits — 1720*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 477 | 0.26 | 0.15 |
| geen_resolutie only | 23 | 0.01 | 0.01 |
| both | 7 | 0.00 | 0.00 |
| neither (waar_op only / other) | 1326 | 0.72 | 0.42 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| missive → advertentie | 1152 | 0.69 | 0.36 |
| geen_resolutie → END | 1075 | 0.97 | 0.34 |
| advertentie → geen_resolutie | 1022 | 0.84 | 0.32 |
| waar_op → END | 578 | 0.32 | 0.18 |
| in_handen → END | 566 | 0.88 | 0.18 |
| spine_houdende → waar_op | 496 | 0.45 | 0.16 |
| waar_op → goedgevonden | 456 | 0.25 | 0.14 |
| missive → spine_houdende | 413 | 0.25 | 0.13 |
| spine_requeste_van → spine_houdende | 413 | 0.73 | 0.13 |
| spine_houdende → spine_resolutie_van | 335 | 0.30 | 0.11 |
| waar_op → in_handen | 331 | 0.18 | 0.10 |
| requeste_op_de → waar_op | 241 | 0.80 | 0.08 |
| spine_resolutie_van → waar_op | 198 | 0.34 | 0.06 |
| spine_dat_ten → END | 191 | 0.83 | 0.06 |
| goedgevonden → END | 189 | 0.38 | 0.06 |
| decision_positive → END | 160 | 0.39 | 0.05 |
| decision_positive → waar_op | 153 | 0.37 | 0.05 |
| goedgevonden → in_handen | 149 | 0.30 | 0.05 |
| spine_resolutie_van → requeste_op_de | 144 | 0.24 | 0.05 |
| waar_op → spine_dat_ten | 138 | 0.08 | 0.04 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1720 --stem formula_hinge_sequence_1720 --report
# optional: --pdf
```
