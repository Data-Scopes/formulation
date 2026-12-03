# Project plan

Headlines only. Keep this file short. Full plans, milestones, and step guides live under [`plans/`](plans/) — see dighum_template wisdom [cost-sensitive-agent-workflow](../../wisdom/topics/cost-sensitive-agent-workflow.md). **Visual control map:** [`docs/CONTROL.md`](docs/CONTROL.md) (`uv run python scripts/control_overview_html.py`).

One step per session. **STEPT1k done** — requeste opener accepted (A) on recall (0.898); FP (0.206) accepted as a known decision-type confound, not fixed (see proof NOTES). **STEPT1k2 done** — hand-read settled the open "is the gate reachable?" question: corrected FP 0.121 (CI 0.084–0.153), gate not rescued even crediting ES label gaps. **STEPT1l done** — requeste+ routing subtypes (referred 0.194 / granted_direct 0.709 / routing_unclear 0.050) separate structurally (length +93 words referred vs granted); stop, no new A. **STEPT1m done** — requeste wired into the accepted core; 3-way composition-unknown re-run on 1780 drops undecided 0.475→0.140, low-noise; `appointment_installation`/`advies_geleesen`/`requeste_geleesen` promoted to `role: "blueprint"` in `formula_templates`. **STEPT1n done** — missive opener accepted (A) on recall (0.887, ES `proposition_type=missive` gold, 177k rows); FP (0.11) accepted as expected ontfangen+/ES-missive boundary fuzziness (STEPT1e), model trails wording baseline by ~3–5pts (new caveat vs requeste). **STEPT1o done** — missive wired into the accepted core; 4-way composition-unknown re-run on 1780 drops empty 0.140→0.122 and collapses `filler_star` 0.425→0.000 (bare `ontfangen_start` filler mass resolves to a real type); `missive_ontfangen` promoted to `role: "blueprint"`. **STEPT1p done** — clause-chain probe (form-only, no content markers): appointment order is rigid (`welkom → sessie` 28/28), so chains ≡ bags here (G1 fail / G2 pass); design note amended — chain gain needs order *variation*, multiplicity, or position variation. Next chain test = advertentie/null-decision close clause. STEPT1e1 parked. Track L (TF-IDF document-retrieval harvest) **parked** — this missive work took the Track T measured-formula-type path instead. F/M1 paused; R1 judged.

> **ES RE-PIN + CLEAN RECHECK (2026-10-21):** resolution ids are **not stable across ES index generations**; the old index matched `resolutions_flat` text for only ~69% of ids, so ~31% of gold rows had labels joined to the wrong text. Index re-pinned to `full_resolutions-2025-02-20` (100% match). A clean stratified recheck (`es_gold_recheck_metrics`, 15 ids/year) shows every number improved: **requeste 0.898→0.995 recall, FP 0.206→0.171; advies 0.762→0.920, FP 0.034→0.024; missive 0.887→0.988, FP 0.110→0.018**. Cause of the FP collapse: 274/500 missive "negatives" (126/500 requeste) were in fact labelled as the target type. **Whether the ≤0.05 FP gate is reachable is NOT decided** — the apparent missive/advies passes (0.018 / 0.024) rest on 4 and ~12 events; a STEPT1q re-draw of negatives gave missive 0.0575 instead (Fisher p=0.045), so n≈226 cannot resolve the gate. Needs ~2000 clean negatives. STEPT1k2's "not rescued" verdict is withdrawn (29 cases). Requeste's 0.171 (CI 0.136–0.213) is real signal. Full re-fetch of the three `*_es_gold` sets still pending; quote recheck numbers, not the stale ones. See `docs/DECISIONS.md` 2026-10-21.

