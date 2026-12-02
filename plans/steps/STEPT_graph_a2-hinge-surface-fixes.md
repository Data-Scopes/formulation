# STEPT_graph_a2 — Hinge surface fixes: `Waar op` lead-in, `na voorgaende deliberatie`, print capitals

**Goal:** Fix three things the 2026-12-02 checks found in the STEPT_graph_a hinge set, before STEPT_graph_b measures anything across years:
1. **`Waar op` is a shared lead-in, not the deliberation hinge.** The bare surface `WAAR op` makes `waar_op` fire on *WAAR op geen resolutie is gevallen*: in 1780, 750 of 2,373 `waar_op` hits (32%) are the start of "no decision taken", 741 of them directly followed by a `geen_resolutie` hit. `waar_op` must mean deliberation only.
2. **`na(e) voorgaende deliberatie` is the same deliberation formula in another wording** (*IS na voorgaande deliberatie goedgevonden* ≈ *WAAR op gedelibereert zynde, IS goedgevonden*). Add it to `waar_op` as a second **wording**, recorded per hit, because the wording marks the track in print (1780: 88% of `Op de Requeste` resolutions vs 1% of `Ontfangen een missive`; 1637: ~55–67% across openers).
3. **Sentence-initial capitals (`WAAR`, `IS`, `OP`) are a print attention signal**, absent in handwriting (all-caps sentence-initial word: 0–0.3% in 1637/1680, 79–95% in 1720–1780). Record them as a **print-only layout feature**, never as formula evidence.

**Done when:** fixture tests for all three pass; 1780 re-scored with the fixes and the before/after counts in NOTES; wording × opener table for 1780 (and 1637 if run); both plain figures redrawn; DECISIONS entry; `PLAN.md` row marked; `data_io.check` clean.
**Prior:** [`STEPT_graph_a-hinge-matrix-dag.md`](STEPT_graph_a-hinge-matrix-dag.md). **Next:** [`STEPT_graph_b-cross-year-hinge-cover.md`](STEPT_graph_b-cross-year-hinge-cover.md), which starts from the fixed set.

## Constraint (locked)

- Only these three changes. No other surface edits, no new hinges, no promotion.
- **Keep the node id `waar_op`** (figures, bands and routes use it); its meaning narrows to *deliberation*. Its plain label stays "Whereupon, after deliberation" — now correct.
- **No `Waar op` node.** The lead-in is not drawn and not counted; it is simply no longer a surface of any hinge.
- `in deliberatie geleijt/geleyt/geleit` is **not** a wording of `waar_op` (it opens a deliberation; classification report 15 notes the same) — explicitly excluded.
- Capitals: recorded, reported, not used for cover, matching, or any hand-vs-print comparison in this step.
- Matching stays casefolded (`_find_surface`); do not make it case-sensitive.

## Code (small, contained)

