#!/usr/bin/env python3
"""Render the exa-clone design: one canonical design in nine sections, plus the original board.

Sources, next to this script:
  design_content.py           every card, flow, table and record strip of sections 0 and 2-8, as data
  system_body()               section 1, the system map, after spec §III.1 (HLD v2)
  systems-design.excalidraw   the original hand-drawn board, kept as it was and no longer maintained

Outputs, next to this script (dark only, by design, except the board):
  design/NN-name.svg                one image per section, shown in the README and in design.md
  design-dark.svg                   the whole design as one image
  design.md                         the section-by-section page, with each section's text for search
  board-light.svg, board-dark.svg   the board, drawn in a clean style
The build also writes the README's design sections, between its two markers, from the same sources.

The design checks its own text widths and stops the build when a label would overflow its box; set
DESIGN_LINT=1 to list card bullets that wrap to a stub line. Each SVG carries its own colours,
because an image cannot read the page's CSS. Run with --check to fail when a committed output
differs from what the sources give.
"""
import html
import json
import os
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
           acc="#b8f5d0", bg="#0d1117", soft="#d6dcd8", warn="#f2b6a6", wfill="#2a1714")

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


def system_body(number=None) -> tuple[str, float]:
    """The system map. With a number it opens with a section header, as in the full design."""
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
    if number is None:
        t(L, 30, "exa-clone: the system at a glance", "title")
        t(R, 30, "a design spec for a search engine and agent runtime; every zone names its Part of the spec", "zn", "end")
    else:
        out.append(section_header(number, "The system at a glance", "Part III",
                                  "the layers of HLD v2; every zone names its Part of the spec"))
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
        raise SystemExit("text overflows in the system map:\n  " + "\n  ".join(over))
    return "\n".join(out), H


# ---------------------------------------------------------------- the design sections

# The unified design is the system map plus eight sections of cards, flows, tables and record
# strips. They share the map's palette and its meaning: mint is the query path, dark green the
# indexing path, dashed boxes sit outside the system. Warm red marks failures and refusals.
# Content lives in design_content.py; this part only lays it out and checks it fits.
SEC_STYLE = """
.sn{{fill:{acc};font-weight:700;font-size:22px}}
.sx{{font-weight:700;font-size:20px}}
.ct{{font-weight:700;font-size:13px}}
.cx{{fill:{warn};font-weight:700;font-size:13px}}
.b{{fill:{soft};font-size:11.5px}}
.bd{{fill:{mute};font-size:11.5px}}
.bx{{fill:{warn};font-size:11.5px}}
.fn{{font-size:11px;text-anchor:middle}}
.el{{fill:{mute};font-size:10.5px;paint-order:stroke;stroke:{bg};stroke-width:4px;stroke-linejoin:round}}
.elx{{fill:{warn};font-size:10.5px;paint-order:stroke;stroke:{bg};stroke-width:4px;stroke-linejoin:round}}
.th{{fill:{acc};font-size:10.5px;font-weight:700;letter-spacing:.06em}}
.td{{fill:{soft};font-size:11.5px}}
.tdb{{font-weight:600;font-size:11.5px}}
.c0{{fill:{card};stroke:{mute};stroke-width:1}}
.cw{{fill:{pale};stroke:{mute};stroke-width:1}}
.cr{{fill:{field};stroke:{mute};stroke-width:1}}
.cq{{fill:{card};stroke:{acc};stroke-width:1.4}}
.cf{{fill:{wfill};stroke:{warn};stroke-width:1.2}}
.pn{{fill:{bg};stroke:{mute};stroke-width:1}}
.lb{{fill:{bg}}}
.nd{{fill:{card};stroke:{ink};stroke-width:1}}
.nq{{fill:{field};stroke:{acc};stroke-width:1.3}}
.nf{{fill:{wfill};stroke:{warn};stroke-width:1.1}}
.ni{{fill:{bg};stroke:{ink};stroke-width:1.1;stroke-dasharray:4 3}}
.rw{{fill:#1c232c}}
.ru{{stroke:{mute};stroke-width:.8}}
.x{{stroke:{warn};stroke-width:1.2;fill:none;stroke-linejoin:round}}
"""

BUL, BUL_LH, NODE, NODE_LH, CELL, CELL_LH = 11.5, 15.5, 11, 13.5, 11.5, 15