Cross-cutting: [`plans/formula-pipeline.md`](plans/formula-pipeline.md). **Resolution-graph redesign — two related design docs:** [`docs/resolution-graph-design.md`](docs/resolution-graph-design.md) (Doc A — the object: trunk/branch DAG over clause nodes, form vs content separation; rev 2 after STEPT1p refuted the clause-sequence concept) + [`docs/formula-abstraction-design.md`](docs/formula-abstraction-design.md) (Doc B — finding and telling apart *one* formula: abstraction ladder, reduction, frequency's three roles; rev 2 narrowed from resolution typing, which moved to an appendix). **STEPT1q done** — guide at [`plans/steps/STEPT1q-formula-retrieval.md`](plans/steps/STEPT1q-formula-retrieval.md), judged in [`docs/proofs/multi-template-registry/STEPT1q-formula-retrieval.md`](docs/proofs/multi-template-registry/STEPT1q-formula-retrieval.md). G1 PASS: on clean gold the substring loses to the DAG on missive (0.985 recall / FP 0.031 vs substring's best 0.995 / 0.133) — Doc B point 2's "substring may win" rested on a recall-only comparison over 31%-mislabelled gold. Requeste's FP (0.182 at the frozen cut) is a cut-and-bimodal-population artifact, not model imprecision: gold splits into a low band (512/1380, median 69 words, peaks 0.52 in the 1760s) and a high band (841/1380, 175 words); cut 6.3 gives FP 0.036 at 0.625 recall. User accepted cut 4.5 / FP 0.18 as the operating point for now. **STEPT1r done:** low band = second opener `Op de Requeste` (split confirmed). **STEPT1s done:** `requeste_op_de` accepted A (cut 4.5; recall 1.0; FP 0.064 accepted; cross-fire 0.02). **STEPT1t done:** short opener promoted to blueprint; 5-core 1780 re-run — empty unchanged 0.122 (long@4.5 already covers short), three dual-opener cores (188/109/7) dominant_bag_frac 1.0 — [`STEPT1t NOTES`](docs/proofs/multi-template-registry/STEPT1t-requeste-op-de-blueprint-promotion.md). **STEPT1u done:** 5-core empty re-char (n=342) — rekest gone as head (0.53→0.105); new head **voordracht** 0.234; residual skeletons rapport + conclusie+handen — [`STEPT1u NOTES`](docs/proofs/multi-template-registry/STEPT1u-empty-band-5core.md). **STEPT1v done:** soft optional no-op — [`STEPT1v NOTES`](docs/proofs/multi-template-registry/STEPT1v-formula-reduction-l2.md). **STEPT1v2 done:** hard-drop moves metrics; no recall hinge; **Requeste** = FP/specificity hinge (drop → R 0.998 / FP 0.054); other five singly safe for recall — [`STEPT1v2 NOTES`](docs/proofs/multi-template-registry/STEPT1v2-formula-reduction-hard-drop.md). **STEPT1w done:** rapport opener A accepted — recall 0.895 / FP **0.006** (n=13,928 ES gold; cut 7.5) — [`STEPT1w NOTES`](docs/proofs/multi-template-registry/STEPT1w-rapport-formula-type.md). **STEPT1x done:** rapport promoted; 6-core 1780 — empty **0.122→0.107** (342→300); solo rapport core 42 @ dominant 1.0 — [`STEPT1x NOTES`](docs/proofs/multi-template-registry/STEPT1x-rapport-blueprint-promotion.md). **STEPT1y done:** human-judged `opener_candidates` queue + driver — [`STEPT1y NOTES`](docs/proofs/multi-template-registry/STEPT1y-opener-candidates-driver.md). **STEPT1z done:** probabilistic sequence matrix P(next\|current) on 1780 + scheme/pocket harvest — [`STEPT1z NOTES`](docs/proofs/multi-template-registry/STEPT1z-formula-sequence-matrix.md). **STEPT1aa/ab done (code):** 5-gram Pass A profile + family fold — [`STEPT1aa`](docs/proofs/multi-template-registry/STEPT1aa-phrases-5gram-profile.md) / [`STEPT1ab`](docs/proofs/multi-template-registry/STEPT1ab-formula-family-fold.md). **STEPT1ac done (catalog):** soft containment 0.54; skim xlsx — [`STEPT1ac`](docs/proofs/multi-template-registry/STEPT1ac-sequence-matrix-family-impact.md). **STEPT1ad done (prove, accepted):** overlap-cue prove — [`STEPT1ad`](docs/proofs/multi-template-registry/STEPT1ad-overlap-cue-fold.md). **STEPT1ae done (wire):** `--overlap` on fold — [`STEPT1ae`](docs/proofs/multi-template-registry/STEPT1ae-overlap-cue-fold-wire.md). **STEPT1af done (reorder):** overlap-first; type from place — [`STEPT1af`](docs/proofs/multi-template-registry/STEPT1af-overlap-first-type-from-place.md). **STEPT1ag done (sieve):** trivial park + capped residual review — [`STEPT1ag`](docs/proofs/multi-template-registry/STEPT1ag-residual-triviality-sweep.md). **STEPT1ah done:** hinge ledger n=20 — [`STEPT1ah`](docs/proofs/multi-template-registry/STEPT1ah-hinge-archetype-seed.md). **STEPT1ai done:** witness soft membership 1261 → near 20 / mid 72 / far 1169 — [`STEPT1ai`](docs/proofs/multi-template-registry/STEPT1ai-hinge-witness-adjudicate.md). **STEPT1aj done (emit):** near+mid skim xlsx (92) + ingest path — human fill owed — [`STEPT1aj`](docs/proofs/multi-template-registry/STEPT1aj-hinge-witness-skim.md). Polarity/referral cues recorded (afgewezen; approve→naar-Y-gestuurt; afgehandeld te worden; commissorial/advice chain; exposition citations) — more cues deferred. **STEPT1ak done** — cliff-medoid POC; year smoke auto keep-1; slot cutoff locked; EM/DAG parked. Sister handoff: `republic-classification/docs/from-formulation.md`. **STEPT1al done** — empty multi-pocket widen. **STEPT1am done** — conclusie `[slot]` mask; `conclusie_handen` named. **Span-cover approach locked as iterative** (cover → uncovered → steer → re-cover); **STEPT1an done** (iter 0 code+fixture; year baseline owed). **STEPT1ao done** — plant known surfaces; head-truncate side by side; year filled. **STEPT1ap done** — list→fill auto-safe→re-candidate until stall/exhaust (year U 0.297→0.107). **STEPT1aq done** — baked year van lefts + gehoort OCR. **STEPT1ar done** — stall-queue park (thin 1780; no mint); requeste OCR aliases deferred. **Spine locked (STEPT_decision_a):** decision start → mid → after; seam at `goedgevonden en verstaan` (`, dat` / `mits deesen` = transition). **STEPT_decision_a done** (keep-1/keep-1). **STEPT_decision_b done** (1780 soft gates PASS). **STEPT_decision_c–i done** (mid/after inventory → spine lefts → slot-soup → after slot bake → dat-dispatch + bare extras; year remask PASS). **STEPT_decision_j done** — dat_slot park skim reviewed; no bake (gerescribeert pattern noted only). **STEPT_decision_k done** — mits skim = decision×sequel mix; no bake. **STEPT_decision_l done** — assignment=decision; versoeken defer; no bake. **STEPT_graph_a done** — classification peer lexicon + hinge/spine matrix + first DAGs; full 1780 path-in-DAG 0.965 — [`STEPT_graph_a NOTES`](docs/proofs/multi-template-registry/STEPT_graph_a-hinge-matrix-dag.md). **STEPT_graph_a2 done** — `waar_op` = deliberation only; `na voorgaende deliberatie` 2nd wording (track marker in print); print caps = layout — [`STEPT_graph_a2 NOTES`](docs/proofs/multi-template-registry/STEPT_graph_a2-hinge-surface-fixes.md). Next: **STEPT_graph_b**. Quarry: [`docs/from-republic-classification.md`](docs/from-republic-classification.md). Opening span-cover = inventory. Form-lexicon schema parked. Letter / leave-k / Doc B L3 parked. Boundary evolution: [`plans/milestones/S1-formula-boundary-evolution.md`](plans/milestones/S1-formula-boundary-evolution.md), [`docs/formula-boundary-evolution.md`](docs/formula-boundary-evolution.md). Retrieval: [`plans/milestones/R1-aanstelling-retrieval.md`](plans/milestones/R1-aanstelling-retrieval.md), [`plans/milestones/L1-missive-receipt-retrieval.md`](plans/milestones/L1-missive-receipt-retrieval.md). Research notions: [`docs/formula-conceptual-overview.md`](docs/formula-conceptual-overview.md). Template **design questions** (north star, not a checklist): [`docs/template-design-questions.md`](docs/template-design-questions.md).

**Side plans / deferred tracks (not active):** [Presence lists 1630–1704](plans/presence-lists-1630-1704-side-plan.md) — raw session JSON harvest; [R2 pre-1705 aanstelling expansion](plans/milestones/R2-pre1705-aanstelling-expansion.md) — char/vector expansion using R1’s 615 pre-1705 keeps; [S1 17c requeste templates](plans/deferred/S1-17c-requeste-templates.md) — period map after 18c framing; [S1 neural span eval](plans/deferred/S1-neural-span-eval.md) — GysBERT vs GloBERTise (+ SW/DAG) comparison harness after STEPS4; [T1 emergent medoid + cliff prove](plans/deferred/T1-emergent-medoid-cliff-prove.md) — **STEPT1ak–ar done** (stall park); full EM/DAG parked; growth spine = **STEPT_decision_a** (decision start).

## Goal

- **Track R (judged):** recover missing whole *aanstellingsresoluties* from `resolutions_flat` by similarity to gold `resolutie_refs`. Stopped after char n-gram TF-IDF + logistic regression; no residual neural pass. Selection: `aanstelling_selected`.
- **Track L (parked after STEPL2):** recover *missive/brief receipt with no substantive resolution*. Labelled + holdout metrics done; L3 harvest not opened.
- **Track S (judged):** evolve formula work to **exact template span boundaries** — TF-IDF windows → Smith-Waterman (single / slot-cloud) → DAG. See [`docs/formula-boundary-evolution.md`](docs/formula-boundary-evolution.md). STEPS0–4 + registry stub done (stop; no GysBERT).
- **Track F (paused):** `formula_detection.FormulaSearch` first slice (M1 STEP2+). Resume when S or L pauses; not the harness for S.
- **Track T (new, one step done):** provisional multi-class **resolution typology** by `proposition_type` — structural profile (evidence-label zones, length, `formula_documents` outcome-flag rates), composition kept separate from a floored characterisation sample. See [`plans/steps/STEPT0-typology-structural-profile.md`](plans/steps/STEPT0-typology-structural-profile.md).

## One research thread (tracks are not sidesteps)

Same object: **templated administrative language** in States-General material (fixed skeletons, variable slots, spelling drift, position matters). Different **units and outputs**:

| Work | Unit | Question |
|------|------|----------|
| **R1** | whole resolution | Which sittings match the *aanstelling* document type? (char TF-IDF harvest) |
| **R2** (deferred) | whole resolution, `year < 1705` | Expand pre-18c recall using **615 reviewed exemplars** + char k-NN/refit; optional dense rerank; not new gold |
| **L1** | whole resolution | Which sittings are *missive/brief* receipts with *geen resolutie*? |
| **S1** | token spans | Where does boilerplate end and the variable slot begin? (TF-IDF → SW → DAG) |
| **M1–M3** | spans / building blocks | FormulaSearch / criteria path (paused while S runs); same typology story |
| **Presence side plan** | session opening / presentielijst | Where is the presidium block in raw session text, across 1630–1704? (bracket: 1626–30 gold + 18c phrase seeds) |
| **T0** | whole resolution, by `proposition_type` | How many major resolution types are there, and how does each look structurally? (ES composition + floored sample → evidence zones, length, outcome flags) |

Shared machinery recurs: **character-level tolerance**, **manifest + provenance**, **candidate-then-structure** (TF-IDF or fuzzy recall, then alignment / position / criteria)—not one monolithic pipeline. Side plans stay off the active checklist but feed the same typology and segmentation story as formula work.

