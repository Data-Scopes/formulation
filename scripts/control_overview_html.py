"""One-page control overview for formulation (Rik, 17 Nov 2026).

Visual state-of-affairs + WIP, on the model of trifecta-annotation ``procedure_overview.html`` and
republic_sittings ``hard_soft_overview.html``. Live tiles read manifest outputs; stage narrative is
curated in STAGES below.

    uv run python scripts/control_overview_html.py   # -> docs/evidence/control_overview.html
"""

from __future__ import annotations

import html
import re
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

from data_io import load_jsonl, resolve

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "evidence"
OUT_DIR = ROOT / "output"
DAG_DOC = ROOT / "docs" / "proofs" / "multi-template-registry" / "STEPT_graph_a-dags.md"
PRIMARY_HINGE_YEAR = 1780

# state: done | working | question | parked | out
STAGES = [
    (
        "Corpus + manifest",
        "done",
        "``resolutions_flat`` and gold joins via ``data_io``; provenance on pipeline writes.",
        "Local paths only in ``data_manifest.local.toml``.",
        "docs/DATA.md",
    ),
    (
        "Whole-resolution retrieval",
        "done",
        "R1 aanstelling: TF-IDF judged, selection frozen. L1 missive receipt: holdout gate closed.",
        "L3 harvest parked; R2 pre-1705 expansion deferred.",
        "plans/milestones/R1-aanstelling-retrieval.md",
    ),
    (
        "Span boundary evolution (S1)",
        "done",
        "TF-IDF windows → Smith–Waterman → DAG; stop before GysBERT.",
        "Registry stub ``formula_templates`` is the boundary harness for 18c framing.",
        "docs/formula-boundary-evolution.md",
    ),
    (
        "Measured formula types + blueprints",
        "working",
        "Six blueprint openers on 1780 (requeste dual-opener, missive, advies, appointment, rapport, …).",
        "ES gold re-pinned 2026-10-21; full re-fetch of three ``*_es_gold`` sets still owed.",
        "docs/formula-abstraction-design.md",
    ),
    (
        "Growth spine (decision start → mid → after)",
        "done",
        "Seam at ``goedgevonden en verstaan``; baked mid/after slot lefts through STEPT_decision_i.",
        "Park skims reviewed (dat / mits / mits-role); no new bakes without human call.",
        "docs/PRINCIPLES.md",
    ),
    (
        "Span-cover inventory",
        "working",
        "Iterative cover → uncovered → bake/list-fill; 1780 plant uncovered ~10.7% after stall.",
        "Stall queue parked (thin heads); opening inventory = growth edge, not 5-gram archaeology.",
        "plans/steps/STEPT1ap-span-cover-iterate.md",
    ),
    (
        "Hinge matrix + resolution DAG",
        "working",
        "Peer lexicon from republic-classification; P(next|current) + first weighted DAGs.",
        "Multi-year smokes in proof reports; extend matrix when the active step needs a new year.",
        "docs/resolution-graph-design.md",
    ),
    (
        "FormulaSearch path (M1)",
        "parked",
        "``formula_detection`` adapters wired; sample corpus step not opened.",
        "Not the harness for Track T; resume only when S/T pauses.",
        "plans/milestones/M1-first-slice.md",
    ),
]

STATE = {
    "done": ("✓", "done"),
    "working": ("●", "in progress"),
    "question": ("?", "open question"),
    "parked": ("‖", "parked"),
    "out": ("–", "not started"),
}

SIDE = [
    ("Presence lists 1630–1704", "out", "session JSON harvest", "plans/presence-lists-1630-1704-side-plan.md"),
    ("R2 pre-1705 aanstelling", "out", "615 keeps as expansion exemplars", "plans/milestones/R2-pre1705-aanstelling-expansion.md"),
    ("S1 17c requeste templates", "parked", "after 18c framing stable", "plans/deferred/S1-17c-requeste-templates.md"),
    ("Neural span eval (GysBERT)", "parked", "after STEPS4 stop", "plans/deferred/S1-neural-span-eval.md"),
    ("5-gram family fold ladder", "parked", "archaeology; not growth edge", "docs/DECISIONS.md"),
]