GLUE = {"≈", "≤", "≥", "<", ">", "=", "≠", "×", "~"}
UNITS = {"s", "ms", "min", "h", "d", "days", "b", "kb", "mb", "gb", "tb", "pb", "mib", "gib", "%"}


def wrap(s: str, size: float, room: float, over: list, what: str, bold=False) -> list[str]:
    """Greedy word wrap with the text_w estimate; a word wider than the room is an overflow."""
    lines, cur = [], ""
    words = []
    for word in s.split(" "):  # keep a sign such as ≈ or ≤, and a unit, on the same line as its number
        last = words[-1].split(" ")[-1] if words else ""
        if words and (last in GLUE or (last[-1:].isdigit() and (word in GLUE - {"≈", "~"}
                                                                  or word.rstrip(",;:)").lower() in UNITS))):
            words[-1] += " " + word
        else:
            words.append(word)
    for word in words:
        trial = f"{cur} {word}" if cur else word
        if text_w(trial, size, bold) <= room:
            cur = trial
            continue
        if cur:
            lines.append(cur)
        cur = word
        if text_w(word, size, bold) > room:
            over.append(f"{what}: word {word!r} is wider than {room:.0f} px")
    if cur:
        lines.append(cur)
    return lines


class Body:
    """SVG elements for one section, drawn from y = 0, with the build's overflow guard."""

    def __init__(self, what: str):
        self.out: list[str] = []
        self.over: list[str] = []
        self.what = what

    def t(self, x, y, s, cls, anchor="start"):
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        self.out.append(f'<text x="{x:g}" y="{y:.1f}" class="{cls}"{a}>{esc(s)}</text>')

    def rect(self, x, y, w, h, cls, rx=6):
        self.out.append(f'<rect class="{cls}" x="{x:g}" y="{y:.1f}" width="{w:g}" height="{h:.1f}" rx="{rx:g}"/>')

    def wire(self, pts, kind="r", head=True):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        m = f' marker-end="url(#m{kind})"' if head else ""
        self.out.append(f'<path class="{kind}" d="{d}"{m}/>')

    def fit(self, s, size, room, where, bold=False):
        need = text_w(s, size, bold)
        if need > room:
            self.over.append(f"{self.what} / {where}: {s!r} needs {need:.0f} px, has {room:.0f}")

    def wrap(self, s, size, room, where, bold=False):
        return wrap(s, size, room, self.over, f"{self.what} / {where}", bold)


def section_header(number, title, part, note) -> str:
    b = Body(f"section {number}")
    b.t(L, 30, str(number), "sn")
    x = L + text_w(str(number), 22, True) + 12
    b.t(x, 30, title, "sx")
    x += text_w(title, 20, True) + 12
    if part:
        b.t(x, 30, part, "p")
        x += text_w(part, 12, True)
    if note:
        b.fit(note, 12, R - x - 24, "note")
        b.t(R, 30, note, "zn", "end")
    if b.over:
        raise SystemExit("text overflows:\n  " + "\n  ".join(b.over))
    return "\n".join(b.out)


CARD_CLS = {"": "c0", "write": "cw", "read": "cr", "gate": "cq", "fail": "cf"}


LINT: list[str] = []


def card_lines(b, c, w):
    pad = 12
    room = (w - 2 * pad - 11) * 0.98  # the width estimate can run a little short
    lines = []
    for i, item in enumerate(c["bullets"]):
        wrapped = b.wrap(item, BUL, room, c["title"])
        if len(wrapped) > 1 and text_w(wrapped[-1], BUL) < room * 0.3:
            LINT.append(f"{b.what} / {c['title']}: over by {text_w(item, BUL) - room:.0f} px: {item!r}")
        for j, ln in enumerate(wrapped):
            lines.append((i, j, ln))
    return lines


def card_height(b, c, w):
    lines = card_lines(b, c, w)
    gaps = len(c["bullets"]) - 1
    return 40 + len(lines) * BUL_LH + gaps * 2.5 + 8