1. **Ledger + seed** — `formulation/formula_hinge_ledger.py` `DEFAULT_SEED`: `waar_op` canonic `"WAAR op"` → `"WAAR op gedelibereert"`. `formulation/hinge_graph.py` `apply_hinge_surface_seeds` re-adds the canonic as a surface, so changing the canonic is required, not optional. Remove bare `"WAAR op"` from `waar_op` surfaces in `tests/fixtures/formula_hinge_candidates.jsonl` (and the scratch `formula_hinge_candidates` ledger via the existing seed path).
2. **`geen_resolutie` surfaces** — add the lead-in forms: `waar op geen resolutie is gevallen`, `waer op geen resolutie en is gevallen`, `waarop geen resolutie is gevallen` (casefolded matching covers `WAAR`). Consistent with `formula_family_fold._hinge_bucket`, which already files *WAAR op geen resolutie* under the null-decision family.
3. **Deliberation wordings** — in `hinge_graph.py`, a small table `WAAR_OP_WORDINGS`: `waar_op_gedelibereert` (existing surfaces) and `na_voorgaende_deliberatie` (`na voorgaande deliberatie`, `na voorgaende deliberatie`, `nae voorgaende deliberatie`, `naer voorgaende deliberatie`, `naar voorgaande deliberatie`, `na deliberatie`, `nae deliberatie`, `naer deliberatie`). Add the second group's strings to `waar_op` surfaces; `_hit_for_node` records `wording` (group name) on each `waar_op` hit, carried into sequences. Peer map `classification_peer_lexicon.SOURCE_TO_HINGE["deliberatie_hinge"]` → `"waar_op"`, filtering out `in deliberatie gele*` strings.
4. **Print capitals** — `hinge_graph.py`: `print_caps_marks(text)` → list of sentence-initial all-caps tokens (≥2 letters) with token index; stored on each sequence row as `caps_marks`; metrics get per-year `frac_caps_any` and `frac_caps_waar`. Not a node, not in the matrix.
5. **Tests** (`tests/test_hinge_graph.py`):
   - `"…houdende advertentie. WAAR op geen resolutie is gevallen."` → hits contain `geen_resolutie`, **no** `waar_op`.
   - `"WAAR op gedelibereert zynde, IS goedgevonden en verstaan"` → `waar_op` (wording `waar_op_gedelibereert`) then `goedgevonden`.
   - `"OP de Requeste van N. IS na voorgaande deliberatie goedgevonden en verstaan"` → `waar_op` (wording `na_voorgaende_deliberatie`) then `goedgevonden`.
   - `"is de saecke in deliberatie geleijt"` → no `waar_op`.
   - `"het Tractement waar op hy by haar Hoog Mog. Resolutie"` → no `waar_op`.
   - `print_caps_marks` finds `WAAR`, `IS`, `OP` in the print strings and nothing in a lower-case hand string.
   - Seeded ledger never contains bare `waar op` for `waar_op`.

## You do

```bash
uv run pytest tests/test_hinge_graph.py tests/test_formula_hinge_ledger.py tests/test_classification_peer_lexicon.py tests/test_hinge_graph_draw.py -q
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python -m data_io.check
# year re-score (user terminal; heavy) — 1780 first, then the rest for graph_b:
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report --no-canonical
for y in 1637 1680 1720 1750; do
  uv run python scripts/prove_hinge_graph.py --year $y --stem formula_hinge_sequence_$y --report --no-canonical
done
uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60
uv run python scripts/draw_plain_coverage_figure.py
```

Keep a copy of the old 1780 stem xlsx (`output/formula_hinge_sequence_1780.xlsx`) before re-scoring, for the before/after table.

Fill: `docs/proofs/multi-template-registry/STEPT_graph_a2-hinge-surface-fixes.md`.

## Eval gates (NOTES)

1. **Lead-in:** 1780 `waar_op` hits whose next words are `geen resolutie` = **0** (was 750). `geen_resolutie` count roughly unchanged (±2%). The direct edge `advertentie → geen_resolutie` now carries most of what was `advertentie → waar_op → geen_resolutie`.
2. **Deliberation:** 1780 `waar_op` = `waar_op_gedelibereert` (expect ~1,540) + `na_voorgaende_deliberatie` (expect a few hundred). Before/after table per wording.
3. **Wording × opener (1780; 1637 if run):** share of `na_voorgaende_deliberatie` per opener (`missive`, `requeste`, `requeste_op_de`, `advies`, `rapport`, other) from our own sequences, compared with the classification-based check (1780: `Op de Requeste` 0.88, `missive` 0.01). Report n per cell; cells under ~15 = "seen".
4. **Capitals:** `frac_caps_any` per scored year; hand years ≈ 0, print years ≥ 0.75. Stated as a layout feature in NOTES.
5. **Cover sanity:** 1780 path-in-DAG does not drop more than 1 pt (removing a spurious step should not break routes). Figures redrawn; the 1780 "Whereupon" box now shows deliberation only.
6. **DECISIONS** entry: `waar_op` = deliberation (lead-in `Waar op` shared with null decision, not a hinge); `na voorgaende deliberatie` = second wording of `waar_op`, wording kept as a track marker; print capitals = layout, print-only, never formula evidence. Update the overlap table in `docs/from-republic-classification.md` (`deliberatie_hinge` → `waar_op`; use "formula" / "formula track").

## After this step

STEPT_graph_b, on the fixed set. Clear the chat before the next step.