MILESTONES = [
    ("R1 aanstelling", "done"),
    ("R2 pre-1705", "out"),
    ("L1 missive", "parked"),
    ("S1 boundaries", "done"),
    ("M1 FormulaSearch", "parked"),
    ("T0 typology profile", "done"),
    ("T1 unknown-first", "working"),
]

DECISIONS = [
    ("2026-10-21", "ES index re-pin", "Resolution ids stable on full_resolutions-2025-02-20; recheck improves all three openers"),
    ("2026-10-26", "Formula-in-effect ontology", "Hinge witnesses; fold/5-gram ladder parked as archaeology"),
    ("2026-11", "Growth spine locked", "Decision start → mid → after; span-cover = iterative inventory"),
    ("2026-11", "STEPT_graph_a", "Peer lexicon + hinge DAG; 1780 path-in-DAG ~0.965 (proof NOTES)"),
    ("2026-11", "Span-cover iterate", "1780 U 0.297→0.107 then stall; queue human-name-or-park"),
]


def esc(s: object) -> str:
    return html.escape(str(s))


def git(*args: str, cwd: Path = ROOT) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10
        ).stdout.strip()
    except Exception:
        return ""


def _load_jsonl_logical(name: str) -> list[dict]:
    try:
        path = Path(resolve(name))
    except Exception:
        return []
    if not path.is_file():
        return []
    return load_jsonl(path)


def template_stats() -> tuple[int, int, dict[str, int]]:
    rows = _load_jsonl_logical("formula_templates")
    by_role = Counter(r.get("role") for r in rows)
    n_blue = int(by_role.get("blueprint", 0))
    return len(rows), n_blue, dict(by_role)


def opener_stats() -> tuple[int, Counter[str], int]:
    rows = _load_jsonl_logical("opener_candidates")
    status = Counter(r.get("status") for r in rows)
    pending = sum(
        1
        for r in rows
        if r.get("status") in {"pocket", "named", "measured"}
        and not (r.get("a_verdict") or r.get("promote_verdict"))
    )
    return len(rows), status, pending


def skim_progress() -> tuple[int, int] | None:
    try:
        path = Path(resolve("formula_hinge_witness_skim_xlsx"))
    except Exception:
        return None
    if not path.is_file():
        return None
    df = pd.read_excel(path)
    col = next((c for c in df.columns if str(c).strip() == "human_keep"), None)
    if col is None:
        return None
    filled = df[col].notna() & (df[col].astype(str).str.strip() != "")
    return int(filled.sum()), len(df)


def span_cover_bar() -> tuple[str, float | None, int | None]:
    rows = _load_jsonl_logical("span_cover_iterate_metrics")
    if not rows:
        rows = _load_jsonl_logical("span_cover_metrics")
    if not rows:
        return "<p class='sub'>No span-cover metrics on disk.</p>", None, None
    last = rows[-1]
    plant = last.get("final_plant") or last
    ff = float(plant.get("frac_formula", 0))
    fs = float(plant.get("frac_slot", 0))
    fu = float(plant.get("frac_uncovered", 0))
    stall = last.get("n_stall_queue")
    W, H, L, R, T, B = 420, 72, 0, 0, 8, 4
    x = lambda v: L + (W - L - R) * v
    parts = [
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="1780 span-cover token fractions">',
        f'<rect class="bar s1" x="{L}" y="{T}" width="{x(ff) - L:.1f}" height="28" rx="3"><title>formula {ff:.1%}</title></rect>',
        f'<rect class="bar s2" x="{x(ff):.1f}" y="{T}" width="{x(ff + fs) - x(ff):.1f}" height="28" rx="3"><title>slot {fs:.1%}</title></rect>',
        f'<rect class="bar s3" x="{x(ff + fs):.1f}" y="{T}" width="{x(1) - x(ff + fs):.1f}" height="28" rx="3"><title>uncovered {fu:.1%}</title></rect>',
        f'<text class="axis" x="{L}" y="{H - 2}" text-anchor="start">formula {ff:.0%}</text>',
        f'<text class="axis" x="{W / 2}" y="{H - 2}" text-anchor="middle">slot {fs:.0%}</text>',
        f'<text class="axis" x="{W - R}" y="{H - 2}" text-anchor="end">uncovered {fu:.0%}</text>',
        "</svg>",
    ]
    return "".join(parts), fu, int(stall) if stall is not None else None


