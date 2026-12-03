# Hinge composition graph — 1680

**Stem:** `formula_hinge_sequence_1680`  
**n resolutions:** 3274  
**DAG cut:** k ≥ 5  
**Catalog nodes:** 35  
**Matrix edges / DAG edges:** 223 / 110

Tables also as Excel: `output/{stem}-report-tables.xlsx` (pandas).

## Cover

| band | pct |
|---|---:|
| 0 hits | 12.52% |
| 1 hit | 6.81% |
| ≥2 hits | 80.67% |
| path in DAG | 80.64% |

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

![Overview DAG 1680 (TB)](../../../output/formula_hinge_sequence_1680-ortho-colored-tb.png)

*Overview DAG 1680 (TB)*

![Overview DAG 1680 (LR)](../../../output/formula_hinge_sequence_1680-ortho-colored-lr.png)

*Overview DAG 1680 (LR)*

### Overview edges

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1134 | 0.68 | 0.35 |
| geen_resolutie → END | 734 | 0.95 | 0.22 |
| missive → advertentie | 708 | 0.61 | 0.22 |
| advertentie → geen_resolutie | 673 | 0.80 | 0.21 |
| in_handen → END | 578 | 0.80 | 0.18 |
| goedgevonden → in_handen | 466 | 0.35 | 0.14 |
| goedgevonden → END | 456 | 0.34 | 0.14 |
| spine_houdende → waar_op | 412 | 0.44 | 0.13 |
| EMPTY → END | 410 | 1.00 | 0.13 |
| waar_op → END | 337 | 0.20 | 0.10 |
| spine_requeste_van → waar_op | 304 | 0.43 | 0.09 |
| missive → spine_houdende | 296 | 0.25 | 0.09 |
| spine_requeste_van → spine_houdende | 286 | 0.41 | 0.09 |
| decision_positive → END | 267 | 0.60 | 0.08 |
| goedgevonden → decision_positive | 251 | 0.19 | 0.08 |
| spine_houdende → spine_resolutie_van | 171 | 0.18 | 0.05 |
| spine_resolutie_van → waar_op | 144 | 0.37 | 0.04 |
| spine_resolutie_van → END | 112 | 0.28 | 0.03 |
| ontfangen → advertentie | 103 | 0.40 | 0.03 |
| versoeken → END | 100 | 0.55 | 0.03 |
| decision_positive → waar_op | 91 | 0.20 | 0.03 |
| requeste → waar_op | 82 | 0.46 | 0.03 |

## Decide seam DAG (`waar_op` →)

Skim (default), medium, and full detail: ``{stem}-waar-op-after.svg``, ``-waar-op-after-medium.svg``, ``-waar-op-after-detail.svg``.

![Decide seam DAG — 1680](../../../output/formula_hinge_sequence_1680-waar-op-after.png)

*Decide seam DAG — 1680*

## Decide path distribution

Mass split at the decide seam (`waar_op`) and after `goedgevonden`. **p** = P(next|current); **y** / pct_of_year = share of year.

![Seam next after waar_op — 1680](../../../output/formula_hinge_sequence_1680-decide-dist-seam.png)

*Seam next after waar_op — 1680*

### Seam (`waar_op` → next)

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| goedgevonden | 1134 | 0.68 | 0.69 | 0.35 |
| END | 337 | 0.20 | 0.21 | 0.10 |
| in_handen | 86 | 0.05 | 0.05 | 0.03 |
| decision_positive | 32 | 0.02 | 0.02 | 0.01 |
| spine_resolutie_van | 30 | 0.02 | 0.02 | 0.01 |

![After goedgevonden — 1680](../../../output/formula_hinge_sequence_1680-decide-dist-after.png)

*After goedgevonden — 1680*

### After `goedgevonden`

| to_id | n | p | pct_of_src | pct_of_year |
|---|---:|---:|---:|---:|
| in_handen | 466 | 0.35 | 0.35 | 0.14 |
| END | 456 | 0.34 | 0.34 | 0.14 |
| decision_positive | 251 | 0.19 | 0.19 | 0.08 |
| spine_resolutie_van | 53 | 0.04 | 0.04 | 0.02 |
| requeste | 36 | 0.03 | 0.03 | 0.01 |
| spine_requeste_gesonden | 30 | 0.02 | 0.02 | 0.01 |

![Polarity among waar_op hits — 1680](../../../output/formula_hinge_sequence_1680-decide-dist-polarity.png)

*Polarity among waar_op hits — 1680*

### Polarity (co-presence in same resolution)

| bucket | n | pct_of_waar_op | pct_of_year |
|---|---:|---:|---:|
| goedgevonden only | 1183 | 0.71 | 0.36 |
| geen_resolutie only | 12 | 0.01 | 0.00 |
| both | 28 | 0.02 | 0.01 |
| neither (waar_op only / other) | 437 | 0.26 | 0.13 |

## Top edges (all DAG)

| edge | n | p | y |
|---|---:|---:|---:|
| waar_op → goedgevonden | 1134 | 0.68 | 0.35 |
| geen_resolutie → END | 734 | 0.95 | 0.22 |
| missive → advertentie | 708 | 0.61 | 0.22 |
| advertentie → geen_resolutie | 673 | 0.80 | 0.21 |
| in_handen → END | 578 | 0.80 | 0.18 |
| goedgevonden → in_handen | 466 | 0.35 | 0.14 |
| goedgevonden → END | 456 | 0.34 | 0.14 |
| spine_houdende → waar_op | 412 | 0.44 | 0.13 |
| EMPTY → END | 410 | 1.00 | 0.13 |
| waar_op → END | 337 | 0.20 | 0.10 |
| spine_requeste_van → waar_op | 304 | 0.43 | 0.09 |
| missive → spine_houdende | 296 | 0.25 | 0.09 |
| spine_requeste_van → spine_houdende | 286 | 0.41 | 0.09 |
| decision_positive → END | 267 | 0.60 | 0.08 |
| goedgevonden → decision_positive | 251 | 0.19 | 0.08 |
| spine_houdende → spine_resolutie_van | 171 | 0.18 | 0.05 |
| spine_resolutie_van → waar_op | 144 | 0.37 | 0.04 |
| spine_resolutie_van → END | 112 | 0.28 | 0.03 |
| ontfangen → advertentie | 103 | 0.40 | 0.03 |
| versoeken → END | 100 | 0.55 | 0.03 |

## Rebuild

```bash
uv run python scripts/prove_hinge_graph.py --year 1680 --stem formula_hinge_sequence_1680 --report
# optional: --pdf
```
