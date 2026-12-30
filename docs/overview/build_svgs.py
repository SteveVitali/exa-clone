#!/usr/bin/env python3
"""Render the README's diagrams as standalone SVGs, one light and one dark copy of each.

Sources, next to this script:
  systems-design.excalidraw   the full design board; open it at https://excalidraw.com to edit it
  render_system()             the README's system diagram, after spec §III.1 (HLD v2)

Outputs, next to this script:
  system-light.svg, system-dark.svg       the whole system, readable inline
  board-light.svg, board-dark.svg         the whole board, for opening full size

The board is drawn in a clean style rather than Excalidraw's hand-drawn one. Only the element
kinds the board uses are supported (rectangles, straight or bent arrows, free text); anything
else stops the build. Each SVG carries its own colours, because an image cannot read the
page's CSS. Run with --check to fail when a committed SVG differs from what the sources give.
"""
import html
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE / "systems-design.excalidraw"
FONT = 'Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif'

# The board's Excalidraw palette, and what each colour becomes per theme. The dark values sit
# on GitHub's dark background and keep each hue recognisable.
THEMES = {
    "light": {
        "bg": "#ffffff", "ink": "#1e1e1e", "mute": "#5c636a",
        "#1e1e1e": "#1e1e1e", "#e03131": "#c92a2a", "#6741d9": "#5f3dc4",
        "#1971c2": "#1864ab", "#2f9e44": "#2b8a3e",
        "#ffffff": "#ffffff", "#f1f3f5": "#f1f3f5", "#d0bfff": "#e5dbff",
        "#b2f2bb": "#d3f9d8", "#a5d8ff": "#d0ebff", "#ffc9c9": "#ffe3e3", "#ffec99": "#fff3bf",
    },
    "dark": {
        "bg": "#0d1117", "ink": "#e6edf3", "mute": "#9da7b1",
        "#1e1e1e": "#c9d1d9", "#e03131": "#ff8787", "#6741d9": "#b197fc",
        "#1971c2": "#74c0fc", "#2f9e44": "#8ce99a",
        "#ffffff": "#161b22", "#f1f3f5": "#1c2128", "#d0bfff": "#2b2547",
        "#b2f2bb": "#1a3324", "#a5d8ff": "#132d45", "#ffc9c9": "#42201f", "#ffec99": "#3a3216",
    },
}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def colour(theme: dict, c: str) -> str:
    if c == "transparent":
        return "none"
    if c not in theme:
        raise SystemExit(f"colour {c} is not in THEMES; add it to both themes")
    return theme[c]


class Canvas:
    """Collects SVG elements; arrow markers are made per stroke colour."""

    def __init__(self, theme: dict):
        self.theme = theme
        self.parts: list[str] = []
        self.markers: dict[str, str] = {}

    def marker(self, stroke: str) -> str:
        if stroke not in self.markers:
            self.markers[stroke] = f"h{len(self.markers)}"
        return self.markers[stroke]

    def rect(self, x, y, w, h, fill, stroke, dashed=False, rx=None, width=1.0):
        if rx is None:  # Excalidraw's adaptive corner radius
            rx = min(w, h) * 0.25 if min(w, h) <= 128 else 32
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        self.parts.append(
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width:g}"{dash}/>'
        )

    def arrow(self, pts, stroke, width=1.0):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width:g}" '
            f'stroke-linejoin="round" marker-end="url(#{self.marker(stroke)})"/>'
        )

    def text(self, x, y, lines, size, fill, align="left", weight=400, line_height=1.25):
        anchor = {"left": "start", "center": "middle", "right": "end"}[align]
        step = size * line_height
        for i, line in enumerate(lines):
            if not line.strip():
                continue
            base = y + i * step + step / 2 + size * 0.34
            w = f' font-weight="{weight}"' if weight != 400 else ""
            self.parts.append(
                f'<text x="{x:g}" y="{base:.1f}" font-size="{size:g}"{w} fill="{fill}" '
                f'text-anchor="{anchor}">{esc(line)}</text>'
            )

    def svg(self, width, height, label) -> str:
        defs = "".join(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto"><path d="M1 1L9 5L1 9" fill="none" stroke="{stroke}" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round"/></marker>'
            for stroke, mid in self.markers.items()
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
            f'viewBox="0 0 {width:g} {height:g}" role="img" aria-label="{esc(label)}">'
            f'<style>text{{font-family:{FONT}}}</style><defs>{defs}</defs>'
            f'<rect width="100%" height="100%" fill="{self.theme["bg"]}"/>\n'
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )


