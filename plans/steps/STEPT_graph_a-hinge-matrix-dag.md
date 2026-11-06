# STEPT_graph_a — Peer lexicon → hinge matrix → first DAGs

**Goal:** Import republic-classification FormulaNode v2 as a **read-only peer lexicon**, seed hinge/spine surfaces (incl. provisional `afgewezen` / `versoeken`), rebuild the 1780 **P(next\|current)** matrix on that holdable node set (no harvest soup), emit the **first weighted composition DAGs** + cover/gap report.
**Done when:** peer fixture + quarry doc registered; fixture matrix/DAG gates green; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean. Year-1780 full run advised for the user (heavy).
**Prior:** [`STEPT_decision_l-mits-role-skim.md`](STEPT_decision_l-mits-role-skim.md); peer quarry [`docs/from-republic-classification.md`](../../docs/from-republic-classification.md).

## Constraint (locked)

- Peer phrases = surfaces / variants only. **No** auto-mint into `formula_templates` / blueprints; **no** fuzzy-tree typology port.
- Node set = hinge ledger (with surfaces) + named spine `opener_candidates` (place mid/after/after_slot) + provisional `afgewezen` / `versoeken`.
- No STEPT1z harvest substring soup.
- `decision_positive` canonic stays **null**; surfaces only.
- DAG edges require `n_adjacent ≥ k` (default **k=5** on year; fixture uses k=1).
- Do not bake more after-slot lefts; do not dual mits soup; do not promote.

## You do

```bash
uv run pytest tests/test_classification_peer_lexicon.py tests/test_hinge_graph.py -q
uv run python scripts/export_classification_peer_lexicon.py   # refresh peer fixture if sibling present
uv run python scripts/prove_hinge_graph.py --fixture-only --seed-hinge-fixture
uv run python -m data_io.check
# year (user; heavy):
# uv run python scripts/prove_hinge_graph.py --year 1780
# uv run python scripts/prove_hinge_graph.py --year 1780 --limit 400   # smoke
```

**Human read:** `formula_hinge_sequence_xlsx` + `formula_hinge_sequence_gap_xlsx` (not the jsonl).

Fill: [`docs/proofs/multi-template-registry/STEPT_graph_a-hinge-matrix-dag.md`](../../docs/proofs/multi-template-registry/STEPT_graph_a-hinge-matrix-dag.md).

## Eval gates (NOTES)

1. Peer fixture loads; mapped rows cite `hinge_id`; unmapped explicit.
2. Quarry doc lists useful paths + do-not-lift.
3. Fixture matrix `row_sum_ok`; ≥1 multi-node path; provisional flagged.
4. DAG + cover metrics written; no auto-mint from gaps or peer names.
5. `decision_positive` has surfaces; canonic null; not merged into `goedgevonden`.

## After this step

Read cover/gaps → name missing hinges or Doc A filler-class branching. Clear the chat before the next step.
