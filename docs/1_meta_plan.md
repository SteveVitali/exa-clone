# Exa-clone: meta-plan for the research & synthesis program

**Status:** v0 draft for operator review (2026-11-29). **Mode:** living until the operator approves it at gate
G0 (ledger row M3), then changed only by a dated change-log line.

This document is the *program that produces the spec*. It is **not** the research and **not** the spec. It states
what we are building, the high-level design we will agree on before deep research, the evidence discipline, the
per-subsystem section contract, the work streams and their order, and the gates. Every unit of work
lives as a row in the **[research ledger](research-ledger.md)**, and every operator ruling lives in its **§Q
register**. Neither is restated here. The founding prompt is frozen in **[brief.md](brief.md)**.

> **If you are an agent session executing this program:** read `brief.md`, this file, and `research-ledger.md`
> in full. Then run `synthesize-spec` (`skills/synthesize-spec` in https://github.com/SteveVitali/agent-skills;
> it orients from the ledger's `CURRENT STATE`).
> Execute exactly one ledger row per fresh context. Write only your note. Only the coordinator writes
> `CURRENT STATE`, the change log and §Q. Stop at every gate (§8) and at every `blocked-on-operator` row.

---

## 0. How to read this

| § | What it answers |
|---|---|
| 1 | What the operator has already ruled (pointer to ledger §Q) |
| 2 | What we are really building: the first-principles restatement and design tensions |
| 3 | **High-level design v0, for agreement** (planes, paths, invariants, scale envelope, HD-* decision points) |
| 4 | The per-subsystem section contract (normative text vs. non-normative notes) |
| 5 | Evidence discipline and how prior research is reused |
| 6 | Streams, waves and dependencies (rows live in the ledger) |
| 7 | The target skeleton of the canonical spec |
| 8 | Gates, ending in decompose-readiness |
| 9 | Execution model (fresh contexts, one writer, fan-out with operator opt-in) |
| 10 | Program risks |
| 11 | Lessons taken from prior programs |

**Terminal deliverable:** `docs/exa-clone-spec.md`, the canonical design + implementation spec, ratified by
the operator, plus `docs/decomposition-prompt.md`, the hand-off to `decompose-spec`. Its consumer is the
agent-skills pipeline `synthesize-spec` → `decompose-spec` → `orchestrate-build` → `implement-spec` (layout per
`skills/build-memory/layout.md` in https://github.com/SteveVitali/agent-skills).

---

## 1. Operator rulings so far

Recorded verbatim, with dates, in ledger §Q. In summary:

- **Q-1** *(omitted from the public edition)*.
- **Q-2 Build target.** **Design-first.** The spec must be expandable into a fully production-build-ready spec by
  later agent passes. This program's output is therefore *agent-ready in form* (REQ ids, ACs, contracts, build
  ladder), and every subsystem names its **production-hardening hooks** so a later round adds rather than rewrites.
- **Q-3 Reuse.** **Import + re-verify.** The prior research corpus is curated into this repo with provenance. Imported
  claims are leads. Any claim the spec relies on is re-fetched before it enters the spec.
- **Q-4 Scope.** **All four surfaces at full depth:** core backend (crawl→serve), Knowledge Engine,
  research agents & Websets, platform & product shell. The **platform shell is deliberately thin**:
  no ocean-boiling there.
- **Q-5 Fidelity (as amended by Q-21).** ⚑ **Macro-faithful, product-faithful, internals first-principles.**
  We clone Exa's *product contracts and behaviours*. The **overall shape of the system** (which stacks exist and
  how they connect) stays **consistent with Exa's likely architecture**, per evidence. The **internals of each
  component** are our own first-principles design. Exa-specific optimisations (e.g. its special BM25 encoding,
  Matryoshka embedding training) are smoothed over, or appear only as compared alternatives.
- **Q-6 Section shape.** Each subsystem section follows one fixed skeleton (§4.2) and ends with a non-normative
  **Reference product** note (Q-14). The rest of the ruling is *(omitted from the public edition)*.
- **Q-7 Stack.** **Deferred, contracts first.** All artifacts stay language-neutral until convergence row X3
  selects per-component technology on evidence.
- **Q-8 Program size.** **Adaptive.** The medium baseline (~40–55 rows) is a guide, not a cap. The ledger
  currently plans 60 research/design rows, including A7 (§6 explains why and where it could trim).
- **Q-10 Privacy.** Only technical content is imported ⚑.
- **Q-12 Probes.** Live Exa API probes are allowed. The operator supplies the key via `.exa-api-key`
  (gitignored; never written into notes or logs). The public edition publishes no probe result (Q-51).
- **Q-13 Verticals.** Company, person and place in full depth; publications plus a generic extensible schema.
- **Q-14 Exa comparison.** A subsystem section may carry a dated, evidence-labelled **Reference product** note:
  how Exa appears to do it (non-normative comparison).
- **HD-9 Models.** ⚑ **Off-the-shelf models only:** no training and no fine-tuning.
- **Q-21 Macro consistency.** HD-1/HD-2 are decided on research row **A7**. The operator then generalised the
  rule (amending Q-5): system shape follows Exa's likely architecture; component internals are first-principles.
- **Q-12 Spend cap.** Exa API probes are capped at **$10** to start, adjusted interactively.
- **HD-1 / HD-2 / HD-12 (after A7).** Shared substrate with separate web-index and Knowledge Engine stacks;
  table-centric truth with one streaming-and-backfill engine; a value-tiered served set (§3.2, §3.6.1).
- **Q-22 Verticals.** **Target state:** the Knowledge Engine produces the entity verticals. Live-feed verticals
  use render-on-request.
- **Q-23 Scale.** The design point is **Exa's scale** (§3.5). The v0 reference build stays small.
- **HD-3…HD-7, HD-10, HD-11** agreed as proposed. **HD-8** (agent write-back) is an **extension tier** with no Exa
  evidence.
- **Execution (Q-11, Q-24).** The Workflow tool runs each sub-wave (opt-in per sub-wave) with tiered effort
  (§9). The two-file plan (Q-9), the `spec_src/` build (Q-16),
  the `exa-clone` name (Q-17), the per-sub-wave digest (Q-19) and the 2026-11-29 as-of date (Q-20) are accepted.
  The reference corpus is deferred to G2 (Q-15).

---

## 2. What we are really building

### 2.1 Reading the brief critically

"A clone of the end-to-end Exa product" could be read as "rebuild Google, then add LLMs". That reading is a trap.
The honest restatement is:

> **Thesis.** We are designing a **web-scale knowledge acquisition and retrieval system whose customers are
> programs (LLM agents and applications), not people looking at a results page.** Its product is a set of
> **contracts**: ranked documents or entities for long, compositional queries; clean full content under an
> explicit freshness policy; token-efficient context; controllable latency/quality/cost tiers; and durable
> asynchronous jobs that discover, verify and enrich entities. The system's distinctive engineering problem is
> keeping a very large, continuously changing, partially observed corpus *queryable, current, attributable and
> cheap* at the same time.

Three consequences follow, and the design must honour them everywhere:

1. **The objective is precision and evidence, not clicks.** An agent consumes the top-k verbatim. A wrong or
   unattributable result costs more than a missing one, so provenance, extraction fidelity and "unknown vs. false"
   are product features.
2. **Latency is a product dial, not a single SLO.** The same corpus serves sub-second interactive paths and
   multi-minute research jobs. Workload isolation and tiered execution are architectural, not tuning.
3. **Freshness is a portfolio.** No system re-observes 10¹¹ pages continuously. A small, well-chosen fresh lane
   (demand- and change-driven recrawl, delta indexes, on-demand fetch) sits on top of a large, slowly refreshed
   base, and the product must *expose* what it has and hasn't observed.

### 2.2 *(omitted from the public edition)*

### 2.3 Design tensions we take a stance on up front (stance, to be validated)

| Tension | Naïve reading | Stance (tested by rows) |
|---|---|---|
| Clone fidelity vs. first principles | "Rebuild Exa's internals" | **Macro- and product-faithful, internals first-principles (Q-5/Q-21):** contracts match; the stack boundaries and their connections follow Exa's likely architecture (A4, A7); component internals are derived from requirements, and Exa's specific mechanisms are compared alternatives |
| Freshness vs. cost | "Recrawl everything often" | Freshness portfolio: base corpus + fresh lane + on-demand fetch, with freshness *exposed* (C2, C6, E4, G5) |
| Recall vs. latency | "One retrieval path" | Tiered execution and per-query routing. Hybrid candidates, then progressively more expensive ranking (H1–H4) |
| Batch vs. streaming | "Pick one" | Batch-first versioned columnar platform plus a bounded streaming lane sharing identity and publication rules (E2, E4) |
| Correctness vs. simplicity | "Global transactions" or "eventual everything" | Immutable artifacts, versioned derivations and explicit publication manifests. No global transaction (B3, E2, G5) |
| Generic vs. vertical | "One index for everything" | One corpus, many derived views (web index, entity graph, vertical indexes). The verticals are views, not stacks (HD-1) |
| Build vs. buy | "Custom everything" or "Elasticsearch" | Design at the contract level, then compare custom vs. off-the-shelf per component on evidence (X3, Q-7) |
| Design depth vs. buildability | "Production at once" | **Design-first (Q-2)**, with a staged build ladder and hardening hooks so it can grow into a production build (X4) |

### 2.4 What "done" means, for the spec rather than the software

The program is done when the spec passes the final gate in §8, *decompose-readiness* (an agent can partition and
build it). Software completeness belongs to the downstream build.

---

## 3. High-level design v0, for agreement

> **Status: agreed** (2026-11-29). HD-1, HD-2 and HD-12 were revised after research row A7 (§3.6.1). HD-8 is an
> extension tier. Every other HD is agreed as proposed. The brief (K5) asks us to
> agree on a very high-level design *before* deep research. This section is that proposal. Each decision point **HD-n** is a §Q item. Rows research *within*
> an agreed HD and may reopen it only with evidence (recorded as a §Q amendment). Under Q-5/Q-21, each HD that
> fixes *system shape* must be consistent with Exa's likely architecture (checked against A7 and the A4 leads
> before G0 closes). Each HD that fixes *component internals* is our own design.

### 3.1 The product surfaces we clone (contract level)

Public surfaces observed in the imported corpus. Their **current** parameter-level contracts are re-inventoried
fresh in **A3** before any fidelity decision (B1):

| Surface | Contract in one line | Depth (Q-4) |
|---|---|---|
| **Search** | Query (+ filters: domains, dates, category, text include/exclude) → ranked results, with latency/quality tiers (e.g. instant/fast/auto/deep) and optional inline contents | Full |
| **Contents** | URLs + freshness policy (cache age / live fetch) → clean text/markdown, highlights, summaries, per-URL status, optional subpages | Full |
| **Find Similar** | URL → semantically similar documents | Full (thin over Search) |
| **Answer** | Question → grounded answer with citations, streaming | Full |
| **Research / Agent** (incl. "Ultra"-class) | Async task with instructions and output schema → structured, cited result under an explicit budget and stop reason | Full |
| **Websets + Monitors** | Criteria → durable discover→verify→enrich job producing typed, cited items; scheduled re-runs that emit changes | Full |
| **Vertical / entity search** (people, companies, places, publications, podcasts, …) | Structured search over entity-typed data | Full via the Knowledge Engine; per-vertical depth in §Q |
| **Code context** (exa-code-like) | Programming query → compact, version-aware code/doc context | Full but narrow |
| **Snapshot** (historical content) | Content bounded by a chosen time | Contract only; the design question is what else must be frozen |
| **Platform shell**: keys, quotas, metering, billing boundary, SDKs, MCP, dashboard, ZDR / EU residency | Developer access and accounting | **Thin** ⚑ (Q-4) |

### 3.1.1 Corrections from A3 (current contracts, as of 2026-11-29; `03_A3`)

The public API has moved on since the imported corpus:
- `/research` is **removed** (HTTP 410); the **Agent API** (`/agent/runs`: effort levels, budgets, stop reasons,
  SSE and replay) replaces it.
- **Find Similar** and **`/context` (code context)** are **deprecated**. Code context becomes a query class and a
  corpus-selection concern, not an endpoint.
- The current **search types** are `lite`, `auto`, `deep-lite` and `deep` (`instant`, `fast` and
  `deep-reasoning` are legacy).
- **`livecrawl` is replaced by `maxAgeHours`**, with different defaults: Search is cache-only by default,
  Contents is cache-then-live.

B1 decides the fidelity for deprecated surfaces. The default is to accept them as aliases with warnings, keep
Find Similar only as an optional C1 kNN endpoint, and omit `/research` and `/context`.

### 3.2 The system shape (v0.1: HD-1, HD-2 and HD-12 agreed 2026-11-29)

Grounded in research row A7 (§3.6.1). The control plane (policy, registries, releases, eval gates, budgets) and the
cross-cutting concerns (evaluation, observability and lineage, reliability, security and compliance, cost) span
every box and are omitted for legibility.

