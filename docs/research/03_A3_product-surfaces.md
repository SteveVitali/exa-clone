# 03_A3 — Exa product-surface inventory and clone-target contract matrix (as of 2026-11-29)

**Stream:** A
**Ledger rows covered:** A3
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v1)
**Depends on notes:** 01_A7 (macro-architecture; cited, not redone). A prior private research corpus (not redistributed) was read as **LEAD** only (its product-contract claims C15–C40, Q34–Q50).
**Confidence overall:** high for the request/response contracts (read from Exa's published OpenAPI 3.1 spec, which the docs call "the source of truth"); medium for latency figures (Exa's own approximate claims); medium for the competitor comparison (docs read at index or reference level).

> **As-of rule (Q-20).** Every fact below is pinned to 2026-11-29. The Exa docs were fetched 2026-11-29T20:11:25Z–20:20:44Z. Changes after that date go to a delta round.
>
> **Evidence labels.** E2 = docs/OpenAPI. E1 = Exa blog/talk. E5 = our analysis.
>
> **Public edition (Q-51, ADR-081).** The live-API call log and every finding or sentence that rested on a live call are omitted. The documentation-based findings keep their ids, and a removed finding keeps its id as a stub.

## Headline: what changed against meta-plan §3.1

The surface list in §3.1 came from the imported corpus. The 2026-11-29 product differs in seven load-bearing ways:

1. **The Research API is gone.** `/research/*` returns HTTP 410 (retired 2026-04-01). Its replacement is the **Agent API** (`/agent/runs`, launched 2026-06-16), with `effort` levels up to `ultra`, budgets and stop reasons (F24–F25).
2. **Find Similar is deprecated** (flagged `deprecated: true` in the OpenAPI), and Exa's migration advice is "use Search with a descriptive query" (F22).
3. **Code context (`/context`, "Exa Code") is deprecated.** It has been replaced by a recipe: Search with highlights, with the context assembled client-side (F29).
4. **The search tiers were renamed** (2026-10-19). The recommended types are `lite`, `auto`, `deep-lite` and `deep`. `instant`, `fast` and `deep-reasoning` are "legacy" (F9).
5. **Freshness is `maxAgeHours`.** The boolean/enum `livecrawl` is deprecated, and crawl-date filters are ignored (F15).
6. **Search can synthesise.** `outputSchema` adds an `output` object with field-level `grounding` and SSE streaming to every type except `lite` (F12). Answer remains a separate endpoint (F23).
7. **The platform shell grew.** It now has a Batch API (beta, Enterprise), OpenAI-compatible `/chat/completions` and `/responses`, x402/MPP keyless payments, a team-management API, a hosted MCP with OAuth, HIPAA mode and an EU region (F31–F36).

## Findings

### Cluster 0 — Cross-cutting platform contract

### F1 — Exa publishes an OpenAPI 3.1 spec that it calls the source of truth
**Claim:** `exa-spec.yaml/json` ("Exa Public API", version 2.0.0, server `https://api.exa.ai`) defines 62 operations and 149 schemas. A separate `team-management-spec.yaml` covers API keys and credits. The docs say: "The OpenAPI specs … are the source of truth for request and response schemas."
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- `https://exa.ai/docs/llms.txt` (the index and agent instructions).
- `https://exa.ai/docs/exa-spec.json` (552,612 bytes) and `https://exa.ai/docs/exa-spec.yaml`.
- `https://exa.ai/docs/team-management-spec.yaml`: `/api-keys` CRUD, `/rotate`, `/revoke-previous`, `/usage`, `/credits`.
- Operation flags: `/findSimilar` `deprecated: true`; `/batches/*` `x-exa-lifecycle: beta`; legacy types `x-exa-lifecycle: legacy` with `x-exa-replacement`.
**Retrieved:** 2026-11-29T20:11:25Z (index); 2026-11-29T20:11:35Z (yaml); 2026-11-29T20:12:06Z (json)
**Implication for the spec:** The published spec is the most precise statement of the documented behaviour, so B1 reads it as documentation. Exa's OpenAPI file carries no licence, so the clone never vendors, copies or commits it: B1 writes the clone's own OpenAPI document from the documented behaviour, and compatibility is tested against a hand-written table of that behaviour. The clone's document carries the same lifecycle annotations (stable / beta / legacy / deprecated, each with a replacement).
**Outline delta:** EXTENDS §3.1 (contracts are machine-readable; the lifecycle vocabulary is part of the contract).

### F2 — Authentication: one API key per team, sent in a header; keyless paths exist
**Claim:** The API key is sent as `x-api-key` or `Authorization: Bearer`. Two keyless paths exist:
- **x402 / MPP:** `/search` and `/contents` only. A request with no key gets `402 X402_PAYMENT_REQUIRED` with a `PAYMENT-REQUIRED` header.
- **Hosted MCP:** it offers keyless, OAuth (`mcp.exa.ai/mcp?login`, PKCE S256, scope `mcp:tools`) and API-key modes.

The team-management API adds per-key `rateLimit` and `budgetCents` (current billing period) and rotation with a grace period.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `exa-spec.json` `securitySchemes`; `https://exa.ai/auth.md`; `admin/error-codes.md`; `integrations/payments/x402/quickstart.md`; `team-management-spec.yaml`.
**Retrieved:** 2026-11-29T20:11:35Z–20:14:33Z
**Implication for the spec:** The thin platform shell (Q-4 ⚑) needs:
- team-scoped keys with per-key rate limits and budgets;
- rotation with a grace window;
- a per-key `402` when a budget is exceeded.

The payment protocols are out of scope (see the matrix).
**Outline delta:** EXTENDS §3.1 (platform shell).

### F3 — One error envelope with an open tag set; URL-level failures live inside a 200
**Claim:** Every error returns `{requestId, error, tag}`, and the tag set is "open-ended". The statuses in use are 400, 401, 402, 403, 404, 409, 422, 429, 500, 503 and 504.
- **503 `SERVICE_OVERLOADED`:** "not processed and is not billed"; retry with backoff.
- **403:** covers `FEATURE_DISABLED`, `PROHIBITED_CONTENT` (content policy), `TEAM_BLOCKED` and the snapshot plan tags.
- **`/contents`:** per-URL failures go in `statuses[]` with tags such as `CRAWL_NOT_FOUND`, `CRAWL_HTTP_{n}`, `CRAWL_TIMEOUT`, `CRAWL_LIVECRAWL_TIMEOUT`, `SOURCE_NOT_AVAILABLE`, `UNSUPPORTED_URL` and `CRAWL_UNKNOWN_ERROR`.

**Status:** VERIFIED. The snapshot docs add `CONTENT_NOT_CACHED`.
**Evidence class:** E2
**Evidence:** `admin/error-codes.md`; `reference/content-policy.md`; `search/snapshot.md`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:**
- The clone's error model is the same envelope with an open tag registry. Clients branch on the HTTP status first.
- Validation errors name the field.
- A batch read (`/contents`) never fails as a whole because one URL failed.
- A failed URL is not billed (a design choice under INV-6).

**Outline delta:** EXTENDS INV-6 (billing only for work delivered) and §3.1 (error model).

### F4 — Rate limits are per team, in QPS, by endpoint class; agents have a separate concurrency limit
**Claim:** Rate limits are set per plan (three self-serve plans; Enterprise is custom) and per endpoint class, in QPS. The shape, in paraphrase:
- the search class (`/search`, `/answer`, `/chat/completions`) has the highest per-plan limit, rising across the three plans (10 QPS on the entry plan);
- deep types and agent starts (`/agent/runs`, `/responses`) get about half the search-class limit on each plan;
- `/contents` and `/websets/*` have one flat limit on every plan (100 and 20 QPS).

- **Agent concurrency:** 50 active runs. Past that, starts return `429 CONCURRENCY_LIMIT_REACHED`.
- **Agent starts** cost 2 QPS units each. Polling GETs "do not count against your QPS".
- **429 handling:** honour `Retry-After`.
- **Queue headers:** responses carry `x-exa-queued` and `x-exa-queue-ms`. They report whether the request waited in a customer rate-limit queue before admission.
- **Websets** have their own concurrency limits (`GET /v0/teams/me`: `maxConcurrent`, `maxQueued`).

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `admin/billing.md` (the full table is there); the `exa-spec.json` headers `XExaQueued` and `XExaQueueMs`; `websets/api/teams/get-team-info.md`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Admission control has two parts:
- (a) a per-team token bucket per endpoint class, with **queue-before-reject** semantics reported in headers;
- (b) a separate concurrency limit for durable jobs, which polling never consumes.

This maps onto HD-7 (agentic isolation) and INV-6.
**Outline delta:** EXTENDS §3.5 (per-tenant QPS envelopes) and HD-7.

### F5 — Pricing is a per-request base price, plus per-result, per-content-type and per-compute-unit add-ons
**Claim:** The pricing shape by unit (dollar figures are as of 2026-11-29 and not load-bearing):
- **Search:** priced per request, including up to 10 results. Each result above 10 is billed per result. Summaries are billed per page. Tiers are priced differently: `lite` $4/1k, `auto` $7/1k, deep $12–15/1k.
- **Contents:** priced per page, **per content type**. Text, highlights and summary are billed separately.
- **Answer:** priced per request.
- **Monitors:** priced per request, plus per result above 10.
- **Agent:**
  - fixed efforts are priced per run;
  - `auto` and `ultra` are metered: Agent Compute Units (ACU) plus a per-search charge plus per contact found (email / phone);
  - default caps are $5 (`auto`) and $20 (`ultra`).
- **Websets:** ACU plus a per-search charge (usage-based). The legacy plans charged per match.
- **Connect:** pass-through per-provider charges.

Responses carry `costDollars`, described as an "Estimated total … This response value is not an invoice record".
**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `admin/pricing.md`; `websets/pricing.md`; `agent/quickstart.md#pricing`; `agent/connect/overview.md#pricing`; the schemas `CostDollarsOutput` and `AgentCostDollars`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:**
- Metering needs units of request, result-above-10, page × content type, LLM summary, ACU, tool search and contact enrichment.
- Every response returns a cost **estimate**, and the invoice is a separate ledger (INV-6).
- Fixed-price agent efforts are a product contract that requires internal budget enforcement.

**Outline delta:** EXTENDS §3.1 (billing boundary) and INV-6.

### F6 — Every response carries a request id; Search adds `searchTime`, `warnings` and `notices`
**Claim:** `requestId` appears in the body and as the `x-request-id` header. `searchTime` is server milliseconds and "may exclude output synthesis time".
- **`warnings[]`:** for the developer ("Log them; do not pass them to a model"). The documented code is `IGNORED_FIELD`.
- **`notices[]`:** for the model. The documented code is `RESTRICTIONS_RELAXED`, with `details.relaxed[]`.
- Both arrays use open code sets and are omitted when empty.

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** the `SearchWarningOutput` and `SearchNoticeOutput` schemas; `search/best-practices.md#warnings-and-notices`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** The read path must surface **query relaxation** explicitly. A silent fallback would break attribution (thesis consequence 1). We adopt the split between developer-facing warnings and model-facing notices as is.
**Outline delta:** EXTENDS INV-5 (attribution of how results were produced).

### Cluster 1 — Search (`POST /search`)

### F7 — Search request parameters, defaults and limits
**Claim:** The only required field is `query` (string, minLength 1).

| Parameter | Contract |
|---|---|
| `type` | default `auto` (F9) |
| `numResults` | default 10, 1–100. Enterprise goes to 1,000 and "requests above 25 results" are an Enterprise feature. `INVALID_NUM_RESULTS` if > 100 with highlights. **No pagination.** |
| `includeDomains` / `excludeDomains` | ≤ 1,200 entries each: a hostname, a hostname + path prefix, or a `*.` wildcard |
| `startPublishedDate` / `endPublishedDate` | ISO 8601 |
| `category` | enum `company`, `publication`, `news`, `personal site`, `financial report`, `people`. Other strings are accepted "as category hints" (F10) |
| `userLocation` | ISO-3166 alpha-2 string, or `{country, latitude?, longitude?}`. Coordinates are used only for "near me" queries |
| `moderation` | default false |
| `compliance` | `"hipaa"` |
| `contents` | the inline-contents object; same options as `/contents` (F13) |
| `additionalQueries` | 1–10; deep types only |
| `outputSchema`, `systemPrompt`, `stream` | F12 |
| `objective` | ≤ 4,096 chars; "the broader goal this search serves" |
| `userIdentifier` | opaque, 1–64 chars `[A-Za-z0-9_-]`; retained even under ZDR; "does not affect results" |
| deprecated `includeText`/`excludeText` | ≤ 50 strings; "approximate (word-level rather than exact phrase)" |
| deprecated `context` | combined context string |
| ignored `startCrawlDate`/`endCrawlDate` | accepted, with an `IGNORED_FIELD` warning |
| deprecated `category: "tweet"` (also `pdf`, `github`) | deprecated 2026-07-23 (changelog, F37) |

