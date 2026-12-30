#!/usr/bin/env python3
"""Render the README's diagrams as standalone SVGs.

Sources, next to this script:
  systems-design.excalidraw   the full design board; open it at https://excalidraw.com to edit it
  render_system()             the README's system diagram, after spec §III.1 (HLD v2)

Outputs, next to this script:
  system-dark.svg                         the whole system, readable inline; dark only, by design
  board-light.svg, board-dark.svg         the whole board, for opening full size

The board is drawn in a clean style rather than Excalidraw's hand-drawn one. Only the element
kinds the board uses are supported (rectangles, straight or bent arrows, free text); anything
else stops the build. Each SVG carries its own colours, because an image cannot read the
page's CSS. The system diagram checks its own text widths and stops the build when a label
would overflow its box. Run with --check to fail when a committed SVG differs from what the
sources give.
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

# The README's one diagram: the layers of spec §III.1 (HLD v2), drawn dark in the style of the
# episteme-search README. Mint zones serve a query (read them top down), dark-green zones index
# the web (read them bottom up), dashed boxes sit outside the system, and mint wires carry the
# query path. Labels are plain English and each zone names the Part of the spec that owns it.
# Figures are the spec's design point (Appendix H, worksheet v4); latencies are targets.
SYS = dict(ink="#eef1ef", mute="#a4aca7", card="#161b22", field="#11372a", pale="#0f2219",
           acc="#b8f5d0", bg="#0d1117")

SYS_STYLE = """
text{{font-family:{font};font-size:12px;fill:{ink}}}
.z{{font-weight:700;font-size:15px}}
.title{{font-weight:700;font-size:17px}}
.p{{fill:{acc};font-weight:600;font-size:12px}}
.pi{{fill:{mute};font-weight:600;font-size:12px}}
.zn{{fill:{mute};font-size:12px}}
.n{{font-weight:600;font-size:13px}}
.num{{fill:{acc};font-weight:700}}
.numi{{fill:{mute};font-weight:700}}
.d{{fill:{mute};font-size:12px}}
.k{{fill:{mute};font-size:11px;font-weight:700;letter-spacing:.08em}}
.ka{{fill:{acc};font-size:11px;font-weight:700;letter-spacing:.08em}}
.t{{fill:{mute};paint-order:stroke;stroke:{bg};stroke-width:5px;stroke-linejoin:round}}
.ta{{fill:{acc};font-weight:600;paint-order:stroke;stroke:{bg};stroke-width:5px;stroke-linejoin:round}}
.tg{{fill:{mute};font-size:11.5px}}
.st{{fill:{acc};font-size:10px;font-weight:700}}
.box{{fill:{card};stroke:{ink};stroke-width:1.1}}
.em{{fill:{card};stroke:{acc};stroke-width:2}}
.in{{fill:{bg};stroke:{mute};stroke-width:1.1}}
.ext{{fill:{bg};stroke:{ink};stroke-width:1.2;stroke-dasharray:5 4}}
.zone{{fill:{field};stroke:{ink};stroke-width:1.4}}
.wz{{fill:{pale};stroke:{ink};stroke-width:1.1}}
.sh{{fill:{pale};stroke:{mute};stroke-width:1.1;stroke-dasharray:2 3}}
.tag{{fill:{card};stroke:{mute};stroke-width:.9}}
.stg{{fill:{field};stroke:{acc};stroke-width:.8}}
.w{{stroke:{ink};stroke-width:1.4;fill:none;stroke-linejoin:round}}
.a{{stroke:{acc};stroke-width:2.2;fill:none;stroke-linejoin:round}}
.r{{stroke:{mute};stroke-width:1.1;fill:none;stroke-linejoin:round}}
.kl{{stroke:{mute};stroke-width:1}}
.kla{{stroke:{acc};stroke-width:1}}
"""

W = 1200
L, R = 58, 1170      # zone edges; the left margin holds the path labels
XR2 = 1100           # right edge of acquisition and the substrate, leaving a channel
CX = 1135            # the channel: vendor data and live feeds skip the crawler and the substrate

SYSTEM_LABEL = (
    "The exa-clone system, after spec Part III. Query path, top down: clients (agents, apps, Python and "
    "TypeScript SDKs, the MCP adapter) call the gateway, which assigns a request id, geo-blocks and "
    "routes, sheds overload, checks the API key, checks team standing and content policy, applies GCRA "
    "rate limits and a spend lease, dispatches and meters. Serving runs sixteen steps: admit, normalise, "
    "an exact result cache, bind one read set (index release, Knowledge Engine version, models), "
    "classify and route, plan, fan out to about 39 shards, merge keyword, vector, entity, geo and live "
    "candidates, apply removals and filters before any top-k, collapse and fuse, light and heavy "
    "rerank, hydrate the text that was ranked, add highlights, apply the usage gate and respond with the "
    "release id. The agentic products (Answer, Agent runs, Websets and Monitors, Code context) own no "
    "index; jobs run on a durable runtime with an LLM gateway and call search as a tool. Reads go to "
    "five stores: the web index (100 billion documents, 232 TB of RAM), the content store, tenant "
    "corpora, the Knowledge Engine and live stores. Indexing path, bottom up: the web, sitemaps and RSS "
    "feed acquisition (frontier, scheduling, politeness, fetch, render, and live fetch for missing or "
    "stale copies); every crawl fetch and render becomes an immutable observation; vendor data and live "
    "feeds go straight to the Knowledge Engine; the table substrate parses, extracts, classifies, "
    "selects (dedup, eligibility, value, tier target) and embeds; the web-index build makes keyword, "
    "embedding, vector and filter views and publishes a release every 60 seconds; Knowledge Engine "
    "construction extracts claims, resolves entities, reconciles sources, commits, gates and promotes. "
    "A shared plane of 828 GPUs on vLLM serves both paths, and cross-cutting planes for removal, "
    "evaluation, observability, regions and cost span every layer."
)

_NARROW = set("iljtfr.,:;'|!·()[]1 /-")
_WIDE = set("mwMW%@")


def text_w(s: str, size: float, bold: bool = False) -> float:
    """A rough Inter width, so the build fails before a label overflows its box."""
    em = 0.0
    for ch in s:
        if ch in _NARROW:
            em += 0.32
        elif ch in _WIDE:
            em += 0.86
        elif ch.isupper() or ch in "→←↑↓≈≤≥×∪":
            em += 0.68
        elif ch.isdigit():
            em += 0.64
        else:
            em += 0.56
    return em * size * (1.06 if bold else 1.0)


def S(name, *details, stage=None, kind="step"):
    """One box: a numbered step, an input (dashed) or a plain box."""
    return dict(name=name, details=details, stage=stage, kind=kind)


def render_system() -> str:
    c = SYS
    out: list[str] = []
    over: list[str] = []
    g = 3  # clearance so an arrowhead stops short of its target

    def fit(s, size, room, where, bold=False):
        need = text_w(s, size, bold)
        if need > room:
            over.append(f"{where}: {s!r} needs {need:.0f} px, has {room:.0f}")

    def t(x, y, s, cls, anchor="start"):
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        out.append(f'<text x="{x:g}" y="{y:g}" class="{cls}"{a}>{esc(s)}</text>')

    def rect(x, y, w, h, cls, rx=6):
        out.append(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>')

    def wire(pts, kind="w", head=True):
        d = "M" + " L".join(f"{x:g} {y:g}" for x, y in pts)
        m = f' marker-end="url(#m{kind})"' if head else ""
        out.append(f'<path class="{kind}" d="{d}"{m}/>')

    def zone(x, y, w, h, cls, title, part=None, note=None):
        rect(x, y, w, h, cls, 10)
        t(x + 16, y + 26, title, "z")
        used = 16 + text_w(title, 15, True)
        if part:
            t(x + used + 10, y + 26, part, "p" if cls == "zone" else "pi")
            used += 10 + text_w(part, 12, True)
        if note:
            fit(note, 12, w - used - 40, f"{title} (note)")
            t(x + w - 16, y + 26, note, "zn", "end")

    def chip(x, y, w, h, item, num=None):
        cls = {"step": "box", "in": "in", "plain": "box", "em": "em"}[item["kind"]]
        rect(x, y, w, h, cls)
        name, details, stage = item["name"], item["details"], item["stage"]
        n = 1 + len(details)
        top = y + (h - (13 + 15 * (n - 1))) / 2 + 10.5
        room = w - 20 - (32 if stage else 0)
        if num is not None:
            ns = str(num)
            out.append(f'<text x="{x + 10:g}" y="{top:g}" class="n"><tspan class="num">{ns}</tspan>'
                       f'<tspan dx="6">{esc(name)}</tspan></text>')
            room -= text_w(ns, 13, True) + 6
        else:
            t(x + 10, top, name, "n")
        fit(name, 13, room, name, True)
        for i, d in enumerate(details):
            t(x + 10, top + 15 * (i + 1), d, "d")
            fit(d, 12, w - 20, name)
        if stage:
            rect(x + w - 34, y + 7, 26, 15, "stg", 7.5)
            t(x + w - 21, y + 18, stage, "st", "middle")

    def height(items):
        lines = max(1 + len(i["details"]) for i in items if i)
        return 13 + 15 * (lines - 1) + 20

    def grid(x0, x1, y0, cols, items, gx=12, gy=18, start=1, h=None):
        """Lay items out row by row; consecutive steps are joined, rows by a wrap wire."""
        h = h or height(items)
        w = (x1 - x0 - gx * (cols - 1)) / cols
        steps, num = [], start
        for i, item in enumerate(items):
            if item is None:
                continue
            r, col = divmod(i, cols)
            x, y = x0 + col * (w + gx), y0 + r * (h + gy)
            if item["kind"] == "step":
                chip(x, y, w, h, item, num)
                steps.append((x, y))
                num += 1
            else:
                chip(x, y, w, h, item)
        for (xa, ya), (xb, yb) in zip(steps, steps[1:]):
            if ya == yb:
                wire([(xa + w, ya + h / 2), (xb - g, yb + h / 2)], "r")
            else:
                mid = ya + h + gy / 2
                wire([(xa + w / 2, ya + h), (xa + w / 2, mid), (xb + w / 2, mid), (xb + w / 2, yb - g)], "r")
        rows = (len(items) + cols - 1) // cols
        return w, h, y0 + rows * h + (rows - 1) * gy

    def label(x, y, s, cls="t", anchor="start", room=None):
        t(x, y, s, cls, anchor)
        if room is not None:
            fit(s, 12, room, "label", cls == "ta")

    def vlabel(x, y0, y1, s, cls):
        """A path label running up the left margin, with a rule above and below it."""
        mid = (y0 + y1) / 2
        half = text_w(s, 11, True) * 1.1 / 2 + 10
        line = "kla" if cls == "ka" else "kl"
        out.append(f'<path class="{line}" d="M{x:g} {y0:g} L{x:g} {mid - half:g} M{x:g} {mid + half:g} L{x:g} {y1:g}"/>')
        out.append(f'<text class="{cls}" text-anchor="middle" transform="translate({x + 4:g} {mid:g}) rotate(-90)">'
                   f'{esc(s)}</text>')

    def rlabel(x, y0, y1, s):
        mid = (y0 + y1) / 2
        out.append(f'<text class="t" text-anchor="middle" transform="translate({x:g} {mid:g}) rotate(-90)">'
                   f'{esc(s)}</text>')
        fit(s, 12, y1 - y0 - 16, "channel label")

    # ---- title and clients
    t(L, 30, "exa-clone: the system at a glance", "title")
    t(R, 30, "a design spec for a search engine and agent runtime; every zone names its Part of the spec", "zn", "end")
    y = 48
    rect(L, y, R - L, 40, "ext", 20)
    s = "Clients: AI agents and apps · Python and TypeScript SDKs · MCP adapter · webhook receivers (C1)"
    t((L + R) / 2, y + 25, s, "n", "middle")
    fit(s, 13, R - L - 40, "clients", True)
    GY = y + 40 + 42
    wire([(600, y + 40), (600, GY - g)], "a")
    label(612, y + 40 + 27, "/search · /contents · /answer · /agent/runs · /websets · C1: /findSimilar, /monitors",
          "ta", room=R - 612)

    # ---- gateway
    gw_items = [
        S("request id", "assigned first, with", "the ingress time"),
        S("geo-block, route", "403 if blocked;", "retired paths 410"),
        S("overload gate", "sheds load once, on", "serving's signal"),
        S("API key check", "hashed-key lookup,", "local; revoked keys"),
        S("standing, parse", "team standing; parse,", "content policy"),
        S("rate limits", "GCRA token buckets;", "queue, else 429"),
        S("spend, dispatch", "local spend lease;", "dispatch, then meter")]
    gh = height(gw_items)
    GH = 40 + gh + 14
    zone(L, GY, R - L, GH, "zone", "Gateway + platform shell", "Part XI",
         "Rust (axum) · 4,000 requests/s mean, 10,000 peak")
    grid(L + 14, R - 14, GY + 40, 7, gw_items)

    # ---- serving and agentic
    SX1, AX0 = 800, 846
    SY = GY + GH + 40
    sv_items = [
        S("admit", "adaptive per-region limit;", "sheds batch before deep"),
        S("normalise", "model-free, deterministic"),
        S("result cache", "exact repeats, ≈ 5% hits;", "hits re-checked, returned"),
        S("bind a read set", "pins index release R,", "KE version K_R, model M"),
        S("classify + route", "rules + exemplar kNN", "on the query embedding"),
        S("plan", "the search type fixes", "stages and deadline"),
        S("fan out", "≈ 39 shard RPCs, hedged", "late shards: partial flag"),
        S("merge lists", "keyword ∪ vector ∪ entity", "∪ geo ∪ live (C2)"),
        S("eligibility", "removals and filters apply", "before any top-k"),
        S("collapse + fuse", "duplicates collapse;", "one reciprocal-rank order"),
        S("light rerank", "50 candidates", "(20 on lite)"),
        S("heavy rerank", "top 15, a 0.6B model;", "not on lite; may skip"),
        S("hydrate", "one GET per result: the", "same text the ranker saw"),
        S("highlights", "BM25 prefilter, then", "a light cross-encoder"),
        S("usage gate", "page AI-use rules, before", "any LLM or agent input"),
        S("respond", "names the release it read;", "metered")]
    sh_ = height(sv_items)
    sv_bottom = SY + 40 + 4 * sh_ + 3 * 18
    ag_items = [
        S("Answer", "in-request synthesis + grounding verifier"),
        S("Agent runs", "a step loop, spend ledgers; deep search tools"),
        S("Websets + Monitors", "one find-and-verify engine; Monitors at C1", "candidates from the KE and from search"),
        S("Code context", "a query class over Search", stage="C1"),
        S("durable job runtime", "one job model; cancel lands within 5 s;", "event replay, signed webhooks (C1)"),
        S("LLM gateway", "reserve, then settle; external or self-hosted")]
    SH = max(sv_bottom + 34, SY + 40 + sum(height([i]) for i in ag_items) + 8 * 5 + 14) - SY
    zone(L, SY, SX1 - L, SH, "zone", "Serving: one search surface", "Part IX",
         "Rust (tokio) · p50 targets: lite 200 ms, auto 1 s")
    grid(L + 14, SX1 - 14, SY + 40, 4, sv_items, h=sh_, gy=max(18, (SH - 40 - 38 - 4 * sh_) / 3))
    s = "Contents serves the stored copy, or fetches live if none or older than maxAgeHours · deep: expand, pool, rerank"
    t(L + 16, SY + SH - 14, s, "d")
    fit(s, 12, SX1 - L - 32, "serving note")
    zone(AX0, SY, R - AX0, SH, "zone", "Agentic products", "Part X", "own no index")
    ay = SY + 40
    for item in ag_items:
        h = height([item])
        chip(AX0 + 14, ay, R - AX0 - 28, h, item)
        ay += h + 8
    # gateway → serving and agentic, agentic → serving
    wire([(330, GY + GH), (330, SY - g)], "a")
    label(342, GY + GH + 26, "admitted, with one tenant context", "ta")
    wire([(1008, GY + GH), (1008, SY - g)], "a")
    label(996, GY + GH + 26, "jobs: one per idempotency key", "ta", "end")
    wire([(AX0, SY + 74), (SX1 + g, SY + 74)], "a")
    label((SX1 + AX0) / 2, SY + 62, "tools", "ta", "middle")

    # ---- the read-side stores
    TY = SY + SH + 56
    bus = SY + SH + 26
    st_items = [
        S("Web index", "3 value tiers, never overlapping", "keyword · vector · filter shards",
          "100 B docs, 1.5 B entity pages", "232 TB of RAM across replicas"),
        S("Content store", "parsed text records,", "written by the substrate",
          "GCS + NVMe; 1 GET per result", "version index: Snapshot (C2)"),
        S("Tenant corpora", "a segment set per corpus", "beside the public shards",
          "uploads via the gateway", "deletes via a tombstone log", stage="C3"),
        S("Knowledge Engine (KE)", "graph · entity vectors · full text", "time series · geo",
          "reads at one commit time", "hot tier: 9 nodes per replica"),
        S("Live stores", "fast-changing facts (flights)", "updates in per-key order",
          "template render, no LLM", "not pinned: read latest", stage="C2")]
    sw, th, _ = grid(L, R, TY, 5, [dict(i, kind="plain") for i in st_items], gx=14)
    TH = th
    centers = [L + i * (sw + 14) + sw / 2 for i in range(5)]
    wire([(330, SY + SH), (330, bus)], "a", head=False)
    wire([(centers[0], bus), (centers[4], bus)], "a", head=False)
    for cx in centers:
        wire([(cx, bus), (cx, TY - g)], "a")
    label(centers[2] + 12, bus - 8, "one read set per request; live stores read latest", "ta")

    # ---- build and Knowledge Engine construction
    BY = TY + TH + 44
    BX1, KX0 = 603, 623
    ke_items = [
        S("extract claims", "rules first, LLM last"), S("resolve entities", "reversible merges"),
        S("truth discovery", "reconcile sources"), S("statements", "bitemporal revisions"),
        S("commit", "one timestamp per txn"), S("quality gates", "KE evaluation"),
        S("promote", "validated base, 12-hourly"), None,
        S("vendor + live feeds", "enter here directly", kind="in")]
    kh = height(ke_items)
    kgrid = 3 * kh + 2 * 18
    bh = (kgrid - 18) / 2
    bd_items = [
        S("build views", "keyword: custom crate", "embeddings → vectors", "filters: roaring bitmaps"),
        S("release", "every ≈ 60 s, a cut", "applies select's verdicts;", "one manifest per release"),
        S("replicate, activate", "segments to each region;", "a fenced, forward-only", "registry"),
        S("tier plan", "daily: T0 · T1 · T2 by", "value; each served doc", "in exactly one", kind="plain"),
        S("segment store", "compaction, pin replay;", "pins kept 7 days", kind="plain"),
        S("entity pages", "rendered from KE facts;", "join the next release", kind="in")]
    BH = 40 + kgrid + 14
    zone(L, BY, BX1 - L, BH, "wz", "Web-index build", "Part VIII", "Rust · manifests on GCS")
    grid(L + 14, BX1 - 14, BY + 40, 3, bd_items, h=bh)
    zone(KX0, BY, R - KX0, BH, "wz", "Knowledge Engine construction", "Part VII", "Rust on DataFusion")
    grid(KX0 + 14, R - 14, BY + 40, 3, ke_items, h=kh)
    ey = BY + 40 + bh + 18 + bh / 2
    wire([(KX0, ey), (BX1 - 14 + g, ey)])
    up_y = BY - 18
    wire([(centers[0], BY), (centers[0], TY + TH + g)])
    label(centers[0] + 12, up_y, "publish each release")
    wire([(centers[3], BY), (centers[3], TY + TH + g)])
    label(centers[3] + 12, up_y, "commit, promote")
    wire([(centers[4], BY), (centers[4], TY + TH + g)])
    label(centers[4] + 12, up_y, "ordered updates")

    # ---- the substrate
    DY = BY + BH + 40
    db_items = [
        S("parse", "70.6 k docs/s;", "HTML, PDF, OCR tiers"), S("extract", "main text,", "change class"),
        S("classify", "metadata, language,", "page type"), S("select", "dedup, eligibility,", "value, tier target"),
        S("embed", "admitted rows only,", "GPU write pool"), S("derive", "passages, features,", "derived columns")]
    dh = height(db_items)
    DH = 40 + dh + 14
    zone(L, DY, XR2 - L, DH, "wz", "Table + dataflow substrate", "Parts V–VI",
         "versioned tables are truth; queues carry pointers · Lance on GCS · Postgres queues")
    grid(L + 14, XR2 - 14, DY + 40, 6, db_items)
    wire([(330, DY), (330, BY + BH + g)])
    label(342, DY - 18, "select's verdicts, versioned doc table")
    wire([(900, DY), (900, BY + BH + g)])
    label(888, DY - 18, "every processed doc, before selection", anchor="end")

    # ---- observations
    OY = DY + DH + 40
    ob_items = [
        S("crawl history", "≈ 2 T rows, kept 180 days"), S("write once", "payload pack, then metadata"),
        S("unchanged page", "a pointer, by SHA-256 digest"), S("vendor deliveries", "manifests, with corrections"),
        S("live-feed logs", "events in per-key order")]
    oh = height(ob_items)
    OH = 40 + oh + 14
    zone(L, OY, R - L, OH, "wz", "Observation layer", "Part VI", "immutable · one clock per source · Lance on GCS")
    grid(L + 14, R - 14, OY + 40, 5, [dict(i, kind="plain") for i in ob_items])
    wire([(600, OY), (600, DY + DH + g)])
    label(612, OY - 18, "commit notices: pointers + keys · 128 k rows/s")
    wire([(CX, OY), (CX, BY + BH + g)])
    rlabel(CX - 9, BY + BH, OY, "straight to the KE")

    # ---- acquisition and sources
    QY = OY + OH + 40
    aq_items = [
        S("frontier", "2 T URLs; TiKV index"), S("schedule", "value vs price, per host"),
        S("politeness", "robots.txt, site budgets"), S("fetch", "9.9 B attempts/day"),
        S("render", "12% of good fetches"), S("live fetch", "missing or stale copy", kind="plain")]
    qh = height(aq_items)
    QH = 40 + qh + 12 + 16 + 12
    zone(L, QY, XR2 - L, QH, "wz", "Acquisition", "Part IV", "shared by every consumer · Rust (hyper) · Playwright")
    grid(L + 14, XR2 - 14, QY + 40, 6, aq_items)
    s = ("Crawler conduct: the page sees our real user agent; no stealth, proxy rotation, CAPTCHA solving, "
         "form submission or consent clicking")
    t(L + 16, QY + QH - 14, s, "d")
    fit(s, 12, XR2 - L - 32, "crawler note")
    wire([(600, QY), (600, OY + OH + g)])
    label(612, QY - 18, "every crawl fetch and render is an observation")

    SRY = QY + QH + 36
    rect(L, SRY, R - L, 40, "ext", 20)
    s = "Sources: the web · sitemaps and RSS · vendor datasets and APIs · live feeds · partner DBs (C2, agent tools only)"
    t((L + R) / 2, SRY + 25, s, "n", "middle")
    fit(s, 13, R - L - 40, "sources", True)
    wire([(600, SRY), (600, QY + QH + g)])
    label(612, SRY - 16, "pages, sitemaps, RSS")
    wire([(CX, SRY), (CX, OY + OH + g)])
    rlabel(CX - 9, OY + OH, SRY, "vendor data, live feeds")

    # ---- shared planes
    PY = SRY + 40 + 26
    gp_items = [
        S("read pool · 335 GPUs", "heavy rerank 180 · light + highlights 111", "verifier 36 · query encode 6 · old models 2",
          "us-central1 280 · us-east4 55"),
        S("write pool · 448 GPUs", "embedding 222 · claim extraction 195", "classify 17 · entity resolution 14",
          "home region only"),
        S("Websets lane · 45 GPUs", "a self-hosted ≈ 8B model", "behind the LLM gateway"),
        S("scheduling", "priority: fresh > refresh > discovery", "> dual-write > repair > backfill > shadow",
          "idle read GPUs lent, back in ≤ 2 s")]
    ph = height(gp_items)
    PH = 40 + ph + 14
    zone(L, PY, R - L, PH, "sh", "Model-serving plane: 828 GPUs", "Part VI",
         "vLLM · off-the-shelf models only · read pools isolated from write work")
    grid(L + 14, R - 14, PY + 40, 4, [dict(i, kind="plain") for i in gp_items])

    CY = PY + PH + 14
    xc_items = [
        S("Removal", "takedowns, opt-outs, noindex", "cross-region quorum (etcd)", "applied before top-k and at",
          "hydration; fails closed", kind="plain"),
        S("Evaluation", "every release gated per slice", "T2 vector recall ≥ 0.90", "KE quality feeds the gates",
          kind="plain"),
        S("Observability", "SLOs, freshness lanes, drills", "OpenTelemetry · Prometheus", "Jaeger", kind="plain"),
        S("Regions", "us-central1: home, all writes", "us-east4: a read region",
          "home lost: serve the last release", "write recovery ≤ 24 h", kind="plain"),
        S("Cost", "$1.41 per 1,000 requests", "COGS incl. LLM, list prices", "all figures from one worksheet",
          kind="plain")]
    ch = height(xc_items)
    CH = 40 + ch + 14
    zone(L, CY, R - L, CH, "sh", "Cross-cutting planes", "Part XII", "span every layer")
    grid(L + 14, R - 14, CY + 40, 5, xc_items)

    # ---- path labels and legend
    vlabel(40, GY, TY + TH, "QUERY PATH · READ TOP DOWN", "ka")
    vlabel(40, BY, SRY + 40, "INDEXING PATH · READ BOTTOM UP", "k")
    vlabel(40, PY, CY + CH, "SHARED", "k")

    ly = CY + CH + 30
    x = L
    wire([(x, ly - 4), (x + 30, ly - 4)], "a")
    t(x + 38, ly, "query path", "d")
    x += 38 + text_w("query path", 12) + 22
    wire([(x, ly - 4), (x + 30, ly - 4)])
    t(x + 38, ly, "indexing path", "d")
    x += 38 + text_w("indexing path", 12) + 22
    wire([(x, ly - 4), (x + 24, ly - 4)], "r")
    t(x + 32, ly, "next step", "d")
    x += 32 + text_w("next step", 12) + 22
    rect(x, ly - 12, 30, 16, "ext", 8)
    t(x + 38, ly, "outside the system", "d")
    x += 38 + text_w("outside the system", 12) + 22
    rect(x, ly - 12, 26, 15, "stg", 7.5)
    t(x + 13, ly - 1, "C2", "st", "middle")
    t(x + 34, ly, "added after the C0 core (C1–C3)", "d")
    fit("added after the C0 core (C1–C3)", 12, R - x - 34, "legend")
    s = ("Layers after spec §III.1. Figures are the full-scale design point (Appendix H, worksheet v4); "
         "latencies are targets.")
    t(L, ly + 22, s, "d")
    fit(s, 12, R - L, "legend note")
    H = ly + 40

    if over:
        raise SystemExit("text overflows:\n  " + "\n  ".join(over))
    style = SYS_STYLE.format(font=FONT, **c)
    marker = ('<marker id="m{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{s}" markerHeight="{s}" '
              'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{f}"/></marker>')
    defs = "<defs>" + "".join(marker.format(k=k, s=s, f=f) for k, s, f in
                              (("w", 7, c["ink"]), ("a", 7, c["acc"]), ("r", 6, c["mute"]))) + "</defs>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:g}" viewBox="0 0 {W} {H:g}" '
            f'role="img" aria-label="{esc(SYSTEM_LABEL)}"><style>{style}</style>{defs}'
            f'<rect width="100%" height="100%" fill="{c["bg"]}"/>\n' + "\n".join(out) + "\n</svg>\n")


def main() -> int:
    check = "--check" in sys.argv[1:]
    outputs = {f"board-{t}.svg": (lambda t=t: render_board(THEMES[t])) for t in THEMES}
    outputs["system-dark.svg"] = render_system
    stale = []
    for name, render in outputs.items():
        out, text = HERE / name, render()
        if check:
            if not out.exists() or out.read_text() != text:
                stale.append(name)
        else:
            out.write_text(text)
    if stale:
        print("stale:", ", ".join(stale), "- run docs/overview/build_svgs.py")
        return 1
    print("svgs up to date" if check else "svgs written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
