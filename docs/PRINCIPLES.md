# Principles that win

This page is the only model for what a formula is and how typology grows
(Track T). A step rule, sieve, bake list, fold flag, or NOTES call loses when
it conflicts with it.

Retrieval tracks R and L, and span harness S, keep their own stop decisions.

## 1. A formula is a formula-in-effect

A stretch counts only if **all** hold:

1. **Recurrence** — formulaicity is repetition. A hapax is not a formula.
2. **Skeleton** — a reduced hinge under spelling and OCR drift. Fillers do not define the type.
3. **Function** — a procedural move (open, refer, decide, resume, …). Topic content does not.
4. **Composition** — a short block or a longer chain, contiguous or gappy.
5. **Position interprets** — the same skeleton can do different work by zone. Place does not create formulaicity.

## 2. Three things are real

| Real | What it is |
|------|------------|
| **Hinge** | Minimal recurring skeleton with a discourse function. Form. |
| **Composition** | Ordered hinges, sometimes gappy. Procedural content of the resolution. |
| **Named template** | A human claim that a hinge (rarely a frozen composition) is a catalogue type. |

A variant, surface, spelling, or slot filler is not a type. NER tags and
`proposition_type` are a different axis. They do not become a `template_id`.

**Catalogue band (18c procedural)** is a sanity check: about 15–30 hinges and
25–50 named types. Six opener blueprints is opener-biased. Hundreds of named
ids oversplit. Fold-family counts are archaeology. The band is not a quota.

### Hinge vs spine

| Term | Kind | Meaning |
|------|------|---------|
| **Hinge** | Ontology | The real form unit: recurring skeleton + procedural function. Lives in the hinge ledger (`goedgevonden`, `waar_op`, `missive`, …). Types are (usually) named hinges. |
| **Spine** | Growth order | The path along which typology is grown: **decision start → mid → after decision** (§8). Not a second species of formula. |
| **`spine_*` in code** | Provenance label | Named carriers / slot lefts harvested on that growth path (`houdende`, `mits_deesen_te`, `dat_ten`, … via `opener_candidates`). Same composition graph as hinges; the prefix marks how they entered the inventory, not a weaker ontology. |

Do not treat “spine” as “almost-hinge.” A spine node that a human names is a hinge (or a frozen composition). Until named, it is inventory on the growth path.

## 3. Witnesses are not formulas

These attest recurrence, straddles, or chains. They do not mint types:

- 5-gram harvest, fold families, overlap edges, sequence-matrix nodes
- cliff medoids and slot-soup keeps
- residual and stall queues

STEPT1aa–ag outputs stay candidate archaeology.

**Too wide** (more than one move): split at the function boundary and keep the
long string as composition evidence. **Too short** (less than a move): glue,
tail, or name as F1b of an existing hinge.

## 4. A human names

Metrics, clusters, cliffs, and soft scores propose. A human writes the name.

- No auto-mint, no auto-promote, no auto-merge.
- Skim sheets stay blank until a human fills them. Undecided beats a wrong merge.
- Near / mid / far is adjudication after a canonic exists. Mid does not mint or merge.
- A name needs more than one thin year. Single-year pockets stay parked.
- A baked slot left (`van [slot]`, a carrier, an OCR alias) is a cutoff, not a type.

Humans read the skim workbook. JSONL and parquet stay the machine store.

## 5. Science uses the canonical form

The exemplar (canonic) is the join key for typology, sequence nodes, and counts.
Members are skim evidence. Zone and length are not a role.

## 6. Unmarked until named

Default is unmarked. Discovery in a cue-bounded window treats the existing
catalogue as absent: prior hinges, blueprints, and `opener_candidates` are not
the search frame and not the naming frame.

After a name exists, compare witnesses to it. That comparison is not a
discovery method.

## 7. Lock the object, then the finder

Name the cue’s role first (decision-start, mid carrier, after-decision move).
Only then soften the matcher: exact string, then surface list, then
character-tolerant search. Cliff rank measures alikeness. Embeddings are a
residual check after naming. Period and HTR are finding problems.

## 8. Growth follows the spine

The **spine** is the growth order (see §2 hinge vs spine), not a formula class.

Order: **decision start → mid (opening to decision) → after decision.**
Opening span-cover is inventory.

A seam ends the formula. What follows the seam is the next stage, not a second
type of the same formula. The locked 18c instance — decide-start ends at
`goedgevonden en verstaan`; `, dat` / `, mits deesen` are the transition — lives
in [`DECISIONS.md`](DECISIONS.md) (2026-10-27). The strings are not the
definition of “decision.”

## 9. Supersede, don’t stack

When a principle overturns a local rule, mark that rule superseded and point
here. Do not leave the old rule silently in force beside the new one.

## Where the rest lives

| Page | Role |
|------|------|
| [`formula-conceptual-overview.md`](formula-conceptual-overview.md) | Essay and lineage |
| [`template-design-questions.md`](template-design-questions.md) | Open questions |
| [`DECISIONS.md`](DECISIONS.md) | Trail, including superseded local rules |
| [`PLAN.md`](../PLAN.md) | Which step is active |