# ---------------------------------------------------------------- the full board

BOARD_LABEL = (
    "The exa-clone design board, top to bottom: the API contract, numbers and invariants; the whole "
    "write and read path; the distributed crawl; processing and the data platform; the Knowledge "
    "Engine; indexing; serving, ranking, agentic products and the platform shell; technology "
    "choices; and failure scenarios, the build ladder and the design principles."
)


def render_board(theme: dict) -> str:
    data = json.loads(BOARD.read_text())
    els = [e for e in data["elements"] if not e.get("isDeleted")]
    def extent(e):  # an arrow's stored width and height can be stale; its points are not
        if e["type"] == "arrow":
            xs = [e["x"] + p[0] for p in e["points"]]
            ys = [e["y"] + p[1] for p in e["points"]]
            return min(xs), min(ys), max(xs), max(ys)
        return e["x"], e["y"], e["x"] + e["width"], e["y"] + e["height"]

    boxes = [extent(e) for e in els]
    pad = 20
    x0 = min(b[0] for b in boxes) - pad
    y0 = min(b[1] for b in boxes) - pad
    x1 = max(b[2] for b in boxes) + pad
    y1 = max(b[3] for b in boxes) + pad
    cv = Canvas(theme)
    for e in els:
        if e.get("angle", 0):
            raise SystemExit(f"{e['id']}: rotated elements are not supported")
        x, y = e["x"] - x0, e["y"] - y0
        stroke = colour(theme, e["strokeColor"])
        if e["type"] == "rectangle":
            cv.rect(x, y, e["width"], e["height"], colour(theme, e["backgroundColor"]), stroke,
                    dashed=e.get("strokeStyle") == "dashed", width=e.get("strokeWidth", 1))
        elif e["type"] == "arrow":
            if e.get("startArrowhead") or e.get("endArrowhead") not in ("arrow", None) or e.get("roundness"):
                raise SystemExit(f"{e['id']}: only straight arrows with an end arrowhead are supported")
            cv.arrow([(x + px, y + py) for px, py in e["points"]], stroke, e.get("strokeWidth", 1))
        elif e["type"] == "text":
            if e.get("containerId"):
                raise SystemExit(f"{e['id']}: text bound to a container is not supported")
            size = e["fontSize"]
            align = e.get("textAlign", "left")
            ax = x + {"left": 0, "center": e["width"] / 2, "right": e["width"]}[align]
            weight = 700 if size >= 28 else 600 if size >= 18 else 400
            cv.text(ax, y, e["text"].split("\n"), size, stroke, align, weight, e.get("lineHeight", 1.25))
        else:
            raise SystemExit(f"{e['id']}: element type {e['type']} is not supported")
    return cv.svg(x1 - x0, y1 - y0, BOARD_LABEL)


# ---------------------------------------------------------------- the system diagram

# The README's one diagram: the HLD v2 layers of spec §III.1, read top down for a query and
# bottom up for a page, in the style of the episteme-search README: one accent colour for the
# read path, mint zones for the read side, pale zones for the write side, dashed boxes outside
# the system. Every figure and hop id is the spec's.
SYS_THEMES = {
    "light": dict(ink="#101211", mute="#585f5b", card="#ffffff", field="#b8f5d0", pale="#ecfbf2",
                  acc="#08774c", bg="#ffffff"),
    "dark": dict(ink="#eef1ef", mute="#a4aca7", card="#161b22", field="#11372a", pale="#0f2219",
                 acc="#b8f5d0", bg="#0d1117"),
}

