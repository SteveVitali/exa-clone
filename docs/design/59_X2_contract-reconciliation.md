# 59_X2 — Contract and schema reconciliation (X2 consolidation)

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X2
**Researched:** 2026-11-30
**Author:** X2 consolidation worker (Opus 5.5, fresh context). It resumes a consolidation attempt that a usage limit stopped after it wrote ADR-069…ADR-071. This pass kept those three ADRs, revised ADR-069 in place (§2.1), and rebuilt every table below from the cluster files and the registers.
**Depends on notes:** the nine cluster files `docs/design/59_X2_reconciliation/{acquisition-storage, dataflow-index-publication, model-migration, ke-internal, ke-boundary, serving-runtime, agentic-shell, removal-compliance, frame-capacity-cost}.md`; `docs/research/_meta/X2_plan.md`; `docs/adr/ADR-001…ADR-071`; the registers `conflicts.md`, `open-questions.md`, `contracts.md`, `invariants.md` and `glossary.md` (snapshot 2026-11-30, 224 CF, 431 OQ, 377 CT, 191 INV rows); `docs/synthesis/Y2_contracts-and-hld-v1.md` §4–§8 and §10; ledger §Q (Q-7, Q-25, Q-26, Q-37, Q-38, Q-39, Q-41) and row X2; `11_B1` D10 (the freshness table); `20_C6` F4 and its Search walkthrough (for CF-067 and CF-068 only). `58_X1` is read through the cluster files, which cite it per walk.
**Confidence overall:** high for coverage, ownership and the invariant verdicts, which are mechanical merges with every disagreeing row read by hand. Medium for the numbers: they stay E5 until worksheet v2 is regenerated and v0 measures them.

