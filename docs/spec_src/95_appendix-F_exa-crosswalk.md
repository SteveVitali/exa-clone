# Appendix F — Exa disclosure crosswalk (non-normative)

<!-- owner: OAPP; brief: docs/research/_meta/briefs/OAPP.md; plan: docs/spec_src/_plan/PLAN.md -->

## §F.1 How to read the crosswalk

This appendix sets what Exa has documented or disclosed beside what this spec designs. It is **non-normative**: nothing here is a requirement, and `decompose-spec` skips it (§0.1.2). Exa's public contracts are the clone target (Part I). The system's *shape* follows Exa's likely architecture. Component *internals* are ours, designed from first principles, and Exa's mechanisms appear only as compared alternatives (Q-5 as amended by Q-21; Q-14). The rows never assert whether Exa shares or separates its data platform between stacks, because that is unknown (REQ-A7-07; `01_A7` F4, F6).

- **Label.** **DOCUMENTED**: an E2 public contract (docs, API reference). **DISCLOSED**: an E1 first-party engineering disclosure (post, talk, repo), dated. **INFERRED**: our reading of several sources, not stated by Exa. **UNKNOWN**: no evidence either way, never "absent" (§0.1.3).
- **Date.** The publication or event date of the disclosure. Facts are as of **2026-11-29** (Q-20); a later change is a delta round. Rows re-read in the O6 delta round carry 2026-11-30 (`69_X9` F1–F3; `72_X12` F1, F2). A mechanism is true only for its component and date: Exa's data platform changed twice in one year (`Y1` §2.3).
- **Source.** The note finding or synthesis section that records the statement, with the ids it cites. The registers (Appendix C) hold the sources and claims.
- **Relation.** **same shape**: the same stacks and edges, or the same public contract; **different internals**: the same job done by a different mechanism; **not adopted**: we deliberately do not build it; **unknown**: Exa's side is not known, so no comparison is made.
- **Numbers.** Exa's figures are dated anchors. They are never ratioed against each other and never used as design-point values (`Y1` §6; Appendix H §H.1).

## §F.2 Crosswalk by spec Part

**Part I — Charter: product surfaces and contracts**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1; `03_A3` F1 | An OpenAPI 3.1 spec is the stated source of truth for request and response schemas | The documented contract is the clone target; undocumented behaviour enters only as a labelled extension; brand-neutral names with Exa inputs accepted as aliases (§I.2; §D.4) | same shape |
| DOCUMENTED | 2026-10-19 | `Y1` §2.1, §2.3 | Search types `lite`, `auto`, `deep-lite`, `deep` on one index, differing in compute; `instant`/`fast`/`deep-reasoning` kept as legacy aliases; `lite` has a closed parameter allow-list | Tiers as capability and compute profiles over the same served set (§I.6.1; §IX.1) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1 | `maxAgeHours` sets the cache age bound (−1 cache-only, 0 fetched ≤ 60 s ago, N ≤ 720 h); default cache-only on Search, cache-else-live on Contents; replaces `livecrawl` | Freshness rows of the Contents contract; live fetch through the user-fetch identity (§I.6.2; §IV.6) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1; `04_A4` F15 | Snapshot: `snapshotAsOf` returns the newest stored version ≤ T; content frozen, ranking not; live-fetch options rejected; > 400B snapshots; a rolling 5-month self-serve window | Snapshot as a C2 extension at full depth (Q-32), served from the crawl history (§I.6.9; §III.12) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1 | Agent API `/agent/runs`: durable async runs, effort levels, dollar and duration budgets, typed stop reasons, SSE with `Last-Event-ID` replay, a concurrency limit separate from QPS | Agent runs as one job kind of the canonical job model (§I.4; §I.6.5; §X.2) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1 | Websets: durable discover → verify → enrich collections; three-valued criteria (`yes`/`no`/`unclear`) with references; `count` is a target. Search Monitors: interval ≥ 1 h, single-flight, signed at-least-once webhooks | One shared collection engine behind Websets and Monitors, each operation a job kind (§I.6.6; §I.6.7; §X.3) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `Y1` §2.1 | Typed `entities[]` with stable ids on Search and Contents; `people`/`company` categories routed to dedicated indices with a narrower filter set; Library entity pages re-fetchable via Contents | The entity payload and identity; four view shapes, entity pages under `{entityHost}` (§I.5; §I.6.10) | same shape |
| DOCUMENTED | 2026-04-01; re-checked 2026-11-30 | `Y1` §2.1; `72_X12` F1, F2 | The Research API removed (HTTP 410), replaced by Deep and Agent; Find Similar deprecated; `/context` deprecated, replaced by a Search-with-highlights recipe, and documented as still available ("Deprecated APIs remain available unless otherwise noted"; `72_X12` F1); its schema is no longer in the OpenAPI (`72_X12` F2) | Lifecycle and deprecation handling; Find Similar and `/context` kept deprecated-compatible; `/research/*` answers `410 ENDPOINT_REMOVED` (REQ-B1-49; §I.2; §I.6.3; §I.6.8; ADR-076 item 8) | same shape |