def _hinge_cover_year(year: int) -> dict[str, float] | None:
    path = OUT_DIR / f"formula_hinge_sequence_{year}-report-tables.xlsx"
    if not path.is_file():
        return None
    try:
        cover = pd.read_excel(path, sheet_name="cover")
    except Exception:
        return None
    out: dict[str, float] = {}
    for _, row in cover.iterrows():
        band = str(row.get("band", "")).strip()
        frac = row.get("fraction")
        if pd.notna(frac):
            out[band] = float(frac)
    return out or None


def hinge_tile() -> tuple[str, str]:
    for year in (PRIMARY_HINGE_YEAR,):
        cov = _hinge_cover_year(year)
        if cov and "path in DAG" in cov:
            return f"{cov['path in DAG']:.0%}", f"year {year} · path-in-DAG"
    rows = _load_jsonl_logical("formula_hinge_sequence_metrics")
    if not rows:
        return "—", "no metrics"
    m = rows[-1]
    year = m.get("year", "?")
    path_frac = m.get("frac_path_in_dag")
    if path_frac is not None:
        return f"{float(path_frac):.0%}", f"year {year} · path-in-DAG"
    return str(year), "latest hinge smoke"


def _hinge_years_with_svg() -> list[int]:
    years: list[int] = []
    for path in sorted(OUT_DIR.glob("formula_hinge_sequence_*-ortho-colored-tb.svg")):
        m = re.match(r"formula_hinge_sequence_(\d{4})-ortho-colored-tb\.svg$", path.name)
        if m:
            years.append(int(m.group(1)))
    return sorted(years)


def _inline_svg_file(path: Path, caption: str) -> str:
    if not path.is_file():
        return ""
    raw = path.read_text(encoding="utf-8")
    return f'<figure class="dag-fig"><figcaption>{esc(caption)}</figcaption>{raw}</figure>'


def _inline_hinge_svg(year: int) -> str:
    overview = OUT_DIR / f"formula_hinge_sequence_{year}-ortho-colored-tb.svg"
    if not overview.is_file():
        avail = _hinge_years_with_svg()
        year = avail[-1] if avail else year
        overview = OUT_DIR / f"formula_hinge_sequence_{year}-ortho-colored-tb.svg"
    parts: list[str] = []
    for suffix, label in (
        ("", f"{year} · decide seam skim (<code>waar_op</code> → after)"),
        (
            "-medium",
            f"{year} · decide seam medium (more arms, no mid/open loops)",
        ),
    ):
        block = _inline_svg_file(
            OUT_DIR / f"formula_hinge_sequence_{year}-waar-op-after{suffix}.svg",
            label,
        )
        if block:
            parts.append(block)
    block = _inline_svg_file(
        overview,
        f"{year} · full composition (open → mid → decide → after)",
    )
    if block:
        parts.append(block)
    if not parts:
        return "<p class='sub'>No overview SVG — run prove_hinge_graph for this year with <code>--report</code>.</p>"
    return "\n".join(parts)


def _parse_mermaid_trunks(md_path: Path) -> list[tuple[str, str]]:
    """Canonical trunk diagrams from STEPT_graph_a-dags.md (skip §1 — graphviz overview)."""
    if not md_path.is_file():
        return []
    blocks = re.split(r"\n##\s+", md_path.read_text(encoding="utf-8"))
    out: list[tuple[str, str]] = []
    for block in blocks[1:]:
        title = block.split("\n", 1)[0].strip()
        if title.startswith("1."):
            continue
        mm = re.search(r"```mermaid\n(.*?)```", block, re.DOTALL)
        if mm:
            out.append((title, mm.group(1).strip()))
    return out


