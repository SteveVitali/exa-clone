# Y1 — Ground-truth stream synthesis (L2): what this program knows about Exa and the prior corpus

**Stream:** A (ground truth & the prior research corpus)
**Ledger row:** Y1 (synthesises A1–A8)
**Written:** 2026-11-29 (`date -u` at writing: 2026-11-29T20:51:51Z; re-verified against the Q-37-sanitized notes and registers on resume: 2026-11-29T21:48:49Z)
**Author:** claude-opus-5-5 (row worker, common brief v2, effort high)
**Mode:** living until stream A closes, then frozen (`docs/synthesis/README.md`)
**Confidence overall:** high for product contracts and the dated E1 shape record; low on everything about the Knowledge Engine's internals and platform, which the evidence leaves unknown (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding (`01_A7 F15`), a register id (`CL-`, `CF-`, `CT-`, `INV-`, `OQ-`, `RK-`, `DI-`), a ledger §Q ruling, or, where the register is not yet folded, a note's `## Register deltas` entry (written `07_A2 Δ CF-A2-1`). The as-of date of every Exa fact is 2026-11-29 (Q-20). Mechanism labels follow meta-plan §5.1: **DOCUMENTED** (E2), **DISCLOSED** (E1, dated), **INFERRED**, **PROPOSED**, and **UNKNOWN** for "no evidence either way".

---

## 1. Scope & inputs

**Rows covered:** A1 (prior-corpus provenance), A2 (claim triage), A3 (product surfaces), A4 (disclosure chronology), A5 (public job postings; note omitted from the public edition), A6 (prior-design harvest), A7 (macro-architecture), A8 (exa-labs GitHub audit).

**Notes read:**

| Note | Path | Folded into registers? |
|---|---|---|
| 01_A7 | `docs/research/01_A7_exa-macro-architecture.md` (22 findings, REQ-A7-01…07) | yes (CL-001…015, CF-001…006, OQ-001…006) |
| 02_A1 | `docs/research/02_A1_corpus-import.md` (6 findings, no REQs) | yes (OQ-007…009, RK-001, CF-007) |
| 03_A3 | `docs/research/03_A3_product-surfaces.md` (38 findings, REQ-A3-01…20) | yes (CL-016…035, CF-008…012, CT-001…015, INV-8/9) |
| 04_A4 | `docs/research/04_A4_disclosure-chronology.md` (22 findings, 58-row chronology, REQ-A4-01…10) | yes (CL-036…049, CF-013…016, CT-016…018, INV-10) |
| 05_A5 | *(omitted from the public edition)* | yes (CL-053…057) |
| 06_L1 | *(omitted from the public edition)* | yes (CL-060…062, CT-019/020) |
| 07_A2 | `docs/research/07_A2_claim-triage.md` (8 findings, REQ-A2-01…07) | **no**: cited as `07_A2 Δ` |
| 08_A6 | `docs/design/08_A6_prior-design-harvest.md` (8 findings, A6-001…140, REQ-A6-01…13) | **no**: cited as `08_A6 Δ` |
| 09_A8 | `docs/research/09_A8_exa-labs-github.md` (22 findings, REQ-A8-01…20) | **no**: cited as `09_A8 Δ` |

**Register ids read:** CL-001…062; CF-001…022; CT-001…020; INV-1…10; OQ-001…027; RK-001…010; DI-001…024. **Ledger:** §Q Q-2…Q-36; meta-plan §2, §3 (incl. §3.1.1, §3.2.1, §3.6.1), §5.1–§5.3.

**Note on register state.** Several OQ rows are still `open` in the register although §Q has since ruled them: OQ-014 (Q-33), OQ-015 (Q-32), OQ-018 (Q-35), OQ-022 (Q-34). This synthesis treats the §Q rulings as current and flags the register lag for the coordinator (§9).

---

## 2. What Exa is and does (replaces "State of the art" for a ground-truth stream)

### 2.1 Products and contracts (DOCUMENTED, as of 2026-11-29)

Exa publishes an OpenAPI 3.1 spec that it calls the source of truth for request/response schemas (03_A3 F1). The docs-hosted JSON is the current artifact; the `openapi-spec` repo lags it (09_A8 F16; REQ-A8-16). The current surface:

| Surface | Contract in one line | Evidence |
|---|---|---|
| **Search** `POST /search` | `query` (+ domain, date, category, `userLocation`, `objective` filters) → ranked results with optional inline contents, typed `entities[]`, a `costDollars` estimate, `warnings` and `notices`. `numResults` 1–100 by default, no pagination | 03_A3 F7, F11, F6; CT-001 |
| **Search types** | `lite` (~200 ms, $4/1k), `auto` (~1 s, $7/1k), `deep-lite` (~4 s), `deep` (4–15 s, $12/1k); `instant`/`fast`/`deep-reasoning` are legacy aliases (renamed 2026-10-19) | CL-018; 03_A3 F9 |
| **Lite** | a closed parameter allow-list; any other field → 400 naming it; cache-only | CL-019; 03_A3 F8 |
| **Search synthesis** | `outputSchema` adds `output.content` plus field-level `grounding[{field, citations, confidence}]`, optionally SSE-streamed; not on lite | 03_A3 F12; CT-003 |
| **Deep** | a bounded research loop inside `/search` (plan → search/inspect → refine → synthesise) | 03_A3 F13 |
| **Contents** `POST /contents` | `urls` or `ids` (1–100) → text, highlights, summaries, extras, subpages, per-URL `statuses[]` inside a 200 | 03_A3 F14, F16, F17; CT-002 |
| **Freshness** (`maxAgeHours`) | `-1` cache-only; `0` = fetched ≤ 60 s ago; `N ≤ 720` = cache if younger, else live, with stale fallback; default cache-only on `/search`, cache-else-live on `/contents`; replaces `livecrawl` | CL-020; 03_A3 F15 |
| **Category / entities** | `people`/`company` accept a narrower filter set (INFERRED: separately served indexes); results carry typed `entities[]` with stable ids and schema versions | 03_A3 F10, F11; CT-004 |
| **Snapshot** `snapshotAsOf` | newest stored version ≤ T; content frozen, ranking not; rejects live-fetch options; 5-month self-serve window | CL-029; 03_A3 F30 |
| **Find Similar** | deprecated (flagged `deprecated: true` in the OpenAPI) | CL-017; 03_A3 F22; CT-005 |
| **Answer** | search + LLM with citations, SSE, JSON-schema output | 03_A3 F23; CT-006 |
| **Agent API** `/agent/runs` | durable async runs: 7 effort levels, dollar and duration budgets, 8+ typed stop reasons, graceful stop vs. cancel, SSE + `Last-Event-ID` replay, `previousRunId`, 50-run concurrency limit separate from QPS | CL-026; 03_A3 F24; CT-007 |
| **Research API** | removed (HTTP 410, 2026-04-01); replaced by Deep and Agent | CL-016; 03_A3 F25 |
| **Websets** `/v0/websets` | durable discover → verify → enrich collections; three-valued criteria (`yes/no/unclear`) with references; `count` is a target; 19 event types, 60-day retention; no ZDR | CL-027; 03_A3 F27; CT-008/009 |
| **Search Monitors** `/monitors` | interval ≥ 1 h (up to 30 min delay), single-flight, dedup against the monitor's own history, HMAC-signed at-least-once webhooks | CL-028, CL-048; 03_A3 F28; CT-010 |
| **Code context** `/context` | deprecated; replaced by a Search-with-highlights recipe; code is a data category of the general index | 03_A3 F29 |
| **Platform shell** | team keys in a header; per-team QPS by endpoint class with queue-before-reject headers; Batch (beta), OpenAI façades, x402/MPP, hosted MCP (4 tools), ZDR and HIPAA as feature-removing modes, an EU region | CL-031; 03_A3 F2, F4, F31–F36; CT-011…015 |