def draw_card(b, c, x, y, w, h):
    pad = 12
    b.rect(x, y, w, h, CARD_CLS[c.get("kind", "")], 8)
    title_room = w - 2 * pad - (36 if c.get("stage") else 0)
    b.fit(c["title"], 13, title_room, "card title", True)
    b.t(x + pad, y + 23, c["title"], "cx" if c.get("kind") == "fail" else "ct")
    if c.get("stage"):
        b.rect(x + w - 38, y + 11, 26, 15, "stg", 7.5)
        b.t(x + w - 25, y + 22, c["stage"], "st", "middle")
    cls = "bx" if c.get("kind") == "fail" else "b"
    yy = y + 42
    prev = None
    for i, j, ln in card_lines(b, c, w):
        if prev is not None and i != prev:
            yy += 2.5
        if j == 0:
            b.t(x + pad, yy, "•", "bd")
        b.t(x + pad + 11, yy, ln, cls)
        yy += BUL_LH
        prev = i


def draw_cards(b, cards, y, x0=L, x1=R, cols=2, gap=12):
    """Cards in rows of `cols`; a card may span two columns. Each row takes its tallest card."""
    cw = (x1 - x0 - gap * (cols - 1)) / cols
    rows, row, used = [], [], 0
    for c in cards:
        span = c.get("span", 1)
        if used + span > cols:
            rows.append(row)
            row, used = [], 0
        row.append((c, used, span))
        used += span
    if row:
        rows.append(row)
    for row in rows:
        h = max(card_height(b, c, cw * span + gap * (span - 1)) for c, _, span in row)
        for c, col, span in row:
            draw_card(b, c, x0 + col * (cw + gap), y, cw * span + gap * (span - 1), h)
        y += h + gap
    return y - gap


