# STEPT_decision_g — Frame → slot-soup (NOTES)

**Status:** fixture **PASS** + year 1780 `--band both --cap 400` **PASS** (2026-10-28).  
**Guide:** [`plans/steps/STEPT_decision_g-spine-slot-soup.md`](../../../plans/steps/STEPT_decision_g-spine-slot-soup.md)  
**Decision:** [`docs/DECISIONS.md`](../../DECISIONS.md) 2026-10-28 *STEPT_decision_g*.

```bash
uv run pytest tests/test_spine_slot_soup.py -q
uv run python scripts/prove_spine_slot_soup.py --fixture-only
uv run python -m data_io.check
uv run python scripts/prove_spine_slot_soup.py --year 1780 --band both --cap 400
```

## Fixture gates

| Band | Scenario | Result |
|------|----------|--------|
| after | mits → slot fills | **PASS** (n=8) |
| after | kept carries exec verb | **PASS** — consentiren / versoeken / **committeeren** / lasten |
| mid | houdende → fills | **PASS** (n=4) |
| mid | kept advertentie / slot | **PASS** — `advertentie [slot]` freq 250 |

### After mits_deesen_slot (appointments recovered)

KEEP consentiren (120), versoeken (88), **committeeren (55)**, lasten (40).

### Mid mid_slot

KEEP `advertentie [slot]` (250). Parks: waarbij fill / houdende dat… / versoek [slot].

## Year 1780 skim (`--band both --cap 400`)

Gates **2/2 after**, **2/2 mid**.

| Band | Frame | Slot soup |
|------|-------|-----------|
| after | stall; extra `dat ten`; 255 slot windows | `dat_slot` KEEP3 (requeste gesonden / pasport content / missive gesteld); `mits_deesen_slot` KEEP2 (consenteeren in 90, versoeken de 77); **park** committeeren 23 / lasten 22 / eligeeren 11 |
| mid | stall; no extra lefts; 195 slot windows | KEEP1 `advertentie.` (626); parks = content |

**Slot lefts proposed (after):** `consenteeren in`, `versoeken de`/`den`, `lasten den`, `committeeren`, `eligeeren`. Mid proposed none.

**Read:** Appointments are present and auto-proposed; year cliff keep-2 only elevates consent/versoeken — committeeren/lasten/eligeeren sit just below the cut (not missing). Mid soup is already collapsed to advertentie mass; no new mid left bake from this skim. One after KEEP is content leakage (`behoeven…pasport`) — do not bake.

## Call

1. Year proves the machine; bake after **slot** lefts next (exec verbs + OCR spellings), not mid.
2. Optional: also bake frame `dat ten`. Clear chat before bake step.
