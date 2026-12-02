# STEPT_graph_a3 — Appointment hinge: `sessie genomen` + welcome wordings

**Goal:** Make `welkom_sessie` find appointments in every period. Its only surface today is `verwelkomt`, which matches one spelling of one of the two formulas. A scan of `aanstelling_tfidf_harvest` (692k resolutions, 2026-12-02) found:

| formula | wordings seen (resolutions) | period |
|---|---|---|
| **takes his seat** | *sessie genomen* 1,911, *sessie genoomen* 1,721, *sesie genomen* 4 | 1599–1795, every decade |
| **welcome, c-spelling** | *verwillecompt* 227, *verwillecomt* 214, *verwellecomt* 161, *verwillecomen* 146, *verwillecommen* 103, *verwellecomen* 91, *verwellecompt* 89, *verwillecoomen* 35, *verwellecommen* 9, *verwelcomen* 10, *verwelcompt* 8, *verwillecamt* 7, *verwellecamt* 5 | 1580s–1690s |
| **welcome, k-spelling** | *verwelkomt* 1,786, *verwellekomt* 1,205, *verwellekomen* 212, *verwelkomen* 153, *verwelkoomen* 62, *verwellekoomen* 19, *verwelkoomt* 2, *verwellekoomt* 1, *verwelkommen* 2, *verwellekamt* 3 | 1690s–1795 |

From the 1690s, 2,748 of 3,423 k-welcome resolutions also have *sessie genomen*. Appointment track ≈ 4,400+ resolutions — scarce per year (~1%), large overall. Spelling chain *verwillecompt → verwellecomt → verwellekomt (1690–1740) → verwelkomt (1730+)* is a regularisation trace in its own right.

**Done when:** fixture tests pass; the two wording groups are in; the two reading checks below are done and their verdicts applied; five years re-scored with before/after in NOTES; both plain figures redrawn; DECISIONS entry (incl. withdrawing STEPT1a's "no welkom wording pre-1731"); `PLAN.md` row marked; `data_io.check` clean.
**Prior:** [`STEPT_graph_a2-hinge-surface-fixes.md`](STEPT_graph_a2-hinge-surface-fixes.md). **Next:** [`STEPT_graph_b-cross-year-hinge-cover.md`](STEPT_graph_b-cross-year-hinge-cover.md).

## Constraint (locked)

- Only `welkom_sessie`. No other surface edits, no new hinges.
- **Keep the node id `welkom_sessie`** (bands, figures, routes use it); it means *appointment: takes seat and/or is welcomed*.
- Wordings are recorded per hit (like `waar_op`), not split into nodes: `sessie_genomen`, `welcome`.
- Nouns and unrelated uses are **not** surfaces: *verwellekominge*, *verwelcominge*, *welkomst*, *wellekomstgifte*, bare *willecom* / *welkom*.
- `plaets(e) / plaats genomen`, `ingenomen`, `bekleed` (~90) are **not** added unless the reading check says they are appointments.
- Matching stays casefolded and token-contiguous (`_find_surface`). Gapped forms (*sessie in haer Ho: Mo: vergaderinge genomen*) are measured, not matched.

## Code (small, contained)

1. **Ledger** — `formulation/formula_hinge_ledger.py` `DEFAULT_SEED` `welkom_sessie`: canonic `verwelkomt` → `sessie genomen`; `human_note` updated.
2. **Wordings** — `formulation/hinge_graph.py`: `WELKOM_SESSIE_WORDINGS = {"sessie_genomen": (...), "welcome": (...)}` from the table above (verb forms only, both c and k spellings). `apply_hinge_surface_seeds` adds both groups to `welkom_sessie` (same pattern as `WAAR_OP_WORDINGS`). Generalise the per-hit `wording` field: one lookup `HINGE_WORDINGS = {"waar_op": WAAR_OP_WORDINGS, "welkom_sessie": WELKOM_SESSIE_WORDINGS}` used by `_hit_for_node`; sequence rows get `welkom_sessie_wording` next to `waar_op_wording`. No change to `waar_op` behaviour.
3. **Fixture** — `tests/fixtures/formula_hinge_candidates.jsonl` row `welkom_sessie`: canonic + surfaces as above.
4. **Plain label** — `hinge_graph_draw.PLAIN_LABELS["welkom_sessie"]` → `("Takes his seat / welcomed", "sessie genomen, verwelkomt")`.
5. **Tests** (`tests/test_hinge_graph.py`):
   - `"… heeft sessie genomen"` → `welkom_sessie`, wording `sessie_genomen`.
   - `"… is verwillecompt ende heeft sessie genoomen"` → one `welkom_sessie` hit (earliest span), wording `welcome`.
   - `"… verwellekomt"` and `"… verwelkomt"` → `welkom_sessie`, wording `welcome`.
   - `"de verwellekominge van den Ambassadeur"` → no `welkom_sessie`.
   - `waar_op` wording tests still pass unchanged.

## Reading checks (human, small)

Two lists, written by a light script to `output/formula_hinge_appointment_check.xlsx` (fair random sample, seed fixed, ~40 rows each, columns `id`, `year`, `context`, blank `is_appointment`, `note`):

1. **c-welcome without `sessie genomen`** — 706 resolutions have a c-form but no k-form and no *sessie genomen*. Appointment, or welcome of envoys / deputations? If mostly not appointments, keep c-forms but record the share in NOTES as a known false-positive rate.
2. **`plaets / plaats genomen` family** — appointment or other (*plaats genomen* in a list, a church, a court)? Add to `sessie_genomen` only if a clear majority are appointments.

Also measure (no fix): share of *sessie … genomen* with 1–2 words between (gapped), per period.

## You do

```bash
uv run pytest tests/test_hinge_graph.py tests/test_formula_hinge_ledger.py tests/test_hinge_graph_draw.py -q
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python -m data_io.check
# fill the two reading lists, then re-score (keep a copy of the current stems first):
for y in 1637 1680 1720 1750 1780; do
  uv run python scripts/prove_hinge_graph.py --year $y --stem formula_hinge_sequence_$y --report --no-canonical
done
uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60
uv run python scripts/draw_plain_coverage_figure.py
```

Fill: `docs/proofs/multi-template-registry/STEPT_graph_a3-appointment-hinge.md`.

## Eval gates (NOTES)

1. **Cover of the appointment track:** `welkom_sessie` resolutions per year, before → after, by wording; compared with the harvest counts for the same years (expect 1637 > 0, 1720 ≈ 27+).
2. **Reading checks:** share appointment per list with Wilson 95% CI; what was added or excluded as a result.
3. **Gapped share** of *sessie … genomen* per period (input for STEPT_graph_c).
4. **No collateral:** other hinges' counts unchanged; path-in-DAG does not drop.
5. **DECISIONS:** `welkom_sessie` = appointment (takes seat and/or welcomed), `sessie genomen` main wording, welcome second wording with its c → k spelling chain; STEPT1a's "no welkom wording pre-1731" withdrawn (substring artefact).

## After this step

STEPT_graph_b on the fixed set; the appointment track is a first named-template candidate for T_graph_n. Clear the chat before the next step.
