#!/usr/bin/env python3
"""REQ inventory and allocation for the exa-clone spec (ledger row O1; Q-16).

Extracts every requirement id emitted by the research and design notes (the
`## Spec requirements emitted` section of each note under docs/research/ and
docs/design/, the X1 walk files included) and allocates each id, exactly once,
to one spec Part file and one section anchor. Writes
docs/spec_src/_plan/req-allocation.csv.

Rules (ratified at O1; see docs/spec_src/_plan/PLAN.md section 2):
  R1  Home section. A plane REQ (families C-K) is defined in the subsystem
      section of the row that emitted it (section n of the plane Part = row n).
  R2  Implementer override. A REQ whose text names a different implementing
      component is defined in that component's section (OVERRIDES).
  R3  Frame families (A, B, L, X) are allocated id by id (FAMILY_RULES),
      following Y13 section 14 at Part level, and topic within the Part.
  R4  Withdrawn ids (a definition line marked "removed" with no level) are
      listed in Part 0 section 0.2 as withdrawn and never defined.
  R5  Stability. An id already present in the CSV keeps its allocation; a
      re-run only adds new ids (for example REQ-X5-* once 62_X5 lands).
      Nothing is renumbered. --reallocate recomputes every row from the rules.
  R6  Review fold-backs. Families O4, O5 and O6 (brief OAPPLY) are minted in
      a Part file, not a note. Each is read from its definition in the Part
      files and allocated to that file and the nearest heading anchor above
      it; its source is the O4/O5/O6 review file of the finding whose
      disposition (docs/spec_src/_review/*.md) names the new id (for the
      scenario reviews, the frozen findings extract in _review/frozen/).
  R7  Public edition. Companion material is omitted, with no change to any
      build requirement. Every id in PUBLIC_WITHDRAWN is withdrawn
      (status `withdrawn`) at its FAMILY_RULES home: in place where its
      section survives, otherwise in Part 0 section 0.2.1. An id whose note
      is omitted from the public edition keeps its CSV row; its source
      becomes OMITTED_SOURCE, or NOTE_SOURCES[family] where the evidence
      is public (REQ-A5-* cite the public postings, S-001; REQ-X8-* cite
      ADR-076 and ADR-081). An id already withdrawn stays withdrawn when its
      note is omitted. OMITTED_NOTES lists notes that are omitted even while
      a copy is still in the tree (Q-51: the live-API notes of rows X8 and
      X15), and NOTE_SUMMARIES gives the summary of an omitted note's live
      id whose requirement text the public edition changed.

Cluster-local ids in docs/design/59_X2_reconciliation/ (REQ-X2AS-01 and the
like) were renumbered by 59_X2 into REQ-X2-01..76; they are recorded as
aliases, not allocated.

Usage:
  python3 docs/spec_src/tools/req_inventory.py            # write the CSV
  python3 docs/spec_src/tools/req_inventory.py --check    # exit 1 if stale
  python3 docs/spec_src/tools/req_inventory.py --reallocate
  python3 docs/spec_src/tools/req_inventory.py --aliases  # print the alias map

Exit status: 0 on success; 1 if any id is unallocated, an anchor is unknown,
an id is defined twice in the notes, or (--check) the CSV is out of date.
Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPEC_SRC = ROOT / "docs" / "spec_src"
OUT = SPEC_SRC / "_plan" / "req-allocation.csv"

NOTE_GLOBS = [
    "docs/research/*.md",
    "docs/design/*.md",
    "docs/design/58_X1_walkthroughs/*.md",
]
ALIAS_DIR = "docs/design/59_X2_reconciliation"

# Part prefix of an anchor -> Part file (the fixed O1 layout).
PART_FILES = {
    "0": "00_front-matter.md",
    "I": "01_I_charter.md",
    "II": "02_II_requirements-capacity.md",
    "III": "03_III_architecture.md",
    "IV": "04_IV_acquisition.md",
    "V": "05_V_processing.md",
    "VI": "06_VI_data-platform.md",
    "VII": "07_VII_knowledge-engine.md",
    "VIII": "08_VIII_indexing.md",
    "IX": "09_IX_retrieval-serving.md",
    "X": "10_X_agentic-products.md",
    "XI": "11_XI_platform-shell.md",
    "XII": "12_XII_cross-cutting.md",
    "XIII": "13_XIII_walkthroughs-drills.md",
    "XIV": "14_XIV_technology.md",
    "XV": "15_XV_build-ladder.md",
}
PART_ORDER = list(PART_FILES)

# The synthesis REQ-index tables that propose a Part per REQ (recorded in the
# CSV as syn_target for traceability; O1 ratifies or amends them).
SYNTHESES = {
    "docs/synthesis/Y1_ground-truth.md": "## 10.",
    "docs/synthesis/Y2_contracts-and-hld-v1.md": "## 14.",
    "docs/synthesis/Y3_acquisition.md": "## 10.",
    "docs/synthesis/Y4_processing.md": "## 10.",
    "docs/synthesis/Y5_data-platform.md": "## 10.",
    "docs/synthesis/Y6_knowledge-engine.md": "## 10.",
    "docs/synthesis/Y7_indexing.md": "## 10.",
    "docs/synthesis/Y8_retrieval-and-serving.md": "## 10.",
    "docs/synthesis/Y9_agentic.md": "## 10.",
    "docs/synthesis/Y10_platform-shell.md": "## 10.",
    "docs/synthesis/Y11_cross-cutting.md": "## 10.",
}

# ---------------------------------------------------------------- rules ----

# R1: plane families -> home subsystem section (section n = row n).
HOME = {}
for _fam, _part, _n in [("C", "IV", 6), ("D", "V", 3), ("E", "VI", 5),
                        ("F", "VII", 6), ("G", "VIII", 5), ("H", "IX", 5),
                        ("I", "X", 5), ("J", "XI", 2), ("K", "XII", 4)]:
    for _i in range(1, _n + 1):
        HOME[f"{_fam}{_i}"] = f"§{_part}.{_i}"
for _i, _w in enumerate("abcde", start=1):
    HOME[f"X1{_w}"] = f"§XIII.{_i}"   # walk-local ids -> their walk section
HOME["B4"] = "§II.4"                  # query taxonomy and routing policy

# R2: the REQ text names a different implementer.
OVERRIDES = {
    "REQ-D2-25": "§VIII.4",   # "G4 filter columns use the D12 encodings"
    "REQ-D3-26": "§VIII.5",   # the release manifest records selection (G5)
    "REQ-E3-23": "§X.4",      # external LLM routes: the I4 LLM gateway
    "REQ-E4-18": "§VIII.5",   # "(MUST, G5 implements)" hold-then-degrade
}

# R3: frame families, id by id. {family: {anchor: "nn,nn,..."}}
FAMILY_RULES = {
    "A2": {"§0.1.3": "01,02,03,04,07", "§II.8": "05", "§0.2.1": "06"},
    "A3": {"§I.2": "01", "§I.3.1": "02", "§I.6.1": "03,04,09,10",
           "§I.3.9": "05", "§I.6.2": "06,07", "§I.5": "08", "§I.6.5": "11",
           "§I.3.5": "12", "§I.6.6": "13", "§I.6.7": "14", "§I.6.9": "15",
           "§I.3.3": "16", "§I.3.4": "17", "§I.6.13": "18,19",
           "§I.6.3": "20"},
    "A4": {"§III.1": "01", "§IX.5": "02", "§IX.4": "03", "§VIII.5": "04",
           "§III.13": "05", "§III.8": "06", "§III.5": "07", "§XII.1": "08",
           "§0.2.1": "09", "§II.6": "10"},
    "A5": {"§0.2.1": "01", "§II.2": "02", "§VII.5": "06", "§VII.0": "07",
           "§IV.0": "08", "§V.3": "09", "§0.1.2": "10"},
    "A6": {"§0.1.3": "01", "§VI.2": "02,07", "§IV.4": "03", "§IV.3": "04",
           "§III.7": "05", "§III.10": "06", "§X.3": "08", "§X.4": "09",
           "§IX.2": "10", "§II.8": "11", "§0.2.1": "12", "§XV.6": "13"},
    "A7": {"§III.4": "01", "§VII.5": "02", "§IX.3": "03", "§VI.2": "04",
           "§II.2": "05", "§III.1": "06,07"},
    "A8": {"§X.4": "01,09,12,15", "§XI.2": "02,07,13", "§I.3.10": "03",
           "§I.3.1": "04", "§II.3": "05", "§I.6.1": "06", "§I.3.9": "08",
           "§I.2": "10,16", "§VII.5": "11", "§XI.1": "14",
           "§XII.1": "17,18,19", "§X.3": "20"},
    "B1": {"§I.2": "01,02,03,04,30,31,32,62", "§I.3.1": "05,06,61",
           "§I.3.2": "07", "§I.3.3": "08,09", "§I.3.4": "10",
           "§I.3.5": "11,12", "§I.3.6": "13,14,15", "§I.3.7": "16,17,18,19",
           "§I.3.8": "20,21", "§I.3.9": "33", "§I.3.10": "60",
           "§I.4": "22,23,24,25,26,27", "§I.5": "28,29",
           "§I.6.1": "34,35,36,37,38", "§I.6.2": "39,40,41", "§I.6.3": "42",
           "§I.6.4": "43", "§I.6.5": "44,45", "§I.6.6": "46,47",
           "§I.6.7": "48", "§I.6.8": "49", "§I.6.9": "50", "§I.6.10": "51",
           "§I.6.11": "52", "§I.6.12": "53,63", "§I.6.13": "54,55,56,57",
           "§I.6.14": "58", "§I.6.15": "64", "§I.8": "59"},
    "B2": {"§II.8": "01,02,16", "§II.5": "03,04,05,06,07,08,09,10,11,12,13",
           "§II.6": "14", "§II.7": "15", "§0.2.1": "17"},
    "B3": {"§III.4": "01,02,03", "§III.5": "04",
           "§III.6": "05,06,07,08,09,34",
           "§III.7": "10,11,12,13,14,15,16,17,18",
           "§III.8": "19,20,21,22", "§III.9": "23,24,25",
           "§III.10": "26,27,28,29,30", "§III.11": "31,32,33",
           "§III.12": "35", "§III.13": "36"},
    # Families L1-L4 are withdrawn in the public edition (R7): in place where
    # their section survives, otherwise in section 0.2.1. REQ-L3-02 was
    # withdrawn earlier (Q-43(b)) and is listed in section 0.2.
    "L1": {"§0.1.2": "01,02,03,04,05,06,12", "§0.1.7": "10,11",
           "§0.2.1": "07,08,09,13", "§V.3": "14"},
    "L2": {"§0.2.1": "01,02,03,04,05,06,07,08,09,10"},
    "L3": {"§0.2.1": "01,03,04,05,06,08,09,10,11,12", "§0.2": "02",
           "§XV.10": "07"},
    "L4": {"§0.2.1": "01,02,03,04,05,06,07,08,09,10"},
    "X1": {"§XIII.0": "01", "§III.15": "03",
           "§XIII.6": "02,04,05,06,07,08,09,10,11,12"},
    "X2": {"§VI.1": "01,02,03,14", "§IV.6": "04,09,10", "§IV.3": "05,07",
           "§IV.4": "06,08", "§IV.2": "11,12,13", "§III.4": "15",
           "§V.1": "16", "§VI.2": "17,23,34", "§VIII.2": "18",
           "§VI.4": "19,20,22", "§VIII.5": "21,24,28,29", "§VIII.1": "25",
           "§VIII.3": "26", "§II.5": "27,83",
           "§VI.5": "30,31,32,35,36,37,38,39,43,44,62",
           "§IX.2": "33,45,47,48,56,58", "§IX.1": "40,46", "§VII.5": "41",
           "§VI.3": "42,89", "§IX.3": "49,55", "§IX.4": "50,51,52",
           "§IX.5": "53,54,87", "§V.3": "57", "§XII.3": "59,60,61,63,65",
           "§VII.4": "64", "§II.8": "66,82", "§0.2.1": "67", "§XII.4": "68",
           "§XII.1": "69,72,73,74", "§XII.2": "70,71,76",
           "§0.1.9": "75,88", "§III.15": "77,78,79", "§III.14": "80,81",
           "§I.6.1": "84", "§I.6.2": "85", "§IV.1": "86", "§III.1": "90"},
    "X3": {"§XIV.11": "01", "§XIV.1": "02,03,19,20", "§XIV.3": "04,16",
           "§XIV.2": "05,06,18", "§XIV.4": "07,08", "§XIV.5": "09,10",
           "§XIV.6": "11", "§XIV.7": "12", "§XIV.8": "13",
           "§XIV.9": "14,15", "§XIV.10": "17"},
    "X4": {"§XV.1": "01,03,04,05,32,36", "§XV.2": "02,35", "§XV.3": "08",
           "§XV.4": "06,07,30,31", "§XV.5": "09,11,12,38", "§XV.6": "10",
           "§XV.7": "18,19,20,21",
           "§XV.8": "13,14,15,16,24,26,27,28,29,37",
           "§XV.9": "17,22,25", "§XV.10": "23,33,34"},
    # Q-43 re-scope rows (65_X6, 66_X7, 67_X8): the homes of O4-coverage-1,
    # as folded by the OAPPLY groups and stated in Part 0 §0.2.
    "X6": {"§II.8": "02,04,12", "§XII.4": "01,06,07", "§XIV.9": "03,13",
           "§VI.5": "05", "§VIII.5": "08", "§XIV.5": "09", "§III.13": "10",
           "§XIV.3": "11"},
    "X7": {"§III.13": "01,02", "§XII.3": "03", "§0.1.3": "04"},
    "X8": {"§XII.1": "1", "§X.1": "2,3"},
    # Round 2 (wave W6) rows 69_X9 … 73_X13: the "## Spec allocation" REQ
    # homes of each note. §XI.3 is new (69_X9 appends it after §XI.2.13).
    # 72_X12 emits no REQ-X12-n (ADR-076 amends existing REQs).
    "X9": {"§XI.3.2": ",".join(f"{i:02d}" for i in range(1, 28)),
           "§XI.2.2": "28,29", "§I.8": "30"},
    "X10": {"§IV.4.2": "01", "§IV.6.2": "02,03", "§IV.5.2": "04",
            "§IV.3.2": "05,06", "§V.3.2": "07", "§IV.1.2": "08",
            "§VI.5.2": "09", "§XI.1.2": "10", "§XV.10": "11",
            "§XV.3": "12", "§X.5.2": "13", "§IX.2.2": "14",
            "§VI.1.2": "15"},
    "X11": {"§III.7": "01,02", "§VII.5.2": "03,04,05,07,08,13,14,15",
            "§III.9": "06,11", "§VII.2.2": "09,10", "§VII.1.2": "12"},
    "X12": {},
    "X13": {"§II.8": "01,03", "§II.7": "02"},
}

# R6: review fold-back families (brief OAPPLY): minted in the Part files.
FOLDBACK_FAMILIES = ("O4", "O5", "O6")
REVIEW_DIR = SPEC_SRC / "_review"
REVIEW_NOTES = {"O4": "docs/design/63_O4_review",
                "O6": "docs/design/74_O6_delta-review"}
# The scenario reviews' findings tables, frozen for the public edition (the
# full records are omitted): _review/frozen/o5-<set>.md (round 1) and
# _review/frozen/o6-<set>.md (the round-2 scenario sets).
FROZEN_DIR = REVIEW_DIR / "frozen"

# REQ-X5 (62_X5, worksheet v2 and post-convergence seams) is allocated by
# topic: numbers and the worksheet -> Part II; everything else (X3 marks, the
# X3 addendum, stage labels) -> Part XV.
X5_WORKSHEET = re.compile(
    r"worksheet|assumptions\.csv|capacity|price[- ]book|crawl-state KV|"
    r"\bKV\b|INV-191|dual-valued|\bv2 value|capacity_output|line id",
    re.I)
X5_ANCHORS = ("§II.8", "§XV.11")

# REQs that constrain the spec or the research programme rather than the
# system: stage `spec` (decompose-spec does not ticket them; O-rows and
# check_spec.py discharge them).
SPEC_STAGE = {
    "REQ-A2-01", "REQ-A2-02", "REQ-A2-03", "REQ-A2-04", "REQ-A2-05",
    "REQ-A2-06", "REQ-A2-07", "REQ-A4-09", "REQ-A5-01", "REQ-A5-02",
    "REQ-A5-10", "REQ-A6-01", "REQ-A6-11", "REQ-A6-12", "REQ-A7-07",
    "REQ-B2-01", "REQ-B2-17", "REQ-X1-02", "REQ-X1-07", "REQ-X1-11",
    "REQ-X1-12", "REQ-X2-66", "REQ-X2-67", "REQ-X2-75", "REQ-X2-77",
    "REQ-X2-78", "REQ-X2-79", "REQ-X2-88", "REQ-X2-90", "REQ-X4-01",
    "REQ-X4-02", "REQ-X4-03", "REQ-X4-33", "REQ-X4-35",
}
SPEC_FAMILIES = set()

# R7: the public edition. Ids withdrawn because their subject is omitted
# material (Part 0 section 0.2.1 lists them); their homes are FAMILY_RULES'.
PUBLIC_WITHDRAWN = (
    {f"REQ-L1-{i:02d}" for i in range(1, 15)}
    | {f"REQ-L2-{i:02d}" for i in range(1, 11)}
    | {f"REQ-L3-{i:02d}" for i in range(1, 13) if i not in (2, 7)}
    | {f"REQ-L4-{i:02d}" for i in range(1, 11)}
    | {"REQ-A2-06", "REQ-A4-09", "REQ-A5-01", "REQ-A5-10", "REQ-A6-12",
       "REQ-B2-17", "REQ-X2-67"})
PUBLIC_REASON = "withdrawn in the public edition"
OMITTED_SOURCE = "(omitted from the public edition)"
# Families whose note is omitted but whose evidence is public.
NOTE_SOURCES = {"A5": "docs/research/registers/sources.md (S-001)",
                "X8": "docs/adr/ADR-076-review-gate-amendments.md (item 6; ADR-081)"}
# Q-51 (ADR-081 item 2): notes that record live calls to the reference API are
# omitted from the public edition; they are never read, even if still present.
OMITTED_NOTES = {"docs/research/67_X8_fidelity-probes.md",
                 "docs/research/75_X15_g4-probes.md"}
# The CSV summary of an omitted note's live id whose text the public edition
# changed (REQ-X8-1 is permission-gated by ADR-081 item 2).
NOTE_SUMMARIES = {
    "REQ-X8-1": ("`stage: S0`, then at each C-stage sign-off. A contract-fidelity check "
                 "suite compares the clone's defaults with the reference's recorded "
                 "documentation; a live call needs the provider's written permission…"),
}

# Stage defaults (61_X4 section 5.3); the Part writer confirms or overrides
# with a reason (REQ-X4-02).
STAGE_BY_FAMILY = {"F": "S1", "I1": "S2", "I2": "S3", "I3": "S3",
                   "I4": "S3", "I5": "S4",
                   "X1a": "S0", "X1b": "S1", "X1c": "S3", "X1d": "S0",
                   "X1e": "S3"}
for _f in "CDEGHJK":
    STAGE_BY_FAMILY.setdefault(_f, "S0")
SCOPE_STAGE = {"C1": "S4", "C2": "S6", "C3": "S7"}

# --------------------------------------------------------------- parsing ---

DEF_RE = re.compile(
    r"^\s*(?:\d+\.|[-*])\s+\*\*(REQ-([A-Za-z0-9]+?)(?:-[A-Za-z]+)?-(\d+))"
    r"\b(.*)$")
FAMILY_RE = re.compile(r"^REQ-([A-Za-z0-9]+?)(?:-[A-Za-z]+)?-\d+$")
LEVEL_RE = re.compile(r"^\s*\(((?:MUST|SHOULD|MAY)\b[^)]*)\)")
WAS_RE = re.compile(r"\[was (REQ-[A-Za-z0-9-]+)")
ROMAN = {"0": 0, "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6,
         "VII": 7, "VIII": 8, "IX": 9, "X": 10, "XI": 11, "XII": 12,
         "XIII": 13, "XIV": 14, "XV": 15}


def family_of(req_id: str) -> str:
    m = FAMILY_RE.match(req_id)
    return m.group(1) if m else ""


def clean(text: str, width: int = 170) -> str:
    text = text.replace("**", "").replace("*", "")
    text = re.sub(r"\s+", " ", text).strip(" :")
    text = re.sub(r"^\((?:MUST|SHOULD|MAY)[^)]*\):?\s*", "", text)
    cut = re.split(r"(?<=[.;])\s+Acceptance:", text)[0]
    if len(cut) > width:
        cut = cut[: width - 1].rsplit(" ", 1)[0] + "…"
    return cut


def note_files():
    files = []
    for pattern in NOTE_GLOBS:
        files.extend(sorted(ROOT.glob(pattern)))
    return [f for f in files if f.name not in ("CONVENTIONS.md", "README.md")
            and f.relative_to(ROOT).as_posix() not in OMITTED_NOTES]


def extract():
    """Return (reqs, duplicates). reqs: id -> dict."""
    reqs, dups = {}, []
    for path in note_files():
        rel = path.relative_to(ROOT).as_posix()
        in_sec = False
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if line.startswith("## Spec requirements emitted"):
                in_sec = True
                continue
            if in_sec and line.startswith("## "):
                in_sec = False
            if not in_sec:
                continue
            m = DEF_RE.match(line)
            if not m:
                continue
            rid, rest = m.group(1), m.group(4)
            rest = rest.lstrip("*").lstrip(":").lstrip("*")
            lv = LEVEL_RE.match(rest.replace("*", ""))
            level = lv.group(1).strip() if lv else ""
            withdrawn = (not level) and re.search(r"\bremoved\b", rest)
            rec = {
                "req_id": rid,
                "family": family_of(rid),
                "source_note": rel,
                "source_line": lineno,
                "level": level,
                "status": "withdrawn" if withdrawn else "live",
                "summary": ("withdrawn in the source note (removed)"
                            if withdrawn else clean(rest)),
            }
            if rid in reqs:
                dups.append((rid, reqs[rid]["source_note"], rel))
                continue
            reqs[rid] = rec
    return reqs, dups


def foldback_sources():
    """New fold-back REQ id -> the review file of the finding that minted it.

    A disposition row in docs/spec_src/_review/*.md whose change cell names
    "new REQ-O4-301" (for example) credits the finding in its first cell.
    """
    out = {}
    if not REVIEW_DIR.exists():
        return out
    for path in sorted(REVIEW_DIR.glob("*.md")):
        for line in path.read_text().splitlines():
            m = re.match(r"^\|\s*(O[456])-([a-z-]+?)-\d+\s*\|", line)
            if not m:
                continue
            for rid in re.findall(r"\bnew (REQ-O[456]-\d+)", line):
                src = review_source(m.group(1), m.group(2))
                if src:
                    out.setdefault(rid, src)
    return out


def review_source(review: str, name: str) -> str:
    """The file holding a finding's table: the review note, or its frozen
    findings extract in _review/frozen/ when the full note is omitted."""
    base = REVIEW_NOTES.get(review)
    if base and (ROOT / base / f"{name}.md").exists():
        return f"{base}/{name}.md"
    frozen = FROZEN_DIR / f"{review.lower()}-{name}.md"
    if frozen.exists():
        return frozen.relative_to(ROOT).as_posix()
    return f"{base}/{name}.md" if base else ""


def extract_foldbacks():
    """R6: REQ-O4/O5/O6 ids defined in the Part files (review fold-backs)."""
    reqs, dups = {}, []
    sources = foldback_sources()
    for part_key in PART_ORDER:
        path = SPEC_SRC / PART_FILES[part_key]
        if not path.exists():
            continue
        rel = path.relative_to(ROOT).as_posix()
        anchor, fenced = "", False
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if re.match(r"^\s*(```|~~~)", line):
                fenced = not fenced
                continue
            if fenced:
                continue
            h = re.match(r"^#{1,6}\s+(§[0-9A-Z]+(?:\.\d+)*)\b", line)
            if h:
                anchor = h.group(1)
                continue
            m = DEF_RE.match(line)
            if not m or family_of(m.group(1)) not in FOLDBACK_FAMILIES:
                continue
            rid, rest = m.group(1), m.group(4).lstrip("*").lstrip(":")
            rest = rest.lstrip("*")
            lv = LEVEL_RE.match(rest.replace("*", ""))
            stage = re.search(r"`stage:\s*([^`]+)`", rest)
            rec = {
                "req_id": rid,
                "family": family_of(rid),
                "source_note": sources.get(rid, rel),
                "source_line": lineno,
                "level": lv.group(1).strip() if lv else "",
                "status": "live",
                "summary": clean(re.sub(r"`stage:[^`]*`\s*", "", rest)),
                "anchor": anchor,
                "part_file": PART_FILES[part_key],
                "stage": stage.group(1).strip() if stage else "",
                "syn_target": part_key,
            }
            if rid in reqs:
                dups.append((rid, f"{reqs[rid]['part_file']}:{reqs[rid]['source_line']}",
                             f"{PART_FILES[part_key]}:{lineno}"))
                continue
            reqs[rid] = rec
    return reqs, dups


def extract_aliases():
    """Cluster-local id -> canonical REQ-X2-nn, from 59_X2's [was ...] tags."""
    aliases = {}
    main = ROOT / "docs/design/59_X2_contract-reconciliation.md"
    if main.exists():
        for line in main.read_text().splitlines():
            m = DEF_RE.match(line)
            w = WAS_RE.search(line)
            if m and w:
                aliases[w.group(1).rstrip(",;")] = m.group(1)
    return aliases


def expand_ids(cell: str):
    out, fam = [], None
    for tok in re.split(r"[,;]\s*", cell):
        tok = tok.strip().strip("*`")
        m = re.match(r"(REQ-[A-Za-z0-9]+(?:-[A-Za-z]+)?)-(\d+)\s*(?:…|–|\.\.\.)"
                     r"\s*(?:REQ-[A-Za-z0-9]+-)?(\d+)", tok)
        if m:
            fam = m.group(1)
            w = len(m.group(2))
            out += [f"{fam}-{i:0{w}d}"
                    for i in range(int(m.group(2)), int(m.group(3)) + 1)]
            continue
        m = re.match(r"(REQ-[A-Za-z0-9]+(?:-[A-Za-z]+)?)-(\d+)", tok)
        if m:
            fam = m.group(1)
            out.append(f"{fam}-{m.group(2)}")
            continue
        m = re.match(r"(\d+)\s*(?:…|–)\s*(\d+)", tok)
        if m and fam:
            out += [f"{fam}-{i:02d}"
                    for i in range(int(m.group(1)), int(m.group(2)) + 1)]
            continue
        m = re.match(r"-?(\d+)\b", tok)
        if m and fam:
            out.append(f"{fam}-{int(m.group(1)):02d}")
    return out


def synthesis_targets():
    targets = {}
    for rel, heading in SYNTHESES.items():
        path = ROOT / rel
        if not path.exists():
            continue
        in_sec, col = False, None
        for line in path.read_text().splitlines():
            if line.startswith(heading):
                in_sec = True
                continue
            if in_sec and line.startswith("## "):
                break
            if not in_sec or not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if col is None:
                hits = [i for i, c in enumerate(cells)
                        if "arget" in c or "Part" in c]
                if hits:
                    col = hits[0]
                continue
            if set(line) <= set("|-: ") or col >= len(cells):
                continue
            for rid in expand_ids(cells[0]):
                targets.setdefault(rid, cells[col])
    return targets


# ------------------------------------------------------------ allocation ---

def expand_rule_ids(spec: str):
    return [int(x) for x in spec.split(",") if x.strip()]


def family_anchor(rid: str, fam: str) -> str:
    num = int(rid.rsplit("-", 1)[1])
    for anchor, ids in FAMILY_RULES.get(fam, {}).items():
        if num in expand_rule_ids(ids):
            return anchor
    return ""


def rule_anchor(rec):
    rid, fam = rec["req_id"], rec["family"]
    num = int(rid.rsplit("-", 1)[1])
    if rid in PUBLIC_WITHDRAWN:
        return family_anchor(rid, fam), "R7 public edition"
    if rec["status"] == "withdrawn":
        return "§0.2", "R4 withdrawn"
    if fam in FOLDBACK_FAMILIES:
        return rec.get("anchor", ""), "R6 review fold-back"
    if rid in OVERRIDES:
        return OVERRIDES[rid], "R2 implementer"
    if fam in FAMILY_RULES:
        for anchor, ids in FAMILY_RULES[fam].items():
            if num in expand_rule_ids(ids):
                return anchor, "R3 frame"
        return "", "unallocated"
    if fam == "X5":
        text = rec["summary"]
        return (X5_ANCHORS[0] if X5_WORKSHEET.search(text)
                else X5_ANCHORS[1]), "R3 X5 topic"
    if fam in HOME:
        return HOME[fam], "R1 home"
    return "", "unallocated"


def part_of(anchor: str) -> str:
    m = re.match(r"§(0|[IVX]+)(?:\.|$)", anchor)
    return m.group(1) if m else ""


def stage_default(rec):
    rid, fam = rec["req_id"], rec["family"]
    if rec["status"] == "withdrawn":
        return ""
    if rec.get("stage"):
        return rec["stage"]
    if rid in SPEC_STAGE or fam in SPEC_FAMILIES:
        return "spec"
    scope = re.search(r"\b(C[123])\b", rec["level"])
    if scope:
        return SCOPE_STAGE[scope.group(1)]
    if fam in STAGE_BY_FAMILY:
        return STAGE_BY_FAMILY[fam]
    if fam[:1] in STAGE_BY_FAMILY and fam[1:].isdigit():
        return STAGE_BY_FAMILY[fam[:1]]
    return ""  # frame families: derive per §XV.2 from the owning component


def public_target(cell: str) -> str:
    """A synthesis target naming the omitted Part XVI drops it (R7)."""
    parts = [x.strip() for x in cell.split(",")]
    kept = [x for x in parts if x and x != "XVI"]
    return ", ".join(kept) if kept or not cell else ""


def anchor_key(anchor: str):
    m = re.match(r"§(0|[IVX]+)((?:\.\d+)*)$", anchor)
    if not m:
        return (99,)
    return (ROMAN.get(m.group(1), 99),) + tuple(
        int(x) for x in m.group(2).split(".") if x)


def id_key(rid: str):
    fam = family_of(rid)
    return (fam, int(rid.rsplit("-", 1)[1]))


def heading_anchors():
    anchors = set()
    for path in SPEC_SRC.glob("[0-9][0-9]_*.md"):
        for line in path.read_text().splitlines():
            m = re.match(r"^#{1,6}\s+(§[0-9A-Z]+(?:\.\d+)*)\b", line)
            if m:
                anchors.add(m.group(1))
    return anchors


COLUMNS = ["req_id", "source_note", "part_file", "anchor", "summary",
           "level", "status", "stage_default", "syn_target", "rule",
           "source_line"]


def read_existing():
    if not OUT.exists():
        return {}
    with OUT.open(newline="") as fh:
        return {row["req_id"]: row for row in csv.DictReader(fh)}


def build(reallocate: bool):
    reqs, dups = extract()
    folds, fold_dups = extract_foldbacks()
    for rid, rec in folds.items():
        if rid in reqs:
            dups.append((rid, reqs[rid]["source_note"], rec["part_file"]))
            continue
        reqs[rid] = rec
    dups += fold_dups
    targets = synthesis_targets()
    existing = {} if reallocate else read_existing()
    rows, problems = [], []
    # R7: an id whose note is omitted from the public edition keeps its row.
    for rid, prev in existing.items():
        if rid in reqs or ((ROOT / prev["source_note"]).is_file()
                           and prev["source_note"] not in OMITTED_NOTES):
            continue
        if prev["status"] == "orphan":
            continue
        fam = family_of(rid)
        if rid not in PUBLIC_WITHDRAWN and prev["status"] != "withdrawn" \
                and fam not in NOTE_SOURCES:
            continue
        rec = {"req_id": rid, "family": fam,
               "source_note": (NOTE_SOURCES.get(fam, OMITTED_SOURCE)
                               if prev["status"] == "live" else OMITTED_SOURCE),
               "source_line": "", "level": prev["level"],
               "status": prev["status"],
               "summary": NOTE_SUMMARIES.get(rid, prev["summary"]),
               "stage": prev.get("stage_default", ""),
               "syn_target": prev.get("syn_target", "")}
        if prev["source_note"] == rec["source_note"]:
            rec["source_line"] = prev.get("source_line", "")
        reqs[rid] = rec
    for rid, rec in reqs.items():
        if rid in PUBLIC_WITHDRAWN:
            rec.update(status="withdrawn", level="", summary=PUBLIC_REASON,
                       stage="", syn_target="")
            if rec["source_note"].startswith("docs/") and \
                    not (ROOT / rec["source_note"]).is_file():
                rec["source_note"] = OMITTED_SOURCE
    for rid, rec in reqs.items():
        prev = existing.get(rid)
        if rid in PUBLIC_WITHDRAWN:
            anchor, rule = rule_anchor(rec)
        elif prev and prev.get("anchor") and part_of(prev["anchor"]) in PART_FILES:
            anchor, rule = prev["anchor"], prev.get("rule", "kept")
        else:
            anchor, rule = rule_anchor(rec)
        part = part_of(anchor)
        if not anchor or part not in PART_FILES:
            problems.append(f"unallocated: {rid} ({rec['source_note']})")
        rows.append({
            "req_id": rid,
            "source_note": rec["source_note"],
            "part_file": PART_FILES.get(part, ""),
            "anchor": anchor,
            "summary": rec["summary"],
            "level": rec["level"],
            "status": rec["status"],
            "stage_default": stage_default(rec),
            "syn_target": public_target(
                "" if rid in PUBLIC_WITHDRAWN
                else targets.get(rid, rec.get("syn_target", ""))),
            "rule": rule,
            "source_line": str(rec["source_line"]),
        })
    for rid, prev in existing.items():
        if rid not in reqs:
            prev = dict(prev)
            prev["status"] = "orphan"
            rows.append(prev)
            problems.append(f"orphan: {rid} is in the CSV but no longer in "
                            f"any note (kept, never renumbered)")
    for rid, first, second in dups:
        problems.append(f"duplicate definition in notes: {rid} in {first} "
                        f"and {second}")
    known = heading_anchors()
    if known:
        for row in rows:
            if row["anchor"] and row["anchor"] not in known:
                problems.append(f"anchor not found in any Part heading: "
                                f"{row['anchor']} ({row['req_id']})")
    rows.sort(key=lambda r: (anchor_key(r["anchor"]), id_key(r["req_id"])))
    return rows, problems


def render(rows) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in COLUMNS})
    return buf.getvalue()


def summary(rows):
    by_part = {}
    for row in rows:
        key = row["part_file"] or "(unallocated)"
        entry = by_part.setdefault(key, {"live": 0, "withdrawn": 0,
                                         "orphan": 0})
        entry[row["status"]] = entry.get(row["status"], 0) + 1
    lines = ["part_file                          live  withdrawn"]
    for part in [PART_FILES[p] for p in PART_ORDER] + ["(unallocated)"]:
        if part in by_part:
            e = by_part[part]
            lines.append(f"{part:<34} {e['live']:>4}  {e['withdrawn']:>4}")
    live = sum(e["live"] for e in by_part.values())
    wd = sum(e["withdrawn"] for e in by_part.values())
    lines.append(f"{'total':<34} {live:>4}  {wd:>4}  (ids: {len(rows)})")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if a re-run would change the CSV")
    ap.add_argument("--reallocate", action="store_true",
                    help="recompute every allocation from the rules")
    ap.add_argument("--aliases", action="store_true",
                    help="print the cluster-local alias map and exit")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if args.aliases:
        for alias, canon in sorted(extract_aliases().items()):
            print(f"{alias} -> {canon}")
        return 0

    rows, problems = build(args.reallocate)
    text = render(rows)
    if args.check:
        current = OUT.read_text() if OUT.exists() else ""
        if current != text:
            print("req-allocation.csv is out of date; re-run "
                  "req_inventory.py", file=sys.stderr)
            return 1
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text)
    if not args.quiet:
        print(summary(rows))
    for p in problems:
        print("PROBLEM:", p, file=sys.stderr)
    hard = [p for p in problems if not p.startswith("orphan")]
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())