**Part II — Requirements and capacity**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2026-08 → 2026-11-05 | `Y1` §6 | About 100B served pages; 2T tracked URLs (2026-10); about 700B crawl-history rows since about 2026-04 | Design point set by Q-23 at about 10¹¹ served and about 10¹² tracked; the anchors stay separate rows (§II.1; `H:served_docs`; §H.5 group `anchor`) | same shape (scale anchor) |
| DISCLOSED | 2026-10-13 | `Y1` §6 | 2B requests a month from 200k+ teams; the peak is not stated | Design-point load and peak factor are ours (§II.3; Appendix H) | unknown (peak) |
| DOCUMENTED | 2026-10-19 | `Y1` §6 | Tier latencies are approximations (lite ~200 ms, auto ~1 s, deep-lite ~4 s, deep 4–15 s), not p99s | Server-side p50 and p99 targets per tier, PROPOSED (§II.6; §H.5 group `slo`) | different internals (targets are ours) |

**Part III — Architecture**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2023 → 2026-11 | `Y1` §2.2; `04_A4` F2 | One backbone for three years: crawl → process (embeddings and derived columns) → serve (own vector and lexical engines), with agentic products layered on top as consumers | Write, read, agentic and removal paths over one observation layer (§III.1; §III.3) | same shape |
| INFERRED | 2026-11 | `Y1` §2.2; `01_A7` Verdict | Separate at serving, shared at acquisition, unknown at the data platform; per-vertical pipelines fused at query time; a greenfield KE meant to unify the entity verticals | One shared substrate, separate serving stacks (HD-1); a separate KE query engine with its own publication contract (§III.1; §III.8; §VII.0) | same shape (serving and acquisition); unknown (data platform) |
| DISCLOSED | 2026-11-05 | `Y1` §2.2, §3.1 | Freshness rests on several mechanisms, each with its own clock; crawl → retrievable p50 ≈ 3 min | Named freshness lanes, each with its own clock and SLI (§III.5; §VI.4) | same shape |
| DISCLOSED | 2026-11-13 | `04_A4` #50, F18; `03_A3` F36; `51_J2` F4; CL-013, CL-030, CL-041, CL-428, CL-639; S-024 (as listed in `66_X7` §2 row 2 and §6) | Exa EU region (api.eu.exa.ai): main index, vector DBs, inference, rerankers and highlights replicated; region-locked keys; ZDR by default; refusal, no fallback | two US regions, us-central1 home and us-east4 second region, with team affinity and request-level failover, no pinning (§III.13; ADR-074) | **not adopted (Q-43(c); ADR-074, accepted at the review gate, Q-44)** |

**Part IV — Acquisition**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DOCUMENTED | 2026-11-29 (as of) | `04_A4` F16 | Three signed identities: a background crawler, a user-initiated fetcher ("robots.txt rules may not apply") and an image fetcher, each signing with RFC 9421 Web Bot Auth; per-site rate limits | Separate background-crawl and user-fetch identities with one shared load account (HD-11; §IV.3) | same shape |
| DOCUMENTED | 2026-11-29 (as of) | `04_A4` F16 | Robots precedence: own-token group, then major-search-engine rules, then `*`; robots "controls crawling, not indexing"; `noindex` removes a page after the next re-fetch | Own-token group if present, else `*`, plus any stricter major-engine restriction; never more permissive than `*` (Q-39(a); §IV.3) | different internals (registered deviation) |
| UNKNOWN | — | `Y1` §3.3; `04_A4` F16 | Frontier store, scheduling, host leases, render classifier, egress topology and production renderer are not disclosed | Designed from first principles (§IV.1; §IV.2; §IV.4; §IV.5) | unknown |

