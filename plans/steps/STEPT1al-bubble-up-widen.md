# STEPT1al — Bubble-up widen (empty multi-pocket → inventory → opener propose)

**Goal:** Widen STEPT1ak’s dual-arm POC to **separate soups per STEPT1u residual pocket** on 1780 empty-band openings: `char_wb` → cluster → medoids → relative-gap cliff (locked settings) → durable inventory → optional propose into `opener_candidates` as `status=pocket`. Human names later. No EM, no composition-DAG, no auto-mint.
**Done when:** multi-pocket fixture gates green; NOTES with per-pocket cliff + kept samples; propose path refuses overwrite of blueprints; `data_io.check` clean; `PLAN.md` + T1 milestone updated.
**Prior:** [`STEPT1ak-emergent-medoid-cliff.md`](STEPT1ak-emergent-medoid-cliff.md) (method + auto keep-1 + slot cutoff locked).

## Constraint (locked)

- **Separate soups** per pocket — not one mixed empty cluster.
- Cliff / vectorizer / slot mask = STEPT1ak (thr 0.45, min_rel_gap 0.50, formula_tokens 6, `[slot]` on cluster keys). Auto **keep-1** is the operating sieve (year smoke accepted).
- Pockets: **`voordracht`**, **`conclusie`**, **`residual`** (empty openings that are not those cues and not known blueprint openers).
- `human_steer` / `human_note` stay blank until human fill.
- Propose → `opener_candidates` only as **new `pocket` rows** (canonic null). Do **not** overwrite blueprints / accepted_a / measured. Do **not** write `formula_templates` or hinge ledger.
- Hand hinge / STEPT1aj skim = later comparison only.

## You do

```bash
uv run pytest tests/test_bubble_up_widen.py tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_bubble_up_widen.py --fixture-only
uv run python -m data_io.check
# year run (user; needs composition_unknown_scores empty + resolutions_flat):
# uv run python scripts/prove_bubble_up_widen.py --year 1780
# optional propose kept → opener_candidates pockets (no canonic):
# uv run python scripts/prove_bubble_up_widen.py --year 1780 --propose-openers
```

Fill: [`docs/proofs/multi-template-registry/STEPT1al-bubble-up-widen.md`](../../docs/proofs/multi-template-registry/STEPT1al-bubble-up-widen.md).

## Eval gates (NOTES)

1. Fixture: each pocket non-empty; arms/pockets separate; no auto-steer; ≥1 kept medoid with `cluster_size≥2` on voordracht.
2. Conclusie pocket top kept looks conclusie / handen-ish.
3. Residual does not absorb missive/requeste/rapport blueprint cues as its top kept (sanity).
4. Propose path: only `status=pocket` rows added; existing blueprint ids unchanged.
5. Year run (user): same shape; not a typology claim; human names into queue later.

## After this step

Human skim kept medoids → name/park in `opener_candidates` (fresh chat). Form-lexicon schema (option B) and full EM/DAG stay parked. Clear the chat before the next step.