```
 SOURCES  web · sitemaps/feeds │ vendor datasets & APIs │ live feeds (e.g. flight status) │ partner DBs (federated)
              │                          │                          │                          │
              ▼                          │                          │                          │
 ┌──── ACQUISITION (shared) ───────┐     │                          │                          │
 │ frontier · scheduler · politeness│     │                          │                          │
 │ fetch/render fleets              │     │                          │                          │
 │ crawler id ≠ user-fetch id       │     │                          │                          │
 └──────────────┬───────────────────┘     │                          │                          │
                ▼                         ▼                          ▼                          │
 ┌──── OBSERVATION LAYER (shared; immutable; one clock per source) ────────────────────┐        │
 │ crawl history · vendor delivery manifests · live-feed event logs                    │        │
 └──────────┬───────────────────────────────────────────────┬──────────────────────────┘        │
            ▼               one table/dataflow substrate     ▼                                   │
 ┌──── WEB-INDEX STACK ───────────────────┐  docs → KE  ┌──── KNOWLEDGE ENGINE STACK ─────────┐   │
 │ streaming + backfill engine; tables are │────────────▶│ construction: claims · ER · truth  │   │
 │ truth; queues = pointers                │             │ entity revisions (bitemporal)      │   │
 │ derived cols: parse→extract→embed→feat  │◀────────────│ KE query engine: graph · vector ·  │   │
 │ corpus selection · value-tier assignment│ entity pages│ FTS · time-series · geo; snapshot  │   │
 ├─────────────────────────────────────────┤  (view a)   │ promotion · stable pagination      │   │
 │ HOT: value-tiered serving indexes       │             └───────┬─────────────────┬──────────┘   │
 │ (lexical + vector + metadata per tier)  │       live stores →  │ (b) render-on-request          │
 │ WARM: content store (object storage)    │       geo backend →  │ (c) ephemeral listings         │
 │ + dedicated vertical indexes (view d)   │                      │ entity/fact queries            │
 └────────────────┬────────────────────────┘                      │                                │
                  ▼                                               ▼                                ▼
 ┌──── SERVING: one search surface ─────────────────────────────────────────────────────────────────┐
 │ gateway · routing · request-DAG: parallel retrieval over N indexes/backends → fuse → rerank →    │
 │ hydrate contents & highlights · Contents (cache age / live fetch via the user-fetch identity)    │
 └─────────────────────────────────────────────▲────────────────────────────────────────────────────┘
                                               │ search as a tool
 ┌──── AGENTIC (owns no index): Answer · Research/Agent · Websets · Monitors · durable jobs · LLM gateway ┐
 └─────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2.1 Shape extensions from A4 (v0.2; consistent with Q-21; HLD v1 redraws them)

The disclosed shape matches §3.2 apart from two missing boxes and two missing connections (`04_A4` Verdict 1,
F8, F13–F15):
- **Shared model-serving plane (GPU inference):** used by the write path (document embedding, extraction,
  classifiers, fleet-scale backfills) and by the read path (query embedding, rerankers, a per-request highlights
  model). Workloads are isolated, and the plane is replicated per region. Models stay off-the-shelf (HD-9).
  Whether they are self-hosted or behind external APIs is Q-30.
- **Evaluation plane** with concrete inputs: aggregate, anonymised query demand (ZDR-safe) and the Snapshot store
  (point-in-time reproducibility).
- **Serving → crawl history:** Snapshot discovers candidates over the current index, then returns the newest
  stored version at or before the requested date.
- **Demand → corpus growth:** aggregate query demand drives crawl priority, corpus admission, vertical
  expansion and eval seeding, not only crawl priority.
- The reranker → content-store read is on the critical request path (Nebula-like content cache).

### 3.3 The three paths

1. **Write path (background, throughput-bound):** discover → prioritise → admit (politeness) → fetch/render →
   *observation committed* → parse/extract/classify → derive (passages, embeddings, claims) → index build /
   entity revision → *release published*. Optimised for cost per page and freshness lag. Never on the request
   critical path.
2. **Read path (interactive, latency-bound):** request → gateway → route (tier, query class) → parallel candidate
   generation (lexical, dense, entity/filters) → fuse → rerank → hydrate contents/highlights → respond. Optimised
   for p50/p99 by tier, with bounded fan-out, deadlines and cancellation.
3. **On-demand path (deadline-bound or durable):** Contents live fetch (synchronous with a deadline), and
   Answer/Research/Websets/Monitors (asynchronous durable jobs). They *use* the read path as a tool, own their
   own budgets, and may *write back* observations and verified claims (HD-8).

Entity path (HD-1, Q-22): observations → Knowledge Engine construction (claims, ER, truth) → entity revisions,
which are then exposed as (a) entity pages fed into the web index, (b/c) render-on-request pages or ephemeral
listings, and the KE query engine for entity and fact queries.

Feedback loops: query and job demand → crawl priority (C2). Evaluation → release gates (K1). Verified job
outputs → knowledge cache (HD-8). Removal requests → every derived artifact and index (E5).

### 3.4 Proposed system invariants (refined into `INV-*` by B3)

- **INV-1 Immutable observations.** An accepted observation (fetch or vendor row) has a durable payload reference
  and enough metadata to interpret its source version. Later processing never mutates it.
- **INV-2 Versioned derivation.** Every derived artifact is keyed by *(input identities, transformation version)*.
  Re-running the same derivation creates no second logical effect.
- **INV-3 Explicit publication.** Readers see derived state only through a published release/revision. An object
  that exists physically before its manifest commit is not logically visible.
- **INV-4 Removal dominates.** A current removal or suppression policy applies to every read path, including
  pinned or historical reads, and propagates to every derived artifact.
- **INV-5 Attribution.** Every returned field or claim can be traced to observations, transformations and decisions.
- **INV-6 Budget ownership.** Every unit of expensive work (render, LLM call, research step) is charged to a
  durable owner (job, tenant, crawl class) that can stop it.
- **INV-7 Distinct clocks.** Publication time, observation time, acceptance time, derivation commit and index
  publication are distinct timestamps. Freshness claims name their clock.

### 3.5 Scale envelope (planning inputs; re-derived in B2)

All values are **hypothetical design inputs** unless marked as an Exa statement, which is role-description
evidence (E3) and not telemetry. Units stay explicit (the imported corpus's measurement discipline).

| Quantity (separate populations, REQ-A7-05) | v0 (reference build) | Design point (Q-23: Exa scale) | Evidence / notes |
|---|---|---|---|
| Served pages (hot, value-tiered) | 10⁶–10⁷ | **10¹¹** | Exa ~100B in index (CL-008, E1) |
| Tracked URLs (frontier) | 10⁷ | **10¹²–10¹³** | Exa "2T" tracked (Oct 2026, 01_A7 F22) |
| Crawl history (immutable rows) | 10⁷ | **10¹²** | Exa ~700B rows (CL-007) |
| Pages processed / day | 10⁵ | **10⁹–10¹⁰** | Pipeline target "10 billion pages a day" (E1); KE input "100k docs/s" ≈ 8.6B/day (E3) |
| Knowledge claims | 10⁶ | **10¹¹–10¹²** | "hundreds of billions of evidence-backed claims" (E3) |
| Search QPS | 1–10 | **10³–10⁴** sustained, with burst headroom | "thousands of queries per second" (E3, KE–Query) |
| Latency tiers (p50 / p99) | best effort | instant ≲ 0.2 s · fast ≲ 0.5 s · auto ≲ 1–2 s · deep = seconds–minutes | Tier names and targets verified in A3/B1; tiers share one served set (CL-014) |
| Freshness lanes | n/a | crawl→retrievable p50 ≲ 3–5 min · live feed→rendered < 1 min · request-time fetch per the Contents contract | CL-012, CL-010; each lane names its clock (INV-7) |
| Research / Websets jobs | 1 | 10³ concurrent → 10⁴ | Cost per accepted item varies widely with criteria difficulty |

### 3.6 HLD decision points, for operator agreement (each is a §Q row)

| HD | Decision | Recommendation | Main alternative | Why it matters downstream |
|---|---|---|---|---|
| **HD-1** | System decomposition | **Agreed:** shared substrate, separate stacks. Shared acquisition + observation layer + one table/dataflow substrate; separate web-index and Knowledge Engine stacks with their own serving engines, joined by feed contracts; four vertical view shapes (§3.6.1) | Separate KE lakehouse (rejected; kept buildable through the feed contracts); one corpus, many views (superseded) | Shapes E/F/G boundaries, lineage, removal propagation and the build ladder |
| **HD-2** | Data platform style | **Agreed:** table-centric truth (versioned columnar tables with typed derived columns); one engine for streaming appends and concurrent column backfills; queues carry pointers only; named freshness lanes | Batch-first + fresh lane (superseded); Kappa, log as truth (rejected) | Freshness cost, backfill/migration ergonomics, exactly-once effects |
| **HD-3** | Retrieval architecture | **Hybrid candidate generation** (lexical ∪ dense ∪ entity/filters) → fusion → multi-stage rerank, **routed per tier and query class** | Dense-only + rerank, or lexical-only + LLM rerank | Index set, capacity model, latency tiers, eval design |
| **HD-4** | Index engines | **Specify at the contract level** (segment model, update and publication semantics), then compare custom vs. off-the-shelf per component in X3 | Pick an engine now (e.g. Vespa / OpenSearch / Tantivy + a vector DB) | Keeps Q-7 honest. The spec needs the mechanisms either way |
| **HD-5** | Query execution | **Typed request DAG runtime:** operators with deadline propagation, cancellation, memoisation, partial results and per-node tracing | Hand-written service call chains | Makes tiers, routing, Deep/agentic loops and debuggability composable |
| **HD-6** | Knowledge model | **Observation → claim (typed, provenance, bitemporal, confidence) → entity via reversible resolution decisions → entity revision** | Directly mutable entity records (last-writer-wins) | Corrections, merges/splits, truth discovery, attribution (INV-5) |
| **HD-7** | Agentic execution | **Durable workflow runtime** (event-sourced job state, checkpoints, budget reservations) **isolated from interactive serving**, behind an LLM gateway | Long-lived request handlers / ad-hoc queues | Cancellation, budgets, cost accounting, noisy-neighbour isolation |
| **HD-8** | Agent write-back | **Extension tier (agreed):** verified job outputs (claims with evidence) may write back into the knowledge layer as a distinct, lower-trust source class. No Exa evidence either way | Jobs are read-only consumers | Creates a flywheel (Websets ↔ entities), but needs trust and abuse controls |
| **HD-9** | Models | **Agreed ⚑:** off-the-shelf embedding, reranker and LLM models only, as versioned, pluggable artifacts behind a model registry and gateway. No training and no fine-tuning | Design our own training/fine-tuning infrastructure (rejected) | Migration (E5) and evaluation (K1) still need model versioning |
| **HD-10** | Topology | **Single write/ingest-ownership region with replicated read/serving regions.** Data-residency (EU) is a serving-tier variant | Multi-master | Simplifies host-budget ownership and the publication protocol |
| **HD-11** | Fetch identities | **Separate background-crawl and user-triggered-fetch actors**, each with its own policy semantics (robots, rate, caching) but shared admission accounting | One crawler identity | Product behaviour (Contents live fetch) and compliance posture |
| **HD-12** | Served set | **Agreed:** the served set is a selected subset of the crawled set, partitioned into mutually exclusive value tiers with different serving stacks and cost/quality points; latency tiers are compute tiers over it | One uniformly served corpus | Corpus selection (D3), tier assignment, memory cost (G, K4) |

### 3.6.1 What A7 changed (revisions agreed 2026-11-29)

Research row A7 ([01_A7](research/01_A7_exa-macro-architecture.md); 22 findings; quotes spot-checked) answers
the operator's question: **does Exa keep its hot indexes separate from its knowledge stack?**

- **At the serving level, yes.** The Knowledge Engine is a greenfield system built by a separately named
  Knowledge Platform team. It has its own construction pipelines and its own multi-backend query engine (graph,
  vector, full-text, time-series, geo) with its own consistency contract: snapshot promotion, ordered live
  updates, stable pagination (CL-001, CL-003). The web index serves from value-tiered, mutually exclusive hot
  indexes plus a content cache (CL-007).
- **At acquisition, no: shared.** The Knowledge Engine consumes "a 100k docs/s web crawl" plus vendor feeds
  (CL-002).
- **The data platform is unknown, and the evidence conflicts** (CF-001). The newest first-party talk says Exa
  "consolidated everything related to storing data and processing data around Lance" (CL-005). The Knowledge
  Engine posting asks for Spark over a lakehouse format (CL-004).
- **The verticals are not (yet) Knowledge Engine views.** Each vertical has its own pipeline or store: the
  people and company pipelines with stable entity ids, a dedicated publications index, a flight graph, a places
  backend. All surface in one search surface as documents (CL-009…011, CL-015).
- **The data platform is streaming-default.** One engine streams appends and runs backfills on the same
  versioned tables. Queues carry pointers. Crawl→retrievable is ~3 min at p50 (CL-006, CL-012). No separate
  fresh/delta index is disclosed (OQ-004).
- **Served ≪ crawled:** ~100B served pages vs. ~700B historical crawls and 2T tracked URLs (CL-008, CF-005).

Revisions, **agreed by the operator 2026-11-29** (Exa-consistent system shape per Q-21; internals stay ours):

| HD | Revised proposal | Was | Exa-consistency |
|---|---|---|---|
| **HD-1** | **Shared substrate, separate stacks.** One shared acquisition plane and **observation layer** (crawl history, vendor deliveries, live-feed events, each with its own clock) and **one table/dataflow substrate**. On it run two separate stacks with their own derived tables and their own serving engines: the **web-index stack** and the **Knowledge Engine stack** (construction + its own query engine). They are joined by explicit feed contracts: documents → KE, and entity pages → web index. Verticals reach the one search surface through four **view shapes**: (a) pre-materialised entity pages in the web index; (b) render-on-request pages from live stores; (c) ephemeral listing documents from a specialised backend; (d) dedicated indexes fused at query time. Federation stays outside the corpus | "One corpus, many derived views" | Consistent with CL-001…003, 005, 009…011. On the unknown substrate (CF-001) we choose sharing on requirements: lineage, removal propagation (INV-4), the build-ladder cost. The feed contracts keep a separate-lakehouse variant buildable |
| **HD-2** | **Table-centric truth.** Versioned columnar tables are the source of truth. **One engine** runs streaming appends *and* column backfills concurrently on them. Queues carry pointers only. There are **several named freshness lanes**: crawl→retrievable (minutes), live feed→rendered (seconds), and request-time fetch (Contents). Whether serving indexes use base + delta segments is a component-internal choice (G5) | "Batch-first + bounded streaming fresh lane" | Consistent with CL-006, CL-012. "Batch-first" mis-described Exa; Kappa (log as truth) also does not fit |
| **HD-12** | **New. Value-tiered served set.** The served set is a selected subset of the crawled set, partitioned into mutually exclusive value tiers with different serving stacks and cost/quality points. Corpus selection (D3) and tier assignment are first-class. Latency tiers (instant…deep) are compute tiers over the same served set | (implicit) | Consistent with CL-007, CL-008, CL-014 |

Macro-consistency check of the other HDs against A7 (Q-21): **HD-3, HD-5** confirmed (parallel retrieval across
several indexes with joint rerank, as in REQ-A7-03). **HD-7** confirmed (the agentic products are workflows over
search that own no index). **HD-10** confirmed (the main web index is replicated into the EU, CL-013).
**HD-11** confirmed (ExaSearchBot vs. ExaUser, S-026). **HD-6** extended (stable entity ids and schema versions
already appear in the public contract, CL-015). **HD-8** has no evidence either way: it remains our proposal.
**HD-4, HD-9** are internals or already ruled. The A4 disclosure chronology re-runs this check with broader
evidence before G1.


### 3.7 Explicit non-goals for v0 (B1 confirms the scope tiers)

Training or fine-tuning any model (HD-9 ⚑: off-the-shelf only), a consumer search UI (at most a thin debug UI), ads,
a full billing system (a boundary only), human-labelling operations beyond the interfaces evals need, and anything
that requires Exa-internal knowledge (Q-5).

---

## 4. The per-subsystem section contract

### 4.1 Normative text and non-normative notes

The spec's normative reader is the **build agent**. Non-normative material is kept apart typographically, so it
never degrades the normative text:

- **Normative text** carries `REQ-<FAMILY>-<n>` ids, `MUST/SHOULD/MAY`, acceptance-criteria hooks and build-stage
  tags. `decompose-spec` tickets only this.
- **Reference product notes** (`> **Reference product** (public sources, dated; non-normative comparison, Q-5):`)
  are **explicitly non-normative**. Spec §0 tells `decompose-spec` to ignore them. They may compare against Exa's
  disclosed approach (evidence-labelled) without that becoming a requirement (Q-5).

### 4.2 Required per-subsystem section skeleton

Every subsystem section (one per major component in Parts IV–XI) follows one fixed order, which suits an
implementation spec and keeps sections comparable:

1. **Problem & product contract**: what this component owes its callers. Which surface(s) it serves.
2. **Requirements**: functional, then non-functional (latency, throughput, freshness, durability, cost), with
   `REQ` ids.
3. **Back-of-envelope**: the numbers that size it, derived from the B2 capacity model and kept dimensionally honest.
4. **Interfaces / API**: request, response, events, errors, idempotency, versioning.
5. **Data model**: records, keys, partitioning, retention, and the logical vs. physical layout.
6. **High-level design**: components and flow. One diagram (ASCII + mermaid).
7. **Deep dives (2–4)**: the mechanisms that carry the design, each with its invariant.
8. **Trade-offs & alternatives**: a table of the options considered, why chosen, and when we'd switch.
9. **Failure modes & drills**: what breaks, how it's detected, the recovery, and the invariant preserved.
10. **Evolution**: v0 → design point → 100×. What changes at each order of magnitude.
11. **Observability & evaluation**: the metrics that prove it works and catch regressions.
12. **Acceptance criteria & build stage**: ACs per REQ, ladder stage, production-hardening hooks (Q-2).
13. **Reference product** note (non-normative): how Exa appears to do it (evidence-labelled, dated; Q-5, Q-14).

### 4.3 *(omitted from the public edition)*

### 4.4 How the skeleton shapes the research itself

Every research/design note must answer its row the way the skeleton demands: start from requirements, quantify,
name the alternatives, and state the failure mode. Notes end with the standard `## Open questions` and
`## Spec requirements emitted` sections (see `research/CONVENTIONS.md`).