SYS_STYLE = """
text{{font-family:{font};font-size:12px;fill:{ink}}}
.h{{font-weight:700;font-size:14px}}
.n{{font-weight:600;font-size:12px}}
.m{{fill:{mute};font-size:11.5px}}
.s{{fill:{mute};font-size:11px}}
.k{{fill:{mute};font-size:10.5px;font-weight:700;letter-spacing:.06em}}
.t{{fill:{mute};font-size:11px;paint-order:stroke;stroke:{bg};stroke-width:4px;stroke-linejoin:round}}
.ta{{fill:{acc};font-size:11px;font-weight:600;paint-order:stroke;stroke:{bg};stroke-width:4px;stroke-linejoin:round}}
.tz{{fill:{mute};font-size:11px;paint-order:stroke;stroke:{field};stroke-width:4px;stroke-linejoin:round}}
.box{{fill:{card};stroke:{ink};stroke-width:1.1}}
.em{{fill:{card};stroke:{ink};stroke-width:2}}
.tag{{fill:{card};stroke:{mute};stroke-width:.9}}
.ext{{fill:{bg};stroke:{ink};stroke-width:1.2;stroke-dasharray:5 4}}
.zone{{fill:{field};stroke:{ink};stroke-width:1.5}}
.wz{{fill:{pale};stroke:{ink};stroke-width:1.2}}
.sh{{fill:{pale};stroke:{ink};stroke-width:1;stroke-dasharray:2 3}}
.w{{stroke:{ink};stroke-width:1.3;fill:none}}
.a{{stroke:{acc};stroke-width:2.2;fill:none}}
.tip{{fill:{ink}}}
.tipa{{fill:{acc}}}
"""

W, H = 1200, 1686
L, R = 30, 1170
SYSTEM_LABEL = (
    "The exa-clone system, after spec Part III, HLD v2. Read path, top down: clients call the gateway, "
    "whose edge stages assign a request id, check the key and deny channel, admit under GCRA cells, "
    "lease spend and meter. The search surface admits, normalises, checks a result cache, binds one read "
    "set, classifies and routes, plans the tier, fans out to about 39 shards, generates lexical, dense, "
    "entity, geo and live candidates, applies the deny set before any cut, fuses, reranks 50 to 15, "
    "hydrates one record, gates usage and responds. The agentic products (Answer, Agent runs, Websets, "
    "Monitors, code search) own no index and call search as a tool on a durable job runtime with an LLM "
    "gateway. The read-side stores are web-index serving in three value tiers, the content store, tenant "
    "corpora, the Knowledge Engine query engine and live stores. Write path, bottom up: sources feed "
    "acquisition (frontier, refresh, politeness, fetch, render, live fetch), which writes an immutable "
    "observation layer; the table and dataflow substrate parses, extracts, classifies, selects and embeds; "
    "the web-index build selects, plans tiers, builds views and publishes a release about every 60 "
    "seconds; Knowledge Engine construction extracts claims, resolves entities, discovers truth, commits "
    "and promotes. A shared GPU model plane of 828 GPUs serves both paths, and cross-cutting planes for "
    "removal, evaluation, observability, cost and control span every layer."
)

# Text-width guard: a rough average glyph width per font size, so the build fails before a
# label overflows its box instead of after someone notices on GitHub.
_EM = {"h": 0.60, "n": 0.60, "m": 0.55, "s": 0.55}


def _check_fit(text, cls, size, room, where):
    if len(text) * size * _EM[cls] > room:
        raise SystemExit(f"text overflows {where}: {text!r} ({len(text) * size * _EM[cls]:.0f} > {room:.0f} px)")


