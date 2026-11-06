# STEPT_decision_g — Frame lefts → slot-soup (mid + after)

**Goal:** One shared machine for both bands: propose/use **frame** lefts → extract **fills** → cliff the slot soup (execution under after; content under mid). Appointments (`committeeren` / `eligeeren`) recover in the mits-te fill soup.
**Done when:** fixture gates PASS for mid + after; datasets registered; NOTES filled; `PLAN.md` + milestone + DECISIONS updated; `data_io.check` clean.
**Prior:** STEPT_decision_f spine left bake; year skim patterns.

## Constraint (locked)

- Same algorithm mid/after — only baked lefts + auto-safe lists differ.
- Frame pass ≠ execution typology; slot soup is where exec/content formulas bubble.
- No blueprint / measure / mint this step.
- Year smoke optional (user runs).

## You do

```bash
uv run pytest tests/test_spine_slot_soup.py tests/test_after_decision.py tests/test_mid_band.py -q
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python -m data_io.check
# year:
# uv run python scripts/prove_spine_slot_soup.py --year 1780 --band both --cap 400
```

Fill: [`docs/proofs/multi-template-registry/STEPT_decision_g-spine-slot-soup.md`](../../docs/proofs/multi-template-registry/STEPT_decision_g-spine-slot-soup.md).

## Eval gates (NOTES)

1. After: mits windows → slot fills; kept carries committeeren/consentiren/versoeken/lasten.
2. Mid: houdende → fills; kept carries advertentie / slotted content.
3. Outputs: `spine_slot_medoids` / `_metrics` / `spine_left_candidates`.

## After this step

Year slot skim; bake new auto-safe frame/slot lefts; clear chat before next step.