Language: Exa "detects your query language and returns results only in that language" (default since 2025-11-05).
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `SearchRequest` in `exa-spec.json`; `reference/search.md`; `reference/deprecations.md`; `admin/pricing.md` (Enterprise); `admin/error-codes.md`; `changelog.md` (2025-08-04 domain paths, 2025-07-30 userLocation, 2025-11-05 language).
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:**
- Filters are hard constraints. Soft preferences go in the query or `objective`.
- A domain filter is a hostname/path-prefix/wildcard matcher over the URL. No pagination means top-k only.
- `objective` is a second text channel into ranking, which H-stream reranking must accept.

**Outline delta:** CONFIRMS §3.1 Search; CORRECTS the filter list (text include/exclude is deprecated and approximate).

### F8 — Lite has a closed parameter allow-list and fails loudly on anything else
**Claim:** `lite` accepts only `query` (a single string), `objective`, `userIdentifier`, `metadata`, `category`, `numResults`, `contents.highlights`, `contents.text`, `contents.snapshotAsOf`, `userLocation`, the domain filters, the published-date filters, `moderation` and `compliance`. Any other parameter returns `400 INVALID_REQUEST_BODY` naming it, "including `maxAgeHours: -1`".
- `null` counts as unset; `false` and `[]` count as set.
- Lite "never fetches a page live". Results with no cached copy are left out when text or highlights are requested.

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `search/quickstart.md#lite`; `SearchRequest.type` description.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** A tier is a **capability profile**, not only a latency target. The cheapest tier must be cache-only by construction, so its request schema is narrower. This is a clean contract for H1 routing.
**Outline delta:** EXTENDS HD-3/HD-12 (a tier = compute profile + capability allow-list over one served set).

### F9 — Search types and latency claims per tier
**Claim:** The documented types and Exa's own latency claims:

| Type | Status | Exa claim (docs) | Price / 1k |
|---|---|---|---|
| `lite` | recommended | "~200 ms" | $4 |
| `auto` (default) | recommended | "~1 second" | $7 |
| `deep-lite` | recommended | "~4 seconds", "consistent 4-second latency" | $12 |
| `deep` | recommended | "4–15 seconds" | $12 |
| `instant` | legacy → `lite` | "sub-150ms" (2026-02-05) | $4 |
| `fast` | legacy → `lite` ("runs the same search as fast") | "p50 latency below 425ms" (2025-07-29) | $7 |
| `deep-reasoning` | legacy → `deep` | "12–40 seconds" | $15 |

The figures "cover the search itself with cached content". `outputSchema` "adds about 2 seconds". A low `maxAgeHours` adds a live fetch. `type` is an open enum (`x-exa-enum-open`, "Other values"). `resolvedSearchType` is deprecated (removed 2026-04-01, F37).
**Status:** VERIFIED for the names, prices and claims (docs). The latency figures are Exa's own claims and were not measured here.
**Evidence class:** E2 (claims), E1 (changelog posts)
**Evidence:** `search/quickstart.md` (type table); `admin/pricing.md`; `search/deep-search.md`; `changelog.md` (2026-10-19, 2026-03-04, 2026-02-05, 2025-07-29).
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Replace §3.5's latency row with: lite ≈ 0.2 s · auto ≈ 1 s · deep-lite ≈ 4 s · deep 4–15 s, plus "+~2 s synthesis" and "+live-fetch deadline". These are **Exa's medians or approximations, not p99s**, so B2 must set our own p99 targets. Legacy names are aliases.
**Outline delta:** CORRECTS §3.5 latency row (tier names and values); CONFIRMS CL-014 (one index, different compute).

### F10 — `category` routes to entity-backed categories with their own filter limits; best-practices calls it "legacy"
**Claim:** `company` and `people` reject `startPublishedDate`/`endPublishedDate`, and `people` also rejects `excludeDomains`.

Yet `search/best-practices.md` says: "Do not use `category` to narrow a search. It is a legacy parameter." The snapshot docs also call it "a legacy parameter". Meanwhile the OpenAPI spec, the FAQ and the 2026-01/2026-07 changelogs present `company`, `people` and `publication` as first-class.
**Status:** VERIFIED (docs). The "legacy" label CONFLICTS with the reference docs.
**Evidence class:** E2, E5 (the inference below)
**Evidence:** the `SearchRequest.category` description; `search/best-practices.md`; `search/snapshot.md`; `admin/faqs.md`; `changelog.md` 2026-01-21, 2026-07-23.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** INFERRED (E5): the per-category filter restrictions suggest that the people and company categories are served from separate indexes with their own, narrower capabilities (consistent with 01_A7 F10/F11, CL-011, CL-015). The clone routes `category` to per-vertical indexes with a declared filter-capability matrix, and rejects unsupported filters with a 400.
**Outline delta:** CONFIRMS HD-1 view shape (d) (a dedicated index fused at query time) and REQ-A7-03; EXTENDS HD-3 (a per-index capability matrix).

### F11 — Search response: ranked results with an optional payload, entities, a cost estimate; no score on auto
**Claim:** Each result is `{title, url}` (required) plus `publishedDate` (an estimate parsed from HTML, UTC; a day-only date shows `00:00:00.000Z`), `author`, `id` ("temporary ID … Useful for /contents"), `image`, `favicon`, `text`, `highlights[]`, `summary`, `subpages[]`, `entities[]` and `extras{links, imageLinks, richImageLinks, richLinks, codeBlocks}`.
- `entities` is a discriminated union `company | person | publication`, each `{id, type, version ≥ 1, properties}`. The `id` is described as "Stable … entity identifier", and `version` is the "Entity schema version".
- `entities` is "Returned for supported entity-backed categories and for product listing pages".
- `score` is absent on `auto` ("Use the returned result order"). `highlightScores` were removed on 2026-05-01.
- The JS SDK defaults to `text: true` when no content option is set, so its default can differ from the wire default.

**Status:** VERIFIED
**Evidence class:** E2, E2 (SDK source)
**Evidence:** `SearchResultOutput`, `SearchCompanyEntityOutput`, `SearchPersonEntityOutput` and `SearchPublicationEntityOutput` in `exa-spec.json`; `reference/deprecations.md`; `exa-js/src/index.ts` (L1471: "if none of text, summary, or highlights is provided, we retrieve text").
**Retrieved:** 2026-11-29T20:12:06Z; SDK 20:14:54Z
**Implication for the spec:**
- The clone's result record is document-shaped, with an optional typed-entity side payload that carries a stable id and a schema version (HD-6).
- Relevance scores are **not** part of the contract.
- Defaults can differ between the SDK and the wire, so the spec must state the wire default.

**Outline delta:** CONFIRMS 01_A7 F7/F11 (CL-015); EXTENDS HD-6.

### F12 — Search synthesis: `outputSchema` adds `output.content` plus field-level `grounding`, optionally streamed
**Claim:** `outputSchema` (root `text` or `object`) works on every type except `lite`.
- **Object limits:** ≤ 10 properties in total (nested and array-item properties count), ≤ 2 nesting levels, and every array must define `items`. A violation is a 400 before the search runs.
- **Response:** the result is `SearchSynthesisResponse`, which adds `output{content, grounding[{field, citations[], confidence: low|medium|high}]}`. The docs say "Do not add citation or confidence fields to the schema."
- **Streaming:** `stream: true` emits SSE **only** when `outputSchema` is set. Chunk types are `text-delta`, `grounding`, `results` (carrying the warnings and notices), `stream-reset` (`streamReset: true`), `done` (with `costDollars`) and `error`. The stream ends with `data: [DONE]`. Chunks also carry OpenAI-style `choices[]`.
- `systemPrompt` guides "source preferences, novelty, deduplication". `additionalQueries` (≤ 10) seeds the deep variants.

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `SearchRequest.outputSchema`; `SearchStreamChunk` and its six chunk schemas; `search/deep-search.md#output-schema-limits`; `search/best-practices.md`.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:**
- Synthesis is a post-retrieval stage on the same request DAG (HD-5). The clone's `output.grounding` gives **per-field** attribution (INV-5).
- `stream-reset` means a client must tolerate the stream retracting its partial output, so the streaming protocol needs reset semantics.

**Outline delta:** EXTENDS HD-5 (a synthesis node with a stream-reset protocol) and INV-5.

### F13 — Deep Search is a bounded research loop inside `/search`
**Claim:** Deep "can issue multiple searches, inspect the evidence, refine its approach, and synthesize". The steps are plan → search and inspect → refine → select and synthesise. `numResults` "does not set the number of searches Deep may perform". Exa points to the Agent API for long-running work.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `search/deep-search.md`; `search/best-practices.md` ("Search vs. Deep Search").
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Deep is a **synchronous** agentic loop with an implicit budget, running on the request path at 4–15 s. It sits between the read path and the durable jobs. Its deadline and step budget must be explicit internally, even though Exa exposes neither.
**Outline delta:** EXTENDS §3.3 (a fourth latency class: synchronous bounded agentic).

### Cluster 2 — Contents (`POST /contents`, and inline `contents` on Search)

### F14 — The Contents request takes `urls` or `ids` (1–100, not both); options sit at the top level
**Claim:** `ContentsRequest` takes `urls` or `ids` (≤ 100, each ≤ 2,048 chars). The docs say the two "are interchangeable", and a Search `id` can be passed as a URL.
- **`text`:** `true`, or `{maxCharacters ≤ 5,000,000 (/contents) or ≤ 1,000,000 (/search), includeHtmlTags (default false → markdown), linkStyle full|citation, verbosity compact|standard|full (default compact), includeSections/excludeSections ∈ {header, navigation, banner, body, sidebar, footer, metadata} ("Best-effort")}`.
- **`highlights`, `summary {query, schema}`:** see F16.
- **`extras`:** `{links, imageLinks, richImageLinks, richLinks, codeBlocks}`, each 0–1,000.
- **Freshness:** `maxAgeHours` (−1…720), `livecrawlTimeout` (default 10,000 ms, max 90,000), `snapshotAsOf`, and the deprecated `livecrawl` and `crawledBeforeDate`.
- **Subpages:** `subpages` (0–100; `SUBPAGES_LIMIT_EXCEEDED`), `subpageTarget` (a string or ≤ 100 strings).
- **Other:** `compliance`, `userIdentifier`.
- **Response:** `{requestId, results[], statuses[{id, status: success|error, source: cached|crawled, error{tag, httpStatusCode}}], costDollars, searchTime}`.
- **No streaming.** Handles "JavaScript-rendered pages, PDFs, and complex layouts automatically".

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `ContentsRequest`/`ContentsResponse`; `contents/quickstart.md`; `reference/get-contents.md`.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:** The Contents contract is a batch read over a URL or document-id keyspace with per-item status, provenance (`source`) and billing. Section classification and link styles are properties of the extraction pipeline (D stream), not of serving.
**Outline delta:** CONFIRMS §3.1 Contents; EXTENDS it (sections, link styles, verbosity).

### F15 — Freshness semantics: `maxAgeHours`, and the default differs between `/search` and `/contents`
**Claim:** `maxAgeHours` semantics:
- **positive N (≤ 720):** use the cached copy if it is younger than N hours, else fetch live. If that fetch fails, the latest cached copy, if any, is returned "whatever its age".
- **`0`:** live content fetched within the last 60 seconds. Repeated requests for the same page inside that window "can return the same copy".
- **`-1`:** cache only.
- **Omitted, on `/contents`:** a cached copy of any age when one exists, otherwise a live fetch.
- **Omitted, on `/search`:** cached content only, of any age, unless `livecrawl` is set.