def draw_flow(b, f, x, y, w):
    """A small flow: nodes on a (column, row) grid, joined by elbow wires; back edges run below."""
    g = 3
    pad = 14
    nodes = {k: dict(col=c, row=r, text=s, kind=kind) for k, c, r, s, *rest in f["nodes"]
             for kind in [rest[0] if rest else ""]}
    ncols = max(n["col"] for n in nodes.values()) + 1
    inner = w - 2 * pad
    gaps = [f.get("gap", 24)] * max(ncols - 1, 0)
    for e in f.get("edges", []):  # a labelled wire into a column widens the gap before it
        a, z = nodes[e[0]], nodes[e[1]]
        lab = e[2] if len(e) > 2 else ""
        if lab and z["col"] > a["col"] and (len(e) < 5 or e[4] in ("straight", "elbow")):
            k = z["col"] - 1
            elbow = a["row"] != z["row"]
            gaps[k] = max(gaps[k], text_w(lab, 10.5) + (24 if elbow else 12))
    nw = min(f.get("nw", 150), (inner - sum(gaps)) / ncols)
    spare = inner - ncols * nw - sum(gaps)
    if ncols > 1 and spare > 0:
        add = min(spare / (ncols - 1), f.get("gapmax", 70) - min(gaps))
        gaps = [gp + max(add, 0) for gp in gaps]
    span = ncols * nw + sum(gaps)
    x0 = x + pad + (inner - span) / 2
    colx = [x0]
    for gp in gaps:
        colx.append(colx[-1] + nw + gp)
    for n in nodes.values():
        n["lines"] = b.wrap(n["text"], NODE, nw - 14, f"{f['title']} node")
    nh = max(len(n["lines"]) for n in nodes.values()) * NODE_LH + 14
    pitch = nh + f.get("vgap", 16)
    above = any(len(e) > 4 and e[4] in ("above", "upleft") for e in f.get("edges", []))
    top = y + 40 + (16 if f.get("sub") else 0) + (16 if above else 0)
    for n in nodes.values():
        n["x"] = colx[n["col"]]
        n["y"] = top + n["row"] * pitch
    bottom = max(n["y"] for n in nodes.values()) + nh
    loops = 0
    labels = []
    paths = []
    for e in f.get("edges", []):
        a, z = nodes[e[0]], nodes[e[1]]
        lab = e[2] if len(e) > 2 else ""
        kind = e[3] if len(e) > 3 else "r"
        lcls = "elx" if kind == "x" else "el"
        ay, zy = a["y"] + nh / 2, z["y"] + nh / 2
        between = [n for n in nodes.values() if n is not a and n is not z and abs(n["y"] - a["y"]) < 1
                   and min(a["col"], z["col"]) < n["col"] < max(a["col"], z["col"])]
        route = e[4] if len(e) > 4 else None
        if route is None:
            if z["col"] > a["col"] and abs(a["y"] - z["y"]) < 1 and not between:
                route = "straight"
            elif z["col"] > a["col"]:
                route = "elbow"
            elif z["col"] == a["col"]:
                route = "vertical"
            else:
                route = "below"
        if route == "straight":
            dy = -6 if any(len(e2) > 4 and e2[4] == "back" and e2[0] == e[1] and e2[1] == e[0]
                           for e2 in f.get("edges", [])) else 0
            ay += dy
            zy += dy
            pts = [(a["x"] + nw, ay), (z["x"] - g, zy)]
            if lab:
                room = z["x"] - a["x"] - nw - 4
                b.fit(lab, 10.5, room, f"{f['title']} edge label")
                labels.append(((a["x"] + nw + z["x"]) / 2, ay - 5, lab, lcls, "middle"))
        elif route in ("elbow", "late"):
            gx = a["x"] + nw + min(12, (colx[a["col"] + 1] - a["x"] - nw) / 2)
            def blocked(row_y, c0, c1):
                return any(abs(n["y"] - row_y) < 1 and c0 < n["col"] < c1 for n in nodes.values())
            late = route == "late" or (z["col"] - a["col"] > 1 and blocked(z["y"], a["col"], z["col"])
                                       and not blocked(a["y"], a["col"], z["col"]))
            if late:
                gx = z["x"] - min(12, (z["x"] - colx[z["col"] - 1] - nw) / 2)  # run along a's row, turn late
            pts = [(a["x"] + nw, ay), (gx, ay), (gx, zy), (z["x"] - g, zy)]
            if lab:
                b.fit(lab, 10.5, z["x"] - gx - 8, f"{f['title']} edge label")
                labels.append((gx + 4, zy - 5, lab, lcls, "start"))
        elif route == "vertical":
            cx = a["x"] + nw / 2
            if z["y"] > a["y"]:
                pts = [(cx, a["y"] + nh), (cx, z["y"] - g)]
            else:
                pts = [(cx, a["y"]), (cx, z["y"] + nh + g)]
            if lab:
                labels.append((cx + 6, (pts[0][1] + pts[1][1]) / 2 + 4, lab, lcls, "start"))
        elif route == "back":  # a second straight wire, leftwards, under the forward one
            pts = [(a["x"], ay + 6), (z["x"] + nw + g, zy + 6)]
            if lab:
                labels.append(((a["x"] + z["x"] + nw) / 2, ay + 18, lab, lcls, "middle"))
        else:  # below or above: leave and re-enter through the bottom (top) edges
            if route == "below":
                loops += 1
                ly = bottom + 12 + 14 * (loops - 1)
                pts = [(a["x"] + nw / 2 + 8, a["y"] + nh), (a["x"] + nw / 2 + 8, ly),
                       (z["x"] + nw / 2 - 8, ly), (z["x"] + nw / 2 - 8, z["y"] + nh + g)]
            else:
                ly = top - 12
                pts = [(a["x"] + nw / 2, a["y"]), (a["x"] + nw / 2, ly), (z["x"] + nw / 2, ly), (z["x"] + nw / 2, z["y"] - g)]
            if lab:
                labels.append(((pts[1][0] + pts[2][0]) / 2, ly + 4, lab, lcls, "middle"))
        paths.append((pts, "x" if kind == "x" else kind))
    hgt = bottom - y + (12 + 14 * (loops - 1) + 14 if loops else 0) + pad
    b.rect(x, y, w, hgt, "pn", 8)
    b.t(x + pad, y + 23, f["title"], "ct")
    b.fit(f["title"], 13, w - 2 * pad, "flow title", True)
    if f.get("sub"):
        b.t(x + pad, y + 40, f["sub"], "d")
        b.fit(f["sub"], 12, w - 2 * pad, f"{f['title']} sub")
    for pts, kind in paths:
        b.wire(pts, kind)
    ncls = {"": "nd", "q": "nq", "f": "nf", "i": "ni"}
    for n in nodes.values():
        b.rect(n["x"], n["y"], nw, nh, ncls[n["kind"]], 6)
        k = len(n["lines"])
        ty = n["y"] + nh / 2 - (k - 1) * NODE_LH / 2 + 4
        for i, ln in enumerate(n["lines"]):
            b.t(n["x"] + nw / 2, ty + i * NODE_LH, ln, "fn")
    for lx, ly_, lab, lcls, anchor in labels:
        if anchor == "middle":  # a label centred on a wire gets a backing, so the wire stops at its edges
            tw = text_w(lab, 10.5) + 10
            b.rect(lx - tw / 2, ly_ - 12, tw, 16, "lb", 2)
        b.t(lx, ly_, lab, lcls, anchor)
    return hgt