**Part V — Document processing**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | ≤ 2026-11-05 | `Y1` §2.2, §3.3, §4.1 | A custom HTML parser feeds the pipeline; index admission ("gates") decides the served set; Simhash is per-URL change detection | Extraction, then eligibility, near-duplicate clustering, canonical election and one value tier per version (§V.1; §V.3) | same shape (admission); different internals |
| UNKNOWN | — | `Y1` §3.3 | The cross-URL near-duplicate mechanism and the canonical-URL policy | Ours (§V.3) | unknown |

**Part VI — Data platform**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2026-11-05 | `04_A4` F17; `01_A7` F15 | Skeleton: one engine for streaming ingestion and backfills on the same Lance tables; queues carry pointers; a shared committer; a dead-letter queue with redrive; at-least-once delivery, "close to 100% exactly once" | One versioned table substrate with typed derived columns and a bounded fresh lane; exactly-once effects by idempotent commit (HD-2; §VI.2; §VI.4) | same shape; different internals |
| DISCLOSED | 2026-11-05 | `01_A7` dated map; `Y1` §2.2 | Named stores: a crawl history (about 700B rows), a content cache read from object storage, a feature store of domain and URL scores | Observation layer, content store and version index (§VI.1); history reads (§III.12) | same shape |
| DISCLOSED | 2026-11 | `04_A4` F8 | A GPU model plane shared by ingest and serving; a dual-write embedding backfill on up to 4,000 GPUs over the whole index | One model-serving plane with isolated read pools and a home write pool (Q-38 C5; §VI.3); migrations under the migration controller (§VI.5) | same shape |
| DISCLOSED | 2025-10-10 | `Y1` §2.2, §2.3, §4.1 | Embeddings and rerankers are trained in-house (an embedding model trained for more than a month on 144 H200s) | Off-the-shelf models only; training out of scope (HD-9); the quality gap is a tracked risk (Q-31) | not adopted |
| UNKNOWN | 2026-11-05 | `Y1` §3.3; `01_A7` dated map | The state store: two disclosures of the same talk conflict | One consensus store for pointers, one relational database for ledgers, one table format for truth (§XIV.5) | unknown |

**Part VII — Knowledge Engine**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| INFERRED (E3 only) | 2026-06 → 2026-10 | `Y1` §2.2; `01_A7` F1–F3 | A greenfield Knowledge Engine with construction pipelines and a multi-backend query engine (graph, vector, full-text, time-series, geo) with snapshot promotion, ordered live updates and stable pagination; no E1 disclosure exists | Observation → claim → reversible resolution → entity revision (HD-6); a separate KE query engine (§VII.0; §VII.5) | same shape (from E3); internals ours |
| DISCLOSED | 2025-12 → 2026-11 | `Y1` §2.2; `01_A7` F7–F12 | Separate per-vertical pipelines that predate the KE (people, company, publications, places, flights, podcasts, code), all surfacing as documents in one search surface | The KE produces the entity verticals (target state, Q-22); verticals surface through the four view shapes (§I.6.10; §VII.5) | different internals (target state) |
| UNKNOWN | — | `Y1` §3.3 | The KE's data-platform substrate; whether the KE is in production; whether it or the vertical pipelines emit the Library pages | Argued from requirements only (REQ-A7-07; §III.1) | unknown |

**Part VIII — Indexing**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2024-12-17 | `04_A4` F4 | Vector engine: 4096 → 256-d Matryoshka vectors, binarized; float queries; a register-resident LUT kernel; about 100,000 clusters probed selectively; uncompressed rerank; sharded by cluster (changed in 2025-10 and 2026-10) | IVF partition over RAM-resident binary codes with staged integer rescoring; one codebook per tier, space and generation (§VIII.3) | different internals (dated) |
| DISCLOSED | 2025-05-05 | `04_A4` F5 | BM25 engine: rare-term candidates with WAND-style pruning; in-memory postings, delta+varint, zstd; > 1.8 TB per 10⁹ docs before a > 50% cut | Per-segment inverted index, BM25F with block-max MaxScore; T2 postings on NVMe (§VIII.1) | different internals (dated) |
| DISCLOSED | 2026-11-05 | `01_A7` dated map; `Y1` §2.2 | Two value-tiered, mutually exclusive serving indexes with different serving stacks | Three value tiers T0–T2, sized from our own RAM numbers, over immutable segments with staged activation (HD-12; §VIII.5) | same shape (value-tiered, mutually exclusive); the tier count differs, two against our three, so the count is ours and never "like Exa" |
| UNKNOWN | — | `Y1` §3.3 | What partitions the two indexes; whether a fresh or delta index exists | Release cadence and overlays are ours (§VIII.5) | unknown |

