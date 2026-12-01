# 07_A2 — Claim triage of the prior research corpus

**Stream:** A
**Ledger rows covered:** A2
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:** 01_A7, 02_A1, 03_A3, 04_A4, 05_A5 *(omitted from the public edition)*; `registers/claims.md` (CL-001…CL-015), `registers/conflicts.md`
**Confidence overall:** high for coverage and mapping. Every prior C/D/Q id and every in-scope claim-bearing record in the other prior stores is in the table, and the mapping to superseding findings was checked against the notes' own re-verification tables and register deltas. Medium for the load-bearing and priority calls, which are judgements made against the meta-plan's wave plan.

> **Triage only.** No source was re-fetched in this row and no claim is promoted here. "SUPERSEDED-BY" points at a finding that an earlier row of this program re-fetched. Every other row stays `LEAD`. All inputs were local reads of the prior private research corpus (not redistributed) and of this program's notes under `docs/research/`, made between 2026-11-29T20:22Z and 20:40Z. No paid calls were made (spend $0).

## Summary

- **200 distinct claims** were normalised from **262 origin ids** across nine prior stores (F1). 187 rows carry deep-research ids (all 205 C/D/Q ids, each placed exactly once; `Q35` is split between the 2T-URL and the 100B-page rows). 13 rows come only from the corpus's other stores. Rows A2-199 to A2-211 were removed as out of scope for this repository; the other ids are unchanged.
- **Load-bearing: 158 of 200.** By priority: **P1 91** (G1/W2 decisions), **P2 76** (reference-product notes, rows omitted from the public edition, or W3+ rows), **P3 33** (background).
- **Status:** **165 SUPERSEDED-BY** a fresh finding (01_A7, 03_A3, 04_A4, 05_A5 *(omitted from the public edition)* or a CL-id) and **35 LEAD**. Of the LEAD rows, 20 are load-bearing and **18 are P1**. The P1 LEAD rows are the re-verification worklist below.
- **What is left to check is small and specific** (F2). The 18 P1 LEAD rows are: seven upstream Lance/S3 semantics (owner E1), one SQS semantics (E4), eight E5 reasoning claims that owning rows must re-derive (B3, E2, G1, H2, I4, C6), one contract ambiguity (C62, B1) and one vendor number (D57, B2).
- **Known problems** (F3–F8): id namespaces collide (including a newly found caveat-id collision); there are stale contracts (C27/Q43 corrected, Q38 contradicted, C26 omits the Enterprise ceiling); some claims are over-attributed (vendor pages and role text classed as "directly disclosed"); some numbers have no denominator; and one new conflict was found: CL-A3-05 says "coalesced" where the docs only say "reused".

### By plane

| plane | claims | load-bearing | P1 | P2 | P3 | SUPERSEDED | LEAD |
|---|---|---|---|---|---|---|---|
| system | 7 | 4 | 4 | 1 | 2 | 5 | 2 |
| contracts | 21 | 21 | 21 | 0 | 0 | 20 | 1 |
| acquisition | 16 | 13 | 12 | 1 | 3 | 15 | 1 |
| processing | 5 | 4 | 2 | 2 | 1 | 5 | 0 |
| data-platform | 48 | 36 | 20 | 17 | 11 | 33 | 15 |
| knowledge | 12 | 8 | 8 | 2 | 2 | 11 | 1 |
| verticals | 5 | 5 | 5 | 0 | 0 | 5 | 0 |
| indexing | 22 | 19 | 2 | 19 | 1 | 21 | 1 |
| serving | 20 | 15 | 4 | 12 | 4 | 15 | 5 |
| model-plane | 6 | 6 | 1 | 5 | 0 | 5 | 1 |
| agentic | 14 | 13 | 11 | 2 | 1 | 13 | 1 |
| platform | 3 | 1 | 1 | 0 | 2 | 3 | 0 |
| evaluation | 13 | 11 | 0 | 11 | 2 | 12 | 1 |
| context | 8 | 2 | 0 | 4 | 4 | 2 | 6 |
| **total** | **200** | **158** | **91** | **76** | **33** | **165** | **35** |

### By evidence class

| E-class | claims |
|---|---|
| E1 | 99 |
| E1 (absence) | 12 |
| E2 | 43 |
| E3 | 12 |
| E4 | 12 |
| E5 | 19 |
| E6 | 3 |

### LEAD rows by owning row

| owning row | LEAD rows (all) | of which load-bearing | A2 ids |
|---|---|---|---|
| E1 | 9 | 7 | A2-116, A2-117, A2-119, A2-120, A2-121, A2-122, A2-123, A2-126, A2-139 |
| X3 | 3 | 0 | A2-118, A2-127, A2-192 |
| B3 | 2 | 2 | A2-078, A2-137 |
| E2 | 2 | 2 | A2-138, A2-140 |
| K4 | 2 | 0 | A2-195, A2-196 |
| — (owning row omitted from the public edition) | 5 | 0 | A2-135, A2-197, A2-198, A2-212, A2-213 |
| B1 | 1 | 1 | A2-028 |
| B2 | 1 | 1 | A2-073 |
| C6 | 1 | 1 | A2-076 |
| E3 | 1 | 1 | A2-125 |
| E4 | 1 | 1 | A2-124 |
| F1 | 1 | 0 | A2-079 |
| G1 | 1 | 1 | A2-172 |
| H1 | 1 | 0 | A2-193 |
| H2 | 1 | 1 | A2-150 |
| H5 | 1 | 0 | A2-177 |
| I4 | 1 | 1 | A2-181 |
| K2 | 1 | 1 | A2-194 |

## Method

**Inputs read (all LEAD):**
All inputs are claim-bearing parts of the prior private research corpus (not redistributed): its main claim ledger (205 claims in the C/D/Q families) with its source ledgers and adoption states; an earlier research bundle; dated source ledgers; a source register; and, only to check that its Exa attributions trace to C/D/Q ids (they do), one chapter of the prior reference design. The prefixes below name these stores.

**Namespaces.** Every origin id is prefixed, because the bare ids collide (02_A1 F5; F3 below):

| prefix | store (prior private research corpus, not redistributed) |
|---|---|
| `dr:` | prior corpus: main claim ledger (C01–C65 crawl, D01–D73 data, Q01–Q67 query) |
| `dr-crawl:meas`, `dr-crawl:not-established` | prior corpus: the main ledger's crawl measurements and its list of dependencies not established |
| `ho16:` | prior corpus: an earlier research bundle (2026-11-16), claims data (C06–C25; C01–C05 and C24 are not claims about Exa) |
| `ho16-eng:NN`, `ho16-src:NAME` | prior corpus: the same bundle's engineering annotations and source registers (S-ids are that bundle's S01–S36) |
| `r1118:` | prior corpus: a dated source ledger (2026-11-18) |
| `r1120:` · `r1120-note` | prior corpus: a dated source ledger (2026-11-20) · its note |
| `r1128sd:` · `r1128sd-note` | prior corpus: a dated source ledger (2026-11-28) · its note |
| `r1128pk:` · `r1128pk-note` | prior corpus: a second dated source ledger (2026-11-28) · its note |
| `src:` | prior corpus: a source register (EXA01–EXA26) |

**Merge rule.** Records that state the same atomic fact become one row, and the row lists every origin. Coarse records that span several atomic facts (for example `ho16:C11` "vector stack…", which covers Q11–Q18) are listed as `(part)` on each row they support.

**Column semantics.**
- **E-class:** the class of the claim's primary source, per meta-plan §5.1. "E1 (absence)" means "not disclosed in a bounded first-party sweep". Absence is unknown, never proof. Role postings are E3 even where the prior ledger said "disclosed"; vendor pages about Exa are E6 (F5).
- **Component:** `plane: component`. The planes are system, acquisition, processing, data-platform, knowledge, verticals, indexing, serving, model-plane, agentic, contracts (public API semantics, B1), platform, evaluation and context (background that is not a system fact).
- **Claim date:** the source's publication or event date, or "rolling" for living docs. It is never the retrieval date unless marked "(read)".
- **Load-bearing:** yes if a design decision, a capacity number, a product contract or a reference-product note would rely on the claim.
- **Owning row:** for a LEAD row, the ledger row that must re-verify it (or, for an E5 claim, re-derive it) before the spec uses it. For a SUPERSEDED row, the row that will cite the superseding finding in the spec. Re-verification is already done. `E5` in this column is the ledger row (backfills and migrations), not the evidence class.
- **Priority:** P1 = load-bearing for a G1 row (B1–B4) or a W2 plane row (C, D, E, F, G, H, I, J). P2 = load-bearing only for a reference-product note, rows omitted from the public edition (L) or W3+ rows (K, X), plus E5 framing. P3 = background.
- **Status:** `SUPERSEDED-BY <id>` cites a CL-id, a provisional id from a landed note (`A4-CL-n`, `CL-A3-nn`) or a note finding. A parenthesis records a qualifier the superseding row found: CORRECTED, CONTRADICTED, PARTIAL, date corrected, or "re-confirmed unknown". `LEAD (E5)` means that the claim is our own prior reasoning, which no fetch can verify. The owning row re-derives it.

## Findings

### F1 — The prior corpus normalises to 200 distinct claims from 262 origin ids in nine stores