def flow_height(f, w):
    probe = Body("probe")
    return draw_flow(probe, f, 0, 0, w)


def draw_table(b, tb, y, x0=L, x1=R):
    pad = 12
    w = x1 - x0
    fr = [c[1] for c in tb["cols"]]
    tot = sum(fr)
    colw = [(w - 2 * pad) * f_ / tot for f_ in fr]
    rows = []
    for r in tb["rows"]:
        cells = [b.wrap(cell, CELL, cw - 12, tb["title"], bold=(i == 0)) for i, (cell, cw) in enumerate(zip(r, colw))]
        rows.append((cells, max(len(c) for c in cells) * CELL_LH + 9))
    h = 40 + 22 + sum(rh for _, rh in rows) + 10
    b.rect(x0, y, w, h, "c0", 8)
    b.t(x0 + pad, y + 23, tb["title"], "ct")
    if tb.get("note"):
        b.t(x1 - pad, y + 23, tb["note"], "zn", "end")
    yy = y + 40
    cx = x0 + pad
    for (head, _), cw in zip(tb["cols"], colw):
        b.t(cx + 6, yy + 14, head.upper(), "th")
        cx += cw
    yy += 22
    for k, (cells, rh) in enumerate(rows):
        if k % 2 == 0:
            b.rect(x0 + pad, yy, w - 2 * pad, rh, "rw", 3)
        cx = x0 + pad
        for i, (lines, cw) in enumerate(zip(cells, colw)):
            for j, ln in enumerate(lines):
                b.t(cx + 6, yy + 15 + j * CELL_LH, ln, "tdb" if i == 0 else "td")
            cx += cw
        yy += rh
    return y + h


def draw_strip(b, st, y, x0=L, x1=R):
    """Record strips: labelled rows of cells sized in shared units, then plain notes."""
    pad = 12
    w = x1 - x0
    lw = st.get("labelw", 110)
    units = max(sum(c[1] for c in row[1]) for row in st["rows"])
    uw = (w - 2 * pad - lw - 6 * (max(len(r[1]) for r in st["rows"]) - 1)) / units
    rh = 28
    notes = [b.wrap(n, BUL, w - 2 * pad - 14, st["title"]) for n in st.get("notes", [])]
    h = 40 + len(st["rows"]) * (rh + 8) + sum(len(n) for n in notes) * BUL_LH + (8 if notes else 0) + 6
    b.rect(x0, y, w, h, "c0", 8)
    b.t(x0 + pad, y + 23, st["title"], "ct")
    if st.get("note"):
        b.t(x1 - pad, y + 23, st["note"], "zn", "end")
    yy = y + 40
    for label, cells in st["rows"]:
        b.t(x0 + pad, yy + 18, label, "tdb")
        cx = x0 + pad + lw
        for text, u, *k in cells:
            cw = u * uw
            kind = k[0] if k else ""
            b.rect(cx, yy, cw, rh, {"": "nd", "f": "nf", "q": "nq", "i": "ni"}[kind], 5)
            b.fit(text, NODE, cw - 10, f"{st['title']} cell")
            b.t(cx + cw / 2, yy + 18, text, "fn")
            cx += cw + 6
        yy += rh + 8
    for n in notes:
        for j, ln in enumerate(n):
            if j == 0:
                b.t(x0 + pad, yy + 12, "→", "bd")
            b.t(x0 + pad + 14, yy + 12, ln, "b")
            yy += BUL_LH
    return y + h


