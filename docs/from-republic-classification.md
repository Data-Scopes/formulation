# From republic-classification (peer quarry)

Reciprocal to [`republic-classification/docs/from-formulation.md`](../../republic-classification/docs/from-formulation.md).  
Ownership split: [`cross-project-formula-seams.md`](cross-project-formula-seams.md).

**Local checkout:** `~/develop/republic-classification` ([Data-Scopes/republic-classification](https://github.com/Data-Scopes/republic-classification)). Thin git tree: `data/`, `output/`, most `resources/` are gitignored — parquet artifacts live on shared republic staging when present.

## Do lift (read-only)

| Artifact | Path | Use in formulation |
|----------|------|--------------------|
| FormulaNode v2 tree | `scripts/vocab_building/run_formula_pipeline.py` (`build_tree_v2`) | Peer phrase/variants/distractors → fixture `classification_formula_nodes` |
| Fuzzy searcher semantics | `scripts/vocab_building/formula_searcher.py` | Hinge/branch/clause windows; distractor discipline (commentary) |
| Decision-side mining narrative | `report/12-p2.4-decision-side-formula-mining.md` | Why nodes; successor-variety clause families under `goedgevonden` |
| Successor variety | `scripts/vocab_building/successor_variety.py` | Composition-boundary method (where variant ends) |
| Segmentation | `scripts/phase3_2/segmenter.py` + `report/19-p3.2-segmentation.md` | Opening / formula / decision bands; opener relpos |
| Structure rules | `plan/phase-03-2-segmentation/step-01-structure-rules.md` | Thomassen: formula = hinge + branch; clauses in decision span |
| Outcome cue anchors | `scripts/phase4_1/step01_rules.py` (`ANCHORS`) | Phrase quarry for deny / versoeken / in handen |
| Outcome inventory plan | `plan/phase-04-1-outcome/step-01-inventory-taxonomy.md` | Links spans to Thomassen outcome types (labels ≠ formula types) |
| Referral form split | `plan/phase-02-4-decision-formula-mining/step-03-variant-contexts.md` | `gestelt … in handen` vs `gesonden … aen` |
| Domain background | `docs/background.md` §4.2.4–5 | Propositie / besluitvormingsformule / conclusie; notification = geen resolutie |
| Match schema (when staged) | `plan/dashboard-formulas/CONVENTIONS.md` | Offsets / form-verb on referrals for `formula_pipeline_matches_v2_kept.parquet` |
| Live status | `STATUS.md` | What is current vs parked |

**Fixture in this repo:** `tests/fixtures/classification_formula_nodes.jsonl` (manifest `classification_formula_nodes`). Refresh:

```bash
uv run python scripts/export_classification_peer_lexicon.py
```

## Do not lift

| Leave behind | Why |
|--------------|-----|
| Whole fuzzy tree as catalogue | Validated for *their* segment/classify job. Phrases are peer witnesses; `FormulaNode` names/levels are not formula-in-effect types. Growth edge here = bubble-up + human name. |
| NER / entity layer | Opposite polarity (entities/placement as content). Shared offsets optional later — not template ids. |
| ES `proposition_type` as gold | Index/id drift; silver/confound in both projects. |
| Early shingle / cluster JSON | Superseded by successor-variety + locked v2; report 12 documents contamination. |
| Outcome taxonomy as formula types | Phase 4.1 labels *actions* (grant/refer/deny). Phrase quarry only. |
| Phase 5.3 embeddings / GysBERT probes | Topic fallback, not opener/decide templates. |
| Stale phrase models / absolute `$R` paths | Environment-specific; take logic, not paths. |

## Overlaps with hinge schema (quick)

Terms: classification's **formulas** (p24/p9 nodes) map to our hinges/spine nodes; its **templates** (p93) are **formula tracks** — ordered formula sequences — and map to routes through our hinge DAG, not to `formula_templates`.

| Formulation | Classification peer |
|-------------|---------------------|
| `goedgevonden` | branch `goedgevonden` (+ standalone) |
| `waar_op` (deliberation only; wordings `waar_op_gedelibereert`, `na_voorgaende_deliberatie`) | `gedelibereert_hinge` (`WAAR op gedelibereert…`) + `deliberatie_hinge` (`na(e) voorgaende deliberatie`; *in deliberatie geleijt* excluded) — STEPT_graph_a2 |
| `geen_resolutie` | `geen_resolutie_gevallen` |
| `decision_positive` | `consent`, `committeren`, `geaccordeert` |
| `decision_negative` | `affgeslagen` (+ Phase 4.1 deny anchors) |
| `in_handen` | `referral_missive` / `referral_requeste` |
| `decision_deferred` | `is_opgehouden` (provisional map) |
| Openers (missive/requeste/…) | Segmenter regex / report 19 — not in 2.4 tree |

Unmapped peer nodes (keep as quarry only): `hebben_gedeputeerden`, `hebben_hoogmogende`, `geresolveert`, `notification_only`.

## STEPT_graph_a

Peer fixture feeds the hinge+spine sequence matrix and first composition DAGs. See [`plans/steps/STEPT_graph_a-hinge-matrix-dag.md`](../plans/steps/STEPT_graph_a-hinge-matrix-dag.md).
