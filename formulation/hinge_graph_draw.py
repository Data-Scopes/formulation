"""Colored orthogonal Graphviz drawings for hinge composition DAGs.

Major trunks (null / decide / requeste / after) get route colors; residual
overview edges stay grey. Layout uses band ranks (open→mid→decide→after→end)
with ``splines=ortho`` and ``xlabel`` for edge percentages.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Literal

Rankdir = Literal["TB", "LR"]

# Overview mass cut — same as hinge_graph_report._select_overview
DEFAULT_Y_MIN = 0.045
DEFAULT_P_MIN = 0.20
DEFAULT_N_MIN = 80

# Visual band anchors for the overview sketch (not the ledger place_band).
BAND_OPEN = frozenset(
    {"missive", "requeste_op_de", "spine_requeste_van", "ontfangen", "advies", "rapport", "requeste"}
)
BAND_MID = frozenset(
    {"advertentie", "spine_houdende", "spine_resolutie_van", "versoeken", "voldoening", "spine_waarbij"}
)
BAND_DECIDE = frozenset({"waar_op", "goedgevonden", "geen_resolutie"})
BAND_AFTER = frozenset(
    {
        "decision_positive",
        "decision_negative",
        "decision_deferred",
        "in_handen",
        "afgewezen",
        "spine_mits_deesen_te",
        "spine_versoeken_de",
        "spine_dat_ten",
        "spine_dat_copie_voorschreeve",
        "spine_requeste_gesonden",
        "ter_advies",
    }
)

# Major route edge sets (first match in ROUTE_STYLE wins for coloring).
NULL_EDGES = frozenset(
    {
        ("missive", "advertentie"),
        ("advertentie", "waar_op"),
        ("waar_op", "geen_resolutie"),
        ("geen_resolutie", "END"),
    }
)
DECIDE_EDGES = frozenset(
    {
        ("missive", "spine_houdende"),
        ("spine_houdende", "waar_op"),
        ("waar_op", "goedgevonden"),
        ("goedgevonden", "END"),
    }
)
REQUESTE_EDGES = frozenset(
    {
        ("spine_requeste_van", "spine_houdende"),
        ("spine_requeste_van", "versoeken"),
        ("requeste_op_de", "goedgevonden"),
        ("requeste_op_de", "versoeken"),
        ("spine_houdende", "versoeken"),
        ("spine_houdende", "spine_resolutie_van"),
        ("spine_resolutie_van", "waar_op"),
    }
)
AFTER_EDGES = frozenset(
    {
        ("goedgevonden", "decision_positive"),
        ("goedgevonden", "in_handen"),
        ("goedgevonden", "spine_mits_deesen_te"),
        ("goedgevonden", "spine_dat_ten"),
        ("goedgevonden", "spine_dat_copie_voorschreeve"),
        ("decision_positive", "END"),
        ("in_handen", "END"),
        ("spine_mits_deesen_te", "spine_versoeken_de"),
        ("spine_versoeken_de", "END"),
        ("spine_dat_ten", "END"),
        ("spine_dat_copie_voorschreeve", "spine_requeste_gesonden"),
        ("spine_requeste_gesonden", "END"),
    }
)

ROUTE_STYLE: list[tuple[str, frozenset[tuple[str, str]], str, str]] = [
    ("null", NULL_EDGES, "#C0392B", "#FADBD8"),
    ("decide", DECIDE_EDGES, "#2471A3", "#D4E6F1"),
    ("requeste", REQUESTE_EDGES, "#1E8449", "#D5F5E3"),
    ("after", AFTER_EDGES, "#7D3C98", "#E8DAEF"),
]
ROUTE_PRIORITY = {"decide": 0, "null": 1, "requeste": 2, "after": 3}
DEFAULT_EDGE_COLOR = "#AAAAAA"

LEGEND = (
    ("null: missive→advertentie→geen_resolutie", "#C0392B"),
    ("decide: houdende→waar_op→goedgevonden", "#2471A3"),
    ("requeste mid / versoeken", "#1E8449"),
    ("after goedgevonden arms", "#7D3C98"),
)


def _pct_label(p: float | None) -> str:
    if p is None:
        return "?"
    return f"{float(p):.0%}"


def _edge_penwidth(p: float | None, *, on_route: bool) -> str:
    """Map P(next|current) → Graphviz penwidth (thin rare → thick likely)."""
    p_f = 0.0 if p is None else max(0.0, min(1.0, float(p)))
    # sqrt softens the top end so mid-mass edges stay readable
    base = 0.7 + 3.8 * (p_f**0.5)
    if on_route:
        base = max(base, 1.15)
    else:
        base = min(base, 2.4)  # grey residuals stay thinner than trunks
    return f"{base:.2f}"


def _edge_weight(p: float | None) -> str:
    """Layout weight so likely edges pull nodes together."""
    p_f = 0.0 if p is None else max(0.0, min(1.0, float(p)))
    return str(max(1, int(1 + 80 * p_f)))


SEAM_PINNED_OUT: dict[str, tuple[str, ...]] = {
    "waar_op": ("goedgevonden", "geen_resolutie", "END"),
    "geen_resolutie": ("END",),
    "goedgevonden": (
        "END",
        "decision_positive",
        "in_handen",
        "spine_mits_deesen_te",
        "spine_dat_ten",
        "spine_dat_copie_voorschreeve",
    ),
}


def select_waar_op_skim_edges(
    dag: dict[str, Any],
    n_resolutions: int,
    *,
    min_y: float = 0.008,
    min_n: int = 5,
    max_out_default: int = 3,
    max_out: dict[str, int] | None = None,
) -> list[tuple[str, str, float, float, int]]:
    """Concise ``waar_op`` forward view: decide + after bands only, capped out-degree.

    Drops opening/mid back-edges (e.g. ``spine_requeste_van`` → ``waar_op``) and thin
    residual tails. Pinned out-edges at the seam match the canonical decide→after read.
    """
    max_out = max_out or {"waar_op": 6, "goedgevonden": 8, "geen_resolutie": 2}
    by_from: dict[str, list[tuple[str, str, float, float, int]]] = {}
    for e in dag.get("edges") or []:
        a = str(e.get("from_id"))
        b = str(e.get("to_id"))
        n = int(e.get("n_adjacent") or 0)
        p_raw = e.get("p_adjacent")
        p = float(p_raw) if p_raw is not None else 0.0
        y = (n / n_resolutions) if n_resolutions else 0.0
        by_from.setdefault(a, []).append((a, b, p, y, n))

    def ok_target(b: str) -> bool:
        if b == "END":
            return True
        if b == "waar_op":
            return False
        return band_for(b) in {"decide", "after"}

    def pick_rows(src: str) -> list[tuple[str, str, float, float, int]]:
        cap = max_out.get(src, max_out_default)
        outs = sorted(by_from.get(src, []), key=lambda r: -r[4])
        by_to = {row[1]: row for row in outs}
        chosen: list[tuple[str, str, float, float, int]] = []
        seen_to: set[str] = set()

        def try_add(row: tuple[str, str, float, float, int]) -> bool:
            _a, b, _p, y, n = row
            if b in seen_to or not ok_target(b):
                return False
            if y < min_y and n < min_n:
                return False
            chosen.append(row)
            seen_to.add(b)
            return True

        for pin in SEAM_PINNED_OUT.get(src, ()):
            if pin in by_to:
                try_add(by_to[pin])
        if src in SEAM_PINNED_OUT:
            return chosen
        for row in outs:
            if len(chosen) >= cap:
                break
            try_add(row)
        return chosen

    kept: list[tuple[str, str, float, float, int]] = []
    seen_e: set[tuple[str, str]] = set()

    def add(row: tuple[str, str, float, float, int]) -> None:
        key = (row[0], row[1])
        if key in seen_e:
            return
        _a, b, _p, y, n = row
        if not ok_target(b) or (y < min_y and n < min_n):
            return
        seen_e.add(key)
        kept.append(row)

    for row in pick_rows("waar_op"):
        add(row)

    seam_heads = {
        row[1] for row in kept if row[0] == "waar_op" and row[1] in {"goedgevonden", "geen_resolutie"}
    }
    for src in seam_heads:
        for row in pick_rows(src):
            add(row)

    after_spines = {
        row[1]
        for row in kept
        if row[0] == "goedgevonden" and str(row[1]).startswith("spine_")
    }
    for src in sorted(after_spines):
        outs = sorted(by_from.get(src, []), key=lambda r: -r[4])
        for row in outs[:2]:
            add(row)
            if row[1] != "END" and str(row[1]).startswith("spine_"):
                for row2 in sorted(by_from.get(row[1], []), key=lambda r: -r[4])[:1]:
                    add(row2)

    kept.sort(key=lambda t: (-t[4], t[0], t[1]))
    return kept


def _hinge_edge_rows(
    dag: dict[str, Any],
    n_resolutions: int,
) -> dict[str, list[tuple[str, str, float, float, int]]]:
    by_from: dict[str, list[tuple[str, str, float, float, int]]] = {}
    for e in dag.get("edges") or []:
        a = str(e.get("from_id"))
        b = str(e.get("to_id"))
        n = int(e.get("n_adjacent") or 0)
        p_raw = e.get("p_adjacent")
        p = float(p_raw) if p_raw is not None else 0.0
        y = (n / n_resolutions) if n_resolutions else 0.0
        by_from.setdefault(a, []).append((a, b, p, y, n))
    return by_from


def _waar_op_ok_target(b: str) -> bool:
    if b == "END":
        return True
    if b == "waar_op":
        return False
    return band_for(b) in {"decide", "after"}


def select_waar_op_medium_edges(
    dag: dict[str, Any],
    n_resolutions: int,
    *,
    min_y: float = 0.01,
    min_n: int = 10,
    max_depth: int = 3,
) -> list[tuple[str, str, float, float, int]]:
    """Between skim and detail: capped BFS from ``waar_op`` without mid/open loops.

    Expands only from ``waar_op``, ``goedgevonden``, ``geen_resolutie``, and
    ``spine_*`` nodes (not through ``decision_positive`` / ``in_handen`` chains).
    """
    by_from = _hinge_edge_rows(dag, n_resolutions)
    seam_expand = frozenset({"waar_op", "goedgevonden", "geen_resolutie"})
    caps = {"waar_op": 6, "goedgevonden": 9, "geen_resolutie": 4}

    def out_cap(src: str) -> int:
        return caps.get(src, 5 if src.startswith("spine_") else 4)

    kept: list[tuple[str, str, float, float, int]] = []
    seen_e: set[tuple[str, str]] = set()

    def add(row: tuple[str, str, float, float, int]) -> None:
        key = (row[0], row[1])
        if key in seen_e:
            return
        _a, b, _p, y, n = row
        if not _waar_op_ok_target(b) or (y < min_y and n < min_n):
            return
        seen_e.add(key)
        kept.append(row)

    def may_expand(src: str) -> bool:
        return src in seam_expand or src.startswith("spine_")

    depths: dict[str, int] = {"waar_op": 0}
    frontier: set[str] = {"waar_op"}
    while frontier:
        nxt: set[str] = set()
        for src in sorted(frontier):
            if depths[src] >= max_depth:
                continue
            outs = sorted(by_from.get(src, []), key=lambda r: -r[4])
            taken = 0
            for row in outs:
                if taken >= out_cap(src):
                    break
                b = row[1]
                if not _waar_op_ok_target(b):
                    continue
                y, n = row[3], row[4]
                if y < min_y and n < min_n:
                    continue
                add(row)
                taken += 1
                if b == "END" or not may_expand(src):
                    continue
                if b in depths:
                    continue
                if may_expand(b) or (b.startswith("spine_")):
                    depths[b] = depths[src] + 1
                    if may_expand(b):
                        nxt.add(b)
        frontier = nxt

    for row in select_waar_op_skim_edges(dag, n_resolutions):
        add(row)
    kept.sort(key=lambda t: (-t[4], t[0], t[1]))
    return kept


def select_waar_op_subgraph_edges(
    dag: dict[str, Any],
    n_resolutions: int,
    *,
    min_y: float = 0.005,
    min_n: int = 3,
) -> list[tuple[str, str, float, float, int]]:
    """Edges reachable forward from ``waar_op`` (decide seam + after-decision arms)."""
    by_from: dict[str, list[tuple[str, str, float, float, int]]] = {}
    for e in dag.get("edges") or []:
        a = str(e.get("from_id"))
        b = str(e.get("to_id"))
        n = int(e.get("n_adjacent") or 0)
        p_raw = e.get("p_adjacent")
        p = float(p_raw) if p_raw is not None else 0.0
        y = (n / n_resolutions) if n_resolutions else 0.0
        by_from.setdefault(a, []).append((a, b, p, y, n))

    kept: list[tuple[str, str, float, float, int]] = []
    frontier = {"waar_op"}
    seen: set[str] = set(frontier)
    while frontier:
        nxt: set[str] = set()
        for src in frontier:
            for row in by_from.get(src, []):
                _a, b, p, y, n = row
                if y < min_y and n < min_n:
                    continue
                kept.append(row)
                if b != "END" and b not in seen:
                    seen.add(b)
                    nxt.add(b)
        frontier = nxt
    kept.sort(key=lambda t: -t[4])
    return kept


def select_overview_edges(
    dag: dict[str, Any],
    n_resolutions: int,
    *,
    y_min: float = DEFAULT_Y_MIN,
    p_min: float = DEFAULT_P_MIN,
    n_min: int = DEFAULT_N_MIN,
) -> list[tuple[str, str, float, float, int]]:
    """Return (from, to, p, y, n) edges for the overview drawing."""
    keep: list[tuple[str, str, float, float, int]] = []
    for e in dag.get("edges") or []:
        n = int(e.get("n_adjacent") or 0)
        p_raw = e.get("p_adjacent")
        p = float(p_raw) if p_raw is not None else 0.0
        y = (n / n_resolutions) if n_resolutions else 0.0
        if y >= y_min or (p >= p_min and n >= n_min):
            keep.append((str(e["from_id"]), str(e["to_id"]), p, y, n))
    keep.sort(key=lambda t: -t[4])
    return keep


def band_for(nid: str) -> str:
    if nid == "END":
        return "end"
    if nid in BAND_OPEN:
        return "open"
    if nid in BAND_MID:
        return "mid"
    if nid in BAND_DECIDE:
        return "decide"
    if nid in BAND_AFTER or nid.startswith("spine_"):
        return "after"
    return "other"


def _node_label(nid: str) -> str:
    return nid.replace("spine_", "s:")


def surface_lookup(nodes: list[dict[str, Any]] | None) -> dict[str, list[str]]:
    """Map node_id → surface strings from the hinge catalog."""
    out: dict[str, list[str]] = {}
    for row in nodes or []:
        nid = str(row.get("node_id") or "")
        if not nid:
            continue
        raw = row.get("surfaces") or []
        if isinstance(raw, str):
            raw = [raw]
        out[nid] = [str(s) for s in raw if s]
    return out


def _tooltip(surfaces: list[str], *, cap: int = 8) -> str:
    parts = list(surfaces[:cap])
    more = f" (+{len(surfaces) - cap} more)" if len(surfaces) > cap else ""
    text = " | ".join(parts) + more
    return text.replace('"', "'")[:400]


def _edge_route(a: str, b: str) -> tuple[str | None, str]:
    for name, eset, color, _fill in ROUTE_STYLE:
        if (a, b) in eset:
            return name, color
    return None, DEFAULT_EDGE_COLOR


def _node_best_style(edges: Iterable[tuple[str, str, Any, Any, Any]]) -> dict[str, tuple[str, str, str]]:
    best: dict[str, tuple[str, str, str]] = {}
    for name, eset, color, fill in ROUTE_STYLE:
        for a, b in eset:
            for nid in (a, b):
                prev = best.get(nid)
                if prev is None or ROUTE_PRIORITY[name] < ROUTE_PRIORITY[prev[0]]:
                    best[nid] = (name, fill, color)
    # Only keep styles for nodes that appear in the drawn edge set
    present = {a for a, *_ in edges} | {b for _, b, *_ in edges}
    return {nid: style for nid, style in best.items() if nid in present}


def render_ortho_colored(
    edges: list[tuple[str, str, float, float, int]],
    out_stem: Path,
    *,
    rankdir: Rankdir = "TB",
    formats: tuple[str, ...] = ("png", "pdf"),
    legend: bool = True,
    surfaces: dict[str, list[str]] | None = None,
) -> dict[str, Path]:
    """Render colored ortho Digraph; return {format: path}.

    When ``surfaces`` is set, SVG nodes get ``URL=#surf-<id>`` + tooltip
    (for clickable HTML reports). PNG/PDF stay static.
    """
    import graphviz

    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    node_best = _node_best_style(edges)
    surfaces = surfaces or {}

    g = graphviz.Digraph(
        out_stem.name,
        engine="dot",
        graph_attr={
            "rankdir": rankdir,
            "splines": "ortho",
            "nodesep": "0.35",
            "ranksep": "0.75" if rankdir == "TB" else "0.95",
            "fontsize": "11",
            "bgcolor": "white",
            "pad": "0.4",
        },
        node_attr={
            "shape": "box",
            "style": "filled,rounded",
            "fontname": "Helvetica",
            "fontsize": "10",
            "margin": "0.1,0.08",
            "fillcolor": "white",
            "color": "#333333",
        },
        edge_attr={
            "fontname": "Helvetica",
            "fontsize": "8",
            "arrowsize": "0.55",
        },
    )

    nodes = {a for a, *_ in edges} | {b for _, b, *_ in edges}
    by_band: dict[str, list[str]] = {
        b: [] for b in ("open", "mid", "decide", "after", "end", "other")
    }
    for nid in sorted(nodes):
        by_band[band_for(nid)].append(nid)

    band_order = ["open", "mid", "decide", "after", "end"]
    anchors: list[str] = []
    for bname in band_order:
        with g.subgraph(name=f"cluster_{bname}") as c:
            c.attr(rank="same", style="invis")
            anchor = f"_rank_{bname}"
            c.node(
                anchor,
                label=bname.upper(),
                shape="plaintext",
                fontsize="9",
                fontcolor="#666666",
                fillcolor="transparent",
                style="",
            )
            anchors.append(anchor)
            for nid in by_band[bname]:
                label = _node_label(nid)
                link: dict[str, str] = {}
                if nid in surfaces and surfaces[nid]:
                    link["URL"] = f"#surf-{nid}"
                    link["tooltip"] = _tooltip(surfaces[nid])
                if nid in node_best:
                    _, fill, color = node_best[nid]
                    c.node(
                        nid,
                        label=label,
                        fillcolor=fill,
                        color=color,
                        penwidth="1.4",
                        **link,
                    )
                else:
                    c.node(nid, label=label, **link)
    for i in range(len(anchors) - 1):
        g.edge(anchors[i], anchors[i + 1], style="invis", weight="200")
    for nid in by_band["other"]:
        link = {}
        if nid in surfaces and surfaces[nid]:
            link["URL"] = f"#surf-{nid}"
            link["tooltip"] = _tooltip(surfaces[nid])
        g.node(nid, label=_node_label(nid), **link)

    for a, b, p, _y, _n in edges:
        route, color = _edge_route(a, b)
        g.edge(
            a,
            b,
            xlabel=_pct_label(p),
            color=color,
            penwidth=_edge_penwidth(p, on_route=route is not None),
            weight=_edge_weight(p),
            arrowsize=f"{0.45 + 0.45 * (0.0 if p is None else min(1.0, float(p))):.2f}",
        )

    if legend and rankdir == "TB":
        # Legend as its own rank under END (not a side cluster).
        with g.subgraph(name="cluster_legend") as leg:
            leg.attr(rank="same", style="invis")
            leg.node(
                "_leg_title",
                "routes  |  thickness ~ p",
                shape="plaintext",
                fontsize="9",
                fontcolor="#666666",
                fillcolor="transparent",
                style="",
            )
            prev = "_leg_title"
            for i, (text, color) in enumerate(LEGEND):
                nid = f"_leg_{i}"
                leg.node(
                    nid,
                    text,
                    shape="plaintext",
                    fontsize="9",
                    fontcolor=color,
                    fillcolor="transparent",
                    style="",
                )
                leg.edge(prev, nid, style="invis", weight="1")
                prev = nid
        # Pin legend under the END band via invisible edge from END (or end anchor).
        anchor_end = "_rank_end"
        if "END" in nodes:
            g.edge("END", "_leg_title", style="invis", weight="50")
        elif anchor_end in anchors:
            g.edge(anchor_end, "_leg_title", style="invis", weight="50")

    written: dict[str, Path] = {}
    for fmt in formats:
        g.format = fmt
        path = Path(g.render(str(out_stem), cleanup=True))
        written[fmt] = path
    return written


def write_waar_op_after_figures(
    *,
    dag: dict[str, Any],
    n_resolutions: int,
    out_dir: Path,
    stem: str,
    nodes: list[dict[str, Any]] | None = None,
) -> dict[str, Path]:
    """Skim + optional detail seam DAGs under ``out_dir``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    def _write(
        edges: list[tuple[str, str, float, float, int]],
        suffix: str,
        key: str,
        rankdir: Rankdir,
    ) -> None:
        if not edges:
            return
        present = {a for a, *_ in edges} | {b for _, b, *_ in edges}
        surfaces = {k: v for k, v in surface_lookup(nodes).items() if k in present}
        written = render_ortho_colored(
            edges,
            out_dir / f"{stem}-waar-op-after{suffix}",
            rankdir=rankdir,
            formats=("png", "pdf", "svg"),
            legend=False,
            surfaces=surfaces,
        )
        for fmt, path in written.items():
            paths[f"{key}_{fmt}"] = path

    skim = select_waar_op_skim_edges(dag, n_resolutions)
    _write(skim, "", "waar_op_after", "TB")

    medium = select_waar_op_medium_edges(dag, n_resolutions)
    _write(medium, "-medium", "waar_op_after_medium", "TB")

    detail = select_waar_op_subgraph_edges(dag, n_resolutions)
    _write(detail, "-detail", "waar_op_after_detail", "LR")
    return paths