(Paraphrased from the docs, with two short quotes.) `livecrawl` maps as follows: `always`→0, `never`→−1, `fallback`→omit, `preferred`→no equivalent (the docs suggest a low value such as 1). The two parameters cannot be combined. `livecrawlTimeout` bounds the fetch and yields `CRAWL_LIVECRAWL_TIMEOUT`. `maxAgeHours` does not filter results by publication date.
**Status:** VERIFIED (docs). This **promotes** LEAD C15, C16, C17, C24 and C25 to VERIFIED on a fresh fetch. LEAD C62 (the fallback for `0` on a failed fetch) remains UNVERIFIED: the spec text puts the fallback sentence before the `0` clause, so it is ambiguous.
**Evidence class:** E2
**Evidence:** the `ContentsOptions.maxAgeHours` and `ContentsRequest.maxAgeHours` descriptions (they differ only in the "When omitted" sentence); `search/quickstart.md#content-freshness`; `contents/quickstart.md#content-freshness`; `reference/deprecations.md`; the prior corpus's LEAD claims C15–C17, C24, C25, C62.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:**
- Freshness is a **per-request policy** over a cache with a live-fetch fallback, and its default is **endpoint-dependent**: Search never live-fetches by default, Contents fills misses live.
- B1 must specify the exact state machine:
  - (cache hit & age ≤ N) → cached;
  - (else) → fetch with a deadline;
  - (fetch fail & any cache) → stale copy, labelled;
  - (fetch fail & no cache) → URL error.
- The fetch goes through the user-fetch identity (HD-11). The 60 s coalescing window for `0` is request coalescing.

**Outline delta:** CONFIRMS INV-7 (the freshness clock is fetch time) and HD-11; EXTENDS §3.3 on-demand path.

### F16 — Highlights are extractive and relevance-sized; summaries are per-page LLM calls with an optional JSON schema
**Claim:**
- **Highlights:** `true`, or `{query, maxCharacters ≤ 1,000,000 (per URL), verbosity low|medium|high (beta), dynamic (beta), numSentences (deprecated, ≈ 1,333 chars/sentence), highlightsPerUrl (ignored)}`. With bare `true`, "Exa chooses how much text to return from each result based on its relevance".
- **Dynamic Highlights:** a shared budget across the result set. It needs the header `Exa-Beta: dynamic-highlights-2026-08-28` and is "Not compatible with maxCharacters".
- **Summary:** `{query, schema}`, where `schema` returns "a JSON string matching the schema". It is billed per page.
- **Billing:** text and highlights are free on Search for the first 10 results; on `/contents` each content type is billed.

**Status:** VERIFIED. **Conflict:** the Exa 3.0 post (2026-10-19) says "Dynamic Highlights is generally available at no additional charge", but the current docs and OpenAPI still mark `dynamic` as "research preview" behind a beta header (LEAD Q38 → CONTRADICTED by the current docs on its "GA" status).
**Evidence class:** E2, E1
**Evidence:** the `ContentsOptions.highlights` schema; `search/highlights.md`; `changelog.md` 2026-08-28 and 2026-02-02; `https://exa.ai/blog/exa-3` ("With Exa 3.0, Dynamic Highlights is generally available").
**Retrieved:** 2026-11-29T20:11:35Z; 2026-11-29T20:20:44Z (exa-3)
**Implication for the spec:**
- Highlights are a **query-dependent extraction model run at request time** over cached content. This is a serving-path GPU or model stage with a token-budget allocator (per document, or shared across the set).
- Summaries are an LLM call per page.
- Both are pure functions of (page version, query, options, model version), which makes them cacheable (INV-2).

**Outline delta:** EXTENDS HD-5 (a hydrate/highlight node) and HD-9 (off-the-shelf models behind the gateway).

### F17 — Subpages moved to `/contents`; extras return links and images; PDFs are parsed
**Claim:** `contents.subpages`/`subpageTarget` on `/search` are deprecated: "Pass the result URLs to `/contents`". On `/contents`, `subpages` (≤ 100) follows links from each start URL, and `subpageTarget` prioritises sections. `extras.imageLinks` returns image URLs, and results carry `favicon` and `image`. The docs say `/contents` parses PDFs (F14).
**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `reference/deprecations.md`; `contents/quickstart.md#crawl-subpages`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Subpage crawling is a **bounded on-demand crawl** (≤ 100 pages per request) on the user-fetch identity. It needs per-request politeness accounting (HD-11).
**Outline delta:** EXTENDS §3.3 on-demand path.

### Cluster 3 — Verticals and the Library, through Search and Contents

Findings F18–F21 rested on live API calls and are omitted from the public edition (Q-51, ADR-081). The documented Library view shapes are in 01_A7 F7–F9, and the documented entity payload is in F11.

### F18 — *(omitted from the public edition)*

### F19 — *(omitted from the public edition)*

### F20 — *(omitted from the public edition)*

### F21 — *(omitted from the public edition)*

### Cluster 4 — Find Similar, Answer

### F22 — Find Similar is deprecated, with no direct replacement in Search
**Claim:** `POST /findSimilar {url (minLength 3), numResults, include/excludeDomains, published-date filters, category, excludeSourceDomain, contents, deprecated text filters}`. The operation is flagged `deprecated: true` in the OpenAPI (F1). Exa says "Search has no direct URL-similarity equivalent".

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `FindSimilarRequest`/`FindSimilarResponse`; `reference/deprecations.md#findsimilar`.
**Retrieved:** 2026-11-29T20:12:06Z
**Implication for the spec:** Find Similar is a document-to-document kNN over the stored embedding of the source URL. It is cheap and fast, with no query encoder. It is also legacy at Exa. The clone can offer it as a deprecated-compatible endpoint over the same vector index, or drop it (q-candidate).
**Outline delta:** CORRECTS §3.1 (Find Similar is "deprecated", not "Full").

### F23 — Answer: search plus an LLM, with citations, SSE streaming and a JSON-schema output
**Claim:**
- **Request:** `POST /answer {query, stream (default false), text (include citation text), model: exa|exa-pro|exa-research|exa-fast (default exa), systemPrompt, userLocation, outputSchema (JSON Schema draft-07), userIdentifier}`.
- **Response:** `{requestId, answer: string|object, citations[{title, url, publishedDate, author, id, image, favicon, text}], costDollars}`.
- **Stream chunks:** text-delta, citations, cost, error.
- **OpenAI compatibility:** `/chat/completions` with `model: "exa"` routes to `/answer`.

**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `AnswerRequest`, `AnswerResponse`, `AnswerStreamChunk`; `reference/answer.md`; `integrations/openai-sdk.md`.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:** Answer is a thin synchronous orchestration: Search → (optional contents) → LLM → citations. It shares the synthesis node with Search `outputSchema` (F12) but uses a different response shape (top-level `answer` and `citations` rather than `output.grounding`). The clone should implement one synthesis engine behind both shapes.
**Outline delta:** CONFIRMS §3.1 Answer.

### Cluster 5 — Research (removed), Agent, Connect

### F24 — Agent API: durable async runs with effort tiers, budgets, typed stop reasons, SSE and event replay
**Claim:**
- **Request:** `POST /agent/runs {query, systemPrompt, effort, input{data[], exclusion[]}, outputSchema (JSON Schema draft-07/2019-09/2020-12), previousRunId, metadata, dataSources[≤ 5], budget{maxCostDollars, maxDurationSeconds}, userIdentifier}`.
  - `effort`: `minimal | low | medium | high | xhigh | auto (default) | ultra`.
  - `maxCostDollars`: $1–100. Default caps are $5 (`auto`) and $20 (`ultra`). For fixed efforts it caps only contact enrichment.
  - `maxDurationSeconds`: 300–10,800, `ultra` only.
- **Run object:** `{id ("agent_run_…"), status: queued|running|completed|failed|cancelled, stopReason, createdAt, completedAt, request, error{type, code}, output{text, structured, grounding[{field, citations, confidence}]}, usage{agentComputeUnits, searches, emails, phoneNumbers, dataSources}, costDollars}`.
- **Stop reasons:** `schema_satisfied | budget_reached | time_limit_reached | iteration_limit_reached | token_limit_reached | stopped | error | cancelled | <open>`. "Every reason except `error` and `cancelled` means the run completed and returned what it found."
- **Operations:** create (or SSE with `Accept: text/event-stream`), get, list (cursor), cancel, **stop** (graceful: keeps the results; `high`/`xhigh`/`ultra` only), delete, and events list/replay (`Last-Event-ID`; the replay "does not continue following a running run").
- **Events:** `agent_run.created|started|completed|failed|cancelled`, plus `agent_run.source.added` and tool-progress events with a `callId`.
- **Errors:** `INVALID_OUTPUT_SCHEMA` (fail fast), `CONCURRENCY_LIMIT_REACHED`, `PREVIOUS_RUN_NOT_COMPLETED`, …
- **Over-budget metering:** an over-budget metered run "is billed the budget and each quantity … is scaled down in proportion".
- **Under ZDR:** no `previousRunId` and no stored events.
- **Typical duration:** Ultra "about 30 minutes, but can take up to three hours". The SDK pollers default to a 1 h timeout.

**Status:** VERIFIED (docs). This **promotes** LEAD C39 and C40 to VERIFIED.
**Evidence class:** E2
**Evidence:** `CreateAgentRunRequest`, `AgentRun`, `AgentStopReason`, `AgentEffort`, `AgentBudget`, `AgentUsage`, `AgentRunEvent`, `AgentError`; `agent/quickstart.md`; `agent/agent-ultra.md`; `admin/pricing.md#agent`; `admin/billing.md#agent-limits`; the prior corpus's LEAD claims C39, C40.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:** This is the concrete contract for HD-7 (a durable workflow runtime). It requires:
- an event-sourced run state with a monotonic event id (for replay);
- budget reservation and enforcement in dollars and wall-clock;
- typed graceful stop vs. hard cancel;
- continuation from a prior run;
- per-run usage accounting by component.

**Outline delta:** CONFIRMS HD-7 and INV-6; CORRECTS §3.1 ("Research / Agent" is now the Agent API only).

### F25 — The Research API is removed (410); Deep Search and Agent replace it
**Claim:** "Requests to the retired Research API (`/research/*`) return HTTP 410." The retirement was announced 2026-04-01. `exa-py` and `exa-js` still ship `research/` client modules.
**Status:** VERIFIED (docs)
**Evidence class:** E2
**Evidence:** `reference/deprecations.md#research-api`; `changelog.md` 2026-04-01; the exa-py and exa-js repository trees (`exa_py/research/*`, `src/research/*`).
**Retrieved:** 2026-11-29T20:11:35Z; 2026-11-29T20:14:40Z
**Implication for the spec:** Do not clone `/research`. Map the meta-plan's "Research / Agent (incl. Ultra)" to the Agent contract (F24).
**Outline delta:** CORRECTS §3.1.

### F26 — Exa Connect: per-run federation to partner tools inside the Agent, with ZDR eligibility per provider
**Claim:** `dataSources: [{provider}]` (≤ 5) enables all of that provider's tools in an Agent run. Nine self-serve providers are listed (Fiber.ai, Similarweb, Baselayer, Polymarket, Macrobond, Affiliate.com, Particle, Financial Datasets, Jinko), plus "additional providers" on request.
- Pricing is additive and per provider call (credits or per call). "calls that return no match are free" (Fiber.ai and Similarweb).
- A ZDR team can attach only ZDR-eligible providers (4 of 9); others return a 400 naming the provider.
- Connect is also available through MCP `agent_run`.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `agent/connect/overview.md`; `AgentDataSource`/`AgentDataSourceProvider`; `changelog.md` 2026-06-24, 2026-07-01.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Federation is a tool-registry contract on the agent plane: provider id, tool schemas, a per-call cost and a compliance-eligibility flag. It is **not** part of the corpus (01_A7 F13, HD-1).
**Outline delta:** CONFIRMS HD-1 ("Federation stays outside the corpus").

### Cluster 6 — Websets and Monitors (docs only; creation forbidden by the brief)