def vlabel_svg(x, y0, y1, s, cls):
    mid = (y0 + y1) / 2
    half = text_w(s, 11, True) * 1.1 / 2 + 10
    line = "kla" if cls == "ka" else "kl"
    if y1 - y0 < 2 * half + 20:
        raise SystemExit(f"margin label {s!r} needs {2 * half + 20:.0f} px, has {y1 - y0:.0f}")
    return (f'<path class="{line}" d="M{x:g} {y0:g} L{x:g} {mid - half:g} M{x:g} {mid + half:g} L{x:g} {y1:g}"/>'
            f'<text class="{cls}" text-anchor="middle" transform="translate({x + 4:g} {mid:g}) rotate(-90)">{esc(s)}</text>')


def section_body(sec) -> tuple[str, float]:
    """One section of the design: header, then its blocks in order, then the margin label."""
    b = Body(f"section {sec['num']}")
    b.out.append(section_header(sec["num"], sec["title"], sec.get("part"), sec.get("note")))
    y = 48
    blocks = sec["blocks"]
    i = 0
    while i < len(blocks):
        blk = blocks[i]
        kind = blk["type"]
        if kind == "card":
            run = []
            while i < len(blocks) and blocks[i]["type"] == "card":
                run.append(blocks[i])
                i += 1
            y = draw_cards(b, run, y, cols=sec.get("cols", 2)) + 14
            continue
        if kind == "flow":
            if blk.get("half") and i + 1 < len(blocks) and blocks[i + 1]["type"] == "flow" and blocks[i + 1].get("half"):
                hw = (R - L - 12) / 2
                h = max(flow_height(blk, hw), flow_height(blocks[i + 1], hw))
                blk_a, blk_b = dict(blk), dict(blocks[i + 1])
                draw_flow_fixed(b, blk_a, L, y, hw, h)
                draw_flow_fixed(b, blk_b, L + hw + 12, y, hw, h)
                y += h + 14
                i += 2
                continue
            h = draw_flow(b, blk, L, y, R - L)
            y += h + 14
        elif kind == "table":
            y = draw_table(b, blk, y) + 14
        elif kind == "strip":
            y = draw_strip(b, blk, y) + 14
        else:
            raise SystemExit(f"unknown block type {kind}")
        i += 1
    y -= 14
    b.out.append(vlabel_svg(40, 48, y, sec["margin"], "ka" if sec.get("path") == "read" else "k"))
    if b.over:
        raise SystemExit("text overflows:\n  " + "\n  ".join(b.over))
    return "\n".join(b.out), y + 20


def draw_flow_fixed(b, f, x, y, w, h):
    """A half-width flow drawn to a shared height, so a pair of flows lines up."""
    probe = Body("probe")
    natural = draw_flow(probe, f, x, y, w)
    sub = Body(b.what)
    draw_flow(sub, f, x, y, w)
    b.over += sub.over
    for el in sub.out:
        if el.startswith('<rect class="pn"'):
            el = el.replace(f'height="{natural:.1f}"', f'height="{h:.1f}"')
        b.out.append(el)


def svg_doc(body: str, height: float, label: str) -> str:
    c = SYS
    style = (SYS_STYLE + SEC_STYLE).format(font=FONT, **c)
    marker = ('<marker id="m{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{s}" markerHeight="{s}" '
              'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{f}"/></marker>')
    defs = "<defs>" + "".join(marker.format(k=k, s=s, f=f) for k, s, f in
                              (("w", 7, c["ink"]), ("a", 7, c["acc"]), ("r", 6, c["mute"]),
                               ("x", 6, c["warn"]))) + "</defs>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height:g}" '
            f'viewBox="0 0 {W} {height:g}" role="img" aria-label="{esc(label)}"><style>{style}</style>{defs}'
            f'<rect width="100%" height="100%" fill="{c["bg"]}"/>\n' + body + "\n</svg>\n")


def stack(parts, gap=36) -> tuple[str, float]:
    """Stack section bodies top to bottom, with a rule between them."""
    out, y = [], 0.0
    for k, (body, h) in enumerate(parts):
        if k:
            out.append(f'<path class="kl" d="M{L} {y + gap / 2 - 8:g} L{R} {y + gap / 2 - 8:g}"/>')
            y += gap
        out.append(f'<g transform="translate(0 {y:g})">\n{body}\n</g>')
        y += h
    return "\n".join(out), y


