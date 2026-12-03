# STEPT_graph_a3 — Appointment hinge: `sessie genomen` + welcome wordings (NOTES)

**Status:** **done** (2026-12-03). Plain figures redrawn 2026-12-03. Code `b12dd61`, c-spelling cue `b78a719`; re-score of 1637 / 1680 / 1720 / 1750 / 1780 2026-12-03.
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

## Gate 1 — cover of the appointment track: **PASS**

`welkom_sessie` resolutions per year, before (graph_a2, `output/bak_graph_a2/`) → after, by wording of the first hit.
Regex columns = resolutions in the same year's texts with the form anywhere (verb forms; *sessie* contiguous).

| year | resolutions | before | after | `sessie_genomen` | `welcome` k | `welcome` c | regex *sessie* | regex k | regex c | c dropped (no cue) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1637 | 2,019 | 0 | **2** | 0 | 0 | 2 | 2 | 0 | 8 | 6 |
| 1680 | 3,274 | 0 | **13** | 2 | 0 | 11 | 11 | 0 | 14 | 3 |
| 1720 | 3,173 | 0 | **30** | 3 | 27 | 0 | 26 | 27 | 0 | 0 |
| 1750 | 2,859 | 9 | **37** | 3 | 34 | 0 | 33 | 34 | 0 | 0 |
| 1780 | 2,796 | 28 | **37** | 4 | 33 | 0 | 32 | 33 | 0 | 0 |

- Expectations met: 1637 > 0 (2), 1720 ≈ 27+ (30).
- The appointment track is now **~1% of every year** (0.1% in 1637, 0.4% in 1680). Before, it was 0 until 1750.
- Welcome comes first in almost every resolution that has it, so `sessie_genomen` as the wording of the first hit
  means *sessie* without a welcome (2–4 a year).
- The c-spelling cue drops 6 of 8 c-welcomes in 1637 and 3 of 14 in 1680 (envoys and princes).
- `frac_empty` is unchanged in every year: appointment resolutions already had other hits.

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

## Gate 3 — gapped *sessie … genomen* share: **measured** (input for STEPT_graph_c)

From `formula_hinge_appointment_check_metrics` (harvest, 692k). *Gapped only* = *sessie* + 1–2 words + *genomen*,
and no contiguous form in the resolution.

| period | contiguous | gapped only | gapped share |
|---|---:|---:|---:|
| 1600–1624 | 4 | 1 | (20%, n = 5) |
| 1625–1649 | 128 | 10 | 7.2% |
| 1650–1674 | 296 | 27 | 8.4% |
| 1675–1699 | 266 | 3 | 1.1% |
| 1700–1724 | 470 | 4 | 0.8% |
| 1725–1749 | 711 | 6 | 0.8% |
| 1750–1774 | 917 | 7 | 0.8% |
| 1775–1799 | 780 | 7 | 0.9% |

- Gapped seating (*sessie heeft genomen*, *sessie in haer Ho: Mo: vergaderinge genomen*) is **7–8% before 1675** and below
  1% after. That is another trace of the wording settling. Two of the three reading-check appointments were gapped.
- Not matched as a surface (guide constraint). Gapped *sessie* does serve as the cue for c-spelling welcomes.
- Harvest totals in this run: c-welcome 1,076, k-welcome 3,424, *sessie genomen* 3,573, gapped only 65
  (the guide's c-total of ~1,200 included noun and OCR forms).

## Gate 4 — no collateral: **PASS**

- In all five years, `welkom_sessie` is the **only node whose count changed** (edges sheet, `n_from`).
- `frac_empty` is unchanged. Path-in-DAG is unchanged or up: 1680 0.8051 → 0.8064, 1720 0.9055 → 0.9070; 1637, 1750 and 1780 identical.
  DAG edges: 1680 108 → 110, 1720 103 → 105.

## Gate 5 — DECISIONS: **done**

[`docs/DECISIONS.md`](../../DECISIONS.md) 2026-12-03 *STEPT_graph_a3*.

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

### `welkom_sessie` → E04 (re-scored years)

| year | `welkom_sessie` | in E04 (same id) | not in E04: c-welcome | *sessie* only | k-welcome, no *aengenaem* | E04 not hit |
|---|---:|---:|---:|---:|---:|---:|
| 1637 | 2 | 0 | 2 | 0 | 0 | 0 |
| 1680 | 13 | 0 | 11 | 0 | 0 | 0 |
| 1720 | 30 | 8 | 0 | 3 | 3 | 11 |
| 1750 | 37 | 28 | 0 | 2 | 1 | 2 |
| 1780 | 37 | 24 | 0 | 4 | 5 | 2 |

- As expected, 1637 and 1680 have **no E04 at all**: everything there is ours alone (c-spellings, plus *sessie* in 1680).
- **Every "E04 not hit" in these years is the id offset.** The E04 span sits in a neighbouring resolution (1720: 11, 1750: 2, 1780: 2).
  So, corrected for the offset, E04 ⊂ `welkom_sessie` in every scored year. The 1720 "not in E04" hits are partly the
  same appointments under the shifted id.
- The remaining parts of the 22/9/13 not in E04 (1720/1750/1780): *sessie* without a welcome, and k-welcome without the *haar aangenaam* lead-in.
  The appointment track is wider than the classification's clause.