### F27 — Websets: durable discover → verify → enrich collections with three-valued criteria, imports, monitors and an event log
**Claim:** Websets live under `/v0/websets`. Shapes and fields:
- **Create:** `{title, search{query (≤ 5,000), count (target, default 10), entity, criteria[1–5]{description ≤ 1,000}, maxPeoplePerCompany, recall (bool → estimate), exclude[], scope[]}, import[], enrichments[], exclude[], externalId (≤ 300; 409 on duplicate), metadata}`.
- **`entity`:** one of `company | person | article | research_paper | custom{description 2–200}`, "Detected from the query when omitted". Criteria are "Generated from the query when omitted".
- **Webset `status`:** `idle | pending | running | paused`.
- **Search object:** `status created | pending | running | completed | canceled`, `progress{found, analyzed, completion 0–100, timeLeft}`, `recall{expected, reasoning}`, `criteria[{description, successRate}]`, `behavior override | append`, `costDollars` (pay-as-you-go), `canceledReason webset_deleted | webset_canceled | out_of_credits`.
- **Item:** `{id, source: search|import, sourceId, sourceEntityId, websetId, properties (typed per entity: person, company, article, research_paper, custom), evaluations[{criterion, reasoning, satisfied: yes|no|unclear, references[{title, snippet, url}]}], enrichments[{status pending|completed|canceled, format, result[], reasoning, references[], enrichmentId}]}`.
- **Enrichment:** `{description ≤ 5,000, format: text|date|number|options|email|phone|url (auto-selected if omitted), options[1–150]}`.
- **Imports (`/v0/imports`):** CSV ≤ 50 MB with an `identifier` column. The `uploadUrl` is valid for 1 hour. Statuses are `pending|processing|completed|failed|canceled`; failures are `invalid_format|invalid_file_content|missing_identifier`. An import can be used to enrich, as a search `scope`, or as an `exclude`.
- **Preview (`/v0/websets/preview`):** returns the detected entity, criteria and enrichments, or 422.
- **Events:** 19 types, from `webset.created` to `webset.export.completed`. They are retained 60 days, and are available via `/v0/events` or webhooks (HMAC-signed `Exa-Signature: t=…,v1=…`; the secret is returned once).
- **Semantics:** "`count` is a target, not a guarantee". Only items that pass every criterion become items. ZDR is "Not currently supported" for Websets.

**Status:** VERIFIED (docs). This **promotes** LEAD C32, C33, C34, C36 and C38 to VERIFIED.
**Evidence class:** E2
**Evidence:** the `CreateWebsetParameters`, `CreateWebsetSearchParameters`, `WebsetSearch`, `WebsetItem`, `WebsetItemEvaluation`, `EnrichmentResult`, `CreateEnrichmentParameters`, `WebsetEnrichmentFormat`, `CreateImportParameters`, `Import`, `EventType` and `Webhook` schemas; `websets/quickstart.md`; `websets/pricing.md`; `websets/api/events/types.md`; `admin/security/zero-data-retention.md`; prior C32–C38.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:**
- The three-valued verdict (`unclear` ≠ `no`) with references is a hard product requirement (thesis consequence 1).
- A Webset is a durable job with progress, a recall estimate, an append/override merge policy, exclusion sets and a 60-day event log. That makes it event-sourced (HD-7).
- Entity typing ties it to the KE entity model (HD-6).

**Outline delta:** CONFIRMS §3.1 Websets and HD-7; EXTENDS HD-6 (Websets entity types differ from Search entity types: `article`, `research_paper`, `custom` vs. `publication`).

### F28 — Two monitor products: Search Monitors (interval, webhook-pushed, deduplicated) and Websets Monitors (cron, ≤ daily)
**Claim:**
- **Search Monitors (`/monitors`, 2026-03-30; v2 2026-10-29):**
  - request: `{name, search{query, numResults 1–100, include/excludeDomains, contents}, trigger{type: "interval", period: "1h"…"7d", single-unit, ≥ 1 h}, outputSchema, metadata (echoed in webhooks), webhook{url (HTTPS, no localhost or private IP; redirects not followed), events[]}}`;
  - status `active | paused | disabled` (auto-disabled after 10 consecutive auth failures);
  - runs `pending|running|completed|failed|cancelled` with `failReason` (9 values);
  - the schedule is anchored to creation time with up to 30 min delay; "Monitor runs do not overlap … Exa cancels the previous run";
  - each run "drops pages the monitor has already returned, then keeps only pages that are relevant, … add new information, and match the event's timing";
  - output `{results, content, grounding}`; the `webhookSecret` is returned once; signatures are HMAC-SHA256 over `t.body`;
  - batch pause/unpause/delete with `dry_run` defaulting to true.
- **Websets Monitors (`/v0/monitors`):** `{websetId, cadence{cron (5-field; "at most once per day"), timezone}, behavior{type: "search", config{query, criteria, entity, count, behavior: append (default)}}}`.

**Status:** VERIFIED (docs)
**Evidence class:** E2, E1 (changelog)
**Evidence:** the `CreateSearchMonitorParameters`, `SearchMonitor*`, `MonitorCadence`, `MonitorBehavior`, `CreateMonitorParameters` and `BatchMonitorsRequest` schemas; `monitors/quickstart.md`; `changelog.md` 2026-03-30, 2026-10-29.
**Retrieved:** 2026-11-29T20:11:35Z–20:12:06Z
**Implication for the spec:**
- Monitors are scheduled jobs with novelty detection against the monitor's own delivery history: a per-monitor seen-set plus an LLM judge.
- Delivery is at-least-once to the webhook, with signed payloads.
- Exa's single-flight rule ("cancels the previous run") is a concurrency rule the spec must copy.

**Outline delta:** CONFIRMS §3.1 Monitors; EXTENDS HD-7 (scheduling, novelty and delivery semantics).

### Cluster 7 — Other surfaces and the platform shell

### F29 — Code context (`/context`, "Exa Code") is deprecated in favour of a Search recipe
**Claim:** "`POST /context` (Exa Code) is deprecated. Use `/search` with `contents.highlights` and assemble `results[]` into context in your application." The `tokensNum` replacement is client-side budgeting. `/context` is **absent** from the OpenAPI spec. Code and docs are now a data category of the general index ("Package registries, with precise version and release details").
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `reference/deprecations.md#context`; `search/data/code.md#migrating-from-the-context-endpoint`; `search/data/overview.md`; the path list in `exa-spec.json`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Code context is no longer a distinct product contract. It is a query class (B4) over the main index, plus a corpus-selection concern (D3: package registries and docs).
**Outline delta:** CORRECTS §3.1 ("Code context: Full but narrow" → a query class, not an endpoint).

### F30 — Snapshot: a stored-version cutoff on Search and Contents, bounded to a 5-month window self-serve
**Claim:**
- **Where:** `contents.snapshotAsOf` on `/search`, `snapshotAsOf` on `/contents`. The value is an ISO date-time, or a date (midnight UTC).
- **What it returns:** "the newest stored version at or before". Title, author, date, text, highlights and summaries all come from that version.
- **Ranking:** on Search, "the cutoff bounds content, not ranking. Exa still uses current retrieval signals".
- **Rejections:** combining it with `livecrawl`, `livecrawlTimeout`, `maxAgeHours` or `subpages` returns `INVALID_REQUEST`. Supported types are auto, fast, instant and lite, plus deep-lite if enabled; deep and deep-reasoning are not.
- **Missing versions:** `CONTENT_NOT_CACHED`.
- **Access:**
  - Developer plan: 100 requests at 10 QPS, ≤ 10 results or 1 URL per request, over a rolling 5-month window (`SNAPSHOT_TRIAL_*`);
  - Free plan: 403 `SNAPSHOT_NOT_ON_PLAN`;
  - full history (blog: "over 400 billion … spanning 2 decades"): sales only.

**Status:** VERIFIED. This **promotes** LEAD C21, C22, C23 and Q46.
**Evidence class:** E2
**Evidence:** `search/snapshot.md`; the `ContentsOptions.snapshotAsOf` description; `changelog.md` 2026-09-17; 01_A7 F22 (S-025).
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Snapshot needs version-addressable storage of page observations (INV-1), plus a "latest version ≤ t" lookup. The candidate set comes from the **current** index, so Snapshot does not freeze the index. This answers §3.1's "what else must be frozen": only content, not ranking.
**Outline delta:** CONFIRMS INV-1; answers the §3.1 Snapshot design question (Exa freezes content only).

### F31 — Batch API (beta, Enterprise): async JSONL over `/search` and `/agent/runs`
**Claim:** `POST /batches` requires the header `Exa-Beta: batches-2026-06-06`. Each item is `{customId, POST /search | /agent/runs}`. Batch statuses are `in_progress | completed | cancelling | cancelled | expired`. Results come back as a presigned short-lived `resultsUrl` (JSONL, one line per `customId` with either a `response` or an `error`), plus `expiresAt`. Listing is cursor-based. The API is available only after Enterprise enablement.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `batch/quickstart.md`; `/batches*` in `exa-spec.json`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** An optional C2-tier offline lane. It reuses the durable-job runtime and object storage for results.
**Outline delta:** EXTENDS §3.1 (a new surface).

### F32 — OpenAI-compatible façades: `/chat/completions` → Answer and `/responses` → Agent
**Claim:**
- `/chat/completions` (`model: exa`) routes to `/answer`.
- `/responses` (`model: exa-agent`) exposes Agent runs in three modes: synchronous (blocking), streaming (Responses SSE events, `sequence_number`, no `[DONE]`) and `background: true` (poll `GET /responses/{id}`; cancel). It also takes `reasoning.effort` (the same seven levels) and `previous_response_id`.
- `high`/`xhigh`/`ultra` synchronous requests return 400. `/responses` has no `budget` field.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `integrations/openai-sdk.md`; `agent/agent-ultra.md`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Façades over the same engines. They are out of the core scope (thin shell, Q-4).
**Outline delta:** EXTENDS §3.1 (platform shell).

### F33 — Hosted MCP server: four tools, three auth modes, and a resumable long-running agent tool
**Claim:**
- **Server:** `https://mcp.exa.ai/mcp`. It is open source (`exa-labs/exa-mcp-server`), with a local npm package.
- **Tools:** `web_search_exa` and `web_fetch_exa` (on by default); `web_search_advanced_exa` (opt-in; exposes filters, highlights, `maxAgeHours`, subpages…); `agent_run` (on by default when authenticated). A `?tools=` list replaces the defaults.
- **Auth:** keyless (free rate limit; IPv4 direct only), OAuth (`?login`), or the `x-api-key` header. The 2026-02-02 changelog gives the free tier as "3 QPS and 150 calls/day".
- **Long runs:** an `agent_run` that outlasts an MCP call returns `status: "running"` with an `id`, and the client resumes with `runId`.
- **Search tool shape:** the recommended `objective` tool parameter is used verbatim by the MCP server.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `get-started/exa-mcp.md`; `https://exa.ai/auth.md`; `changelog.md` 2026-02-02, 2026-07-01; `search/best-practices.md#pass-the-objective-from-agents`.
**Retrieved:** 2026-11-29T20:11:35Z; 2026-11-29T20:14:33Z
**Implication for the spec:** MCP is a thin adapter. Its one non-trivial contract is **resumable long-running tool calls** keyed by run id, which reuses F24.
**Outline delta:** EXTENDS §3.1 (platform shell).

### F34 — SDKs (Python and JS, v2.29.0): sync and async, typed, with per-request timeout and cancellation; no automatic retry found
**Claim:** `exa-py` and `exa-js` are both at 2.29.0. Python offers `Exa` and `AsyncExa` (Python ≥ 3.9) and the `ExaTimeoutError` class. JS ships TypeScript types, `timeout` and `AbortSignal`. Both have polling helpers (`poll_until_finished`, `wait_until_idle`; 1 h default timeout), `warnings` logging (≥ 2.26.0) and tool-calling helpers (OpenAI and Anthropic `web_search`). A grep of `api.py`, `request_options.py`, `errors.py`, `index.ts` and `request-options.ts` for `retry/retries/backoff` found **no automatic retry logic**.
**Status:** VERIFIED for the shape. "No retries" is UNVERIFIED as a universal claim (only those five files were read), so treat it as "not found".
**Evidence class:** E2 (docs), E4-like (SDK source)
**Evidence:** `sdks/quickstart.md`; `https://raw.githubusercontent.com/exa-labs/exa-py/HEAD/{exa_py/api.py, exa_py/request_options.py, exa_py/errors.py, pyproject.toml}`; `https://raw.githubusercontent.com/exa-labs/exa-js/HEAD/{src/index.ts, src/request-options.ts, package.json}`; the GitHub tree API for both repositories.
**Retrieved:** 2026-11-29T20:11:35Z; 2026-11-29T20:14:40Z–20:14:54Z
**Implication for the spec:** Clients own retries. The server contract must therefore make retries safe:
- 503 is "not processed and is not billed";
- reads are idempotent;
- job creation should accept an idempotency key (`externalId` exists for Websets; nothing comparable is documented for Agent runs, which is a gap the clone should close; see REQ-A3-12).

