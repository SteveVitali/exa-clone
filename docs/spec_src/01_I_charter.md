# Part I — Charter: product surfaces and contracts

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

Part I states **what the API owes its callers**: paths, fields, defaults, limits, statuses, errors, headers, events and lifecycle. The planes (Parts IV–XII) state **how** each obligation is met and cite the `§I.6.n` contract they serve; they never re-list fields. Field-level contract rows, their single owner and their consumers live in the contracts map (§III.15); this Part names the CT ids it fixes. Sources: `11_B1` (§1 vocabulary, D1–D16, §4.1–§4.15, §5, §6), `03_A3`, `09_A8`, `Y2` §5, `Y1` §2, the scope register (SC-001 … SC-043) and the ADRs named per section. Every mechanism here is **DOCUMENTED** (the reference E2 contract) unless marked **PROPOSED** (ours) or **extended**.

## §I.1 Thesis, customers and goals

**The product.** `exa-clone` is a web-scale search, retrieval and knowledge API whose primary customers are **programs**: LLM agents and the developers who build them. Agents issue long, compositional queries in tight loops, consume a small fixed top-k, cannot read a UI, and fail silently when an API degrades silently. The product therefore has to be precise about four things that human search engines can leave implicit: what was searched (release identity, §I.3.6), how fresh it is and on which clock (§I.3.7), what was degraded or relaxed (§I.3.9), and what a retry will cost or duplicate (§I.3.3, §I.3.5).

**The surfaces.** Ranked Search over one served set in four compute tiers (§I.6.1); clean Contents under an explicit freshness policy (§I.6.2); typed entities joined onto documents, with fetchable entity pages (§I.5, §I.6.10); a shared synthesis engine behind Search `outputSchema`, Answer and Monitors (§I.6.1, §I.6.4); durable agentic jobs (Agent runs, Websets, Monitors, Batch) on one job model (§I.4, §I.6.5–§I.6.7, §I.6.14); and a thin platform shell (keys, admission, metering, compliance profiles, MCP and SDKs; §I.6.11–§I.6.13).

**Customers and their needs.**

| Customer | What they need from the contract |
|---|---|
| Agent frameworks and tool-calling LLMs | drop-in compatibility with the reference contract; notices written for the model; resumable long runs (§I.6.11) |
| Developers building agents | typed SDKs, safe retries, idempotent job creation, honest cost estimates (§I.3.3, §I.3.5, §I.6.12) |
| Data and research teams | verified collections, scheduled monitoring, entity tables with citations (§I.6.6, §I.6.7, §I.6.15) |
| Regulated tenants | zero-retention and HIPAA-like profiles that remove features rather than fork code (§I.6.13) |

**Goals.**
1. **Contract fidelity.** The clone target is the reference product's documented public contract as of 2026-11-29 (Q-20), adopted by reference in §0.1.8 and pinned in §I.2. Deliberate deltas are the fidelity matrix (§I.7).
2. **Extended guarantees where the reference is silent** and agents need them: idempotency keys, a release header, a stated determinism level, tailable cursors, a published webhook retry policy, "a non-2xx is never billed", and 90 days' deprecation notice (`11_B1` Verdict 1; Q-38).
3. **Design-point scale** of about 10¹¹ served documents, about 2×10¹² tracked URLs (`H:tracked_urls`) and 10⁹–10¹⁰ pages a day processed (Q-23), with the numbers owned by Part II and Appendix H.
4. **A buildable order.** Scope tiers C0 → C3 (§I.8) map onto the build ladder's stages (§XV.1, §XV.2), so the first build is an end-to-end C0 spine.
5. **One artifact for build agents and human readers** (§0.1.1): the build agents read the normative text; a human reader reads the same text, with the dated, non-normative reference-product notes that close each subsystem section of Parts IV–XII (item 13).

**Non-goals** are listed with their reasons in §I.8.

## §I.2 Contract fidelity, naming, response profiles and lifecycle

