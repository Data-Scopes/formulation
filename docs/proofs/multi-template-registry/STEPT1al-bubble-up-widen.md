# STEPT1al — Bubble-up widen (NOTES)

**Status:** fixture **PASS** + year **1780 recorded** (2026-10-27); no `--propose-openers`.  
**Guide:** [`plans/steps/STEPT1al-bubble-up-widen.md`](../../../plans/steps/STEPT1al-bubble-up-widen.md)  
**Prior:** [`STEPT1ak-emergent-medoid-cliff.md`](STEPT1ak-emergent-medoid-cliff.md)

```bash
uv run pytest tests/test_bubble_up_widen.py tests/test_emergent_medoid_cliff.py -q
uv run python scripts/prove_bubble_up_widen.py --fixture-only
uv run python scripts/prove_bubble_up_widen.py --year 1780
uv run python -m data_io.check
```

## Intent

Widen STEPT1ak dual-arm POC to **three empty-band soups** (`voordracht` / `conclusie` / `residual`). Same locked settings: `char_wb` 3–5, thr **0.45**, cliff first rel-gap ≥ **0.50**, `[slot]` on cluster keys. Durable inventory → optional `opener_candidates` pocket proposes (canonic null). No mint / no EM / no DAG.

## Fixture gates

6/6 PASS (see prior fill). Fixture cliffs can keep >1 when the first ≥0.50 gap is deeper.

## Year run (1780, uncapped empty-band)

| Pocket | n_medoids | cliff kept | Reading |
|--------|----------:|-----------:|---------|
| voordracht | 10 | **3** | Provincial *gedeputeerden* (41) + praeses (23, size 12) + *aanweesende* provincial cousin (12) — still **2 discourse moves**; r03 ≈ slot leak |
| conclusie | 16 | **11** | **Untrustworthy** — litigant/procureur names after *conclusie van …* split the cliff; one skeleton, not 11 types |
| residual | 63 | **2** | *by resumtie gedelibereert…* (19) worth noticing; *17 ynde… geexhibeert* (18) = OCR junk |

Wrote `emergent_formula_medoids` / `_metrics` (89 rows). **No propose.**

## Call

1. Method widen **ships**; year inventory is diagnostic, not a naming list.
2. **Do not** `--propose-openers` on this dump.
3. **Steer (2026-10-27):** `Op de Conclusie van …` (and bare `de Conclusie van …`) = useful **skeleton** for the `conclusie_handen` pocket — not 11 medoid types. Party/procureur tails after `van` are slots. Next code: conclusie `[slot]` mask → re-cliff → then human name canonic. Voordracht → existing 2-type steer. Residual OCR park; optional later *resumtie*.
4. Form-lexicon schema (B) and EM/DAG stay parked.

Clear the chat before the next step.
