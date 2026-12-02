# STEPT_graph_a2 — Hinge surface fixes (NOTES)

**Status:** **done** (2026-12-02). Code `fcb6fa0`; re-score of 1637 / 1680 / 1720 / 1750 / 1780 `1697866`.
**Guide:** [`plans/steps/STEPT_graph_a2-hinge-surface-fixes.md`](../../../plans/steps/STEPT_graph_a2-hinge-surface-fixes.md)
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-12-02 *STEPT_graph_a2*.
**Prior:** [`STEPT_graph_a`](STEPT_graph_a-hinge-matrix-dag.md). **Next:** [`STEPT_graph_b`](../../../plans/steps/STEPT_graph_b-cross-year-hinge-cover.md).

```bash
uv run pytest tests/test_hinge_graph.py tests/test_formula_hinge_ledger.py tests/test_classification_peer_lexicon.py tests/test_hinge_graph_draw.py -q   # 32 passed
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture                                                                          # row_sum_ok
uv run python scripts/prove_hinge_graph.py --year <Y> --stem formula_hinge_sequence_<Y> --report --no-canonical                                          # 5 years
uv run python scripts/draw_plain_hinge_figure.py --year 1780 --n-min 60
uv run python scripts/draw_plain_coverage_figure.py
```

Before = backup of the STEPT_graph_a stems (`output/_backup_pre_graph_a2_2026-12-02/`). Sequence-level tallies (gates 1–3) were recomputed from `run_year_hinge_matrix` with the fixed code; node counts and cover come from the stem xlsx (`edges.n_from`, `cover`).

## What changed

1. `waar_op` = **deliberation only**. Bare `WAAR op` / `waer op` / `waarop` / `waerop` is a shared lead-in, no longer a surface of any hinge (stripped in `apply_hinge_surface_seeds`, so a stale ledger cannot re-add it); canonic `WAAR op gedelibereert`. *WAAR op geen resolutie is gevallen* (+2 variants) → `geen_resolutie`.
2. `WAAR_OP_WORDINGS`: `waar_op_gedelibereert` and `na_voorgaende_deliberatie` (*na / nae / naer / naar (voorgaende) deliberatie*; the peer list also adds *nae rype / naer rijpe deliberatie*, accepted). Each `waar_op` hit carries `wording`; sequence rows carry `waar_op_wording`. Peer `deliberatie_hinge` → `waar_op`, *in deliberatie gele\** excluded.
3. `print_caps_marks`: sentence-initial all-caps tokens (≥2 letters) → `caps_marks` per row; metrics `frac_caps_any`, `frac_caps_waar`. Layout only.

## Gate 1 — lead-in no longer counted as deliberation: **PASS**

| year | `waar_op` hits followed by *geen resolutie* | edge `waar_op → geen_resolutie` before → after | `geen_resolutie` resolutions before → after |
|---:|---:|---:|---:|
| 1637 | 0 | 14 → 14 | 287 → 287 |
| 1680 | 0 | 1 → 0 | 775 → 775 |
| 1720 | 0 | 1,002 → 3 | 1,109 → 1,109 |
| 1750 | 0 | 1,064 → 3 | 1,114 → 1,116 |
| 1780 | 0 | **742 → 2** | 748 → 748 |

The `geen_resolutie` count did not move: the null decision was already found by `geen resolutie`; only the spurious `waar_op` in front of it is gone. The 1637 edge (14) is a genuine deliberation followed by no decision.

## Gate 2 — deliberation by wording: **PASS**

Resolutions with a `waar_op` hit (one per resolution):

| year | before | after | `waar_op_gedelibereert` | `na_voorgaende_deliberatie` |
|---:|---:|---:|---:|---:|
| 1637 | 759 | **1,316** | 638 | **678** |
| 1680 | 1,564 | 1,660 | 1,497 | 163 |
| 1720 | 2,703 | 1,833 | 1,603 | 230 |
| 1750 | 2,488 | 1,614 | 1,404 | 210 |
| 1780 | 2,373 | 1,831 | 1,561 (expected ~1,540) | 270 |

