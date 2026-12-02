# Hinge composition graph — 1780

**Stem:** `formula_hinge_sequence_1780`  
**n resolutions:** 2796  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 304 / 143

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## At a glance

Plain-language figure: every hinge drawn, including rare ones and ones not found this year (`uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60`).

![The building blocks of a resolution, 1780](../../../output/formula_hinge_sequence_1780-plain.png)

## Cover

| band | pct |
|---|---:|
| 0 hits | 0.68% |
| 1 hit | 2.83% |
| ≥2 hits | 96.49% |
| path in DAG | 96.49% |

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
| waar_op → goedgevonden | 1162 | 0.49 | 0.42 |
| missive → advertentie | 784 | 0.56 | 0.28 |
| waar_op → geen_resolutie | 742 | 0.31 | 0.27 |
| advertentie → waar_op | 734 | 0.87 | 0.26 |
| geen_resolutie → END | 728 | 0.97 | 0.26 |
| versoeken → waar_op | 695 | 0.63 | 0.25 |
| goedgevonden → END | 534 | 0.35 | 0.19 |
| spine_requeste_van → spine_houdende | 471 | 0.73 | 0.17 |
| spine_houdende → versoeken | 380 | 0.38 | 0.14 |
| missive → spine_houdende | 377 | 0.27 | 0.13 |
| waar_op → END | 357 | 0.15 | 0.13 |
| in_handen → END | 280 | 0.81 | 0.10 |
| decision_positive → waar_op | 242 | 0.37 | 0.09 |
| spine_houdende → spine_resolutie_van | 220 | 0.22 | 0.08 |
| goedgevonden → spine_dat_ten | 209 | 0.14 | 0.07 |
| spine_dat_ten → END | 208 | 0.81 | 0.07 |
| goedgevonden → spine_mits_deesen_te | 204 | 0.13 | 0.07 |
| versoeken → decision_positive | 203 | 0.19 | 0.07 |
| spine_houdende → waar_op | 174 | 0.17 | 0.06 |
| goedgevonden → in_handen | 168 | 0.11 | 0.06 |
| decision_positive → END | 160 | 0.24 | 0.06 |
| goedgevonden → spine_dat_copie_voorschreeve | 154 | 0.10 | 0.06 |
| spine_resolutie_van → waar_op | 153 | 0.24 | 0.05 |
| goedgevonden → decision_positive | 141 | 0.09 | 0.05 |
| spine_requeste_van → versoeken | 137 | 0.21 | 0.05 |
| requeste_op_de → goedgevonden | 125 | 0.41 | 0.04 |
| requeste_op_de → versoeken | 107 | 0.35 | 0.04 |
| spine_requeste_gesonden → END | 103 | 1.00 | 0.04 |
| spine_mits_deesen_te → spine_versoeken_de | 90 | 0.38 | 0.03 |

## Decide seam DAG (`waar_op` →)

Skim: top out-edges at the decide seam and after arms (TB; no mid/open loops). Full reachability: ``{stem}-waar-op-after-detail.svg``.

![Decide seam DAG — 1780](../../../output/formula_hinge_sequence_1780-waar-op-after.png)

*Decide seam DAG — 1780*

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-seam.png)

*Seam next after waar_op — 1780*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| goedgevonden | 1162 | 0.49 | 0.49 | 0.42 |
| geen_resolutie | 742 | 0.31 | 0.32 | 0.27 |
| END | 357 | 0.15 | 0.15 | 0.13 |
| welkom_sessie | 28 | 0.01 | 0.01 | 0.01 |
| decision_positive | 20 | 0.01 | 0.01 | 0.01 |
| versoeken | 18 | 0.01 | 0.01 | 0.01 |

![After goedgevonden — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-after.png)

*After goedgevonden — 1780*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| END | 534 | 0.35 | 0.35 | 0.19 |
| spine_dat_ten | 209 | 0.14 | 0.14 | 0.07 |
| spine_mits_deesen_te | 204 | 0.13 | 0.13 | 0.07 |
| in_handen | 168 | 0.11 | 0.11 | 0.06 |
| spine_dat_copie_voorschreeve | 154 | 0.10 | 0.10 | 0.06 |
| decision_positive | 141 | 0.09 | 0.09 | 0.05 |
| spine_requeste_gesonden | 34 | 0.02 | 0.02 | 0.01 |
| spine_missive_gesteld | 24 | 0.02 | 0.02 | 0.01 |
| spine_resolutie_van | 17 | 0.01 | 0.01 | 0.01 |
| versoeken | 15 | 0.01 | 0.01 | 0.01 |

![Polarity among waar_op hits — 1780](../../../output/formula_hinge_sequence_1780-decide-dist-polarity.png)

*Polarity among waar_op hits — 1780*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 1230 | 0.52 | 0.44 |
| geen_resolutie only | 735 | 0.31 | 0.26 |
| both | 13 | 0.01 | 0.00 |
| neither (waar_op only / other) | 395 | 0.17 | 0.14 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1162 | 0.49 | 0.42 |
| missive → advertentie | 784 | 0.56 | 0.28 |
| waar_op → geen_resolutie | 742 | 0.31 | 0.27 |
| advertentie → waar_op | 734 | 0.87 | 0.26 |
| geen_resolutie → END | 728 | 0.97 | 0.26 |
| versoeken → waar_op | 695 | 0.63 | 0.25 |
| goedgevonden → END | 534 | 0.35 | 0.19 |
| spine_requeste_van → spine_houdende | 471 | 0.73 | 0.17 |
| spine_houdende → versoeken | 380 | 0.38 | 0.14 |
| missive → spine_houdende | 377 | 0.27 | 0.13 |
| waar_op → END | 357 | 0.15 | 0.13 |
| in_handen → END | 280 | 0.81 | 0.10 |
| decision_positive → waar_op | 242 | 0.37 | 0.09 |
| spine_houdende → spine_resolutie_van | 220 | 0.22 | 0.08 |
| goedgevonden → spine_dat_ten | 209 | 0.14 | 0.07 |
| spine_dat_ten → END | 208 | 0.81 | 0.07 |
| goedgevonden → spine_mits_deesen_te | 204 | 0.13 | 0.07 |
| versoeken → decision_positive | 203 | 0.19 | 0.07 |
| spine_houdende → waar_op | 174 | 0.17 | 0.06 |
| goedgevonden → in_handen | 168 | 0.11 | 0.06 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report
# optional: --pdf
```