def build_dag_section() -> str:
    year = PRIMARY_HINGE_YEAR
    if not (OUT_DIR / f"formula_hinge_sequence_{year}-ortho-colored-tb.svg").is_file():
        avail = _hinge_years_with_svg()
        year = avail[-1] if avail else year

    cov = _hinge_cover_year(year)
    cov_parts: list[str] = []
    if cov:
        if "path in DAG" in cov:
            cov_parts.append(f"path in DAG {cov['path in DAG']:.1%}")
        ge2 = cov.get("≥2 hits") if "≥2 hits" in cov else cov.get(">=2 hits")
        if ge2 is not None:
            cov_parts.append(f"≥2 hinge hits {ge2:.1%}")
    cov_line = " · ".join(cov_parts) if cov_parts else "cover table missing"

    year_links = []
    for y in _hinge_years_with_svg():
        label = f"<strong>{y}</strong>" if y == year else str(y)
        year_links.append(
            f'<a href="../../output/formula_hinge_sequence_{y}-report.html">{label}</a>'
        )
    reports = " · ".join(year_links) if year_links else "<em>no year reports on disk</em>"

    trunks = _parse_mermaid_trunks(DAG_DOC)
    trunk_html = ""
    for title, src in trunks:
        # mermaid source is not HTML; escape would break diagrams
        safe_title = esc(title)
        trunk_html += (
            f"<details class='dag-trunk'><summary>{safe_title}</summary>"
            f"<pre class='mermaid'>{src}</pre></details>"
        )
    if not trunk_html:
        trunk_html = (
            f"<p class='sub'>No trunk diagrams — see {link('docs/proofs/multi-template-registry/STEPT_graph_a-dags.md')}.</p>"
        )

    return f"""<div class="card" id="dags"><h2>Composition DAGs</h2>
<p class="sub">Hinge + spine P(next|current) after <code>prove_hinge_graph</code>. Top figure: <strong>waar_op</strong> forward only;
second figure: full year composition. Edge labels = row-conditional <strong>p</strong> ({link("docs/proofs/multi-template-registry/STEPT_graph_a-dags.md")}).</p>
<p class="sub">{esc(cov_line)}. Full per-year HTML: {reports}.</p>
{_inline_hinge_svg(year)}
<h3 style="margin-top:14px;font-size:15px">Canonical trunks ({year})</h3>
<p class="sub" style="margin-bottom:8px">Mermaid renders on load (needs network once). Offline: open a year report above — same Graphviz SVG, plus tables.</p>
{trunk_html}
</div>"""