- Printed years drop: that is the removed lead-in (≈ the gate-1 edge counts).
- **1637 nearly doubles:** *Is nae voorgaende deliberatie goetgevonden ende verstaen* is the *main* deliberation wording in 1637 (678 vs 638); it also precedes *affgeslagen*. First direct measurement of the wording gap STEPT_graph_b is about: the formula was there, in other words.
- Surfaces hit (spot check): 1637 — `nae voorgaende deliberatie` 646, `naer voorgaende deliberatie` 21, `naer deliberatie` 10, `nae deliberatie` 1; 1780 — `na voorgaande deliberatie` 264, `na deliberatie` 6. Six random contexts per year read: all genuine (*… Is nae voorgaende deliberatie goetgevonden ende verstaen …*, *… IS na voorgaande deliberatie goedgevonden en verstaan, dat …*).

## Gate 3 — wording × opener: **PASS** (1780 reproduces the classification check)

Share of `waar_op` resolutions using `na_voorgaende_deliberatie`, by first opener hinge in the resolution (n = resolutions with a `waar_op` hit; n < 15 = "seen", no share):

| opener | 1637 | 1680 | 1720 | 1750 | 1780 |
|---|---|---|---|---|---|
| `requeste_op_de` (*Op de Requeste*) | seen (1) | seen (1) | **0.78** (162) | **0.77** (141) | **0.88** (161) |
| `requeste` (*Requeste van*) | 0.65 (189) | 0.19 (81) | 0.18 (74) | 0.23 (26) | 0.31 (26) |
| `missive` | 0.12 (366) | 0.01 (472) | 0.01 (598) | 0.01 (718) | 0.003 (685) |
| `advies` / `rapport` | — | seen (1) | — | 0.00 (18) | 0.00 (69) |
| other | 0.67 (760) | 0.13 (1,105) | 0.08 (999) | 0.12 (711) | 0.13 (890) |

- 1780: 0.88 / 0.003 matches the classification-based check (0.88 / 0.01).
- In print the wording is a **track marker** for *Op de Requeste*. In 1637 it is the general deliberation wording (0.65–0.67 outside letters) and marks no track; 1680 already looks like print. The specialisation into a track marker is itself a regularisation result — input for STEPT_graph_b, not a claim here (two hand years only).

## Gate 4 — print capitals: **PASS** (layout feature)

| | 1637 | 1680 | 1720 | 1750 | 1780 |
|---|---:|---:|---:|---:|---:|
| `frac_caps_any` | 0.000 | 0.005 | 0.919 | 0.789 | 0.948 |
| `frac_caps_waar` | 0.000 | 0.000 | 0.792 | 0.661 | 0.803 |

Hand ≈ 0, print ≥ 0.75. 1680's 0.005 is likely Roman numerals at a sentence start (counted by the rule). Recorded only; not used for cover, matching or any hand-vs-print comparison.

## Gate 5 — cover sanity: **PASS**

| year | path in DAG before → after | 0 hits | 1 hit |
|---:|---|---|---|
| 1637 | 0.788 → **0.822** | 0.101 → 0.096 | 0.111 → 0.082 |
| 1680 | 0.796 → 0.805 | 0.127 → 0.125 | 0.077 → 0.069 |
| 1720 | 0.906 → 0.906 | 0.034 → 0.018 | 0.061 → 0.077 |
| 1750 | 0.965 → 0.977 | 0.009 → 0.007 | 0.027 → 0.016 |
| 1780 | 0.965 → 0.973 | 0.007 → 0.009 | 0.028 → 0.018 |

No year drops (gate: ≤ 1 pt). 1780 0-hits +5 resolutions whose only hit was the bare lead-in. Figures redrawn (`output/formula_hinge_sequence_1780-plain.*`, `output/formula_hinge_sequence_coverage-1637-1780-plain.*`); the "Whereupon" box now shows deliberation only. Plain labels corrected in the same pass: *verwelkomt* = "Newly appointed member welcomed", *houdende advertentie* = "Reporting"; coverage figure titled *Persistent formulas, changing surface forms*.

## Gate 6 — docs: **done**

DECISIONS entry 2026-12-02; overlap table in [`docs/from-republic-classification.md`](../../from-republic-classification.md) updated (`deliberatie_hinge` → `waar_op`; "formula" / "formula track").

## Left for STEPT_graph_b

- 1720 `goedgevonden` 504 (16%) vs classification 59%: matcher fault, untouched here.
- Track-specific wordings beyond `na voorgaende deliberatie` are the main thing to look for.
- `waar_op_wording` takes the first `waar_op` hit per resolution; multi-deliberation resolutions are rare but not counted twice.
