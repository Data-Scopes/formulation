# STEPT_graph_a3 — Appointment hinge: `sessie genomen` + welcome wordings (NOTES)

**Status:** **in progress** (2026-12-03). Code `b12dd61`; reading lists and re-score pending.
**Guide:** [`plans/steps/STEPT_graph_a3-appointment-hinge.md`](../../../plans/steps/STEPT_graph_a3-appointment-hinge.md)
**Prior:** [`STEPT_graph_a2`](STEPT_graph_a2-hinge-surface-fixes.md). **Next:** [`STEPT_graph_b`](../../../plans/steps/STEPT_graph_b-cross-year-hinge-cover.md).

```bash
uv run pytest tests/test_hinge_graph.py tests/test_formula_hinge_ledger.py tests/test_hinge_graph_draw.py -q   # 32 passed
uv run python scripts/build_appointment_hinge_check.py                                                      # reading lists + gapped share
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python scripts/prove_hinge_graph.py --year <Y> --stem formula_hinge_sequence_<Y> --report --no-canonical   # 5 years
uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60
uv run python scripts/draw_plain_coverage_figure.py
```

## What changed

- `welkom_sessie` = appointment (takes seat and/or is welcomed). Canonic `verwelkomt` → `sessie genomen`.
- `WELKOM_SESSIE_WORDINGS`: `sessie_genomen` (3 forms), `welcome` (23 verb forms, c- and k-spellings). Nouns excluded.
- Wording per hit through one `HINGE_WORDINGS` lookup (`waar_op` unchanged); sequence rows get `welkom_sessie_wording`.
- Plain label "Takes his seat / welcomed".

## Gate 1 — cover of the appointment track: *pending re-score*

## Gate 2 — reading checks: **done** (2026-12-03)

`output/formula_hinge_appointment_check.xlsx`, seed 42. Annotated by the user, and blind by Claude
(Claude read only `id`, `year`, `context`). Where the user gave y or n, the two agree on 34/34 rows; the user's
4 `u` (unsure) rows were n for Claude.

| list | rows | appointment | share (Wilson 95%) |
|---|---:|---:|---|
| c-welcome, no k-form, no contiguous *sessie genomen* | 40 (pop. 706) | 3 | 7.5% [2.6, 19.9] |
| *plaets / plaats genomen* | 31 (whole pop.) | 0 | 0% [0, 11.0] |

- **plaets / plaats genomen: not added.** The matches are *in haer plaetse genomen* (in their stead), *ter plaetse* (on the spot),
  ships taken, and seating at ceremonies. The user's one y (1782) is a merged pair of resolutions ("split at opgehouden");
  the match itself is about ships.
- **c-spelling welcome: kept only with a cue (user decision, 2026-12-03).** Pre-1700 welcome is an ordinary diplomatic
  act (ambassadors, princes, returning envoys). Keeping all c-forms would add about 650 false hits (~92%). A c-spelling surface now counts
  only if the resolution has *aengenaem* within 12 words before the welcome, or *sessie … genomen* with ≤2 words
  between (`CONDITIONAL_SURFACES` in `hinge_graph.py`). k-spellings need no cue.
  On the 40 rows: n 0/33 hit, y 2/3 hit (missed: 1627 Ploos, admission formula *helpen adviseren ende resolveren* only),
  u 1/4 hit (1599, a count arriving, *zeer aengenaem hebbende*). *Aengenaem* anywhere in the resolution would also
  let through 2 n rows (*comste … aengenaem*), so the cue is tied to the welcome.
- Two of the three appointments have **gapped** *sessie heeft genomen*. Gapped seating matters before 1700 (input for gate 3).
- Segmentation: the user flagged 2 merged resolutions (1658 "split after genomen"; 1782) and a duplicate (1787,
  `session-3849-num-96-resolution-9` ≈ `num-117-resolution-19`).

## Gate 3 — gapped *sessie … genomen* share: *pending `build_appointment_hinge_check.py`*

## Gate 4 — no collateral: *pending re-score*

## Gate 5 — DECISIONS: *pending*

## Cross-check — classification E04 (appointment clause)

The republic-classification v10_v4 (`classification_decision_matches`, p24 forms) has the appointment as one clause
node, **E04** (parent P05):

> *dat gemelde(n) Heere X haar aangenaam was, is den selve(n) verwelkomt / verwellekomt, en heeft dienvolgende sessie genoomen*

