# STEPT_graph_a4 — Refusal hinge: `niet kan worden getreden` + refusal wordings

**Goal:** Make `decision_negative` find refusals in every period. Today refusal is split over two nodes: the pocket
`decision_negative` (surfaces *afgewezen*, *affgeslagen* + peer) and the provisional `afgewezen`. Neither node has the
print spellings, so the refused template drops out after 1720. In the 1780 plain figure, "Refused" is drawn dashed ("not found").
A count on the five scored years' texts (2026-12-03):

| year | node hits (`decision_negative` / `afgewezen`) | *afgewe(s/z)en* | *afgewee(s/z)en* | *van de hand gewe(e)sen* | *niet kan w(e/o)rden getre(e)den* |
|---|---|---:|---:|---:|---:|
| 1637 | 119 / 13 | 2 | – | – | – |
| 1680 | 16 / 8 | | | | |
| 1720 | 0 / 92 | 77 | 0 | 0 | 58 |
| 1750 | 0 / 5 | 5 | 45 | 6 | 45 |
| 1780 | 0 / 3 | 0 | 27 | 9 | 25 |

1637: *affgeslagen* 136 (as in *de requeste van … is nae voorgaende deliberatie affgeslagen*).

Refusal changes **form**, not frequency:
- **1637: its own branch.** *De requeste van … is nae voorgaende deliberatie affgeslagen.*
- **From 1720: a clause inside the agreed branch.** *Is goetgevonden ende verstaan, dat in het versoeck niet kan werden
  getreden, en werdt dienvolgende het selve afgewesen.*
- **1750–1780: the same clause with doubled vowels.** *niet kan worden getreeden … afgeweezen / geweesen van de hand.*

The classification's `deny` label (`classification_item_pd`) is 2–4% of items in every period (1765–86: 1.8%),
mostly `goedgevonden > clause`. Refused is a **scarce, steady template** that is hidden by spelling, and by being merged
into "agreed" (see [`docs/scarce-templates-masked.md`](../../docs/scarce-templates-masked.md)).

**Done when:** fixture tests pass; the wording groups are in and the provisional `afgewezen` is folded into
`decision_negative`; the reading check below is done and its verdict applied; five years re-scored with before/after in NOTES;
both plain figures redrawn; DECISIONS entry; `PLAN.md` row marked; `data_io.check` clean.
**Prior:** [`STEPT_graph_a3-appointment-hinge.md`](STEPT_graph_a3-appointment-hinge.md). **Next:** [`STEPT_graph_b-cross-year-hinge-cover.md`](STEPT_graph_b-cross-year-hinge-cover.md).

## Constraint (locked)

- Only refusal. No other surface edits, no new hinges.
- **Keep the node id `decision_negative`** (figure label "Refused"); it means *refusal: the request is not granted*.
  Fold the provisional node `afgewezen` into it: its surfaces move to `decision_negative`, and the provisional node is removed.
  Before removing it, grep `tests/` and `scripts/` for `afgewezen` and update the references.
- Wordings are recorded per hit, as with `waar_op` / `welkom_sessie`, not split into nodes: `niet_getreden`, `afgewezen`,
  `afgeslagen`, `van_de_hand`.
- `decision_negative` ≠ `geen_resolutie` (no decision taken) and ≠ `decision_deferred` (held over). Unchanged.
- Verb forms in a decision only. Not surfaces: *afgeslagen* as "repulsed" (an attack, *den vyand afgeslagen*) or "lowered"
  (a price, *den prys afgeslagen*), or *getreden* outside *niet kan … getreden* (*in dienst getreden*). The reading check decides
  whether bare *afgeslagen* needs a cue, like the c-spelling welcome in a3.
- Matching stays casefolded and token-contiguous (`_find_surface`). Gapped forms (*niet en kan werden getreden*,
  *in het versoek … niet kan worden getreeden*) are measured, and matched only if the reading check says so.

## Code (small, contained)

1. **Ledger:** `formulation/formula_hinge_ledger.py` `DEFAULT_SEED` `decision_negative`: canonic `None` →
   `niet kan worden getreden`; status `pocket` → `candidate`; `human_note` updated.
2. **Wordings:** `formulation/hinge_graph.py`: `DECISION_NEGATIVE_WORDINGS`:
   - `niet_getreden`: *niet kan werden getreden*, *niet kan worden getreden*, *niet kan werden getreeden*, *niet kan worden getreeden*
     (+ *niet en kan …* if the measurement shows them as contiguous variants);
   - `afgewezen`: *afgewezen*, *afgewesen*, *afgeweezen*, *afgeweesen*, *affgewesen*, *affgewezen*;
   - `afgeslagen`: *affgeslagen*, *afgeslagen*, *aff te slaen*, *af te slaan*;
   - `van_de_hand`: *van de hand gewesen*, *van de hand gewezen*, *van de hand geweesen*, *van de hand geweezen*
     (+ the inverted order *geweesen van de hand* as its own surface).

   `apply_hinge_surface_seeds` adds all groups to `decision_negative`. Add the table to `HINGE_WORDINGS`; sequence rows get
   `decision_negative_wording`. If bare *afgeslagen* needs a cue, use `CONDITIONAL_SURFACES` (the a3 mechanism), with no new code path.