**Part IX — Retrieval, ranking and serving**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2026-04-17 | `04_A4` F7 | Canon: a typed, serializable request DAG of 20+ node types with a 250 ms budget, pull-based laziness, cascading cancellation, memoisation, per-node retry and full tracing; it races several indexes | Typed, versioned plan templates with one executor: deadlines, scatter-gather, hedging, cancellation, memoisation, spans (HD-5; §IX.2) | same shape |
| DISCLOSED | 2025-05 → 2026-11 | `04_A4` F3 | Hybrid lexical and dense retrieval with rank fusion; rerankers choose 10 of about 50 candidates, reading content from the content cache | Hybrid generators, two-level fusion, a rerank window; light and heavy cross-encoders (HD-3; §IX.3; §IX.4) | same shape |
| DISCLOSED | 2026-04-22 | `Y1` §2.3; `04_A4` F6 | Highlights: a per-request, uncached GPU model under 100 ms, the substrate of Answer, Deep and Websets | Per-request, query-dependent highlights with a CPU prefilter and GPU window scoring (§IX.5) | same shape; different internals |

**Part X — Agentic products**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2025-02 → 2026-09 | `04_A4` F12 | Agentic products are consumers of search with their own job state, budgets and per-job memory | One durable job runtime per region behind an LLM gateway (HD-7; §X.4); isolation from serving is ours | same shape; isolation unknown |
| UNKNOWN | — | `Y1` §3.3, §4.1 | Agent write-back into the knowledge layer | Verified outputs as a lower-trust source class, an extension tier (HD-8) | unknown |

