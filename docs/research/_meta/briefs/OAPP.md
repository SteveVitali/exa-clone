# Brief: OAPP, write the spec appendices A–H (W5; effort high)

First read `docs/research/_meta/briefs/_COMMON.md` (v3). Its binding rules apply, with three exceptions:
- you write spec appendices and one generator script, not a research note;
- the note format does not apply;
- the write permission is the one in "Output" below.

Where they conflict, this brief governs.

The appendices are mostly **generated**. A script reads the sources and writes the appendix files whole and deterministically, so that they stay true as the Parts and registers change. Two appendices are **authored**: F (the Exa disclosure crosswalk) and the seed of E. **No appendix defines a REQ** (§0.3 row 8). An appendix may list REQ ids, but never in the `**REQ-… (LEVEL)**` definition form.

## Read first

1. `docs/spec_src/_plan/PLAN.md`:
   - §1 (files, tools, anchor rules);
   - the appendix table in §5;
   - §3 (sizes);
   - §6 (order: the generated appendices run last).
2. `docs/spec_src/00_front-matter.md` (Part 0), §0.1.3, §0.1.6, §0.1.9, §0.2 and §0.3.
3. The appendix stubs `docs/spec_src/90_…` to `97_…`. Their headings and anchors (`§A.1` … `§H.5`) are fixed.
4. The tools `docs/spec_src/tools/req_inventory.py` and `check_spec.py`. Reuse their parsing conventions: the definition regex, the anchor regex and the pending marker.

## What each appendix is, and where it comes from

