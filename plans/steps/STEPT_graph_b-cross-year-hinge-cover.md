# STEPT_graph_b — Cross-year hinge cover: how much of the gap is wording?

**Goal:** Measure *why* the 1780-built hinge set finds less in earlier years, with the main expected cause up front: **wording variants** — phrasings a human reads as the same formula but a string matcher does not. Split the pre-1705 loss into **(a) wording variants** (same formula, different words/order), **(b) spelling**, **(c) transcription and text-region errors** (HTR, worse for handwritten volumes; resolutions split or merged by region parsing), **(d) genuinely other formulas or forms**. Do this on an *informative* cover that does not let ubiquitous formulas hide the scarce ones. Name candidates; do not mint.
**Done when:** informative cover defined and reported next to raw cover for all five years; a fair random sample of uncovered/thin resolutions from 1637 and 1680 hand-labelled (a)–(d); spelling-tolerant re-cover measured as the (b) share; NOTES has the split with CIs and a list of wording-variant families for the next step; `PLAN.md` row marked; `data_io.check` clean.
**Prior:** [`STEPT_graph_a2-hinge-surface-fixes.md`](STEPT_graph_a2-hinge-surface-fixes.md) (must be done first: `Waar op` lead-in, `na voorgaende deliberatie`, print capitals) and [`STEPT_graph_a3-appointment-hinge.md`](STEPT_graph_a3-appointment-hinge.md) (must be done first: appointment wordings) on [`STEPT_graph_a-hinge-matrix-dag.md`](STEPT_graph_a-hinge-matrix-dag.md); peer quarry [`docs/from-republic-classification.md`](../../docs/from-republic-classification.md); classification Phase 2.6 report `republic-classification/report/15-p2.6-formula-frequency-over-time.md`.

## Starting point (already computed, stem `formula_hinge_sequence_<year>`, k=5)

| year | text | 0 hits | 1 hit | path in DAG |
|---:|---|---:|---:|---:|
| 1637 | hand (HTR) | 10.1% | 11.1% | 78.8% |
| 1680 | hand (HTR) | 12.7% | 7.7% | 79.6% |
| 1720 | print | 3.4% | 6.1% | 90.6% |
| 1750 | print | 0.9% | 2.7% | 96.5% |
| 1780 | print | 0.7% | 2.8% | 96.5% |

Figure: `output/formula_hinge_sequence_coverage-1637-1780-plain.png` (`scripts/draw_plain_coverage_figure.py`).

## Domain facts that shape the read (user, 2026-12-02)

- **1780 is not a finished reference.** Its hinge set is still incomplete, so 96.5% in 1780 is not "complete"; later-year cover is an upper bound on what the current set does, not on what is there.
- **Ubiquitous formulas hide scarce templates.** `goedgevonden` (and `waar_op`) are nearly everywhere and say little about *which* template a resolution follows. "Path in DAG" is inflated by them; a resolution whose only path is `waar_op → goedgevonden` is barely recognised.
- **Before ~1630 bare `goetgevonden` is used on its own** (no `ende verstaen`) — the 1780 surface `goedgevonden en verstaan` will not fire there.
- **Spelling is not regularised much before print.** Classification's low within-formula variation (top-1 ≈0.96 in hand 1652–70) is measured *among its fuzzy matches* (floor 0.85 against a fixed list); variants further out are not in its data. Treat it as a lower bound on variation, not as evidence of early regularisation.
- **HTR and text-region parsing are worse for handwritten volumes** — garbled formulas, and resolutions split or merged at region boundaries.
- **The main gap to close is wording**: different words for what is, to a reader, the same formula.

Classification facts still used: print/hand cannot be separated in ordinaris (hand ≤1702, print ≥1703; 1.01.02 print series from 1705; 1703–04 Fagel copies); `affgeslagen` / `is_opgehouden` are period-specific (~1629–1670).

## Constraint (locked)

- Node vocabulary stays the STEPT_graph_a 35-node set as fixed by STEPT_graph_a2 and STEPT_graph_a3. Track-specific wordings (like `na voorgaende deliberatie` in the `Op de Requeste` track) are a main thing to look for. **No** new hinges, **no** surface edits, **no** promotion. Wording families go in NOTES as candidates for the next step.
- Spelling tolerance is a **cover mode**, not a vocabulary change; canonical 1780 numbers must reproduce with it off.
- Per [no-decision-on-few-cases]: class verdicts need tallies with Wilson CIs; < ~15 rows in a class = "seen", not a finding.
- Pre-1678 dates: `pd.Period(freq="D")` only.

