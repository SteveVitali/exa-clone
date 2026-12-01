#!/usr/bin/env python3
"""Spec checks for docs/spec_src/ (ledger row O1; Q-16).

Checks, over the Part and appendix sources in docs/spec_src/ and the
allocation docs/spec_src/_plan/req-allocation.csv:

  coverage     every live allocated REQ id is defined in its allocated Part
               file (missing ids are reported per Part); every withdrawn id
               is listed in its file and defined nowhere; no definition sits
               in a file other than its allocated one; no definition uses an
               id that is not allocated
  duplicates   no REQ id is defined more than once
  refnotes     no `REQ-` id and no MUST / SHOULD / MAY inside a
               reference-product note (a blockquote whose first line begins
               `> **Reference product**`; §0.1.2)
  anchors      every `§` reference to a spec anchor (§0.1, §IV.3.7, §A.2, …)
               resolves to a heading; no heading anchor is defined twice
  stage        every REQ definition carries a `stage:` tag (REQ-X4-02)
  words        per-file word and byte counts against the PLAN.md targets
               (warnings only)
  homonyms     bare homonyms in the normative prose of Parts I–XV outside
               reference-product notes, fenced and inline code and REQ
               definition lines
               (REQ-X2-75, REQ-X2-88 as amended by ADR-076 item 10; `72_X12`
               D10). The count is reported on every run; --homonyms lists
               each occurrence as a warning. Once the count reaches 0, set
               HOMONYMS_ENFORCED and the lint runs by default and fails

A file that still carries `<!-- O2: pending -->` is a stub. With
--pending-ok, its uncovered ids are reported as pending, not as violations.

Usage:
  python3 docs/spec_src/tools/check_spec.py [--json] [--pending-ok]
                                            [--homonyms] [--part FILE]
Exit status: 1 on any violation, otherwise 0. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPEC_SRC = ROOT / "docs" / "spec_src"
ALLOC = SPEC_SRC / "_plan" / "req-allocation.csv"

PENDING = re.compile(r"<!--\s*O2:\s*pending\s*-->")
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(§(?:0|[IVX]+|[A-H])(?:\.\d+)*)\b(.*)$")
ANCHOR_REF = re.compile(r"§((?:0|[IVX]+)(?:\.\d+)+|[A-H](?:\.\d+)+)(?![\w.]*\d)")
REQ_ID = r"REQ-[A-Z][A-Z0-9]*[a-z]?-[0-9]+"
DEF = re.compile(r"^\s*(?:[-*]|\d+\.)\s+\*\*(" + REQ_ID + r")\s*\(([^)]*)\):?\*\*(.*)$")
MENTION = re.compile(r"\b" + REQ_ID + r"\b")
STAGE = re.compile(r"`stage:\s*(S[0-9]\b[^`]*|spec)`")
REFNOTE_START = re.compile(r"^>\s*\*\*Reference product\*\*")
RFC2119 = re.compile(r"\b(MUST|SHOULD|MAY)\b")
LEVELS = ("MUST", "SHOULD", "MAY")

# Size targets in KB (min, max) per file; mirror PLAN.md §3 (change both).
# The verbatim REQ text alone measures ≈ 440 KB (O1). The planning total was
# ≈ 1.2 MB (the brief's 0.6–1.2 MB range); C, D, E, H and the total were
# re-baselined at W6, Q-45(h) (72_X12 D8; Q-43(d) keeps the full spec).
# B was raised to 20-45 in round 2 under the same rule (O6-coverage-fidelity-11).
# Parts 0-XVI were re-baselined at W7, Q-47(15): each Part's measured size
# +/-25%, rounded to whole KB; E's max was raised to 222 under the same rule for
# §E.6 (round 3), and the total band to the measured total +/-25%.
# The public edition omits Part XVI and the former comparison boxes' other fields
# (§0.2.1): Part XVI's band is dropped, every other file stays inside its band,
# and the total band is re-baselined the same way, to the public edition's
# measured total (2,852 KB) +/-25%.
SIZE_TARGETS = {
    "00_front-matter.md": (35, 59),
    "01_I_charter.md": (109, 181),
    "02_II_requirements-capacity.md": (40, 66),
    "03_III_architecture.md": (166, 277),
    "04_IV_acquisition.md": (205, 342),
    "05_V_processing.md": (104, 173),
    "06_VI_data-platform.md": (143, 238),
    "07_VII_knowledge-engine.md": (212, 353),
    "08_VIII_indexing.md": (149, 249),
    "09_IX_retrieval-serving.md": (149, 248),
    "10_X_agentic-products.md": (157, 261),
    "11_XI_platform-shell.md": (149, 248),
    "12_XII_cross-cutting.md": (116, 194),
    "13_XIII_walkthroughs-drills.md": (56, 93),
    "14_XIV_technology.md": (42, 71),
    "15_XV_build-ladder.md": (69, 114),
    "90_appendix-A_req-index.md": (45, 65),
    "91_appendix-B_decisions.md": (20, 60),
    "92_appendix-C_research-index.md": (10, 20),
    "93_appendix-D_glossary.md": (70, 130),
    "94_appendix-E_review-dispositions.md": (60, 222),
    "95_appendix-F_exa-crosswalk.md": (12, 22),
    "96_appendix-G_outline-trace.md": (2, 5),
    "97_appendix-H_capacity-worksheet.md": (60, 130),
}
TOTAL_KB = (2139, 3566)

# Bare homonyms (ADR-066 item 1; REQ-X2-88) and the qualifiers that make them
# acceptable when they immediately precede the word.
# Warn-only until the scoped count reaches 0 (72_X12 D10); then set True so the
# lint runs by default and each bare homonym is a violation (REQ-X2-75).
HOMONYMS_ENFORCED = False
# Parts I–XV are normative (§0.1.2); the scoped lint covers only these files.
HOMONYM_FILES = re.compile(r"^(0[1-9]|1[0-5])_")
HOMONYMS = {
    "projection": r"(IR|KE|query|lexical|dense|current-value|attribute|geo|series)",
    "window": r"(fusion|passage|MVCC|focus|hold|call|Monitor|hot|time|rolling|sliding|cut|retention|bake|soak|maintenance|light|heavy|rerank|highlight)",
    "statement": r"(KE|synthesis)",
    "attempt": r"(fetch|job|uncertain|orphan|page|user|subresource|render)",
    "verify": r"(migration)",
    "witness": r"(re-observation|delivery|source-level)",
    "lane": r"(gateway|job)",
}
# Qualifiers that pass when they immediately follow the word (72_X12 D10).
HOMONYM_POST = {"witness": r"(voter|time)s?"}
# Section-scoped defaults (§0.1.9): a bare "statement" passes in Part VII
# (KE statement) and in §X.1 (synthesis statement).
HOMONYM_SCOPED = {"statement": (re.compile(r"^07_"), re.compile(r"^§X\.1(\.|$)"))}
LANE_REGISTRY_FILE = "03_III_architecture.md"
INLINE_CODE = re.compile(r"`[^`]*`")


def strip_code(lines):
    """Yield (lineno, line, in_fence) for every line."""
    fenced = False
    for i, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced = not fenced
            yield i, line, True
            continue
        yield i, line, fenced


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def load_alloc():
    if not ALLOC.exists():
        sys.exit(f"check_spec: {ALLOC.relative_to(ROOT)} not found; "
                 "run tools/req_inventory.py")
    with ALLOC.open(newline="") as fh:
        return list(csv.DictReader(fh))


def scan(files):
    info = {}
    for f in files:
        text = f.read_text()
        lines = text.splitlines()
        rec = {"pending": bool(PENDING.search(text)), "defs": [],
               "mentions": set(), "headings": [], "refs": [], "refnotes": [],
               "prose": [], "words": len(strip_comments(text).split()),
               "bytes": len(text.encode())}
        note = None
        for i, line, fenced in strip_code(lines):
            if fenced:
                note = None
                continue
            # reference-product notes (non-normative, §0.1.2)
            if note is not None:
                if line.startswith(">"):
                    note["lines"].append((i, line))
                    continue
                rec["refnotes"].append(note)
                note = None
            if REFNOTE_START.match(line):
                note = {"start": i, "lines": [(i, line)]}
                continue
            m = HEADING.match(line)
            if m:
                rec["headings"].append((i, m.group(2)))
            if m:
                rec["anchor"] = m.group(2)
            d = DEF.match(line)
            if d:
                rec["defs"].append((i, d.group(1), d.group(2).strip(), line))
            else:
                rec["prose"].append((i, line, rec.get("anchor", "")))
            clean = strip_comments(line)
            rec["mentions"].update(MENTION.findall(clean))
            if not m:
                for r in ANCHOR_REF.finditer(clean):
                    rec["refs"].append((i, "§" + r.group(1)))
        if note is not None:
            rec["refnotes"].append(note)
        info[f.name] = rec
    return info


def load_lane_ids(rec) -> set:
    """Lane ids from the §III.5 registry v2 table (first token of each row)."""
    ids = set()
    if not rec:
        return ids
    path = SPEC_SRC / LANE_REGISTRY_FILE
    in_table = False
    for line in path.read_text().splitlines():
        if line.startswith("**Lane registry v2**"):
            in_table = True
            continue
        if in_table:
            if line.startswith("## "):
                break
            m = re.match(r"^\|\s*([A-Z][A-Z0-9]*[a-z]?(?:-[A-Z]+)?)\s", line)
            if m and m.group(1) != "Lane":
                ids.add(m.group(1))
            elif ids and not line.startswith("|"):
                break
    return ids


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--pending-ok", action="store_true",
                    help="stubs still marked O2 pending report coverage as pending")
    ap.add_argument("--homonyms", action="store_true",
                    help="list each bare homonym in Part I–XV prose outside "
                         "REQ definitions as a warning")
    ap.add_argument("--part", action="append", default=[],
                    help="limit coverage/refnotes findings to these files (repeatable)")
    args = ap.parse_args(argv)

    files = sorted(SPEC_SRC.glob("[0-9][0-9]_*.md"))
    info = scan(files)
    alloc = load_alloc()
    violations, warnings = [], []

    def v(check, file, line, detail):
        if args.part and file not in args.part:
            return
        violations.append({"check": check, "file": file, "line": line, "detail": detail})

    def w(check, file, line, detail):
        if args.part and file not in args.part:
            return
        warnings.append({"check": check, "file": file, "line": line, "detail": detail})

    # ---- definitions index
    defined = defaultdict(list)          # id -> [(file, line)]
    for fname, rec in info.items():
        for line, rid, level, _ in rec["defs"]:
            defined[rid].append((fname, line))

    # ---- duplicates
    for rid, where in sorted(defined.items()):
        if len(where) > 1:
            v("duplicates", where[1][0], where[1][1],
              f"{rid} defined {len(where)} times: "
              + ", ".join(f"{f}:{l}" for f, l in where))

    # ---- coverage
    by_id = {r["req_id"]: r for r in alloc}
    coverage = {}
    for r in alloc:
        part = r["part_file"]
        entry = coverage.setdefault(part, {"allocated": 0, "defined": 0,
                                           "missing": [], "pending": False,
                                           "withdrawn": 0})
        rec = info.get(part)
        if rec is None:
            v("coverage", part, 0, f"allocated Part file does not exist ({r['req_id']})")
            continue
        entry["pending"] = rec["pending"]
        if r["status"] == "withdrawn":
            entry["withdrawn"] += 1
            if r["req_id"] not in rec["mentions"]:
                v("coverage", part, 0, f"withdrawn {r['req_id']} is not listed in {part}")
            if r["req_id"] in defined:
                f, l = defined[r["req_id"]][0]
                v("coverage", f, l, f"withdrawn {r['req_id']} must not be defined")
            continue
        if r["status"] == "orphan":
            w("coverage", part, 0, f"{r['req_id']} is an orphan in the allocation CSV")
            continue
        entry["allocated"] += 1
        here = [(f, l) for f, l in defined.get(r["req_id"], []) if f == part]
        if here:
            entry["defined"] += 1
        else:
            entry["missing"].append(r["req_id"])
        for f, l in defined.get(r["req_id"], []):
            if f != part:
                v("coverage", f, l, f"{r['req_id']} is allocated to {part} "
                                    f"({r['anchor']}) but defined here")
    for rid, where in defined.items():
        if rid not in by_id:
            f, l = where[0]
            v("coverage", f, l, f"{rid} is defined but not allocated "
                                f"(no new REQ ids; re-run req_inventory.py if a note changed)")
    for part, entry in coverage.items():
        if entry["missing"]:
            if entry["pending"] and args.pending_ok:
                continue
            v("coverage", part, 0,
              f"{len(entry['missing'])} of {entry['allocated']} allocated ids not defined"
              + (" (file still pending)" if entry["pending"] else "")
              + ": " + ", ".join(entry["missing"][:12])
              + (" …" if len(entry["missing"]) > 12 else ""))

    # ---- stage tags and levels
    for fname, rec in info.items():
        for line, rid, level, text in rec["defs"]:
            if not level.split(",")[0].strip().startswith(LEVELS):
                v("stage", fname, line, f"{rid} has no MUST/SHOULD/MAY level")
            if not STAGE.search(text):
                v("stage", fname, line, f"{rid} has no `stage:` tag")

    # ---- reference-product notes (§0.1.2) and the omitted lens boxes (§0.2.1)
    for fname, rec in info.items():
        for note in rec["refnotes"]:
            for i, line in note["lines"]:
                body = strip_comments(line)
                if MENTION.search(body) or "REQ-" in body:
                    v("refnotes", fname, i, "REQ id inside a reference-product note")
                k = RFC2119.search(body)
                if k:
                    v("refnotes", fname, i,
                      f"RFC 2119 keyword {k.group(1)} inside a reference-product note")

    # ---- anchors
    anchors = {}
    for fname, rec in info.items():
        for line, a in rec["headings"]:
            if a in anchors:
                v("anchors", fname, line, f"anchor {a} already defined at "
                                          f"{anchors[a][0]}:{anchors[a][1]}")
            else:
                anchors[a] = (fname, line)
    for fname, rec in info.items():
        for line, a in rec["refs"]:
            if a not in anchors:
                v("anchors", fname, line, f"broken reference {a}")

    # ---- homonyms (72_X12 D10: prose outside REQ definitions, reference-product
    # notes and code, in Parts I–XV; warn-only until the count reaches 0)
    lane_ids = load_lane_ids(info.get(LANE_REGISTRY_FILE))
    lane_id = re.compile(r"(" + "|".join(sorted(map(re.escape, lane_ids),
                                                 key=len, reverse=True)) + r")\b") \
        if lane_ids else None
    homonym_hits = []
    for fname, rec in info.items():
        if not HOMONYM_FILES.match(fname):
            continue
        for line, raw, anchor in rec["prose"]:
            text = strip_comments(raw)
            code = [c.span() for c in INLINE_CODE.finditer(text)]
            for word, quals in HOMONYMS.items():
                scoped = HOMONYM_SCOPED.get(word)
                if scoped and (scoped[0].match(fname) or scoped[1].match(anchor)):
                    continue
                for m in re.finditer(r"\b" + word + r"s?\b", text):
                    if any(a <= m.start() < b for a, b in code):
                        continue  # inline code
                    if text[m.start() - 1:m.start()] in ('"', "“", "`"):
                        continue  # quoted as a term, not used
                    before = text[:m.start()].rstrip().split(" ")[-1] if m.start() else ""
                    before = before.strip("`*(")
                    if quals and re.fullmatch(quals, before):
                        continue
                    after = text[m.end():].lstrip()
                    nxt = after.split(" ")[0].strip("`*()[],.;:") if after else ""
                    post = HOMONYM_POST.get(word)
                    if post and re.fullmatch(post, nxt):
                        continue
                    if word == "lane" and lane_id and (
                            lane_id.fullmatch(before.rstrip(",;:")) or
                            lane_id.match(after.lstrip("`*("))):
                        continue  # a registered lane id names the lane
                    homonym_hits.append((fname, line, word))
    for fname, line, word in homonym_hits:
        if HOMONYMS_ENFORCED:
            v("homonyms", fname, line, f"bare '{word}'")
        elif args.homonyms:
            w("homonyms", fname, line, f"bare '{word}'")

    # ---- words
    words, total_bytes, total_words = {}, 0, 0
    for fname, rec in info.items():
        kb = rec["bytes"] / 1000
        words[fname] = {"words": rec["words"], "bytes": rec["bytes"],
                        "pending": rec["pending"]}
        total_bytes += rec["bytes"]
        total_words += rec["words"]
        tgt = SIZE_TARGETS.get(fname)
        if tgt and not rec["pending"] and not (tgt[0] <= kb <= tgt[1]):
            w("words", fname, 0, f"{kb:.0f} KB is outside the target {tgt[0]}–{tgt[1]} KB")
    if not any(r["pending"] for r in info.values()):
        kb = total_bytes / 1000
        if not (TOTAL_KB[0] <= kb <= TOTAL_KB[1]):
            w("words", "(all)", 0, f"total {kb:.0f} KB outside {TOTAL_KB[0]}–{TOTAL_KB[1]} KB")

    result = {
        "ok": not violations,
        "violations": violations,
        "warnings": warnings,
        "coverage": {k: {**e, "missing_count": len(e["missing"])}
                     for k, e in sorted(coverage.items())},
        "words": words,
        "totals": {"files": len(files), "words": total_words, "bytes": total_bytes,
                   "allocated_live": sum(e["allocated"] for e in coverage.values()),
                   "defined": sum(e["defined"] for e in coverage.values()),
                   "pending_files": sorted(k for k, r in info.items() if r["pending"]),
                   "homonyms": len(homonym_hits),
                   "homonyms_enforced": HOMONYMS_ENFORCED},
    }
    if args.json:
        print(json.dumps(result, indent=1, ensure_ascii=False))
    else:
        print(f"{'file':<40} {'words':>7} {'KB':>6}  REQs defined/allocated")
        for fname in sorted(words):
            c = coverage.get(fname, {"allocated": 0, "defined": 0, "pending": False})
            flag = " (pending)" if words[fname]["pending"] else ""
            alloc_s = f"{c['defined']}/{c['allocated']}" if c["allocated"] else "—"
            print(f"{fname:<40} {words[fname]['words']:>7} "
                  f"{words[fname]['bytes'] / 1000:>6.1f}  {alloc_s}{flag}")
        t = result["totals"]
        print(f"{'total':<40} {t['words']:>7} {t['bytes'] / 1000:>6.1f}  "
              f"{t['defined']}/{t['allocated_live']}")
        mode = "enforced" if HOMONYMS_ENFORCED else "warn-only until 0"
        print(f"homonyms: {t['homonyms']} bare in Part I–XV prose ({mode}; "
              "--homonyms lists them)")
        for item in warnings:
            print(f"WARN  [{item['check']}] {item['file']}:{item['line']} {item['detail']}")
        for item in violations:
            print(f"FAIL  [{item['check']}] {item['file']}:{item['line']} {item['detail']}")
        print("OK" if not violations else f"{len(violations)} violation(s)")
    return 0 if not violations else 1


if __name__ == "__main__":
    sys.exit(main())
