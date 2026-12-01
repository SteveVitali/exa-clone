# 11_B1 — Product contracts, fidelity map and scope tiers

**Stream:** B
**Ledger rows covered:** B1. Resolves OQ-012 and OQ-013; partly resolves OQ-016; gives B1 dispositions for CF-008…CF-012 and CF-014; supplies the working defaults behind Q-32 and Q-33.
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:**
- 03_A3, the inventory (required);
- 01_A7, 04_A4 and 09_A8 (read late; see F14);
- meta-plan §3 (§3.1.1, §3.2, §3.2.1, §3.4–§3.7);
- §Q rulings Q-4, Q-5/Q-21, Q-13, Q-20, Q-22, Q-23 and the pending Q-30…Q-33.

**09_A8 (the exa-labs GitHub audit) landed while this row was in progress.** It was read after the first draft, and its SDK- and MCP-level evidence is folded in. F14 summarises it, and D2–D5, D8, D10, D12, D14, §4.1, §4.5, §4.6, §4.11, §4.12, §4.15, §5 and §6 use it. Its claims are cited as `09_A8 F<n>` and were not re-derived here.
**Confidence overall:** **high** for the wire contract. It was re-derived mechanically from Exa's OpenAPI 3.1 document, fetched fresh in this row (live-API observations omitted from the public edition; Q-51; ADR-081). **Medium** for the extended guarantees and the scope tiers. Those are our design (E5) and still have to survive B2 (capacity), B3 (consistency) and X2 (reconciliation).

> **How to read this note.**
> - §1 fixes the vocabulary: fidelity levels, tiers and naming.
> - §2 holds the fresh evidence this row gathered (F1–F13), plus a summary of what 09_A8 adds (F14). Together they correct or sharpen 03_A3.
> - §3 holds the cross-surface decisions (D1–D16). Every plane must honour them.
> - §4 has one contract section per surface.
> - §5 is the fidelity matrix and §6 the scope-tier table, which folds into the scope register as SC-….
> - §7 is a short, non-normative reference-product note. The required closing sections follow it.
>
> Decisions use the CONVENTIONS decision fields, and each one states its invariant and its failure mode. Facts are pinned to the Q-20 as-of date (2026-11-29).
>
> **No paid calls.** The brief grants no API key, so this row read public docs and the OpenAPI document only. Spend: $0.
>
> **Pending coordinator assumptions this note depends on:**
> - **Q-30:** the shared model plane is self-hosted. It affects highlight and rerank latency budgets, not contracts.
> - **Q-31:** a quality gap against Exa is an accepted risk. It affects nothing here.
> - **Q-32:** Snapshot is a full-depth C2 extension. It sets the tier in §4.9.
> - **Q-33:** private corpora are C3, with tenant-aware contracts. It sets the tier in §6 and a tenancy field in D12/D13.

## Verdict

1. **The clone's public contract is Exa's documented E2 contract.** That includes field names, defaults, limits, enum values and error tags. There are five systematic exceptions:
   - **Naming (D2).** Brand-bearing identifiers are replaced by our own. Inputs that use Exa's names are still accepted as aliases.
   - **Response profiles (D3).** Exa's response schemas are closed (`additionalProperties: false`; F13), so even additive fields are unsafe for strict clients. The default wire profile is therefore schema-exact. An opt-in `extended` profile carries our additive fields.
   - **Errors and job states (D4, D12).** Exa has four different error envelopes and eight job-status vocabularies. Each stays wire-exact on its own surface, but all of them map onto one internal error registry and one job state machine.
   - **Extended guarantees (D6–D11, D14).** These are cheap, load-bearing for agents, and fill places where Exa is silent:
     - idempotency keys (Exa already uses `Idempotency-Key` on an SDK-only beta surface, 09_A8 F10);
     - a release header and a stated determinism level;
     - keyset list cursors, which can be tailed;
     - a published webhook retry policy;
     - "a non-2xx response is never billed";
     - a 90-day deprecation notice.
   - **Deprecated and removed surfaces (D14).** We keep them only where they are cheap and useful. Find Similar becomes a deprecated C1 endpoint. `/research` and `/context` return 410.
2. **Fresh evidence corrects or sharpens 03_A3 in five places:**
   - there are four error envelopes, not one (F1);
   - legacy `fast`/`instant` accept every parameter, so they cannot be pure aliases of `lite` (F5);
   - `statuses[].source` is a closed enum, so the proposed value `rendered` would break strict clients (F10);
   - nothing outside Websets' `externalId` gives idempotency, which confirms and sharpens A3's gap (F4);
   - the response objects are closed schemas (F13).
3. **Freshness is one state machine over the observation clock, with endpoint-dependent defaults** (D10).
   - `maxAgeHours: 0` never returns a stale copy (resolves OQ-012).
   - Under a positive bound, a stale fallback is disclosed in the extended profile.
   - Every surface names the freshness lanes that bound it (REQ-A4-07).
   - Every date field names its clock (resolves OQ-013).
4. **Scope tiers** (§6):
   - **C0:**
     - Search: `lite`, `auto`, `deep-lite` and `deep`, the legacy aliases, filters, inline contents, and synthesis with SSE;
     - Contents: cache, live fetch and per-URL statuses;
     - typed entities on results, Library entity pages, and category routing to dedicated indexes;
     - Answer, Agent runs, and Websets core as a compatibility façade over the Agent runtime (09_A8 F22);
     - the cross-surface conventions, plus a thin key-and-admission shell.
   - **C1:**
     - Monitors (both kinds) with webhooks;
     - Websets imports;
     - Dynamic Highlights;
     - Find Similar (deprecated);
     - the Places vertical with ephemeral listings;
     - ZDR, MCP and SDKs.
   - **C2:**
     - Snapshot (Q-32);
     - Batch;
     - EU-style residency;
     - Connect;
     - a render-on-request live-feed vertical;
     - release pinning;
     - more than 100 results;
     - Agent Monitors, an SDK-only Exa beta and the most KE-shaped surface Exa has (09_A8 F10), plus the `max` effort.
   - **C3:**
     - tenant-private corpora (Q-33);
     - a HIPAA-like profile;
     - agent write-back (HD-8);
     - OpenAI-compatible façades;
     - a bespoke public knowledge-query API, unless Agent Monitors replaces it.
   - **Non-goals:**
     - `/research` and `/context`;
     - x402/MPP payments and keyless access;
     - a dashboard beyond keys and usage;
     - a billing system beyond the metering boundary;
     - team management beyond keys;
     - model training (HD-9).
5. **Five operator questions are returned** (`q_candidates`), each with a recommendation:
   - the documented-vs-observed clone target (OQ-011);
   - brand-neutral naming;
   - ratification of the tier assignment;
   - which extended guarantees we commit to publicly;
   - whether Agent Monitors (09_A8 F10) becomes our public KE-backed surface instead of a bespoke knowledge-query API.

## 1. Vocabulary (normative for every plane)

### 1.1 Fidelity levels

| Level | Meaning | Test that proves it |
|---|---|---|
| **exact** | The same wire contract: path, method, field names, types, defaults, limits, enum values, error status and tag, and header semantics. D2 renames are the only allowed delta | A schema diff against Exa's OpenAPI (S-046) shows no delta for the field except D2 renames |
| **compatible** | The same semantics, and Exa's field names and values are accepted. Limits, optional fields, internal behaviour or undocumented edge cases may differ, and every difference is listed in §5 | A semantic conformance test plus the §5 delta list |
| **extended** | Exa-compatible, plus a documented stronger guarantee or an additive field or value that Exa lacks. Additive fields appear only in the `extended` response profile (D3). A default is never changed and a closed enum is never widened (INV-B1-a) | A conformance test for the added guarantee, plus a test that the `compat` profile is unchanged |
| **omitted** | Not built. A removed surface returns 410, a path that never existed returns 404, and an ignored field produces an `IGNORED_FIELD` warning. Nothing is accepted silently | A negative test |
| *alias* (modifier) | An accepted input value rewritten to a canonical value before execution, such as a legacy search type. A warning discloses the rewrite | An alias-table test |

Fidelity is assigned per field or behaviour, not per endpoint (§5).

### 1.2 Scope tiers

A **tier is build order and commitment**. **Depth is design depth** (Q-4). Every C0–C3 item is designed at the depth Q-4 gives its surface: full, or thin for the platform shell. Tiers decide what the first build stages must contain and what can wait.