**Outline delta:** EXTENDS INV-2 (idempotent effects) to the API edge.

### F35 — ZDR and HIPAA are per-team modes that remove features rather than add them
**Claim:**
- **ZDR:** Growth and Enterprise only, per team. Available on Search, Contents, Agent and Answer; **not** on Websets. On Agent it disables `previousRunId` and event replay and restricts Connect providers. `userIdentifier` "is retained even when your team has Zero Data Retention enabled".
- **HIPAA:** Enterprise, set per request with `compliance: "hipaa"` on `/search` and `/contents` only. It requires cache-only retrieval (lite/fast/instant; text or highlights, no summary; no live fetch), otherwise `400`. A non-enabled team gets `403 FEATURE_DISABLED`.
- **SOC 2 Type II.** Sanctioned regions are blocked at the Cloudflare WAF, which can return a non-JSON block page.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `admin/security/zero-data-retention.md`; `admin/security/hipaa.md`; `admin/security/overview.md`; `agent/connect/overview.md#zero-data-retention`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Compliance modes are **capability restrictions** enforced at request validation. Under HIPAA, no live fetch and no LLM summary means no PHI leaves the serving tier to third parties. Retention is a per-tenant policy flag on every log and event store (E5 removal, J stream).
**Outline delta:** EXTENDS §3.1 (platform shell) and INV-4 (retention policy dominates the event stores).

### F36 — EU residency: a separate region endpoint, region-locked keys, a refuse-not-fallback policy, Search and Contents only
**Claim:** The EU post (2026-11-13) says, in paraphrase:
- the region is reached at `api.eu.exa.ai` and hosted in AWS Stockholm (eu-north-1), with the main web index replicated into the EU;
- it serves the Search and Contents endpoints, with the `auto` and `lite` types only;
- every EU team runs with zero data retention by default, and an EU team's key works only on the EU endpoint;
- requests that cannot be served in the EU are refused, "with no silent fallback to the US".

**Status:** VERIFIED (blog)
**Evidence class:** E1
**Evidence:** `https://exa.ai/blog/eu-data-residency` (S-024, re-fetched).
**Retrieved:** 2026-11-29T20:20:02Z
**Implication for the spec:** This is exactly HD-10's "residency is a serving-tier variant": replicated read regions with a subset of surfaces and tiers, region-pinned credentials, fail-closed routing and region headers on every response.
**Outline delta:** CONFIRMS HD-10 and CL-013; EXTENDS it (fail-closed, key pinning, surface subset).

### F37 — 2026 changelog highlights (dated)
**Claim:**

| Date | Change |
|---|---|
| 01-21 | Company search (fine-tuned retriever + entity matching; typed company data) |
| 02-02 | `maxAgeHours` replaces `livecrawl`; highlights `maxCharacters`; MCP free tier |
| 02-05 | Instant (< 150 ms) |
| 03-03 | Pricing: contents for the first 10 results free |
| 03-04 | Deep revamp + `deep-reasoning` + `outputSchema` with `grounding` |
| 03-30 | Monitors |
| 04-01 | `/research` retired; `resolvedSearchType` / `highlightScores` removed; crawl dates ignored |
| 04-28 | Google Cloud grounding |
| 06-16 | Agent API |
| 06-24 | Connect |
| 07-01 | Agent in MCP |
| 07-23 | Publications (350M) + `publication` category; `pdf`, `github`, `tweet` categories deprecated |
| 08-28 | Dynamic Highlights (research preview) |
| 09-17 | Snapshot (research preview) |
| 09-24 | Agent Ultra |
| 10-05 | Places (211M) |
| 10-19 | Lite + recommended types + warnings and notices (Exa 3.0) |
| 10-29 | Monitors v2 ($15 → $2 / 1k; full-index coverage); Podcasts |
| 11-13 | EU |

**Status:** VERIFIED
**Evidence class:** E2/E1
**Evidence:** `https://exa.ai/docs/changelog.md`.
**Retrieved:** 2026-11-29T20:11:35Z
**Implication for the spec:** Contract churn is high: 19 dated changes in 11 months, several of them removals. The clone's API needs explicit lifecycle states and machine-readable deprecation (F1, F6, F22). A4 owns the disclosure chronology. This table covers product contracts only.
**Outline delta:** EXTENDS §3.1 (lifecycle as a first-class contract).

### Cluster 8 — Comparison with adjacent "search APIs for AI"

### F38 — Adjacent vendors offer a similar surface set; most freshness and entity controls are now table stakes
**Claim:** Each of the six vendors read offers search plus extraction. Five of the six have an async research or agent job. Four have freshness-age controls with Exa-like semantics. Three have point-in-time snapshots. Three have scheduled monitors. Entity-typed people and company search exists at Parallel (FindAll / Entity Search) and Perplexity (`search_type: people`).

The **Exa-distinctive** elements are:
- (a) typed `entities[]` with stable ids and schema versions joined onto ordinary web results (F11);
- (b) materialised entity pages (the Library) as addressable documents in the same index;
- (c) Websets' three-valued per-criterion verification with references, as a persistent collection;
- (d) `notices` that disclose query relaxation;
- (e) find-similar by URL (being retired).

**Status:** PARTIALLY VERIFIED (vendor docs were read at reference or index level)
**Evidence class:** E2 (vendor docs) + E5 (classification)
**Evidence:** the comparison table below; sources S-A3-40…49.
**Retrieved:** 2026-11-29T20:15:13Z–20:16:41Z
**Implication for the spec:**
- The table-stakes features must be at least competitive: tiers, filters, highlights, freshness age, snapshot, async research, monitors, structured output, MCP.
- Design depth should concentrate on the Exa-specific ones: the entity-joined index, the Library view shapes and verified collections.

**Outline delta:** EXTENDS §2.3 ("Generic vs. vertical") and §5.2 stream 4.

## Clone-target contract matrix (as of 2026-11-29)

Fidelity terms: **exact** = the same wire contract (names, defaults, limits, errors). **compatible** = the same semantics and field names accepted, while limits, internals or optional fields may differ. **extended** = we add documented behaviour beyond Exa. **omitted** = not cloned (accepted with a warning, or 404/410). These are preliminary suggestions; B1 decides.

