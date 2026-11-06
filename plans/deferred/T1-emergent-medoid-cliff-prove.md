# T1 — Emergent medoid + relative-gap cliff (limited POC)

**Status:** **STEPT1ak–ar done** (bake + stall park; name queue waits multi-year). Full EM/DAG still parked.  
**Step guides:** [`STEPT1ak`](../steps/STEPT1ak-emergent-medoid-cliff.md) · [`STEPT1al`](../steps/STEPT1al-bubble-up-widen.md) · [`STEPT1am`](../steps/STEPT1am-conclusie-slot-mask.md) · [`STEPT1an`](../steps/STEPT1an-span-cover-iter0.md) · [`STEPT1ao`](../steps/STEPT1ao-span-cover-plant-surfaces.md)  
**NOTES:** [`STEPT1ak`](../../docs/proofs/multi-template-registry/STEPT1ak-emergent-medoid-cliff.md) · [`STEPT1al`](../../docs/proofs/multi-template-registry/STEPT1al-bubble-up-widen.md) · [`STEPT1am`](../../docs/proofs/multi-template-registry/STEPT1am-conclusie-slot-mask.md) · [`STEPT1an`](../../docs/proofs/multi-template-registry/STEPT1an-span-cover-iter0.md) · [`STEPT1ao`](../../docs/proofs/multi-template-registry/STEPT1ao-span-cover-plant-surfaces.md)  
**Source:** `republic_ner_matching` detour residue + 2026-10-27 bubble-up decision.  
**Decision:** [`docs/DECISIONS.md`](../../docs/DECISIONS.md) 2026-10-27 growth edge = bubble-up.

## Goal (POC)

Show a **small** emergent medoid set from scoped formula-ish windows + `char_wb` TF-IDF clustering + **cliff/relative-gap** freq sieve — enough for the human to steer merge/split/scope — **without** minting blueprints or building a transition DAG.

Hand hinge catalogue = **later comparison only** (optional overlap table), not the scoring target.

## Dual arm (required)

Same pipeline twice on **capped 1780 opening windows** — not one mixed soup:

| Arm | Population (scoped) | What the POC must show |
|-----|---------------------|------------------------|
| **Known** | Openings that already fire an accepted blueprint (default: `missive_ontfangen`; alt: `requeste_geleesen`) | Cliff recovers a **small** medoid set that a human can recognise as that formula (variants merge; no auto-promote) |
| **Unknown** | Openings from the **empty / composition-unknown** band (default head: STEPT1u **voordracht** pocket; no canonic) | Cliff surfaces medoids worth naming or rejecting — discovery, not recovery |

Steer call is per arm (keep / merge / split / park). Known arm is a method sanity check; unknown arm is the growth-edge test. Do **not** score unknown medoids against the hinge ledger.

## POC scope (keep small)

- Population: dual-arm openings above (capped 1780 onset) — **not** full HTR 5-gram dump.
- Cluster → medoid labels; print ranked freq + proposed cliff cut **per arm**.
- Output: provenanced medoid list + metrics JSONL (arm tag); optional skim xlsx (blank human fields).
- Optional one-pager: known-arm overlap vs blueprint surfaces / hinge seeds (comparison only).

## Sister-project reuse (comparison / libraries — not growth edge)

From [republic-classification scan](cf7dadc8-6785-4ca6-bc03-13599c861694) (checkout is code/docs; heavy artifacts under shared `republic/output/`):

| Asset | Use in POC |
|-------|------------|
| `scripts/vocab_building/successor_variety.py` | Optional contiguous-boundary check on medoid windows |
| Locked tree in `run_formula_pipeline.py` + reports 12 / 15 / 16 | **Later comparison** catalogue, not scoring target |
| Phase 2.6 **rep5** metrics | Optional formulaicity confound (print/hand) |
| `tier_a_screening.py` length-bimodality | QA hint if a medoid looks prefix-contaminated |

Do **not** reuse fixed 6-gram `cluster_shingles` as typology (known contamination; SV replaced it).

## Out of POC

- EM refinement loop, transition matrix, `[SLOT]`, Viterbi formula-DAG
- Auto-mint to `formula_templates` / hinge ledger
- Port of matching underparse cutter / PINNED_TO

## Done when

Fixture or small real run + NOTES with cliff cut + medoid sample; human steer call recorded; `data_io.check` clean.

## Do not

- Treat STEPT1ah–aj seeds **or** classification fuzzy tree as ground truth types
- Reopen STEPT1aa–ag fold as typology growth without cliff sieve