**Evidence class:** E5 throughout (our analysis over the program's own files; no new external facts). **Retrieved:** 2026-11-30T08:06:48Z (register and cluster-file snapshot).

**Rulings applied:** Q-38 (HLD v1 is the frozen frame; it changes only through ADRs, and §7 lists every change for HLD v2), Q-39(a)–(d), Q-41(a)–(f), Q-7 (language-neutral: technologies appear only as roles), Q-37 (no local absolute paths), Q-25 and Q-26 (G2 is non-blocking; drafting proceeds on the recorded defaults).

## Verdict

1. **X2's question is answered.** Every item, contract and invariant in the plan has exactly one disposition.
   - **Items.** 520 item ids (445 distinct issues once the 75 alias pairs are merged) were disposed of in nine clusters, under 68 cluster ADRs.
   - **ADRs.** Five consolidator ADRs follow: ADR-069…ADR-071 from the interrupted pass, and ADR-072 and ADR-073 from this one. That makes **73 ADRs (ADR-001…ADR-073), all `Proposed`**. G2 ratifies them (Q-26).
2. **One register of cross-plane interfaces, one owner each (§2).**
   - **379 contracts:** CT-001…CT-377, plus CT-378 (`EntityPageRender` + `RenderProgress`) and CT-379 (the J1 spend- and envelope-lease API).
   - **No contract has no owner, and none has two.** The register's producer cell named no ledger row on 97 rows and two or more on 40, so 137 producer cells change.
   - **ADR-069** fixes one ownership rule and makes seven owner rulings. It folds 24 contract deltas that one cluster's ADR imposed on a contract that another cluster owns. This pass found five of those deltas.
3. **Every open conflict and routed open question is disposed of (§3).**
   - **Counts.** 149 CF rows: (a) 134, DI 6, (b) 6, (d) 3. 149 OQ rows: (a) 94, (b) 25, (d) 29, (c) 1.
   - **What the clusters missed.** Re-running the selection rules against the registers found two `resolved` CF rows that still asked a frozen B row to ratify them. No cluster carried them: CF-067 and CF-068, now ratified by **ADR-072**. The check also found one false-positive routing (OQ-296, whose resolver "G2" is the embeddings row, not the gate).
   - **Hand-offs.** All 95 cross-cluster hand-off rows were checked against the receiving ADR: 50 landed, 15 are consistent by construction, 10 are folded by ADR-069…ADR-071, 13 are closed by **ADR-073**, and 7 wait for worksheet v2.
4. **The invariants hold end to end, with one exception that has a fix (§4).**
   - **Verdicts.** Of INV-1…INV-191, 91 hold as written, 99 hold once a named ADR lands, and **INV-191 fails today**. Its K4 unit costs are arithmetic outside the worksheet. It holds once ADR-054 regenerates the worksheet and ADR-055 pins the price-book version.
   - **Ratified.** Every candidate is ratified. INV-140 is rejected as a separate row and merged into INV-58 (b); INV-182 is merged into INV-180.
   - **New.** Two invariants are added: INV-192 (lift restores reachability) and INV-193 (AI-use reservation).
5. **The rulings are applied.**
   - **Q-39.** (a) is ADR-003, (b) ADR-040, (c) ADR-014 and (d) ADR-030.
   - **Q-41.** (a), (b) and (d) are recorded by ADR-067, (c) by ADR-054 and (e) by ADR-068. The nine (f) working defaults are ADR-048, ADR-052, ADR-056, ADR-057, ADR-058, ADR-061, ADR-062, ADR-063 and ADR-064.
   - **Q-25.** No item contradicts a ruled HD or §Q entry, so no Q-25 interrupt arises. One agreed HD's *text* does change: **HD-10 gains one stated exception** (removal state is held by a cross-region quorum, ADR-048), and it is put to G2 with Q-41(f) item 1 (§6 A1).
6. **What is left.**
   - **Worksheet v2 (ADR-054).** Every cluster's DI deltas are in, and ADR-071 says how the five overlapping pairs combine. The regeneration is unblocked, but this row does not run it, because it edits `docs/design/capacity/`, which is outside this brief. It is the coordinator's next unit before Y13 (Open questions 1).
   - **G2 (§6).** The batch is 9 working defaults and 1 interpretation to ratify, 2 low-stakes ratifications, 24 decisions with recorded defaults (covering 29 register rows), 4 counsel items, 14 confirmations (11 from the clusters, 3 from X2), one Q-12 probe grant, and one informational item.
   - **HLD v2 (§7).** Y13 has the full list of HLD v1 changes.
7. **Where the risk concentrates.** The clusters already named these risks, and X2 confirms them:
   - **INV-4 at derived copies.** Removal fails through copies the deny set never sees. ADR-049 closes those paths, and the field-level filter depends on ADR-026's per-field provenance, with whole-page suppression as the fallback.
   - **Model-set binding during an embedding cutover.** ADR-016 and ADR-034 must be ratified together (Rule T).
   - **T2 RAM at ≈ 98–99%.** ADR-014 sets the tally, and ADR-071 §5 forbids spending the last 1% silently.

## 1. Method and coverage checks

**How the merge was done (E5).** Each cluster file's disposition, ratify-or-close, interface, invariant, hand-off and requirements tables were parsed mechanically. Every row on which two sources disagreed was then read by hand. The partition was checked against the plan and the registers:

| Check | Result |
|---|---|
| Plan partition reproduced from `X2_plan.md` §3 | 520 item ids (CF 149, OQ 149, X1 65, synthesis 139, §Q 18); CT-001…CT-377 in 9 owner sets; INV-1…INV-191 in 9 sets. No duplicates |
| Every plan item found in its cluster's disposition table, in the right cluster | 520 of 520. CF-123 also appears, as a ratified closure (serving-runtime) |
| Every CT in exactly one cluster owner table | 377 of 377, plus CT-X2-KB-01 (ke-boundary; now CT-378) |
| Every INV in exactly one cluster invariant table | 191 of 191 |
| CF rows whose status does not begin with `resolved` (the plan's rule) | 149, all of them plan items |
| OQ rows routed to X2, the coordinator, the operator or G2 and still open | 150: 149 plan items plus OQ-296 (§3.4) |
| `resolved`, `answered` or `ruled` rows whose text still asks X2, B1 or B3 to ratify, confirm, close or apply | 31 rows (19 CF, 12 OQ). 29 are carried by a cluster's ratify-or-close list (§3.5) or by ADR-068 (CF-194). CF-067 and CF-068 were carried by none (§3.4, ADR-072) |
| X1-gap register aliases (OQ-392…OQ-432, CF-208…CF-229) | every row named in a cluster file. CF-200 is `resolved` by `55_K4` and asks nothing of X2 |
| Cluster REQ ids | 76 (acquisition-storage 14, dataflow 15, model-migration 15, serving-runtime 14, removal-compliance 7, frame-capacity-cost 11). Three clusters emit none. They are renumbered REQ-X2-01…76 in plan order. No ADR cites a cluster-local id except ADR-070 (REQ-X2-RC-05 = REQ-X2-63) |
| ADR numbering | ADR-001…ADR-073, contiguous, no reuse. The template's mandatory revisit trigger is present in all 73 |

**Use of the interrupted pass's drafts.** The earlier attempt left draft generators and tables in its own scratch space. This pass reran its own parsers instead of trusting them. Its owner rulings, invariant counts and REQ renumbering were reproduced exactly. Four of its counts were wrong or incomplete, and ADR-069 is corrected in place:
- the producer-cell counts are 97 role-only and **40** multi-row. It said 43. Counting ledger-row tokens strictly gives 40, because "Q-38 C5" in CT-016's cell and "CT-E4-6" in CT-158's are not ledger rows;
- the producer and owner-row columns disagree on **27** rows, of which 21 resolve under ADR-069's cases and 6 need a ruling;
- **five** further cross-cluster contract deltas (CT-016, CT-074, CT-108, CT-226, CT-375) and a second CT-086 delta were missing from its Decision 4;
- the "21 ids in two files" count is 22 table rows naming 26 contracts.

ADR-070 and ADR-071 were checked figure by figure and kept unchanged:
- **ADR-070:** the 91 / 99 / 1 verdict split, the candidate count (173) and the merge pairs;
- **ADR-071:** 73.9 + 48 + (41 − 3.2) ≈ 159.7 TB per copy; ≈ 24 KV nodes at 6.77 TB per node; 8 KE nodes × 150 h ≈ $15.3k; DI-334 ≈ 1.9 B/doc × 3.21×10⁹ ≈ 5.7 GiB, which gives 709.4 of 717 GiB.

## 2. Master cross-plane interface register

### 2.1 The ownership rule and what changed

**Rule (ADR-069 D1).** A contract's owner is the one ledger row that emits it in production and answers for its schema version and its compatibility promise. Rows that wrote its normative text or define a format it uses are recorded as text rows or format rows, never as owners. The rule settles the recurring cases:
- a public API surface belongs to the runtime plane that executes it;
- a registry artifact belongs to its registry row;
- a many-emitter intake or telemetry schema belongs to its admitting row;
- an E2-executed derived column belongs to its definition row;
- an artifact built in another row's format belongs to the builder;
- a request-time IR belongs to the row that builds it;
- superseded, merged and alias rows have no separate owner and resolve to their successor.

**Owner rulings (ADR-069 D2).** These are the rows where the cluster tables disagreed or broke the rule:

| CT | Ruling |
|---|---|
| CT-306 `DocEmbedding` / `PassageEmbedding` | **G2**, not E2 (consistent with CT-298 → G1) |
| CT-316 `FilterSpec` | **H1**, not G4 |
| CT-281 `CodeIntent` | **H1**; I5 is the text row |
| CT-286 `package_demand` | **H1**; I5 is the text row |
| CT-283 `ReleaseEvent → RecrawlRequest` | **I5**; F2's adapter executes it |
| CT-348 online quality aggregates | **K1**; H2 emits |
| CT-214 F6 gate record | **K1**, merged into CT-345 |

**New rows (ADR-069 D3).**
- **CT-378** `EntityPageRender` + `RenderProgress` (owner G5; ADR-026) carries `fields[].support_sources` with the URL-derived probe keys and `render_deny_epoch`.
- **CT-379** is the J1 spend- and envelope-lease API (owner J1), the J1 side of CT-271.

**Folded deltas (ADR-069 D4).** Twenty-four contracts take a change from another cluster's ADR. They are flagged **D** below. This pass found five of them: CT-016 (cancel between decode steps, ADR-044 §4), CT-074 (vendor dedup row, ADR-031 (ii)), CT-108 (quota on CT-293's channel, ADR-041 §8), CT-226 (S2 sheds on H2's signal, ADR-041 §7) and CT-375 (Websets ceilings, ADR-043 §1). It also found CT-086's `audit` reason (ADR-024 §5).

**Flags.**
- **R0:** the register's producer cell named no ledger row (97 rows).
- **R2:** the register's producer cell named two or more rows (40 rows).
- **S:** placed by seam (15).
- **X:** ADR-069 owner ruling (7).
- **D:** cross-cluster delta folded (23 rows, plus CT-378's own).
- **N:** new row (2).

After the merge, **no row has zero owners or two**, so the "no owner / two owners" flag the X2 row asks for is empty. R0 and R2 mark the register cells that the fold must replace.

**Owners by stream:**

| Stream | F | I | H | E | K | C | G | J | D | B | L | O |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Contracts owned | 62 | 61 | 44 | 44 | 40 | 38 | 32 | 27 | 19 | 3 | 1 | 1 |

The other seven rows are superseded and resolve to a successor.

**Reading the table.** "Cluster" is the X2 cluster that settled the row: AS acquisition-storage, DIP dataflow-index-publication, MM model-migration, KI ke-internal, KB ke-boundary, SR serving-runtime, AG agentic-shell, RC removal-compliance, FCC frame-capacity-cost. "X2 status" is the cluster's verdict word with the ADRs that its row cites, plus "Δ" for a folded delta. The full consumer lists and key semantics stay in the cluster files' owner tables and in the contracts register.

### 2.2 The register (CT-001…CT-379)

| CT | Interface | Owner | Cluster | X2 status (ADR) | Flags |
|---|---|---|---|---|---|
| CT-001 | `POST /search` (observed Exa surface) | **H2** | SR | observed surface; normative → CT-027 | R0 |
| CT-002 | `POST /contents` (observed) | **H2** | SR | observed surface; normative → CT-029 | R0 |
| CT-003 | Search SSE stream (observed) | **I1** | SR | observed surface; normative → CT-028 | R0 |
| CT-004 | Entity payload (message; `03_A3` observed surface) | **—** | KB | superseded → CT-039 | R0 |
| CT-005 | `POST /findSimilar` (observed, deprecated) | **H3** | SR | observed surface; normative → CT-030 | R0 |
| CT-006 | `POST /answer` (+SSE), observed Exa surface | **I1** | AG | observed surface; normative → CT-031 | R0 |
| CT-007 | Agent runs API, event stream and replay, observed | **I4** | AG | observed surface; normative → CT-032 | R0 |
| CT-008 | Websets API, observed | **I3** | AG | observed surface; normative → CT-033 (Imports: CT-034) | R0 |
| CT-009 | Websets events and webhooks, observed | **I3** | AG | observed surface; normative → CT-035 | R0 |
| CT-010 | Search Monitors API and webhook payloads, observed | **I3** | AG | observed surface; normative → CT-036 | R0 |
| CT-011 | Batch API (beta), observed | **I4** | AG | observed surface; normative → CT-054 | R0 |
| CT-012 | Error envelope and `x-request-id`, observed | **—** | AG | superseded → CT-041 | R0 |
| CT-013 | Admission and region headers, observed | **J1** | AG | observed surface; normative → CT-042, CT-044 | R0 |
| CT-014 | Team keys API, observed | **J2** | AG | observed surface; normative → CT-052 | R0 |
| CT-015 | MCP tool surface, observed | **—** | AG | superseded → CT-050 | R0 |
| CT-016 | Model gateway API: one envelope with typed profiles … | **E3** | MM | proposed (ADR-018, ADR-019); Δ ADR-044 (ADR-069 D4) | D |
| CT-017 | Version index `(url_key, t_fetch desc)` → payload ref … | **E1** | AS | amended (ADR-001, ADR-007) | R0 |
| CT-018 | Demand aggregate feed family … | **H2** | AS | amended (ADR-002, ADR-006) | R0 S |
| CT-019 | *(omitted from the public edition)* | — | FCC | — | — |
| CT-020 | *(omitted from the public edition)* | — | FCC | — | — |
| CT-021 | `ObservationCommitted` / `HeadAdvanced` | **E1** | AS | alias; merged into CT-074 (ADR-001) | R0 |
| CT-022 | `EntityRevisionCommitted(entity, prev, new, changed_fields)` (`08_A6`) | **—** | KB | superseded → CT-069 (ADR-026) | R0 |
| CT-023 | `ReleasePublished(release_id, generation, epoch, input_cut, handles …` | **G5** | DIP | reconciled | R0 |
| CT-024 | Entity-page feed version fields … | **—** | KB | superseded → CT-069 (ADR-026, ADR-028) | R0 |
| CT-025 | Agent Monitors API (`/agent/monitors` and sub-routes) | **I2** | AG | confirmed | R0 S |
| CT-026 | Beta-gating header `<P>-Beta` (alias `Exa-Beta`) | **J1** | AG | confirmed | R0 |
| CT-027 | `POST /search`, all tiers | **H2** | SR | amended (ADR-032, ADR-035, ADR-038) | R0 |
| CT-028 | Search SSE stream | **I1** | SR | confirmed (ADR-033) | R0 |
| CT-029 | `POST /contents` | **H2** | SR | amended (ADR-037) | R0 |
| CT-030 | `POST /findSimilar` (C1) | **H3** | SR | amended (ADR-035) | R0 |
| CT-031 | `POST /answer` plus SSE | **I1** | AG | amended (ADR-047) | R0 |
| CT-032 | Agent runs API plus events | **I4** | AG | amended (ADR-044, ADR-045) | R0 |
| CT-033 | Websets API | **I3** | AG | amended (ADR-043, ADR-044) | R0 |
| CT-034 | Imports API (C1) | **I3** | AG | confirmed (ADR-043) | R0 |
| CT-035 | Websets events and webhooks | **I3** | AG | amended (ADR-044) | R0 |
| CT-036 | Search Monitors API and webhook payloads (C1) | **I3** | AG | confirmed | R0 |
| CT-037 | Websets monitors API (C1) | **I3** | AG | amended (ADR-044) | R0 |
| CT-038 | Snapshot read mode (C2) | **H2** | AS | amended (ADR-007) | R0 S |
| CT-039 | Entity payload and entity-page namespace (`compat`/`extended`) | **F5** | KB | ratified (ADR-028, ADR-029) | R0 |
| CT-040 | Vertical view-shape declaration … | **F5** | KB | ratified | R0 |
| CT-041 | Error registry and per-surface serialisers | **J1** | AG | amended (ADR-041) | R0 |
| CT-042 | Request identity, tracing, timing and region headers | **J1** | AG | confirmed (ADR-041) | R0 |
| CT-043 | Metering event | **J1** | AG | amended (ADR-043, ADR-045) | R0 |
| CT-044 | Admission headers and limits | **J1** | AG | amended (ADR-043) | R0 |
| CT-045 | `Idempotency-Key` | **I4** | AG | confirmed | R0 |
| CT-046 | List envelope and cursor | **J2** | AG | confirmed | R0 |
| CT-047 | Canonical job model, state machine and event log | **I4** | AG | amended (ADR-040, ADR-043, ADR-044, ADR-045) | — |
| CT-048 | Warnings and notices registry | **B1** | SR | amended (ADR-035, ADR-037, ADR-038) | R0 |
| CT-049 | Lifecycle, beta and deprecation annotations and headers | **J1** | AG | confirmed | R0 |
| CT-050 | MCP tool surface (C1) | **J2** | AG | amended (ADR-042) | R0 |
| CT-051 | SDK surface (C1) | **J2** | AG | confirmed (ADR-042) | R0 |
| CT-052 | Team keys API (thin) | **J2** | AG | amended (ADR-040) | R0 |
| CT-053 | Compliance and residency profiles (ZDR C1; region C2; HIPAA-like C3) | **J1** | RC | reconciled | R0 S |
| CT-054 | Batch API (C2) | **I4** | AG | confirmed | R0 |
| CT-055 | Removed endpoints (`410 ENDPOINT_REMOVED`) | **J1** | AG | confirmed (ADR-042) | R0 |
| CT-056 | Connect tool registry (C2) | **I4** | AG | confirmed (ADR-047) | R0 |
| CT-057 | Knowledge-query cursor, version-pinned (`11_B1`) | **—** | KB | superseded → CT-072 | — |
| CT-058 | Response-profile header `<P>-Profile` | **J1** | AG | confirmed | R0 |
| CT-059 | Release header and pin | **H2** | SR | confirmed | R0 |
| CT-060 | Webhook delivery policy | **I4** | AG | confirmed | R0 |
| CT-061 | `QueryClassification` | **H1** | SR | amended (ADR-032) | — |
| CT-062 | Routing policy artifact / `PlanTemplate` | **H1** | SR | amended (ADR-032) | — |
| CT-063 | Search notice codes (additions) | **B1** | SR | confirmed (ADR-035) | R0 |
| CT-064 | Capacity worksheet … | **B2** | FCC | amended (ADR-054, ADR-055, ADR-063, ADR-066) | — |
| CT-065 | Read-set token | **H2** | SR | amended (ADR-016, ADR-028, ADR-034); Δ ADR-018 (ADR-069 D4) | R0 D |
| CT-066 | Web release manifest + registry (P1–P7) | **G5** | DIP | amended (ADR-010, ADR-011, ADR-013, ADR-015, ADR-016, ADR-026) | — |
| CT-067 | KE commit timestamp, watermark, `t_safe`, promotion record | **F5** | KB | ratified (ADR-028, ADR-030) | — |
| CT-068 | FC-1 docs → KE change feed | **E2** | KB | ratified (ADR-031); Δ ADR-049 (ADR-069 D4) | D |
| CT-069 | FC-2 `EntityRevisionCommitted` / entity-page feed | **F5** | KB | ratified (ADR-026) | R0 |
| CT-070 | View-shape consistency fields + live-store render contract (FC-3, FC-4) | **F5** | KB | ratified | R0 |
| CT-071 | Suppression record, deny epoch, acknowledgement protocol | **K3** | RC | frozen + additive enum (Q-38 C6) (ADR-048) | — |
| CT-072 | KE enumeration cursor | **F5** | KB | ratified (ADR-028, ADR-044) | — |
| CT-073 | Change-feed cursor and checkpoint; external token for Agent Monitors … | **E4** | DIP | reconciled (ADR-010) | R2 |
| CT-074 | `ObservationCommitted` (+ head advance), a pointer to the committed … | **E1** | AS | amended (ADR-001, ADR-005, ADR-006); Δ ADR-031 (ADR-069 D4) | R0 D |
| CT-075 | Replica and region activation report | **G5** | DIP | amended (ADR-010); Δ ADR-016 (ADR-069 D4) | R0 D |
| CT-076 | Monitor window cursor | **I3** | AG | confirmed | — |
| CT-077 | `UrlCandidate` | **C1** | AS | confirmed (ADR-010) | R2 |
| CT-078 | URL registry + change feed | **C1** | AS | confirmed (ADR-050) | — |
| CT-079 | Frontier dispatch `GetReady` + checkout TTL | **C1** | AS | amended (ADR-006) | — |
| CT-080 | Alias / equivalence edges | **C1** | AS | confirmed | — |
| CT-081 | Normalisation policy artefact | **C1** | AS | confirmed | — |
| CT-082 | Host/domain discovery record | **C1** | AS | confirmed (ADR-012) | — |
| CT-083 | Owner push intake (extension tier C1) | **C1** | AS | amended (ADR-006) | — |
| CT-084 | Schedule fields in the registry | **C2** | AS | amended (ADR-006) | — |
| CT-085 | Change-and-value model | **C2** | AS | confirmed (ADR-006) | — |
| CT-086 | `RecrawlRequest` | **C2** | AS | confirmed; Δ ADR-024, ADR-050, ADR-051 (ADR-069 D4) | R2 D |
| CT-087 | Budget plan and class ledger | **C2** | AS | amended (ADR-004, ADR-006) | — |
| CT-088 | `ServedDocAggregate` (refines CT-018) | **H5** | AS | amended (ADR-006) | R2 |
| CT-089 | `crawl_class`, `sched_reason`, `lane_hint` | **C2** | AS | amended (ADR-006) | — |
| CT-090 | Fetch permit | **C4** | AS | amended (ADR-003) | — |
| CT-091 | Gateway fetch API | **C4** | AS | amended (ADR-003, ADR-004) | R0 |
| CT-092 | `FetchOutcome` | **C4** | AS | amended (ADR-003, ADR-005) | — |
| CT-093 | Host/address feedback | **C4** | AS | confirmed (ADR-003) | — |
| CT-094 | Identity registry + public artefacts | **C4** | AS | confirmed | R2 |
| CT-095 | Attempt log | **C4** | AS | amended (ADR-002) | — |
| CT-096 | vbucket assignment table | **C4** | AS | confirmed | R0 |
| CT-097 | `RenderRequest` | **C5** | AS | confirmed | R2 |
| CT-098 | `RenderGrant` | **C5** | AS | amended (ADR-004) | R0 |
| CT-099 | `RenderOutcome` | **C5** | AS | amended (ADR-001) | — |
| CT-100 | Render policy per host template | **C5** | AS | amended (ADR-004) | — |
| CT-101 | Paired comparison record | **C5** | AS | confirmed | R2 |
| CT-102 | Render budget ledger | **C5** | AS | confirmed (ADR-004) | — |
| CT-103 | Render capacity/latency record | **C5** | AS | amended (ADR-004) | — |
| CT-104 | `Resolve` | **C6** | AS | amended (ADR-003, ADR-005) | — |
| CT-105 | Flight protocol | **C6** | AS | confirmed | — |
| CT-106 | Head-admission record | **C6** | AS | amended (ADR-002) | — |
| CT-107 | Live-fetch signals | **C6** | AS | amended (ADR-002) | — |
| CT-108 | Live quota config | **J2** | AS | confirmed; Δ ADR-041 (ADR-069 D4) | R2 S D |
| CT-109 | `ContentDocument` artifact | **D1** | DIP | amended (ADR-010, ADR-011) | — |
| CT-110 | `TextRendering` | **D1** | DIP | reconciled | — |
| CT-111 | `ContentInsufficiency` signal | **D1** | DIP | reconciled (ADR-011) | — |
| CT-112 | Extractor definition registry | **D1** | DIP | amended (ADR-009, ADR-011) | — |
| CT-113 | `SpanLocator` | **D1** | DIP | reconciled | — |
| CT-114 | Template profile store | **D1** | DIP | reconciled | — |
| CT-115 | `DocEvidence` | **D2** | DIP | reconciled | — |
| CT-116 | `DocMetadata` | **D2** | DIP | amended (ADR-009, ADR-012) | — |
| CT-117 | `MentionSet` | **D2** | DIP | reconciled | — |
| CT-118 | `HostProfile` | **D2** | DIP | amended (ADR-012) | — |
| CT-119 | Alias dictionary (table; one contract with CT-186) | **F3** | KI | contract fixed (ADR-022) | R2 S |
| CT-120 | Category taxonomy + public mapping | **D2** | DIP | reconciled | — |
| CT-121 | Metadata definition registry | **D2** | DIP | reconciled | — |
| CT-122 | `SelectionVerdict` | **D3** | DIP | amended (ADR-010) | — |
| CT-123 | `DupCluster` + change feed (`canonical_changed`) | **D3** | DIP | amended (ADR-008) | — |
| CT-124 | `HostQuality` | **D3** | DIP | amended (ADR-012) | — |
| CT-125 | `TierPlan` | **D3** | DIP | reconciled | — |
| CT-126 | `SafetyLabels` | **D3** | DIP | reconciled | — |
| CT-127 | Policy-suppression request | **D3** | RC | reconciled | S |
| CT-128 | Selection definition registry | **D3** | DIP | reconciled | — |
| CT-129 | Blob read `get(ref)` | **E1** | AS | amended (ADR-001) | — |
| CT-130 | Table cut record | **E1** | AS | confirmed | — |
| CT-131 | Table commit operation | **E1** | AS | confirmed (ADR-001) | — |
| CT-132 | Retention root registration | **E1** | AS | amended (ADR-007) | R2 |
| CT-133 | Purge execution order + per-class receipt entry | **E5** | RC | reconciled | R2 |
| CT-134 | Derived-column registry + desired-generation register (the DAG) | **E2** | DIP | amended (ADR-010, ADR-011, ADR-016, ADR-020, ADR-049) | — |
| CT-135 | Work descriptor | **E2** | DIP | reconciled (ADR-019) | — |
| CT-136 | Candidate output (row-id-tagged column file + sidecar) | **E2** | DIP | reconciled | — |
| CT-137 | Binding and fragment summary | **E2** | DIP | amended (ADR-011) | — |
| CT-138 | Derivation completion (version ranges + per-view completion) | **E2** | DIP | amended (ADR-011) | — |
| CT-139 | Impact plan | **E2** | DIP | reconciled (ADR-017) | — |
| CT-140 | Lineage query + run events | **E2** | DIP | amended (ADR-015) | — |
| CT-141 | Model registry entry: content-addressed, licence-gated, mirrored per … | **E3** | MM | proposed (ADR-020) | — |
| CT-142 | Serving profile: model + task, template, truncation, batching, engine … | **E3** | MM | proposed | — |
| CT-143 | Runtime descriptor … | **E3** | MM | proposed (ADR-020) | — |
| CT-144 | Model set `M`: content-addressed set of roles | **E3** | MM | proposed (ADR-016, ADR-018) | R2 |
| CT-145 | Regional readiness report (`servable ∧ floor_met` per M per region) | **E3** | MM | proposed (ADR-017, ADR-020) | — |
| CT-146 | Batch execution contract … | **E3** | MM | proposed (ADR-019) | — |
| CT-147 | Pool pressure (age-based signal) | **E3** | MM | proposed (ADR-019) | — |
| CT-148 | GPU usage record per owner | **E3** | MM | proposed (ADR-017, ADR-019) | — |
| CT-149 | Commit announcement (doorbell) | **E4** | DIP | reconciled (ADR-010) | R0 |
| CT-150 | Keyed feed log | **E4** | DIP | amended (ADR-010) | R0 |
| CT-151 | Work-queue contract | **E4** | DIP | amended (ADR-010); Δ ADR-019 (ADR-069 D4) | D |
| CT-152 | Pressure register | **E4** | DIP | amended (ADR-010, ADR-011); Δ ADR-019 (ADR-069 D4) | D |
| CT-153 | Outbox relay | **E4** | DIP | reconciled | R2 |
| CT-154 | Replication stream + replicated cut | **E4** | DIP | reconciled (ADR-015) | R0 |
| CT-155 | Broadcast table | **E4** | DIP | reconciled (ADR-048) | R2 |
| CT-156 | Propagation stamps | **E4** | DIP | amended (ADR-010, ADR-011) | R0 |
| CT-157 | Migration record: fenced CAS + `op_id`, ≤ 2 live versions, modes … | **E5** | MM | proposed (ADR-016, ADR-017) | — |
| CT-158 | Migration events (via the CT-153 outbox; at-least-once, stable ids) | **E5** | MM | proposed (ADR-016) | — |
| CT-159 | Repair order: defect predicate, containment, scope, materiality; KE … | **E5** | MM | proposed (ADR-020) | — |
| CT-160 | Removal closure `closure(scope, basis)` | **E5** | RC | amended (ADR-049) | — |
| CT-161 | Copy-class registry | **E5** | RC | amended (ADR-049) | — |
| CT-162 | Purge plan and receipt | **E5** | RC | amended (ADR-049, ADR-053) | — |
| CT-163 | PurgeLog | **E5** | RC | reconciled (ADR-048) | — |
| CT-164 | Derived suppression request | **E5** | RC | reconciled | — |
| CT-165 | Schema version register: live versions, readers, oldest live root | **E5** | MM | proposed (ADR-016) | — |
| CT-166 | Type, predicate, datatype, vocabulary and view registry | **F1** | KI | proposed (ADR-023) | — |
| CT-167 | Claim + evidence tables | **F2** | KI | amended (ADR-021) | R2 |
| CT-168 | Mention table | **F2** | KI | proposed (ADR-021) | — |
| CT-169 | Membership + resolution decision tables | **F3** | KI | alias; subsumed by CT-183 (ADR-022) | R2 |
| CT-170 | Statement table + current-value projection | **F4** | KI | proposed (ADR-023) | R2 |
| CT-171 | Entity revision record | **F4** | KI | proposed (ADR-023) | R2 |
| CT-172 | Projection spec | **F1** | KI | proposed | R2 |
| CT-173 | Source mapping | **F2** | KI | proposed | R2 |
| CT-174 | `AssertionSet` (commit unit) | **F2** | KI | ratified (ADR-021) | — |
| CT-175 | Task-template registry | **F2** | KI | proposed (ADR-060) | — |
| CT-176 | Wrapper profile | **F2** | KI | proposed (ADR-060) | — |
| CT-177 | Delivery manifest + acceptance | **F2** | KI | proposed (ADR-031) | — |
| CT-178 | Licence policy record | **F2** | KI | amended (ADR-021, ADR-023) | — |
| CT-179 | Extraction work item + budget ledger | **F2** | KI | amended (ADR-025) | — |
| CT-180 | Extraction telemetry | **F2** | KI | proposed | — |
| CT-181 | Resolution policy registry `policy@v` | **F3** | KI | amended (ADR-022, ADR-023, ADR-024) | — |
| CT-182 | Identifier-scheme semantics | **F3** | KI | proposed | — |
| CT-183 | Identity tables … | **F3** | KI | ratified (ADR-022) | — |
| CT-184 | Identity change events (on CT-073) | **F3** | KI | proposed | — |
| CT-185 | Resolve API (internal, read-only) | **F3** | KI | proposed (ADR-030) | — |
| CT-186 | Alias dictionary | **F3** | KI | merged → CT-119 (ADR-022) | — |
| CT-187 | Entity-link rows `(doc_key, entity_id, role, confidence, ke_cut)` | **F3** | KB | ratified (ADR-027) | — |
| CT-188 | Review queue + lock contract | **F3** | KI | proposed (ADR-063) | — |
| CT-189 | ER telemetry | **F3** | KI | proposed (ADR-022) | — |
| CT-190 | Resolution work item | **F3** | KI | proposed (ADR-022) | — |
| CT-191 | Truth-policy registry `policy@v` | **F4** | KI | proposed (ADR-024, ADR-051) | — |
| CT-192 | Source registry + trust table `trust@v` | **F4** | KI | proposed (ADR-024, ADR-060) | — |
| CT-193 | Structural copy groups `groups@g` | **F4** | KI | ratified (ADR-023) | — |
| CT-194 | Statistical dependence table `dep@v` | **F4** | KI | proposed (ADR-023) | — |
| CT-195 | Statement build API | **F4** | KI | proposed (ADR-022) | — |
| CT-196 | Explanation record + `Explain` | **F4** | KI | proposed (ADR-023) | — |
| CT-197 | Freshness sidecar | **F4** | KI | ratified (ADR-023) | — |
| CT-198 | Truth telemetry | **F4** | KI | proposed | — |
| CT-199 | Anomaly signals (`SplitHint`, `MappingHint`) | **F4** | KI | proposed | — |
| CT-200 | Truth work item | **F4** | KI | proposed (ADR-023) | — |
| CT-201 | KQ plan IR | **F5** | KB | ratified (ADR-028) | R2 |
| CT-202 | `KEQuery` RPC | **F5** | KB | ratified (ADR-028, ADR-030); Δ ADR-018 (ADR-069 D4) | R0 D |
| CT-203 | Plan explain record | **F5** | KB | ratified | R0 |
| CT-204 | KE statistics catalogue | **F5** | KB | ratified (ADR-028) | R0 |
| CT-205 | Watermark table / safe-time service | **F5** | KB | ratified (ADR-028, ADR-030) | R0 |
| CT-206 | Promotion and activation records | **F5** | KB | ratified | R0 |
| CT-207 | FC-4(d) entity-document feed | **F5** | KB | ratified (ADR-026); Δ ADR-018, ADR-049 (ADR-069 D4) | R0 D |
| CT-208 | Listing plan + render contract (view c) | **F5** | KB | ratified | R0 |
| CT-209 | `GroundedCriteria` | **F5** | KB | ratified | R0 |
| CT-210 | Live-store contract (FC-3) | **F5** | KB | ratified | R0 |
| CT-211 | Label record and store | **F6** | KI | proposed (ADR-024) | — |
| CT-212 | Audit task feed | **F6** | KI | proposed (ADR-063) | — |
| CT-213 | Gate definition registry (KE artifact kinds) | **F6** | KI | amended (ADR-024) | — |
| CT-214 | Gate record (F6) | **K1** | FCC | merged → CT-345 (ADR-065) | R2 S X |
| CT-215 | Quality estimates feed | **F6** | KI | proposed (ADR-024) | — |
| CT-216 | KE golden query suite and reference answers | **F6** | KI | proposed (ADR-024) | — |
| CT-217 | Quality hints | **F6** | KI | proposed (ADR-006, ADR-024) | — |
| CT-218 | `RouterRelease` | **H1** | SR | confirmed (ADR-018, ADR-032) | — |
| CT-219 | `QueryInterpretation` | **H1** | SR | confirmed | — |
| CT-220 | G4 filter statistics (assumed by H1) | **—** | DIP | superseded → CT-319 (ADR-013) | — |
| CT-221 | `ExecContext` | **H2** | SR | confirmed; Δ ADR-003 (ADR-069 D4) | D |
| CT-222 | Shard query RPC | **H2** | SR | confirmed (ADR-034) | R2 |
| CT-223 | Plan-template schema and operator catalogue | **H2** | SR | amended (ADR-035, ADR-036) | — |
| CT-224 | `PARTIAL_RESULTS` details | **H2** | SR | amended (ADR-037, ADR-038) | — |
| CT-225 | Node span schema | **H2** | SR | amended (ADR-034, ADR-035) | — |
| CT-226 | Admission signal and `admit()` | **H2** | SR | confirmed (ADR-036); Δ ADR-041 (ADR-069 D4) | D |
| CT-227 | `CandidateList` | **H3** | SR | confirmed (ADR-032) | R0 |
| CT-228 | `FusionPolicy` | **H3** | SR | confirmed (ADR-018) | — |
| CT-229 | `FusedCandidateList` | **H3** | SR | amended (ADR-035, ADR-036) | — |
| CT-230 | `SimilarPlan` | **H3** | SR | confirmed (ADR-035) | — |
| CT-231 | Fusion explain record | **H3** | SR | confirmed | — |
| CT-232 | `RerankPolicy` | **H4** | SR | amended (ADR-036) | — |
| CT-233 | `RankedList` | **H4** | SR | amended (ADR-035, ADR-036) | — |
| CT-234 | Rerank pair profile | **H4** | SR | amended (ADR-036) | — |
| CT-235 | `ExpandDecision` | **H4** | SR | amended (ADR-036) | — |
| CT-236 | `LlmSelect` | **H4** | SR | confirmed (ADR-032) | — |
| CT-237 | Rank explain record | **H4** | SR | confirmed | — |
| CT-238 | `PassageUnits` (`passages` column) | **H5** | SR | amended (ADR-037) | R2 |
| CT-239 | `WindowPlan` library and profiles | **H5** | SR | amended (ADR-036) | — |
| CT-240 | `HydrateRequest` / `HydratedResult` | **H5** | SR | amended (ADR-035, ADR-037) | — |
| CT-241 | `HighlightSpec` / `HighlightSet` | **H5** | SR | amended (ADR-036, ADR-037) | — |
| CT-242 | `ContextPack` + `resolve()` | **H5** | SR | amended (ADR-027, ADR-037) | — |
| CT-243 | Summary call profile on CT-270 | **H5** | SR | confirmed (ADR-037) | — |
| CT-244 | Result provenance block (`extended`) | **H5** | SR | amended (ADR-037, ADR-039) | — |
| CT-245 | Impression feed | **H5** | SR | confirmed | — |
| CT-246 | `SynthesizeRequest` / `SynthesisResult` | **I1** | AG | confirmed | — |
| CT-247 | `GroundingVerifier` | **I1** | AG | amended (ADR-046) | — |
| CT-248 | Alias profile artifact | **I1** | AG | amended (ADR-047) | — |
| CT-249 | `SynthEvent` internal stream | **I1** | AG | confirmed | — |
| CT-250 | `SynthesisRecord` | **I1** | AG | confirmed | — |
| CT-251 | Notice codes (`INSUFFICIENT_EVIDENCE`, `MODEL_FALLBACK`, …) | **I1** | AG | confirmed (ADR-045) | — |
| CT-252 | `EffortProfile` | **I2** | AG | amended (ADR-045, ADR-047) | — |
| CT-253 | `TaskSpec` + `ResearchPlan` | **I2** | AG | confirmed | — |
| CT-254 | `Finding` / evidence ledger | **I2** | AG | amended (ADR-046) | — |
| CT-255 | `TargetTable` | **I2** | AG | confirmed | — |
| CT-256 | `CompiledOutputSchema` | **I2** | AG | confirmed | — |
| CT-257 | Agent event vocabulary | **I2** | AG | confirmed | — |
| CT-258 | Grounding assembly | **I2** | AG | amended (ADR-046) | — |
| CT-259 | Agent eval record | **I2** | AG | confirmed | — |
| CT-260 | Collection spec | **I3** | AG | amended (ADR-046) | — |
| CT-261 | Candidate record | **I3** | AG | confirmed | — |
| CT-262 | Verdict record | **I3** | AG | amended (ADR-044, ADR-046) | — |
| CT-263 | Item (internal) → `webset_item` | **I3** | AG | amended (ADR-044) | — |
| CT-264 | Enrichment cell | **I3** | AG | amended (ADR-044) | — |
| CT-265 | Item correction | **I3** | AG | confirmed | — |
| CT-266 | Recall estimate | **I3** | AG | confirmed (ADR-046) | — |
| CT-267 | Seen-set entry and novelty memory | **I3** | AG | confirmed (ADR-049) | — |
| CT-268 | Release-stamp filter columns … | **G5** | DIP | owner assigned (ADR-015); Δ ADR-051 (ADR-069 D4) | R2 D |
| CT-269 | Write-back batch (C3) | **I3** | AG | confirmed (ADR-047) | S |
| CT-270 | LLM gateway call | **I4** | AG | confirmed (ADR-045) | — |
| CT-271 | Budget ledger API (+ envelope lease against J1's ledger) | **I4** | AG | amended (ADR-043) | — |
| CT-272 | Tool-call envelope | **I4** | AG | amended (ADR-044); Δ ADR-003 (ADR-069 D4) | D |
| CT-273 | Step record | **I4** | AG | amended (ADR-045) | — |
| CT-274 | Job event relay and stream | **I4** | AG | confirmed (ADR-044) | — |
| CT-275 | Model-class routing policy artifact | **I4** | AG | confirmed (ADR-045) | R2 |
| CT-276 | Schedule record | **I4** | AG | confirmed | R2 |
| CT-277 | COGS attribution record | **I4** | AG | confirmed (ADR-041) | — |
| CT-278 | `CodeFacets` | **I5** | SR | amended (ADR-039) | R2 |
| CT-279 | `ExampleUnits` | **I5** | SR | confirmed (ADR-039) | R2 |
| CT-280 | `PackageCatalogue@gen` | **I5** | SR | confirmed | S |
| CT-281 | `CodeIntent` (a facet of CT-061) | **H1** | SR | amended (ADR-039) | X |
| CT-282 | Policy `code@v` | **I5** | SR | confirmed | — |
| CT-283 | `ReleaseEvent` → `RecrawlRequest` | **I5** | SR | confirmed | X |
| CT-284 | S-QC09 suite | **I5** | SR | confirmed (ADR-039) | — |
| CT-285 | Code-context recipe and SDK helper | **I5** | SR | confirmed | — |
| CT-286 | `package_demand` aggregate | **H1** | SR | confirmed | R2 X |
| CT-287 | `AdmissionContext` (internal) | **J1** | AG | amended (ADR-041) | — |
| CT-288 | `UsageStatementLine` (billing export) | **J1** | AG | confirmed | — |
| CT-289 | `CreditEvent`, `EntitlementChange` (inbound) | **J1** | AG | confirmed | R0 |
| CT-290 | `TenantContext` | **J2** | AG | amended (ADR-041) | — |
| CT-291 | OpenAPI source + generated bundles | **J2** | AG | confirmed | — |
| CT-292 | Data-handling policy + sink registry | **J2** | RC | amended (ADR-053) | S |
| CT-293 | Key directory replica feed | **J2** | AG | amended (ADR-040) | R0 |
| CT-294 | Team standing + abuse actions | **J2** | AG | confirmed (ADR-040) | R0 |
| CT-295 | Usage read model | **J1** | AG | amended (ADR-041) | R0 |
| CT-296 | MCP adapter contract | **J2** | AG | amended (ADR-042) | R0 |
| CT-297 | `AnalyzerDefinition` | **G1** | DIP | reconciled (ADR-013) | — |
| CT-298 | `lexical` derived column (G1 definition; E2 executes) | **G1** | DIP | reconciled | R2 |
| CT-299 | `LexicalView` segment + readiness (G1 format) | **G5** | DIP | amended (ADR-013) | R2 |
| CT-300 | `LexicalQuery`, inside CT-222 | **H2** | DIP | amended (ADR-013) | — |
| CT-301 | `LexicalCandidates` | **G1** | DIP | reconciled | R0 |
| CT-302 | `ScoreOrdinals` (C1 completion) | **G1** | DIP | amended (ADR-013) | R0 |
| CT-303 | `LexicalGate` | **G1** | DIP | reconciled (ADR-015) | — |
| CT-304 | `TermStatsLookup` | **G5** | DIP | amended (ADR-013) | — |
| CT-305 | `EmbeddingSpace` descriptor … | **G2** | MM | proposed (ADR-020) | — |
| CT-306 | `DocEmbedding` / `PassageEmbedding` derived-column rows … | **G2** | MM | proposed (ADR-016) | R0 X |
| CT-307 | Encode profile on CT-016 (roles query, document, passage) | **E3** | MM | proposed (ADR-020) | — |
| CT-308 | `EquivalenceCertificate` (probe-set proof per (space, runtime)) | **K1** | MM | proposed | S |
| CT-309 | `QueryEncoderConfig` … | **G2** | MM | proposed (ADR-016) | — |
| CT-310 | `Codebook` | **G3** | DIP | reconciled | — |
| CT-311 | `VectorSegment` + `VectorViewReadiness` (G3 format) | **G5** | DIP | amended (ADR-013, ADR-015) | R2 |
| CT-312 | `DenseSearch` shard RPC | **G3** | DIP | amended (ADR-013) | R0 |
| CT-313 | `CoarseProbe` operator | **G3** | DIP | reconciled | — |
| CT-314 | `AnnRecallReport` (G3 definition) | **K1** | DIP | amended (ADR-014) | — |
| CT-315 | `GetVector(doc_key)` | **G3** | DIP | reconciled; Δ ADR-049 (ADR-069 D4) | R0 D |
| CT-316 | `FilterSpec` | **H1** | SR | confirmed (ADR-033) | R2 S X |
| CT-317 | `FilterOrdinalSet` | **G4** | DIP | amended (ADR-013) | R0 |
| CT-318 | `FilterView` + readiness + `DeadCounts` (G4 format) | **G5** | DIP | amended (ADR-013, ADR-015) | R2 |
| CT-319 | `FilterStatistics` (G4 definition) | **G5** | DIP | amended (ADR-013) | — |
| CT-320 | `HostCanonPolicy` | **G4** | DIP | amended (ADR-013) | — |
| CT-321 | `AttributeIndex` (three-valued ranges) | **F5** | KB | ratified (ADR-030) | R2 |
| CT-322 | `GeoIndex` | **F5** | KB | ratified | R2 |
| CT-323 | `SeriesStore` | **F5** | KB | ratified | R2 |
| CT-324 | Dedicated-index capability fields (400 on unsupported) | **F5** | KB | ratified | R0 |
| CT-325 | `SegmentRef` | **G5** | DIP | reconciled | — |
| CT-326 | `ShardMap@gen` | **G5** | DIP | reconciled | — |
| CT-327 | Serving directory | **G5** | DIP | reconciled (ADR-010); Δ ADR-016 (ADR-069 D4) | D |
| CT-328 | Compaction plan | **G5** | DIP | amended (ADR-015) | — |
| CT-329 | `CollectionStats@gen` (G1 definition) | **G5** | DIP | amended (ADR-013) | R2 |
| CT-330 | Tier-routing summary | **G5** | DIP | reconciled (ADR-032) | — |
| CT-331 | Pin replay service | **G5** | DIP | reconciled (ADR-015); Δ ADR-017 (ADR-069 D4) | D |
| CT-332 | `HostPolicy` | **C3** | AS | amended (ADR-003, ADR-004) | — |
| CT-333 | `RobotsVerdict` | **C3** | AS | amended (ADR-003) | — |
| CT-334 | Group budget lease | **C3** | AS | confirmed (ADR-003, ADR-005) | — |
| CT-335 | Host readiness | **C3** | AS | confirmed | — |
| CT-336 | Policy artefacts | **C3** | AS | amended (ADR-003) | R2 |
| CT-337 | `UsagePreference` (on CT-074 metadata) | **C3** | RC | amended (ADR-050) | S |
| CT-338 | Identity policy (semantic half of CT-094) | **C3** | AS | amended (ADR-003) | — |
| CT-339 | Robots sitemap hints (via CT-077) | **C3** | AS | confirmed | — |
| CT-340 | `EvalSuite@v` + slice registry | **K1** | FCC | amended (ADR-065) | — |
| CT-341 | `QuerySet@v` with provenance and partitions | **K1** | FCC | amended (ADR-064) | — |
| CT-342 | `EvalFrame` | **K1** | FCC | amended (ADR-065); Δ ADR-017 (ADR-069 D4) | D |
| CT-343 | `Judgment` | **K1** | FCC | confirmed (ADR-061) | — |
| CT-344 | `EvaluationRequest` | **K1** | FCC | confirmed (ADR-018, ADR-065); Δ ADR-017, ADR-018 (ADR-069 D4) | R0 D |
| CT-345 | Gate record fields (adopts CT-214) | **K1** | FCC | amended (ADR-065); Δ ADR-017, ADR-018 (ADR-069 D4) | D |
| CT-346 | Judge registry entry | **K1** | FCC | amended (ADR-061) | — |
| CT-347 | Calibration report | **K1** | FCC | confirmed (ADR-061, ADR-063) | — |
| CT-348 | Online quality aggregates | **K1** | FCC | confirmed (ADR-064) | R0 X |
| CT-349 | Comparison run record | **K1** | FCC | amended (ADR-062) | — |
| CT-350 | Measurement report | **K1** | FCC | confirmed (ADR-054) | — |
| CT-351 | Telemetry envelope and metric schema | **K2** | FCC | amended (ADR-059) | R0 |
| CT-352 | SLO registry | **K2** | FCC | amended (ADR-056, ADR-059, ADR-065) | — |
| CT-353 | Alert contract | **K2** | FCC | amended (ADR-059, ADR-065) | — |
| CT-354 | Data-quality check registry and verdicts | **K2** | FCC | amended (ADR-065) | — |
| CT-355 | URL dossier query | **K2** | FCC | confirmed | — |
| CT-356 | Release membership change log | **G5** | DIP | amended (ADR-015) | — |
| CT-357 | Authoritative-state register | **K2** | FCC | confirmed | R0 |
| CT-358 | Coordination service API | **K2** | FCC | confirmed | — |
| CT-359 | Region state record | **K2** | FCC | confirmed (ADR-056) | — |
| CT-360 | Drill catalogue and results | **K2** | FCC | amended (ADR-059) | — |
| CT-361 | `RemovalRequest` | **K3** | RC | amended (ADR-048, ADR-049) | R0 |
| CT-362 | `RemovalDecision` | **K3** | RC | reconciled (ADR-048, ADR-052) | R0 |
| CT-363 | Basis policy table (versioned, signed) | **K3** | RC | amended (ADR-049, ADR-050, ADR-052, ADR-053) | — |
| CT-364 | `LegalHold` | **K3** | RC | reconciled (ADR-053) | — |
| CT-365 | Egress register | **K3** | RC | amended (ADR-048) | — |
| CT-366 | Untrusted-input isolation register | **K3** | RC | reconciled (ADR-049) | — |
| CT-367 | Secret-custody register | **K3** | RC | reconciled (ADR-040, ADR-048, ADR-053) | — |
| CT-368 | Artefact-attestation policy | **K3** | RC | reconciled | — |
| CT-369 | Content-policy categories | **K3** | RC | reconciled (ADR-048) | — |
| CT-370 | Dataset-terms registry | **K3** | RC | reconciled (ADR-053) | — |
| CT-371 | Requester notice | **K3** | RC | reconciled (ADR-053) | R0 |
| CT-372 | Price book | **K4** | FCC | amended (ADR-055); Δ ADR-016, ADR-017 (ADR-069 D4) | D |
| CT-373 | Unit-cost table | **K4** | FCC | amended (ADR-054, ADR-055) | — |
| CT-374 | COGS roll-up | **K4** | FCC | confirmed | — |
| CT-375 | Cost ceilings | **K4** | FCC | amended (ADR-055, ADR-058); Δ ADR-043 (ADR-069 D4) | D |
| CT-376 | I4 citation index (table) | **I4** | RC | new (ADR-049) | S |
| CT-377 | `CorrectionRequest` (intake record) | **K3** | RC | new (ADR-051) | — |
| CT-378 | `EntityPageRender` + `RenderProgress` | **G5** | KB | new; was CT-X2-KB-01, numbered by ADR-069 (ADR-026) | N |
| CT-379 | J1 spend- and envelope-lease API (`grant`/`renew`/`settle`/`release`) | **J1** | AG | new (ADR-041 §8, ADR-043 §1, §5); numbered here (ADR-069) | N |

## 3. Disposition of every open conflict and routed open question

### 3.1 Coverage

| Source | Items | (a) resolved by an ADR | DI delta | (b) closed against a ruling or note | (d) G2, default recorded | (c) deferred |
|---|---|---|---|---|---|---|
| Conflicts (open, proposed, partly resolved) | 149 | 134 | 6 | 6 | 3 | 0 |
| Open questions (routed to X2, the coordinator or the operator) | 149 | 94 | 0 | 25 | 29 | 1 |
| X1 gaps, synthesis items and §Q rulings | 222 | listed by ADR in §5 | 1 (Y3-X5) | per cluster file | per cluster file | 0 |

**Codes:**
- **a:** resolved by the named ADR.
- **DI:** a worksheet delta that ADR-054 applies.
- **b:** closed against a §Q ruling or a note decision, recorded in the named ADR where there is one.
- **d:** the operator decides at G2. The default is recorded, and drafting proceeds on it (Q-26).
- **c:** deferred to a spec Part with no build dependency.

The G2 column uses §6's groups:
- **decide:** an operator choice;
- **ratify:** a Q-41(f) working default or the ADR-060 interpretation;
- **confirm:** low stakes;
- **counsel:** a legal reading;
- **probe:** the default stands until a Q-12 probe contradicts it.

Each item's one-line decision is in its cluster file's disposition table.

### 3.2 Conflicts (149)

| Id | Code | Resolved by | Cluster | G2 |
|---|---|---|---|---|
| CF-001 | b | ADR-021 §7 | KI | — |
| CF-002 | a | ADR-007 D5 | AS | — |
| CF-005 | a | ADR-054 §2 | FCC | — |
| CF-007 | b | `07_A2` F3; REQ-A2-01; Q-37 | FCC | — |
| CF-015 | a | ADR-054 §2 | FCC | — |
| CF-023 | a | ADR-005 D1 | AS | — |
| CF-027 | a | ADR-068 §3 | FCC | — |
| CF-030 | a | ADR-042 §2 | AG | — |
| CF-031 | a | ADR-005 D4 | AS | — |
| CF-032 | a | ADR-011 | DIP | — |
| CF-034 | b | ADR-042 §5 | AG | — |
| CF-042 | a | ADR-042 §3 | AG | — |
| CF-047 | a | ADR-015 | DIP | — |
| CF-050 | a | ADR-002 D2 | AS | — |
| CF-051 | a | ADR-008 | DIP | — |
| CF-052 | DI | ADR-007 D5; ADR-054 | AS | — |
| CF-054 | a | ADR-050 §1 | RC | — |
| CF-055 | DI | ADR-054 | AS | — |
| CF-056 | DI | ADR-054 | AS | — |
| CF-057 | a | ADR-001 D2 | AS | — |
| CF-058 | DI | ADR-007 D4; ADR-054 | AS | — |
| CF-059 | a | ADR-001 D7 | AS | — |
| CF-060 | a | ADR-004 D3 | AS | — |
| CF-061 | a | ADR-001 D1 | AS | — |
| CF-062 | a | ADR-003 D5 | AS | — |
| CF-063 | DI | ADR-004 D6; ADR-054 | AS | — |
| CF-064 | a | ADR-004 D5 | AS | — |
| CF-069 | a | ADR-002 D1 | AS | — |
| CF-071 | a | ADR-012 | DIP | — |
| CF-073 | a | ADR-038 item 1 | SR | — |
| CF-074 | a | ADR-008 | DIP | — |
| CF-075 | a | ADR-012 | DIP | — |
| CF-076 | a | ADR-012 | DIP | — |
| CF-078 | a | ADR-067 (withdrawn) | FCC | — |
| CF-080 | a | ADR-055 §7 | FCC | — |
| CF-081 | a | ADR-009 | DIP | — |
| CF-082 | a | ADR-011 | DIP | — |
| CF-085 | a | ADR-010 | DIP | — |
| CF-086 | a | ADR-010 | DIP | — |
| CF-087 | a | ADR-031 §2 | KB | — |
| CF-088 | a | ADR-011 | DIP | — |
| CF-089 | a | ADR-011 | DIP | — |
| CF-091 | a | ADR-049 §9 | RC | — |
| CF-092 | b | ADR-055 §3 | FCC | — |
| CF-093 | a | ADR-020 §1 | MM | — |
| CF-094 | b | ADR-053 §1 | RC | — |
| CF-095 | d | ADR-053 §2 | RC | counsel |
| CF-096 | a | ADR-018 §4 | MM | — |
| CF-097 | a | ADR-021 §1, §5 | KI | — |
| CF-098 | a | ADR-021 §6; ADR-025 §5 | KI | — |
| CF-099 | a | ADR-028 (h) | KB | — |
| CF-100 | a | ADR-025 §1 | KI | — |
| CF-101 | a | ADR-021 §2, §4 | KI | — |
| CF-102 | a | ADR-025 §5 | KI | — |
| CF-103 | a | ADR-022 §1 | KI | — |
| CF-104 | a | ADR-022 §2 | KI | — |
| CF-105 | a | ADR-022 §3 | KI | — |
| CF-106 | a | ADR-030 §2, §5 | KB | — |
| CF-107 | a | ADR-029 | KB | decide |
| CF-108 | a | ADR-023 §2 | KI | — |
| CF-109 | a | ADR-023 §1 | KI | — |
| CF-110 | a | ADR-028 (e) | KB | — |
| CF-111 | a | ADR-025 §5 | KI | — |
| CF-112 | a | ADR-030 §1 | KB | — |
| CF-113 | a | ADR-028 (f) | KB | — |
| CF-114 | a | ADR-028 (a) | KB | — |
| CF-115 | a | ADR-028 (b) | KB | — |
| CF-116 | a | ADR-028 (c); ADR-054 | KB | — |
| CF-117 | a | ADR-024 §1 | KI | — |
| CF-118 | a | ADR-024 §2 | KI | — |
| CF-119 | a | ADR-024 §3 | KI | — |
| CF-120 | a | ADR-024 §4 | KI | — |
| CF-121 | a | ADR-066 | FCC | — |
| CF-122 | a | ADR-038 item 2 | SR | — |
| CF-124 | a | ADR-033 item 2 | SR | — |
| CF-125 | d | ADR-033 item 5 | SR | decide |
| CF-126 | a | ADR-033 item 3 | SR | — |
| CF-127 | a | ADR-033 item 4 | SR | — |
| CF-128 | a | ADR-035 item 3 | SR | — |
| CF-129 | a | ADR-035 items 1 | SR | — |
| CF-130 | a | ADR-035 item 4 | SR | — |
| CF-131 | a | ADR-036 item 6 | SR | — |
| CF-132 | a | ADR-037 item 1 | SR | — |
| CF-134 | a | ADR-066 | FCC | — |
| CF-135 | a | ADR-033 item 6 | SR | — |
| CF-136 | a | ADR-032 item 7 | SR | — |
| CF-137 | a | ADR-045 §7 | AG | — |
| CF-138 | a | ADR-037 item 6 | SR | — |
| CF-139 | a | ADR-045 §7 | AG | — |
| CF-140 | a | ADR-046 §5 | AG | — |
| CF-141 | a | ADR-015 | DIP | — |
| CF-144 | a | ADR-054 §4 | FCC | — |
| CF-145 | a | ADR-044 §12 | AG | — |
| CF-146 | a | ADR-044 §3 | AG | — |
| CF-149 | a | ADR-066 §2 | FCC | — |
| CF-150 | a | ADR-066 | FCC | — |
| CF-151 | a | ADR-066 | FCC | — |
| CF-152 | d | ADR-040 §5 | AG | decide |
| CF-156 | a | ADR-040 §3 | AG | — |
| CF-157 | a | ADR-040 §4 | AG | — |
| CF-159 | a | ADR-015 | DIP | — |
| CF-160 | a | ADR-013 | DIP | — |
| CF-161 | a | ADR-013 | DIP | — |
| CF-162 | a | ADR-014 | DIP | — |
| CF-163 | a | ADR-013 | DIP | — |
| CF-164 | a | ADR-013 | DIP | — |
| CF-165 | a | ADR-015 | DIP | — |
| CF-171 | a | ADR-013 | DIP | — |
| CF-172 | a | ADR-013 | DIP | — |
| CF-173 | a | ADR-013 | DIP | — |
| CF-174 | a | ADR-013 | DIP | — |
| CF-178 | a | ADR-034 item 1 | SR | — |
| CF-183 | a | ADR-003 D5 | AS | — |
| CF-188 | a | ADR-065 §1 | FCC | — |
| CF-189 | a | ADR-065 §2 | FCC | — |
| CF-190 | a | ADR-065 §3 | FCC | — |
| CF-191 | a | ADR-048 §1–§3, §8 | RC | ratify |
| CF-192 | a | ADR-028 (g) | KB | — |
| CF-193 | a | ADR-056 §2 | FCC | ratify |
| CF-195 | a | ADR-043 §5 | AG | — |
| CF-201 | a | ADR-055 §4 | FCC | — |
| CF-202 | a | ADR-054 §5; ADR-068 §3 | FCC | — |
| CF-203 | b | ADR-068 §1 | FCC | — |
| CF-204 | a | ADR-068 §2 | FCC | — |
| CF-205 | a | ADR-016 §7 | MM | — |
| CF-206 | a | ADR-067 (withdrawn) | FCC | — |
| CF-207 | DI | ADR-054 | AS | — |
| CF-208 | a | ADR-016 | MM | — |
| CF-209 | a | ADR-010 | DIP | — |
| CF-210 | a | ADR-008 | DIP | — |
| CF-211 | a | ADR-027 §1 | KB | — |
| CF-212 | a | ADR-026 §9 | KB | — |
| CF-213 | a | ADR-027 §2 | KB | — |
| CF-214 | a | ADR-049 §2 | RC | — |
| CF-215 | a | ADR-050 §2 | RC | — |
| CF-216 | a | ADR-031 §1 | KB | — |
| CF-217 | a | ADR-043 §2 | AG | — |
| CF-218 | a | ADR-044 §7 | AG | — |
| CF-219 | a | ADR-016 §6 | MM | — |
| CF-220 | a | ADR-016 §6; ADR-019 §1 | MM | — |
| CF-221 | a | ADR-018 §1 | MM | — |
| CF-222 | a | ADR-016 §4 | MM | — |
| CF-223 | a | ADR-017 §3 | MM | — |
| CF-224 | a | ADR-017 §5 | MM | — |
| CF-225 | a | ADR-010 | DIP | — |
| CF-226 | a | ADR-066 | FCC | — |
| CF-227 | a | ADR-045 §2 | AG | — |
| CF-228 | a | ADR-059 §3 | FCC | — |
| CF-229 | a | ADR-017 §2 | MM | — |

### 3.3 Open questions (149)

| Id | Code | Resolved by | Cluster | G2 |
|---|---|---|---|---|
| OQ-007 | b | Q-29(a) | FCC | — |
| OQ-008 | b | Q-29(b) | FCC | — |
| OQ-009 | b | Q-29(c) | FCC | — |
| OQ-011 | b | ADR-042 §1 | AG | — |
| OQ-014 | b | ADR-042 §6 | AG | — |
| OQ-015 | b | ADR-007 D1 | AS | — |
| OQ-019 | b | Q-29(f) | FCC | — |
| OQ-021 | b | Q-29(e) | FCC | — |
| OQ-022 | b | Q-34 | FCC | — |
| OQ-024 | a | ADR-067 (withdrawn) | FCC | — |
| OQ-028 | b | Q-29(b); Q-37 | FCC | — |
| OQ-029 | a | ADR-068 §6 | FCC | — |
| OQ-036 | b | ADR-047 §9 | AG | — |
| OQ-037 | b | ADR-046 §6 | AG | — |
| OQ-038 | b | ADR-047 §8 | AG | — |
| OQ-039 | b | ADR-042 §4 | AG | — |
| OQ-040 | a | ADR-067 (withdrawn); ADR-068 §9 | FCC | — |
| OQ-042 | b | ADR-042 §4 | AG | — |
| OQ-053 | b | ADR-060 | FCC | — |
| OQ-057 | b | Q-38 (G1 B6); `52_K1` D14 priority 1 | FCC | — |
| OQ-058 | b | ADR-007 D1 | AS | — |
| OQ-059 | b | ADR-025 §2–§3 | KI | — |
| OQ-061 | b | ADR-014 §7 | DIP | — |
| OQ-072 | a | ADR-002 D2 | AS | — |
| OQ-073 | a | ADR-006 D5 | AS | — |
| OQ-074 | a | ADR-006 D6 | AS | — |
| OQ-077 | a | ADR-010 | DIP | — |
| OQ-083 | a | ADR-006 D4 | AS | — |
| OQ-098 | a | ADR-005 D2 | AS | confirm |
| OQ-099 | a | ADR-005 D4 | AS | confirm |
| OQ-102 | a | ADR-060 | FCC | ratify |
| OQ-103 | d | ADR-019 §4 | MM | decide |
| OQ-105 | a | ADR-037 item 7 | SR | probe |
| OQ-107 | a | ADR-037 item 8 | SR | — |
| OQ-108 | a | ADR-004 D4 | AS | — |
| OQ-110 | a | ADR-038 items 1, 3 | SR | probe |
| OQ-111 | a | ADR-038 item 1 | SR | — |
| OQ-114 | a | ADR-022 §5 | KI | — |
| OQ-117 | a | ADR-059 §1 | FCC | — |
| OQ-119 | a | ADR-006 D5 | AS | — |
| OQ-120 | a | ADR-060 | FCC | ratify |
| OQ-121 | a | ADR-035 item 5 | SR | probe |
| OQ-124 | a | ADR-035 item 5 | SR | — |
| OQ-126 | a | ADR-012 | DIP | — |
| OQ-133 | d | ADR-007 D3 | AS | decide |
| OQ-134 | d | ADR-007 D2 | AS | decide |
| OQ-143 | a | ADR-057 | FCC | ratify |
| OQ-155 | d | ADR-017 §6 | MM | decide |
| OQ-156 | d | ADR-053 §2 (with CF-095) | RC | counsel |
| OQ-157 | a | ADR-053 §3 | RC | confirm |
| OQ-158 | a | ADR-051 §6 | RC | confirm |
| OQ-159 | a | ADR-018 §4 | MM | — |
| OQ-161 | a | ADR-016 §3, §4 | MM | — |
| OQ-163 | a | ADR-053 §5 | RC | confirm |
| OQ-164 | a | ADR-021 §1 | KI | — |
| OQ-170 | a | ADR-028 (h) | KB | — |
| OQ-172 | d | ADR-023 §5 | KI | decide |
| OQ-173 | a | ADR-060 | FCC | ratify |
| OQ-174 | a | ADR-025 §1, §4; ADR-059 | KI | — |
| OQ-176 | a | ADR-031 §3 | KB | — |
| OQ-180 | a | ADR-031 §4 | KB | — |
| OQ-184 | a | ADR-060 | FCC | ratify |
| OQ-185 | a | ADR-060 §6 | FCC | ratify |
| OQ-186 | a | ADR-063 §5 | FCC | ratify |
| OQ-187 | a | ADR-053 §4 | RC | confirm |
| OQ-188 | a | ADR-022 §1–§4; ADR-059 | KI | — |
| OQ-198 | a | ADR-060 | FCC | ratify |
| OQ-199 | a | ADR-029 | KB | decide |
| OQ-200 | a | ADR-023 §1–§4; ADR-025 §5 | KI | — |
| OQ-210 | a | ADR-028 (a) | KB | — |
| OQ-214 | a | ADR-026 §8 | KB | — |
| OQ-221 | d | ADR-023 §5 | KI | decide |
| OQ-222 | a | ADR-063 §1 | FCC | ratify |
| OQ-223 | a | ADR-060; ADR-061 | FCC | ratify |
| OQ-224 | d | ADR-024 §6 | KI | decide |
| OQ-225 | a | ADR-024 §5 | KI | — |
| OQ-234 | a | ADR-038 item 2 | SR | probe |
| OQ-238 | a | ADR-032 item 8 | SR | — |
| OQ-239 | a | ADR-064 §2 | FCC | ratify |
| OQ-240 | a | ADR-033 item 4 | SR | — |
| OQ-243 | b | ADR-038 item 4 | SR | — |
| OQ-247 | a | ADR-035 item 6 | SR | probe |
| OQ-248 | a | ADR-035 item 7 | SR | — |
| OQ-250 | b | ADR-060 | FCC | — |
| OQ-251 | a | ADR-036 item 6 | SR | — |
| OQ-255 | c | ADR-036 item 8 | SR | — |
| OQ-256 | d | ADR-037 item 3 | SR | decide |
| OQ-257 | a | ADR-037 item 5 | SR | probe |
| OQ-258 | b | ADR-037 item 4 | SR | — |
| OQ-262 | d | ADR-047 §1 | AG | decide |
| OQ-263 | d | ADR-047 §3 | AG | probe |
| OQ-264 | d | ADR-047 §3 | AG | probe |
| OQ-265 | d | ADR-047 §2 | AG | decide |
| OQ-266 | a | ADR-047 §4 | AG | — |
| OQ-268 | a | ADR-055 §5 | FCC | ratify |
| OQ-270 | d | ADR-047 §5 | AG | decide |
| OQ-271 | d | ADR-047 §5 | AG | decide |
| OQ-276 | b | `52_K1` exists | FCC | — |
| OQ-277 | a | ADR-015 | DIP | — |
| OQ-284 | d | ADR-047 §6 | AG | decide |
| OQ-285 | d | ADR-047 §7 | AG | decide |
| OQ-286 | d | ADR-045 §6 | AG | decide |
| OQ-287 | a | ADR-054 §4 | FCC | ratify |
| OQ-289 | a | ADR-045 §5 | AG | — |
| OQ-291 | a | ADR-045 §4 | AG | — |
| OQ-293 | a | ADR-045 §3 | AG | — |
| OQ-294 | d | ADR-039 item 1 | SR | decide |
| OQ-295 | d | ADR-039 item 2 | SR | decide |
| OQ-300 | d | ADR-039 item 3 | SR | decide |
| OQ-301 | a | ADR-039 item 4 | SR | — |
| OQ-302 | d | ADR-040 §5 | AG | decide |
| OQ-306 | a | ADR-041 §1 | AG | — |
| OQ-307 | a | ADR-002 D1 | AS | confirm |
| OQ-308 | a | ADR-006 D5 | AS | — |
| OQ-312 | a | ADR-042 §5 | AG | — |
| OQ-317 | d | ADR-013 §9 | DIP | decide |
| OQ-320 | a | ADR-060 | FCC | ratify |
| OQ-321 | d | ADR-020 §2 | MM | decide |
| OQ-322 | d | ADR-020 §3 | MM | decide |
| OQ-326 | a | ADR-060 | FCC | ratify |
| OQ-334 | d | ADR-013 §8 | DIP | decide, probe |
| OQ-336 | a | ADR-013 | DIP | — |
| OQ-345 | a | ADR-037 item 9 | SR | — |
| OQ-346 | a | ADR-034 item 3 | SR | — |
| OQ-347 | a | ADR-007 D2 | AS | — |
| OQ-349 | a | ADR-050 §3 | RC | confirm |
| OQ-350 | a | ADR-003 D3 | AS | — |
| OQ-356 | a | ADR-061 | FCC | ratify |
| OQ-357 | a | ADR-062 | FCC | ratify |
| OQ-358 | a | ADR-063 §1 | FCC | ratify |
| OQ-359 | a | ADR-065 §1 | FCC | — |
| OQ-362 | a | ADR-036 item 5 | SR | — |
| OQ-368 | a | ADR-056 | FCC | ratify |
| OQ-369 | a | ADR-048 §1 | RC | ratify |
| OQ-370 | a | ADR-043 §5 | AG | — |
| OQ-371 | a | ADR-038 item 6 | SR | — |
| OQ-375 | a | ADR-052 | RC | ratify |
| OQ-376 | d | ADR-053 §6 | RC | counsel |
| OQ-377 | d | ADR-053 §7 | RC | counsel |
| OQ-379 | d | ADR-053 §8 | RC | counsel |
| OQ-380 | a | ADR-057 | FCC | ratify |
| OQ-381 | a | ADR-058 | FCC | ratify |
| OQ-389 | a | ADR-016 §3, §7 | MM | — |
| OQ-390 | b | ADR-054 §7 | FCC | — |
| OQ-391 | a | ADR-067 (withdrawn) | FCC | — |
| OQ-392 | a | ADR-026 | KB | — |
| OQ-398 | a | ADR-049 §5 | RC | confirm |
| OQ-399 | a | ADR-049 §4 | RC | — |
| OQ-401 | a | ADR-051 §4 | RC | confirm |

### 3.4 What the clusters missed, and how it is disposed of

| Row | Register state | Why no cluster carried it | Disposition |
|---|---|---|---|
| **CF-067** (`14_B3` D7 vs `20_C6` D3) | `resolved`; "20_C6 (B3 to ratify)" | outside the plan's rule (status `resolved`), and B3 is a frozen row that will not run again | **ratified by ADR-072 D1.** A newer admissible content-head copy that meets the bound may replace a stale indexed copy on Search. Four conditions apply: age by ADR-037 item 9, admissibility by ADR-001 D1 and ADR-002, readable in-region (INV-10), and disclosed by `observedAt` with the existing `cached` / `index_cache` values. Ranking never changes |
| **CF-068** (`11_B1` D10 row 17 vs Exa's HIPAA page) | `resolved`; "20_C6 (B1 to ratify)" | as above; B1 is frozen | **ratified by ADR-072 D2.** Under the HIPAA-like profile, an omitted `maxAgeHours` on `/contents` is cache-only (`CONTENT_NOT_CACHED` on a miss). `/search` is already cache-only when the field is omitted (row 3) |
| CF-065 | `resolved`; "B1, C3, K3 to ratify" | carried informally | confirmed by ADR-003 (acquisition-storage §2 note) |
| CF-194 | `resolved (consistent)` | not an item | recorded by ADR-068 |
| CF-200 | `resolved` by `55_K4`; Y9 X-14 closed | asks nothing of X2 | no change. Its synthesis item Y9-X14 is ADR-055's |
| OQ-296 | `open`; resolver "G2" | the resolver is the embeddings **row** G2 (`36_G2` bake-off), not gate G2 (Y9 §9.2 lists it under "G2:"; ADR-039 hands it there) | plane-row work, so no X2 disposition. Listed so the fold does not misroute it |
| OQ-125 | `open`; resolver I3 | plane row | stays with I3. ADR-008 recommends aliasing seen-set entries on `canonical_changed` |

### 3.5 Rows ratified or closed outside the item count

| Row | Action | Where |
|---|---|---|
| CF-049 | INV-1 text ratified: a purge leaves a tombstone, and an unrooted observation's policy expiry leaves a 400-day provenance stub | ADR-001 D6 |
| CF-066 | user-fetch dedup key `(url_key, profile, flight_id)` ratified | ADR-005 D5 |
| CF-179…CF-186 | the C3 deltas ratified (rate caps, group leases, gateway reflex, key removal, the per-host render bound, outcome mapping, C6's restated numbers) | ADR-003 D4; ADR-004 D1; ADR-005 D3 |
| OQ-079, OQ-082 | closed: group-budget leases (CT-334), HostPolicy (CT-332) | ADR-003 D4 |
| CF-187, CF-198, OQ-348 | Q-39(a) applied; REQ-K3-15 becomes MUST | ADR-003 D1, D2 |
| CF-072 | INV-2 key text ratified | ADR-011 §1 (scope clause: ADR-070 §4) |
| CF-077 | lexical follows the reference-based gate | ADR-009 §4 |
| CF-175, CF-176 | re-insert rule and segment transport ratified | ADR-015 §1, §6 |
| OQ-235, OQ-246, OQ-331, OQ-335, OQ-343 | closed by the G-stream notes, residuals decided | ADR-013 §4, §7, §10; ADR-015 §6 |
| OQ-327 | Q-39(c) applied | ADR-014 §1 |
| OQ-115 | id semantics (B1 to ratify) | ADR-008 |
| CF-090 | ratified with amendment: the T2 staging fit is confirmed, and "no blue/green" is replaced by Rule T | ADR-016 §7 |
| CF-083 | closed: 4,000 GPUs is a reference-product comparison only, and 2,048 is the reservable ceiling | `26_E3` D8; CF-229 → ADR-017 §2 |
| OQ-211 | Q-39(d) applied | ADR-030 |
| CF-123 | the cache key excludes the deny epoch | ADR-033 item 1 |
| CF-158, OQ-310 | Q-39(b) applied; X1-G-21 closed | ADR-040 §1–§3 |
| CF-196, CF-197 | ZDR terminal hold 10 min ratified; REQ-I4-32, REQ-J2-07 amended | ADR-045 §6 |
| CF-153, CF-154, CF-155 | deprecation headers, missing-key 401, MCP session header ratified | ADR-042 §5, §7 |
| OQ-049 | tier ratification for SC-009, SC-021, SC-037, SC-038, SC-040, SC-041 | ADR-041 §9 |
| CT-071 enum additions; CT-155 regional stream; E5 copy class 31 | ratified (frozen + additive) | ADR-048 §5; ADR-049 §3 |
| OQ-190, OQ-278, OQ-218, OQ-192; CF-096, OQ-159 | answered as side effects | ADR-028 (d), (i); ADR-054; ADR-028 (a), ADR-030 §3 |

### 3.6 Cross-cluster hand-off ledger (95 rows)

Each cluster listed what its ADRs need from, or give to, an ADR another cluster wrote in parallel. Each row below was checked against the receiving ADR's text.
- **landed:** the receiving ADR states it.
- **consistent:** nothing needs to change.
- **folded:** ADR-069 (contracts), ADR-070 (invariant texts) or ADR-071 (figures) records it.
- **closed:** ADR-073 decides what no ADR carried.
- **pending worksheet v2:** a DI hand-off that ADR-054's regeneration applies.

Totals: 50 landed, 15 consistent, 10 folded, 13 closed by ADR-073, 7 pending worksheet v2.

| # | From | To | Hand-off | Status at consolidation |
|---|---|---|---|---|
| 1 | AS | ADR-016, ADR-034 | binding rules unaffected by the content-head rule | consistent: Search hydrates the indexed observation (ADR-001 D1) |
| 2 | AS | ADR-026 | INV-1 scope for KE-rendered pages (`source_class = ke`) | landed (ADR-026 §5) |
| 3 | AS | ADR-056 | spillover writes nothing back home | consistent (ADR-002 D1; ADR-056) |
| 4 | AS | CT-272, CT-221 | `url_provenance` carried and set by I2, I3, I4 | folded (ADR-069 D4) |
| 5 | AS | ADR-050 | lift companion; usage half of INV-187; `suppressed(noindex)` | landed (ADR-050 §1–§3); invariants ADR-070 §6 |
| 6 | AS | ADR-054, ADR-055 | acquisition DI rows; pricing | pending worksheet v2 (ADR-054) |
| 7 | AS | ADR-011, ADR-019 | class register consumes `lane_hint`, `crawl_class` | landed (ADR-019 §1) |
| 8 | AS | ADR-009 | materiality verdict is downstream | consistent |
| 9 | AS | ADR-010 | outlinks → C1 transport (X1-G-05) | landed (ADR-010) |
| 10 | AS | ADR-059 | LD1, LD2, LR1, `t_disc`, `t_signal`; drill prefixes | landed (ADR-059) |
| 11 | AG | CT-016 (E3) | `generate` honours the cancel id between decode steps | folded (ADR-069 D4); ADR-019 §6 defers to ADR-044 §4 |
| 12 | AG | CT-072 (F5) | `release(cursor)` at cancel and terminal | landed (CT-072 row; ke-boundary accepted) |
| 13 | AG | ADR-054 | job, gateway and Answer DI rows | pending worksheet v2 |
| 14 | AG | ADR-055 | `plan_floor_usd`; Websets ceilings; empty-gate row; `max` ceiling | closed (ADR-073 §7; contract side ADR-069 D4) |
| 15 | AG | ADR-066 | `exposed`, credential generation, contexts, `HOME_OUTAGE`, `basis` | closed (ADR-073 §6) |
| 16 | AG | K2 catalogue | cancel SLIs; two drills; MCP revision share; deny-channel age | SLIs landed (ADR-059); the rest closed (ADR-073 §5) |
| 17 | AG | CT-108 (J2) | per-team live quota rides CT-293 | folded (ADR-069 D4) |
| 18 | AG | ADR-008 | one URL normaliser at the gateway (RK-048) | consistent (ADR-008; ADR-041 §8) |
| 19 | AG | CT-226 (H2) | S2 sheds on H2's signal, once, one tag | folded (ADR-069 D4) |
| 20 | AG | removal-compliance | CT-267 copy class; INV-136 on ADR-051 | landed (ADR-049 §3; ADR-070 §7) |
| 21 | DIP | ADR-031 | FC-1 keys on any claim-projection change | landed (ADR-031 §1) |
| 22 | DIP | ADR-051 | ADR-009 classes; a cosmetic-moving stamp is a scalar overlay | landed (ADR-051 §5); `content_key` folded (ADR-069 D4) |
| 23 | DIP | ADR-049 | one `doc_key` per member; robots emission node | landed (ADR-049 §6–§7) |
| 24 | DIP | ADR-016, ADR-017 | embedding line 20,668/s (reading a); T0 cap at cutover; INV-164 | consistent (ADR-017 revisit trigger names reading b); INV-164 folded (ADR-070 §5) |
| 25 | DIP | ADR-019 | `select` stage in the classes | landed (ADR-019 §2, D3 selection model) |
| 26 | DIP | ADR-026 | `ke_cut` in CT-066; entity-page tier | landed (CT-066 cites ADR-026) |
| 27 | DIP | serving-runtime | CT-319 reads; CT-300 fields; CC on T0+T1; tier hints | landed (serving-runtime §6; ADR-032, ADR-035, ADR-038) |
| 28 | DIP | I3 | CT-268 never reset; seen-set aliasing (OQ-125) | CT-268 landed (ADR-015); OQ-125 stays with plane row I3 |
| 29 | DIP | ADR-054, ADR-055 | processing and index DI rows | pending worksheet v2 |
| 30 | DIP | ADR-066 | `doc_key`, `norm_url`, binding state, `ChangeClass`, stamps … | closed (ADR-073 §6) |
| 31 | MM | ADR-033 | result-cache key (R, M) | landed (ADR-033 item 1) |
| 32 | MM | INV-164 owner | INV-164 under structural releases | folded (ADR-070 §5) |
| 33 | MM | ADR-055, ADR-057 | index-node surge pricing | closed (ADR-073 §7; CT-372 via ADR-069 D4) |
| 34 | RC | ADR-026 | `render_deny_epoch`; URL-derived probe keys | landed (ADR-026 §3; ADR-069 D3) |
| 35 | RC | ADR-028 | fragile-statement read rule for field withholding | landed (ADR-028 (e)) |
| 36 | RC | ADR-010, ADR-011 | robots-directive edges and emission node | landed (ADR-049 §6–§7) |
| 37 | RC | CT-068 (ADR-031) | `withdraw` emitter | folded (ADR-069 D4) |
| 38 | RC | CT-268 (ADR-015) | `content_key` stamp; INV-136 text | folded (ADR-069 D4; ADR-070 §7) |
| 39 | RC | ADR-023 | copy-group vote after a correction | consistent (ADR-051 §3) |
| 40 | RC | ADR-037 | `ai-use` gate before generative packing | closed (ADR-073 §3) |
| 41 | RC | ADR-033 | cache lifetime bounds a usage change | closed (ADR-073 §4) |
| 42 | RC | ADR-045 | 10-minute ZDR terminal hold | landed (ADR-045 §6) |
| 43 | RC | ADR-003 | lift re-fetch passes Q-39(a) | landed (ADR-050 §2) |
| 44 | RC | ADR-054 | removal DI rows | pending worksheet v2 |
| 45 | RC | ADR-066 | `render_deny_epoch`, recent-adds window, usage gate, erratum … | closed (ADR-073 §6) |
| 46 | KB | ADR-049 | per-field `support_sources`, probe keys, `render_deny_epoch` | landed (ADR-026 §3) |
| 47 | KB | ADR-038 | INV-15 v2 concurrence | landed (concurred) |
| 48 | KB | INV-116 (H3) | band 0 keyed by the entity page's `doc_key` | landed (ADR-035 item 8) |
| 49 | KB | CT-242, `46_I1` D12 | `ke_statement` item kind | landed (CT-242 cites ADR-027) |
| 50 | KB | ADR-044 | `release(cursor)` on CT-072 | landed |
| 51 | KB | ADR-009 | FC-1 row in the materiality map | consistent |
| 52 | KB | ADR-001 | `source_class = ke`; vendor dedup without `delivery` | `ke` landed (ADR-026 §5); vendor key decided by ADR-031 (ii), folded into CT-074 (ADR-069 D4); ADR-001 D2 unchanged |
| 53 | KB | ADR-006 | C1 excludes `{entityHost}` | closed (ADR-073 §1) |
| 54 | KB | ADR-008 | entity page's `doc_key` from its URL | consistent (ADR-008: entity-backed `id` is the entity-page URL) |
| 55 | KB | ADR-022 | keyed minting; redirects | consistent |
| 56 | KB | ADR-025 | extraction base; "changed" at FC-1 | consistent |
| 57 | KB | ADR-056 | region-loss default behind ADR-028 (g) | consistent |
| 58 | KB | ADR-017 | KE `D+1` slot on the 8-node replica | landed (ADR-017, X1-G-60); priced by ADR-071 §3 |
| 59 | KB | ADR-066 | "KE statement item", link roles, warm tier, delivery witness | closed (ADR-073 §6) |
| 60 | KI | ADR-054 | population vocabulary; KE rows; ER lines | pending worksheet v2 |
| 61 | KI | ADR-059 | L8, L9, L10; vendor records in L8 or L2 | landed (ADR-059: L8 covers vendor records at `t_accept`) |
| 62 | KI | ADR-060 | HD-9 status of fitted scalars; B8 scope | landed (ADR-060) |
| 63 | KI | ADR-063 | F3 review and F6 label hours | landed (ADR-063 §1, §5) |
| 64 | KI | ADR-055 | annotator rate; escalation and judge tokens | landed (ADR-063 §2; ADR-060 §6) |
| 65 | KI | ADR-019 | ER verifier GPU class (≈ 14 GPUs) | closed (ADR-073 §2) |
| 66 | KI | ADR-028 | `K = (ts, D)`, `K_floor`, redirect closure, fragile rule | landed (ADR-028) |
| 67 | KI | ADR-030 | Resolve QPS; ER replicas; RAM rows (CF-106) | landed (ADR-030) |
| 68 | KI | ADR-031 | witness feed (CF-087); `template_repeat_ratio` | landed (ADR-031 §2, §3) |
| 69 | KI | ADR-027, ADR-049 | read-boundary risks on INV-70/78/79 | landed (ADR-027; ADR-049) |
| 70 | KI | ADR-051 | erratum ≠ change | landed (ADR-051 §2) |
| 71 | KI | ADR-053 | do-not-resurrect keys vs keyed minting | consistent (ADR-053 §4 keeps salted keys while suppressed; ADR-022's trigger not fired) |
| 72 | KI | ADR-006 | `audit` reason on CT-086 | folded (ADR-069 D4) |
| 73 | KI | ADR-008, ADR-009, ADR-012 | `doc_key` ↔ `url_key`; change classes; `host_key` owner | landed (ADR-008; ADR-009; ADR-012) |
| 74 | KI | INV-2 owner | ER and truth scope of schedule independence | folded (ADR-070 §4) |
| 75 | KI | ADR-050 | usage preferences govern `web_public` display | consistent (ADR-021 §4 cites ADR-050) |
| 76 | KI | ADR-066, ADR-067 | lint "statement"; "3×10¹¹ claims" superseded | lint landed (ADR-066); recitation closed (ADR-073 §6 (e)) |
| 77 | SR | ADR-016 | ratify with ADR-034 (Rule T) | landed (both state Rule T; ratified together) |
| 78 | SR | ADR-018 | `light_ml`, `highlight` roles; prefix sharing; space keys | landed (ADR-018 §2; ADR-019 §6) |
| 79 | SR | ADR-019 | read-pool deltas (DI-337, DI-339, DI-347) | landed (ADR-019 §2) |
| 80 | SR | ADR-054 | cache, rerank, window, `h_min`, excerpt SLO rows | pending worksheet v2; content record per ADR-071 §2 |
| 81 | SR | ADR-055 | ≈ −$175k/month; `eu_deep` weights | consistent: follows from ADR-019's pool at v2; `eu_deep` stays K4's |
| 82 | SR | ADR-056 | EU replicas stay at 2 | landed (ADR-056 §4) |
| 83 | SR | ADR-064 | `eval_exploration` separate | landed (ADR-064 §2) |
| 84 | SR | ke-boundary | INV-15 v2 concurrence | landed (concurred) |
| 85 | SR | ADR-013 | C1 completion on T0+T1; CT-220 → CT-319 | landed |
| 86 | SR | ADR-027 | INV-116 text; CT-242 item kind | landed |
| 87 | SR | ADR-014 | DI-334, DI-340 in the T2 tally | folded (ADR-071 §5) |
| 88 | SR | agentic-shell | `46_I1` D11 key; alias wording; CT-048 codes | landed (ADR-033 item 6; CT-048 row) |
| 89 | FCC | ADR-054 | every cluster's DI deltas | pending worksheet v2 (inputs complete; ADR-071 rules) |
| 90 | FCC | ADR-017 | dark reads only under ADR-064 | landed (ADR-017 §5) |
| 91 | FCC | ADR-017 | class-M gates need diff labels (ADR-063 capacity) | landed (ADR-017 §3) |
| 92 | FCC | every plane | HD-9 class on every fitted artifact | landed as a rule (REQ-X2-69); registries are plane-row work |
| 93 | FCC | ADR-059 | L9, L10 semantics; RM0 receipt clock name | consistent: removal ADRs name only `t_rm_accept`, so `t_rm_recv` stands |
| 94 | FCC | ADR-034 | EU `h_min` under N−1 | landed (ADR-034 item 4) |
| 95 | FCC | ADR-066 | runs after the naming ADRs | closed (ADR-073 §6) |

**Agreements the plan required, confirmed:**
- **ADR-016 and ADR-034** state the same per-(R, M) bindability predicate with Rule T, s(r) = max(0, 2·h_min(r) − N(r)). They are ratified together (plan §4 item 4).
- **ADR-026** carries per-field `support_sources` before ADR-049 and ADR-027 depend on them (item 3).
- **ADR-008 and ADR-009** precede their consumers: ADR-015, ADR-031, ADR-049 and ADR-051 use their vocabulary (item 2).
- **ADR-064** constrains ADR-017's dark reads (item 5).
- **ADR-048** fixes CT-071's enum before ADR-049 cites it (item 5).
- **ADR-054** runs last (item 6).

### 3.7 Register aliases updated with their primary item

These are the aliases of plan §3.1–§3.9, unchanged. Each alias row takes its twin's status in the same fold:
- **acquisition-storage:** X1-G-03 = OQ-393; X1-G-22 = OQ-404.
- **dataflow:** X1-G-04 = CF-209; X1-G-05 = OQ-394; X1-G-07 = CF-210; X1-G-37 = CF-225.
- **model-migration:** X1-G-02 = CF-208; X1-G-27…X1-G-36 = OQ-407, OQ-408, CF-219, CF-220, CF-221, CF-222, OQ-409, CF-223, OQ-410, CF-224; X1-G-57…X1-G-61 = OQ-425…OQ-428, CF-229; X1-G-63 = OQ-430; X1-G-64 = OQ-431.
- **ke-boundary:** X1-G-01 = OQ-392; X1-G-08 = CF-211; X1-G-09 = CF-212; X1-G-10 = OQ-396; X1-G-11 = CF-213; X1-G-12 = OQ-397; X1-G-17 = CF-216; X1-G-42 = OQ-412.
- **agentic-shell:** X1-G-20 = OQ-402; X1-G-21 = OQ-403; X1-G-23 = OQ-405; X1-G-24 = CF-217; X1-G-25 = CF-218; X1-G-26 = OQ-406; X1-G-41 = CF-227; X1-G-48…X1-G-56 = OQ-417, OQ-418, (facet of CF-146), OQ-419…OQ-424.
- **removal-compliance:** X1-G-06 = OQ-395; X1-G-13 = CF-214; X1-G-14 = CF-215; X1-G-15 = OQ-398; X1-G-16 = OQ-399; X1-G-18 = OQ-400; X1-G-19 = OQ-401; X1-G-38 = OQ-411; X1-G-44…X1-G-47 = OQ-413…OQ-416.
- **frame-capacity-cost:** X1-G-39 (facet of CF-150); X1-G-40 = CF-226; X1-G-43 = CF-228; X1-G-62 = OQ-429; X1-G-65 = OQ-432.

## 4. End-to-end invariant table (INV-1…INV-193)

**How each verdict was reached.** The cluster that enforces each invariant checked it against `58_X1` §4, which gives the per-walk held and at-risk lists and the cross-walk matrix. Where no walk exercised the invariant, the cluster checked its enforcing contract.
- **holds:** held on every walk that exercised it, or holds by its named mechanism.
- **holds with ADR-…:** holds once the named ADRs land. The first ADRs listed are the ones that close the walk risks.
- **fails:** does not hold today, and the named ADRs fix it.

**Register actions (ADR-070):**
- Every `candidate` becomes `proposed (X2-confirmed end to end)`, and rows already `proposed` or `refined` are marked X2-confirmed. G2 ratifies the set with the ADRs.
- No candidate is rejected on substance. INV-140 is rejected **as a separate row**, because it states INV-58's property for the LLM gateway, and is merged into INV-58 (b). INV-182 is merged into INV-180 (ADR-048 §7).
- "text:" names the ADR whose amended text the register takes. INV-4's frozen text is unchanged (Q-38 C6).

**Counts:** 91 hold, 99 hold with an ADR, 1 fails today (INV-191), and 2 are new (INV-192, INV-193, provisional ids).

| INV | Invariant (short) | Cluster | End to end | Register action |
|---|---|---|---|---|
| INV-1 | Immutable observations | AS | holds with ADR-026, ADR-001 | refined → X2-confirmed; text: ADR-001 D6 |
| INV-2 | Versioned, idempotent derivation | DIP | holds with ADR-011, ADR-010 | refined → X2-confirmed; text: ADR-070 §4 (with ADR-011 §1, ADR-022 §3) |
| INV-3 | Explicit publication | DIP | holds with ADR-011, ADR-016 | refined → X2-confirmed |
| INV-4 | Removal dominates on every read path | RC | holds with ADR-049, ADR-048, ADR-050, ADR-026 | refined → X2-confirmed; text: frozen text unchanged (Q-38 C6); mechanism cell per ADR-049 |
| INV-5 | Attribution and lineage | KB | holds with ADR-026, ADR-027, ADR-031 | refined → X2-confirmed |
| INV-6 | Budget ownership | AG | holds with ADR-040, ADR-043, ADR-044, ADR-017 | refined → X2-confirmed; text: ADR-043 |
| INV-7 | Distinct, named clocks; every lane metric names start, end … | FCC | holds with ADR-059 | refined → X2-confirmed; text: ADR-059 §7 |
| INV-8 | Fail loud, never silently degrade | SR | holds with ADR-030, ADR-043, ADR-018, ADR-032 … | refined → X2-confirmed |
| INV-9 | Entity identity stable | KB | holds with ADR-028 | refined → X2-confirmed |
| INV-10 | Region confinement | RC | holds | refined → X2-confirmed |
| INV-11 | One read set per request | SR | holds with ADR-026, ADR-027, ADR-015, ADR-016 … | proposed → X2-confirmed; text: ADR-015 §2 |
| INV-12 | Monotone, fenced publication | DIP | holds with ADR-044, ADR-016 | proposed → X2-confirmed |
| INV-13 | Ordered per-key application | DIP | holds | proposed → X2-confirmed |
| INV-14 | Stable continuation | AG | holds | proposed → X2-confirmed |
| INV-15 | Open-world reads | KB | holds | proposed → X2-confirmed; text: ADR-038 (v2; KB concurs) |
| INV-16 | Exactly-once effects | DIP | holds with ADR-045, ADR-010 | proposed → X2-confirmed |
| INV-17 | Tier exclusivity | DIP | holds with ADR-008, ADR-026 | proposed → X2-confirmed |
| INV-18 | Wire compatibility | AG | holds with ADR-043, ADR-044, ADR-041 | proposed → X2-confirmed |
| INV-19 | Run-id-first | AG | holds | candidate → proposed (X2-confirmed) |
| INV-20 | Inference never relaxes a hard constraint | SR | holds with ADR-027, ADR-038, ADR-035, ADR-032 | candidate → proposed (X2-confirmed); text: ADR-038 (v2) |
| INV-21 | Additive routing | SR | holds with ADR-027, ADR-032 | candidate → proposed (X2-confirmed) |
| INV-22 | Completeness needs a recall estimate | AG | holds with ADR-046 | candidate → proposed (X2-confirmed) |
| INV-23 | Every capacity figure names population, unit, scenario and … | FCC | holds with ADR-054, ADR-066, ADR-021 | candidate → proposed (X2-confirmed) |
| INV-24 | No wasted expensive work | DIP | holds with ADR-010, ADR-009, ADR-031 | candidate → proposed (X2-confirmed); text: ADR-009, ADR-010 (rider) |
| INV-25 | Never return on a compressed score alone | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-26 | No silent URL loss | AS | holds with ADR-010, ADR-007 | candidate → proposed (X2-confirmed) |
| INV-27 | Policy-versioned URL identity | AS | holds | candidate → proposed (X2-confirmed) |
| INV-28 | Budget conservation per class and window | AS | holds with ADR-004, ADR-006 | candidate → proposed (X2-confirmed); text: ADR-004 D2 |
| INV-29 | Bounded staleness of served docs | AS | holds with ADR-050, ADR-006 | candidate → proposed (X2-confirmed) |
| INV-30 | Aggregate-only demand | AS | holds with ADR-006, ADR-002 | candidate → proposed (X2-confirmed) |
| INV-31 | Fenced, single-gateway egress | AS | holds | candidate → proposed (X2-confirmed) |
| INV-32 | Identity bound at egress | AS | holds | candidate → proposed (X2-confirmed) |
| INV-33 | Validated, pinned destinations | AS | holds | candidate → proposed (X2-confirmed) |
| INV-34 | Fail-closed renderer egress | AS | holds | candidate → proposed (X2-confirmed) |
| INV-35 | A render is an observation | AS | holds with ADR-001 | candidate → proposed (X2-confirmed) |
| INV-36 | Renders reserved before start | AS | holds | candidate → proposed (X2-confirmed) |
| INV-37 | Honest identity, no evasion | AS | holds with ADR-003 | candidate → proposed (X2-confirmed) |
| INV-38 | One flight | AS | holds | candidate → proposed (X2-confirmed) |
| INV-39 | Freshness modes hold | AS | holds with ADR-005 | candidate → proposed (X2-confirmed) |
| INV-40 | Gated write-back | AS | holds with ADR-002 | candidate → proposed (X2-confirmed); text: ADR-002 |
| INV-41 | Extraction determinism | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-42 | Extraction conservation | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-43 | Locator stability | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-44 | Metadata agreement | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-45 | Date stickiness | DIP | holds with ADR-009 | candidate → proposed (X2-confirmed); text: ADR-009 |
| INV-46 | Conservation of emission | DIP | holds with ADR-009 | candidate → proposed (X2-confirmed) |
| INV-47 | Last servable copy | DIP | holds with ADR-008 | candidate → proposed (X2-confirmed) |
| INV-48 | Reversible selection | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-49 | Quota adherence | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-50 | Filter before collapse | SR | holds with ADR-035 | candidate → proposed (X2-confirmed); text: ADR-035, ADR-027 |
| INV-51 | Physical addresses stay local | AS | holds with ADR-001 | candidate → proposed (X2-confirmed) |
| INV-52 | Purge completeness: every copy class registered | RC | holds with ADR-049 | candidate → proposed (X2-confirmed) |
| INV-53 | Presence ≠ validity | DIP | holds with ADR-011 | candidate → proposed (X2-confirmed) |
| INV-54 | Alignment by identity | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-55 | Keys from immediate inputs | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-56 | Acyclic derivation | DIP | holds with ADR-010 | candidate → proposed (X2-confirmed) |
| INV-57 | Read isolation: write work never degrades read pools beyond the … | MM | holds with ADR-017, ADR-019 | candidate → proposed (X2-confirmed) |
| INV-58 | No silent model substitution | MM | holds | candidate → proposed (X2-confirmed); text: ADR-070 §2 (absorbs INV-140) |
| INV-59 | Bound model sets are served in region before activation | MM | holds with ADR-017 | candidate → proposed (X2-confirmed) |
| INV-60 | Canary-verified batch outputs | MM | holds | candidate → proposed (X2-confirmed) |
| INV-61 | Notification is never the authority | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-62 | Dedup horizons cover replay | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-63 | Backpressure never drops accepted work | DIP | holds with ADR-010 | candidate → proposed (X2-confirmed) |
| INV-64 | No upstream coupling across stacks or regions | DIP | holds with ADR-010, ADR-011 | candidate → proposed (X2-confirmed) |
| INV-65 | Serving completeness during change | MM | holds with ADR-016 | candidate → proposed (X2-confirmed); text: ADR-016 |
| INV-66 | At most two live versions | MM | holds with ADR-016 | candidate → proposed (X2-confirmed) |
| INV-67 | Migrations never shrink removal coverage | RC | holds | candidate → proposed (X2-confirmed) |
| INV-68 | Removal closure within RM2 | RC | holds with ADR-049, ADR-053, ADR-050 | candidate → proposed (X2-confirmed) |
| INV-69 | Revoked artifacts are never bound, reused or published | MM | holds with ADR-020 | candidate → proposed (X2-confirmed) |
| INV-70 | No entity ids in claims or mentions | KI | holds with ADR-022, ADR-027, ADR-049 | candidate → proposed (X2-confirmed) |
| INV-71 | Predicate ids never reused; `@version` on every row | KI | holds | candidate → proposed (X2-confirmed) |
| INV-72 | Retraction ≠ negation | KI | holds | candidate → proposed (X2-confirmed) |
| INV-73 | The three confidences stay distinct | KI | holds | candidate → proposed (X2-confirmed) |
| INV-74 | Valid time never from an observation clock | KI | holds | candidate → proposed (X2-confirmed) |
| INV-75 | Every KE projection rebuildable at a cut | KI | holds with ADR-023, ADR-028 | candidate → proposed (X2-confirmed) |
| INV-76 | Grounding and derivability | KI | holds | candidate → proposed (X2-confirmed) |
| INV-77 | Retraction requires a coverage proof | KI | holds | candidate → proposed (X2-confirmed) |
| INV-78 | Absence-based vendor retraction needs a complete manifest and … | KI | holds | candidate → proposed (X2-confirmed) |
| INV-79 | Licence governs rendering and citation | KB | holds with ADR-026, ADR-027, ADR-029, ADR-049 | candidate → proposed (X2-confirmed) |
| INV-80 | Template-repeated content: one claim per host | KI | holds with ADR-021, ADR-031 | candidate → proposed (X2-confirmed) |
| INV-81 | The merge rule | KI | holds with ADR-023, ADR-027 | candidate → proposed (X2-confirmed); text: ADR-023 |
| INV-82 | Identity changes are deterministic, recorded decisions | KI | holds with ADR-022 | candidate → proposed (X2-confirmed) |
| INV-83 | Locks dominate every automatic path | KI | holds | candidate → proposed (X2-confirmed) |
| INV-84 | Read paths never mint or write identity | KI | holds | candidate → proposed (X2-confirmed) |
| INV-85 | No resurrection of suppressed entities | KI | holds with ADR-022, ADR-053 | candidate → proposed (X2-confirmed) |
| INV-86 | Redirects one hop and acyclic | KI | holds with ADR-022, ADR-028 | candidate → proposed (X2-confirmed) |
| INV-87 | Corporate actions never merge identities | KI | holds | candidate → proposed (X2-confirmed) |
| INV-88 | Copies are one witness | KI | holds with ADR-023 | candidate → proposed (X2-confirmed) |
| INV-89 | Truth is a pure function of declared inputs | KI | holds with ADR-023 | candidate → proposed (X2-confirmed) |
| INV-90 | Every statement names its explanation inputs | KI | holds | candidate → proposed (X2-confirmed) |
| INV-91 | Inferred valid-time bounds are witness-anchored, with basis | KI | holds with ADR-023, ADR-051 | candidate → proposed (X2-confirmed); text: ADR-051 §2 |
| INV-92 | An accepted public statement has a displayable, unsuppressed … | KI | holds with ADR-023, ADR-028 | candidate → proposed (X2-confirmed) |
| INV-93 | Uncontested claims never update trust | KI | holds | candidate → proposed (X2-confirmed) |
| INV-94 | The breadth cap on unestablished sources | KI | holds | candidate → proposed (X2-confirmed) |
| INV-95 | Hysteresis and a per-slot flip limit | KI | holds | candidate → proposed (X2-confirmed) |
| INV-96 | Plan independence | KB | holds | candidate → proposed (X2-confirmed) |
| INV-97 | No silent caps | KB | holds | candidate → proposed (X2-confirmed) |
| INV-98 | Read at t over `[K_floor, w]` | KB | holds with ADR-026, ADR-028, ADR-044 | candidate → proposed (X2-confirmed) |
| INV-99 | Grounding only through the registry | KB | holds with ADR-027 | candidate → proposed (X2-confirmed) |
| INV-100 | Removal → unknown, never no | KB | holds | candidate → proposed (X2-confirmed) |
| INV-101 | Probability samples with stored π; judges are not labels | KI | holds | candidate → proposed (X2-confirmed) |
| INV-102 | Every quality number names its full frame | KI | holds with ADR-024 | candidate → proposed (X2-confirmed) |
| INV-103 | Fit/eval separation | KI | holds with ADR-024 | candidate → proposed (X2-confirmed) |
| INV-104 | Frozen-cut comparison; a no-op gives an empty diff | KI | holds | candidate → proposed (X2-confirmed) |
| INV-105 | Coverage names its reference population | KI | holds | candidate → proposed (X2-confirmed) |
| INV-106 | No tenant data in frames | KI | holds | candidate → proposed (X2-confirmed) |
| INV-107 | Routing determinism | SR | holds with ADR-032, ADR-064 | candidate → proposed (X2-confirmed) |
| INV-108 | Encoder/view agreement | MM | holds with ADR-018 | candidate → proposed (X2-confirmed) |
| INV-109 | Hard constraints from the request only | SR | holds with ADR-038 | candidate → proposed (X2-confirmed); text: ADR-038 (v2) |
| INV-110 | Deadline safety | SR | holds | candidate → proposed (X2-confirmed) |
| INV-111 | Single I/O boundary | SR | holds | candidate → proposed (X2-confirmed) |
| INV-112 | Correctness nodes never degrade | SR | holds with ADR-035, ADR-034, ADR-037 | candidate → proposed (X2-confirmed) |
| INV-113 | Bounded amplification | SR | holds | candidate → proposed (X2-confirmed) |
| INV-114 | Interest-counted cancellation | SR | holds | candidate → proposed (X2-confirmed) |
| INV-115 | Deterministic fusion | SR | holds | candidate → proposed (X2-confirmed) |
| INV-116 | One result per key | SR | holds with ADR-008, ADR-027, ADR-035 | candidate → proposed (X2-confirmed); text: ADR-035, ADR-027 |
| INV-117 | Fused scores are internal | SR | holds | candidate → proposed (X2-confirmed) |
| INV-118 | Stage monotonicity | SR | holds | candidate → proposed (X2-confirmed) |
| INV-119 | Bounded promotion | SR | holds | candidate → proposed (X2-confirmed) |
| INV-120 | Deterministic, internal scores | SR | holds with ADR-036, ADR-038 | candidate → proposed (X2-confirmed) |
| INV-121 | Terminating deep loop | SR | holds with ADR-036 | candidate → proposed (X2-confirmed) |
| INV-122 | Rerank reads indexed text only | SR | holds | candidate → proposed (X2-confirmed) |
| INV-123 | Verbatim unit-run excerpts | SR | holds | candidate → proposed (X2-confirmed) |
| INV-124 | Every excerpt has reproducing locators | SR | holds | candidate → proposed (X2-confirmed) |
| INV-125 | No hidden-block text in any excerpt | SR | holds with ADR-037 | candidate → proposed (X2-confirmed) |
| INV-126 | Highlight work ≤ one L-pool batch per request | SR | holds | candidate → proposed (X2-confirmed) |
| INV-127 | No unsupported delivered statement | AG | holds with ADR-046 | candidate → proposed (X2-confirmed); text: ADR-046 |
| INV-128 | Citations ⊆ pack ⊆ read set | AG | holds with ADR-027 | candidate → proposed (X2-confirmed) |
| INV-129 | No instruction disables grounding | AG | holds | candidate → proposed (X2-confirmed) |
| INV-130 | No evidence, no value | AG | holds | candidate → proposed (X2-confirmed) |
| INV-131 | Untrusted content never steers | AG | holds | candidate → proposed (X2-confirmed) |
| INV-132 | The controller owns stopping | AG | holds | candidate → proposed (X2-confirmed) |
| INV-133 | Item only if all criteria `yes` | AG | holds with ADR-044 | candidate → proposed (X2-confirmed); text: ADR-044 |
| INV-134 | One live item per entity key | AG | holds | candidate → proposed (X2-confirmed) |
| INV-135 | No repeated paid verification | AG | holds with ADR-044 | candidate → proposed (X2-confirmed); text: ADR-044 |
| INV-136 | No monitor re-delivery | AG | holds with ADR-051 | candidate → proposed (X2-confirmed); text: ADR-051 §5 |
| INV-137 | Valid, cited enrichments | AG | holds with ADR-044 | candidate → proposed (X2-confirmed) |
| INV-138 | Log-ordered billing | AG | holds with ADR-044 | candidate → proposed (X2-confirmed) |
| INV-139 | Holds resolve only on evidence | AG | holds | candidate → proposed (X2-confirmed) |
| INV-140 | No silent model substitution | AG | holds | merged into INV-58 (b) (ADR-070) |
| INV-141 | Job isolation | AG | holds | candidate → proposed (X2-confirmed) |
| INV-142 | Controller determinism | AG | holds | candidate → proposed (X2-confirmed) |
| INV-143 | Code lines and package names verbatim | SR | holds | candidate → proposed (X2-confirmed) |
| INV-144 | Version attribution carries rule, clock and cut; unknown never … | SR | holds with ADR-038, ADR-039 | candidate → proposed (X2-confirmed) |
| INV-145 | Removal reaches code examples, including cluster … | RC | holds | candidate → proposed (X2-confirmed) |
| INV-146 | Bounded spend | AG | holds with ADR-043 | candidate → proposed (X2-confirmed); text: ADR-043 |
| INV-147 | Tenant confinement | AG | holds with ADR-041 | candidate → proposed (X2-confirmed) |
| INV-148 | Retention class dominates sinks | RC | holds | candidate → proposed (X2-confirmed) |
| INV-149 | No credential passthrough | AG | holds | candidate → proposed (X2-confirmed) |
| INV-150 | Rank safety | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-151 | Stats-independent bytes | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-152 | One analyser | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-153 | No hidden new rare term | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-154 | Space closure | MM | holds with ADR-016 | candidate → proposed (X2-confirmed) |
| INV-155 | Codebook closure | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-156 | Filter exactness | DIP | holds with ADR-013 | candidate → proposed (X2-confirmed) |
| INV-157 | Deterministic shard response | DIP | holds | candidate → proposed (X2-confirmed) |
| INV-158 | Count soundness | DIP | holds with ADR-013 | candidate → proposed (X2-confirmed) |
| INV-159 | Filter determinism | DIP | holds with ADR-013 | candidate → proposed (X2-confirmed) |
| INV-160 | Three-valued exactness in the KE | KB | holds | candidate → proposed (X2-confirmed) |
| INV-161 | Residency precedes activation | MM | holds with ADR-016 | candidate → proposed (X2-confirmed); text: ADR-016 |
| INV-162 | Logical release, physical materialisation; a release id never … | MM | holds | candidate → proposed (X2-confirmed) |
| INV-163 | Overlay closure | DIP | holds with ADR-015 | candidate → proposed (X2-confirmed) |
| INV-164 | Bounded residency window | DIP | holds with ADR-015, ADR-016 | candidate → proposed (X2-confirmed); text: ADR-070 §5 (with ADR-016 Rule T) |
| INV-165 | Politeness bound | AS | holds with ADR-004 | candidate → proposed (X2-confirmed); text: ADR-004 D1 |
| INV-166 | Fail-closed robots for automation | AS | holds with ADR-003 | candidate → proposed (X2-confirmed) |
| INV-167 | Verdict provenance | AS | holds with ADR-003 | candidate → proposed (X2-confirmed); text: ADR-003 |
| INV-168 | Monotone-down signals | AS | holds | candidate → proposed (X2-confirmed) |
| INV-169 | Kind-matched gate class at activation | FCC | holds with ADR-065 | candidate → proposed (X2-confirmed) |
| INV-170 | Judge and gold independence | FCC | holds with ADR-061 | candidate → proposed (X2-confirmed) |
| INV-171 | Named evaluation numbers | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-172 | Census for zero tolerance | FCC | holds with ADR-065 | candidate → proposed (X2-confirmed) |
| INV-173 | No tenant text in evaluation data except opt-in, region-confined | FCC | holds with ADR-064, ADR-017 | candidate → proposed (X2-confirmed) |
| INV-174 | Per-slice gating, worst slice reported | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-175 | Determinism canary | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-176 | Named measurement; quantiles merged, never averaged | FCC | holds with ADR-059 | candidate → proposed (X2-confirmed) |
| INV-177 | Telemetry is subordinate; sink content classes | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-178 | Tested restores; deny set first | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-179 | No authority from time alone (epochs, self-fence) | FCC | holds with ADR-044, ADR-016 | candidate → proposed (X2-confirmed) |
| INV-180 | One home, fenced; one cross-region quorum | RC | holds with ADR-048 | candidate → proposed (X2-confirmed); text: ADR-048 §7 (absorbs INV-182) |
| INV-181 | Every suppression has a basis and evidence | RC | holds | candidate → proposed (X2-confirmed) |
| INV-182 | Adds commute; lifts single-writer | RC | holds with ADR-048 | merged into INV-180 (ADR-048 §7) |
| INV-183 | Registered egress only | RC | holds with ADR-048, ADR-003 | candidate → proposed (X2-confirmed) |
| INV-184 | Untrusted bytes without secrets or routes | RC | holds | candidate → proposed (X2-confirmed) |
| INV-185 | Attested, non-executable artefacts only | RC | holds | candidate → proposed (X2-confirmed) |
| INV-186 | Legal hold is the only override | RC | holds | candidate → proposed (X2-confirmed) |
| INV-187 | Most-restrictive composition | AS | holds with ADR-003, ADR-050 | candidate → proposed (X2-confirmed) |
| INV-188 | Cost and price never mix | FCC | holds with ADR-055, ADR-043 | candidate → proposed (X2-confirmed) |
| INV-189 | Every dollar attributed (≥ 99.9%) | FCC | holds | candidate → proposed (X2-confirmed) |
| INV-190 | Forward-only repricing; commitments ≤ 12-month floor | FCC | holds with ADR-057 | candidate → proposed (X2-confirmed) |
| INV-191 | Unit costs reproducible from (worksheet version, price-book … | FCC | fails today → holds with ADR-054, ADR-055 | candidate → proposed; status "fails today" until ADR-054 v2 |
| INV-192 | Lift restores reachability | RC | holds with ADR-050 §2 | new (ADR-070 §6; provisional id) |
| INV-193 | AI-use reservation | RC | holds with ADR-050 §3 | new (ADR-070 §6; provisional id) |

**The three invariants with the most cross-plane exposure** (from 58_X1's cross-walk matrix, confirmed here):
- **INV-4 (removal dominates).** Its frozen text holds through the deny set itself. It failed through copies the deny set never sees: rendered entity pages, novelty memory, the citation index, generated outputs and stored vectors used as seeds. ADR-049 registers each copy class, puts a field-level filter on CT-378's `support_sources` (with whole-page suppression as the fallback) and adds the `GetVector` deny check. ADR-048 makes the heartbeat the freshness proof under home loss, and ADR-050 adds the lift companion (INV-192).
- **INV-11 (one read set per request).** It holds per request through a model-set switch only under the per-(R, M) binding predicate shared by ADR-016 and ADR-034, with Rule T's surge groups. ADR-015 §2 adds carried entries, and ADR-072 confirms that a head-copy content replacement needs no new exception.
- **INV-8 (fail loud).** It is held by one disclosure per degradation: no silent tier change (ADR-032), disclosed degraded binding (ADR-034), `INDEX_FROZEN` (ADR-038), the `ceiling_reached` stop cause (ADR-043), the warm-tier latency disclosure (ADR-030) and space-keyed scores (ADR-018).

## 5. ADR index (ADR-001…ADR-073)

All are `Proposed`, with Ticket X2. "Items reconciled" lists the plan item ids each ADR disposes of. Ratify-or-close rows are in §3.5, and each ADR's Context gives its full reconciliation list. The 7 DI-only items (CF-052, CF-055, CF-056, CF-058, CF-063, CF-207, Y3-X5) go straight to ADR-054 as worksheet deltas. ADR-069…ADR-073 are consolidator ADRs: they reconcile what no single cluster could see. The G2 column gives the ADR's §6 group.

| ADR | Title | Cluster | Items reconciled | G2 |
|---|---|---|---|---|
| ADR-001 | Observation payload identity | AS | 6: CF-061, Y3-X1, CF-057, Y5-X8, Y5-X7, CF-059 | — |
| ADR-002 | Live-fetch write-back admission predicate | AS | 6: CF-050, OQ-072, CF-069, OQ-307, Y3-X2, Y10-X1 | confirm |
| ADR-003 | Politeness and robots policy | AS | 6: Q-39a, X1-G-22, Y3-X6, CF-062, CF-183, OQ-350 | confirm |
| ADR-004 | Render and subresource accounting | AS | 6: CF-060, Y3-X3, Y3-X10, CF-064, Y3-X9, OQ-108 | — |
| ADR-005 | Live-fetch (C6) semantics | AS | 6: CF-023, OQ-098, Y3-X12, OQ-099, Y3-X8, CF-031 | confirm |
| ADR-006 | Frontier and crawl-class plan | AS | 9: X1-G-03, Y3-X14, Y3-X13, OQ-083, OQ-073, OQ-119, OQ-308, Y4-N3, OQ-074 | — |
| ADR-007 | Crawl history, Snapshot topology and the crawl-state store role | AS | 8: OQ-015, OQ-058, OQ-133, OQ-134, OQ-347, Y5-X1, Y5-X12, CF-002 | decide |
| ADR-008 | One `doc_key` per member document, the `norm_url` rename and the public `id` | DIP | 4: X1-G-07, CF-210, CF-051, CF-074 | — |
| ADR-009 | Materiality vocabulary with one consumer map | DIP | 4: Y4-N2, Y5-X6, Y4-N7, CF-081 | — |
| ADR-010 | Streaming-lane topology | DIP | 9: X1-G-04, CF-209, X1-G-05, OQ-077, Y4-N8, CF-085, CF-225, X1-G-37, CF-086 | — |
| ADR-011 | Derivation and propagation control | DIP | 8: CF-082, CF-088, CF-089, Y5-X5, Y7-X9, Y5-X13, Y5-X9, CF-032 | — |
| ADR-012 | Document-processing interfaces | DIP | 7: Y4-N4, Y4-N9, OQ-126, Y4-N5, CF-071, CF-075, CF-076 | — |
| ADR-013 | Shard view formats and query statistics | DIP | 18: CF-171, Y7-X1, CF-163, Y7-X5, CF-164, Y7-X4, CF-160, Y7-X3, CF-161, Y7-X20, CF-172, CF-174, Y7-X6, OQ-336, CF-173, Y7-X22, OQ-334, OQ-317 | decide; probe |
| ADR-014 | T2 tier budget and the dense recall floor (applies Q-39(c)) | DIP | 6: Q-39c, Y7-X10, Y7-X11, CF-162, Y7-X7, OQ-061 | — |
| ADR-015 | Release lineage | DIP | 11: CF-159, Y7-X2, CF-165, Y7-X15, Y7-X14, CF-141, Y9-X13, OQ-277, CF-047, Y7-X12, Y7-X8 | — |
| ADR-016 | Embedding-model cutover per region, tier and replica (58_X1 DC-1) | MM | 16: X1-G-02, CF-208, Y7-X17, X1-G-27, CF-205, OQ-389, Y12-X6, X1-G-28, OQ-161, X1-G-32, CF-222, X1-G-29, CF-219, X1-G-30, CF-220, X1-G-63 | — |
| ADR-017 | Migration capacity, gate time and eval frames (58_X1 DC-7) | MM | 12: X1-G-33, X1-G-34, CF-223, X1-G-35, X1-G-36, CF-224, OQ-155, X1-G-58, X1-G-59, X1-G-60, X1-G-61, CF-229 | decide |
| ADR-018 | Read-set model-set consistency across a switch | MM | 8: X1-G-31, CF-221, X1-G-57, X1-G-64, CF-096, OQ-159, Y6-X13, Y7-X18 | — |
| ADR-019 | Model-plane pools and priority classes | MM | 8: Y5-X4, Y5-X2, Y8-X13, Y5-X3, Y4-N1, OQ-103, Y5-X10, Y5-X14 | decide |
| ADR-020 | Model lifecycle policy | MM | 3: CF-093, OQ-321, OQ-322 | decide |
| ADR-021 | Claim and evidence identity; one KE population vocabulary | KI | 6: CF-097, OQ-164, CF-101, CF-098, Y12-X2, CF-001 | — |
| ADR-022 | Identity-resolution refinements | KI | 5: CF-103, CF-104, CF-105, OQ-188, OQ-114 | — |
| ADR-023 | Truth-discovery inputs | KI | 7: CF-109, Y6-X5, OQ-200, CF-108, OQ-172, OQ-221, Y6-X9 | decide |
| ADR-024 | KE quality-gate semantics | KI | 6: CF-117, CF-118, CF-119, CF-120, OQ-225, OQ-224 | decide |
| ADR-025 | KE extraction base and KE worksheet folds | KI | 6: CF-100, OQ-174, OQ-059, CF-102, CF-111, Y6-X11 | — |
| ADR-026 | Entity-page renderer | KB | 5: X1-G-01, OQ-392, X1-G-09, CF-212, OQ-214 | — |
| ADR-027 | KE items in web results | KB | 6: X1-G-08, CF-211, X1-G-11, CF-213, X1-G-12, X1-G-10 | — |
| ADR-028 | KE read semantics for consumers | KB | 12: CF-114, CF-115, OQ-210, Y6-X6, CF-116, Y6-X4, CF-110, CF-113, CF-192, CF-099, OQ-170, Y9-X18 | — |
| ADR-029 | Dispute rendering in `compat` (Y6 Q-E) | KB | 3: CF-107, OQ-199, Y6-X3 | decide |
| ADR-030 | KE hot set, partitioning and the warm tier (applies Q-39(d)) | KB | 6: Q-39d, X1-G-42, Y6-X1, CF-106, CF-112, Y7-X19 | informational |
| ADR-031 | FC-1 inbound contract | KB | 6: CF-087, Y6-X12, X1-G-17, CF-216, OQ-176, OQ-180 | — |
| ADR-032 | Request pipeline and routing (HLD v1 §8 → v2) | SR | 9: Y8-X2, Y8-X1, Y9-X8, Y7-X13, Y8-X9, Y8-X10, CF-136, Y9-X10, OQ-238 | — |
| ADR-033 | Result and generative caching | SR | 8: CF-124, CF-125, CF-126, CF-127, OQ-240, Y8-X8, CF-135, Y9-X9 | decide |
| ADR-034 | Read-set binding text and `h_min` per region | SR | 4: CF-178, Y7-X21, OQ-346, Y8-X6 | — |
| ADR-035 | Candidate pipeline order | SR | 8: CF-128, CF-129, CF-130, Y8-X4, OQ-121, OQ-247, OQ-248, OQ-124 | probe |
| ADR-036 | Rerank ↔ highlight geometry and scorer roles | SR | 7: Y8-X3, Y8-X5, OQ-362, CF-131, OQ-251, OQ-255, Y8-X12 | — |
| ADR-037 | Hydration and excerpt policy | SR | 9: CF-132, Y8-X11, OQ-256, OQ-257, OQ-258, CF-138, OQ-105, OQ-107, OQ-345 | decide; probe |
| ADR-038 | Filter semantics and wire disclosures | SR | 10: Y4-N6, CF-073, OQ-111, CF-122, OQ-234, OQ-110, OQ-243, Y8-X7, OQ-371, Y8-X14 | probe |
| ADR-039 | Code-context surface (I5) | SR | 5: OQ-294, OQ-295, OQ-300, OQ-301, Y9-X20 | decide |
| ADR-040 | API-key lifecycle and secrets (applies Q-39(b)) | AG | 10: Q-39b, X1-G-21, Y10-X3, CF-156, Y10-X2, CF-157, Y10-X7, CF-152, OQ-302, Y10-X4 | decide |
| ADR-041 | Gateway context and the J1/J2 boundary | AG | 7: OQ-306, Y10-X5, Y10-X8, Y10-X9, Y10-X6, Y10-X10, Y10-X11 | — |
| ADR-042 | API conventions and developer-surface fidelity | AG | 9: OQ-011, CF-030, CF-042, OQ-039, OQ-042, CF-034, OQ-312, Y10-X12, OQ-014 | — |
| ADR-043 | Websets money (58_X1 DC-5) | AG | 7: X1-G-20, X1-G-24, CF-217, X1-G-23, X1-G-48, CF-195, OQ-370 | probe |
| ADR-044 | Cancellation across the job runtime | AG | 15: X1-G-25, CF-218, X1-G-26, X1-G-49, X1-G-50, CF-146, X1-G-51, X1-G-52, X1-G-53, X1-G-54, X1-G-55, X1-G-56, Y9-X12, CF-145, Y9-X16 | probe |
| ADR-045 | Job-runtime limits, identities and sizing | AG | 12: Y9-X1, X1-G-41, CF-227, OQ-293, OQ-291, OQ-289, OQ-286, CF-139, Y9-X4, Y9-X19, CF-137, Y9-X11 | decide |
| ADR-046 | Shared collection engine and verdict vocabularies | AG | 5: Y9-X5, Y9-X7, Y9-X6, CF-140, OQ-037 | — |
| ADR-047 | Agentic product defaults | AG | 11: OQ-262, OQ-265, OQ-263, OQ-264, OQ-266, OQ-270, OQ-271, OQ-284, OQ-285, OQ-038, OQ-036 | decide; probe |
| ADR-048 | Removal authority across regions (Q-41(f) item 1) | RC | 6: Q-41f-1, CF-191, OQ-369, Y11-X1, Y11-X2, Y11-X3 | ratify |
| ADR-049 | Removal reach into derived and rendered copies (58_X1 DC-2, D-R1) | RC | 12: X1-G-13, CF-214, X1-G-06, X1-G-38, X1-G-44, X1-G-45, X1-G-16, OQ-399, X1-G-15, OQ-398, CF-091, Y7-X16 | confirm |
| ADR-050 | Suppression lifecycle at acquisition and per-surface usage preferences | RC | 5: CF-054, CF-215, X1-G-14, Y3-X11, OQ-349 | confirm |
| ADR-051 | Corrections contract (58_X1 DC-6) | RC | 6: X1-G-18, X1-G-19, OQ-401, X1-G-46, X1-G-47, OQ-158 | confirm |
| ADR-052 | Erasure scope (Q-41(f) item 7) | RC | 2: Q-41f-7, OQ-375 | ratify |
| ADR-053 | Legal-obligation and privacy defaults | RC | 10: CF-094, CF-095, OQ-156, OQ-157, OQ-187, OQ-163, OQ-376, OQ-377, OQ-379, Y11-X9 | counsel; confirm |
| ADR-054 | Capacity worksheet v2 and HLD v2 §6.2 (applies Q-41(c)) | FCC | 12: Q-41c, OQ-390, CF-005, CF-015, OQ-057, Y11-X11, CF-202, Y11-X5, CF-144, Y9-X3, Y11-X8, OQ-287 | ratify (low) |
| ADR-055 | Cost conventions and the price book | FCC | 8: X1-G-62, CF-092, Y12-X1, Y9-X14, OQ-268, CF-201, Y9-X15, CF-080 | ratify (low) |
| ADR-056 | Region-loss posture and availability target (Q-41(f) item 2) | FCC | 4: Q-41f-2, CF-193, OQ-368, Y11-X7 | ratify |
| ADR-057 | Commitment posture (Q-41(f) item 8) | FCC | 4: Q-41f-8, OQ-380, OQ-143, Y5-X11 | ratify |
| ADR-058 | Premium synthesis SKUs (Q-41(f) item 9) | FCC | 2: Q-41f-9, OQ-381 | ratify |
| ADR-059 | Lane and clock registry v2 (INV-7) | FCC | 7: Y3-X4, Y6-X2, CF-228, X1-G-43, OQ-117, X1-G-65, Y3-X7 | — |
| ADR-060 | HD-9 boundary across planes | FCC | 13: OQ-053, OQ-102, OQ-120, OQ-173, OQ-184, OQ-198, OQ-223, OQ-250, OQ-320, OQ-326, Y6-X7, OQ-185, Y6-X8 | ratify (interpretation) |
| ADR-061 | Judges above the write-pool cap (Q-41(f) item 3) | FCC | 2: Q-41f-3, OQ-356 | ratify |
| ADR-062 | The comparison adapter (Q-41(f) item 4) | FCC | 2: Q-41f-4, OQ-357 | ratify (+ cap raise to run) |
| ADR-063 | Label capacity and human effort (Q-41(f) item 5) | FCC | 5: Q-41f-5, OQ-358, OQ-186, OQ-222, Y6-X10 | ratify |
| ADR-064 | Opt-in evaluation logs (Q-41(f) item 6) | FCC | 2: Q-41f-6, OQ-239 | ratify |
| ADR-065 | Evaluation gate evidence | FCC | 6: CF-188, OQ-359, CF-189, CF-190, Y11-X6, Y11-X4 | — |
| ADR-066 | One glossary with a lint | FCC | 10: CF-121, CF-134, CF-150, X1-G-39, CF-151, CF-226, X1-G-40, Y9-X17, Y9-X2, CF-149 | — |
| ADR-067 | *(withdrawn in the public edition)* | FCC | — | — |
| ADR-068 | Register and program-text closures (records Q-41(e)) | FCC | 15: Q-41e, CF-203, CF-204, CF-027, CF-007, OQ-007, OQ-008, OQ-009, OQ-019, OQ-021, OQ-028, OQ-029, OQ-276, Y4-N10, Y11-X10 | — |
| ADR-069 | Contracts map: one ownership rule, owner rulings, two new rows, folded deltas | X2 | CT-001…CT-377 owner cells; CT-X2-KB-01 → CT-378; `agentic-shell` §8 → CT-379; 24 cross-cluster contract deltas | confirm |
| ADR-070 | Invariant register v2 | X2 | INV-1…INV-191 verdicts; INV-58/INV-140; INV-180/INV-182; INV-2 and INV-164 hand-offs; inv-x1d-c and the usage rule → INV-192, INV-193 | — |
| ADR-071 | Cross-cluster figure reconciliations | X2 | ADR-007 vs ADR-012 (KV state); ADR-012 vs ADR-037 (content record); ADR-017 vs ADR-030 (KE replica); ADR-017 vs ADR-055 (lifecycle figure); ADR-014 vs DI-334 | — |
| ADR-072 | B-stream ratifications that no cluster carried | X2 | CF-067, CF-068 | confirm |
| ADR-073 | Cross-cluster hand-off closures and glossary intake | X2 | seven hand-off topics (§3.6): entity-host exclusion, ER verifier class, usage gate, usage cache bound, K2 entries, glossary intake (lane, witness), price-book rows | confirm |

## 6. Items for the operator at G2 (each with a recommended default)

G2 is non-blocking (Q-26). Drafting proceeds on each default below, and overruling one changes at most the ADR point named. **No item contradicts a ruled HD or §Q entry**, so no Q-25 interrupt arises. A1 does change the *text* of HD-10, under the Q-41(f) item 1 working default, and is put to the operator explicitly for that reason.

**A. Ratify the Q-41(f) working defaults (9)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| A1 | Removal across regions (Q-41f-1; OQ-369, CF-191, Y11-X1…X3) | K2's cross-region quorum (2 home + 2 EU voters + a witness voter in the home jurisdiction's DR region) holds the suppression set and its heartbeat. K3's semantics apply: adds are idempotent from any region, and lifts are leader-issued by id. A replica fails closed only when its newest applied heartbeat is older than `D_max`. Region-originated adds happen only while the quorum is unreachable. **HD-10 gains one stated exception: removal state is replicated by quorum.** | ADR-048 |
| A2 | Region-loss posture (Q-41f-2; OQ-368, CF-193, Y11-X7) | EU spillover in FROZEN mode, 99.9% availability for C0. A standby is the 99.99% upgrade path. Lever #7 (secondary replicas 2 → 1) stays blocked | ADR-056 |
| A3 | Judges above the write-pool cap (Q-41f-3; OQ-356) | judges of any class, through the Q-30 gateway, independent of the judged model, never fed tenant text | ADR-061 |
| A4 | Comparison adapter (Q-41f-4; OQ-357) | designed, and run only under an explicit grant plus K3's terms check. One pass costs ≈ $175, above the $10 Q-12 cap, so **no cap raise now**: a smoke slice only | ADR-062 |
| A5 | Label capacity (Q-41f-5; OQ-358, OQ-186, OQ-222, Y6-X10) | one `human` parameter group of ≈ 296 annotator-hours/day across F3, F6, K1 and K3. Capacity lengthens gates and never weakens them. `annotator_usd_per_h` is a placeholder | ADR-063 |
| A6 | Opt-in eval logs (Q-41f-6; OQ-239) | C2, region-confined, never on by default. A separate `eval_exploration` flag is required for randomised plans. Dark reads come only from opted-in tenants (ADR-017 §5) | ADR-064 |
| A7 | Erasure scope (Q-41f-7; OQ-375) | global erasure. Region scope applies only to court orders that map to a region and to tenant-region bases | ADR-052 |
| A8 | Commitment posture (Q-41f-8; OQ-380, OQ-143, Y5-X11) | the `55_K4` D2 portfolio, with a 12-month floor ceiling and 1 year as the sensitivity case. Block rate $5.97 per GPU-hour | ADR-057 |
| A9 | Premium synthesis SKUs (Q-41f-9; OQ-381) | class S within Exa-like prices and no premium SKU at C0. A shortfall goes to a self-hosted mid class or a priced SKU, never to a silent upgrade | ADR-058 |

**B. Ratify an interpretation, plus two low-stakes rows (3)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| B1 | HD-9 boundary (OQ-053, OQ-102, OQ-120, OQ-173, OQ-184, OQ-185, OQ-198, OQ-223, OQ-250, OQ-320, OQ-326; Y6-X7, Y6-X8) | Fitted scalars, calibrators, wrappers, centroids, rotations and PQ codebooks are configuration in four declared classes (C-policy, C-stats, C-index, C-rules), gated by K1. Model weights never change. G1 B8's ≤ 1.5B cap binds bulk extraction only, and the ER escalation band (≤ 0.5%) runs through the gateway on class M | ADR-060 |
| B2 | Provider LLM capacity (OQ-287) | Report the ≈ 56× self-serve tier gap as a check row. Basis: "negotiated with ≥ 2 providers, plus the self-hosted lane", UNVERIFIED | ADR-054 §4 |
| B3 | Compute-unit publication (OQ-268) | Publish the CU (alias ACU) rate-card weights: $0.10 billed, COGS ≤ $0.04 kept internal | ADR-055 §5 |

**C. Decide; the defaults are recorded (24 decisions, 29 register rows)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| C1 | OQ-133: a DR copy of raw crawl history | No at C0. DR covers metadata and the served set's packs (≈ 1 PB), which avoids ≈ $165k/month and ≈ 48.9 PB. Accepted risk: Snapshot and history pause on home loss | ADR-007 D3 |
| C2 | OQ-134: Snapshot in read regions | Home region only at C2, refused before metering elsewhere. EU pins stay in scope | ADR-007 D2 |
| C3 | OQ-334: domain filter semantics | A bare host means host + `www.`. `*.d` means subdomains plus the apex. Paths match by byte prefix, and the policy is versioned (+ probe) | ADR-013 §8 |
| C4 | OQ-317: South-East Asian script segmentation | UAX #29 at C0, with per-script recall flagged; dictionary segmentation at C1 | ADR-013 §9 |
| C5 | OQ-155: bake window after a migration | 72 h on T0 + T1 after the last regional cutover; T2 contracts at that cutover | ADR-017 §6 |
| C6 | OQ-103: PDF/OCR budget | Yes at C2 (≈ 42 H100-class GPUs). The OCR backfill (≈ 278k H100-hours) is a separate impact plan that needs operator approval | ADR-019 §4 |
| C7 | OQ-321: embedding-model licence policy | Permissive OSI licences only, applied registry-wide. A licence loss means `revoked` plus a forced migration | ADR-020 §2 |
| C8 | OQ-322: migration budget and cadence | ≤ 2 planned full re-embeds a year, budgeted at 2 × the quoted lifecycle figure (≈ $2.7–2.8M/year; ADR-071 §4). At most 1 a month; forced migrations sit outside the budget | ADR-020 §3 |
| C9 | Q-C (OQ-172, OQ-221, Y6-X9): licence-limited vendor facts | They may corroborate but never carry a public statement. They are never cited and never a ranking or Resolve feature, and filters use them only with a `filter_use` grant | ADR-023 §5 |
| C10 | Q-G (OQ-224): publishing KE quality estimates | Internal only at C0 | ADR-024 §6 |
| C11 | Q-E (CF-107, OQ-199, Y6-X3): disputes in `compat` | Omit a disputed single-valued field unless it leans (P ≥ 0.6, margin ≥ 0.2). `extended` lists `disputes[]` | ADR-029 |
| C12 | CF-125: semantic answer cache | None. At C1, opt-in candidate reuse within one session, the same (R, M) and `FilterSpec`, never for QC-02/07/08. This amends HLD v1 §8 D10, which G1 accepted | ADR-033 item 5 |
| C13 | OQ-256: publisher snippet controls | Honour `nosnippet`, `max-snippet` and `data-nosnippet` in query-dependent excerpts; `record_only` for Contents `text` | ADR-037 item 3 |
| C14 | OQ-294: a code version policy on Search | None at C1. `strict` is for internal callers only; an `extended` hint is a C2 candidate | ADR-039 item 1 |
| C15 | OQ-295: repositories without a licence | The same posture as other public pages. Repository source files are not indexed before C2, and then only under a licence ruling | ADR-039 item 2 |
| C16 | OQ-300: a dedicated code-example index | C2, gated by S-QC09's example-recall gate | ADR-039 item 3 |
| C17 | OQ-302, CF-152: secret read-back in `compat` | Read back from a sealed secret: admin host only, audited, rate-limited, with a per-team opt-out. `extended` omits it | ADR-040 §5 |
| C18 | OQ-286: durable ZDR intermediate state | Yes, encrypted per job and crypto-shredded at terminal + 10 min | ADR-045 §6 |
| C19 | OQ-262: billing `insufficient_evidence` Answers | Bill a delivered 200 after synthesis. Empty-gate answers (no LLM call) are zero-priced | ADR-047 §1 |
| C20 | OQ-265: unsupported statements | Drop them; an `extended` annotate option at C1 | ADR-047 §2 |
| C21 | OQ-270: a code-execution tool | None before C2. At C2, a sandboxed, network-less calculator behind K1 evidence | ADR-047 §5 |
| C22 | OQ-271: contact enrichment | A CT-056 provider at C2 with ZDR eligibility recorded and per-team opt-in; no first-party harvesting | ADR-047 §5 |
| C23 | OQ-284: Websets for ZDR-default residency teams | Exa-exact refusal under ZDR. Opting out of ZDR enables in-region Websets | ADR-047 §6 |
| C24 | OQ-285: HD-8 write-back | Opt-in at C3: public cited evidence only, de-identified, delayed ≥ 24 h, from k ≥ 2 independent jobs | ADR-047 §7 |

**D. Counsel readings (4)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| D1 | CF-095, OQ-156: GDPR Art. 19 recipient notice | No per-item notice at C0. Recipients are enumerable, and an `extended` event is reserved | ADR-053 §2 |
| D2 | OQ-376: is indexing TDM? | No. Extraction and generative use are TDM; indexing is the `search` use | ADR-053 §6 |
| D3 | OQ-377: data-broker status and DROP ingest | No registration assumed at C0. DROP ingest is a C2 extension, off by default | ADR-053 §7 |
| D4 | OQ-379: a transparency report | Internal at C0. If published, aggregates only, with a minimum cell of 10 | ADR-053 §8 |

**E. Confirm (low stakes; 11 from the clusters, 3 from X2)**

| # | Item | Default | ADR |
|---|---|---|---|
| E1 | X1-G-22 / OQ-404 | job-originated URLs use `subpage` mode: the user-token group if present, otherwise `*`, failing closed on UNKNOWN | ADR-003 D2 |
| E2 | OQ-307 | region-pinned tenants never write back to the home region | ADR-002 D1 |
| E3 | OQ-098 | a 304 satisfies `maxAgeHours: 0` only on hosts with validator reliability ≥ 0.99 | ADR-005 D2 |
| E4 | OQ-099 | a 25% partition floor per read region, stated in advance | ADR-005 D4 |
| E5 | X1-G-15 / OQ-398 | erasure hides sole-support derived fields in job outputs; a takedown removes quotes and citations | ADR-049 §5 |
| E6 | X1-G-19 / OQ-401 | value-correction intake is internal at C0, its outcomes are a recrawl plus a review item, and the public surface is `extended` at C1 or later | ADR-051 §4 |
| E7 | OQ-349 | the usage-preference mapping applies per surface, including Contents | ADR-050 §3 |
| E8 | OQ-158 | corrections are enumerated into tenant outputs, never rewritten | ADR-051 §6 |
| E9 | OQ-157 | no clear-text escrow of erasure suppressions | ADR-053 §3 |
| E10 | OQ-187 | salted do-not-resurrect keys, kept only while the suppression is active | ADR-053 §4 |
| E11 | OQ-163 | no personal contact data on shared person entities | ADR-053 §5 |
| E12 | contract owners | the seven owner rulings (CT-306 → G2; CT-316, CT-281, CT-286 → H1; CT-283 → I5; CT-348 → K1; CT-214 → CT-345) | ADR-069 |
| E13 | CF-067, CF-068 | head-copy replacement on Search; HIPAA omitted freshness is cache-only | ADR-072 |
| E14 | glossary and hand-offs | "lane" and "witness" are qualified in normative text; the seven hand-off closures | ADR-073 |

**F. One Q-12 probe grant (1).** Read-only calls, logged per probe, within the $10 cap. The clusters estimate well under $1 in total: agentic-shell "well under $1", serving-runtime ≈ $0.06–0.10, dataflow ≤ $0.03. Each default stands until a probe contradicts it. *Recommended:* grant it once. The probes:
- X1-G-23: `canceledReason` on a search-only cancel and on a failure;
- X1-G-55: the 19 Websets event types, the cancel-path payloads, and whether monitors keep firing after a cancel;
- OQ-263: Answer inline citations;
- OQ-264: Answer `outputSchema` limits;
- OQ-334: domain semantics;
- OQ-105: verbosity on a tabbed page;
- OQ-110: a date filter on results that lack `publishedDate`;
- OQ-121 with OQ-247: a syndicated story, and a same-site-heavy query;
- OQ-257: highlight order, and Contents without `query`;
- Y8-X7: `type: neural` and `score`;
- OQ-234: a short, name-only query under language filtering.

**G. Informational (1).** Q-39(d) as applied (ADR-030). The KE hot set lands at 8 nodes per replica: −$185k/month gross, ≈ −$161k net of the ≈ $24k warm tier. That is not the 7-node, −$232k end of the ruling's range, because F3's 0.48 TB of replicated rows does not fit in 7 nodes. *Default:* accept 8. The 7-node point would also move product ER rows off the hot set.

## 7. Changes HLD v1 needs for HLD v2 (input for Y13)

HLD v1 (`Y2`) stays frozen (Q-38). Y13 redraws it as HLD v2 from the list below. Each row names the ADR that changes it, and no other HLD line changes. Requirement-level amendments are listed in the cluster files: acquisition-storage §6, agentic-shell §7, ke-internal §3.7, serving-runtime §1, removal-compliance §5 and each ADR's "Requirement ids".

**7.1 Frame-level text**

| HLD v1 text | Change for v2 | ADR |
|---|---|---|
| HD-10 (single write region; replicated serving) | one stated exception: removal state is held by a cross-region quorum with a heartbeat, while review and the legal store stay home (G2 A1) | ADR-048 §8 |
| §4.2 component register | E3 owns the model-serving plane (was "unassigned"; Q-38 C5). G5 owns the entity-page renderer (CT-378). J1 owns the lease broker (CT-379). I4 owns the citation index (CT-376) | ADR-019; ADR-026; ADR-069; ADR-049 |
| §5.4 contract map | replaced by this note's §2: 379 rows, one owner each, with the ownership rule. It gains a disconnect column per lane | ADR-069; ADR-044 §11 |
| §7 invariant list | INV list v2: the §4 statuses, INV-58/INV-140 and INV-180/INV-182 merged, the INV-2 and INV-164 texts, INV-192 and INV-193 | ADR-070 |

**7.2 §4.1 the system shape**

| Box | Change | ADR |
|---|---|---|
| Acquisition → observation layer | P-OBS as a create-only pack, or a pointer on head-digest equality. The content head is per primary representation. `source_class = ke` for rendered entity pages | ADR-001; ADR-026 §5 |
| Substrate | drawn as the E2 DAG with node kinds and stage groups. D3's admission verdict sits on the streaming lane. The previously unowned E4 edges are drawn: outlinks → C1, the link graph, robots-directive emission and the FC-1 `withdraw` emitter | ADR-011; ADR-010; ADR-049 §6–§7 |
| Index build and publication (G) | the segment store, serving directory (CT-327), pin replay (CT-331), stats lookup (CT-304), tier-routing summary (CT-330), compaction (CT-328) and membership log (CT-356) inside the existing boxes. Segments are replicated to regions (Regions row restated) | ADR-015 |
| Model plane | one class register (origin × resource stage, including the new `resolve` stage). Read pool ≈ 301–302 GPUs (Q 6, H 166, L ≈ 90–91, V ≈ 37, archive 2) | ADR-019; ADR-073 §2 |
| Knowledge Engine | the renderer as a G5 box emitting CT-378. KE reads bind `K = (ts, D)` with a `K_floor` horizon. One watermark per partition-replica, with `t_safe(scope)` = min over the scope's partitions of max over replicas. `product` moves to a warm tier | ADR-026; ADR-028 (c); ADR-030 |
| Serving | H1 "classify (4-stage cascade) + route, after bind". H2 gains the exact-repeat result cache (tenant, R, M) and the deep-lite / deep loops. H3 runs lexical ∪ dense (including fresh-lane L0) ∪ entity ∪ geo ∪ live ∪ version → eligibility → collapse → fusion. H5 loses the result cache, and I2 loses the deep loops | ADR-032; ADR-033; ADR-035 |
| Shell | edge order S0 → S0a → … → S11. One context object (CT-290 ⊂ CT-287). The lease broker (CT-379). The shed-once rule on H2's admission signal | ADR-041 §3, §7, §8 |
| Removal | the K3 service's state sits in the cross-region quorum. Field-level hydration filtering on CT-378's `support_sources` | ADR-048; ADR-049 |

**7.3 §4.3 the paths, hop by hop**

| Hop | Change | ADR |
|---|---|---|
| W1 | tier periods read as envelopes; per-URL intervals are value-optimal inside them (CF-055) | acquisition-storage §3 row 2 |
| W3 | P-OBS = create-only pack (or a pointer on head-digest equality) → one fenced shard commit → ack | ADR-001 D3 |
| Processing | `stage_parse_per_s` = 70,602/s mean (91,752/s peak). Commit units ≈ 9.1×10⁴ rows/s in ≈ 64 shard-commits/s | ADR-009 (DI-243); ADR-010 |
| O1 | "`0` ⇒ `t_fetch ≥ t_req − 60 s`; reuse permitted". Coalescing is a mechanism, not a contract | ADR-005 D1 |
| O2 | one eight-condition write-back predicate; home-region execution only; ZDR writes nothing | ADR-002 D3 |
| Search live path | a newer admissible head copy may replace a stale indexed copy (four conditions). HIPAA `/contents` with the field omitted is cache-only | ADR-072 |
| R1–R3 → R1, R2, R3a–c | admit → S0 → result cache → bind (per (R, M), `h_min` per region) → classify + route → plan. The tier comes from `type` only, and `recommendedTier` is advisory | ADR-032 item 1; ADR-034; serving-runtime §3.1 |
| R4 | hedge only to a replica bindable for (R, M). Below `h_min`, degraded binding with no hedge target | ADR-034; ADR-016 |
| R6 | the deny filter also runs inside `Fuse`, as eligibility before rank assignment and any cut | ADR-035 |
| R7 | `Fuse` order merge → eligibility → collapse → fuse → elect → bands → window W = max(d_L + 2, ⌈1.1·d_L⌉). Deep tiers use pool-then-rerank | ADR-035; ADR-036 |
| R8 | a one-GET record (IR + units + display metadata) of the indexed observation. The usage gate applies before packing. Lexical highlight fallback before omission | ADR-037; ADR-073 §3 |
| R9 | `INDEX_FROZEN`; `PARTIAL_RESULTS` reasons in both profiles, with coverage in `extended` only | ADR-038 |
| KE path | every Search and Answer KE read binds `K_R = ke_cut`. KE statement items carry their supports and `K`. Band 0 is the entity page's observation | ADR-027; ADR-028 |
| Removal path | adds are quorum-committed. The heartbeat is the freshness proof. The field-level filter has a whole-page fallback. Registered copy classes 31–34 | ADR-048; ADR-049 |
| Job path | Websets envelope = min(ceiling, key budget, team available), leased in rolling chunks from J1 (CT-379). The cancel fence; terminal at cancel + 5 s; `HOME_OUTAGE` journal | ADR-043; ADR-044 |

**7.4 §5 product contracts**
- **§5.2 and §5.3.** The key lifecycle is `active → exposed → revoked → deleted` (Q-39(b), ADR-040). The MCP two-lifetime sentence (ADR-042 §5) and the gateway-failover sentence (ADR-044 §12) are added. Find Similar `score` is comparable only within one model set (ADR-018 §3). Answer billing and unsupported-statement defaults follow ADR-047 (G2 C19, C20). The semantic cache is deferred (ADR-033, G2 C12).
- **§5.1 vocabulary.** The qualified homonyms of ADR-066 and ADR-073 apply.

**7.5 §6 numbers**
- **§6.2 is regenerated from worksheet v2** (ADR-054), never edited by hand. ADR-071's combination rules apply:
  - KV state ≈ 159.7 TB per copy and ≈ 24 KV nodes;
  - the content record is ADR-012's formula plus the units term, with `ir_overhead_ratio` applied once;
  - the KE blue/green replica is priced at ADR-030's rate for ADR-017's hours;
  - DI-334's views enter T2 RAM only after the `obs_id` lever;
  - one presentation rule for the migration lifecycle figure.
- **Lines that change:**
  - the result-cache hit rate is ≈ 5% (DI-320);
  - the read-GPU line is restated (ADR-019);
  - the KE hot set has 8 nodes per replica (ADR-030);
  - the T2 tally is ≈ 703.7 of 717 GiB, with the alarm at 99% (ADR-014);
  - fetch attempts are 9.93×10⁹/day at 1.30 attempts per success (CF-207);
  - "$8.25M … LLM unpriced" is superseded (ADR-054).
- **§6.1 populations.** KE statements (3×10¹¹) and per-source claims (6×10¹¹) are separate populations (ADR-021).

**7.6 §7 consistency and freshness**

| Item | Change | ADR |
|---|---|---|
| Heads; RM-C | content head = the newest admissible observation by `t_fetch` within the policy-designated primary representation | ADR-001 D1 |
| Identities (`14_B3` D1) | one `doc_key` per member document; the `norm_url` rename; digest over the decoded body; user-fetch dedup by `flight_id`; the vendor dedup key without `delivery`; source-keyed `claim_id` | ADR-008; ADR-001 D2; ADR-005 D5; ADR-031 (ii); ADR-021 |
| Lanes (`14_B3` D3) | registry v2: LD1, LD2, LR1; the KE chain L8 → (L9) → L10 → L6 (→ L7); one vendor L2; `t_mod`; per-lane SLIs and drill ids | ADR-059 |
| Read sets (`14_B3` D4) | binding per (R, M), `h_min` per region, Rule T; `K = (ts, D)`, `K_floor`; the age test on `t_seen` | ADR-034; ADR-016; ADR-028; ADR-037 item 9 |
| Optional views (`14_B3` D6) | hold, then degrade | ADR-011 |
| Content replacement (`14_B3` D7) | live fetch **or** a newer admissible head copy, disclosed | ADR-072 |
| Pagination and GC (`14_B3` D10) | the KE cursor horizon | ADR-028 (b) |
| Removal (`14_B3` D11, D14) | fail closed on heartbeat age; reach rows for rendered documents and job outputs; the quorum | ADR-048 §3, §8; ADR-049 §2, §5 |
| Effects (`14_B3` D12 item 7) | schedule independence scoped for ER and truth tables | ADR-022 §3; ADR-070 §4 |

**7.7 §8 routing (from serving-runtime §3.2)**
- **The D3 rule's replacement sentence.** Every plan keeps the baseline generators, lexical and dense over the bound release including its fresh-lane L0 segments, and every hard filter. A class never changes the tier, and tier hints only add tiers.
- **The routing table.** "Tier → escalation" becomes "Requested tier → `recommendedTier` (advisory)". QC-06 runs union mode on any synchronous tier with `RESULTS_NOT_EXHAUSTIVE` and advises Websets or Agent.
- **Amended cells:**
  - QC-07: `fresh_window` heap 200;
  - QC-02: containment verified by H4;
  - QC-09: a bounded version-match feature;
  - QC-12: the source's near-duplicate cluster is excluded.
- **D10, agent-traffic serving.** An exact-normalised cache scoped to the tenant and (R, M), with no removal epoch in the key, plus C1 opt-in candidate reuse.
- **Recency.** An explicit date filter is hard, and an inferred window is a soft prior.
- **Language.** The query-language filter is conditional on language-ID confidence and query length, and `und` passes.
- Sources: ADR-032, ADR-033, ADR-038.

**7.8 §11 failure modes and drills.**
- **Home-region loss.** FROZEN mode with EU spillover at 99.9% (ADR-056). Spend continues on the `HOME_OUTAGE` journal (ADR-043 §5). Removal fails closed only on heartbeat age (ADR-048). A DR restore fails closed for cancels (ADR-044 §10).
- **Drills.** The new drills are I4-FD-6 (ADR-059) and the two drills of ADR-073 §5.

**7.9 Other frozen B-stream text amended in its spec Part** (the notes stay frozen):
- `11_B1`: D9 (the public `id`, ADR-008; the cache key, ADR-033); D10 row 17 (ADR-072); D13 (the entity payload, ADR-028 (h)).
- `12_B4` D10b: the cache key excludes the deny epoch (CF-123, ADR-033).
- `13_B2`: D8 / REQ-B2-13 (segment replication, ADR-015); D2's tier periods as envelopes (CF-055).

**7.10 What worksheet v2 receives.** These are inputs to ADR-054, listed so Y13 can cite v2's lines:
- **acquisition-storage** §3: 12 rows;
- **dataflow-index-publication**, Register deltas → Design inputs: DI-225, DI-234, DI-243, DI-244, DI-258, DI-264, DI-407, DI-408, DI-416, DI-438, DI-446 and DI-486;
- **model-migration** §5.1: pools, the dual-write pool and T0 rescoring (DI-482, DI-483);
- **ke-internal** §6 row 1: KE populations and folds;
- **ke-boundary** §5: DI-481, DI-485, DI-300, DI-260 and the Q-39(d) re-size;
- **serving-runtime** §6: DI-319, DI-320, DI-332, DI-337, DI-339, DI-347, plus new rows;
- **agentic-shell** §9 row 3;
- **removal-compliance** §6 item 11;
- **ADR-071** (the five combination rules) and **ADR-073** §2 and §7 (the ER verifier line; the price-book rows).

## Open questions

1. **Worksheet v2 has not been regenerated yet. This is a coordinator action, not an operator question.**
   - **Status.** ADR-054's one change set is unblocked: all nine clusters have handed in their DI deltas, and ADR-071 and ADR-073 §2, §7 say how the overlapping rows combine.
   - **Why not here.** The change set edits `docs/design/capacity/`, which this brief does not assign.
   - **Recommendation.** Dispatch it as one bounded unit before Y13. It edits `assumptions.csv`, runs `capacity.py --check` and lists any delta without a disposing ADR under "unapplied".
   - **Hedge until it lands.** The spec carries two numbers per contested line, with worksheet v1 first and the reconciled value beside it (Q-41(c)). INV-191 stays "fails today".
2. **The register fold is large and has to be done in one pass.** It covers:
   - 137 contract producer cells, 24 folded contract deltas and 2 new contract rows;
   - 298 CF and OQ status changes, plus their aliases;
   - 193 invariant statuses;
   - the glossary intake.
   A partial fold would leave Part III's drafting reading cluster-local owners. *Hedge:* REQ-X2-77 and REQ-X2-78's lints fail the spec build on any CT row that has no owner, two owners, or a missing ADR citation.
3. **The field-level removal filter depends on a renderer that does not exist yet.** INV-4's field-level filter needs CT-378's per-field provenance, produced by the renderer. Until v0 has it, ADR-049's whole-page fallback over-hides entity pages. That is a known, bounded, low-impact cost (removal-compliance risk candidate).
4. **Measurements that several ADRs depend on at once.** Each ADR's revisit trigger names its threshold, and K1 or K2 measures the value at v0:
   - gateway CPU per subresource (ADR-004);
   - `rendered_dom_bytes` on the real mix (ADR-007);
   - T2 reads per shard-query and the `obs_id` NVMe lever (ADR-014, ADR-071 §5);
   - ER verifier GPUs (ADR-073 §2);
   - `support_keys_per_rendered_doc` (ADR-049);
   - the EU N−1 T0 load (ADR-034, ADR-056);
   - provider LLM capacity (ADR-054 §4).
5. **New §Q candidates.** None beyond the §6 batch. The one item worth the operator's explicit attention is A1's change to HD-10's text. Q-41(f) pre-authorised it as a working default, so it is not an interrupt. The q-candidates returned with this note are the §6 groups.

## Spec requirements emitted

**REQ-X2-01…REQ-X2-76** are the cluster requirements, renumbered in plan order. Each acceptance hook is unchanged. The cluster-local id is given in brackets so the cluster files and ADR-070's reference (REQ-X2-RC-05 = REQ-X2-63) resolve. ke-internal, ke-boundary and agentic-shell emitted no new ids; their amendments to existing REQs are listed in their files.

1. **REQ-X2-01 (MUST)** The content head is chosen within the policy-designated primary representation, then by W1. *Acceptance:* a fixture whose static re-fetch is an empty shell after a good render keeps the rendered head; K2's `head_mode_flip` counter is exported. *[was REQ-X2AS-01, `acquisition-storage`]*
2. **REQ-X2-02 (MUST)** Every digest is SHA-256 over the decoded body. *Acceptance:* the same page delivered gzip-encoded and identity-encoded yields one payload and one pointer observation. *[was REQ-X2AS-02, `acquisition-storage`]*
3. **REQ-X2-03 (MUST)** A render commits its own `obs_id`. *Acceptance:* a render-direct fixture yields two observations that share `g` and differ in profile and `obs_id`. *[was REQ-X2AS-03, `acquisition-storage`]*
4. **REQ-X2-04 (MUST)** Live-fetch write-back follows ADR-002: nothing from ZDR, nothing home-bound from read-region execution, and the shared head only through the predicate. *Acceptance:* FD-C6-9's ZDR canary is absent everywhere; a read-region write attempt to the home table is refused. *[was REQ-X2AS-04, `acquisition-storage`]*
5. **REQ-X2-05 (MUST)** Robots precedence and modes follow ADR-003. *Acceptance:* the three D1 fixtures; `job_selected` and missing provenance map to `subpage`; UNKNOWN in `subpage` admits nothing. *[was REQ-X2AS-05, `acquisition-storage`]*
6. **REQ-X2-06 (MUST)** The outcome enum carries `challenge(kind)` and `payment_required_402`, and the header allow-list carries `Content-Usage` and `cf-mitigated`. *Acceptance:* a challenge fixture and a 402 fixture map to their classes with no retry or render. *[was REQ-X2AS-06, `acquisition-storage`]*
7. **REQ-X2-07 (MUST)** Per-host accounting applies both INV-165 budgets with coupled decreases. *Acceptance:* a 429 on a render request lowers both `cap_rate` and `render_view_rate`. *[was REQ-X2AS-07, `acquisition-storage`]*
8. **REQ-X2-08 (MUST)** The gateway is provisioned for page, user and subresource attempts, and K2 measures subresource attempts per render and CPU per subresource. *Acceptance:* the capacity report shows three populations. *[was REQ-X2AS-08, `acquisition-storage`]*
9. **REQ-X2-09 (MUST)** C6 live escalation follows ADR-004 D5 (CT-100 policy, CT-103 p75 + 0.5 s and a free slot). *Acceptance:* a `never` template is never rendered live; a short-deadline fixture returns `LIVE_RENDER_SKIPPED`. *[was REQ-X2AS-09, `acquisition-storage`]*
10. **REQ-X2-10 (MUST)** Observation dedup follows ADR-005 D5's per-actor table. *Acceptance:* a replayed flight commits once; a crawler retry and a user flight on one URL never collide. *[was REQ-X2AS-10, `acquisition-storage`]*
11. **REQ-X2-11 (MUST)** Never-fetched URLs have a prior-based priority and a deterministic order. Fast-path first fetches carry `lane_hint = fresh`. *Acceptance:* X1a's 10⁴-candidate fixture; LD2 p50 ≤ 2 min for canary news-sitemap URLs. *[was REQ-X2AS-11, `acquisition-storage`]*
12. **REQ-X2-12 (MUST)** `robots` is a named CT-087 class with a floor equal to its due work, and T_max misses carry a `miss_reason`. *Acceptance:* a cold-start drill stays within the 2% per-cell robots cap; an uncounted miss raises an alarm. *[was REQ-X2AS-12, `acquisition-storage`]*
13. **REQ-X2-13 (MUST)** Every CT-018 part passes one gate, and `DocUtilityAggregate` is CT-088's hourly projection. *Acceptance:* a below-k, ZDR, pinned and read-region fixture contributes nothing per document. *[was REQ-X2AS-13, `acquisition-storage`]*
14. **REQ-X2-14 (MUST, C2; pending OQ-134)** Snapshot is refused before metering outside the home region, and EU pins register their roots with the EU content store. *Acceptance:* a read-region Snapshot fixture is refused unmetered; an EU pin survives home-region GC. *[was REQ-X2AS-14, `acquisition-storage`]*
15. **REQ-X2-15 (MUST)** One `doc_key` definition: the member document's `url_key`, immutable. `cluster.canonical_doc_key` is the representative. *Acceptance:* the identity-table lint finds one definition, and a canonical re-election re-keys no `docs` row. *[was REQ-X2-DIP-01, `dataflow-index-publication`]*
16. **REQ-X2-16 (MUST)** One D1-owned `ChangeClass@v`, and every consumer cites it with a projection and a reference. *Acceptance:* the registry lint finds no consumer-local materiality threshold. *[was REQ-X2-DIP-02, `dataflow-index-publication`]*
17. **REQ-X2-17 (MUST)** Every payload-bearing observation appends a `docs` row version. Pointer observations never do. *Acceptance:* in a replay, row-version appends = payload-bearing observations ± 0.1%. *[was REQ-X2-DIP-03, `dataflow-index-publication`]*
18. **REQ-X2-18 (MUST)** G-EMB embeds only rows admitted at the current `verdict_gen` (as REQ-X1a-02). *Acceptance:* embedded docs/s = admitted ∧ material ± 1% in a replay. *[was REQ-X2-DIP-04, `dataflow-index-publication`]*
19. **REQ-X2-19 (MUST)** The L1i allocation puts each hop in exactly one `bud_l1_*` line, summing to 300 s. *Acceptance:* the worksheet sum, and K2 component metrics per line. *[was REQ-X2-DIP-05, `dataflow-index-publication`]*
20. **REQ-X2-20 (MUST)** `docs.outlinks → C1` is an edge-register row with transport, class, effect key, position, retention ≥ 7 days and a pressure rule (as REQ-X1a-03). *Acceptance:* a replayed batch has no second effect, and under RED no accepted candidate is lost. *[was REQ-X2-DIP-06, `dataflow-index-publication`]*
21. **REQ-X2-21 (MUST)** Required views follow ADR-011 §3 per tier: the T0-update vector is required up to 1,800 s, and fresh degrades at H. *Acceptance:* in a GPU-outage drill, T0 non-fresh updates stay one version stale for ≤ 30 min with no dense dip, and L1i[fresh] p99 ≤ 300 s. *[was REQ-X2-DIP-07, `dataflow-index-publication`]*
22. **REQ-X2-22 (MUST)** Admission controllers decrease multiplicatively and increase additively, with hysteresis. *Acceptance:* the stall drill drains in ≤ 1.5 T with discovery shed. *[was REQ-X2-DIP-08, `dataflow-index-publication`]*
23. **REQ-X2-23 (MUST)** Each host-record field has one owner table, keyed by `host_key`. *Acceptance:* a schema lint finds no field in two tables. *[was REQ-X2-DIP-09, `dataflow-index-publication`]*
24. **REQ-X2-24 (MUST)** All views of a segment share URL sort-key ordinals under one `sort_key_policy_version`. *Acceptance:* the manifest checker refuses mixed versions. *[was REQ-X2-DIP-10, `dataflow-index-publication`]*
25. **REQ-X2-25 (MUST)** Shards hold no term-statistics table. Term weights and `stats_gen` travel with the query. *Acceptance:* shard RAM inventory, and a `stats_gen` mismatch returns `BAD_QUERY`. *[was REQ-X2-DIP-11, `dataflow-index-publication`]*
26. **REQ-X2-26 (MUST)** T2 dense R_idx@100 ≥ 0.90. Every M-class release touching a T2-served view passes the T2-served stratum. Replicas or the D11 switch only follow a recorded regression. *Acceptance:* the gate record names the stratum, and the remedy ADR cites the failing report. *[was REQ-X2-DIP-12, `dataflow-index-publication`]*
27. **REQ-X2-27 (MUST)** One T2 per-node RAM block in the worksheet, alarming at 99% of usable. A new per-document line carries a node delta. *Acceptance:* `capacity.py` reproduces ADR-014 §4. *[was REQ-X2-DIP-13, `dataflow-index-publication`]*
28. **REQ-X2-28 (MUST)** A carried view presents its source key. INV-11 admits recorded carries only. *Acceptance:* the per-document agreement checker passes on a replay with carries, and lineage resolves every carry to its source. *[was REQ-X2-DIP-14, `dataflow-index-publication`]*
29. **REQ-X2-29 (MUST)** CT-268 stamps are produced by G5 and never reset. *Acceptance:* a space-switch drill and a tier-move drill create no new `first_visible_release` values. *[was REQ-X2-DIP-15, `dataflow-index-publication`]*
30. **REQ-X2-30 (MUST)** A release names ≤ 2 bindable model sets, each with its `QueryEncoderConfig` and views, and closure is checked per set. The per-region model-set choice is a fenced directory pointer, not manifest content. *Acceptance:* REQ-X1-07's soak fixture, with home on M_B, the EU on M_A and releases every Δ. *[was REQ-X2MM-01, `model-migration`]*
31. **REQ-X2-31 (MUST)** Rule T: every model set bindable by a request admitted in the last hot window is servable on ≥ h_min(r) in-sync replicas of its shard groups. Plans add `s(r)` surge groups per non-fitting tier, or carry an approved, alarmed `degraded` fallback. *Acceptance:* 3-replica and 2-replica swap drills never bind below h_min without disclosure. *[was REQ-X2MM-02, `model-migration`]*
32. **REQ-X2-32 (MUST)** Model-set switches ramp by tenant-sticky cohorts (1 → 10 → 50 → 100%) per region, primary first, and halt on a 6× burn. *Acceptance:* an injected burn halts at the first step (REQ-X1e-13). *[was REQ-X2MM-03, `model-migration`]*
33. **REQ-X2-33 (MUST)** The exact-repeat result cache keys on (R, M). *Acceptance:* a cross-model-set cache-hit test finds zero hits. *[was REQ-X2MM-04, `model-migration`]*
34. **REQ-X2-34 (MUST)** CT-134 carries a `retiring` slot with a tier predicate, binding is by row scope, and the slot is mutually exclusive with `building`. *Acceptance:* REQ-X1e-04's bake fixture. *[was REQ-X2MM-05, `model-migration`]*
35. **REQ-X2-35 (MUST)** A generation is fresh-class in every tier while bindable in any region, and `dual-write` otherwise. *Acceptance:* REQ-X1e-05's backlog drill during the soak. *[was REQ-X2MM-06, `model-migration`]*
36. **REQ-X2-36 (MUST)** The impact plan v2 names a pool and rate id for every hour and every (generation, tier, class), gates with wall time and frames, the dark-read policy id, the bake, the archive and the KE slot. *Acceptance:* the schema check rejects an unowned or unexcepted on-demand interval (REQ-X1e-06). *[was REQ-X2MM-07, `model-migration`]*
37. **REQ-X2-37 (MUST)** Staged gates are screens of ≤ 4 h with bounded speculation. The M gate has 48 h on live-cut and closed-corpus frames, and gate records list frames with their `space_id`s. *Acceptance:* a rehearsal records gate wall times against the plan (REQ-X1e-07, -08). *[was REQ-X2MM-08, `model-migration`]*
38. **REQ-X2-38 (MUST)** Dark reads run only under ADR-064's policy id, on staged replicas, outside the response path. Operational checks use synthetic replay. *Acceptance:* the eligibility lint finds no dark read outside opt-in (REQ-X1e-09). *[was REQ-X2MM-09, `model-migration`]*
39. **REQ-X2-39 (MUST)** A rollback target keeps `servable ∧ floor_met` in every region through the bake, and `archive_until(M)` follows retention roots. *Acceptance:* a rollback drill at bake hour 70 activates without warm-up, and a frame replay on day 30 binds M_A. *[was REQ-X2MM-10, `model-migration`]*
40. **REQ-X2-40 (MUST)** One encode per execution. M is complete only with a space-keyed `RouterRelease` (and `FusionPolicy` where CC is enabled), each P-gated. *Acceptance:* a plan audit across a migration finds one encode per trace, and the checker refuses an incomplete M_B. *[was REQ-X2MM-11, `model-migration`]*
41. **REQ-X2-41 (MUST)** KE requests bind K = (ts, D(M)). *Acceptance:* a fixture with a generation g+1 query against D_g is refused or routed to D_{g+1}. *[was REQ-X2MM-12, `model-migration`]*
42. **REQ-X2-42 (MUST)** One class register (origin × stage) and one protection order, with `repair` ≥ 10% of non-reserved capacity. *Acceptance:* a write-pool backlog drill during a migration shows no serving generation and no repair starved. *[was REQ-X2MM-13, `model-migration`]*
43. **REQ-X2-43 (MUST)** Revocation is checked at binding, reuse, publication, readiness and evaluation. *Acceptance:* REQ-A6-02 (ii) extended. *[was REQ-X2MM-14, `model-migration`]*
44. **REQ-X2-44 (SHOULD)** The licence gate re-runs at registration and when each migration enters `proposed`. A licence loss produces a forced-migration plan with a deadline. *Acceptance:* a registry fixture with a changed licence opens a migration record. *[was REQ-X2MM-15, `model-migration`]*
45. **REQ-X2-45 (MUST)** The read path runs S0 → result cache → bind → classify → plan. S0 is release-independent, and CT-061 is produced after binding. *Acceptance:* traces show zero encoder spans on hits, and a classification timestamp later than the bind timestamp. *[was REQ-X2SR-01, `serving-runtime`]*
46. **REQ-X2-46 (MUST)** No plan's tier profile differs from the one `type` implies. `RESULTS_NOT_EXHAUSTIVE` / `LOCATION_UNRESOLVED` disclose the two named mismatches. *Acceptance:* a plan audit over 10⁴ sampled traces. *[was REQ-X2SR-02, `serving-runtime`]*
47. **REQ-X2-47 (MUST)** One result-cache key (ADR-033 item 1) covers every field that can change the response, includes `tenant_id` and (R, M), and excludes the deny epoch. *Acceptance:* a key-coverage test per parameter; a remove-then-read test. *[was REQ-X2SR-03, `serving-runtime`]*
48. **REQ-X2-48 (MUST)** Binding uses h_min per region with the health clamp. Below h_min, the group binds at h = n_healthy with no hedge target and `binding_degraded` in the span and the token. *Acceptance:* EU N−1 and 2-of-3 primary drills never stall binding, never mix releases, and alarm. *[was REQ-X2SR-04, `serving-runtime`]*
49. **REQ-X2-49 (MUST)** Hard filter and deny precede rank assignment, collapse and any cut inside `Fuse`. Collapse precedes rank assignment. *Acceptance:* a property test on random lists with ineligible and duplicate members. *[was REQ-X2SR-05, `serving-runtime`]*
50. **REQ-X2-50 (MUST)** Band-1 containment is decided only by H4, and at most one `RESTRICTIONS_RELAXED` is emitted per response. *Acceptance:* QC-02 fixtures in which H5's assertion never fires. *[was REQ-X2SR-06, `serving-runtime`]*
51. **REQ-X2-51 (MUST)** Light pairs are 256 positions (48 + 32 + 176) in both roles. H4's light window comes from CT-239 `rr-light`, and window ids are unit ranges. *Acceptance:* the trace shows one score per (model, query, window) per request. *[was REQ-X2SR-07, `serving-runtime`]*
52. **REQ-X2-52 (MUST)** A multilingual scorer serves a role for a language only after that role's sub-slice passes K1's gate for that language. *Acceptance:* gate records per (model, language, role). *[was REQ-X2SR-08, `serving-runtime`]*
53. **REQ-X2-53 (MUST)** One ranged GET returns the IR, the units and the display metadata for a served `obs_id`. *Acceptance:* a hydration trace with exactly one content GET per result. *[was REQ-X2SR-09, `serving-runtime`]*
54. **REQ-X2-54 (SHOULD)** The excerpt SLO (`highlights_fallback:lexical`, `highlights_omitted`) is measured per region per hour, separately from the result-set partiality SLO. *Acceptance:* a K2 metric and alarm. *[was REQ-X2SR-10, `serving-runtime`]*
55. **REQ-X2-55 (MUST)** No explicit filter admits a document whose value for it is unknown, and the default language filter never excludes `und` or `zxx`. *Acceptance:* a K1 census (REQ-K1-05) with zero violations. *[was REQ-X2SR-11, `serving-runtime`]*
56. **REQ-X2-56 (MUST)** Under region state FROZEN, every Search response carries `INDEX_FROZEN{since, region}` (and every Contents response in `extended`). *Acceptance:* the K2-1 drill. *[was REQ-X2SR-12, `serving-runtime`]*
57. **REQ-X2-57 (MUST)** D3 never clusters two documents whose version intervals are disjoint at confidence ≥ medium. *Acceptance:* a versioned-docs fixture keeps both pages. *[was REQ-X2SR-13, `serving-runtime`]*
58. **REQ-X2-58 (MUST)** Search's `maxAgeHours` test uses `t_seen = max(t_fetch, t_verified)` from the bound release. *Acceptance:* a byte-identical refresh triggers no live fetch. *[was REQ-X2SR-14, `serving-runtime`]*
59. **REQ-X2-59 (MUST)** The removal quorum's heartbeat is the `D_max` freshness proof. A replica fails closed only when its newest applied heartbeat is older than `D_max`. *Acceptance:* the K2-1 drill, plus a quiet-outage fixture (home lost, no adds for 30 min, no EU replica fails closed). *[was REQ-X2-RC-01, `removal-compliance`]*
60. **REQ-X2-60 (MUST)** Region-originated adds are written only while the quorum is unreachable, are enforced locally at once, never renew freshness, and merge by union. *Acceptance:* the K2-11 drill, plus a merge-diff after reconnection. *[was REQ-X2-RC-02, `removal-compliance`]*
61. **REQ-X2-61 (MUST)** Rendered KE documents carry per-field `support_sources` and `render_deny_epoch`. H5 withholds citations and affected field values before highlights and packing, and withholds the whole document when provenance is missing. *Acceptance:* the REQ-X1d-03 fixture, plus a v0 no-provenance fixture. *[was REQ-X2-RC-03, `removal-compliance`]*
62. **REQ-X2-62 (MUST)** Copy classes 31–34 are registered, and any write path that creates content outside a registered class fails the static check. *Acceptance:* the weekly canary, plus a planted-class test. *[was REQ-X2-RC-04, `removal-compliance`]*
63. **REQ-X2-63 (MUST)** The `ai-use` gate is enforced at H5, I1, I2, I3, Contents `summary` and F2, from CT-337. *Acceptance:* the REQ-K3-16 mapping matrix run per consumer. *[was REQ-X2-RC-05, `removal-compliance`]*
64. **REQ-X2-64 (MUST)** F4's erratum rule applies only under triggers (i)–(iii). An in-place change on a time-varying predicate with no signal stays a transition. *Acceptance:* the REQ-X1d-02 fixture, plus an officer-change fixture. *[was REQ-X2-RC-06, `removal-compliance`]*
65. **REQ-X2-65 (SHOULD)** Any published removal report merges per-basis cells below 10. *Acceptance:* a report-generator test. *[was REQ-X2-RC-07, `removal-compliance`]*
66. **REQ-X2-66 (MUST)** Worksheet v2 is produced as one change set from the dispositioned DI rows, each line citing its disposing ADR. Undisposed DI rows are listed as unapplied. *Acceptance:* `capacity.py --check` passes, the output has an "unapplied deltas" section, and it records the price-book version. *[was REQ-X2-fcc-01, `frame-capacity-cost`]*
67. **REQ-X2-67** *(omitted from the public edition)* *[was REQ-X2-fcc-02, `frame-capacity-cost`]*
68. **REQ-X2-68 (MUST)** Every reservation cost names `gpu_h_booked` and `gpu_h_used`. The headline is booked. *Acceptance:* E5 plans cite both, plus the lifecycle figure. *[was REQ-X2-fcc-03, `frame-capacity-cost`]*
69. **REQ-X2-69 (MUST)** Every fitted artifact declares one HD-9 class (C-policy, C-stats, C-index, C-rules). Registries refuse unclassed artifacts and any weight change to a registered model. *Acceptance:* a registry lint test with an unclassed artifact and a modified-weight artifact. *[was REQ-X2-fcc-04, `frame-capacity-cost`]*
70. **REQ-X2-70 (MUST)** Every lane in registry v2 has a K2 SLI or is labelled `reported`, and `t_ke_commit` carries its transaction kind. *Acceptance:* the metric-catalogue lint lists no lane without an SLI or a label. *[was REQ-X2-fcc-05, `frame-capacity-cost`]*
71. **REQ-X2-71 (SHOULD)** Drill ids use `<ROW>-FD-<n>` in CT-360, Part XIII and the walk files' maps. *Acceptance:* no duplicate drill id across the catalogue. *[was REQ-X2-fcc-06, `frame-capacity-cost`]*
72. **REQ-X2-72 (MUST)** The activation CAS checks the precondition list for the artifact's K1 class (ADR-065 §4). *Acceptance:* an M-class activation with a gate record but no CT-354 verdict is refused. *[was REQ-X2-fcc-07, `frame-capacity-cost`]*
73. **REQ-X2-73 (MUST)** Tenant policy carries `eval_logging` and `eval_exploration`, both off by default. Exploration requires both. *Acceptance:* a router exploration on a tenant with only `eval_logging` is refused. *[was REQ-X2-fcc-08, `frame-capacity-cost`]*
74. **REQ-X2-74 (MUST)** A comparison-adapter run requires a recorded operator grant id and K3 terms confirmation in CT-349. *Acceptance:* a run without a grant id is refused before dispatch. *[was REQ-X2-fcc-09, `frame-capacity-cost`]*
75. **REQ-X2-75 (SHOULD)** Normative text uses qualified forms of registered homonyms, and the spec build lint fails on a bare homonym. *Acceptance:* the lint fixture with "statement" in a REQ fails. *[was REQ-X2-fcc-10, `frame-capacity-cost`]*
76. **REQ-X2-76 (SHOULD)** K2 reports gate pass rate, waiver rate, post-pass rollback rate and determinism-canary failures weekly. *Acceptance:* the weekly report exists. *[was REQ-X2-fcc-11, `frame-capacity-cost`]*

**REQ-X2-77…REQ-X2-90** are the consolidator's requirements:

77. **REQ-X2-77 (MUST)** The contracts map passes the ownership lint: every CT row names exactly one owner ledger row, and every superseded, merged or alias row names its successor. *Acceptance:* the lint passes on §2's 379 rows, and a fixture row with zero or two owners fails the spec build. *[ADR-069 D1, D5]*
78. **REQ-X2-78 (MUST)** Every ADR that changes a contract is cited in that contract's row. *Acceptance:* a cross-index of ADR → CT built from ADR-001…ADR-073 matches Part III, and deleting ADR-003 from CT-272's row fails the lint. *[ADR-069 D4, D5]*
79. **REQ-X2-79 (MUST)** CT-378 and CT-379 are specified in Part III with owner, consumers, key fields and versioning. *Acceptance:* a renderer conformance test emits per-field `support_sources` with probe keys and `render_deny_epoch`. A lease test runs grant → renew → settle → release, and in `HOME_OUTAGE` mode it writes the regional outage journal before use. *[ADR-069 D3]*
80. **REQ-X2-80 (MUST)** Invariant register v2 has one status per row, an enforcing contract or mechanism, and an acceptance fixture, and the X4 harness asserts every unmerged invariant (INV-1…INV-193 except INV-140 and INV-182). *Acceptance:* the harness inventory equals the register's unmerged rows. *[ADR-070]*
81. **REQ-X2-81 (MUST)** INV-58 v2 is tested in all three scopes. *Acceptance:* an uncertified or revoked runtime is refused with a typed code; a gateway fallback outside the declared equivalence set is refused; an in-set fallback is recorded per step and disclosed as `MODEL_FALLBACK` in `extended`. *[ADR-070 §2]*
82. **REQ-X2-82 (MUST)** Worksheet v2 has one crawl-state KV line, which sums ADR-007's URL index and ADR-012's Simhash tables once, with a replication factor per sub-line. It also has one content-record formula, with `ir_overhead_ratio` applied once. *Acceptance:* `capacity.py --check` passes, and the output shows each sub-line with its disposing ADR. *[ADR-071 D1, D2]*
83. **REQ-X2-83 (MUST)** DI-334's metadata views enter T2 RAM only after the `obs_id` NVMe lever (OQ-339) or with a T2 node delta, and the T2 tally alarms at 99%. *Acceptance:* the tally test passes with the lever and raises the alarm without it. *[ADR-071 D5]*
84. **REQ-X2-84 (MUST)** Search's head-copy replacement follows ADR-072 D1. *Acceptance:* in a fixture with `maxAgeHours: 1`, a 3-hour-old indexed copy and a head crawled 10 minutes ago, the result is served from the head with `source: cached`, `observedAt` = the head's `t_seen`, and identical ranking. In the region-pinned variant, where the head exists only in the home region, C6 fetches live. *[ADR-072]*
85. **REQ-X2-85 (MUST)** Under the HIPAA-like profile, an omitted `maxAgeHours` on `/contents` is cache-only. *Acceptance:* REQ-C6-02's HIPAA omitted-miss test returns `CONTENT_NOT_CACHED`, and no egress fetch is recorded. *[ADR-072 D2]*
86. **REQ-X2-86 (MUST)** C1 drops `UrlCandidate`s on the entity-page host set, with the counted reason `ke_self_host`. *Acceptance:* a fixture outlink to an entity page is dropped and counted, and INV-26's audit shows no uncounted loss. *[ADR-073 §1]*
87. **REQ-X2-87 (MUST)** The usage gate runs before ContextPack packing and before every generative call, and no cached generated output outlives its result-cache lifetime (≤ `result_cache_ttl_s`). *Acceptance:* an `ai-use=n` page never appears in a pack or in an Answer input (REQ-K3-16 matrix), and after a mapping change, a repeated Answer reflects it within ≤ 600 s. *[ADR-073 §3, §4]*
88. **REQ-X2-88 (SHOULD)** The glossary lint covers "lane" and "witness". *Acceptance:* a fixture REQ with a bare "lane" that names no registered lane id, or a bare "witness", fails the lint. *[ADR-073 §6]*
89. **REQ-X2-89 (MUST)** The E3 class register has the `resolve` stage, and worksheet v2 carries the ER verifier line under it. Every price-book or ceiling row handed over by ADR-073 §7 exists, with a value or `placeholder`. *Acceptance:* the class-register lint finds `resolve`. The capacity output lists the verifier line with its disposing ADR, and its "unapplied" section lists any row that is still a placeholder. *[ADR-073 §2, §7]*
90. **REQ-X2-90 (SHOULD)** HLD v2 (Y13) applies §7's change list, and each change cites its ADR. *Acceptance:* HLD v2's delta table maps every §7 row to a changed HLD line, and no HLD line changes without an ADR. *[this note, §7]*

## Register deltas

**Fold rule.** Fold each cluster file's `## Register deltas` section as written, with the overrides and additions below. Where a cluster's text and this note disagree, this note wins: owner cells (ADR-069), invariant merges and ids (ADR-070), and figure combinations (ADR-071).

**Sources.** None new: E5 over program files. Two Exa documentation pages are cited through `20_C6` F4 (retrieved 2026-11-29) and were not re-fetched.

**Claims.** None new.

**Conflicts**
- Status changes for the 149 item rows. "Resolved" means resolved by the named ADR (Proposed, X2). Rows tagged *ratify* in §3.2 also carry "(working default; G2 ratifies)":
  - resolved (ADR-001): CF-057, CF-059, CF-061
  - resolved (ADR-002): CF-050, CF-069
  - resolved (ADR-003): CF-062, CF-183
  - resolved (ADR-004): CF-060, CF-063, CF-064
  - resolved (ADR-005): CF-023, CF-031
  - resolved (ADR-007): CF-002, CF-052, CF-058
  - resolved (ADR-008): CF-051, CF-074, CF-210
  - resolved (ADR-009): CF-081
  - resolved (ADR-010): CF-085, CF-086, CF-209, CF-225
  - resolved (ADR-011): CF-032, CF-082, CF-088, CF-089
  - resolved (ADR-012): CF-071, CF-075, CF-076
  - resolved (ADR-013): CF-160, CF-161, CF-163, CF-164, CF-171, CF-172, CF-173, CF-174
  - resolved (ADR-014): CF-162
  - resolved (ADR-015): CF-047, CF-141, CF-159, CF-165
  - resolved (ADR-016): CF-205, CF-208, CF-219, CF-220, CF-222
  - resolved (ADR-017): CF-223, CF-224, CF-229
  - resolved (ADR-018): CF-096, CF-221
  - resolved (ADR-020): CF-093
  - resolved (ADR-021): CF-097, CF-098, CF-101
  - resolved (ADR-022): CF-103, CF-104, CF-105
  - resolved (ADR-023): CF-108, CF-109
  - resolved (ADR-024): CF-117, CF-118, CF-119, CF-120
  - resolved (ADR-025): CF-100, CF-102, CF-111
  - resolved (ADR-026): CF-212
  - resolved (ADR-027): CF-211, CF-213
  - resolved (ADR-028): CF-099, CF-110, CF-113, CF-114, CF-115, CF-116, CF-192
  - resolved (ADR-029): CF-107
  - resolved (ADR-030): CF-106, CF-112
  - resolved (ADR-031): CF-087, CF-216
  - resolved (ADR-032): CF-136
  - resolved (ADR-033): CF-124, CF-126, CF-127, CF-135
  - resolved (ADR-034): CF-178
  - resolved (ADR-035): CF-128, CF-129, CF-130
  - resolved (ADR-036): CF-131
  - resolved (ADR-037): CF-132, CF-138
  - resolved (ADR-038): CF-073, CF-122
  - resolved (ADR-040): CF-156, CF-157
  - resolved (ADR-042): CF-030, CF-042
  - resolved (ADR-043): CF-195, CF-217
  - resolved (ADR-044): CF-145, CF-146, CF-218
  - resolved (ADR-045): CF-137, CF-139, CF-227
  - resolved (ADR-046): CF-140
  - resolved (ADR-048): CF-191
  - resolved (ADR-049): CF-091, CF-214
  - resolved (ADR-050): CF-054, CF-215
  - resolved (ADR-054): CF-005, CF-015, CF-055, CF-056, CF-144, CF-202, CF-207
  - resolved (ADR-055): CF-080, CF-201
  - resolved (ADR-056): CF-193
  - resolved (ADR-059): CF-228
  - resolved (ADR-065): CF-188, CF-189, CF-190
  - resolved (ADR-066): CF-121, CF-134, CF-149, CF-150, CF-151, CF-226
  - resolved (ADR-067): CF-078, CF-206
  - resolved (ADR-068): CF-027, CF-204
  - closed against `07_A2` F3; REQ-A2-01; Q-37: CF-007
  - closed against a prior ruling or note, recorded in ADR-021: CF-001
  - closed against a prior ruling or note, recorded in ADR-042: CF-034
  - closed against a prior ruling or note, recorded in ADR-053: CF-094
  - closed against a prior ruling or note, recorded in ADR-055: CF-092
  - closed against a prior ruling or note, recorded in ADR-068: CF-203
  - working default recorded in ADR-033; G2 decides: CF-125
  - working default recorded in ADR-040; G2 decides: CF-152
  - working default recorded in ADR-053; G2 decides: CF-095
- Ratify-or-close rows (§3.5): CF-049, CF-066, CF-072, CF-077, CF-083, CF-090, CF-123, CF-153, CF-154, CF-155, CF-158, CF-175, CF-176, CF-179…CF-187, CF-196, CF-197 and CF-198 take the action and ADR shown there. CF-065 is "confirmed (ADR-003)".
- **CF-067 → "ratified (ADR-072 D1)"; CF-068 → "ratified (ADR-072 D2)".**
- New rows:
  - (i) `24_E1` D2 "a `rendered_dom` record under the same `obs_id`" vs `19_C5` D2 and INV-35, resolved by ADR-001 D4 (from acquisition-storage);
  - (ii) homonym **"lane"** (B3/ADR-059 freshness lanes vs the gateway's "self-hosted lane", the job lane, F2's bulk lane and the renderer's backfill lane), resolved by ADR-073 §6(b);
  - (iii) homonym **"witness"** (the removal quorum's witness voter vs FC-1's re-observation and delivery witnesses and ADR-023's source-level witness), resolved by ADR-073 §6(c).

**Open questions**
- Status changes for the 149 item rows. "Answered" means answered by the named ADR (Proposed, X2). Rows tagged *ratify* in §3.3 also carry "(working default; G2 ratifies)", and rows tagged *probe* carry "(default stands until the Q-12 probe)":
  - answered (ADR-002): OQ-072, OQ-307
  - answered (ADR-003): OQ-350
  - answered (ADR-004): OQ-108
  - answered (ADR-005): OQ-098, OQ-099
  - answered (ADR-006): OQ-073, OQ-074, OQ-083, OQ-119, OQ-308
  - answered (ADR-007): OQ-347
  - answered (ADR-010): OQ-077
  - answered (ADR-012): OQ-126
  - answered (ADR-013): OQ-336
  - answered (ADR-015): OQ-277
  - answered (ADR-016): OQ-161, OQ-389
  - answered (ADR-018): OQ-159
  - answered (ADR-021): OQ-164
  - answered (ADR-022): OQ-114, OQ-188
  - answered (ADR-023): OQ-200
  - answered (ADR-024): OQ-225
  - answered (ADR-025): OQ-174
  - answered (ADR-026): OQ-214, OQ-392
  - answered (ADR-028): OQ-170, OQ-210
  - answered (ADR-029): OQ-199
  - answered (ADR-031): OQ-176, OQ-180
  - answered (ADR-032): OQ-238
  - answered (ADR-033): OQ-240
  - answered (ADR-034): OQ-346
  - answered (ADR-035): OQ-121, OQ-124, OQ-247, OQ-248
  - answered (ADR-036): OQ-251, OQ-362
  - answered (ADR-037): OQ-105, OQ-107, OQ-257, OQ-345
  - answered (ADR-038): OQ-110, OQ-111, OQ-234, OQ-371
  - answered (ADR-039): OQ-301
  - answered (ADR-041): OQ-306
  - answered (ADR-042): OQ-312
  - answered (ADR-043): OQ-370
  - answered (ADR-045): OQ-289, OQ-291, OQ-293
  - answered (ADR-047): OQ-266
  - answered (ADR-048): OQ-369
  - answered (ADR-049): OQ-398, OQ-399
  - answered (ADR-050): OQ-349
  - answered (ADR-051): OQ-158, OQ-401
  - answered (ADR-052): OQ-375
  - answered (ADR-053): OQ-157, OQ-163, OQ-187
  - answered (ADR-054): OQ-287
  - answered (ADR-055): OQ-268
  - answered (ADR-056): OQ-368
  - answered (ADR-057): OQ-143, OQ-380
  - answered (ADR-058): OQ-381
  - answered (ADR-059): OQ-117
  - answered (ADR-060): OQ-102, OQ-120, OQ-173, OQ-184, OQ-185, OQ-198, OQ-223, OQ-320, OQ-326
  - answered (ADR-061): OQ-356
  - answered (ADR-062): OQ-357
  - answered (ADR-063): OQ-186, OQ-222, OQ-358
  - answered (ADR-064): OQ-239
  - answered (ADR-065): OQ-359
  - answered (ADR-067): OQ-024, OQ-040, OQ-391
  - answered (ADR-068): OQ-029
  - closed against Q-29(a): OQ-007
  - closed against Q-29(b): OQ-008
  - closed against Q-29(b); Q-37: OQ-028
  - closed against Q-29(c): OQ-009
  - closed against Q-29(e): OQ-021
  - closed against Q-29(f): OQ-019
  - closed against Q-34: OQ-022
  - closed against Q-38 (G1 B6); `52_K1` D14 priority 1: OQ-057
  - closed against `52_K1` exists: OQ-276
  - closed against a prior ruling or note, recorded in ADR-007: OQ-015, OQ-058
  - closed against a prior ruling or note, recorded in ADR-014: OQ-061
  - closed against a prior ruling or note, recorded in ADR-025: OQ-059
  - closed against a prior ruling or note, recorded in ADR-037: OQ-258
  - closed against a prior ruling or note, recorded in ADR-038: OQ-243
  - closed against a prior ruling or note, recorded in ADR-042: OQ-011, OQ-014, OQ-039, OQ-042
  - closed against a prior ruling or note, recorded in ADR-046: OQ-037
  - closed against a prior ruling or note, recorded in ADR-047: OQ-036, OQ-038
  - closed against a prior ruling or note, recorded in ADR-054: OQ-390
  - closed against a prior ruling or note, recorded in ADR-060: OQ-053, OQ-250
  - working default recorded in ADR-007; G2 decides: OQ-133, OQ-134
  - working default recorded in ADR-013; G2 decides: OQ-317, OQ-334
  - working default recorded in ADR-017; G2 decides: OQ-155
  - working default recorded in ADR-019; G2 decides: OQ-103
  - working default recorded in ADR-020; G2 decides: OQ-321, OQ-322
  - working default recorded in ADR-023; G2 decides: OQ-172, OQ-221
  - working default recorded in ADR-024; G2 decides: OQ-224
  - working default recorded in ADR-037; G2 decides: OQ-256
  - working default recorded in ADR-039; G2 decides: OQ-294, OQ-295, OQ-300
  - working default recorded in ADR-040; G2 decides: OQ-302
  - working default recorded in ADR-045; G2 decides: OQ-286
  - working default recorded in ADR-047; G2 decides: OQ-262, OQ-263, OQ-264, OQ-265, OQ-270, OQ-271, OQ-284, OQ-285
  - working default recorded in ADR-053; G2 decides: OQ-156, OQ-376, OQ-377, OQ-379
  - deferred: no build dependency (ADR-036): OQ-255
- The ratify-or-close rows OQ-049, OQ-079, OQ-082, OQ-115, OQ-211, OQ-235, OQ-246, OQ-310, OQ-327, OQ-331, OQ-335, OQ-343 and OQ-348 take the action shown in §3.5. OQ-190, OQ-192, OQ-218, OQ-278 and OQ-159 are "answered as a side effect" (§3.5).
- The X1-gap alias rows (§3.7) take their twin's status.
- **OQ-296: no change.** Its resolver "G2" is the embeddings row (`36_G2`); this is an annotation for the fold.
- **OQ-125: no change** (plane row I3; ADR-008's recommendation is noted).

**Contracts**
- **Owner cells.** Replace every producer cell with §2's single owner. 137 cells change: 97 role-only and 40 multi-row. Record text rows and format rows in the owner-note column.
- **Owner rulings** (ADR-069 D2): CT-306 → G2; CT-316, CT-281, CT-286 → H1; CT-283 → I5; CT-348 → K1; CT-214 → "merged into CT-345".
- **New rows** (the coordinator confirms the ids): **CT-378** `EntityPageRender` + `RenderProgress` (owner G5; was CT-X2-KB-01; ADR-026) and **CT-379**, the J1 spend- and envelope-lease API (owner J1; ADR-041 §8, ADR-043 §1, §5).
- **Folded deltas** (ADR-069 D4; flag D in §2): CT-016, CT-065, CT-068, CT-074, CT-075, CT-086, CT-108, CT-151, CT-152, CT-202, CT-207, CT-221, CT-226, CT-268, CT-272, CT-315, CT-327, CT-331, CT-342, CT-344, CT-345, CT-372 and CT-375, plus CT-378's two fields.
- **Successor cells:**
  - superseded: CT-004 → CT-039; CT-022, CT-024 → CT-069; CT-057 → CT-072; CT-012 → CT-041; CT-015 → CT-050; CT-220 → CT-319;
  - merged or alias: CT-186 → CT-119; CT-169 ⊂ CT-183; CT-021 = CT-074; CT-214 → CT-345;
  - observed-surface rows CT-001…CT-014 point to their normative rows (§2).

**Invariants**
- **Every candidate** INV-19…INV-191 becomes `proposed (X2-confirmed end to end)`. INV-1…INV-18 are marked X2-confirmed. The evidence cell is the cluster's, and the §4 verdict is recorded.
- **Merged:** INV-140 becomes "merged into INV-58 (b) (ADR-070)", rejected as a separate row. INV-182 becomes "merged into INV-180 (ADR-048 §7)".
- **New text:**
  - INV-58 v2 (ADR-070 §2);
  - INV-2 v2 (ADR-070 §4);
  - INV-164 v2 (ADR-070 §5);
  - INV-180, the combined text (ADR-048 §7);
  - the texts named in §4's "text:" cells (ADR-001, ADR-002, ADR-003, ADR-004, ADR-009, ADR-010, ADR-015, ADR-016, ADR-023, ADR-027, ADR-035, ADR-038, ADR-043, ADR-044, ADR-046, ADR-051, ADR-059).
- **INV-4:** the frozen text is unchanged, and the enforcement cell takes inv-x1-a (ADR-049).
- **INV-191:** "fails today; holds once ADR-054's worksheet v2 pins the price-book version (ADR-055)".
- **New rows** (provisional ids): **INV-192** "Lift restores reachability" and **INV-193** "AI-use reservation" (ADR-070 §6; enforced by ADR-050 §2, §3).

**Glossary**
- **Terms fixed by the cluster ADRs** enter App. D with their owner ADR (ADR-073 §6(a)):
  - **acquisition-storage:** *primary representation*.
  - **dataflow-index-publication:** `doc_key` (reading (ii) adopted, which closes the "two readings" row); `norm_url` (rename adopted); `canonical_doc_key`; `cluster_id@gen`; `extraction_outcome`; binding state; `ChangeClass`; byte-identical, identical, cosmetic and material; T2-served stratum; release stamps.
  - **agentic-shell:** `exposed`; credential generation; `TenantContext` and `AdmissionContext`; `HOME_OUTAGE`; the `basis` values.
  - **removal-compliance:** `render_deny_epoch`; recent-adds window; usage gate; erratum (vs change); `suppressed(recheck)`; `suppressed(do_not_fetch)`; `lifted`; removal quorum heartbeat.
  - **ke-boundary:** KE statement item; `represents`, `primary_subject` and `mentions`; backfill lane (qualified as the render backfill path, ADR-073 §6(b)); warm tier; delivery witness.
  - **ke-internal:** KE statement vs per-source claim; slot.
  - **ADR-073 §1:** `ke_self_host`.
  - **ADR-073 §2:** `resolve` (the E3 stage).
- **Qualified homonyms** (ADR-073 §6(b), (c)):
  - "lane" → freshness lane, gateway lane, job lane, bulk-load path, render backfill path;
  - "witness" → witness voter, re-observation witness, delivery witness, source-level witness, witness time.
- **Superseded recitation:** "3×10¹¹ claims" now reads "3×10¹¹ KE statements and 6×10¹¹ per-source claims" (ADR-073 §6(e)).

**Design inputs**
- **No DI row changes value at this fold.** Every delta listed in §7.10 is applied by ADR-054's single regeneration, together with ADR-071's combination rules.
- **New DI rows from this note:**
  - the ER verifier line under stage `resolve` (≈ 14 GPUs, PROPOSED; ADR-073 §2);
  - the five price-book and ceiling rows of ADR-073 §7 (`placeholder` until K4 prices them).

**Risks** (candidates, in addition to the clusters'):
- **(1) Partial register fold.** Part III would draft from cluster-local owners. *Likelihood:* medium. *Impact:* medium. *Mitigation:* REQ-X2-77 and REQ-X2-78's lints.
- **(2) Worksheet v2 slips past Y13.** HLD v2 §6.2 would then carry v1 numbers. *Likelihood:* medium. *Impact:* medium. *Mitigation:* the Q-41(c) two-number rule, and dispatching ADR-054 as the next unit.
- **(3) A generated output holds a newly `ai-use=n` page's content for up to one cache lifetime.** *Likelihood:* certain. *Impact:* low. Bounded at ≤ 600 s by ADR-073 §4.