def write_report_figures(
    *,
    dag: dict[str, Any],
    n_resolutions: int,
    out_dir: Path,
    stem: str,
    rankdirs: tuple[Rankdir, ...] = ("TB", "LR"),
    nodes: list[dict[str, Any]] | None = None,
) -> dict[str, Path]:
    """Write `{stem}-ortho-colored-{tb|lr}.png/.pdf/.svg` under out_dir."""
    edges = select_overview_edges(dag, n_resolutions)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    surfaces = surface_lookup(nodes)
    paths: dict[str, Path] = {}
    for rd in rankdirs:
        key = rd.lower()
        stem_path = out_dir / f"{stem}-ortho-colored-{key}"
        # SVG on TB for clickable surfaces in HTML; LR stays raster+pdf.
        formats: tuple[str, ...] = ("png", "pdf", "svg") if rd == "TB" else ("png", "pdf")
        written = render_ortho_colored(
            edges,
            stem_path,
            rankdir=rd,
            formats=formats,
            legend=(rd == "TB"),
            surfaces=surfaces,
        )
        for fmt, path in written.items():
            paths[f"{key}_{fmt}"] = path
    paths.update(
        write_waar_op_after_figures(
            dag=dag,
            n_resolutions=n_resolutions,
            out_dir=out_dir,
            stem=stem,
            nodes=nodes,
        )
    )
    return paths
