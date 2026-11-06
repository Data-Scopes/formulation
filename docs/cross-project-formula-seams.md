# Cross-project formula seams (Data-Scopes)

Sister projects share the States-General resolutions corpus but **different research objects**. This note locks synergy, polarity, and where form lists live today. Decisions: [`DECISIONS.md`](DECISIONS.md) 2026-10-27 (bubble-up; form/content polarity). Ontology: [`formula-conceptual-overview.md`](formula-conceptual-overview.md).

Local checkouts (typical):

| Project | Path | GitHub |
|---------|------|--------|
| **formulation** (this repo) | `~/develop/formulation` | [Data-Scopes/formulation](https://github.com/Data-Scopes/formulation) |
| **republic-classification** | `~/develop/republic-classification` | [Data-Scopes/republic-classification](https://github.com/Data-Scopes/republic-classification) |
| **archival-structures** | `~/develop/archival-structures` | [Data-Scopes/archival-structures](https://github.com/Data-Scopes/archival-structures) |
| **republic_ner_matching** | `~/develop/republic_ner_matching` | (local / Origin as configured) |

AS already has a one-way bridge: `archival-structures/docs/from-republic.md` (from classification/republic). Reciprocal bridge: `republic-classification/docs/from-formulation.md` (2026-10-27).

---

## 1. Who owns what

| Project | Unit | Job |
|---------|------|-----|
| **archival-structures** | scan → page → session | Layout / document boundaries |
| **republic_ner_matching** | entities + session/paragraph axis | NER match; place resolutions in sessions |
| **republic-classification** | resolution text | Mine decision formulas; procedure/topic classify |
| **formulation** | formula spans / types | What a formula *is*; spine = decision start → mid → after (STEPT_decision_a); bubble-up catalogue; span tools |

Do **not** merge tracks into one mega-pipeline.

---

## 2. Form vs content polarity (locked)

| Track | Form | Content |
|-------|------|---------|
| **Formulation / classification formula work** | Recurrent procedural **surfaces** (hinges, openers, decide/refer phrases) | **Composition DAG** — how those forms package a resolution’s procedure |
| **NER** | Seams/phrases as cut cues | **Entities and placement** (opposite polarity) |
| **Track S (formulation)** | SW / alignment DAG = **span-finding over form** | Not the composition DAG |

**Synergy = shared form lexicon + optional span refine.** Not one DAG shared across NER and formula typology.

Composition-DAG / EM → `[SLOT]` → Viterbi formula-DAG stays **parked in NER** (wrong objective). Full composition-DAG in formulation waits on the cliff-medoid POC steer ([`plans/deferred/T1-emergent-medoid-cliff-prove.md`](../plans/deferred/T1-emergent-medoid-cliff-prove.md)).

---

## 3. Where the form lexicon is (today: scattered)

There is **no single cross-repo form lexicon** yet. That remains the open contract. Current inventories:

### formulation

| Artifact | Location |
|----------|----------|
| Measured blueprints + framing templates | `tests/fixtures/formula_templates.jsonl` → manifest `formula_templates` |
| Hinge seed (comparison anchors, not normative catalogue) | `tests/fixtures/formula_hinge_candidates.jsonl` → `formula_hinge_candidates` |
| Opener measure/wire queue | `opener_candidates` (+ fixture) |
| S4 opening n-gram candidates | `s4_opening_phrase_candidates` |
| Institution / college surfaces | `institution_patterns` / `institution_patterns_seeds` |
| Decision-polarity / referral **cues** (null canonic until named) | DECISIONS 2026-10-26 surface cues + hinge pocket `human_note`s: `afgewezen`; approve→`Naar Y gestuurt voor advies` (Y often Raad van State / commissie `om te … examineren`); `afgehandeld te worden`; `resolutie commissoriaal`; `hebben … geexamineerd`; `op advies van`; exposition may **cite** these and earlier resoluties (composition, not a second decide hinge) |

### republic_ner_matching

| Artifact | Manifest logical name |
|----------|------------------------|
| Baseline resolution openings | `positive_resolution_openings` |
| Cliff-sieved emergent medoids | `emergent_formula_medoids` (additive into `load_opening_phrases` with openings; do not re-sieve the union) |
| Seam prove metrics | `emergent_formula_seam_proof` |

### republic-classification

| Artifact | Location |
|----------|----------|
| Locked hinge→branch→clause tree | Hard-coded `FormulaNode` phrases/variants in `scripts/vocab_building/run_formula_pipeline.py` |
| **Peer fixture in formulation** | `classification_formula_nodes` ← `tests/fixtures/classification_formula_nodes.jsonl` (STEPT_graph_a; mapped hinge_ids; no auto-mint) |
| Quarry / do-not-lift | [`docs/from-republic-classification.md`](from-republic-classification.md) |
| Match table (when staged) | `formula_pipeline_matches*.parquet` under shared `republic/output/` (not always in the thin checkout) |
| Successor-variety trees | `scripts/vocab_building/successor_variety.py` + SV JSON under `output/` when present |

### archival-structures

No lexical form lexicon. Consumes formula **offsets as boundary features** (suggested in `docs/from-republic.md`). “Opening” in AS usually means **two-page book opening**, not formula opener.

---

## 4. Highest-ROI synergy

**Triangle:** formulation ↔ republic-classification ↔ republic_ner on **phrase/seam inventory + cliff/relative-gap sieve**.

**AS** = consumer of that inventory for SG boundary features, not co-author of typology.

| Shared good | Owner / note |
|-------------|--------------|
| Versioned form phrase list (openings + decide + referral) | **Missing** — mint later; until then treat lists above as peers |
| Relative-gap / cliff sieve | Proven in NER (e.g. 10/23 medoids); formulation limited POC owns the *method* for typology; NER keeps additive seams only |
| Char OCR tolerance (`char_wb`, fuzzy variants) | Share settings; don’t each reinvent |
| Metadata hygiene | `proposition_type` / ES labels = **silver**; session-date corrections + exclusions (classification → AS already); formulation ES re-pin story belongs in the same “don’t trust ES type as gold” note |
| SW / slot-cloud / alignment DAG | Formulation Track S / STEPT1q: fuzzy (classification) as **candidate generator**, SW/DAG as optional **span adjudicator** (start: goedgevonden / missive / requeste) — improves FP vs substring without replacing the fuzzy tree |
| Successor variety | Classification library for contiguous branch/clause boundaries; optional check on medoid windows |
| rep5 / print–hand confound | Classification Phase 2.6/2.8 metrics when comparing formulaicity over time |
| Polarity / referral cues | Formulation → classification outcome/Tier A nodes; NER only if a string helps **cuts** |

---

## 5. What each project should take from formulation

### → republic-classification (high)

- `Op de Requeste` vs long `Requeste` (bimodal openers)
- Omit standalone `gedelibereert` as a *catalogue type* (scaffolding/composition; their tree may still use it as a search hinge)
- Decision polarity / referral cue list (§3)
- ES / `proposition_type` fragility (re-pin, misjoin) before more Formulary Bench against ES types
- STEPT1q: substring can lose to span/DAG on clean missive gold
- Bubble-up + cliff sieve as discovery control (vs fixed shingle clusters — SV already replaced contaminated shingles there)
- Measured A openers (missive, advies, rapport, requeste±) as **comparison**, not replacements
- Optional SW/DAG span refine after fuzzy hits

### → republic_ner_matching (medium, seams only)

- Cliff sieve + scoped formula-ish windows (already partially landed)
- Do **not** grow composition-DAG / formula typology here
- Formulation openers as additive seam candidates when useful
- Matching-only stay out of formulation critical path: PINNED_TO, concordance place, underparse axis apply

### → archival-structures (low)

- Already has `from-republic.md`
- Don’t treat `proposition_type` as layout/session ground truth
- Opening/decision formula offsets remain cheap SG preset features; formulation inventory can enrich that list later

---

## 6. What to avoid

| Temptation | Why not |
|------------|---------|
| Port composition formula-DAG into NER | Wrong polarity / objective |
| AS owns formula types | Layout ≠ discourse formula |
| Formulation consumes underparse / PINNED_TO gold as types | Different axis |
| Fixed 6-gram `cluster_shingles` as typology | Known contamination in classification; SV is the fix |
| Equating “cluster” / fold family with formula type | Harvest = witness |
| One mega-repo | Different release and eval cycles |
| Hand hinge ledger as normative catalogue | Comparison anchors only (bubble-up growth edge) |

---

## 7. Formulation growth edge (reminder)

- **Spine:** decision start → mid (opening→decision) → after decision ([STEPT_decision_a](../plans/steps/STEPT_decision_a-decision-start-inventory.md) … [STEPT_decision_e](../plans/steps/STEPT_decision_e-after-decision-inventory.md)).
- **Discovery:** cue-scoped windows → `char_wb` TF-IDF → cluster → medoids → **cliff sieve** → human steer (same machine as [STEPT1ak POC](../plans/deferred/T1-emergent-medoid-cliff-prove.md)).
- **While discovering:** act as if prior phrase typology / blueprints / opener catalogue **do not exist**. Only windows + combination mass + name. Prior list = **compare later** (DECISIONS 2026-10-27).
- **What before how:** lock the cue/formula *role* first; only then harden locators for HTR/earlier periods. Without a locked *what*, better finders just retrieve noise more cleverly (DECISIONS 2026-10-28).
- **No auto-promote** to blueprints.
- Catalogue-size band (~15–30 hinges / ~25–50 named) remains a sanity check **after** emergence.

---

## 8. Open follow-ups

1. Versioned shared form-lexicon schema + owner (who mints, who sieves, who consumes) — **parked** (user chose A = bubble-up widen first).
2. ~~`docs/from-formulation.md` in republic-classification~~ — **done** 2026-10-27.
3. Optional one-paragraph AS addendum on ES-type fragility.
4. ~~Limited cliff-medoid POC~~ — **STEPT1ak done** (fixture + year smoke; auto keep-1; slot cutoff; EM/DAG parked).
5. ~~Bubble-up widen~~ — **STEPT1al done** (fixture multi-pocket; year + human name owed).