**Part XI — Platform shell**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DOCUMENTED | 2026-11-30 (as of; the page is undated) | `69_X9` F1 (re-check of `04_A4` F10) | The data overview: Search covers "the public web and select private data sources"; no upload API, isolation or access rule on that page | Tenant-private corpora as an `extended` C3 resource: `/corpora` with push intake, batch ingest jobs and a one-shot public-URL fetch; a segment set per corpus on a pooled serving tier; a `corpora` selector plus a per-key `defaultCorpora` set (§XI.3; ADR-077) | unknown (Exa's API, isolation, fusion and deletion are not documented) |
| DISCLOSED | 2026-11-24 | `69_X9` F2 | On Enterprise plans, "proprietary, private, or domain-specific sources" are indexed "alongside the public web"; for internal text, send only the query in the web call; Enterprise adds Zero Data Retention and HIPAA compliance | The first pattern is SC-031 (§XI.3; ADR-077); federation (only queries leave the customer) stays reachable through Connect (C2) as a recorded alternative (§XI.3.8); corpora are allowed for ZDR teams as an explicit retention contract (ADR-077 item 8) | same shape (private sources beside the web); internals unknown |
| DOCUMENTED | 2026-11-30 (as of; the page is undated) | `69_X9` F3 (extends `03_A3` F32) | OpenAI compatibility: `/chat/completions` with `model: "exa"` maps to Answer; `/responses` with `model: "exa-agent"` maps to the Agent API, with synchronous, streaming and background modes, poll and cancel paths, `400` for synchronous `high`, `xhigh` and `ultra`, and no `budget` field | Thin façades over Answer and Agent with per-endpoint conformance: mapped fields, accepted-but-ignored fields disclosed in a header, refused fields answered 400 naming the field (REQ-X9-28, REQ-X9-29; §XI.2.2; §I.6.14; ADR-077 item 12) | same shape |

**Part XII — Cross-cutting**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | rolling | `Y1` §2.2 | Open LLM-graded evaluations, a contents-versus-retrieval benchmark, an eval set seeded from aggregate anonymised demand, Snapshot used against eval leakage | Release gates on frozen frames, judges and per-slice statistics (§XII.1) | same shape |
| DISCLOSED | rolling | `Y1` §2.2 | The index "grows around what our customers search for"; demand drives vertical expansion | Aggregate demand as a value signal in scheduling (§IV.2) | same shape |

**Part XIV — Technology**

| Label | Date | Source | What Exa states (component, date) | Our design (anchor) | Relation |
|---|---|---|---|---|---|
| DISCLOSED | 2026-01-13 → 2026-11-05 | `04_A4` F17; `01_A7` F14 | exa-d over Lance tables, then Spark Structured Streaming (about 10⁹ pages a day), then Skeleton (target 10¹⁰ pages a day); transforms in Python or Rust | Lance for every versioned table (§XIV.4); the stack is chosen by our own gates (§XIV.1) | same shape (table format); internals ours |
| UNKNOWN | — | `Y1` §3.3; `04_A4` F21 | No engine source is public (crawler, index, data platform, request runtime, KE, Websets backend) | Build the engines, buy the commodities (§XIV.3) | unknown |

## §F.3 Superseded and unknown mechanisms

**Superseded or retired** (kept dated; never cited as current, REQ-A4-09):

| Date | Component | Mechanism | Status | Source |
|---|---|---|---|---|
| 2023-08-08 | Retrieval model | Link prediction ("predict the link that follows text") | historical; "moved beyond" | `Y1` §2.3; `04_A4` F1 |
| 2024-01 → 2024-02 | Highlights | Paragraph-prediction model; a server sized to one 8×A100 node | superseded by the 2026-04 and 2026-08 highlights | `Y1` §2.3; `04_A4` F6 |
| 2024-12-17 | Vector engine | The 2024 internals of §F.2 Part VIII | changed by Exa 2.0 (2025-10) and 3.0 (2026-10) | `Y1` §2.3; `04_A4` F4 |
| 2025-07-21 | Auto ranking | `score` removed: the new Auto architecture "can no longer produce meaningful relevance scores" | current contract | `Y1` §2.3 |
| 2025-10-10 | Refresh claim | "refresh them every minute", with no denominator | figure unsafe (CF-013) | `Y1` §2.3, §6 |
| 2026-01-13 | exa-d | Typed column DAG over Lance, on Ray Data | presented as current in 2026-08; described as superseded in 2026-11 (CF-003) | `Y1` §2.3; `04_A4` F17 |
| 2026-04-01 | Research API | Removed (HTTP 410) | replaced by Deep and Agent | `Y1` §2.1 |
| 2026-10-19 | Search types | `instant`, `fast`, `deep-reasoning` renamed | legacy aliases | `Y1` §2.1, §2.3 |
| rolling | `livecrawl`; `/context`; Find Similar | Replaced by `maxAgeHours`; deprecated; deprecated | Find Similar and `/context` served deprecated-compatible (§I.6.3, §I.6.8); the reference lists `/context` as deprecated and still available (2026-11-30) | `Y1` §2.1; `72_X12` F1 |

**Unknown** (no evidence either way; the spec designs these from first principles, Q-5):

| Unknown | Status | Source |
|---|---|---|
| The KE's data-platform substrate | open conflict (CF-001) | `Y1` §3.3 |
| Whether the KE is in production, and who emits the Library pages | open | `Y1` §3.3 |
| What partitions the two value-tiered indexes, and whether every query hits both | open | `Y1` §3.3 |
| Whether a fresh or delta index exists | open | `Y1` §3.3 |
| The state store | open conflict (CF-002) | `Y1` §3.3 |
| Crawler internals (frontier, scheduling, host leases, renderer, egress) | unknown | `Y1` §3.3 |
| Cross-URL near-duplicate mechanism and canonical-URL policy | unknown | `Y1` §3.3 |
| Isolation of agentic jobs from interactive serving | no evidence either way | `Y1` §3.3 |
| Agent write-back into the knowledge layer | no evidence either way | `Y1` §3.3 |
| Any engine source | not public | `Y1` §3.3 |
| The population behind "> 400B snapshots spanning two decades" against a crawl history since about 2026-04 | open (CF-015) | `Y1` §3.3 |