- 2,723 spans in 2,718 resolutions; welcome and *sessie* together in 2,646 spans; only **2** c-spellings.
- Lead-ins: *dat gemelden heere* 1,214, *dat gemelde heere* 1,130, *dat den gemelden heer* 378.
- E04 needs the *haar aangenaam was* lead-in, so it starts in the **1690s**. It does not see the c-spelling era
  (~1,200 resolutions 1580s–1690s) or *sessie genomen* without that lead-in.
- The classification also treats welcome + *sessie* as **one appointment unit**. That supports one node with two wordings.

### E04 → `welkom_sessie` (2026-12-03, one-off read; no output dataset)

**On the E04 span text:** the new surfaces match **2,720 / 2,723 (99.9%)**: `welcome` 2,699, `sessie_genomen` 21.
The 3 misses are OCR (*verwel komt*, *vetwelkomt … gehoomen*, *ver wellekomt*), not missing wordings.

**On the resolution text** (`resolutions_flat`, 2,605 of 2,718 E04 ids found):

| decade | E04 resolutions | old surface `verwelkomt` | new `welkom_sessie` |
|---|---:|---:|---:|
| 1690 | 18 | 0 | 4 |
| 1700 | 115 | 0 | 56 |
| 1710 | 191 | 0 | 133 |
| 1720 | 195 | 0 | 160 |
| 1730 | 212 | 50 | 186 |
| 1740 | 376 | 126 | 345 |
| 1750 | 311 | 219 | 293 |
| 1760 | 442 | 417 | 426 |
| 1770 | 276 | 255 | 258 |
| 1780 | 332 | 297 | 303 |
| 1790 | 137 | 119 | 130 |
| **all** | **2,605** | **1,483 (56.9%)** | **2,294 (88.1%)** |

- Before → after: 56.9% → 88.1%. The old surface found **nothing before 1730**, because *verwellekomt* dominates 1690–1740.
- The 311 misses are **not** surface gaps. In 309 of them, the E04 span itself is matched, but the text under that id
  in `resolutions_flat` does not contain it; 291 of those texts have no *sessie* / welcome / *aangenaam* word at all.
  The other 2 misses are OCR.

### Id offset between classification v10_v4 and `resolutions_flat` (checked 2026-12-03)

Located each E04 span inside its session (`session-…-num-N`) in `resolutions_flat`: a resolution whose text has the
same person's name and a `welkom_sessie` hit.

| status | E04 resolutions |
|---|---:|
| same id carries the appointment | 2,294 |
| found in a **neighbouring** resolution of the same session | 282 |
| session present, no appointment text found | 38 (1690s–1700s mostly; OCR / other session) |
| session or id absent from `resolutions_flat` | 25 (+ 79 non-`session-` ids) |

- Offsets go both ways: −1: 53, +1: 91, ±2: 46, the rest spread to ±16. In 16 of 21 sessions with more than one miss
  the offset is constant within the session. So it is a **shift**, not random noise.
- Cause: **different resolution segmentation** in the two datasets. Comparing resolution counts per session
  (`classification_item_pd` vs `resolutions_flat`): sessions where E04 is aligned have the same count in 60%, sessions with
  an offset in 21% (`resolutions_flat` has +1.8 resolutions per session on average there). `item_pd` covers only 63% of
  `resolutions_flat` ids, so counts are indicative, not exact.
- Worst before 1720 (1700s: 44 offset of 115), but it occurs in every decade.
- **Consequence:** `resolution_id` is **not** a safe join key between classification v10_v4 and our data (~11% of E04
  resolutions are shifted). Cross-dataset comparisons should locate the span in the text (as here) or join on line ids
  (`item_start_line_id` / `item_end_line_id`) instead of on `resolution_id`. Corrected E04 → `welkom_sessie` cover,
  counting the neighbour that holds the span: (2,294 + 282) / 2,605 = **98.9%**.
- Of the matches, 2,266 are `welcome` (first span), 28 are `sessie_genomen`. *Sessie* is in 2,246 of these texts
  and welcome in 2,266; both in 2,218.

### `welkom_sessie` → E04: *pending re-score*

Per re-scored year: `welkom_sessie` resolutions, how many are in E04, and the rest by wording
(c-welcome / *sessie*-only / k-welcome without the *haar aangenaam* lead-in). Expect 1637 and 1680 ≈ 0% in E04.

| year | `welkom_sessie` | in E04 | not in E04: c-welcome | *sessie* only | k-welcome, no lead-in |
|---|---:|---:|---:|---:|---:|
| 1637 | | | | | |
| 1680 | | | | | |
| 1720 | | | | | |
| 1750 | | | | | |
| 1780 | | | | | |