---

## 5. Evidence discipline and corpus reuse

### 5.1 Evidence classes (adopted from the imported corpus's methodology, extended)

| Class | Meaning | May support |
|---|---|---|
| **E1** First-party engineering disclosure (Exa post, talk, repo) | What Exa says it built, scoped to component + date | **System shape** (stack boundaries, data-flow topology, product → stack mapping) under Q-21; reference-product notes ("how Exa appears to do it"); alternatives. **Not** a default for component internals (Q-5) |
| **E2** Official docs / API reference | Public behavioural contract | **Product contracts (B1).** The clone target |
| **E3** Official role description (public posting, dated) | Responsibilities, intended or greenfield work | Scale *ranges* |
| **E4** Upstream technology docs / peer-reviewed papers | That technology's guarantees and mechanisms | Mechanism design, trade-offs |
| **E5** Our analysis / calculation / proposal (incl. the prior corpus's reference design) | Design reasoning | Design, labelled PROPOSED |
| **E6** Secondary anecdotes (forums, third-party summaries) | Weak signal | Context only, labelled as such |

Spec labels on mechanisms: **DOCUMENTED** (E2 contract) · **DISCLOSED** (E1, dated) · **INFERRED** ·
**PROPOSED** (ours). Performance numbers from E1/E6 are never load-bearing for a design commitment without an
E4 mechanism argument.

### 5.2 Source streams (each design decision triangulates ≥ 2)

1. **Exa first-party:** docs/API reference, blog (50 dated posts, catalogued from the prior corpus), talks,
   public SDK and benchmark repos, public role postings.
2. **IR / systems literature:** e.g. inverted-index compression and dynamic pruning, BM25F, learned sparse
   retrieval, dense bi-encoders and late interaction, ANN (graph / IVF / SSD-resident), quantization, Matryoshka
   representations, rank fusion, learning-to-rank; crawler literature on freshness, politeness and scale; entity
   resolution and truth discovery / source trust.
3. **OSS implementations:** crawlers, index engines, vector indexes, table formats, dataflow and workflow engines,
   read via the vertical-slice method (trace one concern through the code).
4. **Production write-ups and comparable products:** other search engines' and search-API vendors' engineering
   posts and public contracts, used to separate table stakes from Exa-specific behaviour.

### 5.3 Reuse of the prior research corpus (Q-3 import + re-verify; Q-37)

- A prior private research corpus (deep-research evidence ledgers on Exa's crawl, data and query systems, a prior
  reference design and a blog catalog) was consulted. **A1** recorded its provenance; **A2** distilled its claims into
  the claims register; **A6** harvested its design mechanisms into the design-inputs register; **A4** re-verified
  the load-bearing claims against primary sources.
- The raw corpus is **not redistributed**: it was removed from the repository and its history (Q-37). Only the
  distilled, re-verified content in our own notes and registers remains.
- **Status of imported claims:** `LEAD` until a row re-verifies them. **A2** triages them into load-bearing vs.
  background and assigns re-verification to the owning rows. A claim may enter the spec only as `VERIFIED`
  (re-fetched in this program) or as an explicitly labelled `UNVERIFIED` risk.

### 5.4 The research memory: hierarchical, all-domain, persisted

The repo persists **all** distilled knowledge the program produces, not only what we learn about Exa. That
includes the state of the art in crawling, IR, ANN, data platforms, entity resolution, truth discovery,
agentic systems and evaluation; our design reasoning and decisions; and the program's own process lessons.
Knowledge is distilled **upward**, one layer at a time:

```
L4  SPEC            docs/exa-clone-spec.md (+ docs/spec_src/)        written from L3 + L2; cites L1 and ADRs
L3  SYSTEM          docs/synthesis/Y13_system-synthesis.md           whole-system model: HLD v1 → v2, invariants, contract map
L2  STREAM          docs/synthesis/Y<n>_<stream>.md                  one per stream: state of the art · Exa's position ·
                                                                     our position · numbers · failures
L1  ROW             docs/research/NN_<row>_<slug>.md                 one per ledger row: findings / decisions, REQ ids,
                    docs/design/NN_<row>_<slug>.md                   register deltas
L0  SOURCES         docs/research/registers/sources.md (S-ids)       every source any row read, in any domain
                    (prior private corpus)                           distilled into registers; not redistributed (Q-37)
──────────────────────────────────────────────────────────────────────────────────────────────────────────────
REGISTERS (living)  docs/research/registers/                         claims · glossary · invariants · contracts · conflicts ·
                                                                     open-questions · risks · design-inputs · scope
DECISIONS           ledger §Q (operator rulings, verbatim) · docs/adr/ADR-NNN-*.md (design decisions; append-only)
PROCESS MEMORY      ledger change log · docs/research/_meta/briefs/ (exact worker prompts) · _meta/SPOTCHECKS.md ·
                    _meta/LESSONS.md · _meta/GAP_ANALYSIS.md (at review)
```

Rules:

1. **Upward-only distillation.** Each layer is written from the layer *below it*, never from a session's
   context. Each layer cites the layer below. **A higher layer introduces no new facts.** A new fact needs an
   L1 note first.
2. **All-domain.** Each L2 stream synthesis opens with the *state of the art* for its domain, independent of Exa
   (mechanisms, the options and their trade-offs, canonical numbers, classic failure modes). It then adds Exa's
   position (evidence-labelled, dated) and ours (decisions → ADRs). This is reusable domain knowledge first, and
   spec input second.
3. **One writer.** Row workers write only their L1 note, which ends with a structured `## Register deltas`
   section (CONVENTIONS). At each wave close, the coordinator folds those deltas into the registers.
   Registers are never edited by workers.
4. **Stable ids everywhere:** `S-###` sources, `CL-###` claims, `INV-n` invariants, `CT-###` contracts,
   `CF-###` conflicts, `OQ-###` open questions, `RK-###` risks, `DI-###` design inputs, `REQ-<ROW>-<n>`
   requirements, `ADR-NNN` decisions.
   Cross-references use ids, not prose.
5. **Modes.** L1 notes are frozen when their row is `done` (correction by a superseding note). L2/L3 are living
   until their stream/gate closes, then frozen. Registers are living with append-mostly rows. ADRs are append-only.
   Briefs are frozen at dispatch.
6. **Indexes.** `docs/research/README.md` (every note, its rows, finding/REQ counts), `docs/synthesis/README.md`
   (every synthesis and its inputs) and `docs/README.md` (the docs map with modes) are kept current at each
   wave close.

---

## 6. Streams, waves and dependencies

### 6.1 Streams (rows in the ledger)

| Stream | Scope | Rows | Feeds spec Part |
|---|---|---|---|
| **M** Meta-plan | This document, the operator review, repo bootstrap | 4 | — |
| **A** Ground truth & imported corpus | Import, claim triage, product-surface inventory, disclosure chronology, public role postings, prior-design harvest, macro-architecture probe (A7) | 7 | I, F-appendix |
| **B** Contracts, requirements & capacity | Product contracts + fidelity, capacity model, consistency/freshness model, query taxonomy | 4 | I, II, III |
| **C** Acquisition | Discovery/frontier, scheduling/refresh, politeness/policy, fetch fleet, rendering, on-demand fetch | 6 | IV |
| **D** Document processing | Extraction, metadata/classification, quality/spam/dedup/corpus selection | 3 | V |
| **E** Data platform & incremental compute | Storage, derived-column DAG, batch/GPU compute, change propagation, backfill/migration/removal | 5 | VI |
| **F** Knowledge Engine | Representation, claim extraction + vendor ingest, ER, truth discovery, knowledge query planning, knowledge eval | 6 | VII |
| **G** Indexing | Lexical, embeddings, vector ANN, filters/specialised indexes, build/shard/tier/publish | 5 | VIII |
| **H** Retrieval & serving | Query understanding/routing, request runtime + latency, fusion, ranking, passages/highlights/context | 5 | IX |
| **I** Agentic products | Answer, research agent, Websets + Monitors, durable job runtime + LLM gateway, code context | 5 | X |
| **J** Platform shell (thin ⚑) | Gateway/auth/quotas/metering/billing boundary; SDK/MCP/tenancy/ZDR/residency | 2 | XI |
| **K** Cross-cutting | Evaluation science, observability + reliability, security/legal/compliance, cost model | 4 | XII |
| **L** *(omitted from the public edition)* | — | 4 | — |
| **X** Convergence | End-to-end walkthroughs, contract reconciliation, stack/build-vs-buy, build ladder + repo/testing | 4 | XIII–XV |
| **Y** Synthesized memory | L2 stream syntheses (Y1–Y11; Y12 *(omitted from the public edition)*) and the L3 system synthesis (Y13), per §5.4 | 13 | all (via O2) |
| **Z** *(omitted from the public edition)* | — | 9 | — |
| **O** Synthesis & review | Outline, synthesis, adversarial review, delta, ratify (O3 and O5 *(omitted from the public edition)*) | 7 | all |

**60 research/design rows** (A–X), **13 synthesized-memory rows** (Y) and 12 process rows (M, O). This is above the medium baseline because Q-4 put four
surfaces at full depth and the L stream (omitted from the public edition) adds four rows. Candidate trims, if you
want ~50: fold D3 into D2, I5 into I1, J2 into J1, K2 into K1/K4. Rows are sized so each fits one fresh context
with headroom.

### 6.2 Waves and gates (revised for speed, Q-26)

Each wave runs as a **dependency-scheduled Workflow**. Every row starts as soon as the rows it depends on have
landed: no barriers between sub-waves. A Workflow runs up to 10 agents at a time (the 12-core machine's cap).
Each finished note passes an in-line spot-check agent. Stream syntheses (Y) start as soon as their inputs land.

```
now ─ W0a ─┬─ A2 A6 A8 ───────────────────┬─ Y1
           └─ B1 B4 ── B2 B3 ── Y2 ───────┴─▶ G1 (you)
G1 ─▶ W2 as two concurrent DAG Workflows:   α = C, D, E, J   │   β = F, G, H, I
      (hard deps inside each; soft across) → Y3–Y10 as each stream completes
   ─▶ W3: K1–K4 → Y11
   ─▶ W4: X1 (5 walkthroughs in parallel) → X2 → (X3 ∥ X4) → Y13 → G2 (non-blocking)
   ─▶ W5: O1 → O2 Parts → first full draft → O4 → G3 (you) → O6 → G4 (you)

   (L-, Z-, O3, O5 and Y12 units are omitted from the public edition.)
```

Dependency rules: the ground truth (A) precedes the contracts (B), and B precedes the plane design.
Within planes: storage before dataflow (E1→E2), representation before ER and truth (F1→F3/F4), embeddings before
ANN (G2→G3), runtime before fusion and ranking (H2→H3/H4), and the durable runtime before the products that use
it (I4 is scheduled early in 2d). Cross-cutting rows read every plane note. X1 walks the composed system; X3
(stack) runs only after the interface contracts stabilise (Q-7).

---

## 7. Target skeleton of `docs/exa-clone-spec.md` (refined and ratified at O1)

| Part | Content | From |
|---|---|---|
| 0 | How to use: normative vs. non-normative notes, REQ-id convention, evidence labels, how `decompose-spec` treats reference-product notes | O1 |
| I | Charter: thesis, customers, product surfaces & contracts, goals/non-goals, scope tiers | A3, B1 |
| II | Requirements & capacity model (scenarios v0 / 10⁹ / 10¹¹) | B2, B4 |
| III | Architecture overview: planes, paths, ownership, invariants (`INV-*`), consistency & freshness model, contracts map | B3, X2 |
| IV | Acquisition | C |
| V | Document processing | D |
| VI | Data platform & incremental computation | E |
| VII | Knowledge Engine | F |
| VIII | Indexing | G |
| IX | Retrieval, ranking & serving | H |
| X | Agentic products: Answer, Research/Agent, Websets, Monitors, code context | I |
| XI | Platform shell (thin) | J |
| XII | Cross-cutting: evaluation, observability, reliability, security & compliance, cost | K |
| XIII | End-to-end walkthroughs & failure drills | X1 |
| XIV | Technology selection & build-vs-buy | X3 |
| XV | Build ladder, repo layout, testing strategy (the decompose-spec handle) | X4 |
| XVI | *(omitted from the public edition)* | — |
| App. | A REQ index · B decision register (§Q + ADRs) · C research index · D glossary · E review dispositions · F Exa disclosure crosswalk (evidence-labelled) · G OUTLINE_TRACE superset proof · H capacity worksheet | O-rows |

Format: given the expected size, which comparable specs put at 0.6–1 MB, the spec is authored as `docs/spec_src/`
sections assembled into `docs/exa-clone-spec.md` by a build script (build-memory "generated spec" mode). §Q Q-16
asks you to confirm.

---

## 8. Gates

| Gate | When | Passes when | Operator action |
|---|---|---|---|
| **G0** | Now (M3) | This meta-plan + ledger approved. HD-1…HD-11 agreed or amended. Open §Q items answered or deferred | Review in Zed, answer §Q |
| **G1** | After W1 | Product contracts (B1), capacity model (B2), consistency model (B3) and query taxonomy (B4) accepted. HLD v1 frozen as the frame for W2 | Review HLD v1 |
| **G2** | After W4 (**non-blocking**, Q-26) | Composed walkthroughs (X1) clean. Contracts reconciled (X2). **Stack decision ratified (X3, Q-7)**. Build ladder accepted (X4). Drafting proceeds on the coordinator's X3 recommendation; overruling re-drafts only Parts XIV–XV | Rule on the stack and the ladder (asynchronously) |
| **G3** | After O4/O5 | Adversarial review (O4) dispositioned (Appendix E); O5 *(omitted from the public edition)* | Review the dispositions |
| **G4** | O7 | **Decompose-readiness:** every in-scope item specified or explicitly deferred (ADR); every subsystem has contract + data model + ACs + build stage + hardening hooks; ladder is a valid DAG; every load-bearing decision has an ADR; reference-product notes cleanly non-normative | Ratify → `canonical`; `decomposition-prompt.md` written |

No gate is forced. A failing criterion loops back to the owning row.

---

## 9. Execution model

- **Driver:** `synthesize-spec`, which orients from the ledger: plan → run (one row per fresh context) →
  synthesize → review → ratify. The ledger is valid input to `drive-build.sh --skill synthesize-spec`.
- **Workers:** fresh-context (non-fork) subagents, one per row, each writing exactly one note
  `docs/research/NN_<row>_<slug>.md` or `docs/design/NN_<row>_<slug>.md` in the CONVENTIONS format.
  Read-only fan-out *inside* a row is allowed. Writes are single-threaded.
- **Coordinator:** the one session that writes `CURRENT STATE`, the change log, §Q, row statuses and the
  registers, and runs `check-build-memory.sh --planning docs/research-ledger.md` before and after each wave.
- **Dispatch:** each worker's exact prompt is saved to `docs/research/_meta/briefs/<row>.md` before dispatch.
- **Wave close (every sub-wave):** (1) spot-check ≥ 2 load-bearing citations per note by re-fetching them
  (`_meta/SPOTCHECKS.md`); (2) fold every note's register deltas into the registers; (3) dispatch the L2 stream
  synthesis (Y-row) for every stream that closed, in a fresh context that reads its notes and registers, not its
  sources; (4) refresh the indexes; (5) append process lessons to `_meta/LESSONS.md`; (6) post a short digest to
  the operator (Q-19); (7) V14 check, commit, push.
- **Fan-out (Q-11):** each sub-wave runs as one Workflow, with ~6–8 parallel fresh-context workers followed by
  the wave-close step. The operator opts in to each sub-wave's Workflow explicitly.
- **Effort (Q-24):** **xhigh** for the 23 ripple-heavy units (B1 B2 B3 · E2 E4 E5 · F1 F3 F4 F5 · G3 G5 · H2 ·
  I4 · X1–X4 · Y2 · Y13 · O1 · O4 · O5). **high** for the other research rows and stream syntheses. **medium** for
  A1, J1, J2. The coordinator runs at xhigh. A weak note may be re-run one tier up.
- **Commits:** a commit per closed wave, pushed to `SteveVitali/exa-clone` (then private).
- **Operator touchpoints:** every gate, every `blocked-on-operator` row, and any row that wants to reopen an HD.

---

## 10. Program risks

| Risk | Mitigation |
|---|---|
| **Boiling the ocean** (four surfaces at full depth × 10¹¹ scale) | Scope tiers (B1), design-first with hardening hooks (Q-2), thin platform shell ⚑, adaptive row trimming (Q-8) |
| **Laundering imported claims into facts** | `LEAD` status until re-verified (A2); "nothing cited that was not read"; E-class labels in the spec |
| **Cloning internals by accident** (violating Q-5), **or diverging from Exa's shape** (violating Q-21), or claiming knowledge of Exa internals | Macro-shape decisions cite E1 evidence and a confidence; internal mechanisms are justified from requirements; Exa-specific internals live in reference-product notes and appendix F |
| **Reference-product notes leaking into tickets** | Typographic separation; spec §0 instruction; G4 criterion |
| **Cross-plane contract drift** (e.g. publication semantics differ between G5, F5, E2) | B3 invariants first; X2 reconciliation; one schema/contract register |
| **Stack decision made implicitly by research notes** | Q-7 ruling; notes stay language-neutral; X3 owns the choice |
| **Ledger bloat / stale state** (seen in a prior program) | `CURRENT STATE` holds values only; narrative belongs here or in notes; V14 freshness check each wave |

---

## 11. Lessons taken from prior programs

Programs A–F are the operator's earlier spec programs.

| Program | Lesson adopted |
|---|---|
| A | Founding prompt captured verbatim; a questions round *before* the long run; Zed review every turn; §Q answers become binding inputs that open new rows |
| B | First-principles restatement of the brief; a scope catalogue with novelty markers; evidence classes (mechanism vs. performance); a hard readiness gate; HD-style stances "to be validated, not assumed"; **living registers** (sources, ontology, conflicts, open questions, risks, scope) fed by worker sidecars and folded at **per-phase synthesis memos** |
| C | The finding format (claim · status · evidence · retrieved · implication · outline delta); OUTLINE_TRACE superset proof; dedicated gap-analysis and spot-check passes; a **research index** README with per-note finding/REQ counts |
| D / E | The split between narrative meta-plan and machine-drivable ledger. **Counter-lesson:** keep `CURRENT STATE` values-only; program D's ledger grew to ~0.5 MB of session narrative |
| F | Large specs built from `spec_src/` sections; an explicit readiness report |

---

## Change log

- 2026-11-29 — v0 drafted from the brief, the operator's first eight rulings (Q-1…Q-8), and a survey of the prior research
  corpus, the agent-skills pipeline and prior programs. HLD v0 and HD-1…HD-11 proposed for agreement at G0.
- 2026-11-29 — Operator rulings Q-10, Q-12, Q-13, Q-14 and HD-9 folded into §1, §3.6 and §3.7. HD-1/HD-2 now
  hinge on research row A7 (Q-21).
- 2026-11-29 — Q-21 resolved: Q-5 amended to macro-faithful / product-faithful / internals-first-principles
  (§1, §2.3, §3.6 preamble, §5.1, §10). Q-12 cap set to $10.
- 2026-11-29 — Operator direction: persist *all* distilled research, design and synthesis knowledge
  hierarchically, not only Exa facts. Added §5.4 (L0–L4 memory hierarchy, registers, decisions, process memory),
  stream Y (13 synthesis rows), and the wave-close protocol in §9. Memory scaffold created (ledger M5).
- 2026-11-29 — A7 done and spot-checked. Added §3.6.1: revised HD-1 (shared substrate, separate stacks, four
  view shapes), revised HD-2 (table-centric truth, one streaming-and-backfill engine, named freshness lanes),
  new HD-12 (value-tiered served set), the macro-consistency check of the other HDs, and the post-A7 diagram.
  §3.5 population correction; Q-22 and Q-23 opened.
- 2026-11-29 — G0 rulings after A7: HD-1 (shared substrate), HD-2 and HD-12 adopted; Q-22 target state; Q-23
  Exa scale. The post-A7 diagram became §3.2 (v0.1). §3.5 rebuilt with separate populations at Exa scale. §3.3
  gained the entity path.
- 2026-11-29 — All HDs and every §Q row ruled (Q-1…Q-24). Execution model and effort tiers written into §9. G0
  awaits the operator's go.
- 2026-11-29 — Q-26 (Fast) adopted. §6.2 now uses dependency-scheduled Workflows (two concurrent for W2); G2 is
  non-blocking; row A8 (exa-labs GitHub audit) added. Q-27 and stream Z: *(omitted from the public edition)*.
- 2026-11-29 — Q-28: *(omitted from the public edition)*.
- 2026-11-29 — Sub-wave 0a folded into the plan: §3.1.1 (A3 contract corrections) and §3.2.1 (A4 shape
  extensions: model-serving plane, evaluation plane, Snapshot→history, demand→corpus).
- 2026-12-01 — Public edition: §1 and §5.4 trimmed of omitted material; the Q-12 summary notes that no probe
  result is published (Q-51).
