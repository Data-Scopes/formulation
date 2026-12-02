# STEPT_graph_b — Cross-year hinge cover: where does the 1780 vocabulary stop holding?

**Goal:** Use the five per-year hinge reports already on disk to locate *when* the 1780-built hinge vocabulary loses cover, then hand-sort a **fair** gap sample from the low-cover years into: surface drift of an existing hinge / missing hinge / genuinely different (earlier) form. Name gaps; do not mint.
**Done when:** range compare over all five years written; gap sampler is seeded-random + stratified (not first-N); ≥100 labelled gap rows per low-cover year; NOTES filled with a per-class tally + named candidates; `PLAN.md` row marked; `data_io.check` clean.
**Prior:** [`STEPT_graph_a-hinge-matrix-dag.md`](STEPT_graph_a-hinge-matrix-dag.md) (1780 full: path-in-DAG 0.965). Boundary-evolution context: [`docs/formula-boundary-evolution.md`](../../docs/formula-boundary-evolution.md).

## Starting point (already computed, stem `formula_hinge_sequence_<year>`, k=5)

| year | 0 hits | 1 hit | path in DAG |
|---:|---:|---:|---:|
| 1637 | 10.1% | 11.1% | 78.8% |
| 1680 | 12.7% | 7.7% | 79.6% |
| 1720 | 3.4% | 6.1% | 90.6% |
| 1750 | 0.9% | 2.7% | 96.5% |
| 1780 | 0.7% | 2.8% | 96.5% |

Reading: 1750 ≈ 1780; the drop sits **before 1720** (two steps: <1720 and 1720→1750). 1637 and 1680 are the low-cover years.

## Constraint (locked)

- Node vocabulary stays the STEPT_graph_a 35-node set. **No** new hinges in `formula_hinge_candidates`, **no** surface edits, **no** blueprint/`opener_candidates` promotion in this step. Candidates go in NOTES only.
- No year recompute of the matrix/DAG unless a report is missing. (Reports for 1637/1680/1720/1750/1780 exist under `output/`.)
- The current `gap_sample_rows` takes the **first 20 empty + first 20 thin by id** — biased (one stretch of the year) and too small. Do not judge from it.
- Per [no-decision-on-few-cases]: a class verdict needs the tally with a CI, not a handful of rows. If a class has < ~15 rows in a year, report it as "seen", not as a finding.
- Pre-1678 dates: `pd.Period(freq="D")` only, if dates are touched at all.

## Code (small, contained)

1. `formulation/hinge_graph.py::gap_sample_rows` — add `seed: int = 0` and `per_band: int | None`; sample **uniformly at random** within each band (`empty`, `thin`) instead of slicing; default behaviour for the 1780 canonical path may keep `cap=40` but must be random. Add columns `meeting_date` (if available on the sequence/text record) and empty label columns `gap_class`, `surface_note`.
2. A light script `scripts/hinge_gap_sample.py --year Y --per-band N --seed S` that rebuilds **only** the gap sample for a year (load texts + score against the existing catalog; no matrix/DAG/report) and writes `output/formula_hinge_sequence_<year>_gap_sample.xlsx`. If scoring a year is heavy, print the command for the user instead of running it.
3. Tests: sampler is deterministic under a seed, respects `per_band`, and does not return the first-N slice on a sorted fixture.

## You do

```bash
uv run pytest tests/test_hinge_graph.py -q
# five-year compare (light; reads existing report-tables xlsx):
uv run python scripts/prove_hinge_graph_range.py --years 1637,1680,1720,1750,1780
# fair gap samples (user terminal if slow):
uv run python scripts/hinge_gap_sample.py --year 1637 --per-band 60 --seed 0
uv run python scripts/hinge_gap_sample.py --year 1680 --per-band 60 --seed 0
uv run python scripts/hinge_gap_sample.py --year 1720 --per-band 30 --seed 0   # control: smaller residual
uv run python -m data_io.check
```

**Human read:** the three `*_gap_sample.xlsx` files + the range compare HTML. Label `gap_class` per row:

| `gap_class` | meaning | example signal |
|---|---|---|
| `drift` | an existing hinge, older/variant spelling or OCR | `waer op`, `goet gevonden`, `verstaen` |
| `missing` | a recurring scaffold with no node at all | same opening/closing wording across ≥3 rows |
| `other_form` | not the resolution form the vocabulary models (list, presence block, letter copy, fragment) | no seam, no decision clause |
| `noise` | OCR/segmentation junk, too short to judge | — |

Put the drifted surface or the missing wording in `surface_note`.

Fill: `docs/proofs/multi-template-registry/STEPT_graph_b-cross-year-hinge-cover.md`.

## Eval gates (NOTES)

1. Range compare written for all five years; cover table + where the break falls (which year bracket, which bands move).
2. Sampler random + seeded + tested; sample sizes stated per band and year.
3. Per-year `gap_class` tally with Wilson 95% CI; `drift` vs `missing` vs `other_form` compared 1637 / 1680 / 1720.
4. Named candidates: drifted surfaces (with hinge_id) and missing scaffolds (with ≥3 witness ids each). **Not** written to any registry.
5. Which DAG edges/routes change between 1680 and 1750 (from range xlsx), at least the `waar_op` seam and the after-`goedgevonden` fan-out.

## After this step

If `drift` dominates → next step bakes variant surfaces onto existing hinges and re-runs 1637/1680 cover (measure the lift). If `missing` dominates → mint step for the named scaffolds via the `opener_candidates` driver. If `other_form` dominates → a Track S / segmentation question, not a hinge one; record and park. Clear the chat before the next step.
