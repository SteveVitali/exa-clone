# O1 plan: the generated spec in `docs/spec_src/`

- **Row:** O1 (ratify the spec skeleton and set up the generated spec; §Q Q-16). Wave W5, up to gate G3.
- **Written:** 2026-11-30T13:06:02Z (UTC). Status: ratified skeleton for the Part writers O2 (Parts I–XV) and OAPP (Appendices A–H). The public edition omits companion material that this plan also scheduled (writer O3, Part XVI; spec §0.2.1), and this record marks each omitted item.
- **Rulings applied:** Q-16 (spec_src plus a build script), Q-17 (build name `exa-clone`), Q-26 and Q-42(e) (G2 is non-blocking; draft on the recommended defaults), Q-38 (the HLD v1 frame and its row amendments), Q-39 (a)–(d), Q-41 (a)–(f), Q-42 (a)–(e), and Q-37 and Q-10 (no personal data, repo-relative paths only).
- **Read for this plan:**
  - meta-plan §4 and §7;
  - the synthesize-spec mode and the spec front-matter template;
  - decompose-spec's Phase 0;
  - `docs/OUTLINE_TRACE.md`;
  - `Y13` §4.3 and §14;
  - the syntheses' REQ indexes (`Y1` §10, `Y2` §14, `Y3`–`Y11` §10);
  - `61_X4` §5.1–§5.5;
  - the headings of `60_X3`;
  - ADR-066 and ADR-067;
  - every note's `## Spec requirements emitted` section.

This file is the writers' map. For each Part it gives the sections and anchors, the sources (the Y synthesis first), the REQ families and count, a size target, and the seams the Part must honour. `00_front-matter.md` (Part 0) is written in full. Every other file is a stub that carries its planned headings and the marker `<!-- O2: pending -->`.

---

## 1. How the spec is built

### 1.1 Files and tools

| Path | What it is | Who edits it |
|---|---|---|
| `docs/spec_src/NN_*.md` | One file per Part or appendix, assembled in lexical order (layout fixed by O1; never rename or add top-level files) | the owning writer only |
| `docs/spec_src/BUILD.sh` | Assembles the files into `docs/exa-clone-spec.md`, writes the generated-file marker and the TOC at `<!-- TOC -->` (§0.4). `--check` regenerates to a temp file and diffs. `--lint` builds, then runs the checks | nobody (O-rows run it) |
| `docs/spec_src/tools/req_inventory.py` | Extracts every REQ id from the notes and writes `_plan/req-allocation.csv`. Re-runnable: existing allocations never move, new ids (REQ-X5) are added. `--check` fails if the CSV is stale. `--aliases` prints the X2 cluster-local alias map | the coordinator (re-run after X5 lands) |
| `docs/spec_src/tools/check_spec.py` | Coverage per Part, reference-note hygiene, duplicate definitions, broken `§` anchors, stage tags, per-file sizes. `--json`, `--pending-ok`, `--homonyms`, `--part FILE`. Exits non-zero on any violation | nobody (writers run it) |
| `docs/spec_src/_plan/req-allocation.csv` | REQ id → source note → Part file → anchor → one-line summary, plus level, status, default stage, the synthesis's proposed Part, the rule applied and the source line | generated |
| `docs/spec_src/_plan/PLAN.md` | This plan | O1; the coordinator amends it |
| `docs/exa-clone-spec.md` | The generated spec | generated; never edit by hand |

### 1.2 The writer's loop (one Part per fresh context)