| Tier | Meaning | May depend on |
|---|---|---|
| **C0** core | Needed for the first end-to-end build (the X4 ladder's early stages). Decompose-readiness (G4) requires C0 to be fully specified | nothing |
| **C1** | First extensions. Each item depends only on C0 | C0 |
| **C2** | Second extensions. Each needs a plane capability that C0 does not build: a version index over the crawl history, a replicated read region, multi-release retention, or a federation registry | C0, C1 |
| **C3** | Late extensions. Each needs a new trust, tenancy or compliance boundary | C0–C2 |
| **NG** non-goal | Not designed beyond a one-line reason | — |

### 1.3 Naming

`<P>` is our configurable product prefix, a placeholder. It appears in names such as the header `x-<P>-queued`, the tokens `<P>-Beta`, `<P>-Signature` and `<P>-Profile`, and the OpenAPI extension key `x-<P>-lifecycle`. `{entityHost}` is our entity-page host. Exa's names appear in this note only to describe the clone target (D2).

## 2. Findings from this row (a fresh read of the contract)

This row fetched Exa's OpenAPI document (`exa-spec.json`, 552,612 bytes, `info.version` 2.0.0, 42 paths) and the team-management spec. It parsed both mechanically, with the files treated as untrusted data in an isolated scratch directory. It also re-read six documentation pages. Where a finding repeats 03_A3, it says so; the value of this pass is the cross-surface comparison that A3 did not make.

### F1 — Four error-envelope shapes coexist; Websets documents none

**Claim:** The core routes, the Agent routes, the Agent 402 response and the team-management API each use a different error body, and the `/v0/*` Websets routes document no error body at all.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** Read from `components.responses`, the per-operation response references, the four error schemas, and the team-management `/api-keys` POST 400 schema.

| Shape | Fields | Used on |
|---|---|---|
| `ErrorResponse` | `{requestId, error, tag}` | /search, /contents, /answer, /findSimilar, /monitors*, /batches* |
| `AgentErrorResponse` | `{error: {type, code, message}}` | every /agent/runs* status except 402 and 403 (403 there uses the core `ErrorResponse`) |
| `AgentApiKeyBudgetExceededResponse` | `{statusCode, timestamp, message, error, path, requestId}` | /agent/runs* 402 |
| team-management body | `{error: string}` | team-management 400 |
| none documented | 404, 409 and 422 carry no schema | `/v0/*` Websets routes |

The `AgentError` enums:
- `type` ∈ {`INVALID_REQUEST`, `AUTHENTICATION_ERROR`, `RATE_LIMIT_ERROR`, `NOT_FOUND`, `SERVER_ERROR`};
- `code` ∈ {`INVALID_REQUEST`, `TEAM_NOT_FOUND`, `RUN_NOT_FOUND`, `PREVIOUS_RUN_NOT_FOUND`, `PREVIOUS_RUN_NOT_COMPLETED`, `CONCURRENCY_LIMIT_REACHED`, `INVALID_OUTPUT_SCHEMA`, `INVALID_DATA_SOURCE`, `TIMEOUT`, `SERVER_ERROR`}.

Sources: https://exa.ai/docs/exa-spec.json (S-046); https://exa.ai/docs/team-management-spec.yaml (S-047).
**Retrieved:** 2026-11-29T20:33:24Z (both specs; the download window closed 20:33:25Z)
**Implication for the spec:** No single client error parser can handle Exa today. We keep each route's shape exact for SDK compatibility and derive every shape from one registry (D4).
**Outline delta:** CORRECTS 03_A3 F3 ("Every error returns `{requestId, error, tag}`") and register row CT-012.

### F2 — The documented error tags and retry guidance

**Claim:** The error-code page and the content policy give a seed tag set, retry advice per status, and the per-URL tags for `/contents`. The status 504 is documented in prose but appears in no operation's OpenAPI response list.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**

| Status | Tags and documented behaviour |
|---|---|
| 401 | `INVALID_API_KEY` |
| 402 | `NO_MORE_CREDITS`, `API_KEY_BUDGET_EXCEEDED`, `TEAM_BUDGET_EXCEEDED`, `X402_*` |
| 403 | `FEATURE_DISABLED`, `PROHIBITED_CONTENT`, `TEAM_BLOCKED`, `CONTENT_FILTER_ERROR` |
| 400 | `INVALID_REQUEST_BODY`, `INVALID_REQUEST` ("Options conflict with each other, or a beta feature was used without its `Exa-Beta` header"), `INVALID_NUM_RESULTS`, `NUM_RESULTS_EXCEEDED`, `INVALID_JSON_SCHEMA`, `SUBPAGES_LIMIT_EXCEEDED` |
| 429 | `RATE_LIMIT_EXCEEDED`: "wait for `Retry-After` seconds when present, otherwise use exponential backoff" |
| 503 | `SERVICE_OVERLOADED`: "not processed and is not billed … independent of your request rate, so reducing it does not help — retrying does" |
| 504 | "exceeded its processing deadline" |

- **Client guidance:** "Branch on the HTTP status code first and treat unrecognized tags as additional detail rather than parse failures".
- **Per-URL tags on `/contents`:** `CRAWL_NOT_FOUND`, `CRAWL_HTTP_{status}`, `CRAWL_TIMEOUT`, `CRAWL_LIVECRAWL_TIMEOUT`, `SOURCE_NOT_AVAILABLE`, `UNSUPPORTED_URL` and `CRAWL_UNKNOWN_ERROR`. `httpStatusCode` "describes the target page, not the `/contents` response".
- **Content policy:** a refused request returns 403 `PROHIBITED_CONTENT`, and "Do not retry a refused request".

Sources: https://exa.ai/docs/admin/error-codes.md (S-054); https://exa.ai/docs/reference/content-policy.md (S-055); S-046 response lists.
**Retrieved:** 2026-11-29T20:35:28Z (docs); 2026-11-29T20:33:24Z (spec)
**Implication for the spec:** These seed the error registry (D4) and the retry classes (D8). Our OpenAPI must list every status a route can return; a lint catches the missing 504.
**Outline delta:** EXTENDS 03_A3 F3.

### F3 — Every list is cursor-paginated, but each resource has its own conventions; Search has no pagination

**Claim:** Every list operation takes `cursor` and `limit` and returns `{data, hasMore, nextCursor}`. Agent lists add `object: "list"`. Defaults, maxima and ordering differ by resource.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** Read from the operation parameters and the `List*Response` schemas in https://exa.ai/docs/exa-spec.json (S-046).

| Resource | Default / maximum `limit` | Documented order |
|---|---|---|
| Agent runs; Agent events | 20 / 100 | runs newest-first |
| Search Monitors; Monitor runs | 50 / 100 | runs reverse-chronological |
| Websets | 25 / 100 | — |
| Webset items | 20 / 100 | **undocumented** |
| Websets monitors, imports, webhooks, events | 25 / 200 | — |
| Webhook attempts | 25 / 200 | "descending order" |
| Batches | 100 / "there is no upper bound" | newest-first |

- The Agent `nextCursor` is typed as an `AgentRunId`, so it is a keyset on the last id.
- The Batch `status=completed` filter must be sent "on every page request".
- The monitors batch action uses snake_case `has_more`.
- `/search` has no pagination; `numResults` is 1–100.

**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:**
- One list envelope, with each resource's limits kept exact.
- Keyset cursors bound to their filters.
- A cheap, extended stability guarantee (D11).

**Outline delta:** EXTENDS 01_A7 F3. Stable pagination is an internal KE requirement (CL-003). Publicly it applies to job and collection lists, not to Search.

### F4 — Job creation has no idempotency mechanism except Websets' `externalId`; cancel is idempotent on terminal states

**Claim:** The OpenAPI document has no idempotency header or field. Websets' `externalId` (≤ 300 characters, 409 on a duplicate) is the only duplicate guard. Cancelling or stopping a finished job returns it unchanged, except that cancelling a completed or expired batch is a 409.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** A full-text search of https://exa.ai/docs/exa-spec.json (S-046):
- "Idempotency": 0 hits;
- "dempot": 1 hit, in the description of `cancelBatch`, which says cancelling a `cancelling` or `cancelled` batch "is idempotent and returns the batch unchanged"; cancelling a `completed` or `expired` batch "fails with a 409".

`cancelAgentRun` and `stopAgentRun` on a terminal run: "the API returns the existing run".
**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:** A client that retries a timed-out `POST /agent/runs` can start two billed runs. The Exa SDKs do not retry (CL-033), so today the risk lies with every hand-written client. The clone adds an `Idempotency-Key` header (D8, extended).
**Outline delta:** EXTENDS INV-2 to the API edge. It moves REQ-A3-12 from SHOULD to MUST.

### F5 — Legacy `instant` and `fast` accept every parameter; `lite` does not

**Claim:** The legacy types `instant` and `fast` name `lite` as their replacement, but they accept every search parameter, which `lite` does not. `deep-reasoning` names `deep` as its replacement.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** Read from `SearchRequest.properties.type.anyOf[*]` in https://exa.ai/docs/exa-spec.json (S-046).
- `type` values: `auto` (default), `lite`, `deep-lite`, `deep`; legacy `instant` and `fast` (`x-exa-replacement: lite`) and `deep-reasoning` (`x-exa-replacement: deep`).
- `instant` and `fast` each say: "Unlike `lite`, it accepts every search parameter."
- `deep-reasoning` "Runs `deep` with stronger reasoning at each step".
- `type` is marked as an open enum (`x-exa-enum-open`).

**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:** Aliasing `fast` to `lite` literally would turn valid legacy requests into 400s, for example `fast` with `maxAgeHours`. A legacy type therefore aliases to a **compute** profile, not to `lite`'s **capability** profile (§4.1, D14).
**Outline delta:** CORRECTS the 03_A3 contract matrix ("accept as aliases of lite/lite/deep").

### F6 — Agent run lifecycle details beyond 03_A3

**Claim:** The OpenAPI fixes eight lifecycle details that 03_A3 did not record.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- `POST /agent/runs` "returns the run object immediately", unless the request sets `Accept: text/event-stream`, which streams lifecycle events "until the run reaches a terminal status".
- **cancel** ends a run "immediately without returning any results. You are billed for usage accrued before cancellation."
- **stop** completes a run early, "returning the results gathered so far". It is billed for accrued usage and is "Supported for `high`, `xhigh`, and `ultra` effort runs".
- Run lists are newest-first.
- **Events** carry `id` ("Event ID within the run"), `event` (five lifecycle types in the schema), `data` and `createdAt`. JSON pagination uses `cursor`; SSE replay uses `Last-Event-ID`.
- **`maxDurationSeconds`** is a "Soft wall-clock ceiling … As the run approaches the limit, the agent stops starting new work".
- **For fixed efforts, `maxCostDollars`** caps only contact enrichment, and "an explicit cap must cover the fixed request price".
- **`outputSchema`:** fields "unsupported by evidence may be returned as `null`". `previousRunId` must name a completed run of the same team.

Source: the `/agent/runs*` operations and the schemas `CreateAgentRunRequest`, `AgentBudget`, `AgentRun`, `AgentRunEvent`, `AgentRunEventList`, `AgentRunList`, `AgentUsage` and `AgentRunOutput` in https://exa.ai/docs/exa-spec.json (S-046).
**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:**
- These are the concrete semantics behind D12's cancel and stop and behind its event ids.
- "Null when unsupported by evidence" is an attribution rule (INV-5) for structured output.

**Outline delta:** CONFIRMS HD-7 and CL-026; EXTENDS 03_A3 F24.

### F7 — One job concept, eight status vocabularies

**Claim:** Eight job-like resources each use their own status set, and the two spellings "canceled" and "cancelled" coexist.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**

| Resource | Status values |
|---|---|
| Agent run | `queued`, `running`, `completed`, `failed`, `cancelled` |
| Search Monitor run | `pending`, `running`, `completed`, `failed`, `cancelled` |
| Websets monitor run | `created`, `running`, `completed`, `canceled`, `failed` (plus `type: search\|refresh`) |
| Webset search | `created`, `pending`, `running`, `completed`, `canceled` |
| Webset (the container) | `idle`, `pending`, `running`, `paused` |
| Import | `pending`, `processing`, `completed`, `failed`, `canceled` |
| Enrichment; enrichment result | `pending`, `completed`, `canceled` |
| Batch | `in_progress`, `completed`, `cancelling`, `cancelled`, `expired` |

The Websets family spells it "canceled". Agent, Monitors and Batch spell it "cancelled".
Source: the schemas `AgentRunStatus`, `SearchMonitorRun`, `MonitorRun`, `WebsetSearch`, `Webset`, `Import`, `WebsetEnrichment`, `EnrichmentResult` and `BatchStatus` in https://exa.ai/docs/exa-spec.json (S-046).
**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:** One canonical job state machine inside the system, with an exact per-surface mapping at the edge (D12).
**Outline delta:** EXTENDS HD-7.

### F8 — Webhooks are signed and their attempts numbered, and redirects are not followed; the retry schedule is undocumented

**Claim:** The delivery mechanics of both webhook families are documented. How many retries happen, with what backoff and in what order, is not.
**Status:** VERIFIED for what is stated. UNVERIFIED for the retry schedule: no page read states it.
**Evidence class:** E2
**Evidence:**
- **Websets webhooks:**
  - subscribe to 1–19 event types;
  - the secret is "Only returned on Webhook creation";
  - `GET /v0/webhooks/{id}/attempts` lists attempts (`attempt` number, `successful`, `responseStatusCode`, `responseHeaders`, `responseBody`, `attemptedAt`) "in descending order";
  - deleting a webhook makes it `inactive`.
- **Signature:** `Exa-Signature: t=<timestamp>,v1=<signature>`, where the signature is HMAC-SHA256 over `<timestamp>.<raw body>`. The docs advise rejecting timestamps "older than 5 minutes", and "Webhook deliveries do not follow HTTP redirects".
- **Search Monitor webhooks:**
  - subscribe to `monitor.created`, `monitor.updated`, `monitor.deleted`, `monitor.run.created` and `monitor.run.completed`;
  - need HTTPS and must "not point to localhost or private IP ranges";
  - echo the monitor `metadata`.
  - **Auto-disable:** a monitor is auto-disabled "after 10 consecutive authentication failures". The run `failReason` enum includes `api_key_invalid`. Our reading is that this means the monitor's own API key failing, not the receiver rejecting deliveries.

Sources: the `Webhook`, `WebhookAttempt`, `CreateWebhookParameters`, `SearchMonitorWebhook` and `SearchMonitor` schemas in S-046; https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md (within S-061); https://exa.ai/docs/monitors/quickstart.md (S-059).
**Retrieved:** 2026-11-29T20:33:24Z (spec); 2026-11-29T20:35:28Z (docs)
**Implication for the spec:** The clone publishes its own retry schedule and deduplication key (D12, §4.7, extended).
**Outline delta:** EXTENDS 03_A3 F27–F28.

### F9 — The lifecycle and deprecation policy

**Claim:** Deprecated surfaces stay available until a removal date is announced, and none has been announced. The docs separate fields that are ignored from fields that are deprecated but still honoured, and beta features need a dated header token.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- **Policy:** "Deprecated APIs remain available unless otherwise noted … If a removal date is announced, it will be documented here and in the changelog". No current deprecation has a removal date.

| Category | Items |
|---|---|
| Ignored | `useAutoprompt`; `highlights.highlightsPerUrl`; `startCrawlDate`/`endCrawlDate` |
| Deprecated but honoured | `includeText`/`excludeText` (word-level matching); `contents.context`; `contents.livecrawl`; `subpages` on `/search`; `crawledBeforeDate` (an alias of `snapshotAsOf`); `highlights.numSentences`; `summary.maxTokens` |
| Removed | `/research/*` (410); `category: "tweet"` (400); `results[].highlightScores` (2026-05-01) |

- **Headers:** only `/findSimilar` declares a `Deprecation` response header.
- **Beta tokens:** beta features need a dated token, such as `batches-2026-06-06`. `Exa-Beta` takes "Comma-separated beta feature tokens".

Sources: https://exa.ai/docs/reference/deprecations.md (S-050); S-046 (`x-exa-lifecycle`, `x-exa-replacement`, `ExaBetaHeader`, `BatchesBetaHeader`, the findSimilar 200 headers); S-054.
**Retrieved:** 2026-11-29T20:35:28Z (docs); 2026-11-29T20:33:24Z (spec)
**Implication for the spec:** D14 adopts this lifecycle vocabulary and adds a dated minimum notice period.
**Outline delta:** CONFIRMS 03_A3 F1 and F37; EXTENDS REQ-A3-01.

### F10 — `statuses[].source` is a closed enum, and `lite`'s allow-list names a field the schema lacks

**Claim:** A per-URL status entry is a closed object whose `source` enum has exactly two values. Separately, `lite`'s allow-list names a `metadata` field that `SearchRequest` does not define.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- **`ContentsResponse.statuses[]`:** `id` and `status` are required. `source` is the enum `["cached","crawled"]` with no open-enum marker. `error` is `{tag, httpStatusCode}`. The entry is `additionalProperties: false`.
- **`lite`'s allow-list** names `metadata`, but `SearchRequest` has no `metadata` property.

Source: `ContentsResponse` and `SearchRequest` in https://exa.ai/docs/exa-spec.json (S-046).
**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:** REQ-A3-07 proposed a third `source` value, `rendered`. That would widen a closed enum, so the clone keeps `source` exact. Render-on-request entries omit `source`, a design choice (Q-51; ADR-081). The rendering clock instead appears in the extended profile's fields on `results[]` (D10). The `metadata` mismatch is a documentation defect: the clone accepts `metadata` on every tier as an opaque field that nothing echoes.
**Outline delta:** CORRECTS REQ-A3-07.

### F11 — Details of Monitors, Batch and team keys

**Claim:** The OpenAPI and the team-management spec fix concrete limits and semantics for Search Monitors, Websets monitors, Batch and team keys.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- **Search Monitor `search`:**
  - accepts only `query`, `numResults` (1–100), `includeDomains`, `excludeDomains` and `contents` (which adds `filterEmptyResults`);
  - runs are listed in reverse-chronological order;
  - `trigger` works when the monitor is `active` or `paused`;
  - `PATCH` accepts a partial `search`, and `trigger: null` removes the schedule;
  - the batch action is `{action: delete|pause|unpause, filter (at least one field), dry_run (default true), limit (default 50, at most 500)}` and returns `has_more`.
- **Websets monitors:**
  - `cadence{cron (five fields; "at most once per day"), timezone (default `Etc/UTC`)}`;
  - `behavior{type: search, config}`;
  - status `enabled|disabled`.
- **Batch:**
  - `requests[{customId (≤ 64, unique), method: POST, url ∈ {/search, /agent/runs}, body ("`stream: true` is not allowed")}]`;
  - `requestCounts{total, completed, failed}`;
  - `resultsUrl`: "Fetch it directly, without an API key";
  - soft delete only in a terminal status.
- **Team keys:**
  - `rateLimit` is in "requests per second" and is capped by the team limit ("Rate limit cannot exceed team's limit of 500 QPS");
  - `budgetCents` applies to the current billing period, and `null` removes it;
  - a key id "does not change when the key is rotated";
  - `gracePeriodSeconds` is "at most 90 days", and `0` revokes the old secret immediately;
  - rotating again while an earlier grace period runs returns 409 unless the request sets `force`.

Sources: S-046; https://exa.ai/docs/team-management-spec.yaml (S-047).
**Retrieved:** 2026-11-29T20:33:24Z–20:33:25Z
**Implication for the spec:** These are the concrete limits used in §4.7, §4.13 and §4.14.
**Outline delta:** EXTENDS 03_A3 F2, F28 and F31.

### F12 — Determinism is unspecified

**Claim:** Exa promises nothing about whether results are deterministic or stable.
**Status:** VERIFIED. The statement is absent from the document as read: determinism is "unspecified", which is not the same as "non-deterministic".
**Evidence class:** E2
**Evidence:**
- **Text search:** "determinis" gets zero hits in https://exa.ai/docs/exa-spec.json (S-046).
- **No scores:** `auto` returns none, per the S-050 legacy-fields table: "Use the returned result order".
- **Result cache:** the documentation says nothing about one; the clone's exact-repeat cache is a design choice (D9; Q-51; ADR-081).

**Retrieved:** 2026-11-29T20:33:24Z (spec); 2026-11-29T20:35:28Z (deprecations page)
**Implication for the spec:** Any stability statement is ours to make (D9).
**Outline delta:** EXTENDS 03_A3 F11.

### F13 — Exa's response schemas are closed

**Claim:** Almost every response object Exa publishes is a closed schema, so even an additive field breaks a strict client.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- **Closed objects (`additionalProperties: false`):** `SearchResultOutput`, `SearchResultsResponse`, `SearchSynthesisResponse`, `ContentsResponse` and each of its status entries, `CostDollarsOutput`, `SearchWarningOutput`, `SearchNoticeOutput`, `ErrorResponse`, `AnswerResponse`, `AgentRun`, `SearchMonitorRun`, `Batch`, and the person and company entity objects and their `properties`. `WebsetItem` is the exception; it leaves the flag unset.
- **Closed entity union:** the union is discriminated on `type` over `company | person | publication` only.
- **Entity property sets:**
  - person: `name`, `firstName`, `lastName`, `location`, `workHistory`, `educationHistory`, `research`;
  - company: `name`, `foundedYear`, `description`, `workforce`, `headquarters`, `financials`, `webTraffic`, `research`;
  - publication: `title`, `year`, `date`, `type`, `language`, `citationCount`, `authors`, `referenceCount`, `abstract`, `doi`.

Sources: S-046 schemas, parsed in this row (a live-API source is omitted; Q-51; ADR-081).
**Retrieved:** 2026-11-29T20:33:24Z
**Implication for the spec:**
- "Additive" is not automatically safe for clients that validate against Exa's schema.
- The clone therefore serves two response profiles: schema-exact by default, and our additive fields only on opt-in (D3).
- Whether clients tolerate an unknown discriminator value is untested here, so the clone's `place` type stays `extended` (D13).

**Outline delta:** EXTENDS 03_A3 F11 and F20. It qualifies the meaning of every "extended" mark in the A3 matrix.

### F14 — What 09_A8 adds at the SDK and MCP level (read after the first draft)

**Claim:** 09_A8's code audit changes or sharpens seven contract points. It read `exa-py@cc3fbfd6`, `exa-js@caa21af5`, `exa-mcp-server@81d687e7` and `agent-skills@53c2b039`.
- **(a) Exa's SDKs parse leniently.** The Pydantic models use `extra: "allow"`, and unknown enum values are kept as strings. The JS SDK parses structured, legacy and non-JSON error bodies. The Python SDK raises a bare `ValueError` for any status of 400 or more (09_A8 F4, F6).
- **(b) Neither SDK retries.** Exa's MCP server retries 5xx twice but not 429. Its benchmark harness retries 429 and 5xx five times (F2).
- **(c) The SDK content default is not the wire default.** Both SDKs add `contents.text.maxCharacters: 10,000` when no content option is set. MCP search sends highlights only. The wire default is no contents (F5).
- **(d) There is an undocumented, SDK-only beta surface.** `/agent/monitors` keeps an entity × field table with cited cells, a versioned change feed and backtests. It already accepts an `Idempotency-Key` header. A `max` effort exists behind a dated beta token (F9, F10).
- **(e) The MCP `agent_run` tool has a defined protocol.** It holds a 45 s call window with 15 s heartbeats and resumes by `runId`. It treats an interrupted call as no cancellation, and it documents a duplicate-run hazard when a stream is lost (F15).
- **(f) There are SDK-only values and fields.** These are the legacy type values `neural`, `keyword` and `hybrid`; a `livecrawl: auto` value; an experimental `flags` passthrough; and an `x-exa-websets-priority` header (F6, F11).
- **(g) Exa steers builders off Websets.** Its own agent skill tells builders not to start new collection work on Websets, and maps Websets onto Agent runs. `/agent/runs` rejects any unrecognised field with a 400 (F22).

**Status:** VERIFIED as 09_A8 reports it. That row read the code at pinned SHAs; this row did not re-read it. How the SDK-only surfaces behave on the server is UNVERIFIED (09_A8 did not probe them).
**Evidence class:** E1 (Exa-authored code and guidance), via 09_A8
**Evidence:** `docs/research/09_A8_exa-labs-github.md` F2–F6, F9–F15, F22, and its contract-diff table.
**Retrieved:** the note was read 2026-11-29. 09_A8's own fetches ran 2026-11-29T20:32:33Z–20:39:57Z.
**Implication for the spec:**
- **(a)** lowers the risk of D3's `extended` profile for Exa-SDK users. D3 keeps `compat` as the wire default only for strict third-party validators. This answers OQ-B1-01.
- **(b)** confirms D8's single SDK retry policy.
- **(c)** changes our SDK default (§4.12) and B2's workload mix.
- **(d)** is precedent for the header name chosen in D8, and gives the clone a ready-made public KE-backed surface (§4.15, C2).
- **(e)** fixes the MCP adapter contract (§4.11, REQ-B1-63).
- **(f)** extends the alias table (D14).
- **(g)** makes Websets a façade over the Agent runtime (§4.6, D12), and sets the unknown-field policy (D4).

**Outline delta:** EXTENDS F1, F4 and F5; CONFIRMS the directions of D8 and D12; CORRECTS 03_A3 F11 (the SDK default is text with `maxCharacters` 10,000, per 09_A8 F5).

## 3. Cross-surface decisions (D1–D16)

Every decision below is **DECIDED (B1)** unless it says **PROVISIONAL**. The "Evidence" field cites the findings and register ids it rests on. Values marked PROPOSED are design inputs: B2 owns the numbers and B3 owns the consistency semantics, and either may revise them without reopening the decision.

### D1 — The clone target is the documented contract; observed behaviour enters only as a labelled extension

**Decision:**
- **Target.** The clone targets Exa's documented contract as of 2026-11-29 (Q-20). Precedence: the OpenAPI document (S-046, S-047), then the docs prose, then E1 posts.
- **Undocumented behaviour** is adopted only where it is consistent with documented semantics. It is then documented in *our* OpenAPI as `extended`. The cases, recorded as design choices (Q-51; ADR-081):
  - `place` entities;
  - the per-URL tag `ENTITY_NOT_FOUND`;
  - the omitted `statuses[].source` on render-on-request pages (F10);
  - listing URLs that encode their member ids.
- **Observation contradicts documentation: the documentation wins.** The undated flight-style URL resolves to the current instance, following "one URL, which always serves the most current information" (01_A7 F8; CF-010).
- **Documents contradict each other:** the OpenAPI wins, then the more specific page, and the conflict is logged. `category` is first-class (OpenAPI) despite the best-practices page calling it "legacy" (CF-009). Dynamic Highlights is treated as beta (OpenAPI) despite the Exa 3.0 post calling it GA (CF-008).

**Status:** PROVISIONAL. This is the `q_candidate` that answers OQ-011.
**Evidence class:** E5 over E2
**Evidence:** F1–F13; CF-008…CF-010.
**Options considered:**
- (a) the documented contract;
- (b) the observed behaviour;
- (c) the union of both, with observation breaking ties.

**Why not the others:**
- (b) rests on single live calls that a result cache confounds, and it changes without notice.
- (c) inherits observed, undocumented quirks as obligations.

**Invariant:** Every row of the fidelity matrix (§5) cites an E2 source, or is labelled `extended` as a design choice (Q-51; ADR-081).
**Failure mode:** A client that relies on an undocumented quirk sees different behaviour. *Mitigation:* the §5 delta list is published with the API.
**Implication for the spec:** Conformance tests are generated from S-046 and the §5 list, not from probe transcripts.
**Outline delta:** EXTENDS Q-5/Q-21. "Product-faithful" means faithful to the documented product.

### D2 — We emit brand-neutral names and accept Exa-named inputs as aliases

**Decision:** Every identifier we **emit** that carries Exa's brand is replaced:

| Exa identifier | Clone identifier |
|---|---|
| hosts `api.exa.ai`, `api.eu.exa.ai` | our hosts |
| entity pages `exa.ai/library/<type>/<id>` | `{entityHost}/<type>/<id>` |
| response headers `x-exa-queued`, `x-exa-queue-ms`, `x-exa-region`, `x-exa-processing-region` | `x-<P>-queued`, `x-<P>-queue-ms`, `x-<P>-region`, `x-<P>-processing-region` |
| `Exa-Beta` request header | `<P>-Beta` |
| `Exa-Signature` webhook header | `<P>-Signature` |
| OpenAPI extensions `x-exa-*` | `x-<P>-*` |
| Answer model names `exa`, `exa-pro`, `exa-research`, `exa-fast` | `standard`, `pro`, `research`, `fast` |
| MCP tool names such as `web_search_exa` | `web_search`, `web_fetch`, `web_search_advanced`, `agent_run` |
| request headers `x-exa-integration`, `x-exa-mcp-session-id`, `x-exa-mcp-client`, `x-exa-websets-priority` (09_A8 F11, F14) | `x-<P>-integration`, `x-<P>-mcp-session-id`, `x-<P>-mcp-client`, `x-<P>-priority` |

- **Unbranded names stay exact.** Field names, enum values, error tags and id prefixes (e.g. `agent_run_…`, `batch_…`) carry no brand.
- **Inputs** that use Exa's names are accepted as aliases. That covers the `Exa-Beta` header, the `x-exa-*` request headers above, the `exa*` model names and the `*_exa` MCP tool names, including the legacy agent tool names that Exa's MCP server forwards to `agent_run` (09_A8 F13). Each alias adds an `ALIASED_VALUE` warning wherever the response has a `warnings` field (D15). Header names are case-insensitive.

**Status:** PROVISIONAL (`q_candidate`).
**Evidence class:** E5
**Evidence:** F1, F8, F9 (where the brand-bearing names occur); 03_A3 F4, F18, F33, F36.
**Options considered:**
- (a) copy every name, brand included;
- (b) neutral names on output, aliases on input;
- (c) neutral names everywhere, with no aliases.

**Why not the others:**
- (a) Emitting `exa.ai/library/…` URLs would point clients at Exa's real pages, and Exa-named hosts and headers misattribute provenance in a system that is ours.
- (c) breaks drop-in use of clients written against Exa, which send `Exa-Beta` tokens and `exa` model names.

**Invariant:** No emitted identifier contains the brand, and every brand-bearing input has a documented alias.
**Failure mode:** An Exa client that branches on `x-exa-*` *response* headers loses that signal. The impact is believed low: A3 found the SDKs log `warnings` and did not find them reading these headers. A8 must confirm this.
**Implication for the spec:** Our OpenAPI is generated with `<P>` substituted, and a lint rejects the brand string in any emitted name.
**Outline delta:** none (new rule).

### D3 — Two response profiles: schema-exact by default, additive extensions on opt-in

**Decision:**
- **`compat` (the default).** Every response validates against Exa's pinned schema for that operation. The only exceptions are D2 renames and `place` entities, which Exa itself already emits outside its closed union (D1, F13). New codes in Search's open `warnings`/`notices` sets are schema-valid, so they appear in `compat` too.
- **`extended`.** Opted into with the request header `<P>-Profile: extended`. Our SDKs and our MCP adapter send it by default. It adds the additive fields marked "ext." in §5, including:
  - on `results[]`: `observedAt`, `contentOrigin` and `resolvedFrom`;
  - `warnings[]` and `notices[]` on `/contents`;
  - `path` and `retryable` on error bodies;
  - `requestId` and `tag` on Agent error bodies;
  - an `entityId` on Webset items.
- **Headers in both profiles.** Header *names* are open by nature, so these are emitted whatever the profile: `x-request-id`, `x-<P>-release`, `x-<P>-queued`, `x-<P>-queue-ms`, the region headers, `Deprecation`, `Retry-After`, and `x-<P>-profile`, which echoes the profile served.
- **Errors.** An unknown profile value is `400 INVALID_REQUEST` naming the header.
- **Internal fields never leak.** Neither profile ever emits an internal field. Exa's own MCP adapter has to strip an undocumented `requestTags` field (09_A8 F14); our response lint against the published schema catches any leak.

**Evidence class:** E5 over E2
**Evidence:** F13 (closed schemas); F10 (a closed enum inside a closed status object); F14(a): Exa's own SDKs parse leniently, so `extended` is safe for them, and `compat` stays the default for strict third-party validators.
**Options considered:**
- (a) always add the extra fields;
- (b) carry extensions only in headers;
- (c) put extensions under separate `/v2` paths;
- (d) an opt-in profile header.

**Why not the others:**
- (a) breaks any client that validates against Exa's schema (F13).
- (b) cannot carry per-result data.
- (c) forks every surface and its tests, for an additive difference.

**Invariant (proposed INV-B1-a, wire compatibility):**
- In `compat`, every response validates against the pinned Exa schema.
- Changes within a lifecycle state are additive and land only in `extended`.
- A closed enum is never widened in either profile; open enums are declared as such (`x-<P>-enum-open`).

**Failure mode:** The two profiles drift into two code paths. *Mitigation:* one internal response model, with profiles as serialisation filters, and contract tests run per profile.
**Implication for the spec:** Every CT row states its fields per profile, and the OpenAPI publishes both (the `extended` schema is a superset).
**Outline delta:** EXTENDS INV-8 (fail loud): the loud signals live in `extended` where `compat` has no slot for them.

### D4 — Error model: one registry, per-surface exact envelopes, an open tag set

**Decision:** One internal **error registry**. Each entry has:
- a **tag**;
- **httpStatus**, exactly one per tag;
- **retryClass** (D8);
- **billable**, which is always false;
- **per-surface serialisers.**

The serialisers emit, exactly as Exa documents them:

| Routes | Envelope |
|---|---|
| Core routes | `{requestId, error, tag}` |
| Agent routes | `{error: {type, code, message}}` (`type` derived from the status; `code` from the registry) |
| Agent 402 | `{statusCode, timestamp, message, error, path, requestId}` |
| Websets `/v0/*` and team management | the core envelope (compatible: Exa documents nothing on Websets, and a subset on team management) |

- **Validation messages** name the offending field in both profiles (a design choice; Q-51; ADR-081).
- **Per-URL failures** on `/contents` stay inside a 200 (exact).
- **Seed tag set:**
  - F2's tags;
  - the per-URL tags plus `ENTITY_NOT_FOUND` and `CONTENT_NOT_CACHED`;
  - our additions:

    | Tag | Status | Meaning |
    |---|---|---|
    | `IDEMPOTENCY_KEY_REUSED` | 409 | the key was used with a different body |
    | `IDEMPOTENCY_KEY_IN_PROGRESS` | 409 | the first request with the key is still running |
    | `JOB_NOT_TERMINAL` | 409 | the operation needs a finished job |
    | `RELEASE_NOT_RETAINED` | 409 | the pinned release is no longer kept (C2) |
    | `INVALID_CURSOR` | 400 | the cursor is malformed, expired or bound to other filters |
    | `ENDPOINT_REMOVED` | 410 | the surface was removed |
    | `DEADLINE_EXCEEDED` | 504 | the request ran out of time |
    | `REGION_MISMATCH` | 403 | the key is pinned to another region |
    | `SYNTHESIS_FAILED` | 500 | the synthesis stage failed |

- **Clients branch on the HTTP status first.** Unknown tags are detail (exact guidance, F2).
- **Unknown request fields** (09_A8 F4, F22):
  - `lite` rejects them (exact).
  - `auto`, the deep tiers, `/contents` and `/answer` accept them with an `IGNORED_FIELD` warning. That keeps SDK escape hatches such as `extra_body` and the experimental `flags` array working.
  - Job-creating endpoints reject them with a 400 that names the keys, as `/agent/runs` does.

  The asymmetry is deliberate and documented.
- **Agent `detail`.** In `extended`, the Agent `error` object also carries `detail`. That is the JSON-Schema validation detail Exa's Agent errors carry in practice (09_A8 F4).

**Evidence class:** E5 over E2
**Evidence:** F1, F2; 03_A3 F3; 09_A8 F4, which sees the SDKs' side: a legacy and a structured envelope, with JS parsing both plus non-JSON bodies, and Python raising a bare `ValueError`.
**Options considered:**
- (a) one envelope everywhere;
- (b) per-surface envelopes with no shared registry;
- (c) a registry with per-surface serialisers.

**Why not the others:**
- (a) changes the core `error` field from a string to an object. That breaks the `compat` guarantee (D3) for strict clients, even though Exa's own SDKs would tolerate it (09_A8 F4).
- (b) drifts: the same failure gets different tags on different surfaces.

**Invariant:**
- Every non-2xx response carries `x-request-id` and a registry tag.
- A tag maps to exactly one HTTP status.
- No error is billed.

**Failure mode:** A tag is added on one surface only. *Mitigation:* the registry is the sole source, and a lint checks that every OpenAPI route lists every status its handlers can return (this closes the 504 gap in F2).
**Implication for the spec:** CT-012 is replaced by CT-B1-15 (the registry plus its serialisers).
**Outline delta:** CORRECTS 03_A3 F3 and CT-012.

### D5 — Request identity, tracing and timing

**Decision:**
- **Request id.** `x-request-id` is on every response, including errors, shed requests and SSE streams (it is sent in the headers, before the first event). It is generated at the gateway *before* admission control, so a 429 or 503 also has one. Where Exa has a body field `requestId`, ours carries the same value (exact). Ids are opaque, unique and at least 128 bits.
- **Client correlation.**
  - `userIdentifier` is exact: `[A-Za-z0-9_-]{1,64}`, attributed in metering, retained even under ZDR, and never affects results.
  - A W3C `traceparent` request header MAY be accepted and propagated (extended).
- **Timing.**
  - `searchTime` is exact: server milliseconds, which may exclude synthesis.
  - A `Server-Timing` header with stage durations (queue, retrieve, rerank, hydrate, synthesize) MAY be added (extended).
- **Attribution dimensions.** `x-<P>-integration`, `x-<P>-mcp-session-id` and `x-<P>-mcp-client` (with their Exa-named aliases) are accepted and carried into metering and aggregate demand analytics. Under ZDR they are never retained as raw values (09_A8 F14).
- **The server bounds every stream.** Exa's SDKs never time out an open stream (09_A8 F3).
  - Every SSE stream sends a keep-alive comment at least every 15 s (PROPOSED).
  - It closes on an idle timeout or at the tier deadline, whichever comes first.
  - A durable job's stream closing never affects the job.
- **Placement.**
  - `x-<P>-region` (the serving region) and `x-<P>-processing-region` are on every response (exact semantics; INV-10).
  - Search stream chunks carry `requestId` (exact).
  - Job events carry the job id and an event id.
  - Webhook deliveries carry `<P>-Event-Id` and the job id, not a request id.

**Evidence class:** E2 (S-046 `XRequestId`, the `requestId` fields, the stream chunks; S-055), E5
**Evidence:** F1; 03_A3 F4, F6, F36.
**Options considered:**
- (a) accept a client-supplied request id;
- (b) a server-generated id with the idempotency key linking retries.

**Why not the others:**
- (a) lets clients collide or forge ids in support and billing.

**Invariant:** One request id identifies one admitted or rejected request across logs, metering events, traces and support. Retries get new ids, which the `Idempotency-Key` links (D8).
**Failure mode:** A response leaves the system with no id, for example a shed request. *Mitigation:* the id is assigned at gateway ingress.
**Implication for the spec:** CT-B1-16; K2 (observability) keys everything on this id.
**Outline delta:** CONFIRMS INV-5 at the API edge.

### D6 — Cost reporting and metering

**Decision:**
1. **`costDollars`.** It appears on every billable synchronous response, with Exa's per-endpoint shape: Search `{total, search, summary}`; Contents `{total, contents}`; Agent `AgentCostDollars`; Websets only for pay-as-you-go teams (exact). On jobs it sits on the job object with `usage`. It is an estimate computed by the same meter rules as the invoice, and "not an invoice record" (exact). **Prices are configuration, not contract:** A3 F5's dollar figures are not load-bearing.
2. **Metering units** (C0 unless marked):

   | Surface | Units |
   |---|---|
   | Search | `search.request{type}`; `search.result_over_included` |
   | Contents | `contents.page{contentType ∈ text, highlights, summary}`; `summary.page` |
   | Answer | `answer.request{model}` |
   | Agent | `agent.run{effort}` for fixed efforts; `agent.compute_unit`; `agent.search`; `agent.contact{email\|phone}`; `agent.data_source_call{provider}` (C2) |
   | Websets | `websets.compute_unit`; `websets.search`; contact units |
   | Monitors (C1) | `monitor.run`; `monitor.result_over_included` |
   | Batch (C2) | the underlying units |

3. **Billing rules:**
   - (i) A non-2xx response is never billed (extended; Exa states it only for 503).
   - (ii) A failed URL inside a 200 is not billed (exact).
   - (iii) An exact-repeat cache hit is billed as a full request (compatible; a design choice, Q-51; ADR-081).
   - (iv) A job bills its accrued usage on cancel, stop and budget stop (exact). A job that **fails for a service-side cause** is not billed (extended; SHOULD).
   - (v) A metered run over budget is billed the budget, with its quantities scaled in proportion (exact; F6).
   - (vi) An SSE request is billed per delivered stage. Before the `results` chunk: nothing. After `results`: the search. After `done`: the full request. A client disconnect cancels the remaining stages of a synchronous stream (HD-5). It never cancels a durable job.
4. **Metering event** (internal contract CT-B1-17): `{eventId, tenantId, keyId, userIdentifier?, requestId | jobId, unit, quantity, priceVersion, estimatedDollars, occurredAt, region}`. It is delivered at least once to the billing boundary, deduplicated on `eventId`, and carries no request content, so it is ZDR-safe.
5. **Spend limits.** The key's `budgetCents` and the team budget are checked at admission against committed plus reserved spend (INV-6). An exceeded limit returns `402 API_KEY_BUDGET_EXCEEDED`, `TEAM_BUDGET_EXCEEDED` or `NO_MORE_CREDITS`.

**Evidence class:** E2 (03_A3 F3, F5; F2, F6 here), E5
**Evidence:** CL-031; F2, F6, F11.
**Options considered:**
- (a) bill per compute actually used, so cache hits are cheap;
- (b) bill per delivered request or unit, as Exa does;
- (c) bill on attempt, including failures.

**Why not the others:**
- (a) makes prices non-deterministic for clients and leaks the cache state.
- (c) punishes clients for our faults and makes retries unsafe.

**Invariant (INV-6 refined):** Work is billed only when delivered, and every billed unit has a durable owner that could have stopped it.
**Failure mode:**
- Double metering on retry or redelivery: deduplication on `eventId`.
- Lost metering on a crash: reservations are reconciled when the job ends.

**Implication for the spec:** J1 implements the meter. K4 prices the units.
**Outline delta:** EXTENDS INV-6 (CT-B1-17 is new).

### D7 — Admission control: rate limits, queueing, concurrency and load shedding

**Decision:**
- **Endpoint classes** and their default per-team limits. The defaults copy Exa's plan table (CL-031) and are configurable.

  | Class | Default limit |
  |---|---|
  | `search`: lite, auto and the legacy fast/instant | 10 / 25 / 50 QPS |
  | `search-deep`: deep-lite, deep, deep-reasoning | 5 / 12 / 25 QPS |
  | `answer` | shares the `search` bucket |
  | `contents` | 100 QPS |
  | `agent-start` | each start costs 2 tokens of the `search` bucket |
  | `websets` | 20 QPS |
  | `jobs-control`: /monitors and the batch control calls | 20 QPS (PROPOSED; Exa lists no limit) |
  | `team-admin` | 5 QPS (PROPOSED) |

  A key's `rateLimit` is at most the team's limit, and the stricter of the two applies.
- **Queue before reject.**
  - A request over its bucket waits in a per-tenant FIFO for up to `maxQueueMs`. PROPOSED: 1,000 ms for interactive classes, and never more than 25% of the tier's deadline.
  - It is admitted as soon as a token frees.
  - Otherwise it gets `429 RATE_LIMIT_EXCEEDED` with an integer `Retry-After` of at least 1.
  - Every response carries `x-<P>-queued` and `x-<P>-queue-ms` (exact semantics, renamed by D2).
- **Concurrency limits** are separate from QPS:
  - Agent active runs per team, default 50; past it, `429 CONCURRENCY_LIMIT_REACHED` in the Agent envelope;
  - Websets searches, `maxConcurrent` and `maxQueued`, readable at `GET /v0/teams/me`;
  - Batch items run at background priority within the team's quotas (C2).
- **Polling is exempt.**
  - GETs on jobs, events and lists consume no QPS and never block dispatch (exact).
  - A separate per-team abuse ceiling (PROPOSED: 10× the team's search QPS) returns 429 beyond it (extended).
- **System overload.** When the *system*, not the tenant, is saturated, requests are shed before any work with `503 SERVICE_OVERLOADED`. Such a request is not processed and not billed (exact). The response also carries `Retry-After` (extended). PROPOSED shedding order: batch and background work first, then the deep tiers, then auto, and lite last.

**Evidence class:** E2 (CL-031; F11), E5
**Evidence:** 03_A3 F4; https://exa.ai/docs/admin/billing.md (S-053), re-read 2026-11-29T20:35:28Z.
**Options considered:**
- (a) reject immediately at the limit;
- (b) queue before rejecting, and disclose the wait;
- (c) one global limit with no endpoint classes.

**Why not the others:**
- (a) turns sub-second bursts into client retries, which is worse for both sides.
- (c) lets a cheap class (contents at 100 QPS) and an expensive one (deep) starve each other.

**Invariant:**
- One tenant's excess never consumes another tenant's capacity (fair queueing per tenant).
- A shed request performed no work.

**Failure mode:** A retry storm after a 503. *Mitigation:* `Retry-After` on 503s, plus jittered backoff in the SDKs (D8).
**Implication for the spec:** J1 owns the buckets and queues. H2 owns the per-tier priority. B2 sizes the queue memory.
**Outline delta:** CONFIRMS HD-7 isolation at the edge; EXTENDS CT-013.

### D8 — Idempotency and retries

**Decision:**
- **Synchronous reads** (`/search`, `/contents`, `/answer`, `/findSimilar`) have no side effects other than billing and caching, so retrying them is safe. Each attempt is billed. As an extension, an `Idempotency-Key` on a synchronous POST MAY suppress the second charge within 24 h (C2). The server stores only `key → (body hash, requestId, cost)` and no content, so this is ZDR-safe. A duplicate re-executes without charge, and each key earns at most one free replay.
- **Job-creating POSTs** MUST accept an `Idempotency-Key` header of 1–255 characters, scoped per team and per route (extended, C0). This covers:
  - `/agent/runs`;
  - `/v0/websets`, `/v0/websets/{id}/searches`, `/v0/websets/{id}/enrichments`, `/v0/imports`;
  - `/monitors`, `/v0/monitors`, `/v0/webhooks`;
  - `/batches`.

  A key is retained for 24 h (PROPOSED). Behaviour:
  - Same key and same canonical-JSON body hash: the original response is returned, with the same status and the same resource id, plus the header `<P>-Idempotent-Replay: true`.
  - Same key and a different body: `409 IDEMPOTENCY_KEY_REUSED`.
  - A duplicate arriving while the first request is still in flight: `409 IDEMPOTENCY_KEY_IN_PROGRESS` with `Retry-After`.
- **`externalId`** on Websets stays exact: unique per team, and a duplicate is a 409. `GET` accepts either the id or the externalId.
- **Repeated state transitions:**
  - Cancelling or stopping a terminal job returns it unchanged with 200 (exact for Agent).
  - Cancelling a completed or expired Batch is 409 (exact).
  - Deleting a non-terminal Agent run is `409 JOB_NOT_TERMINAL` (extended; Exa does not say).
- **Retry classes.** Each registry entry carries its class, and the SDK default policy (§4.12) implements this table:

| Status | Processed? | Billed? | Client action |
|---|---|---|---|
| 400, 401, 403, 404, 409, 410, 422 | no | no | Do not retry; fix the request. Never retry `403 PROHIBITED_CONTENT` (F2) |
| 402 | no | no | Do not retry until credits or the budget change |
| 429 | no | no | Retry after `Retry-After`, plus jitter |
| 500 | unknown | no | Retry with backoff. For reads, always; for job creates, only with an `Idempotency-Key` |
| 503 | no (guaranteed) | no | Retry with exponential backoff and jitter; honour `Retry-After` |
| 504 | possibly partly | no | Retry reads, or reduce the scope. Retry job creates only with a key |

**Evidence class:** E2 (F2, F4, F6), E5
**Evidence:**
- F4;
- CL-033 and 09_A8 F2: the SDKs do not retry, and Exa's MCP server and benchmark harness each use a different policy;
- 09_A8 F10: Exa's SDK-only Agent Monitors create already accepts `Idempotency-Key`;
- 09_A8 F15: Exa's MCP adapter names the duplicate-run hazard that a key closes.
**Options considered:**
- (a) only `externalId`-style client ids;
- (b) the `Idempotency-Key` header convention;
- (c) no protection, so clients must poll before retrying.

**Why not the others:**
- (a) puts a body field on every create schema and changes Exa's request bodies.
- (c) races: a client cannot tell "not yet visible" from "never created".

**Invariant (INV-2 at the edge):** A retried job-creating request with the same key creates at most one job and at most one set of charges.
**Failure mode:** One key reused across different intents. *Mitigation:* that is a 409; two requests are never merged silently.
**Implication for the spec:** CT-B1-19. I4 stores the key-to-job mapping in the job store and checks it in the same transaction that creates the job.
**Outline delta:** EXTENDS INV-2; raises REQ-A3-12 to MUST.

### D9 — Determinism, stability, release identity and the result cache

**Decision:** The clone states four levels of stability.
- **Identity stability (MUST).**
  - Entity ids are stable across releases (INV-9; D13).
  - Job, item, monitor and webhook ids never change and are never reused.
- **Ranking stability (SHOULD), for the non-generative tiers** (`lite`, `auto`, and the legacy `fast`/`instant` without synthesis).
  - Given the same normalised request, tenant policy, release id and model versions, the ordered list of result ids is identical.
  - Ties are broken by a stable document key, after scores are quantised.
  - Routing is a deterministic function of the same inputs.
  - Live fetch (`maxAgeHours`) changes the *contents* returned, never the *ranking*: ranking uses only indexed signals.
- **Content stability.** Under a cache-only policy within one release, the contents are identical. Under live fetch they may differ, which is the point of live fetch.
- **No guarantee, and stated as such.** The generative stages carry no guarantee:
  - deep loops;
  - `outputSchema` synthesis;
  - summaries;
  - Answer and Agent;
  - Websets verification and enrichment;
  - the Monitors judge.

  For debugging, the trace records the model id, the prompt version and the decoding parameters. That is not a promise.

**Across releases nothing is guaranteed.**
- Every Search, Contents and Answer response carries `x-<P>-release: <releaseId>` (extended). It is an opaque id naming the set of index publications that served the request; B3 defines it.
- In C2, a `<P>-Release: <releaseId>` request header pins a retained release (PROPOSED retention: 7 days). An expired pin is `409 RELEASE_NOT_RETAINED`. Pinning gives reproducible evaluations and stable re-runs, and complements Snapshot, which freezes content but not ranking (03_A3 F30).

**The exact-repeat result cache.**
- **Key:** the normalised request with every option, the tenant policy class (compliance, region, moderation), the release id and the freshness policy.
- **A hit** returns the same results, with a new `requestId` and a full `costDollars` (compatible; a design choice, Q-51; ADR-081).
- **Time to live:** at most the shorter of the release's lifetime and 10 minutes (PROPOSED).
- **Removal:** cached results are filtered against the *current* removal set at read time (INV-4), so a removal is never served from the cache.
- **Bypass:** requests with `maxAgeHours: 0`, or with `N > 0` that triggers a live fetch, bypass the cache for contents. They may reuse the cached ranking.

**The Search `id` field** is an opaque document key that `/contents` accepts. For a web document it equals the canonical URL (compatible with Exa's "temporary ID" and with A3's finding that ids and URLs are interchangeable). For an entity-backed result it is the entity-page URL.

**Evidence class:** E5 over E2
**Evidence:** F12; 03_A3 F14, F30.
**Options considered:**
- (a) make no statement, like Exa;
- (b) promise full determinism, generative stages included;
- (c) a tiered statement plus a release header.

**Why not the others:**
- (a) leaves agents unable to tell a regression from noise.
- (b) is impossible with sampled LLM decoding and batch-dependent GPU kernels.

**Invariant:** Within one release, identical inputs give an identical ranking on the non-generative tiers.
**Failure mode:**
- Non-deterministic GPU rerank scores flip ties. *Mitigation:* quantise scores before sorting, then tie-break on the document key.
- A release rolls over during a request. *Mitigation:* a request binds to one release at admission (B3).

**Implication for the spec:**
- B3 defines `releaseId` and how release binding works.
- G5 and H2 make ranking a function of the release only.
- K1 uses release pinning for evaluations.

**Outline delta:** EXTENDS INV-3 (explicit publication) to a client-visible release identity.

### D10 — Freshness semantics and clocks

**Decision:** Freshness is one per-URL state machine with endpoint-dependent defaults.

**Notation.**
- `c` is the newest stored copy of the URL that no current removal suppresses (INV-4).
- `age(c) = now − c.observedAt`, measured on the **observation clock**: the fetch completion time of the stored copy.
- `T` is `livecrawlTimeout`: default 10,000 ms, maximum 90,000 ms.

**The state machine:**

| # | Endpoint | Policy | Condition | Action | Outcome per URL / result | `compat` `source` | `extended` adds |
|---|---|---|---|---|---|---|---|
| 1 | /contents | `maxAgeHours` omitted | `c` exists | serve `c` | success | `cached` | `observedAt` |
| 2 | /contents | omitted | no `c` | live fetch within `T` | success; or error `CRAWL_*` / `CRAWL_LIVECRAWL_TIMEOUT` | `crawled` | `contentOrigin: live_fetch` |
| 3 | /search (auto, the deep types, legacy types) | omitted | any | cache-only, as row 9 | as row 9 | `cached` | — |
| 4 | both | `N` ∈ [1, 720] | `c` exists and `age ≤ N` h | serve `c` | success | `cached` | — |
| 5 | both | `N` | no `c`, or `age > N` h | live fetch within `T` | success | `crawled` | — |
| 6 | both | `N` | the fetch fails and `c` exists | serve `c`, whatever its age | success (stale) | `cached` | notice `STALE_CONTENT`; on Search the notice is also in `compat` |
| 7 | both | `N` | the fetch fails and no `c` | — | /contents: error tag; /search: result omitted | — | notice `CONTENT_UNAVAILABLE` (Search: both profiles) |
| 8 | both | `0` | a copy fetched ≤ 60 s ago, or a coalesced in-flight fetch | serve it, or join the fetch | success | `crawled` | — |
| 8b | both | `0` | otherwise | live fetch within `T`. **No stale fallback** (resolves OQ-012) | success, or error `CRAWL_*` / `CRAWL_LIVECRAWL_TIMEOUT` (Search: result omitted plus a notice) | `crawled` | — |
| 9 | both | `-1` | `c` exists | serve `c` | success | `cached` | — |
| 10 | both | `-1` | no `c` | — | /contents: error `CONTENT_NOT_CACHED`; /search: result omitted | — | notice `CONTENT_UNAVAILABLE` |
| 11 | lite | any `maxAgeHours` (including `-1`), `livecrawl` or `livecrawlTimeout` | — | `400 INVALID_REQUEST_BODY` naming the field (exact) | — | — | — |
| 12 | lite | text or highlights requested | no `c` | result omitted (exact; 03_A3 F8) | — | — | notice |
| 13 | both | `snapshotAsOf = t` | the newest version `v` with `v.observedAt ≤ t` that no removal suppresses | serve `v` | success | `cached` | `contentOrigin: snapshot`, `observedAt` |
| 14 | both | `snapshotAsOf = t` | no such version | — | /contents: `CONTENT_NOT_CACHED`; /search: candidate dropped | — | notice `SNAPSHOT_FILTERED` |
| 15 | both | `snapshotAsOf` with any of `maxAgeHours`, `livecrawl`, `livecrawlTimeout`, `subpages` | — | `400 INVALID_REQUEST` (exact) | — | — | — |
| 16 | both | `livecrawl` together with `maxAgeHours` | — | `400 INVALID_REQUEST` (exact) | — | — | — |
| 17 | both | `compliance: "hipaa"` (C3) with live fetch or summary | — | 400 (exact) | — | — | — |
| 18 | both | a render-on-request URL (views b, c) | any | render now from the live store; a freshness bound never triggers a web fetch | success | **omitted** (a design choice; F10) | `contentOrigin: render`, `observedAt` = the render instant |
| 19 | both | an entity-page URL (view a) | any | serve the current published entity revision | success | `cached` | `contentOrigin: entity_revision` |

Rules attached to the table:
- **Live fetches** go out through the user-fetch identity (HD-11). They obey robots and per-host rate accounting shared with the crawler (C3/C6), and the region of the key (INV-10).
- **Coalescing for `0`.** Requests are single-flighted on `(normalised URL, fetch profile = {region, compliance})` within a 60 s window, across tenants for public web URLs. They are never coalesced across regions, across compliance profiles, or for tenant-private sources (C3).
- **A live fetch writes back** an observation into the observation layer (INV-1). It never changes the ranking of the request that triggered it (D9).
- **`subpages`.** Each subpage follows the same rules for its own URL.
- **Legacy `livecrawl`** is mapped and adds a `LEGACY_VALUE` warning where `warnings` exists: `always` → `0`, `never` → `-1`, `fallback` → omitted, `preferred` → `1`. The last follows Exa's advice, "use a low value such as 1". The SDK-only value `auto` is treated as omitted (09_A8 F6).

**Clocks per field (INV-7; resolves OQ-013 and CF-011):**

| Field / parameter | Clock it names |
|---|---|
| `publishedDate` on a web document | publication clock (estimated from the page, UTC) |
| `publishedDate` on an entity page (view a) | the transaction time of the entity revision rendered |
| `publishedDate` on render-on-request and listing documents (views b, c) | the render instant (a design choice; Q-51; ADR-081) |
| `startPublishedDate` / `endPublishedDate` | publication clock. Rejected for `company` and `people`, whose entity pages have no publication time (exact) |
| `maxAgeHours`; `observedAt` (extended) | observation clock of the copy served |
| `snapshotAsOf` | observation clock (version `observedAt ≤ t`) |
| `startCrawlDate` / `endCrawlDate` | ignored, with `IGNORED_FIELD` (exact). The crawl clock is internal |
| job `createdAt`, `startedAt`, `completedAt`, `nextRunAt` | the job store's transaction clock |
| Monitor run window | index-publication clock: documents that became retrievable since the previous run's window closed, then deduplicated against the seen-set (§4.7) |

**Freshness lanes per surface (REQ-A4-07).**

The lanes, with the clock interval each one measures:
- **L1 crawl→retrievable:** index publication minus observation.
- **L2 vendor feed→indexed:** index publication minus delivery acceptance.
- **L3 live feed→rendered:** render minus acceptance of the event into the live store.
- **L4 request-time fetch:** fetch completion minus request arrival; bounded by `T`.
- **L5 scheduled-job slack:** actual run start minus scheduled time; at most 30 min for Search Monitors.

| Surface | Lanes that bound it |
|---|---|
| Search `lite` | L1, L2, L3 |
| Search `auto` and the deep tiers | L1, L2, L3; plus L4 when `maxAgeHours` is set |
| Contents | L4 (live); L1/L2 (cached); L3 (views b, c) |
| Answer | as Search `auto` |
| Agent, Websets | L1–L4 through their tools |
| Monitors | L5 + L1 |
| Snapshot | none: it reads history |

**Evidence class:** E2 (CL-020; S-046 `maxAgeHours` and `snapshotAsOf` descriptions), E5
**Evidence:** 03_A3 F15, F30; 01_A7 F8, F9; 04_A4 F22; F10.
**Options considered for `maxAgeHours: 0` on failure:**
- (a) return the latest cached copy (one reading of the ambiguous text, LEAD C62);
- (b) error out.

**Why not (a):** `0` asks for *live* content. Returning a copy of any age silently breaks the only promise the value makes. Under `N > 0` a stale fallback is documented, so we keep it there and disclose it.
**Invariant:**
- Every freshness claim names its clock (INV-7).
- `maxAgeHours: 0` never returns content observed more than 60 s before the request.
- A removed URL is never served on any row, the history rows included (INV-4).

**Failure mode:** A live-fetch storm on a slow host. *Mitigation:* coalescing, per-host user-fetch budgets, and the `T` deadline. Past these, the per-URL errors surface; they never turn into a request-level failure.
**Implication for the spec:**
- C6 implements rows 1–12 and 18.
- E1 and G5 implement rows 13–15 (C2).
- B3 adopts the clock table.

**Outline delta:** CONFIRMS INV-7 and HD-11; CORRECTS REQ-A3-07 (no `rendered` value); resolves OQ-012 and OQ-013.

### D11 — Lists and pagination (and why Search has none)

**Decision:**
- **Envelope.** `{data, hasMore, nextCursor}`, with `object: "list"` on Agent lists (exact for each resource). Each resource keeps Exa's default and maximum `limit` (F3). Lists we add default to 25 with a maximum of 100. The batch list has no upper bound at Exa; we may return fewer items than `limit` (at most 1,000 per page) while `hasMore` stays truthful (compatible).
- **Cursors** are opaque base64url strings that encode the sort key, the last id, a hash of the filters and a list-format version.
  - A cursor is bound to its filters: sending it with different filters is `400 INVALID_CURSOR`.
  - A cursor stays valid while its parent resource exists. Past the retention window (60 days for Websets events) it is `400 INVALID_CURSOR`.
- **Order.**
  - Job lists are newest first, by `(createdAt desc, id desc)`. This is exact where Exa documents an order, and our choice elsewhere.
  - Webset items are oldest first, by `(createdAt asc, id asc)` (extended; Exa does not document it). This makes the items cursor **tailable**: a client resumes from its last cursor and receives only items appended since.
  - Per-run Agent events are in `seq` order. Webhook attempts are in descending order (exact).
- **Stability (extended).** Keyset pagination over an immutable sort key guarantees three things:
  - no item is returned twice in one traversal;
  - no item that existed when the traversal started, and was not deleted, is skipped;
  - an item inserted during a traversal appears if, and only if, it sorts after the cursor. For ascending lists that is always the case. Newest-first lists must be re-polled from the top.
- **Search has no pagination** (exact). `numResults` (1–100) is the page. Adding Search pagination is a non-goal before C3, for three reasons:
  - agents consume the top k;
  - a deep cursor over a reranked list that changes across releases would need pinned ranking state;
  - Exa omits it.

  The KE's version-stable pagination (CL-003) is an **internal** contract, CT-B1-31. Websets and the entity paths consume it. It is not a public Search feature.
- **`expand=items`** on `GET /v0/websets/{id}` returns the first 100 items (exact).

**Evidence class:** E2 (F3), E3 (CL-003), E5
**Evidence:** F3; 01_A7 F3; A5.
**Options considered:**
- (a) offset pagination;
- (b) opaque keyset cursors;
- (c) snapshot-pinned cursors that hold a read version.

**Why not the others:**
- (a) duplicates and skips items under concurrent inserts.
- (c) costs version retention per open cursor. It is right for the KE query engine (F5), where a query must see one consistent version, and wrong for job lists.

**Invariant:** A traversal never duplicates an item and never skips a surviving one.
**Failure mode:** The sort key collides at equal timestamps. *Mitigation:* the id is a component of the key.
**Implication for the spec:** CT-B1-20. F5 specifies the internal version-pinned cursor for knowledge queries.
**Outline delta:** EXTENDS 01_A7 F3.

### D12 — One job model behind Agent, Websets, Monitors and Batch

**Decision:** One canonical **Job** record and state machine sits inside the system (I4 owns it). Each surface maps onto it exactly at the edge.

- **Record:**

  ```
  Job {
    id (typed prefix), kind, tenantId, region, parentId?,
    status (canonical), stopReason?, error?,
    createdAt, startedAt?, endedAt?,
    budget { maxCostDollars?, maxDurationSeconds?, internal caps },
    usage, costDollars, metadata,
    idempotencyKey?, externalId?, eventSeq
  }
  ```

  `tenantCorpusScope?` is a C3 hook (Q-33).
- **State machine:**
  - The main path is `accepted → queued → running → {completed | failed | cancelled}`.
  - `cancelling` is a transitional state, visible on Batch only.
  - `expired` is a terminal state for Batch only.
  - Terminal states are absorbing. Every transition appends exactly one event with the next `seq`.
- **Long-lived container resources** are not jobs and have their own states:
  - Search Monitor: `active | paused | disabled`;
  - Websets monitor: `enabled | disabled`;
  - Webset: `idle | pending | running | paused`, **derived** from the states of its child jobs.

**Wire mapping (exact per surface, spelling included):**

| Canonical | Agent run | Search Monitor run | Webset search | Websets monitor run | Import | Enrichment result | Batch |
|---|---|---|---|---|---|---|---|
| accepted | `queued` | `pending` | `created` | `created` | `pending` | `pending` | `in_progress` |
| queued | `queued` | `pending` | `pending` | `created` | `pending` | `pending` | `in_progress` |
| running | `running` | `running` | `running` | `running` | `processing` | `pending` | `in_progress` |
| completed | `completed` | `completed` | `completed` | `completed` | `completed` | `completed` | `completed` |
| failed | `failed` | `failed` | (none; ends `canceled` with `canceledReason`) | `failed` | `failed` | (none) | counted in `requestCounts.failed` |
| cancelling | — | — | — | — | — | — | `cancelling` |
| cancelled | `cancelled` | `cancelled` | `canceled` | `canceled` | `canceled` | `canceled` | `cancelled` |
| expired | — | — | — | — | — | — | `expired` |

**Operations:**

| Operation | Effect | Results kept? | Billing | Allowed when |
|---|---|---|---|---|
| **cancel** | Hard stop, effective immediately; children are cancelled | Agent: none. Webset: items found so far stay. Batch: drains in-flight work, then `cancelled` | accrued usage (exact) | non-terminal. On a terminal job: Agent returns it unchanged; Batch `completed`/`expired` is 409 |
| **stop** | Graceful: no new work starts; it returns what it has; ends `completed` with `stopReason: stopped` | yes | accrued usage (exact) | Agent `high`, `xhigh`, `ultra` only (exact; F6) |
| **delete** | Removes the stored job and its outputs | — | — | terminal only: Agent (extended, 409 `JOB_NOT_TERMINAL`), Batch (exact, soft delete). Webset delete cancels and then deletes (exact) |
| **pause / unpause** | Container resources only: the schedule stops, manual triggers still work | — | — | Search Monitors (exact) |

**Budgets (INV-6).**
- Admission **reserves** budget:
  - a fixed-price effort reserves its price;
  - a metered effort reserves `maxCostDollars`, which defaults to $5 for `auto` and $20 for `ultra` (exact).
- As the budget, or the soft deadline (`maxDurationSeconds`), approaches, the runtime stops starting new work and returns a typed stop reason:
  - `budget_reached` (dollar budget);
  - `time_limit_reached` (soft deadline);
  - `iteration_limit_reached` and `token_limit_reached` (the internal caps).
- Usage beyond the cap is not billed (proportional scaling; exact).
- Websets searches end `canceled` with `canceledReason: out_of_credits` when credits run out (exact).

**Events.**
- Every job has an append-only event log of `(jobId, seq, type, data, createdAt)` with a strictly increasing `seq`. The exposed event `id` is derived from `(jobId, seq)` and sorts in `seq` order.
- **Agent:**
  - `GET /agent/runs/{id}/events` serves JSON pages by `cursor`, or SSE with `Last-Event-ID` replay. Replay does not follow a live run (exact).
  - An SSE response from `POST /agent/runs` streams events until the run ends. Its **first** event is `agent_run.created`, carrying the run id. It is sent before any long-running work starts, so a client that loses the stream can always resume (09_A8 F15).
  - A client disconnect never cancels a durable job.
  - Extended in C1: `?follow=true` continues streaming live events after the replay, until the run ends. One resumable stream is the base for the MCP adapter (§4.11).
- **Websets:**
  - `/v0/events` is a team-wide merged view of the 19 event types, ordered by `(createdAt, id)` and retained 60 days (exact).
- **Under ZDR,** Agent events are not stored and `previousRunId` is refused (exact). Websets are refused entirely: `403 FEATURE_DISABLED` (exact; CL-027).

**Webhooks (C1; signing exact, delivery policy extended).**
- Delivery is **at least once**.
- The `<P>-Signature: t=<unix>,v1=<hex HMAC-SHA256(secret, t + "." + raw body)>` header is computed fresh for every attempt.
- The event `id` sits in the payload and in `<P>-Event-Id`, and is identical across attempts. It is the deduplication key.
- **Retries** follow a timeout or a non-2xx response. PROPOSED timeout 10 s; backoff after 1 min, 5 min, 30 min, 2 h, 6 h and 12 h; 7 attempts in all, over about 21 h.
- Every attempt is recorded and can be listed. This is exact for Websets; for Search Monitors it is extended, at `/monitors/{id}/webhook-attempts`.
- Redirects are never followed (exact). Targets must be HTTPS public addresses, re-resolved and re-checked at **every** attempt as an SSRF guard (exact, plus the extended re-check).
- **Ordering is not guaranteed.** Consumers order by `createdAt` or `seq`.
- Search Monitor payloads echo `metadata` (exact).

**Schedules.**
- **Search Monitors** (exact):
  - single-unit intervals of at least 1 h (`1h`…`7d`), anchored to the creation time;
  - a run may start up to 30 min late;
  - runs never overlap: a scheduled run that finds its predecessor still running **cancels the predecessor**;
  - manual `trigger` works when the monitor is `active` or `paused`.
- **Websets monitors** (exact):
  - a five-field cron that fires at most once a day, in an IANA time zone (default `Etc/UTC`);
  - run `type` `search` or `refresh`.

**Concurrency** is per tenant and per kind (D7). **Region:** a job is pinned to its tenant's region (INV-10).

**Priority:** a job may carry a priority hint (`low | medium | high`, via `x-<P>-priority`), bounded by tenant policy. Exa's Websets client sends such a header (09_A8 F11).

**Continuation:** a run created with `previousRunId` and no `userIdentifier` inherits the identifier of the run it continues (09_A8 F12).

**Retention.**
- Terminal Agent runs are kept until deleted.
- Webset events: 60 days (exact).
- Under ZDR, job outputs are kept only for the polling window (PROPOSED 24 h after the job ends), with no continuation (exact).

**Evidence class:** E2 (F6, F7, F8, F11; 03_A3 F24, F27, F28, F31), E1 (CL-048), E5
**Evidence:** CL-026…CL-028, CL-048.
**Options considered:**
- (a) a separate runtime and status model per product;
- (b) one canonical model with exact per-surface adapters;
- (c) one canonical model exposed everywhere, giving up wire compatibility.

**Why not the others:**
- (a) gives four implementations of budgets, cancellation, events and webhooks, which then drift.
- (c) breaks every Exa client.

**Invariant:**
- Terminal states are absorbing.
- Each job's event `seq` is strictly increasing and gap-free.
- Every unit of job work is charged to a job that could have been stopped (INV-6).
- A schedule never runs two instances of the same monitor at once.

**Failure mode:**
- **A duplicate webhook delivery:** consumers deduplicate on the event id.
- **A lost cancellation during failover:** cancel is recorded as an event before it is acknowledged, and workers check the log at every step boundary (I4).

**Implication for the spec:**
- **I4:** the runtime, and the canonical model as CT-B1-21.
- **I1–I3:** map their products onto it.
- **J1:** concurrency.
- **K2:** job tracing.

**Outline delta:** CONFIRMS HD-7; EXTENDS CT-007…CT-011.

### D13 — The entity payload and entity identity

**Decision:**

**Payload.** `entities[]` is a union discriminated on `type`, with entries `{id, type, version, properties}`:
- `id` is the **canonical entity-page URL** in our namespace, `{entityHost}/<type>/<opaque id>`.
- `version` is the **per-type schema version**, an integer of at least 1. It is not an entity revision.
- `properties` follows that type's schema at that version.
- **Fidelity.** `company`, `person` and `publication` are exact, with the property sets of F13. `place` is extended: the reference documents no `place` type, and Q-13 puts places at full depth (a design choice; Q-51; ADR-081).

**Two identities** (a design choice; Q-51; ADR-081). On an entity-backed result:
- `url` is the source document (an external profile, a homepage, an arXiv PDF);
- `id` equals `entities[0].id`, the entity page.

Entity links are joined onto ordinary documents **at read time**, on both `/search` and `/contents`. This is the HD-1 feed contract from the KE to serving.

**Identity rules (INV-9 refined).**
- An entity id is never reused.
- An id is stable across releases, re-indexing and model changes.
- When two entities are merged (HD-6, reversible resolution), the losing id **resolves to the survivor**:
  - `/contents` on the old id returns the survivor's page;
  - `results[].id` and `entities[0].id` show the survivor;
  - `statuses[].id` echoes the id that was requested (exact);
  - `extended` adds `resolvedFrom: <old id>`.
- When an entity is split, the original id stays with the primary cluster and new ids are minted. A resolution that is later undone makes the old id live again.

**Schema evolution.**
- A breaking change to a type bumps its `version`: removing or renaming a property, or changing its meaning.
- Exa's `properties` objects are closed (F13), so in `compat` even an **added** property needs a version bump. In `extended`, added properties can appear without one.
- During a 90-day window (D14) the old version stays the default, and the new one is opted into with `<P>-Beta: entity-<type>-v<N>`.

**Types and tiers:**

| `type` | Fidelity | Tier | Notes |
|---|---|---|---|
| `company` | exact | C0 | |
| `person` | exact | C0 | |
| `publication` | exact | C0 | |
| `place` | extended | C1 | Places listing, view (c) |
| a generic, extensible `custom` schema per Q-13 | extended | C2 | |
| flight-style live entities | extended | C2 | the worked example, view (b) |
| `product` | extended | C3 | Exa mentions "product listing pages" but publishes no schema |

**Websets entity types** stay exact: `company`, `person`, `article`, `research_paper`, `custom`. They map internally to `company`, `person`, a web document (no entity), `publication`, and a generic schema. Webset items carry an extended `entityId` whenever the KE resolves them (§4.6).

**Evidence class:** E2 (F13; S-046 `SearchResultOutput.entities`), E1 (CL-015), E5
**Evidence:** 03_A3 F11; 01_A7 F7, F9, F11.
**Options considered for `id`:**
- (a) an opaque id, with a separate URL field;
- (b) the entity-page URL as the id;
- (c) a database key such as `person:123`.

**Why not the others:**
- (a) and (c) lose the property that an entity id can be fetched with `/contents`, which is what makes the Library view work.

**Invariant (INV-9 refined):**
- Every entity id is a canonical, fetchable entity-page URL in our namespace.
- It is never reused.
- After a merge it resolves to the survivor.

**Failure mode:**
- **A client caches a merged-away id.** *Mitigation:* it still resolves.
- **A split moves facts to a new id.** *Mitigation:* the page of the old id lists the new ids as related entities (F3 decides the mechanics).

**Implication for the spec:**
- **CT-B1-13**, the replacement for CT-004.
- **F1/F3:** the KE owns minting and resolution.
- **G4/H5:** the join.

**Outline delta:** EXTENDS HD-6 and INV-9; CONFIRMS CL-015.

### D14 — Lifecycle, versioning, betas and deprecated surfaces

**Decision:**

**Lifecycle states.**
- Every operation, field and enum value carries `x-<P>-lifecycle` ∈ {`stable`, `beta`, `legacy`, `deprecated`, `removed`}.
- Deprecated, legacy and removed items name an `x-<P>-replacement`, and open enums are marked (REQ-A3-01).

**Versioning (exact).**
- The core paths are unversioned (`/search`, `/contents`, …) and Websets keeps `/v0/`.
- Within a lifecycle state, changes are additive and land in the `extended` profile only (INV-B1-a).

**Beta features.**
- A beta needs a dated token in `<P>-Beta` (comma-separated). `Exa-Beta` is accepted as an alias.
- Missing token: `400 INVALID_REQUEST` naming the token (exact).
- Tokens for features that are already stable are accepted as no-ops. Exa's SDKs still send `agent-2026-05-07` (09_A8 F9).

**Deprecation (extended).**
- A deprecated operation sends a `Deprecation` response header (exact for Find Similar; extended to every deprecated operation).
- Once a removal date exists, a `Sunset` header names it as well.
- Removal needs at least **90 days** of notice after the removal date is published (extended; Exa promises none).
- After removal, the operation returns **410** with `ENDPOINT_REMOVED` and the replacement named in `error`.

**Dispositions of the deprecated and removed items:**

| Item | Exa status (F9) | Clone | Tier |
|---|---|---|---|
| `POST /research/*` | removed (410) | **omitted:** 410 `ENDPOINT_REMOVED` → Agent | — |
| `POST /context` | deprecated; absent from the OpenAPI | **omitted:** 410 `ENDPOINT_REMOVED` → Search with highlights (the §4.8 recipe) | — |
| `POST /findSimilar` | deprecated, still served | **compatible, deprecated:** kNN over the stored document vector, `Deprecation` header | C1 |
| `type: instant`, `fast` | legacy → `lite` | **alias** to the `lite` *compute* profile with the *full* parameter set (F5), plus `LEGACY_VALUE` | C0 |
| `type: deep-reasoning` | legacy → `deep` | **alias** to `deep` with a stronger reasoning model, plus `LEGACY_VALUE` | C0 |
| `type: neural`, `keyword`, `hybrid` | SDK-only values (09_A8 F6) | **alias** to `auto`, plus `LEGACY_VALUE`. Extended: the OpenAPI does not list these values | C0 |
| `contents.livecrawl` | deprecated | **alias**, mapped per D10; combining it with `maxAgeHours` is 400 | C0 |
| `livecrawl: auto` | SDK-only value (09_A8 F6) | **alias** to omitted (fallback), plus `LEGACY_VALUE` | C0 |
| `includeText` / `excludeText` | deprecated, approximate | **compatible:** word-level filter over the candidates' stored text, before the final top k; ignored with `IGNORED_FIELD` for `company`/`people` (exact) | C0 |
| `contents.context` (bool or object); response `context` | deprecated | **compatible:** a concatenation of `text`/`highlights` | C1 |
| `subpages` / `subpageTarget` on `/search` | deprecated | **compatible:** run as an inline `/contents` subpage expansion | C1 |
| `crawledBeforeDate` | deprecated alias | **alias** of `snapshotAsOf`; sending both is 400 | C2 (with Snapshot) |
| `highlights.numSentences` | deprecated | **alias:** `maxCharacters ≈ 1,333 × n` | C0 |
| `highlights.highlightsPerUrl`, `useAutoprompt`, `startCrawlDate`/`endCrawlDate` | ignored | **exact:** ignored with `IGNORED_FIELD` | C0 |
| `summary.maxTokens` | deprecated | **compatible:** honoured as a cap | C0 |
| `resolvedSearchType` | deprecated; may be `""` | **exact:** always `""` | C0 |
| `results[].highlightScores` | removed | **omitted** | — |
| `category: "tweet"` | removed (400) | **exact:** 400 | C0 |
| `category: "pdf"`, `"github"` (deprecated categories) | open-string hint | **exact:** treated as a hint | C0 |

**Evidence class:** E2 (F5, F9; 03_A3 F1, F22, F25, F29, F37), E5
**Evidence:** CL-016, CL-017; RK-002 (contract churn).
**Options considered:**
- (a) mirror the current surface only, dropping everything deprecated;
- (b) mirror everything, removed surfaces included;
- (c) the dispositions above.

**Why not the others:**
- (a) breaks existing clients for no saving: the aliases are table-driven.
- (b) resurrects `/research`, which Exa itself retired.

**Invariant:**
- A deprecated or legacy input is either honoured or loudly ignored, never silently dropped (INV-8).
- A removed surface answers 410 with a named replacement.

**Failure mode:** An alias drifts from Exa's semantics. *Mitigation:* alias-table tests; the delta round (RK-002) re-checks Exa's changelog.
**Implication for the spec:** CT-B1-23, CT-B1-29.
**Outline delta:** CORRECTS the 03_A3 matrix rows "deprecated → omitted (accept and warn)" for text filters and legacy types, and confirms the meta-plan §3.1.1 default.

### D15 — The warnings and notices registry (fail loud)

**Decision:** These are two registries with open code sets.
- **`warnings[]`** are for the developer: "Log them; do not pass them to a model".
- **`notices[]`** are for the model: "Pass them to your model with the results".

Neither ever changes the status code or the results (exact). Both are omitted when empty (exact).

**Where they appear:**
- On Search, both profiles. The code sets are open, so new codes are valid in `compat` (F13).
- On `/contents`, only in `extended`: Exa's `ContentsResponse` has no field for them.

**Codes:**

| Code | Kind | Fidelity | When |
|---|---|---|---|
| `IGNORED_FIELD` | warning | exact | an accepted field has no effect (`path` is a JSON Pointer) |
| `RESTRICTIONS_RELAXED` | notice | exact | a query operator such as `site:` or a quoted phrase was relaxed; `details.relaxed[]` |
| `LEGACY_VALUE` | warning | extended | a legacy value was aliased: `fast`, `livecrawl`, … |
| `ALIASED_VALUE` | warning | extended | a brand-bearing input alias was used (D2) |
| `DEPRECATED_FIELD` | warning | extended | a deprecated field was honoured |
| `CLAMPED_VALUE` | warning | extended | a value was reduced, e.g. subpages limited by "system constraints" (S-046) |
| `STALE_CONTENT` | notice | extended | a stale fallback was served (D10 row 6) |
| `CONTENT_UNAVAILABLE` | notice | extended | results were omitted because the requested content was missing (D10 rows 7, 10, 12) |
| `PARTIAL_RESULTS` | notice | extended | a retrieval backend or the deep loop hit its deadline or budget, so the results are partial |
| `SNAPSHOT_FILTERED` | notice | extended | candidates were dropped for lack of a stored version ≤ t |

**Evidence class:** E2 (03_A3 F6; S-046 `SearchWarningOutput`, `SearchNoticeOutput`), E5
**Evidence:** 03_A3 F10; INV-8.
**Options considered:**
- (a) only Exa's two codes;
- (b) a registry with extended codes;
- (c) put degradation in HTTP status codes, such as 206.

**Why not the others:**
- (a) leaves partial results and stale fallbacks silent.
- (c) breaks the documented rule that warnings and notices never change the status.

**Invariant (INV-8):** Every degradation, relaxation, alias or omission that changes what the caller receives is disclosed in a warning or a notice. It is never silent.
**Failure mode:** Notice spam that models learn to ignore. *Mitigation:* at most one notice per code per response, carrying a count in `details`.
**Implication for the spec:** CT-B1-22; H2 emits `PARTIAL_RESULTS` from the request DAG.
**Outline delta:** CONFIRMS INV-8 (03_A3 F6).

### D16 — How the tiers are assigned

**Decision:** Tiers are assigned by four rules:
1. **C0 is the spine.** It is what an end-to-end system needs both to tell the Exa-specific story and to meet the table stakes (03_A3 F38):
   - search with tiers and filters;
   - clean contents under a freshness policy;
   - typed entities joined onto documents, with Library pages;
   - synthesis with field-level grounding;
   - one durable agentic job (Agent);
   - one verified collection product (Websets).
2. **An item that needs a plane capability C0 does not build is C2.** The capabilities in question: a version index over the crawl history, a replicated read region, multi-release retention, or a federated tool registry.
3. **An item that needs a new trust, tenancy or compliance boundary is C3.**
4. **Thin platform-shell items** (Q-4) are C0 only where a C0 surface cannot run without them: keys, admission and the error, request-id and cost conventions.

The resulting order is C0 → C1 → C2 → C3. §6 lists the items and their dependencies.

**Status:** PROVISIONAL (`q_candidate`: ratify at G1).
**Evidence class:** E5
**Evidence:** Q-4, Q-13, Q-22, Q-32, Q-33, HD-8; 03_A3 F38 (table stakes vs. Exa-specific).
**Options considered:**
- (a) a minimal C0: Search, Contents and Answer only, with every agentic product in C1;
- (b) the spine above;
- (c) everything in C0.

**Why not the others:**
- (a) defers the two products Exa's public job postings and the operator emphasise: research agents and Websets (Q-4, A5). It also leaves HD-7's runtime untested by the first build.
- (c) makes the first build unbounded.

**Invariant:** Every item's dependencies sit in its own tier or an earlier one, so the tier graph is acyclic.
**Failure mode:** C0 is too large for the first ladder stages. *Mitigation:* X4 stages C0 internally (S0 Search+Contents → S1 entities → S2 synthesis and Answer → S3 Agent and Websets) without changing the tiers.
**Implication for the spec:** The scope register (SC-…) and the X4 ladder.
**Outline delta:** answers meta-plan §3.7 ("B1 confirms the scope tiers").

## 4. Per-surface contracts

Each section uses the same aspect list: request/response, errors, idempotency and retries, determinism, freshness, latency and cost, sync or async, pagination, versioning, fidelity and tier. Cross-surface rules from §3 are cited by number rather than repeated.

**Latency targets** are PROPOSED design inputs (E5) for B2 to confirm. They are **server-side**: from gateway ingress to the last byte, excluding client network time (REQ-A4-10). Exa's published figures are context only: mostly client-side p50s (04_A4 F7), with conflicts CF-012 and CF-014. B1 cites neither as a target, which partly resolves OQ-016: our measurement point is fixed even though Exa's is not.

### 4.1 Search (`POST /search`: every tier)

**Purpose.** Ranked documents, or entity-backed documents, for long and compositional agent queries, with optional inline contents and optional synthesis. Owners: H1–H5, G, and F5 for the entity paths.

**Tier profiles.** A tier is a *capability profile* plus a *compute profile* over one served set (CL-014, CL-018, CL-019; HD-12).

| `type` | Lifecycle | Accepted parameters | Compute profile | Live fetch | `outputSchema` | Server deadline (PROPOSED) | p50 / p99 target, server (PROPOSED) | Rate class | Determinism (D9) |
|---|---|---|---|---|---|---|---|---|---|
| `lite` | stable | **Closed allow-list** (exact): `query`, `objective`, `userIdentifier`, `metadata`, `category`, `numResults`, `contents.text`, `contents.highlights`, `contents.snapshotAsOf`, `userLocation`, `includeDomains`, `excludeDomains`, `startPublishedDate`, `endPublishedDate`, `moderation`, `compliance`. Anything else is `400 INVALID_REQUEST_BODY` naming the field. `null` counts as unset; `false` and `[]` count as set | cache-only hybrid retrieval with a light rerank | never | no | 1 s | 0.2 s / 0.6 s | search | ranking stable |
| `auto` (default) | stable | the full parameter set (F7 of 03_A3) | hybrid retrieval, fusion, rerank and hydration (HD-3) | when `maxAgeHours` is set | yes, +≈2 s | 5 s, plus `T` with live fetch | 1.0 s / 2.5 s; with synthesis +2 s / +5 s | search | ranking stable, synthesis excluded |
| `deep-lite` | stable | full, plus `additionalQueries` (1–10) and `systemPrompt` | a bounded synchronous agentic loop with a small budget | as `auto` | yes | 15 s | 4 s / 8 s | search-deep | none |
| `deep` | stable | as `deep-lite` | a bounded loop with a larger budget | as `auto` | yes | 60 s | 10 s / 30 s | search-deep | none |
| `instant`, `fast` | legacy → `lite` (alias) | **the full set** (F5) | `lite` compute; live-fetch and synthesis options run as they do on `auto` | as `auto` | yes | 5 s | `lite`'s targets when neither live fetch nor synthesis is used | search | ranking stable |
| `deep-reasoning` | legacy → `deep` (alias) | as `deep` | `deep` with a stronger reasoning model | as `auto` | yes | 90 s | 20 s / 50 s | search-deep | none |
| `neural`, `keyword`, `hybrid` | SDK-only legacy values (09_A8 F6) → `auto` (alias, extended) | the full set | `auto` compute | as `auto` | yes | 5 s | as `auto` | search | ranking stable |
| any other value | — | `400 INVALID_REQUEST_BODY` naming the value. The enum is open for *responses and future values*, not for unknown *inputs* | — | — | — | — | — | — | — |

**When the deadline is hit:**
- If at least one result is ready, the request returns 200 with a `PARTIAL_RESULTS` notice (D15).
- Otherwise it returns `504 DEADLINE_EXCEEDED`.

**Deep loops.**
- The internal budget is configuration, not public: maximum searches, maximum tokens and the deadline.
- `numResults` does not bound the number of searches (exact; 03_A3 F13).
- When a loop hits its budget, the request returns what it has, with `PARTIAL_RESULTS`.

**Request semantics.** All exact unless noted; the full rows are in §5.
- **`query`** is required (minimum length 1).
- **`numResults`:** default 10, range 1–100. More than 100 is C2, plan-gated with `NUM_RESULTS_EXCEEDED`. More than 100 together with highlights is `INVALID_NUM_RESULTS`.
- **Domain filters:** `includeDomains`/`excludeDomains` take at most 1,200 entries each. An entry is a hostname, a hostname plus a path prefix, or a `*.` wildcard. These are **hard filters**.
- **Published-date filters** use the publication clock (D10).
- **`userLocation`** is a country code, or `{country, latitude, longitude}`. Coordinates are used only for near-me intent.
- **`moderation`** defaults to false and filters unsafe results. This is C1; C0 has the content-policy refusal hook, `403 PROHIBITED_CONTENT`.
- **`objective`** (at most 4,096 characters) is a second text channel into ranking and synthesis.
- **`systemPrompt`** guides synthesis and deep loops only.
- **`flags`** is an experimental string array and never part of the stable contract. Flags are allow-listed per tenant into internal feature flags, and an unknown flag produces `IGNORED_FIELD` (09_A8 F6).
- **Unknown fields** follow D4: `lite` returns 400; the other tiers return `IGNORED_FIELD`.
- **Query language:** by default, results are limited to the language detected in the query (exact behaviour). This needs language identification at query time and as document metadata (ledger row D2).

**Category routing.** The categories are first-class routing hints (D1; CF-009). Each declares its filter capability matrix (exact semantics; 03_A3 F10):

| `category` | Backing (HD-1 view shapes) | Published-date filters | `excludeDomains` | `includeDomains` | Text filters | `entities[]` | Tier |
|---|---|---|---|---|---|---|---|
| `company` | dedicated entity index (d) plus entity pages (a) | **400** | allowed | allowed | ignored, `IGNORED_FIELD` | `company` | C0 |
| `people` | dedicated entity index (d) plus entity pages (a) | **400** | **400** | allowed | ignored, `IGNORED_FIELD` | `person` | C0 |
| `publication` | dedicated publication index fused with web (d) | allowed | allowed | allowed | allowed | `publication` | C0 |
| `news` | news slice of the web index | allowed | allowed | allowed | allowed | — | C0 |
| `personal site`, `financial report` | slices of the web index | allowed | allowed | allowed | allowed | — | C1 |
| other strings | a ranking hint (exact) | allowed | allowed | allowed | allowed | as matched | C0 |
| `tweet` | deprecated (03_A3 F37): 400 (a design choice) | — | — | — | — | — | C0 |
| none | every index, fused (REQ-A7-03); geo intent adds a Places listing (C1) | allowed | allowed | allowed | allowed | for entity-backed results | C0 |

An unsupported filter gets a 400 whose message names the filter and the category's limit (a design choice; Q-51; ADR-081).

**Response** (`compat`, exact):

```
{ requestId,
  results[{ title, url, id, publishedDate, author, image, favicon,
            text?, highlights?, summary?, subpages?, entities?, extras? }],
  costDollars, searchTime, warnings?, notices?, resolvedSearchType: "",
  output? }
```

- `output` is present only with `outputSchema`.
- `auto` returns **no `score`** (exact).
- Contents are absent unless requested (wire default; exact).
- **`extended` adds** `results[].observedAt`, `contentOrigin` and `resolvedFrom`.
- **Headers:** `x-request-id`, `x-<P>-release`, the queue headers and the region headers.

**Synthesis** (`outputSchema`, `stream`).
- **Schema:** a root `text` or `object`. The limits are checked before retrieval starts, and a violation is `400 INVALID_JSON_SCHEMA`:
  - at most 10 properties in total, nested and array-item properties included;
  - at most 2 levels of nesting;
  - every array defines `items`.
- **Response:** `output{content, grounding[{field, citations[], confidence ∈ low|medium|high}]}` (exact). A field that the evidence does not support is `null`, never invented (INV-5; F6 applies the same rule to Agent).
- **SSE** only when `outputSchema` is set (exact).
  - Chunk types: `text-delta`, `grounding`, `results` (carrying warnings and notices), `stream-reset` (`streamReset: true`), `done` (with `output`, `searchTime` and `costDollars`) and `error`. Chunks also carry `choices[]`, in the OpenAI style. The stream ends with `data: [DONE]`.
  - When an internal synthesis retry happens, the server sends `stream-reset` and the client discards the text and grounding it has accumulated (exact semantics; at most 1 reset per stream, PROPOSED).
  - An `error` chunk is followed by `[DONE]`.
  - A validation error before streaming starts is an ordinary JSON error.
- **Non-streaming:** if synthesis fails twice, the request returns `500 SYNTHESIS_FAILED`, unbilled.
- **One synthesis engine** serves Search, Answer and Monitors (DI-A3-06; §4.4).

**Errors** (D4):
- `400 INVALID_REQUEST_BODY` (a field is named) or `INVALID_REQUEST` (options conflict);
- `INVALID_NUM_RESULTS`, `NUM_RESULTS_EXCEEDED`, `INVALID_JSON_SCHEMA`;
- 401, 402, 403 (`FEATURE_DISABLED`, `PROHIBITED_CONTENT`, `TEAM_BLOCKED`), 429, 500, 503 and 504.

**Idempotency:** a pure read (D8). **Freshness:** D10 rows 3–8, 11–15. **Cost:** the `search.request{type}` and `result_over_included` units (D6). **Sync:** yes, with SSE for synthesis. **Pagination:** none (D11). **Versioning:** D14.

**Failure modes (for H2 and K2):**
- **A backend or shard misses its deadline:** results are fused without it and flagged `PARTIAL_RESULTS`.
- **The content store misses a finalist:** the result is omitted (when contents were requested), with `CONTENT_UNAVAILABLE`.
- **The reranker fails:** the request falls back to the fused order, with `PARTIAL_RESULTS`. A 503 is used only if retrieval itself failed.
- **Exact-repeat floods:** the result cache absorbs them (D9).

**Fidelity / tier:** compatible-to-exact field by field (§5), C0. Larger `numResults` is C2 and `moderation` filtering is C1.

### 4.2 Contents (`POST /contents`, and inline `contents` on Search)

**Purpose.** Clean content for given URLs or ids under an explicit freshness policy, with per-item status and provenance. Owners: C6 (live fetch), D1 (extraction), H5 (highlights), G5 and E1 (the store and history).

**Request** (exact).
- **Input:** `urls` or `ids`, 1–100 entries of at most 2,048 characters each, but not both; sending both is `400 INVALID_REQUEST`. The two are interchangeable, and a Search `id` can be passed as a URL.
- **`text`:** `true` or `{maxCharacters, includeHtmlTags, linkStyle, verbosity, includeSections, excludeSections}`.
  - `maxCharacters` is at most 5,000,000 on `/contents` and 1,000,000 inline on `/search`.
  - `includeHtmlTags` defaults to false, which means Markdown.
  - `linkStyle` is `full` or `citation`.
  - `verbosity` is `compact`, `standard` or `full`, default `compact`.
  - The section filters (`includeSections`, `excludeSections`) take {header, navigation, banner, body, sidebar, footer, metadata} and are "Best-effort".
- **`highlights`:** `true` or `{query, maxCharacters (≤ 1,000,000 per URL), verbosity (beta), dynamic (beta, C1)}`.
- **`summary`:** `{query, schema, maxTokens (deprecated)}`.
- **`extras`:** links, imageLinks, richImageLinks, richLinks and codeBlocks, 0–1,000 each.
- **Freshness:** `maxAgeHours`, `livecrawlTimeout`, `snapshotAsOf`, and the deprecated `livecrawl` and `crawledBeforeDate` (D10, D14).
- **Subpages:** `subpages` 0–100 per request (`SUBPAGES_LIMIT_EXCEEDED` above that), plus `subpageTarget`.
- **Other:** `compliance` and `userIdentifier`.

**Response** (exact):

```
{ requestId, results[], statuses[{id, status: success|error, source?: cached|crawled,
  error?{tag, httpStatusCode}}], costDollars, searchTime }
```

- `statuses[].id` echoes the requested id.
- A request with some failed URLs still succeeds (a 200).
- **`extended` adds:**
  - `warnings[]` and `notices[]`, the only place Contents can carry them (D15);
  - `results[].observedAt`, `contentOrigin` (`index_cache | live_fetch | render | entity_revision | snapshot`, an open enum) and `resolvedFrom`.
- **No streaming** (exact).

**Per-URL error tags** (exact, plus the D1 extensions):
- `CRAWL_NOT_FOUND`, `CRAWL_HTTP_{n}`, `CRAWL_TIMEOUT`, `CRAWL_LIVECRAWL_TIMEOUT`;
- `SOURCE_NOT_AVAILABLE`, `UNSUPPORTED_URL`, `CRAWL_UNKNOWN_ERROR`;
- `CONTENT_NOT_CACHED`, `ENTITY_NOT_FOUND` (an entity id that never existed; a merged id resolves, D13).

`httpStatusCode` describes the target page, never our response.

**Safety of user-supplied URLs.** These are contract-level rules; C4 and K3 own the mechanism.
- A scheme other than `http` or `https` is `UNSUPPORTED_URL`.
- Targets that resolve to loopback, private, link-local or cloud-metadata ranges are refused as `SOURCE_NOT_AVAILABLE`. The check runs before connecting and again after every redirect hop.
- Redirects are followed for at most 5 hops (PROPOSED). Every hop is re-checked.
- Subpage expansion is a bounded crawl on the user-fetch identity. It stays on the start URL's registrable domain unless `subpageTarget` names other paths (PROPOSED), and it draws on per-host politeness accounting shared with the crawler (HD-11).

**Highlights** are per-request, query-dependent model inference over the stored copy, never precomputed per document (REQ-A4-02).
- With bare `true`, highlights are relevance-sized, and the length varies by result (exact; 03_A3 F16).
- `maxCharacters` is a budget per URL.
- `dynamic` (C1, behind a `<P>-Beta` token) shares one budget across the result set and "is not compatible with maxCharacters" (exact). Whether it is GA or beta is CF-008; the OpenAPI wins (D1).

**Summaries** are one LLM call per page, optionally shaped by a JSON schema, and returned as a JSON *string* (exact).

**Costs.**
- **On `/contents`,** each content type is a billable page unit (exact).
- **On `/search`,** text and highlights for the first 10 results cost nothing extra. That is a pricing rule, held as configuration.
- **Failed URLs** are not billed.

**Cached path:** p50 ≤ 150 ms and p99 ≤ 600 ms for at most 10 cached URLs, excluding highlights and summaries. Highlights add ≤ 100 ms p50 / 250 ms p99 for ≤ 10 URLs (a per-request model; the 100 ms is an E1 anchor, CL-038). Summaries add an LLM call, ≈ 1–3 s.
**Live path:** bounded by `T` per URL, with URLs fetched in parallel. The request deadline is `T` plus 2 s (PROPOSED).

**Other aspects:**
- **Rate:** 100 QPS per team (exact default).
- **Idempotency:** a pure read. A live fetch writes back an observation (INV-1), but the response is unchanged by a retry.
- **Determinism:** content stability (D9).
- **Fidelity / tier:** exact for the contract and the freshness state machine; compatible for highlight sizing, which is our model (HD-9). C0; Dynamic Highlights C1; `snapshotAsOf` C2.

### 4.3 Find Similar (`POST /findSimilar`, deprecated)

**Contract** (compatible, deprecated).
- **Request:** `url` (minimum length 3), `numResults`, the domain filters, the published-date filters, `category`, `excludeSourceDomain`, `contents`, and the deprecated text filters and crawl dates.
- **Response:** Search-shaped results **with `score`**, plus `Deprecation: true` (design choices; Q-51; ADR-081).
- **`excludeSourceDomain`** matches the **hostname**, not the registrable domain (a design choice).
- **Mechanism:** kNN over the *stored* document vector of the source URL. There is no query encoder.
- **Source URL not in the store:** fetch it live through the user-fetch identity, embed it, then search. PROPOSED; this costs a model call.

**Other aspects:**
- **Cost:** the `lite` request price (configuration).
- **Latency:** p50 ≤ 150 ms and p99 ≤ 400 ms when the source is stored (PROPOSED).
- **Determinism:** ranking stable.
- **Tier:** **C1**. It is cheap, it reuses a kNN primitive that Websets ("more like these") and deduplication need anyway, and Exa still serves it.
- **Fidelity:** compatible, deprecated (D14; REQ-A3-20 becomes a MAY).

### 4.4 Answer (`POST /answer`, plus SSE)

**Request** (exact unless noted):
- **`query`** is required. `stream` and `text` default to false.
- **`model`** ∈ {`exa`, `exa-pro`, `exa-research`, `exa-fast`} (aliases, D2), with canonical names `standard | pro | research | fast` and a default of `standard`.
- **Other fields:** `systemPrompt`; `userLocation`; `outputSchema` (JSON Schema draft-07); `userIdentifier`.

**Response** (exact): `{requestId, answer: string | object, citations[{title, url, publishedDate, author, id, image, favicon, text?}], costDollars}`.

**SSE chunks** (exact): `text-delta`, `citations`, `cost`, `error`.

**Semantics.**
- Answer is a thin synchronous orchestration: Search (`auto` by default; the model choice maps to the retrieval depth, PROPOSED), then hydration of highlights or text, then **the shared synthesis engine** (§4.1), then citations.
- Every claim in `answer` is supported by at least one entry in `citations`.
- **When evidence is insufficient,** the answer says so explicitly and returns what it found. It never fabricates (extended guarantee; I1 owns the grounding check).
- **Insufficient evidence plus `outputSchema`:** unsupported fields are `null`, matching the Agent rule (F6).

**Other aspects:**
- **Errors:** as Search (D4), plus `INVALID_JSON_SCHEMA`.
- **Determinism:** none, because the stage is generative (D9).
- **Freshness:** as Search `auto` (lanes L1–L3; L4 is not exposed, because Answer has no `maxAgeHours`).
- **Latency:** p50 ≤ 2 s and p99 ≤ 6 s; time to first token in a stream ≤ 1.2 s at p50 (PROPOSED).
- **Rate:** the search class. **Cost:** `answer.request{model}`.
- **Façade:** `/chat/completions` with `model: <answer model>` is C3 (§4.14).
- **Fidelity / tier:** compatible; C0.

### 4.5 Agent (`/agent/runs`; the replacement for the Research API)

**Operations** (exact paths, renamed hosts only):

| Operation | Contract |
|---|---|
| `POST /agent/runs` | Returns the run object immediately (200), or, with `Accept: text/event-stream`, an SSE stream whose first event, `agent_run.created`, carries the run id |
| `GET /agent/runs` | List: newest first, limit 20/100, cursor = the last run id |
| `GET /agent/runs/{id}` | Fetch one run |
| `POST /agent/runs/{id}/cancel` | Hard stop, no results. On a terminal run: returns it unchanged |
| `POST /agent/runs/{id}/stop` | Graceful stop, keeps the results. `high`, `xhigh` and `ultra` only; on other efforts, `400 INVALID_REQUEST`. On a terminal run: returns it unchanged |
| `DELETE /agent/runs/{id}` | Terminal runs only, else `409 JOB_NOT_TERMINAL` (extended) |
| `GET /agent/runs/{id}/events` | JSON by `cursor`, or SSE replay with `Last-Event-ID`. C1 extended: `?follow=true` keeps streaming until the run ends |

**Request.**
- **`query`** (required) and **`systemPrompt`**.
- **`effort`** ∈ {`minimal`, `low`, `medium`, `high`, `xhigh`, `auto` (default), `ultra`}.
- **`input{data[], exclusion[]}`.**
- **`outputSchema`:** JSON Schema draft-07, 2019-09 or 2020-12. An invalid schema fails fast with `INVALID_OUTPUT_SCHEMA`.
- **`previousRunId`:** a completed run of the same team. Otherwise `PREVIOUS_RUN_NOT_FOUND` or `PREVIOUS_RUN_NOT_COMPLETED`. Refused under ZDR.
- **`metadata`.**
- **`dataSources`** (at most 5; C2, Connect).
- **`budget{maxCostDollars ($1–100), maxDurationSeconds (300–10,800; `ultra` only)}`.**
- **`userIdentifier`.**
- **The `Idempotency-Key` header** (D8).
- **`effort: max`** (C2) is an SDK-only Exa beta level above `ultra` (09_A8 F9). It is accepted only with its dated beta token; without the token it is a 400.
- **Unknown fields** are a 400 naming the keys. The endpoint is strict (09_A8 F22; D4).
- **`previousRunId` with no `userIdentifier`:** the run inherits the continued run's identifier (09_A8 F12).

**Run object** (exact):

```
{ id: "agent_run_…", object: "agent_run", status, stopReason, createdAt, completedAt,
  request, error{type, code, message}?, output{text, structured, grounding[{field, citations, confidence?}]},
  usage{agentComputeUnits, searches, emails, phoneNumbers, dataSources?},
  costDollars{total, agentCompute, search, emails, phoneNumbers, dataSources?} }
```

**Stop reasons** form an open enum: `schema_satisfied`, `budget_reached`, `time_limit_reached`, `iteration_limit_reached`, `token_limit_reached`, `stopped`, `error`, `cancelled`. Every reason except `error` and `cancelled` means the run completed and returned what it found (exact).

**Events.** The schema has `agent_run.created`, `started`, `completed`, `failed` and `cancelled`, plus progress events (`agent_run.source.added` and tool events with a `callId`, per 03_A3 F24). They are open, and clients tolerate unknown types.

**Efforts and internal budgets.** I2 and I4 own the numbers. Each fixed effort is a **fixed-price contract** that the runtime enforces with hard internal caps on steps, tokens and wall clock. Hitting a cap returns `iteration_limit_reached` or `token_limit_reached` with partial output, never an overrun.
- `auto` and `ultra` are metered, with default caps of $5 and $20. When metered cost exceeds the cap, the run is billed the cap and the quantities are scaled in proportion (exact).
- For fixed efforts, `maxCostDollars` caps only contact enrichment and must cover the fixed price (exact; F6).
- Typical `ultra` duration is about 30 minutes, with a 3-hour ceiling (03_A3 F24). Its soft deadline makes the agent stop starting new work.

**Concurrency and rate.**
- Concurrency: 50 active runs per team (`429 CONCURRENCY_LIMIT_REACHED`).
- A start costs 2 QPS tokens. Polling is exempt (D7).

**Other aspects:**
- **Errors:** the Agent envelope (D4).
- **Freshness:** whatever its tools see (L1–L4).
- **Determinism:** none.
- **Pagination:** D11.
- **Retention:** D12.
- **Sync / async:** async and durable.

**Connect** (C2): `dataSources: [{provider}]` enables all of a provider's tools for the run. CT-B1-30 is the tool-registry contract:
- each provider has an id, tool schemas, a per-call cost and a ZDR-eligibility flag;
- a call that finds no match is free (exact for the providers Exa lists);
- a ZDR team that attaches a non-eligible provider gets a 400 naming the provider (exact).

We ship 0–1 demo providers. Federation stays outside the corpus (HD-1).

**Fidelity / tier:** compatible (exact names, enums and operations); C0. Connect is C2. The `/responses` façade is C3.

### 4.6 Websets (`/v0/websets`), imports, enrichments, preview

**Operations** (exact): create (201; 409 on a duplicate `externalId`), list (25/100), get by `id` or `externalId` (with `expand=items` for the first 100 items), update (title and metadata only), delete, cancel (stops all operations; the webset becomes `idle`), searches (create, get, cancel), enrichments (create, get, update, delete, cancel), items (list 20/100 with a `sourceId` filter, get, delete), preview (422 when the query cannot be decomposed), and `GET /v0/teams/me` for concurrency.

**Create.** `{title?, search?, import[]?, enrichments[]?, exclude[]?, externalId? (≤ 300), metadata?}`. The webset starts processing automatically. The `Idempotency-Key` header is also accepted (D8).

**Search.** `{query (1–5,000), count (≥ 1; a **target, not a guarantee**), entity?, criteria[1–5]{description ≤ 1,000}?, maxPeoplePerCompany? (soft cap), exclude[], scope[], recall? (estimate), behavior: override (default) | append, metadata}`.
- When omitted, `entity` and `criteria` are "Detected from the query" and "Generated from the query" (exact).
- A new search on an existing webset by default "reuse[s] the previous Search results and evaluate[s] them against the new criteria" (exact).
- **`progress`:** `{found, analyzed, completion 0–100, timeLeft}`.
- **`recall`:** `{expected, reasoning}`.
- **`canceledReason`:** `webset_deleted | webset_canceled | out_of_credits`.
- **`costDollars`** only for pay-as-you-go teams.

**Item.** `{id, object: "webset_item", source: search | import, sourceId, sourceEntityId?, scopeId?, websetId, properties (typed by entity), evaluations[{criterion, reasoning, satisfied: yes | no | unclear, references[]}], enrichments[{status, format, result[], reasoning, references[], enrichmentId}], createdAt, updatedAt}`.
- **Only a candidate that is `yes` on every criterion becomes an item** (exact; CL-027).
- `unclear` is not `no`: an `unclear` candidate is not an item, but it is kept in the search's internal verification ledger for re-verification (I3).
- **`extended` adds** `entityId`, the KE entity id when one is resolved (D13), plus an item `provenance` summary.

**Enrichment.** `{description (1–5,000), format: text | date | number | options | email | phone | url (auto-selected when omitted), options[1–150], metadata}`.
- Deleting an enrichment cancels any running enrichment work and removes its results (exact).
- A cancelled enrichment cannot be resumed (exact).

**Imports** (C1).
- **Upload:** a CSV of at most 50 MB with an `identifier` column, uploaded to an `uploadUrl` that is valid for 1 hour.
- **Status:** `pending | processing | completed | failed | canceled`.
- **`failedReason`:** `invalid_format | invalid_file_content | missing_identifier`.
- **Uses:** enrich the imported records, scope a search to them, or exclude them.

**Implementation: a compatibility façade over the Agent runtime** (09_A8 F22; DI-B1-02).
- **Why:** Exa now tells builders to start new list-building work on `/agent`, and maps Websets onto Agent runs: `count` → `maxItems`, criteria → constraints, enrichments → schema fields, imports → `input.data`.
- **How:** the clone keeps the Websets wire contract compatible, but runs every Websets search and enrichment as jobs in the single D12 runtime. The three-valued per-criterion verifier and the enrichment extractor are shared runtime capabilities, which Agent list-building also uses.
- **Priority:** Websets calls accept the `x-<P>-priority` hint (D12).
- **Ids:** an `externalId` is accepted wherever a Webset id is. That is exact for `GET`, and extended to every Webset path, as Exa's Python client already assumes (09_A8 F11).

**Item identity and deduplication.** I3 and F3 own the mechanism. Items deduplicate on **entity identity**: the KE entity id when one is resolved, otherwise the canonical URL plus the entity type. `maxPeoplePerCompany` groups people by their current-employer entity.

**Other aspects:**
- **Events:** `/v0/events`, 19 types, retained 60 days (C0 pull). Webhooks are C1 (D12).
- **Errors:** the core envelope, which Exa does not document for these routes (D4).
- **ZDR:** `403 FEATURE_DISABLED` (exact).
- **Rate:** 20 QPS (exact default), plus team concurrency.
- **Determinism:** none (generative verification).
- **Pagination:** items oldest first and tailable (D11).
- **Freshness:** "live web data" plus the index (L1–L4).
- **Cost:** compute units plus searches plus contacts.

**Fidelity / tier:** compatible; the three-valued verdict, references, `count`-as-target and `behavior` semantics are exact. C0 for create, search, criteria, enrichments, items, cancel, preview and events. C1 for imports, scope, exclude and webhooks.

### 4.7 Monitors (Search Monitors and Websets monitors)

**Search Monitors (`/monitors`, C1).**
- **Create:** `{name?, search{query, numResults 1–100, includeDomains, excludeDomains, contents (+filterEmptyResults)}, trigger?{type: interval, period: single-unit duration ≥ 1h}, outputSchema?, metadata?, webhook{url (HTTPS, public), events[]?}}`.
- **Response:** includes a `webhookSecret`, returned **once**.
- **Operations:** list (filter by `status`, `name` or `metadata`; 50/100); get; partial `PATCH` (`trigger: null` makes the monitor manual-only); delete (permanent); `trigger` (when `active` or `paused`); runs (list in reverse-chronological order, 50/100; get).
- **Batch action:** `dry_run` defaults to true, `limit` is at most 500, and it returns `has_more` (exact).
- **Monitor status:** `active | paused | disabled`. A monitor is auto-disabled after 10 consecutive authentication failures (F8 gives our reading).
- **Run:** `{status, output{results, content, grounding}?, failReason ∈ {api_key_invalid, insufficient_credits, invalid_params, rate_limited, source_not_available, forbidden, search_unavailable, search_failed, internal_error}, startedAt, completedAt, failedAt, cancelledAt, durationMs}` (exact).

**Run semantics** (exact):
- **Scheduling:** anchored to the creation time, with up to 30 minutes of start slack.
- **Single-flight:** a new scheduled run cancels a predecessor that is still running.
- **Each run:**
  1. retrieves over the window since the previous run, on the index-publication clock (D10);
  2. **drops pages already delivered** (the per-monitor seen-set: CL-028, CL-048);
  3. keeps the pages a judge finds relevant, new and correctly timed;
  4. composes `output` with the shared synthesis engine (§4.1).
- **Seen-set key:** the canonical document identity, plus a content-change signature so that a material update can be delivered again (I3 decides).

**Webhooks:**
- **Events:** `monitor.created | updated | deleted | run.created | run.completed`.
- **Payload:** echoes `metadata`.
- **Signing and delivery:** D12; signing is exact, the retry policy extended.

**Websets monitors (`/v0/monitors`, C1).**
- **Request:** `{websetId, cadence{cron (5 fields, at most daily), timezone}, behavior{type: search, config{query, criteria, entity, count, behavior: append (default)}}, metadata}`.
- **Status:** `enabled | disabled`.
- **Runs:** `{status: created | running | completed | canceled | failed, type: search | refresh}`.

**Other aspects:**
- **Lanes:** L5 (slack at most 30 min) and L1.
- **Cost:** a run, plus results above 10 (configuration).
- **Determinism:** none.
- **Idempotency:** `Idempotency-Key` on create (D8).

**Fidelity / tier:** compatible (single-flight, deduplication and signature are exact; the delivery policy is extended); C1.

### 4.8 Code context

**Decision: omitted as an endpoint.** `POST /context` returns `410 ENDPOINT_REMOVED`, and the error names the replacement: Search with `contents.highlights`, with `lite` for cached content or `auto` for freshness controls (exact advice from S-050).

**The capability survives in three places:**
- (i) a **query class** in B4: code, API and package questions;
- (ii) **corpus selection** in D3: package registries "with precise version and release details", plus documentation sites and repositories (03_A3 F29);
- (iii) **I5's ranking and extraction** for code: version-aware ranking and code-block extraction via `extras.codeBlocks`.

**The recipe, documented for clients:** search with highlights, then assemble the context client-side within a token budget. Exa's `tokensNum` becomes "enforce the total token budget in your application" (exact advice).

**Tier:** the query class and corpus are C1; the endpoint is a non-goal.

### 4.9 Snapshot (`snapshotAsOf` on Search and Contents; C2, per Q-32)

**Contract** (compatible).
- **`snapshotAsOf`** takes an ISO 8601 date-time, or a date, read as midnight UTC.
- **Search:** candidates come from the **current** retrieval. Only candidates with a stored version at or before `t` are kept, and title, author, date, text, highlights and summary all come from that version.
- **Contents:** returns "the newest stored version at or before" `t`.
- **Never** live-fetches. It rejects `maxAgeHours`, `livecrawl`, `livecrawlTimeout` and `subpages` with `400 INVALID_REQUEST` (exact).
- **A missing version** gives `CONTENT_NOT_CACHED` on Contents. On Search the candidate is dropped, with the `SNAPSHOT_FILTERED` notice.
- **Supported tiers:** `auto`, `lite`, and the legacy `fast`/`instant`; `deep-lite` as a plan option. `deep` and `deep-reasoning` are rejected (exact).
- **Ranking is not frozen** (exact; 03_A3 F30). Ranking reproducibility is release pinning (D9, C2), a separate extended feature.

**Removal dominates historical reads.** A URL removed today is absent from every snapshot read (INV-4; REQ-A4-04).

**Access.** The window and the access limits are our policy and configuration, for example a rolling self-serve window plus plan gates:
- `403 SNAPSHOT_NOT_ON_PLAN`;
- `SNAPSHOT_TRIAL_*` (exact tags, 03_A3 F30).

**Dependencies:**
- E1: a version index keyed by (URL, observedAt), CT-017;
- G5: serving-side joins;
- K1: reproducible evaluations.

**Tier:** C2 (PROVISIONAL on Q-32).

### 4.10 Vertical and Library surfacing (HD-1's four view shapes)

| View | Example | URL form (our namespace) | Re-fetchable via `/contents` | `publishedDate` clock | Freshness lane | `entities[]` | Tier |
|---|---|---|---|---|---|---|---|
| **(a)** entity page | person, company, publication | `{entityHost}/<type>/<id>` | always (INV-9) | the transaction time of the entity revision | L1/L2: a KE revision is published as a page (F stream) | the entity | C0 |
| **(b)** render-on-request | a flight-style live feed (Q-13: a worked example) | `{entityHost}/<type>/<id>?date=YYYY-MM-DD`. **The undated URL resolves to the current instance** in the entity's local date (D1; CF-010); `statuses[].id` echoes the request and `results[].url` is the dated URL | yes | the render instant | L3: live-feed acceptance to render | the entity | C2 |
| **(c)** ephemeral listing | Places for a geo-intent query | `{entityHost}/places?ids=<id1,…,id≤10>` | yes, deterministically while its members exist. Removed members are dropped from the render | the render instant | L2/L3 | the members (`place`) | C1 |
| **(d)** dedicated index fused at query time | the publications index, the people index | results are web documents or entity pages | n/a | per document | L1/L2 | per result | C0 |

**Rules:**
- Every vertical **declares** its view shape, its freshness lane and its filter capability matrix (§4.1). These declarations are the CT-B1-14 contract between the KE or vertical producers and serving.
- **Joining entity links onto ordinary web documents** at read time is C0. Example: an arXiv URL gets its `publication` entity attached (a design choice; Q-51; ADR-081).
- Entity pages live "in the same index as the open web" as documents. They are filterable by domain path, e.g. `includeDomains: ["{entityHost}/person"]`, which returns the pages themselves with **no** `entities[]` payload (a design choice).
- Entity pages cross-link: a person's employers, a company's filings. The links are returned through `extras.links`.

**Q-22 (target state).** In our clone the KE produces views (a) and (c), and live stores produce (b).

**Fidelity:** compatible (another host, the same semantics); extended for the resolution of undated URLs and for deterministic listings.

### 4.11 MCP (C1, thin)

**Tools.** These mirror Exa's MCP catalogue at v3.5.1 (09_A8 F13).
- **On by default:**
  - `web_search`: a `/search` call with `type: auto` and highlights only; parameters `query` and `numResults`;
  - `web_fetch`: `/contents` with `text.maxCharacters`, default 3,000;
  - `agent_run`: needs an API key.
- **Opt-in:** `web_search_advanced`, which exposes the filters, highlights, `maxAgeHours`, `livecrawlTimeout`, subpages and the other Search options.
- `?tools=` replaces the default set (exact).
- The `*_exa` names, and Exa's legacy agent tool names, are accepted as aliases (D2).
- Exa's deprecated vertical tools (people, company, code, deep research) are not shipped. What they did is reachable through `category` and query classes on `web_search_advanced`.
- `objective` is passed through verbatim wherever a tool takes it (03_A3 F33).

**The `agent_run` protocol** (exact semantics; 09_A8 F15):
1. A new call creates the run with SSE and an `Idempotency-Key` that the adapter derives from the MCP call id. This closes the duplicate-run hazard that Exa's own adapter documents.
2. The tool holds the call for a window of 45 s (PROPOSED, configurable), sending MCP progress heartbeats every 15 s.
3. When the window ends, it returns `{status: "running", id}`. A later call carrying only `runId` resumes, by polling or by replaying events with `Last-Event-ID`.
4. **An interrupted tool call is not a cancellation.** Only an explicit cancel request cancels the run.
5. The adapter's defaults are product policy, documented separately from the API's. For example, Exa's MCP defaults `effort` to `low`, while the API defaults to `auto`.

**Adapter rules:**
- **Output:** text written for the model. Notices appear as `Note:` lines; warnings are never shown (09_A8 F14).
- **Attribution:** the adapter sends `x-<P>-integration`, `x-<P>-mcp-session-id` and `x-<P>-mcp-client` (D5).
- **Auth:** an API-key header in C1, and OAuth with PKCE (scope `tools`) in C2.
- **No keyless tier** (NG). Exa's per-IP free tier (09_A8 F14) is an abuse surface, and it bypasses metering ownership (INV-6).
- **Implementation:** a thin adapter over the public API in the `extended` profile. MCP adds no semantics of its own (CT-015 → CT-B1-24).

### 4.12 SDK shape (C1, thin)

**Shape.** Clients are generated from our OpenAPI, with handwritten helpers.
- **Sync and async** clients, with typed request and response models in both profiles.
- **Open-enum tolerance:** unknown values of `type`, tags, codes, stop reasons and event types decode as "unknown(value)" and never fail.
- **A per-request timeout and cancellation.**
- **Pollers** (`wait_until_finished`), with a 1 h default, as Exa's do (03_A3 F34).
- **SSE helpers** that resume with `Last-Event-ID`.
- **A default retry policy that implements D8:** at most 3 attempts with full-jitter exponential backoff (base 0.5 s, cap 8 s), honouring `Retry-After`. It retries 500 and 504 only for reads or for keyed creates.
- **An automatically generated `Idempotency-Key`** for every job create.
- **Warnings are logged, not passed to models**; notices are attached to results.
- The SDKs send `<P>-Profile: extended`.

**What 09_A8 settled** (F1–F8):
- **Content default.** Exa's SDKs add `contents.text.maxCharacters: 10,000` to `search`, `get_contents` and `find_similar` calls that set no content option; `contents=False` suppresses it (F5).
  - Ours do the same, for drop-in compatibility (compatible).
  - The wire default stays "no contents" (exact).
  - B2 must weight content hydration accordingly: most SDK traffic carries text, and most MCP traffic carries highlights.
- **Timeouts.** Exa's Python SDK defaults to 600 s per request and its JS SDK to none, and neither bounds an open stream (F3). Ours default to the tier's server deadline plus a margin (PROPOSED), and rely on the server-side stream bounds of D5.
- **Leniency.** Exa's models allow extra fields and keep unknown enum values as strings (F6). Ours do the same, which is why our SDKs can send `<P>-Profile: extended`.
- **Errors.** Ours parse every D4 envelope into one typed error with `status`, `tag`, `code`, `requestId` and `retryable`. Exa's Python SDK raises a bare `ValueError` (F4).
- **Keys.** The key may be a provider callback, called before each request, which supports rotation (F1).
- **Research client.** None: `/research` is removed.

**Tier:** C1. SDK internals are not a design topic (Q-4).

### 4.13 Auth, keys, quotas, metering, compliance and residency (thin, per Q-4 ⚑)

**Auth.**
- `x-api-key` or `Authorization: Bearer` (exact).
- A missing or invalid key is `401 INVALID_API_KEY`.
- Keyless x402/MPP is a non-goal.

**Keys** (CT-B1-26; `/api-keys` CRUD, `/rotate`, `/revoke-previous`, `/usage`, `/credits`).
- Keys are team-scoped, with a **stable key id** that survives rotation.
- **`rateLimit`:** QPS, at most the team limit; a value above it is 400.
- **`budgetCents`:** applies to the current billing period, `null` removes it, and an exceeded budget is `402 API_KEY_BUDGET_EXCEEDED`.
- **Rotation:** `gracePeriodSeconds` is at most 90 days, and `0` revokes the old secret immediately. Rotating again during a grace period is 409 unless `force` is set (exact, F11).
- **Usage per key** draws on the metering events (D6).
- **The team credit balance:** at zero, every call is `402 NO_MORE_CREDITS`.

C0 is create, list, get, delete, rotate and usage. Credits arrive with J1's billing boundary. The rest of team management (members, roles, invitations) is a non-goal.

**Quotas and metering:** D6 and D7. Billing is an **integration boundary** only. The metering event stream is the whole interface, and invoicing is out of scope (meta-plan §3.7).

**Content policy.**
- `403 PROHIBITED_CONTENT`, which must not be retried, and `403 TEAM_BLOCKED` exist from C0 (the refusal hook).
- Per-team escalation (warning, then blocking) is C1. K3 owns it.

**ZDR** (C1; a validation profile, REQ-A3-19).
- A per-team flag. No request or response content is retained in logs, events, caches beyond the request's lifetime, or traces.
- `userIdentifier` and the metering units *are* retained (exact).
- Disabled under ZDR: Websets (403), Agent `previousRunId` and stored events, and Connect providers that are not ZDR-eligible.
- **The exact-repeat result cache** is allowed under ZDR. Its entries are keyed on a hash and expire with their TTL, and that TTL is short under ZDR (PROPOSED ≤ 60 s).

**Residency** (C2; HD-10; CL-030, CL-041; INV-10).
- A region endpoint and **region-pinned keys**: a key used outside its region is `403 REGION_MISMATCH`.
- **Refuse, never fall back:** an unavailable feature is refused *before* metering.
- A declared subset of surfaces and tiers: Search and Contents, with `auto` and `lite`.
- ZDR by default.
- Live fetch egresses from the region.
- Region headers on every response.

**HIPAA-like profile** (C3): a validation profile only. It is cache-only, allows no live fetch and no LLM summary, and is limited to the cache-only tiers. A team without it enabled gets `403 FEATURE_DISABLED`. The compliance programme itself is a non-goal.

### 4.14 Batch, OpenAI-compatible façades, payments

**Batch** (C2, compatible).
- **`POST /batches`** requires a `<P>-Beta: batches-<date>` token while the feature is beta (exact semantics). Requests are `requests[{customId (≤ 64, unique), method: POST, url ∈ {/search, /agent/runs}, body (no stream)}]` plus `metadata`.
- **Batch object:** status `in_progress | completed | cancelling | cancelled | expired`, `requestCounts{total, completed, failed}`, `expiresAt`, `endedAt`.
- **`resultsUrl`** is a short-lived presigned JSONL URL, fetched **without** an API key: one line per `customId`, with either a `response` or an `error`. Calling `GET` again refreshes it.
- **Lists** are newest first; the `status=completed` filter must be resent on every page.
- **Cancel** drains in-flight work. It is idempotent while cancelling, and 409 on a terminal batch.
- **Delete** is a soft delete, allowed only in a terminal state.
- Items run at background priority and are shed first (D7). It reuses the D12 runtime and object storage.

**`/chat/completions` → Answer and `/responses` → Agent** (C3). These façades map OpenAI request shapes onto our engines:
- the Responses-style SSE with `sequence_number`;
- `background: true`;
- `reasoning.effort` mapped to `effort`;
- `previous_response_id` mapped to `previousRunId`.

High, xhigh and ultra synchronous requests are 400 (exact semantics; 03_A3 F32).

**x402 / MPP keyless payments:** a non-goal (thin shell; no keyless access).

### 4.15 Agent Monitors (an SDK-only Exa beta; C2, extended)

**What it is** (09_A8 F9, F10). Exa's SDKs ship an undocumented beta surface behind the token `agent-monitors-2026-08-04`. It keeps an **entity × field table** fresh on a cadence.
- **Create:** `POST /agent/monitors {cadence, entities[{name, domain, description?}], fields[{name, description, type}]}`, with an `Idempotency-Key`.
  - `cadence` is at least 6 h. It is also each refresh's news lookback window.
  - A field `type` is one of `string | number | boolean | date | url | email | phone`.
  - Creation is asynchronous: the monitor becomes `active` once its first refresh completes.
- **Read:** `GET /{id}/entities` returns, for each entity, `{entity{id, name, domain, canonicalEntityId}, contents{<fieldId>: {value, citations[], updatedAt}}}`.
- **Change feed:** `GET /{id}/changes?cursor&limit&since` returns `content.upserted` items, each with a monotonic `version` and its commit time.
- **Backtest:** `POST /agent/monitors/backtest` evaluates the same fields over a past publication-time window, without creating a monitor.
- **Billing:** in ACUs, so a refresh runs on the Agent runtime.

**Why it matters for the clone.** It is the most Knowledge-Engine-shaped contract Exa exposes, and it maps one to one onto our design:
- entities are resolved from a name and a domain, with a disambiguation hint (HD-6, F3);
- each cell is a typed claim with citations (HD-6, INV-5);
- the change feed is an ordered, resumable log on the commit clock (INV-7, CT-B1-31);
- a backtest is bitemporal evaluation over a publication window (HD-6, and Snapshot-style reads).

**Decision.**
- Adopt this shape as the clone's **public KE-backed entity-fact surface**: tier **C2**, fidelity **extended**, because Exa does not document it (D1).
- Gate it behind `<P>-Beta: agent-monitors-<date>`, accepting Exa's token as an alias.
- It replaces the bespoke public knowledge-query API that §6 had placed at C3 (`q_candidate`).
- It depends on the KE's entity resolution and claims (F1, F3), the D12 runtime, the change log (CT-B1-31) and, for backtests, history reads (§4.9).
- How Exa serves it is unverified (09_A8 did not probe it). Our contract therefore follows the SDK types, and the delta round re-checks them.

## 5. Fidelity matrix (per field and behaviour)

**Legend.**
- **E** exact · **C** compatible · **X** extended · **O** omitted · **A** alias.
- "ext." means the item appears only in the `extended` response profile (D3).
- "D2" marks a brand rename.
- Tiers per §6.
- The source column cites the S-/CL- ids or findings the Exa behaviour rests on.

### 5.1 Search

| Field / behaviour | Exa contract | Clone | Fid. | Tier | Source |
|---|---|---|---|---|---|
| `query` | required, minimum length 1 | same | E | C0 | S-046 |
| `type: auto` (default), `lite`, `deep-lite`, `deep` | recommended types | same; the D9 and §4.1 profiles | E | C0 | S-046; CL-018 |
| `lite`'s closed allow-list; `null` counts as unset | 400 naming the field | same | E | C0 | CL-019 |
| `type: instant`, `fast` | legacy → `lite`, but accept every parameter | `lite` compute profile plus the full parameter set, plus `LEGACY_VALUE` | A | C0 | F5 |
| `type: deep-reasoning` | legacy → `deep`, with stronger reasoning | `deep` plus a stronger model, plus `LEGACY_VALUE` | A | C0 | F5 |
| `type: neural`, `keyword`, `hybrid` (SDK-only values) | not in the OpenAPI | `auto`, plus `LEGACY_VALUE` | A / X | C0 | 09_A8 F6 |
| an unknown `type` value | open enum | 400 naming the value | C | C0 | F5 |
| `numResults` 1–100, default 10 | Enterprise above 25 and up to 1,000 | 1–100; above 100 is C2; the per-plan maximum is configuration (`NUM_RESULTS_EXCEEDED`) | C | C0 / C2 | S-046, S-054 |
| `includeDomains`/`excludeDomains` (≤ 1,200; host, host+path or `*.`) | hard filters | same | E | C0 | S-046 |
| `startPublishedDate`/`endPublishedDate` | publication date | same; publication clock (D10) | E | C0 | S-046 |
| `category` values and per-category filter limits | 400 on an unsupported filter | same, with the capability matrix in §4.1 | E | C0 / C1 | 03_A3 F10 |
| `category`: other strings | used as hints | same | E | C0 | S-046 |
| `category: "tweet"` | 400 | same | E | C0 | S-050 |
| `userLocation` | a country code, or a country plus coordinates | same | E | C0 | S-046 |
| `moderation` | default false | same (filter in C1; refusal hook in C0) | E | C1 | S-046 |
| `compliance: "hipaa"` | Enterprise; cache-only | a validation profile | C | C3 | S-055 |
| `objective` (≤ 4,096) | a second text channel | same, into ranking and synthesis | E | C0 | S-046 |
| `userIdentifier` (1–64, `[A-Za-z0-9_-]`) | attribution; retained under ZDR; no effect on results | same | E | C0 | S-046 |
| `metadata` (in `lite`'s allow-list; absent from the schema) | a documentation defect | accepted as an opaque field, echoed nowhere | C | C0 | F10 |
| `flags` (an experimental string array) | SDK-only, passed through | allow-listed per tenant; an unknown flag gets `IGNORED_FIELD` | X | C0 | 09_A8 F6 |
| unknown request fields | — | `lite`: 400; other tiers: `IGNORED_FIELD` | E / C | C0 | D4 |
| `additionalQueries` (1–10) | deep types only | same | E | C0 | S-046 |
| `systemPrompt` | synthesis and deep guidance | same | E | C0 | S-046 |
| `outputSchema` (text or object; ≤ 10 properties; ≤ 2 levels; arrays define items; not on `lite`) | 400 before the search runs | same (`INVALID_JSON_SCHEMA`) | E | C0 | S-046, S-054 |
| `stream` (SSE only with `outputSchema`) | six chunk types plus `[DONE]` | same; at most one `stream-reset` | E | C0 | CT-003 |
| `output{content, grounding[{field, citations, confidence}]}` | field-level grounding | same; unsupported fields are `null` | E | C0 | 03_A3 F12 |
| `contents.*` inline | the `/contents` options; `text.maxCharacters` ≤ 1,000,000 | same | E | C0 | S-046 |
| `contents.maxAgeHours` on `/search` | default cache-only | D10 rows 3–8 | E | C0 | CL-020 |
| `contents.subpages`/`subpageTarget` on `/search` | deprecated | honoured as an inline expansion | C | C1 | S-050 |
| `includeText`/`excludeText` (≤ 50; word-level) | deprecated, approximate | a word-level filter over the candidates; ignored for `company`/`people` | C | C0 | S-046, S-050 |
| `context` (request and response) | deprecated | concatenation | C | C1 | S-046 |
| `startCrawlDate`/`endCrawlDate`; `useAutoprompt` | ignored, with `IGNORED_FIELD` | same | E | C0 | S-050 |
| `results[].{title, url}` | required | same | E | C0 | S-046 |
| `results[].id` | a temporary id usable in `/contents` | an opaque document key: the canonical URL, or the entity-page URL | C | C0 | S-046; D9 |
| `results[].publishedDate` | estimated, UTC; the time is `00:00:00.000Z` when only the day is known | same; clock rules per D10 | E / C | C0 | S-046 |
| `results[].{author, image, favicon, text, highlights, summary, subpages, extras}` | optional | same | E | C0 / C1 | S-046 |
| `results[].entities[]` | `company \| person \| publication` (a closed union) | same, plus `place` (extended; a design choice, D13) | E / X | C0 / C1 | S-046; D13 |
| `results[].score` | absent on `auto` | absent on Search; present on Find Similar | E | C0 | S-050 |
| `results[].highlightScores` | removed | absent | O | — | S-050 |
| `results[].observedAt`, `contentOrigin`, `resolvedFrom` | — | ext. | X | C0 | D3, D10, D13 |
| `costDollars{total, search, summary}` | an estimate | same | E | C0 | S-046 |
| `searchTime` | server milliseconds; may exclude synthesis | same | E | C0 | S-046 |
| `warnings[]`, `notices[]` | open code sets; omitted when empty | same, plus the extended codes (D15) | E / X | C0 | S-046; D15 |
| `resolvedSearchType` | deprecated; may be `""` | always `""` | E | C0 | S-050 |
| no pagination | top k only | same | E | — | S-046 |
| query-language filtering | results only in the query's language | same | C | C0 | 03_A3 F7 |
| exact-repeat result cache billed in full | — | the clone's cache, billed in full and removal-filtered (D9; a design choice) | C | C0 | D9 |
| `x-<P>-release` header | — | emitted on every Search, Contents and Answer response | X | C0 | D9 |
| release pin `<P>-Release` | — | pins a retained release | X | C2 | D9 |

### 5.2 Contents

| Field / behaviour | Exa contract | Clone | Fid. | Tier | Source |
|---|---|---|---|---|---|
| `urls` or `ids` (1–100; ≤ 2,048 characters; not both) | interchangeable | same | E | C0 | S-046 |
| `text{maxCharacters ≤ 5,000,000, includeHtmlTags, linkStyle, verbosity, include/excludeSections}` | sections are best-effort | same | E | C0 | S-046 |
| `highlights: true` | relevance-sized | same (our model, HD-9) | C | C0 | 03_A3 F16 |
| `highlights{query, maxCharacters}` | per URL | same | E | C0 | S-046 |
| `highlights.verbosity`, `dynamic` | beta header | same, behind a `<P>-Beta` token | C | C1 | CF-008 |
| `highlights.numSentences` | deprecated | maps to `maxCharacters` | A | C0 | S-050 |
| `highlights.highlightsPerUrl` | ignored | ignored, with `IGNORED_FIELD` | E | C0 | S-050 |
| `summary{query, schema}` → a JSON string | one LLM call per page | same | E | C0 | S-046 |
| `summary.maxTokens` | deprecated | honoured as a cap | C | C0 | S-046 |
| `extras{links, imageLinks, richImageLinks, richLinks, codeBlocks}` (0–1,000) | optional | same | E | C0 / C1 | S-046 |
| `maxAgeHours` (−1…720) and the endpoint defaults | the state machine | D10 (strict `0`) | E / C | C0 | CL-020; D10 |
| `livecrawlTimeout` (default 10,000 ms; ≤ 90,000) | the fetch deadline | same | E | C0 | S-046 |
| `livecrawl` | deprecated; cannot be combined with `maxAgeHours` | mapped per D10 | A | C0 | S-046 |
| `livecrawl: auto` (SDK-only value) | not in the OpenAPI | treated as omitted (fallback), plus `LEGACY_VALUE` | A | C0 | 09_A8 F6 |
| `snapshotAsOf`; `crawledBeforeDate` (alias) | historical reads | §4.9 | C / A | C2 | CL-029 |
| `subpages` (≤ 100 per request), `subpageTarget` | "may be limited by system constraints" | same, plus `CLAMPED_VALUE` | C | C1 | S-046 |
| `statuses[{id, status, source?, error{tag, httpStatusCode}}]` | closed object; closed `source` enum | same; `source` omitted on rendered pages | E | C0 | F10 |
| the per-URL tag set | the documented tags | same, plus `ENTITY_NOT_FOUND`, `CONTENT_NOT_CACHED` | E / X | C0 | S-054; D1 |
| failed URLs not billed | documented | same | E | C0 | 03_A3 F3 |
| `warnings[]`/`notices[]` on `/contents` | — | ext. | X | C0 | D15 |
| a merged-away entity id | — | resolves to the survivor; ext. `resolvedFrom` | X | C0 | D13 |
| SSRF guard on user URLs | — (not documented) | refuse private, link-local and metadata targets | X | C0 | §4.2 |
| PDFs and JavaScript-rendered pages "automatically" | handled | same (C5, D1) | C | C0 | 03_A3 F14 |

### 5.3 Find Similar, Answer, Agent

| Field / behaviour | Exa contract | Clone | Fid. | Tier | Source |
|---|---|---|---|---|---|
| `POST /findSimilar` (url, filters, `excludeSourceDomain` on the hostname, `category`, `contents`) | deprecated, still served | same, with the `Deprecation` header | C | C1 | CL-017 |
| Find Similar `score` | — | present (a cosine; a design choice) | C | C1 | `42_H3` D10 |
| Answer `{query, stream, text, systemPrompt, userLocation, outputSchema, userIdentifier}` | — | same | E | C0 | S-046 |
| Answer `model` ∈ {`exa`, `exa-pro`, `exa-research`, `exa-fast`} | default `exa` | the canonical names, with the Exa names as aliases (D2) | A | C0 | S-046 |
| Answer response `{answer, citations[], costDollars}`; chunks | — | same | E | C0 | S-046 |
| Answer when evidence is insufficient | unspecified | an explicit lack of evidence, never fabrication | X | C0 | §4.4 |
| Agent operations (create, get, list, cancel, stop, delete, events) | — | same; delete only when terminal | E / X | C0 | F6 |
| `effort` (7 values) | — | same | E | C0 | CL-026 |
| `effort: max` (SDK-only beta) | behind a dated beta token | behind `<P>-Beta`; a 400 without it | X | C2 | 09_A8 F9 |
| unknown request fields on `/agent/runs` | 400 naming the keys | same | E | C0 | 09_A8 F22 |
| `previousRunId` with no `userIdentifier` | inherits the continued run's identifier | same | C | C0 | 09_A8 F12 |
| `budget{maxCostDollars 1–100, maxDurationSeconds 300–10,800}` | defaults $5 / $20 | same | E | C0 | F6 |
| `stopReason` (8 values plus an open set) | — | same | E | C0 | S-046 |
| `status` (5 values) | — | same | E | C0 | F7 |
| proportional billing over the cap | — | same | E | C0 | F6 |
| `previousRunId` (a completed run of the same team) | refused under ZDR | same | E | C0 | F6 |
| `input{data, exclusion}`, `outputSchema` (3 drafts), `metadata`, `userIdentifier` | — | same | E | C0 | S-046 |
| SSE on create; `Last-Event-ID` replay | replay does not follow a live run | same; ext. `?follow=true` | E / X | C0 / C1 | F6 |
| the first SSE event, `agent_run.created`, carries the run id | implied | MUST | X | C0 | 09_A8 F15 |
| `dataSources` (≤ 5; Connect) | per-provider ZDR eligibility | the tool-registry contract; 0–1 demo provider | C | C2 | 03_A3 F26 |
| concurrency 50; a start costs 2 QPS; polling exempt | — | same (configurable) | E | C0 | CL-031 |
| `Idempotency-Key` | — | MUST | X | C0 | D8 |
| Agent error envelope | `{error{type, code, message}}` | same; ext. adds `requestId`, `tag` | E / X | C0 | F1 |
| `/research/*` | 410 | 410 `ENDPOINT_REMOVED` | O | — | CL-016 |

### 5.4 Websets, Monitors, Batch

| Field / behaviour | Exa contract | Clone | Fid. | Tier | Source |
|---|---|---|---|---|---|
| Websets create, list, get (id or `externalId`, `expand=items`), update, delete, cancel | — | same | E | C0 | S-046 |
| `externalId` (≤ 300; 409 on a duplicate) | — | same, plus `Idempotency-Key` | E / X | C0 | F4 |
| search `{query ≤ 5,000, count (target), entity, criteria 1–5, maxPeoplePerCompany, exclude, scope, recall, behavior}` | `behavior` defaults to `override` | same | E | C0 / C1 | S-046 |
| evaluation `satisfied: yes \| no \| unclear` with references | only all-`yes` candidates become items | same | E | C0 | CL-027 |
| enrichments (7 formats; options 1–150) | — | same | E | C0 | S-046 |
| item `entityId` | — | ext. | X | C0 | D13 |
| items list order | undocumented | oldest first, tailable | X | C0 | D11 |
| preview (422) | — | same | E | C0 | S-046 |
| imports (CSV ≤ 50 MB; `identifier`; `uploadUrl` valid 1 h) | — | same | E | C1 | 03_A3 F27 |
| events (19 types; 60 days) | — | same | E | C0 | CT-009 |
| webhooks: signature (`t=…,v1=…`), no redirects, attempts | the retry schedule is undocumented | same, plus a published schedule and an event-id dedup key | E / X | C1 | F8 |
| Websets error bodies | undocumented | the core envelope | C | C0 | F1 |
| Websets implementation | its own backend (undisclosed) | a façade over the Agent runtime (D12) | C | C0 | 09_A8 F22 |
| `x-exa-websets-priority` (SDK-only header) | undocumented | `x-<P>-priority`, bounded by tenant policy | X | C1 | 09_A8 F11 |
| Agent Monitors, `/agent/monitors` (SDK-only beta) | undocumented | §4.15 | X | C2 | 09_A8 F10 |
| Websets under ZDR | not supported | 403 `FEATURE_DISABLED` | E | C0 | CL-027 |
| Search Monitors (trigger ≥ 1 h, anchored; ≤ 30 min slack; single-flight; deduplication; HTTPS public webhook; `metadata` echo; auto-disable) | — | same | E | C1 | CL-028, CL-048 |
| Search Monitor `failReason` (9 values) | — | same | E | C1 | S-046; 03_A3 F28 |
| monitors batch action (`dry_run` default true; ≤ 500; `has_more`) | — | same | E | C1 | F11 |
| Websets monitors (cron ≤ daily; `timezone`; behavior `append`) | — | same | E | C1 | F11 |
| Batch (`customId` ≤ 64; `/search` and `/agent/runs`; presigned JSONL; statuses) | beta, Enterprise | same | C | C2 | F11 |
| Batch list limit | no upper bound | pages hold at most 1,000 | C | C2 | F3 |

### 5.5 Platform shell, cross-cutting conventions

| Field / behaviour | Exa contract | Clone | Fid. | Tier | Source |
|---|---|---|---|---|---|
| auth: `x-api-key` or `Bearer` | — | same | E | C0 | 03_A3 F2 |
| keys: `rateLimit` ≤ the team limit; `budgetCents` per period; rotation grace ≤ 90 days; 409 unless `force`; a stable key id | — | same | E | C0 | F11 |
| x402 / MPP keyless payments | `/search`, `/contents` | — | O | NG | S-068 |
| core error envelope `{requestId, error, tag}` | — | same; ext. `path`, `retryable` | E / X | C0 | F1 |
| the open tag set; clients branch on the status | — | same; registry (D4) | E | C0 | F2 |
| 503 not processed and not billed | — | same; every non-2xx unbilled | E / X | C0 | F2; D6 |
| `x-request-id` | — | on every response | E | C0 | S-046 |
| `x-exa-queued`, `x-exa-queue-ms` | queue-before-admit | `x-<P>-queued`, `x-<P>-queue-ms` | E (D2) | C0 | CL-031 |
| 429 with `Retry-After` | — | same; plus `Retry-After` on 503 | E / X | C0 | S-054 |
| `x-exa-region`, `x-exa-processing-region` | — | `x-<P>-…` | E (D2) | C2 (regions); C0 (headers) | CL-030 |
| `Exa-Beta` dated tokens | 400 when missing | `<P>-Beta`, with `Exa-Beta` as an alias | E (D2) / A | C0 | F9 |
| `Deprecation` header | Find Similar only | every deprecated operation, plus `Sunset` | X | C0 | F9 |
| lifecycle annotations `x-exa-lifecycle`, `x-exa-replacement`, `x-exa-enum-open` | — | `x-<P>-…` | E (D2) | C0 | 03_A3 F1 |
| ≥ 90-day removal notice | none promised | promised | X | C0 | D14 |
| response profiles (`compat` / `extended`) | — | `<P>-Profile` request header | X | C0 | D3 |
| ZDR | a team flag; removes features | same | E | C1 | S-055 |
| EU-style residency | region endpoint; pinned keys; no fallback | same, at contract level | C | C2 | CL-030, CL-041 |
| HIPAA mode | `compliance: "hipaa"`; cache-only | a validation profile | C | C3 | S-055 |
| MCP tools (search, fetch, advanced, `agent_run` resumable) | 4 tools; 3 auth modes | 4 tools; key auth (C1), OAuth (C2), no keyless tier | C | C1 / C2 | 03_A3 F33 |
| MCP `agent_run` protocol (45 s window; 15 s heartbeats; resume by `runId`; an interruption is not a cancellation) | in code | same, plus an idempotency key per tool call | E / X | C1 | 09_A8 F15 |
| integration attribution headers | `x-exa-integration`, … | `x-<P>-…` | E (D2) | C1 | 09_A8 F14 |
| SDKs (sync and async, typed, timeout, pollers) | no automatic retries found | the same plus retries, idempotency keys and SSE resume | C / X | C1 | CL-033 |
| SDK content default `text.maxCharacters: 10,000` | SDK-side | same | C | C1 | 09_A8 F5 |
| SSE keep-alive and a server-side stream idle timeout | — | MUST | X | C0 | 09_A8 F3; D5 |
| `/chat/completions`, `/responses` | façades | façades | C | C3 | 03_A3 F32 |
| `/context` | deprecated | 410 with a named replacement | O | NG | S-050 |
| team management beyond keys | dashboard | — | O | NG | Q-4 |

## 6. Scope tiers (fold into the scope register as SC-…)

The order is **C0 → C1 → C2 → C3**. Every "depends on" entry points to the same tier or an earlier one (D16). In the "Depends on" column, `SC-nn` is shorthand for `SC-B1-nn`. Depth is the Q-4 design depth.

| SC (provisional) | Item | Surface | Tier | Depth | Depends on | Owner rows | Spec Part |
|---|---|---|---|---|---|---|---|
| SC-B1-01 | Search `auto` and `lite` (capability profiles, filters, the category matrix, inline contents, warnings and notices) | Search | C0 | full | — | H1–H5, G1–G5 | IX |
| SC-B1-02 | Search `deep-lite` and `deep` (bounded synchronous loops) | Search | C0 | full | SC-01, SC-08 | H2, I2, I4 | IX, X |
| SC-B1-03 | Search `outputSchema` synthesis with SSE (the shared synthesis engine) | Search | C0 | full | SC-01 | H5, I1 | IX, X |
| SC-B1-04 | Legacy types and deprecated parameters as aliases (D14) | Search / Contents | C0 | thin | SC-01 | H1 | IX |
| SC-B1-05 | Contents: cache plus live fetch, the freshness state machine, statuses, extraction options, highlights, summaries | Contents | C0 | full | — | C6, D1, H5 | IV, V, IX |
| SC-B1-06 | Typed `entities[]` for company, person and publication; Library entity pages (view a); category routing to dedicated indexes (view d); the read-time entity join | Search / Contents | C0 | full | SC-01, SC-05 | F1–F5, G4, H5 | VII, VIII, IX |
| SC-B1-07 | Answer (non-streaming and SSE) | Answer | C0 | full | SC-01, SC-03 | I1 | X |
| SC-B1-08 | The durable job runtime and canonical job model (D12): Agent runs (efforts, budgets, stop reasons, cancel and stop, events and replay, concurrency) | Agent | C0 | full | SC-01, SC-05 | I2, I4 | X |
| SC-B1-09 | Websets core, as a compatibility façade over the Agent runtime: create, search, three-valued criteria, enrichments, items, cancel, preview, events (pull) | Websets | C0 | full | SC-06, SC-08 | I3, F3 | X |
| SC-B1-10 | The cross-surface conventions: error registry, request id, cost estimate, metering events, `Idempotency-Key`, list envelope, lifecycle annotations, response profiles, warnings and notices | all | C0 | full (contract) / thin (shell) | — | J1, X2 | III, XI |
| SC-B1-11 | Admission: per-class QPS, queue-before-reject, job concurrency, shedding; keys (create, list, rotate, usage, `rateLimit`, `budgetCents`); content-policy refusal hook | platform | C0 | thin | SC-10 | J1, K3 | XI |
| SC-B1-12 | Search Monitors and Websets monitors (scheduler, single-flight, seen-set, the shared synthesis engine) | Monitors | C1 | full | SC-03, SC-08, SC-13 | I3, I4 | X |
| SC-B1-13 | Signed webhooks with the published retry policy and attempts lists | Websets / Monitors | C1 | full | SC-08 | I4, J1 | X, XI |
| SC-B1-14 | Websets imports, `scope`, `exclude` | Websets | C1 | full | SC-09 | I3 | X |
| SC-B1-15 | Dynamic Highlights (a budget shared across results) | Contents | C1 | full | SC-05 | H5 | IX |
| SC-B1-16 | Find Similar (deprecated-compatible kNN) | Find Similar | C1 | thin | SC-01 | G3, H1 | IX |
| SC-B1-17 | The Places vertical: `place` entities and ephemeral listings (view c); geo-intent routing | Search / Contents | C1 | full (Q-13) | SC-06 | F5, G4, H1 | VII, IX |
| SC-B1-18 | Code context as a query class and corpus (no endpoint) | Search | C1 | full but narrow | SC-01 | B4, D3, I5 | X |
| SC-B1-19 | ZDR profile | platform | C1 | thin | SC-10, SC-11 | J2, K3 | XI |
| SC-B1-20 | MCP adapter (API-key auth) | platform | C1 | thin | SC-01, SC-05, SC-08 | J2 | XI |
| SC-B1-21 | SDKs (generated, with the retry policy, pollers, SSE resume) | platform | C1 | thin | SC-10 | J2 | XI |
| SC-B1-22 | Agent events `?follow=true`; `moderation` filtering; `context` and subpages on `/search` | Agent / Search | C1 | thin | SC-08, SC-01 | I4, H1 | IX, X |
| SC-B1-23 | Snapshot (`snapshotAsOf`): version index, removal on historical reads, the eval use case (Q-32) | Search / Contents | C2 | full (Q-32 working default) | SC-05; E1 version index (CT-017) | E1, G5, K1 | VI, VIII, XII |
| SC-B1-24 | Batch API | Batch | C2 | thin | SC-08 | I4 | X |
| SC-B1-25 | Residency variant (region endpoint, pinned keys, refuse-not-fallback, a surface subset) | platform | C2 | thin (contract level) | SC-01, SC-05; a replicated read region (HD-10) | J2, K2 | XI, XII |
| SC-B1-26 | Connect / federated data sources (tool registry; 0–1 demo provider) | Agent | C2 | thin | SC-08 | I2, I4 | X |
| SC-B1-27 | Render-on-request live-feed vertical (view b; flight-style worked example) | Search / Contents | C2 | worked example (Q-13) | SC-06 | F5, H1 | VII, IX |
| SC-B1-28 | Release pinning (`<P>-Release`) | Search | C2 | thin | SC-01; multi-release retention (B3, G5) | B3, G5 | III, VIII |
| SC-B1-29 | `numResults` above 100 (plan-gated); MCP OAuth; idempotency keys on synchronous POSTs | Search / platform | C2 | thin | SC-01, SC-20 | H2, J2 | IX, XI |
| SC-B1-30 | Generic extensible entity schema (`custom`; Q-13) | entities | C2 | full | SC-06 | F1 | VII |
| SC-B1-31 | Tenant-private corpora (Q-33 working default) | all | C3 | contract-aware now; design later | SC-06, SC-25 | B3, F, G, J2 | VII, VIII, XI |
| SC-B1-32 | HIPAA-like compliance profile | platform | C3 | thin | SC-19 | J2, K3 | XI |
| SC-B1-33 | Agent write-back as a lower-trust source (HD-8) | Agent / Websets → KE | C3 | full (extension) | SC-08, SC-09; KE trust classes (F4) | F4, I3 | VII, X |
| SC-B1-34 | OpenAI-compatible façades (`/chat/completions`, `/responses`) | platform | C3 | thin | SC-07, SC-08 | J2 | XI |
| SC-B1-35 | A bespoke public knowledge / entity query API (not an Exa surface); superseded by SC-B1-37 if the operator agrees | KE | C3 / NG (q_candidate) | — | SC-06; F5 | F5 | VII |
| SC-B1-36 | `product` entity type and product listings | entities | C3 | thin | SC-06 | F1 | VII |
| SC-B1-37 | Agent Monitors (§4.15): entity × field tables with cited cells, a change feed and backtests | Agent / KE | C2 | full | SC-06, SC-08, SC-23; CT-B1-31 | F1, F3, F5, I4 | VII, X |
| SC-B1-38 | Agent `effort: max` behind a beta token | Agent | C2 | thin | SC-08 | I2 | X |
| SC-B1-NG1 | `/research/*` (410), `/context` (410) | — | NG | — | — | — | — |
| SC-B1-NG2 | x402 / MPP payments; keyless API and MCP access | platform | NG | — | — | — | — |
| SC-B1-NG3 | A dashboard beyond keys and usage; team management beyond keys; a billing system beyond the metering boundary | platform | NG | — | — | — | — |
| SC-B1-NG4 | Search pagination (before C3); a consumer search UI; ads | Search | NG | — | — | — | — |
| SC-B1-NG5 | Model training or fine-tuning (HD-9 ⚑) | models | NG | — | — | — | — |

## 7. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (E2, S-046, 2026-11-29): four error envelopes, eight status vocabularies, cursor lists everywhere except Search, `externalId` as the only create guard, and closed schemas.

## Open questions

**Operator questions.** These are returned as `q_candidates`, each with a recommendation.
1. **The clone target, documented or observed (OQ-011).** *Recommendation:* the documented E2 contract. Observed-but-undocumented behaviour is adopted only as `extended`, where it is consistent with the docs (D1). *Hedge if overruled:* D1 is a single precedence rule, so flipping it changes only the rows marked X in §5 that rest on undocumented behaviour.
2. **Brand-neutral naming (D2).** *Recommendation:* emit our own names (`<P>`, `{entityHost}`, model and tool names), and accept Exa's names as input aliases.
3. **Ratifying the tiers (D16, §6).** *Recommendation:* approve them. C0 includes the Agent and the Websets core, the latter as a façade over the Agent runtime (09_A8 F22; the alternative is Websets at C1, since Exa now steers builders to Agent), Monitors are C1, Snapshot is C2 (Q-32), private corpora are C3 (Q-33), the OpenAI façades are C3, and payments and keyless access are non-goals.
4. **The extended guarantees we commit to publicly:**
   - `Idempotency-Key` on job creates;
   - stated stability levels plus `x-<P>-release`;
   - keyset and tailable cursors;
   - a published webhook retry policy;
   - non-2xx never billed;
   - 90-day deprecation notice;
   - SSRF refusal on user URLs;
   - the two response profiles.

   *Recommendation:* commit to all of them. They are cheap in C0, except the profiles, which cost one serialisation filter.
5. **A public KE-backed surface.** Exa documents none, but its SDKs ship an undocumented Agent Monitors beta (09_A8 F10). *Recommendation:* adopt the Agent Monitors shape at C2 (§4.15) as our public entity-fact surface, and design no bespoke knowledge-query API. The KE's version-stable pagination stays an internal contract (CT-B1-31).

**Design questions for downstream rows:**
- **Response-profile default (X2).** A8 shows that Exa's SDKs parse leniently (F14), so `extended` would be safe for them. D3 still keeps `compat` as the wire default, for strict third-party validators. X2 may flip the default if no such client matters.
- **Webhook retry numbers (I4, J1):** the timeout, the backoff steps and the 21 h horizon are PROPOSED.
- **Latency targets and deadlines (B2):** every value in §4 marked PROPOSED.
- **The `releaseId` (B3, G5):** its definition, how a request binds to one release, and how long releases are retained for pinning (C2).
- **The Monitors seen-set key (I3):** does a material content change to an already-delivered page trigger a new delivery, and with what signature threshold?
- **Undated render-on-request URLs (F5, B3):** whether "current instance" uses the entity's local date or UTC. The recommendation is the entity's local date, with the dated URL returned.
- **`includeText`/`excludeText` in C0 (H1):** cost is a word-level check over the stored text of candidates. If that check costs too much at the `lite` budget, the fallback is C0 for `auto` only, with an `IGNORED_FIELD` warning on `lite`.
- **Contract churn after the 2026-11-29 pin (RK-002):** for example, Exa might unify its status vocabularies or document `place`. This goes to the delta round before O1.

## Spec requirements emitted

**Cross-surface conventions:**
1. **REQ-B1-01 (MUST)** The clone targets the documented E2 contract as of the Q-20 pin. Observed-undocumented behaviour enters only as `extended` (D1). *Acceptance:* every §5 row cites an E2 source or is labelled X as a design choice (Q-51; ADR-081), and the conformance suite is generated from the pinned S-046.
2. **REQ-B1-02 (MUST)** No emitted identifier carries Exa's brand, and every brand-bearing input has an alias (D2). *Acceptance:* an OpenAPI and response lint finds no brand string, and alias tests cover `Exa-Beta`, the Answer model names and the MCP tool names.
3. **REQ-B1-03 (MUST)** The `compat` profile (the default) validates against the pinned Exa schema for every operation. `extended` is a strict superset, opted into with `<P>-Profile`; an unknown value is a 400 (D3). *Acceptance:* a response-validation suite runs per profile.
4. **REQ-B1-04 (MUST)** Under INV-B1-a, a closed enum is never widened, and changes within a lifecycle state are additive and land only in `extended`. *Acceptance:* a CI OpenAPI diff check against the previous release.
5. **REQ-B1-05 (MUST)** One error registry, with exactly one HTTP status per tag, serialised into each surface's exact envelope (D4). Every route lists every status it can return, 504 included. *Acceptance:* contract tests per route and status, plus the status-list lint.
6. **REQ-B1-06 (MUST)** Validation errors name the offending field, in the message in both profiles and in `path` (a JSON Pointer) in `extended`. *Acceptance:* one test per tier with an unknown and an invalid field.
7. **REQ-B1-07 (MUST)** `x-request-id` is on every response, including 429, 503, SSE and errors. It is generated before admission, and matches `requestId` where the body has one (D5). *Acceptance:* tests for shed, limited and streaming responses.
8. **REQ-B1-08 (MUST)** `costDollars` estimates use Exa's per-endpoint shapes. Metering events carry the D6 fields, are deduplicated on `eventId`, and hold no request content. *Acceptance:* a metering matrix test, plus a check that a ZDR tenant's metering events contain no content.
9. **REQ-B1-09 (MUST)** Billing rules (i)–(vi) of D6 hold: non-2xx unbilled; failed URLs unbilled; cache hits billed in full; accrued job usage billed; service-fault failures unbilled (SHOULD); proportional scaling over budget; SSE billed per delivered stage. *Acceptance:* a test matrix that includes an SSE disconnect at each stage.
10. **REQ-B1-10 (MUST)** Admission uses per-class QPS buckets, a per-tenant queue before rejecting (with the queued and queue-ms headers), `429 RATE_LIMIT_EXCEEDED` with `Retry-After`, job concurrency separate from QPS, polling exempt from QPS (subject to an abuse ceiling), and `503 SERVICE_OVERLOADED` shed before any work (D7). *Acceptance:* a load test showing queue-then-reject, a concurrency-limit test and a polling-isolation test.
11. **REQ-B1-11 (MUST)** Every job-creating POST honours `Idempotency-Key` (D8):
    - same key and same body → replay;
    - different body → `409 IDEMPOTENCY_KEY_REUSED`;
    - first request still in flight → `409 IDEMPOTENCY_KEY_IN_PROGRESS`;
    - keys retained 24 h (PROPOSED).

    *Acceptance:* a chaos test that retries every create through injected timeouts and asserts exactly one job and one charge.
12. **REQ-B1-12 (MUST)** The D8 terminal-state rules hold (cancel or stop of a terminal job returns it; Batch cancel when completed or expired is 409; deleting a non-terminal Agent run is 409). Every response's retry class is published in the OpenAPI as `x-<P>-retryable` and matches the SDK policy. *Acceptance:* a table-driven test per status.
13. **REQ-B1-13 (SHOULD)** The non-generative tiers return identical ordered result ids for identical normalised requests within one release and model set. Ties are broken on a quantised score and then a stable document key, and live fetch never re-ranks (D9). *Acceptance:* a replay of a fixed 1,000-query set on a pinned release gives identical top-10 ids for at least 99.9% of queries, and every mismatch is a logged quantised tie.
14. **REQ-B1-14 (MUST)** Search, Contents and Answer responses carry `x-<P>-release`, and a request binds to one release at admission. *Acceptance:* header presence, plus a test that rolls the release over during a request.
15. **REQ-B1-15 (MUST)** The exact-repeat result cache uses the D9 key, filters against the current removal set at read time, and is bypassed for live-fetched contents. *Acceptance:* a remove-after-cache test, and a bypass test for `maxAgeHours: 0`.
16. **REQ-B1-16 (MUST)** The D10 freshness state machine (rows 1–19) is implemented exactly:
    - endpoint-dependent defaults;
    - strict `0`;
    - stale fallback under `N > 0`, disclosed as `STALE_CONTENT` (on Search in both profiles; on Contents in `extended`);
    - `CONTENT_NOT_CACHED` for `-1` and Snapshot misses.

    *Acceptance:* one test per row, the fetch-failure rows included (supersedes the detail of REQ-A3-06).
17. **REQ-B1-17 (MUST)** Every date field and parameter documents its clock per D10's table (an `x-<P>-clock` annotation). `extended` adds `observedAt`, and `statuses[].source` stays within {cached, crawled} (corrects REQ-A3-07). *Acceptance:* an OpenAPI lint for clock annotations, plus a render-on-request test showing `source` omitted.
18. **REQ-B1-18 (MUST)** Every surface declares the freshness lanes (L1–L5) that bound it, and every lane has a metric owned by K2 (extends REQ-A4-07). *Acceptance:* the lane table appears in spec Part I and the K2 metric catalogue.
19. **REQ-B1-19 (MUST)** Live fetches go through the user-fetch identity with region egress. `maxAgeHours: 0` requests coalesce on `(URL, fetch profile)` within 60 s, never across regions or compliance profiles. *Acceptance:* 50 concurrent `0` requests for one URL cause exactly one origin fetch.
20. **REQ-B1-20 (MUST)** Lists use `{data, hasMore, nextCursor}` with Exa's per-resource limits, opaque keyset cursors bound to their filters (`INVALID_CURSOR`), the documented orders, and the D11 stability guarantee. *Acceptance:* a traversal test under concurrent inserts and deletes shows no duplicates and no skipped survivors.
21. **REQ-B1-21 (SHOULD)** The Webset items cursor can be tailed. *Acceptance:* append items, resume from the last cursor, and receive exactly the new items.

**The job model:**

22. **REQ-B1-22 (MUST)** The canonical job model and state machine (D12) back every job surface, with the exact wire mapping table, spellings included. *Acceptance:* mapping tests per surface and state.
23. **REQ-B1-23 (MUST)** Cancel, stop, delete and pause follow D12's operations table. *Acceptance:* a lifecycle suite per surface.
24. **REQ-B1-24 (MUST)** Budgets are reserved at admission, approaching a limit produces a typed stop reason, and nothing beyond the cap is billed. *Acceptance:* one budget-exhaustion test per stop reason.
25. **REQ-B1-25 (MUST)** Each job keeps an append-only, gap-free event log. Agent SSE supports create and `Last-Event-ID` replay, a client disconnect never cancels a job, and under ZDR events are not stored. *Acceptance:* disconnect, then resume, with no lost and no duplicated event ids.
26. **REQ-B1-26 (MUST, C1)** Webhooks meet the D12 delivery policy:
    - at-least-once delivery;
    - a signature per attempt;
    - a stable event id and `<P>-Event-Id`;
    - the published backoff schedule;
    - attempts that can be listed;
    - no redirects;
    - an SSRF re-check at every attempt.

    *Acceptance:* a receiver fixture that fails k times ends with one logical event after deduplication, and a signature-verification fixture.
27. **REQ-B1-27 (MUST, C1)** Schedules follow D12: intervals of at least 1 h anchored to creation with at most 30 min of slack, or a cron that fires at most daily in a time zone; runs are single-flight, and a new run cancels its predecessor. *Acceptance:* overlap and slack tests.

**Entities and lifecycle:**

28. **REQ-B1-28 (MUST)** The entity payload and identity follow D13:
    - our namespace;
    - ids never reused;
    - a merged-away id resolves to the survivor;
    - the split rule;
    - `version` as the per-type schema version;
    - in `compat`, any property change bumps `version`.

    *Acceptance:* a round trip from search to `entities[].id` to `/contents`, a merge test, and a schema lint (extends REQ-A3-08).
29. **REQ-B1-29 (MUST)** The OpenAPI entity union documents every type the clone emits (`place` from C1), and the Websets entity-type mapping is documented. *Acceptance:* a response lint finds no undocumented `type`.
30. **REQ-B1-30 (MUST)** Lifecycle annotations, `Deprecation` and `Sunset` headers, at least 90 days between a published removal date and the removal, and `410 ENDPOINT_REMOVED` naming the replacement (D14; extends REQ-A3-01). *Acceptance:* lint plus header tests.
31. **REQ-B1-31 (MUST)** The D14 dispositions table is implemented: alias, honoured or ignored, each with its warning. *Acceptance:* one alias-table test per row, including legacy `fast` with `maxAgeHours` accepted.
32. **REQ-B1-32 (MUST)** Beta features need a dated `<P>-Beta` token, with `Exa-Beta` accepted as an alias; a missing token is `400 INVALID_REQUEST` naming the token. *Acceptance:* missing-token tests per beta feature.
33. **REQ-B1-33 (MUST)** The warnings and notices registry follows D15: never changes the status; at most one entry per code, with a count; `PARTIAL_RESULTS` on deadlines and budgets; on Contents only in `extended`. *Acceptance:* one test per documented code (S-046), plus one per extended code.

**Search:**

34. **REQ-B1-34 (MUST)** The §4.1 tier table is implemented: capability and compute profiles, legacy types with the full parameter set, and a 400 for an unknown `type`. *Acceptance:* table-driven allow-list tests (extends REQ-A3-04).
35. **REQ-B1-35 (MUST)** Each tier has a server-side deadline. At the deadline, a request with at least one result returns partial results with `PARTIAL_RESULTS`, otherwise `504 DEADLINE_EXCEEDED`. The §4 latency targets are carried into the B2 worksheet with a measured-at column (extends REQ-A4-10). *Acceptance:* deadline-injection tests, and the B2 rows.
36. **REQ-B1-36 (MUST)** The category capability matrix in §4.1 is implemented, and unsupported filters are 400s that explain the index's limit (extends REQ-A3-09). *Acceptance:* matrix tests per category (§4.1).
37. **REQ-B1-37 (MUST)** The synthesis contract holds:
    - schema limits checked before retrieval;
    - per-field grounding, with `null` for unsupported fields;
    - SSE chunk types, at most one reset, and `[DONE]` after `error`;
    - an unbilled `500 SYNTHESIS_FAILED` when synthesis fails without streaming;
    - one engine shared by Search, Answer and Monitors.

    *Acceptance:* a stream-conformance suite with reset and error cases (extends REQ-A3-10).
38. **REQ-B1-38 (MUST)** Deep loops run under internal budgets of searches, tokens and deadline, inside the tier's hard deadline, and return `PARTIAL_RESULTS` when a budget is exhausted. *Acceptance:* a budget-injection test.

**Contents:**

39. **REQ-B1-39 (MUST)** The Contents request and response are exact: `urls` xor `ids`, at most 100; per-URL statuses; the request never fails because one URL failed; no streaming. *Acceptance:* a mixed-batch test with one failing URL.
40. **REQ-B1-40 (MUST)** User-supplied URLs pass the §4.2 SSRF guard: scheme check, private, link-local and metadata ranges refused, every redirect hop re-checked, a hop cap. *Acceptance:* an SSRF corpus covering loopback, the 169.254.169.254 metadata address, DNS rebinding and redirect chains.
41. **REQ-B1-41 (MUST)** Highlights are per-request, query-dependent inference with a per-URL budget. Dynamic Highlights (a budget shared across results) is C1 behind a beta token (extends REQ-A4-02). *Acceptance:* the budget is respected, and lengths vary with relevance under `true`.

**Other surfaces:**

42. **REQ-B1-42 (MAY, C1)** Find Similar is served as in §4.3, with `score`, hostname-level `excludeSourceDomain` and a `Deprecation` header (adopts REQ-A3-20). *Acceptance:* a shape test against the documented `FindSimilarResponse` (03_A3 F22).
43. **REQ-B1-43 (MUST)** The Answer contract in §4.4 holds, with the explicit behaviour when evidence is insufficient: no fabrication, unsupported schema fields are `null`, and every claim is cited. *Acceptance:* a no-evidence fixture, plus I1's citation-coverage evaluation.
44. **REQ-B1-44 (MUST)** The Agent contract in §4.5 holds: operations, request limits, the run object, stop reasons, events, and fixed efforts as fixed-price contracts with internal caps (extends REQ-A3-11). *Acceptance:* a lifecycle suite that reaches every terminal state and stop reason.
45. **REQ-B1-45 (SHOULD, C2)** Connect's tool-registry contract: provider id, tool schemas, per-call cost, ZDR eligibility, at most 5 providers per run, and free calls when nothing matches. *Acceptance:* a demo provider passes the registry conformance test.
46. **REQ-B1-46 (MUST)** The Websets contract in §4.6 holds:
    - three-valued verdicts with references;
    - `count` as a target;
    - the `behavior` defaults;
    - `externalId` 409s;
    - 422 on preview;
    - 403 under ZDR;
    - deduplication by entity identity;
    - `entityId` in `extended`.

    *Acceptance:* item-schema, target-not-reached and deduplication tests (extends REQ-A3-13).
47. **REQ-B1-47 (SHOULD, C1)** Websets imports as in §4.6. *Acceptance:* tests for each failure reason.
48. **REQ-B1-48 (MUST, C1)** The Monitors contract in §4.7 holds: the restricted `search` subset, statuses, `failReason`, the batch action, seen-set deduplication and the `metadata` echo (extends REQ-A3-14). *Acceptance:* a no-redelivery test across runs.
49. **REQ-B1-49 (MUST)** `/research/*` and `/context` return `410 ENDPOINT_REMOVED` naming their replacements, and the code-context recipe is documented (§4.8). *Acceptance:* 410 tests.
50. **REQ-B1-50 (MUST, C2)** The Snapshot contract in §4.9 holds, and removal dominates historical reads (adopts REQ-A3-15 and REQ-A4-04). *Acceptance:* a removed URL is absent from a snapshot read, and live-fetch options are rejected.
51. **REQ-B1-51 (MUST)** Every vertical declares its view shape, lane and capability matrix (§4.10). An undated render-on-request URL resolves to the current instance. A listing re-renders deterministically while its members exist. A path filter on entity pages returns the pages without `entities[]` (extends REQ-A7-02). *Acceptance:* a round-trip test per view shape.
52. **REQ-B1-52 (SHOULD, C1)** The MCP adapter in §4.11: brand-neutral tool names, resumption by `runId`, API-key auth, and no keyless tier. *Acceptance:* a long run survives the MCP call timeout and resumes.
53. **REQ-B1-53 (SHOULD, C1)** The SDKs in §4.12: the D8 retry policy, automatic idempotency keys, tolerance of open enums, and SSE resumption. The 09_A8 differences are reflected in §4.12, and X2 reconciles any remainder. *Acceptance:* SDK conformance against a mock server that injects 429, 503 and 504.

**Platform shell and scope:**

54. **REQ-B1-54 (MUST)** The thin keys contract in §4.13: stable key ids, `rateLimit` at most the team limit, `budgetCents` per billing period returning 402, rotation with a grace period of at most 90 days and 409 unless `force`. *Acceptance:* key-lifecycle tests.
55. **REQ-B1-55 (SHOULD, C1)** ZDR is a validation profile that disables the D12 and §4.13 features and keeps `userIdentifier` and the metering units, but no content (adopts REQ-A3-19). *Acceptance:* a profile-by-option matrix, plus a content-retention audit test.
56. **REQ-B1-56** — removed (Q-43(c), EU de-scope)
57. **REQ-B1-57 (MUST)** The content-policy refusal hook (`403 PROHIBITED_CONTENT`, never retried; `TEAM_BLOCKED`) exists from C0. *Acceptance:* a refusal fixture, and the SDK's no-retry behaviour.
58. **REQ-B1-58 (MAY, C2)** Batch as in §4.14. *Acceptance:* a JSONL result test with mixed successes and failures, plus cancel-drain and expiry tests.
59. **REQ-B1-59 (MUST)** The scope tiers in §6 are binding: dependencies are acyclic, the X4 ladder builds C0 first, and non-goals get no tickets. *Acceptance:* decompose-spec's plan lints its tier order against the scope register.

**Added after reading 09_A8:**

60. **REQ-B1-60 (MUST)** Every SSE stream sends a keep-alive at least every 15 s (PROPOSED), and closes on an idle timeout or at the tier deadline. The first event of an Agent create stream is `agent_run.created`, carrying the run id (09_A8 F3, F15). *Acceptance:* a silent-stream test and a first-event test.
61. **REQ-B1-61 (MUST)** The D4 unknown-field policy holds: 400 on `lite`; `IGNORED_FIELD` on the other read tiers; a 400 naming the keys on job creates. *Acceptance:* a table-driven test per endpoint class.
62. **REQ-B1-62 (MUST)** Neither response profile ever emits a field absent from our published schema for that profile, so no internal tags leak (09_A8 F14). *Acceptance:* a response lint over the conformance-suite traffic.
63. **REQ-B1-63 (SHOULD, C1)** The SDK adds `text.maxCharacters: 10,000` when no content option is set, `contents=False` suppresses it, and the wire default is documented separately. The MCP `agent_run` follows the §4.11 protocol, with an idempotency key per logical tool call (09_A8 F5, F15). *Acceptance:* an SDK request-shape test, and an MCP resume-after-window test that creates no duplicate run.
64. **REQ-B1-64 (MAY, C2)** Agent Monitors as in §4.15, behind a beta token: create with `Idempotency-Key`, an entities view with cited cells, a resumable change feed on the commit clock, and backtests. *Acceptance:* a change-feed resume test and a backtest-window test on a fixed corpus.

## Register deltas

### Sources

All rows below are re-reads in this row. Status: read.

| Source | Kind · domain · E-class | Retrieved | URL | Note |
|---|---|---|---|---|
| S-046 Exa Public API OpenAPI (json) | spec · exa · E2 | 2026-11-29T20:33:24Z | https://exa.ai/docs/exa-spec.json | Parsed mechanically (42 paths; components; per-operation response refs); used by 11_B1 |
| S-047 Team Management OpenAPI | spec · exa · E2 | 2026-11-29T20:33:25Z | https://exa.ai/docs/team-management-spec.yaml | |
| S-045 Exa docs index (llms.txt) | doc · exa · E2 | 2026-11-29T20:35:23Z | https://exa.ai/docs/llms.txt | |
| S-054 Error Codes | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/admin/error-codes.md | |
| S-053 Billing and Rate Limits | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/admin/billing.md | |
| S-050 API Deprecations | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/reference/deprecations.md | |
| S-055 (the content-policy page) | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/reference/content-policy.md | |
| S-059 (Monitors quickstart) | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/monitors/quickstart.md | |
| S-061 (Websets webhooks: verifying signatures) | doc · exa · E2 | 2026-11-29T20:35:28Z | https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md | If S-061 does not already list this page, add it as a new row |

### Claims (load-bearing; provisional ids)

| Id | Claim | E-class · component · date | Status · sources |
|---|---|---|---|
| CL-B1-01 | Exa uses four error-envelope shapes (core, Agent, Agent-402, team-management), and the Websets routes document none | E2 · platform · 2026-11-29 | VERIFIED · S-046, S-047 |
| CL-B1-02 | The legacy `instant` and `fast` types accept every search parameter, unlike `lite`; `deep-reasoning` is `deep` with stronger reasoning | E2 · serving · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-03 | Exa's API has no idempotency key. Websets' `externalId` (409) is the only create guard. Agent cancel and stop return a terminal run unchanged; Batch cancel is idempotent while cancelling and 409 once completed or expired | E2 · jobs · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-04 | Every Exa list is cursor-paginated, `{data, hasMore, nextCursor}`, with per-resource limits (20–100 default; 100, 200 or unbounded maximum); Search has no pagination | E2 · platform · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-05 | Exa's job-like resources use eight status vocabularies and both spellings, "canceled" and "cancelled" | E2 · jobs · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-06 | Webhook attempts are numbered and can be listed; signatures are HMAC-SHA256 over "t.body"; redirects are not followed; the retry schedule is undocumented | E2 · webhooks · 2026-11-29 | VERIFIED (schedule UNVERIFIED) · S-046, S-059, S-061 |
| CL-B1-07 | Exa's response schemas are closed (`additionalProperties: false`), including the entity union `company \| person \| publication`; `statuses[].source` is the closed enum {cached, crawled} | E2 · platform · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-08 | Deprecated Exa APIs remain available until a dated removal is announced, and none is; only `/findSimilar` documents a `Deprecation` header; beta features need dated header tokens | E2 · lifecycle · 2026-11-29 | VERIFIED · S-050, S-046 |
| CL-B1-09 | Agent cancel returns no results and bills accrued usage; stop keeps results and works only for `high`/`xhigh`/`ultra`; `maxDurationSeconds` is soft; for fixed efforts `maxCostDollars` caps only contact enrichment | E2 · agentic · 2026-11-29 | VERIFIED · S-046 |
| CL-B1-10 | Team keys: `rateLimit` is capped by the team limit; `budgetCents` applies per billing period; key ids are stable across rotation; grace is at most 90 days; a second rotation is 409 unless `force` | E2 · platform · 2026-11-29 | VERIFIED · S-047 |
| CL-B1-11 | Exa's OpenAPI states nothing about determinism or stability | E2 · serving · 2026-11-29 | VERIFIED (absence in S-046) · S-046 |
| CL-B1-12 | 503 is shed before processing, unbilled, and helped by retrying; 504 is documented but absent from the OpenAPI response lists; refused requests (403 `PROHIBITED_CONTENT`) must not be retried | E2 · platform · 2026-11-29 | VERIFIED · S-054, S-055, S-046 |

### Glossary

| Term | Definition | Aliases |
|---|---|---|
| response profile | `compat` (schema-exact by default) or `extended` (opt-in additive fields) | `<P>-Profile` |
| capability profile / compute profile | the parameters a tier accepts / the retrieval and ranking work a tier performs | tier |
| error registry | the single tag → status, retry class and per-surface serialiser table | — |
| retry class | the client action a status implies (D8 table) | retryable |
| canonical job | the internal job record and state machine behind every async surface | job kind |
| container resource | a long-lived resource with child jobs (Webset, Monitor) whose status is derived | — |
| idempotency key | the client header deduplicating job creates for 24 h | `Idempotency-Key`; `externalId` (Websets) |
| release id | the opaque id of the index publication set that served a request | `x-<P>-release` |
| release pinning | serving a request from a named retained release (C2) | `<P>-Release` |
| ranking stability | identical ordered result ids within a release for the non-generative tiers | determinism |
| observation clock | the fetch-completion time of a stored copy; what `maxAgeHours` is measured against | `observedAt` |
| `contentOrigin` | the extended per-result origin: `index_cache`, `live_fetch`, `render`, `entity_revision`, `snapshot` | — |
| freshness lane L1–L5 | crawl→retrievable, vendor feed→indexed, live feed→rendered, request-time fetch, scheduled-job slack | — |
| keyset cursor / tailable cursor | an opaque cursor over an immutable sort key / one that can be resumed to read newly appended items | — |
| `{entityHost}` | our entity-page namespace | Library (Exa) |
| `resolvedFrom` | the extended pointer from a survivor entity to the merged-away id that was requested | — |
| metering unit / metering event | a billable quantity / the deduplicated event that carries it to billing | — |
| `<P>` | the configurable product prefix replacing brand-bearing names | — |
| legacy value / alias | an accepted old input rewritten to a canonical value, with a warning | — |
| seen-set | a monitor's record of what it has delivered | — |
| single-flight (monitors) | at most one run per monitor at a time; a new run cancels its predecessor | — |
| load shedding | refusing work with 503 before processing it, under system overload | — |
| Agent Monitor | an entity × field table kept fresh on a cadence, with cited cells, a change feed and backtests (an SDK-only Exa beta) | `/agent/monitors` |

### Contracts (public surfaces and conventions; producer → consumers)

| Id | Interface | Producer → consumers | Notes |
|---|---|---|---|
| CT-B1-01 | `POST /search`, all tiers | serving gateway → clients, Answer, Agent, Monitors | refines CT-001: the §4.1 tier table, profiles, release header, category matrix |
| CT-B1-02 | Search SSE stream | synthesis node → clients | confirms CT-003; at most one reset; `error` is followed by `[DONE]` |
| CT-B1-03 | `POST /contents` | serving, the content store and user fetch → clients, Agent, Websets | refines CT-002: the D10 state machine; `source` closed; SSRF guard |
| CT-B1-04 | `POST /findSimilar` (deprecated, C1) | serving → clients | refines CT-005 |
| CT-B1-05 | `POST /answer` plus SSE | agentic thin orchestration → clients | refines CT-006: model aliases; insufficient-evidence rule |
| CT-B1-06 | Agent runs API plus events | durable runtime → clients, MCP, Batch | refines CT-007: delete only when terminal; `Idempotency-Key`; `follow` (C1) |
| CT-B1-07 | Websets API | agentic → clients | refines CT-008: `Idempotency-Key`; ext. `entityId`; item order |
| CT-B1-08 | Imports API (C1) | agentic → clients | split out of CT-008 |
| CT-B1-09 | Websets events and webhooks | agentic → clients | refines CT-009 with the D12 delivery policy |
| CT-B1-10 | Search Monitors API and webhook payloads (C1) | scheduler → clients | refines CT-010 |
| CT-B1-11 | Websets monitors API (C1) | scheduler → clients | new |
| CT-B1-12 | Snapshot read mode (C2) | serving plus the version index (CT-017) → clients | new |
| CT-B1-13 | Entity payload and entity-page namespace | KE → serving → clients | supersedes CT-004 (D13) |
| CT-B1-14 | Vertical view-shape declaration (view, lane, capability matrix) | KE and vertical producers → serving router | new, internal |
| CT-B1-15 | Error registry and per-surface serialisers | all → all | supersedes CT-012 |
| CT-B1-16 | Request identity, tracing, timing and region headers | gateway → clients, K2 | refines CT-013; adds the integration-attribution headers (09_A8 F14) |
| CT-B1-17 | Metering event | gateway and runtime → billing boundary (J1) | new, internal |
| CT-B1-18 | Admission headers and limits | gateway → clients | refines CT-013 with D2 names and `Retry-After` on 503 |
| CT-B1-19 | `Idempotency-Key` | gateway and job store → clients | new |
| CT-B1-20 | List envelope and cursor | all list endpoints → clients | new |
| CT-B1-21 | Canonical job model, state machine and event log | I4 runtime → Agent, Websets, Monitors, Batch adapters | new, internal |
| CT-B1-22 | Warnings and notices registry | serving → clients and models | new |
| CT-B1-23 | Lifecycle, beta and deprecation annotations and headers | API → clients | refines REQ-A3-01 |
| CT-B1-24 | MCP tool surface (C1) | MCP adapter → MCP clients | supersedes CT-015 |
| CT-B1-25 | SDK surface (C1) | SDKs → developers | new |
| CT-B1-26 | Team keys API (thin) | platform → clients | refines CT-014 |
| CT-B1-27 | Compliance and residency profiles (ZDR C1; region C2; HIPAA-like C3) | gateway → all planes | new |
| CT-B1-28 | Batch API (C2) | runtime → clients | refines CT-011 |
| CT-B1-29 | Removed endpoints (410 `ENDPOINT_REMOVED`) | gateway → clients | new |
| CT-B1-30 | Connect tool registry (C2) | agent plane → providers | new |
| CT-B1-31 | Knowledge-query cursor, version-pinned | KE query engine (F5) → Search, Websets | new, internal; owner F5 |
| CT-B1-32 | Response-profile header `<P>-Profile` | gateway → clients | new |
| CT-B1-33 | Release header and pin (`x-<P>-release`; `<P>-Release`, C2) | serving → clients, K1 | new |
| CT-B1-34 | Webhook delivery policy (retries, attempts, deduplication key, SSRF re-check) | webhook dispatcher → receivers | new |
| CT-B1-35 | Agent Monitors (C2, extended; an SDK-only Exa beta) | Agent runtime plus KE → clients | new; §4.15 |

### Invariants

- **Proposed INV-B1-a (Wire compatibility).**
  - In `compat`, every response validates against the pinned Exa schema.
  - Within a lifecycle state, changes are additive and land only in `extended`.
  - A closed enum is never widened.
  - Scope: API. Enforced by the CI OpenAPI diff and the per-profile validation suite.
- **INV-2 refined:** at the API edge, a retried job create with the same `Idempotency-Key` creates at most one job and at most one set of charges.
- **INV-3 extended:** the published release is visible to clients (`x-<P>-release`), and a request binds to one release.
- **INV-4 refined:** removal also filters the result cache and historical (Snapshot) reads at read time.
- **INV-6 refined:**
  - work is billed only when delivered;
  - a non-2xx is never billed;
  - budgets are reserved at admission;
  - usage beyond a cap is never billed.
- **INV-7 refined:** the D10 clock table; `source` stays closed; the extended `observedAt` names the observation clock.
- **INV-8 confirmed and extended:** the warnings and notices registry; disclosures with no `compat` slot live in `extended`.
- **INV-9 refined:** our namespace; ids never reused; merged ids resolve to the survivor; the split rule.
- **INV-10 confirmed:** `403 REGION_MISMATCH`; refusal before metering; region egress for live fetch.

### Conflicts

| Id | Between | Conflict | Disposition |
|---|---|---|---|
| CF-B1-01 | 03_A3 F3 vs S-046 | "One error envelope" vs four shapes | resolved by D4 |
| CF-B1-02 | the 03_A3 contract matrix vs S-046 | "`instant`/`fast` are aliases of `lite`" vs "Unlike `lite`, it accepts every search parameter" | resolved by D14 and §4.1 |
| CF-B1-03 | REQ-A3-07 vs S-046 | A `source: rendered` value vs the closed `source` enum | resolved by D10: omit `source`; `extended` `contentOrigin` |
| CF-B1-04 | S-046 internal | `lite`'s allow-list names `metadata`, which `SearchRequest` lacks | resolved: accept `metadata` as an opaque field |
| CF-B1-05 | S-046 vs the clone's places design | The closed entity union vs a `place` entity type (the live-API source is omitted; Q-51; ADR-081) | resolved by D13: `place` is extended, C1 |
| CF-B1-06 | 09_A8 F4 vs S-046 | The SDKs see two envelopes and attribute the structured one to Agent *and monitors*; the OpenAPI shows four shapes, with the core envelope on `/monitors` | open: `compat` follows the OpenAPI per route; our SDK parses every shape; a probe, run only with the reference provider's written permission, settles which envelope `/monitors` emits |

**B1 dispositions of existing conflicts:**
- **CF-008:** the OpenAPI wins, so Dynamic Highlights is beta behind a token (C1).
- **CF-009:** `category` is first-class routing.
- **CF-010:** the documentation wins; an undated URL resolves to the current instance.
- **CF-011:** clock table D10; the field name is `publishedDate`. For entity pages it is the revision's transaction time; for rendered pages it is the render instant.
- **CF-012 and CF-014:** neither figure is cited as a target. Ours are server-side and PROPOSED, for B2.

### Open questions

**Resolved by this row:**
- **OQ-012:** strict `0`, never stale.
- **OQ-013:** the D10 clock table.

**Partly resolved:** OQ-016. Our measurement point is fixed (server-side); Exa's remains unknown.

**Routed to §Q** as `q_candidates`: OQ-011.

**New:**

| Id | Question | Resolver |
|---|---|---|
| OQ-B1-01 | Do Exa's SDKs validate responses strictly? **Answered by 09_A8: no, they are lenient** (F14). Still open: whether strict third-party clients matter enough to keep `compat` as the default | X2 |
| OQ-B1-02 | The webhook retry numbers | I4, J1 |
| OQ-B1-03 | The `releaseId` definition, how a request binds to it, and retention for pinning | B3, G5 |
| OQ-B1-04 | Monitors: whether a material update to a delivered page is delivered again, and with what signature | I3 |
| OQ-B1-05 | Undated render-on-request URLs: entity-local date or UTC | F5, B3 |
| OQ-B1-06 | The cost of `includeText`/`excludeText` at the `lite` budget | H1 |
| OQ-B1-07 | Brand-neutral naming | §Q candidate |
| OQ-B1-08 | Ratifying the tiers | §Q candidate, G1 |
| OQ-B1-09 | Which extended guarantees to commit publicly | §Q candidate |
| OQ-B1-10 | A public knowledge-query API | §Q candidate |

### Risks

| Id | Risk | Mitigation |
|---|---|---|
| RK-B1-01 | The two response profiles drift apart | one internal model; profiles as serialisation filters; per-profile conformance tests |
| RK-B1-02 | The extended guarantees carry capacity costs: the idempotency store, release retention (C2), webhook retries | B2 sizes them; release pinning is deferred to C2 |
| RK-B1-03 | Exa may unify vocabularies or document `place` after the pin (reinforces RK-002) | the delta round before O1 |
| RK-B1-04 | Strict third-party clients might reject `compat`'s `place` entities, as they would Exa's own responses; Exa's SDKs do not (09_A8 F6) | documented; X2 |
| RK-B1-05 | C0 is too large for the first ladder stages | X4 stages C0 internally (D16) |

### Design inputs

| Id | Input |
|---|---|
| DI-B1-01 | One synthesis engine behind Search `outputSchema`, Answer and Monitors output (confirms DI-A3-06) |
| DI-B1-02 | One canonical job runtime with exact per-surface adapters, owned by I4 (D12) |
| DI-B1-03 | The opt-in extension-profile pattern for additions to a closed schema (D3) |
| DI-B1-04 | Entity-identity rules for F3: never reuse an id; merges resolve to the survivor; splits keep the primary (D13) |
| DI-B1-05 | Live fetch hydrates and never re-ranks (D9); ranking uses indexed signals only (for H2, H4) |
| DI-B1-06 | Agent Monitors as the external read contract for entity facts (09_A8 F10; §4.15) |

### Scope

Fold §6 into the scope register verbatim: SC-B1-01…SC-B1-36 and SC-B1-NG1…NG5, each with its tier, depth, dependencies, owner rows and spec Part.