3. **Fold `afgewezen`:** remove it from `PROVISIONAL_NODES`; check that hits are not double-counted (one span → one node).
4. **Fixture:** `tests/fixtures/formula_hinge_candidates.jsonl` row `decision_negative`: canonic, status and surfaces as above.
5. **Plain label:** `hinge_graph_draw.PLAIN_LABELS["decision_negative"]` → `("Refused", "niet kan worden getreden, afgewezen")`;
   drop the `afgewezen` entry.
6. **Tests** (`tests/test_hinge_graph.py`):
   - `"… dat in het versoeck niet kan werden getreden, en werdt dienvolgende het selve afgewesen"` → one `decision_negative`
     hit (earliest span), wording `niet_getreden`.
   - `"… niet kan worden getreeden, en word het zelve dienvolgende afgeweezen"` → `decision_negative`, wording `niet_getreden`.
   - `"… is nae voorgaende deliberatie affgeslagen"` → `decision_negative`, wording `afgeslagen`.
   - `"… word het selve geweesen van de hand"` → `decision_negative`, wording `van_de_hand`.
   - `"… is in dienst getreden"` → no `decision_negative`.
   - No node `afgewezen` in the node list; `waar_op` and `welkom_sessie` wording tests unchanged.

## Reading check (human, small)

A light script writes `output/formula_hinge_refusal_check.xlsx` from `aanstelling_tfidf_harvest`, the same pattern as
`scripts/build_appointment_hinge_check.py`. Register it in the manifest first. Fair random sample, seed 42, ~40 rows per list;
columns `id`, `year`, `context`, blank `is_refusal`, `note`. Claude annotates blind as well, and the two are compared.

1. **Bare *afgeslagen / affgeslagen*** without *niet kan … getreden* in the same resolution: a refusal of a request, or
   another sense (repulsed, price lowered, quoted from the proposition)? Mostly refusal → keep as is; otherwise give it a cue.
2. ***afgewe(e)sen / van de hand*** without *niet kan … getreden*: a refusal by the SG, or someone else's refusal reported in
   the proposition (*de Staten van … hebben het versoek afgewesen*)?

Also measure (no fix): the gapped share of *niet (en) kan … getre(e)den* per period, and the refusal share per period next to the
classification's `deny` share (a comparison of rates; never a join on `resolution_id`, see the id offset in
[a3 NOTES](../../docs/proofs/multi-template-registry/STEPT_graph_a3-appointment-hinge.md)).

## You do

```bash
uv run pytest tests/test_hinge_graph.py tests/test_formula_hinge_ledger.py tests/test_hinge_graph_draw.py -q
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python -m data_io.check
uv run python scripts/build_refusal_hinge_check.py         # fill the two reading lists
# re-score, keeping the current outputs first:
mkdir -p output/bak_graph_a3
cp output/formula_hinge_sequence_{1637,1680,1720,1750,1780}* output/bak_graph_a3/
for y in 1637 1680 1720 1750 1780; do
  uv run python scripts/prove_hinge_graph.py --year $y --stem formula_hinge_sequence_$y --report --no-canonical
done
uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60
uv run python scripts/draw_plain_coverage_figure.py
```

Fill: `docs/proofs/multi-template-registry/STEPT_graph_a4-refusal-hinge.md`.

## Eval gates (NOTES)

1. **Cover of the refused template:** `decision_negative` resolutions per year, before (`decision_negative` + `afgewezen`,
   deduplicated) → after, by wording. Expect about 2–4% a year, and 1780 ≫ 3.
2. **Reading checks:** share of refusals per list, with Wilson 95% CI; what was kept, given a cue, or excluded.
3. **Branch vs clause:** share of refusals that follow `waar_op` directly (own branch) versus after `goedgevonden` (clause), per year.
   This records the 1637 → 1720 change of form as a number. Input for T_graph_n (template "requeste refused": one template with
   two variants, or two?).
4. **No collateral:** other hinges' counts unchanged apart from the folded `afgewezen`; path-in-DAG does not drop.
5. **DECISIONS:** `decision_negative` = refusal; `niet kan worden getreden` main wording; the provisional `afgewezen` folded in;
   the spelling chain *afgewesen → afgeweezen*; the change of form from branch (1637) to clause (1720+).

## After this step

STEPT_graph_b on the fixed set. The refused template is a T_graph_n candidate next to information, letter agreed, requeste
agreed and appointment. Clear the chat before the next step.
