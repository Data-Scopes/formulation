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
    return paths