def design_header() -> tuple[str, float]:
    """The full design's title strip: what it is, the legend, and the sections in order."""
    b = Body("design header")
    b.t(L, 30, "exa-clone: the whole design, end to end", "title")
    b.t(R, 30, "a design spec, not a running system; where this differs from the spec, the spec wins", "zn", "end")
    ly, x = 62, L
    for kind, label in (("a", "query path"), ("w", "indexing path"), ("r", "next step"), ("x", "failure path")):
        b.wire([(x, ly - 4), (x + 28, ly - 4)], kind)
        b.t(x + 36, ly, label, "d")
        x += 36 + text_w(label, 12) + 22
    b.rect(x, ly - 12, 26, 15, "stg", 7.5)
    b.t(x + 13, ly - 1, "C2", "st", "middle")
    b.t(x + 34, ly, "added after the C0 core (C1–C3)", "d")
    note = "figures: the design point (Appendix H v4); latencies are targets"
    b.fit(note, 12, R - x - 34 - text_w("added after the C0 core (C1–C3)", 12) - 30, "legend note")
    b.t(R, ly, note, "zn", "end")
    ly, x = 88, L
    for cls, label in (("cr", "query-path card"), ("cw", "indexing-path card"), ("cq", "gate or guarantee"),
                       ("cf", "failure or refusal"), ("ni", "outside the system or the flow")):
        b.rect(x, ly - 12, 26, 16, cls, 4)
        b.t(x + 34, ly, label, "d")
        x += 34 + text_w(label, 12) + 22
    s = ("0 contract · 1 system map · 2 crawl · 3 tables · 4 Knowledge Engine · 5 indexing · 6 serving · "
         "7 technology · 8 operations")
    b.fit(s, 12, R - L, "contents")
    b.t(L, ly + 26, s, "d")
    ly += 26
    if b.over:
        raise SystemExit("text overflows:\n  " + "\n  ".join(b.over))
    return "\n".join(b.out), ly + 40


def body_of(sec) -> tuple[str, float]:
    return system_body(sec["num"]) if sec.get("map") else section_body(sec)


def section_label(sec) -> str:
    """Alt text for one section's image: its title and the names of its cards and flows."""
    if sec.get("map"):
        return SYSTEM_LABEL
    names = [blk.get("title") for blk in sec["blocks"]]
    return f"Section {sec['num']} of the exa-clone design, {sec['title']} ({sec['part']}): " + "; ".join(names) + "."


def section_text(sec) -> list[str]:
    """Every label of one section as Markdown, for search and screen readers."""
    if sec.get("map"):
        return [SYSTEM_LABEL]
    out = []
    for blk in sec["blocks"]:
        kind = blk["type"]
        out.append(f"**{blk['title']}**" + (f" ({blk['stage']})" if blk.get("stage") else ""))
        out.append("")
        if kind == "card":
            out += [f"- {x}" for x in blk["bullets"]]
        elif kind == "flow":
            names = {n[0]: n[3] for n in blk["nodes"]}
            for e in blk["edges"]:
                lab = f" ({e[2]})" if len(e) > 2 and e[2] else ""
                out.append(f"- {names[e[0]]} → {names[e[1]]}{lab}")
            linked = {k for e in blk["edges"] for k in e[:2]}
            out += [f"- {names[k]}" for k in names if k not in linked]
        elif kind == "table":
            cols = [c[0] for c in blk["cols"]]
            out.append("| " + " | ".join(cols) + " |")
            out.append("|" + "---|" * len(cols))
            out += ["| " + " | ".join(r) + " |" for r in blk["rows"]]
        elif kind == "strip":
            for label, cells in blk["rows"]:
                out.append(f"- {label}: " + " · ".join(c[0] for c in cells))
            out += [f"- {n}" for n in blk["notes"]]
        out.append("")
    return out


def svg_name(sec) -> str:
    return f"design/{sec['num']:02d}-{sec['slug']}.svg"


