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

# The README's one diagram: the HLD v2 layers of spec §III.1.1, read top-down for the read path
# and bottom-up for the write path. The shared model-serving plane sits in a rail beside the
# rows that use it, so the publication arrows need not cross it. Every figure is the spec's.
W, H = 1200, 1188
L, MR = 30, 990            # main column; the rail runs from 1010 to 1170
RX, RW = 1010, 160
STORE_X = [L + i * 196 for i in range(5)]
STORE_W = 176

SYSTEM_LABEL = (
    "The exa-clone system, after spec Part III, HLD v2. Read path, top down: clients call the gateway "
    "and platform shell, which admits each request; the search surface binds one read set, classifies "
    "and routes, fans out to the index shards, fuses with the deny set applied first, reranks, hydrates "
    "and responds; the agentic products own no index and call search as a tool. Below them sit the "
    "read-side stores: web-index serving in three value tiers, the content store, the Knowledge Engine "
    "query engine, live stores and tenant corpora. Write path, bottom up: sources feed shared "
    "acquisition, which writes an immutable observation layer; a table and dataflow substrate parses, "
    "extracts, classifies, selects and embeds; the web-index build publishes a release about every 60 "
    "seconds, and Knowledge Engine construction resolves claims into entities and commits them. A shared "
    "GPU model plane serves both paths with isolated read pools. Cross-cutting planes for removal, "
    "evaluation, observability and cost span every layer."
)


