#!/usr/bin/env python3
"""Render the README's diagrams as standalone SVGs, one light and one dark copy of each.

Sources, next to this script:
  systems-design.excalidraw   the full design board; open it at https://excalidraw.com to edit it
  BOXES, render_overview()    the README's overview diagram, laid out for README width

Outputs, next to this script:
  overview-light.svg, overview-dark.svg   the write and read paths, readable inline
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


# ---------------------------------------------------------------- the overview

# The board's "Whole path" section, folded to fit README width: the write path runs left to
# right and comes back right to left through the two index lanes; the read path sits under the
# write boxes that feed it. Six columns, 160 wide, 36 apart.
COL = [30 + i * 196 for i in range(6)]
BW, BH = 160, 64
ROW1, LANE1, LANE2, READ = 48, 150, 232, 380

# name: (x, y, w, h, fill, title, detail lines)
BOXES = {
    "sched": (COL[0], ROW1, BW, BH, "#a5d8ff", "Scheduler", ["due × value, by site", "TiKV"]),
    "gate": (COL[1], ROW1, BW, BH, "#ffc9c9", "Egress gate", ["permit + site budget", "etcd epochs"]),
    "fetch": (COL[2], ROW1, BW, BH, "#a5d8ff", "Fetchers", ["render is scarce", "Playwright"]),
    "obs": (COL[3], ROW1, BW, BH, "#a5d8ff", "Observations", ["immutable, revisioned", "GCS + Lance"]),
    "queue": (COL[4], ROW1, BW, BH, "#ffffff", "Work queue", ["outbox, references only", "Postgres lease queue"]),
    "extract": (COL[5], ROW1, BW, BH, "#a5d8ff", "Extract", ["key = digest of inputs", "Rust + vLLM"]),
    "docidx": (COL[4], LANE1, BW, BH, "#b2f2bb", "Doc index build", ["select, embed, gate", "immutable segments"]),
    "shards": (COL[3], LANE1, BW, BH, "#b2f2bb", "KW + vec + filter", ["shards by document", "custom Rust crates"]),
    "resolve": (COL[4], LANE2, BW, BH, "#d0bfff", "Resolve entities", ["block, score, abstain", "mergeable + undoable"]),
    "truth": (COL[3], LANE2, BW, BH, "#d0bfff", "Truth + facts", ["KE projections", "tables + bitmaps"]),
    "publish": (COL[2], LANE1 + 24, BW, LANE2 + BH - LANE1 - 48, "#ffec99", "Publish",
                ["manifest CAS", "one pointer per stack"]),
    "client": (COL[0], READ, BW, BH, "#f1f3f5", "Client", []),
    "gateway": (COL[1], READ, BW, BH, "#b2f2bb", "Gateway", ["keys, GCRA, spend", "Rust"]),
    "bind": (COL[2], READ, BW, BH, "#ffec99", "Cache → bind", ["one read set per request", "web R, M + KE K"]),
    "fanout": (COL[3], READ, BW, BH, "#b2f2bb", "Classify + fan out", ["KW, vec, KE, filters", "hedge, deadlines"]),
    "fuse": (COL[4], READ, BW, BH, "#b2f2bb", "Fuse + rerank", ["RRF, 50 → 15"]),
    "hydrate": (COL[5], READ, BW, BH, "#b2f2bb", "Hydrate", ["same observation", "GCS records"]),
    "removal": (COL[4] + 44, READ + BH + 52, 268, 52, "#ffc9c9", "Removal quorum",
                ["outside all versions, separate etcd"]),
}

OVERVIEW_LABEL = (
    "Overview of the exa-clone design. Write path: a scheduler picks due pages by value per site; an "
    "egress gate grants permits within site budgets; fetchers store immutable, revisioned observations; "
    "a work queue hands references to extraction. Extraction feeds two lanes: a document index build "
    "into keyword, vector and filter shards, and entity resolution into Knowledge Engine truth and "
    "facts. Publish moves one pointer per stack. Read path: a client calls the gateway; the request "
    "binds one read set, fans out to keyword, vector, Knowledge Engine and filter indexes over pinned "
    "segments, is fused and reranked, and is hydrated from the same observations. A separate removal "
    "quorum is checked before any cut and again at hydration. Results return with version, coverage "
    "and evidence."
)


def mid(name, side):
    x, y, w, h = BOXES[name][:4]
    return {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[side]


def render_overview(theme: dict) -> str:
    cv = Canvas(theme)
    ink, mute, bg = theme["ink"], theme["mute"], theme["bg"]
    red = theme["#e03131"]
    width, height = 1200, 618

    def band(y0, y1, label, hue):
        cv.rect(12, y0, width - 24, y1 - y0, "none", mute, dashed=True, rx=14)
        cv.text(28, y0 + 6, [label], 12, theme[hue], weight=700)

    def label(x, y, s, anchor="middle", fill=None):
        cv.parts.append(
            f'<text x="{x:g}" y="{y:g}" font-size="12" fill="{fill or mute}" text-anchor="{anchor}" '
            f'paint-order="stroke" stroke="{bg}" stroke-width="4" stroke-linejoin="round">{esc(s)}</text>'
        )

    band(16, 322, "WRITE", "#1971c2")
    band(348, height - 14, "READ", "#2f9e44")

    for name, (x, y, w, h, fill, title, lines) in BOXES.items():
        cv.rect(x, y, w, h, colour(theme, fill), ink, rx=8, width=1.2)
        block = 18 + 15 * len(lines)
        top = y + (h - block) / 2
        cv.text(x + w / 2, top - 1, [title], 14, ink, "center", 600, line_height=1.4)
        cv.text(x + w / 2, top + 18, lines, 12, mute, "center", line_height=1.3)

    g = 3  # stop arrows just short of the box edge
    for a, b in (("sched", "gate"), ("gate", "fetch"), ("fetch", "obs"), ("obs", "queue"),
                 ("queue", "extract"), ("client", "gateway"), ("gateway", "bind"),
                 ("bind", "fanout"), ("fanout", "fuse"), ("fuse", "hydrate")):
        (x1, y1), (x2, y2) = mid(a, "r"), mid(b, "l")
        cv.arrow([(x1, y1), (x2 - g, y2)], ink, 1.3)

    # Extract feeds both lanes, which run right to left into Publish.
    ex, ey = mid("extract", "b")
    for lane, text in (("docidx", "text, vec"), ("resolve", "claims")):
        lx, ly = mid(lane, "r")
        cv.arrow([(ex, ey), (ex, ly), (lx + g, ly)], ink, 1.3)
        label((ex + lx) / 2, ly - 7, text)
    for a, b in (("docidx", "shards"), ("resolve", "truth")):
        (x1, y1), (x2, y2) = mid(a, "l"), mid(b, "r")
        cv.arrow([(x1, y1), (x2 + g, y2)], ink, 1.3)
    px = BOXES["publish"][0] + BW
    for a in ("shards", "truth"):
        x1, y1 = mid(a, "l")
        cv.arrow([(x1, y1), (px + g, y1)], ink, 1.3)

    cv.text(40, 196, ["Observations are immutable and derived data is versioned.",
                      "Nothing goes live until Publish moves a stack's pointer."], 12, mute, line_height=1.45)

    # Write to read: the pointer binds the read set; the pinned segments serve the fan-out.
    (x1, y1), (x2, y2) = mid("publish", "b"), mid("bind", "t")
    cv.arrow([(x1, y1), (x2, y2 - g)], ink, 1.3)
    label(x1 + 8, 340, "current pointers", "start")
    (x1, y1), (x2, y2) = mid("truth", "b"), mid("fanout", "t")
    cv.arrow([(x1, y1), (x2, y2 - g)], ink, 1.3)
    label(x1 + 8, 340, "pinned segments, projections", "start")

    # Removal sits outside every version: denied before any cut, rechecked at hydration.
    rx, ry, rw, _ = BOXES["removal"][:4]
    for target, text, anchor, dx in (("fuse", "deny first, before any cut", "end", -8),
                                     ("hydrate", "recheck", "start", 8)):
        tx, ty = mid(target, "b")
        cv.arrow([(tx, ry), (tx, ty + g)], red, 1.3)
        label(tx + dx, ry - 18, text, anchor, red)

    # Results go back to the client under everything.
    hx, hy = mid("hydrate", "r")
    cx, cy = mid("client", "b")
    low = height - 40
    cv.arrow([(hx, hy), (hx + 8, hy), (hx + 8, low), (cx, low), (cx, cy + g)], ink, 1.3)
    label((cx + hx) / 2, low - 7, "results: version + coverage + evidence")

    return cv.svg(width, height, OVERVIEW_LABEL)


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    for name, render in (("board", render_board), ("overview", render_overview)):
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