**Clone target and precedence (`11_B1` D1; ADR-042 item 1).** The target is the documented contract on 2026-11-29. Precedence: the pinned OpenAPI document (S-046, plus S-047 for team management), then the docs prose, then E1 posts. Behaviour the reference does not document is adopted only where it is consistent with documented semantics. It enters `compat` only when a dated REQ-X8-1 check, made against the live reference API with the reference provider's written permission, records it, it contradicts a recorded divergence, and no ADR states a safety or correctness reason to keep that divergence. Otherwise it enters only as `extended` (Q-44; ADR-042 item 1 as amended by ADR-076 item 7 and ADR-081 item 2; Q-51; O6-coverage-fidelity-8). The same ruling covers documented behaviour: where the reference's documented behaviour and a recorded divergence disagree, the clone prefers parity unless an ADR states a safety or correctness reason (Q-44, last sentence; O6-consistency-separation-8). **Compat parity is a general rule (Q-46(b); ADR-076 item 7 as amended by ADR-080 item 2):** a recorded `compat` divergence from the reference's documented behaviour, or from behaviour a permitted REQ-X8-1 check records (a §I.7 row, or a compat delta stated in an ADR) stays only while an ADR states a safety or correctness reason for it; otherwise `compat` takes the reference's behaviour. A new divergence states its reason in the ADR that creates it. Additive fields, warnings and notices are not divergences, and ranking is not contract. The re-audit was done in round 3 (`76_X14`; ADR-080 items 2 and 30–33): three deltas flip (the syndicated-copy cap, Find Similar's source cluster and the Batch list page size), and every other delta is kept with its reason class, or is additive or `extended`-only. The delta list is re-audited at each gate. When a permitted check contradicts documentation, documentation wins. When documents contradict each other, the OpenAPI wins and the conflict is logged. Prior interface shapes outside the as-of contract (an entity endpoint, research-job paths, Search cursors) are not cloned: a surface the as-of documentation lists as removed answers `410 ENDPOINT_REMOVED` (CT-055; `/research/*`; `/context` is deprecated, not removed, §I.6.8), and a shape never in the contract answers `404` (ADR-042 item 2). Conformance tests are generated from the pinned OpenAPI and the §I.7 delta list, never from probe transcripts.

**Fidelity levels** (`11_B1` §1.1), assigned per field or behaviour, not per endpoint:

| Level | Meaning | Proof |
|---|---|---|
| **exact** | same path, method, names, types, defaults, limits, enum values, error status and tag, header semantics; only naming renames differ | schema diff against S-046 shows no other delta |
| **compatible** | same semantics; reference names and values accepted; listed deltas only | semantic conformance test plus the §I.7 row |
| **extended** | compatible plus a stronger guarantee or an additive field; additive fields appear only in the `extended` profile; a default is never changed and a closed enum never widened | a test of the guarantee plus a test that `compat` is unchanged |
| **omitted** | not built: 410 for removed surfaces, 404 for never-existed paths, `IGNORED_FIELD` for ignored fields; nothing accepted silently | a negative test |
| *alias* | an accepted input rewritten to a canonical value before execution, disclosed by a warning | an alias-table test |

**Brand-neutral naming (`11_B1` D2; Q-38).** Every emitted identifier that carries the reference brand is replaced; inputs using the reference names are accepted as aliases with an `ALIASED_VALUE` warning wherever the response has `warnings`. `<P>` is the configurable product prefix and `{entityHost}` the entity-page host.

| Reference identifier (input alias) | Emitted identifier |
|---|---|
| reference API host (global) | our hosts |
| reference entity pages `…/library/<type>/<id>` | `{entityHost}/<ns>/<id>` (§I.5) |
| response headers `x-exa-queued`, `x-exa-queue-ms`, `x-exa-region`, `x-exa-processing-region` | `x-<P>-queued`, `x-<P>-queue-ms`, `x-<P>-region`, `x-<P>-processing-region` |
| request headers `Exa-Beta`; `x-exa-integration`, `x-exa-mcp-session-id`, `x-exa-mcp-client`, `x-exa-websets-priority` | `<P>-Beta`; `x-<P>-integration`, `x-<P>-mcp-session-id`, `x-<P>-mcp-client`, `x-<P>-priority` |
| webhook header `Exa-Signature`; OpenAPI extensions `x-exa-*` | `<P>-Signature`; `x-<P>-*` |
| Answer models `exa`, `exa-pro`, `exa-research`, `exa-fast` | `standard`, `pro`, `research`, `fast` |
| MCP tools `*_exa` and legacy agent tool names | `web_search`, `web_fetch`, `web_search_advanced`, `agent_run` |

Unbranded names stay exact: field names, enum values, error tags and id prefixes (`agent_run_…`, `batch_…`). Header names are case-insensitive. The reference's product names (Websets, Monitors, Find Similar) appear in this spec and in compatible paths only to name the compatible surface, descriptively; the clone's own product names are a branding decision outside this spec.

**Response profiles (`11_B1` D3; CT-058; INV-18).**
- **`compat`** is the wire default. Every response validates against the pinned reference schema for its operation, apart from naming renames and `place` entities. New and existing codes in Search's open `warnings`/`notices` sets are schema-valid and appear in `compat`, unless an ADR keeps a code `extended`-only (Q-49 applies the rule to the codes that predate it); ADR-078 item 8 does so for `PACKAGE_UNKNOWN` (REQ-X10-13). The rule is stated here once; texts elsewhere cite it, not "Q-44's parity reading" (O6-consistency-separation-2; ratified by Q-46(c), ADR-080 item 3). On Search, `compat` therefore carries `STALE_CONTENT{scope: entities}`, `PARTIAL_RESULTS{reasons ∋ ke_lag}`, the corpus warnings and notices of §I.6.16, `CORPORA_SKIPPED` and `SAFETY_UNKNOWN_EXCLUDED` (§I.3.9). On `/contents`, warnings stay `extended`-only, because the reference response has no slot for them (REQ-B1-33), which is a schema reason.
- **`extended`** is opted into with `<P>-Profile: extended`; our SDKs and MCP adapter send it (ADR-042 item 4). It adds the fields marked *ext.* in §I.7: `observedAt`, `contentOrigin`, `resolvedFrom` on results; `warnings`/`notices` on Contents; `path` and `retryable` on error bodies; `requestId` and `tag` on Agent errors; `entityId` on Webset items.
- **Headers in both profiles:** `x-request-id`, `x-<P>-release`, `x-<P>-queued`, `x-<P>-queue-ms`, the region headers, `Deprecation`, `Sunset`, `Retry-After`, and `x-<P>-profile` echoing the profile served. An unknown profile value is `400 INVALID_REQUEST` naming the header.
- One internal response model serialises to both profiles; profiles are filters, never code paths. **INV-B1-a (wire compatibility):** in `compat` every response validates against the pinned schema; within a lifecycle state, new fields land only in `extended`, while new and existing values of the reference's open sets (warning and notice codes, error tags) appear in `compat` unless an ADR keeps a code `extended`-only (INV-18 as reworded by ADR-080 item 3; Q-46(c); Q-49); a closed enum is never widened in either profile, and open enums are declared (`x-<P>-enum-open`).

**Lifecycle, betas and deprecation (`11_B1` D14; CT-049).**
- Every operation, field and enum value carries `x-<P>-lifecycle` ∈ {`stable`, `beta`, `legacy`, `deprecated`, `removed`}; deprecated, legacy and removed items name `x-<P>-replacement`.
- Core paths are unversioned (`/search`, `/contents`, …); Websets keeps `/v0/`.
- A beta needs a dated token in `<P>-Beta` (comma-separated; the reference header is an alias). A reference beta token value is accepted as an alias of the clone's token for the same feature, with `ALIASED_VALUE`; the alias table holds one row per beta feature (parity under Q-46(b); ADR-080 item 33, G2; `76_X14` F6). A missing token is `400 INVALID_REQUEST` naming the token. Tokens for features already stable are accepted as no-ops.
- A deprecated operation sends `Deprecation` (and `Sunset` once a removal date exists). Removal needs at least 90 days of notice after the date is published; after removal the operation returns `410 ENDPOINT_REMOVED` naming the replacement.

**Dispositions of deprecated and removed items** (the D14 table; each row has an alias-table test under REQ-B1-31):

| Item | Clone disposition | Tier |
|---|---|---|
| `/research/*` | omitted: `410 ENDPOINT_REMOVED` → Agent | NG |
| `/context` | deprecated-compatible façade (`Deprecation`), → Search with highlights (§I.6.8; ADR-076 item 8) | C1 |
| `/findSimilar` | compatible, deprecated, with `Deprecation` (§I.6.3) | C1 |
| `type: instant`, `fast` | alias to the `lite` compute profile **with the full parameter set**, `LEGACY_VALUE` | C0 |
| `type: deep-reasoning` | alias to `deep` with a stronger reasoning model, `LEGACY_VALUE` | C0 |
| `type: neural`, `keyword`, `hybrid` (SDK-only values) | alias to the `lite` compute profile **with the full parameter set**, priced at the `instant` / `lite` row, as `instant` is; `LEGACY_VALUE`; no `score` returned in either profile (ADR-038 item 5 as amended by ADR-076 item 4, ruled by Q-44(e): the reference's pricing page lists no row for these values (S-052), so each is priced at the row of the compute it aliases to) | C0 |
| `contents.livecrawl`; `livecrawl: auto` | alias mapped per §I.3.7 (`always`→`0`, `never`→`-1`, `fallback`→omitted, `preferred`→`1`, `auto`→omitted); combined with `maxAgeHours` is 400 | C0 |
| `includeText` / `excludeText` | compatible: word-level filter over candidates' stored text; ignored with `IGNORED_FIELD` for `company`/`people` | C0 |
| `contents.context`; `subpages`/`subpageTarget` on `/search` | compatible: concatenation; inline Contents subpage expansion | C1 |
| `crawledBeforeDate` | alias of `snapshotAsOf`; both together is 400 | C2 |
| `highlights.numSentences` | alias: `maxCharacters ≈ 1,333 × n` | C0 |
| `highlightsPerUrl`, `useAutoprompt`, `startCrawlDate`/`endCrawlDate` | exact: ignored with `IGNORED_FIELD` | C0 |
| `summary.maxTokens`; `resolvedSearchType` | honoured as a cap; always `""` | C0 |
| `results[].highlightScores`; `category: "tweet"` | omitted; 400 | — / C0 |

**Implemented by:** §XI.1 (profile filter, lifecycle headers, beta gate; J1 owns CT-041, CT-049, CT-055, CT-058), §IX.1 (type and parameter aliasing), §XI.2 (OpenAPI generation).

- **REQ-A3-01 (MUST)** `stage: S0` The clone publishes an OpenAPI 3.1 contract with per-operation and per-value lifecycle states (stable/beta/legacy/deprecated/removed) and named replacements. *Acceptance:* the spec repo contains a validating OpenAPI file, and every deprecated field has `x-*-replacement` (F1, F37). *(source: `03_A3`)*
- **REQ-A8-10 (SHOULD)** `stage: S0` Pre-GA features are gated by dated beta tokens in a request header (comma-separated, combinable) and annotated in the OpenAPI with a lifecycle value. A request for a gated feature without its token fails with a named error. *Acceptance:* gate test per beta. *(source: `09_A8`)*
- **REQ-A8-16 (MUST)** `stage: spec` B1 pins the contract source as the docs-hosted OpenAPI JSON, identified by sha256 and fetch date, not the GitHub spec repo. *Acceptance:* the B1 header records the hash. *(source: `09_A8`; the pin is adopted by reference in §0.1.8)*
- **REQ-B1-01 (MUST)** `stage: S0` The clone targets the documented E2 contract as of the Q-20 pin. Undocumented behaviour enters only as `extended` (D1 [§I.2]). *Acceptance:* every §5 [§I.7] row cites an E2 source or an ADR, or is labelled X, and the conformance suite is generated from the pinned S-046 (as amended by ADR-081 item 2, Q-51). *(source: `11_B1`; ADR-042)*
  - *Amended by ADR-076 item 7 (Q-44's parity reading), as amended by ADR-081 item 2 (Q-51):* undocumented behaviour enters `compat` only when a dated REQ-X8-1 check, made against the live reference API with the reference provider's written permission, records it, it contradicts a recorded divergence, and no ADR states a safety or correctness reason to keep that divergence; otherwise it enters only as `extended` (ADR-042 item 1 as amended; §I.2). Each `compat` behaviour not in the OpenAPI has a §I.7 row citing its documentation, its ADR or its permitted check record.
  - *Amended by O6-consistency-separation-8 (Q-44, last sentence):* the rule also covers documented behaviour. A recorded divergence from the documented contract (a §I.7 delta) stands only where an ADR states a safety or correctness reason; otherwise the clone takes parity. The re-audit was done in round 3 (`76_X14`; ADR-080 items 2 and 30–33): three deltas flip and are recorded by ADR-080; every other delta is kept with its reason class, or is additive or `extended`-only.
  - *Amended by ADR-080 item 2 (Q-46(b)):* compat parity is a general rule. A recorded `compat` divergence stays only while an ADR states a safety or correctness reason for it, and a new divergence states its reason in the ADR that creates it. *Acceptance (added):* every §I.7 row whose `compat` behaviour differs from the reference cites the ADR item that states its safety or correctness reason, or is labelled additive or `extended`-only.
- **REQ-B1-02 (MUST)** `stage: S0` No emitted identifier carries Exa's brand, and every brand-bearing input has an alias (D2 [§I.2]). *Acceptance:* an OpenAPI and response lint finds no brand string, and alias tests cover `Exa-Beta`, the Answer model names and the MCP tool names. *(source: `11_B1`)*
- **REQ-B1-03 (MUST)** `stage: S0` The `compat` profile (the default) validates against the pinned Exa schema for every operation. `extended` is a strict superset, opted into with `<P>-Profile`; an unknown value is a 400 (D3 [§I.2]). *Acceptance:* a response-validation suite runs per profile. *(source: `11_B1`)*
  - *Amended by O6-consistency-separation-9 (ADR-076 item 8; `72_X12` F2–F3):* `POST /context` is the one operation outside S-046, which has no `/context` path. Its pinned `compat` schema is the reference page as archived at 2026-09-04T10:54:42Z (`72_X12` F3); the fixture records the capture's URL, timestamp and sha256 when it is built (S4), as REQ-A8-16 pins the OpenAPI. INV-18's validation of `/context` uses that fixture.
- **REQ-B1-04 (MUST)** `stage: S0` Under INV-B1-a, a closed enum is never widened, and changes within a lifecycle state are additive and land only in `extended`. *Acceptance:* a CI OpenAPI diff check against the previous release. *(source: `11_B1`; ADR-042)*
  - *Amended by ADR-080 item 3 (Q-46(c); Q-49):* "land only in `extended`" governs fields. New and existing values of the reference's open sets (warning and notice codes, error tags) appear in `compat` unless an ADR keeps a code `extended`-only (INV-B1-a; §I.3.9).
- **REQ-B1-30 (MUST)** `stage: S0` Lifecycle annotations, `Deprecation` and `Sunset` headers, at least 90 days between a published removal date and the removal, and `410 ENDPOINT_REMOVED` naming the replacement (D14 [§I.2]; extends REQ-A3-01). *Acceptance:* lint plus header tests. *(source: `11_B1`)*
- **REQ-B1-31 (MUST)** `stage: S0` The D14 [§I.2] dispositions table is implemented: alias, honoured or ignored, each with its warning. *Acceptance:* one alias-table test per row, including legacy `fast` with `maxAgeHours` accepted. *(source: `11_B1`; rows whose tier is C1 or C2 are exercised at that tier's stage)*
- **REQ-B1-32 (MUST)** `stage: S0` Beta features need a dated `<P>-Beta` token, with `Exa-Beta` accepted as an alias; a missing token is `400 INVALID_REQUEST` naming the token. *Acceptance:* missing-token tests per beta feature. *(source: `11_B1`)*
  - *Amended by ADR-080 item 33 (G2; Q-46(b)):* a reference beta token value is accepted as an alias of the clone's token for the same feature, with `ALIASED_VALUE`, which extends `11_B1` D2's input-alias rule from header names to token values. *Acceptance (added):* one alias-table row per beta feature; a request carrying the reference token value is served as the clone's token and returns `ALIASED_VALUE`.
- **REQ-B1-62 (MUST)** `stage: S0` Neither response profile ever emits a field absent from our published schema for that profile, so no internal tags leak (09_A8 F14). *Acceptance:* a response lint over the conformance-suite traffic. *(source: `11_B1`)*

## §I.3 Cross-surface conventions

These conventions hold on every surface. A surface section in §I.6 states only its deltas from them.

### §I.3.1 Error model

**One registry, per-surface envelopes (`11_B1` D4; CT-041; ADR-042 item 3).** Each registry entry has a **tag**, exactly one **HTTP status**, a **retry class** (§I.3.5), `billable = false`, and per-surface serialisers. Clients branch on the HTTP status first; unknown tags are detail.

| Routes | Envelope (`compat`, exact per route) |
|---|---|
| `/search`, `/contents`, `/answer`, `/findSimilar`, `/context`, `/monitors*`, `/batches*` | core `{requestId, error, tag}`; *ext.* adds `path` (JSON Pointer) and `retryable` (`/context`: ADR-042 item 3 as amended by ADR-076 item 7) |
| `/chat/completions`, `/responses*` (C3 façades, §I.6.14) | OpenAI's `{error: {message, type, param, code}}`, with `code` carrying our registry tag (`69_X9` §2.1; ADR-042 item 3 as amended by ADR-077) |
| `/agent/runs*` | `{error: {type, code, message}}` (`type` from the status, `code` from the registry); *ext.* adds `requestId`, `tag`, `detail`. 402 uses `{statusCode, timestamp, message, error, path, requestId}`; 403 uses the core envelope |
| Websets `/v0/*`, team management | the core envelope (compatible: the reference documents none, or a subset) |

**Seed tag set:** the reference's documented tags; the per-URL tags plus `ENTITY_NOT_FOUND` and `CONTENT_NOT_CACHED`; and our additions:

| Tag | Status | Meaning |
|---|---|---|
| `IDEMPOTENCY_KEY_REUSED` · `IDEMPOTENCY_KEY_IN_PROGRESS` | 409 · 409 | key used with a different body · first request still running |
| `JOB_NOT_TERMINAL` · `RELEASE_NOT_RETAINED` (C2) | 409 · 409 | operation needs a finished job · pinned release no longer kept |
| `INVALID_CURSOR` | 400 | cursor malformed, expired or bound to other filters |
| `ENDPOINT_REMOVED` · `DEADLINE_EXCEEDED` | 410 · 504 | surface removed · request ran out of time |
| `SYNTHESIS_FAILED` | 500 | synthesis stage failed |

**Unknown request fields** (the deliberate asymmetry): `lite` rejects them with a 400 naming the field; `auto`, the deep tiers, `/contents` and `/answer` accept them with `IGNORED_FIELD` (keeping SDK escape hatches such as `extra_body` and `flags` working); job-creating endpoints reject them with a 400 naming the keys. Per-URL failures on `/contents` stay inside a 200. **Invariants:** every non-2xx carries `x-request-id` and a registry tag; a tag maps to exactly one status; no error is billed. **Implemented by:** §XI.1.

- **REQ-A3-02 (MUST)** `stage: S0` All errors use `{requestId, error, tag}` with an open tag set, and every response carries `x-request-id`. Validation errors name the offending field (JSON Pointer or path). *Acceptance:* contract tests for 400/401/402/403/404/409/422/429/500/503/504 (F3). *(source: `03_A3`; the per-route envelopes above refine it, ADR-042 item 3)*
- **REQ-A8-04 (MUST)** `stage: S0` All endpoints share one error envelope `{requestId, error: {type, code, message, detail}, tag}` with open `type`/`code`/`tag` sets. Read endpoints ignore unknown fields with an `IGNORED_FIELD` warning. Job-creation endpoints reject unknown fields with a 400 that names them. *Acceptance:* a contract test per endpoint class. *(source: `09_A8`)*
  - *Amended by ADR-042 item 3:* the server emits each route's documented envelope (the table above); our SDKs parse all shapes into one typed error. `lite` is the read endpoint that rejects unknown fields (REQ-B1-61).
- **REQ-B1-05 (MUST)** `stage: S0` One error registry, with exactly one HTTP status per tag, serialised into each surface's exact envelope (D4 [§I.3.1]). Every route lists every status it can return, 504 included. *Acceptance:* contract tests per route and status, plus the status-list lint. *(source: `11_B1`)*
- **REQ-B1-06 (MUST)** `stage: S0` Validation errors name the offending field, in the message in both profiles and in `path` (a JSON Pointer) in `extended`. *Acceptance:* tests with a field `lite` does not accept, a removed `category` value and a filter a category index does not support, each error naming the field. *(source: `11_B1`)*
- **REQ-B1-61 (MUST)** `stage: S0` The D4 [§I.3.1] unknown-field policy holds: 400 on `lite`; `IGNORED_FIELD` on the other read tiers; a 400 naming the keys on job creates. *Acceptance:* a table-driven test per endpoint class. *(source: `11_B1`)*

### §I.3.2 Request identity and timing

**Contract (`11_B1` D5; CT-042).**
- `x-request-id` is on every response, errors, shed requests and SSE streams included (sent in the headers before the first event). It is generated at the gateway **before** admission, is opaque, unique and at least 128 bits, and equals the body `requestId` where one exists. Retries get new ids; the `Idempotency-Key` links them (§I.3.5).
- `userIdentifier` is exact: `[A-Za-z0-9_-]{1,64}`, attributed in metering, retained under ZDR, never affects results.
- `searchTime` is exact (server milliseconds; may exclude synthesis). *Extended, optional:* a W3C `traceparent` header is propagated, and `Server-Timing` reports stage durations (queue, retrieve, rerank, hydrate, synthesize).
- `x-<P>-region` and `x-<P>-processing-region` are on every response (INV-10). Search stream chunks carry `requestId`; job events carry the job id and an event id; webhook deliveries carry `<P>-Event-Id` and the job id, not a request id.
- Attribution headers (`x-<P>-integration`, `x-<P>-mcp-session-id`, `x-<P>-mcp-client`, with their reference aliases) feed metering and aggregate demand analytics; under ZDR they are never retained as raw values.

**Invariant:** one request id identifies one admitted or rejected request across logs, metering events, traces and support (INV-5 at the edge). **Implemented by:** §XI.1; observability keys on the id (§XII.2).

- **REQ-B1-07 (MUST)** `stage: S0` `x-request-id` is on every response, including 429, 503, SSE and errors. It is generated before admission, and matches `requestId` where the body has one (D5 [§I.3.2]). *Acceptance:* tests for shed, limited and streaming responses. *(source: `11_B1`)*

### §I.3.3 Cost reporting and metering

**`costDollars` (`11_B1` D6).** Every billable synchronous response carries an estimate in the reference's per-endpoint shape: Search `{total, search, summary}`; Contents `{total, contents}`; Agent `AgentCostDollars`; Websets only for pay-as-you-go teams. On jobs it sits on the job object with `usage`. It is computed by the same meter rules as the invoice and is "not an invoice record". **Prices are configuration, not contract** (the price book, §XII.4).

**Metering units** (C0 unless marked): Search `search.request{type}`, `search.result_over_included`; Contents `contents.page{contentType}`, `summary.page`; Answer `answer.request{model}`; Agent `agent.run{effort}`, `agent.compute_unit`, `agent.search`, `agent.contact{email|phone}`, `agent.data_source_call{provider}` (C2); Websets `websets.compute_unit`, `websets.search`, contact units; Monitors (C1) `monitor.run`, `monitor.result_over_included`; Batch (C2) the underlying units; tenant corpora (C3; `69_X9` D11; ADR-077 item 11) `corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc` and `corpus.fetch_page`, while Searches, Answers, Agent runs and Websets over corpora bill their ordinary units with no surcharge.

**Billing rules (i)–(vii):** (i) a non-2xx is never billed (extended); (ii) a failed URL inside a 200 is not billed; (iii) an exact-repeat cache hit is billed in full (prices stay predictable and the cache state is not leaked); (iv) a job bills accrued usage on cancel, stop and budget stop, and a job that fails for a service-side cause is not billed (SHOULD); (v) a metered run over budget is billed the budget with quantities scaled in proportion; (vi) an SSE request is billed per delivered stage: nothing before `results`, the search after `results`, the full request after `done`; (vii) a `200` Search with zero results is zero-priced (`costDollars.total = 0`). Rule (vii) is ruled by Q-44(e) (ADR-076 item 2). A client disconnect cancels the remaining stages of a synchronous stream and never cancels a durable job. Answer specifics (an `insufficient_evidence` 200 bills `answer.request{model}`, and so does an empty-gate answer, because the reference's pricing page lists one Answer price with no exemption, S-052) are ADR-047 item 1 as amended by ADR-080 item 28, §I.6.4. Rule (vii) stays Search-only: an empty Search is zero-priced and a zero-grounding Answer is not (Q-44(e); ADR-080 item 28). The empty gate still makes no LLM call (REQ-I1-14), so the saving is COGS, not price.

**Metering event (CT-043):** `{eventId, tenantId, keyId, userIdentifier?, requestId | jobId, unit, quantity, priceVersion, estimatedDollars, occurredAt, region}`, delivered at least once, deduplicated on `eventId`, carrying no request content. **Spend limits** are checked at admission against committed plus reserved spend (INV-6): `402 API_KEY_BUDGET_EXCEEDED`, `TEAM_BUDGET_EXCEEDED` or `NO_MORE_CREDITS`. **Implemented by:** §XI.1 (meter), §XII.4 (prices).

- **REQ-A3-16 (MUST)** `stage: S0` Every response returns a `costDollars` estimate, itemised by the F5 units, and a 503 shed request is neither processed nor billed. *Acceptance:* a metering test matrix (F5, F3). *(source: `03_A3`)*
- **REQ-B1-08 (MUST)** `stage: S0` `costDollars` estimates use Exa's per-endpoint shapes. Metering events carry the D6 [§I.3.3] fields, are deduplicated on `eventId`, and hold no request content. *Acceptance:* a metering matrix test, plus a check that a ZDR tenant's metering events contain no content. *(source: `11_B1`)*
- **REQ-B1-09 (MUST)** `stage: S0` Billing rules (i)–(vi) of D6 [§I.3.3] hold: non-2xx unbilled; failed URLs unbilled; cache hits billed in full; accrued job usage billed; service-fault failures unbilled (SHOULD); proportional scaling over budget; SSE billed per delivered stage. *Acceptance:* a test matrix that includes an SSE disconnect at each stage. *(source: `11_B1`; the job rows are exercised from S3)*
  - *Amended by Q-44(e) (ADR-076 item 2):* the matrix also covers rule (vii): a zero-result `200` Search is zero-priced.
  - *Amended by ADR-080 item 28 (Q-46(b)):* the matrix covers the empty-gate Answer (REQ-I1-14's fictional-entity fixture), which bills `answer.request{model}` in both profiles; rule (vii) applies to Search only.

### §I.3.4 Admission control

**Contract (`11_B1` D7; CT-044).** Per-team limits by endpoint class; defaults copy the reference plan table and are configuration. A key's `rateLimit` is at most the team's; the stricter applies.

| Class | Default limit |
|---|---|
| `search` (`lite`, `auto`, legacy `fast`/`instant`; Answer shares it) | 10 / 25 / 50 QPS by plan |
| `search-deep` (`deep-lite`, `deep`, `deep-reasoning`) | 5 / 12 / 25 QPS |
| `contents` · `websets` | 100 QPS · 20 QPS |
| `agent-start` | each start costs 2 tokens of the `search` bucket |
| `jobs-control` (monitors, batch control) · `team-admin` | 20 QPS · 5 QPS (both PROPOSED) |

- **Queue before reject.** A request over its bucket waits in a per-tenant FIFO up to `maxQueueMs` (PROPOSED 1,000 ms for interactive classes, never more than 25% of the tier deadline), then gets `429 RATE_LIMIT_EXCEEDED` with an integer `Retry-After` ≥ 1. Every response carries `x-<P>-queued` and `x-<P>-queue-ms`.
- **Concurrency is separate from QPS:** Agent active runs per team (default 50; `429 CONCURRENCY_LIMIT_REACHED` in the Agent envelope); Websets `maxConcurrent`/`maxQueued` at `GET /v0/teams/me`; Batch items at background priority.
- **Polling is exempt:** GETs on jobs, events and lists consume no QPS; a separate abuse ceiling (PROPOSED 10× the team's search QPS) returns 429.
- **System overload** sheds before any work with `503 SERVICE_OVERLOADED` plus `Retry-After`; the request is neither processed nor billed. PROPOSED shedding order: batch and background, then deep, then `auto`, then `lite` last.

**Invariants:** one tenant's excess never consumes another's capacity; a shed request performed no work. **Implemented by:** §XI.1 (buckets, queues), §IX.2 (per-tier priority).

- **REQ-A3-17 (MUST)** `stage: S0` Admission control is a per-team, per-endpoint-class QPS limit with queue-before-reject, reported in `x-*-queued` and `x-*-queue-ms`, and 429 + `Retry-After` when rejected. Polling GETs on jobs are exempt. *Acceptance:* a load test showing queue then reject (F4). *(source: `03_A3`)*
- **REQ-B1-10 (MUST)** `stage: S0` Admission uses per-class QPS buckets, a per-tenant queue before rejecting (with the queued and queue-ms headers), `429 RATE_LIMIT_EXCEEDED` with `Retry-After`, job concurrency separate from QPS, polling exempt from QPS (subject to an abuse ceiling), and `503 SERVICE_OVERLOADED` shed before any work (D7 [§I.3.4]). *Acceptance:* a load test showing queue-then-reject, a concurrency-limit test and a polling-isolation test. *(source: `11_B1`)*

### §I.3.5 Idempotency and retries

**Contract (`11_B1` D8; CT-045; ADR-042 item 4).**
- **Synchronous reads** (`/search`, `/contents`, `/answer`, `/findSimilar`) are safe to retry; each attempt is billed. At C2 an `Idempotency-Key` on a synchronous POST may suppress the second charge within 24 h (SC-029), storing only `key → (body hash, requestId, cost)`.
- **Job-creating POSTs** accept `Idempotency-Key` (1–255 characters, scoped per team and route; extended, C0): `/agent/runs`; `/v0/websets`, `/v0/websets/{id}/searches`, `/v0/websets/{id}/enrichments`, `/v0/imports`; `/monitors`, `/v0/monitors`, `/v0/webhooks`; `/batches`. Retention 24 h (PROPOSED). Same key and same canonical-JSON body hash → the original response, same status and resource id, plus `<P>-Idempotent-Replay: true`. Different body → `409 IDEMPOTENCY_KEY_REUSED`. In flight → `409 IDEMPOTENCY_KEY_IN_PROGRESS` with `Retry-After`. Websets `externalId` stays exact (unique per team, 409 on a duplicate).
- **Repeated transitions:** cancel or stop of a terminal job returns it unchanged (200); cancelling a completed or expired Batch is 409; deleting a non-terminal Agent run is `409 JOB_NOT_TERMINAL`.

**Retry classes** (published per response as `x-<P>-retryable`; the SDK policy implements them):

| Status | Processed? | Client action |
|---|---|---|
| 400, 401, 403, 404, 409, 410, 422 | no | do not retry; never retry `403 PROHIBITED_CONTENT` |
| 402 | no | not until credits or budget change |
| 429 | no | after `Retry-After`, plus jitter |
| 500 | unknown | backoff: reads always; job creates only with a key |
| 503 | no (guaranteed) | exponential backoff with jitter; honour `Retry-After` |
| 504 | possibly partly | retry reads or reduce scope; job creates only with a key |

**Invariant (INV-2, INV-19 at the edge):** a retried job-creating request with the same key creates at most one job and one set of charges. **Implemented by:** §X.4 (the key-to-job mapping is checked in the transaction that creates the job), §III.11 (effects and idempotency).

- **REQ-A3-12 (SHOULD)** `stage: S3` Every job-creating endpoint (Agent run, Webset, Monitor, Batch) accepts a client idempotency key (Websets' `externalId` → 409 generalised). *Acceptance:* a duplicate create returns the existing resource or 409. The clone **extends** Exa here, because the Exa SDKs do not retry (F34, F27). *(source: `03_A3`; raised to MUST by REQ-B1-11)*
- **REQ-B1-11 (MUST)** `stage: S3` Every job-creating POST honours `Idempotency-Key` (D8 [§I.3.5]):
  - same key and same body → replay;
  - different body → `409 IDEMPOTENCY_KEY_REUSED`;
  - first request still in flight → `409 IDEMPOTENCY_KEY_IN_PROGRESS`;
  - keys retained 24 h (PROPOSED).

  *Acceptance:* a chaos test that retries every create through injected timeouts and asserts exactly one job and one charge. *(source: `11_B1`)*
- **REQ-B1-12 (MUST)** `stage: S3` The D8 [§I.3.5] terminal-state rules hold (cancel or stop of a terminal job returns it; Batch cancel when completed or expired is 409; deleting a non-terminal Agent run is 409). Every response's retry class is published in the OpenAPI as `x-<P>-retryable` and matches the SDK policy. *Acceptance:* a table-driven test per status. *(source: `11_B1`)*

### §I.3.6 Determinism, release identity and the result cache

**Four stability levels (`11_B1` D9).**
- **Identity stability:** entity ids are stable across releases (INV-9; §I.5); job, item, monitor and webhook ids never change and are never reused.
- **Ranking stability (SHOULD), non-generative tiers** (`lite`, `auto`, legacy `fast`/`instant` without synthesis): the same normalised request, tenant policy, release and model set give the same ordered result ids. Scores are quantised before sorting and ties broken on a stable document key; routing is a deterministic function of the same inputs; live fetch changes **contents**, never **ranking**.
- **Content stability:** under a cache-only policy within one release, contents are identical.
- **No guarantee**, stated as such, for generative stages: deep loops, `outputSchema` synthesis, summaries, Answer, Agent, Websets verification and enrichment, the Monitors judge. The trace records model id, prompt version and decoding parameters for debugging only.

**Release identity (CT-059).** Search, Contents and Answer responses carry `x-<P>-release`, an opaque id naming the read set that served the request (§III.6). A request binds to one release at admission. At C2, `<P>-Release` pins a retained release (PROPOSED 7 days); an expired pin is `409 RELEASE_NOT_RETAINED` (SC-028). Find Similar's `score` is comparable only within one model set; the read-set token exposes `model_set_id` (ADR-018 item 3).

**The exact-repeat result cache.** The contract is stated here; the cache is owned by §IX.2 (ADR-033). A hit returns the same results with a new `requestId` and a full `costDollars`. Removal is enforced at read time against the current removal set, so a removal is never served from the cache (INV-4); the deny epoch is never part of the key. Requests whose contents come from a live fetch bypass the cache for contents. Entry lifetime is bounded by the bound release (ADR-033 item 3). ZDR tenants never populate or hit the result cache (ADR-033 item 2, working default). The Search `id` field is an opaque document key that `/contents` accepts: the canonical URL for a web document, the entity-page URL for an entity-backed result.

- **REQ-B1-13 (SHOULD)** `stage: S0` The non-generative tiers return identical ordered result ids for identical normalised requests within one release and model set. Ties are broken on a quantised score and then a stable document key, and live fetch never re-ranks (D9 [§I.3.6]). *Acceptance:* a replay of a fixed 1,000-query set on a pinned release gives identical top-10 ids for at least 99.9% of queries, and every mismatch is a logged quantised tie. *(source: `11_B1`; ADR-018)*
- **REQ-B1-14 (MUST)** `stage: S0` Search, Contents and Answer responses carry `x-<P>-release`, and a request binds to one release at admission. *Acceptance:* header presence, plus a test that rolls the release over during a request. *(source: `11_B1`; ADR-033, ADR-034)*
- **REQ-B1-15 (MUST)** `stage: S0` The exact-repeat result cache uses the D9 [§I.3.6] key, filters against the current removal set at read time, and is bypassed for live-fetched contents. *Acceptance:* a remove-after-cache test, and a bypass test for `maxAgeHours: 0`. *(source: `11_B1`)*
  - *Amended by ADR-033 items 1–3:* the key is ADR-033's single `ResultCacheKey` (tenant id and tenant policy class, `(R, M)`; never the deny epoch, the wall clock or `requestId`); ZDR tenants never populate or hit it; an entry is reachable only by requests that evaluate the same `(R, M)`, with lifetime ≤ min(hot retention of `R`, `result_cache_ttl_s`).

### §I.3.7 Freshness semantics and clocks

**One per-URL state machine (`11_B1` D10).** `c` is the newest stored copy of the URL that no current removal suppresses (INV-4); `age(c)` is measured on the observation clock; `T` is `livecrawlTimeout` (default 10,000 ms, maximum 90,000 ms).

| # | Endpoint | Policy | Condition | Outcome (`compat` `source`) | `extended` / notices |
|---|---|---|---|---|---|
| 1 | /contents | `maxAgeHours` omitted | `c` exists | serve `c` (`cached`) | `observedAt` |
| 2 | /contents | omitted | no `c` | live fetch within `T` (`crawled`), else `CRAWL_*` / `CRAWL_LIVECRAWL_TIMEOUT` | `contentOrigin: live_fetch` |
| 3 | /search (auto, deep, legacy) | omitted | any | cache-only, as row 9 | — |
| 4 | both | `N` ∈ [1, 720] | `age(c) ≤ N` h | serve `c` (`cached`) | — |
| 5 | both | `N` | no `c` or `age > N` h | live fetch within `T` (`crawled`) | — |
| 6 | both | `N` | fetch fails, `c` exists | serve `c` whatever its age (`cached`) | `STALE_CONTENT`; on Search also in `compat` |
| 7 | both | `N` | fetch fails, no `c` | /contents: error tag; /search: result omitted | `CONTENT_UNAVAILABLE` (Search: both profiles) |
| 8 | both | `0` | a copy fetched ≤ 60 s ago, or a joinable in-flight fetch | serve or join (`crawled`) | — |
| 8b | both | `0` | otherwise | live fetch within `T`; **no stale fallback** | Search: result omitted plus a notice on failure |
| 9 | both | `-1` | `c` exists | serve `c` (`cached`) | — |
| 10 | both | `-1` | no `c` | /contents: `CONTENT_NOT_CACHED`; /search: omitted | `CONTENT_UNAVAILABLE` |
| 11 | lite | any `maxAgeHours`, `livecrawl`, `livecrawlTimeout` | — | `400 INVALID_REQUEST_BODY` naming the field | — |
| 12 | lite | text or highlights requested | no `c` | result omitted | notice |
| 13 | both | `snapshotAsOf = t` | newest unsuppressed `v` with `v.observedAt ≤ t` | serve `v` (`cached`) | `contentOrigin: snapshot`, `observedAt` |
| 14 | both | `snapshotAsOf = t` | no such `v` | /contents: `CONTENT_NOT_CACHED`; /search: dropped | `SNAPSHOT_FILTERED` |
| 15 | both | `snapshotAsOf` with `maxAgeHours`, `livecrawl`, `livecrawlTimeout` or `subpages` | — | `400 INVALID_REQUEST` | — |
| 16 | both | `livecrawl` with `maxAgeHours` | — | `400 INVALID_REQUEST` | — |
| 17 | both | HIPAA-like profile (C3) | explicit live option or `summary` | 400; on /contents an omitted field is cache-only (row 9) (ADR-072 item 2) | — |
| 18 | both | render-on-request URL (views b, c) | any | render from the live store; never a web fetch (`source` omitted) | `contentOrigin: render`, `observedAt` = render instant |
| 19 | both | entity-page URL (view a) | any | the current published entity revision (`cached`) | `contentOrigin: entity_revision` |

**Rules attached to the table.**
- Live fetches go out through the **user-fetch identity**, obey robots and per-host accounting shared with the crawler, and egress from the region executing the request (HD-11, INV-10).
- **`0` is a reuse bound** (ADR-005 D1): a `0` result has `t_fetch ≥ t_req − 60 s` (INV-39); a copy fetched within the last 60 s for the same `(url_key, profile)` may be returned to any caller of that profile. Coalescing is an implementation mechanism (§IV.6), never across regions, compliance profiles, retention classes or tenant-private sources.
- **Head-copy replacement on Search** (ADR-072 item 1): when the indexed copy fails the age test, a newer admissible content head that meets the bound and is readable in the request's region may be served instead of a live fetch, disclosed as `source: cached`, `contentOrigin: index_cache`, `observedAt` = the head's `t_seen`; ranking never changes (REQ-X2-84, §I.6.1).
- A live fetch writes back an observation (INV-1) and never changes the ranking of the request that triggered it. Each subpage follows the same rules for its own URL.

**Clocks per field (INV-7; §III.4 owns the clock registry, ADR-059):** `publishedDate` names the publication clock for web documents, the entity revision's transaction time for entity pages, and the render instant for render-on-request and listing documents; published-date filters use the publication clock and are rejected for `company`/`people`; `maxAgeHours`, `observedAt` and `snapshotAsOf` use the observation clock of the copy served; `startCrawlDate`/`endCrawlDate` are ignored with `IGNORED_FIELD`; job timestamps use the job store's transaction clock; a Monitor run window uses the index-publication clock.

**Freshness lanes per surface (REQ-A4-07).** The lane registry, its start and end events and its targets are §III.5 (registry v2, ADR-059; Q-38 C8 makes B3's ids canonical); targets are §II.6; SLIs are §XII.2. `11_B1`'s local L1 is the registry's L1c (content head) and L1i (index).

| Surface | Lanes that bound it |
|---|---|
| Search, any tier | L1i, L2, L3 for its candidates; L7 for entity pages; plus L4 when `maxAgeHours` triggers a live fetch |
| Contents | cached L1c, L2; live L4; entity id L6; render-on-request and listings L3, L6 |
| Answer | as Search `auto` (no L4: Answer has no `maxAgeHours`) |
| Agent, Websets | L1–L4 and L6 through their tools |
| Search Monitors, Websets monitors | L5 + L1i (Websets monitors add L6) |
| Snapshot | none: it reads history |

**Implemented by:** §IV.6 (rows 1–12, 18; the user-fetch identity), §VI.1 and §III.12 (rows 13–15), §VIII.5 (row 19 pages), §VII.5 (view b and c renders).

- **REQ-B1-16 (MUST)** `stage: S0` The D10 [§I.3.7] freshness state machine (rows 1–19) is implemented exactly:
  - endpoint-dependent defaults;
  - strict `0`;
  - stale fallback under `N > 0`, disclosed as `STALE_CONTENT` (on Search in both profiles; on Contents in `extended`);
  - `CONTENT_NOT_CACHED` for `-1` and Snapshot misses.

  *Acceptance:* one test per row, the fetch-failure rows included (supersedes the detail of REQ-A3-06). *(source: `11_B1`; ADR-072 item 2 amends row 17; rows 13–15 at S6 with Snapshot)*
- **REQ-B1-17 (MUST)** `stage: S0` Every date field and parameter documents its clock per D10's table [§I.3.7] (an `x-<P>-clock` annotation). `extended` adds `observedAt`, and `statuses[].source` stays within {cached, crawled} (corrects REQ-A3-07). *Acceptance:* an OpenAPI lint for clock annotations, plus a render-on-request test showing `source` omitted. *(source: `11_B1`; ADR-059)*
- **REQ-B1-18 (MUST)** `stage: S0` Every surface declares the freshness lanes (L1–L5) that bound it, and every lane has a metric owned by K2 (extends REQ-A4-07). *Acceptance:* the lane table appears in spec Part I and the K2 metric catalogue. *(source: `11_B1`; lane ids per registry v2, §III.5, ADR-059; the lane table is the one above)*
  - *Amended by ADR-059 and O4-consistency-3:* "(L1–L5)" reads as the registry v2 ids L1c, L1i and L2–L5; a bare "L1" is not a registry id (§III.5).
  - *Amended by O4-decomposability-16:* the acceptance is a system check: the metric-catalogue lint finds one K2 lane metric per (surface, lane) row of §III.5's per-surface binding.
- **REQ-B1-19 (MUST)** `stage: S0` Live fetches go through the user-fetch identity with region egress. `maxAgeHours: 0` requests coalesce on `(URL, fetch profile)` within 60 s, never across regions or compliance profiles. *Acceptance:* 50 concurrent `0` requests for one URL cause exactly one origin fetch. *(source: `11_B1`)*
  - *Amended by ADR-005 D1:* `maxAgeHours: 0` is a reuse bound: a `0` result has `t_fetch ≥ t_req − 60 s` (INV-39), and a copy fetched within the last 60 s for the same `(url_key, profile)` may be returned to any caller of that profile. Coalescing is a C6 mechanism, not a client promise, and never crosses regions, retention classes or tenant scopes.

### §I.3.8 Lists and pagination

**Contract (`11_B1` D11; CT-046).** Lists use `{data, hasMore, nextCursor}` (`object: "list"` on Agent lists) with each resource's reference default and maximum `limit`; lists we add default to 25, maximum 100. The Batch list honours any `limit` ≥ 1 with no upper bound, as the reference documents (default 100). A page holds min(`limit`, remaining) items (Q-46(b); `76_X14` D3; ADR-080 item 32).
- **Cursors** are opaque base64url strings encoding the sort key, the last id, a filter hash and a list-format version. A cursor sent with different filters, or past its retention window (60 days for Websets events), is `400 INVALID_CURSOR`.
- **Order:** job lists newest first by `(createdAt desc, id desc)`; Webset items oldest first by `(createdAt asc, id asc)`, which makes the items cursor **tailable**; Agent events in `seq` order; webhook attempts descending.
- **Stability (extended):** keyset pagination over an immutable sort key never returns an item twice in a traversal, never skips an item that existed at the start and was not deleted, and shows an inserted item if and only if it sorts after the cursor.
- **Search has no pagination** (exact): `numResults` (1–100) is the page; Search pagination is a non-goal before C3 (SC-042). The version-pinned cursor of the Knowledge Engine is an internal contract (§III.9, §VII.5), not a public Search feature.
- `expand=items` on `GET /v0/websets/{id}` returns the first 100 items.

**Implemented by:** §XI.2 (list envelope), §X.3 (Webset items), §X.4 (job lists and events).

- **REQ-B1-20 (MUST)** `stage: S0` Lists use `{data, hasMore, nextCursor}` with Exa's per-resource limits, opaque keyset cursors bound to their filters (`INVALID_CURSOR`), the documented orders, and the D11 [§I.3.8] stability guarantee. *Acceptance:* a traversal test under concurrent inserts and deletes shows no duplicates and no skipped survivors. *(source: `11_B1`)*
  - *Amended by ADR-080 item 32 (Q-46(b)):* the Batch list's `limit` has no upper bound. *Acceptance (added):* on a team with 1,500 batches, `limit: 1500` returns 1,500 items with `hasMore: false`.
- **REQ-B1-21 (SHOULD)** `stage: S3` The Webset items cursor can be tailed. *Acceptance:* append items, resume from the last cursor, and receive exactly the new items. *(source: `11_B1`)*

### §I.3.9 Warnings and notices

**Two registries with open code sets (`11_B1` D15; CT-048).** `warnings[]` are for the developer ("log them; do not pass them to a model"); `notices[]` are for the model ("pass them with the results"). Entries are `{code, path (JSON Pointer), message, details?}`. Neither changes the status code or the results; both are omitted when empty; at most one entry per code per response, carrying a count in `details`. On Search they appear in both profiles; on `/contents` only in `extended` (the reference response has no slot). Adapters (MCP, tool helpers) never show warnings to the model and always show notices.

| Code | Kind | Fidelity | When |
|---|---|---|---|
| `IGNORED_FIELD` | warning | exact | an accepted field has no effect |
| `RESTRICTIONS_RELAXED` | notice | exact | a query operator (`site:`, a quoted phrase) was relaxed; `details.relaxed[]` |
| `LEGACY_VALUE` · `ALIASED_VALUE` · `DEPRECATED_FIELD` · `CLAMPED_VALUE` | warning | extended | a legacy value aliased · a brand alias used · a deprecated field honoured · a value reduced |
| `STALE_CONTENT` · `CONTENT_UNAVAILABLE` | notice | extended | stale fallback served (row 6) · results omitted for missing content (rows 7, 10, 12) |
| `STALE_CONTENT{scope: entities}` | notice | extended | Search's entity payloads come from a held KE cut older than the L7 p99 (3,600 s); `details{scope: "entities", ke_cut, age_s}`, emitted in both profiles as `INDEX_FROZEN` is, because INV-8 is the correctness reason ADR-076 item 7 asks for, and additive codes appear in `compat` (Q-46(c); ADR-080 item 3; O6-coverage-fidelity-7). When the held cut would fall below `K_floor` or cross a `D` boundary, the payloads are omitted and `PARTIAL_RESULTS` carries `reasons ∋ ke_lag` (REQ-X11-02; ADR-079 items 1–2; `71_X11` D1) |
| `CORPORA_SKIPPED` | warning | extended | a `lite` request skipped the key's `defaultCorpora` (`lite` reads no corpora); `details{tier: "lite", corpora: n}`; a new CT-048 code, emitted in both profiles under Q-46(c) (Q-47(8); ADR-080 items 3 and 16; `77_X16` D3) |
| `PACKAGE_UNKNOWN` | notice | extended | a query names a package the catalogue lacks; `details{name, ecosystem?, catalogue_watermark}`; no package is substituted (REQ-X10-13; ADR-078 item 8; `70_X10` D12) |
| `PARTIAL_RESULTS` | notice | extended | a backend or deep loop hit its deadline or budget; on Search `details.reasons[]` and `details.retryable` in both profiles, numeric `details.coverage` in `extended` only (ADR-038 item 4) |
| `SNAPSHOT_FILTERED` | notice | extended | candidates dropped for lack of a stored version ≤ t; a drop caused by a suppression is never counted or noticed (REQ-B3-30) |
| `SAFETY_UNKNOWN_EXCLUDED` | notice | extended | `moderation: true` excluded results whose safety label is `unknown` (a labelling backlog); `details{count}` counts only those exclusions (REQ-G4-18); emitted on Search in both profiles, as no ADR keeps it `extended`-only (Q-46(c); Q-49; ADR-080 item 3) |
| `INDEX_FROZEN` | notice | extended | a read region serves its last release while FROZEN; `details{since, region}`; on every Search response in both profiles and on Contents in `extended` (ADR-038 item 6) |

**Reading the Fidelity column.** "exact" marks a code the reference defines and "extended" a code the clone adds; neither names a response profile. The profile rule is §I.2's: on Search every code above appears in both profiles unless an ADR keeps it `extended`-only, which today only ADR-078 item 8 does, for `PACKAGE_UNKNOWN` (Q-46(c); ADR-080 item 3); on `/contents`, warnings and notices are `extended`-only (REQ-B1-33). Field-level limits stay as each row states them (for example `PARTIAL_RESULTS`'s numeric `details.coverage`, `extended` only, ADR-038 item 4).

**Invariant (INV-8, fail loud):** every degradation, relaxation, alias or omission that changes what the caller receives is disclosed. Query-class notices (relaxed literals, non-exhaustive enumeration) are specified in §II.4. **Implemented by:** §IX.2 (`PARTIAL_RESULTS` from the request DAG), §IX.1 (relaxation), §XI.2 (adapter rendering).

- **REQ-A3-05 (MUST)** `stage: S0` Responses include `warnings[]` (developer; `IGNORED_FIELD`) and `notices[]` (model; `RESTRICTIONS_RELAXED` with `details.relaxed[]`) whenever a field is ignored or a query operator is relaxed. Neither changes the status code. *Acceptance:* a test with an ignored field (`IGNORED_FIELD`) and a test whose query operators are relaxed (`RESTRICTIONS_RELAXED`) (F6). *(source: `03_A3`)*
- **REQ-A8-08 (MUST)** `stage: S0` Search responses carry `warnings[{code, path (JSON Pointer), message}]` for developers and `notices[{code, path, message}]` for models, with open code sets. Adapters (MCP, tool helpers) never show warnings to the model and always show notices. *Acceptance:* adapter golden tests. *(source: `09_A8`; the adapter half is exercised at S4 with the MCP adapter)*
- **REQ-B1-33 (MUST)** `stage: S0` The warnings and notices registry follows D15 [§I.3.9]: never changes the status; at most one entry per code, with a count; `PARTIAL_RESULTS` on deadlines and budgets; on Contents only in `extended`. *Acceptance:* tests with an ignored field (`IGNORED_FIELD`) and with relaxed query operators (`RESTRICTIONS_RELAXED`), plus one per extended code. *(source: `11_B1`)*
  - *Amended by ADR-038 items 4 and 6:* on Search, `PARTIAL_RESULTS` carries `details.reasons[]` and `details.retryable` in both profiles, and numeric `details.coverage` only in `extended`; CT-048 gains `INDEX_FROZEN` (notice, `extended`, `details{since, region}`), emitted on every Search response in both profiles and on Contents in `extended` while the region state is FROZEN.

### §I.3.10 Streaming (SSE) conventions

**Contract (`11_B1` D5, §4.1, §4.5; `09_A8` F3, F15).** SSE is offered on Search with `outputSchema`, on Answer, and on Agent create and event replay. The **server bounds every stream**: a keep-alive comment at least every 15 s (PROPOSED), and a close on an idle timeout or at the tier deadline, whichever comes first. Server correctness never depends on client timeouts. `x-request-id` is sent in the headers before the first event. A synchronous stream's client disconnect cancels its remaining stages (billing rule (vi), §I.3.3); a durable job's stream closing never affects the job (§I.4). The first event of an Agent create stream is `agent_run.created` carrying the run id, sent before any long-running work, so a client that loses the stream can always resume. Per-surface chunk types are in §I.6.1, §I.6.4 and §I.6.5. **Implemented by:** §IX.2 and §X.1 (synchronous streams), §X.4 (job streams).

- **REQ-A8-03 (MUST)** `stage: S2` Streaming responses (Search synthesis, Answer, Agent SSE) send keep-alive comments within a bounded interval and are closed by the server on an idle or overall deadline. Server correctness never depends on client timeouts. *Acceptance:* a client that never reads still frees server resources by the deadline. *(source: `09_A8`)*
- **REQ-B1-60 (MUST)** `stage: S2` Every SSE stream sends a keep-alive at least every 15 s (PROPOSED), and closes on an idle timeout or at the tier deadline. The first event of an Agent create stream is `agent_run.created`, carrying the run id (09_A8 F3, F15). *Acceptance:* a silent-stream test and a first-event test. *(source: `11_B1`; the Agent half is exercised at S3)*

## §I.4 The canonical job model

**One job record and state machine behind Agent, Websets, Monitors and Batch (`11_B1` D12; CT-047; owned by §X.4).** Each surface maps onto it exactly at the edge.

```
Job { id (typed prefix), kind, tenantId, region, parentId?,
      status (canonical), stopReason?, error?, createdAt, startedAt?, endedAt?,
      budget { maxCostDollars?, maxDurationSeconds?, internal caps },
      usage, costDollars, metadata, idempotencyKey?, externalId?, eventSeq }
```

`tenantCorpusScope?` is the C3 hook (Q-33). Main path `accepted → queued → running → {completed | failed | cancelled}`; `cancelling` (transitional) and `expired` (terminal) are Batch-only; terminal states are absorbing; every transition appends exactly one event with the next `seq`. Long-lived containers are not jobs: Search Monitor `active | paused | disabled`; Websets monitor `enabled | disabled`; Webset `idle | pending | running | paused`, derived from its child jobs.

**Wire mapping (exact, spellings included):**

| Canonical | Agent run | Search Monitor run | Webset search | Websets monitor run | Import | Enrichment | Batch |
|---|---|---|---|---|---|---|---|
| accepted | `queued` | `pending` | `created` | `created` | `pending` | `pending` | `in_progress` |
| queued | `queued` | `pending` | `pending` | `created` | `pending` | `pending` | `in_progress` |
| running | `running` | `running` | `running` | `running` | `processing` | `pending` | `in_progress` |
| completed | `completed` | `completed` | `completed` | `completed` | `completed` | `completed` | `completed` |
| failed | `failed` | `failed` | ends `canceled` with `canceledReason: null` | `failed` | `failed` | — | in `requestCounts.failed` |
| cancelling | — | — | — | — | — | — | `cancelling` |
| cancelled | `cancelled` | `cancelled` | `canceled` | `canceled` | `canceled` | `canceled` | `cancelled` |
| expired | — | — | — | — | — | — | `expired` |

**Operations.** **cancel**: hard stop, children cancelled; Agent keeps no results, a Webset keeps items found so far, Batch drains in flight; accrued usage billed. **stop**: graceful (no new work; returns what it has; ends `completed` with `stopReason: stopped`), Agent `high`, `xhigh`, `ultra` (and `max`) only. **delete**: terminal only (Agent `409 JOB_NOT_TERMINAL`; Batch soft delete; Webset delete cancels then deletes). **pause/unpause**: Search Monitors only.

**Budgets (INV-6).** Admission reserves budget: a fixed-price effort reserves its price; a metered effort reserves `maxCostDollars` (default $5 for `auto`, $20 for `ultra`). Approaching a limit, the runtime starts no new work and returns a typed stop reason (`budget_reached`, `time_limit_reached`, `iteration_limit_reached`, `token_limit_reached`); usage beyond the cap is not billed; Websets searches end `canceled` with `canceledReason: out_of_credits`. `canceledReason` is a required, nullable key: a search that fails service-side, or whose credential is revoked, ends `canceled` with `canceledReason: null`, because a Websets search has no `failed` status; a search-only cancel keeps the working default `webset_canceled` (undetermined) (the reference's `WebsetSearch` schema, S-1037, retrieved 2026-11-30; correcting ADR-043 §3).

**Events.** An append-only log `(jobId, seq, type, data, createdAt)` per job, `seq` strictly increasing; the exposed event `id` derives from `(jobId, seq)`. Agent events are served as JSON pages by `cursor` or as SSE with `Last-Event-ID` replay; at C1 `?follow=true` continues live after replay. Websets `/v0/events` is a team-wide merged view of 19 event types retained 60 days. A client disconnect never cancels a durable job; only an explicit cancel does (ADR-044). Under ZDR, Agent events are not stored and `previousRunId` is refused; Websets are refused (`403 FEATURE_DISABLED`).

**Webhooks (C1; CT-060).** At-least-once; `<P>-Signature: t=<unix>,v1=<hex HMAC-SHA256(secret, t + "." + raw body)>` computed per attempt; the event `id` in the payload and in `<P>-Event-Id` is identical across attempts and is the deduplication key. Retries follow a timeout or non-2xx: PROPOSED timeout 10 s, backoff 1 min, 5 min, 30 min, 2 h, 6 h, 12 h (7 attempts over about 21 h). Attempts are recorded and listable (`/monitors/{id}/webhook-attempts` extended). Redirects are never followed; targets are HTTPS public addresses re-resolved and re-checked at every attempt. Ordering is not guaranteed.

**Schedules.** Search Monitors: single-unit intervals `1h`…`7d` anchored to creation, a run may start up to 30 min late, a scheduled run that finds its predecessor running cancels it, manual `trigger` works when `active` or `paused`. Websets monitors: a five-field cron firing at most daily in an IANA time zone (default `Etc/UTC`). **Other:** a job runs in the region that created it (INV-10, region-bound execution; ADR-074 item 3); a priority hint `x-<P>-priority` ∈ `low | medium | high` is bounded by tenant policy; a run continued with `previousRunId` and no `userIdentifier` inherits it; terminal Agent runs are kept until deleted; under ZDR outputs are kept only for the polling window (PROPOSED 24 h).

**Implemented by:** §X.4 (runtime, events, webhooks, schedules), §X.2 and §X.3 (product mappings), §XI.1 (concurrency).

- **REQ-B1-22 (MUST)** `stage: S3` The canonical job model and state machine (D12 [§I.4]) back every job surface, with the exact wire mapping table, spellings included. *Acceptance:* mapping tests per surface and state. *(source: `11_B1`)*
- **REQ-B1-23 (MUST)** `stage: S3` Cancel, stop, delete and pause follow D12's [§I.4] operations table. *Acceptance:* a lifecycle suite per surface. *(source: `11_B1`)*
- **REQ-B1-24 (MUST)** `stage: S3` Budgets are reserved at admission, approaching a limit produces a typed stop reason, and nothing beyond the cap is billed. *Acceptance:* one budget-exhaustion test per stop reason. *(source: `11_B1`)*
- **REQ-B1-25 (MUST)** `stage: S3` Each job keeps an append-only, gap-free event log. Agent SSE supports create and `Last-Event-ID` replay, a client disconnect never cancels a job, and under ZDR events are not stored. *Acceptance:* disconnect, then resume, with no lost and no duplicated event ids. *(source: `11_B1`; ADR-044)*
- **REQ-B1-26 (MUST, C1)** `stage: S4` Webhooks meet the D12 [§I.4] delivery policy:
  - at-least-once delivery;
  - a signature per attempt;
  - a stable event id and `<P>-Event-Id`;
  - the published backoff schedule;
  - attempts that can be listed;
  - no redirects;
  - an SSRF re-check at every attempt.

  *Acceptance:* a receiver fixture that fails k times ends with one logical event after deduplication, and a signature-verification fixture. *(source: `11_B1`)*
- **REQ-B1-27 (MUST, C1)** `stage: S4` Schedules follow D12 [§I.4]: intervals of at least 1 h anchored to creation with at most 30 min of slack, or a cron that fires at most daily in a time zone; runs are single-flight, and a new run cancels its predecessor. *Acceptance:* overlap and slack tests. *(source: `11_B1`)*

## §I.5 The entity payload and entity identity

**Payload (`11_B1` D13; CT-039).** `entities[]` is a union discriminated on `type`, entries `{id, type, version, properties}`:
- `id` is the **canonical entity-page URL** `{entityHost}/<ns>/<opaque id>`, where `<ns>` is the public namespace of the primary type at minting and never changes; a type correction is a revision, not a new id (ADR-028 item (h)). Minting is §VII.3's (ADR-022).
- `version` is the **per-type schema version** (integer ≥ 1), not an entity revision. In `compat` any property change bumps it (the reference `properties` objects are closed); in `extended` added properties may appear without a bump. During a 90-day window the old version stays default and the new one is opted into with `<P>-Beta: entity-<type>-v<N>`.
- On an entity-backed result, `url` is the source document and `id` equals `entities[0].id`, the entity page. Entity links are joined onto ordinary documents **at read time** on both `/search` and `/contents` (the read-time join, §IX.5).
- Disputed single-valued fields render per ADR-029 item 3: in `compat` a leaning dispute shows the leading value and a non-leaning one is omitted; `extended` adds `disputes[{path, values[{value, confidence, citations}]}]`.

**Identity rules (INV-9).** Never reused; stable across releases, re-indexing and model changes. A merged-away id **resolves to the survivor**: `/contents` returns the survivor's page, `results[].id` and `entities[0].id` show the survivor, `statuses[].id` echoes the request, and `extended` adds `resolvedFrom`. On a split the original id stays with the primary cluster and new ids are minted; an undone resolution makes the old id live again.

| `type` | Fidelity | Tier |
|---|---|---|
| `company`, `person`, `publication` | exact | C0 |
| `place` (Places listings, view c) | extended | C1 |
| generic extensible `custom` schema (Q-13) · flight-style live entities (view b) | extended | C2 |
| `product` | extended | C3 |

Websets entity types stay exact (`company`, `person`, `article`, `research_paper`, `custom`) and map internally to `company`, `person`, a web document, `publication` and a generic schema. **Implemented by:** §VII.3 (minting, merges, splits), §VII.5 and §VIII.5 (entity pages, the renderer CT-378), §IX.5 (the join).

- **REQ-A3-08 (MUST)** `stage: S1` Entity-backed results carry `entities[{id, type, version, properties}]`, where `id` is the canonical entity-page URL, which is also re-fetchable via `/contents`. The entity union documents every type the clone returns (company, person, publication, place, …). *Acceptance:* round-trip test: search → `entities[].id` → `/contents` returns that entity (F18, F20, F21). *(source: `03_A3`)*
- **REQ-B1-28 (MUST)** `stage: S1` The entity payload and identity follow D13 [§I.5]:
  - our namespace;
  - ids never reused;
  - a merged-away id resolves to the survivor;
  - the split rule;
  - `version` as the per-type schema version;
  - in `compat`, any property change bumps `version`.

  *Acceptance:* a round trip from search to `entities[].id` to `/contents`, a merge test, and a schema lint (extends REQ-A3-08). *(source: `11_B1`; ADR-022)*
  - *Amended by ADR-028 item (h):* ids are `{entityHost}/<ns>/<opaque>`, and `<ns>` is the public namespace of the primary type at minting; `<ns>` never changes, and a type correction is a revision, not a new id.
- **REQ-B1-29 (MUST)** `stage: S1` The OpenAPI entity union documents every type the clone emits (`place` from C1), and the Websets entity-type mapping is documented. *Acceptance:* a response lint finds no undocumented `type`. *(source: `11_B1`)*

## §I.6 Surface contracts

Each sub-section gives the contract (request, response, statuses, events, limits) and its deltas from §I.3. Latency figures are server-side targets owned by §II.6; tiers are §I.8.

### §I.6.1 Search

**`POST /search`** (CT-027; stream CT-028). A tier is a **capability profile** plus a **compute profile** over one served set.

| `type` | Accepted parameters | Compute profile | Live fetch | `outputSchema` | Server deadline | Rate class |
|---|---|---|---|---|---|---|
| `lite` | **closed allow-list:** `query`, `objective`, `userIdentifier`, `metadata`, `category`, `numResults`, `contents.text`, `contents.highlights`, `contents.snapshotAsOf`, `userLocation`, `includeDomains`, `excludeDomains`, `startPublishedDate`, `endPublishedDate`, `moderation`, `compliance`; `corpora` and `includePublic` are not on it in either profile, and the key's `defaultCorpora` are skipped with `CORPORA_SKIPPED` (Q-47(8); ADR-080 item 16; §I.6.16); anything else is `400 INVALID_REQUEST_BODY` naming it; `null` is unset, `false` and `[]` are set | cache-only hybrid retrieval, light rerank | never | no | 1 s | search |
| `auto` (default) | the full set | hybrid retrieval, fusion, rerank, hydration | when `maxAgeHours` set | yes | 5 s (+`T` with live fetch) | search |
| `deep-lite` · `deep` | full plus `additionalQueries` (1–10), `systemPrompt` | bounded synchronous agentic loop, small · larger budget | as `auto` | yes | 15 s · 60 s | search-deep |
| `instant`, `fast` (legacy → `lite`) | **the full set** | `lite` compute; live fetch and synthesis run as on `auto` | as `auto` | yes | 5 s | search |
| `deep-reasoning` (legacy → `deep`) | as `deep` | `deep` with a stronger model | as `auto` | yes | 90 s | search-deep |
| `neural`, `keyword`, `hybrid` (SDK-only → `lite`, priced as `instant`; ADR-038 item 5 as amended by ADR-076 item 4) | **the full set** | `lite` compute; live fetch and synthesis run as on `auto` | as `auto` | yes | 5 s | search |
| any other value | `400 INVALID_REQUEST_BODY` naming the value (the enum is open for responses, not inputs) | — | — | — | — | — |

At the deadline, a request with at least one result returns 200 with `PARTIAL_RESULTS`; otherwise `504 DEADLINE_EXCEEDED`. Deep loops run under internal budgets (maximum searches, tokens, deadline), which are configuration; `numResults` does not bound the number of searches.

**Request semantics** (exact unless noted): `query` required; `numResults` default 10, range 1–100 (more than 100 is C2, plan-gated with `NUM_RESULTS_EXCEEDED`; more than 100 with highlights is `INVALID_NUM_RESULTS`); `includeDomains`/`excludeDomains` ≤ 1,200 entries each, an entry being a hostname, hostname plus path prefix, or `*.` wildcard, as **hard filters**; published-date filters on the publication clock; `userLocation` a country code or `{country, latitude, longitude}`, coordinates used only for near-me intent; `moderation` default false (filtering C1; the refusal hook `403 PROHIBITED_CONTENT` C0); `objective` ≤ 4,096 characters, a second text channel into ranking and synthesis; `systemPrompt` guides synthesis and deep loops only; `flags` experimental, allow-listed per tenant, unknown flags `IGNORED_FIELD`; by default results are limited to the query's detected language **when** the query class is not language-neutral, the language-ID confidence is ≥ τ_lang (0.9, PROPOSED) and the query has ≥ 3 alphabetic tokens, and documents tagged `und` or `zxx` pass (compatible; ADR-038 item 2; REQ-H1-09; the reference's changelog documents query-language detection, S-051, entry of 2025-11-05).

**Category routing** (`category` is first-class; each declares its filter matrix; an unsupported filter is a 400 explaining the index's limit):

| `category` | Backing (view shape, §III.8) | Published-date filters | `excludeDomains` | Text filters | `entities[]` | Tier |
|---|---|---|---|---|---|---|
| `company` | dedicated entity index (d) + entity pages (a) | 400 | allowed | `IGNORED_FIELD` | `company` | C0 |
| `people` | dedicated entity index (d) + entity pages (a) | 400 | 400 | `IGNORED_FIELD` | `person` | C0 |
| `publication` | dedicated publication index fused with web (d) | allowed | allowed | allowed | `publication` | C0 |
| `news`; other strings | news slice of the web index; a ranking hint | allowed | allowed | allowed | as matched | C0 |
| `personal site`, `financial report` | web-index slices | allowed | allowed | allowed | — | C1 |
| `tweet` | removed: 400 | — | — | — | — | C0 |
| none | every index, fused; geo intent adds a Places listing (C1) | allowed | allowed | allowed | entity-backed results | C0 |

**Response** (`compat`, exact):

```
{ requestId,
  results[{ title, url, id, publishedDate, author, image, favicon,
            text?, highlights?, summary?, subpages?, entities?, extras? }],
  costDollars, searchTime, warnings?, notices?, resolvedSearchType: "", output? }
```

`auto` returns no `score`; contents are absent unless requested (the wire default); `extended` adds `results[].observedAt`, `contentOrigin`, `resolvedFrom`; headers carry `x-request-id`, `x-<P>-release`, the queue and region headers.

**Synthesis** (`outputSchema`, `stream`). Schema: a root `text` or `object`, at most 10 properties in total (nested and array-item properties included), at most 2 levels, every array defines `items`; checked before retrieval, a violation is `400 INVALID_JSON_SCHEMA`; not on `lite`. Response `output{content, grounding[{field, citations[], confidence ∈ low|medium|high}]}`; a field the evidence does not support is `null`. SSE only with `outputSchema`: chunks `text-delta`, `grounding`, `results` (carrying warnings and notices), `stream-reset` (at most one per stream, PROPOSED; the client discards accumulated text and grounding), `done` (with `output`, `searchTime`, `costDollars`) and `error`, followed by `data: [DONE]`; chunks also carry `choices[]`. A validation error before streaming is an ordinary JSON error. Non-streaming synthesis that fails twice is `500 SYNTHESIS_FAILED`, unbilled. **One synthesis engine** serves Search, Answer and Monitors.

**Errors:** `400 INVALID_REQUEST_BODY` (field named) or `INVALID_REQUEST` (conflicting options), `INVALID_NUM_RESULTS`, `NUM_RESULTS_EXCEEDED`, `INVALID_JSON_SCHEMA`, 401, 402, 403 (`FEATURE_DISABLED`, `PROHIBITED_CONTENT`, `TEAM_BLOCKED`), 429, 500, 503, 504. **Degradations:** a backend or shard misses its deadline → fused without it, `PARTIAL_RESULTS`; the content store misses a finalist → omitted with `CONTENT_UNAVAILABLE`; the reranker fails → fused order with `PARTIAL_RESULTS` (503 only if retrieval itself failed). Idempotency: a pure read. Freshness: §I.3.7 rows 3–8, 11–15. Pagination: none.

**Tenant corpora (C3).** `corpora[]` (≤ 10) and `includePublic` (default `true`) are `extended` request fields; the key's `defaultCorpora` applies in both profiles (Q-46(h)), on every tier except `lite`, which skips them with `CORPORA_SKIPPED` and refuses an explicit `corpora` (Q-47(8); ADR-080 item 16). Private documents are fused with public results and serialised as ordinary results (§I.6.16; ADR-077).

**Implemented by:** §IX.1 (classification, routing, aliases; the query taxonomy is §II.4), §IX.2 (runtime, deadlines, cache), §IX.3 and §IX.4 (generation, fusion, rerank), §IX.5 (hydration, highlights, synthesis inputs), §X.1 (the shared synthesis engine), §VIII.1–§VIII.5 (indexes), §VII.5 (entity paths).

- **REQ-A3-03 (MUST)** `stage: S0` `/search` implements F7's parameter set with Exa's names, defaults and limits (`numResults` 1–100, default 10, no pagination; domain matcher = host | host+path-prefix | `*.`wildcard; ≤ 1,200 entries). *Acceptance:* schema-diff test against Exa's `SearchRequest` shows only the documented deltas. *(source: `03_A3`)*
- **REQ-A3-04 (MUST)** `stage: S0` Search types `lite`, `auto`, `deep-lite` and `deep` exist. `lite` enforces a closed parameter allow-list (400 naming each unsupported field; `null` = unset) and is cache-only. Legacy names alias to their replacements with a warning. *Acceptance:* a table-driven test over the allow-list (F8, F9). *(source: `03_A3`; `deep-lite` and `deep` arrive at S2, SC-002)*
  - *Amended by ADR-080 item 16 (Q-47(8)):* `corpora` and `includePublic` are not on `lite`'s allow-list in either profile. *Acceptance (added, S7):* `corpora` or `includePublic` on `lite` is `400 INVALID_REQUEST_BODY` naming the field in both profiles.
- **REQ-A3-09 (MUST)** `stage: S1` Category routing declares a per-index filter-capability matrix and rejects unsupported filters with a 400 explaining the index's limits. *Acceptance:* matrix in B1 plus a test of an unsupported filter on a category index (F10). *(source: `03_A3`; the dedicated entity indexes are SC-006)*
- **REQ-A3-10 (MUST)** `stage: S2` Search `outputSchema` synthesis returns `output.content` and per-field `grounding[{field, citations, confidence}]`. Streaming uses typed SSE chunks including `stream-reset` and a terminal `done` with cost. *Acceptance:* a stream-conformance test, including the reset handling (F12). *(source: `03_A3`)*
- **REQ-A8-06 (MUST)** `stage: S0` The clone accepts the legacy search types (`instant`, `fast`, `neural`, `keyword`, `hybrid`, `deep-reasoning`) as aliases mapped to current tiers, with an alias warning. Its SDKs treat every server enum as open. *Acceptance:* alias table plus tests that unknown enum values round-trip. *(source: `09_A8`; the SDK half is exercised at S4)*
- **REQ-B1-34 (MUST)** `stage: S0` The §4.1 [§I.6.1] tier table is implemented: capability and compute profiles, legacy types with the full parameter set, and a 400 for an unknown `type`. *Acceptance:* table-driven allow-list tests (extends REQ-A3-04). *(source: `11_B1`)*
  - *Amended by O6-consistency-separation-3 (`69_X9` §1.3 contract table: Search "every tier"; REQ-X9-02):* `lite`'s allow-list includes `corpora` and `includePublic` in `extended` (C3); the table test gains a row at S7: an explicit `corpora` on `lite` in `extended` is accepted, and in `compat` it is `400 INVALID_REQUEST_BODY` naming the field, as any `extended`-only field is. *Superseded by the next sub-bullet.*
  - *Amended by ADR-080 item 16 (Q-47(8); reverses O6-consistency-separation-3):* `lite`'s closed allow-list does not carry `corpora` or `includePublic`; either one on `lite` is `400 INVALID_REQUEST_BODY` naming the field, in both profiles. The key's `defaultCorpora` are skipped on `lite`, and the response carries `CORPORA_SKIPPED` (`details{tier: "lite", corpora: n}`). `lite` reserves no corpus rerank slots. *Acceptance (S7):* the table test's `lite` rows: explicit `corpora` → 400 in both profiles; a key with `defaultCorpora` on `lite` → public results only, with one `CORPORA_SKIPPED`.
- **REQ-B1-35 (MUST)** `stage: S0` Each tier has a server-side deadline. At the deadline, a request with at least one result returns partial results with `PARTIAL_RESULTS`, otherwise `504 DEADLINE_EXCEEDED`. The §4 [§I.6] latency targets are carried into the B2 worksheet with a measured-at column (extends REQ-A4-10). *Acceptance:* deadline-injection tests, and the B2 rows. *(source: `11_B1`; the worksheet rows are `H:slo_*`, §II.6)*
- **REQ-B1-36 (MUST)** `stage: S1` The category capability matrix in §4.1 [§I.6.1] is implemented, and unsupported filters are 400s that explain the index's limit (extends REQ-A3-09). *Acceptance:* matrix tests, one per category index and unsupported filter. *(source: `11_B1`)*
- **REQ-B1-37 (MUST)** `stage: S2` The synthesis contract holds:
  - schema limits checked before retrieval;
  - per-field grounding, with `null` for unsupported fields;
  - SSE chunk types, at most one reset, and `[DONE]` after `error`;
  - an unbilled `500 SYNTHESIS_FAILED` when synthesis fails without streaming;
  - one engine shared by Search, Answer and Monitors.

  *Acceptance:* a stream-conformance suite with reset and error cases (extends REQ-A3-10). *(source: `11_B1`)*
- **REQ-B1-38 (MUST)** `stage: S2` Deep loops run under internal budgets of searches, tokens and deadline, inside the tier's hard deadline, and return `PARTIAL_RESULTS` when a budget is exhausted. *Acceptance:* a budget-injection test. *(source: `11_B1`)*
- **REQ-X2-84 (MUST)** `stage: S0` Search's head-copy replacement follows ADR-072 D1. *Acceptance:* in a fixture with `maxAgeHours: 1`, a 3-hour-old indexed copy and a head crawled 10 minutes ago, the result is served from the head with `source: cached`, `observedAt` = the head's `t_seen`, and identical ranking. In the read-region variant, where the head exists only in the home region, C6 fetches live. *(source: `59_X2`; ADR-072 item 1)* *Amended by ADR-074.*

### §I.6.2 Contents

**`POST /contents`** (CT-029), also inline as `contents` on Search. **Request** (exact): `urls` or `ids`, 1–100 entries of at most 2,048 characters, never both (`400 INVALID_REQUEST`); a Search `id` may be passed as a URL.
- `text`: `true` or `{maxCharacters (≤ 5,000,000; ≤ 1,000,000 inline on Search), includeHtmlTags (default false = Markdown), linkStyle (full | citation), verbosity (compact default | standard | full), includeSections, excludeSections}`; the section filters take {header, navigation, banner, body, sidebar, footer, metadata} and are best-effort. `verbosity` scopes surrounding page context only: collapsed UI (tabs, accordions, `<details>`) is included at every verbosity, and non-revealable hidden text stays excluded everywhere (INV-125; the reference documents `verbosity` as scoping surrounding page context, S-048; correcting ADR-037 item 7). Customer-supplied selectors are not offered at C0 or C1 (ADR-037 item 8).
- `highlights`: `true` or `{query, maxCharacters (≤ 1,000,000 per URL), verbosity (beta), dynamic (beta, C1)}`. Passages are selected by score and emitted in document order as **one** string per result, joined by `"\n\n...\n\n"`; `extended` may return separate scored excerpts (ruled by Q-44(e); ADR-076 item 3); `summary`: `{query, schema, maxTokens (deprecated)}`, returned as a JSON string; `extras`: links, imageLinks, richImageLinks, richLinks, codeBlocks (0–1,000 each).
- Freshness: `maxAgeHours`, `livecrawlTimeout`, `snapshotAsOf`, deprecated `livecrawl` and `crawledBeforeDate` (§I.3.7). Subpages: `subpages` 0–100 (`SUBPAGES_LIMIT_EXCEEDED`), `subpageTarget`. Also `compliance`, `userIdentifier`.

**Response** (exact):

```
{ requestId, results[], statuses[{id, status: success|error, source?: cached|crawled,
  error?{tag, httpStatusCode}}], costDollars, searchTime }
```

`statuses[].id` echoes the requested id; a request with failed URLs still returns 200; no streaming. `extended` adds `warnings[]`/`notices[]` and `results[].observedAt`, `contentOrigin` (`index_cache | live_fetch | render | entity_revision | snapshot`, open) and `resolvedFrom`. **Per-URL tags:** `CRAWL_NOT_FOUND`, `CRAWL_HTTP_{n}`, `CRAWL_TIMEOUT`, `CRAWL_LIVECRAWL_TIMEOUT`, `SOURCE_NOT_AVAILABLE`, `UNSUPPORTED_URL`, `CRAWL_UNKNOWN_ERROR`, `CONTENT_NOT_CACHED`, `ENTITY_NOT_FOUND` (an id that never existed; merged ids resolve). `httpStatusCode` describes the target page, never our response.

**Safety of user-supplied URLs** (contract; mechanism in §IV.6 and §XII.3): a scheme other than `http`/`https` is `UNSUPPORTED_URL`; targets resolving to loopback, private, link-local or cloud-metadata ranges are `SOURCE_NOT_AVAILABLE`, checked before connecting and after every redirect hop; at most 5 hops (PROPOSED); subpage expansion is a bounded crawl on the user-fetch identity, on the start URL's registrable domain unless `subpageTarget` names other paths (PROPOSED), drawing on shared per-host politeness accounting.

**Highlights** are per-request, query-dependent inference over the stored copy, never precomputed per document; bare `true` is relevance-sized (length varies by result); `maxCharacters` is a per-URL budget; `dynamic` shares one budget across the result set and is incompatible with `maxCharacters` (C1, `<P>-Beta`; ADR-037 item 4). **Cost:** each content type on `/contents` is a page unit; failed URLs unbilled. **Implemented by:** §IV.6 (live fetch), §V.1 (extraction), §IX.5 (highlights, summaries), §VI.1 (store and history), §XII.3 (SSRF policy).

**Private documents (C3).** A private result `id` (§I.6.16) is accepted in `ids` and returns the tenant's current indexed text, highlights and summary. There is no live fetch, because the tenant's latest push is the current version; an unknown or another team's id gets the same per-item status as an unknown URL (`69_X9` §1.1).

- **REQ-A3-06 (MUST)** `stage: S0` The `/contents` freshness state machine is specified exactly:
  - omitted: cache, else live;
  - `-1`: cache-only;
  - `0`: fetched ≤ 60 s ago, coalesced;
  - `N` ≤ 720: cache if age ≤ N h, else live with stale fallback;
  - `livecrawlTimeout` ≤ 90 s;
  - `/search` default: cache-only.

  *Acceptance:* a state-transition table in B1 plus tests for each cell, including the fetch-failure cells (F15). *(source: `03_A3`; detail superseded by REQ-B1-16, §I.3.7)*
- **REQ-A3-07 (MUST)** `stage: S0` `/contents` returns a per-URL `statuses[]` entry with `status`, `source` (cached|crawled|rendered — the last is an *extension* for render-on-request pages) and `error{tag, httpStatusCode}`. The request succeeds when individual URLs fail, and failed URLs are not billed. *Acceptance:* a mixed-batch test (F14). *(source: `03_A3`; corrected by REQ-B1-17: `source` stays within {cached, crawled}, and render-on-request pages omit it)*
- **REQ-B1-39 (MUST)** `stage: S0` The Contents request and response are exact: `urls` xor `ids`, at most 100; per-URL statuses; the request never fails because one URL failed; no streaming. *Acceptance:* a mixed-batch test (a listing, an entity page, a PDF and an unreachable URL in one request). *(source: `11_B1`)*
- **REQ-B1-40 (MUST)** `stage: S0` User-supplied URLs pass the §4.2 [§I.6.2] SSRF guard: scheme check, private, link-local and metadata ranges refused, every redirect hop re-checked, a hop cap. *Acceptance:* an SSRF corpus covering loopback, the 169.254.169.254 metadata address, DNS rebinding and redirect chains. *(source: `11_B1`)*
- **REQ-B1-41 (MUST)** `stage: S0` Highlights are per-request, query-dependent inference with a per-URL budget. Dynamic Highlights (a budget shared across results) is C1 behind a beta token (extends REQ-A4-02). *Acceptance:* the budget is respected, and lengths vary with relevance under `true`. *(source: `11_B1`; ADR-037)*
- **REQ-X2-85 (MUST)** `stage: S7` Under the HIPAA-like profile, an omitted `maxAgeHours` on `/contents` is cache-only. *Acceptance:* REQ-C6-02's HIPAA omitted-miss test returns `CONTENT_NOT_CACHED`, and no egress fetch is recorded. *(source: `59_X2`; ADR-072 item 2; the HIPAA-like profile is C3, SC-032)*

### §I.6.3 Find Similar (deprecated-compatible)

**`POST /findSimilar`** (CT-030; C1; compatible, deprecated). Request: `url` (minimum length 3), `numResults`, the domain and published-date filters, `category`, `excludeSourceDomain`, `contents`, and the deprecated text filters and crawl dates. Response: Search-shaped results **with `score`**, plus `Deprecation: true`. `excludeSourceDomain` matches the **hostname**, not the registrable domain (a design choice; the reference documents "same domain", CL-851). In `compat` the source's own `doc_key` is never returned, and its copies on other hosts are ordinary results that may rank first (a design choice under Q-46(b); ADR-035 item 7 as amended by ADR-080 item 31). `extended` also excludes the source's near-duplicate cluster. Mechanism contract: kNN over the **stored** document vector of the source URL, with no query encoder; a source URL not in the store is fetched live through the user-fetch identity and embedded first (PROPOSED). `score` is the calibrated similarity and is comparable within one response and across responses that share a model set, never across model sets (ADR-018 item 3). Ranking-stable; priced as a `lite` request. **Implemented by:** §IX.3 (H3 owns CT-030), §VIII.3 (stored vectors).

- **REQ-A3-20 (MAY)** `stage: S4` Find Similar is offered as a deprecated-compatible endpoint over the stored document vector (hostname-level `excludeSourceDomain`, `score` returned) if B1 keeps it. *Acceptance:* a parity test against the documented Find Similar shape (F22). *(source: `03_A3`; B1 keeps it at C1)*
- **REQ-B1-42 (MAY, C1)** `stage: S4` Find Similar is served as in §4.3 [§I.6.3], with `score`, hostname-level `excludeSourceDomain` and a `Deprecation` header (adopts REQ-A3-20). *Acceptance:* a parity test against the documented Find Similar shape. *(source: `11_B1`)*
  - *Amended by ADR-018 item 3:* `score` is comparable within one response and across responses that share a model set; it is not comparable across model sets, and the read-set token exposes `model_set_id`.

### §I.6.4 Answer

**`POST /answer`** plus SSE (CT-031; C0; compatible). Request: `query` (required), `stream` and `text` (default false), `model` ∈ {`standard` (default), `pro`, `research`, `fast`} with the reference names as aliases, `systemPrompt`, `userLocation`, `outputSchema` (JSON Schema draft-07; the reference documents no property or depth limit (S-049), so at least 31 properties and at least 6 levels are accepted, and size is bounded by an estimated structured-output token budget checked before any model call: over budget is a typed `400 INVALID_JSON_SCHEMA` naming the budget, a declared divergence; a structured answer is a schema-valid object or a typed error, never a string or truncated JSON; INV-204; REQ-X8-3, correcting ADR-047 item 3), `userIdentifier`. Response: `{requestId, answer: string | object, citations[{title, url, publishedDate, author, id, image, favicon, text?}], costDollars}`. SSE chunks: `text-delta`, `citations`, `cost`, `error`.

Semantics: a thin synchronous orchestration of Search, hydration, the shared synthesis engine and citations. Every synthesis statement in `answer` is supported by at least one citation; a synthesis statement without a supported verdict is never delivered (re-cited, repaired once, or dropped; fields nulled) in both profiles (ADR-047 item 2). When evidence is insufficient the answer says so and returns what it found, never fabricating; with `outputSchema`, unsupported fields are `null`. `compat` text carries inline `[n]` markers, each resolving to `citations[n-1]`; `citations[]` lists the cited sources in first-citation order, then the uncited sources supplied to synthesis (REQ-X8-2; the Answer reference documents no marker format, S-049, so this is a design choice under Q-46(b), ADR-080 item 29; correcting ADR-047 item 3). Billing: a delivered 200 bills `answer.request{model}`, and so does an empty-gate template, because the reference's pricing page lists one Answer price with no exemption (S-052; `72_X12` F4; ADR-047 item 1 as amended by ADR-080 item 28); the empty gate makes no LLM call, so the saving is COGS, not price. In `compat`, an empty-gate answer's `citations[]` lists the results its Search returned, none cited, and `answer` carries no markers. Rule (vii) stays Search-only. With tenant corpora (C3), retrieval and citations cover the selected corpora and the web, a private citation carries the private `url` and `id`, and generation over corpus content runs only on ZDR-eligible deployments (§I.6.16; REQ-X9-18). No determinism guarantee; freshness as Search `auto`; per-alias latency targets in §II.6. `/chat/completions` is a C3 façade (§I.6.14). **Implemented by:** §X.1.

- **REQ-B1-43 (MUST)** `stage: S2` The Answer contract in §4.4 [§I.6.4] holds, with the explicit behaviour when evidence is insufficient: no fabrication, unsupported schema fields are `null`, and every claim is cited. *Acceptance:* a no-evidence fixture, plus I1's citation-coverage evaluation. *(source: `11_B1`; ADR-047)*

### §I.6.5 Agent (research runs)

**`/agent/runs`** (CT-032; C0; compatible: exact names, enums and operations).

| Operation | Contract |
|---|---|
| `POST /agent/runs` | the run object (200), or with `Accept: text/event-stream` an SSE stream whose first event `agent_run.created` carries the run id |
| `GET /agent/runs` · `GET /agent/runs/{id}` | list newest first (20/100, cursor = last run id) · fetch one |
| `POST …/{id}/cancel` · `POST …/{id}/stop` | hard stop, no results · graceful stop keeping results (`high`, `xhigh`, `ultra`, `max`; else `400 INVALID_REQUEST`); both return a terminal run unchanged |
| `DELETE …/{id}` | terminal runs only, else `409 JOB_NOT_TERMINAL` (extended) |
| `GET …/{id}/events` | JSON by `cursor`, or SSE replay with `Last-Event-ID`; `?follow=true` at C1 |

**Request:** `query` (required), `systemPrompt`; `effort` ∈ {`minimal`, `low`, `medium`, `high`, `xhigh`, `auto` (default), `ultra`}, plus `max` at C2 behind its dated beta token (ADR-047 item 8); `input{data[], exclusion[]}`; `outputSchema` (draft-07, 2019-09 or 2020-12; invalid → `INVALID_OUTPUT_SCHEMA`); `previousRunId` (a completed run of the same team, else `PREVIOUS_RUN_NOT_FOUND` / `PREVIOUS_RUN_NOT_COMPLETED`; refused under ZDR); `metadata`; `dataSources` (≤ 5; C2 Connect); `budget{maxCostDollars ($1–100), maxDurationSeconds (300–10,800; `ultra` only)}`; `userIdentifier`; the `Idempotency-Key` header. Unknown fields are a 400 naming them.

**Run object** (exact): `{id: "agent_run_…", object: "agent_run", status, stopReason, createdAt, completedAt, request, error{type, code, message}?, output{text, structured, grounding[{field, citations, confidence?}]}, usage{agentComputeUnits, searches, emails, phoneNumbers, dataSources?}, costDollars{total, agentCompute, search, emails, phoneNumbers, dataSources?}}`. **Stop reasons** (open enum): `schema_satisfied`, `budget_reached`, `time_limit_reached`, `iteration_limit_reached`, `token_limit_reached`, `stopped`, `error`, `cancelled`; all but the last two mean the run completed with what it found. Events: `agent_run.created`, `started`, `completed`, `failed`, `cancelled`, plus progress and tool events with a `callId`; open.

**Efforts as contracts.** Each fixed effort is a fixed-price contract enforced by hard internal caps on steps, tokens and wall clock (owned by §X.2, §X.4); hitting a cap returns `iteration_limit_reached` or `token_limit_reached` with partial output, never an overrun. `auto` and `ultra` are metered (default caps $5 and $20; over the cap, billed the cap with quantities scaled). For fixed efforts `maxCostDollars` caps only contact enrichment. Concurrency 50 active runs per team; a start costs 2 QPS tokens; polling exempt.

**Connect (C2; CT-056).** `dataSources: [{provider}]` enables a provider's tools: provider id, tool schemas, per-call cost, ZDR eligibility; a call that finds no match is free; a ZDR team attaching an ineligible provider gets a 400 naming it. Contact enrichment arrives only through Connect (ADR-047 item 5). **Implemented by:** §X.2 (the agent), §X.4 (runtime, budgets, events).

**Tenant corpora (C3).** `corpora` is fixed at run creation and persisted with the run, and every search tool call binds its corpus versions per call (INV-11 per tool call). Stored outputs are encrypted, and citations to deleted private documents are redacted at read (§I.6.16; `69_X9` D7).

- **REQ-A3-11 (MUST)** `stage: S3` The Agent run contract implements:
  - the seven `effort` values;
  - `budget{maxCostDollars, maxDurationSeconds}` with proportional billing at the cap;
  - the open `stopReason` enum with Exa's eight values;
  - graceful `stop` distinct from `cancel`;
  - `previousRunId`;
  - SSE create and stored-event replay with `Last-Event-ID`;
  - a concurrency limit enforced separately from QPS.

  *Acceptance:* a lifecycle test suite covering every terminal state (F24). *(source: `03_A3`)*
- **REQ-B1-44 (MUST)** `stage: S3` The Agent contract in §4.5 [§I.6.5] holds: operations, request limits, the run object, stop reasons, events, and fixed efforts as fixed-price contracts with internal caps (extends REQ-A3-11). *Acceptance:* a lifecycle suite that reaches every terminal state and stop reason. *(source: `11_B1`; ADR-047 item 8)*
- **REQ-B1-45 (SHOULD, C2)** `stage: S6` Connect's tool-registry contract: provider id, tool schemas, per-call cost, ZDR eligibility, at most 5 providers per run, and free calls when nothing matches. *Acceptance:* a demo provider passes the registry conformance test. *(source: `11_B1`)*

### §I.6.6 Websets

**`/v0/websets`** (CT-033; imports CT-034; events and webhooks CT-035). **Operations** (exact): create (201; 409 on a duplicate `externalId`), list (25/100), get by `id` or `externalId` (`expand=items` returns the first 100), update (title, metadata), delete, cancel (stops all operations; the webset becomes `idle`), searches (create, get, cancel), enrichments (create, get, update, delete, cancel), items (list 20/100 with a `sourceId` filter, get, delete), preview (422 when the query cannot be decomposed), `GET /v0/teams/me`.

- **Create:** `{title?, search?, import[]?, enrichments[]?, exclude[]?, externalId? (≤ 300), metadata?}`; processing starts automatically; `Idempotency-Key` also accepted.
- **Search:** `{query (1–5,000), count (≥ 1; a target, not a guarantee), entity?, criteria[1–5]{description ≤ 1,000}?, maxPeoplePerCompany? (soft cap), exclude[], scope[], recall?, behavior: override (default) | append, metadata}`. Omitted `entity` and `criteria` are detected or generated from the query; a new search on an existing webset by default re-evaluates the previous results against the new criteria. `progress{found, analyzed, completion 0–100, timeLeft}`, `recall{expected, reasoning}`, `canceledReason ∈ webset_deleted | webset_canceled | out_of_credits`, required and nullable (§I.4).
- **Item:** `{id, object: "webset_item", source: search | import, sourceId, sourceEntityId?, scopeId?, websetId, properties, evaluations[{criterion, reasoning, satisfied: yes | no | unclear, references[]}], enrichments[{status, format, result[], reasoning, references[], enrichmentId}], createdAt, updatedAt}`. **Only a candidate that is `yes` on every criterion becomes an item**; `unclear` is not `no` and is kept for re-verification. `extended` adds `entityId` and an item `provenance` summary.
- **Enrichment:** `{description (1–5,000), format: text | date | number | options | email | phone | url, options[1–150], metadata}`; deleting one cancels its work and removes its results; a cancelled enrichment cannot resume.
- **Imports (C1):** CSV ≤ 50 MB with an `identifier` column, uploaded to an `uploadUrl` valid 1 h; status `pending | processing | completed | failed | canceled`; `failedReason ∈ invalid_format | invalid_file_content | missing_identifier`; used to enrich, scope or exclude.

Websets is a **compatibility façade over the job runtime**: every search and enrichment runs as jobs on §I.4's model, and the three-valued verifier and the enrichment extractor are shared runtime capabilities. Items deduplicate on **entity identity** (the KE entity id when resolved, else the canonical URL plus entity type). Under ZDR, Websets is `403 FEATURE_DISABLED`; a ZDR team needing Websets turns ZDR off where its plan allows (ADR-047 item 6, as amended by ADR-074). Events: the reference's 19 types, retained 60 days, each `{id, object: "event", type, data, createdAt}` with `data` the full resource that triggered it. Compat emits the reference's own `webset.search.canceled` (`data` = the `WebsetSearch`, with `canceledReason`), `webset.idle` and `webset.deleted` (`data` = the Webset), and adds no type of its own (INV-18; the reference's event-types documentation, S-061 and S-1036, retrieved 2026-11-30; correcting ADR-044 §9); CT-035 lists all 19 names. Items are oldest first and tailable. **Implemented by:** §X.3, §X.4, §VII.3 (identity).

**Tenant corpora (C3).** Corpora are an evidence route for criteria and enrichments. Items resolve in tenant scope and never mint shared ids, and Websets stay refused under ZDR (§I.6.13; §I.6.16).

- **REQ-A3-13 (MUST)** `stage: S3` Websets verification is three-valued (`yes|no|unclear`), with reasoning and references for each criterion. Only all-`yes` candidates become items, and `count` is a target. *Acceptance:* item schema test plus a target-not-reached completion test (F27). *(source: `03_A3`)*
- **REQ-B1-46 (MUST)** `stage: S3` The Websets contract in §4.6 [§I.6.6] holds:
  - three-valued verdicts with references;
  - `count` as a target;
  - the `behavior` defaults;
  - `externalId` 409s;
  - 422 on preview;
  - 403 under ZDR;
  - deduplication by entity identity;
  - `entityId` in `extended`.

  *Acceptance:* item-schema, target-not-reached and deduplication tests (extends REQ-A3-13). *(source: `11_B1`)*
- **REQ-B1-47 (SHOULD, C1)** `stage: S4` Websets imports as in §4.6 [§I.6.6]. *Acceptance:* tests for each failure reason. *(source: `11_B1`)*

### §I.6.7 Monitors

**Search Monitors `/monitors`** (CT-036; C1). Create `{name?, search{query, numResults 1–100, includeDomains, excludeDomains, contents (+filterEmptyResults)}, trigger?{type: interval, period ≥ 1h}, outputSchema?, metadata?, webhook{url (HTTPS, public), events[]?}}`; the response includes `webhookSecret`, returned **once**. Operations: list (filter by `status`, `name`, `metadata`; 50/100), get, partial `PATCH` (`trigger: null` makes it manual-only), delete, `trigger` (when `active` or `paused`), runs (list newest first, get). A batch action has `dry_run` default true, `limit` ≤ 500, and returns `has_more`. Status `active | paused | disabled` (auto-disabled after 10 consecutive authentication failures). Run `{status, output{results, content, grounding}?, failReason ∈ {api_key_invalid, insufficient_credits, invalid_params, rate_limited, source_not_available, forbidden, search_unavailable, search_failed, internal_error}, startedAt, completedAt, failedAt, cancelledAt, durationMs}`.

**Run semantics** (exact): anchored scheduling with ≤ 30 min slack; single-flight (a new scheduled run cancels a running predecessor); each run retrieves over the window since the previous run on the index-publication clock, **drops pages already delivered** (the per-monitor seen-set, keyed on canonical document identity plus a content-change signature), keeps the pages a judge finds relevant, new and correctly timed, and composes `output` with the shared synthesis engine. Webhook events `monitor.created | updated | deleted | run.created | run.completed`; payloads echo `metadata`; signing and delivery per §I.4.

**Websets monitors `/v0/monitors`** (CT-037; C1): `{websetId, cadence{cron (5 fields, at most daily), timezone}, behavior{type: search, config{query, criteria, entity, count, behavior: append (default)}}, metadata}`; status `enabled | disabled`; runs `{status: created | running | completed | canceled | failed, type: search | refresh}`. **Implemented by:** §X.3, §X.4.

- **REQ-A3-14 (MUST)** `stage: S4` Monitors are single-flight, deduplicate against the monitor's own delivery history and deliver signed (HMAC `t=…,v1=…`) at-least-once webhooks to public HTTPS targets only, with no redirects followed. *Acceptance:* overlap and dedup tests plus a signature-verification fixture (F28). *(source: `03_A3`; Monitors are C1, SC-012)*
- **REQ-B1-48 (MUST, C1)** `stage: S4` The Monitors contract in §4.7 [§I.6.7] holds: the restricted `search` subset, statuses, `failReason`, the batch action, seen-set deduplication and the `metadata` echo (extends REQ-A3-14). *Acceptance:* a no-redelivery test across runs. *(source: `11_B1`)*

### §I.6.8 Code context

**Deprecated-compatible.** `POST /context` (C1; ADR-076 item 8) is served as the reference last documented it (archived 2026-09-04, `72_X12` F3): request `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` or 50–100,000); response `{requestId, query, response, resultsCount, costDollars, searchTime, outputTokens}`, with `Deprecation: true`. It runs the code-context recipe server-side: a QC-09 `lite` Search with highlights, assembled by CT-285 within `tokensNum` (`"dynamic"` capped at 10,000 tokens, PROPOSED), priced as one `lite` request. The reference documents it as deprecated and still available (`72_X12` F1). ADR-080 item 26 keeps the façade on that archived shape (OQ-471 closed). If it is removed, the clone publishes `Sunset` and then answers 410 (REQ-B1-30). The capability survives as a **query class** (QC-09, §II.4), as **corpus selection** of package registries, documentation sites and repositories (§V.3), and as code-aware ranking and code-block extraction via `extras.codeBlocks` (§X.5). The documented client recipe: search with highlights, then assemble context client-side within a token budget. `/research/*` likewise returns `410 ENDPOINT_REMOVED` naming the Agent API. The query class and corpus are C1 (SC-018); the `/context` façade is C1 at S4 (SC-039's `/context` half), and `/research/*` is a non-goal (SC-039). **Implemented by:** §XI.1 (CT-055), §X.5 (the recipe, CT-285 and the façade).

- **REQ-B1-49 (MUST)** `stage: S0` `/research/*` and `/context` return `410 ENDPOINT_REMOVED` naming their replacements, and the code-context recipe is documented (§4.8 [§I.6.8]). *Acceptance:* 410 tests. *(source: `11_B1`)*
  - *Amended by ADR-076 item 8:* `/research/*` returns `410 ENDPOINT_REMOVED` naming the Agent API, and the code-context recipe is documented. `/context` is served deprecated-compatible (REQ-I5-01 as amended). *Acceptance:* a 410 test for `/research/*`.

### §I.6.9 Snapshot

**`snapshotAsOf` on Search and Contents** (CT-038; C2, Q-32; compatible). An ISO 8601 date-time, or a date read as midnight UTC. Search keeps candidates from the **current** retrieval that have a stored version at or before `t`, and takes title, author, date, text, highlights and summary from that version; Contents returns the newest stored version at or before `t`. It never live-fetches and rejects `maxAgeHours`, `livecrawl`, `livecrawlTimeout` and `subpages` with `400 INVALID_REQUEST`. A missing version is `CONTENT_NOT_CACHED` on Contents and a dropped candidate with `SNAPSHOT_FILTERED` on Search. Supported tiers: `auto`, `lite`, legacy `fast`/`instant`, and `deep-lite` as a plan option; `deep` and `deep-reasoning` are rejected. **Ranking is not frozen**; ranking reproducibility is release pinning (§I.3.6). **Removal dominates historical reads** (INV-4). The window and access limits are configuration (`403 SNAPSHOT_NOT_ON_PLAN`, `SNAPSHOT_TRIAL_*`, and `403 SNAPSHOT_NOT_IN_CONTRACT` for a contract plan whose contract does not cover Snapshot, as the reference documents; parity under Q-46(b), ADR-080 item 33, G1). **Snapshot is served from the home region only** (C2): the front door routes it home, and a Snapshot request that still reaches a read region is refused before metering with `403 FEATURE_NOT_IN_REGION` (ADR-007 D2; REQ-X2-14; REQ-X7-02). A suppression-caused drop is never counted in `SNAPSHOT_FILTERED` (REQ-B3-30). **Implemented by:** §VI.1 (the version index), §III.12 (historical reads), §IX.2 (read mode), §XII.3 (removal).

- **REQ-A3-15 (MUST)** `stage: S6` Snapshot (`snapshotAsOf`) returns the newest stored version ≤ t, never live-fetches, and rejects live-fetch options with `INVALID_REQUEST`. The spec states that ranking is not frozen. *Acceptance:* tests on a versioned fixture corpus (F30). *(source: `03_A3`; Snapshot is C2, SC-023)*
- **REQ-B1-50 (MUST, C2)** `stage: S6` The Snapshot contract in §4.9 [§I.6.9] holds, and removal dominates historical reads (adopts REQ-A3-15 and REQ-A4-04). *Acceptance:* a removed URL is absent from a snapshot read, and live-fetch options are rejected. *(source: `11_B1`)*
  - *Amended by ADR-080 item 33 (G1; CF-265):* a contract plan whose contract does not cover Snapshot gets `403 SNAPSHOT_NOT_IN_CONTRACT`. *Acceptance (added):* one gate test: a Snapshot request on such a contract plan returns that tag.

### §I.6.10 Vertical and Library surfacing

**Four view shapes** (HD-1; CT-039, CT-040; the shapes and feeds are §III.8):

| View | Example | URL form | Re-fetchable via `/contents` | `publishedDate` clock | Lanes | Tier |
|---|---|---|---|---|---|---|
| **(a)** entity page | person, company, publication | `{entityHost}/<ns>/<id>` | always (INV-9) | entity revision's transaction time | L7, L2 | C0 |
| **(b)** render-on-request | a flight-style live feed | `{entityHost}/<ns>/<id>?date=YYYY-MM-DD`; **the undated URL resolves to the current instance** in the entity's local date; `statuses[].id` echoes the request, `results[].url` is the dated URL | yes | render instant | L3 | C2 |
| **(c)** ephemeral listing | Places for a geo-intent query | `{entityHost}/places?ids=<id1,…,id≤10>` | yes, deterministically while members exist; removed members dropped | render instant | L2, L3 | C1 |
| **(d)** dedicated index fused at query time | publications, people | web documents or entity pages | n/a | per document | L1i, L2 | C0 |

Every vertical **declares** its view shape, freshness lane and filter capability matrix (the CT-040 declaration between producers and serving). Entity pages live in the same index as the open web: `includeDomains: ["{entityHost}/person"]` returns the pages themselves with **no** `entities[]` payload. Entity pages cross-link through `extras.links`. **Implemented by:** §VII.5 (KE views a and c), §VIII.5 (the entity-page renderer, CT-378), §VIII.4 (dedicated indexes), §IX.1 (routing).

- **REQ-B1-51 (MUST)** `stage: S1` Every vertical declares its view shape, lane and capability matrix (§4.10 [§I.6.10]). An undated render-on-request URL resolves to the current instance. A listing re-renders deterministically while its members exist. A path filter on entity pages returns the pages without `entities[]` (extends REQ-A7-02). *Acceptance:* a round-trip test per view shape. *(source: `11_B1`; views (c) and (b) are exercised at S4 and S6 with their tiers)*

### §I.6.11 MCP

**A thin adapter over the public API in the `extended` profile** (CT-050, CT-296; C1). Tools on by default: `web_search` (`/search`, `type: auto`, highlights only; `query`, `numResults`), `web_fetch` (`/contents`, `text.maxCharacters` default 3,000), `agent_run` (needs an API key); opt-in `web_search_advanced` (filters, highlights, `maxAgeHours`, `livecrawlTimeout`, subpages and the other Search options). `?tools=` replaces the default set; `*_exa` and legacy agent tool names are aliases; deprecated vertical tools are not shipped (their function is reachable through `category`); `objective` passes through verbatim.

**The `agent_run` protocol:** (1) a new call creates the run with SSE and an `Idempotency-Key` derived from the MCP call id; (2) the tool holds the call for 45 s (PROPOSED, configurable) with progress heartbeats every 15 s; (3) it then returns `{status: "running", id}`, and a later call with only `runId` resumes by polling or `Last-Event-ID` replay; (4) an MCP request and an Agent run are separate lifetimes: closing a request's stream cancels only that request's wait, and only an explicit cancel cancels the run (ADR-042 item 5); (5) adapter defaults are product policy documented separately from the API's. **Adapter rules:** notices appear as `Note:` lines and warnings are never shown; attribution headers are sent; API-key auth at C1, OAuth 2.1 with PKCE and audience binding at C2, enterprise-managed authorisation at C3; **no keyless tier** (SC-040). The adapter speaks the current protocol revision and keeps the one before it (ADR-042 item 5). **Implemented by:** §XI.2.

- **REQ-B1-52 (SHOULD, C1)** `stage: S4` The MCP adapter in §4.11 [§I.6.11]: brand-neutral tool names, resumption by `runId`, API-key auth, and no keyless tier. *Acceptance:* a long run survives the MCP call timeout and resumes. *(source: `11_B1`)*

### §I.6.12 SDKs

**Generated from our OpenAPI, with handwritten helpers** (CT-051; C1). Sync and async clients with typed models in both profiles; open-enum tolerance (unknown `type`, tags, codes, stop reasons and event types decode as `unknown(value)`); per-request timeout and cancellation (default: the tier's server deadline plus a margin, PROPOSED); pollers with a 1 h default; SSE helpers resuming with `Last-Event-ID`; the §I.3.5 retry policy (at most 3 attempts, full-jitter exponential backoff, base 0.5 s, cap 8 s, honouring `Retry-After`; 500 and 504 only for reads or keyed creates); an automatic `Idempotency-Key` on every job create; one typed error with `status`, `tag`, `code`, `requestId`, `retryable` across every envelope; a key-provider callback per request for rotation; warnings logged, notices attached to results; `<P>-Profile: extended` sent. **Content default:** when a call sets no content option, the SDK adds `contents.text.maxCharacters: 10,000` (suppressed by `contents=False`); the **wire default stays "no contents"** (exact), and the workload model weights hydration by the SDK and adapter mix (REQ-A8-05, §II.3). Retrying is a documented divergence from the reference SDKs (ADR-042 item 4). **Implemented by:** §XI.2.

- **REQ-B1-53 (SHOULD, C1)** `stage: S4` The SDKs in §4.12 [§I.6.12]: the D8 [§I.3.5] retry policy, automatic idempotency keys, tolerance of open enums, and SSE resumption. The 09_A8 differences are reflected in §4.12 [§I.6.12], and X2 reconciles any remainder. *Acceptance:* SDK conformance against a mock server that injects 429, 503 and 504. *(source: `11_B1`; ADR-042 item 4)*
- **REQ-B1-63 (SHOULD, C1)** `stage: S4` The SDK adds `text.maxCharacters: 10,000` when no content option is set, `contents=False` suppresses it, and the wire default is documented separately. The MCP `agent_run` follows the §4.11 [§I.6.11] protocol, with an idempotency key per logical tool call (09_A8 F5, F15). *Acceptance:* an SDK request-shape test, and an MCP resume-after-window test that creates no duplicate run. *(source: `11_B1`; ADR-042)*

### §I.6.13 Keys, quotas and compliance profiles

**Auth.** `x-api-key` or `Authorization: Bearer`; missing or invalid is `401 INVALID_API_KEY`; keyless access is a non-goal.

**Keys** (CT-052; `/api-keys` CRUD, `/rotate`, `/revoke-previous`, `/usage`, `/credits`). Team-scoped with a **stable key id** across rotation; `rateLimit` (QPS) at most the team limit, a higher value is 400; `budgetCents` per billing period, `null` removes it, exceeded is `402 API_KEY_BUDGET_EXCEEDED`; rotation `gracePeriodSeconds` ≤ 90 days (`0` revokes at once), rotating again during a grace period is 409 unless `force`; per-key usage from the metering events; a zero team credit balance makes every call `402 NO_MORE_CREDITS`. C0 is create, list, get, delete, rotate and usage. Key states `active → exposed → revoked → deleted`; an exposed data-plane key is spend-clamped at once and revoked at 1 h (Q-39(b); §XII.3). Billing is an integration boundary: the metering event stream is the whole interface.

**Corpus scopes (C3).** A key may carry the scopes `corpus:<id>:read` and `corpus:<id>:write` and a `defaultCorpora` list (≤ 10, set through the admin API) that applies in both profiles (Q-46(h); CT-052; §I.6.16; ADR-077), on every tier except `lite` (Q-47(8)).

**Content policy.** `403 PROHIBITED_CONTENT` (never retried) and `403 TEAM_BLOCKED` exist from C0; per-team escalation is C1 (§XII.3).

**Compliance profiles are validation profiles that remove features, not code paths** (CT-053).
- **ZDR (C1):** per team; no request or response content retained in logs, events, caches beyond the request, or traces; `userIdentifier` and metering units retained; disabled: Websets (403), Agent `previousRunId` and stored events, non-ZDR-eligible Connect providers, and the result cache (ADR-033 item 2). Tenant corpora (C3) are allowed as an explicit retention contract (Q-46(f); ADR-080 item 6): uploads persist only in corpus stores, under content class `tenant_corpus`, until deleted; queries over corpora stay ZDR; and generation over corpus content runs only on ZDR-eligible deployments (`69_X9` D8; REQ-X9-19).
- **HIPAA-like (C3):** cache-only, no live fetch, no LLM summary, cache-only tiers only; without it enabled a team gets `403 FEATURE_DISABLED`; on `/contents` an omitted freshness field is cache-only (REQ-X2-85, §I.6.2).

**Regions.** No team is pinned to a region (Q-43(c); ADR-074). The front door routes each team to a preferred serving region by affinity, and requests carrying a region-scoped token, cursor or pin go to their issuing region (REQ-X7-02, §III.13). `403 FEATURE_NOT_IN_REGION` stays as the refusal for a home-only operation that reaches another region (ADR-041 item 4).

**Implemented by:** §XI.1 (auth, keys, admission, meter), §XI.2 (tenancy), §XII.3 (compliance and refusal), §III.13 (regions).

- **REQ-A3-19 (SHOULD)** `stage: S4` Compliance modes (ZDR; a HIPAA-like profile) are validation profiles that disable features (live fetch, LLM summaries, stored events, continuation) rather than separate code paths. *Acceptance:* the profile × option matrix rejects every incompatible option (F35). *(source: `03_A3`; ZDR is C1, the HIPAA-like profile C3)*
- **REQ-B1-54 (MUST)** `stage: S0` The thin keys contract in §4.13 [§I.6.13]: stable key ids, `rateLimit` at most the team limit, `budgetCents` per billing period returning 402, rotation with a grace period of at most 90 days and 409 unless `force`. *Acceptance:* key-lifecycle tests. *(source: `11_B1`)*
- **REQ-B1-55 (SHOULD, C1)** `stage: S4` ZDR is a validation profile that disables the D12 [§I.4] and §4.13 [§I.6.13] features and keeps `userIdentifier` and the metering units, but no content (adopts REQ-A3-19). *Acceptance:* a profile-by-option matrix, plus a content-retention audit test. *(source: `11_B1`; ADR-033 item 2 adds the result cache to the disabled set)*
**Withdrawn here:** REQ-A3-18 and REQ-B1-56 (Q-43(c); ADR-074 item 7; §0.2).

- **REQ-B1-57 (MUST)** `stage: S0` The content-policy refusal hook (`403 PROHIBITED_CONTENT`, never retried; `TEAM_BLOCKED`) exists from C0. *Acceptance:* a refusal fixture, and the SDK's no-retry behaviour. *(source: `11_B1`)*

### §I.6.14 Batch and compatibility façades

**Batch** (CT-054; C2; compatible). `POST /batches` requires `<P>-Beta: batches-<date>` while beta; `requests[{customId (≤ 64, unique), method: POST, url ∈ {/search, /agent/runs}, body (no stream)}]` plus `metadata`. Object: status `in_progress | completed | cancelling | cancelled | expired`, `requestCounts{total, completed, failed}`, `expiresAt`, `endedAt`. `resultsUrl` is a short-lived presigned JSONL URL fetched without an API key, one line per `customId` with a `response` or an `error`; `GET` refreshes it. Lists are newest first and the `status=completed` filter is resent on every page. Cancel drains in-flight work (idempotent while cancelling; 409 when terminal); delete is a soft delete in a terminal state. Items run at background priority and are shed first; Batch reuses the job runtime and object storage.

**Façades (C3; SC-034):** `/chat/completions` → Answer and `/responses` → Agent map OpenAI-style shapes onto our engines (Responses-style SSE with `sequence_number`, `background: true`, `reasoning.effort` → `effort`, `previous_response_id` → `previousRunId`); synchronous `high`, `xhigh` and `ultra` requests are 400. Each request field is **mapped** onto the engine, **accepted and ignored** (listed in the response header `x-<P>-ignored-fields`, so the ignore is loud in both profiles) or **refused** (`400` naming it in `error.param`); a field on neither list is refused (`69_X9` §2; ADR-077 item 12). The per-field tables, the response objects and the status mapping are REQ-X9-28 (`/chat/completions`) and REQ-X9-29 (`/responses`) in §XI.2.2, each with a per-endpoint conformance acceptance run with the official OpenAI SDKs. The façades bill and rate-limit as the surface they map to, and per-key `defaultCorpora` apply. Keyless x402/MPP payments are a non-goal (SC-040). **Implemented by:** §X.4 (Batch), §XI.2 (façades: REQ-X9-28, REQ-X9-29).

- **REQ-B1-58 (MAY, C2)** `stage: S6` Batch as in §4.14 [§I.6.14]. *Acceptance:* a JSONL result test with mixed successes and failures, plus cancel-drain and expiry tests. *(source: `11_B1`)*

### §I.6.15 Agent Monitors

**The public KE-backed entity-fact surface** (CT-025; C2; extended; Q-38 B5; ADR-047 item 9). Behind `<P>-Beta: agent-monitors-<date>` (the reference token accepted as an alias); it supersedes a bespoke public knowledge-query API (SC-035 superseded by SC-037). It keeps an **entity × field table** fresh on a cadence.
- **Create:** `POST /agent/monitors {cadence, entities[{name, domain, description?}], fields[{name, description, type}]}` with an `Idempotency-Key`; `cadence` ≥ 6 h and is also each refresh's news lookback window; field `type` ∈ `string | number | boolean | date | url | email | phone`; creation is asynchronous and the monitor becomes `active` when its first refresh completes.
- **Read:** `GET /{id}/entities` returns per entity `{entity{id, name, domain, canonicalEntityId}, contents{<fieldId>: {value, citations[], updatedAt}}}`.
- **Change feed:** `GET /{id}/changes?cursor&limit&since` returns `content.upserted` items, each with a monotonic `version` and its commit time; it is resumable on the commit clock.
- **Backtest:** `POST /agent/monitors/backtest` evaluates the same fields over a past publication-time window without creating a monitor.
- **Billing** in agent compute units; refreshes run as jobs on §I.4's runtime.

The contract follows the reference SDK types because the served behaviour is unverified; the delta round re-checks it. **Implemented by:** §X.2 (I2 owns it), §VII.5 (KE reads), §VII.3 (resolution from name and domain), §III.12 (backtests).

- **REQ-B1-64 (MAY, C2)** `stage: S6` Agent Monitors as in §4.15 [§I.6.15], behind a beta token: create with `Idempotency-Key`, an entities view with cited cells, a resumable change feed on the commit clock, and backtests. *Acceptance:* a change-feed resume test and a backtest-window test on a fixed corpus. *(source: `11_B1`)*

### §I.6.16 Tenant-private corpora (C3; extended)

**The product contract** (SC-031; Q-33, Q-45(f); `69_X9` §1.1, §1.4; ADR-077). A **tenant corpus** is a team-owned, encrypted collection of documents that the tenant pushes, or asks us to fetch once. It is searchable beside the public web and never visible outside the team's grants. **Out of scope:** connectors that hold third-party credentials, and authenticated or intranet crawling; per-end-user document ACLs inside a team; corpora shared across teams or organisations; Snapshot and history over corpora; Find Similar seeded by a private document; and any training on tenant data (HD-9). The reference advertises private data sources alongside the public web (`69_X9` F1, F2), but its API, isolation, fusion and deletion behaviour are UNKNOWN, so every field below is `extended` (§I.7).

| Surface | What it does over private plus public data |
|---|---|
| **Intake** (`/corpora`, new) | Create, list, get, patch and delete a corpus. Upsert, get, list and delete documents by a tenant-chosen `docId`. Batch ingest runs as a job (CT-047). There is a one-shot public-URL fetch. Each acknowledgement returns a corpus version token |
| **Search** (every tier except `lite`) | `corpora[]` (≤ 10) and `includePublic` (default `true`) in `extended`; the key's `defaultCorpora` applies in both profiles (Q-46(h)). On `lite`, an explicit `corpora` or `includePublic` is a 400 and `defaultCorpora` are skipped with `CORPORA_SKIPPED` (Q-47(8); ADR-080 item 16). Private documents are fused with public results and serialised as ordinary results. Filters follow the table below |
| **Contents** | By private result `id`: the tenant's current indexed text, highlights and summary. No live fetch, because the tenant's latest push is the current version by definition. An unknown or foreign id gets the same per-item status as an unknown URL |
| **Answer** | Retrieval and citations over the selected corpora and the web. A private citation carries the private `url` and `id`. Generation over corpus content runs only on ZDR-eligible deployments |
| **Agent** | `corpora` is fixed at run creation and persisted with the run. Every search tool call binds the corpus versions per call (INV-11 per tool call). Stored outputs are encrypted, and citations to deleted documents are redacted at read |
| **Websets** | Corpora are an evidence route for criteria and enrichments. Items resolve in tenant scope and never mint shared ids. Websets stay refused under ZDR (§I.6.13) |
| **Monitors** | Search Monitors with corpora deliver new matching private documents |

**Intake (CT-392, was CT-X9-1; `extended`, C3).**
- `POST /corpora {name, description?, keExtraction: off | on (default off), cmekKeyRef?, metadata?}`, with `Idempotency-Key`, → `201 {id: "corp_…", status: active, documentCount, indexedVersion, createdAt}`. `GET /corpora`, `GET /corpora/{id}` and `PATCH /corpora/{id}` (name, description, keExtraction). `DELETE /corpora/{id}` → `202 {status: deleting}`; a corpus id is never reused.
- `PUT /corpora/{id}/documents/{docId}` (upsert): body `{content: {text | markdown | html} | uploadRef, title?, sourceUrl?, publishedDate?, author?, metadata?}`, with `If-Match: <version>` optional, → `202 {docId, version, status: accepted, corpusVersionToken}`. Formats are those of §V.1 (HTML, PDF, DOCX, PPTX, XLSX, ODT). An identical payload digest creates no new version; a version mismatch is `409`.
- `POST /corpora/{id}/documents:batch` takes `{documents[≤ 1,000]}` or `{uploadRef}` (a JSONL or archive of ≤ 10 GB through a 1 h upload URL) and returns a job (CT-047): status, counts, per-item failures and events.
- `POST /corpora/{id}/documents:fetch {urls[≤ 100]}` (MAY) fetches public URLs once through the live-fetch path under the tenant fetch profile; the result is never written back to a shared head. A tenant-profile flight commits no observation and no admission record, and instead of fetching it may read a fresh public copy (a public head, or a recent live fetch within C6's reuse rule), read-only (Q-47(6); ADR-080 item 14; REQ-X9-26).
- `GET /corpora/{id}/documents/{docId}` returns metadata, `version`, `state: accepted | indexed | failed{reason} | deleted` and `indexedVersion`; `GET /corpora/{id}/documents?cursor` lists them (CT-046); `DELETE /corpora/{id}/documents/{docId}` → `202 {tombstoneSeq}`.
- **Idempotency.** `Idempotency-Key` on creates and batch jobs (CT-045); an upsert is idempotent on `(corpus, docId, payload digest)`; a second delete returns the same `tombstoneSeq`.
- **Regions.** Intake writes are home-only operations: a `/corpora` write misrouted to us-east4 while home is serving gets `403 FEATURE_NOT_IN_REGION`. Both regions serve corpora, and during a home outage intake is unavailable while reads continue on the last replicated versions (`69_X9` D9): a write then gets `503` with `Retry-After`, so SDKs retry it, as drill X9-FD-6 states (O6-consistency-separation-10; REQ-X9-20 carries the same split). A corpus or team delete is a `tenant_corpus` suppression (CT-071), an add that either region may propose under the removal quorum (§III.10.4). Document deletes are the exception to home-only writes: while home is unreachable, a per-document delete is accepted in us-east4 as a region-originated tombstone and enforced there at once (LT2); at heal it is merged into home's tombstone log, and home applies it before it serves the corpus again (Q-47(4); ADR-080 item 12; REQ-X9-20).

**Selection on the read surfaces.** `corpora: [corp_…]` (≤ 10) and `includePublic: bool` are request fields in `extended`; the SDKs and MCP send `extended` by default. `ApiKey.defaultCorpora` (CT-052, §I.6.13) applies in both profiles: a request without `corpora` uses it, so `compat` clients, MCP and the façades read private documents unchanged (Q-46(h); ADR-080 item 8). On `lite` the defaults are skipped with `CORPORA_SKIPPED` (Q-47(8)). The header `x-<P>-corpus-after: <corpusVersionToken>` asks the request to wait ≤ 2 s for a bindable corpus version covering the token; otherwise the request serves the newest version with the warning `CORPUS_BEHIND`.

**Serialisation of a private result** (both profiles; it validates against the pinned schema, INV-18):
- `url` = `sourceUrl` if the tenant gave an `http(s)` URL, else `<p>-corpus://<corpusId>/<docId>`;
- `id` = `<p>corpus:<corpusId>:<docId>`, opaque, stable and accepted by `/contents {ids}`;
- `title`, `publishedDate` and `author` come from tenant metadata; `text`, `highlights` and `summary` come from the tenant content;
- `extended` adds `source: {kind: corpus, corpusId, docId, version}` and `observedAt` = `t_tenant_ack` (§III.4.2).

**Filters over private documents** (`FilterSpec` CT-316; INV-15 v2: unknown never satisfies an explicit filter):

| Filter | On a private document |
|---|---|
| `includeDomains` / `excludeDomains` | matched on `sourceUrl`'s host. Without one, it fails an include and passes an exclude |
| `startPublishedDate` / `endPublishedDate` | matched on tenant `publishedDate`; unknown fails a range |
| `category` | private documents carry no public category and are excluded when `category` is set |
| `moderation` (C1) | applies to public results only: corpus documents are the tenant's own content (documented) |
| `maxAgeHours`, live crawl | do not apply; never trigger a fetch of a private document |
| `snapshotAsOf` (C2) | explicit `corpora` with `snapshotAsOf` → `400` naming both fields. Default corpora are skipped with the notice `CORPUS_NOT_HISTORICAL` |

**Errors** (additions to the CT-041 registry): `404 CORPUS_NOT_FOUND` (an unknown or another team's corpus; there is no existence oracle across teams); `403 CORPUS_FORBIDDEN` (same team, but the key lacks `corpus:<id>:read` or `:write`); `403 FEATURE_DISABLED` (the team is not enabled for corpora); `409 CORPUS_DELETING`; `409 VERSION_MISMATCH`; `413 DOCUMENT_TOO_LARGE` (> 50 MB payload or > 2×10⁵ extracted tokens, PROPOSED); `415 UNSUPPORTED_DOCUMENT_TYPE`; `429 CORPUS_INGEST_RATE`; `403 CORPUS_KEY_UNAVAILABLE` (CMEK revoked or KMS unreachable); `403 FEATURE_NOT_IN_REGION`. **Warnings** in Search's open set, so they appear in `compat` (Q-46(c)): `CORPUS_UNAVAILABLE` (a default corpus could not be read), `CORPUS_PARTIAL`, `CORPUS_BEHIND`, `CORPORA_SKIPPED` (§I.3.9).

**Deletion and compliance.** A document delete is invisible on every read path within the LT2 lane (§III.5) and is enforced against the corpus tombstone log, never the bound corpus version; a corpus or team delete is a `tenant_corpus` suppression followed by crypto-shredding (§III.10.2). **A tenant's own delete wins over every hold except a legal preservation obligation:** a document delete purges that document's bytes ≤ 24 h after acceptance (the corpus compaction, REQ-X9-13); a corpus or team delete also destroys the corpus key ≤ 24 h after acceptance (crypto-shredding, LT3, REQ-X9-14); no §512(g) put-back hold and no voluntary or policy hold defers either (CT-161 class 35, §VI.5.5). A copy under a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep) moves to the sealed legal-records store, re-encrypted under that store's key, so the corpus key is still destroyed ≤ 24 h; it is never served and is destroyed when the obligation ends (Q-50; ADR-081 item 1, amending ADR-080 item 5). Counsel review of the residual risk stays open (OQ-497; RK-312, mitigated by Q-50). Of the public removal bases, only `policy`, `legal_takedown` and `court_order` reach corpus content (`69_X9` D7; ruled by Q-46(g), ADR-080 item 7; counsel confirmation open, OQ-478). Corpora are allowed for ZDR teams as an explicit retention contract (§I.6.13; Q-46(f)). **Metering:** the four corpus units of §I.3.3; prices are rate-card configuration (§XII.4).

Every population, latency target and threshold of the corpora design is PROPOSED (`69_X9` Open questions). **Implemented by:** §XI.3 (the subsystem: intake, the corpus serving pool, per-corpus publication, fusion, isolation, deletion, the tenant KE scope, metering; REQ-X9-01 … REQ-X9-27), §III.6 (the `TC` read-set field), §III.10 (deletion reach), §IX.2 and §IX.3 (binding and fusion).

## §I.7 Fidelity matrix

**Rule.** Every field and behaviour of the pinned contract (S-046, S-047) not listed below is **exact** (E): same path, name, type, default, limit, enum value and error as the reference, with only the §I.2 naming renames. The rows below are the complete delta list; the conformance suite is generated from S-046 plus this list (REQ-B1-01). Legend: **E** exact · **C** compatible · **X** extended · **O** omitted · **A** alias; *ext.* = `extended` profile only. Sources are `11_B1` §5 and the S-/CL- ids it cites.

| Surface | Field or behaviour | Clone | Fid. | Tier |
|---|---|---|---|---|
| Search | `type: instant`, `fast` · `deep-reasoning` | `lite` compute with the full parameter set · `deep` with a stronger model; `LEGACY_VALUE` | A | C0 |
| Search | `type: neural`, `keyword`, `hybrid` (SDK-only) | `lite` compute with the full parameter set, priced as `instant` (ADR-038 item 5 as amended by ADR-076 item 4), `LEGACY_VALUE`, no `score` | A / X | C0 |
| Search | unknown `type` value | 400 naming the value | C | C0 |
| Search | `numResults` | 1–100; above 100 C2, plan-gated (`NUM_RESULTS_EXCEEDED`) | C | C0 / C2 |
| Search | `compliance: "hipaa"` | a validation profile | C | C3 |
| Search | `metadata` in `lite`'s allow-list (absent from the schema) | accepted, opaque, echoed nowhere | C | C0 |
| Search | `flags` (experimental) | allow-listed per tenant; unknown → `IGNORED_FIELD` | X | C0 |
| Search | unknown request fields | `lite` 400; other tiers `IGNORED_FIELD` | E / C | C0 |
| Search | `contents.subpages`/`subpageTarget`; `context` | inline expansion; concatenation | C | C1 |
| Search | `includeText`/`excludeText` | word-level candidate filter; ignored for `company`/`people` | C | C0 |
| Search | `results[].id` | opaque document key: canonical URL or entity-page URL | C | C0 |
| Search | `results[].entities[]` | closed union plus `place` | E / X | C0 / C1 |
| Search | `results[].observedAt`, `contentOrigin`, `resolvedFrom` | *ext.* | X | C0 |
| Search | `warnings[]`, `notices[]` | open sets plus the §I.3.9 codes | E / X | C0 |
| Search | query-language filtering; result-cache hit billed in full | conditional on language-ID confidence (ADR-038 item 2) · billed in full (§I.3.3 rule (iii)), removal-filtered (safety: INV-4, ADR-070) | C | C0 |
| Search | syndicated near-duplicates | `compat`: every eligible, servable cross-host member seen in the execution is a separate result after its representative, after the rerank, with no per-key cap (Q-46(a); ADR-076 item 1 as amended by ADR-080); `extended`: one result per key, copies in `alternates[]` (C1); never two items with one `doc_key`; same-host variants never repeat | C | C0 |
| Search · Contents · Answer · Agent · Websets | `corpora`, `includePublic`; private result `url` and `id` | tenant-private corpora (§I.6.16; the key's `defaultCorpora` applies in both profiles, Q-46(h), and is skipped on `lite` with `CORPORA_SKIPPED`, Q-47(8); ADR-077; the reference documents no tenant upload API, `69_X9` F1) | X | C3 |
| Search | `x-<P>-release` · `<P>-Release` pin | every Search, Contents, Answer response · pins a retained release | X | C0 · C2 |
| Contents | `highlights: true` sizing; `verbosity`, `dynamic` | our model; beta token | C | C0 / C1 |
| Contents | `highlights.numSentences` · `summary.maxTokens` | `maxCharacters` alias · a cap | A · C | C0 |
| Contents | `maxAgeHours` (−1…720) | §I.3.7, strict `0` (correctness: INV-39, ADR-070) | E / C | C0 |
| Contents | `livecrawl`, `livecrawl: auto` | mapped per §I.3.7 | A | C0 |
| Contents | `snapshotAsOf`; `crawledBeforeDate` | §I.6.9; alias | C / A | C2 |
| Contents | `subpages` (≤ 100) | as reference plus `CLAMPED_VALUE` | C | C1 |
| Contents | per-URL tags | plus `ENTITY_NOT_FOUND`, `CONTENT_NOT_CACHED` | E / X | C0 |
| Contents | `warnings[]`/`notices[]`; merged id `resolvedFrom` | *ext.* | X | C0 |
| Contents | SSRF guard on user URLs | refuse private, link-local, metadata targets (safety: INV-33, ADR-070) | X | C0 |
| Contents | PDFs and JavaScript-rendered pages | handled | C | C0 |
| Contents | undated render-on-request URL | resolves to the current instance (documented: one URL always serves the current information, `01_A7` F8; ADR-042 item 1) | X | C2 |
| Find Similar | `POST /findSimilar` | served with `Deprecation`; `compat` excludes only the source `doc_key`, so cross-host copies of the source may rank first (a design choice under Q-46(b); ADR-080 item 31) | C | C1 |
| Answer | `model` names | canonical names, reference names as aliases (kept for provenance correctness: emitting the reference's brand-named identifiers would misattribute provenance, `11_B1` D2, Q-38; ADR-080 item 33) | A | C0 |
| Answer | insufficient evidence | explicit lack of evidence, never fabrication (correctness: INV-127, ADR-046 item 4) | X | C0 |
| Answer · Search · Agent | `grounding[].confidence` | the same enum; a band of a calibrated probability that the value is correct (`high` ≥ 0.9, `medium` ≥ 0.7), not model-reported (ADR-046 item 3; ADR-080 item 33, E4) | C | C0 |
| Answer | very large `outputSchema` | a typed `400 INVALID_JSON_SCHEMA` over the token budget, never a truncated string (REQ-X8-3; ADR-076 item 5) | C | C0 |
| Agent | operations; delete | as reference; delete only when terminal | E / X | C0 |
| Agent | `effort: max` (SDK-only beta) | behind `<P>-Beta` | X | C2 |
| Agent | `previousRunId` without `userIdentifier` | inherits the continued run's identifier | C | C0 |
| Agent | SSE create, replay; `?follow=true`; first event carries the run id | as reference; *ext.* follow; guaranteed | E / X | C0 / C1 |
| Agent | `dataSources` (Connect) | tool-registry contract; 0–1 demo provider | C | C2 |
| Agent | `Idempotency-Key`; error envelope | guaranteed; *ext.* adds `requestId`, `tag` | X / E | C0 |
| Agent | `/research/*` | `410 ENDPOINT_REMOVED` | O | NG |
| Websets | `externalId` plus `Idempotency-Key`; item `entityId`; items order | as reference plus key; *ext.*; oldest first, tailable | E / X | C0 |
| Websets | webhooks; error bodies; implementation | published retry schedule and dedup key; core envelope; job-runtime façade | E / X; C; C | C1; C0; C0 |
| Websets | `x-<P>-priority`; Agent Monitors | bounded by tenant policy; §I.6.15 | X | C1; C2 |
| Batch | contract; list page size | as reference; `limit` unbounded, as reference (`76_X14` D3; ADR-080 item 32) | C | C2 |
| Shell | core error envelope | *ext.* `path`, `retryable` | E / X | C0 |
| Shell | non-2xx billing; `Retry-After` on 503 | every non-2xx unbilled (INV-6, ADR-043); added | E / X | C0 |
| Shell | queue and region headers; beta header; lifecycle extensions | renamed (§I.2); reference names accepted (kept for provenance correctness, `11_B1` D2, Q-38; ADR-080 item 33) | E (rename) / A | C0 |
| Shell | `Deprecation` and `Sunset`; ≥ 90-day notice; response profiles | every deprecated operation; promised; `<P>-Profile` | X | C0 |
| Shell | the reference's regional variant and region-locked keys · HIPAA mode | not adopted (Q-43(c); ADR-074; Appendix F) · validation profile | O · C | NG · C3 |
| Shell | MCP tools and auth; `agent_run` protocol | 4 tools, key auth (C1), OAuth (C2), no keyless (safety: the reference has a keyless free tier, which is an abuse surface outside INV-6; SC-040; ADR-042 item 5 and its Alternatives; `76_X14` F8); plus a per-call idempotency key | C; E / X | C1 / C2 |
| Shell | SDKs; SDK content default | plus retries (*ext.*: our SDKs send `<P>-Profile: extended`, ADR-042 item 4), keys, SSE resume; `text.maxCharacters: 10,000` | C / X; C | C1 |
| Shell | SSE keep-alive and server-side idle timeout | guaranteed | X | C0 |
| Shell | crawler robots precedence | the own-token group if present, otherwise `*`, plus any stricter restriction from the first major-engine group; never more permissive than `*` (safety; Q-39(a); ADR-003 D1; INV-187; `54_K3` D5; §IV.3.1) | C | C0 |
| Shell | `/chat/completions`, `/responses` | façades over Answer and Agent: what the reference documents is compatible (`69_X9` F3); other mapped, ignored and refused fields are declared, and ADR-076 item 7 (as amended by ADR-081 item 2) governs their promotion after a permitted check, and undocumented façade behaviours stay declared defaults (Q-47(12); ADR-077; REQ-X9-28, REQ-X9-29; §I.6.14) | C | C3 |
| Shell | `/corpora` (intake) | the corpus and document API (CT-392; §I.6.16) | X | C3 |
| Code context | `POST /context` (deprecated) | served deprecated-compatible with `Deprecation`: a façade over the code-context recipe in the last documented shape, with the seven archived response keys (§I.6.8; ADR-076 item 8; ADR-080 item 26; `72_X12` F1–F3) | C | C1 |
| Shell | keyless payments; team management beyond keys | —; — | O | NG |

**Reason check (REQ-B1-01; ADR-080 item 2).** Every row was re-audited against the reference's documentation on 2026-12-01 (`76_X14` §3.1, which holds each row's reason class). A row whose `compat` behaviour differs from the reference cites the ADR item or ADR-070 invariant that states its safety or correctness reason, or an operator ruling recorded in an ADR. Every other row is parity (including the C rows that state no reason), additive (the warning and notice codes, Q-46(c)), `extended`-only (X and *ext.* entries), a scope row (O and NG), or a behaviour the reference does not document, which stays a declared default (Q-47(12)).

## §I.8 Scope tiers and non-goals

**Tiers are build order and commitment; depth is design depth** (`11_B1` §1.2, D16; Q-4; ratified by Q-38 B3). **C0** is needed for the first end-to-end build and depends on nothing; **C1** depends only on C0; **C2** needs a plane capability C0 does not build (a version index over the crawl history, a replicated read region, multi-release retention, a federated tool registry); **C3** needs a new trust, tenancy or compliance boundary; **NG** is not designed beyond its reason. Tier assignment rules: (1) C0 is the spine — search with tiers and filters, clean contents under a freshness policy, typed entities with Library pages, synthesis with field-level grounding, one durable agentic job (Agent) and one verified collection product (Websets); (2) an item needing a C2 plane capability is C2; (3) an item needing a new trust, tenancy or compliance boundary is C3; (4) thin shell items are C0 only where a C0 surface cannot run without them. Every item's dependencies sit in its own tier or an earlier one, so the tier graph is acyclic. Stages follow §XV.1 and §XV.2; the build ladder stages C0 internally as S0 (Search, Contents) → S1 (entities) → S2 (synthesis, Answer, deep tiers) → S3 (Agent, Websets).

| SC | Item | Tier | Depth | Stage |
|---|---|---|---|---|
| SC-001 | Search `auto` and `lite`: profiles, filters, category matrix, inline contents, warnings and notices | C0 | full | S0 |
| SC-002 | Search `deep-lite` and `deep` | C0 | full | S2 |
| SC-003 | Search `outputSchema` synthesis with SSE | C0 | full | S2 |
| SC-004 | Legacy types and deprecated parameters as aliases | C0 | thin | S0 |
| SC-005 | Contents: cache, live fetch, the freshness state machine, statuses, highlights, summaries | C0 | full | S0 |
| SC-006 | Typed entities; entity pages (a); dedicated indexes (d); the read-time join | C0 | full | S1 |
| SC-007 | Answer (non-streaming and SSE) | C0 | full | S2 |
| SC-008 | The durable job runtime and canonical job model; Agent runs | C0 | full | S3 |
| SC-009 | Websets core as a façade over the job runtime | C0 | full | S3 |
| SC-010 | Cross-surface conventions (§I.2, §I.3) | C0 | full contract / thin shell | S0 |
| SC-011 | Admission, keys, content-policy refusal hook | C0 | thin | S0 |
| SC-012 · SC-013 | Search Monitors and Websets monitors · signed webhooks | C1 | full | S4 |
| SC-014 · SC-015 | Websets imports, scope, exclude · Dynamic Highlights | C1 | full | S4 |
| SC-016 · SC-039 (`/context` half) | Find Similar (deprecated-compatible kNN) · `/context` deprecated-compatible façade (ADR-076 item 8) | C1 | thin | S4 |
| SC-017 · SC-018 | Places vertical (view c) · code context as a query class and corpus | C1 | full (Q-13) · narrow | S4 |
| SC-019 · SC-020 · SC-021 | ZDR · MCP adapter · SDKs | C1 | thin | S4 |
| SC-022 | Agent `?follow=true`; `moderation` filtering; `context` and subpages on Search | C1 | thin | S4 |
| SC-023 | Snapshot (version index, removal on historical reads) | C2 | full (Q-32) | S6 |
| SC-024 | Batch API | C2 | thin | S6 |
| SC-025 | Withdrawn (Q-43(c); ADR-074) | — | — | no ticket |
| SC-026 · SC-027 | Connect · render-on-request live-feed vertical (view b) | C2 | thin · worked example | S6 |
| SC-028 · SC-029 | Release pinning · `numResults` > 100, MCP OAuth, synchronous idempotency keys | C2 | thin | S6 |
| SC-030 · SC-037 · SC-038 | generic `custom` entity schema · Agent Monitors · `effort: max` | C2 | full · full · thin | S6 |
| SC-031 | Tenant-private corpora (Q-33; Q-45(f); §I.6.16); depends on SC-006, SC-008 and SC-019; its second-region clauses wait on S5 through the S5 → S7 edge (REQ-X9-30; O6-decomposability-7) | C3 | full (§XI.3) | S7 |
| SC-032 · SC-034 · SC-036 | HIPAA-like profile · OpenAI-compatible façades (REQ-X9-28, REQ-X9-29) · `product` entities | C3 | thin · thin (REQ-X9-28/-29) · thin | S7 |
| SC-033 | Agent write-back as a lower-trust source (HD-8; default off, ADR-047 item 7) | C3 | full (extension) | S7 |
| SC-035 | A bespoke public knowledge-query API — superseded by SC-037 (Q-38 B5) | — | — | no ticket |

**Non-goals** (no tickets; reasons in `11_B1` §6 and D14):
- **SC-039** (`/research/*` half): the reference removed `/research/*` (410 here). SC-039's `/context` half is not a non-goal: the reference deprecates `/context` and documents it as still available (`72_X12` F1), so the clone serves it deprecated-compatible at C1 (thin, S4; ADR-076 item 8), ticketed from the C1 table above (O6-decomposability-8).
- **SC-040** x402/MPP payments and keyless API or MCP access: an abuse surface that bypasses metering ownership (INV-6).
- **SC-041** a dashboard beyond keys and usage, team management beyond keys, and billing beyond the metering boundary: platform shell kept thin (Q-4).
- **SC-042** Search pagination before C3, a consumer search UI, ads: agents consume the top k, and a deep cursor over a release-varying reranked list needs pinned ranking state.
- **SC-043** model training or fine-tuning: off-the-shelf models only (HD-9).

- **REQ-B1-59 (MUST)** `stage: spec` The scope tiers in §6 [§I.8] are binding: dependencies are acyclic, the X4 ladder builds C0 first, and non-goals get no tickets. *Acceptance:* decompose-spec's plan lints its tier order against the scope register. *(source: `11_B1`; constrains the ticket plan, not the system)*
  - *Amended by O6-decomposability-8 (ADR-076 item 8):* SC-039 is a split row. Its `/research/*` half is the non-goal and gets no ticket; its `/context` half is C1 at S4 and is ticketed. The tier-order lint reads the split from the scope register (a separate id for the `/context` half, or REQ-X4-01's split-row class, is the scope-register owner's choice).
- **REQ-X9-30 (MUST)** `stage: spec` The scope register and §I.8 record:
  - SC-031 at depth "full (§XI.3)", depending on SC-006, SC-008 and SC-019 (SC-025 removed, withdrawn), stage S7;
  - SC-034 at depth "thin (REQ-X9-28/-29)", stage S7.

  §XV.1 adds the edge "S5 → S7 for S7's second-region clauses only". *Acceptance:* the tier-order lint (REQ-B1-59) passes with the new edge; the §I.8 table and the scope register agree. *(source: `69_X9`; ADR-077 item 13)*
