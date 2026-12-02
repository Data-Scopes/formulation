# Project control overview

**Human navigation map:** [`docs/evidence/control_overview.html`](evidence/control_overview.html)  
**Machine checklist (headlines):** [`PLAN.md`](../PLAN.md)  
**Principles (conflict winner):** [`docs/PRINCIPLES.md`](PRINCIPLES.md)  
**Design north star:** [`docs/resolution-graph-design.md`](resolution-graph-design.md) (object) + [`docs/formula-abstraction-design.md`](formula-abstraction-design.md) (one formula).

Same idea as **trifecta-annotation** `procedure_overview.html` and **republic_sittings** `hard_soft_overview.html`: one glance at tracks, live metrics, waiting-on-human items, and staged WIP — without reading all of `PLAN.md`.

## Regenerate

```bash
uv run python scripts/control_overview_html.py
```

Re-run after a judged step, manifest outputs change, or human skim progress. Stage narratives and recent-decision bullets live in `scripts/control_overview_html.py` (`STAGES`, `DECISIONS`); edit those when the procedure shifts — not on every small step.

After hinge graph runs:

```bash
uv run python scripts/prove_hinge_graph.py --year 1780 --stem formula_hinge_sequence_1780 --report --no-canonical
uv run python scripts/control_overview_html.py
```

The overview page is **HTML only** (no Canvas). The main year DAG is embedded Graphviz SVG; canonical trunks use Mermaid from the browser CDN (offline fallback: open the linked `output/formula_hinge_sequence_<year>-report.html`).

## What is live vs curated

| Source | On the page |
|--------|-------------|
| `formula_templates`, `opener_candidates`, skim xlsx, span-cover / hinge metrics | Tiles and charts |
| `*-waar-op-after{,-medium,-detail}.svg` + full ortho TB | **Composition DAGs** (seam skim + medium + detail, then full year) |
| `output/formula_hinge_sequence_<year>-report.html` | Linked per-year hinge reports (same DAGs + tables) |
| `STAGES` / `SIDE` / `DECISIONS` in the script | Procedure flow + WIP narrative |
| `PLAN.md` | Linked; not auto-parsed (too noisy) |

## Active thread (Nov 2026)

**Track T1** — unknown-first typology on measured openers, growth spine, span-cover, hinge→DAG. **R1 / S1** judged and frozen. **L1 / M1** parked. Sister handoff: [`docs/from-republic-classification.md`](from-republic-classification.md).