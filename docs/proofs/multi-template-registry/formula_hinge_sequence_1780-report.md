# Hinge composition graph — 1780

**Stem:** `formula_hinge_sequence_1780`  
**n resolutions:** 2796  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 305 / 146

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## At a glance

Plain-language figure: every hinge drawn, including rare ones and ones not found this year (`uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60`).

![The building blocks of a resolution, 1780](../../../output/formula_hinge_sequence_1780-plain.png)

## Cover

| band | pct |
|---|---:|
| 0 hits | 0.86% |
| 1 hit | 1.82% |
| ≥2 hits | 97.32% |
| path in DAG | 97.32% |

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

![Overview DAG 1780 (TB)](../../../output/formula_hinge_sequence_1780-ortho-colored-tb.png)

*Overview DAG 1780 (TB)*

![Overview DAG 1780 (LR)](../../../output/formula_hinge_sequence_1780-ortho-colored-lr.png)

*Overview DAG 1780 (LR)*

### Overview edges

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1422 | 0.78 | 0.51 |
| missive → advertentie | 784 | 0.56 | 0.28 |
| versoeken → waar_op | 730 | 0.67 | 0.26 |
| geen_resolutie → END | 728 | 0.97 | 0.26 |
| advertentie → geen_resolutie | 643 | 0.76 | 0.23 |
| goedgevonden → END | 538 | 0.35 | 0.19 |
| spine_requeste_van → spine_houdende | 471 | 0.73 | 0.17 |
| spine_houdende → versoeken | 387 | 0.39 | 0.14 |
| missive → spine_houdende | 377 | 0.27 | 0.13 |
| waar_op → END | 333 | 0.18 | 0.12 |
| in_handen → END | 277 | 0.80 | 0.10 |
| decision_positive → waar_op | 244 | 0.37 | 0.09 |
| spine_houdende → spine_resolutie_van | 220 | 0.22 | 0.08 |
| goedgevonden → spine_dat_ten | 210 | 0.14 | 0.08 |
| spine_dat_ten → END | 209 | 0.81 | 0.07 |
| goedgevonden → spine_mits_deesen_te | 206 | 0.13 | 0.07 |
| versoeken → decision_positive | 206 | 0.19 | 0.07 |
| goedgevonden → in_handen | 168 | 0.11 | 0.06 |
| decision_positive → END | 159 | 0.24 | 0.06 |
| requeste_op_de → waar_op | 155 | 0.51 | 0.06 |
| goedgevonden → spine_dat_copie_voorschreeve | 154 | 0.10 | 0.06 |
| goedgevonden → decision_positive | 142 | 0.09 | 0.05 |
| spine_requeste_van → versoeken | 137 | 0.21 | 0.05 |
| spine_houdende → waar_op | 133 | 0.13 | 0.05 |
| spine_resolutie_van → waar_op | 131 | 0.21 | 0.05 |
| requeste_op_de → versoeken | 108 | 0.36 | 0.04 |
| spine_requeste_gesonden → END | 103 | 1.00 | 0.04 |
| spine_mits_deesen_te → spine_versoeken_de | 90 | 0.38 | 0.03 |

## Decide seam DAG (`waar_op` →)

Skim (default), medium, and full detail: ``{stem}-waar-op-after.svg``, ``-waar-op-after-medium.svg``, ``-waar-op-after-detail.svg``.

![Decide seam DAG — 1780](../../../output/formula_hinge_sequence_1780-waar-op-after.png)

*Decide seam DAG — 1780*

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-seam.png)

*Seam next after waar_op — 1780*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| goedgevonden | 1422 | 0.78 | 0.78 | 0.51 |
| END | 333 | 0.18 | 0.18 | 0.12 |
| welkom_sessie | 27 | 0.01 | 0.01 | 0.01 |

![After goedgevonden — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-after.png)

*After goedgevonden — 1780*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 538 | 0.35 | 0.35 | 0.19 |
| spine_dat_ten | 210 | 0.14 | 0.14 | 0.08 |
| spine_mits_deesen_te | 206 | 0.13 | 0.13 | 0.07 |
| in_handen | 168 | 0.11 | 0.11 | 0.06 |
| spine_dat_copie_voorschreeve | 154 | 0.10 | 0.10 | 0.06 |
| decision_positive | 142 | 0.09 | 0.09 | 0.05 |
| spine_requeste_gesonden | 34 | 0.02 | 0.02 | 0.01 |
| spine_missive_gesteld | 24 | 0.02 | 0.02 | 0.01 |
| spine_resolutie_van | 17 | 0.01 | 0.01 | 0.01 |
| versoeken | 15 | 0.01 | 0.01 | 0.01 |

![Polarity among waar_op hits — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-polarity.png)

*Polarity among waar_op hits — 1780*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 1446 | 0.79 | 0.52 |
| geen_resolutie only | 3 | 0.00 | 0.00 |
| both | 8 | 0.00 | 0.00 |
| neither (waar_op only / other) | 374 | 0.20 | 0.13 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1422 | 0.78 | 0.51 |
| missive → advertentie | 784 | 0.56 | 0.28 |
| versoeken → waar_op | 730 | 0.67 | 0.26 |
| geen_resolutie → END | 728 | 0.97 | 0.26 |
| advertentie → geen_resolutie | 643 | 0.76 | 0.23 |
| goedgevonden → END | 538 | 0.35 | 0.19 |
| spine_requeste_van → spine_houdende | 471 | 0.73 | 0.17 |
| spine_houdende → versoeken | 387 | 0.39 | 0.14 |
| missive → spine_houdende | 377 | 0.27 | 0.13 |
| waar_op → END | 333 | 0.18 | 0.12 |
| in_handen → END | 277 | 0.80 | 0.10 |
| decision_positive → waar_op | 244 | 0.37 | 0.09 |
| spine_houdende → spine_resolutie_van | 220 | 0.22 | 0.08 |
| goedgevonden → spine_dat_ten | 210 | 0.14 | 0.08 |
| spine_dat_ten → END | 209 | 0.81 | 0.07 |
| goedgevonden → spine_mits_deesen_te | 206 | 0.13 | 0.07 |
| versoeken → decision_positive | 206 | 0.19 | 0.07 |
| goedgevonden → in_handen | 168 | 0.11 | 0.06 |
| decision_positive → END | 159 | 0.24 | 0.06 |
| requeste_op_de → waar_op | 155 | 0.51 | 0.06 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report
# optional: --pdf
```