def render_system(theme: dict) -> str:
    cv = Canvas(theme)
    ink, mute, bg = theme["ink"], theme["mute"], theme["bg"]
    red, read_c, write_c = theme["#e03131"], theme["#2f9e44"], theme["#1971c2"]
    card = colour(theme, "#ffffff")
    g = 3  # arrows stop just short of a box edge

    def label(x, y, s, anchor="start", fill=None, size=11.5):
        cv.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill or mute}" text-anchor="{anchor}" '
            f'paint-order="stroke" stroke="{bg}" stroke-width="4" stroke-linejoin="round">{esc(s)}</text>'
        )

    def container(x, y, w, h, fill, title, note=None):
        cv.rect(x, y, w, h, colour(theme, fill), ink, rx=10, width=1.2)
        cv.text(x + 14, y + 6, [title], 14, ink, weight=700)
        if note:
            cv.text(x + w - 14, y + 7, [note], 11.5, mute, "right")

    def chip(x, y, w, h, lines, fill=None, second=None):
        cv.rect(x, y, w, h, fill or card, ink, rx=6, width=1)
        block = 16 + 14 * (len(lines) - 1)
        top = y + (h - block) / 2
        cv.text(x + w / 2, top - 1.5, lines[:1], 12.5, ink, "center", 600, line_height=1.4)
        cv.text(x + w / 2, top + 15, lines[1:], 11, second or mute, "center", line_height=1.3)

    def store(x, y, w, h, fill, title, lines):
        cv.rect(x, y, w, h, colour(theme, fill), ink, rx=8, width=1.2)
        block = 19 + 15 * len(lines)
        top = y + (h - block) / 2
        cv.text(x + w / 2, top - 1, [title], 13.5, ink, "center", 700, line_height=1.4)
        cv.text(x + w / 2, top + 19, lines, 11.5, mute, "center", line_height=1.3)

    def row_of_chips(x0, x1, y, h, items, arrows=True, fill=None):
        n = len(items)
        gap = 16
        w = (x1 - x0 - gap * (n - 1)) / n
        xs = [x0 + i * (w + gap) for i in range(n)]
        for x, lines in zip(xs, items):
            chip(x, y, w, h, lines, fill)
        if arrows:
            for i in range(n - 1):
                cv.arrow([(xs[i] + w, y + h / 2), (xs[i + 1] - g, y + h / 2)], ink, 1.1)
        return xs, w

    def up(x, y_from, y_to, text=None, colour_=None, dx=8):
        cv.arrow([(x, y_from), (x, y_to + g)], colour_ or write_c, 1.6)
        if text:
            label(x + dx, (y_from + y_to) / 2 + 4, text)

    def down(x, y_from, y_to, text=None, colour_=None, dx=8):
        cv.arrow([(x, y_from), (x, y_to - g)], colour_ or read_c, 1.6)
        if text:
            label(x + dx, (y_from + y_to) / 2 + 4, text)

    # ---- clients and the shell
    cv.rect(L, 16, 1140, 40, colour(theme, "#f1f3f5"), ink, rx=20, width=1.2)
    cv.text(L + 570, 23, ["Clients: agents · SDKs · MCP adapter · webhook receivers"], 13.5, ink, "center", 600)
    down(510, 56, 96, "/search · /contents · /findSimilar · /answer · /agent/runs · /websets")
    container(L, 96, 1140, 58, "#ffffff", "Gateway + platform shell, kept thin",
              "Rust · 4,000 requests/s average, 10,000 peak")
    cv.text(L + 14, 124, ["request id → key + deny channel → team standing → admission (GCRA cells, queue "
                          "before reject) → spend leases → metering"], 12, mute)

    # ---- serving and agentic
    SY, SH = 194, 168
    down(325, 154, SY)
    down(837, 154, SY, "jobs, idempotent")
    container(L, SY, 590, SH, "#b2f2bb", "Serving: one search surface", "targets: lite p50 200 ms · auto p50 1 s")
    r1 = [["result cache", "5% hits"], ["bind one read set", "region, R, K_R,", "E_min, M"],
          ["classify + route", "type fixes the tier"], ["fan out", "≈ 39 shard RPCs"]]
    xs, cw = row_of_chips(L + 14, L + 576, SY + 40, 46, r1)
    r2 = [["respond", "release token"], ["hydrate", "recheck the deny set"],
          ["rerank", "light 50 → heavy 15"], ["fuse", "deny set first, then cut"]]
    y2 = SY + 108
    for x, lines in zip(xs, r2):
        chip(x, y2, cw, 46, lines, second=red if lines[0] in ("fuse", "hydrate") else None)
    cv.arrow([(xs[3] + cw / 2, SY + 86), (xs[3] + cw / 2, y2 - g)], ink, 1.1)
    for i in (3, 2, 1):
        cv.arrow([(xs[i], y2 + 23), (xs[i - 1] + cw + g, y2 + 23)], ink, 1.1)

    AX = 684
    container(AX, SY, MR - AX, SH, "#ffec99", "Agentic: owns no index")
    aw = (MR - AX - 28 - 12) / 2
    for i, lines in enumerate([["Answer", "grounding verifier"], ["Agent runs", "deep tiers as tools"],
                               ["Websets + Monitors", "one collection engine"], ["code search", "query class + corpus"]]):
        chip(AX + 14 + (i % 2) * (aw + 12), SY + 38 + (i // 2) * 50, aw, 42, lines)
    cv.text(AX + 14, SY + 138, ["durable job runtime: terminal ≤ cancel + 5 s"], 11, mute)
    cv.text(AX + 14, SY + 152, ["LLM gateway: reserve, then settle"], 11, mute)
    cv.arrow([(AX, SY + 70), (L + 590 + g, SY + 70)], ink, 1.3)
    label(652, SY + 48, "search", "middle")
    label(652, SY + 62, "as a tool", "middle")

    # ---- read-side stores, fed by one bus from serving
    TY, TH = 406, 92
    bus = (SY + SH + TY) / 2
    cv.parts.append(f'<path d="M325 {SY + SH} L325 {bus:g}" fill="none" stroke="{read_c}" stroke-width="1.6"/>')
    cv.parts.append(f'<path d="M{STORE_X[0] + STORE_W / 2:g} {bus:g} L{STORE_X[4] + STORE_W / 2:g} {bus:g}" '
                    f'fill="none" stroke="{read_c}" stroke-width="1.6"/>')
    for x in STORE_X:
        cv.arrow([(x + STORE_W / 2, bus), (x + STORE_W / 2, TY - g)], read_c, 1.6)
    label(640, bus - 6, "every read pinned to the bound read set")
    stores = [("#b2f2bb", "Web-index serving", ["value tiers T0 · T1 · T2", "lexical · vector · filter", "10¹¹ docs · 232 TB RAM"]),
              ("#b2f2bb", "Content store", ["GCS + NVMe cache", "one GET per record", "version index"]),
              ("#d0bfff", "KE query engine", ["graph · entity vectors", "full text · time series", "geo · one safe timestamp"]),
              ("#d0bfff", "Live stores", ["live feeds, e.g. flights", "per-key order", "template render, no LLM"]),
              ("#b2f2bb", "Tenant corpora", ["private corpora", "beside the public shards", "one manifest each"])]
    for x, (fill, title, lines) in zip(STORE_X, stores):
        store(x, TY, STORE_W, TH, fill, title, lines)

    # ---- build and construction
    BY, BH2 = 544, 118
    container(L, BY, 468, BH2, "#a5d8ff", "Web-index build + publication", "custom Rust crates")
    row_of_chips(L + 14, L + 454, BY + 38, 54, [["select + dedup", "value-tier plan"],
                                                ["build views", "lexical · embeddings", "vectors · filters"],
                                                ["publish", "one fenced manifest", "every ≈ 60 s"]])
    KX = 522
    container(KX, BY, MR - KX, BH2, "#d0bfff", "Knowledge Engine construction")
    row_of_chips(KX + 14, MR - 14, BY + 38, 54, [["claims", "+ vendor ingest"], ["resolve", "reversible"],
                                                 ["truth", "discovery"], ["commit", "one watermark"]])
    up(STORE_X[0] + STORE_W / 2, BY, TY + TH, "publish")
    up(560, BY, TY + TH, "promote snapshots")
    up(STORE_X[3] + STORE_W / 2, BY, TY + TH, "ordered live updates")

    # ---- the shared model plane, beside the rows that use it
    cv.rect(RX, SY, RW, BY + BH2 - SY, colour(theme, "#f1f3f5"), ink, rx=10, width=1.2)
    cv.text(RX + RW / 2, SY + 8, ["Shared model plane"], 13.5, ink, "center", 700)
    cv.text(RX + RW / 2, SY + 26, ["GPU · vLLM"], 11.5, mute, "center")
    yy = SY + 60
    for head, lines in (("read pool · 335", ["query embed, classify,", "rerank, answer"]),
                        ("write pool · 448", ["embed, extract,", "classify, resolve"]),
                        ("LLM lane · 45", ["self-hosted, Websets"])):
        chip(RX + 12, yy, RW - 24, 30 + 14 * len(lines), [head] + lines)
        yy += 30 + 14 * len(lines) + 14
    cv.text(RX + RW / 2, yy + 4, ["= 828 GPUs"], 13.5, ink, "center", 700)
    cv.text(RX + RW / 2, yy + 30, ["read pools isolated", "from write work"], 11, mute, "center", line_height=1.35)
    cv.arrow([(MR, SY + 64), (RX - g, SY + 64)], ink, 1.1)
    cv.arrow([(MR, BY + 64), (RX - g, BY + 64)], ink, 1.1)

    # ---- substrate, observations, acquisition, sources
    DY, DH = 700, 84
    container(L, DY, 1140, DH, "#a5d8ff", "Table + dataflow substrate: versioned tables are truth, queues carry pointers",
              "Lance on GCS · Postgres queues · DataFusion")
    row_of_chips(L + 14, L + 1126, DY + 38, 32, [["parse"], ["extract"], ["classify"], ["select"],
                                                ["embed admitted rows"], ["passages + features"]])
    up(264, DY, BY + BH2, "document-table cut")
    up(756, DY, BY + BH2, "every processed doc, before selection")

    OY, OH = 820, 34
    container(L, OY, 1140, OH, "#ffffff", "Observation layer: immutable",
              "crawl history 1.99×10¹² rows, 180 days · a render is its own observation · one clock per source")
    up(600, OY, DY + DH, "70,602 docs/s parsed")

    QY, QH = 898, 88
    container(L, QY, 1140, QH, "#a5d8ff", "Acquisition, shared by every consumer")
    xs, cw = row_of_chips(L + 14, L + 1126, QY + 36, 40,
                          [["frontier", "2×10¹² URLs · TiKV"], ["refresh", "per-page intervals"],
                           ["politeness", "robots never looser than *"], ["fetch fleet", "9.94×10⁹ attempts/day"],
                           ["render fleet", "12% of fetches · Playwright"], ["live fetch", "/contents, ≤ 60 s old"]],
                          arrows=False)
    for i in range(4):
        cv.arrow([(xs[i] + cw, QY + 56), (xs[i + 1] - g, QY + 56)], ink, 1.1)
    up(600, QY, OY + OH, "observations")

    SRY = 1020
    cv.rect(L, SRY, 1140, 32, colour(theme, "#f1f3f5"), ink, rx=16, width=1.2)
    cv.text(L + 570, SRY + 7, ["Sources: the web · sitemaps + feeds · vendor datasets + APIs · live feeds"], 12.5, ink, "center", 600)
    up(600, SRY, QY + QH)

    # ---- cross-cutting planes and the legend
    CY = 1088
    cv.text(L, CY - 22, ["CROSS-CUTTING PLANES, ACROSS EVERY LAYER ABOVE"], 11, mute, weight=700)
    planes = [("#ffc9c9", ["removal", "cross-region quorum · deny before", "top-k and at hydration · fails closed"]),
              ("#f1f3f5", ["evaluation", "per-slice release gates", "recall floor 0.90"]),
              ("#f1f3f5", ["observability + reliability", "SLOs, freshness lanes, drills", "us-central1 + us-east4"]),
              ("#f1f3f5", ["cost", "price book, unit costs", "$1.41 per 1,000 requests"])]
    pw = (1140 - 3 * 16) / 4
    for i, (fill, lines) in enumerate(planes):
        chip(L + i * (pw + 16), CY, pw, 56, lines, colour(theme, fill))

    ly = H - 24
    cv.arrow([(L, ly), (L + 34, ly)], read_c, 1.6)
    cv.text(L + 42, ly - 8, ["read path, top down"], 11.5, mute)
    cv.arrow([(L + 190, ly), (L + 224, ly)], write_c, 1.6)
    cv.text(L + 232, ly - 8, ["write path, bottom up"], 11.5, mute)
    cv.text(L + 1140, ly - 8, ["after spec §III.1, HLD v2"], 11.5, mute, "right")

    return cv.svg(W, H, SYSTEM_LABEL)


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for name, render in (("board", render_board), ("system", render_system)):
        for theme_name, theme in THEMES.items():
            out = HERE / f"{name}-{theme_name}.svg"
            text = render(theme)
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