**Undocumented or code-only surfaces** (lower confidence, labelled):
- an SDK-only beta **Agent Monitors** API (`/agent/monitors`): an entity × field table with cited cells, a versioned change feed and backtests, plus a `max` effort level; served behaviour is UNVERIFIED (09_A8 F9, F10; 09_A8 Δ CL-A8-3, CL-A8-4);
- two error envelopes (legacy `{error: string, tag}` and structured `{error{type, code, message, detail}}`) (09_A8 F4; 09_A8 Δ CL-A8-2);
- the SDKs never retry; the MCP server and the benchmark harness retry with different policies (09_A8 F2; 09_A8 Δ CL-A8-1).

**Contract churn:** 19 dated product changes in 11 months, several of them removals (03_A3 F37; RK-002). Exa's own agent skill now steers builders off Websets toward the Agent API, although Websets stays live in the OpenAPI (09_A8 F22; 09_A8 Δ CL-A8-7).

**Table stakes vs. Exa-specific** (E5 classification over vendor docs read): tiers, highlights/excerpts, max-age freshness with live fetch, async research jobs and cited answers are table stakes across Tavily, Parallel, Perplexity, Firecrawl, Brave and Linkup (CL-034; 03_A3 F38). The Exa-distinctive elements are typed `entities[]` with stable ids joined onto web results and `/contents`, the Library's materialised entity pages in the same index, three-valued verified collections, and `notices` that disclose query relaxation (03_A3 F38).

### 2.2 System shape (DISCLOSED where E1; otherwise labelled)

The record describes one three-part backbone for three years: crawl → process (neural preprocessing into embeddings and derived columns) → serve (own vector and lexical engines behind one search surface), with agentic products layered on top as consumers (CL-036; 04_A4 Verdict 1, F2, F12).

| Plane / box | What is known | Label | Evidence |
|---|---|---|---|
| **Acquisition (shared)** | A distributed crawl feeding a custom HTML parser and S3; the KE consumes "a 100k docs/s web crawl" plus vendor datasets and APIs | DISCLOSED (crawl) / E3 (KE input) | 04_A4 F2; CL-002; 01_A7 F2 |
| **Fetch identities** | ExaSearchBot, ExaUser (user-initiated) and ExaSearchBot-Images, each signing with RFC 9421 Web Bot Auth; per-site rate limits; `noindex` applied on the next re-fetch | DOCUMENTED | 04_A4 F16 |
| **Data platform (web index)** | Skeleton (2026-11): one engine for streaming ingestion and backfills on the same Lance tables; queues carry pointers; a shared committer; crawl→retrievable p50 ≈ 3 min | DISCLOSED | CL-005, CL-006, CL-012; 01_A7 F15; 04_A4 F17 |
| **Stores** | Cosmos crawl history (~700B rows); Orion and Andromeda as mutually exclusive value-tiered indexes with different serving stacks; Nebula content cache read from object storage; a feature store of domain and URL scores | DISCLOSED | CL-007; 01_A7 F20 |
| **Serving** | Canon typed request DAG (~250 ms budget, 20+ node types; racing, cancellation, memoisation, retry, tracing); hybrid retrieval with fusion; rerankers choose ~10 of ~50 finalists reading content from Nebula; tiers share one index and differ in compute | DISCLOSED | CL-045, CL-037, CL-014; 04_A4 F3, F7 |
| **Model plane** | Own GPU fleets for ingest embedding (dual-write backfill on up to 4,000 GPUs) and for serving inference, rerankers and a per-request highlights model (< 100 ms, uncached); trained in-house embeddings and rerankers | DISCLOSED | CL-038, CL-039; 04_A4 F6, F8 |
| **Verticals** | Separate per-vertical pipelines and stores that predate the KE: people (1B+, 50M+ updates/week), company (entity matching), publications (dedicated ~350M index, ~30M authors added to the people index), places (211M, per-area listings), flights (render-on-request from a flight graph, < 1 min), podcasts (partner data), code (dedicated ingestion). All surface as documents in one search surface | DISCLOSED / DOCUMENTED | CL-009…011, CL-015, CL-047; 01_A7 F7–F12; 04_A4 F11 |
| **Knowledge Engine** | A greenfield system of a separately named Knowledge Platform team: construction pipelines plus a multi-backend query engine (graph, vector, full-text, time-series, geo) with snapshot promotion, ordered live updates and stable pagination | **E3 only**; no E1 disclosure exists | CL-001, CL-003, CL-046; 01_A7 F1–F5; 04_A4 F11 |
| **Agentic** | Workflows over search that own no index but own durable per-job state (seen-sets, budgets, partial results) and read highlights | DISCLOSED / DOCUMENTED | 01_A7 F13; 04_A4 F12 |
| **Evaluation** | Open LLM-graded evals; WebCode (contents vs. retrieval); ATLAS seeded from aggregate, anonymised demand; Snapshot used against eval leakage; a public Scout harness and latency bench | DISCLOSED (posts and code) | CL-043; 04_A4 F13; 09_A8 F17–F19 |
| **Topology** | The main web index is replicated into an EU region (eu-north-1) with region-local vector DBs, inference, rerankers, highlights and Contents fetch; region-locked keys; refusal with no US fallback | DISCLOSED | CL-013, CL-030, CL-041; 04_A4 F18 |
| **Demand loop** | The index "grows around what our customers search for"; demand drives vertical expansion and eval seeding | DISCLOSED | CL-043; 04_A4 F14 |
| **Private sources** | Enterprise plans can index proprietary or private sources alongside the public web | DISCLOSED (marketing explainer, medium weight) | CL-044; 04_A4 F10 |

01_A7's verdict on the operator's question (Q-21): **separate at serving, shared at acquisition, unknown at the data platform** (01_A7 Verdict 1; meta-plan §3.6.1). The most consistent reading is an evolving hybrid: a shared crawl and Skeleton/Lance web-index pipeline, per-vertical pipelines fused at query time, and a greenfield KE meant to unify the entity verticals on an undetermined substrate. This reading is **INFERRED** (01_A7 §"What this means for HD-1 and HD-2", option D).

### 2.3 The dated disclosure arc

Selected rows of the 58-row chronology (04_A4 §Chronology). Every internal is dated and superseded items are marked, per REQ-A4-09 and REQ-A2-06.