1. Read your brief (`docs/research/_meta/briefs/O2.md` or `OAPP.md`), this plan's section for your Part, and Part 0 (`00_front-matter.md`). Part 0 is binding on format.
2. List your REQs: `grep ',<your file>,' docs/spec_src/_plan/req-allocation.csv`, or filter the CSV on `part_file`. Fold every live id verbatim into the section given in its `anchor` column, in the format of §0.2.
3. Write only your file. Keep every planned heading and anchor. You may add deeper anchors (`§IV.3.7.1`). You may add a new section only by appending the next number at the end of your Part, and you must report it in your return so that the coordinator records it in this plan and in §B.4.
4. Remove `<!-- O2: pending -->` (and the stub's `<!-- REQs allocated here … -->` comments) when the Part is complete.
5. Run `python3 docs/spec_src/tools/check_spec.py --part <your file>` until it reports no violation for your file, then `bash docs/spec_src/BUILD.sh`.

### 1.3 Anchor rules

- Parts are `# Part <roman> — <title>`. Sections are `## §<roman>.<n> <title>`. In subsystem sections, items are `### §<roman>.<n>.<k> <title>`, k = 1…13, in the fixed order of §0.1.7.
- Appendices are `# Appendix <letter> — <title>` with sections `## §<letter>.<n>`.
- Cross-references are written `§IV.3` or `§IV.3.7` and need not be links. `check_spec.py` resolves every reference against the headings across all files. A reference may therefore point at a section another writer has not filled yet: the stub already carries the anchor.
- References to note sections keep the note id (`61_X4` §5.3). Spec anchors are Roman numerals, `0` or `A`–`H`, so the two never collide.

---

## 2. Requirement allocation

### 2.1 Rules (R1–R5 ratified at O1, R6 added in W5b; Part 0 §0.3 rows 1–4, 8–10)

- **R1, home section.** A plane REQ (families C–K) is defined in the subsystem section of the row that emitted it. In the plane Parts, section n is row n: `§IV.3` is C3, and `§X.4` is I4. Component metrics, worksheet measurements and v0 profiles go in items 11, 3 and 12 of that section. When a synthesis's REQ index also names other Parts, those Parts cite the id.
- **R2, implementer override.** If a REQ's text names a different implementing component, the REQ is defined in that component's section: REQ-D2-25 → §VIII.4; REQ-D3-26 → §VIII.5; REQ-E3-23 → §X.4; REQ-E4-18 → §VIII.5.
- **R3, frame families id by id.** Families A, B, L and X follow `Y13` §14 at Part level (B1 → I, B2 and B4 → II, B3 → III, X1 → XIII, X3 → XIV, X4 → XV, L → Part 0; the public edition withdraws family L, spec §0.2.1) and topic within the Part. X2's reconciled REQs go to the section whose component implements them (topic over cluster). The full rule table is `FAMILY_RULES` in `req_inventory.py`.
- **R4, withdrawn.** REQ-A5-03, -04, -05 and -11 are listed in §0.2 and defined nowhere.
- **R5, stability.** Re-running `req_inventory.py` keeps every existing row. It allocates only new ids, and nothing is renumbered.
  - **REQ-X5** ids (from `62_X5`, running in parallel with O1) are allocated on the first re-run after the note lands: worksheet and number REQs go to §II.8, and every other X5 REQ (X3 marks, the X3 addendum, stage labels) goes to §XV.11.
  - **REQ-X6, REQ-X7 and REQ-X8** ids (the Q-43 re-scope rows `65_X6`, `66_X7` and `67_X8`, the last omitted from the public edition under Q-51) take the homes of O4-coverage-1, listed in Part 0 §0.2, through `FAMILY_RULES` (W5b).
  - To move one id, edit its `anchor`, `part_file` and `rule` cells by hand. Write `rule = "moved by <row>: <reason>"`, and record the move in this plan's change log.
- **R6, review fold-backs.** A requirement added by an O4/O5/O6 disposition takes the next free id in `REQ-O4-<n>`, `REQ-O5-<n>` or `REQ-O6-<n>` (brief OAPPLY) and is defined in a Part file, not a note. `req_inventory.py` reads it from that definition and allocates it to that file and the nearest heading above it; its source is the review file of the finding whose disposition names the new id (for a scenario-review finding, its frozen findings extract in `docs/spec_src/_review/frozen/`).
- **R7, public edition.** The public edition omits companion material (spec §0.2.1) with no change to any build requirement. Every id in `PUBLIC_WITHDRAWN` (`req_inventory.py`) is withdrawn at its `FAMILY_RULES` home: in place where its section survives, otherwise in §0.2.1. An id whose note is omitted keeps its CSV row; its source reads "(omitted from the public edition)", or the public postings (S-001) for the live REQ-A5 ids.
- Appendices carry **no** REQ definitions (§0.3 row 8).

### 2.2 Counts

Round 1 has **1,606 ids**: 1,602 live and 4 withdrawn. Every id is allocated exactly once. **No id is unallocated.**

| Part file | Live REQs | Withdrawn | Families (count) |
|---|---|---|---|
| `00_front-matter.md` | 18 | 4 | L1 (9), A2 (5), X2 (2), A5 (1), A6 (1) |
| `01_I_charter.md` | 92 | — | B1 (64), A3 (20), A8 (6), X2 (2) |
| `02_II_requirements-capacity.md` | 46 | — | B4 (20), B2 (16), X2 (4), A2 (1), A4 (1), A5 (1), A6 (1), A7 (1), A8 (1) |
| `03_III_architecture.md` | 53 | — | B3 (36), X2 (7), A4 (4), A7 (3), A6 (2), X1 (1) |
| `04_IV_acquisition.md` | 148 | — | C3 (24), C5 (24), C6 (24), C4 (22), C1 (20), C2 (20), X2 (11), A6 (2), A5 (1) |
| `05_V_processing.md` | 78 | — | D2 (25), D3 (25), D1 (24), X2 (2), A5 (1), L1 (1) |
| `06_VI_data-platform.md` | 157 | — | E4 (29), E5 (29), E2 (27), E3 (24), X2 (23), E1 (22), A6 (2), A7 (1) |
| `07_VII_knowledge-engine.md` | 192 | — | F5 (36), F3 (35), F4 (31), F2 (30), F6 (30), F1 (24), A5 (2), X2 (2), A7 (1), A8 (1) |
| `08_VIII_indexing.md` | 136 | — | G3 (30), G5 (28), G1 (24), G4 (22), G2 (21), X2 (7), A4 (1), D2 (1), D3 (1), E4 (1) |
| `09_IX_retrieval-serving.md` | 146 | — | H5 (28), H2 (26), H3 (26), H4 (24), H1 (22), X2 (16), A4 (2), A6 (1), A7 (1) |
| `10_X_agentic-products.md` | 165 | — | I3 (34), I4 (34), I1 (32), I2 (31), I5 (26), A8 (5), A6 (2), E3 (1) |
| `11_XI_platform-shell.md` | 58 | — | J1 (32), J2 (22), A8 (4) |
| `12_XII_cross-cutting.md` | 138 | — | K1 (34), K3 (33), K2 (30), K4 (24), X2 (13), A8 (3), A4 (1) |
| `13_XIII_walkthroughs-drills.md` | 74 | — | X1c (19), X1e (13), X1 (11), X1d (11), X1a (10), X1b (10) |
| `14_XIV_technology.md` | 20 | — | X3 (20) |
| `15_XV_build-ladder.md` | 40 | — | X4 (38), A6 (1), L3 (1) |
| Part XVI | 41 | — | *(omitted from the public edition)*; spec §0.2.1 lists the ids |
| **total** | **1,602** | **4** | |

### 2.3 Stage defaults

The CSV's `stage_default` column applies `61_X4` §5.3: owner row, then tier scope (C1 → S4, C2 → S6, C3 → S7, read from the note's level parenthesis), then `spec` for document REQs (the ids listed in `SPEC_STAGE`). It is blank for frame-family REQs, whose stage depends on the component that builds them. The writer sets those stages by §XV.2's rule and states a reason for any override (REQ-X4-02). Three defaults are deliberately coarse, and the writer refines them:
- I4 (gateway REQs are S2; runtime REQs are S3);
- G5's entity-page renderer REQs (S1);
- scale-only mechanisms (S8, with the simulation at the owner's stage).

---

## 3. Size targets

**The measured floor.** The verbatim text of the 1,602 live REQs measures ≈ 440 KB in the notes (O1 measurement, per Part: I 26, II 13, III 14, IV 41, V 19, VI 47, VII 51, VIII 38, IX 42, X 44, XI 16, XII 33, XIII 24, XIV 4, XV 11, and 12 in the omitted Part XVI; Part 0 5). Stage tags and source cites add ≈ 60 KB. The planning total was therefore ≈ **1.2 MB**, the top of the brief's 0.6–1.2 MB range; it is **re-baselined at W6, Q-45(h)** to a 2,000–3,600 KB band (`72_X12` D8; Q-43(d) keeps the full spec). The Part bands and the total are **re-baselined at W7, Q-47(15)** to each Part's measured size ±25%, rounded to whole KB (the total to 2,435–4,058 KB). The public edition drops Part XVI's band and re-baselines the total to 2,139–3,566 KB (spec §0.2.1); the table below carries them. Holding it means about **8–10 KB per subsystem section** beyond its REQ text, for items 1 and 3–13 together:
- narrative ≈ 5–6 KB;
- ASCII plus Mermaid diagram ≈ 1.5 KB;
- the reference-product note (item 13) ≈ 0.5 KB.

`check_spec.py` warns, and does not fail, outside these bands. REQ text is never shortened to meet a target. A writer who cannot fit says so in the return, and O4 judges thinness against size. The 1.2 MB ceiling is raised as a candidate operator question in O1's return.

| File | Target KB (min–max) | Of which REQ text ≈ |
|---|---|---|
| `00_front-matter.md` | 35–59 (re-baselined at W7, Q-47(15)) | 5 KB |
| `01_I_charter.md` | 109–181 (re-baselined at W7, Q-47(15)) | 26 KB |
| `02_II_requirements-capacity.md` | 40–66 (re-baselined at W7, Q-47(15)) | 13 KB |
| `03_III_architecture.md` | 166–277 (re-baselined at W7, Q-47(15)) | 14 KB |
| `04_IV_acquisition.md` | 205–342 (re-baselined at W7, Q-47(15)) | 41 KB |
| `05_V_processing.md` | 104–173 (re-baselined at W7, Q-47(15)) | 19 KB |
| `06_VI_data-platform.md` | 143–238 (re-baselined at W7, Q-47(15)) | 47 KB |
| `07_VII_knowledge-engine.md` | 212–353 (re-baselined at W7, Q-47(15)) | 51 KB |
| `08_VIII_indexing.md` | 149–249 (re-baselined at W7, Q-47(15)) | 38 KB |
| `09_IX_retrieval-serving.md` | 149–248 (re-baselined at W7, Q-47(15)) | 42 KB |
| `10_X_agentic-products.md` | 157–261 (re-baselined at W7, Q-47(15)) | 44 KB |
| `11_XI_platform-shell.md` | 149–248 (re-baselined at W7, Q-47(15)) | 16 KB |
| `12_XII_cross-cutting.md` | 116–194 (re-baselined at W7, Q-47(15)) | 33 KB |
| `13_XIII_walkthroughs-drills.md` | 56–93 (re-baselined at W7, Q-47(15)) | 24 KB |
| `14_XIV_technology.md` | 42–71 (re-baselined at W7, Q-47(15)) | 4 KB |
| `15_XV_build-ladder.md` | 69–114 (re-baselined at W7, Q-47(15)) | 11 KB |
| `90_appendix-A_req-index.md` | 45–65 | — |
| `91_appendix-B_decisions.md` | 20–60 (raised in round 2, O6-coverage-fidelity-11, under the Q-45(h) rule; raised again at O7 for §Q through Q-49, under Q-47(15)) | — |
| `92_appendix-C_research-index.md` | 10–20 | — |
| `93_appendix-D_glossary.md` | 70–130 | — |
| `94_appendix-E_review-dispositions.md` | 60–222 (max raised at W7 for §E.6, under the Q-47(15) rule) | — |
| `95_appendix-F_exa-crosswalk.md` | 12–22 | — |
| `96_appendix-G_outline-trace.md` | 2–5 | — |
| `97_appendix-H_capacity-worksheet.md` | 60–130 | — |
| **total** | **2,139–3,566** (re-baselined for the public edition, which omits Part XVI: the measured total 2,852 KB ±25%; 2,435–4,058 at W7, Q-47(15), the measured total 3,247 KB ±25%; was 2,000–3,600 at W6, Q-45(h), and planning ≈ 1,200, warning band 600–1400) | ≈ 440 KB |

---

## 4. Cross-Part seams (who owns what)

Each concept is defined in exactly one place. Every other Part cites it by id or anchor and never restates its fields or numbers.

| Concept | Owner (defines) | Everyone else |
|---|---|---|
| Wire contracts: request/response fields, errors, statuses, headers, lifecycle | Part I (§I.2–§I.6), from `11_B1` and the pinned OpenAPI (S-046) | The plane Parts implement the behaviour and cite `§I.6.n`. They never re-list fields |
| Scope tiers (SC-B1-01 … 38, NG1–NG5) and non-goals | §I.8 | Every section states its tier. Stages follow §XV.2 |
| Numbers | Appendix H line ids (`H:<id>`), worksheet v2 (X5). Budgets and derivations: Part II | Every number cites `H:<id>` and its scenario. No Part recomputes a worksheet value |
| Query classes QC-01 … QC-14, facets, routing policy | §II.4 (`12_B4`) | §IX.1 implements the classifier and router and cites §II.4 |
| The contracts map: every CT row, its single owner, consumers, version and ADRs | **§III.15** (ADR-069; REQ-X2-77 … 79) | Plane Parts cite CT ids in item 4 ("produces CT-312; consumes CT-016") and never redefine a contract. A field change is an ADR |
| Invariants INV-1 … INV-203 (register v2, ADR-070) | **§III.14** | Plane sections cite INV ids in deep dives (item 7) and drills (item 9) |
| Identities (`doc_key`, `url_key`, `obs_id`, …) and the clock registry | §III.4 (`14_B3` D1–D2; ADR-008; ADR-059) | Cited, never re-derived |
| Freshness lanes (registry v2: LD1, LD2, L0–L10, LR1, …) | §III.5 (ADR-059) | Each surface and component cites its lanes; the SLIs are K2's (§XII.2) |
| Read sets, release tokens, read modes, pins | §III.6 | §IX.2 (binding) and §VIII.5 (publication) cite them |
| Publication protocols (web-index release P1–P7, observation commit P-OBS, KE snapshot promotion) | §III.7 | §VIII.5, §VI.1 and §VII.5 implement them |
| Cross-stack feeds FC-1 … FC-3 and the view shapes | §III.8 (ADR-031) | §VI.2, §VII.2 and §VIII.5 cite them |
| The removal model (suppression record, reach table, `D_max`, RM1/RM2) | §III.10 | The removal service: §XII.3. Purges and copy classes: §VI.5. Enforcement points in serving cite §III.10 |
| Effects, idempotency, fencing | §III.11 | Cited by every writer of state |
| Regions and replicas (HD-10) | §III.13 | §VIII.5 owns cross-region transport (Q-38 C2); §XII.2 owns region-loss posture (ADR-056) |
| The shared model-serving plane | **§VI.3** (E3 owns; Q-38 C5; ADR-019) | Every model user cites its class and pool |
| The entity-page renderer (CT-378) | **§VIII.5** (G5; ADR-026) | §VII.5 and §IX.5 cite it |
| The exact-repeat result cache | **§IX.2** (H2; ADR-033) | §I.3.6 states the contract |
| The citation index | **§X.4** (I4; ADR-049 §4) | §X.1–§X.3 cite it |
| The lease broker (CT-379) | **§XI.1** (J1; ADR-041) | §X.4 cites it |
| The warm tier for `product` entities (Q-39(d)) | **§VII.5** (ADR-030) | §IX.5's entity join budget cites it |
| Evaluation gate classes and activation preconditions | §XII.1 (ADR-065) | Each section's item 11 names the K1 gate it passes |
| SLIs, alerts and the drill catalogue (CT-360; drill ids `<ROW>-FD-<n>`) | §XII.2 | Each section's item 9 cites its drill ids; §XIII.8 composes them |
| Price book and cost attribution | §XII.4 (ADR-055) | §II.7 summarises; costs cite `H:` lines |
| Stack choices (products, languages) | **Part XIV only** | Parts I–XIII stay language-neutral and name roles ("a consensus store"), not products (Q-7) |
| Stages, gates, hooks, repo layout, test tiers | Part XV | Each section's item 12 cites the stage and the hook row |
| End-to-end walk REQs (X1, X1a–e) | Part XIII | Each plane section's item 12 lists the XIII REQs that exercise it |
| Exa comparisons | The reference-product notes (item 13) and Appendix F only | Never in normative text (Q-5, Q-14) |

---

## 5. Per-Part plans

Each Part entry lists:
- **Sources**, in reading order: the synthesis first, then the notes (by section), the ADRs whose `Spec:` line names the Part (`Y13` §14, extracted mechanically from ADR-001…073), and the register ids.
- **REQ families**, with counts from the CSV.
- **Size**: the KB target.
- **Seams**: the boundary rules the Part must honour.
- **Shape**: how the Part's sections are laid out.

The section tables are generated from the stubs and the CSV. "REQs" counts live ids by anchor.

**Plane Parts (IV–XII), common shape.**
- `§<P>.0` is a short overview of about 2–3 KB:
  - the plane's role in HLD v2 (`Y13` §4.1);
  - the path(s) it serves (`Y13` §4.4);
  - its boxes in the component register (`Y13` §4.3);
  - the seams to neighbouring Parts;
  - any plane-wide REQ.
- Each `§<P>.n`, n ≥ 1, is a subsystem section with the 13 items of §0.1.7, filled from:
  - the stream synthesis: §4 our position → items 1, 6, 7, 8; §5 contracts and invariants → items 4, 5, 7; §6 numbers → item 3; §7 failure modes → item 9; the dated Exa items → item 13; §9 open questions and risks → item 10 and the hedges;
  - the owning note: its decisions (D1…Dn), interfaces, data model, failure modes, evolution and REQs;
  - the ADRs that amend it, which win over the note;
  - the registers.

### Part 0 — Front matter (`00_front-matter.md`; written in full by O1)

- **Sources:**
  - meta-plan §4.1–§4.2 and §5.1;
  - ADR-066 and ADR-067;
  - `61_X4` §5.1–§5.5 and D3;
  - `11_B1` D1;
  - the build-memory spec front-matter template;
  - `Y13` §14.
- **REQs:** 18 live (L1 ×9, A2 ×5, A5 ×1, A6 ×1, X2 ×2), plus the 4 withdrawn ids listed in §0.2.
- **Size:** 25–40 KB.
- **Seams:** Part 0 is the binding format for every other Part:
  - the definition format, the stage tag and the req_id_pattern (§0.2);
  - the reference-product note form (§0.1.2);
  - the skeleton (§0.1.7);
  - the evidence labels (§0.1.3);
  - the `H:` citation form (§0.1.6).

  §0.3 records O1's synthesis rulings; later rulings go to §B.4. The `<!-- TOC -->` line in §0.4 is replaced by BUILD.sh.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§0.1` | How to read this document | section | — | — |
| `§0.1.1` | Two audiences, one artifact | sub-section | — | — |
| `§0.1.2` | Normative text and the reference-product notes | sub-section | 8 (withdrawn in the public edition) | L1 (7), A5 (1) |
| `§0.1.3` | Evidence classes and labels | sub-section | 6 | A2 (5), A6 (1) |
| `§0.1.4` | Build-stage tags | sub-section | — | — |
| `§0.1.5` | Production-hardening hooks | sub-section | — | — |
| `§0.1.6` | Numbers and worksheet line ids | sub-section | — | — |
| `§0.1.7` | The subsystem section skeleton | sub-section | 2 | L1 (2) |
| `§0.1.8` | Contracts adopted by reference, the section map and diagram conventions | sub-section | — | — |
| `§0.1.9` | Naming, the glossary and homonyms | sub-section | 2 | X2 (2) |
| `§0.2` | Requirement-ID convention | section | — | — |
| `§0.3` | Decision register summary | section | — | — |
| `§0.4` | Table of contents | section | — | — |

### Part I — Charter: product surfaces and contracts (`01_I_charter.md`)

- **Sources:**
  - `Y2` §5 (product contracts summary) and §4 (HLD v1 framing of the surfaces);
  - `Y1` §2 (what Exa is and does) and §4;
  - `11_B1`: §1 vocabulary; §3 D1–D16 (D1–D3 → §I.2; D4–D11 and D15 → §I.3; D12 → §I.4; D13 → §I.5; D14 → §I.2; D16 → §I.8); §4.1–§4.15 → §I.6.1–§I.6.15 one to one; §5 → §I.7; §6 → §I.8;
  - `03_A3` (current contracts) and `09_A8` (the SDK and OpenAPI repos);
  - the scope register (SC-B1-*).
- **ADRs:** ADR-005, 007, 018, 028, 029, 035, 037, 038, 042, 047, 072.
- **REQ families:** 92 live: B1 (64), A3 (20), A8 (6), X2 (2).
- **Size:** 45–65 KB.
- **Seams:**
  - Part I states what the API owes; the planes state how. A per-surface section gives the contract (fields, defaults, limits, statuses, errors, events) and points to the implementing sections (for example §I.6.2 Contents → §IV.6, §V.1, §IX.5).
  - Brand-neutral names with Exa aliases (Q-38; `11_B1` D2) are applied everywhere.
  - Find Similar is deprecated-compatible (C1). `/research` and `/context` are 410 (NG1).
  - Agent Monitors is C2 behind a beta token.
- **Shape:** prose and tables. No 13-item skeleton and no reference-product notes. A short "Thesis" (§I.1) frames the product for both audiences.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§I.1` | Thesis, customers and goals | section | — | — |
| `§I.2` | Contract fidelity, naming, response profiles and lifecycle | section | 11 | B1 (8), A8 (2), A3 (1) |
| `§I.3` | Cross-surface conventions | section | — | — |
| `§I.3.1` | Error model | sub-section | 5 | B1 (3), A3 (1), A8 (1) |
| `§I.3.2` | Request identity and timing | sub-section | 1 | B1 (1) |
| `§I.3.3` | Cost reporting and metering | sub-section | 3 | B1 (2), A3 (1) |
| `§I.3.4` | Admission control | sub-section | 2 | A3 (1), B1 (1) |
| `§I.3.5` | Idempotency and retries | sub-section | 3 | B1 (2), A3 (1) |
| `§I.3.6` | Determinism, release identity and the result cache | sub-section | 3 | B1 (3) |
| `§I.3.7` | Freshness semantics and clocks | sub-section | 4 | B1 (4) |
| `§I.3.8` | Lists and pagination | sub-section | 2 | B1 (2) |
| `§I.3.9` | Warnings and notices | sub-section | 3 | A3 (1), A8 (1), B1 (1) |
| `§I.3.10` | Streaming (SSE) conventions | sub-section | 2 | A8 (1), B1 (1) |
| `§I.4` | The canonical job model | section | 6 | B1 (6) |
| `§I.5` | The entity payload and entity identity | section | 3 | B1 (2), A3 (1) |
| `§I.6` | Surface contracts | section | — | — |
| `§I.6.1` | Search | sub-section | 11 | B1 (5), A3 (4), A8 (1), X2 (1) |
| `§I.6.2` | Contents | sub-section | 6 | B1 (3), A3 (2), X2 (1) |
| `§I.6.3` | Find Similar (deprecated-compatible) | sub-section | 2 | A3 (1), B1 (1) |
| `§I.6.4` | Answer | sub-section | 1 | B1 (1) |
| `§I.6.5` | Agent (research runs) | sub-section | 3 | B1 (2), A3 (1) |
| `§I.6.6` | Websets | sub-section | 3 | B1 (2), A3 (1) |
| `§I.6.7` | Monitors | sub-section | 2 | A3 (1), B1 (1) |
| `§I.6.8` | Code context | sub-section | 1 | B1 (1) |
| `§I.6.9` | Snapshot | sub-section | 2 | A3 (1), B1 (1) |
| `§I.6.10` | Vertical and Library surfacing | sub-section | 1 | B1 (1) |
| `§I.6.11` | MCP | sub-section | 1 | B1 (1) |
| `§I.6.12` | SDKs | sub-section | 2 | B1 (2) |
| `§I.6.13` | Keys, quotas and compliance profiles | sub-section | 6 | B1 (4), A3 (2) |
| `§I.6.14` | Batch and compatibility façades | sub-section | 1 | B1 (1) |
| `§I.6.15` | Agent Monitors | sub-section | 1 | B1 (1) |
| `§I.7` | Fidelity matrix | section | — | — |
| `§I.8` | Scope tiers and non-goals | section | 1 | B1 (1) |

### Part II — Requirements and capacity model (`02_II_requirements-capacity.md`)

- **Sources:**
  - `Y13` §8 (the reconciled numbers: populations, per plane, latency and freshness, cost, the v0 column);
  - `Y2` §6 (capacity summary) and §8 (query routing);
  - `13_B2`: §3 populations; §4 derivations; §5 D1–D10; §6 scenario tables; §7 sensitivity; §9 recitable numbers;
  - `12_B4`: D1–D10, the taxonomy table, the routing table, index justification, KE vs web index by class, the evaluation-slice table;
  - `55_K4` (the cost envelope only);
  - the worksheet (`docs/design/capacity/capacity_output.md`, v2 after X5) and `62_X5` once present;
  - `59_X2` §7.10 (via X5).
- **ADRs:** ADR-004, 019, 025, 030, 033, 036, 045, 054, 063, 071.
- **REQ families:** 46 live: B4 (20), B2 (16), X2 (4), A2 (1), A4 (1), A5 (1), A6 (1), A7 (1), A8 (1).
- **Size:** 28–42 KB.
- **Seams:**
  - Part II owns the budgets: the design point (Q-23), the populations (never ratioed; REQ-A7-05), the surface mix, the per-plane capacity lines, the SLO targets (server-side, quantile and measurement point stated; REQ-A4-10, REQ-B2-14) and the regeneration rule.
  - Values are cited by `H:` line id, never retyped from a note.
  - §II.4 owns the query taxonomy that §IX.1 implements.
  - §II.7 summarises cost; the model is §XII.4.
- **Shape:** prose, scenario tables and the taxonomy and routing tables. No skeleton.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§II.1` | Design point and scenarios | section | — | — |
| `§II.2` | Populations and units | section | 2 | A5 (1), A7 (1) |
| `§II.3` | Workload and surface mix | section | 1 | A8 (1) |
| `§II.4` | Query taxonomy and routing policy | section | 20 | B4 (20) |
| `§II.5` | Capacity by plane | section | 13 | B2 (11), X2 (2) |
| `§II.6` | Latency, freshness and availability targets | section | 2 | A4 (1), B2 (1) |
| `§II.7` | Cost envelope | section | 1 | B2 (1) |
| `§II.8` | The capacity worksheet (Appendix H) and its regeneration | section | 7 | B2 (3), X2 (2), A2 (1), A6 (1) |

### Part III — Architecture: planes, paths, invariants and contracts (`03_III_architecture.md`)

- **Sources:**
  - `Y13` §4 (HLD v2: §4.1 diagram, §4.2 mermaid, §4.3 component register v2, §4.4 the paths, §4.5 consistency, §4.6 the system-shape check), §5 (what changed from HLD v1, each with its ADR), §6 (the invariant set), §7 (the contract map: §7.1 ownership rule, §7.2 seams, §7.3 every contract by owner, §7.4 owners by stream);
  - `Y2` §4 and §7;
  - `14_B3`: D1–D2 → §III.4; D3 → §III.5; D4–D5 and §3 (the read-mode × surface matrix) → §III.6; D6–D8 → §III.7; D9 → §III.8; D10 → §III.9; D11 → §III.10; D12 → §III.11; D13 → §III.12; D14 → §III.13; §4 the invariant table → §III.14; §5 failure scenarios;
  - `59_X2`: §2 the master interface register; §4 the end-to-end invariant table; §7 the HLD v2 change list;
  - `01_A7` (system shape under Q-21);
  - the registers `contracts.md` (CT-001…389) and `invariants.md` (INV-1…203).
- **ADRs (37):** ADR-001, 002, 004, 006, 008, 010, 011, 015, 016, 019, 021, 022, 023, 026, 027, 028, 032, 033, 034, 037, 038, 040, 041, 044, 045, 046, 048, 049, 052, 054, 056, 059, 060, 066, 069, 070, 072.
- **REQ families:** 53 live: B3 (36), X2 (7), A4 (4), A7 (3), A6 (2), X1 (1).
- **Size:** 75–100 KB. The contracts map and the invariant register are compact tables:
  - CT: id · name · owner row · consumers · version · ADRs;
  - INV: id · statement (one line) · status · enforcing contract or mechanism · acceptance fixture.

  The full prose stays in the registers.
- **Seams:**
  - Part III defines; the plane Parts cite. §III.15 and §III.14 are the single source of truth for CT and INV ids.
  - HLD v2 is drawn once (§III.1) as ASCII and Mermaid. Each plane overview reproduces only its own box.
  - Q-21: the shape follows Exa's likely architecture (`01_A7`), and that rationale never asserts Exa's platform choice (REQ-A7-07).
- **Shape:** prose and tables. No skeleton and no reference-product notes.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§III.1` | System shape: HLD v2 | section | 4 | A7 (2), A4 (1), X2 (1) |
| `§III.2` | Component register and ownership | section | — | — |
| `§III.3` | The paths: write, read, agentic and removal | section | — | — |
| `§III.4` | Identities and clocks | section | 5 | B3 (3), A7 (1), X2 (1) |
| `§III.5` | Freshness lanes | section | 2 | A4 (1), B3 (1) |
| `§III.6` | Read sets and read modes | section | 6 | B3 (6) |
| `§III.7` | Publication: web-index releases, observation commit and KE snapshots | section | 10 | B3 (9), A6 (1) |
| `§III.8` | View shapes and cross-stack feeds | section | 5 | B3 (4), A4 (1) |
| `§III.9` | Cursors and stable pagination | section | 3 | B3 (3) |
| `§III.10` | Removal and suppression | section | 6 | B3 (5), A6 (1) |
| `§III.11` | Effects, idempotency, replay and fencing | section | 3 | B3 (3) |
| `§III.12` | Historical and bitemporal reads | section | 1 | B3 (1) |
| `§III.13` | Regions and replicas | section | 2 | A4 (1), B3 (1) |
| `§III.14` | The invariant register | section | 2 | X2 (2) |
| `§III.15` | The contracts map | section | 4 | X2 (3), X1 (1) |

### Part IV — Acquisition (`04_IV_acquisition.md`)

- **Sources:**
  - `Y3`, all ten sections;
  - `15_C1` → §IV.1, `16_C2` → §IV.2, `17_C3` → §IV.3, `18_C4` → §IV.4, `19_C5` → §IV.5, `20_C6` → §IV.6;
  - the `acquisition-storage` cluster of `59_X2`;
  - the walk files `X1a` and `X1d` for the composed view.
- **Principal contracts:** CT-077…087, CT-089…107, CT-332…339 (`Y13` §4.3).
- **ADRs:** ADR-001, 002, 003, 004, 005, 006, 007, 010, 012, 050, 067, 072, 073.
- **REQ families:** 148 live: C3 (24), C5 (24), C6 (24), C4 (22), C1 (20), C2 (20), X2 (11), A6 (2), A5 (1).
- **Size:** 70–95 KB.
- **Seams:**
  - Q-39(a): robots precedence is never more permissive than `*` (ADR-003; K3 owns `major_engine_tokens`).
  - HD-11: background-crawl and user-fetch identities are separate, with shared admission accounting.
  - Live-fetch semantics and the write-back predicate (ADR-005, ADR-002).
  - Render accounting (ADR-004); the frontier class plan (ADR-006).
  - Observations commit through §III.7's P-OBS into §VI.1.
  - The Contents contract is §I.6.2. The demand feed is k-gated aggregates only (ZDR excluded).
  - REQ-A5-08's crawl floor (≥ 10⁸ pages a day) lives in §IV.0, and the design point is `H:` lines.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§IV.0` | Overview: the acquisition plane | section | 1 | A5 (1) |
| `§IV.1` | Discovery and the frontier | subsystem (13 items) | 21 | C1 (20), X2 (1) |
| `§IV.2` | Scheduling and refresh | subsystem (13 items) | 23 | C2 (20), X2 (3) |
| `§IV.3` | Politeness and crawler identity | subsystem (13 items) | 27 | C3 (24), X2 (2), A6 (1) |
| `§IV.4` | Fetch fleet | subsystem (13 items) | 25 | C4 (22), X2 (2), A6 (1) |
| `§IV.5` | Rendering | subsystem (13 items) | 24 | C5 (24) |
| `§IV.6` | On-demand (live) fetch | subsystem (13 items) | 27 | C6 (24), X2 (3) |

### Part V — Document processing (`05_V_processing.md`)

- **Sources:**
  - `Y4`, all ten sections;
  - `21_D1` → §V.1, `22_D2` → §V.2, `23_D3` → §V.3.
- **ADRs:** ADR-008, 009, 012, 031, 037, 039, 060.
- **REQ families:** 78 live: D2 (25), D3 (25), D1 (24), X2 (2), A5 (1), L1 (1).
- **Size:** 35–48 KB.
- **Seams:**
  - One D1-owned `ChangeClass@v` (REQ-X2-16; ADR-009).
  - Selection verdicts and tier exclusivity (INV-17) feed §VIII.5. The release manifest's selection field is defined in §VIII.5 (REQ-D3-26).
  - The four-decision dedup decomposition (REQ-L1-14) shapes §V.3's deep dives.
  - Near-duplicate state sizes are cited by `H:` line.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§V.0` | Overview: the processing plane | section | — | — |
| `§V.1` | Content extraction | subsystem (13 items) | 25 | D1 (24), X2 (1) |
| `§V.2` | Metadata and classification | subsystem (13 items) | 25 | D2 (25) |
| `§V.3` | Quality, deduplication and corpus selection | subsystem (13 items) | 28 | D3 (25), A5 (1), L1 (1), X2 (1) |

### Part VI — Data platform and incremental computation (`06_VI_data-platform.md`)

- **Sources:**
  - `Y5`, all ten sections;
  - `24_E1` → §VI.1, `25_E2` → §VI.2, `26_E3` → §VI.3, `27_E4` → §VI.4, `28_E5` → §VI.5;
  - the `model-migration` and `dataflow-index-publication` clusters of `59_X2`;
  - walk `X1e`.
- **Principal contracts:** CT-016, CT-141…148, CT-307 (model plane); CT-068, CT-109…118, CT-120, CT-121, CT-133…140, CT-149…165 (substrate); CT-017, CT-021, CT-074, CT-129…132 (storage).
- **ADRs:** ADR-001, 007, 009, 010, 011, 016, 017, 019, 020, 031, 036, 037, 049, 053, 073.
- **REQ families:** 157 live: E4 (29), E5 (29), E2 (27), E3 (24), X2 (23), E1 (22), A6 (2), A7 (1).
- **Size:** 70–92 KB.
- **Seams:**
  - HD-2: table-centric truth, one engine for streaming appends and backfills, and queues that carry pointers only.
  - §VI.3 owns the shared model-serving plane for both paths (Q-38 C5): one class register, origin × stage, and the protection order.
  - §VI.5 owns migrations (Rule T, ramps, bake, rollback) and removal purges with the copy-class registry. The removal decision itself is §III.10 and §XII.3.
  - Model training is out of scope (HD-9).

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§VI.0` | Overview: the shared substrate | section | — | — |
| `§VI.1` | Corpus storage, the observation layer and the version index | subsystem (13 items) | 26 | E1 (22), X2 (4) |
| `§VI.2` | Derived-column dataflow | subsystem (13 items) | 33 | E2 (27), X2 (3), A6 (2), A7 (1) |
| `§VI.3` | Batch GPU and the shared model-serving plane | subsystem (13 items) | 26 | E3 (24), X2 (2) |
| `§VI.4` | Change propagation and the fresh lane | subsystem (13 items) | 32 | E4 (29), X2 (3) |
| `§VI.5` | Backfill, migration and removal purges | subsystem (13 items) | 40 | E5 (29), X2 (11) |

### Part VII — Knowledge Engine (`07_VII_knowledge-engine.md`)

- **Sources:**
  - `Y6`, all ten sections;
  - `29_F1` → §VII.1, `30_F2` → §VII.2, `31_F3` → §VII.3, `32_F4` → §VII.4, `33_F5` → §VII.5, `34_F6` → §VII.6;
  - the `ke-internal` and `ke-boundary` clusters of `59_X2` (they amend existing REQs and emit none);
  - walk `X1b`.
- **Principal contracts:** CT-166…200, CT-211…217 (construction); CT-039, CT-040, CT-067, CT-069, CT-070, CT-072, CT-201…210, CT-321…324 (query engine).
- **ADRs:** ADR-017, 018, 021, 022, 023, 024, 025, 026, 027, 028, 029, 030, 031, 050, 051, 053, 060, 063.
- **REQ families:** 192 live: F5 (36), F3 (35), F4 (31), F2 (30), F6 (30), F1 (24), A5 (2), X2 (2), A7 (1), A8 (1).
- **Size:** 80–105 KB.
- **Seams:**
  - HD-1 and HD-6: a separate KE stack fed by feed contracts.
  - Q-13: company, person and place at full depth; publication and a generic schema; others as worked examples.
  - Q-22: target state.
  - Q-39(d): `product` stays out of the hot set and is served from the warm tier (§VII.5).
  - The KE public surface follows the Agent Monitors shape at C2 (Q-38).
  - Entity pages are rendered by §VIII.5 (CT-378).
  - REQ-A5-07 (construction-wide) lives in §VII.0.
  - The reference-product notes on KE internals stay at INFERRED or UNKNOWN (§0.1.2).

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§VII.0` | Overview: the Knowledge Engine stack | section | 1 | A5 (1) |
| `§VII.1` | Knowledge representation | subsystem (13 items) | 24 | F1 (24) |
| `§VII.2` | Claim extraction and vendor ingest | subsystem (13 items) | 30 | F2 (30) |
| `§VII.3` | Entity resolution | subsystem (13 items) | 35 | F3 (35) |
| `§VII.4` | Truth discovery | subsystem (13 items) | 32 | F4 (31), X2 (1) |
| `§VII.5` | KE serving and query planning | subsystem (13 items) | 40 | F5 (36), A5 (1), A7 (1), A8 (1), X2 (1) |
| `§VII.6` | Knowledge quality evaluation | subsystem (13 items) | 30 | F6 (30) |

### Part VIII — Indexing (`08_VIII_indexing.md`)

- **Sources:**
  - `Y7`, all ten sections;
  - `35_G1` → §VIII.1, `36_G2` → §VIII.2, `37_G3` → §VIII.3, `38_G4` → §VIII.4, `39_G5` → §VIII.5;
  - the `dataflow-index-publication` cluster;
  - walks `X1a` and `X1e`.
- **Principal contracts:** CT-066, CT-023, CT-075, CT-122…128, CT-268, CT-297…299, CT-301…306, CT-309…313, CT-315, CT-317…320, CT-325…331, CT-356, CT-378.
- **ADRs:** ADR-008, 011, 013, 014, 015, 016, 020, 026, 034, 039, 049, 060, 065, 071.
- **REQ families:** 136 live: G3 (30), G5 (28), G1 (24), G4 (22), G2 (21), X2 (7), A4 (1), D2 (1), D3 (1), E4 (1).
- **Size:** 62–82 KB.
- **Seams:**
  - HD-12: value tiers, with T2 postings on NVMe (Q-38).
  - Q-39(c): the T2 dense recall floor is 0.90 (REQ-X2-26).
  - §VIII.5 owns the release manifest, the registry, the fenced CAS, the entity-page renderer (ADR-026), required and optional views, and cross-region transport (Q-38 C2).
  - Shards hold no term-statistics table (REQ-X2-25).
  - Engines are specified at contract level (HD-4); the build-vs-buy choice is Part XIV.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§VIII.0` | Overview: the web-index build and publication stack | section | — | — |
| `§VIII.1` | Lexical index | subsystem (13 items) | 25 | G1 (24), X2 (1) |
| `§VIII.2` | Embeddings | subsystem (13 items) | 22 | G2 (21), X2 (1) |
| `§VIII.3` | Vector index | subsystem (13 items) | 31 | G3 (30), X2 (1) |
| `§VIII.4` | Filter and specialised indexes | subsystem (13 items) | 23 | G4 (22), D2 (1) |
| `§VIII.5` | Build, shard, tier and publication (with the entity-page renderer) | subsystem (13 items) | 35 | G5 (28), X2 (4), A4 (1), D3 (1), E4 (1) |

### Part IX — Retrieval, ranking and serving (`09_IX_retrieval-serving.md`)

- **Sources:**
  - `Y8`, all ten sections;
  - `40_H1` → §IX.1, `41_H2` → §IX.2, `42_H3` → §IX.3, `43_H4` → §IX.4, `44_H5` → §IX.5;
  - the `serving-runtime` cluster;
  - walk `X1a`.
- **Principal contracts:** CT-061, CT-062, CT-218, CT-219, CT-281, CT-286, CT-316 (router); CT-027, CT-029, CT-038, CT-059, CT-065, CT-018, CT-221…226, CT-300 (runtime); CT-030, CT-227…231 (fusion); CT-232…237 (rerank); CT-088, CT-238…245 (hydration).
- **ADRs:** ADR-013, 016, 018, 027, 029, 030, 032, 033, 034, 035, 036, 037, 038, 039, 049, 050, 060, 064, 065, 073.
- **REQ families:** 146 live: H5 (28), H2 (26), H3 (26), H4 (24), H1 (22), X2 (16), A4 (2), A6 (1), A7 (1).
- **Size:** 65–85 KB.
- **Seams:**
  - HD-3 and HD-5: hybrid generation, then fusion, then a multi-stage rerank on a typed request-DAG runtime.
  - The read path order (REQ-X2-45) and the one `Fuse` order (ADR-035).
  - §IX.2 owns the result cache and the deep loops `Expand` (ADR-032; stage S2).
  - ContextPack (§IX.5) is the only page-content input to the agentic products.
  - The routing policy is §II.4. The Search contract is §I.6.1.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§IX.0` | Overview: the read path | section | — | — |
| `§IX.1` | Query understanding and routing | subsystem (13 items) | 24 | H1 (22), X2 (2) |
| `§IX.2` | Request runtime, latency and the result cache | subsystem (13 items) | 33 | H2 (26), X2 (6), A6 (1) |
| `§IX.3` | Hybrid candidate generation and fusion | subsystem (13 items) | 29 | H3 (26), X2 (2), A7 (1) |
| `§IX.4` | Ranking and reranking | subsystem (13 items) | 28 | H4 (24), X2 (3), A4 (1) |
| `§IX.5` | Passages, highlights and ContextPack | subsystem (13 items) | 32 | H5 (28), X2 (3), A4 (1) |

### Part X — Agentic products (`10_X_agentic-products.md`)

- **Sources:**
  - `Y9`, all ten sections;
  - `46_I1` → §X.1, `47_I2` → §X.2, `48_I3` → §X.3, `45_I4` → §X.4, `49_I5` → §X.5;
  - the `agentic-shell` cluster;
  - walk `X1c`.
- **Principal contracts:** CT-003, CT-006, CT-008…010, CT-025, CT-028, CT-031, CT-033…037, CT-246…267, CT-269, CT-278…280, CT-282…285 (products); CT-007, CT-011, CT-032, CT-045, CT-047, CT-054, CT-056, CT-060, CT-270…277, CT-376 (runtime and gateway).
- **ADRs:** ADR-015, 027, 028, 032, 033, 039, 043, 044, 045, 046, 047, 049, 050, 051, 053, 055, 058, 061, 065, 071.
- **REQ families:** 165 live: I3 (34), I4 (34), I1 (32), I2 (31), I5 (26), A8 (5), A6 (2), E3 (1).
- **Size:** 68–88 KB.
- **Seams:**
  - HD-7: a durable workflow runtime isolated from serving, behind an LLM gateway.
  - HD-8: write-back is an extension tier, labelled "no Exa evidence".
  - One collection engine and one verdict vocabulary (ADR-046). Websets money (ADR-043). Cancellation (ADR-044).
  - §X.4 owns the job store, the step protocol, the ledgers, the citation index and the LLM gateway, including external-route eligibility (REQ-E3-23).
  - The job model contract is §I.4.
  - Section order follows the row numbers: §X.4 (I4) is the runtime the others build on, so its overview sits in §X.0.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§X.0` | Overview: the agentic path | section | — | — |
| `§X.1` | Answer | subsystem (13 items) | 32 | I1 (32) |
| `§X.2` | Deep research agent | subsystem (13 items) | 31 | I2 (31) |
| `§X.3` | Websets and Monitors | subsystem (13 items) | 36 | I3 (34), A6 (1), A8 (1) |
| `§X.4` | Durable job runtime and LLM gateway | subsystem (13 items) | 40 | I4 (34), A8 (4), A6 (1), E3 (1) |
| `§X.5` | Code context | subsystem (13 items) | 26 | I5 (26) |

### Part XI — Platform shell, thin (`11_XI_platform-shell.md`)

- **Sources:**
  - `Y10`, all ten sections;
  - `50_J1` → §XI.1, `51_J2` → §XI.2.
- **Principal contracts:** CT-041…044, CT-049, CT-055, CT-058, CT-287…289, CT-295, CT-379 (J1); CT-046, CT-050…052, CT-290…294, CT-296 (J2).
- **ADRs:** ADR-002, 040, 041, 042, 043, 064.
- **REQ families:** 58 live: J1 (32), J2 (22), A8 (4).
- **Size:** 25–36 KB.
- **Seams:**
  - Q-4: kept thin, with no dashboard, billing system or team management beyond keys (NG3).
  - Q-39(b): the key lifecycle `active → exposed → revoked → deleted` (ADR-040).
  - Edge order S0 → S0a → … → S11 and one context CT-290 ⊂ CT-287 (ADR-041). The gateway's "S0…S11" are edge-stage labels, not build stages: qualify them as "edge stage" in normative text (§0.1.9).
  - The wire conventions are §I.3.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§XI.0` | Overview: the shell, kept thin (Q-4) | section | — | — |
| `§XI.1` | Gateway, authentication and metering | subsystem (13 items) | 33 | J1 (32), A8 (1) |
| `§XI.2` | Developer surfaces and tenancy | subsystem (13 items) | 25 | J2 (22), A8 (3) |

### Part XII — Cross-cutting (`12_XII_cross-cutting.md`)

- **Sources:**
  - `Y11`, all ten sections;
  - `52_K1` → §XII.1 (with `34_F6`'s seam);
  - `53_K2` → §XII.2;
  - `54_K3` → §XII.3 (the removal service: CT-071, CT-361…371, CT-377);
  - `55_K4` → §XII.4;
  - the `removal-compliance` and `frame-capacity-cost` clusters;
  - walk `X1d`.
- **Principal contracts:** CT-308, CT-314, CT-340…350 (evaluation); CT-351…355, CT-357…360 (observability); CT-372…375 (cost).
- **ADRs (28):** ADR-003, 014, 017, 020, 024, 036, 038, 040, 043, 044, 047, 048, 049, 050, 051, 052, 053, 055, 056, 057, 058, 059, 060, 061, 062, 063, 064, 065.
- **REQ families:** 138 live: K1 (34), K3 (33), K2 (30), K4 (24), X2 (13), A8 (3), A4 (1).
- **Size:** 52–70 KB.
- **Seams:**
  - The four sections are subsystems: 13 items each, item 13 included (§0.3 row 5).
  - Q-31: the quality gap versus trained models is a tracked risk.
  - Q-41(f) and Q-42(e): working defaults stand, as ADRs.
  - The comparison adapter runs only under an operator grant (ADR-062).
  - Opt-in evaluation logs (ADR-064). Region-loss posture (ADR-056).
  - §XII.3 owns the removal service and its quorum (ADR-048). Reach into derived copies (ADR-049) is shared with §VI.5.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§XII.0` | Overview: the cross-cutting planes | section | — | — |
| `§XII.1` | Evaluation science and the evaluation plane | subsystem (13 items) | 42 | K1 (34), X2 (4), A8 (3), A4 (1) |
| `§XII.2` | Observability and reliability | subsystem (13 items) | 33 | K2 (30), X2 (3) |
| `§XII.3` | Security, legal and compliance, and the removal service | subsystem (13 items) | 38 | K3 (33), X2 (5) |
| `§XII.4` | Cost model | subsystem (13 items) | 25 | K4 (24), X2 (1) |

### Part XIII — End-to-end walkthroughs and failure drills (`13_XIII_walkthroughs-drills.md`)

- **Sources:**
  - `58_X1`: §0 method; §1.1–§1.5 → §XIII.1–§XIII.5; §2 → §XIII.6; §3 the gap log → §XIII.6; §4 → §XIII.7;
  - the five walk files (each walk's hop table and its REQs);
  - `Y13` §11 (whole-system failure modes and drills) → §XIII.8;
  - `53_K2`'s drill programme (CT-360) → §XIII.8.
- **ADRs:** ADR-059, 073, and the ADRs each walk's gaps resolved (`59_X2` §3).
- **REQ families:** 74 live: X1c (19), X1e (13), X1 (11), X1d (11), X1a (10), X1b (10).
- **Size:** 35–48 KB.
- **Seams:**
  - Each walk is a golden end-to-end test at the stages REQ-X4-24 gives:
    - (a) S0 through Search, then S2;
    - (b) S1, then S2;
    - (c) S3;
    - (d) S0, S1, then S3;
    - (e1) MG-C0;
    - (e2) S5.
  - A walk is told hop by hop against HLD v2, citing CT, INV and lane ids, with each hop linking to the plane section that implements it.
  - Walk REQs that a later id subsumes say so (§0.2).
  - Drill ids are global (`<ROW>-FD-<n>`; REQ-X2-71).
- **Shape:** prose and hop tables. No skeleton and no reference-product notes.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§XIII.0` | How the walkthroughs work | section | 1 | X1 (1) |
| `§XIII.1` | Walk (a): one URL from discovery to a cited search result | section | 10 | X1a (10) |
| `§XIII.2` | Walk (b): one entity from a vendor row and a web page to an entity answer | section | 10 | X1b (10) |
| `§XIII.3` | Walk (c): one Websets job with cancellation | section | 19 | X1c (19) |
| `§XIII.4` | Walk (d): one correction and one takedown | section | 11 | X1d (11) |
| `§XIII.5` | Walk (e): one embedding-model migration under live traffic | section | 13 | X1e (13) |
| `§XIII.6` | What only the composition shows: cross-walk findings and dispositions | section | 10 | X1 (10) |
| `§XIII.7` | Invariants exercised per walkthrough | section | — | — |
| `§XIII.8` | The whole-system failure-drill catalogue | section | — | — |

### Part XIV — Technology selection and build-vs-buy (`14_XIV_technology.md`)

- **Sources:**
  - `Y13` §9.1 and §9.3;
  - `60_X3`: §0 requirements and criteria; §1 numbers; §5.1 the rule; §5.2 the component matrix; §6 DD1–DD3; §7 D1–D16 (D1–D2 → §XIV.1; D3 and D16 → §XIV.2; D4 and §5.2 → §XIV.3; D5–D6 → §XIV.4; D7–D8 → §XIV.5; D9–D10 → §XIV.6; D11 → §XIV.7; D12 → §XIV.8; D13–D14 → §XIV.9; D15 → §XIV.10); §4 → §XIV.11; §8–§11;
  - `62_X5`'s X3 addendum once present;
  - `Y13` §10 (G2 items H).
- **ADRs:** none (X3's D1–D16 are its decisions; G2 rules them).
- **REQ families:** 20 live: X3 (20).
- **Size:** 15–25 KB.
- **Seams:**
  - This is the only Part that names products and languages (Q-7 ruled through X3).
  - Drafted on the recommended defaults (Q-26, Q-42(e)), with each choice marked "recommended; G2 ratifies". An overruling re-drafts this Part only.
  - Every bought component has an adapter, a fake and a conformance suite (REQ-X3-04).
- **Shape:** prose and the component matrix (recommendation · runner-up · switch). No reference-product notes.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§XIV.1` | Selection method, licence and maintenance gates | section | 4 | X3 (4) |
| `§XIV.2` | Language portfolio | section | 3 | X3 (3) |
| `§XIV.3` | Build the engines, buy the commodities: the component matrix | section | 2 | X3 (2) |
| `§XIV.4` | Table substrate and derivation execution | section | 2 | X3 (2) |
| `§XIV.5` | Coordination, ledgers and the crawl-state store | section | 2 | X3 (2) |
| `§XIV.6` | Index and Knowledge Engine engines | section | 1 | X3 (1) |
| `§XIV.7` | The model plane | section | 1 | X3 (1) |
| `§XIV.8` | Agentic runtime and LLM gateway | section | 1 | X3 (1) |
| `§XIV.9` | Acquisition, processing, platform and cross-cutting technologies | section | 2 | X3 (2) |
| `§XIV.10` | The prototype path for the reference build | section | 1 | X3 (1) |
| `§XIV.11` | The stack register | section | 1 | X3 (1) |

### Part XV — Build ladder, repository and testing strategy (`15_XV_build-ladder.md`)

- **Sources:**
  - `Y13` §9.2–§9.3;
  - `61_X4`: §5.1–§5.2 and D1, D11 → §XV.1; §5.3–§5.4 and D2 → §XV.2; §5.5 and D3 → §XV.3; §5.6 and D4 → §XV.4; §5.7 and D5 → §XV.5; §5.8 → §XV.6; §5.9 and D7–D8 → §XV.7; §5.10 and D6, D9 → §XV.8; §5.11 and D10 → §XV.9; §5.12 and D12 → §XV.10; §1 requirements; §8–§10;
  - `62_X5` (the X3-mark resolution table, the stage-label map) → §XV.11;
  - `Y13` §10 (G2 items I).
- **ADRs:** none (X4's D1–D12; G2 rules them).
- **REQ families:** 40 live: X4 (38), A6 (1), L3 (1).
- **Size:** 25–38 KB.
- **Seams:**
  - This is the `decompose-spec` handle. The stage registry (CT-X4-1), the gates (MG-*) and prerequisites (HP-*), and the hook register (CT-X4-9) are the inputs `decompose-spec` partitions against.
  - Q-15 is settled by `61_X4` D8: both an open-crawl sample and a bounded live polite crawl, the latter behind MG-LIVE.
  - Round 3 (S8, S9) consists of skeleton tickets until MG-PROD.
- **Shape:** prose, the ladder diagram, stage cards and the hook table. No reference-product notes.

| Anchor | Section | Kind | REQs | REQ families |
|---|---|---|---|---|
| `§XV.1` | The ladder: stages, gates and prerequisites | section | 6 | X4 (6) |
| `§XV.2` | Core and extension tiers, and the REQ stage-tag rule | section | 2 | X4 (2) |
| `§XV.3` | Production-hardening hooks | section | 1 | X4 (1) |
| `§XV.4` | Repository layout and dependency rules | section | 4 | X4 (4) |
| `§XV.5` | The test pyramid and deterministic simulation | section | 4 | X4 (4) |
| `§XV.6` | The invariant harness | section | 2 | A6 (1), X4 (1) |
| `§XV.7` | Golden corpora and the S0 corpus | section | 4 | X4 (4) |
| `§XV.8` | The evaluation harness as a CI gate | section | 10 | X4 (10) |
| `§XV.9` | The local development environment | section | 3 | X4 (3) |
| `§XV.10` | Shaping for decompose-spec | section | 4 | X4 (3), L3 (1) |
| `§XV.11` | Seams resolved after convergence (X5) | section | — | — |

### Part XVI

*(omitted from the public edition)* The public edition withdraws its 41 REQ ids (spec §0.2.1).

### Appendices A–H (writer OAPP; `docs/research/_meta/briefs/OAPP.md`)

| File | Content | Produced by | Size |
|---|---|---|---|
| `90_appendix-A_req-index.md` | id → anchor · level · stage, by Part and section (compact; acceptance hooks stay in the definitions); withdrawn ids; the X2 alias map (`req_inventory.py --aliases`) | script, from the Parts and the CSV | 45–65 KB |
| `91_appendix-B_decisions.md` | §Q (Q-1…Q-42, abridged with the decision verbatim), HD-1…HD-12, the ADR index (`59_X2` §5 titles, status, the Parts each names), and synthesis rulings (§0.3 plus the writers' rulings) | script plus an authored §B.4 | 20–60 KB |
| `92_appendix-C_research-index.md` | Every note by row id, from `docs/research/README.md`; the syntheses; the registers; the imported-claim prefixes | script | 10–20 KB |
| `93_appendix-D_glossary.md` | The glossary register (compact: term · qualified form · owner · one-line definition); the homonyms (ADR-066); the stage aliases (`61_X4` §5.4); reserved strings and Exa aliases | script | 70–130 KB |
| `94_appendix-E_review-dispositions.md` | Seeded empty: `accept \| adapt \| rebut \| defer`; O4 and O5 fill it | authored (seed) | 60–160 KB |
| `95_appendix-F_exa-crosswalk.md` | Exa disclosure → our design, evidence-labelled and dated, by Part (from `04_A4`, `01_A7` and `Y1`); non-normative | authored | 12–22 KB |
| `96_appendix-G_outline-trace.md` | OL-1…OL-13 → spec anchors, and the superset proof | script, from `docs/OUTLINE_TRACE.md` | 2–5 KB |
| `97_appendix-H_capacity-worksheet.md` | Worksheet v2 by line id (headline, derived quantities, sensitivity, assumptions), with provenance and the regeneration rule (ADR-054) | script, from `docs/design/capacity/` | 60–130 KB |

Planned sections:

**Appendix A — Requirement index** (`90_appendix-A_req-index.md`)

- `§A.1` How to read the index
- `§A.2` Requirements by Part and section
- `§A.3` Withdrawn and reserved ids
- `§A.4` Alias map (cluster-local ids)

**Appendix B — Decision register** (`91_appendix-B_decisions.md`)

- `§B.1` Operator decisions (§Q)
- `§B.2` HLD decision points (HD-1…HD-12)
- `§B.3` Architecture decision records (ADR-001…ADR-073)
- `§B.4` Synthesis rulings

**Appendix C — Research index** (`92_appendix-C_research-index.md`)

- `§C.1` Research and design notes
- `§C.2` Syntheses
- `§C.3` Registers
- `§C.4` Imported-claim identifiers

**Appendix D — Glossary and reserved strings** (`93_appendix-D_glossary.md`)

- `§D.1` Glossary
- `§D.2` Homonyms and their qualified forms
- `§D.3` Stage-label aliases
- `§D.4` Reserved strings and Exa aliases

**Appendix E — Review dispositions** (`94_appendix-E_review-dispositions.md`)

- `§E.1` Vocabulary and process
- `§E.2` Dispositions

**Appendix F — Exa disclosure crosswalk (non-normative)** (`95_appendix-F_exa-crosswalk.md`)

- `§F.1` How to read the crosswalk
- `§F.2` Crosswalk by spec Part
- `§F.3` Superseded and unknown mechanisms

**Appendix G — Outline trace: superset proof** (`96_appendix-G_outline-trace.md`)

- `§G.1` Brief obligations to spec anchors
- `§G.2` Superset proof

**Appendix H — Capacity worksheet** (`97_appendix-H_capacity-worksheet.md`)

- `§H.1` Provenance and the regeneration rule
- `§H.2` Headline (design point)
- `§H.3` Derived quantities by line id
- `§H.4` Sensitivity
- `§H.5` Assumptions as read

---

## 6. Writer order and parallelism

- **Every Part can be written in parallel.** All anchors exist, the REQ allocation is fixed, and each writer edits one file.
- **Recommended waves**, to reduce rework:
  1. **O2-a:** Parts I, II and III. They are the frame that the others cite. Part III's CT and INV tables are the most-cited content.
  2. **O2-b:** Parts IV–XII, one Part per context.
  3. **O2-c:** Parts XIII, XIV and XV.
  4. **O3:** *(omitted from the public edition)*
  5. **OAPP:** the generated appendices, last, because they are generated from the finished Parts. Appendices E and F can be written at any time.
- **X5 dependency (Q-42(d)).** Numbers are cited from worksheet v2.
  - If `62_X5` has not landed when a writer starts, the writer cites `H:` line ids with the current `capacity_output.md` values, tags each such number `(v1)`, and lists them in the return. The coordinator re-checks them after X5.
  - After X5 lands, the coordinator re-runs `req_inventory.py`. This allocates the REQ-X5 ids to §II.8 and §XV.11; the Part II and Part XV writers fold them.
- **G2 (non-blocking).** Parts XIV and XV carry "recommended; G2 ratifies" markers. An overruling re-drafts only those two Parts.
- **Close of W5 drafting.** All of the following hold:
  - `check_spec.py` (strict, without `--pending-ok`) exits 0;
  - `BUILD.sh --check` passes;
  - `req_inventory.py --check` passes.

  Then O4 and O5 review.

---

## 7. Outline-trace discharge plan (`docs/OUTLINE_TRACE.md`)

| OL | Obligation | Planned anchors |
|---|---|---|
| OL-1 | Comprehensive, production-grade, agent-ready canonical design + implementation spec (K1) | Parts I–XV as a whole; §0.1; §III.1 (HLD v2); §III.15 (contracts map) |
| OL-2 | Covers crawl (K1) | Part IV: §IV.0–§IV.6 |
| OL-3 | Covers ingestion (K1) | Part V: §V.1–§V.3; Part VI: §VI.1–§VI.5; §VII.2 |
| OL-4 | Covers indexing (K1) | Part VIII: §VIII.1–§VIII.5 |
| OL-5 | Covers hybrid search & retrieval (K1) | Part IX: §IX.1–§IX.5; §VIII.3; §VIII.4; §II.4 |
| OL-6 | Covers research agents (K1) | Part X: §X.1–§X.5 |
| OL-7 | The "etc.": knowledge representation (K11) and the rest of the product surface | Part VII: §VII.1–§VII.6; Part I: §I.6.1–§I.6.15; Part XI: §XI.1–§XI.2 |
| OL-8 | Consumable by the agent-skills pipeline: decomposable, REQ ids, ACs, build ladder (K2) | §0.1.4; §0.2; every §<P>.n.12; Part XV: §XV.1–§XV.10; Appendix A |
| OL-9 | Own hand-curated research & synthesis store (K9) | Appendix C: §C.1–§C.4 |
| OL-10 | Agreed high-level design before deep research (K5) | §III.1 (HLD v2 and its v1 → v2 delta); Appendix B §B.1–§B.2 (G0/G1 rulings) |
| OL-11 | *(omitted from the public edition)* | — |
| OL-12 | *(omitted from the public edition)* | — |
| OL-13 | Expandable into a production-build-ready spec by later passes (Q-2) | §0.1.5; §XV.3; every §<P>.n.12 |

---

## 8. Open items and candidate operator questions

- **Size ceiling (q-candidate).** The verbatim REQ text alone measures ≈ 0.44 MB. A 1.2 MB spec therefore leaves ≈ 8–10 KB per subsystem section for the twelve skeleton items beyond the REQ text.
  - *Recommendation:* keep ≈ 1.2 MB as the planning target, warn only (not fail), and let O4 judge thinness.
  - *Alternative:* accept up to ≈ 1.5 MB.
- **REQ-X5 allocation.** This waits for `62_X5`. The rule is fixed (§2.1 R5); the coordinator re-runs the inventory.
- *(omitted from the public edition)*
- **Discrepancies recorded, not edited:**
  - `Y1` §10 lists REQ-A5-05 as live, and `Y13` §14 counts three withdrawn ids. The note and ADR-067 govern (§0.3 row 3).
  - `Y2` §14's per-REQ Parts for B-families are superseded by `Y13` §14 (§0.3 row 2).
- **Homonym lint.** `check_spec.py --homonyms` is warning-only. Verbatim REQ text from the notes predates ADR-066, so bare homonyms inside folded REQs are expected. O4 decides whether any needs a qualified-form note beside the definition, not a text change.

## Change log

- 2026-11-30T13:06:02Z: O1. Skeleton ratified; 1,606 REQ ids allocated (1,602 live, 4 withdrawn); tools, stubs, Part 0, briefs O2 and OAPP and the OUTLINE_TRACE plan written.
