# Hinge composition graph — 1750

**Stem:** `formula_hinge_sequence_1750`  
**n resolutions:** 2859  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 296 / 139

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## Cover

| band | pct |
|---|---:|
| 0 hits | 0.87% |
| 1 hit | 2.66% |
| ≥2 hits | 96.47% |
| path in DAG | 96.47% |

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

![Overview DAG 1750 (TB)](../../../output/formula_hinge_sequence_1750-ortho-colored-tb.png)

*Overview DAG 1750 (TB)*

![Overview DAG 1750 (LR)](../../../output/formula_hinge_sequence_1750-ortho-colored-lr.png)

*Overview DAG 1750 (LR)*

### Overview edges

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1175 | 0.47 | 0.41 |
| waar_op → geen_resolutie | 1064 | 0.43 | 0.37 |
| geen_resolutie → END | 1058 | 0.95 | 0.37 |
| missive → advertentie | 1054 | 0.60 | 0.37 |
| advertentie → waar_op | 1022 | 0.90 | 0.36 |
| goedgevonden → END | 480 | 0.31 | 0.17 |
| missive → spine_houdende | 464 | 0.26 | 0.16 |
| goedgevonden → spine_dat_copie_voorschreeve | 413 | 0.27 | 0.14 |
| spine_houdende → waar_op | 375 | 0.38 | 0.13 |
| spine_requeste_van → spine_houdende | 367 | 0.71 | 0.13 |
| in_handen → END | 306 | 0.80 | 0.11 |
| spine_houdende → spine_resolutie_van | 293 | 0.30 | 0.10 |
| decision_positive → waar_op | 243 | 0.44 | 0.08 |
| spine_resolutie_van → waar_op | 191 | 0.31 | 0.07 |
| waar_op → END | 172 | 0.07 | 0.06 |
| decision_positive → END | 164 | 0.30 | 0.06 |
| goedgevonden → spine_mits_deesen_te | 149 | 0.10 | 0.05 |
| missive → waar_op | 148 | 0.08 | 0.05 |
| spine_resolutie_van → requeste_op_de | 148 | 0.24 | 0.05 |
| goedgevonden → spine_dat_ten | 147 | 0.10 | 0.05 |
| spine_requeste_gesonden → END | 144 | 0.95 | 0.05 |
| spine_dat_ten → END | 143 | 0.73 | 0.05 |
| spine_dat_copie_voorschreeve → spine_requeste_gesonden | 142 | 0.32 | 0.05 |
| spine_dat_copie_voorschreeve → in_handen | 141 | 0.32 | 0.05 |
| versoeken → waar_op | 111 | 0.54 | 0.04 |
| requeste_op_de → goedgevonden | 109 | 0.35 | 0.04 |
| requeste_op_de → waar_op | 106 | 0.34 | 0.04 |
| spine_dat_copie_voorschreeve → END | 102 | 0.23 | 0.04 |
| spine_mits_deesen_te → END | 86 | 0.52 | 0.03 |

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1750](../../../output/formula_hinge_sequence_1750-decide-dist-seam.png)

*Seam next after waar_op — 1750*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| goedgevonden | 1175 | 0.47 | 0.47 | 0.41 |
| geen_resolutie | 1064 | 0.43 | 0.43 | 0.37 |
| END | 172 | 0.07 | 0.07 | 0.06 |
| spine_dat_copie_voorschreeve | 15 | 0.01 | 0.01 | 0.01 |

![After goedgevonden — 1750](../../../output/formula_hinge_sequence_1750-decide-dist-after.png)

*After goedgevonden — 1750*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 480 | 0.31 | 0.32 | 0.17 |
| spine_dat_copie_voorschreeve | 413 | 0.27 | 0.27 | 0.14 |
| spine_mits_deesen_te | 149 | 0.10 | 0.10 | 0.05 |
| spine_dat_ten | 147 | 0.10 | 0.10 | 0.05 |
| decision_positive | 119 | 0.08 | 0.08 | 0.04 |
| in_handen | 112 | 0.07 | 0.07 | 0.04 |
| spine_resolutie_van | 31 | 0.02 | 0.02 | 0.01 |
| waar_op | 18 | 0.01 | 0.01 | 0.01 |

![Polarity among waar_op hits — 1750](../../../output/formula_hinge_sequence_1750-decide-dist-polarity.png)

*Polarity among waar_op hits — 1750*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 1217 | 0.49 | 0.43 |
| geen_resolutie only | 1035 | 0.42 | 0.36 |
| both | 49 | 0.02 | 0.02 |
| neither (waar_op only / other) | 187 | 0.08 | 0.07 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1175 | 0.47 | 0.41 |
| waar_op → geen_resolutie | 1064 | 0.43 | 0.37 |
| geen_resolutie → END | 1058 | 0.95 | 0.37 |
| missive → advertentie | 1054 | 0.60 | 0.37 |
| advertentie → waar_op | 1022 | 0.90 | 0.36 |
| goedgevonden → END | 480 | 0.31 | 0.17 |
| missive → spine_houdende | 464 | 0.26 | 0.16 |
| goedgevonden → spine_dat_copie_voorschreeve | 413 | 0.27 | 0.14 |
| spine_houdende → waar_op | 375 | 0.38 | 0.13 |
| spine_requeste_van → spine_houdende | 367 | 0.71 | 0.13 |
| in_handen → END | 306 | 0.80 | 0.11 |
| spine_houdende → spine_resolutie_van | 293 | 0.30 | 0.10 |
| decision_positive → waar_op | 243 | 0.44 | 0.08 |
| spine_resolutie_van → waar_op | 191 | 0.31 | 0.07 |
| waar_op → END | 172 | 0.07 | 0.06 |
| decision_positive → END | 164 | 0.30 | 0.06 |
| goedgevonden → spine_mits_deesen_te | 149 | 0.10 | 0.05 |
| missive → waar_op | 148 | 0.08 | 0.05 |
| spine_resolutie_van → requeste_op_de | 148 | 0.24 | 0.05 |
| goedgevonden → spine_dat_ten | 147 | 0.10 | 0.05 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1750 --stem formula_hinge_sequence_1750 --report
# optional: --pdf
```
