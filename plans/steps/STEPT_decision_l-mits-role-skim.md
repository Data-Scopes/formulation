# STEPT_decision_l — Mits role skim (mechanism first; human labels last)

**Goal:** Emit a human **xlsx** of year-1780 **`mits_deesen_slot`** medoids from `spine_slot_medoids` so the **decision × sequel mix** can be labeled after the mechanism is visible. Primary human field = `human_role`. No bake / dual cliff / auto-role / naming this step.
**Done when:** `spine_mits_role_skim_xlsx` registered; emit gates green; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean. Human role fill may complete in this chat or the next.
**Prior:** [`STEPT_decision_k-mits-parks-skim.md`](STEPT_decision_k-mits-parks-skim.md) closed without bake — mix recorded.

## Constraint (locked)

- Skim **`mits_deesen_slot` only**.
- **Mechanism first:** rows show cliff mass (kept/park, freq, norm, variants). Role labels do **not** invent typology; they name what the fill does in the clause after `mits deesen`.
- **Classification last and human:** `human_role` blank on emit. Agent may propose roles in NOTES/chat **after** emit; human accepts / edits / rejects. Never write proposals into the xlsx on emit.
- Do **not** bake lefts, dual-cliff by role, mutate templates, or promote blueprints.
- Do **not** name (`human_steer` blank unless merge/OCR twin while labeling).
- Human surface = **xlsx**; jsonl = machine-only.

## Mechanism (what to look at)

After `mits deesen`, the slot fill is either:

| Mechanism | What it does in the resolution | Surface examples (witnesses, not a closed list) |
|-----------|--------------------------------|--------------------------------------------------|
| **decision** | States the SG stance / grant / refuse / declare | `consenteeren`, `accordeeren`, `approbeeren`, … |
| **sequel** | Follow-on execution after decide (ask, commit, charge, appoint, …) | `versoeken`, `committeeren`, `lasten`, `eligeeren`, … |
| **content** | Thin / non-head fill — not clearly either | e.g. toe-te-leggen pocket, stump |
| **undecided** | Reviewed; mechanism unclear |

Cliff KEEP already spans both mechanisms (`consenteeren` + `versoeken`). That is the mix k recorded — not a single formula type.

## `human_role` vocabulary

| Value | Meaning |
|-------|---------|
| `decision` | Stance / decision head |
| `sequel` | Follow-on action head |
| `content` | Not a decision or sequel head |
| `undecided` | Reviewed, no call |
| *(blank)* | Not reviewed |

## `human_steer` (secondary — leave blank by default)

Same vocab as j/k (`name` / `park` / `merge` / `split` / `undecided`). Use only for merge/OCR twins while labeling. **No naming this step.**

## You do

```bash
uv run pytest tests/test_spine_mits_role_skim.py -q
uv run python scripts/prove_spine_slot_soup.py --skim-mits-role-only
uv run python -m data_io.check
```

Prerequisite: year `spine_slot_medoids` on disk.

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_l-mits-role-skim.md`](../../docs/proofs/multi-template-registry/STEPT_decision_l-mits-role-skim.md).

## Eval gates (NOTES)

1. Skim rows = `mits_deesen_slot` only.
2. ≥1 row; `human_role` / steer / note blank on emit; guide documents mechanism + vocab.
3. No bake / dual cliff / auto-role / template mutation.
4. Reading surface = `spine_mits_role_skim_xlsx` (not the jsonl).

## After this step

Human fills `human_role` (optionally against agent proposals in NOTES). Naming / dual soup only after roles are human-locked. Clear the chat before the next step.