| Surface | Operation | Key params & semantics | Response essentials | Freshness semantics | Latency / cost tier | Async? | Preliminary fidelity (reason) |
|---|---|---|---|---|---|---|---|
| Search | `POST /search` (`auto`) | `query`; `numResults` 1–100 (default 10, no pagination); include/exclude domains (host, path prefix, `*.`; ≤ 1,200); published-date range; `category`; `userLocation`; `moderation`; `objective`; `userIdentifier`; inline `contents` | `requestId`, `results[{title, url, id, publishedDate, author, image, favicon, text?, highlights?, summary?, entities?, extras?}]`, `searchTime`, `costDollars`, `warnings?`, `notices?` | default: cache-only (any age); `contents.maxAgeHours` per F15; `snapshotAsOf` | ~1 s; $7/1k incl. 10 results | no | **exact** (core contract; field names and limits are cheap to match, and agents depend on them) |
| Search | `type: lite` | closed allow-list; anything else → 400 naming the field | same shape | cache-only by construction; rejects `maxAgeHours` | ~200 ms; $4/1k | no | **exact** (the capability-profile tier is a clean routing contract) |
| Search | `type: deep-lite / deep` | + `additionalQueries` ≤ 10, `systemPrompt`; bounded research loop | same + `output` if schema | as auto | ~4 s / 4–15 s; $12/1k | no (sync) | **compatible** (the loop is internal; the step and deadline budget are ours) |
| Search | legacy `instant/fast/deep-reasoning` | aliases | same | as auto | — | no | **compatible** (accept as aliases of lite/lite/deep with a warning) |
| Search | `outputSchema` (+ `stream`) | `text` or `object` (≤ 10 props, ≤ 2 levels); not on lite | `output{content, grounding[{field, citations, confidence}]}`; SSE chunks incl. `stream-reset`, `done`, `[DONE]` | as the type | +~2 s | streaming | **compatible** (schema limits may differ; grounding shape exact) |
| Search | `category` + `entities` | company, people, publication, news, personal site, financial report; per-category filter matrix (400 if unsupported) | `entities[{id (stable), type, version, properties}]` | as the type | as the type | no | **compatible → extended** (the clone also documents `place` and product-listing entities, beyond the documented union) |
| Search | deprecated `includeText/excludeText`, `context`, `subpages` on search, crawl dates | accepted | `IGNORED_FIELD` warning or legacy behaviour | — | — | — | **omitted** (accept and warn; exact-phrase checks are client-side per Exa's own advice) |
| Contents | `POST /contents` | `urls` or `ids` (≤ 100); top-level `text{maxCharacters, includeHtmlTags, linkStyle, verbosity, include/excludeSections}`, `highlights`, `summary{query, schema}`, `extras`, `subpages` ≤ 100, `subpageTarget` | `results[]`, `statuses[{id, status, source: cached\|crawled, error{tag, httpStatusCode}}]`, `costDollars` (per page × content type) | default: cache, else live fetch; `maxAgeHours` −1/0/N ≤ 720; `livecrawlTimeout` ≤ 90 s; stale fallback on fetch failure; `snapshotAsOf` (no live) | 100 QPS; $1/1k pages per type | no | **exact** (the freshness state machine is the product; per-URL status is essential) |
| Contents | highlights / Dynamic Highlights | bare `true` = relevance-sized; `maxCharacters`; `dynamic` (beta header) | `highlights[]` | as Contents | included on Search ≤ 10 | no | **compatible** (extractive selection via off-the-shelf models, HD-9; the beta header is optional) |
| Snapshot | `snapshotAsOf` on Search / Contents | ISO instant; newest stored version ≤ t; rejects live-fetch options; candidates from the current index | as normal; `CONTENT_NOT_CACHED` | content frozen, ranking not | as the type | no | **compatible** (contract only per §3.1; window and access are our policy) |
| Find Similar | `POST /findSimilar` (deprecated) | `url`, filters, `excludeSourceDomain`, `category`, `contents` | results per `FindSimilarResponse`; deprecated operation | as Search | — | no | **compatible-deprecated** (cheap kNN on the stored doc vector) or **omitted**; q-candidate |
| Answer | `POST /answer` | `query`, `stream`, `text`, `model` (exa, exa-pro, exa-research, exa-fast), `systemPrompt`, `userLocation`, `outputSchema` | `answer` (string\|object), `citations[]`, `costDollars`; SSE | as Search | $5/1k | streaming | **compatible** (one synthesis engine shared with Search `outputSchema`; model names are ours) |
| Agent | `POST /agent/runs` (+ get, list, cancel, stop, delete, events) | `query`, `effort` (7 levels), `outputSchema`, `input{data, exclusion}`, `previousRunId`, `dataSources` ≤ 5, `budget{maxCostDollars, maxDurationSeconds}`, `metadata` | run `{status, stopReason, output{text, structured, grounding}, usage, costDollars}`; SSE events; replay with `Last-Event-ID` | uses Search internally | fixed $0.012–1.00, or metered (ACU + $0.005/search); 50 concurrent | **yes** (durable) | **compatible** (the core of HD-7; effort names, stop reasons and event names exact) |
| Research | `/research/*` | removed | 410 | — | — | — | **omitted** (Exa removed it) |
| Connect | `dataSources[{provider}]` | per-run federated partner tools; ZDR eligibility per provider | `usage.dataSources`, cost per provider | partner-live | pass-through | inside Agent | **extended-stub** (define the tool-registry contract; ship 0–1 demo providers) |
| Websets | `/v0/websets` (+ searches, items, enrichments, imports, preview, cancel) | `search{query, count (target), entity, criteria 1–5, recall, scope, exclude, behavior append\|override}`, enrichments (7 formats), CSV imports ≤ 50 MB, `externalId` (409) | items with `evaluations[{criterion, satisfied: yes\|no\|unclear, reasoning, references}]`, `enrichments[]`; search `progress`, `recall`, `costDollars` | live web + index | ACU + $5/1k searches; 20 QPS | **yes** (durable) | **compatible** (three-valued verification and references exact) |
| Websets events | `/v0/events`, `/v0/webhooks` | 19 event types; 60-day retention; HMAC `Exa-Signature` | `{id, type, data, createdAt}` | — | — | push + pull | **compatible** |
| Monitors (search) | `/monitors` (+ trigger, runs, batch) | `search{query, numResults, domains, contents}`, `trigger{interval ≥ 1 h}`, `outputSchema`, webhook (HTTPS, no private IPs) | run `{status, output{results, content, grounding}, failReason}` | each run: time window matched to cadence; dedup vs. the monitor's history | $2/1k runs | **yes** (scheduled) | **compatible** (single-flight and dedup semantics exact) |
| Monitors (Websets) | `/v0/monitors` | cron ≤ daily, timezone, `behavior{type: search, config}` | run objects | — | — | yes | **compatible** |
| Code context | `/context` | deprecated; not in the spec | — | — | — | — | **omitted** as an endpoint; kept as a query class (B4) and a recipe |
| Batch | `/batches` (beta) | `Exa-Beta` header; items = `/search` or `/agent/runs` with `customId` | JSONL via a presigned `resultsUrl` | — | — | yes | **omitted** in C0; a C2 candidate |
| OpenAI façades | `/chat/completions`, `/responses` | → Answer / Agent | OpenAI shapes | — | — | `/responses` background | **omitted** (thin shell, Q-4) |
| MCP | `mcp.exa.ai/mcp` | 4 tools; keyless/OAuth/key; resumable `agent_run` | MCP tool results | — | free tier 3 QPS / 150/day | resumable | **compatible-thin** (search, fetch, agent tools only) |
| SDKs | exa-py / exa-js 2.29.0 | sync + async, types, timeout/abort, pollers | — | — | — | helpers | **omitted** (generate from our OpenAPI; not a design topic) |
| Auth & keys | headers; `/api-keys` (team mgmt) | team keys; per-key `rateLimit`, `budgetCents`; rotate with grace | errors 401/402/403 | — | — | — | **compatible-thin** |
| Payments | x402 / MPP on `/search`, `/contents` | keyless pay-per-request | 402 challenge | — | — | — | **omitted** |
| Quotas & limits | per-team QPS by endpoint class; agent concurrency 50; queue headers | — | `x-exa-queued`, `x-exa-queue-ms`, 429 + `Retry-After` | — | — | — | **compatible** (queue-then-reject admission is a design topic) |
| ZDR / HIPAA | team flag / `compliance: "hipaa"` | ZDR: no retention, feature removals; HIPAA: cache-only, no summary | 400/403 on incompatible options | HIPAA: no live fetch | — | — | **compatible** (ZDR); **omitted** (HIPAA, beyond a validation profile) |
| EU residency | `api.eu.exa.ai` | region-locked keys; Search + Contents (auto, lite); ZDR default; refuse, never fall back | region headers | replicated index | ~100 ms saved in the EU | — | **compatible** at contract level (the HD-10 variant) |
| Errors | all | `{requestId, error, tag}`; open tag set; per-URL statuses in a 200 | `x-request-id` | — | 503 not billed | — | **exact** |

## Comparison: adjacent "search APIs for AI" (docs as of 2026-11-29)

| Vendor | Surfaces (endpoints) | Freshness controls | Content / extraction | Structured / entity features | Async research / jobs |
|---|---|---|---|---|---|
| **Exa** | search (lite/auto/deep-lite/deep), contents, answer, agent, websets, monitors, findSimilar (dep.), batch, MCP | `maxAgeHours` −1/0/N ≤ 720 with stale fallback; `snapshotAsOf` (5-month self-serve) | markdown text, section filters, link styles, query highlights (dynamic, beta), per-page LLM summary with a JSON schema, subpages, extras | typed `entities[]` (company/person/publication) with stable ids; categories routed to vertical indexes (01_A7 F10); `outputSchema` with field grounding | Agent runs (7 efforts, budgets, stop reasons, SSE, replay); Websets; Monitors |
| **Tavily** | search, extract, crawl, map, research (+ status, streaming), usage, logs | `max_age_hours` −1/0/1–720 (unset = cached + live as needed); `time_range`, start/end date | `search_depth` advanced/basic/fast/ultra-fast; `chunks_per_source` ≤ 3; `include_raw_content` markdown/text; `exact_match`; `include_answer` | `topic` general/news/finance; research `output_schema` | Research task (`model`, `stream`, `output_schema`, `citation_format`) |
| **Parallel** | search (turbo/fast/basic/advanced), extract, task (processors lite…ultra8x), responses, FindAll, entity search, monitor, images, places, shopping, flights, hotels | `fetch_policy.max_age_seconds` (search defaults to the index, no live fetch); `source_policy.after_date`; Snapshot `as_of` (sales-gated) | excerpts, `max_chars_total`; extract with full content | FindAll entity discovery + enrichments + candidates; entity search (people/company); task output schemas with "research basis" (citations, confidence) | Task runs (SSE, webhooks, groups); FindAll; Monitor (incl. snapshot monitors); EU endpoint (basic mode only) |
| **Perplexity** | search (web/fast/people), context, agent (background, batch), embeddings, monitors (search/page/agent) | Context `max_age_seconds` (default 2 days, ≤ 2 years; `0` = live; `cache_only`); search recency and date filters; `snapshot_as_of` ≤ 365 days ("Time Machine") | context: markdown, html, links, query highlights; criteria scoring (yes/no per page) | `search_type: people` index; Agent structured outputs | Agent background mode (poll, stream, reconnect, cancel); Batch; Monitors |
| **Brave** | web, news, video, image, place search; LLM Context; Answers; autosuggest; spellcheck | `freshness` = page-age filter (pd/pw/…); no cache-age control seen | LLM Context: pre-extracted ranked "smart chunks" with token and URL budgets | Goggles re-ranking; local POIs (200M+ places); rich results | none seen |
| **Firecrawl** | scrape, batch scrape, crawl, map, extract (LLM), agent, search (+ developer/gov/research indexes), monitor, interact (browser), parse | scrape `maxAge` ms (default 2 days, soft max 7 days); `minAge`; `storeInCache`; search `tbs` time ranges | formats incl. markdown/html/screenshot; `onlyMainContent`; actions; PDF/file parse; `zeroDataRetention` flag | `/extract` and agent with schemas; search `categories` developer/gov/research/pdf | crawl, batch, extract and agent jobs (async, polled); monitor checks |
| **Linkup** (index-level read only) | search (4 depths; outputs: sources, sourced answer, structured JSON), fetch, research (async), tasks (batch), extract (closed beta) | — (not established from the index) | fetch: markdown, HTML or PDF, optional typed JSON; JS rendering | structured output; premium licensed sources | research tasks (async, polled); tasks batch wrapper |

### Table stakes vs. Exa-specific (E5 classification over the table)

| Capability | Who has it | Classification | Spec consequence |
|---|---|---|---|
| Search + URL extraction in one product | all 7 | **table stakes** | C0 |
| Latency/quality tiers on search | Exa, Tavily, Parallel, Perplexity | **table stakes** | C0 (HD-12 compute tiers) |
| Query-relevant excerpts (highlights or chunks) | Exa, Tavily, Parallel, Perplexity, Brave | **table stakes** | C0 |
| Domain include/exclude; date filters; country localisation | all | **table stakes** | C0 |
| Cache-age freshness control with live fetch (`max_age`) | Exa, Tavily, Parallel, Perplexity, Firecrawl | **table stakes** (semantics nearly identical across vendors) | C0, exact semantics (F15) |
| Point-in-time snapshot | Exa, Parallel, Perplexity | **emerging stakes** | C1 contract |
| Async research job with output schema + citations | Exa, Tavily, Parallel, Perplexity, Firecrawl, Linkup | **table stakes** | C0 (HD-7) |
| Scheduled monitors with webhooks | Exa, Parallel, Perplexity, Firecrawl | **emerging stakes** | C1 |
| Synthesised answer with citations | Exa, Tavily (`include_answer`), Brave, Perplexity, Linkup | **table stakes** | C0 |
| Structured output with **field-level** grounding and confidence | Exa (Search, Agent, Monitors), Parallel (research basis) | **differentiating** | C0 (INV-5) |
| People/company **entity search** | Exa, Parallel, Perplexity (people) | **emerging stakes** | C0 via the KE (HD-1, HD-6) |
| **Typed entities with stable ids and schema versions joined onto web results** | Exa | **Exa-specific** | C0. The lead differentiator (F11) |
| **Materialised entity pages in the same index (Library) + render-on-request and ephemeral listing documents** | Exa (Brave/Parallel have places/flights as separate endpoints) | **Exa-specific (as a single-surface design)** | C0 view shapes (a)–(d) (01_A7 F7–F9) |
| **Persistent verified collections with three-valued per-criterion evidence** | Exa Websets (Parallel FindAll is the closest) | **Exa-specific (shared with Parallel)** | C0 (F27) |
| Developer `warnings` vs. model `notices` (relaxation disclosure) | Exa | **Exa-specific** | C0 (cheap; supports INV-5) |
| Find-similar by URL | Exa (deprecated) | **Exa-specific, being retired** | C1 / omit (q-candidate) |
| Site crawl/map, browser actions | Tavily, Firecrawl, Parallel | **not an Exa surface** | non-goal beyond `subpages` |

## Probe log

*(omitted from the public edition: the log recorded live API calls; Q-51, ADR-081)*

## Open questions

1. **Entity-id stability across re-indexing** (residual of OQ-006). The docs call the entity id "Stable" but do not say across what. *Hedge:* the spec defines `entities[].id` as a canonical entity-page URL with a stability guarantee across releases (our invariant). *Resolver:* an F-stream design note.
2. *(omitted from the public edition)*
3. **The `maxAgeHours: 0` fetch-failure fallback** (LEAD C62) is still ambiguous in the spec text. *Hedge:* our contract states it explicitly: `0` never returns a stale copy; it errors with `CRAWL_LIVECRAWL_TIMEOUT` or `CRAWL_*`. That is a deliberate choice, **compatible** but stricter.
4. **Is `category` "legacy" or first-class?** Exa's docs disagree (F10). *Hedge:* treat it as first-class routing in our spec (it carries the entity contract) and track Exa's direction in the delta round.
5. **Dynamic Highlights: GA or beta?** The blog and docs conflict (F16). *Hedge:* compatible, header optional.
6. **Which clock does `publishedDate` name** on entity pages and render-on-request documents? *Resolver:* B1 / INV-7.
7. **Documented vs. undocumented behaviour:** is the clone target the documented contract only, or also behaviour the docs do not state? **§Q candidate.**
8. **Fidelity for deprecated or removed surfaces** (findSimilar, `/context`, `/research`, legacy types, `livecrawl`, text filters). **§Q candidate** (see `q_candidates`).
9. **Platform-shell scope under Q-4 ⚑:** Batch, OpenAI façades, x402/MPP, team-management API, HIPAA. **§Q candidate.**
10. **Competitor rows were read at reference or index level.** Linkup was read at index level only. If B1 leans on a "table stakes" call for a specific parameter, it should re-read that vendor's reference page.

## Spec requirements emitted

1. **REQ-A3-01 (MUST)** The clone publishes an OpenAPI 3.1 contract with per-operation and per-value lifecycle states (stable/beta/legacy/deprecated/removed) and named replacements. *Acceptance:* the spec repo contains a validating OpenAPI file, and every deprecated field has `x-*-replacement` (F1, F37).
2. **REQ-A3-02 (MUST)** All errors use `{requestId, error, tag}` with an open tag set, and every response carries `x-request-id`. Validation errors name the offending field (JSON Pointer or path). *Acceptance:* contract tests for 400/401/402/403/404/409/422/429/500/503/504 (F3).
3. **REQ-A3-03 (MUST)** `/search` implements F7's parameter set with Exa's names, defaults and limits (`numResults` 1–100, default 10, no pagination; domain matcher = host | host+path-prefix | `*.`wildcard; ≤ 1,200 entries). *Acceptance:* a test against a hand-written compatibility table of F7's documented parameters shows only the declared deltas; Exa's OpenAPI file is read as documentation and never vendored (F1).
4. **REQ-A3-04 (MUST)** Search types `lite`, `auto`, `deep-lite` and `deep` exist. `lite` enforces a closed parameter allow-list (400 naming each unsupported field; `null` = unset) and is cache-only. Legacy names alias to their replacements with a warning. *Acceptance:* a table-driven test over the allow-list (F8, F9).
5. **REQ-A3-05 (MUST)** Responses include `warnings[]` (developer; `IGNORED_FIELD`) and `notices[]` (model; `RESTRICTIONS_RELAXED` with `details.relaxed[]`) whenever a field is ignored or a query operator is relaxed. Neither changes the status code. *Acceptance:* tests for an ignored field and for a relaxed query operator (F6).
6. **REQ-A3-06 (MUST)** The `/contents` freshness state machine is specified exactly:
   - omitted: cache, else live;
   - `-1`: cache-only;
   - `0`: fetched ≤ 60 s ago, coalesced;
   - `N` ≤ 720: cache if age ≤ N h, else live with stale fallback;
   - `livecrawlTimeout` ≤ 90 s;
   - `/search` default: cache-only.

   *Acceptance:* a state-transition table in B1 plus tests for each cell, including the fetch-failure cells (F15).
7. **REQ-A3-07 (MUST)** `/contents` returns a per-URL `statuses[]` entry with `status`, `source` (cached|crawled|rendered — the last is an *extension* for render-on-request pages) and `error{tag, httpStatusCode}`. The request succeeds when individual URLs fail, and failed URLs are not billed. *Acceptance:* a mixed-batch test (F14).
8. **REQ-A3-08 (MUST)** Entity-backed results carry `entities[{id, type, version, properties}]`, where `id` is the canonical entity-page URL, which is also re-fetchable via `/contents`. The entity union documents every type the clone returns (company, person, publication, place, …). *Acceptance:* round-trip test: search → `entities[].id` → `/contents` returns that entity (F11; 01_A7 F7).
9. **REQ-A3-09 (MUST)** Category routing declares a per-index filter-capability matrix and rejects unsupported filters with a 400 explaining the index's limits. *Acceptance:* matrix in B1 plus a rejection test per category (F10).
10. **REQ-A3-10 (MUST)** Search `outputSchema` synthesis returns `output.content` and per-field `grounding[{field, citations, confidence}]`. Streaming uses typed SSE chunks including `stream-reset` and a terminal `done` with cost. *Acceptance:* a stream-conformance test, including the reset handling (F12).
11. **REQ-A3-11 (MUST)** The Agent run contract implements:
    - the seven `effort` values;
    - `budget{maxCostDollars, maxDurationSeconds}` with proportional billing at the cap;
    - the open `stopReason` enum with Exa's eight values;
    - graceful `stop` distinct from `cancel`;
    - `previousRunId`;
    - SSE create and stored-event replay with `Last-Event-ID`;
    - a concurrency limit enforced separately from QPS.

    *Acceptance:* a lifecycle test suite covering every terminal state (F24).
12. **REQ-A3-12 (SHOULD)** Every job-creating endpoint (Agent run, Webset, Monitor, Batch) accepts a client idempotency key (Websets' `externalId` → 409 generalised). *Acceptance:* a duplicate create returns the existing resource or 409. The clone **extends** Exa here, because no retry logic was found in the SDK files read (F34, F27).
13. **REQ-A3-13 (MUST)** Websets verification is three-valued (`yes|no|unclear`), with reasoning and references for each criterion. Only all-`yes` candidates become items, and `count` is a target. *Acceptance:* item schema test plus a target-not-reached completion test (F27).
14. **REQ-A3-14 (MUST)** Monitors are single-flight, deduplicate against the monitor's own delivery history and deliver signed (HMAC `t=…,v1=…`) at-least-once webhooks to public HTTPS targets only, with no redirects followed. *Acceptance:* overlap and dedup tests plus a signature-verification fixture (F28).
15. **REQ-A3-15 (MUST)** Snapshot (`snapshotAsOf`) returns the newest stored version ≤ t, never live-fetches, and rejects live-fetch options with `INVALID_REQUEST`. The spec states that ranking is not frozen. *Acceptance:* tests on a versioned fixture corpus (F30).
16. **REQ-A3-16 (MUST)** Every response returns a `costDollars` estimate, itemised by the F5 units, and a 503 shed request is neither processed nor billed. *Acceptance:* a metering test matrix (F5, F3).
17. **REQ-A3-17 (MUST)** Admission control is a per-team, per-endpoint-class QPS limit with queue-before-reject, reported in `x-*-queued` and `x-*-queue-ms`, and 429 + `Retry-After` when rejected. Polling GETs on jobs are exempt. *Acceptance:* a load test showing queue then reject (F4).
18. **REQ-A3-18** — removed (Q-43(c), EU de-scope)
19. **REQ-A3-19 (SHOULD)** Compliance modes (ZDR; a HIPAA-like profile) are validation profiles that disable features (live fetch, LLM summaries, stored events, continuation) rather than separate code paths. *Acceptance:* the profile × option matrix rejects every incompatible option (F35).
20. **REQ-A3-20 (MAY)** Find Similar is offered as a deprecated-compatible endpoint over the stored document vector if B1 keeps it. *Acceptance:* responses validate against the clone's documented `FindSimilarResponse` shape (F22).

## Register deltas

### Sources (provisional ids)

- S-A3-01 · Exa docs index (llms.txt) · doc · exa · E2 · rolling · 2026-11-29 · https://exa.ai/docs/llms.txt · read
- S-A3-02 · Exa Public API OpenAPI 3.1 v2.0.0 (yaml + json) · spec · exa · E2 · rolling · 2026-11-29 · https://exa.ai/docs/exa-spec.json ; https://exa.ai/docs/exa-spec.yaml · read
- S-A3-03 · Exa Team Management OpenAPI · spec · exa · E2 · rolling · 2026-11-29 · https://exa.ai/docs/team-management-spec.yaml · read
- S-016 (existing) · Search API reference · re-read 2026-11-29 · https://exa.ai/docs/reference/search.md
- S-A3-04 · Contents API reference · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/reference/get-contents.md · read
- S-017 (existing) · Contents quickstart · re-read · https://exa.ai/docs/contents/quickstart.md
- S-A3-05 · Answer reference · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/reference/answer.md · read
- S-A3-06 · API Deprecations · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/reference/deprecations.md · read
- S-A3-07 · Changelog · doc · exa · E2/E1 · entries 2024-12-11…2026-11-13 · 2026-11-29 · https://exa.ai/docs/changelog.md · read
- S-A3-08 · Pricing · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/admin/pricing.md · read
- S-A3-09 · Billing and Rate Limits · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/admin/billing.md · read
- S-A3-10 · Error Codes · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/admin/error-codes.md · read
- S-A3-11 · Security overview; ZDR; HIPAA; Content policy · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/admin/security/overview.md ; …/zero-data-retention.md ; …/hipaa.md ; https://exa.ai/docs/reference/content-policy.md · read
- S-A3-12 · Search quickstart, Deep Search, Highlights, Best practices · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/search/{quickstart,deep-search,highlights,best-practices}.md · read
- S-025 (existing) · Snapshot docs · re-read 2026-11-29 · https://exa.ai/docs/search/snapshot.md
- S-A3-13 · Data index docs (overview, companies-people, code, sports-weather-places) · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/search/data/{overview,companies-people,code,sports-weather-places}.md · read
- S-A3-14 · Agent quickstart, best practices, Agent Ultra; Agent API reference pages · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/agent/{quickstart,best-practices,agent-ultra}.md ; https://exa.ai/docs/reference/agent-api/{create-a-run,get-a-run,list-run-events,stop-a-run}.md · read
- S-027 (existing) · Exa Connect overview · re-read 2026-11-29 · https://exa.ai/docs/agent/connect/overview.md
- S-A3-15 · Monitors quickstart + reference · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/monitors/quickstart.md ; https://exa.ai/docs/reference/monitors/create-a-monitor.md · read
- S-A3-16 · Batch API quickstart + reference · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/batch/quickstart.md ; https://exa.ai/docs/reference/batches/create-a-batch.md · read
- S-015 (existing) · Websets quickstart · re-read; plus S-A3-17 · Websets pricing, imports guide, event types, create-webset / item / search / enrichment / import / monitor / webhook-signature / preview / team-info references · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/websets/… (14 pages listed in this note) · read
- S-A3-18 · SDK quickstart · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/sdks/quickstart.md · read
- S-A3-19 · exa-py source (api.py, request_options.py, errors.py, pyproject 2.29.0) · repo · exa · E2 · HEAD · 2026-11-29 · https://github.com/exa-labs/exa-py · read (5 files + tree)
- S-A3-20 · exa-js source (index.ts, request-options.ts, package.json 2.29.0) · repo · exa · E2 · HEAD · 2026-11-29 · https://github.com/exa-labs/exa-js · read (3 files + tree)
- S-A3-21 · Exa MCP docs · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/get-started/exa-mcp.md · read
- S-A3-22 · Exa authentication for agents (auth.md) · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/auth.md · read
- S-A3-23 · OpenAI SDK compatibility · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/integrations/openai-sdk.md · read
- S-A3-24 · Pay with x402 · doc · exa · E2 · — · 2026-11-29 · https://exa.ai/docs/integrations/payments/x402/quickstart.md · read
- S-033 (existing) · FAQ · re-read 2026-11-29
- S-024 (existing) · Exa Search, now in the EU · re-read 2026-11-29T20:20:02Z
- S-022 (existing) · Introducing Exa 3.0 · re-read 2026-11-29T20:20:44Z (Dynamic Highlights "generally available")
- S-A3-30 · *(omitted from the public edition)*
- S-A3-40 · Tavily docs index + Search/Extract/Research API references · doc · competitor · E2 · — · 2026-11-29 · https://docs.tavily.com/llms.txt ; https://docs.tavily.com/documentation/api-reference/endpoint/{search,extract,research}.md · read
- S-A3-41 · Parallel docs index + Search quickstart/modes/advanced settings/Snapshot + Task processors · doc · competitor · E2 · — · 2026-11-29 · https://docs.parallel.ai/llms.txt ; https://docs.parallel.ai/search/{search-quickstart,modes,advanced-search-settings,snapshot}.md ; https://docs.parallel.ai/task-api/guides/choose-a-processor.md · read
- S-A3-42 · Perplexity docs index + Search quickstart/overview + Context formats-and-freshness · doc · competitor · E2 · — · 2026-11-29 · https://docs.perplexity.ai/llms.txt ; https://docs.perplexity.ai/docs/search/{quickstart,overview}.md ; https://docs.perplexity.ai/docs/context/formats-and-freshness.md · read
- S-A3-43 · Brave Search API docs index + LLM Context + Web Search reference · doc · competitor · E2 · — · 2026-11-29 · https://api-dashboard.search.brave.com/llms.txt ; …/documentation/services/llm-context/index.html.md ; …/api-reference/web/search/get/index.html.md · read
- S-A3-44 · Firecrawl docs index + v2 OpenAPI · spec · competitor · E2 · — · 2026-11-29 · https://docs.firecrawl.dev/llms.txt ; https://docs.firecrawl.dev/api-reference/v2-openapi.json · read
- S-A3-45 · Linkup docs index · doc · competitor · E2 · — · 2026-11-29 · https://docs.linkup.so/llms.txt · read (index only)
- S-A3-46 · Jina llms.txt · doc · competitor · — · — · 2026-11-29 · https://jina.ai/llms.txt · INACCESSIBLE (HTTP 404)
- S-034 (existing) · prior private research corpus (not redistributed) · read as LEAD (C15–C40, C62, Q34–Q50)

### Claims (load-bearing; provisional)

- CL-A3-01 · The Research API is removed (410). The Agent API (`/agent/runs`) is the async research contract · E2 · agentic · 2026-04-01 / 2026-06-16 · VERIFIED · S-A3-06, S-A3-07
- CL-A3-02 · Find Similar and `/context` are deprecated · E2 · search · 2026-11-29 · VERIFIED · S-A3-06
- CL-A3-03 · Recommended search types are lite (~200 ms, $4/1k), auto (~1 s, $7/1k), deep-lite (~4 s) and deep (4–15 s, $12/1k). instant/fast/deep-reasoning are legacy aliases · E2 · serving tiers · 2026-10-19 · VERIFIED (docs; latency figures are Exa's claims) · S-A3-12, S-A3-08
- CL-A3-04 · lite enforces a closed parameter allow-list (400 naming each field) and is cache-only · E2 · serving · 2026-10-19 · VERIFIED · S-A3-12 (supersedes LEAD C25, Q44)
- CL-A3-05 · `maxAgeHours` semantics (−1 cache-only; 0 ≤ 60 s live and coalesced; N ≤ 720 with stale fallback). The default is cache-only on /search and cache-else-live on /contents · E2 · freshness · rolling · VERIFIED · S-A3-02, S-017 (supersedes LEAD C15–C17, C24)
- CL-A3-06 · *(omitted from the public edition)*
- CL-A3-07 · *(omitted from the public edition)*
- CL-A3-08 · *(omitted from the public edition)*
- CL-A3-09 · *(omitted from the public edition)*
- CL-A3-10 · *(omitted from the public edition)*
- CL-A3-11 · Agent runs have 7 effort levels, dollar and duration budgets, 8+ stop reasons, graceful stop vs. cancel, SSE and replay, and a 50-run concurrency limit separate from QPS · E2 · agentic · 2026-09-24 · VERIFIED · S-A3-14, S-A3-09 (promotes LEAD C39, C40)
- CL-A3-12 · Websets criteria evaluations are three-valued (yes/no/unclear) with references. `count` is a target. ZDR is unsupported for Websets · E2 · websets · rolling · VERIFIED · S-A3-17, S-A3-11 (promotes LEAD C32–C34, C36, C38)
- CL-A3-13 · Search Monitors run on an interval ≥ 1 h, are single-flight (a new run cancels the old), deduplicate against prior runs and deliver HMAC-signed webhooks · E2 · monitors · 2026-10-29 · VERIFIED · S-A3-15
- CL-A3-14 · Snapshot bounds content, not ranking. It rejects live-fetch options. Self-serve access has a 5-month window · E2 · snapshot · 2026-09-17 · VERIFIED · S-025 (promotes LEAD C21–C23, Q46)
- CL-A3-15 · The EU region (`api.eu.exa.ai`, eu-north-1) serves Search and Contents (auto, lite) with region-locked keys, ZDR by default and no US fallback · E1 · topology · 2026-11-13 · VERIFIED · S-024
- CL-A3-16 · Rate limits are per team by endpoint class (search 10/25/50 QPS; contents 100; agent starts at half QPS). Queue-before-admit is reported in `x-exa-queued` and `x-exa-queue-ms` · E2 · platform · rolling · VERIFIED · S-A3-09
- CL-A3-17 · *(omitted from the public edition)*
- CL-A3-18 · Exa SDKs (2.29.0) expose a timeout and cancellation. No automatic retry logic was found in the core files · E2 · SDK · 2026-11-29 · PARTIAL · S-A3-19, S-A3-20
- CL-A3-19 · Max-age cache freshness with live fetch is offered by Tavily, Parallel, Perplexity and Firecrawl with near-identical semantics (table stakes) · E2 · competitor · 2026-11-29 · VERIFIED (docs) · S-A3-40…44
- LEAD Q38 ("Exa 3.0 makes Dynamic Highlights GA") → CONTRADICTED by the current docs/OpenAPI ("research preview", beta header) · E1 vs E2 · CF candidate

### Glossary

| term | definition | aliases |
|---|---|---|
| search type | Exa's per-request compute/capability tier on `/search` | `type`; tier; lite/auto/deep-lite/deep; legacy instant/fast/deep-reasoning |
| capability profile | the allow-list of parameters a tier accepts (lite's closed list) | — |
| inline contents | the `contents` object on `/search` that returns text/highlights/summary per result | contents options |
| highlights | query-relevant extractive passages per result, relevance-sized by default | snippets, excerpts, chunks (Tavily), smart chunks (Brave) |
| Dynamic Highlights | highlights with one shared context budget across the result set (beta header) | — |
| summary | a per-page LLM summary, optionally JSON-schema-shaped | — |
| `maxAgeHours` | the per-request cache-age bound triggering a live fetch | max_age_hours (Tavily), max_age_seconds (Parallel/Perplexity), maxAge (Firecrawl); legacy `livecrawl` |
| live fetch | a request-time fetch via the user-fetch identity | livecrawl; ExaUser fetch |
| `livecrawlTimeout` | the deadline for a live fetch (ms) | — |
| statuses | the per-URL outcome array in a `/contents` 200 | — |
| `source` (status) | whether content came from cache or a fresh crawl | cached / crawled |
| snapshot / `snapshotAsOf` | the newest stored version ≤ t | crawledBeforeDate (deprecated); Time Machine (Perplexity); `as_of` (Parallel) |
| entity (result) | the typed side payload `{id, type, version, properties}` on a result | entities[] |
| entity page / Library page | the canonical `exa.ai/library/<type>/<id>` document for an entity | Library; view (a) |
| render-on-request page | a page built at read time from a live store (flights) | view (b) |
| ephemeral listing | a per-query listing document (places) | view (c) |
| category | the request hint routing to a vertical/dedicated index | data category; search_type (Perplexity) |
| warnings / notices | developer-facing request notes / model-facing result-provenance notes | IGNORED_FIELD; RESTRICTIONS_RELAXED |
| output / grounding | synthesised content and per-field citations with confidence | research basis (Parallel) |
| objective | the caller's broader goal, passed alongside the query | — |
| userIdentifier | an opaque end-user id for attribution (kept under ZDR) | — |
| Agent run | a durable async research job on `/agent/runs` | task run (Parallel); research task (Tavily/Linkup) |
| effort | the Agent cost/thoroughness level (minimal…xhigh, auto, ultra) | processor (Parallel); reasoning.effort |
| ACU | Agent Compute Unit, the metered model-compute unit | — |
| stopReason | why a run ended (schema_satisfied, budget_reached, …) | termination reason (Parallel FindAll) |
| stop vs. cancel | graceful end keeping results vs. abort | — |
| Exa Connect / data source | a federated partner tool attached to an Agent run | dataSources; data connectors (Parallel) |
| Webset | a durable, verified, enriched entity collection | FindAll run (Parallel, closest) |
| criterion evaluation | the per-criterion yes/no/unclear verdict with references | — |
| enrichment | a per-item extracted field (7 formats) | — |
| import | a customer CSV used to enrich, scope or exclude | — |
| Monitor (search) | an interval-scheduled deduplicated search delivering to a webhook | — |
| Monitor (Websets) | a cron-scheduled search that appends items to a Webset | — |
| Batch | async JSONL execution of many requests (beta) | Task Group (Parallel); Batch (Perplexity) |
| ZDR | the Zero Data Retention team mode | — |
| compliance mode | per-request `compliance: "hipaa"` restricting to cache-only | — |
| region endpoint | `api.eu.exa.ai`; a region-locked key | data residency |
| x402 / MPP | keyless pay-per-request protocols on `/search` and `/contents` | — |
| lifecycle state | stable/beta/legacy/deprecated/removed (`x-exa-lifecycle`) | — |

### Contracts (public API surfaces; producer → consumers)

- CT-A3-01 · `POST /search` · serving gateway → external clients, Answer, Agent, Monitors · F7–F13 semantics; lifecycle-versioned
- CT-A3-02 · `POST /contents` · serving (content store + user-fetch) → clients, Agent, Websets · F14–F17; freshness state machine (REQ-A3-06)
- CT-A3-03 · Search SSE stream (`text-delta|grounding|results|stream-reset|done|error`, `[DONE]`) · synthesis node → clients
- CT-A3-04 · Entity payload `{id = entity-page URL, type, version, properties}` · KE/vertical stores → serving → clients · versioned by `version`
- CT-A3-05 · `POST /findSimilar` (deprecated) · serving → clients
- CT-A3-06 · `POST /answer` (+ SSE) · agentic thin orchestration → clients
- CT-A3-07 · Agent runs API + event stream + replay · durable workflow runtime → clients, MCP, Batch, `/responses`
- CT-A3-08 · Websets API (`/v0/websets`, searches, items, enrichments, imports, preview) · agentic → clients
- CT-A3-09 · Websets events + webhooks (19 types; HMAC; 60-day retention) · agentic → clients
- CT-A3-10 · Search Monitors API + webhook payloads · scheduler → clients
- CT-A3-11 · Batch API (beta) · durable runtime → clients
- CT-A3-12 · Error envelope `{requestId, error, tag}` + `x-request-id` · all → all
- CT-A3-13 · Admission headers (`x-*-queued`, `x-*-queue-ms`, `Retry-After`) and region headers · gateway → clients
- CT-A3-14 · Team keys API (rate limit, budget, rotate with grace, usage, credits) · platform → clients
- CT-A3-15 · MCP tool surface (search, fetch, advanced search, agent_run with resumable runId) · adapter → MCP clients

### Invariants

- INV-5 (Attribution) **refined:** it covers per-field `grounding` and `notices` disclosing query relaxation (F6, F12).
- INV-6 (Budget ownership) **refined:** fixed-price efforts and dollar/duration caps with proportional billing at the cap; 503-shed and failed-URL work is not billed (F3, F5, F24).
- INV-7 (Distinct clocks) **refined:** the clone labels `publishedDate` on render-on-request documents as render time (a design choice); `source` distinguishes the cache clock from the fetch clock (F14).
- **Proposed INV-8 (Fail loud, never silently degrade):** an unsupported option is a 400 naming it; an ignored option is a warning; a relaxed query operator is a notice; a residency request never falls back across regions (F6, F8, F10, F36).
- **Proposed INV-9 (Entity identity is addressable):** every entity id is a canonical, re-fetchable entity-page URL, stable across releases (F11; 01_A7 F7; the stability guarantee is ours).

### Conflicts

- CF-A3-01 · Dynamic Highlights status: GA (Exa 3.0 blog, 2026-10-19, S-022) vs. "research preview" + beta header (current highlights docs and OpenAPI, S-A3-12, S-A3-02).
- CF-A3-02 · `category`: first-class in the OpenAPI, FAQ and changelog vs. "a legacy parameter" in best-practices and snapshot docs.
- CF-A3-03 · *(omitted from the public edition)*
- CF-A3-04 · *(omitted from the public edition)*
- CF-A3-05 · *(omitted from the public edition)*

### Open questions (for OQ register)

- OQ-006 → *(omitted from the public edition)*; the residual stability question is filed as OQ-A3-01.
- OQ-A3-01 · Is `entities[].id` stable across re-indexing and releases? · resolver: F-stream design · non-blocking.
- OQ-A3-02 · Clone target for behaviour the docs do not state (documented vs. undocumented) · §Q candidate.
- OQ-A3-03 · Exact `maxAgeHours: 0` fetch-failure behaviour (LEAD C62) · resolver: B1 (choose stricter) · non-blocking.
- OQ-A3-04 · Which clock `publishedDate` names for Library/render-on-request documents · resolver: B1/INV-7.

### Risks

- R-A3-01 · Contract churn: 19 product changes in 11 months, including removals. The clone target can drift during the program. *Mitigation:* the Q-20 as-of pin, plus a delta round before O1.
- R-A3-02 · *(omitted from the public edition)*

### Design inputs

- DI-A3-01 · Tier = compute profile + capability allow-list over one served set (→ H1, HD-12).
- DI-A3-02 · Per-index filter-capability matrix for category routing (→ H1, G).
- DI-A3-03 · Freshness state machine with endpoint-dependent defaults, 60 s coalescing and stale fallback (→ C6, G5, B1).
- DI-A3-04 · An exact-repeat result cache keyed on the normalised request, billed as a full request (a pricing choice B1 makes explicitly) (→ G/H caching, K4 cost).
- DI-A3-05 · Key render-on-request views by (entity, date), and make ephemeral listings re-renderable by encoding their member ids in the URL (design choices) (→ F stream, HD-1 views b/c).
- DI-A3-06 · One synthesis engine behind Search `outputSchema`, Answer and Monitors output (→ I stream).
- DI-A3-07 · Durable job contract: effort, budget, stop/cancel, replay, continuation, concurrency limits (→ I stream, HD-7).
- DI-A3-08 · The Exa-specific features (entity-joined index, Library view shapes, verified collections) are where design depth should concentrate.
