# STEPT_graph_a — Composition DAGs (1780 full year)

**Source:** `formula_hinge_sequence_dag` / matrix after  
`uv run python scripts/prove_hinge_graph.py --year 1780`  
(n = **2796** resolutions; DAG cut **k ≥ 5**).  
**NOTES:** [`STEPT_graph_a-hinge-matrix-dag.md`](STEPT_graph_a-hinge-matrix-dag.md).  
**Workbook:** `formula_hinge_sequence_xlsx` sheet `dag_edges`.

**Seam diagrams (generated, three levels):**

| File | Level |
|------|--------|
| `…-waar-op-after.svg` | **Skim** — pinned decide→after (~10 edges) |
| `…-waar-op-after-medium.svg` | **Medium** — capped BFS from `waar_op`, no mid/open loops |
| `…-waar-op-after-detail.svg` | **Detail** — full forward reachability (LR) |

Regen with `--report`:

```bash
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report --no-canonical
```

Same figure in `output/formula_hinge_sequence_<year>-report.html` (“Decide seam DAG”).

## How to read edge labels

| Symbol | Meaning |
|--------|---------|
| **p** | Row-conditional **P(next \| current)** among observed next hits for that node (primary proportion). |
| **y** | Share of the year: `n_adjacent / 2796` (how often that transition fires corpus-wide). |

Diagrams below label edges with **p** as a percent (e.g. `49%`). Year share **y** is in the tables. Raw counts stay in the xlsx / jsonl.

**Caveat:** substring hit order can put provisional cues (`versoeken`) before scaffolding (`waar_op`). Those edges are real co-occurrence order under the matcher, not a claimed discourse type. Marked *order-noise* where relevant.

Node prefixes: `spine_*` = named mid/after carriers from `opener_candidates`; other ids = hinge ledger (+ provisional `versoeken` / `afgewezen`).

---

## 1. Full overview (begin → end, main mass)

Edges kept if **y ≥ 4.5%** or (**p ≥ 20%** and **n ≥ 80**). This is the densest readable “whole year” DAG — not every k≥5 edge (143).

```mermaid
flowchart TB
  subgraph open [Opening]
    missive
    requeste_op_de
    spine_requeste_van
  end

  subgraph mid [Mid]
    advertentie
    spine_houdende
    spine_resolutie_van
    versoeken
  end

  subgraph decide [Decide seam]
    waar_op
    goedgevonden
    geen_resolutie
  end

  subgraph after [After decide]
    decision_positive
    in_handen
    spine_mits_deesen_te
    spine_versoeken_de
    spine_dat_ten
    spine_dat_copie_voorschreeve
    spine_requeste_gesonden
  end

  missive -->|"56%"| advertentie
  missive -->|"27%"| spine_houdende
  advertentie -->|"87%"| waar_op
  spine_houdende -->|"17%"| waar_op
  spine_houdende -->|"38%"| versoeken
  spine_houdende -->|"22%"| spine_resolutie_van
  spine_requeste_van -->|"73%"| spine_houdende
  spine_requeste_van -->|"21%"| versoeken
  spine_resolutie_van -->|"24%"| waar_op
  requeste_op_de -->|"41%"| goedgevonden
  requeste_op_de -->|"35%"| versoeken
  versoeken -->|"63%"| waar_op
  versoeken -->|"19%"| decision_positive
  waar_op -->|"49%"| goedgevonden
  waar_op -->|"31%"| geen_resolutie
  waar_op -->|"15%"| END
  geen_resolutie -->|"97%"| END
  goedgevonden -->|"35%"| END
  goedgevonden -->|"14%"| spine_dat_ten
  goedgevonden -->|"13%"| spine_mits_deesen_te
  goedgevonden -->|"11%"| in_handen
  goedgevonden -->|"10%"| spine_dat_copie_voorschreeve
  goedgevonden -->|"9%"| decision_positive
  decision_positive -->|"37%"| waar_op
  decision_positive -->|"24%"| END
  in_handen -->|"81%"| END
  spine_dat_ten -->|"81%"| END
  spine_mits_deesen_te -->|"38%"| spine_versoeken_de
  spine_dat_copie_voorschreeve -->|"42%"| spine_requeste_gesonden
  spine_requeste_gesonden -->|"100%"| END
```

| from → to | p | y |
|-----------|--:|--:|
| waar_op → goedgevonden | 0.49 | 0.42 |
| missive → advertentie | 0.56 | 0.28 |
| waar_op → geen_resolutie | 0.31 | 0.27 |
| advertentie → waar_op | 0.87 | 0.26 |
| geen_resolutie → END | 0.97 | 0.26 |
| versoeken → waar_op (*order-noise*) | 0.63 | 0.25 |
| goedgevonden → END | 0.35 | 0.19 |
| spine_requeste_van → spine_houdende | 0.73 | 0.17 |
| spine_houdende → versoeken | 0.38 | 0.14 |
| missive → spine_houdende | 0.27 | 0.13 |

---

## 2. Canonical path A — missive / advertentie / null

Opening receipt → exposition → decide seam → null close.

```mermaid
flowchart LR
  missive -->|"56%"| advertentie
  advertentie -->|"87%"| waar_op
  waar_op -->|"31%"| geen_resolutie
  geen_resolutie -->|"97%"| END
  missive -->|"27%"| houdende["spine_houdende"]
  houdende -->|"17%"| waar_op
```