## Code (small, contained)

1. **Informative cover.** In `formulation/hinge_graph.py`, alongside raw cover: cover counting only *non-ubiquitous* hinges. Ubiquitous = hinge present in ≥ 50% of a year's resolutions (data-driven per year, list written to metrics; expected `goedgevonden`, `waar_op`). Report per year: share with ≥1 informative hinge, share with ≥2. Add to the coverage figure as a second bar set (no new figure).
2. **Fair gap sampler.** `gap_sample_rows` gets `seed` + `per_band`; samples uniformly within `uninformative` (only ubiquitous hinges), `thin`, `empty` — not first-N. Blank columns `gap_class`, `formula_seen` (what a reader sees, free text), `surface_note`.
3. **Spelling-tolerant cover mode** (for the (b) share only): optional `normalise` on text and surfaces — lowercase; `ae→aa`, `goet→goed`, `ende→en`, `-aen→-aan`, `y→ij`, `desen→deezen`, `sijn→zijn`, hyphenation/whitespace. Flag `--tolerant` on `prove_hinge_graph.py`, stem `formula_hinge_sequence_<year>_tolerant`. No second fuzzy stack.
4. Tests: informative cover on a fixture where every resolution has `goedgevonden` (raw cover high, informative low); sampler deterministic and not first-N; normalise idempotent and 1780 fixture cover unchanged.

5. **Peer witnesses (registered 2026-12-02, release `republic_classification_v10_v4`):** `classification_decision_matches` (p24 v2_4), `classification_proposition_matches` (p9 v1_3), `classification_templates` / `classification_proposition_templates` / `classification_item_pd` (p93 r3). Join on `resolution_id`. Add `peer_hinges` + `peer_strings` columns to the gap sample (mapped via the overlap table in `docs/from-republic-classification.md`, unmapped nodes such as `deliberatie_hinge` kept by name) — a reader-independent first pass at `wording` vs `spelling`. Note: classification's p24 has ~3,190 resolutions for 1637 vs our 2,019 — a text-region/segmentation difference to report, not resolve.

First peek (40-row first-N gap samples, so illustrative only): classification matches 9/40 (1637) and 14/40 (1680) of our gap resolutions, with strings such as `Waerop gedelibereert`, `Waer op gedelibereert sijnde`, `goetgevonden ende verstaen` (spelling/joining our exact surfaces miss) and `nae voorgaende deliberatie`, `dat dese Requeste gestelt sal … in handen` (wording variants of `waar_op` / `in_handen`).

## You do

```bash
uv run pytest tests/test_hinge_graph.py tests/test_hinge_graph_draw.py -q
uv run python -m data_io.check
# user terminal (year scoring is heavy):
for y in 1637 1680; do
  uv run python scripts/prove_hinge_graph.py --year $y --stem formula_hinge_sequence_${y}_tolerant --tolerant --no-canonical
done
uv run python scripts/draw_plain_coverage_figure.py
```

**Human read:** gap samples for 1637 and 1680 (~40 per band). Write what formula a reader sees in `formula_seen`, then `gap_class`:

| `gap_class` | meaning |
|---|---|
| `wording` | (a) a reader sees a known formula; the words or order differ |
| `spelling` | (b) same words, older spelling the matcher missed |
| `htr_or_region` | (c) garbled transcription, or the resolution is cut/merged by region parsing |
| `other_formula` | (d) a formula the set does not have (e.g. `affgeslagen`, `is opgehouden`, `In deliberatie geleijt`) |
| `other_form` | (d) not a resolution of the modelled shape: list, presence block, letter copy, fragment |

## Eval gates (NOTES)

1. Raw vs informative cover for all five years; which hinges counted as ubiquitous per year.
2. Labelled sample: split (a)–(d) per hand year with Wilson 95% CIs; tolerant re-cover lift reported as the measured (b) share and compared with the labelled `spelling` share.
3. **Wording families**: for each `wording` row, the human-same formula + its observed wordings, grouped; families with ≥3 witnesses listed as next-step input.
4. `htr_or_region` rows note which failure (transcription vs region) — input for the classification / sittings repos, not fixed here.
5. Nothing written to any registry.

## After this step

Expected: (a) wording dominates → **STEPT_graph_c**: wording-variant families per hinge — group paraphrases a human reads as one formula into one hinge (alignment/slot-cloud machinery from STEPT1q and `formula_family_fold`, human confirms each family), then re-cover. Clear the chat before the next step.