**Claim:** The deep-research ledger is the backbone: 205 ids become 187 rows after cross-family merges. The merged pairs and sets are C22=Q46, C25=Q44, C26=Q42, C27=Q43, C48=D39, C49=D33+D36, C50=D38, C51=Q65–Q67, C59=Q47, D20+D21, D59+Q62 and Q24+Q33+Q52; Q35 is split. The other stores add 13 distinct claims: six technical ones (Canon's 250 ms budget, the Monitors contract, the flights page model, ATLAS, the 3.0 token figure, a debuggability framing), one context row (the mission essay), one research-hygiene note, and five rows omitted from the public edition. The 2026-11-16 bundle's engineering claims (`ho16:C11`–`C15`) and the dated files' official-source rows add no new facts; they are folded into existing rows as origins.
**Status:** VERIFIED (the structure and coverage of the local files; claim contents stay as triaged)
**Evidence class:** E5 (this finding); the stores are E1–E6 mixed per record
**Evidence:** the prior-corpus stores listed under Method (prior private research corpus, not redistributed), parsed locally. A coverage script checked that every one of `dr:C01–C65`, `D01–D73` and `Q01–Q67` occurs in the table (none missing; only `Q35` occurs twice, by design). 02_A1 F2 confirms the 205 / 59-source structure.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** The coordinator can fold the table into `registers/claims.md` mechanically. One `CL-` id per row is assigned at fold time; the `A2-n` id is kept in `origin`.
**Outline delta:** CONFIRMS meta-plan §5.3 (A2 triages the corpus into load-bearing vs. background with owning rows).

### F2 — 83% of the prior claims are already superseded; the open worklist is 18 P1 rows, mostly upstream format semantics and our own reasoning

**Claim:** 165 of 200 rows map to a finding that 01_A7, 03_A3, 04_A4 or 05_A5 *(omitted from the public edition)* re-fetched. 03_A3 promoted the contract claims (C14–C25, C32–C40, Q41–Q49) and 04_A4 the disclosures (C01–C13, D*, Q*). The 35 LEAD rows split into:
- **upstream E4 semantics** (D44–D55: Lance fragments, commits, schema evolution, S3 per-key atomicity, SQS redelivery, Ray model reuse);
- **E5 reasoning** (C57, C59/Q47, D63–D69, Q09, Q32, Q51, Q63, Q64);
- **one contract ambiguity** (C62: the failure fallback for `maxAgeHours: 0`);
- **one vendor number** (D57: "20–50M Lance rows/s");
- **background** (the mission essay, the 3.0 token figure, a search-hygiene note and four rows omitted from the public edition).

None of the LEAD rows is an E1 system-shape claim. Shape rests entirely on re-fetched findings.
**Status:** VERIFIED (mapping against `04_A4` §"Prior-claim re-verification table", `03_A3` §Register deltas → Claims and F15/F24/F27/F30, `05_A5` F1–F5 *(omitted from the public edition)*, `01_A7` F1–F22, and `registers/claims.md` CL-001…015)
**Evidence class:** E5
**Evidence:** the notes and register named above, read locally.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** The E1 brief (D44–D51) and the E4 brief (D52) must re-fetch the upstream Lance, S3 and SQS docs, because HD-2's internals lean on them. Rows B3, E2, G1, H2, I4 and C6 must re-derive the E5 rows assigned to them in their own notes. B1 must state the `maxAgeHours: 0` failure behaviour explicitly (C62; OQ-A3-03).
**Outline delta:** CONFIRMS HD-1, HD-2 and HD-12 evidence posture (no LEAD row underlies a shape decision).

### F3 — Id namespaces collide in five places, one of them not previously recorded

**Claim:** Bare ids are ambiguous:
1. `C01` is a main-ledger crawl claim and also a non-Exa record in the earlier bundle;
2. `C1`–`C7` are cluster ids in the 2026-11-20 and 2026-11-28 ledgers;
3. `E1`… are Exa posts in `r1128sd`, other entries in the `src:` register, and our evidence classes;
4. `S01`… are earlier-bundle sources, main-ledger sources and the S-register;
5. **new:** the deep-research data evidence keys its `caveats` as `C01`–`C11`, which collide with the crawl-family claim ids `C01`–`C11` in the same package (each D claim cites `caveat_ids: ["C01"]`, and so on).
**Status:** VERIFIED (read locally)
**Evidence class:** E5
**Evidence:** prior corpus (not redistributed): the deep-research data evidence's `caveats` keys (C01–C11) and the D-claims' `origin_record.caveat_ids`; 02_A1 F5 for collisions 1–3.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** Every citation of an imported id uses the A2 prefixes (REQ-A2-01). A D-claim's `caveat_ids` are never read as crawl claim ids.
**Outline delta:** EXTENDS 02_A1 F5 (a fifth collision).

### F4 — Stale or changed product contracts in the prior corpus

**Claim:** The prior ledger was retrieved on 2026-11-29 but already lags the live contract in five places:
- the recommended search types (C27/Q43: the changelog says lite, auto, deep);
- Dynamic Highlights "GA" (Q38: the docs still mark it a beta research preview);
- ExaUser's policy date (C09–C11: 2026-11-02, not 2026-11-13);
- the Search result window (C26/Q42 "at most 100" omits the Enterprise ceiling of 1,000);
- the Snapshot candidate wording (C22/Q46, now "discovers candidate URLs, then keeps only pages with a stored version…").

The prior reference design also predates the Research API's removal and the deprecation of Find Similar and `/context` (meta-plan §3.1.1). None of these claims is a C/D/Q id, so they are background only.
**Status:** VERIFIED (as recorded by 03_A3 F7, F9, F16 and 04_A4's re-verification table)
**Evidence class:** E2 (the superseding findings)
**Evidence:** `03_A3` F7, F9, F16, F25, F29; `04_A4` re-verification table (C09–C11, C22, C27, Q43).
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** B1 uses the 03_A3 values. The table's SUPERSEDED-BY qualifiers (CORRECTED, CONTRADICTED, date corrected) must survive the fold into `claims.md`.
**Outline delta:** CONFIRMS meta-plan §3.1.1.

### F5 — Over-attributions and weak provenance

**Claim:**
- **Role text classed as disclosure.** The prior ledger marks role postings `disclosed`/`directly_disclosed` (C46–C51, D32–D40), although they are E3 targets. Its own caveat C02 says a role requirement "does not prove a completed production implementation". This row re-classes them E3.
- **Vendor page classed as disclosure.** D57 ("Exa writing 20–50M Lance rows/second") comes from LanceDB's customer page and is marked `directly_disclosed`. It is a vendor's marketing statement (E6) with no denominator or measurement conditions (data caveat C05: "Undated promotional measurement").
- **A partner case study read as first-party.** C41–C42 describe Exa's research agent from a LangChain case study (2025-06-30). That is a dated secondary account; 04_A4 F12 verified the page, not the architecture's currency.
- **The "separate stacks" stance.** The prior reference design's stance was inference (D64, D68), as already resolved in CF-006.
**Status:** VERIFIED (as read in the prior corpus and the notes cited)
**Evidence class:** E5
**Evidence:** prior corpus (not redistributed): deep-research claim statuses for C46–C51, D32–D40 and D57, and data caveats C02 and C05; 01_A7 F6.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** D57 and every other vendor or third-party figure may never be a capacity input without E1 or E4 corroboration (REQ-A2-05).
**Outline delta:** CONFIRMS meta-plan §5.1 (role text is E3; E6 never load-bearing for design).

### F6 — Numbers whose denominators, dates or currency make them unsafe as design inputs

**Claim:**
- **No denominator:** "refresh them every minute" over tens of billions of pages (C54; CF-A4-1).
- **Ambiguous wording:** the batch size of 1,000–5,000 rows (D29; the transcript is garbled).
- **Different populations:** 100B served vs ~700B crawls vs >400B snapshots vs 2T URLs (C52, C53, D23; CF-005, CF-A4-3).
- **Dated internals:** the 2024 vector design (Q11–Q19: 4096→256-d binary, 100k clusters) and the 2025 BM25 memory (Q31: ">1.8 TB per 10⁹ documents" *before* the 50% cut). Later disclosures change the vector side: 2.0 (Q23) and 3.0's larger embedding model (Q24/Q33).
- **Role targets from postings of different ages:** 100M+ pages/day (C46, a 2025-07 posting) vs 100k docs/s (C48, 2026-06) vs the 10B pages/day target (D71).
**Status:** VERIFIED (as recorded in the notes and conflicts cited)
**Evidence class:** E5
**Evidence:** 04_A4 F9, F17 and the re-verification table (D29 PARTIAL); 01_A7 F22; 05_A5 F5 *(omitted from the public edition)*; `registers/conflicts.md` CF-005; 04_A4 CF-A4-1 and CF-A4-3.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** B2 keeps every population separate (REQ-A7-05). Reference-product notes date every internal and note later changes (REQ-A2-06).
**Outline delta:** CONFIRMS meta-plan §3.5 ("separate populations").

### F7 — New conflict: CL-A3-05 calls `maxAgeHours: 0` "coalesced", but the docs only establish reuse

**Claim:** The provisional claim CL-A3-05 summarises `maxAgeHours` as "0 ≤ 60 s live and coalesced". 03_A3 F15's quoted doc text is that repeated requests within 60 seconds "can return the same copy". The prior corpus's C57 (E5) draws the distinction explicitly: reuse is consistent with a cache, but it "does not establish in-flight request coalescing or a particular lock implementation".
**Status:** VERIFIED (the two texts disagree as read). Which behaviour Exa implements is UNVERIFIED.
**Evidence class:** E5 (comparison of E2 texts)
**Evidence:** `03_A3` §Register deltas → Claims (CL-A3-05) and F15; prior corpus `dr:C57`.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** The B1 contract states the observable guarantee: a copy no older than 60 s may be reused. C6 treats in-flight coalescing as a mechanism choice. The coordinator should reword CL-A3-05 at fold time ("reused within 60 s") (q_candidate 2).
**Outline delta:** CORRECTS 03_A3 register delta CL-A3-05 (wording).

### F8 — Two listed inputs were not triaged, because A1 excluded them

**Claim:** The brief lists two 2026-11-20 data files as inputs. A1 excluded both. One of them has four Exa-blog entries, which the blog catalog already covers.

This row did not read them. Their Exa-engineering content, if any, is therefore absent from the table.
**Status:** INACCESSIBLE (by the privacy boundary; not attempted)
**Evidence class:** E5
**Evidence:** A1's exclusion record (prior private research corpus, not redistributed); 02_A1 F1.
**Retrieved:** 2026-11-29T20:36:33Z
**Implication for the spec:** None expected: A1 judged their Exa content duplicated, and A4 re-swept all 96 posts. If more certainty is wanted, a delta triage can cover a technical excerpt (q_candidate 1).
**Outline delta:** none.

## Re-verification worklist (P1 LEAD)

| A2 id | origin | owning row | what the row must do |
|---|---|---|---|
| A2-028 | dr:C62 | B1 | State the failure behaviour of `maxAgeHours: 0` explicitly in the contract (OQ-A3-03); re-read the reference text |
| A2-073 | dr:D57 | B2 | Re-fetch the LanceDB customer page; keep as E6 and do not use as an input unless an E1 figure corroborates it |
| A2-076 | dr:C57 | C6 | Re-derive: separate the 60-s reuse guarantee from an in-flight coalescing mechanism (and CF-A2-1) |
| A2-078 | dr:C59 | B3 | Re-derive the release/cursor contract from requirements; compare with Snapshot (CL-A3-14) |
| A2-116 | dr:D44 | E1 | Re-fetch the Lance format specification (file, table, index, catalog) |
| A2-117 | dr:D45 | E1 | Re-fetch: Lance fragment and column-file layout |
| A2-119 | dr:D47 | E1 | Re-fetch: Lance distributed-write and commit guide |
| A2-120 | dr:D48 | E1 | Re-fetch: Lance data-evolution guide (add-column without copy) |
| A2-121 | dr:D49 | E1 | Re-fetch: Lance conflict rules for schema change vs concurrent append |
| A2-122 | dr:D50 | E1 | Re-fetch: Lance object-store commit requirements (conditional writes / coordination) |
| A2-123 | dr:D51 | E1 | Re-fetch: S3 consistency and per-key atomicity docs |
| A2-124 | dr:D52 | E4 | Re-fetch: SQS standard-queue at-least-once delivery docs |
| A2-137 | dr:D65 | B3 | Re-derive in the publication protocol (INV-3): what fences obsolete transformations and remote services |
| A2-138 | dr:D66 | E2 | Re-derive: materialisation state vs valid null in the derived-column model |
| A2-140 | dr:D69 | E2 | Re-derive: fragment/row alignment vs entity identity vs source-revision order |
| A2-150 | dr:Q09 | H2 | Re-derive: distinct lifecycles for request DAGs, data pipelines and durable jobs |
| A2-172 | dr:Q32 | G1 | Re-derive: exactness conditions for WAND/MaxScore (E4 papers) |
| A2-181 | dr:Q51 | I4 | Re-derive: cancellation reaching remote work and budget accounting (INV-6) |

## Full triage table

| A2 id | claim | origin ids | E-class | component | claim date | load-bearing | owning row | priority | status |
|---|---|---|---|---|---|---|---|---|---|
| A2-001 | Exa (2025-03) described URL discovery and crawling across a distributed network of machines and IP addresses. | dr:C01 | E1 | acquisition: fetch fleet | 2025-03-11 | yes | C4 | P1 | SUPERSEDED-BY A4-CL-1 / 04_A4 F2 |
| A2-002 | That 2025 architecture passed fetched documents through an in-house HTML parser and stored the data in S3 object storage. | dr:C02 | E1 | processing: parsing and raw store | 2025-03-11 | yes | D1 | P1 | SUPERSEDED-BY 04_A4 F2 |
| A2-003 | Selecting the useful URLs from predominantly low-quality documents is a core index-quality challenge. | dr:C03 | E1 | processing: corpus selection | 2025-03-11 | yes | D3 | P1 | SUPERSEDED-BY A4-CL-1 / 04_A4 F2 |
| A2-004 | ExaSearchBot performs automatic public-web discovery and indexing and is rate-limited per site. | dr:C04; r1128pk:EP06 (part); r1128sd:E5; r1120:E-crawl; ho16:C15 (spans C04-C06); ho16-eng:05 | E2 | acquisition: crawler identity | 2026-11-13 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 |
| A2-005 | ExaSearchBot's robots.txt selection prefers an ExaSearchBot group, then major-search-engine rules, then the wildcard group. | dr:C05; src:EXA19 | E2 | acquisition: robots | 2026-11-13 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 |
| A2-006 | ExaSearchBot signs requests with RFC 9421 / Web Bot Auth and publishes Ed25519 verification keys. | dr:C06 | E2 | acquisition: crawler identity | 2026-11-13 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 |
| A2-007 | A noindex meta tag or header removes an indexed page only after ExaSearchBot next re-fetches it. | dr:C07; r1128pk:EP06 (part) | E2 | acquisition: removal | 2026-11-13 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 |
| A2-008 | The crawler policy excludes bypassing authentication, paywalls or CAPTCHAs and excludes submitting forms. | dr:C08 | E2 | acquisition: crawl scope | 2026-11-13 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 |
| A2-009 | ExaUser handles explicitly user-requested live page retrieval, separately from ExaSearchBot's automatic crawling. | dr:C09 | E2 | acquisition: user-fetch identity | 2026-11-02 (policy update; prior corpus said 2026-11-13) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 (date corrected) |
| A2-010 | ExaUser's policy says user initiation can make robots rules inapplicable; search opt-outs go through ExaSearchBot. | dr:C10 | E2 | acquisition: user-fetch robots | 2026-11-02 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 (date corrected) |
| A2-011 | ExaUser also signs its requests and limits acquisition to public content without bypassing access barriers. | dr:C11 | E2 | acquisition: user-fetch identity | 2026-11-02 (policy update) | yes | C3 | P1 | SUPERSEDED-BY 04_A4 F16 (date corrected) |
| A2-012 | The image crawler sends one GET per image and evaluates robots policy on the image-hosting origin. | dr:C12 | E2 | acquisition: image identity | 2026-11 (policy page) | yes | C3 | P2 | SUPERSEDED-BY 04_A4 F16 |
| A2-013 | Images in the search-image pipeline become thumbnails capped at 560 px on the longest side. | dr:C13 | E2 | processing: image representation | 2026-11 (policy page) | no | D1 | P3 | SUPERSEDED-BY 04_A4 F16 |
| A2-014 | A default Contents request reuses a cached copy of any age and fetches live only when no cached copy exists. | dr:C14 | E2 | contracts: Contents freshness | rolling (docs read 2026-11-29) | yes | B1 | P1 | SUPERSEDED-BY CL-A3-05 / 03_A3 F15 |
| A2-015 | For a positive maxAgeHours, an over-age copy triggers a live fetch, and a failed fetch may return the latest cached copy whatever its age. | dr:C15; r1128pk:EP05 (spans C15-C17) | E2 | contracts: Contents freshness | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-05 / 03_A3 F15 |
| A2-016 | maxAgeHours 0 requests content fetched within the last 60 seconds, and repeated requests in that window can reuse one copy. | dr:C16 | E2 | contracts: Contents freshness | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-05 / 03_A3 F15 |
| A2-017 | maxAgeHours -1 selects cache-only Contents retrieval. | dr:C17 | E2 | contracts: Contents freshness | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-05 / 03_A3 F15 |
| A2-018 | The Contents live-fetch timeout defaults to 10 s and accepts up to 90 s. | dr:C18 | E2 | contracts: Contents deadlines | rolling | yes | B1 | P1 | SUPERSEDED-BY 04_A4 re-verification table |
| A2-019 | Contents accepts 1-100 ids or URLs and returns a status entry per requested item. | dr:C19 | E2 | contracts: Contents batch and per-item status | rolling (per-item status since 2025-05-22) | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F14 |
| A2-020 | Contents handles JavaScript-rendered pages and PDFs, with Markdown text, highlights, and per-page summaries or schema extraction as outputs. | dr:C20; r1128sd:E6 | E2 | contracts: Contents outputs | rolling | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F14 / F16 / F17 |
| A2-021 | A historical Contents request returns the newest stored version at or before snapshotAsOf and never fetches live. | dr:C21 | E2 | contracts: Snapshot | 2026-09-17 (launch); rolling docs | yes | B1 | P1 | SUPERSEDED-BY CL-A3-14 / 03_A3 F30 |
| A2-022 | Snapshot Search discovers candidates with current retrieval signals and keeps only pages with a stored version at or before the cutoff (the cutoff bounds content, not ranking). | dr:C22; dr:Q46; r1128pk:EP04; r1128sd:E10 | E2 | contracts: Snapshot | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-14 / A4-CL-5 (wording updated; was PARTIAL in 04_A4) |
| A2-023 | Snapshot requests reject livecrawl, livecrawlTimeout, maxAgeHours and subpages. | dr:C23 | E2 | contracts: Snapshot | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-14 / 03_A3 F30 |
| A2-024 | Default Search content retrieval is cache-only when maxAgeHours and legacy livecrawl are both omitted. | dr:C24 | E2 | contracts: Search freshness | rolling | yes | B1 | P1 | SUPERSEDED-BY CL-A3-05 / 03_A3 F15 |
| A2-025 | Lite never live-fetches and rejects maxAgeHours (even -1); requested content without a cached copy can be omitted. | dr:C25; dr:Q44 | E2 | contracts: Lite tier | 2026-10-19 | yes | B1 | P1 | SUPERSEDED-BY CL-A3-04 / 03_A3 F8 |
| A2-026 | Standard Search returns at most 100 requested results and has no pagination. | dr:C26; dr:Q42; r1128pk:EP03 | E2 | contracts: Search result window | rolling | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F7 (adds: Enterprise up to 1,000) |
| A2-027 | The recommended search types are auto, lite, deep-lite and deep; fast, instant and deep-reasoning are legacy. | dr:C27; dr:Q43 | E2 | contracts: search types | 2026-10-19 | yes | B1 | P1 | SUPERSEDED-BY CL-A3-03 / 03_A3 F9 (CORRECTED in 04_A4: changelog recommends lite, auto, deep; quickstart still lists deep-lite) |
| A2-028 | The fallback after a failed maxAgeHours 0 fetch is not resolved by the docs: the guide table is narrow and the reference wording broader. | dr:C62 | E2 | contracts: Contents freshness | rolling | yes | B1 | P1 | LEAD (03_A3 F15: still ambiguous; OQ-A3-03) |
| A2-029 | A Contents/Search result id is a temporary document identifier usable with Contents. | dr:C65 | E2 | contracts: result identity | rolling (OpenAPI) | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F11 |
| A2-030 | The public search endpoint is POST /search with query, type, numResults and optional contents. | dr:Q41 | E2 | contracts: Search surface | rolling | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F7 |
| A2-031 | resolvedSearchType is deprecated and may be empty. | dr:Q45 | E2 | contracts: Search response | rolling (removed 2026-05-01 per changelog) | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F9 |
| A2-032 | Deep search may expand queries, inspect evidence, refine its searches and synthesize grounded output. | dr:Q48 | E2 | contracts: Deep search | rolling | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F13 |
| A2-033 | In Deep, numResults limits the returned pages, not the number of searches, and structured output can carry field-level citations. | dr:Q49 | E2 | contracts: Deep search | rolling | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F12 / F13 |
| A2-034 | The Places launch added 211 million places with local-business attributes. | dr:C28; dr-crawl:meas (C28); r1128sd:E8 | E1 | verticals: places coverage | 2026-10-05 | yes | B2 | P1 | SUPERSEDED-BY 01_A7 F9 / 04_A4 re-verification table |
| A2-035 | An auto or lite place query can return one area-specific listing with at most ten matching places. | dr:C29 | E2 | verticals: places listing (view shape c) | rolling | yes | G4 | P1 | SUPERSEDED-BY 01_A7 F9 |
| A2-036 | Exa warns that a Places result cannot reliably be fetched again and recommends retrieving its contents in the same call. | dr:C30 | E2 | verticals: places re-fetch | rolling | yes | B1 | P1 | SUPERSEDED-BY 01_A7 F9 |
| A2-037 | Exa Library creates structured searchable pages from public and licensed records across multiple collections. | dr:C31 | E2 | verticals: entity pages (view shape a) | rolling | yes | F5 | P1 | SUPERSEDED-BY CL-009 / 01_A7 F7 |
| A2-038 | Flight pages are rendered on request from Exa's flight graph with a fixed template; live changes arrive in under a minute; itineraries are computed on request. | r1128sd:E12 | E1 | verticals: flights (view shape b) | 2026-11-23 | yes | F5 | P1 | SUPERSEDED-BY CL-010 / 01_A7 F8 |
| A2-039 | Websets discovers candidates, verifies criteria, then enriches accepted items, delivering results asynchronously via API, dashboard or webhooks. | dr:C32; r1120:E-websets; r1128sd:E7 | E2 | agentic: Websets | rolling | yes | I3 | P1 | SUPERSEDED-BY CL-A3-12 / 03_A3 F27 |
| A2-040 | A Websets count is a target, and work can end below it. | dr:C33 | E2 | agentic: Websets completion | rolling | yes | I3 | P1 | SUPERSEDED-BY CL-A3-12 (the 'exhausts candidates' wording was not found) |
| A2-041 | Webset item evaluations expose yes, no or unclear criterion satisfaction with reasoning and source references. | dr:C34 | E2 | agentic: Websets evidence | rolling | yes | I3 | P1 | SUPERSEDED-BY CL-A3-12 / 03_A3 F27 |
| A2-042 | Enrichment results expose pending, completed or canceled state, values, reasoning and references. | dr:C35 | E2 | agentic: Websets enrichment | rolling | yes | I3 | P1 | SUPERSEDED-BY 03_A3 F27 |
| A2-043 | Websets exposes search progress and an estimated recall with reasoning, plus separate search and enrichment objects. | dr:C36 | E2 | agentic: Websets job state | rolling | yes | I3 | P1 | SUPERSEDED-BY CL-A3-12 / 03_A3 F27 |
| A2-044 | Websets V2 examples report 454 candidates for 100 matches in one task and over 6,000 candidates for 19 matches in a harder one. | dr:C37; dr-crawl:meas (C37); r1128sd:E13 | E1 | agentic: verification yield | 2026-11-17 | yes | I3 | P1 | SUPERSEDED-BY 04_A4 re-verification table |
| A2-045 | Websets V2 meters compute and search work, so cost accrues even when a hard query returns few or no matches. | dr:C38 | E1 | agentic: metering | 2026-11-17 | yes | I3 | P1 | SUPERSEDED-BY CL-A3-12 / 04_A4 F12 |
| A2-046 | Search Monitors run recurring searches that deliver new findings by webhook, deduplicated against earlier runs. | r1120:E-monitors | E2 | agentic: Monitors | 2026-03-30; v2 2026-10-29 | yes | I3 | P1 | SUPERSEDED-BY CL-A3-13 / 03_A3 F28 |
| A2-047 | Agent Ultra exposes cost and duration budgets and stops admitting new work near a limit, returning accumulated findings. | dr:C39 | E2 | agentic: Agent budgets | 2026-09-24 | yes | I2 | P1 | SUPERSEDED-BY CL-A3-11 / 03_A3 F24 |
| A2-048 | Agent stopReason separates success-like stops (budget, time, iteration, token) from error or cancellation, and an early stop can keep findings. | dr:C40 | E2 | agentic: Agent termination | rolling | yes | I2 | P1 | SUPERSEDED-BY CL-A3-11 / 03_A3 F24 |
| A2-049 | A 2025 partner case study describes Exa's research agent as a LangGraph planner, parallel tasks and an observer. | dr:C41 | E1 | agentic: research-agent orchestration | 2025-06-30 | yes | I2 | P2 | SUPERSEDED-BY 04_A4 F12 |
| A2-050 | That agent shared only cleaned outputs across tasks, escalated from snippets to full content on demand, and used LangSmith for token observability. | dr:C42 | E1 | agentic: research-agent context | 2025-06-30 | yes | I2 | P2 | SUPERSEDED-BY 04_A4 F12 |
| A2-051 | WebCode discloses a dedicated ingestion pipeline for fresh, substantive coding content. | dr:C43 | E1 | processing: code corpus | 2026-03-23 | yes | I5 | P2 | SUPERSEDED-BY 04_A4 F11 |
| A2-052 | WebCode's gold extractions use Browserbase rendering, full-page screenshots and DOM input to a multimodal model. | dr:C44 | E1 | evaluation: extraction gold | 2026-03-23 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-053 | WebCode evaluates extraction on 250 URLs and separates structural and content fidelity from whether retrieved evidence supports an answer. | dr:C45 | E1 | evaluation: extraction quality | 2026-03-23 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-054 | The Web Crawling role lists a distributed crawler handling 100M+ pages per day as an example project (a role target, not telemetry). | dr:C46; dr-crawl:meas (C46); r1128sd:R4 | E3 | acquisition: crawl scale | 2025-07-23 (publishedAt) | yes | B2 | P1 | SUPERSEDED-BY CL-055 |
| A2-055 | The public Web Crawling posting names TypeScript, Playwright, CDP and a high-performance language, plus scheduling, politeness and dynamic-content work. | dr:C47 | E3 | context: crawl stack (posting) | 2025-07-23 (publishedAt) | yes | — | P2 | SUPERSEDED-BY CL-055 |
| A2-056 | The KE Data Infrastructure role frames construction with a 100,000 docs/s web crawl input and hundreds of billions of claims. | dr:C48; dr:D39; dr-crawl:meas (C48) | E3 | knowledge: scale | 2026-06-14 (publishedAt) | yes | B2 | P1 | SUPERSEDED-BY CL-002 |
| A2-057 | The KE Data Infrastructure role requires append-only versioned source history with schema evolution and corrections, replayable cursors, change feeds, and idempotent resumable jobs whose readers see only committed versions. | dr:C49; dr:D33; dr:D36; r1128sd:R2 | E3 | knowledge: incremental construction | 2026-06-14 (publishedAt) | yes | F2 | P1 | SUPERSEDED-BY CL-053 |
| A2-058 | The KE Data Infrastructure role requires Spark over a lakehouse format and lists Lance only as a bonus. | dr:C50; dr:D38 | E3 | data-platform: KE substrate | 2026-06-14 (publishedAt) | yes | E1 | P1 | SUPERSEDED-BY CL-004 / 01_A7 F4 (CF-001 open) |
| A2-059 | The KE Query role covers greenfield cost/cardinality-based planning across graph, vector, full-text, time-series and geo backends, with snapshot promotion, ordered live updates and stable pagination. | dr:C51; dr:Q65; dr:Q66; dr:Q67; r1128sd:R3 | E3 | knowledge: query engine | 2026-10-22 (publishedAt) | yes | F5 | P1 | SUPERSEDED-BY CL-003 / CL-054 |
| A2-060 | The KE role specifies typed claims carrying provenance, timestamps and confidence. | dr:D32 | E3 | knowledge: claim model | 2026-06-14 (publishedAt) | yes | F1 | P1 | SUPERSEDED-BY 01_A7 F1 |
| A2-061 | The KE role's entity resolution includes blocking, pairwise scoring and clustering across billions of records. | dr:D34 | E3 | knowledge: entity resolution | 2026-06-14 (publishedAt) | yes | F3 | P1 | SUPERSEDED-BY 05_A5 F2 *(omitted from the public edition)* |
| A2-062 | The KE role's truth discovery weighs source reliability, recency and corroboration. | dr:D35 | E3 | knowledge: truth discovery | 2026-06-14 (publishedAt) | yes | F4 | P1 | SUPERSEDED-BY 05_A5 F2 *(omitted from the public edition)* |
| A2-063 | The KE role describes the graph as eventually consistent by design. | dr:D37 | E3 | knowledge: consistency | 2026-06-14 (publishedAt) | yes | B3 | P1 | SUPERSEDED-BY 05_A5 F2 *(omitted from the public edition)* |
| A2-064 | The KE role describes knowledge construction as greenfield work of a separately named Knowledge Platform team. | dr:D40 | E3 | knowledge: team and system boundary | 2026-06-14 (publishedAt) | yes | F1 | P1 | SUPERSEDED-BY CL-001 / 01_A7 F1 |
| A2-065 | *(omitted from the public edition: not a system fact)* | — | E3 | context | 2026-11-28 (read) | yes | — | P2 | SUPERSEDED |
| A2-066 | Exa reports tracking about two trillion URLs (Oct 2026). | dr:C52; dr:Q35 (part); dr-crawl:meas (C52); src:EXA21 (Exa 3.0 part) | E1 | system: tracked URLs | 2026-10 (explainer); 2026-10-19 (Exa 3.0) | yes | B2 | P1 | SUPERSEDED-BY 01_A7 F22 / 04_A4 re-verification table |
| A2-067 | Exa reports serving about 100 billion pages (Aug 2026; 'over 100B' in Oct 2026). | dr:C53; dr:Q35 (part); dr-crawl:meas (C53); src:EXA21 (web-indexing part); ho16-eng:06 (S16) | E1 | system: served pages | 2026-08 (as of); 2026-10-06 | yes | B2 | P1 | SUPERSEDED-BY CL-008 / 01_A7 F22 |
| A2-068 | The Skeleton talk reports ~100B indexed pages, ~700B historical crawls and ~35 PB of Lance data. | dr:D23 | E1 | system: populations | 2026-11-05 | yes | B2 | P1 | SUPERSEDED-BY CL-008 / 01_A7 F22 |
| A2-069 | The Exa 2.0 post uses minute-level refresh language ('refresh them every minute') for tens of billions of pages, with no denominator. | dr:C54; dr-crawl:meas (C54) | E1 | system: freshness claim | 2025-10-10 | no | B2 | P2 | SUPERSEDED-BY 04_A4 F9 (denominator absent; CF-A4-1) |
| A2-070 | URL inventory, served corpus, role crawl target and KE ingestion rate are different units, dates and evidence classes (100k/s = 8.64B/day; 100M/day = ~1,157/s). | dr:C63; r1128sd-note (rate arithmetic) | E5 | system: population discipline | 2026-11-28 | yes | B2 | P1 | SUPERSEDED-BY 01_A7 F22 |
| A2-071 | 10B pages/day was Skeleton's next-scale requirement, not achieved throughput. | dr:D71 | E1 | data-platform: throughput target | 2026-11-05 | yes | B2 | P1 | SUPERSEDED-BY 04_A4 F17 |
| A2-072 | The intermediate Spark phase reportedly processed roughly 1B pages/day. | dr:D72 | E1 | data-platform: throughput | 2026-11-05 | yes | B2 | P1 | SUPERSEDED-BY 04_A4 F17 |
| A2-073 | LanceDB's customer page reports Exa writing 20-50M Lance rows per second. | dr:D57 | E6 | data-platform: write rate (vendor page) | undated (read 2026-11-28) | yes | B2 | P1 | LEAD |
| A2-074 | No reviewed source discloses Exa's frontier database, host-lease protocol, scheduling structure, outbox or egress gateway. | dr:C55 | E1 (absence) | acquisition: crawler internals | 2026-11-29 (sweep) | no | C2 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-075 | No primary source establishes Zyte, Kafka, PostgreSQL, Temporal or Playwright as Exa's production crawler stack. | dr:C56; dr-crawl:not-established | E1 (absence) | acquisition: named dependencies | 2026-11-29 (sweep) | no | X3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-076 | Sixty-second response reuse is consistent with a cache but does not establish in-flight request coalescing. | dr:C57 | E5 | acquisition: on-demand fetch | 2026-11-28 | yes | C6 | P1 | LEAD (E5; conflicts with CL-A3-05 'coalesced' wording) |
| A2-077 | The browser-escalation classifier, render completion policy, fleet isolation and cross-actor host budget are undisclosed. | dr:C58 | E1 (absence) | acquisition: rendering | 2026-11-29 (sweep) | no | C5 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-078 | The prior reference design's common-cut ServingRelease and pinned-ranking cursor are stronger proposed contracts than anything the public API (Snapshot) establishes. | dr:C59; dr:Q47 | E5 | serving: consistency | 2026-11-28 | yes | B3 | P1 | LEAD (E5) |
| A2-079 | A public structured Places result does not establish any internal entity-revision or assertion schema. | dr:C60 | E5 | knowledge: entity model | 2026-11-28 | no | F1 | P3 | LEAD (E5) |
| A2-080 | The Websets V2 verifier model, unknown-evidence loop, reservation ledger and workflow database are undisclosed. | dr:C61 | E1 (absence) | agentic: Websets internals | 2026-11-29 (sweep) | no | I3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-081 | Public and select private sources are in scope for Exa's data index, independently of the public-only crawler policy. | dr:C64 | E2 | acquisition: non-crawl sources | rolling; 2026-11-24 | yes | F2 | P1 | SUPERSEDED-BY A4-CL-9 / 04_A4 F10 |
| A2-082 | A January 2026 post describes exa-d, Exa's internal data framework. | dr:D01; r1120:E-data; r1128sd:E1 | E1 | data-platform: exa-d | 2026-01-13 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-083 | exa-d models the index as typed columns whose declared dependencies form a DAG. | dr:D02; dr:Q10 (summary); ho16:C14; ho16-eng:04; src:EXA20 | E1 | data-platform: typed derived columns | 2026-01-13 | yes | E2 | P1 | SUPERSEDED-BY 01_A7 F14 |
| A2-084 | exa-d datasets are Lance tables on S3. | dr:D03 | E1 | data-platform: storage format | 2026-01-13 | yes | E1 | P1 | SUPERSEDED-BY 01_A7 F14 |
| A2-085 | exa-d patches columns per fragment, avoiding rewrites of unaffected columns. | dr:D04 | E1 | data-platform: column patching | 2026-01-13 | yes | E1 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-086 | Lance metadata identifies which columns are materialized. | dr:D05 | E1 | data-platform: materialization state | 2026-01-13 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-087 | The exa-d planner diffs the ideal state against the actual state and computes missing or invalid dependencies in topological order. | dr:D06 | E1 | data-platform: planner | 2026-01-13 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-088 | exa-d's incremental runs and backfills share one execution path. | dr:D07 | E1 | data-platform: backfill | 2026-01-13 | yes | E2 | P1 | SUPERSEDED-BY 01_A7 F14 |
| A2-089 | Ray Data stages execute the exa-d plan. | dr:D08 | E1 | data-platform: execution | 2026-01-13 | yes | E3 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-090 | Ray actors keep models loaded across fragment batches. | dr:D09 | E1 | model-plane: batch inference | 2026-01-13 | yes | E3 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-091 | Dataset-manifest commits may require rebasing concurrent patches. | dr:D10 | E1 | data-platform: commit protocol | 2026-01-13 | yes | E1 | P2 | SUPERSEDED-BY 01_A7 F14 |
| A2-092 | The exa-d post says new iterations of the framework were underway. | dr:D11 | E1 | data-platform: lineage | 2026-01-13 | no | E2 | P3 | SUPERSEDED-BY 01_A7 F14 |
| A2-093 | LanceDB links a Ray Summit 2026 recording that presents exa-d. | dr:D58 | E1 | data-platform: lineage | 2026-08-24..26 (event); 2026-09-17 (video) | no | E2 | P3 | SUPERSEDED-BY 04_A4 F17 (captions INACCESSIBLE) |
| A2-094 | Skeleton followed exa-d and an intermediate Spark (Structured Streaming) plus Lance phase. | dr:D12; r1128pk:EP01 (part); r1128pk-note | E1 | data-platform: lineage | 2026-11-05 | yes | E2 | P2 | SUPERSEDED-BY 04_A4 F17 (CF-003) |
| A2-095 | Skeleton compiles Python graphs into Kubernetes deployments, SQS queues and S3 buffers. | dr:D13; r1128pk:EP01 (part) | E1 | data-platform: Skeleton runtime | 2026-11-05 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F15 |
| A2-096 | In Skeleton, SQS passes metadata while Lance files on S3 carry the batches (queues carry pointers). | dr:D14; r1128pk:EP01 (part) | E1 | data-platform: queues as pointers | 2026-11-05 | yes | E2 | P1 | SUPERSEDED-BY CL-006 / 01_A7 F15 |
| A2-097 | Skeleton stages add column files and update row-selection masks. | dr:D15; r1128pk:EP01 (part) | E1 | data-platform: row masks | 2026-11-05 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F15 |
| A2-098 | Accumulators produce large fragments that a shared service commits. | dr:D16 | E1 | data-platform: shared committer | 2026-11-05 | yes | E2 | P2 | SUPERSEDED-BY 01_A7 F15 / 04_A4 F17 |
| A2-099 | Backfills restore the original fragment order before committing new columns. | dr:D17; r1128pk:EP01 (part) | E1 | data-platform: backfill alignment | 2026-11-05 | yes | E5 | P2 | SUPERSEDED-BY 04_A4 F17 |
| A2-100 | Embedding migrations dual-write, backfill, validate, then switch models (on up to 4,000 GPUs). | dr:D18 | E1 | data-platform: model migration | 2026-11-05 | yes | E5 | P2 | SUPERSEDED-BY A4-CL-4 / 04_A4 F8 |
| A2-101 | Skeleton's at-least-once delivery occasionally duplicates records. | dr:D19 | E1 | data-platform: delivery semantics | 2026-11-05 | yes | E4 | P2 | SUPERSEDED-BY 01_A7 F15 |
| A2-102 | The Skeleton transcript names DynamoDB and Valkey for state, while the session abstract names ScyllaDB. | dr:D20; dr:D21; r1128pk:EP01 (part); r1128pk-note | E1 | data-platform: state store | 2026-11-05 | no | X3 | P3 | SUPERSEDED-BY CF-002 / 01_A7 F16 |
| A2-103 | Cosmos is the crawl history, Nebula the content cache, and Orion and Andromeda mutually exclusive value-tiered serving indexes. | dr:D22 | E1 | indexing: serving tiers | 2026-11-05 | yes | G5 | P1 | SUPERSEDED-BY CL-007 / 01_A7 F20 |
| A2-104 | Crawl-to-retrievable latency is about 3 minutes at p50. | dr:D24 | E1 | data-platform: freshness lane | 2026-11-05 | yes | E4 | P1 | SUPERSEDED-BY CL-012 / 01_A7 F18 |
| A2-105 | KEDA scales Skeleton stages from queue pressure. | dr:D25 | E1 | data-platform: autoscaling | 2026-11-05 | yes | E2 | P2 | SUPERSEDED-BY 04_A4 F17 |
| A2-106 | Skeleton failures enter dead-letter queues for redrive. | dr:D26 | E1 | data-platform: failure handling | 2026-11-05 | yes | E4 | P2 | SUPERSEDED-BY 04_A4 F17 |
| A2-107 | S3 Express serves selected low-latency paths. | dr:D27 | E1 | data-platform: storage tiers | 2026-11-05 | yes | E1 | P2 | SUPERSEDED-BY 04_A4 re-verification table |
| A2-108 | Backfills and streaming appends coexist on the same tables. | dr:D28 | E1 | data-platform: concurrency | 2026-11-05 | yes | E2 | P1 | SUPERSEDED-BY CL-006 / 01_A7 F15 |
| A2-109 | Skeleton batches usually contain 1,000-5,000 rows. | dr:D29 | E1 | data-platform: batch size | 2026-11-05 | no | E2 | P3 | SUPERSEDED-BY 04_A4 re-verification table (PARTIAL: transcript wording ambiguous) |
| A2-110 | Simhash state from the previous crawl selects which pages are re-embedded. | dr:D30 | E1 | processing: change detection | 2026-11-05 | yes | C2 | P2 | SUPERSEDED-BY 04_A4 F16 |
| A2-111 | Reverie scheduled the Skeleton session for 5 November 2026. | dr:D31; r1128pk:EP02 | E1 | data-platform: source dating | 2026-11-05 | no | A4 | P3 | SUPERSEDED-BY 01_A7 F15 |
| A2-112 | Skeleton transforms can be written in Python or Rust, using Polars. | dr:D73 | E1 | data-platform: transform languages | 2026-11-05 | no | X3 | P3 | SUPERSEDED-BY 04_A4 F17 |
| A2-113 | The Exacluster runs Flyte orchestration on Kubernetes. | dr:D41 | E1 | model-plane: batch compute | 2025-05-15 | yes | E3 | P2 | SUPERSEDED-BY 04_A4 F8 |
| A2-114 | Alluxio caches cluster data while S3 stays authoritative. | dr:D42 | E1 | model-plane: batch storage | 2025-05-15 | yes | E3 | P2 | SUPERSEDED-BY 04_A4 F8 |
| A2-115 | Ray and KubeRay run large batch jobs on that cluster. | dr:D43 | E1 | model-plane: batch compute | 2025-05-15 | yes | E3 | P2 | SUPERSEDED-BY 04_A4 F8 |
| A2-116 | Lance separates its file, table, index and catalog specifications. | dr:D44 | E4 | data-platform: table format | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-117 | A Lance fragment groups rows across files that hold different column subsets. | dr:D45 | E4 | data-platform: table format | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-118 | LanceDB is a retrieval database built on the Lance format. | dr:D46 | E4 | data-platform: table format | rolling upstream docs | no | X3 | P3 | LEAD |
| A2-119 | Lance distributed writers generate fragments and then commit the collected metadata to one dataset. | dr:D47 | E4 | data-platform: commit protocol | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-120 | Lance column additions can link new files without copying existing data files. | dr:D48 | E4 | data-platform: schema evolution | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-121 | Lance schema changes can conflict with concurrent appends. | dr:D49 | E4 | data-platform: concurrency | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-122 | Concurrent S3-backed commits need enforced conditional writes or shared distributed coordination. | dr:D50 | E4 | data-platform: commit protocol | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-123 | S3 updates are atomic per key, not across keys. | dr:D51 | E4 | data-platform: object storage | rolling upstream docs | yes | E1 | P1 | LEAD |
| A2-124 | SQS standard queues can redeliver messages, so consumers must tolerate duplicates. | dr:D52 | E4 | data-platform: queues | rolling upstream docs | yes | E4 | P1 | LEAD |
| A2-125 | Ray batch inference can initialize a model once and reuse it across batches. | dr:D53 | E4 | model-plane: batch inference | rolling upstream docs | yes | E3 | P2 | LEAD |
| A2-126 | The Lance-Ray integration supports distributed writes, schema evolution and maintenance. | dr:D54 | E4 | data-platform: table format | rolling upstream docs | no | E1 | P2 | LEAD |
| A2-127 | The upstream Lance repository is public and Apache-2.0 licensed. | dr:D55 | E4 | data-platform: licensing | rolling | no | X3 | P3 | LEAD |
| A2-128 | Exa's verified GitHub organization publishes SDKs (exa-js, exa-py), an MCP server, benchmarks and integrations. | dr:D56; ho16-eng:07 | E1 | platform: public repos | 2026-11-29 (inventory) | no | A8 | P3 | SUPERSEDED-BY 04_A4 F21 |
| A2-129 | No public source exists for exa-d, Skeleton, Canon or Exa's production vector and BM25 engines. | dr:D59; dr:Q62 | E1 (absence) | platform: public repos | 2026-11-29 (inventory) | no | A8 | P3 | SUPERSEDED-BY 04_A4 F21 |
| A2-130 | Source keys, shard routing, dedup persistence and the commit-retry protocol are undisclosed. | dr:D60 | E1 (absence) | data-platform: internals | 2026-11-29 (sweep) | no | E4 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-131 | No source establishes a company-wide atomic release protocol across tables and serving engines. | dr:D61 | E1 (absence) | serving: publication | 2026-11-29 (sweep) | no | B3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-132 | The prior reference design's bitemporal schemas and reversible-merge protocol are proposed designs, not disclosures. | dr:D62 | E1 (absence) | knowledge: entity model | 2026-11-29 (sweep) | no | F1 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-133 | The relationship between the KE posting's engine and the datasets named in the ingestion talks is unproven. | dr:D68 | E1 (absence) | knowledge: substrate | 2026-11-29 (sweep) | no | E1 | P2 | SUPERSEDED-BY 01_A7 F4 (CF-001 open) |
| A2-134 | No source identifies Exa's deployed Ray, Lance, Spark or queue versions. | dr:D70 | E1 (absence) | data-platform: versions | 2026-11-29 (sweep) | no | X3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-135 | Present Skeleton as the later ingestion account and exa-d as a dated, earlier design. | dr:D63 | E5 | context: disclosure dating | 2026-11-28 | no | — | P2 | LEAD (E5) |
| A2-136 | Knowledge-construction requirements should be kept distinct from search-index ingestion implementation. | dr:D64 | E5 | knowledge: system boundary | 2026-11-28 | no | F1 | P2 | SUPERSEDED-BY 01_A7 F6 (CF-006 resolved) |
| A2-137 | A committed table snapshot alone does not fence obsolete transformations or coordinate remote services. | dr:D65 | E5 | serving: publication | 2026-11-28 | yes | B3 | P1 | LEAD (E5) |
| A2-138 | Column-presence metadata needs a declared validity rule, because a legitimate null is not missing work. | dr:D66 | E5 | data-platform: materialization state | 2026-11-28 | yes | E2 | P1 | LEAD (E5) |
| A2-139 | Column-backfill costs should be compared for a specified layout, not claimed universally across formats. | dr:D67 | E5 | data-platform: table format | 2026-11-28 | no | E1 | P3 | LEAD (E5) |
| A2-140 | Fragment alignment is distinct from both logical entity identity and source-revision ordering. | dr:D69 | E5 | data-platform: identity | 2026-11-28 | yes | E2 | P1 | LEAD (E5) |
| A2-141 | Canon represents each search request as a typed, serializable DAG. | dr:Q01; ho16:C13; r1120:E-canon; r1128sd:E2; src:EXA18 (part) | E1 | serving: request DAG | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-142 | Canon targets a roughly 250 ms request budget over 20+ node types. | ho16-eng:03; src:EXA18 (part) | E1 | serving: latency budget | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-143 | Canon evaluates nodes on demand and memoizes shared work within a request. | dr:Q02 | E1 | serving: memoization | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-144 | Canon runs nodes concurrently and propagates cancellation. | dr:Q03 | E1 | serving: cancellation | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-145 | Canon records structured per-invocation traces. | dr:Q04 | E1 | serving: tracing | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-146 | Canon's example graph fuses dense and sparse results by reciprocal rank fusion (k = 60 in the example). | dr:Q05; src:EXA18 (RRF k = 60 example) | E1 | serving: fusion | 2026-04-17 | yes | H3 | P2 | SUPERSEDED-BY 04_A4 F3 (the k = 60 detail was not re-checked) |
| A2-147 | Canon retries failed nodes. | dr:Q06 | E1 | serving: retries | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-148 | Canon checks that a graph covers every outcome (totality). | dr:Q07 | E1 | serving: graph validation | 2026-04-17 | yes | H2 | P2 | SUPERSEDED-BY A4-CL-10 / 04_A4 F7 |
| A2-149 | Canon's implementation language is not established. | dr:Q08 | E1 (absence) | serving: implementation | 2026-11-29 | no | X3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (re-confirmed unknown) |
| A2-150 | Request orchestration and data materialization have distinct lifecycles and recovery contracts. | dr:Q09 | E5 | serving: execution domains | 2026-11-28 | yes | H2 | P1 | LEAD (E5) |
| A2-151 | Exa built custom clustered vector retrieval rather than a managed vector product (2024 design). | dr:Q11; ho16:C11 (part); r1120:E-vector; r1128sd:E3; src:EXA07 | E1 | indexing: vector engine | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-152 | Matryoshka-trained embeddings were truncated from 4096 to 256 dimensions for serving. | dr:Q12; ho16:C11 (part); ho16-eng:01 | E1 | indexing: representation | 2024-12-17 | yes | G2 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-153 | Document vectors were binary-quantized. | dr:Q13; ho16:C11 (part) | E1 | indexing: quantization | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-154 | Query vectors stayed in floating point (asymmetric scoring). | dr:Q14 | E1 | indexing: scoring | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-155 | Dot products used register-resident lookup tables per 4-dimension query subvector. | dr:Q15 | E1 | indexing: scoring kernel | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-156 | About 100,000 clusters were probed selectively. | dr:Q16 | E1 | indexing: candidate routing | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-157 | Results were over-retrieved, then reranked with uncompressed vectors. | dr:Q17; ho16:C11 (part) | E1 | indexing: rerank | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-158 | Filters were inverted lists from value to document ids. | dr:Q18; ho16:C11 (part) | E1 | indexing: filtered ANN | 2024-12-17 | yes | G4 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-159 | Data was sharded by cluster, because graph indexes such as HNSW do not partition easily. | dr:Q19 | E1 | indexing: sharding | 2024-12-17 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-160 | The vector engine was Rust, with a C++ exception for the hot kernel. | dr:Q20 | E1 | indexing: implementation | 2024-12-17 | no | X3 | P2 | SUPERSEDED-BY 04_A4 F4 |
| A2-161 | The disclosed dimension reduction is 16x, not 20x (calculation). | dr:Q21 | E5 | indexing: representation | 2026-11-28 | no | G3 | P3 | SUPERSEDED-BY 04_A4 re-verification table (arithmetic) |
| A2-162 | The online storage hierarchy of the vector serving tier is not established. | dr:Q22 | E1 (absence) | indexing: memory hierarchy | 2026-11-29 | no | G3 | P2 | SUPERSEDED-BY 04_A4 re-verification table (unknown; partly 01_A7 F20) |
| A2-163 | Exa 2.0 reports new clustering, lexical compression and assembly optimizations in its Rust vector database. | dr:Q23 | E1 | indexing: vector engine | 2025-10-10 | yes | G3 | P2 | SUPERSEDED-BY 04_A4 re-verification table |
| A2-164 | Exa trains its own embedding and reranker models (2.0: pretrained and finetuned on H200s; 3.0: a larger embedding model). | dr:Q24; dr:Q33; dr:Q52; ho16-eng:06 (S17) | E1 | model-plane: models | 2025-05-30; 2025-10-10; 2026-10-19 | yes | G2 | P1 | SUPERSEDED-BY 04_A4 F8 (HD-9 divergence; Q-31 risk) |
| A2-165 | Exa serves BM25 from a custom, distributed, in-memory Rust engine. | dr:Q25; ho16:C12; ho16-eng:02; r1120:E-bm25; r1128sd:E4; src:EXA08 | E1 | indexing: lexical engine | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-166 | BM25 candidates come from the rarest query terms, with WAND-inspired pruning. | dr:Q26 | E1 | indexing: dynamic pruning | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-167 | Postings are grouped by term frequency. | dr:Q27 | E1 | indexing: postings layout | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-168 | Document-id gaps use a variable-length encoding. | dr:Q28 | E1 | indexing: postings compression | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-169 | Large posting lists are compressed with zstd. | dr:Q29 | E1 | indexing: postings compression | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-170 | Singleton terms are special-cased and postings share one buffer. | dr:Q30 | E1 | indexing: postings layout | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-171 | The new layout cut BM25 memory by over 50% (from over 1.8 TB per 10^9 documents) and mean latency by about 10%. | dr:Q31 | E1 | indexing: lexical memory | 2025-05-05 | yes | G1 | P2 | SUPERSEDED-BY 04_A4 F5 |
| A2-172 | Exact top-k under pruning requires valid upper bounds on unseen scores. | dr:Q32 | E5 | indexing: dynamic pruning | 2026-11-28 | yes | G1 | P1 | LEAD (E5) |
| A2-173 | Lite and Auto use the same index; Auto spends more compute on candidate generation, highlights and ranking. | dr:Q34 | E1 | serving: compute tiers | 2026-10-19 | yes | H1 | P1 | SUPERSEDED-BY CL-014 / 01_A7 F22 |
| A2-174 | Dynamic Highlights select tokens jointly across the retrieved documents by relevance and redundancy. | dr:Q36; r1128pk:EP07 | E1 | serving: highlights | 2026-08-28 | yes | H5 | P2 | SUPERSEDED-BY A4-CL-3 / 04_A4 F6 |
| A2-175 | The Dynamic Highlights preview concatenates the retrieved documents for one forward pass. | dr:Q37 | E1 | serving: highlights | 2026-08-28 | yes | H5 | P2 | SUPERSEDED-BY A4-CL-3 / 04_A4 F6 |
| A2-176 | Exa 3.0 made Dynamic Highlights generally available. | dr:Q38 | E1 | contracts: highlights availability | 2026-10-19 | yes | B1 | P1 | SUPERSEDED-BY 03_A3 F16 (CONTRADICTED: docs still mark it a beta research preview) |
| A2-177 | Exa 3.0 says highlights use about 95% fewer tokens. | src:EXA21 (Exa 3.0 part) | E1 | serving: highlights | 2026-10-19 | no | H5 | P3 | LEAD |
| A2-178 | The earlier highlights service moved from Python multiprocessing to Rust for about 4x throughput. | dr:Q39; ho16-eng:06 (S27); src:EXA21 (highlights-server part) | E1 | serving: highlights runtime | 2024-02-21 | yes | H5 | P2 | SUPERSEDED-BY 04_A4 F6 |
| A2-179 | That Rust service used Rayon for CPU parallelism and tch-rs to serve a Torch model. | dr:Q40 | E1 | serving: highlights runtime | 2024-02-21 | no | X3 | P3 | SUPERSEDED-BY 04_A4 F6 |
| A2-180 | The official JavaScript SDK ships TypeScript types and request cancellation controls. | dr:Q50 | E2 | platform: SDK | 2026-11-29 (v2.29.0) | yes | J2 | P1 | SUPERSEDED-BY CL-A3-18 / 03_A3 F34 |
| A2-181 | Aborting a client request does not by itself show that remote work or billing stopped. | dr:Q51 | E5 | agentic: cancellation and budgets | 2026-11-28 | yes | I4 | P1 | LEAD (E5) |
| A2-182 | Exa runs open, query-based evaluations graded by LLMs instead of requiring one fixed corpus. | dr:Q53; ho16-eng:06 (S18); src:EXA21 (evals part) | E1 | evaluation: method | 2025-05-30 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-183 | Exa evaluates both individual search results and downstream question answering. | dr:Q54 | E1 | evaluation: decomposition | 2025-05-30 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-184 | Exa's eval discussion acknowledges grading cost, variance, prompt sensitivity and a verification gap. | dr:Q55 | E1 | evaluation: judge limits | 2025-05-30 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-185 | WebCode separates content extraction, within-document highlights, full-web retrieval and coding-task outcomes. | dr:Q56; r1128sd:E9 | E1 | evaluation: WebCode | 2026-03-23 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-186 | WebCode scores groundedness of the evidence separately from correctness of the synthesized answer. | dr:Q57 | E1 | evaluation: groundedness | 2026-03-23 | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-187 | ATLAS tests wide and deep agentic search through entity discovery and enrichment, scored for completeness and precision, with tasks seeded from aggregate anonymized demand. | ho16-eng:06 (S19) | E1 | evaluation: agentic benchmark | 2026-10 | yes | K1 | P2 | SUPERSEDED-BY A4-CL-8 / 04_A4 F13 |
| A2-188 | The public benchmarks repo supports retrieval, RAG, extraction and controlled-agent comparisons. | dr:Q58 | E1 | evaluation: public harness | 2026-11-29 (repo read) | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-189 | The current harness supports bootstrap intervals, but its historical aggregate tables lack confidence intervals. | dr:Q59 | E1 | evaluation: public harness | 2026-11-29 (repo read) | no | K1 | P3 | SUPERSEDED-BY 04_A4 F13 |
| A2-190 | Some WebCode exports lack the licensed gold content or setup needed to run their tracks. | dr:Q60 | E1 | evaluation: public harness | 2026-11-29 (repo read) | no | K1 | P3 | SUPERSEDED-BY 04_A4 re-verification table |
| A2-191 | Exa publishes a latency utility that reports percentile timings, per-query results and success counts. | dr:Q61 | E1 | evaluation: latency measurement | 2026-11-29 (repo read) | yes | K1 | P2 | SUPERSEDED-BY 04_A4 F13 |
| A2-192 | A custom engine is the advanced path, and commodity engines suit prototypes. | dr:Q63 | E5 | context: stack framing | 2026-11-28 | no | X3 | P2 | LEAD (E5) |
| A2-193 | Exa's route topology is configurable per request (inferred from Canon and compute tiers). | dr:Q64 | E5 | serving: routing | 2026-11-28 | no | H1 | P2 | LEAD (E5) |
| A2-194 | A result can go missing at any of several stages (not crawled, blocked, misparsed, stale features, filtered, not retrieved, lost in fusion, reranked down), so each stage needs its own instrumentation. | ho16-eng:06 (framing) | E5 | evaluation: debuggability | 2026-11-16 | yes | K2 | P2 | LEAD (E5) |
| A2-195 | *(omitted from the public edition)* | — | — | — | — | — | — | — | — |
| A2-196 | *(omitted from the public edition)* | — | — | — | — | — | — | — | — |
| A2-197 | *(omitted from the public edition)* | — | — | — | — | — | — | — | — |
| A2-198 | Exa's 2024 'superknowledge' essay states the broad mission behind knowledge retrieval. | r1128sd:E11 | E1 | context: mission | 2024-07-12 | no | — | P3 | LEAD |
| A2-212 | Searches for Exa often return unrelated companies (EXA AG, ExaWizards, ExaCare, Exa Corporation). | ho16:C20; src:EXA26 | E5 | context: search hygiene | 2026-11-16 | no | — | P3 | LEAD |
| A2-213 | *(omitted from the public edition)* | ho16:C21; ho16:C22 | E5 | context | 2026-11-16 | no | — | P3 | LEAD (E5) |

### Not triaged (not claims, withheld, or excluded)

| origin | reason |
|---|---|
| ho16:C01-C05, C24 | not claims about Exa (out of scope; withheld by A1) |
| ho16:C23 | process note: a connector could not read a private repository; not a claim about Exa |
| ho16:C25 | process note; not a claim about Exa |
| dr:DX01-DX13; crawl CE01-CE12 | suggested design changes, not claims (02_A1 F2) |
| dr data caveats C01-C11; crawl open_questions (8) | caveats and open questions attached to claims; folded into the rows and Open questions, not separate claims |
| prior design-memory workload assumptions | E5 hypothetical inputs flagged do_not_attribute_to_exa; B2/A6 inputs, not claims |
| prior reference design | E5 prior design; Exa references in them trace to dr: C/D/Q ids; harvest is A6 |
| upstream reference rows (src:EXA09-EXA11; r1120:P-*; r1128sd:P1-P3) | upstream docs cited as reading pointers; no claim about Exa |
| two 2026-11-20 data files | excluded by A1; not read; see Open questions |

## Open questions

1. **Excluded 2026-11-20 files (F8).** Should a delta triage cover any technical excerpt of them? *Hedge:* treat them as out of scope; A1 judged their Exa content covered by the blog catalog, and A4 re-swept every post. §Q candidate.
2. **CL-A3-05 wording (F7).** Reword it to "reused within 60 s" at fold time. *Hedge:* B1 states the observable guarantee only. §Q candidate (coordinator).
3. **Register shape.** `claims.md` has one "owning row" column. For SUPERSEDED rows this note uses it for the *citing* row, and puts the verifying row in the status. *Hedge:* keep that convention, or add a "verified by" column at fold time. Coordinator decision.
4. **Canon's RRF k = 60** (`src:EXA18`) was not among the details 04_A4 re-checked. H3 should re-read it if a reference-product note uses the constant.
5. **Exa 3.0's "about 95% fewer tokens"** for highlights (`src:EXA21`) has no denominator. H5 should re-read it before any reference-product use.

## Spec requirements emitted

1. **REQ-A2-01 (MUST):** Every citation of an imported claim uses a prefixed, globally unique id (`dr:`, `ho16:`, `r1120:`, …). *Acceptance:* a grep of `docs/` finds no bare `C01`/`E1`-style prior-corpus id.
2. **REQ-A2-02 (MUST):** No spec section relies on an A2 row whose status is `LEAD` unless the owning row has re-verified it (status changed in `claims.md`) or the spec labels it `UNVERIFIED`. *Acceptance:* the O4 adversarial review checks every cited CL-id against the register.
3. **REQ-A2-03 (MUST):** Each owning row in the P1 worklist closes its rows (VERIFIED, CONTRADICTED, re-derived or dropped) in its note's `## Register deltas` before its design decision uses them. *Acceptance:* at the W2 wave close, no P1 row in the worklist is still `LEAD`.
4. **REQ-A2-04 (MUST):** `LEAD (E5)` rows are re-derived in the owning note from requirements and E4 sources, and appear in the spec as INFERRED or PROPOSED, never as DISCLOSED. *Acceptance:* spec label audit.
5. **REQ-A2-05 (MUST):** Vendor and third-party figures (for example D57) are never capacity or cost inputs without E1 or E4 corroboration. *Acceptance:* B2 and K4 input tables cite no E6 figure as an input.
6. **REQ-A2-06 (SHOULD):** Reference-product notes that cite 2024–2025 internals (Q11–Q31, Q39–Q40) carry the disclosure date and name the later disclosures that changed them (Q23, Q24/Q33). *Acceptance:* a date check of the reference-product notes at spec assembly.
7. **REQ-A2-07 (MUST):** SUPERSEDED rows with a qualifier (CORRECTED, CONTRADICTED, PARTIAL, date corrected) use the fresh value in the spec, not the prior one. *Acceptance:* spec values for C09–C11, C22, C26, C27/Q43 and Q38 match 03_A3/04_A4.

## Register deltas

- **Sources:** no new sources. Re-read as LEAD by 07_A2 (add 07_A2 to "cited by"): S-035, S-036, S-037 (one chapter only), S-038, S-039 and S-041 (prior private research corpus, not redistributed).
- **Claims:** see triage table (all rows). Fold each `A2-n` as one `CL-` row: `origin` = the A2 id plus its origin ids; `owning row`, `load-bearing` and `status` as given; the `priority` column goes into the notes field. Rows already present as CL-001…015 (A2-n rows whose status is `SUPERSEDED-BY CL-0nn`) should be folded as origin aliases of that CL row, not as duplicates.
- **Glossary:**
  - *Origin namespace prefix* (`dr:`, `ho16:`, `r1120:`, `r1128sd:`, `r1128pk:`, `r1118:`, `src:`): see Method.
  - *SUPERSEDED-BY*: an imported claim whose content a program row re-fetched; the superseding id is the citable one.
  - *LEAD (E5)*: prior reasoning that is re-derived, not re-fetched.
- **Conflicts:**
  - CF-A2-1 · 03_A3 CL-A3-05 ("coalesced") vs. the 03_A3 F15 doc text ("can return the same copy") and the prior C57 · resolution: reword to "reused within 60 s"; coalescing is a C6 mechanism choice · open.
  - CF-A2-2 · prior ledger class `directly_disclosed` for D57 vs. its source (a vendor customer page; caveat C05) · resolution: E6, never an input · resolved by this note.
  - CF-A2-3 · removed (out of scope for this repository).
  - CF-A2-4 · C26/Q42 "at most 100 results" vs. 03_A3 F7 (Enterprise up to 1,000) · resolution: 03_A3 · resolved.
  - CF-A2-5 · `r1128sd` access limits ("public job-board API returned HTTP 403", 2026-11-28) vs. 01_A7 F1 and LESSONS (board JSON read successfully on 2026-11-29) · resolution: the later successful read stands; record as an access-path note · resolved.
- **Open questions:** OQ-A2-1 (excluded 2026-11-20 files; F8), OQ-A2-2 (register "verified by" column), OQ-A2-3 (RRF k = 60 re-read, H3), OQ-A2-4 (the 3.0 "95% fewer tokens" figure, H5).
- **Risks:**
  - RK-A2-1 · HD-2's internal mechanisms lean on upstream Lance/S3/SQS semantics that are still LEAD (D44–D52). Mitigation: the E1 and E4 briefs list these rows explicitly.
  - RK-A2-2 · reference-product notes go stale from 2024–2025 internals. Mitigation: REQ-A2-06.
- **Design inputs:**
  - DI-A2-1 · the P1 re-verification worklist goes into the briefs of rows B1, B2, B3, C6, E1, E2, E4, G1, H2 and I4.
  - DI-A2-2 · removed (out of scope for this repository).
- **Contracts · Invariants:** none.
