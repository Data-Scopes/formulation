"""STEPT_graph_a3: reading lists for the appointment hinge + gapped *sessie … genomen* share.

Scans ``aanstelling_tfidf_harvest`` (casefolded regex, verb forms only) and writes:

- ``formula_hinge_appointment_check_xlsx`` — sheets ``c_welcome_no_sessie`` and
  ``plaets_genomen`` (fair random sample, fixed seed; blank ``is_appointment`` / ``note``)
  plus ``summary`` and ``gapped``.
- ``formula_hinge_appointment_check_metrics`` — population counts and gapped share per period.

Usage:
    uv run python scripts/build_appointment_hinge_check.py [--n 40] [--seed 42]
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from data_io import load, resolve
from data_io.jsonl_io import save_semi_structured
from formulation.hinge_graph import WELKOM_SESSIE_WORDINGS

LOGICAL_XLSX = "formula_hinge_appointment_check_xlsx"
LOGICAL_METRICS = "formula_hinge_appointment_check_metrics"

_C_FORMS = tuple(s for s in WELKOM_SESSIE_WORDINGS["welcome"] if "c" in s)
_K_FORMS = tuple(s for s in WELKOM_SESSIE_WORDINGS["welcome"] if "c" not in s)


def _alt(forms: tuple[str, ...]) -> str:
    return r"\b(?:" + "|".join(re.escape(f) for f in sorted(forms, key=len, reverse=True)) + r")\b"


RE_C = _alt(_C_FORMS)
RE_K = _alt(_K_FORMS)
RE_SESSIE = r"\bsess?ie\s+geno{1,2}men\b"
RE_SESSIE_GAPPED = r"\bsess?ie(?:\s+\S+){1,2}\s+geno{1,2}men\b"
RE_PLAETS = r"\bpla(?:etse?|atse?)\s+geno{1,2}men\b"


def _context(text: str, pattern: str, width: int = 160) -> str:
    m = re.search(pattern, text)
    if m is None:
        return text[: 2 * width]
    a, b = max(0, m.start() - width), min(len(text), m.end() + width)
    return ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")


def _sample(df: pd.DataFrame, pattern: str, n: int, seed: int) -> pd.DataFrame:
    s = df.sample(n=min(n, len(df)), random_state=seed).sort_values(["year", "id"])
    return pd.DataFrame(
        {
            "id": s["id"].astype(str),
            "year": s["year"],
            "context": [_context(t, pattern) for t in s["text_cf"]],
            "is_appointment": "",
            "note": "",
        }
    )


def _period(year: pd.Series) -> pd.Series:
    start = (year // 25) * 25
    return start.astype(str) + "–" + (start + 24).astype(str)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args(argv)

    df = load("aanstelling_tfidf_harvest")[["id", "year", "resolutions_text"]]
    df = df.assign(text_cf=df["resolutions_text"].fillna("").astype(str).str.casefold())
    txt = df["text_cf"]
    has_c = txt.str.contains(RE_C, regex=True)
    has_k = txt.str.contains(RE_K, regex=True)
    has_sessie = txt.str.contains(RE_SESSIE, regex=True)
    has_gapped = txt.str.contains(RE_SESSIE_GAPPED, regex=True)
    has_plaets = txt.str.contains(RE_PLAETS, regex=True)

    pop1 = df[has_c & ~has_k & ~has_sessie]
    pop2 = df[has_plaets]
    list1 = _sample(pop1, RE_C, args.n, args.seed)
    list2 = _sample(pop2, RE_PLAETS, args.n, args.seed)

    # gapped = sessie … genomen with 1–2 words between and no contiguous form
    gapped_only = has_gapped & ~has_sessie
    per = (
        pd.DataFrame({"period": _period(df["year"]), "contiguous": has_sessie, "gapped_only": gapped_only})
        .groupby("period", as_index=False)[["contiguous", "gapped_only"]]
        .sum()
    )
    per = per.assign(gapped_share=per["gapped_only"] / (per["contiguous"] + per["gapped_only"]).where(lambda s: s > 0))

    summary = pd.DataFrame(
        [
            {"population": "c_welcome", "n": int(has_c.sum())},
            {"population": "k_welcome", "n": int(has_k.sum())},
            {"population": "sessie_genomen", "n": int(has_sessie.sum())},
            {"population": "c_welcome_no_k_no_sessie", "n": len(pop1)},
            {"population": "plaets_genomen", "n": len(pop2)},
            {"population": "sessie_gapped_only", "n": int(gapped_only.sum())},
        ]
    )

    xlsx_path = Path(resolve(LOGICAL_XLSX))
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(xlsx_path) as writer:
        list1.to_excel(writer, sheet_name="c_welcome_no_sessie", index=False)
        list2.to_excel(writer, sheet_name="plaets_genomen", index=False)
        summary.to_excel(writer, sheet_name="summary", index=False)
        per.to_excel(writer, sheet_name="gapped", index=False)

    save_semi_structured(
        [
            {"kind": "population", **r} for r in summary.to_dict(orient="records")
        ]
        + [{"kind": "gapped", **r} for r in per.to_dict(orient="records")]
        + [{"kind": "sample", "seed": args.seed, "n": args.n}],
        logical_name=LOGICAL_METRICS,
        script=__file__,
    )
    print(summary.to_string(index=False))
    print(per.to_string(index=False))
    print(f"reading lists → {xlsx_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