| File | Appendix | Kind | Source | Content and form |
|---|---|---|---|---|
| `90_appendix-A_req-index.md` | A — Requirement index | generated | the **Part files** (the definitions as written), checked against `_plan/req-allocation.csv` | §A.1 how to read. §A.2: by Part, then section, one compact row per id (`id · anchor · level · stage`). The acceptance hooks stay in the definitions, and the index links to the anchor. §A.3: the withdrawn ids (REQ-A5-03, -04, -05, -11), and any reserved ids. §A.4: the alias map from `python3 docs/spec_src/tools/req_inventory.py --aliases` (cluster-local id → REQ-X2-nn). The script fails if a live allocated id is not defined in its Part (run `check_spec.py` first) |
| `91_appendix-B_decisions.md` | B — Decision register | generated, plus an authored §B.4 | `docs/research-ledger.md` §Q (the operator-decisions table) and the HD table under it; the ADR files `docs/adr/ADR-*.md` (title line, `Status`, `Date`, `Spec:` line); `59_X2` §5 (ADR index) | §B.1: every §Q row as it exists (Q-1 … Q-42; **do not assume the numbering is continuous**), with the question abridged and the decision cell verbatim. §B.2: HD-1 … HD-12. §B.3: ADR-001 … ADR-073 (number, title, status, date, the Parts its `Spec:` line names). §B.4 (authored): the synthesis rulings, that is Part 0 §0.3's rows plus every ruling the Part writers returned (the coordinator hands these to you) |
| `92_appendix-C_research-index.md` | C — Research index | generated | `docs/research/README.md` (the notes index); `docs/synthesis/README.md` and the Y files; the register files under `docs/research/registers/`; `07_A2` (the imported-claim prefixes) | §C.1: every note by row id, with title and path (repo-relative). §C.2: the syntheses. §C.3: the registers, with their id prefixes. §C.4: the imported-claim id prefixes (REQ-A2-01) |
| `93_appendix-D_glossary.md` | D — Glossary and reserved strings | generated | `docs/research/registers/glossary.md` (the only glossary; ADR-066); ADR-066 item 1 (homonyms); `61_X4` §5.4 (stage aliases); `11_B1` D2 (brand-neutral names and Exa aliases) | §D.1: the glossary, **compact** (term · qualified form or alias · owner · a one-line definition cut at about 120 characters); the register keeps the full text. §D.2: homonyms and their qualified forms. §D.3: the stage-label alias table. §D.4: reserved strings and the Exa input aliases |
| `94_appendix-E_review-dispositions.md` | E — Review dispositions | authored seed | — | §E.1: the vocabulary **`accept \| adapt \| rebut \| defer`** (a finding that needs the operator is `defer`, with the §Q row it raises) and the process (O4 adversarial review, O5 second review round (omitted from the public edition), O6 delta). §E.2: an **empty** table with the header `\| # \| Review (O4/O5/O6) \| Finding \| Anchor(s) \| Disposition \| Action and owner \| Status \|` |
| `95_appendix-F_exa-crosswalk.md` | F — Exa disclosure crosswalk (non-normative) | authored | `04_A4` (the disclosure chronology), `01_A7` (the macro-architecture), `Y1` (§2–§4, §6), `03_A3` (current contracts); the entries of the reference-product boxes once written | §F.1: how to read (labels DOCUMENTED / DISCLOSED / INFERRED / UNKNOWN, dates, as of 2026-11-29 per Q-20). §F.2: by spec Part, one row per Exa statement: label · date · source id · what Exa states (scoped to component and date) · our design (anchor) · relation (same shape / different internals / not adopted / unknown). §F.3: superseded and unknown mechanisms. Non-normative: nothing here is a requirement (Q-5, Q-14; REQ-A7-07: never assert Exa's platform choice) |
| `96_appendix-G_outline-trace.md` | G — Outline trace: superset proof | generated | `docs/OUTLINE_TRACE.md` | §G.1: OL-1 … OL-13 → the anchors that discharge each one. §G.2: the superset proof. Every OL is discharged by at least one non-pending section, or de-scoped with a reason (a de-scope is a §Q item for O7). The script checks that every cited anchor exists. Pattern forms such as `§<P>.n.12` ("item 12 of every subsystem section") are expanded over the subsystem sections or skipped, never reported as broken |
| `97_appendix-H_capacity-worksheet.md` | H — Capacity worksheet | generated | `docs/design/capacity/capacity_output.md` (**v2**, after X5), `assumptions.csv`, and `docs/design/62_X5_worksheet-v2-and-seams.md` (provenance) | §H.1: provenance (the generator, inputs, price-book version; ADR-054's regeneration rule; never edited by hand). §H.2: the headline. §H.3: the derived quantities by **line id**, in compact form (`id · quantity · unit · v0 · design point`; drop the formula column if the size needs it). These ids are what the spec cites as `H:<id>`. §H.4: sensitivity. §H.5: the assumptions as read (`id · value · unit · E-class · source`) |

## The generator

- Write `docs/spec_src/tools/gen_appendices.py`. Use the standard library only, and make it deterministic, with no timestamps.
- It writes A, B, C, D, G and H whole, starting each with the appendix heading and the fixed anchors. The first line is `<!-- generated by docs/spec_src/tools/gen_appendices.py; do not edit by hand -->`. The output does not carry `<!-- O2: pending -->`.
- It has two modes:
  - `--check` fails if a regeneration would change any file;
  - `--only A,H` limits the run to the named appendices.
- It exits non-zero:
  - if any id is undefined or misplaced (A);
  - if any anchor in the outline trace is missing (G);
  - if `capacity_output.md` is not v2 (H; detect the v2 marker that X5 adds, and otherwise fail with a clear message, so that H is never generated from v1).
- `BUILD.sh` does not call the generator. The coordinator runs `gen_appendices.py`, then `BUILD.sh`.
- Write E and F by hand. Remove their pending markers when they are done.
- Paths in every output are repo-relative (Q-37).

## Rules

- **No new facts.** The appendices index and restate the sources, and F labels every Exa statement.
- **Nothing cited that was not read.** Q-37 and Q-10 apply: no private material, no personal data, and no local absolute paths. A §Q decision cell is copied verbatim; the ledger is already scrubbed under Q-37, Q-40 and Q-42(c).
- **Size targets** (PLAN.md §3): A 45–65 KB, B 20–35, C 6–12, D 40–70, E seed ≤ 2 (grows at review), F 12–22, G 2–5, H 35–55. Compactness is a design goal. The registers keep the full text.
- **Run order.** Run after the Parts are written. If a Part is still pending, A reports its ids as pending, and you return the list.

## Output and limits

- **Write only:**
  - `docs/spec_src/90_…` to `97_…`;
  - `docs/spec_src/tools/gen_appendices.py`.
- **Never edit:** the Parts, PLAN.md, the CSV, the other tools, the notes, registers, ADRs, syntheses or the ledger.
- **Then run**, in order:
  1. `python3 docs/spec_src/tools/check_spec.py`;
  2. `python3 docs/spec_src/tools/gen_appendices.py --check`;
  3. `bash docs/spec_src/BUILD.sh`.

## Return value

Return the structured result:
- `id` = `OAPP`;
- `path` = `docs/spec_src/tools/gen_appendices.py`;
- `status`;
- a summary of at most 200 words: the sizes per appendix, the ids or anchors missing, whether H was generated from v2;
- `q_candidates`.