def milestone_strip() -> str:
    W = 560
    n = len(MILESTONES)
    cell = W / max(n, 1)
    cls = {"done": "s1", "working": "s2", "parked": "s3", "out": "s4"}
    parts = [f'<svg viewBox="0 0 {W} 56" role="img" aria-label="Milestone tracks">']
    for i, (name, state) in enumerate(MILESTONES):
        x0 = i * cell + 2
        w = cell - 4
        c = cls.get(state, "s3")
        parts.append(
            f'<rect class="bar {c}" x="{x0:.1f}" y="8" width="{w:.1f}" height="32" rx="4">'
            f"<title>{esc(name)}: {state}</title></rect>"
        )
        short = name.split()[0] if name else ""
        parts.append(
            f'<text class="axis" x="{x0 + w / 2:.1f}" y="52" text-anchor="middle">{esc(short)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def badge(state: str) -> str:
    icon, label = STATE[state]
    return f'<span class="badge {state}"><span aria-hidden="true">{icon}</span> {label}</span>'


def link(path: str) -> str:
    if not path:
        return ""
    href = Path("../../") / path if not path.startswith("..") else path
    return f'<a href="{esc(href)}">{esc(path)}</a>'


def waiting() -> list[tuple[str, str, str]]:
    items: list[tuple[str, str, str]] = []
    skim = skim_progress()
    if skim and skim[0] < skim[1]:
        items.append(
            (
                "Fill hinge witness near+mid skim (human_keep)",
                f"{skim[0]} of {skim[1]} rows",
                "output/formula_hinge_witness_skim.xlsx",
            )
        )
    _, _, pending_openers = opener_stats()
    if pending_openers:
        items.append(
            (
                "Opener candidate queue: measure / A / promote",
                f"{pending_openers} rows not at blueprint with open verdicts",
                "output/opener_candidates.jsonl",
            )
        )
    rows = _load_jsonl_logical("span_cover_iterate_metrics")
    if rows:
        stall = rows[-1].get("n_stall_queue")
        if stall:
            items.append(
                (
                    "Span-cover stall queue (name or park heads)",
                    f"{stall} heads parked on 1780",
                    "docs/proofs/multi-template-registry/STEPT1ar-stall-queue-park.md",
                )
            )
    items.extend(
        [
            (
                "Re-fetch requeste / advies / missive ES gold on clean index",
                "full three-set refresh pending",
                "docs/DECISIONS.md",
            ),
            (
                "STEPT1q G5: span hand-read on retrieval arms",
                "still owed from formula-retrieval proof",
                "docs/proofs/multi-template-registry/STEPT1q-formula-retrieval.md",
            ),
        ]
    )
    return items


def main() -> None:
    n_tpl, n_blue, by_role = template_stats()
    n_oc, oc_status, pending_oc = opener_stats()
    skim = skim_progress()
    cover_svg, frac_u, n_stall = span_cover_bar()
    hinge_v, hinge_sub = hinge_tile()
    wait = waiting()

    stage_html = []
    for i, (name, state, what, issue, where) in enumerate(STAGES, 1):
        stage_html.append(
            f'<li class="stage {state}"><div class="num">{i}</div><div class="body">'
            f'<div class="head"><b>{esc(name)}</b>{badge(state)}</div><p>{esc(what)}</p>'
            + (f'<p class="issue">{esc(issue)}</p>' if issue else "")
            + (f'<p class="where">{link(where)}</p>' if where else "")
            + "</div></li>"
        )
    side = "".join(
        f"<tr><td>{esc(a)}</td><td>{badge(s)}</td><td>{esc(b)}</td><td>{link(w)}</td></tr>"
        for a, s, b, w in SIDE
    )
    wait_html = "".join(
        f"<li><b>{esc(a)}</b><span class='det'>{esc(b)}</span>"
        + (f"<span class='where'>{link(w)}</span>" if w else "")
        + "</li>"
        for a, b, w in wait
    )
    log = "".join(
        f"<tr><td>{esc(d)}</td><td>{esc(a)}</td><td>{esc(b)}</td></tr>"
        for d, a, b in DECISIONS
    )
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    head = git("log", "-1", "--format=%h, %cd", "--date=format:%d %b")
    skim_tile = f"{skim[0]}/{skim[1]}" if skim else "—"

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Formulation control overview</title>
<style>
:root {{ color-scheme: light;
  --surface:#fcfcfb; --card:#ffffff; --border:#e4e3df; --text:#0b0b0b; --text2:#52514e; --muted:#8a8984;
  --grid:#ecebe7; --s1:#2a78d6; --s2:#eb6834; --s3:#8a8984; --s4:#d4d3cf; --accent:#2a78d6;
  --good:#0c8a0c; --warn:#b86e00; --serious:#c2410c; --neutral:#8a8984; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ color-scheme: dark;
  --surface:#1a1a19; --card:#222220; --border:#383835; --text:#f0efec; --text2:#c3c2b7; --muted:#8f8e86;
  --grid:#2c2c2a; --s1:#3987e5; --s2:#d95926; --s3:#8f8e86; --s4:#454440; --accent:#3987e5;
  --good:#3fb93f; --warn:#e3a02f; --serious:#f07a45; --neutral:#8f8e86; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--surface); color:var(--text); font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif; }}
main {{ max-width:1100px; margin:0 auto; padding:24px 16px 48px; }}
h1 {{ font-size:22px; margin:0 0 4px; }} h2 {{ font-size:16px; margin:0 0 10px; }}
.sub {{ color:var(--text2); margin:0 0 16px; }}
a {{ color:var(--accent); }}
.where a {{ overflow-wrap:anywhere; }}
.card {{ background:var(--card); border:1px solid var(--border); border-radius:8px; padding:16px; margin-bottom:14px; }}
.cols {{ display:grid; grid-template-columns:minmax(0,1.15fr) minmax(0,1fr); gap:14px; }}
@media (max-width:820px) {{ .cols {{ grid-template-columns:1fr; }} }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; margin-bottom:14px; }}
.tile {{ background:var(--card); border:1px solid var(--border); border-radius:8px; padding:12px 14px; }}
.tile .k {{ color:var(--text2); font-size:12px; }} .tile .v {{ font-size:26px; font-weight:600; }}
.tile .was {{ color:var(--muted); font-size:12px; }}
ul.wait {{ list-style:none; margin:0; padding:0; }}
ul.wait li {{ padding:8px 0 8px 26px; border-bottom:1px solid var(--border); position:relative; }}
ul.wait li::before {{ content:"☐"; position:absolute; left:2px; top:7px; color:var(--serious); font-size:15px; }}
ul.wait li b {{ display:block; font-weight:600; }}
.det {{ color:var(--text2); font-size:12px; margin-right:8px; }} .where {{ font-size:12px; }}
ol.flow {{ list-style:none; margin:0; padding:0; }}
.stage {{ display:flex; gap:12px; position:relative; padding-bottom:14px; }}
.stage:not(:last-child)::after {{ content:""; position:absolute; left:14px; top:30px; bottom:0; width:2px; background:var(--border); }}
.num {{ flex:0 0 30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:600; font-size:13px; background:var(--surface); border:2px solid var(--neutral); color:var(--text); z-index:1; }}
.stage.done .num {{ border-color:var(--good); }} .stage.working .num {{ border-color:var(--accent); }}
.stage.question .num {{ border-color:var(--warn); }}
.body {{ flex:1; min-width:0; }} .body p {{ margin:3px 0; color:var(--text2); }}
.body .head {{ display:flex; gap:8px; align-items:center; flex-wrap:wrap; }}
.body .issue {{ color:var(--text); border-left:3px solid var(--warn); padding-left:8px; }}
.badge {{ font-size:11px; padding:1px 7px; border-radius:10px; border:1px solid currentColor; white-space:nowrap; }}
.badge.done {{ color:var(--good); }} .badge.working {{ color:var(--accent); }} .badge.question {{ color:var(--warn); }}
.badge.parked, .badge.out {{ color:var(--neutral); }}
main > svg, .card > svg, svg[viewBox] {{ width:100%; height:auto; display:block; }}
.dag-fig {{ margin:12px 0; overflow-x:auto; }}
.dag-fig svg {{ max-width:100%; height:auto; display:block; border:1px solid var(--border); border-radius:6px; background:#fff; }}
.dag-fig figcaption {{ color:var(--text2); font-size:12px; margin-bottom:6px; }}
details.dag-trunk {{ border:1px solid var(--border); border-radius:6px; padding:8px 12px; margin:8px 0; }}
details.dag-trunk summary {{ cursor:pointer; font-weight:600; }}
details.dag-trunk pre.mermaid {{ margin:10px 0 4px; white-space:pre-wrap; font-size:12px; color:var(--text2); }}
.bar.s1 {{ fill:var(--s1); }} .bar.s2 {{ fill:var(--s2); }} .bar.s3 {{ fill:var(--s3); }} .bar.s4 {{ fill:var(--s4); }}
.axis {{ fill:var(--text2); font-size:11px; }}
.legend {{ display:flex; gap:12px; color:var(--text2); font-size:12px; margin-top:6px; flex-wrap:wrap; }}
.sw {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:5px; vertical-align:-1px; }}
table {{ border-collapse:collapse; width:100%; font-size:12px; }}
th, td {{ text-align:left; padding:5px 6px; border-bottom:1px solid var(--border); vertical-align:top; }}
.log td:first-child {{ white-space:nowrap; color:var(--text2); }}
code {{ font-size:12px; }}
</style></head><body><main>
<h1>Formulation — control overview</h1>
<p class="sub">Templated administrative language in States-General resolutions. Generated {date.today():%d %b %Y} by
<code>scripts/control_overview_html.py</code> · branch <code>{esc(branch)}</code> · last commit <code>{esc(head)}</code>.
Checklist: <a href="../../PLAN.md">PLAN.md</a> · principles: <a href="../../docs/PRINCIPLES.md">PRINCIPLES.md</a> ·
regen: <code>uv run python scripts/control_overview_html.py</code></p>

<div class="tiles">
 <div class="tile"><div class="k">Waiting on you</div><div class="v">{len(wait)}</div><div class="was">open items</div></div>
 <div class="tile"><div class="k">Blueprint templates</div><div class="v">{n_blue}</div><div class="was">{n_tpl} registry rows</div></div>
 <div class="tile"><div class="k">Opener queue</div><div class="v">{pending_oc}</div><div class="was">pending · {n_oc} total ({', '.join(f'{k} {v}' for k,v in sorted(oc_status.items()))})</div></div>
 <div class="tile"><div class="k">Hinge skim</div><div class="v">{esc(skim_tile)}</div><div class="was">human_keep filled</div></div>
 <div class="tile"><div class="k">Hinge DAG</div><div class="v">{esc(hinge_v)}</div><div class="was">{esc(hinge_sub)}</div></div>
 <div class="tile"><div class="k">Span-cover uncovered</div><div class="v">{(frac_u or 0):.0%}</div><div class="was">1780 plant · stall {n_stall or 0}</div></div>
</div>

<div class="card"><h2>Tracks (milestones)</h2>
{milestone_strip()}
<div class="legend">
 <span><span class="sw" style="background:var(--s1)"></span>done</span>
 <span><span class="sw" style="background:var(--s2)"></span>active</span>
 <span><span class="sw" style="background:var(--s3)"></span>parked</span>
 <span><span class="sw" style="background:var(--s4)"></span>deferred</span>
</div></div>

{build_dag_section()}

<div class="cols">
 <div>
  <div class="card"><h2>Waiting on you</h2><ul class="wait">{wait_html}</ul></div>
  <div class="card"><h2>1780 opening span-cover (latest plant)</h2>
   <p class="sub" style="margin:0 0 8px">Token fractions after list→fill iterate (STEPT1ap).</p>
   {cover_svg}
  </div>
 </div>
 <div class="card"><h2>Procedure (WIP)</h2>
  <ol class="flow">{''.join(stage_html)}</ol>
  <div class="legend">{badge('done')} {badge('working')} {badge('question')} {badge('parked')}</div>
 </div>
</div>

<div class="card"><h2>North star</h2>
 <p>One object: <b>formula-in-effect</b> — recurrence, hinge, function, composition gaps. Position interprets; metrics propose;
 humans name. Science uses the canonic form; skim xlsx for humans, JSONL machine-only. Growth order:
 decision start → mid → after; a seam ends the formula. See
 <a href="../../docs/resolution-graph-design.md">resolution-graph-design</a> and
 <a href="../../docs/formula-abstraction-design.md">formula-abstraction-design</a>.</p>
</div>

<div class="cols">
 <div class="card"><h2>Side tracks</h2><div class="scroll"><table>{side}</table></div></div>
 <div class="card"><h2>Recent decisions</h2><div class="scroll"><table class="log">{log}</table></div></div>
</div>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
const dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
mermaid.initialize({{ startOnLoad: true, theme: dark ? "dark" : "neutral", securityLevel: "loose" }});
</script>
</main></body></html>"""

    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / "control_overview.html"
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({len(wait)} waiting, {n_blue} blueprints)")


if __name__ == "__main__":
    main()