**Publications (REPUBLIC / formulas):** [docs/research-publications.md](docs/research-publications.md) — JOCCH preexisting structures + fuzzy boundaries; incremental modelling; attendance lists across centuries; formulaicity & regularisation (1576–1796).

## Milestones

| Milestone | Doc | Status |
|-----------|-----|--------|
| R1 Aanstelling retrieval | [R1-aanstelling-retrieval.md](plans/milestones/R1-aanstelling-retrieval.md) | done (stop after TF-IDF; selection frozen) |
| R2 Pre-1705 aanstelling expansion | [R2-pre1705-aanstelling-expansion.md](plans/milestones/R2-pre1705-aanstelling-expansion.md) | **deferred** (registered; not started) |
| L1 Missive-receipt retrieval | [L1-missive-receipt-retrieval.md](plans/milestones/L1-missive-receipt-retrieval.md) | STEPL2 done (closed gate); L3+ parked |
| S1 Formula boundary evolution | [S1-formula-boundary-evolution.md](plans/milestones/S1-formula-boundary-evolution.md) | done (stop after SW/DAG; no GysBERT; STEPS1b cut 0.40; registry stub registered) |
| M1 First runnable slice | [M1-first-slice.md](plans/milestones/M1-first-slice.md) | paused (STEP0–1 done; FormulaSearch STEP2+) |
| M2 Building-block criteria | [M2-building-blocks.md](plans/milestones/M2-building-blocks.md) | not started |
| M3 Composition + position | [M3-composition-and-position.md](plans/milestones/M3-composition-and-position.md) | not started |
| T0 Typology structural profile | [STEPT0-typology-structural-profile.md](plans/steps/STEPT0-typology-structural-profile.md) | done (1780 provisional) |
| T1 Unknown-first typology | [T1-unknown-first.md](plans/milestones/T1-unknown-first.md) | **active** — STEPT_graph_a3 done; next STEPT_graph_a4 (refusal hinge), then STEPT_graph_b (cross-year wording gap) |

## Progress checklist

### Track R — retrieval (R1), judged

| Step | Guide | Done when | Status |
|------|-------|-----------|--------|
| R0 | [STEPR0-register-retrieval-inputs.md](plans/steps/STEPR0-register-retrieval-inputs.md) | `resolutions_flat` + `delegates_resolutie_refs`; `data_io.check`; grain/years recorded | done |
| R1 | [STEPR1-join-urns.md](plans/steps/STEPR1-join-urns.md) | Provenanced labelled table of gold URNs joined to flat text | done |
| R2 | [STEPR2-tfidf-baseline.md](plans/steps/STEPR2-tfidf-baseline.md) | Char n-gram TF-IDF + LR holdout recall/precision/F1 | done |
| R3 | [STEPR3-harvest-buckets.md](plans/steps/STEPR3-harvest-buckets.md) | Unlabelled remainder scored high / grey / low | done |
| R4 | [STEPR4-residual-or-stop.md](plans/steps/STEPR4-residual-or-stop.md) | Stop, or one residual neural pass on TF-IDF negatives | done (stop) |

### Track L — missive receipt (L1)

| Step | Guide | Done when | Status |
|------|-------|-----------|--------|
| L0 | [STEPL0-define-missive-receipt-type.md](plans/steps/STEPL0-define-missive-receipt-type.md) | Type + seeds + cue inventory counts | done |
| L1 | [STEPL1-labelled-table.md](plans/steps/STEPL1-labelled-table.md) | Provenanced positives + overig; exclude aanstelling ids | done (1780: 680+2122) |
| L2 | [STEPL2-tfidf-baseline.md](plans/steps/STEPL2-tfidf-baseline.md) | Holdout recall / precision / F1 | done (closed gate; R 0.934 P 0.907 F1 0.920) |
| L3 | (STEPL3 — harvest) | Remainder high / grey / low | **parked** |
| L4 | (STEPL4 — residual or stop) | Written decision | **parked** |

### Track S — formula boundary evolution (S1), judged

| Step | Guide | Done when | Status |
|------|-------|-----------|--------|
| S0 | [STEPS0-boundary-scaffold.md](plans/steps/STEPS0-boundary-scaffold.md) | Fixture + SW/DAG benchmark; provenanced metrics | done |
| S1 | [STEPS1-tfidf-window-framing.md](plans/steps/STEPS1-tfidf-window-framing.md) | Candidate windows; threshold notes | done |
| S1b | [STEPS1-calibrate-threshold.md](plans/steps/STEPS1-calibrate-threshold.md) | Frozen cosine cut (+ optional peak-dedup) | done (0.40, 18c only) |
| S2 | [STEPS2-slot-cloud-bootstrap.md](plans/steps/STEPS2-slot-cloud-bootstrap.md) | Slot-clouds from hits; optional period filter | done |
| S3 | [STEPS3-dag-spans.md](plans/steps/STEPS3-dag-spans.md) | Provenanced span output on real data | done |
| S4 | [STEPS4-residual-or-stop.md](plans/steps/STEPS4-residual-or-stop.md) | Written GysBERT yes/no | done (stop) |
| S5 | (registry stub — no step guide) | `formula_templates` in manifest + loader; schema smoke | done |
| S5b | [STEPS5-wire-boundary-registry.md](plans/steps/STEPS5-wire-boundary-registry.md) | STEPS1–3 defaults via `resolve_framing_template` | done |
| S6 | [STEPS6-institution-patterns.md](plans/steps/STEPS6-institution-patterns.md) | Manifest + fixture + loader for period-keyed patterns (no full ORG harvest) | done (bookkeeping) |
| S6b | (prove wire-up — no step guide) | Prove script uses `institution_patterns`; templates keep targets only | done |
| S6c | [STEPS6c-org-pattern-harvest.md](plans/steps/STEPS6c-org-pattern-harvest.md) | Stream-harvest ORG annotations → provenanced `institution_patterns` | done (script; user runs full harvest) |
| S6d | (prove A/B — no step guide) | Seeds vs harvest on locked sample; compare metrics in proof dir | done (harvest +1 FP; tighten min-n next) |

### Track F — formulas (M1), paused

| Step | Guide | Done when | Status |
|------|-------|-----------|--------|
| 0 | [STEP0-local-data-wiring.md](plans/steps/STEP0-local-data-wiring.md) | In-repo tier roots; `data_io.check` runs | done |
| 1 | [STEP1-formula-detection-adapters.md](plans/steps/STEP1-formula-detection-adapters.md) | `formula_detection` dep + `formulation.adapters` token streams | done |
| 2 | [STEP2-sample-corpus-and-seeds.md](plans/steps/STEP2-sample-corpus-and-seeds.md) | `sample_resolutions` + `s4_opening_phrase_candidates` registered | not started |
| 3 | [STEP3-formula-search-script.md](plans/steps/STEP3-formula-search-script.md) | `scripts/run_formula_search.py` writes provenanced candidates | not started |
| 4 | [STEP4-tests-and-demo.md](plans/steps/STEP4-tests-and-demo.md) | pytest + demo notebook + README how-to-run | not started |

Survey + dighum shell: done (see pipeline plan). Do not lift the `republic_clean` notebook tree or talk to live Elasticsearch.

### Track T — typology (T0), new