| Date | Component | Mechanism | Status today | Evidence |
|---|---|---|---|---|
| 2023-08-08 | Retrieval model | Link prediction ("predict the link that follows text") | historical; "moved beyond" | 04_A4 F1, row 1 |
| 2024-01 → 2024-02 | Highlights | Paragraph-prediction model; Rust server sized to one 8×A100 node | superseded by 2026-04 and 2026-08 | 04_A4 F6, rows 2–3 |
| 2024-12-17 | Vector DB | 4096→256-d Matryoshka, binary docs / float queries, register LUT kernel (C++), ~100k clusters, uncompressed rerank | dated: changed by 2.0 (2025-10) and 3.0 (2026-10) | 04_A4 F4, row 6; 07_A2 F6 |
| 2025-05-05 | BM25 | In-memory postings, rare-term candidates + WAND-style pruning, delta+varint, zstd; >1.8 TB per 10⁹ docs before −50% | dated | 04_A4 F5, row 11 |
| 2025-07-21 | Auto ranking | `score` removed: the new Auto architecture "can no longer produce meaningful relevance scores" | current contract | 04_A4 row 16 |
| 2025-10-10 | Exa 2.0 | "refresh them every minute" (no denominator); embedding trained >1 month on 144 H200s; Fast < 350 ms p50 | figure unsafe (CF-013) | 04_A4 row 20 |
| 2026-01-13 | exa-d | Typed column DAG over Lance on S3, executed on Ray Data; "new iterations" under way | presented as current at Ray Summit (Aug 2026); described as superseded in Nov 2026 (CF-003) | 01_A7 F14, F17; 04_A4 F17 |
| 2026-04-17 | Canon | Typed request DAG, ~250 ms, 20+ node types | current | CL-045 |
| 2026-04-22 | Highlights | Per-request, uncached, < 100 ms; the substrate of `/answer`, Deep and Websets | current | CL-038 |
| 2026-06 → 2026-10 | KE postings | KE–Data Infrastructure (2026-06-14), KE–Query (2026-10-22) | E3 only | 01_A7 F1–F5; CL-053, CL-054, CL-057 |
| 2026-06-16 → 09-24 | Agent, Ultra | Subagents, model fusion, effort tiers; Ultra budgets and stop | current | 04_A4 F12 |
| 2026-08-28 | Dynamic Highlights | One forward pass across all retrieved documents | GA (blog) vs. research preview (docs) (CF-008) | 04_A4 row 40 |
| 2026-10-19 | Exa 3.0 | Lite on the same index as Auto; larger embedding model; 2T tracked / 100B served | current | 04_A4 row 46 |
| 2026-11-05 | Skeleton | Streaming + backfill engine; DLQ/redrive; KV index over Lance; at-least-once, "close to 100% exactly once" | current | 01_A7 F15; 04_A4 F17 |
| 2026-11-13 | EU region | Full read replica, refuse-not-fallback | current | CL-041 |
| 2026-11-23 | Flights | Render-on-request from a flight graph, fixed template, no LLM | current | CL-010 |

The data-platform runtime changed twice in one year (exa-d → Spark Structured Streaming at ~1B pages/day → Skeleton targeting 10B pages/day), which is the reason every mechanism is dated (04_A4 F17; CF-003; RK-005).

### 2.4 What the public job postings describe

| Public posting | Plane | What the text describes | Evidence |
|---|---|---|---|
| **KE – Data Infrastructure** (SF 2026-06-14) | observation layer → knowledge construction | versioned append-only intake with schema evolution, late/corrected records and replayable cursors; ER (blocking, pairwise scoring, clustering); truth discovery; idempotent, resumable incremental computation over change feeds that converges under any interleaving; committed-version reads; Spark over a lakehouse required, Lance a bonus | CL-053, CL-004 |
| **KE – Query** (SF 2026-10-22) | knowledge query engine + publication | cost-based planning from cardinality estimates across graph, vector, FTS, time-series and geo in one plan; snapshot promotion, ordered live updates, stable pagination; p50/p99 at thousands of QPS; query language and planner greenfield | CL-054, CL-003 |
| **Web Crawling** (SF 2025-07-23, the least current posting) | acquisition | "Google-scale crawling"; 100M+ pages/day; politeness across thousands of domains; JS rendering and anti-bot; scheduling for coverage efficiency | CL-055 |
| **Index Intelligence / Content Understanding** (2026-10-01) | corpus selection, document understanding | index admission, link following, dedup, staleness and junk removal as decisions "worth more than most ranking work"; trace a bad result to the page-level prediction | CL-056 |
| Backend / Intern | indexing + serving | three canonical builds: keyword search over 10¹⁰ pages, a crawler, a vector DB over 10⁹ vectors < 100 ms | 05_A5 F7 *(omitted from the public edition)* |
| Evals, Developer, Security, Abuse, PM Agentic Search | thin planes | regression/drift evals; the API gateway; secrets; fraud/moderation; "quality, coverage, cost, speed" | 05_A5 F8 *(omitted from the public edition)* |

The KE postings are a 2026 build-out, and a public SWE, Distributed Data Systems posting (lakehouse, 100+ PB, streaming) was withdrawn on 2026-10-22 (CL-057). That timing is an E5 observation, not evidence of a re-org.

---

## 3. Exa's position: the evidence-quality map

### 3.1 Solid (E1 dated disclosure or E2 contract, fresh-fetched)

- **Product contracts** (E2): every row of §2.1 except the code-only items (03_A3 F1–F38; CL-016…033). Spot-check status: 01_A7's quotes were spot-checked (CL-001…008 "VERIFIED (spot-checked)").
- **Macro shape at serving and acquisition:** shared crawl, value-tiered hot indexes, a content cache on object storage, a crawl history, a request DAG, joint reranking across several indexes, an EU read replica (CL-005…014, CL-036…041, CL-045).
- **The streaming-default web-index data platform** (CL-006, CL-012; 01_A7 F15).
- **A GPU model plane shared by ingest and serving** (CL-039; 04_A4 F8).
- **Load:** 2B requests/month (CL-042).
- **Freshness lanes, each with its own clock** (CL-012, CL-049; 04_A4 F22).
- **Public job-posting texts** (E3, read in full from the Ashby API) (01_A7 F1–F5; CL-053…057).

### 3.2 Thin or conflicting (single source, marketing weight, E6, or n = 1)

- **Latency figures:** mostly Exa's approximations or client-side p50s with unstated measurement points; conflicting pairs for Instant and Lite (CF-012, CF-014; 04_A4 F7).
- **Entity-id stability:** the docs call the id "Stable" without saying across what (03_A3 F11; OQ-010).
- **Multi-objective rerankers:** the original post redirects; only secondary summaries were read (04_A4 F20, E6).
- **Private/enterprise indexing and "within minutes" news:** marketing explainers (04_A4 F10, F22).
- **Fork signals** (Flyte, multi-region AWS, burst GPUs, Neuron inference): E6, existence of commits only (04_A4 F21; 09_A8 F21; 09_A8 Δ CL-A8-9).
- **Agent Monitors and `max` effort:** code-defined contracts; served behaviour unverified (09_A8 F9, F10).

### 3.3 Unknown (no evidence either way; never "absent")

