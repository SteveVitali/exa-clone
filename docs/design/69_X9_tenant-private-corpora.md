# 69_X9 — Tenant-private corpora (SC-031) at full design depth, and the OpenAI-compatible façades (SC-034)

**Stream:** X (O6, wave W6, round 2)
**Ledger rows covered:** X9
**Researched:** 2026-11-30
**Author:** X9 row worker (Claude Opus 5.5)
**Depends on notes:** `51_J2` (D3, D6, §5.6–§5.7, F11), `11_B1` (§1.1, §1.2, D2, D3, §4.4, §4.14), `04_A4` F10, `03_A3` F23, F32, F35, `14_B3` (D7, D11), `29_F1` D10, `31_F3` (tenancy rule), `33_F5` §4.1, `38_G4` (tenant-scope rows), `41_H2` (isolation layers), `42_H3` (D1, D2, D4), `43_H4` (D3, D6), `28_E5` (closure, crypto-shredding row), `26_E3` (cache salting), `30_F2` (C3 row), `20_C6` / REQ-C6-03, `18_C4` OQ 8, `45_I4` (CT-I4-6, REQ-I4-20, REQ-I4-24); `Y13` §6.2 and §7; ADR-016, ADR-033, ADR-034, ADR-041, ADR-042, ADR-045, ADR-049, ADR-059, ADR-064, ADR-076; the spec's §I.6.4, §I.6.13, §I.6.14, §I.8, §III.5, §III.6, §III.7.1, §III.10, §III.15, §XI.2, §XV.1; Appendix E rows O4-decomposability-8 and O5-end-to-end-6; worksheet v3 (`docs/design/capacity/capacity_output.md`, `assumptions.csv`)
**Confidence overall:** medium-high. The design reuses mechanisms the spec already specifies (read sets, fenced publication, rank fusion, crypto-shredding, the sink registry), so its shape is low-risk. The tenant populations behind the capacity figures are hypotheticals (no source states them), and two calls (ZDR × corpora, and which public removal bases reach a tenant's uploads) rest on product-policy readings returned as q-candidates.

## Verdict

SC-031 gets a full subsystem design here, and SC-034 gets its two thin conformance requirements. This closes O4-decomposability-8 and O5-end-to-end-6. Q-33 and Q-45(f) apply.

1. **The contract is an `extended` C3 surface.** The reference says it indexes "select private data sources" and, on Enterprise plans, "proprietary, private, or domain-specific sources alongside the public web". It documents no API for it (F1, F2).
   - We add a brand-neutral resource: `/corpora` and its documents, with push intake, batch ingest jobs and a one-shot public-URL fetch.
   - Search, Contents, Answer, Agent, Websets and Monitors gain a corpus selector. It is the `corpora` field in the `extended` profile, plus a per-key `defaultCorpora` set that lets unmodified `compat` clients, MCP and the façades read private documents with no wire change.
2. **Placement is silo segments on a pooled serving tier (D2).** Each corpus is its own segment set, published by its own fenced manifest on a **corpus serving pool**. That pool runs the public shard engine and formats on separate nodes. Above a size threshold a corpus gets dedicated nodes.
   - **Rejected:** filtered shared shards and an engine per tenant.
   - The bytes cost about the same either way (4 copies against 5). The decision turns on four things: public statistics would absorb tenant term frequencies, crypto-shredding would be impossible, a missed filter would leak across tenants, and public releases would couple to tenant freshness.
3. **The read set gains `TC = {corpus_id → version}` (D3).**
   - Fusion is by rank (D4). Each corpus is a separate RRF input with reserved slots inside the existing rerank window, and the cross-encoders score the union. No raw score is ever compared across scopes.
   - Lexical statistics are corpus-local and smoothed toward the public prior. Information flows one way only: public statistics may inform a tenant's scoring, and tenant statistics never inform public scoring.
4. **Isolation is a registry, a key and a canary (D5).**
   - Every store, cache, statistic, feed and model call that could receive tenant-derived data is in a **leak-channel registry** with a scope rule.
   - Corpus content carries a new content class, `tenant_corpus`, that only corpus stores accept.
   - Each corpus has a DEK under the team key (CMEK optional).
   - A continuous **cross-tenant canary audit** gates every release.
5. **Deletion has two paths (D7).**
   - **Per-document deletes** use a tenant-local tombstone log. It is enforced at read time on every path and is never pinnable. Target p99 ≤ 30 s; fail closed at 5 min of tombstone staleness.
   - **Corpus and team deletes** go through CT-071 with a new additive scope `tenant_corpus` and the existing `tenant_delete` basis, then crypto-shred within 24 h.
6. **The Knowledge Engine (D6).** Private documents feed KE only on opt-in, into tenant partitions. Reads see public ∪ own scope. Tenant data never touches shared statements, memberships, ids, truth or entity pages, and HD-8 write-back never carries private evidence into shared KE.
7. **Cost at the design point.** The hypothetical population is 1,000 corpora and 1.87×10⁹ documents, 1.9% of the public served set.
   - Corpus index RAM is ≈ 18.7 TB across 4 copies (8% of the public 232 TB).
   - Infrastructure is ≈ $0.2M/month at list, about 1.7% of v3 infrastructure.
   - The price class is storage-dominated: per indexed document-month by index profile, per ingested token, and per KE-extracted document. Searches over corpora bill as ordinary searches.
8. **Build stage: S7 (C3).** SC-031 needs a new tenancy boundary (tier rule 3). Its second-region clause needs S5. SC-031's dependency on the withdrawn SC-025 is replaced by SC-006, SC-008 and SC-019.
9. **SC-034 gets one requirement per façade (D12),** each with a per-endpoint conformance acceptance run with the official OpenAI SDKs (REQ-X9-28, REQ-X9-29). Each says which fields map, which are accepted but ignored (disclosed in a header) and which are refused (400 naming the field).
10. **ADR-077** (Proposed) records D1–D13. It amends ADR-016, ADR-033, ADR-034, ADR-041, ADR-042, ADR-045, ADR-049, ADR-059 and ADR-064, each by an appended `Amended by` line. 30 REQs are emitted: REQ-X9-01…REQ-X9-30.

---

## 0. Findings (evidence read for this row)

All Exa facts below are reference-product and crosswalk material (Q-5, Q-14). The design that follows is first-principles (E5) on the program's own notes and the E4 sources.

### F1 — The reference's data page: "select private data sources", and no tenant upload API on that page

**Claim:** The reference's data-overview page says it "searches the public web and select private data sources, with coverage refreshed continuously". The page describes no API for a customer to push or upload documents, and nothing about isolation or who can search such data.
**Status:** VERIFIED (dated re-check of `04_A4` F10's E2 half)
**Evidence class:** E2 docs/API
**Evidence:** https://exa.ai/docs/search/data/overview.md (no date on the page).
**Retrieved:** 2026-11-30, between 21:23:53Z and 21:30:09Z
**Implication for the spec:** No reference wire contract exists for tenant corpora. Our surface is `extended` (`11_B1` §1.1), brand-neutral, and never changes a `compat` default (INV-18). The absence of an upload API on this page is "unknown", not "absent".
**Outline delta:** CONFIRMS `04_A4` F10; EXTENDS SC-031 (the contract is ours to define).

### F2 — The reference's Enterprise page: private sources "alongside the public web", and a federation pattern for internal text

**Claim:** The page "What is enterprise search and where does a web search API help?" (Nov 24, 2026) says: "On Enterprise plans, we can also index proprietary, private, or domain-specific sources alongside the public web." It also advises: "Send only the query in the web call, never internal document text." And: "Enterprise plans add Zero Data Retention and HIPAA compliance."
**Status:** VERIFIED (re-fetch of `04_A4` F10's E1 half, LEAD C64 lineage)
**Evidence class:** E1 disclosure (first-party marketing; medium weight)
**Evidence:** https://exa.ai/blog/what-is-enterprise-search
**Retrieved:** 2026-11-30, between 21:23:53Z and 21:30:09Z
**Implication for the spec:**
- Two product patterns coexist, and SC-031 designs the first:
  - the provider indexes a tenant's sources beside the web;
  - federation, where the customer keeps internal text and sends only queries.
- Federation stays reachable through Connect (C2), and is a recorded alternative (§1.8).
- ZDR and the HIPAA-like profile coexist with Enterprise features, which D8 must reconcile.
**Outline delta:** CONFIRMS Q-33's premise; EXTENDS §I.6.13 (compliance profiles × corpora).

### F3 — The reference's OpenAI-compatibility page: two endpoints, two models, documented modes and refusals

**Claim:**
- `/chat/completions`, with `model: "exa"`, maps to `/answer`. Requests take `messages` (system and user roles), `stream` and `text` (top level, or via the SDK's `extra_body`). `store` appears in a JS example. Responses read `choices[0].message.content` and `choices[0].message.citations`, and streaming reads `choices[0].delta.content`. The page says nothing about citations while streaming.
- `/responses`, with `model: "exa-agent"`, maps to the Agent API. Requests take `input`, `reasoning.effort` (`minimal`, `low`, `medium`, `high`, `xhigh`, `auto`, `ultra`), `stream`, `background` and `previous_response_id`.
  - Three modes: synchronous, streaming and background. Background mode returns `in_progress` and is polled with `GET /responses/{id}`; a run is cancelled with `POST /responses/{id}/cancel`.
  - Synchronous `high`, `xhigh` and `ultra` runs return `400`.
  - There is "no `budget` field".
  - The SSE events carry a monotonic `sequence_number`, the stream ends with `response.completed` and has no `[DONE]`, and `: keep-alive` comments may appear.
  - Ids look like `resp_agent_run_…`.
- Authentication is `Authorization: Bearer`, and the base URL is the API host. No other model names appear. Tools, `temperature`, `max_tokens`, `n` and `response_format` are not mentioned. The page is undated.

**Status:** VERIFIED (re-fetch of `03_A3` F32, which it extends)
**Evidence class:** E2 docs/API
**Evidence:** https://exa.ai/docs/integrations/openai-sdk.md (two reads).
**Retrieved:** 2026-11-30T21:23:53Z (stamp taken at the first read)
**Implication for the spec:** These are the `compat` facts for D12 and REQ-X9-28/-29. Where the page is silent (citations while streaming, the error envelope, sampling fields, `response_format`), our behaviour is a declared choice that ADR-076 item 7's parity rule may later move into `compat` after a dated probe.
**Outline delta:** EXTENDS `03_A3` F32 (Bearer auth, the `text` pass-through, poll and cancel paths, keep-alives); CONFIRMS §I.6.14.

### F4 — OpenAI's Chat Completions reference: request parameters, the response object, the chunk object and stream termination

**Claim:**
- **Request parameters:** `messages`, `model`, `audio`, `frequency_penalty`, `function_call`, `functions`, `logit_bias`, `logprobs`, `max_completion_tokens`, `max_tokens`, `metadata`, `modalities`, `moderation`, `n`, `parallel_tool_calls`, `prediction`, `presence_penalty`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `reasoning_effort`, `response_format`, `safety_identifier`, `seed`, `service_tier`, `stop`, `store`, `stream`, `stream_options`, `temperature`, `tool_choice`, `tools`, `top_logprobs`, `top_p`, `user`, `verbosity` and `web_search_options`.
- **The response** is `object: "chat.completion"` with `id`, `choices[{finish_reason, index, logprobs, message}]`, `created`, `model` and `usage{prompt_tokens, completion_tokens, total_tokens}`.
- **A chunk** is `object: "chat.completion.chunk"` with `choices[{index, delta, logprobs, finish_reason}]`. With `stream_options.include_usage`, a final chunk carries `usage` and an empty `choices`.
- **The stream** ends with a chunk whose `finish_reason` is set, then `data: [DONE]`.

**Status:** VERIFIED (first 100,000 characters of the page read; the streaming-event schema was truncated there)
**Evidence class:** E4 upstream docs
**Evidence:** https://developers.openai.com/api/reference/resources/chat (redirected from `platform.openai.com/docs/api-reference/chat/create`).
**Retrieved:** 2026-11-30, between 21:23:53Z and 21:30:09Z
**Implication for the spec:** D12's map, ignore and refuse lists for `/chat/completions` are drawn from this list.
**Outline delta:** EXTENDS SC-034 (the per-field conformance basis).

### F5 — OpenAI's Responses reference: create parameters (partial read) and cancel semantics

**Claim:**
- **Create parameters read:** `access_programs`, `background`, `background_options`, `context_management`, `conversation`, `image`, `include`, `input`, `instructions`, `max_output_tokens`, `max_tool_calls`, `metadata`, `model`, `moderation`, `parallel_tool_calls`, `previous_response_id`, `prompt`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `reasoning`, `safety_identifier`, `service_tier`, `store`, `stream`, `stream_options`, `temperature`, `text`, `tool_choice` and `tools`.
- **Cancel:** `POST /responses/{response_id}/cancel` returns a Response, and only `background: true` responses can be cancelled.
- **Error fields** include `code`, `message`, `param` and `type`.

**Status:** PARTIALLY VERIFIED. Characters 0–200,000 of the 561,102-character create page and 0–100,000 of the resource page were read. `top_p`, `truncation`, `user`, the status enum and the streaming event names were not reached.
**Evidence class:** E4 upstream docs
**Evidence:** https://developers.openai.com/api/reference/resources/responses/methods/create (two reads with offsets); https://developers.openai.com/api/reference/resources/responses
**Retrieved:** 2026-11-30, between 21:23:53Z and 21:30:09Z
**Implication for the spec:** D12's `/responses` lists. Fields not read (`top_p`, `truncation`, `user`) are handled by the façade's default rule (unknown → refuse naming the field) until read.
**Outline delta:** EXTENDS SC-034.

### F6 — Vector-store multitenancy practice: shared partitions for many small tenants, dedicated shards for few large ones, and per-tenant shards make deletes cheap

**Claim:**
- **Qdrant:**
  - "Creating a separate collection for each tenant is rarely the most efficient approach." "Only create multiple collections when you have a limited number of tenants that need strict isolation." "Each collection carries its own resource overhead".
  - Payload partitioning "is efficient for a large number of small, similarly-sized tenants".
  - Tiered multitenancy moves tenants "from the shared fallback shard to their own dedicated shard when they grow large enough", with "Don't create more than a thousand dedicated shards per cluster".
- **Weaviate:**
  - "Each shard holds data for a single tenant". "Deleting a tenant deletes the associated shard", so "deletes are fast and do not affect other tenants".
  - Tenants can be `ACTIVE`, `INACTIVE` or `OFFLOADED` to cloud storage.
  - "50,000, or more, active shards per node".

**Status:** VERIFIED
**Evidence class:** E4 vendor docs
**Evidence:** https://qdrant.tech/documentation/guides/multiple-partitions/ ("Multitenancy - Qdrant"); https://docs.weaviate.io/weaviate/concepts/data#multi-tenancy ("Data structure").
**Retrieved:** 2026-11-30, between 21:23:53Z and 21:30:09Z
**Implication for the spec:** These are the industry poles for D2's comparison. We take Weaviate's isolation unit (a segment set per tenant, so deleting a tenant drops its segments) and Qdrant's tiering (pooled placement below a threshold, dedicated above). The per-collection overhead finding is why D2 bin-packs corpora onto pooled nodes instead of giving each tenant an engine. Offloading inactive corpora is the evolution path at 100× tenants (§1.10).
**Outline delta:** EXTENDS `51_J2` D3 and §8.6 (the threshold and the pooled tier).

### F7 — Distributed lexical scoring: local per-shard frequencies are "faster but less accurate"; global ones need an extra phase

**Claim:** The search API's `search_type` "indicates how distributed term frequencies are calculated for relevance scoring":
- `query_then_fetch` scores "using local term and document frequencies for the shard … usually faster but less accurate";
- `dfs_query_then_fetch` scores "using global term and document frequencies across all shards … usually slower but more accurate".

**Status:** VERIFIED
**Evidence class:** E4 vendor docs
**Evidence:** https://www.elastic.co/guide/en/elasticsearch/reference/current/search-search.html ("Run a search"). A first attempt at `…/rest-apis/search-shard-routing` did not cover `search_type`.
**Retrieved:** 2026-11-30, between 21:30:09Z and 21:30:29Z
**Implication for the spec:**
- BM25 scores are comparable only inside one statistics domain. A tenant corpus is its own domain, so its lexical scores cannot be merged with public scores by value. D4 therefore fuses across scopes by rank (`42_H3` D1's rule for non-comparable lists).
- A DFS-style pre-phase across a tenant's own corpora is the recorded switch-when.
- Folding tenant documents into the public statistics would make public scores depend on tenant data (D2, D5).

**Outline delta:** CONFIRMS `42_H3` D1; EXTENDS ADR-013 (statistics scope).

### F8 — Customer-managed keys: the customer controls the key; disabling or destroying it makes data inaccessible; envelope encryption; crypto-shredding for off-boarding

**Claim:**
- CMEKs "are encryption keys that you own". "If you revoke this role, or if you disable or destroy the CMEK, that data can't be accessed". "Some services can experience permanent data loss when the CMEK remains disabled or inaccessible for too long".
- CMEK "is server-side, symmetric, envelope encryption of customer data".
- One listed use is to "Selectively delete data protected by your keys in the case of off-boarding … (crypto-shredding)".

**Status:** VERIFIED
**Evidence class:** E4 vendor docs
**Evidence:** https://docs.cloud.google.com/kms/docs/cmek (redirected from `cloud.google.com/kms/docs/cmek`).
**Retrieved:** 2026-11-30, between 21:30:09Z and 21:30:29Z
**Implication for the spec:** Per-corpus DEKs under the team key (D5) make corpus deletion a key destruction, and an optional tenant-held key (REQ-X9-12) lets the tenant revoke access unilaterally. Serving must fail loud when the key is unavailable, never fall back silently.
**Outline delta:** EXTENDS `51_J2` §5.6 (per-team envelope encryption) to per-corpus keys.

---

## 1. SC-031 — Tenant-private corpora (the subsystem section, 13 items)

The patch phase places this section as a new **§XI.3** after §XI.2. Items 1–13 become §XI.3.1–§XI.3.13 (§0.1.7), and no existing anchor is renumbered (see §Spec allocation).

### 1.1 Problem & product contract

- **In scope.**
  - The **tenant corpus**: a team-owned, encrypted collection of documents the tenant pushes (or asks us to fetch once). It is searchable beside the public web and never visible outside the team's grants.
  - Its intake API, its serving placement and per-corpus publication, and fusion with public retrieval.
  - Isolation, its Knowledge Engine scope, deletion and the interaction with Part XII removal, metering, and the C3 build stage.
- **Out of scope.**
  - Connectors that hold third-party credentials, and authenticated or intranet crawling (`18_C4` OQ 8, `17_C3` OQ 8; D1).
  - Per-end-user document ACLs inside a team (§1.10).
  - Corpora shared across teams or organisations.
  - Snapshot and history over corpora.
  - Find Similar seeded by a private document.
  - Any training on tenant data (HD-9).
- **Assumptions.**
  - Two serving regions, with team affinity and no pinning (ADR-074).
  - One write (home) region (HD-10).
  - The public serving engine and segment formats of Part VIII.
  - The populations in §1.3 are hypotheticals until K1 or the market measures them.
- **The hard part.** Admitting tenant text to every plane that ranks, caches, extracts, counts or logs, while proving mechanically that none of it reaches another tenant or a shared artifact, and that a delete reaches all of them.

**The product contract (`extended`, C3).**

| Surface | What it does over private plus public data |
|---|---|
| **Intake** (`/corpora`, new) | Create, list, get, patch and delete a corpus. Upsert, get, list and delete documents by a tenant-chosen `docId`. Batch ingest runs as a job (CT-047). There is a one-shot public-URL fetch. Each acknowledgement returns a corpus version token |
| **Search** (every tier) | `corpora[]` (≤ 10) and `includePublic` (default `true`) in `extended`; the key's `defaultCorpora` applies in both profiles. Private documents are fused with public results (D4) and serialised as ordinary results. Filters follow §1.4's table |
| **Contents** | By private result `id`: the tenant's current indexed text, highlights and summary. No live fetch, because the tenant's latest push is the current version by definition. An unknown or foreign id gets the same per-item status as an unknown URL |
| **Answer** | Retrieval and citations over the selected corpora and the web. A private citation carries the private `url` and `id`. Generation over corpus content runs only on ZDR-eligible deployments (D8) |
| **Agent** | `corpora` is fixed at run creation and persisted with the run. Every search tool call binds `TC` per call (INV-11 per tool call). Stored outputs are encrypted, and citations to deleted documents are redacted at read (D7) |
| **Websets** | Corpora are an evidence route for criteria and enrichments. Items resolve in tenant scope and never mint shared ids (`31_F3`). Websets stay refused under ZDR (§I.6.13) |
| **Monitors** | Search Monitors with corpora deliver new matching private documents |

**What the reference discloses:** F1 and F2 (reference-product note only). Its API, isolation, fusion and deletion behaviour are UNKNOWN.

It serves §I.6.1, §I.6.2, §I.6.4–§I.6.7 and the new §I.6.16 (§Spec allocation).

### 1.2 Requirements

REQ-X9-01…REQ-X9-27 and REQ-X9-30 are defined in **§Spec requirements emitted**. The patch places them in §XI.3.2, functional first, the top three first. In this trace table every non-functional REQ maps to a deep dive, a drill and a metric.

| REQ | Kind | Deep dive (§1.7) | Drill (§1.9) | Metric (§1.11) |
|---|---|---|---|---|
| REQ-X9-01 corpus and document API | functional (top 1) | — | X9-FD-6 | `corpus_ingest_queue_depth` |
| REQ-X9-02 selection, authorisation, serialisation | functional (top 2) | DD1 | X9-FD-1 | `cross_tenant_canary_hits` |
| REQ-X9-03 separate placement; never in a public release | functional (top 3) | DD1, DD2 | X9-FD-9 | `public_manifest_corpus_refs` (= 0) |
| REQ-X9-04 … REQ-X9-12, -14, -15, -17 … -21, -24 … -27 | functional | DD1–DD4 | per row in §1.9 | per row in §1.11 |
| REQ-X9-13 per-document delete ≤ 30 s p99, fail closed at 5 min | non-functional | DD4 | X9-FD-3 | `lt2_delete_to_invisible_s`, `corpus_tombstone_age_s` |
| REQ-X9-16 ingest → searchable p99 ≤ 60 s (home), ≤ 120 s (second region) | non-functional | DD2 (publication) | X9-FD-6 | `lt1_ingest_to_searchable_s` |
| REQ-X9-22 admission: 2,000 docs/s per team; per-corpus RPC share | non-functional | DD2 | X9-FD-8 | `corpus_ingest_rate_by_team`, `corpus_rpc_share_by_team` |
| REQ-X9-23 corpus generator adds ≤ 50 ms to the tier's p99 | non-functional | DD2 | X9-FD-2 | `corpus_generator_p99_ms` |

### 1.3 Back-of-envelope

Every per-document figure is a worksheet v3 line. Every tenant population is a **hypothetical** (E5), returned to X13 as a DI row. Prices are price book v2 (GCP list, us-central1, 730 h): RAM class $8.624 per usable GiB-month (c3-highmem-176 at 70% usable), and NVMe class $10.613 per usable RAM GiB-month (c4-highmem-192-lssd).

| Quantity | Value | Unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|---|
| Index bytes per doc, RAM profile | 7,744 | bytes/doc · RAM, per copy | derived (E5) | corpora under 10⁷ docs use the T0 layout (passage vectors, rescoring in RAM) | `H:ram_per_doc_t0` |
| Index bytes per doc, NVMe profile | 1,224 RAM + 1,040 NVMe | bytes/doc · per copy | derived (E5) | corpora ≥ 10⁷ docs use the T1 layout | `H:ram_per_doc_t1`, `H:ssd_per_doc_t1` |
| Embedding per doc | 1,709 tokens; 1.334 GPU-h per 10⁹ tokens | tokens/doc; GPU-h | derived (E5) | ≈ 2.28 GPU-h, $25 list ($11 at 3-year CUD) per 10⁶ docs, so ingest is cheap and storage dominates | `H:embed_tokens_per_day` ÷ `H:docs_embedded_per_day`; `H:embed_gpu_h_day` |
| KE extraction per doc (opt-in) | 5.55 | GPU-h per 10⁶ docs | derived (E5) | ≈ $61 list per 10⁶ docs, so KE is opt-in and metered separately | `H:ke_gpu_h_day` ÷ `H:ke_docs_per_day` |
| Parse CPU per doc | 31 | vCPU-ms/doc | derived (E5) | ≈ $0.37 per 10⁶ docs; never a decision driver | `H:proc_vcpu` ÷ `H:stage_parse_per_s` |
| Corpora at the design point | 1,000 (600 small · 350 median · 50 large) | corpora | hypothetical | a pooled tier, not an engine per tenant | DI-X9-1, DI-X9-2 → X13 |
| Mean size per class | 3×10⁴ · 10⁶ · 3×10⁷ (max 10⁸) | docs/corpus | hypothetical | the profile and dedicated thresholds | DI-X9-2 |
| Corpus docs, all tenants | 1.87×10⁹ | docs · indexed | derived (E5) | 1.9% of `H:served_docs` | DI-X9-3 |
| Corpus index RAM per copy | 4.69 (NVMe 1.56) | TB | derived (E5) | ≈ 2.7 RAM-class plus ≈ 1.6 NVMe-class nodes per copy | DI-X9-3 × the profile bytes |
| Copies | 2 per region × 2 regions = 4 | replicas | E5 | availability, not load, sets replicas (≈ 550 corpus shard RPC/s at peak) | DI-X9-8 |
| Corpus index RAM, all copies | 18.7 | TB | derived (E5) | 8% of `H:index_ram_all` (232 TB) | — |
| Corpus index cost | ≈ $164k list (≈ $83k on the 0.504 index portfolio) | $/month | derived (E5) | ≈ 1.4% of `H:cost_total_ex_llm` ($11.5M) | — |
| Corpus churn | 2% of docs per day = 3.74×10⁷ docs/day (432 docs/s) | docs/day | hypothetical rate; derived volume | 85 GPU-h/day of embedding (2.1% of `H:embed_gpu_h_day`), in write-pool troughs | DI-X9-4 |
| Raw payload per doc | 50 KB (+ 4,470 B content record) | bytes/doc | hypothetical (+ `H:content_bytes_per_doc`) | ≈ $3.8k/month object storage over 2 regions | DI-X9-6 |
| Large-tenant onboarding | 10⁸ docs at 2,000 docs/s = 13.9 h; 228 GPU-h | h; GPU-h | derived (E5) | runs at BATCH criticality in the 74 trough GPUs (`H:write_troughs_gpus`) | DI-X9-11 |
| Requests that include corpora | 5% of `H:ext_peak` = 500 | req/s at peak | hypothetical | the corpus tier is RAM-bound, not CPU-bound | DI-X9-9 |

**The cost of either path, per corpus** (list, per month, index bytes only):

| Tenant size | Separate segment set, pooled (4 copies) | Filtered shared shards (5 public copies) | Engine per tenant (2 small nodes × 2 regions) | Shard RPCs per query, separate vs shared |
|---|---|---|---|---|
| small, 10⁴ docs (RAM profile, 77 MB per copy) | $34.5 (the 1 GiB-per-replica floor; bytes alone are $2.5) | $3.1 | ≈ $1,545 (4 × c3-highmem-8 at $0.529/h) | 1 vs 15 (all of T0) |
| median, 10⁶ docs (RAM profile, 7.7 GB per copy) | $249 | $311 | ≈ $1,545 | 1 vs 15 |
| large, 10⁸ docs (NVMe profile, 122 GB RAM + 104 GB NVMe per copy) | $4.8k (RAM profile: $24.9k) | $6.0k ($31.1k) | dedicated anyway | 1–2 vs 15–45 |

**What the table decides.**
- **Bytes do not separate the paths.** Shared shards carry the public replica count (5 against 4) and so cost slightly more.
- **The per-tenant engine is ruled out by its floor.** At 600 small corpora, engines cost ≈ $0.93M/month against ≈ $21k pooled. This is F6's "each collection carries its own resource overhead".
- **Profile matters 5×.** COGS per 10⁶ document-months is ≈ $249 (RAM profile) against ≈ $48 (NVMe profile). Hence the profile threshold (DI-X9-7) and a metering unit per profile.
- **D2 is decided by isolation, statistics, deletion and release coupling** (§1.7 DD2).

### 1.4 Interfaces / API

**Core entities.**
- `TenantCorpus` (owned by a team).
- `TenantDocument` (keyed by the tenant's `docId`).
- `TenantCorpusManifest` (one per corpus version).
- The corpus tombstone log.
- The read-set field `TC`.

**Intake (CT-X9-1, `extended`, C3).**
- `POST /corpora {name, description?, keExtraction: off | on (default off), cmekKeyRef?, metadata?}`, with `Idempotency-Key`, → `201 {id: "corp_…", status: active, documentCount, indexedVersion, createdAt}`.
- `GET /corpora`, `GET /corpora/{id}` and `PATCH /corpora/{id}` (name, description, keExtraction).
- `DELETE /corpora/{id}` → `202 {status: deleting}`. A corpus id is never reused.
- `PUT /corpora/{id}/documents/{docId}` (upsert):
  - body `{content: {text | markdown | html} | uploadRef, title?, sourceUrl?, publishedDate?, author?, metadata?}`, with `If-Match: <version>` optional;
  - → `202 {docId, version, status: accepted, corpusVersionToken}`.
  - Formats are those of §V.1 (HTML, PDF, DOCX, PPTX, XLSX, ODT; REQ-D1-16, REQ-D1-17).
  - An identical payload digest creates no new version. A version mismatch is `409`.
- `POST /corpora/{id}/documents:batch` takes `{documents[≤ 1,000]}` or `{uploadRef}`, a JSONL or archive of ≤ 10 GB via a 1 h upload URL. It returns a job (CT-047): status, counts, per-item failures and events.
- `POST /corpora/{id}/documents:fetch {urls[≤ 100]}` (MAY) fetches public URLs once through the live-fetch path under the tenant fetch profile (REQ-C6-03's tenant-private clause). It is never written back to a shared head.
- `GET /corpora/{id}/documents/{docId}` returns metadata, `version`, `state: accepted | indexed | failed{reason} | deleted` and `indexedVersion`.
- `GET /corpora/{id}/documents?cursor` uses CT-046.
- `DELETE /corpora/{id}/documents/{docId}` → `202 {tombstoneSeq}`.

**Selection on the read surfaces.**
- `corpora: [corp_…]` (≤ 10) and `includePublic: bool` are request fields in `extended`. The SDKs and MCP send `extended` by default (`11_B1` D3).
- `ApiKey.defaultCorpora` (CT-052, set through the admin API) applies in both profiles. A request without `corpora` uses it, so `compat` clients, MCP and the façades read private documents unchanged.
- The header `x-<P>-corpus-after: <corpusVersionToken>` (headers are open in both profiles) asks the request to wait ≤ 2 s for a bindable corpus version covering the token. Otherwise the request serves the newest version with the warning `CORPUS_BEHIND`.

**Serialisation of a private result** (both profiles; validates against the pinned schema, INV-18):
- `url` = `sourceUrl` if the tenant gave an `http(s)` URL, else `<p>-corpus://<corpusId>/<docId>`.
- `id` = `<p>corpus:<corpusId>:<docId>`. It is opaque, stable and accepted by `/contents {ids}`.
- `title`, `publishedDate` and `author` come from tenant metadata. `text`, `highlights` and `summary` come from the tenant content.
- `extended` adds `source: {kind: corpus, corpusId, docId, version}` and `observedAt` = `t_tenant_ack`.

**Filters over private documents** (`FilterSpec` CT-316; INV-15 v2: unknown never satisfies an explicit filter):

| Filter | On a private document |
|---|---|
| `includeDomains` / `excludeDomains` | matched on `sourceUrl`'s host. Without one, it fails an include and passes an exclude |
| `startPublishedDate` / `endPublishedDate` | matched on tenant `publishedDate`; unknown fails a range |
| `category` | private documents carry no public category and are excluded when `category` is set |
| `moderation` (C1) | applies to public results only: corpus documents are the tenant's own content (documented) |
| `maxAgeHours`, live crawl | do not apply; never trigger a fetch of a private document |
| `snapshotAsOf` (C2) | explicit `corpora` with `snapshotAsOf` → `400` naming both fields. Default corpora are skipped with the notice `CORPUS_NOT_HISTORICAL` |

**Errors** (additions to the CT-041 registry):
- `404 CORPUS_NOT_FOUND`: unknown or another team's corpus. There is no existence oracle across teams.
- `403 CORPUS_FORBIDDEN`: same team, but the key lacks `corpus:<id>:read` or `:write`.
- `403 FEATURE_DISABLED`: the team is not enabled for corpora.
- `409 CORPUS_DELETING`.
- `409 VERSION_MISMATCH`.
- `413 DOCUMENT_TOO_LARGE`, at > 50 MB payload or > 2×10⁵ extracted tokens (PROPOSED).
- `415 UNSUPPORTED_DOCUMENT_TYPE`.
- `429 CORPUS_INGEST_RATE`.
- `403 CORPUS_KEY_UNAVAILABLE`: CMEK revoked or KMS unreachable.
- `403 FEATURE_NOT_IN_REGION`: an intake write reached the non-home region.
- **Warnings** (Search's open set, so they appear in `compat`): `CORPUS_UNAVAILABLE` (a default corpus could not be read), `CORPUS_PARTIAL`, `CORPUS_BEHIND`.

**Idempotency.**
- `Idempotency-Key` on creates and batch jobs (CT-045).
- An upsert is naturally idempotent on `(corpus, docId, payload digest)`.
- A delete is idempotent (a second delete returns the same `tombstoneSeq`).

**Contracts.**

| Direction | Contracts |
|---|---|
| **Produced (new)** | CT-X9-1 the corpus and document API; CT-X9-2 `TenantCorpusManifest` and the corpus registry; CT-X9-3 the corpus tombstone log and heartbeat |
| **Changed** | CT-065 (read set `TC`); CT-290 (`corpus_grants`); CT-052 (scopes, `defaultCorpora`); CT-071 (additive scope `tenant_corpus`); CT-292 (content class `tenant_corpus` and leak-channel scope rules); CT-043 (metering units); CT-201 (scope `tenant` resolves to tenant partitions) |
| **Consumed** | CT-047 (ingest jobs); CT-109 (`ContentDocument`); CT-016 (model plane); CT-I4-6 (`zdr_eligible`); CT-155 (broadcast table); CT-316 (`FilterSpec`) |

### 1.5 Data model

```
TenantCorpus { corpus_id (corp_…, never reused), team_id, name, status: active | deleting | deleted,
               profile: ram | nvme (derived from size, DI-X9-7), placement: pooled | dedicated,
               ke_extraction: off | on, keyring {dek_wrapped_by_team_key, cmek_ref?},
               limits {max_docs, max_doc_bytes}, head_version v, intake_seq, tombstone_seq, created_at }
TenantDocument { PK (team_id, corpus_id, doc_id), version (monotone per doc), payload_ref, payload_digest,
                 content_key = H(D1 definition, payload digest, context digest ∋ corpus scope),
                 source_url?, title?, published_date?, author?, metadata{≤ 32 keys, ≤ 8 KiB},
                 origin: push | fetch, state, t_tenant_ack, t_corpus_act? }
IntakeLog (per corpus; the outbox): seq → (doc_id, version, op ∈ upsert | delete)
TenantCorpusManifest (CT-X9-2) { corpus_id, version v, parent, intake_seq_cut,
       views { lexical | vector@M | filter/metadata | doc→content -> {segment ids, deletion-bitmap version} },
       stats_id (corpus-local, smoothed, D4), model_sets {M} (two during a cutover, D10),
       tombstone_seq_at_build, readiness[], op_id, publisher_epoch }
CorpusTombstoneLog (CT-X9-3, per corpus): (seq, doc_id, version ≤) + heartbeat every 10 s;
       every enforcement point keeps its applied watermark
ReadSet.TC: { corpus_id -> v }        // added beside R, M, K, C, E, S (§III.6.1)
ApiKey: scopes += corpus:<id>:read | corpus:<id>:write; default_corpora[] (≤ 10)
TenantContext (CT-290): + corpus_grants (resolved from the key's scopes at bind time)
```

- **Partitioning.** Rows lead with `team_id` (REQ-J2-02). Object keys sit under a per-team, per-corpus prefix.
  - Segment files are content-addressed **within the corpus namespace**: the key includes the corpus scope, so identical bytes in two corpora are two objects. There is no dedup across scopes.
  - Derived artifacts (E2) put the corpus scope in `H(declared context)` (INV-2), so no artifact is shared across scopes.
- **Encryption.** Payloads, content records, segments, statistics and backups are encrypted under the corpus DEK. The DEK is wrapped by the team key (`TenantKeyring`, §XI.2.5), and optionally by a tenant-held key as well (F8).
- **Retention.**
  - The current version of each document is kept.
  - A superseded or deleted version stays only while a bound version references it: the hot window, 900 s, or a job pin. It is purged ≤ 24 h after that.
  - Backups are kept ≤ 30 days (PROPOSED, the RM2 bound) and restored only after the tombstone log is applied (INV-178 analogue).
- **Never stored.**
  - Corpus content in any public store: the observation layer, crawl history, content heads, the version index, near-dup tables or quality priors.
  - Corpus content in a shared cache entry, log, trace, evaluation set or demand aggregate.
- **Logical vs physical.**
  - Logically, one manifest per corpus version.
  - Physically, a corpus with `ram` profile and ≤ 64 GiB per copy is one shard. Larger corpora are hash-partitioned into ⌈footprint ÷ 64 GiB⌉ shards (PROPOSED). Pooled shards are bin-packed onto pool nodes. A dedicated corpus owns its nodes.

### 1.6 High-level design

**Data flow.**
1. **Write (home region).**
   1. The front door routes intake to home. It is a home-only operation (REQ-X7-02; ADR-041 item 4).
   2. The intake service validates against CT-290 grants and writes the payload to the corpus prefix (encrypted). It then commits the document row and an IntakeLog entry in one transaction, then acknowledges with `corpusVersionToken = (corpus_id, seq)`.
   3. A corpus worker extracts with D1 (CT-109) and embeds on the write pool at the tenant-ingest class: INTERACTIVE for single upserts, BATCH for jobs (ADR-019).
   4. If KE is on, F2 extracts in tenant scope (D6).
   5. The corpus builder (G5's pure builders) writes segments and corpus-local statistics, proves readiness, and CASes the corpus registry pointer with `op_id` and the fencing epoch (INV-3, INV-12). There is one micro-release per corpus, every ≤ 10 s while there is work (PROPOSED).
   6. Pool replicas load the version. Segments replicate content-addressed to us-east4 (`39_G5` D8), and that region activates independently.
2. **Read (either region).**
   1. The gateway binds CT-290, including `corpus_grants`.
   2. H1 adds one lexical and one dense **corpus generator** per selected corpus.
   3. H2 binds `{R, M, K, TC}` at admission. For each corpus it takes the newest version bindable on `h_target` in-sync pool replicas.
   4. The scatter runs the public shards and the corpus shards in parallel.
   5. H3 rank-fuses, with corpora as separate inputs and reserved slots (D4).
   6. Hydration reads tenant content under the corpus DEK and checks the corpus tombstone watermark.
   7. H4 reranks the union. Results serialise per §1.4.
3. **Delete.**
   - **A document:** IntakeLog `delete` → tombstone log → live deletion bitmaps at every pool replica in both regions, the hydration gate, the result-cache re-check, job-output readers and KE tenant partitions. Bytes are purged at the next corpus compaction (≤ 24 h).
   - **A corpus or a team:** a CT-071 add `{scope: tenant_corpus, basis: tenant_delete}` through the quorum → every enforcement point stops binding the corpus → replicas unload → the DEK is destroyed (≤ 24 h).
4. **On demand (MAY).** `documents:fetch` runs through C6 with the profile `{user-fetch, region, retention, tenant scope, render mode, fetch class}`. It is never coalesced across tenants and never written to a shared head (`14_B3` D7; REQ-C6-03).

```
          HOME (us-central1)                                         SECOND REGION (us-east4)
 tenant ─▶ front door ─▶ intake svc ─▶ corpus prefix (enc, DEK) + IntakeLog ─┐
 (home-only writes)        │                                                  │
                           ▼                                                  │
                 D1 extract ─▶ write pool embed (tenant class) ─▶ [F2 tenant scope, opt-in]
                           ▼
                 corpus builder ─▶ segments + corpus stats ─▶ CAS corpus registry (op_id, epoch)
                           │                                   └── content-addressed segment copy ─▶ pool (2 replicas)
                           ▼
                 corpus serving pool (2 replicas)          tombstone log ─▶ live deletion bitmaps (both regions)

 READ (any region):  gateway: bind CT-290 (+corpus_grants) ─▶ H1 plan (+corpus generators)
     ─▶ H2 bind {R, M, K, TC} ─▶ scatter ─┬─▶ public shards (unchanged) ─────────┐
                                          └─▶ corpus pool shards (1–2 RPC/corpus) ┴─▶ H3 RRF (separate inputs,
                                               reserved slots) ─▶ hydrate (DEK; tombstone check) ─▶ H4 rerank ─▶ response
 removal: CT-071 {tenant_corpus, tenant_delete} ─▶ deny set ─▶ every enforcement point ─▶ unload ─▶ destroy DEK
```

```mermaid
flowchart TD
  T[tenant client] --> FD[front door: intake is home-only]
  FD --> IN[intake service]
  IN --> ST[(corpus prefix, encrypted + IntakeLog)]
  ST --> D1[D1 extract] --> EMB[write pool embed, tenant class]
  EMB --> KE[F2 tenant-scope extraction, opt-in]
  EMB --> B[corpus builder: segments + corpus stats]
  B --> REG[(corpus registry CAS, op_id, epoch)]
  REG --> P1[corpus serving pool, home]
  REG --> P2[corpus serving pool, us-east4]
  IN --> TL[(corpus tombstone log)] --> P1
  TL --> P2
  Q[read request] --> GW[gateway: CT-290 + corpus_grants] --> H1[H1 plan + corpus generators]
  H1 --> H2[H2 bind R, M, K, TC]
  H2 --> PUB[public shards]
  H2 --> P1
  PUB --> H3[H3 RRF: separate inputs, reserved slots]
  P1 --> H3
  H3 --> HY[hydrate under DEK; tombstone check] --> H4[H4 rerank union] --> OUT[response]
  DEL[corpus or team delete] --> CT71[CT-071 tenant_corpus / tenant_delete] --> DENY[deny set] --> P1
  DENY --> SHRED[unload, then destroy DEK]
```

### 1.7 Deep dives

**DD1 — Isolation as a registry of leak channels.**
- *Discharges:* REQ-X9-02, -03, -07, -09, -10, -11, -18. *Invariants:* INV-147 (tenant confinement), INV-X9-a (corpus-derived data stays in scope), INV-X9-c (one-way statistics).
- **Principle.** Isolation is enumerated, not assumed. Every channel through which tenant-derived data could reach another principal is registered with a scope rule. The cross-tenant canary (REQ-X9-10) proves the registry is complete.

| # | Channel | Rule | Enforced by |
|---|---|---|---|
| 1 | Index segments | per-corpus segment sets on the pool; never named by a public manifest (CT-066) | a manifest-checker lint (REQ-X9-03) |
| 2 | Result cache, coalescing, memo | key = ADR-033 item 1 + `TC`; ZDR as before | REQ-J2-20's property test extended to `TC` |
| 3 | Lexical and filter statistics | `CollectionStats`, `TermStatsLookup` (CT-304) and `FilterStatistics` (CT-319) never include corpus docs; corpus statistics are visible only to the team | statistics provenance check; the canary terms |
| 4 | Embeddings and model state | off-the-shelf stateless encoders (HD-9); cross-tenant batching is allowed; vectors live only in corpus segments; no text-digest-keyed vector cache across scopes | HD-9 lint; scope-salted `content_key` |
| 5 | LLM prefix and KV caches | salted per tenant (REQ-I4-24); corpus content only to `zdr_eligible` deployments | D8; REQ-X9-18 |
| 6 | Near-dup, quality, selection, host features (§V.3) | corpus docs never enter them | not in the leak registry's allowed sinks |
| 7 | Demand feeds (CT-018, CT-088, CT-107) | no private doc id and no corpus query text, ever; the public results of a mixed query count as usual (k-gated, INV-30) | producer test |
| 8 | KE | tenant partitions only; no shared statement, membership, id, truth or entity page (D6) | REQ-X9-17 |
| 9 | HD-8 write-back (SC-033) | an `agent_job` claim whose evidence includes a private doc never enters shared KE | the write-back gate |
| 10 | Logs, traces, sinks | content class `tenant_corpus`, accepted only by corpus stores (CT-292) | emit libraries; REQ-J2-09 |
| 11 | Evaluation data | corpus text never enters a shared set; `eval_logging` covers private result ids and queries only, region-confined and team-scoped (amends ADR-064) | INV-173 provenance validator |
| 12 | Highlights cache (H5) | keyed by `content_key`, which carries the corpus scope | REQ-X9-09 |
| 13 | Errors and existence | a foreign corpus or id answers 404 or "not found", like an unknown one | REQ-X9-02 |
| 14 | Backups and NVMe residue | encrypted under the corpus DEK; destroyed by shredding | REQ-X9-11 |

- **Decision.** Chose a registry, a content class and a canary.
  - *Switch when:* a regulated tenant needs hardware isolation → dedicated placement (D2) plus CMEK.
  - *Deliberately not:* per-tenant processes on shared nodes. They add overhead without closing any registered channel.

**DD2 — Retrieval: placement, fusion and score comparability.**
- *Discharges:* REQ-X9-03, -04, -05, -06, -07, -16, -22, -23. *Invariants:* INV-11 (one read set per request, `TC` included), INV-17 (unchanged for public tiers), INV-X9-c.
- **Placement (D2).** Corpora sit on a pooled tier, so a corpus query is one RPC to a segment set sized to the corpus, not a filter evaluated by 15–45 public shards. Public shards, releases and statistics are untouched, so "the public index holds no tenant data by construction" (`51_J2` §5.6) stays a structural fact.
- **Publication (D3).**
  - Each corpus publishes like a tiny release: materialise, prove output-complete at an IntakeLog cut, then CAS a fenced, forward-only pointer.
  - Binding follows ADR-034's rule per corpus, and `TC` joins the read-set token (CT-065).
  - A cursor or job tool call binds `TC` per page or call.
  - Corpus versions are not pinnable beyond the hot window: a pinned public release binds the current corpus versions and records them.
- **Fusion (D4).**
  - Each corpus contributes its lexical and dense lists as **separate RRF inputs**, with `scores_comparable = corpus_local` (`42_H3` D1). The private weight budget `w_corpus` (per class, CT-H3-02) is split evenly across the selected corpora.
  - **Reserved slots:** when any corpus returns candidates, ⌈W/5⌉ window slots (11 of `auto`'s 55, 5 of `lite`'s 22) go to the best corpus candidates in fused order (`42_H3` D4). The rerank pair count is unchanged, so GPU cost per query is unchanged.
  - H4's cross-encoders then score query–passage pairs. Their scores do not depend on corpus statistics, so cross-scope order is decided there, on comparable scores.
  - H4 D6's authority and quality features do not exist for private docs. Those docs take the feature's neutral value, never 0. A K1 mixed slice gates the blend (§1.11).
- **Statistics (D4).** Corpus BM25 uses corpus-local document frequencies, smoothed toward the bound public release's df with a pseudo-count of N₀ = 10⁴ documents (PROPOSED). A 10³-document corpus then scores sanely, and a 10⁷-document corpus is barely affected. The flow is one-way: public → tenant only (INV-X9-c).
- **Near-duplicates across scopes.** None are collapsed in `compat`: a private copy and a public copy are separate results, which matches Q-44(a)'s parity reading. In `extended`, a private doc whose content digest equals a public result's is collapsed with `alternates[]`, the private copy first.
- **Latency.**
  - The corpus RPC runs inside the public scatter's deadline. A corpus generator that misses its sub-deadline yields `CORPUS_PARTIAL`, never a silent drop (INV-8).
  - Target: ≤ 50 ms added to the tier's p99 (REQ-X9-23). A small corpus shard answers in a few ms against ≈ 20 ms CPU for a 1.3×10⁸-document public T0 shard (`H:cpu_ms_shard_t0`; `H:served_t0` ÷ `H:nodes_t0`).
- **Decision.** Chose separate rank-fused inputs, reserved slots and corpus-local smoothed statistics.
  - *Switch when:* multi-corpus requests exceed 20% and K1 shows RRF dilution across a tenant's corpora → a DFS pre-phase across the tenant's own selected corpora (F7) and score-merging inside the tenant scope.
  - *Deliberately not:* score-merging public and private lists after normalisation (`42_H3` D2(d)).

**DD3 — The Knowledge Engine: tenant scope without shared contamination.**
- *Discharges:* REQ-X9-17. *Invariants:* INV-9 (shared ids), INV-15, INV-X9-a.
- **Opt-in.** Extraction runs only when `keExtraction: on`. Search over corpora needs no KE, and extraction costs ≈ 2.4× embedding per document (§1.3).
- **Pipeline.**
  - F2 runs its templates on tenant docs, and claims carry scope `tenant:<team_id>` (`29_F1` D10).
  - F3 resolves mentions in tenant scope. They may attach to public entities only as tenant overlay links, or mint a tenant-scoped id (`ent_t…`). They never change shared memberships, never mint shared ids and never count toward merge breadth (`31_F3` tenancy rule).
  - Tenant claims and statements live in **tenant KE partitions** keyed `(tenant scope, primary type, H(entity_id) mod n)`. They never live in shared partitions, so shredding and `t_safe` stay per tenant.
- **Truth.** There is no truth fusion across scopes at C3. A tenant view shows the public statement and the tenant-sourced statement side by side, each with its scope and citation, and a conflict is disclosed, not resolved. F4 never sees tenant evidence.
- **Reads.**
  - A KQ plan with `scope.tenant` reads public ∪ own partitions (CT-201). `t_safe(scope)` takes the minimum over both, so a stalled tenant partition ages only that tenant's plans (`33_F5` D5 option (b)).
  - Entity pages (view a) are public and never render tenant facts.
  - Another team's tenant-scoped entity id answers like an unknown id.
- **Decision.** Chose an opt-in tenant scope in tenant partitions.
  - *Switch when:* tenants ask for Agent Monitors over their own entities → the C2 surface with `scope.tenant`.
  - *Deliberately not:* tenant evidence in shared truth discovery, which would let one tenant's documents move every customer's facts.

**DD4 — Deletion and removal.**
- *Discharges:* REQ-X9-13, -14, -15. *Invariants:* INV-4 (removal dominates; the tenant reach row), INV-X9-b (tenant deletes dominate within the corpus).
- **Per-document deletes** use the corpus tombstone log (CT-X9-3), not the global deny set.
  - Enforcement is at read time against the **current** tombstone watermark, whatever `TC` is bound:
    - the pool's live deletion bitmap (not versioned);
    - the hydration gate;
    - the result-cache re-check (a hit whose private members include a deleted doc is a miss, as ADR-033 item 6(b) does for deny hits);
    - job-output readers (citations and quotes redacted, ADR-049 §5);
    - KE tenant partitions (claims whose `source_key = (corpus, doc, version)` are withdrawn).
  - Target LT2 p99 ≤ 30 s in both regions.
  - A replica whose applied watermark lags the tombstone heartbeat by more than `D_max_corpus` = 5 min stops serving that corpus (fail closed, `CORPUS_PARTIAL`).
  - Bytes go at the next corpus compaction, ≤ 24 h.
- **Why not the deny set for documents.** CT-071 is replicated to every enforcement point in both regions, including public shards that never hold tenant docs, and is committed by a 5-voter quorum sized for public removals.
  - A tenant bulk-deleting 10⁷ docs would inflate the global set and the quorum's write rate.
  - It would also expose tenant document keys to planes with no business holding them.
  - A tenant-local log keeps tenant deletes inside the tenant boundary.
- **Corpus and team deletes** use CT-071 with an additive scope value `tenant_corpus` (Q-38 C6 allows additive enum values) and the existing basis `tenant_delete`.
  - The record is quorum-committed, enforced everywhere within RM1's hard bound (≈ 10 min 20 s, §III.10.4; typically one epoch), and then unloaded.
  - The DEK is destroyed ≤ 24 h after acceptance, which makes segments, payloads, NVMe residue and backups undecryptable (F8). The corpus id stays reserved.
  - Team deletion deletes every corpus, then destroys the team key (REQ-J2-19).
- **Public bases' reach into corpora** (product policy; K3 review, q-candidate 2).
  - Corpus content is the tenant's upload, held for the tenant.
  - Corpus readers enforce `policy` (safety, including §2258A handling), `legal_takedown` and `court_order` suppressions, matched on `content_digest`, and on URL keys for documents that entered through `documents:fetch`.
  - `noindex`, `owner_request`, `erasure`, `usage_pref` and `vendor_withdrawal` govern our public index and do not reach a tenant's uploads. A removal request about corpus content is routed to the tenant.
  - A one-shot fetch of a URL that is suppressed under a blocking basis is refused (`SOURCE_NOT_AVAILABLE`), as live fetch is (§III.10.2).
- **Decision.** Chose a tenant-local tombstone log for documents and the quorum plus crypto-shredding for corpora.
  - *Switch when:* a tenant's per-document deletes need a legal hold → a hold flag on the corpus that defers physical purge, never visibility.
  - *Deliberately not:* history or Snapshot over corpora.

### 1.8 Trade-offs & alternatives

| Concern | Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|---|
| Placement | **pooled corpus serving tier, a segment set per corpus; dedicated above 256 GiB per copy** · filtered shared shards · an engine per tenant | Shared shards fold tenant terms into public statistics, cannot crypto-shred, fan out 15–45 RPCs and leak on one missed filter. An engine per tenant has a ≈ $1.5k/month floor (F6's per-collection overhead) | a regulated tenant requires dedicated hardware: dedicated placement plus CMEK | ADR-077 (D2) |
| Intake | **push API plus one-shot public-URL fetch** · managed connectors · authenticated crawl | Connectors and authenticated fetch need third-party credential custody and per-tenant robots and identity (`18_C4` OQ 8) | ≥ 3 enterprise tenants ask for the same source system: a connector framework with K3 review | ADR-077 (D1) |
| Federation | **index tenant text (SC-031)** · query-only federation to the tenant's own index (F2's pattern, via Connect C2) | Federation keeps text out but cannot fuse, rerank or extract over it | a tenant forbids any copy of its text: a Connect provider pointing at its endpoint | ADR-077 (D1) |
| Cross-scope fusion | **separate RRF inputs, reserved slots, union rerank** · normalised score merge · public and private dense merged by cosine | No common scale across statistics domains (F7; `42_H3` D2(d)). Cosine merging is possible (same `M`) but loses the reserved-slot guarantee and calibrates poorly across domains | K1 shows the reserved slots over-serve private docs on a public-intent slice | ADR-077 (D4) |
| Tenant lexical statistics | **corpus-local, smoothed toward the public prior (N₀ = 10⁴)** · public statistics only · a pure local IDF | Public-only mis-weights tenant jargon. Pure local is noisy below 10³ docs | measured nDCG on small corpora | ADR-077 (D4) |
| Per-document delete | **tenant tombstone log, read-time, never pinnable** · CT-071 per document | The global deny set would carry tenant keys to every plane and inflate the quorum | — | ADR-077 (D7) |
| ZDR teams | **corpora allowed as an explicit retention contract** · refused like Websets | Refusal blocks the Enterprise combination F2 advertises. Explicit retention of uploads is the feature itself | the operator rules otherwise (q-candidate 1) | ADR-077 (D8) |
| KE | **opt-in tenant partitions, overlay reads** · no KE · shared KE | Shared KE lets one tenant poison or reveal facts. No KE loses typed entities over private docs | — | ADR-077 (D6) |
| Corpus regions | **both regions serve; intake writes go home** · home-only corpora | Home-only corpora would force a corpus-including request's affinity and break region-loss availability (ADR-056) | — | ADR-077 (D9) |

### 1.9 Failure modes & drills

| Fault | Detection (§1.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A cache-key regression drops `TC` or the tenant | REQ-J2-20 property test; production diff sampler | flag to tenant-key everything; flush; fix | INV-147, INV-X9-a | X9-FD-1 |
| Both pool replicas of a corpus are lost in one region | `corpus_generator_errors`; replica health | `CORPUS_PARTIAL` (explicit corpora → `503` naming the corpus), never a silent public-only answer; re-load from the segment store | INV-8 | X9-FD-2 |
| The tombstone feed stalls at a replica | `corpus_tombstone_age_s` > 5 min | the replica stops serving the corpus; others serve; catch up from the log | INV-X9-b | X9-FD-3 |
| A corpus is deleted while an Agent run cites it | CT-071 epoch at job-output readers | in-flight tool calls drop the corpus at hydration; stored outputs redact citations; the run continues on the public web | INV-4, INV-X9-b | X9-FD-4 |
| A tenant revokes its CMEK grant | `cmek_grant_failures` | replicas unload within the 5-min re-check; requests get `403 CORPUS_KEY_UNAVAILABLE`, or the warning `CORPUS_UNAVAILABLE` for default corpora | INV-8 | X9-FD-5 |
| Home region loss during a bulk ingest | front-door health; ingest job stalls | intake refuses (`503`; writes are home-only); reads continue in us-east4 on the last replicated versions; the job resumes on heal by IntakeLog position | INV-10, INV-16 | X9-FD-6 |
| An embedding cutover with a large corpus lagging | `corpus_reembed_progress` | the old `M` is not retired while any active corpus lacks new-`M` vectors (Rule T extended); the corpus re-embeds at BATCH class | INV-164 v2, INV-11 | X9-FD-7 |
| One tenant floods ingest or queries | `corpus_ingest_rate_by_team`; `corpus_rpc_share_by_team` | `429 CORPUS_INGEST_RATE`; the per-tenant RPC share at the pool (`41_H2` layer 2) | INV-6 | X9-FD-8 |
| A new shared store is added without registration | the cross-tenant canary finds a token | fail the release gate; purge the store; register the channel | INV-X9-a | X9-FD-9 |

### 1.10 Evolution

| Stage | Shape |
|---|---|
| **v0 → S6** | Hooks only, all present from S0: the TenantContext; `tenant_id` in the cache key; the KQ `scope.tenant?` field; the fetch profile's tenant scope (REQ-C6-03); the CT-071 basis `tenant_delete`; the content-class field; F1's scope column. No corpus API |
| **S7 (C3), reference scale** | The intake API; a corpus serving pool of 2 nodes per region; per-corpus publication; `TC`; D4 fusion; the tombstone log; per-corpus DEKs; the cross-tenant canary; opt-in KE tenant partitions; metering; both façades |
| **Design point** | 1,000 corpora, 1.87×10⁹ docs; ≈ 11 RAM-class plus ≈ 7 NVMe-class pool nodes across 4 copies; dedicated placement for the few corpora > 256 GiB per copy; optional CMEK |
| **100× tenants** (10⁵ corpora) | Cold corpora offload to the segment store and load on first query (F6's `OFFLOADED` state), with a disclosed first-query latency; pool bin-packing by recency |

**Deliberately not built, at any tier above.**
- **Credential-holding connectors and authenticated crawling.** Credential custody and per-tenant robots and identity are a K3-reviewed project of their own.
- **Per-end-user document ACLs.** Audiences are separated by corpus plus key scopes. *Switch when* ≥ 3 tenants need per-user permissions: an `aclTags` hard filter bound to a signed end-user claim, never a caller-supplied list.
- **Corpora shared across teams.** Organisations are C3 too. Revisit with org-scoped grants.
- **Snapshot over corpora.**
- **Any training on tenant data** (HD-9).

### 1.11 Observability & evaluation

- **Lanes (ADR-059 registry; INV-7).**

  | Lane | Clocks | Target |
  |---|---|---|
  | **LT1** tenant ingest → retrievable | `t_tenant_ack` → `t_corpus_act` of the first corpus version indexing that doc version, per region | p50 ≤ 10 s, p99 ≤ 60 s home; p99 ≤ 120 s second region |
  | **LT2** tenant delete → invisible | `t_tenant_del` → every in-scope replica's applied tombstone watermark | p99 ≤ 30 s |
  | **LT3** corpus delete → shredded | `t_rm_accept` → DEK destroyed | ≤ 24 h |

  New clocks: `t_tenant_ack`, `t_corpus_act`, `t_tenant_del`.
- **Metrics.**
  - Freshness and deletion: `lt1_ingest_to_searchable_s`, `lt2_delete_to_invisible_s`, `corpus_tombstone_age_s` (alarm at 2 min, fail closed at 5 min), `corpus_manifest_age_s`.
  - Leaks: `cross_tenant_canary_hits` (must be 0; pages and gates), `leak_registry_unregistered_sinks` (must be 0), `public_manifest_corpus_refs` (must be 0).
  - Serving: `corpus_generator_p99_ms`, `corpus_partial_rate`, `CORPUS_UNAVAILABLE` and `CORPUS_BEHIND` rates, `reserved_slot_fill_rate`.
  - Load: `corpus_ingest_queue_depth`, `corpus_ingest_rate_by_team`, `corpus_rpc_share_by_team`, pool RAM fill per node.
  - Keys: `kms_unwrap_ms`, `cmek_grant_failures`.
  - Lifecycle: `corpus_reembed_progress`, `shred_lag_h`.
- **The cross-tenant canary audit** (REQ-X9-10) runs on the K2 canary harness (REQ-K2-09):
  1. Canary teams own canary corpora seeded with unique tokens.
  2. Other canary teams and public-only requests query for those tokens continuously, through Search, Contents, Answer and the façades.
  3. Every registered shared store is scanned: the public term dictionary, near-dup tables, CT-018/CT-088 outputs, shared KE partitions, evaluation sets and log sinks.
  4. Any hit pages K3 and fails the release gate.
- **K1 gate class.** A **mixed slice**: a fixed synthetic corpus we own (no tenant data), with private-only, public-only and mixed-intent queries. It gates D4's weights and reserved slots per class, by worst slice (REQ-B4-12). A public-only regression > the slice tolerance blocks.

### 1.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test level (§XV.5) |
|---|---|---|---|---|
| REQ-X9-01 | S7 | contract suite; identical-digest upsert → no new version; `If-Match` mismatch → 409; batch job counts | deterministic | L2 |
| REQ-X9-02 | S7 | profile matrix (`corpora` in `extended`; `defaultCorpora` in both); foreign corpus → 404; compat schema validation | deterministic | L2 + L4 |
| REQ-X9-03 | S7 | manifest lint: no corpus segment in any public manifest; public build with canary corpora → 0 canary terms in public statistics | deterministic | L0 + L3 |
| REQ-X9-04 | S7 | crash after each publication step → recovery per the P-table; a forward-only registry | deterministic | L3 |
| REQ-X9-05 | S7 | trace audit: one `TC` per request and per tool call; cache property test over `TC` | deterministic | L1 property + L4 |
| REQ-X9-06 | S7 | explain record shows separate inputs; reserved-slot test; K1 mixed slice passes | deterministic + eval | L2 + K1 |
| REQ-X9-07 | S7 | statistics provenance; a 10³-doc corpus ranking golden | deterministic | L1 |
| REQ-X9-08 | S7 | filter matrix over private docs | deterministic | L2 |
| REQ-X9-09 | S7 | registry lint: every sink and store declares a corpus rule; unregistered → receives nothing tagged | deterministic | L0 + L1 |
| REQ-X9-10 | S7 | seeded leak → detected; release gate fails | deterministic | L4 |
| REQ-X9-11 | S7 | crypto-shred test: a deleted corpus's backup is undecryptable | deterministic | L4 |
| REQ-X9-12 | S7 | grant revoked → unload ≤ 5 min; `403 CORPUS_KEY_UNAVAILABLE` | deterministic | L4 |
| REQ-X9-13 | S7 | delete-then-read matrix (Search, Contents, cache hit, Answer, stored Agent output, KE) within the p99; stale-watermark → corpus not served | deterministic | L3 + L4 |
| REQ-X9-14 | S7 | corpus delete → no read path returns it after RM1; DEK destroyed ≤ 24 h; id not reusable | deterministic | L3 + L4 |
| REQ-X9-15 | S7 | basis × corpus matrix: policy, legal and court suppressions reach; the others do not; fetch of a blocked URL refused | deterministic | L2 |
| REQ-X9-16 | S7 | LT1 histogram meets target at reference scale; `x-<P>-corpus-after` wait and `CORPUS_BEHIND` | deterministic | L4 |
| REQ-X9-17 | S7 | tenant claim never in a shared partition; no shared id minted; entity page unchanged; foreign tenant entity id → not found | deterministic | L2 + L3 |
| REQ-X9-18 | S7 | routing test: corpus-content call with no eligible deployment → typed error, never rerouted | deterministic | L2 |
| REQ-X9-19 | S7 | ZDR team with a corpus: ZDR canary clean outside corpus stores; corpus queries never cached | deterministic | L4 |
| REQ-X9-20 | S7 (second-region clause after S5) | intake at us-east4 → routed home or 403; corpus served from us-east4 after replication | deterministic | L4 + L7 |
| REQ-X9-21 | S7 | cutover drill X9-FD-7: old `M` retained until the corpus is re-embedded | deterministic | L3 |
| REQ-X9-22 | S7 | overload drill X9-FD-8: no foreign tenant's p99 moves beyond tolerance | deterministic | L5 |
| REQ-X9-23 | S7 | latency test: tier p99 with and without corpora at reference scale | measured | L5 |
| REQ-X9-24 | S7 | X9-FD-2 and X9-FD-5: error or warning, never a silent public-only result | deterministic | L4 |
| REQ-X9-25 | S7 | metering matrix for the corpus units | deterministic | L2 |
| REQ-X9-26 | S7 | tenant-fetch isolation test (REQ-C6-03's S7 clause); no shared-head write | deterministic | L3 |
| REQ-X9-27 | S7 | metric-catalogue lint for §1.11's metrics and lanes | deterministic | L0 |

**Part XIII walk REQs that exercise this section:** none at C0. A tenant walk is a candidate for the delta round (q-candidate 6).

**Hardening hook** (§XV.3 row X9).
- **Day-one hook:** §1.10's v0 row.
- **Configured off at v0:** the corpus API and the corpus serving pool.
- **Simulation proof (N ≥ 2):** two teams' corpora on one pool node, running the cross-tenant canary plus a delete-then-read on the virtual clock.
- **Cashed in:** S7.

### 1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (F1, re-read 2026-11-30): "searches the public web and select private data sources".
> - **DISCLOSED** (F2, 2026-11-24): on Enterprise plans it "can also index proprietary, private, or domain-specific sources alongside the public web", and it advises sending "only the query in the web call, never internal document text".
> - **UNKNOWN:** the API, isolation, fusion and deletion.

---

## 2. SC-034 — The OpenAI-compatible façades (thin)

The façades are route-level shape mappings onto §X.1 (Answer) and §X.2 (Agent). They add no engine behaviour, and they bill and rate-limit as the surface they map to. That is the search class for `/chat/completions` and the agent class for `/responses` (`03_A3` rate table). Authentication accepts `Authorization: Bearer` and `x-api-key` (§I.6.13; F3). Per-key `defaultCorpora` apply. The `extended` fields `corpora` and `includePublic` are accepted top-level (the OpenAI SDKs' `extra_body` merges them there).

**The default rule.** A request field is one of three kinds:
- **mapped**, onto the engine;
- **accepted and ignored**, listed in the response header `x-<P>-ignored-fields`. Headers are open in both profiles, so the ignore is loud (INV-8) without touching the OpenAI body shape;
- **refused**, with `400` naming it in `error.param`.

A field on neither list is refused. OpenAI's API adds fields often, so refusing by default fails loud instead of silently ignoring a semantic the client relies on (RK-X9-6).

### 2.1 `POST /chat/completions` → Answer (§I.6.4)

| OpenAI field | Disposition |
|---|---|
| `model` | mapped. Answer's model set with reference aliases: `exa` (documented, F3), `exa-pro`, `exa-research`, `exa-fast` → `standard`, `pro`, `research`, `fast`. Anything else → 400 |
| `messages` | mapped. `system` and `developer` → `systemPrompt`, concatenated in order. The **last** `user` message → `query`. Earlier user and assistant turns → conversation context for synthesis only, ≤ 8 KiB (PROPOSED); over that → 400 naming `messages`. Non-text content parts → 400 |
| `stream` | mapped. Answer SSE becomes `chat.completion.chunk` frames (`choices[0].delta.content`), then a final chunk with `finish_reason: "stop"`, then `data: [DONE]` (F4) |
| `text` (top-level / `extra_body`) | mapped to Answer `text` (F3) |
| `user`, `safety_identifier` | mapped to `userIdentifier` |
| `response_format: {type: json_schema}` | mapped to `outputSchema` (Answer's budget check applies; `message.content` is the JSON string). Declared behaviour; the reference page is silent (F3) |
| `stream_options.include_usage` | mapped: a final usage chunk with the synthesis stage's token counts (F4) |
| `temperature`, `top_p`, `max_tokens`, `max_completion_tokens`, `presence_penalty`, `frequency_penalty`, `seed`, `stop`, `n: 1`, `store`, `metadata`, `service_tier`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `reasoning_effort`, `verbosity`, `parallel_tool_calls` | accepted and ignored (header) |
| `tools`, `tool_choice`, `functions`, `function_call`, `n > 1`, `logprobs: true`, `top_logprobs`, `logit_bias`, `modalities` ≠ text, `audio`, `prediction`, `web_search_options`, `moderation` | refused (400, `param` named) |

- **Response:** `{id: "chatcmpl-<requestId>", object: "chat.completion", created, model, choices: [{index: 0, message: {role: "assistant", content, citations[]}, finish_reason: "stop", logprobs: null}], usage?}`. `citations[]` carries Answer's citation objects, private ones included (F3).
- **While streaming,** citations ride the final content chunk as `choices[0].delta.citations`. This is a declared choice: the reference is silent, and it is to be probed (q-candidate 4).
- **Errors** use OpenAI's envelope `{error: {message, type, param, code}}` (F5's fields). `code` carries our registry tag. This adds the façade routes (`/chat/completions`, `/responses*`) to ADR-042 item 3's per-route envelope list, which ADR-077 amends.

### 2.2 `POST /responses`, `GET /responses/{id}`, `POST /responses/{id}/cancel` → Agent (§I.6.5)

| OpenAI field | Disposition |
|---|---|
| `model` | mapped. `exa-agent` (documented) as an alias of our agent model id. Anything else → 400 |
| `input` | mapped. A string → `query`. A message list → the last user item's text is `query`, and system or developer items → `systemPrompt`. Non-text items → 400 |
| `instructions` | mapped → `systemPrompt`, prepended |
| `reasoning.effort` | mapped → `effort` (`minimal` … `ultra`; F3). Synchronous `high`, `xhigh` and `ultra` → 400 (exact, F3). `max` is not reachable through the façade |
| `stream` | mapped. Responses SSE events with monotonic `sequence_number`, ending with `response.completed`, with no `[DONE]` and `: keep-alive` comments allowed (F3) |
| `background` | mapped. Returns `status: in_progress` at once. `GET /responses/{id}` polls and `POST /responses/{id}/cancel` → Agent cancel (idempotent; F5: only background responses cancel) |
| `previous_response_id` | mapped → `previousRunId` (refused under ZDR, as Agent's is) |
| `text.format: {type: json_schema}` | mapped → `outputSchema` |
| `metadata` | mapped → Agent `metadata` |
| `safety_identifier` | mapped → `userIdentifier` |
| `store` | `true` or absent: accepted. `false` from a non-ZDR team → 400 naming `store` (an Agent run is durable by design; a ZDR team already gets the 10-minute hold, ADR-045 item 6) |
| `temperature`, `max_output_tokens`, `max_tool_calls`, `parallel_tool_calls`, `service_tier`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `include` (empty), `stream_options` | accepted and ignored (header) |
| `tools`, `tool_choice`, `conversation`, `prompt`, `context_management`, `background_options`, `image`, `access_programs`, `moderation`, a `budget` field | refused (400). There is "no `budget` field" (F3) |
| `top_p`, `truncation`, `user` | refused by the default rule until read (F5 did not reach them) |

- **Response object:** `{id: "resp_<runId>", object: "response", created_at, status, model, output: [{type: "message", role: "assistant", content: [{type: "output_text", text, annotations: [citations]}]}], output_text, error?, usage?}`.
- **Status mapping:** Agent `queued → queued`; `running → in_progress`; `completed → completed`; `failed → failed`; `cancelled → cancelled`; a budget stop → `incomplete` with `incomplete_details.reason` from the stop reason. The id form follows F3's `resp_…`.

---

## 3. Decisions

### D1 — Intake is a push API with batch jobs and a one-shot public-URL fetch; no credential-holding connectors or authenticated crawling at C3

**Decision:** §1.4 intake. Documents arrive as bytes or text with metadata. They are keyed by the tenant's `docId`, versioned per document, extracted by D1 and embedded on the write pool. They never pass the crawl frontier, politeness or the observation layer ("tenant ingest is not crawl"). `documents:fetch` uses C6's user-fetch path once, under the tenant fetch profile.
**Options considered:** (a) push only; (b) push plus one-shot public fetch (chosen); (c) managed connectors to SaaS sources; (d) authenticated crawling of tenant intranets; (e) federation only (query sent to the tenant's index, F2).
**Why not the others:**
- (a) Forces tenants to fetch public pages themselves, losing D1 and the SSRF guard.
- (c), (d) Need custody of third-party credentials, per-tenant crawler identity and robots posture (`18_C4` OQ 8; `17_C3` OQ 8), and a connector-maintenance surface. Not C3-sized.
- (e) Stays available as a Connect provider (C2). It cannot fuse, rerank, highlight or extract over text it never sees.

**Invariant:** INV-147; INV-1 is untouched (corpus documents are not observations).
**Failure mode:** a tenant pushes a document that is not text (a binary blob). *Mitigation:* `415 UNSUPPORTED_DOCUMENT_TYPE`, and D1's content-insufficiency signal (CT-111) marks the document `failed{content_insufficient}`, visible on the document status.

### D2 — A pooled corpus serving tier with a segment set per corpus; dedicated nodes above 256 GiB per copy

**Decision:** §1.7 DD2 and §1.3.
- Corpora run on a separate pool of nodes with the public shard engine and formats (G1, G3, G4 views). Each corpus is ≥ 1 shard, bin-packed with a 1 GiB-per-replica floor, with 2 replicas per region.
- The profile is `ram` (T0 layout) below 10⁷ docs and `nvme` (T1 layout) at or above.
- A corpus over 256 GiB per copy, or one under a dedicated contract, gets dedicated nodes running the same engine (silo).

**Options considered:**
- (a) filtered shared shards: tenant docs in the public tiers with a tenant tag;
- (b) an engine instance per tenant;
- (c) segment sets inside the public shard processes;
- (d) a pooled corpus tier with a dedicated tier above a threshold (chosen).

**Why not the others:**
- (a) Public release-global statistics (ADR-013) would absorb tenant document frequencies, so public scores would depend on tenant data (INV-X9-c; F7). Mixed segments cannot be crypto-shredded per tenant: `28_E5` keeps crypto-shredding for tenant scope only because tenant data sits under its own keys. Every private query fans out to 15–45 shards (`H:fanout_per_exec` 38.7). One missed filter leaks. Tenant freshness would couple to public releases.
- (b) A ≈ $1,545/month floor per tenant (§1.3), which F6 warns against for many small tenants.
- (c) Public T2 nodes run at 90% RAM fill (`H:t2_node_ram_fill`), and corpus loads would perturb public replica health and releases. It also breaks the structural "no tenant data in public processes" property.

This refines `51_J2` D3 ("silo segments in a pooled engine") and §8.6 (dedicated above a threshold) without contradicting them.
**Invariant:** INV-147, INV-X9-a, INV-X9-c; INV-17 is unchanged.
**Failure mode:** the bin-packer co-locates a hot corpus with many small ones, and their p99 rises. *Mitigation:* per-corpus RPC share and placement by measured load. The corpus moves to its own node by shadow build and staged activation (`39_G5` D11 analogue).

### D3 — Per-corpus fenced publication; the read set gains `TC`; deletions sit outside the bound version

**Decision:**
- **Manifest.** `TenantCorpusManifest` (CT-X9-2) is published per corpus by P1–P7-shaped steps: materialise, then readiness at an IntakeLog cut, then CAS with `op_id` and epoch, forward-only (INV-3, INV-12).
- **Binding.** `ReadSet` gains `TC: {corpus_id → v}`, bound at admission by ADR-034's rule per corpus and carried in CT-065. A cursor page and a job tool call bind their own `TC`.
- **Hot window.** Corpus versions stay loaded for the 900 s hot window and are not pinnable beyond it.
- **Deletes.** Per-document deletes are enforced against the current tombstone watermark, never the bound version (D7).
- **Read-your-writes.** The `corpusVersionToken` and `x-<P>-corpus-after` header give read-your-writes.

**Options considered:**
- (a) corpus segments inside the public release manifest;
- (b) no versioning: live mutable segments;
- (c) a per-corpus manifest plus `TC` (chosen).

**Why not the others:**
- (a) Couples tenant freshness to public cadence, puts tenant ids in a public artifact, and replicates tenant data wherever public manifests go.
- (b) Breaks INV-11: one request could see half an update.

**Invariant:** INV-11 (amended: the read set includes `TC`), INV-3, INV-12, INV-X9-b.
**Failure mode:** a corpus builder's crash after the segment write but before the CAS leaves orphaned segments. *Mitigation:* stage before reference (`39_G5` D8). Orphans are collected by the registry's reachability sweep, as public segments are.

### D4 — Rank fusion: each corpus is a separate RRF input with reserved slots; cross-encoders rank the union; corpus statistics are local, smoothed one-way from the public prior

**Decision:** §1.7 DD2.
- `scores_comparable = corpus_local`, with weight budget `w_corpus` per class split across corpora.
- ⌈W/5⌉ reserved slots when any corpus returns a candidate.
- N₀ = 10⁴ prior pseudo-documents.
- Private docs take neutral values for H4's absent features.
- No cross-scope near-dup collapse in `compat`; in `extended`, collapse with `alternates[]`.

**Options considered:**
- (a) normalised score merge (z-score or min-max);
- (b) cosine score-merge of dense lists across scopes;
- (c) separate RRF inputs with reserved slots (chosen);
- (d) a DFS pre-phase over all lists;
- (e) a learned merger.

**Why not the others:**
- (a) Has no common scale and is unstable on short lists (`42_H3` D2(d); F7).
- (b) Is possible (same `M`) but drops the guarantee that private docs reach the reranker, and domain shift skews similarity distributions.
- (d) Is meaningless across a privacy boundary, since public and tenant statistics must not mix (INV-X9-c). It is kept as the switch-when *within* one tenant's corpora.
- (e) Is training (HD-9).

**Invariant:** INV-X9-c, INV-H3-a, INV-11.
**Failure mode:** reserved slots push weak private docs into a public-intent query. *Mitigation:* the slots only reserve rerank entries. H4 decides the final order on comparable scores, and the K1 mixed slice gates per class, so a class may set its slot count to 0.

### D5 — Isolation by a leak-channel registry, the `tenant_corpus` content class, per-corpus DEKs (optional CMEK) and a cross-tenant canary audit

**Decision:** §1.7 DD1.
- **Registry.** CT-292 gains, per sink or store, `corpus_rule ∈ {owner_only, never}`. `tenant_corpus` content is accepted only by corpus stores.
- **Keys.** Each corpus has a DEK wrapped by the team key. An optional tenant-held key adds a second wrap, re-checked every 5 min (PROPOSED).
- **Derived-artifact keys** include the corpus scope.
- **Audit.** The cross-tenant canary audit is a release gate.

**Options considered:**
- (a) application-level tenant filters only;
- (b) per-tenant processes on shared nodes;
- (c) a registry, class, keys and canary (chosen);
- (d) separate clusters per tenant.

**Why not the others:**
- (a) Is "right N times", the same argument as `51_J2` D6.
- (b) Adds overhead and closes no registered channel; caches and statistics are the risk, not process memory.
- (d) Is D2(b)'s floor.

**Invariant:** INV-147, INV-148, INV-X9-a.
**Failure mode:** a new shared store bypasses the registry. *Mitigation:* the registry lint, which fails the build on a store without a corpus rule, plus the canary audit (X9-FD-9).

### D6 — Knowledge Engine: opt-in tenant-scope extraction into tenant partitions; overlay reads; never shared; no cross-scope truth

**Decision:** §1.7 DD3. HD-8 write-back never carries private evidence into shared KE.
**Options considered:**
- (a) no KE over corpora;
- (b) tenant claims in shared partitions, filtered by scope;
- (c) tenant partitions plus overlay (chosen);
- (d) tenant evidence feeding shared truth.

**Why not the others:**
- (a) Loses typed entities and joins over private docs, which enterprise use asks for (Websets enrichment from internal notes).
- (b) Puts tenant rows into shared bases and backups, defeats crypto-shredding, and lets a stalled tenant partition age shared plans.
- (d) Lets one tenant's documents change every customer's facts, and reveals them through truth values.

**Invariant:** INV-9, INV-15, INV-X9-a; `31_F3`'s tenancy rule.
**Failure mode:** an overlay link from a tenant mention to a public entity is served to another tenant through a cached entity join. *Mitigation:* entity joins for overlay reads are keyed with `TC` and the tenant (ADR-033 item 1 as amended). The canary seeds a tenant-only alias.

### D7 — Deletion: a tenant-local tombstone log for documents; CT-071 `tenant_corpus` plus crypto-shredding for corpora and teams; public bases reach corpora only for policy, legal takedown and court order

**Decision:** §1.7 DD4.
- LT2 p99 ≤ 30 s; fail closed at `D_max_corpus` = 5 min; purge ≤ 24 h; backups ≤ 30 days and filtered on restore.
- Corpus delete: invisible within RM1, DEK destroyed ≤ 24 h, id reserved.

**Options considered:**
- (a) CT-071 per document;
- (b) a tenant tombstone log (chosen);
- (c) delete by rebuilding the corpus only.

For public bases:
- (i) all bases reach corpora;
- (ii) safety and legal bases only (chosen);
- (iii) none.

**Why not the others:**
- (a) Inflates the global deny set and exposes tenant keys (DD4).
- (c) Delete latency equals build latency; the bound version would show the doc (INV-4 analogue broken).
- (i) Treats the tenant's own upload as our public index: an `owner_request` against our crawl would delete a customer's licensed copy.
- (iii) Ignores host obligations (§2258A, court orders).

**Invariant:** INV-4 (tenant reach row refined), INV-X9-b, INV-178.
**Failure mode:** a restore resurrects deleted tenant documents. *Mitigation:* restores apply the corpus tombstone logs and CT-071 before any read path opens (INV-178).

### D8 — ZDR and compliance profiles: corpora are allowed for ZDR teams as an explicit retention contract; corpus content goes only to ZDR-eligible LLM deployments

**Decision:**
- A ZDR team may create corpora. Uploads are retained by contract in corpus stores only: content class `tenant_corpus`, retention "until deleted".
- Queries over corpora remain ZDR: no result cache, no stored events, the 10-minute job hold (ADR-045 item 6).
- Every LLM call whose prompt carries corpus content, for any team, reaches only deployments with `zdr_eligible = true` (CT-I4-6). With none, the call gets a typed error, never a reroute (REQ-I4-20).
- The HIPAA-like profile applies unchanged: corpus documents are cache content, and summaries stay disabled.

**Options considered:**
- (a) refuse corpora for ZDR teams, as Websets are;
- (b) allow, with the retention carve-out (chosen);
- (c) allow, with corpus content treated as request content (impossible: a corpus is storage).

**Why not the others:** (a) Blocks the Enterprise combination the reference advertises (F2). The explicit, tenant-initiated retention of uploads is the product, not incidental retention.
**Invariant:** INV-148 (a new class, not an exception); INV-173.
**Failure mode:** corpus text reaches a log through an error message. *Mitigation:* the content class covers error payloads; the ZDR canary and the cross-tenant canary both scan sinks.

### D9 — Regions: intake writes are home-only operations; both regions serve corpora

**Decision:**
- The front door routes `/corpora` writes home (REQ-X7-02's home-only rule). One reaching us-east4 gets `403 FEATURE_NOT_IN_REGION`.
- Segments replicate content-addressed (`39_G5` D8). Each region activates corpus versions independently and binds `TC` locally (INV-10).
- During a home outage, intake is unavailable and reads continue on the last replicated versions.

**Options considered:** (a) home-only corpora; (b) multi-writer intake; (c) home writes, both regions serve (chosen).
**Why not the others:**
- (a) A corpus-including request with us-east4 affinity would need cross-region execution (INV-10), and a home loss would lose private search.
- (b) Multi-writer ordering of IntakeLog positions is not worth it for a write rate of hundreds per second.

**Invariant:** INV-10, HD-10.
**Failure mode:** replication lag makes a second-region read miss a fresh upload. *Mitigation:* the `corpusVersionToken` wait (≤ 2 s), then `CORPUS_BEHIND`. The token is region-scoped and names the home `seq`.

### D10 — Embedding-model cutover: corpora are in the cutover gating set

**Decision:**
- A corpus manifest records its model sets.
- During a cutover (ADR-016), corpora re-embed at BATCH class in write-pool troughs: ≈ 2.1% of a public re-embed at the design point.
- A region may not retire `M_from` while any active corpus lacks new-`M` vectors. Rule T is extended to corpus segment sets.

**Options considered:**
- (a) corpora keep their own model set;
- (b) gating (chosen);
- (c) a cross-model mapping.

**Why not the others:**
- (a) A query embedding would then need two encodes and two spaces.
- (c) Is training (HD-9).

**Invariant:** INV-164 v2, INV-11.
**Failure mode:** a very large corpus stalls the cutover. *Mitigation:* the re-embed is admitted first in the migration plan. A dedicated corpus may get a temporary dual-`M` replica.

### D11 — Metering and the price class

**Decision:** The price class is storage-dominated, with four units on CT-043:
- `corpus.document_month{profile}` (per 1,000 indexed docs; COGS ≈ $0.25 `ram`, ≈ $0.05 `nvme`, list);
- `corpus.ingest_tokens` (per 10⁶ tokens embedded; COGS ≈ $0.015);
- `corpus.ke_extract_doc` (per 1,000 docs; COGS ≈ $0.061);
- `corpus.fetch_page`, which reuses `contents.page` pricing.

Searches, Answers, Agent runs and Websets over corpora bill their ordinary units (no surcharge), because reserved slots keep the rerank cost unchanged. Prices are rate-card configuration (J1; INV-188).
**Options considered:** (a) a per-query surcharge; (b) storage plus ingest units (chosen); (c) flat per-corpus fees.
**Why not the others:**
- (a) Charges for a cost that does not move.
- (c) Ignores a 10⁴× size range and the 5× profile difference.

**Invariant:** INV-188, INV-6.
**Failure mode:** a tenant stores 10⁸ docs at the `ram` profile by opting out of the threshold. *Mitigation:* the profile is derived, not chosen, and metered per profile.

### D12 — The OpenAI-compatible façades are a thin mapping layer with per-endpoint conformance; unknown fields are refused, sampling knobs are ignored loudly

**Decision:** §2.
**Options considered:**
- (a) ignore every unknown field;
- (b) refuse every unknown field;
- (c) explicit map, ignore and refuse lists, with unknown → refuse and ignores disclosed in a header (chosen).

**Why not the others:**
- (a) Silently drops semantics (tools, `n > 1`) that a client relies on (INV-8).
- (b) Breaks common frameworks that always send `temperature` or `max_tokens`.

Q-44's parity reading holds where the reference documents a behaviour (F3: the models, the 400 on synchronous high effort, no `budget`, the stream end). Elsewhere our choice is declared, and ADR-076 item 7 governs promotion after a probe.
**Invariant:** INV-8, INV-18 (the façades validate against the pinned OpenAI shapes as the reference serves them).
**Failure mode:** OpenAI adds a semantics-changing field that clients start sending. *Mitigation:* it is refused, naming the field, so the gap is loud. The lists are versioned with the OpenAPI source (CT-291).

### D13 — Build stage S7 (C3); the second-region clause after S5; SC-031's dependencies rewritten

**Decision:**
- **Stage.** SC-031 and SC-034 are S7 (§XV.2: C3 → S7). Tier rule 3 applies: a new tenancy boundary.
- **Dependencies.** S7 depends on S6 (tier order, REQ-B1-59), and transitively on S4's sink registry and ZDR (SC-019), S3's job runtime (batch ingest, SC-008) and S1's KE (SC-006, for D6).
- **The second-region clause** of REQ-X9-20 needs S5. Add the edge "S5 → S7 for S7's second-region clauses only" beside the existing S5 → S6 edge.
- **SC-031's row** reads: depends on SC-006, SC-008 and SC-019. SC-025 is removed (withdrawn, ADR-074). Depth "full (69_X9)".
- **S7's size** grows from ≈ 6–10 to ≈ 14–20 tickets (§XV.10 item 9).

**Options considered:** (a) S4 (as C1); (b) S7 (chosen); (c) defer by ADR.
**Why not the others:**
- (a) Violates tier rule 3 and REQ-B1-59's acyclic tier order. It is revisited only if an operator contract pulls it forward.
- (c) Q-33 and Q-45(f) rule full depth now.

**Invariant:** REQ-B1-59 (tier order).
**Failure mode:** an S7 ticket needs S5's replication before MG-S5 passes. *Mitigation:* the explicit S5 → S7 clause edge.

---

## Spec allocation

**REQ homes.** SC-031 becomes the new subsystem section §XI.3. Its REQs are defined in §XI.3.2, and their acceptance rows sit in §XI.3.12. The façade REQs join J2's §XI.2.2, whose in-scope bullet already names the façades. The scope REQ joins §I.8.

| REQ id | home anchor (§) | Part file |
|---|---|---|
| REQ-X9-01 … REQ-X9-27 | §XI.3.2 | `11_XI_platform-shell.md` |
| REQ-X9-28 | §XI.2.2 | `11_XI_platform-shell.md` |
| REQ-X9-29 | §XI.2.2 | `11_XI_platform-shell.md` |
| REQ-X9-30 | §I.8 | `01_I_charter.md` |

**Spec impact (for the patch phase).** No existing anchor is renumbered. §XI.3 and §I.6.16 are new and appended after the last existing section of their Part.

| Part file | anchor | change |
|---|---|---|
| `11_XI_platform-shell.md` | §XI.3 (new, after §XI.2.13) | "Tenant-private corpora (C3)": §1.1–§1.13 of this note as §XI.3.1–§XI.3.13 |
| `11_XI_platform-shell.md` | §XI.0 | the overview lists §XI.3 |
| `11_XI_platform-shell.md` | §XI.2.1 | façade bullet: delete the GAP sentence and cite REQ-X9-28/-29; add "tenant-private corpora: §XI.3" to in scope |
| `11_XI_platform-shell.md` | §XI.2.2 | append REQ-X9-28 and REQ-X9-29 after REQ-J2-22 |
| `11_XI_platform-shell.md` | §XI.2.8 | isolation row: "silo segments for private corpora" → "a segment set per corpus on a pooled corpus tier (§XI.3; ADR-077)"; ADR cell `ADR-077` |
| `11_XI_platform-shell.md` | §XI.2.10 | C3 row: "(SC-031; depth pending the operator, Appendix E)" → "(SC-031, §XI.3)" |
| `11_XI_platform-shell.md` | §XI.2.12 | rows for REQ-X9-28/-29 (S7; the SDK conformance scripts; L4) |
| `11_XI_platform-shell.md` | §XI.2.13 field 9 | "KE-data: n/a beyond private corpora are silo segments" → "KE-data: see §XI.3.13" |
| `01_I_charter.md` | §I.6.16 (new, after §I.6.15) | "Tenant-private corpora (C3; extended)": §1.1's contract table, §1.4's intake and selection fields, the result serialisation and the filter table; **Implemented by:** §XI.3 |
| `01_I_charter.md` | §I.6.14 | façade paragraph: add the map, ignore and refuse rule and the two tables of §2 (or a pointer to §XI.2.2); "Implemented by: §XI.2 (façades: REQ-X9-28/-29)" |
| `01_I_charter.md` | §I.6.1, §I.6.2, §I.6.4, §I.6.5, §I.6.6 | one line each: `corpora` and `includePublic` (`extended`), `defaultCorpora`; Contents by private `id` |
| `01_I_charter.md` | §I.3.3 | metering units list: the four corpus units (D11) |
| `01_I_charter.md` | §I.6.13 | ZDR bullet: corpora allowed as an explicit retention contract (D8); keys: scopes `corpus:<id>:read/write`, `defaultCorpora` |
| `01_I_charter.md` | §I.7 | fidelity rows: `/corpora` (extended, C3); façade fields per §2 (compat where F3 documents, declared otherwise) |
| `01_I_charter.md` | §I.8 | SC-031 row: depth "full (§XI.3)"; SC-034: "thin (REQ-X9-28/-29)"; add REQ-X9-30 |
| `03_III_architecture.md` | §III.1.1 | diagram: a "corpus serving pool" box beside the public shards, fed by intake (home) |
| `03_III_architecture.md` | §III.4.2 | clocks `t_tenant_ack`, `t_corpus_act`, `t_tenant_del` |
| `03_III_architecture.md` | §III.5 | lanes LT1, LT2, LT3 (§1.11) |
| `03_III_architecture.md` | §III.6.1 | `ReadSet` gains `TC: {corpus_id → v}` |
| `03_III_architecture.md` | §III.6.3 | binding-table row: corpora bind per corpus by ADR-034's rule; not pinnable beyond the hot window |
| `03_III_architecture.md` | §III.10.1 | scope enum: additive `tenant_corpus` (ADR-077) |
| `03_III_architecture.md` | §III.10.2 | "tenant delete (C3)" row: document deletes via the tenant tombstone log; corpus and team via `tenant_corpus`; the public-basis reach rule of D7 |
| `03_III_architecture.md` | §III.14.3 | INV-X9-a, -b, -c; INV-4, INV-11 and INV-147 text refinements |
| `03_III_architecture.md` | §III.15.5 | rows CT-X9-1…3 and CT-X9-4/-5 (façades); ADR cells for CT-043, CT-052, CT-065, CT-071, CT-201, CT-290 and CT-292 gain 077 |
| `04_IV_acquisition.md` | §IV.6 (REQ-C6-03) | tenant-private clause: "exercised by REQ-X9-26 (§XI.3)" |
| `05_V_processing.md` | §V.1.1, §V.3.1 | out-of-scope lines: tenant documents use D1 with a corpus-scoped context digest; never enter dedup, quality or selection |
| `06_VI_data-platform.md` | §VI.1.1 | out of scope: tenant documents are not observations (§XI.3) |
| `06_VI_data-platform.md` | §VI.3 | the tenant-ingest class (INTERACTIVE single upserts, BATCH jobs) |
| `06_VI_data-platform.md` | §VI.5 | closure `tenant` scope = crypto-shredding (D7); the cutover gating set includes corpora (D10) |
| `07_VII_knowledge-engine.md` | §VII.2, §VII.3, §VII.5.4 | tenant partitions; the overlay; `scope.tenant` → tenant partitions in `t_safe`; no cross-scope truth (D6) |
| `08_VIII_indexing.md` | §VIII.5 | corpus builder and `TenantCorpusManifest` (CT-X9-2) reuse the builders; never in CT-066 |
| `08_VIII_indexing.md` | §VIII.1 | corpus-local statistics with the one-way prior (D4) |
| `09_IX_retrieval-serving.md` | §IX.2 | `TC` in binding and in the cache key (ADR-033 as amended); corpus generators in the scatter |
| `09_IX_retrieval-serving.md` | §IX.3 | corpus lists as separate RRF inputs, reserved slots ⌈W/5⌉, `w_corpus` in CT-H3-02 |
| `09_IX_retrieval-serving.md` | §IX.4 | neutral feature values for private docs |
| `10_X_agentic-products.md` | §X.1, §X.2, §X.3 | the `corpora` pass-through and per-call `TC`; Websets evidence route |
| `10_X_agentic-products.md` | §X.4 | corpus content → `zdr_eligible` deployments only (REQ-X9-18) |
| `12_XII_cross-cutting.md` | §XII.2 | the cross-tenant canary as a population of REQ-K2-09's harness |
| `12_XII_cross-cutting.md` | §XII.3 | public bases' reach into corpora (D7); tenant role for corpus content (q-candidate 2) |
| `12_XII_cross-cutting.md` | §XII.4 | the corpus price class and COGS basis (D11) |
| `15_XV_build-ladder.md` | §XV.1 | S7 row: drop "SC-031 and SC-034 have no REQ yet …"; work packages S7-A intake, S7-B pool and publication, S7-C fusion, S7-D deletion and keys, S7-E KE tenant scope, S7-F façades; edge "S5 → S7 for S7's second-region clauses only" |
| `15_XV_build-ladder.md` | §XV.3 | hook register row X9 (§1.12) |
| `15_XV_build-ladder.md` | §XV.10 item 9 | S7 ≈ 14–20 tickets |
| `91_appendix-B_decisions.md` | ADR table | ADR-077 row |
| `93_appendix-D_glossary.md` | — | the glossary rows below |
| `94_appendix-E_review-dispositions.md` | rows 40 and 100 (O4-decomposability-8, O5-end-to-end-6) | round 2: resolved by X9 (ADR-077; REQ-X9-01…30) |
| `95_appendix-F_exa-crosswalk.md` | — | rows for F1, F2 (private sources; Enterprise) and F3 (the façades), dated 2026-11-30 |
| `97_appendix-H_capacity-worksheet.md` | — | X13 adds the DI-X9 lines |

---

## Open questions

**q-candidates for the operator.** Each has the working default this note applies.

1. **ZDR × corpora (D8).** Default: allowed, as an explicit retention contract, with queries staying ZDR. Alternative: refuse corpora for ZDR teams, as Websets are.
2. **Which public removal bases reach a tenant's uploads (D7).** Default: `policy`, `legal_takedown` and `court_order` reach. `owner_request`, `erasure`, `noindex`, `usage_pref` and `vendor_withdrawal` do not, and requests about corpus content are routed to the tenant as the data's owner. This is a product-policy reading that K3 and counsel should confirm. The service-provider framing under US privacy law is UNVERIFIED.
3. **Per-key `defaultCorpora` in `compat`.** Default: allowed. A tenant can make unmodified clients see private results; shapes still validate. Alternative: corpora only through the `extended` field.

**For the coordinator (not the operator):**

4. **Façade behaviours the reference does not document.** These are citations while streaming, the error envelope, the ignore list and `response_format` mapping. Default: as §2, declared. A dated probe under a Q-12 grant (REQ-X8-1's log) could move them into `compat` under ADR-076 item 7.
5. **Populations.** DI-X9-1…17 are hypotheticals. X13 should carry them as a scenario column, not a design-point commitment, until a market or K1 signal exists.
6. **A tenant walk in Part XIII:** ingest → search → delete → canary. It would give MG-S7 an end-to-end walk. Delta-round candidate.
7. **Naming collisions.**
   - `CorpusManifest@v` (CT-382, X4's test corpora) vs this note's `TenantCorpusManifest`. Resolved by the name.
   - `51_J2`'s "tenant overlay manifest" vs G5's "versioned sparse overlay". This note uses "tenant overlay" only for the KE read scope.
   - `26_E3` OQ 6 ("C3 EU embedding for EU-pinned tenant-private corpora") is moot under Q-43(c), and should be marked withdrawn at the patch.
8. **F5 left `top_p`, `truncation`, `user` and the Responses streaming-event names unread.** The façade refuses them by default. A later read may move them to the ignore list.

**How the spec should hedge.** Every population, latency target, threshold and the N₀ prior is PROPOSED. Changing any of them needs no new design, only a worksheet or ADR revision.

## Spec requirements emitted

Every REQ is C3 and `stage: S7` unless stated. Acceptance hooks are §1.12's.

1. **REQ-X9-01 (MUST, C3)** `stage: S7` The corpus and document intake API (CT-X9-1) as §1.4 states:
   - corpus create, list, get, patch and delete, with ids never reused;
   - document upsert by tenant `docId`, with a per-document monotone version, `If-Match` and digest-idempotence;
   - get, list and delete;
   - batch ingest as a CT-047 job (≤ 1,000 inline documents, or an upload of ≤ 10 GB);
   - the §V.1 formats;
   - each acknowledgement returns a `corpusVersionToken`.

   *Acceptance:* the intake contract suite; an identical-digest upsert creates no new version; an `If-Match` mismatch → `409 VERSION_MISMATCH`; batch job counts and per-item failures match a fixture.
2. **REQ-X9-02 (MUST, C3)** `stage: S7` Read surfaces select corpora:
   - by `corpora` and `includePublic` in `extended`, and by the key's `defaultCorpora` in both profiles;
   - authorised by the CT-290 `corpus_grants` resolved from key scopes;
   - a corpus of another team, or an unknown one, answers `404 CORPUS_NOT_FOUND`, and a foreign private `id` answers like an unknown URL;
   - private results serialise per §1.4 and validate against the pinned schema in `compat` (INV-18).

   *Acceptance:* the profile × selection matrix; a cross-team 404 test with identical latency class; `compat` schema validation over mixed results.
3. **REQ-X9-03 (MUST, C3)** `stage: S7` Corpora are served from a corpus serving pool, separate from the public shard fleet, as one segment set per corpus. The pool uses the public engine and formats, has 2 replicas per region and a 1 GiB-per-replica floor, and uses the `ram` profile below 10⁷ docs and `nvme` at or above. Above 256 GiB per copy, or by contract, a corpus gets dedicated nodes. No public release manifest (CT-066), public statistics artifact (CT-304, CT-319) or public process ever references a corpus segment. *Acceptance:* a manifest and statistics lint; a public build run beside canary corpora shows 0 canary terms in public statistics.
4. **REQ-X9-04 (MUST, C3)** `stage: S7` Each corpus publishes a `TenantCorpusManifest` (CT-X9-2): materialise, then readiness at an IntakeLog cut, then a fenced, forward-only CAS with `op_id` and epoch. There is a micro-release per corpus every ≤ 10 s while there is work (PROPOSED). Each region activates independently. *Acceptance:* a crash after each step recovers per the publication table; registry pointers never move backward.
5. **REQ-X9-05 (MUST, C3)** `stage: S7` The read set (CT-065) carries `TC: {corpus_id → v}`, bound once at admission per corpus by ADR-034's rule. Cursor pages and job tool calls bind their own `TC`. Corpus versions stay loaded for the 900 s hot window and are not pinnable beyond it. Result-cache and coalescing keys include `TC` (ADR-033 item 1 as amended). *Acceptance:* a trace audit finds one `TC` per request and per tool call; REQ-J2-20's property test extended to `TC`.
6. **REQ-X9-06 (MUST, C3)** `stage: S7` Fusion follows D4:
   - each selected corpus contributes its lexical and dense lists as separate RRF inputs (`scores_comparable = corpus_local`) under a per-class weight budget `w_corpus` split across corpora;
   - ⌈W/5⌉ rerank-window slots are reserved for corpus candidates when any exist;
   - H4 reranks the union, with absent features at their neutral value;
   - no raw score is compared across scopes, and cross-scope near-duplicates are not collapsed in `compat`.

   *Acceptance:* the explain record shows separate inputs; a reserved-slot test; the K1 mixed slice passes per class by worst slice.
7. **REQ-X9-07 (MUST, C3)** `stage: S7` Corpus lexical statistics are corpus-local, computed at each corpus version, and smoothed toward the bound public release's df with N₀ = 10⁴ pseudo-documents (PROPOSED). Public statistics never include corpus documents, and corpus statistics are readable only by the owning team (INV-X9-c). *Acceptance:* a statistics provenance check; a ranking golden on a 10³-document corpus.
8. **REQ-X9-08 (MUST, C3)** `stage: S7` Filters over private documents follow §1.4's table, including `snapshotAsOf` with explicit `corpora` → `400` naming both fields. *Acceptance:* the filter × private-document matrix.
9. **REQ-X9-09 (MUST, C3)** `stage: S7` The leak-channel registry: every sink and store in CT-292 declares `corpus_rule ∈ {owner_only, never}`. Content of class `tenant_corpus` is accepted only by corpus stores. Derived-artifact keys (`content_key`, E2 artifact keys, cache keys) include the corpus scope, so no artifact is shared across scopes. The 14 channels of §1.7 DD1 are registered. *Acceptance:* the registry lint fails the build on a store without a rule; an unregistered sink receives nothing tagged.
10. **REQ-X9-10 (MUST, C3)** `stage: S7` A cross-tenant canary audit runs continuously in every region on the REQ-K2-09 harness. Canary corpora with unique tokens are queried by other canary teams and by public-only requests on every read surface and façade. Every registered shared store is scanned. Any hit pages K3 and fails the release gate. *Acceptance:* a seeded-leak test (a token planted in the public term dictionary) is detected and blocks the release.
11. **REQ-X9-11 (MUST, C3)** `stage: S7` Corpus payloads, content records, segments, statistics and backups are encrypted under a per-corpus DEK wrapped by the team key. Deleting a corpus destroys its DEK. *Acceptance:* a crypto-shred test: a deleted corpus's backup and segment files are undecryptable.
12. **REQ-X9-12 (MAY, C3)** `stage: S7` A corpus may name a tenant-held key (`cmekKeyRef`) that additionally wraps its DEK. Replicas re-check the grant every ≤ 5 min (PROPOSED) and unload on revocation. Reads then fail with `403 CORPUS_KEY_UNAVAILABLE` (explicit corpora) or warn `CORPUS_UNAVAILABLE` (default corpora). *Acceptance:* revoke the grant → unload ≤ 5 min and the error or warning, never a silent public-only result.
13. **REQ-X9-13 (MUST, C3)** `stage: S7` A document delete or replacement is written to the corpus tombstone log (CT-X9-3) and enforced at read time against the current watermark, whatever `TC` is bound. It reaches:
    - pool replicas (live deletion bitmaps), hydration and result-cache hits (re-check, then miss);
    - stored job outputs (citations and quotes redacted);
    - KE tenant partitions (claims withdrawn).

    LT2 p99 ≤ 30 s in both regions (PROPOSED). A replica whose applied watermark is older than `D_max_corpus` = 5 min stops serving the corpus. Bytes are purged ≤ 24 h, and backups are kept ≤ 30 days and restored only after the log is applied. *Acceptance:* the delete-then-read matrix within the p99; a stale-watermark test; a restore test. → §1.7 DD4, X9-FD-3, `lt2_delete_to_invisible_s`.
14. **REQ-X9-14 (MUST, C3)** `stage: S7` Corpus and team deletion write CT-071 `{scope: tenant_corpus (additive), scope_key: H(team_id, corpus_id), basis: tenant_delete}` through the quorum. Every enforcement point stops binding the corpus within RM1's bound. Replicas unload, the DEK is destroyed ≤ 24 h after acceptance (LT3), and the corpus id is reserved. Team deletion applies this to every corpus, then REQ-J2-19. *Acceptance:* no read path returns corpus content after RM1; the shred-lag metric ≤ 24 h; re-creating the id is refused.
15. **REQ-X9-15 (MUST, C3)** `stage: S7` Corpus readers enforce `policy`, `legal_takedown` and `court_order` suppressions matched on the document's probe keys: `content_digest`, plus URL keys for documents that entered by `documents:fetch`. The other bases do not reach tenant uploads. A `documents:fetch` of a URL blocked under §III.10.2 is refused with `SOURCE_NOT_AVAILABLE`. *Acceptance:* the basis × corpus matrix; a blocked-URL fetch test.
16. **REQ-X9-16 (SHOULD, C3)** `stage: S7` LT1, tenant ingest → retrievable: p50 ≤ 10 s and p99 ≤ 60 s at home, p99 ≤ 120 s in the second region, for single-document upserts ≤ 1 MB (PROPOSED). With `x-<P>-corpus-after: <token>`, a read waits ≤ 2 s for a bindable version covering the token, else serves with `CORPUS_BEHIND`. *Acceptance:* the LT1 histogram at reference scale; a wait-then-warn test. → §1.7 DD2, X9-FD-6, `lt1_ingest_to_searchable_s`.
17. **REQ-X9-17 (SHOULD, C3)** `stage: S7` With `keExtraction: on`, F2 extracts in tenant scope into tenant KE partitions. F3 attaches tenant mentions to public entities only as overlay links, or mints tenant-scoped ids, and never changes shared memberships or ids or counts toward merge breadth. F4 receives no tenant evidence. Reads with `scope.tenant` see public ∪ own, and `t_safe` covers both. Entity pages never render tenant facts, and HD-8 write-back never carries private evidence into shared KE. *Acceptance:* no tenant row in a shared partition; no shared id minted from tenant input; an entity-page golden unchanged; a foreign tenant entity id → not found.
18. **REQ-X9-18 (MUST, C3)** `stage: S7` Every LLM gateway call whose prompt carries `tenant_corpus` content reaches only deployments with `zdr_eligible = true` (CT-I4-6). With none, the call fails with a typed error and is never rerouted. Prefix and KV caches are salted per tenant (REQ-I4-24). *Acceptance:* a routing test with no eligible deployment → typed error; a cache-salt test.
19. **REQ-X9-19 (MUST, C3)** `stage: S7` A ZDR team may hold corpora. Uploads persist only in corpus stores, under class `tenant_corpus`, until deleted. Queries over corpora follow ZDR: no result cache, no stored events, ADR-045 item 6's hold. The HIPAA-like profile applies unchanged. *Acceptance:* the ZDR canary is clean outside corpus stores for a ZDR team with a corpus; a corpus query is never cached.
20. **REQ-X9-20 (MUST, C3)** `stage: S7 (second-region clause after S5)` — override: the second-region clause needs S5's replication. Corpus writes are home-only operations: the front door routes them home, and one reaching us-east4 is refused with `403 FEATURE_NOT_IN_REGION` before metering. Corpus segments replicate content-addressed, and each region binds `TC` locally (INV-10). *Acceptance:* a misrouted-write test; a second-region read after replication; the home-loss drill X9-FD-6 (reads continue, intake refused).
21. **REQ-X9-21 (MUST, C3)** `stage: S7` Corpora are in the embedding-cutover gating set. A corpus manifest records its model sets, corpora re-embed at BATCH class, and no region retires `M_from` while an active corpus lacks new-`M` vectors (ADR-016 Rule T as amended). *Acceptance:* drill X9-FD-7.
22. **REQ-X9-22 (SHOULD, C3)** `stage: S7` Admission:
    - ingest ≤ 2,000 docs/s per team (PROPOSED), with `429 CORPUS_INGEST_RATE` above it;
    - single upserts embed at INTERACTIVE class and batch jobs at BATCH class on the write pool;
    - the pool enforces a per-tenant share of corpus shard RPCs (`41_H2` layer 2);
    - ≤ 20 corpora per team and ≤ 10 per request (PROPOSED).

    *Acceptance:* overload drill X9-FD-8: no other tenant's corpus p99 degrades beyond tolerance. → §1.7 DD2, X9-FD-8, `corpus_rpc_share_by_team`.
23. **REQ-X9-23 (SHOULD, C3)** `stage: S7` Including corpora adds ≤ 50 ms to the server-side p99 of the request's tier at reference scale (PROPOSED). A corpus generator that misses its sub-deadline yields `CORPUS_PARTIAL`. *Acceptance:* a latency A/B with and without corpora. → §1.7 DD2, X9-FD-2, `corpus_generator_p99_ms`.
24. **REQ-X9-24 (MUST, C3)** `stage: S7` An unreadable corpus is never silently dropped (INV-8). The causes are replica loss, a revoked key, deletion in progress or a stale watermark.
    - Explicit `corpora` → an error naming the corpus (`503`, `403` or `409` per cause).
    - Default corpora, or partial coverage → the warning `CORPUS_UNAVAILABLE` or `CORPUS_PARTIAL`, in both profiles.

    *Acceptance:* drills X9-FD-2 and X9-FD-5.
25. **REQ-X9-25 (SHOULD, C3)** `stage: S7` Metering units `corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc` and `corpus.fetch_page` (CT-043). Searches, Answers, Agent runs and Websets over corpora bill their ordinary units. Prices come from the rate card (INV-188). *Acceptance:* a metering matrix, including a deleted corpus that stops accruing `document_month`.
26. **REQ-X9-26 (MAY, C3)** `stage: S7` `documents:fetch` fetches ≤ 100 public URLs once through C6 under the tenant fetch profile (REQ-C6-03's tenant-private clause). It applies the SSRF guard and user-fetch robots posture, is never coalesced across tenants, and never writes to a shared head or CT-107. *Acceptance:* the REQ-C6-03 tenant-private isolation fixture; a shared-head write audit finds none.
27. **REQ-X9-27 (SHOULD, C3)** `stage: S7` §1.11's lanes LT1–LT3, clocks and metrics exist in the K2 catalogue. `cross_tenant_canary_hits`, `leak_registry_unregistered_sinks` and `public_manifest_corpus_refs` are paging, release-gating signals. *Acceptance:* the metric-catalogue lint.
28. **REQ-X9-28 (SHOULD, C3)** `stage: S7` `POST /chat/completions` is a façade over Answer per §2.1. It covers authentication (Bearer or `x-api-key`), model aliases, the `messages` mapping, `text`, `user`/`safety_identifier` → `userIdentifier`, `response_format` → `outputSchema`, `stream` as `chat.completion.chunk` frames ending with `data: [DONE]`, and citations in `choices[0].message.citations`. Fields on the ignore list are listed in `x-<P>-ignored-fields`, and any other unmapped field is `400` with `error.param` naming it. It bills `answer.request{model}` at the search rate class. *Acceptance:* **per-endpoint conformance** with the official OpenAI Python and JS SDKs:
    - a non-streaming call, a streaming call and a `text: true` call;
    - one call per refused field (400 naming it) and one per ignored field (header lists it);
    - a response-schema validation against the pinned OpenAI shape.
29. **REQ-X9-29 (SHOULD, C3)** `stage: S7` `POST /responses`, `GET /responses/{id}` and `POST /responses/{id}/cancel` form a façade over Agent per §2.2. It covers `input`/`instructions`, `reasoning.effort` → `effort` (synchronous `high`/`xhigh`/`ultra` → 400), streaming with `sequence_number` ending at `response.completed` without `[DONE]`, `background` with poll and cancel, `previous_response_id` → `previousRunId`, `text.format` → `outputSchema`, the status mapping, and no `budget` field. It uses the same ignore and refuse rule, and bills Agent units at the agent rate class. *Acceptance:* **per-endpoint conformance** with the official SDKs:
    - one synchronous `low` run and one synchronous `high` run (400);
    - a streaming run whose events have monotonic `sequence_number`;
    - a background run, polled to completion, plus a background run cancelled;
    - a `previous_response_id` continuation;
    - one call per refused and per ignored field.
30. **REQ-X9-30 (MUST)** `stage: spec` The scope register and §I.8 record:
    - SC-031 at depth "full (§XI.3)", depending on SC-006, SC-008 and SC-019 (SC-025 removed, withdrawn), stage S7;
    - SC-034 at depth "thin (REQ-X9-28/-29)", stage S7.

    §XV.1 adds the edge "S5 → S7 for S7's second-region clauses only". *Acceptance:* the tier-order lint (REQ-B1-59) passes with the new edge; the §I.8 table and the scope register agree.

## Register deltas

### Sources

- S-X9-01 · Exa, "Data overview" (docs) · docs · exa · E2 · undated · 2026-11-30T21:23:53Z–21:30:09Z · https://exa.ai/docs/search/data/overview.md · read
- S-X9-02 · Exa, "What is enterprise search and where does a web search API help?" · blog · exa · E1 · 2026-11-24 · 2026-11-30T21:23:53Z–21:30:09Z · https://exa.ai/blog/what-is-enterprise-search · read
- S-X9-03 · Exa, "OpenAI SDK compatibility" (docs) · docs · exa · E2 · undated · 2026-11-30T21:23:53Z · https://exa.ai/docs/integrations/openai-sdk.md · read (two passes)
- S-X9-04 · OpenAI API reference, Chat (create, object, chunk) · upstream docs · llm-api · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://developers.openai.com/api/reference/resources/chat · read (0–100,000 of 228,664 chars)
- S-X9-05 · OpenAI API reference, Responses create · upstream docs · llm-api · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://developers.openai.com/api/reference/resources/responses/methods/create · read (0–200,000 of 561,102 chars)
- S-X9-06 · OpenAI API reference, Responses resource · upstream docs · llm-api · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://developers.openai.com/api/reference/resources/responses · read (0–100,000 chars)
- S-X9-07 · Qdrant, "Multitenancy" guide · vendor docs · vector-db · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://qdrant.tech/documentation/guides/multiple-partitions/ · read
- S-X9-08 · Weaviate, "Data structure" (multi-tenancy) · vendor docs · vector-db · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://docs.weaviate.io/weaviate/concepts/data#multi-tenancy · read
- S-X9-09 · Elasticsearch, "Run a search" (`search_type`) · vendor docs · lexical · E4 · rolling · 2026-11-30T21:30:09Z–21:30:29Z · https://www.elastic.co/guide/en/elasticsearch/reference/current/search-search.html · read
- S-X9-10 · Elasticsearch, "Search shard routing" · vendor docs · lexical · E4 · rolling · 2026-11-30T21:23:53Z–21:30:09Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/search-shard-routing · read (did not cover `search_type`)
- S-X9-11 · Google Cloud KMS, "Customer-managed encryption keys (CMEK)" · vendor docs · security · E4 · rolling · 2026-11-30T21:30:09Z–21:30:29Z · https://docs.cloud.google.com/kms/docs/cmek · read

### Claims

- CL-X9-1 · The reference searches "the public web and select private data sources" · E2 · product · 2026-11-30 (page undated) · VERIFIED · S-X9-01
- CL-X9-2 · On Enterprise plans the reference "can also index proprietary, private, or domain-specific sources alongside the public web" · E1 · product · 2026-11-24 · VERIFIED · S-X9-02 (re-fetch of `04_A4` F10)
- CL-X9-3 · The reference advises sending "only the query in the web call, never internal document text" · E1 · product · 2026-11-24 · VERIFIED · S-X9-02
- CL-X9-4 · The reference's façades: `/chat/completions` (`model: exa`) → `/answer`, `/responses` (`model: exa-agent`) → Agent, with Bearer auth, `text` pass-through, poll and cancel paths, sync high-effort → 400, no `budget`, a `response.completed` stream end without `[DONE]`, and keep-alive comments · E2 · platform · 2026-11-30 · VERIFIED · S-X9-03 (extends CL for `03_A3` F32)
- CL-X9-5 · Chat Completions streams end with a `finish_reason` chunk, then `data: [DONE]`; `include_usage` adds a final usage chunk with empty `choices` · E4 · llm-api · 2026-11-30 · VERIFIED · S-X9-04
- CL-X9-6 · Separate per-tenant collections are "rarely the most efficient approach" and carry per-collection overhead; large tenants are promoted to dedicated shards · E4 · vector-db · 2026-11-30 · VERIFIED · S-X9-07
- CL-X9-7 · A shard per tenant makes tenant deletion a shard deletion that does not affect other tenants · E4 · vector-db · 2026-11-30 · VERIFIED · S-X9-08
- CL-X9-8 · Local per-shard term statistics are "faster but less accurate"; global ones need a DFS phase · E4 · lexical · 2026-11-30 · VERIFIED · S-X9-09
- CL-X9-9 · Disabling or destroying a CMEK makes the protected data inaccessible; CMEK supports crypto-shredding on off-boarding · E4 · security · 2026-11-30 · VERIFIED · S-X9-11
- CL-X9-10 · At the design-point hypothetical (1,000 corpora, 1.87×10⁹ docs), corpus index RAM is 18.7 TB over 4 copies and ≈ $164k/month list · E5 · capacity · 2026-11-30 · derived (hypothetical population) · this note §1.3

### Glossary

- **New** `tenant corpus` · A team-owned, encrypted collection of pushed or once-fetched documents, searchable beside the public web only through the team's grants (SC-031) · private corpus; tenant-private corpus; "private data sources" (Exa) · tenancy / serving · 69_X9 · proposed
- **New** `corpus serving pool` · The pooled node tier that serves tenant corpora as one segment set per corpus with the public engine and formats; dedicated nodes above 256 GiB per copy · corpus tier · serving · 69_X9 (ADR-077) · proposed
- **New** `TenantCorpusManifest` · The per-corpus, per-version immutable manifest (segments, corpus statistics, model sets, readiness, `op_id`, epoch), published by fenced CAS · tenant overlay manifest (`51_J2`) · indexing · 69_X9 · proposed. *Not* `CorpusManifest@v` (CT-382, X4 test corpora).
- **New** `TC (corpus versions)` · The read-set field `{corpus_id → version}` bound at admission · — · consistency · 69_X9 · proposed
- **New** `corpus tombstone log` · The per-corpus, monotone log of document deletes with a heartbeat, enforced at read time against the current watermark · — · removal / tenancy · 69_X9 · proposed
- **New** `leak-channel registry` · The per-sink, per-store `corpus_rule` in CT-292 that enumerates every path tenant-derived data could take · — · data handling · 69_X9 · proposed
- **New** `cross-tenant canary audit` · Continuous probes with unique-token canary corpora across teams, surfaces and shared stores; a release gate · — · observability · 69_X9 · proposed
- **New** `corpus index profile (ram, nvme)` · The derived layout of a corpus: `ram` = T0 layout below 10⁷ docs, `nvme` = T1 layout at or above · — · indexing · 69_X9 · proposed. Deliberately not "P0/P1", which name D1's PDF tiers.
- **New** `tenant overlay (KE)` · The KE read scope public ∪ own tenant partitions (`scope.tenant`) · — · KE · `33_F5`, 69_X9 · proposed. Distinct from G5's `versioned sparse overlay`.
- **New** `reserved corpus slots` · ⌈W/5⌉ rerank-window entries reserved for corpus candidates when any exist · — · retrieval · 69_X9 · proposed

### Contracts

- **New** CT-X9-1 · Tenant corpus and document API (`/corpora`, documents, batch, fetch) · owner J2 (tenancy) → consumers: clients, SDKs, MCP, admin dashboard · ids never reused; per-document monotone versions; `If-Match`; `corpusVersionToken`; errors per §1.4 · lifecycle (C3, `extended`) · ADR-077
- **New** CT-X9-2 · `TenantCorpusManifest` and the corpus registry · owner G5 → consumers: corpus serving pool, H2 binding, K1, K2, E5 · immutable, content-addressed within the corpus namespace; fenced forward-only CAS; model sets; statistics id · versioned · ADR-077
- **New** CT-X9-3 · Corpus tombstone log and heartbeat · owner J2 (intake) → consumers: pool replicas, H2 result cache, job-output readers, KE tenant partitions, E5 purge, restore · monotone `seq`; 10 s heartbeat; `D_max_corpus` 5 min · versioned · ADR-077
- **New** CT-X9-4 · `/chat/completions` façade · owner I1 → consumers: OpenAI-SDK clients · §2.1 map, ignore and refuse lists; `x-<P>-ignored-fields` · lifecycle (C3) · ADR-077
- **New** CT-X9-5 · `/responses` façade (create, get, cancel) · owner I4 → consumers: OpenAI-SDK clients · §2.2 lists; status mapping · lifecycle (C3) · ADR-077
- CT-065 → the read set gains `TC: {corpus_id → v}` (ADR-077; amends ADR-034).
- CT-290 → gains `corpus_grants`, resolved from key scopes at bind time (ADR-077; amends ADR-041).
- CT-052 → key scopes `corpus:<id>:read|write`; `defaultCorpora` (≤ 10).
- CT-071 → additive scope value `tenant_corpus` with basis `tenant_delete` (Q-38 C6 allows additive values).
- CT-292 → content class `tenant_corpus`; per-sink and per-store `corpus_rule` (the leak-channel registry).
- CT-043 → units `corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc`, `corpus.fetch_page`.
- CT-201 → `scope.tenant` resolves to the tenant KE partitions plus public; `t_safe` over both.
- CT-007 → consumer `/responses` now points to CT-X9-5.
- CT-066 → unchanged; a lint asserts that no corpus segment is referenced.

### Invariants

- **New** INV-X9-a · **Corpus-derived data stays in scope.** Text, vectors, statistics, claims, entities, cache entries and logs derived from a tenant corpus are readable only through a TenantContext of the owning team with a grant. They never enter a public release, a shared statistic, a shared KE partition, a shared cache entry, an evaluation set or a demand feed · tenancy, serving, KE, data handling · the leak-channel registry (CT-292), `TC` in cache keys, tenant partitions · test: the cross-tenant canary audit (REQ-X9-10) · failure: a tenant's document or term appears to another tenant or in a public artifact · 69_X9 · proposed
- **New** INV-X9-b · **Tenant deletes dominate within the corpus.** A tenant document delete is enforced at read time on every path against the current tombstone watermark, whatever corpus version is bound. It is never pinnable, and a replica past `D_max_corpus` stops serving the corpus · tenancy, removal · CT-X9-3 · test: the delete-then-read matrix and the stale-watermark test (REQ-X9-13) · failure: a deleted document served from a bound version or a cache · 69_X9 · proposed
- **New** INV-X9-c · **One-way statistics.** Public statistics may inform a tenant's scoring. Tenant statistics never inform public scoring or another tenant's · indexing, retrieval · REQ-X9-07 · test: the statistics provenance check plus canary terms · failure: public BM25 shifts when a tenant uploads · 69_X9 · proposed
- INV-11 → refined: "Each request, cursor page and job tool call binds at admission exactly one read set `{R, K, C, E ≥ E_min, TC}`" (ADR-077).
- INV-4 → refined (tenant reach row): document deletes via CT-X9-3; corpus and team via `tenant_corpus`; public bases reach corpora only as D7 states.
- INV-147 → refined: tenant confinement covers derived data (cross-reference INV-X9-a).
- INV-173 → refined: corpus document text never enters evaluation data, even under `eval_logging` (ADR-064 as amended).
- INV-7 → lanes LT1–LT3 and clocks `t_tenant_ack`, `t_corpus_act`, `t_tenant_del` registered (ADR-059 as amended).

### Scope

- SC-031 → depth "full (69_X9; §XI.3)"; depends on SC-006, SC-008, SC-019 (SC-025 removed: withdrawn by Q-43(c), ADR-074); stage S7 (second-region clause after S5); status "designed (69_X9; ADR-077 Proposed)".
- SC-034 → depth "thin"; REQ-X9-28 and REQ-X9-29 with per-endpoint conformance; stage S7; status "specified (69_X9)".

### Design inputs (for X13; all hypothetical unless marked)

- DI-X9-1 · `corpora_active` · 2 (v0) · 1,000 (design) · corpora · hypothetical
- DI-X9-2 · corpus size classes: small 60% at mean 3×10⁴; median 35% at mean 10⁶; large 5% at mean 3×10⁷; max 10⁸ docs · hypothetical
- DI-X9-3 · `corpus_docs_total` = Σ class share × mean ≈ 1.87×10⁹ · derived
- DI-X9-4 · `corpus_change_fraction_day` · 0.02 · hypothetical
- DI-X9-5 · `corpus_embed_tokens_per_doc` · 1,709 (= `embed_tokens_per_day` ÷ `docs_embedded_per_day`); sensitivity ×3 for long documents · derived (E5)
- DI-X9-6 · `corpus_payload_bytes_per_doc` · 50,000 · hypothetical; plus `content_bytes_per_doc` (4,470)
- DI-X9-7 · `corpus_profile_threshold_docs` · 10⁷ (`ram` below, `nvme` at or above) · E5
- DI-X9-8 · `corpus_replicas_per_region` · 2; regions 2 · E5
- DI-X9-9 · `corpus_query_share` · 0.05 of `ext_req_per_s` · hypothetical
- DI-X9-10 · `corpus_shards_per_query` · 1.1 · E5
- DI-X9-11 · `corpus_ingest_cap_docs_s_team` · 2,000 · E5 (PROPOSED)
- DI-X9-12 · `corpus_ke_optin_share` · 0.2 of corpus docs · hypothetical
- DI-X9-13 · `corpus_min_alloc_gib` · 1 per corpus replica · E5
- DI-X9-14 · `corpus_dedicated_threshold_gib` · 256 per copy · E5
- DI-X9-15 · `corpus_shard_target_gib` · 64 · E5
- DI-X9-16 · `corpus_backup_retention_days` · 30 · E5
- DI-X9-17 · `corpus_delete_fraction_day` · 0.005 · hypothetical
- Targets (SLO rows, PROPOSED): `slo_lt1_p50_s` 10, `slo_lt1_p99_s` 60 (home) and 120 (second region), `slo_lt2_p99_s` 30, `d_max_corpus_s` 300, `slo_lt3_h` 24, `corpus_added_p99_ms` 50, `cmek_recheck_s` 300.
- Derived lines X13 should add:
  - corpus index RAM and NVMe per copy and all copies (4.69 TB / 1.56 TB; 18.7 TB);
  - pool nodes by class;
  - corpus ingest GPU-h/day (≈ 85);
  - corpus cost per month (≈ $164k index list, ≈ $3.8k storage, ≈ $28k embedding churn list);
  - COGS per 10⁶ doc-months by profile ($249 / $48).

### Risks

- RK-X9-1 · A new shared store or cache is added without a leak-registry rule and leaks tenant-derived data · high impact, medium likelihood · mitigation: the registry lint plus the cross-tenant canary as a release gate (REQ-X9-09/-10)
- RK-X9-2 · Many tiny corpora make the per-corpus floor dominate pool cost · medium · bin-packing; offloading cold corpora (§1.10)
- RK-X9-3 · A large corpus stalls an embedding cutover's retirement of `M_from` · medium · gating with priority re-embed; a dual-`M` replica for dedicated corpora (D10)
- RK-X9-4 · The public-basis reach rule and the tenant-as-owner framing are legal readings not confirmed by counsel · medium · K3 review; q-candidate 2
- RK-X9-5 · Private documents are systematically under- or over-ranked by neutral features and reserved slots · medium · the K1 mixed slice gates per class (§1.11)
- RK-X9-6 · OpenAI's API adds fields quickly, and the façades' lists drift · low impact, high likelihood · refuse by default; versioned lists in CT-291

### Open questions (register)

- OQ-X9-1 · ZDR × corpora (q-candidate 1) · default: allowed as an explicit retention contract · operator
- OQ-X9-2 · Public removal bases' reach into tenant uploads, and the tenant-as-owner framing (q-candidate 2) · default: D7 · operator + K3
- OQ-X9-3 · `defaultCorpora` in `compat` (q-candidate 3) · default: allowed · operator
- OQ-X9-4 · Façade behaviours the reference does not document (q-candidate 4) · default: §2 declared · coordinator (probe)
- OQ-X9-5 · A tenant walk in Part XIII (q-candidate 6) · coordinator

### Conflicts

- CF-X9-1 · Naming: CT-382 `CorpusManifest@v` (X4), `51_J2`'s "tenant overlay manifest", G5's "versioned sparse overlay" · resolved: `TenantCorpusManifest`; "tenant overlay" only for the KE read scope · 69_X9
- CF-X9-2 · SC-031 depends on SC-025, which is withdrawn · resolved: dependencies SC-006, SC-008, SC-019 (REQ-X9-30) · 69_X9
- CF-X9-3 · `26_E3` OQ 6 and line "EU-pinned tenants' documents must be embedded in the EU" contradict Q-43(c) · resolved: withdrawn by ADR-074; corpora embed in the home write pool · 69_X9
- CF-X9-4 · §I.8 says SC-031 is "design later" while Q-33 rules full depth (O4-decomposability-8, O5-end-to-end-6) · resolved by this note and ADR-077 · 69_X9