| Step | Guide | Done when | Status |
|------|-------|-----------|--------|
| T0 | [STEPT0-typology-structural-profile.md](plans/steps/STEPT0-typology-structural-profile.md) | `typology_structural_profile` registered + written; composition and floored sample kept distinct in output; `data_io.check` clean | done (1780 provisional profile) |
| T1a | [STEPT1-lift-segmentation-and-formula-types.md](plans/steps/STEPT1-lift-segmentation-and-formula-types.md) | Measured appointment formula-type metrics (recall pre/post-1731, baselines, FP, popularity) | done (PASS; welkom 0-accept caveat) |
| T1a-fix | (no step guide — follow NOTES) | Welkom cloud learns variants: cue windows + empirical canonic; `n_hits_accepted` ≫ 0; re-measure pre-1731 | **done** (2251/2313; gates hold; cut=6.0 side-effect) |
| T1-period | [STEPT1-period-bins.md](plans/steps/STEPT1-period-bins.md) | Family × 25y cross-bin matrix + recalibrate signals | done (script; user runs eval) |
| T1b | [STEPT1b-presence-scoring.md](plans/steps/STEPT1b-presence-scoring.md) | Year-slice presence + popularity weights + bag summary | done (1780; bags=fragments → T1c) |
| T1b-refresh | [STEPT1b-presence-scoring.md](plans/steps/STEPT1b-presence-scoring.md) | Re-score 1780 with accepted `advies_geleesen` in bags | **done** (PASS; advies 2.7%; bags still fragments) |
| T1c | [STEPT1c-position-zones.md](plans/steps/STEPT1c-position-zones.md) | DAG mid-span → opening/body/close + zone-tagged bags | done (1780; zone separates; bags still fragments) |
| T1c-refresh | [STEPT1c-position-zones.md](plans/steps/STEPT1c-position-zones.md) | Re-score 1780 zones with accepted `advies_geleesen` | **done** (PASS; advies mostly opening, soft; still fragments) |
| T1d order | [STEPT1d-order-composition.md](plans/steps/STEPT1d-order-composition.md) | Ordered sequences by start_idx (soft constraint) | done / **parked** (1780; not the composition definition) |
| T1d graph | [STEPT1d-composition-graph.md](plans/steps/STEPT1d-composition-graph.md) | Type co-presence graph + 1780 smoke; period matrix only if needed | **done** (PASS; star; skip period bins) |
| T1e0 | [STEPT1e0-ontfangen-inventory.md](plans/steps/STEPT1e0-ontfangen-inventory.md) | Inventory ontfangen+ from existing metrics + known-set overlaps; typology gaps | **done** (call → STEPT1e probe) |
| T1e | [STEPT1e-partition-probe.md](plans/steps/STEPT1e-partition-probe.md) | ES type mix + flags on ontfangen±; residual not-L1; typology NOTES | **done** (PASS; discourse-stage call → e1) |
| T1-map | [STEPT1-typology-formula-map.md](plans/steps/STEPT1-typology-formula-map.md) | Layers + schemes×STEPT0×measured crosswalk + inventory; typology-before-classify call | **done** (docs; e1 parked) |
| T1e1 | [STEPT1e1-residual-flag-sieve.md](plans/steps/STEPT1e1-residual-flag-sieve.md) | Bucket ontfangen+ by discourse flags (null / decision / defer / other) | **parked** (until map names a kind-gap) |
| T1a2 | [STEPT1a2-advies-formula-type.md](plans/steps/STEPT1a2-advies-formula-type.md) | Measured advies formula-type vs ES gold (recall / wording / FP / cloud accepts) | **done** (PASS; recall 0.762 / FP 0.034) |
| T1f | [STEPT1f-missive-subtype-characterisation.md](plans/steps/STEPT1f-missive-subtype-characterisation.md) | Missive subtypes under ontfangen+: info vs decisionful (length + flags) | **done** (PASS w/ circular L1 caveat) |
| T1g | [STEPT1g-residual-structure-probe.md](plans/steps/STEPT1g-residual-structure-probe.md) | Decisionful residual structure: pockets + catalogue + sample shapes | **done** (PASS; sparse ≠ filler) |
| T1h | [STEPT1h-unknown-likeliness.md](plans/steps/STEPT1h-unknown-likeliness.md) | Unknown-likeliness under accepted cover; 1780 scores + high-unknown sample | **done** (PASS; high-unk 0.72) |
| T1i | [STEPT1i-composition-unknown.md](plans/steps/STEPT1i-composition-unknown.md) | Proto-blueprints / derivatives / undecided + fingerprints | **done** (PASS; empty=1329; fp one mass) |
| T1j | [STEPT1j-empty-band-characterisation.md](plans/steps/STEPT1j-empty-band-characterisation.md) | Empty-band type/length/flags + fp_cut sweep + sample | **done** (PASS; rekest-headed; fp@0.45 sample-only) |
| T1j2 | [STEPT1j2-empty-band-retrieval-probe.md](plans/steps/STEPT1j2-empty-band-retrieval-probe.md) | Empty × frozen R1/L1 P-bands × ES type | **done** (PASS; both ~low; L1 soft on empty missive grey) |
| T1k | [STEPT1k-requeste-formula-type.md](plans/steps/STEPT1k-requeste-formula-type.md) | Measured requeste opener vs ES rekest (recall / wording / FP / cloud) | **done** (A accepted; recall 0.898 PASS, FP 0.206 accepted not fixed — decision-type confound) |
| T1k2 | (proof addendum, no separate step guide) | Hand-read FP adjudication xlsx: is the 0.05 FP gate reachable against ES gold at all? | **done** (not_rescued; corrected FP 0.121, CI 0.084–0.153) |
| T1l | [STEPT1l-requeste-subtype-characterisation.md](plans/steps/STEPT1l-requeste-subtype-characterisation.md) | Subtypes under requeste+ (mirror STEPT1f) | **done** (PASS; referred 0.194 / granted_direct 0.709 / routing_unclear 0.050; length +93 words referred vs granted) |
| T1m | [STEPT1m-blueprint-promotion.md](plans/steps/STEPT1m-blueprint-promotion.md) | Requeste joins accepted core; 3-way composition-unknown re-run; promote if low-noise | **done** (PASS; undecided 0.475→0.140 on 1780; 3 openers promoted to `role: "blueprint"`) |
| T1n | [STEPT1n-missive-formula-type.md](plans/steps/STEPT1n-missive-formula-type.md) | Measured missive opener vs ES `missive` (recall / wording / FP / cloud) | **done** (A accepted; recall 0.887 PASS, FP 0.11 accepted — ontfangen+/ES boundary fuzziness per STEPT1e) |
| T1o | [STEPT1o-missive-blueprint-promotion.md](plans/steps/STEPT1o-missive-blueprint-promotion.md) | Missive joins accepted core; 4-way composition-unknown re-run; promote if low-noise | **done** (PASS; empty 0.140→0.122, `filler_star` 0.425→0.000 on 1780; 4 openers promoted to `role: "blueprint"`) |
| T1p | [STEPT1p-clause-chain-probe.md](plans/steps/STEPT1p-clause-chain-probe.md) | Clause chains vs coarse bags; appointment welkom/sessie decollapsed; collapse factor + order stability + independence gates | **done** (G1 FAIL / G2 PASS 1.0 — rigid order ⇒ chains ≡ bags here; second finding: `sessie` backbone + optional `welkom`, inverting T1a's welkom-led reading; 18/46 clause hits invisible to the type-level cut, unvalidated) |
| T1q | [STEPT1q-formula-retrieval.md](plans/steps/STEPT1q-formula-retrieval.md) | Substring / TF-IDF window / DAG arms on clean post-re-pin gold; does the bare substring still beat the model? | **done** (G1 PASS: substring loses on missive; requeste FP is a cut/bimodal-population artifact, cut 4.5/FP 0.18 accepted; G5 + span hand-read still owed) |
| T1r | [STEPT1r-requeste-low-band.md](plans/steps/STEPT1r-requeste-low-band.md) | Characterise requeste low-score band before L2; human naming call (no auto-mint) | **done** (split confirmed: `op_de_requeste` / `requeste_op_de`; letter parallel parked) |
| T1s | [STEPT1s-requeste-op-de-formula-type.md](plans/steps/STEPT1s-requeste-op-de-formula-type.md) | Mint + calibrate short opener `requeste_op_de` (`Op de Requeste`) vs head-filtered ES rekest | **done** (A; recall 1.0, FP 0.064 accepted, cross-fire 0.02, cut 4.5) |
| T1t | [STEPT1t-requeste-op-de-blueprint-promotion.md](plans/steps/STEPT1t-requeste-op-de-blueprint-promotion.md) | Short opener joins accepted core; 5-way composition-unknown re-run; promote if low-noise | **done** (PASS gates 2–3; empty unchanged 0.122; dual-opener cores 188/109/7; promoted) |
| T1u | [STEPT1u-empty-band-5core.md](plans/steps/STEPT1u-empty-band-5core.md) | Re-characterise empty under 5-core (n=342); name residual pockets vs STEPT1j | **done** (voordracht head; rapport + conclusie+handen named; opener treadmill declined) |
| T1v | [STEPT1v-formula-reduction-l2.md](plans/steps/STEPT1v-formula-reduction-l2.md) | Doc B L1→L2 soft optional ablation on `requeste_geleesen` (long-head) | **done** (inconclusive no-op; all configs identical) |
| T1v2 | [STEPT1v2-formula-reduction-hard-drop.md](plans/steps/STEPT1v2-formula-reduction-hard-drop.md) | Hard-drop each slot from cloud; recalibrate; name hinge vs scaffolding | **done** (Requeste = FP hinge; no recall hinge; leave-k skipped) |
| T1w | [STEPT1w-rapport-formula-type.md](plans/steps/STEPT1w-rapport-formula-type.md) | Measured rapport opener vs ES `rapport` (recall / wording / FP / cloud) | **done** (A; recall 0.895, FP 0.006) |
| T1x | [STEPT1x-rapport-blueprint-promotion.md](plans/steps/STEPT1x-rapport-blueprint-promotion.md) | Rapport joins accepted core; 6-way composition-unknown re-run; promote if low-noise | **done** (PASS; empty 0.122→0.107; promoted) |
| T1y | [STEPT1y-opener-candidates-driver.md](plans/steps/STEPT1y-opener-candidates-driver.md) | `opener_candidates` queue + measure→wire→propose-promote driver (human verdicts; evidence write-back) | **done** (queue seeded; driver gates PASS) |
| T1z | [STEPT1z-formula-sequence-matrix.md](plans/steps/STEPT1z-formula-sequence-matrix.md) | Row-stochastic P(next\|current) + harvest shortlist (1780) | **done** (P matrix + n companion; harvest nested-surface caveat) |
| T1aa | [STEPT1aa-phrases-5gram-profile.md](plans/steps/STEPT1aa-phrases-5gram-profile.md) | Stream 5-gram dump: Pass A freq gate + rare/protected sidecar | **done** (1780 profile on disk) |
| T1ab | [STEPT1ab-formula-family-fold.md](plans/steps/STEPT1ab-formula-family-fold.md) | Nest + variant fold → `formula_family_candidates` | **done** (1978 families / 1780) |
| T1ac | [STEPT1ac-sequence-matrix-family-impact.md](plans/steps/STEPT1ac-sequence-matrix-family-impact.md) | Canonical exemplars → skim + sequence-matrix impact vs STEPT1z | **done** (catalog soft 0.54; year matrix optional) |
| T1ad | [STEPT1ad-overlap-cue-fold.md](plans/steps/STEPT1ad-overlap-cue-fold.md) | Prove overlap-chain + cue + place + paradigm + cardinal corpus-test (fold untouched) | **done** (accepted) |
| T1ae | [STEPT1ae-overlap-cue-fold-wire.md](plans/steps/STEPT1ae-overlap-cue-fold-wire.md) | Wire prove helpers into fold (`--overlap`); skim cue/place columns | **done** (code; full `--overlap` user run) |
| T1af | [STEPT1af-overlap-first-type-from-place.md](plans/steps/STEPT1af-overlap-first-type-from-place.md) | Overlap→group→name-strip→type-from-place; drop gedelibereert cue; null wins | **done** (code; user `--overlap`) |
| T1ag | [STEPT1ag-residual-triviality-sweep.md](plans/steps/STEPT1ag-residual-triviality-sweep.md) | Triviality sieve + capped absorb/truncate review of thin families | **done** (code; user run) |
| T1aa–ag | — | 5-gram fold / overlap / residual ladder | **parked as archaeology** — not growth edge; see DECISIONS 2026-10-26 formula-in-effect ontology |
| T1ah | [STEPT1ah-hinge-archetype-seed.md](plans/steps/STEPT1ah-hinge-archetype-seed.md) | Seed hinge archetype ledger (scaffolding + blueprint L2 + pockets) | **done** (n=20; + decision polarity pockets) |
| T1ai | [STEPT1ai-hinge-witness-adjudicate.md](plans/steps/STEPT1ai-hinge-witness-adjudicate.md) | Witness adjudicate vs hinge archetypes (char TF-IDF near/mid/far) | **done** (1261; near 20 / mid 72 / far 1169) |
| T1aj | [STEPT1aj-hinge-witness-skim.md](plans/steps/STEPT1aj-hinge-witness-skim.md) | Near+mid skim xlsx + ingest (human_keep vocab; far parked) | **done (emit)**; human fill → ingest owed |
| T1ak | [STEPT1ak-emergent-medoid-cliff.md](plans/steps/STEPT1ak-emergent-medoid-cliff.md) | Dual-arm cliff-medoid POC (known missive / unknown voordracht) | **done** (fixture PASS; steer: known keep-1 / unknown 2 types) |
| T1al | [STEPT1al-bubble-up-widen.md](plans/steps/STEPT1al-bubble-up-widen.md) | Empty multi-pocket cliff-medoid + opener propose | **done** (fixture + year; no propose) |
| T1am | [STEPT1am-conclusie-slot-mask.md](plans/steps/STEPT1am-conclusie-slot-mask.md) | Conclusie `[slot]` mask → re-cliff → name | **done** (keep-1 freq 56; `conclusie_handen` named) |
| T1an | [STEPT1an-span-cover-iter0.md](plans/steps/STEPT1an-span-cover-iter0.md) | Baseline span-cover inventory (formula / slot / uncovered) | **done** (code+fixture; year baseline owed) |
| T1ao | [STEPT1ao-span-cover-plant-surfaces.md](plans/steps/STEPT1ao-span-cover-plant-surfaces.md) | Plant blueprint/named surfaces; uncovered = gaps | **done** (code+fixture+year; ΔU +0.052; party-van tails dominate U) |
| T1ap | [STEPT1ap-span-cover-iterate.md](plans/steps/STEPT1ap-span-cover-iterate.md) | List→fill auto-safe→re-candidate until stall/exhaust | **done** (year U 0.297→0.107; plant≺head U; stall n=14) |
| T1aq | [STEPT1aq-bake-span-cover-lefts.md](plans/steps/STEPT1aq-bake-span-cover-lefts.md) | Bake year van lefts + gehoort OCR into durable masks | **done** (BAKED_SLOT_LEFTS + rapport surfaces) |
| T1ar | [STEPT1ar-stall-queue-park.md](plans/steps/STEPT1ar-stall-queue-park.md) | Human stall-queue name/park on year 1780 | **done** (park all name heads; OCR aliases deferred) |
| T_decision_a | [STEPT_decision_a-decision-start-inventory.md](plans/steps/STEPT_decision_a-decision-start-inventory.md) | Decision-start cue locate + decide/null cliff inventory | **done** (fixture + year; steer keep-1/keep-1) |
| T_decision_b | [STEPT_decision_b-decision-start-measure.md](plans/steps/STEPT_decision_b-decision-start-measure.md) | Measure keep-1 chains vs formula_documents flags | **done** (1780 soft gates PASS) |
| T_decision_c | [STEPT_decision_c-mid-band-inventory.md](plans/steps/STEPT_decision_c-mid-band-inventory.md) | Mid-band cue-bounded bubble-up inventory (not typology) | **done** (steer: name `houdende`; resolutie/requeste-ref residual = compare later) |
| T_decision_d | [STEPT_decision_d-bake-houdende.md](plans/steps/STEPT_decision_d-bake-houdende.md) | Bake named mid carrier `houdende` | **done** (named in opener_candidates; BAKED_MID_CARRIERS) |
| T_decision_e | [STEPT_decision_e-after-decision-inventory.md](plans/steps/STEPT_decision_e-after-decision-inventory.md) | After-decision polarity inventory (dat / mits_deesen) | **done** (fixture+year; steer → left bake) |
| T_decision_f | [STEPT_decision_f-bake-spine-lefts.md](plans/steps/STEPT_decision_f-bake-spine-lefts.md) | Bake mid+after spine lefts; remask → re-cliff | **done** (fixture PASS; year remask owed) |
| T_decision_g | [STEPT_decision_g-spine-slot-soup.md](plans/steps/STEPT_decision_g-spine-slot-soup.md) | Frame lefts → slot-soup cliff (mid+after) | **done** (fixture+year PASS) |
| T_decision_h | [STEPT_decision_h-bake-after-slot-lefts.md](plans/steps/STEPT_decision_h-bake-after-slot-lefts.md) | Bake after slot lefts; remask → re-cliff | **done** (fixture+year PASS) |
| T_decision_i | [STEPT_decision_i-bake-dat-dispatch-lefts.md](plans/steps/STEPT_decision_i-bake-dat-dispatch-lefts.md) | Bake dat-dispatch + bare extras; remask → re-cliff | **done** (fixture+year PASS) |
| T_decision_j | [STEPT_decision_j-dat-parks-skim.md](plans/steps/STEPT_decision_j-dat-parks-skim.md) | Human skim dat_slot parks (xlsx) | **done** (reviewed; no bake) |
| T_decision_k | [STEPT_decision_k-mits-parks-skim.md](plans/steps/STEPT_decision_k-mits-parks-skim.md) | Human skim mits_deesen_slot parks (xlsx) | **done** (mix decision/sequel; no bake) |
| T_decision_l | [STEPT_decision_l-mits-role-skim.md](plans/steps/STEPT_decision_l-mits-role-skim.md) | Mits role skim: mechanism first; human labels | **done** (assignment=decision; versoeken defer; no bake) |
| T_graph_a | [STEPT_graph_a-hinge-matrix-dag.md](plans/steps/STEPT_graph_a-hinge-matrix-dag.md) | Peer lexicon → hinge+spine matrix → first DAGs + cover | **done** (fixture PASS; full 1780 n=2796, path-in-DAG 0.965) |
| T_graph_a2 | [STEPT_graph_a2-hinge-surface-fixes.md](plans/steps/STEPT_graph_a2-hinge-surface-fixes.md) | `Waar op` = shared lead-in (not a hinge); `na voorgaende deliberatie` = 2nd wording of `waar_op` (track marker); print capitals = layout only | **done** — lead-in edge 742→2 (1780); 1637 deliberation 759→1,316 (*nae voorgaende* main wording); caps hand≈0 / print ≥0.79; path-in-DAG up all years — [NOTES](docs/proofs/multi-template-registry/STEPT_graph_a2-hinge-surface-fixes.md) |
| T_graph_a3 | [STEPT_graph_a3-appointment-hinge.md](plans/steps/STEPT_graph_a3-appointment-hinge.md) | `welkom_sessie` = appointment: *sessie genomen* (1599–1795) main wording + welcome (c- and k-spellings, *verwillecompt → verwelkomt*) second wording; read c-only (706) and *plaets genomen* first | **done** (2026-12-03) |
| T_graph_a4 | [STEPT_graph_a4-refusal-hinge.md](plans/steps/STEPT_graph_a4-refusal-hinge.md) | `decision_negative` = refusal: *niet kan worden getreden* main wording + *afgewezen* (incl. print *afgeweezen*), *afgeslagen*, *van de hand gewe(e)sen* wordings; fold provisional `afgewezen` in. Refusal changes form, not frequency: own branch in 1637 (*nae voorgaende deliberatie affgeslagen*, 119), clause under *goedgevonden* from 1720 (*niet kan werden getreden … afgewesen*); 1750–80 print spelling unmatched (1780: 3 hits vs 27 *afgeweezen*, 25 *getreeden*). Classification `deny` 2–4% every period | not started |
| T_graph_b | [STEPT_graph_b-cross-year-hinge-cover.md](plans/steps/STEPT_graph_b-cross-year-hinge-cover.md) | Split pre-1705 cover loss on informative cover (ubiquitous hinges discounted): wording / spelling / HTR+region / other formula | not started |
| T_graph_n | guide to write (`plans/steps/STEPT_graph_n-named-template-candidates.md`) | Named-template candidates = recurring formula tracks — **scarce ≠ unimportant**: candidacy by recurrence across years (absolute n, informative hinges), not by share of a year; a track at ~1% a year can be thousands of resolutions over 1705–95 (appointments) (hinge routes, deliberation wording kept as marker), separate from T_graph_b. Skim sheet: one row per track, counts per year, 3–5 examples, blank `name` / `verdict` (human names; no mint). First tally (2026-12-02): *letter → reporting → no decision* 5–32%, *(letter →) whereupon → agreed* 5–14% (+ *in handen* / *granted* tails = variants?), *Op de Requeste → na voorgaende → agreed* 3–4% print only; read *granted → whereupon → agreed* (4–5% 1750–80: request wording?). **Appointments** as a track too: `welkom_sessie` (*verwelkomt*, newly appointed member; surface misses half the corpus: in `aanstelling_tfidf_harvest` (692k resolutions) welcome forms occur in 3,462 resolutions, from the 1690s (not 1731); *verwellekomt* dominates 1690–1740 and gives way to *verwelkomt* 1730–1760 (a spelling regularisation trace); verb forms: verwelkomt 1,786, verwellekomt 1,205, verwellekomen 212, verwelkomen 153, verwelkoomen 62, verwellekoomen 19, + OCR tail; STEPT1a's "no welkom wording pre-1731" was a `welkom`-substring artefact); the appointment backbone is *sessie genomen / genoomen* (3,632 resolutions, 1599–1795, every decade; + *plaets(e) / plaats genomen*, *ingenomen*, *bekleed*), which our `welkom_sessie` hinge does not match at all (surface = `verwelkomt` only). Welcome is **not** new in the 1690s: before that it is spelled with *c* — *verwillecompt* 227 (from 1587), *verwillecomt* 214, *verwellecomt* 161, *verwillecomen* 146, *verwillecommen* 103, *verwellecompt* 89, … (~1,200 resolutions 1580s–1690s, gone after 1700). Spelling chain: *verwillecompt* → *verwellecomt* → *verwellekomt* (1690–1740) → *verwelkomt* (1730+). 706 c-form resolutions have neither a k-form nor *sessie genomen* (envoys? read before adding). With k-forms: 2,748 of 3,423 welcome resolutions also have *sessie genomen*. Appointment track ≈ 4,400+ resolutions (k-welcome or sessie; c-forms on top): candidate fix = `sessie genomen` as main wording of `welkom_sessie`, welcome forms (c- and k-spellings) as second wording (as `waar_op`) + spine `eligeeren` / `committeeren`; pre-1731 wording from STEPT1a (`formula_type_appointment`) and R1 gold (`aanstelling_selected`, `aanstelling_tfidf_harvest`) | not started |

## Data paths

Logical names live in [`data_manifest.toml`](data_manifest.toml). Verify with `uv run python -m data_io.check`. Register **before** code references them. Track R machine paths (2TB parquet, rc5 xlsx) go in gitignored `data_manifest.local.toml`.

| Logical name | Phase | Notes |
|--------------|-------|-------|
| `resolutions_flat` | frozen | Shared REPUBLIC parquet; one row per resolution; path override in local.toml |
| `delegates_resolutie_refs` | frozen | rc5 xlsx gold (`resolutie_refs` URNs); path override in local.toml |
| `delegates_unique_1705_1795` | frozen | Unique delegates + OCR `patterns` for naming harvest hits; local.toml |
| `attendance_long_1705_1795` | frozen | Attendance-long rc6 (d/m/j per sitting); date constraints for matching |
| `aanstelling_gold_relocations` | explore | 18 drifted URNs mapped to nearby `resolutions_flat` ids; still positives |
| `aanstelling_labelled` | frozen | Gold texts + 10× overig sample (one row per resolution); STEPR1 |
| `aanstelling_tfidf_holdout` | frozen | 20% stratified test rows + TF-IDF+LR scores; STEPR2 |
| `aanstelling_tfidf_metrics` | semi | Holdout recall / precision / F1 and frozen settings; STEPR2 |
| `aanstelling_tfidf_harvest_poc` | explore | One-year remainder scores + buckets; STEPR3 POC |
| `aanstelling_tfidf_harvest_poc_metrics` | semi | Harvest-cut holdout metrics + remainder-year counts; STEPR3 POC |
| `aanstelling_tfidf_harvest` | frozen | Full unlabelled remainder high / grey / low; STEPR3 |
| `aanstelling_retrieval_xlsx` | explore | Human Excel: gold + ingest + review + ES + shape + unique-pattern delegate matches |
| `aanstelling_review_labels` | semi | keep/drop labels (human + rule) for suspect sheets |
| `aanstelling_selected` | semi | Final R1 vergadering-aanstelling id list + rough names |
| `aanstelling_pre1705_gold_review_xlsx` | explore | Early pre-1705 rows to score for new gold (`to_score` sheet) |
| `missive_receipt_seeds` | explore | Hand seed texts for L1 (*geen resolutie* missive receipts) |
| `missive_receipt_labelled` | frozen | Cue both-hits + seeds + 10× overig; STEPL1 |
| `missive_receipt_tfidf_holdout` | frozen | STEPL2 20% holdout scores |
| `missive_receipt_tfidf_metrics` | semi | STEPL2 recall / precision / F1 + settings |
| `formula_templates` | explore | Multi-template registry stub (framing / doc_flag / appointment / residual) |
| `formula_type_composition_graph_metrics` | semi | STEPT1d: co-presence graph + shape (1780 or period matrix) |
| `formula_type_composition_graph_scores` | explore | STEPT1d: per-id bags ordered by mid_norm |
| `ontfangen_partition_metrics` | semi | STEPT1e: ontfangen± ES mix + flags + known sets |
| `ontfangen_partition_scores` | explore | STEPT1e: per-id partition tags + ES type |
| `missive_subtype_metrics` | semi | STEPT1f: missive subtype characterisation (info vs decisionful) |
| `missive_subtype_scores` | explore | STEPT1f: per-id subtype + n_words |
| `residual_structure_metrics` | semi | STEPT1g: residual pockets + combo catalogue + bags |
| `residual_structure_scores` | explore | STEPT1g: per-id residual + pockets |
| `residual_structure_sample` | explore | STEPT1g: stratified text sample for NOTES |
| `resolution_unknown_metrics` | semi | STEPT1h: unknown-likeliness band + cover hits |
| `resolution_unknown_scores` | explore | STEPT1h: per-id cover + unknown_score |
| `resolution_unknown_sample` | explore | STEPT1h: high-unknown text sample (truncated) |
| `composition_unknown_metrics` | semi | STEPT1i: proto-blueprints + motif fracs + fingerprint summary |
| `composition_unknown_scores` | explore | STEPT1i: per-id bag/core/motif (+ fp fields) |
| `composition_unknown_sample` | explore | STEPT1i: undecided stratified sample (truncated) |
| `empty_band_metrics` | semi | STEPT1j: empty type/length/flags + fp_cut sweep |
| `empty_band_scores` | explore | STEPT1j: per-id empty characterisation (+ fp cluster) |
| `empty_band_sample` | explore | STEPT1j: stratified empty text sample (truncated) |
| `empty_band_retrieval_metrics` | semi | STEPT1j2: empty R1/L1 P-bands × ES type |
| `empty_band_retrieval_scores` | explore | STEPT1j2: per-id empty R1/L1 proba+bucket |
| `rekest_es_gold` | explore | STEPT1k: ES rekest ids + flat text |
| `formula_type_requeste_metrics` | semi | STEPT1k: requeste opener recall / FP / cloud |
| `formula_type_requeste_scores` | explore | STEPT1k: per-id align scores |
| `requeste_fp_review_xlsx` | explore | STEPT1k2: hand-read workbook (30 FP + 6 calibration) |
| `requeste_fp_review_meta` | semi | STEPT1k2: build stats for the review workbook |
| `requeste_fp_verdicts` | semi | STEPT1k2: ingested verdicts + corrected-FP-rate summary |
| `requeste_subtype_metrics` | semi | STEPT1l: requeste+ routing subtype characterisation |
| `requeste_low_band_profile_metrics` | semi | STEPT1r part A: requeste DAG score-band × subtype/flags/decade (no flat text) |
| `formula_type_requeste_op_de_metrics` | semi | STEPT1s: short opener recall / FP / cloud |
| `formula_type_requeste_op_de_scores` | explore | STEPT1s: per-id align scores |
| `formula_reduction_l2_metrics` | semi | STEPT1v: L1→L2 soft optional ablation on requeste_geleesen |
| `formula_reduction_l2_scores` | explore | STEPT1v: per-id × config scores |
| `formula_reduction_hard_drop_metrics` | semi | STEPT1v2: L1→L2 hard-drop on requeste_geleesen |
| `formula_reduction_hard_drop_scores` | explore | STEPT1v2: per-id × config hard-drop scores |
| `rapport_es_gold` | explore | STEPT1w: ES rapport ids + flat text |
| `formula_type_rapport_metrics` | semi | STEPT1w: rapport opener recall / FP / cloud |
| `formula_type_rapport_scores` | explore | STEPT1w: per-id align scores |
| `opener_candidates` | explore | STEPT1y: human-judged opener queue (status + evidence write-back) |
| `formula_sequence_matrix` | semi | STEPT1z: edges with p_adjacent (primary) + n |
| `formula_sequence_matrix_metrics` | semi | STEPT1z: summary + wide P/N |
| `formula_sequence_harvest` | explore | STEPT1z: scheme + pocket harvest shortlist |
| `formula_sequence_examples` | explore | STEPT1z2: archetypal truncated snippets per node/edge |
| `phrases_5gram_18th` | frozen | 5-gram occurrence dump; path in local.toml (stream only) |
| `phrases_5gram_high_freq` / `_rare_sidecar` / `_profile_metrics` | explore/semi | STEPT1aa Pass A + sidecar |
| `phrases_5gram_overlap` | frozen | STEPT1ad: adjacent overlap edges (~7M); stream only; path in local.toml |
| `overlap_cue_prove_phrases` / `_edges` | explore | STEPT1ad fixture for prove scenarios |
| `formula_family_candidates` / `_metrics` | explore/semi | STEPT1ab folded families |
| `formula_family_residual_metrics` / `_trivial` / `_review` | semi/explore | STEPT1ag trivial park + capped review |
| `formula_hinge_candidates` / `_metrics` | explore/semi | STEPT1ah hinge archetype ledger (seed) |
| `formula_hinge_witness_adjudication` / `_metrics` | explore/semi | STEPT1ai soft membership near/mid/far vs hinges |
| `formula_hinge_witness_skim_xlsx` / `_verdicts` / `_skim_metrics` | explore/semi | STEPT1aj near+mid human skim + ingest |
| `emergent_formula_medoids` / `_metrics` | explore/semi | STEPT1ak/al cliff-medoid rows + metrics (dual-arm or empty multi-pocket; human_steer blank) |
| `span_cover_scores` / `_metrics` / `_uncovered_sample` | explore/semi | STEPT1ao plant labels + head_* side by side; dual metrics rows; plant uncovered sample |
| `decision_start_medoids` / `_metrics` | explore/semi | STEPT_decision_a decide/null cliff medoids + metrics (human_steer blank) |
| `decision_start_measure_scores` / `_metrics` | explore/semi | STEPT_decision_b chain/transition vs flags |
| `mid_band_medoids` / `_metrics` / `_skim_xlsx` | explore/semi | STEPT_decision_c mid-band cliff + **human skim xlsx** (jsonl = machine-only) |
| `after_decision_medoids` / `_metrics` / `_skim_xlsx` | explore/semi | STEPT_decision_e after-decision cliff (dat / mits_deesen) + **human skim xlsx** |
| `spine_slot_medoids` / `_metrics` / `spine_left_candidates` | explore/semi | STEPT_decision_g slot-soup medoids + proposed lefts |
| `spine_dat_parks_skim_xlsx` | explore | STEPT_decision_j dat_slot park skim (**human xlsx**; jsonl = machine-only) |
| `spine_mits_parks_skim_xlsx` | explore | STEPT_decision_k mits_deesen_slot park skim (**human xlsx**) |
| `spine_mits_role_skim_xlsx` | explore | STEPT_decision_l mits role skim (**human xlsx**; `human_role` blank) |
| `classification_formula_nodes` | explore | STEPT_graph_a: republic-classification FormulaNode v2 peer phrases (mapped hinge_ids; no auto-mint) |
| `formula_hinge_sequence_matrix` / `_metrics` / `_nodes` / `_scores` / `_dag` / `_cover` | explore/semi | STEPT_graph_a: hinge+spine P matrix + first DAG + cover |
| `formula_hinge_sequence_xlsx` / `_gap_xlsx` | explore | STEPT_graph_a: human matrix/DAG workbook + gap sample |
| `formula_sequence_matrix_xlsx` | explore | STEPT1z/z2: human Excel (P + examples sheets) |
| `requeste_subtype_scores` | semi | STEPT1l: per-id requeste+ routing subtype + flags |
| `clause_chain_metrics` | semi | STEPT1p: clause-chain vs bag (collapse, order stability, decollapse) |
| `clause_chain_scores` | explore | STEPT1p: per-id ordered clause chain + bag |
| `missive_es_gold` | explore | STEPT1n: ES missive ids + flat text |
| `formula_type_missive_metrics` | semi | STEPT1n: missive opener recall / FP / cloud |
| `formula_type_missive_scores` | explore | STEPT1n: per-id align scores |
| `org_annotations` | frozen | republic_ner ORG NER mentions (`tag_text`+`inv`); path in local.toml → 2TB |
| `org_entities` | frozen | Canonical ORG ids/names; path in local.toml → republic_ner data.bak |
| `inventory_metadata` | frozen | inventory_num → year_start/year_end; local.toml → republic_ner data.bak |
| `institution_patterns_seeds` | explore | Hand fixture seeds (CI + optional merge into harvest) |
| `institution_patterns` | explore | Period-/inventory-keyed surfaces; scratch harvest from ORG annotations |
| `institution_patterns_metrics` | semi | Harvest summary counts |
| `formula_boundary_cases` | explore | Tiny span-gold OCR windows for S1 STEPS0 benchmark |
| `formula_boundary_benchmark_metrics` | semi | IoU / boundary delta / latency per method (STEPS0) |
| `formula_tfidf_windows` | explore | STEPS1 candidate windows (cosine vs opening template) |
| `formula_tfidf_window_metrics` | semi | STEPS1 threshold notes + score distribution |
| `formula_slot_cloud` | semi | STEPS2 frequency-weighted slot-cloud (`opening_requeste_18c`) |
| `formula_slot_cloud_metrics` | semi | STEPS2 bootstrap notes (accept / optional-skip hypotheses) |
| `formula_boundary_spans` | semi | STEPS3 SW/DAG token spans on STEPS1 windows |
| `formula_boundary_span_metrics` | semi | STEPS3 latency / score / cloud↔DAG agreement notes |
| `formula_documents` | frozen | republic_clean `documents.parquet`: formula-type flags per doc_id (1705–1796); path in `local.toml` |
| `sample_resolutions` | explore | Offline sample JSONL with section/offsets; warm; formula STEP2 |
| `s4_opening_phrase_candidates` | explore | Trimmed S4 fixture; optional local.toml → full 271-candidate file |
| `formula_candidates` (name TBD in STEP3) | semi | FormulaSearch output via `save_semi_structured` |

## Outputs

| Artifact | Logical name | Path (via manifest) |
|----------|--------------|---------------------|
| Shared corpus | `resolutions_flat` | warm parquet via local.toml (do not copy) |
| Aanstelling gold | `delegates_resolutie_refs` | hot xlsx via local.toml |
| Relocated gold URNs | `aanstelling_gold_relocations` | `tests/fixtures/aanstelling_gold_relocations.jsonl` |
| Labelled aanstelling table | `aanstelling_labelled` | scratch `aanstelling_labelled.parquet` via `save_parquet` |
| TF-IDF holdout scores | `aanstelling_tfidf_holdout` | scratch `aanstelling_tfidf_holdout.parquet` via `save_parquet` |
| TF-IDF holdout metrics | `aanstelling_tfidf_metrics` | scratch `aanstelling_tfidf_metrics.jsonl` via `save_semi_structured` |
| Harvest POC remainder | `aanstelling_tfidf_harvest_poc` | scratch parquet via `save_parquet` |
| Harvest POC metrics | `aanstelling_tfidf_harvest_poc_metrics` | scratch JSONL via `save_semi_structured` |
| Harvest remainder | `aanstelling_tfidf_harvest` | scratch parquet via `save_parquet` |
| Human Excel export | `aanstelling_retrieval_xlsx` | scratch `aanstelling_retrieval.xlsx` |
| R1 selected list | `aanstelling_selected` | scratch parquet |
| R1 results writeup | — | [`docs/r1-aanstelling-results.md`](docs/r1-aanstelling-results.md) |
| Missive labelled table | `missive_receipt_labelled` | scratch parquet |
| Missive TF-IDF holdout | `missive_receipt_tfidf_holdout` | scratch parquet |
| Missive TF-IDF metrics | `missive_receipt_tfidf_metrics` | scratch JSONL |
| Formula template registry | `formula_templates` | `tests/fixtures/formula_templates.jsonl` |
| Institution pattern seeds | `institution_patterns_seeds` | `tests/fixtures/institution_patterns.jsonl` |
| Institution patterns (harvest) | `institution_patterns` | scratch JSONL via `save_semi_structured` |
| Institution harvest metrics | `institution_patterns_metrics` | scratch JSONL via `save_semi_structured` |
| Boundary span fixtures | `formula_boundary_cases` | `tests/fixtures/formula_boundary_cases.jsonl` |
| Boundary benchmark metrics | `formula_boundary_benchmark_metrics` | scratch JSONL via `save_semi_structured` |
| TF-IDF candidate windows | `formula_tfidf_windows` | scratch JSONL via `save_semi_structured` |
| TF-IDF window metrics | `formula_tfidf_window_metrics` | scratch JSONL via `save_semi_structured` |
| Slot-cloud (18c opening) | `formula_slot_cloud` | scratch JSONL via `save_semi_structured` |
| Slot-cloud metrics | `formula_slot_cloud_metrics` | scratch JSONL via `save_semi_structured` |
| Boundary spans (SW/DAG) | `formula_boundary_spans` | scratch JSONL via `save_semi_structured` |
| Boundary span metrics | `formula_boundary_span_metrics` | scratch JSONL via `save_semi_structured` |
| Advies ES gold | `advies_es_gold` | scratch JSONL (`--refresh-gold`) |
| Advies type metrics / scores | `formula_type_advies_metrics` / `_scores` | scratch JSONL |
| Rekest ES gold | `rekest_es_gold` | scratch JSONL (`--refresh-gold`) |
| Requeste type metrics / scores | `formula_type_requeste_metrics` / `_scores` | scratch JSONL |
| Missive ES gold | `missive_es_gold` | scratch JSONL (`--refresh-gold`) |
| Missive type metrics / scores | `formula_type_missive_metrics` / `_scores` | scratch JSONL |
| Formula documents matrix | `formula_documents` | `republic_clean/.../documents.parquet` via `local.toml` |
| Sample corpus | `sample_resolutions` | `data/warm/datasets/corpus/sample_resolutions.jsonl` |
| S4 seed fixture | `s4_opening_phrase_candidates` | `data/warm/datasets/seeds/s4_opening_phrase_candidates.jsonl` |
| Formula candidates | (register in STEP3) | scratch-tier JSONL + provenance sidecars |