| from → to | p | y |
|-----------|--:|--:|
| missive → advertentie | 0.56 | 0.28 |
| advertentie → waar_op | 0.87 | 0.26 |
| waar_op → geen_resolutie | 0.31 | 0.27 |
| geen_resolutie → END | 0.97 | 0.26 |
| missive → spine_houdende | 0.27 | 0.13 |
| spine_houdende → waar_op | 0.17 | 0.06 |

---

## 3. Canonical path B — decide → after (positive / refer / mits)

After `waar_op`, the mass split is **goedgevonden** vs **geen_resolutie**; after `goedgevonden`, several after-slot arms.

```mermaid
flowchart LR
  waar_op -->|"49%"| goedgevonden
  waar_op -->|"31%"| geen_resolutie
  geen_resolutie -->|"97%"| END0[END]
  goedgevonden -->|"35%"| END
  goedgevonden -->|"9%"| decision_positive
  decision_positive -->|"24%"| END1[END]
  goedgevonden -->|"11%"| in_handen
  in_handen -->|"81%"| END2[END]
  goedgevonden -->|"13%"| mits["spine_mits_deesen_te"]
  mits -->|"38%"| versoeken_de["spine_versoeken_de"]
  versoeken_de -->|"85%"| END3[END]
  goedgevonden -->|"10%"| dat_copie["spine_dat_copie_voorschreeve"]
  dat_copie -->|"42%"| req_gesonden["spine_requeste_gesonden"]
  req_gesonden -->|"100%"| END4[END]
  goedgevonden -->|"14%"| dat_ten["spine_dat_ten"]
  dat_ten -->|"81%"| END5[END]
```

| from → to | p | y |
|-----------|--:|--:|
| waar_op → goedgevonden | 0.49 | 0.42 |
| waar_op → geen_resolutie | 0.31 | 0.27 |
| goedgevonden → END | 0.35 | 0.19 |
| goedgevonden → decision_positive | 0.09 | 0.05 |
| goedgevonden → in_handen | 0.11 | 0.06 |
| goedgevonden → spine_mits_deesen_te | 0.13 | 0.07 |
| goedgevonden → spine_dat_copie_voorschreeve | 0.10 | 0.06 |
| goedgevonden → spine_dat_ten | 0.14 | 0.07 |
| in_handen → END | 0.81 | 0.10 |
| spine_mits_deesen_te → spine_versoeken_de | 0.38 | 0.03 |
| spine_requeste_gesonden → END | 1.00 | 0.04 |

---

## 4. Requeste / houdende mid band

```mermaid
flowchart LR
  req_van["spine_requeste_van"] -->|"73%"| houdende["spine_houdende"]
  houdende -->|"22%"| res_van["spine_resolutie_van"]
  houdende -->|"38%"| versoeken
  houdende -->|"17%"| waar_op
  res_van -->|"24%"| waar_op
  requeste_op_de -->|"41%"| goedgevonden
  requeste_op_de -->|"35%"| versoeken
  req_van -->|"21%"| versoeken
```

| from → to | p | y |
|-----------|--:|--:|
| spine_requeste_van → spine_houdende | 0.73 | 0.17 |
| spine_houdende → versoeken | 0.38 | 0.14 |
| spine_houdende → spine_resolutie_van | 0.22 | 0.08 |
| spine_houdende → waar_op | 0.17 | 0.06 |
| spine_resolutie_van → waar_op | 0.24 | 0.05 |
| requeste_op_de → goedgevonden | 0.41 | 0.04 |
| requeste_op_de → versoeken | 0.35 | 0.04 |

---

## 5. Begin → end linear sketch (one reading of the year)

A single narrative path that visits each band once (illustrative composition, not the only path). Edge labels = **p** on the actual DAG edge used.

```mermaid
flowchart LR
  missive -->|"56%"| advertentie
  advertentie -->|"87%"| waar_op
  waar_op -->|"49%"| goedgevonden
  goedgevonden -->|"13%"| mits["spine_mits_deesen_te"]
  mits -->|"38%"| versoeken_de["spine_versoeken_de"]
  versoeken_de -->|"85%"| END
```

Alternate null ending from the same seam:

```mermaid
flowchart LR
  missive -->|"56%"| advertentie
  advertentie -->|"87%"| waar_op
  waar_op -->|"31%"| geen_resolutie
  geen_resolutie -->|"97%"| END
```

Alternate referral ending:

```mermaid
flowchart LR
  waar_op -->|"49%"| goedgevonden
  goedgevonden -->|"11%"| in_handen
  in_handen -->|"81%"| END
```

---

## 6. Cover (proportions of resolutions)

| Band | Fraction of year |
|------|-----------------:|
| 0 hits | 0.7% |
| 1 hit | 2.8% |
| ≥2 hits | 96.5% |
| ≥1 kept DAG edge on path | 96.5% |

Gap skim: `formula_hinge_sequence_gap_xlsx` (39 rows).

---

## Rebuild / other years

```bash
# 1780 (canonical data_io names + year-tagged copies + colored ortho figures)
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report

# another year (named Excel + markdown/HTML report)
uv run python scripts/prove_hinge_graph.py --year 1750 --stem formula_hinge_sequence_1750 --report
# optional PDF (embeds Graphviz PNGs):
#   ... --report --pdf
```

Year report figures: `output/<stem>-ortho-colored-{tb,lr}.png`  
PDF of this hand-drawn doc: `output/STEPT_graph_a-dags.pdf`  
HTML (mermaid rendered in browser): `output/STEPT_graph_a-dags.html`