| Unknown | Status | Evidence |
|---|---|---|
| The KE's data-platform substrate (Skeleton/Lance vs. Spark/lakehouse) | open conflict | CF-001; OQ-001; 01_A7 F4 |
| Whether the KE is in production, and whether it or the vertical pipelines emit the Library pages | open | 01_A7 F5; OQ-002; CL-046 |
| What partitions Orion from Andromeda, and whether every query hits both | open | OQ-003 |
| Whether a fresh/delta index exists, and what Skeleton's API sink feeds | open | OQ-004; 01_A7 F19 |
| The state store (ScyllaDB vs. DynamoDB + Valkey) | open conflict | CF-002; 01_A7 F16 |
| Crawler internals: frontier store, scheduling, host leases, render classifier, egress topology, production renderer | unknown | 04_A4 F16, §Per-plane (Acquisition) |
| Cross-URL near-dup mechanism and canonical-URL policy (Exa's Simhash is per-URL change detection) | unknown | OQ-027; CL-060 |
| Isolation of agentic jobs from interactive serving | no evidence either way | 04_A4 HD re-check (HD-7) |
| Agent write-back into the knowledge layer | no evidence either way | 04_A4 HD re-check (HD-8) |
| Any engine source (crawler, index, exa-d, Skeleton, Canon, KE, Websets backend) | not public | 04_A4 F21; 09_A8 F20; 09_A8 Δ CL-A8-10 |
| The population behind ">400B snapshots spanning two decades" vs. a crawl history since ~2026-04 | open | CF-015 |

### 3.4 Corpus reuse status (A1, A2, A6)

- **Provenance (A1).** A prior private research corpus (not redistributed) was consulted and distilled: its claims into the claims register (A2), its design mechanisms into design inputs (A6), and its load-bearing claims re-verified against primary sources (A4) (02_A1 Summary, F1). Its main LEAD source is its claim ledger (205 claims in C01–C65, D01–D73 and Q01–Q67; 59 sources); older layers are thin pointers to Exa engineering posts (02_A1 F2, F6). The rest is an **E5 prior reference design** (02_A1 F3).
- **Claim triage (A2).** 200 distinct claims from 262 origin ids; 158 load-bearing; **165 SUPERSEDED-BY** a fresh finding (83%) and **35 LEAD**. Of the LEAD rows, 18 are P1: seven upstream Lance/S3 semantics (owner E1), one SQS semantics (E4), eight E5 reasoning claims for B3, E2, G1, H2, I4 and C6, one contract ambiguity (C62, `maxAgeHours: 0` failure behaviour) and one vendor number (D57). **No LEAD row underlies a system-shape decision** (07_A2 Summary, F2; 07_A2 §Re-verification worklist). Id namespaces collide in five places, so every prior-corpus id is cited with a prefix (`dr:`, `ho16:`, …) (07_A2 F3; CF-007; REQ-A2-01).
- **Prior-design harvest (A6).** 140 items: **127 accepted, 8 contested, 5 rejected**, all E5 and labelled PROPOSED, never Exa (08_A6 Verdict 1; REQ-A6-01). The accepted set is mostly correctness protocols the evidence leaves open (generation CAS, fenced egress, commit vs. activation, admissible cuts, output-complete watermarks, reversible identity, tombstone ledgers, budget reservations, shared-dependency cancellation). The contested and rejected parts are the prior **system shape**, which predates HD-1/HD-2/HD-12/§3.2.1: one cross-stack release, batch-lakehouse scaling, a 10⁹ design point, no model or eval plane, pre-§3.1.1 interfaces (08_A6 Verdict 2, F2–F6; 08_A6 Δ CF-A6-2…6). Before reuse, every prior design item needs re-basing to current contract names, Q-23 scale and the HD-1 boundary (08_A6 F7).

---

## 4. How the ground truth constrains our design (replaces "Our position")

### 4.1 Consistency of the agreed HDs with the evidence (Q-21 check)

| HD | Verdict against the evidence | What the evidence adds or leaves open | Evidence |
|---|---|---|---|
| **HD-1** shared substrate, separate stacks, four view shapes | **consistent; extended** | View shape (d) can be a vertical index shared across verticals (the people index takes publication-pipeline writes); category is a routing hint to view indexes; the crawl history is reachable from serving. The KE substrate is unknown, so sharing is chosen on requirements (lineage, INV-4, build-ladder cost). Q-22 adopts the target state, in which the KE produces the entity verticals | 04_A4 HD re-check; 01_A7 §HD-1; CF-001; Q-22; REQ-A7-07 |
| **HD-2** table-centric truth, one streaming + backfill engine, named lanes | **confirmed** | "Batch-first" mis-described Exa; Kappa does not fit. Lanes extended to five: crawl→retrievable, vendor feed→indexed, live feed→rendered, request-time fetch, scheduled-job slack. Upstream Lance/S3/SQS semantics behind HD-2's internals are still LEAD | 01_A7 F15, §HD-2; 04_A4 F22; REQ-A4-07; 07_A2 Δ RK-A2-1 |
| **HD-3** hybrid → fusion → multi-stage rerank, routed | **confirmed** | The reranker reads ~50 finalists from the content store; ranking is multi-objective (E6) | CL-037; 04_A4 F3, F20 |
| **HD-4** engines at the contract level | **extended** | Exa's option is custom in-memory engines (an X3 data point); no engine source is public | 04_A4 F4, F5, F21; 09_A8 F20 |
| **HD-5** typed request DAG | **confirmed strongly** | Canon matches it almost feature for feature, plus typestate and totality checks | CL-045; 04_A4 F7 |
| **HD-6** observation → claim → entity revision | **extended (weak)** | Stable entity ids and schema versions are in the public contract; static vs. dynamic facts; field-level grounding with confidence; Agent Monitors shows entity × field cells with citations and a versioned change feed (code only). No E1 on claims or entity revisions | CL-015; 04_A4 HD re-check; 09_A8 F10 |
| **HD-7** durable workflows isolated from serving | **confirmed; extended** | Jobs own per-job memory and budgets; Monitors' ≤ 30 min slack is a contract; Exa is converging list-building onto the Agent runtime (Websets as a façade candidate). Isolation itself is undisclosed | 04_A4 F12; 09_A8 F22; REQ-A8-20 |
| **HD-8** agent write-back (extension) | **no evidence either way** | Remains our proposal | 04_A4 HD re-check |
| **HD-9** off-the-shelf models only | **divergence by ruling, not a shape contradiction** | Exa trains its own embeddings and rerankers; the shape still needs a self-hosted model-serving plane (Q-30). The quality gap is an accepted, tracked risk (Q-31) | 04_A4 F8; RK-004; Q-30; Q-31 |
| **HD-10** single write region, replicated read regions | **confirmed; extended** | Read regions replicate index, models, rerankers, highlights and region-local live fetch; region-pinned keys; refuse rather than fall back | CL-041; 04_A4 F18; INV-10 |
| **HD-11** separate crawl and user-fetch identities | **confirmed; extended** | Three signed identities (an images bot too); per-identity robots policy; regional user-fetch egress | 04_A4 F16, F18; 08_A6 §flags #12 |
| **HD-12** value-tiered served set ⊂ crawled set | **confirmed** | Orion/Andromeda mutually exclusive; admission "gates"; demand-driven growth; Lite is a cache-only compute tier over the same set | CL-007, CL-008, CL-014; 04_A4 HD re-check |

**Shape additions accepted into meta-plan §3.2.1** (all additive; none reopens an HD): a shared GPU model-serving plane; an evaluation plane fed by aggregate demand and Snapshot; a serving → crawl-history edge; demand → corpus growth; the reranker → content-store read on the critical path (04_A4 §"What the §3.2 shape lacks"; meta-plan §3.2.1; REQ-A4-01…06). Scope rulings that followed from the same evidence: Snapshot at full depth as a C2 extension (Q-32), tenant-scoped private corpora as a C3 extension (Q-33).

### 4.2 Where the evidence is silent (we design from first principles, Q-5)

The evidence does not constrain these, so B- and plane rows justify them from requirements and E4/E5 reasoning:
1. **The KE platform and every KE internal:** claims, ER, truth discovery, entity revisions, the planner (CL-046; CF-001). The design constraint is that the KE query engine is a separate serving subsystem with its own publication contract (REQ-A7-06), and that no rationale asserts Exa's choice (REQ-A7-07).
2. **Crawler internals** (04_A4 F16). REQ-A5-08 sets a posting-anchored floor of ≥ 10⁸ pages/day; the design point comes from B2 (Q-23).
3. **Serving-index update layers** (delta segments or not), a G5-internal choice (OQ-004; meta-plan §3.6.1 HD-2).
4. **Cross-URL dedup and canonicalisation** (OQ-027).
5. **Agentic isolation and write-back** (HD-7, HD-8 rows above).
6. **The publication and consistency protocols** themselves. Here the accepted A6 protocols are the starting point, labelled PROPOSED (08_A6 Verdict 1; REQ-A6-02…10).

### 4.3 Stale planning text the ground truth has overtaken

Meta-plan §2.3 rows "Batch vs. streaming" and "Generic vs. vertical", and ledger theses T2 ("one corpus, many derived views") and T3 ("delta index"), still state the stances HD-1, HD-2 and HD-12 superseded (08_A6 §flags #14; 08_A6 Δ CF-A6-1). This is for the coordinator; workers do not edit it.

---

## 5. Contracts & invariants touched

**Contracts (Exa's documented surfaces, proposed for our spec):** CT-001 `/search`, CT-002 `/contents`, CT-003 search SSE, CT-004 entity payload, CT-005 `/findSimilar` (deprecated), CT-006 `/answer`, CT-007 Agent runs + events + replay, CT-008/009 Websets + events/webhooks, CT-010 Search Monitors, CT-011 Batch, CT-012 error envelope, CT-013 admission and region headers, CT-014 team keys, CT-015 MCP tools. **Candidates from A4:** CT-016 model gateway (model version in derived-artifact identity), CT-017 version index (url, observed_at) → payload, CT-018 demand aggregate feed (no raw query retention). **Unfolded candidates from A8:** `/agent/monitors` (entity × field cells, change feed, `Idempotency-Key`), the structured error envelope, `Idempotency-Key` on job creation, the `Exa-Beta` dated-token header, and the MCP tool contract (09_A8 Δ Contracts). CT-019 and CT-020: *(omitted from the public edition)*.

**Invariants:** INV-1…7 (meta-plan §3.4) are all consistent with the evidence, and the stream refined them:
- INV-4: removal also applies to Snapshot/historical reads, and acquisition-side removal is re-fetch-driven (04_A4 F15, F16).
- INV-5: per-field grounding; notices disclose relaxation; trace to page-level predictions (03_A3; CL-056).
- INV-6: fixed-price efforts and dollar/duration caps with proportional billing; 503-shed work unbilled (03_A3 F5, F24).
- INV-7: five named freshness lanes; render-time `publishedDate` (04_A4 F22).

Stream A added three:
- INV-8, fail loud (03_A3);
- INV-9, addressable entity identity (03_A3);
- INV-10, region confinement (04_A4).

**Unfolded refinements from A8:**
- INV-2 extends to the API edge through client idempotency keys;
- INV-7 is confirmed at the product edge (change commit time vs. evidence publication window);
- a candidate **run-id-first** invariant: a durable job's id is returned before any work that can outlive the request (09_A8 Δ Invariants).

---

## 6. Numbers (the Exa reference figures this stream owns)

These figures are Exa's, not our targets. Never ratio one population against another (REQ-A7-05, REQ-A5-02; 07_A2 F6). Our design point is set by Q-23 and B2.

| Population / quantity | Figure (unit) | Date | Class | Safe use | Evidence |
|---|---|---|---|---|---|
| Served pages (index) | ~100B pages | 2026-08 → 2026-11-05 | E1 | design-point anchor (Q-23: 10¹¹ served) | CL-008 |
| Web pages (Monitors post) | "130B+" | 2026-10-29 | E1 | conflicting count; keep separate | CF-005; 01_A7 F22 |
| Tracked URLs | 500B → 2T URLs | 2026-05-20 → 2026-10 | E1 | frontier sizing anchor | 01_A7 F22; 04_A4 row 46 |
| Crawl history (Cosmos) | ~700B rows (since ~2026-04) | 2026-11-05 | E1 | history sizing; rows ≠ pages | CL-007; 08_A6 F8 (R01) |
| Snapshots | >400B, "spanning 2 decades"; 5-month self-serve window | 2026-09-17 | E1/E2 | population unclear (CF-015) | CL-040, CL-029 |
| Lance data | ~35 PB | 2026-11-05 | E1 | storage context | 01_A7 F22 |
| Pipeline throughput | Spark ~1B pages/day → Skeleton target 10B pages/day | 2026-11-05 | E1 (target) | processing design point (Q-23: 10⁹–10¹⁰/day) | 04_A4 F17 |
| Crawl → retrievable | p50 ≈ 3 min ("less than five minutes") | 2026-11-05 | E1 | one named freshness lane | CL-012 |
| "Refresh them every minute" | over "tens of billions" of pages, no denominator | 2025-10-10 | E1 | **unsafe** | CF-013; 07_A2 F6 |
| Requests | 2B/month from 200k+ teams (≈770 req/s average, E5) | 2026-10-13 | E1 | load anchor; peak unknown | CL-042; 04_A4 F9 |
| Searches per second | "100s of thousands" | 2026-05-20 | E1 (target) | label as a target only | 04_A4 F9 |
| KE input | "100k docs/s" (≈8.6×10⁹/day, E5) | 2026-06-14 | E3 | posting target | CL-002 |
| KE claims | "hundreds of billions" | 2026-06/10 | E3 | posting target | 05_A5 F5 *(omitted from the public edition)* |
| KE query load | "thousands of QPS" | 2026-10-22 | E3 | posting target | 05_A5 F5 *(omitted from the public edition)* |
| Crawl posting | 100M+ pages/day (≈1,157 pages/s, E5) | 2025-07-23 | E3 | posting-anchored floor | CL-055; REQ-A5-08 |
| Tier latencies | lite ~200 ms; auto ~1 s; deep-lite ~4 s; deep 4–15 s; +~2 s synthesis | 2026-10-19 docs | E2 | Exa's approximations, **not p99s**; never targets | CL-018; 03_A3 F9; REQ-A4-10 |
| Reranker cut | ~50 finalists → 10 | 2026-11-05 | E1 | rerank-stage shape | CL-037 |
| Highlights model | < 100 ms per request, uncached | 2026-04-22 | E1 | read-path GPU budget | CL-038 |
| Request DAG | ~250 ms budget; 20+ node types | 2026-04-17 | E1 | lens | CL-045 |
| Re-embed backfill | up to 4,000 GPUs, dual-write | 2026-11-05 | E1 | burst-capacity anchor | CL-039; DI-012 |
| Vector DB (2024) | binary 256-d, ~100k clusters, billions of vectors < 100 ms | 2024-12-17 | E1 (dated) | lens only; superseded in part | 01_A7 F21; 04_A4 F4 |
| BM25 (2025) | >1.8 TB per 10⁹ docs before a −50% cut (≈90 TB RAM at 100B, E5) | 2025-05-05 | E1 (dated) | forces tiering of the served set | 01_A7 F21 |
| Rate limits | search 10/25/50 QPS by plan; contents 100 QPS; agents 50 concurrent | rolling | E2 | admission contract | CL-031; CL-026 |
| Verticals | people 1B+ (50M+ updates/week) vs. Library 300M+; companies 70M+ vs. 30M+; publications ~350M vs. 500M; places 211M; flights 37M, < 1 min | 2025-12 → 2026-11 | E1/E2 | conflicting counts; keep dates | CF-005; CL-047, CL-049; 04_A4 row 52 |

---

## 7. Failure modes & drills

### 7.1 Failure handling Exa has disclosed or documented

- **Data platform:** DLQ with redrive, KEDA scaling on queue pressure, at-least-once delivery described as "close to 100% exactly once", no loss "since July" (04_A4 F17). *Drill:* a poison batch hits the committer → DLQ → redrive after a fix; idempotency keys stop a double effect.
- **Request runtime:** cancellation cascades, retry from the failed node, memoised shared nodes (CL-045). *Drill:* cancel one branch that shares a query embedding, and the other completes (REQ-A6-10).
- **Residency:** a request that cannot be served in the EU is refused, with no fallback (CL-030; INV-10).
- **Monitors:** single-flight (a new run cancels the old one), auto-disable after 10 consecutive auth failures, at-least-once signed webhooks (03_A3 F28).
- **Contents:** per-URL failures sit inside a 200 and are not billed; 503s are not billed (03_A3 matrix; CT-012).
- **Long agent tool calls:** the MCP `agent_run` returns `running` + id after a 45 s window, and "an interrupted tool call is not cancellation". Exa documents its own duplicate-run hazard if the stream fails before the id arrives (09_A8 F15; 09_A8 Δ CL-A8-6; REQ-A8-15).

### 7.2 Evidence failure modes (the traps this stream exists to prevent)

| Failure | Example | Guard |
|---|---|---|
| Ratioing different populations | "100B of 2T URLs are served" | REQ-A7-05; 07_A2 F6 |
| Stating a dated internal as current | the 2024 256-d binary / 100k-cluster vector design | REQ-A4-09, REQ-A2-06 |
| Posting text read as telemetry | "Exa crawls 100M pages/day" | REQ-A5-02; CL-055 |
| Vendor or E6 figure as an input | LanceDB's "20–50M rows/s" (D57) | REQ-A2-05; 07_A2 Δ CF-A2-2 |
| E5 protocol laundered as an Exa fact | A6 mechanisms in a reference-product note | REQ-A6-01; 08_A6 Δ RK-A6-1 |
| Asserting absence | "Exa has no knowledge graph" | 04_A4 F11 (unknown, not absent) |
| Over-reading a contract word | "`maxAgeHours: 0` coalesces"; the docs only say a copy "can" be reused | 07_A2 F7; 07_A2 Δ CF-A2-1 |
| Treating guidance as a deprecation | "Websets is deprecated"; it is live in the OpenAPI, and the skill only steers new work away | 09_A8 F22 |

---

## 8. Summary and misreadings

### 8.1 In brief: what Exa is and how it is built

> Exa is a search engine whose customers are programs. Its product is a set of contracts: ranked documents and typed entities for long queries; clean contents under an explicit cache-age freshness policy; latency tiers from about 200 ms to tens of seconds; and durable agent jobs with budgets and stop reasons (03_A3 F7–F15, F24). The disclosed backbone is crawl → process → serve (CL-036). A shared crawl and a streaming-default data platform write versioned columnar tables, with backfills on the same tables and crawl-to-retrievable at about three minutes at p50 (CL-006, CL-012). Serving runs a typed request DAG over value-tiered hot indexes, fuses lexical and dense results, then reranks about 50 finalists by reading their content from a cache on object storage. Highlights come from a per-request GPU model (CL-007, CL-037, CL-038, CL-045). About 100B pages are served out of 2T tracked URLs and about 700B crawl-history rows (CL-008; 01_A7 F22). Verticals reach the same search surface as documents from their own pipelines (01_A7 F7–F12). A greenfield Knowledge Engine with its own multi-backend query engine is visible only in job postings, and its data platform is unknown (CL-001, CL-003, CL-046, CF-001). So the design shares acquisition and observations, and keeps a separate knowledge serving stack with its own consistency contract (HD-1).

### 8.2 What is documented or disclosed about Exa (with dates)

- The current API surface, types, freshness semantics, entity payloads, Agent run contract, Websets verification and Monitor semantics (§2.1; CL-016…031).
- Exa's crawl is shared with the KE's input (CL-002); the KE is a separately named, greenfield team with its own query engine (CL-001, CL-003, E3).
- Skeleton is a streaming + backfill engine over Lance tables; queues carry pointers (CL-005, CL-006; Nov 2026).
- Orion/Andromeda are value-tiered, mutually exclusive indexes; Nebula is a content cache; Cosmos is the crawl history (CL-007; Nov 2026).
- Tiers share one index and differ in compute (CL-014).
- Exa runs its own GPU fleets for embedding backfills and per-request inference (CL-039).
- The EU region is a full read replica with refuse-not-fallback (CL-041; Nov 2026).
- The Simhash Exa keeps per page from the previous crawl decides whether to re-embed (CL-060).

### 8.3 What is inference or unknown

- That the KE shares (or does not share) the web index's platform (CF-001: **unknown**).
- That the KE is in production, or that it emits the Library pages (01_A7 F5; OQ-002: **unknown**).
- The "evolving hybrid" reading of the whole architecture (01_A7 option D: **INFERRED**).
- What separates Orion from Andromeda, and whether a delta index exists (OQ-003, OQ-004: **unknown**).
- That the 2024 vector and 2025 BM25 designs are still current (**dated**, partly superseded: 07_A2 F6).
- How Exa deduplicates across URLs or picks canonical URLs (OQ-027: **unknown**).
- Agentic isolation from serving, and agent write-back (04_A4 HD re-check: **no evidence**).
- What Agent Monitors does on the server (09_A8 F10: code contract only).

### 8.4 The 20 most useful facts (dates and units explicit)

| # | Fact | Date | Evidence |
|---|---|---|---|
| 1 | ~100B **served pages** in the index | 2026-08 → 11 | CL-008 |
| 2 | 2T **tracked URLs** (500B in May 2026) | 2026-10 | 01_A7 F22 |
| 3 | ~700B **crawl-history rows** (Cosmos), kept "even if we filter it out" | 2026-11-05 | CL-007; 01_A7 F20 |
| 4 | Crawl → retrievable **p50 ≈ 3 min** | 2026-11-05 | CL-012 |
| 5 | Pipeline target **10B pages/day** (Spark era ~1B/day) | 2026-11-05 | 04_A4 F17 |
| 6 | **2B requests/month** from 200k+ teams (≈770 req/s average) | 2026-10-13 | CL-042 |
| 7 | Types: lite ~200 ms $4/1k · auto ~1 s $7/1k · deep-lite ~4 s · deep 4–15 s $12/1k (approximations, not p99) | 2026-10-19 | CL-018 |
| 8 | Lite is cache-only with a closed allow-list (400 naming the field) | 2026-10-19 | CL-019 |
| 9 | `maxAgeHours`: −1 cache-only · 0 ≤ 60 s · N ≤ 720 h with stale fallback; `/search` default cache-only, `/contents` cache-else-live | rolling | CL-020 |
| 10 | Rerankers pick **~10 of ~50** finalists, reading content from the Nebula cache | 2026-11-05 | CL-037 |
| 11 | Highlights: a per-request, uncached model **< 100 ms**, the substrate of Answer, Deep and Websets | 2026-04-22 | CL-038 |
| 12 | Canon: typed request DAG, **~250 ms** budget, 20+ node types | 2026-04-17 | CL-045 |
| 13 | New embedding model: dual-write backfill over the whole index on **up to 4,000 GPUs** | 2026-11-05 | CL-039 |
| 14 | BM25: **>1.8 TB per 10⁹ docs** in memory before a 50% cut (dated) | 2025-05-05 | 01_A7 F21 |
| 15 | Vector DB: 4096→**256-d binary** Matryoshka, ~100k clusters, uncompressed rerank (dated) | 2024-12-17 | 04_A4 F4 |
| 16 | Agent: **7 efforts**, $1–100 caps (default $5 auto / $20 ultra), 300–10,800 s, **50 concurrent runs** | 2026-09-24 | CL-026; 03_A3 F24 |
| 17 | Websets: **yes/no/unclear** per criterion with references; `count` is a target | rolling | CL-027 |
| 18 | Monitors: interval **≥ 1 h**, up to 30 min delay, single-flight, seen-set dedup | 2026-10-29 | CL-028, CL-048 |
| 19 | KE postings: **100k docs/s** input, "hundreds of billions" of claims, "thousands of QPS" (all E3 targets) | 2026-06-14 / 10-22 | CL-002 |
| 20 | EU: main index replicated to eu-north-1; region-locked keys; **refused, never failed over** | 2026-11-13 | CL-030, CL-041 |

### 8.5 *(omitted from the public edition)*

### 8.6 Misreadings to avoid

1. **"100B" without its population and date** (REQ-A7-05).
2. **Presenting exa-d, the 2024 vector design or Instant/Fast as current.** The runtime changed twice in one year, and the tiers were renamed (CF-003; 03_A3 F9; RK-005).
3. **Quoting "refresh every minute"** as a freshness SLO (CF-013).
4. **Calling Simhash Exa's dedup.** It is per-URL change detection (CL-060).
5. **"The KE serves people/company search today."** Production entity capability is per-vertical pipelines; the KE is E3 only (04_A4 F11; Q-22 makes it our *target* state, not Exa's current state).
6. **"Exa has no knowledge graph"** or any other claim of absence (CL-046 is scoped to a source set).

---

## 9. Open questions & risks

### 9.1 Top unresolved conflicts

| Conflict | Why it matters | Current hedge | Evidence |
|---|---|---|---|
| **CF-001** the KE substrate (Lance consolidation vs. Spark/lakehouse) | HD-1's sharing choice | decided on requirements; feed contracts keep a separate-lakehouse variant buildable | CF-001; OQ-001; meta-plan §3.6.1 |
| **CF-005 / CF-015** population counts (people, companies, papers, pages, history) | B2 sizing | keep every population and date separate | CF-005, CF-015; OQ-005 |
| **CF-013** "refresh every minute" vs. p50 ≈ 3 min | freshness narrative | different clocks; not reconcilable | CF-013; INV-7 |
| **CF-012 / CF-014** tier-latency figures | SLO targets | cite neither as a target; measurement point needed | OQ-016; REQ-A4-10, REQ-A8-19 |
| **CF-008** Dynamic Highlights GA vs. research preview | fidelity | compatible; beta header optional | CL-035 |
| **CF-009** `category` legacy vs. first-class | routing contract | first-class in our spec | 03_A3 OQ4 |
| **CF-010** *(omitted from the public edition)* | render-on-request keys | key views by (entity, date), a design choice | 03_A3 DI-A3-05 |
| **CF-011** *(omitted from the public edition)* | INV-7 | decide which clock `publishedDate` names | OQ-013 |
| **CF-002** state store (ScyllaDB vs. DynamoDB + Valkey) | lens only | specify the role, not the product | 01_A7 F16 |
| **07_A2 Δ CF-A2-1** "coalesced" vs. "can return the same copy" | `maxAgeHours: 0` contract | the observable guarantee is reuse within 60 s; coalescing is a C6 mechanism choice | 07_A2 F7 |
| **09_A8 Δ** free MCP tier: code 2 QPS / 50 per day vs. changelog 3 QPS / 150 per day; `flyte` fork has Exa commits (corrects 04_A4 F21); lite allow-list names `metadata`, which `SearchRequest` lacks | minor fidelity | production unknown; B1 rules | 09_A8 F14, F21; 09_A8 Δ Conflicts |
| **08_A6 Δ CF-A6-1** stale meta-plan §2.3 and theses T2/T3 | planning text | coordinator amends | 08_A6 §flags #14 |
| **CF-016** ExaUser policy date (minor) | none | re-read at the next spot-check | CF-016 |

### 9.2 Open questions still live for the stream

- OQ-002 (who emits Library pages), OQ-003 (Orion/Andromeda partition), OQ-004 (delta index), OQ-010 (entity-id stability), OQ-012 (`maxAgeHours: 0` failure behaviour), OQ-013, OQ-016, OQ-020 (when the KE titles appeared), OQ-027 (cross-URL dedup).
- Unfolded:
  - Agent Monitors in scope; Websets as a façade over the Agent runtime; a `max` effort; the reference SDK retry policy (09_A8 §Open questions 1–4);
  - a cross-stack strict release (08_A6 §Open questions 1);
  - the excluded 2026-11-20 files (07_A2 F8; 07_A2 Δ OQ-A2-1).

### 9.3 Risks

- **RK-002** contract churn (Q-20 pin plus a delta round).
- **RK-004** the model-fidelity gap (accepted under Q-31).
- **RK-005** lens staleness.
- **RK-007** E5 families presented as known questions.
- **RK-008** posting drift.
- Unfolded:
  - HD-2 internals leaning on LEAD Lance/S3/SQS semantics (07_A2 Δ RK-A2-1);
  - laundering E5 protocols as Exa facts, anchoring on prior numbers, and over-engineering (08_A6 Δ RK-A6-1…3);
  - SDK/OpenAPI fidelity drift, duplicate runs on retry, and latency measured through SDK hydration (09_A8 Δ Risks).

---

## 10. REQ index

Every REQ emitted by stream A, with a **proposed** spec-Part target (meta-plan §7; O1 ratifies; the target column is this synthesis's E5 mapping). A1 emitted none (02_A1 §Spec requirements emitted).

| REQ | Level | One line | Proposed target |
|---|---|---|---|
| REQ-A7-01 | MUST | Non-crawl observations (vendor, live feed, federated) with their own identities and clocks | III |
| REQ-A7-02 | MUST | Verticals reach Search/Contents as pre-materialised or render-on-request pages with typed entities | VII, IX |
| REQ-A7-03 | MUST | Parallel retrieval from ≥ 2 physically separate indexes, then one fusion + rerank | IX |
| REQ-A7-04 | SHOULD | HD-2 streams appends and column backfills on the same tables; ≥ 3 freshness clocks | VI |
| REQ-A7-05 | MUST | Capacity model separates served set, content store, crawl history and snapshots | II |
| REQ-A7-06 | MUST | The KE query engine is a separate serving subsystem with its own publication contract | III, VII |
| REQ-A7-07 | MUST | HD-1/HD-2 rationales never assert Exa's platform choice | III, App. F |
| REQ-A3-01 | MUST | OpenAPI 3.1 with per-operation/per-value lifecycle states | I, XI |
| REQ-A3-02 | MUST | `{requestId, error, tag}` errors with an open tag set; `x-request-id` | I |
| REQ-A3-03 | MUST | `/search` parameters, names, defaults and limits as Exa's | IX |
| REQ-A3-04 | MUST | lite/auto/deep-lite/deep; lite allow-list; legacy aliases with a warning | IX |
| REQ-A3-05 | MUST | `warnings[]` and `notices[]` | IX |
| REQ-A3-06 | MUST | The exact `/contents` freshness state machine | IX, IV |
| REQ-A3-07 | MUST | Per-URL `statuses[]`; failed URLs unbilled | IX |
| REQ-A3-08 | MUST | `entities[]` with a canonical, re-fetchable entity-page id | VII, IX |
| REQ-A3-09 | MUST | Per-index filter-capability matrix; 400 on unsupported filters | IX |
| REQ-A3-10 | MUST | `outputSchema` synthesis with field grounding; typed SSE incl. `stream-reset` | IX, X |
| REQ-A3-11 | MUST | The Agent run contract (efforts, budgets, stop reasons, stop vs. cancel, replay, concurrency) | X |
| REQ-A3-12 | SHOULD | Client idempotency key on job creation | X |
| REQ-A3-13 | MUST | Three-valued Websets verification; `count` a target | X |
| REQ-A3-14 | MUST | Single-flight, deduplicated, signed at-least-once Monitors | X |
| REQ-A3-15 | MUST | Snapshot: newest version ≤ t, no live fetch, ranking not frozen | IX, VIII |
| REQ-A3-16 | MUST | Itemised `costDollars`; 503 unbilled | XI |
| REQ-A3-17 | MUST | Per-team, per-endpoint-class QPS with queue-before-reject | XI |
| REQ-A3-18 | SHOULD | Residency variant: region-pinned keys, fail closed | XI, III |
| REQ-A3-19 | SHOULD | Compliance modes as validation profiles | XII |
| REQ-A3-20 | MAY | Find Similar as a deprecated-compatible endpoint | IX |
| REQ-A4-01 | MUST | A model-serving plane on the write and read paths, with workload isolation | III |
| REQ-A4-02 | MUST | Highlights as per-request inference with a cross-result token budget | IX |
| REQ-A4-03 | MUST | The reranker reads finalist content from the content store within the tier SLO | IX |
| REQ-A4-04 | MUST | Snapshot via a version index; removal applies; live fetch rejected | VIII, IX |
| REQ-A4-05 | MUST | Read regions replicate index, models and region-local fetch; refuse, never fail over | III |
| REQ-A4-06 | SHOULD | A privacy-safe demand-aggregation contract feeding crawl, admission, verticals and evals | III, IV |
| REQ-A4-07 | MUST | Every freshness claim names one of ≥ 5 lanes | III |
| REQ-A4-08 | MUST | Eval reports extraction, groundedness, correctness and completeness separately; point-in-time replay | XII |
| REQ-A4-09 | SHOULD | Reference-product notes cite dated chronology rows; superseded mechanisms labelled | App. F |
| REQ-A4-10 | SHOULD | Latency targets state the quantile and measurement point | II |
| REQ-A5-01 | — | *(omitted from the public edition)* | — |
| REQ-A5-02 | MUST | Posting numbers labelled E3 with id, date and unit; never ratioed | II |
| REQ-A5-03 | — | removed (out of scope for this repository) | — |
| REQ-A5-04 | — | removed (out of scope for this repository) | — |
| REQ-A5-05 | — | *(omitted from the public edition)* | — |
| REQ-A5-06 | MUST | KE planning, logical plan, snapshot promotion, live updates, stable pagination, p50/p99 | VII |
| REQ-A5-07 | MUST | KE construction: cursors, late/corrected records, convergent idempotent jobs, ER, truth discovery, lineage | VI, VII |
| REQ-A5-08 | MUST | Crawl design ≥ 10⁸ pages/day floor; politeness across ≥ 10³ domains; rendering; anti-bot | IV |
| REQ-A5-09 | SHOULD | Admission/dedup/staleness as decisions with metrics and a lineage hook | V |
| REQ-A5-10 | — | *(omitted from the public edition)* | — |
| REQ-A5-11 | — | removed (out of scope for this repository) | — |
| REQ-A2-01 | MUST | Prefixed, globally unique prior-corpus ids | App. C |
| REQ-A2-02 | MUST | No spec reliance on a LEAD row unless re-verified or labelled UNVERIFIED | all (O4 check) |
| REQ-A2-03 | MUST | P1 worklist rows closed before the owning design uses them | all (W2 close) |
| REQ-A2-04 | MUST | LEAD (E5) rows re-derived; labelled INFERRED/PROPOSED | all |
| REQ-A2-05 | MUST | Vendor/E6 figures never capacity or cost inputs | II, XII |
| REQ-A2-06 | SHOULD | Reference-product notes date 2024–2025 internals and name later changes | App. F |
| REQ-A2-07 | MUST | Qualified SUPERSEDED rows use the fresh value | I, App. C |
| REQ-A6-01 | MUST | Harvested items cite their A6 id and are labelled PROPOSED | all |
| REQ-A6-02 | MUST | Commit separated from activation; generation/digest-guarded; rollback mints a new generation | VI |
| REQ-A6-03 | MUST | Acquisition generation reserved before dispatch; head by CAS | IV |
| REQ-A6-04 | MUST | Origin budgets enforced at the egress boundary; stale-epoch rejection; overshoot bound | IV |
| REQ-A6-05 | MUST | Per-stack publication manifests; cross-stack linkage by versioned feed contract | III, VII, VIII |
| REQ-A6-06 | MUST | Tombstone state survives compaction; removal overrides pinned, historical and cached reads | III, VIII |
| REQ-A6-07 | MUST | Strict publication requires an output-complete watermark at an admissible cut | VI, VIII |
| REQ-A6-08 | MUST | Open-world three-valued semantics for KE query and Websets criteria | VII, X |
| REQ-A6-09 | MUST | Budget reservation before every paid external call; settlement after | X |
| REQ-A6-10 | MUST | Shared-dependency cancellation ownership in the request runtime | IX |
| REQ-A6-11 | SHOULD | B2 re-derives harvested arithmetic templates at Q-23 scale | II, App. H |
| REQ-A6-12 | — | *(omitted from the public edition)* | — |
| REQ-A6-13 | SHOULD | A schedule-independence property harness | XV |
| REQ-A8-01 | MUST | `Idempotency-Key` on every job-creating POST | X |
| REQ-A8-02 | SHOULD | Reference SDK retries only 429/503/504 with backoff | XI |
| REQ-A8-03 | MUST | Streaming keep-alives and server-side deadlines | IX, X |
| REQ-A8-04 | MUST | One structured error envelope; lenient reads, strict job creation | I, XI |
| REQ-A8-05 | MUST | Wire content default stated separately from SDK defaults; B2 uses the measured mix | II |
| REQ-A8-06 | MUST | Legacy search types accepted as aliases; open enums in SDKs | IX |
| REQ-A8-07 | SHOULD | API-key provider function for rotation | XI |
| REQ-A8-08 | MUST | `warnings` for developers, `notices` for models; adapters filter | IX, XI |
| REQ-A8-09 | MUST | Run event log as cursor list and resumable SSE over one sequence | X |
| REQ-A8-10 | SHOULD | Dated beta tokens and OpenAPI lifecycle annotations | I, XI |
| REQ-A8-11 | SHOULD | An entity × field external read contract with a change feed and backtests | VII |
| REQ-A8-12 | MAY | Priority hint on durable-job creation | X |
| REQ-A8-13 | MUST | MCP surface: `web_search`, `web_fetch`, `agent_run` + opt-in advanced search | XI |
| REQ-A8-14 | MUST | No internal routing fields in responses; attribution headers aggregate-only | XI |
| REQ-A8-15 | MUST | Run id returned before long work; a dropped connection never cancels | X |
| REQ-A8-16 | MUST | B1 pins the docs-hosted OpenAPI JSON by sha256 | I |
| REQ-A8-17 | MUST | K1 fixed agent loop with swappable retrieval adapters, incl. an Exa adapter | XII |
| REQ-A8-18 | MUST | K1 metrics: deterministic graders, correctness × groundedness, row F1, bootstrap CIs | XII |
| REQ-A8-19 | MUST | Latency methodology: pinned client, client vs. server, salting, p50/p99 with n | XII |
| REQ-A8-20 | SHOULD | Websets and Agent list-building on one durable-job engine | X |

**Count:** 85 REQs (A7 7 · A3 20 · A4 10 · A5 8 · A2 7 · A6 13 · A8 20); REQ-A5-03, -04 and -11 were removed.
