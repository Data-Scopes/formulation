# STEPT_graph_a — Peer lexicon → hinge matrix → first DAGs (NOTES)

**Status:** fixture **PASS** + year-1780 **full** **done** (2026-11-06; n=2796; path-in-DAG 0.965).  
**Guide:** [`plans/steps/STEPT_graph_a-hinge-matrix-dag.md`](../../../plans/steps/STEPT_graph_a-hinge-matrix-dag.md)  
**DAGs (proportions):** [`STEPT_graph_a-dags.md`](STEPT_graph_a-dags.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-11-06 *STEPT_graph_a*.  
**Quarry:** [`docs/from-republic-classification.md`](../../from-republic-classification.md).  
**Prior:** [`STEPT_decision_l`](STEPT_decision_l-mits-role-skim.md).

```bash
uv run pytest tests/test_classification_peer_lexicon.py tests/test_hinge_graph.py -q
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python scripts/prove_hinge_graph.py --year 1780
uv run python -m data_io.check
```

**Human reading surface:** `formula_hinge_sequence_xlsx` + `formula_hinge_sequence_gap_xlsx`.

## Intent

Fill a holdable node vocabulary (hinge + named spine + provisional deny/versoeken), enriched from classification peer phrases, then see **cover vs gaps** via P(next|current) and a first weighted DAG — not mint types from peer names.

## Peer lexicon

| Gate | Result |
|------|--------|
| Fixture `classification_formula_nodes` loads | **PASS** (n=15) |
| Mapped / unmapped explicit | **PASS** (mapped incl. goedgevonden, consent→decision_positive, affgeslagen→decision_negative) |
| No auto-mint | **PASS** |

## Fixture gates

| Gate | Result |
|------|--------|
| `row_sum_ok` | **PASS** |
| Multi-node paths | **PASS** (e.g. missive→advertentie→waar_op→goedgevonden→decision_positive) |
| Provisional `afgewezen` / `versoeken` | **PASS** |
| `decision_positive` surfaces; canonic null | **PASS** |

## Year 1780 (full)

| Metric | Value |
|--------|------:|
| n_resolutions | 2796 |
| catalog nodes | 35 (2 provisional) |
| frac empty (0 hits) | 0.0068 |
| frac 1 hit | 0.0283 |
| frac ≥2 hits | 0.9649 |
| frac path-in-DAG (k=5) | 0.9649 |
| matrix edges | 304 |
| DAG edges (n≥5) | 143 |

Drawn trunks + full overview (edge labels = **p**): [`STEPT_graph_a-dags.md`](STEPT_graph_a-dags.md).

### Top DAG edges (p / y)

See tables in [`STEPT_graph_a-dags.md`](STEPT_graph_a-dags.md). Headlines: `waar_op → goedgevonden` (p=0.49, y=0.42); missive/advertentie null path; after-decide mits / in_handen / decision_positive.

### Caveats (not failures)

1. **Substring hit order** can put content/provisional cues (`versoeken`) before scaffolding (`waar_op`) — edges like `versoeken → waar_op` need hand reading, not auto-type.
2. **Near-zero empty** (0.007) is higher cover than composition-empty (STEPT1x ~0.107) because the node set is large and surfaces are short — compare gap xlsx.
3. Full year **n=2796** is the quote surface; smoke n=400 only for method check.
4. **Parked:** interactive D3 viewer; multi-inpath / seam-bypass probes into hubs (e.g. `goedgevonden`). Graphviz + report/notebook stay the skim path (DECISIONS 2026-11-06).
5. **Multi-year:** per-year `--report --no-canonical`, then
   `uv run python scripts/prove_hinge_graph_range.py --years 1720,1750,1780`
   (compare HTML/xlsx from `*-report-tables.xlsx`; no year recompute).

## Call

1. Peer lexicon + quarry doc **shipped**; hinge surfaces seeded; fixture + full-year DAG/cover **PASS**.
2. Drawn DAGs with proportions: [`STEPT_graph_a-dags.md`](STEPT_graph_a-dags.md); skim gap xlsx for the residual ~3.5%.
3. Do **not** mint from peer node names or from high-n edges alone.