def render_system(theme_name: str) -> str:
    th = SYS_THEMES[theme_name]
    out: list[str] = []
    g = 3

    def t(x, y, s, cls="", anchor="start"):
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        c = f' class="{cls}"' if cls else ""
        out.append(f'<text x="{x:g}" y="{y:g}"{c}{a}>{esc(s)}</text>')

    def rect(x, y, w, h, cls, rx=6):
        out.append(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>')

    def path(pts, read=False):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        out.append(f'<path class="{"a" if read else "w"}" d="{d}" marker-end="url(#{"aa" if read else "ar"})"/>')

    def line(pts, read=False):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        out.append(f'<path class="{"a" if read else "w"}" d="{d}"/>')

    def zone(x, y, w, h, cls, title, note=None):
        rect(x, y, w, h, cls, 10)
        _check_fit(title, "h", 14, w - 28 - (len(note) * 11.5 * 0.55 + 16 if note else 0), title)
        t(x + 14, y + 23, title, "h")
        if note:
            t(x + w - 14, y + 23, note, "m", "end")

    def chip(x, y, w, h, name, details=(), cls="box"):
        rect(x, y, w, h, cls)
        n = 1 + len(details)
        top = y + (h - (13 + 14.5 * (n - 1))) / 2 + 10.5
        _check_fit(name, "n", 12, w - 16, name)
        t(x + 8, top, name, "n")
        for i, d in enumerate(details):
            _check_fit(d, "s", 11, w - 16, name)
            t(x + 8, top + 14.5 * (i + 1), d, "s")

    def slots(x0, x1, n, gap=12):
        w = (x1 - x0 - gap * (n - 1)) / n
        return [x0 + i * (w + gap) for i in range(n)], w

    def flow(xs, w, y, h, order, items):
        """Draw chips in the slots given by `order`, with arrows between consecutive ones."""
        for slot, (name, *details) in zip(order, items):
            chip(xs[slot], y, w, h, name, details)
        for a, b in zip(order, order[1:]):
            if b > a:
                path([(xs[a] + w, y + h / 2), (xs[b] - g, y + h / 2)])
            else:
                path([(xs[a], y + h / 2), (xs[b] + w + g, y + h / 2)])

    def label(x, y, s, cls="t", anchor="start"):
        t(x, y, s, cls, anchor)

    # ---- clients and the gateway
    rect(L, 16, R - L, 40, "ext", 20)
    t(600, 41, "Clients: agents · SDKs · MCP adapter · webhook receivers", "n", "middle")
    path([(600, 56), (600, 96 - g)], read=True)
    label(608, 80, "R1  /search · /contents · /findSimilar · /answer · /agent/runs · /websets", "ta")

    GY, GH = 96, 96
    zone(L, GY, R - L, GH, "zone", "Gateway + platform shell, kept thin",
         "Rust · 4,000 requests/s average, 10,000 peak · one TenantContext per request")
    xs, w = slots(L + 14, R - 14, 9)
    flow(xs, w, GY + 38, 44, list(range(9)), [
        ("request id", "S0, ingress time"), ("geo-block", "S0a"), ("route", "S1, 410 if gone"),
        ("overload gate", "S2, sheds once"), ("key + deny", "S3a / S3"), ("team standing", "S4"),
        ("parse", "S5 · data class"), ("admission", "S6–S11 · GCRA"),
        ("spend leases", "metering events")])

    # ---- serving and agentic
    SY, SH = 230, 280
    SX1, AX0 = 790, 846
    path([(410, GY + GH), (410, SY - g)], read=True)
    label(418, GY + GH + 22, "R2", "ta")
    path([(1008, GY + GH), (1008, SY - g)], read=True)
    label(1000, GY + GH + 22, "O3  jobs: one charge per idempotency key", "ta", "end")

    zone(L, SY, SX1 - L, SH, "zone", "Serving: one search surface", "targets: lite p50 200 ms · auto p50 1 s")
    xs, w = slots(L + 14, SX1 - 14, 5)
    rows = (SY + 40, SY + 110, SY + 180)
    ch = 56
    flow(xs, w, rows[0], ch, [0, 1, 2, 3, 4], [
        ("admit", "R1, overload signal"), ("normalise", "model-free"), ("result cache", "5% hits", "deny-filtered"),
        ("bind read set", "R, K_R, E_min, M", "+ region · R3a"), ("classify + route", "4-stage cascade", "R3b")])
    path([(xs[4] + w / 2, rows[0] + ch), (xs[4] + w / 2, rows[1] - g)])
    flow(xs, w, rows[1], ch, [4, 3, 2, 1, 0], [
        ("plan", "type fixes the tier", "R3c"), ("fan out", "≈ 39 shard RPCs", "hedged · R4"),
        ("generate", "lexical ∪ dense ∪", "entity ∪ geo ∪ live"), ("eligibility", "deny set first · R6", "then collapse"),
        ("fuse", "one RRF order", "elect · bands")])
    path([(xs[0] + w / 2, rows[1] + ch), (xs[0] + w / 2, rows[2] - g)])
    flow(xs, w, rows[2], ch, [0, 1, 2, 3, 4], [
        ("light rerank", "50 kept · R7"), ("heavy rerank", "50 → 15 → k", "deep: pool, rerank"),
        ("hydrate", "one-GET record · R8", "deny set again"), ("usage gate", "→ ContextPack", "highlights"),
        ("respond", "release token", "metering · R9")])
    t(L + 14, SY + SH - 12, "Contents: the content head, or a live fetch through C6 when maxAgeHours is 0 "
      "(fetched within 60 s); deep tiers loop inside serving", "s")

    zone(AX0, SY, R - AX0, SH, "zone", "Agentic: owns no index")
    xs2, w2 = slots(AX0 + 14, R - 14, 2, 10)
    for i, (name, *d) in enumerate([("Answer", "one synthesis engine", "grounding verifier"),
                                    ("Agent runs", "controller, ledgers", "deep tiers as tools"),
                                    ("Websets, Monitors", "one shared engine", "pin a KE base · O6"),
                                    ("code search", "a query class", "+ a code corpus")]):
        chip(xs2[i % 2], SY + 40 + (i // 2) * 64, w2, 54, name, d)
    chip(AX0 + 14, SY + 168, R - AX0 - 28, 50, "durable job runtime (I4)",
         ["one job model, two ledgers, cancel fence", "terminal ≤ cancel + 5 s · replay, webhooks"])
    chip(AX0 + 14, SY + 226, R - AX0 - 28, 42, "LLM gateway", ["reserve, then settle · external or self-hosted"])
    path([(AX0, SY + 70), (SX1 + g, SY + 70)], read=True)
    label((SX1 + AX0) / 2, SY + 48, "O4", "ta", "middle")
    label((SX1 + AX0) / 2, SY + 62, "tool", "ta", "middle")

    # ---- read-side stores on one bus
    TY, TH = 560, 104
    sx, sw = slots(L, R, 5, 14)
    bus = (SY + SH + TY) / 2
    line([(410, SY + SH), (410, bus)], read=True)
    line([(sx[0] + sw / 2, bus), (sx[4] + sw / 2, bus)], read=True)
    for x in sx:
        path([(x + sw / 2, bus), (x + sw / 2, TY - g)], read=True)
    label(sx[2] + sw / 2 + 8, bus - 7, "R4–R8  every read pinned to the bound read set", "ta")
    for x, (name, *d) in zip(sx, [
            ("Web-index serving", "value tiers T0 · T1 · T2", "lexical · vector · filter", "fresh segments · entity pages",
             "10¹¹ docs · 232 TB RAM"),
            ("Content store", "object store (GCS) + NVMe", "content head per document", "IR record by one GET",
             "version index (Snapshot)"),
            ("Tenant corpora", "a segment set per corpus", "beside the public shards", "bound as TC in the read set",
             "deletes by tombstone log"),
            ("KE query engine", "graph · entity vectors · FTS", "time series · geo", "K = (ts, D) · t_safe(scope)",
             "hot and warm tiers"),
            ("Live stores", "live feeds, e.g. flights", "per-key sequence order", "template render, no LLM",
             "applied version recorded")]):
        rect(x, TY, sw, TH, "box")
        _check_fit(name, "n", 12, sw - 20, name)
        t(x + 10, TY + 21, name, "n")
        for i, line_ in enumerate(d):
            _check_fit(line_, "m", 11.5, sw - 20, name)
            t(x + 10, TY + 40 + i * 15, line_, "m")

    # ---- build and construction
    BY, BH = 712, 186
    BX1, KX0 = 590, 610
    zone(L, BY, BX1 - L, BH, "wz", "Web-index build + publication", "custom Rust crates")
    xs, w = slots(L + 14, BX1 - 14, 4)
    r1, r2 = BY + 40, BY + 116
    flow(xs, w, r1, 58, [0, 1, 2, 3], [
        ("select", "D3, on the stream", "+ dedup"), ("tier plan", "T0 · T1 · T2", "exclusive"),
        ("views G1–G4", "lexical · embed", "vector · filter"), ("release", "G5, every ≈ 60 s",
                                                                          "one manifest")])
    path([(xs[3] + w / 2, r1 + 58), (xs[3] + w / 2, r2 - g)])
    flow(xs, w, r2, 52, [3, 2, 1], [("fenced registry", "forward-only"), ("replicate", "to each region"),
                                     ("activate", "per region · W6")])
    t(xs[0], r2 + 22, "entity pages enter", "s")
    t(xs[0], r2 + 36, "from the KE (E4)", "s")

    zone(KX0, BY, R - KX0, BH, "wz", "Knowledge Engine construction", "lanes L8 → (L9) → L10 → L6")
    xs, w = slots(KX0 + 14, R - 14, 4)
    flow(xs, w, r1, 58, [0, 1, 2, 3], [
        ("claims", "F2, selective", "+ vendor ingest"), ("resolve", "F3, reversible", "verifier"),
        ("truth", "F4 discovery"), ("statements", "F1, bitemporal")])
    path([(xs[3] + w / 2, r1 + 58), (xs[3] + w / 2, r2 - g)])
    flow(xs, w, r2, 52, [3, 2, 1], [("commit", "F5, one watermark"), ("promote", "snapshots, live"),
                                     ("quality", "F6 → K1 gates")])

    up_l = (BY + TY + TH) / 2 + 4
    path([(sx[0] + 40, BY), (sx[0] + 40, TY + TH + g)])
    label(sx[0] + 48, up_l, "W6  publish P1–P7")
    path([(sx[3] + 60, BY), (sx[3] + 60, TY + TH + g)])
    label(sx[3] + 68, up_l, "E3  commit, promote")
    path([(sx[4] + 60, BY), (sx[4] + 60, TY + TH + g)])
    label(sx[4] + 68, up_l, "ordered updates")

    # ---- substrate, observations, acquisition, sources
    DY, DH = 944, 120
    zone(L, DY, R - L, DH, "wz", "Table + dataflow substrate: versioned tables are truth, queues carry pointers",
         "Lance on GCS · Postgres queues · DataFusion")
    xs, w = slots(L + 14, R - 14, 6)
    flow(xs, w, DY + 38, 40, list(range(6)), [
        ("parse", "70,602 docs/s"), ("extract", "metadata, text"), ("classify", "change class"),
        ("select", "H3b, before embedding"), ("embed", "admitted rows only"), ("passages + features", "derived columns")])
    xt, wt = slots(L + 14, R - 14, 8, 8)
    for x, s_ in zip(xt, ["doorbells", "keyed feeds", "outbox", "outlinks → frontier", "link graph",
                          "robots directives", "migrations (E5)", "purges"]):
        rect(x, DY + 88, wt, 22, "tag", 11)
        t(x + wt / 2, DY + 103, s_, "s", "middle")
    path([(300, DY), (300, BY + BH + g)])
    label(308, (DY + BY + BH) / 2 + 4, "W5  document-table cut V_n")
    path([(890, DY), (890, BY + BH + g)])
    label(898, (DY + BY + BH) / 2 + 4, "E1  every processed doc, before selection")

    OY, OH = 1104, 90
    zone(L, OY, R - L, OH, "wz", "Observation layer: immutable, one clock per source")
    xs, w = slots(L + 14, R - 14, 5)
    for x, (name, *d) in zip(xs, [("crawl history", "1.99×10¹² rows · 180 days"),
                                  ("vendor deliveries", "manifests, enter the KE · E2"),
                                  ("live-feed logs", "events, enter the KE"),
                                  ("P-OBS commit", "create-only pack → outbox"),
                                  ("digest", "SHA-256 of the decoded body")]):
        chip(x, OY + 38, w, 40, name, d)
    path([(600, OY), (600, DY + DH + g)])
    label(608, (OY + DY + DH) / 2 + 4, "W3b  1.28×10⁵ observation rows/s committed")

    QY, QH = 1234, 92
    zone(L, QY, R - L, QH, "wz", "Acquisition, shared by every consumer")
    xs, w = slots(L + 14, R - 14, 6)
    flow(xs, w, QY + 38, 42, [0, 1, 2, 3, 4], [
        ("C1 frontier", "2×10¹² URLs · TiKV"), ("C2 refresh", "per-page intervals"),
        ("C3 politeness", "robots never looser than *"), ("C4 fetch fleet", "9.94×10⁹ attempts/day"),
        ("C5 render fleet", "12% of fetches, Playwright")])
    chip(xs[5], QY + 38, w, 42, "C6 live fetch", ["/contents, home write-back"])
    path([(600, QY), (600, OY + OH + g)])
    label(608, (QY + OY + OH) / 2 + 4, "W3  a render is its own observation")

    SRY = 1362
    rect(L, SRY, R - L, 36, "ext", 18)
    t(600, SRY + 23, "Sources: the web · sitemaps + feeds · vendor datasets + APIs · live feeds · "
      "partner DBs (agent tools only)", "n", "middle")
    path([(600, SRY), (600, QY + QH + g)])

    # ---- shared planes
    PY = 1436
    t(L, PY - 10, "SHARED BY BOTH PATHS", "k")
    zone(L, PY, R - L, 98, "sh", "Model-serving plane: GPU · vLLM · off-the-shelf models · 828 GPUs",
         "read pools isolated from write work")
    xs, w = slots(L + 14, R - 14, 4)
    for x, (name, *d) in zip(xs, [("read pool · 335", "Q 6 · H 180 · L 111 · V 36 · archive 2",
                                   "classify, rerank, highlights, Answer"),
                                  ("write pool · 448", "EMB 222 · EXT 195 · CLS 17 · resolve 14",
                                   "processing, KE, embeddings"),
                                  ("LLM lane · 45", "self-hosted small model", "for Websets"),
                                  ("class register", "origin × stage priority",
                                   "fresh > refresh > … > shadow")]):
        chip(x, PY + 38, w, 50, name, d)

    CY = 1548
    zone(L, CY, R - L, 104, "sh", "Cross-cutting planes, across every layer")
    xs, w = slots(L + 14, R - 14, 5)
    for i, (x, (name, *d)) in enumerate(zip(xs, [
            ("K3 removal", "quorum: 2 + 2 + witness", "deny before top-k, at hydration", "fails closed"),
            ("K1 evaluation", "per-slice release gates", "T2-served stratum", "recall floor 0.90"),
            ("K2 observability", "SLOs · freshness lanes", "drills · coordination", "FROZEN mode on home loss"),
            ("K4 cost", "price book, unit costs", "$1.41 per 1,000 requests", "one CSV derives every figure"),
            ("control", "release + model registries", "budget ledger", "spend lease broker")])):
        chip(x, CY + 34, w, 62, name, d, "em" if i == 0 else "box")

    ly = H - 16
    path([(L, ly - 4), (L + 34, ly - 4)], read=True)
    t(L + 42, ly, "read path (a query), top down", "s")
    path([(L + 230, ly - 4), (L + 264, ly - 4)])
    t(L + 272, ly, "write path (a page), bottom up", "s")
    t(L + 480, ly, "R, W, E, O: hop ids in spec §III.3", "s")
    t(R, ly, "after spec §III.1, HLD v2 · GCP us-central1 + us-east4", "s", "end")

    style = SYS_STYLE.format(font=FONT, **th)
    defs = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="tip"/></marker>'
            '<marker id="aa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="tipa"/></marker></defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{esc(SYSTEM_LABEL)}"><style>{style}</style>{defs}'
            f'<rect width="100%" height="100%" fill="{th["bg"]}"/>\n' + "\n".join(out) + "\n</svg>\n")


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for name, render in (("board", lambda t: render_board(THEMES[t])), ("system", render_system)):
        for theme_name in THEMES:
            out = HERE / f"{name}-{theme_name}.svg"
            text = render(theme_name)
            if check:
                if not out.exists() or out.read_text() != text:
                    stale.append(out.name)
            else:
                out.write_text(text)
    if stale:
        print("stale:", ", ".join(stale), "- run docs/overview/build_svgs.py")
        return 1
    print("svgs up to date" if check else "svgs written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