def design_md(sections) -> str:
    lines = [
        "# The exa-clone design, section by section",
        "",
        "<!-- Generated by docs/overview/build_svgs.py from design_content.py; edit those, not this file. -->",
        "",
        "One canonical design in nine sections, drawn from the spec in [docs/spec_src](../spec_src). Each "
        "section is one image; select an image to open it full size, or open "
        "[the whole design as one image](design-dark.svg?raw=true). Under each image, \"Text of this section\" "
        "holds every label as text. Where this page and the spec differ, the spec wins.",
        "",
        "How to read it: mint marks the query path and dark green the indexing path, as in the system map. A "
        "mint outline marks a gate or a guarantee, warm red a failure or a refusal, and a dashed box something "
        "outside the system or the flow. In a flow, grey wires are the next step and red wires a failure path. "
        "Pills mark what arrives after the C0 core (C1 to C3), and every section names the Parts of the spec "
        "that own it. Figures are the full-scale design point (Appendix H, worksheet v4); latencies are targets.",
        "",
        "The original hand-drawn board is kept beside this page as [systems-design.excalidraw]"
        "(systems-design.excalidraw), with renders in [light](board-light.svg?raw=true) and "
        "[dark](board-dark.svg?raw=true). It is not maintained; this page is.",
        "",
    ]
    for sec in sections:
        lines.append(f"- [{sec['num']} · {sec['title']}](#{anchor(sec)})")
    lines.append("")
    lines += section_blocks(sections, "", "##")
    return "\n".join(lines).rstrip() + "\n"


def anchor(sec) -> str:
    """The id GitHub gives the section's heading."""
    a = f"{sec['num']}-{sec['title'].lower()}"
    return "".join(ch for ch in a.replace(" ", "-") if ch.isalnum() or ch == "-")


def section_blocks(sections, prefix: str, h: str) -> list[str]:
    """Each section as Markdown: heading, Parts and note, the image, then its text, folded."""
    lines = []
    for sec in sections:
        src = prefix + svg_name(sec)
        lines += [
            f"{h} {sec['num']} {sec['title']}",
            "",
            f"*{sec['part']}.*" + (f" {sec['note'][0].upper()}{sec['note'][1:]}." if sec.get("note") else ""),
            "",
            f'<a href="{src}?raw=true"><img alt="{esc(section_label(sec))}" src="{src}"></a>',
            "",
            "<details><summary>Text of this section</summary>",
            "",
            *section_text(sec),
            "",
            "</details>",
            "",
        ]
    return lines


README_START = ("<!-- The design sections below are generated by docs/overview/build_svgs.py from "
                "design_content.py; edit those, not this block. -->")
README_END = "<!-- End of the generated design sections. -->"


def readme_with_sections(text: str, sections) -> str:
    """The README shows every section, as design.md does; rewrite the block between its two markers."""
    if text.count(README_START) != 1 or text.count(README_END) != 1:
        raise SystemExit("README.md must hold the generated-design markers exactly once each")
    a = text.index(README_START) + len(README_START)
    z = text.index(README_END)
    jump = " · ".join(f"[{sec['num']} {sec.get('short', sec['title'])}](#{anchor(sec)})" for sec in sections)
    block = ["", "", "Sections: " + jump + ".", ""] + section_blocks(sections, "docs/overview/", "###")
    return text[:a] + "\n".join(block) + "\n" + text[z:]


def main() -> int:
    check = "--check" in sys.argv[1:]
    sys.path.insert(0, str(HERE))
    import design_content as dc
    secs = dc.SECTIONS
    bodies = {sec["num"]: body_of(sec) for sec in secs}
    outputs = {f"board-{t}.svg": (lambda t=t: render_board(THEMES[t])) for t in THEMES}
    for sec in secs:
        outputs[svg_name(sec)] = (lambda sec=sec: svg_doc(*bodies[sec["num"]], section_label(sec)))
    outputs["design-dark.svg"] = lambda: svg_doc(*stack([design_header()] + [bodies[s["num"]] for s in secs]),
                                                 "The whole exa-clone design, end to end: " +
                                                 " ".join(section_label(s) for s in secs))
    outputs["design.md"] = lambda: design_md(secs)
    readme = HERE.parent.parent / "README.md"
    outputs["../../README.md"] = lambda: readme_with_sections(readme.read_text(), secs)
    stale = []
    for name, render in outputs.items():
        out, text = HERE / name, render()
        if check:
            if not out.exists() or out.read_text() != text:
                stale.append(name)
        else:
            out.parent.mkdir(exist_ok=True)
            out.write_text(text)
    if os.environ.get("DESIGN_LINT"):
        for w in dict.fromkeys(LINT):
            print("lint:", w)
    if stale:
        print("stale:", ", ".join(stale), "- run docs/overview/build_svgs.py")
        return 1
    print("design up to date" if check else "design written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
