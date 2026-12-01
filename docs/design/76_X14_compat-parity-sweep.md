# 76_X14 — Compat parity sweep (Q-46(b)): every §I.7 delta checked against the reference's documented behaviour

**Stream:** X (convergence; ratification, round 3)
**Ledger rows covered:** X14 (Q-46(b); with the Q-46(a) cap consequences, Q-46(c) additive codes and Q-46(h) per-key defaults)
**Researched:** 2026-12-01
**Author:** row worker X14 (Claude Opus 5.5)
**Depends on notes:** `72_X12` (Open questions: the parity reading beyond Q-44's items); `11_B1` (F5, D1, D2, D10, D11; §5 rows); `42_H3` (F2, D10); `03_A3` F30; `01_A7` F8; `09_A8` (F2, F5); `46_I1` (F1, D8); `50_J1` F4; `54_K3` D7; ADR-003 D1, ADR-035 items 5–7, ADR-040 item 5, ADR-042 items 1, 4, 6, 7, ADR-046 item 3, ADR-070, ADR-076 items 1, 4, 5, 7, 8; Part I §I.2, §I.3.7, §I.3.8, §I.6.1–§I.6.3, §I.6.5, §I.6.9, §I.6.11–§I.6.13, §I.7; Part IX §IX.3; Appendix F; the invariants, conflicts, open-questions, sources and contracts registers
**Confidence overall:** medium-high. Every ruling rests on a current documentation read (2026-12-01), an operator ruling or a stated design choice, and no API call was made. The weakest evidence is a single documented example message (the unknown `type` 400). The live-API observations this note first cited are omitted from the public edition (Q-51; ADR-081).

## Verdict

The sweep covers **62 items**: the 57 rows of §I.7 and 5 compat deltas recorded elsewhere (in ADRs, but with no §I.7 row of their own).

- **3 flip** to the reference's behaviour. ADR-080 (row X16) records them as amendments.
  1. **The ≤ 5 syndicated-copy cap is lifted** (Q-46(a)). `compat` returns every cross-host copy seen in the execution. The cap's only reason was design ("PROPOSED: the `alternates[]` bound"). §5.1 lists all 15 anchors that state the cap, with replacement text.
  2. **Find Similar stops excluding the source's near-duplicate cluster in `compat`** (ADR-035 item 7; OQ-248). The ADR's reason is product quality ("it returns the page the caller already has"), which Q-46(b) does not accept, so returning cross-host copies of the source is a design choice under Q-46(b) (Q-51; ADR-081). The source `doc_key` itself stays excluded, because the reference's treatment of the source URL is not documented.
  3. **The Batch list's 1,000-items-per-page cap is lifted.** The reference documents "there is no upper bound", and neither `11_B1` D11 nor any ADR gives the cap a reason.
- **44 keep**:
  - **19 already match** the reference (parity). Example: `/research/*` returns 410, as documented (row 40).
  - **13 keep a safety or correctness reason** stated in an ADR, or in an invariant that ADR-070 ratified. Two of them, the brand-neutral naming rows, have their reason only in `11_B1` D2 (Q-38), so ADR-080 should cite it.
  - **6 stay as designed**: the documentation does not state the reference's behaviour.
  - **5 rest on an operator ruling or a scope tier.**
  - **1 is ranking**, which is not contract: copies follow their representative.
- **15 are out of scope.** They are additive fields, warnings and notices (Q-46(c)) or extended-only behaviour.
- **No new requirement is emitted.** Each flip's testable obligation fits an amendment to an existing requirement: REQ-H3-08, REQ-H3-20 or REQ-B1-20.
- **No flip weakens a safety or correctness property.** Removal and deny still run before any emission (INV-4), a suppressed Find Similar seed is never read (ADR-049 item 8), and the Batch list stays team-scoped. So there are no q-candidates.
- **Three parity gaps were found in passing** (§6). None is a recorded divergence:
  - Snapshot's `SNAPSHOT_NOT_IN_CONTRACT` tag is missing.
  - The reference's beta token values are not accepted as aliases.
  - Find Similar's emission of the clusters of its other results is unspecified for `compat`.

## 1. Method and scope

- **Inventory.**
  - Every §I.7 row, read with `awk '/^## §I.7/{f=1} /^## §I.8/{f=0} f'`.
  - Every compat delta recorded elsewhere, found by grepping `docs/spec_src/` (Parts and digest) for `divergen`, `differs from the reference`, `reference returns`; ADRs for `divergen` and `compatible (delta|divergence)`; and Appendix F §F.2 and §F.3.
  - The ADR grep found three deltas that §I.7 does not list: CF-154 (ADR-042 item 7), the key read-back opt-out (ADR-040 item 5) and the `confidence` semantics (ADR-046 item 3).
  - It also found the Find Similar source-cluster exclusion (ADR-035 item 7) and the copy-adjacency residual (ADR-076 item 1, Consequences).
  - Appendix F's Part I rows add no compat delta beyond these: its rows compare internals, or are "same shape".
  - ADR-079's "partition-scoped omission … (a compat divergence)" is a rejected alternative, not a recorded delta.
- **Reference evidence.**
  - The current exa.ai documentation pages in §2 (Markdown variants and the OpenAPI YAML), each read with its UTC retrieval time.
  - *(omitted from the public edition: the live-API records this row also read; Q-51, ADR-081)*
  - No API key was read and no Exa API call was made. Where the documentation does not state the reference's behaviour, the row stays as designed, marked "not recorded" (the brief's rule).
- **The rule applied (Q-46(b), ADR-076 item 7).**
  - A divergence stays only if an ADR gives a safety or correctness reason. Otherwise it flips.
  - "When observation contradicts documentation, documentation wins" stays in force (ADR-042 item 1 as amended by ADR-076 item 7), so a row that matches the documented reference is parity even where undocumented behaviour might differ.
  - Additive fields, warnings and notices are not divergences (Q-46(c)). Extended-only behaviour is out of scope.
  - Ranking is not contract (ADR-035 item 7), so result order is outside the sweep.
- **Reason classes used in §3.** parity · safety · correctness · not recorded · operator ruling · scope · ranking · additive · extended-only · design (flip).

## 2. Reference reads (current documentation, 2026-12-01)

| Key | Page (URL) | Retrieved (UTC) | What was used |
|---|---|---|---|
| R0 | https://exa.ai/docs/llms.txt | 2026-12-01T01:41:14Z | page index; Batch delete is "in a terminal status"; Connect partner list |
| R1 | https://exa.ai/docs/reference/search.md | 2026-12-01T01:41:26Z | `type` enum (open, "Other values"); `lite` allow-list; `numResults`; `compliance`; warning and notice output schemas |
| R2 | https://exa.ai/docs/reference/get-contents.md | 2026-12-01T01:41:26Z | highlights options (`verbosity`, `dynamic`, `numSentences`, `highlightsPerUrl`); `maxAgeHours`; `livecrawl`; `crawledBeforeDate`; `subpages`; no `warnings` field in the Contents response |
| R3 | https://exa.ai/docs/reference/deprecations.md | 2026-12-01T01:41:26Z | current deprecations; `/findSimilar` and `/context` deprecated; Research API returns 410 |
| R4 | https://exa.ai/docs/admin/error-codes.md | 2026-12-01T01:41:26Z | status table; error envelope and its example; request-validation tags; payment-protocol tags; open tag set |
| R5 | https://exa.ai/docs/reference/agent-api/create-a-run.md | 2026-12-01T01:41:27Z | `Exa-Beta` header; `AgentEffort` enum; `previousRunId`; `dataSources`; `userIdentifier` |
| R6 | https://exa.ai/docs/reference/agent-api/delete-a-run.md | 2026-12-01T01:41:27Z | delete semantics and documented responses |
| R7 | https://exa.ai/docs/reference/batches/list-batches.md | 2026-12-01T01:41:27Z | `limit`: "Defaults to 100 when omitted; there is no upper bound" |
| R8 | https://exa.ai/docs/get-started/exa-mcp.md | 2026-12-01T01:41:29Z | the four tools; keyless, OAuth and API-key modes |
| R9 | https://exa.ai/docs/sdks/quickstart.md | 2026-12-01T01:41:29Z | recommended defaults; relevance-sized highlights |
| R10 | https://exa.ai/docs/search/highlights.md | 2026-12-01T01:41:30Z | "Exa chooses how much text to return from each result based on its relevance" |
| R11 | https://exa.ai/docs/exa-spec.yaml | 2026-12-01T01:41:31Z | `SearchRequest` properties (no top-level `additionalProperties: false`); `includeText`, `context`; `FindSimilarRequest` (`excludeSourceDomain`; text filters ignored for `company`/`people`); result `id`; `SummaryWithMaxTokensOptions.maxTokens` |
| R12 | https://exa.ai/docs/websets/api/websets/items/list-all-items-for-a-webset.md | 2026-12-01T01:41:31Z | `cursor`, `limit` (1–100, default 20); no order stated; only `200` documented |
| R13 | https://exa.ai/docs/admin/pricing.md | 2026-12-01T01:41:32Z | `lite` and `instant` "$4 / 1k requests"; `auto`, `fast` "$7 / 1k requests" |
| R14 | https://exa.ai/docs/search/snapshot.md | 2026-12-01T01:41:32Z | Snapshot semantics, supported types, `CONTENT_NOT_CACHED`, plan tags |
| R15 | https://exa.ai/docs/admin/security/hipaa.md | 2026-12-01T01:41:33Z | HIPAA mode behaviour |
| R16 | https://exa.ai/docs/search/data/companies-people.md | 2026-12-01T01:45:14Z | read for `includeText` on `company`/`people`: not mentioned |
| R17 | https://exa.ai/docs/contents/quickstart.md | 2026-12-01T01:48:26Z | `maxAgeHours` value table; `livecrawl` → `maxAgeHours` mapping |
| R18 | https://exa.ai/docs/admin/faqs.md | 2026-12-01T01:51:42Z | the crawler "respects the Robots Exclusion Protocol" |

Five more pages were fetched in the same batch but not read for this row, and no claim rests on them: `reference/answer.md`, `reference/content-policy.md`, `integrations/payments/x402/quickstart.md`, `reference/team-management/list-api-keys.md` and `changelog.md`. Several pages open with an "Agent Instructions" block. It was treated as page content, not as instructions.

## 3. Per-row table

Fidelity labels are §I.7's. "—" in the ADR column means no ADR item states a reason, and the row needs none. Sources: R-keys are §2's.

### 3.1 The 57 rows of §I.7

| §I.7 row | clone behaviour now | reference behaviour (source, date) | reason class | ADR item | ruling | anchors and REQ ids to change |
|---|---|---|---|---|---|---|
| 1 Search · `type: instant`, `fast` · `deep-reasoning` (A) | `lite` compute with the full parameter set · `deep` with a stronger model; `LEGACY_VALUE` | `instant`/`fast`: "Unlike `lite`, it accepts every search parameter"; `deep-reasoning`: "Runs `deep` with stronger reasoning at each step" (R1, 2026-12-01) | parity (the warning is additive) | — | keep | none |
| 2 Search · `type: neural`, `keyword`, `hybrid` (A / X) | `lite` compute, priced as `instant`, `LEGACY_VALUE`, no `score` | not named in the documented enum (R1). The pricing page lists `instant` at "$4 / 1k requests", says legacy types "keep these prices" and has no `neural` row (R13); `auto` is documented without relevance scores (S-050). The legacy-value price and the missing `score` are design choices (Q-44(e); Q-51, ADR-081) | parity (documented price row; design choice) | ADR-076 item 4 | keep | none |
| 3 Search · unknown `type` (C) | `400 INVALID_REQUEST_BODY` naming the value | the enum is open (`x-exa-enum-open: true`, an "Other values" branch; R1). The error page's example body is "Invalid request body \| Validation error: Invalid value for type" with tag `INVALID_REQUEST_BODY` (R4, 2026-12-01) | parity (one documented example; F1) | — | keep | none (label C → E optional) |
| 4 Search · `numResults` (C) | 1–100; above 100 at C2, plan-gated `NUM_RESULTS_EXCEEDED`; above 100 with highlights `INVALID_NUM_RESULTS` | maximum 100; higher limits by contacting support (R1). `NUM_RESULTS_EXCEEDED` 400: "exceeds your plan's limit"; `INVALID_NUM_RESULTS`: "≤ 100 when highlights are requested" (R4) | parity | — | keep | none |
| 5 Search · `compliance: "hipaa"` (C, C3) | HIPAA-like validation profile: cache-only, no summary, cache-only tiers, `403 FEATURE_DISABLED` when not enabled | Enterprise-only. Not enabled → `403 FEATURE_DISABLED`. Cache-only; `lite`/`fast`/`instant` only; `summary` and live freshness → `400 INVALID_REQUEST_BODY` (R15, 2026-12-01) | parity on behaviour (C = no BAA, a scope statement) | — | keep | none |
| 6 Search · `metadata` in `lite`'s allow-list (C) | accepted, opaque, echoed nowhere | named in the `lite` allow-list, absent from `SearchRequest` (R1, R11); its effect is undocumented | not recorded | — | keep as designed | none |
| 7 Search · `flags` (X) | allow-listed per tenant; unknown → `IGNORED_FIELD` | not in the schema (R11) | extended-only | — | out of scope | none |
| 8 Search · unknown request fields (E / C) | `lite` 400; other tiers `IGNORED_FIELD` | `lite`: "a request that sets any other parameter is rejected" (R1). `SearchRequest` has no top-level `additionalProperties: false` (R11). `IGNORED_FIELD` means "accepted and has no effect" (R1) | parity (the warning is additive) | — | keep | none |
| 9 Search · `contents.subpages`/`subpageTarget`; `context` (C, C1) | inline expansion; concatenation | deprecated; "Deprecated APIs remain available unless otherwise noted" (R3). `context` "Returns page contents as a combined context string" (R11) | parity | — | keep | none |
| 10 Search · `includeText`/`excludeText` (C) | word-level candidate filter; ignored for `company`/`people` | "Matching is approximate (word-level rather than exact phrase)" (R11). On Find Similar, "With `company` or `people`, domain, URL, published-date, and text filters are ignored" (R11). Not stated for Search (R1, R11, R16) | parity (matching); not recorded (Search `company`/`people`) | — | keep | none |
| 11 Search · `results[].id` (C) | opaque document key (canonical URL or entity-page URL) | "The temporary ID for the document. Useful for the /contents endpoint." (R11) | parity (an opaque id usable on `/contents`) | — | keep | none |
| 12 Search · `results[].entities[]` (E / X) | closed union; `place` in `extended` | — | extended-only | — | out of scope | none |
| 13 Search · `observedAt`, `contentOrigin`, `resolvedFrom` (X) | `extended` only | — | extended-only | — | out of scope | none |
| 14 Search · `warnings[]`, `notices[]` (E / X) | open sets plus the §I.3.9 codes | warning codes "are an open set"; "A warning never changes the status code or the results"; notices: "Handle codes you do not recognize" (R1, F9) | additive (Q-46(c)) | — | out of scope | none |
| 15 Search · language filter; result-cache hit billed in full (C) | conditional on language-ID confidence; cache hits billed in full and removal-filtered | the changelog documents query-language detection that returns results in the query's language (S-051, the 2025-11-05 entry). The confidence condition and billing cache hits in full are design choices (Q-44(e); Q-51, ADR-081) | parity (documented filter; the condition is a design choice); the removal filter is safety (INV-4) | ADR-038 item 2; INV-4 (ADR-070) | keep | none |
| 16 Search · syndicated near-duplicates (C) | `compat`: copies are separate results after their representative, **≤ 5 per key**, after the rerank; `extended`: one result plus `alternates[]` | not documented. Q-44(a) rules copies separate, and Q-46(a) uncapped, as design choices (Q-51; ADR-081) | cap: design (PROPOSED, "ours"); adjacency: ranking | ADR-076 item 1 | **flip the cap** (Q-46(a); D1). Adjacency kept (ranking, row E5) | §5.1: 15 anchors; REQ-H3-08; INV-116 |
| 17 Search, Contents, Answer, Agent, Websets · `corpora`, `includePublic`; private `url`/`id` (X, C3) | `extended`; the key's `defaultCorpora` applies in both profiles; `lite` skips per-key defaults with a warning | the §I.7 row records that the reference documents no tenant upload API | operator ruling (Q-46(h); Q-47(8)) | ADR-077 | keep | none |
| 18 Search · `x-<P>-release` · `<P>-Release` pin (X) | an added header · a pin | — | additive / extended-only | — | out of scope | none |
| 19 Contents · `highlights: true` sizing; `verbosity`, `dynamic` (C) | relevance-sized (≤ 5,000 characters per URL, `lite` 3,000); `verbosity` and `dynamic` behind a beta token | "Exa chooses how much text to return from each result based on its relevance" (R10); budgets "tuned by Exa and may change". `verbosity`/`dynamic` need `Exa-Beta: dynamic-highlights-2026-08-28`, and requests without it "are rejected" (R2); the tag is `400 INVALID_REQUEST` (R4) | parity | — | keep | none (token-value gap, §6 G2) |
| 20 Contents · `highlights.numSentences` · `summary.maxTokens` (A · C) | `maxCharacters ≈ 1,333 × n` · honoured as a cap | `numSentences`: "mapped to a character budget of about 1333 characters per sentence" (R2). `maxTokens`: "Deprecated. Maximum tokens for the generated summary" (R11) | parity | — | keep | none |
| 21 Contents · `maxAgeHours` (−1…720), strict `0` (E / C) | `0`: a live fetch within `T`, no stale fallback | `0`: "Return live content, fetched within the last 60 seconds". A stale fallback is documented for positive values only: "A failed fetch may return the latest cached copy instead" (R17; F3) | parity with the specific documented sentence; correctness | INV-39 (ADR-070); `11_B1` D10 | keep | none |
| 22 Contents · `livecrawl`, `livecrawl: auto` (A) | `always`→0, `never`→−1, `fallback`→omitted, `preferred`→1, `auto`→omitted; with `maxAgeHours` → 400 | the same mapping, with `preferred` given as "use a low value such as `maxAgeHours: 1`" (R17); "Cannot be combined with `maxAgeHours`" (R2); `auto` is not mapped | parity; `auto` not recorded | — | keep | none |
| 23 Contents · `snapshotAsOf`; `crawledBeforeDate` (C / A, C2) | §I.6.9; an alias; both together → 400 | newest stored version ≤ T; never live; live options → `INVALID_REQUEST`; misses → `CONTENT_NOT_CACHED`; `auto`, `fast`, `instant`, `lite` supported (plus `deep-lite` where enabled), not `deep`/`deep-reasoning` (R14). The alias has "identical behavior" (R2); "Do not send both" (R3) | parity | — | keep | gap §6 G1 (`SNAPSHOT_NOT_IN_CONTRACT`) |
| 24 Contents · `subpages` (≤ 100) (C) | as reference, plus `CLAMPED_VALUE` | `SUBPAGES_LIMIT_EXCEEDED` (400) above 100 (R4); "The actual number crawled may be limited by system constraints" (R2) | parity (the warning is additive) | — | keep | none |
| 25 Contents · per-URL tags (E / X) | plus `ENTITY_NOT_FOUND`, `CONTENT_NOT_CACHED` | the tag set "is open-ended" (R4); `CONTENT_NOT_CACHED` is itself documented for Snapshot misses (R14) | additive | — | out of scope | none |
| 26 Contents · `warnings[]`/`notices[]`; `resolvedFrom` (X) | `extended` only | the Contents response has no `warnings` or `notices` field (R2) | extended-only | — | out of scope | none |
| 27 Contents · SSRF guard on user URLs (X) | refuses private, link-local and metadata targets | not recorded | safety (named by Q-46(b)) | INV-33 (ADR-070); `54_K3` D7 | keep | none |
| 28 Contents · PDFs and JavaScript-rendered pages (C) | handled | not re-read for this row | not recorded (a capability, no recorded delta) | — | keep | none |
| 29 Contents · undated render-on-request URL (X) | resolves to the current instance | documented: each airport, flight or route "has one URL, which always serves the most current information"; "Fetch that URL again with /contents" (`01_A7` F8, E1, read 2026-11-29) | parity with the documented reference ("documentation wins"); correctness (the documented contract is the target, `11_B1` D1) | ADR-042 item 1 as amended by ADR-076 item 7 | keep | label only: the row's parenthetical (Spec allocation) |
| 30 Find Similar · `POST /findSimilar` (C) | served with `Deprecation`; `score`; hostname-exact `excludeSourceDomain`; excludes the source cluster (row E1) | deprecated, still served (R3). `excludeSourceDomain`: "results from the same domain as the source url are excluded" (R11; F7). The clone's `score` and hostname-exact reading are design choices (Q-46(b); Q-51, ADR-081) | parity (served); design choice (`score`, hostname reading) | — | keep the row; the exclusion flips (row E1) | §I.7 row text; §I.6.3 (with E1) |
| 31 Answer · `model` names (A) | canonical names; the reference names as aliases | — | correctness (provenance: no brand-bearing identifier emitted); operator ruling (Q-38) | `11_B1` D2, no ADR item | keep | none (ADR-080 cites D2's reason, §5.4) |
| 32 Answer · insufficient evidence (X) | an explicit lack of evidence, never fabrication | not recorded (Q-51; ADR-081) | correctness | INV-127 (ADR-046 item 4; ADR-070) | keep | none |
| 33 Answer · very large `outputSchema` (C) | a typed `400 INVALID_JSON_SCHEMA` over the token budget | `outputSchema` is documented as a Draft 7 schema with no size limit (S-049); behaviour beyond a practical size is not documented (Q-51; ADR-081) | correctness | ADR-076 item 5 | keep | none |
| 34 Agent · operations; delete (E / X) | delete only when terminal, else `409 JOB_NOT_TERMINAL` | "Delete a stored Agent run". Documented responses are 200, 400, 401, 402, 403, 404 and 429, with no conflict response (R6). Deleting a running run: not stated. The reference's Batch delete is terminal-only ("Delete a batch in a terminal status", R0) | not recorded | — | keep as designed | none |
| 35 Agent · `effort: max` (X) | behind `<P>-Beta` at C2 | `AgentEffort` = `minimal`…`ultra`, with no `max` (R5) | extended-only (a beta) | — | out of scope | none |
| 36 Agent · `previousRunId` without `userIdentifier` (C) | inherits the continued run's identifier | "Completed run ID to continue from. Must belong to the same team"; `userIdentifier` says nothing about inheritance (R5) | not recorded | — | keep as designed | none |
| 37 Agent · SSE; `?follow=true`; run id first (E / X) | as reference; `extended` follow; guaranteed | — | additive / extended-only | INV-19 | out of scope | none |
| 38 Agent · `dataSources` (Connect) (C, C2) | tool-registry contract, ≤ 5 per run; 0–1 demo provider | `maxItems: 5`, "Each entry enables all of that provider's tools" (R5); partner pages listed (R0) | scope: the contract shape matches, and a partner's data cannot be cloned | — | keep | none |
| 39 Agent · `Idempotency-Key`; error envelope (X / E) | guaranteed; `extended` adds `requestId`, `tag` | — | additive | — | out of scope | none |
| 40 Agent · `/research/*` (O) | `410 ENDPOINT_REMOVED` | "Requests to the retired Research API (`/research/*`) return HTTP 410" (R3) | parity | — | keep (an O row; parity) | none |
| 41 Websets · `externalId` + `Idempotency-Key`; item `entityId`; items order (E / X) | as reference plus the key; `extended` `entityId`; items oldest first, tailable | the items list documents `cursor` and `limit` (1–100, default 20) but no order (R12) | additive; order not recorded | — | keep as designed | none |
| 42 Websets · webhooks; error bodies; implementation (E / X; C; C) | published retry schedule and dedup key; the core envelope; a job-runtime façade | the Websets page documents only `200` (R12). The API-wide envelope is `{requestId, error, tag}` (R4) | additive; error bodies consistent with the documented API-wide envelope; implementation is an internal (Q-5) | — | keep | none |
| 43 Websets · `x-<P>-priority`; Agent Monitors (X) | `extended` | — | extended-only | — | out of scope | none |
| 44 Batch · contract; list page size (C, C2) | as reference; **≤ 1,000 items per page**, with a truthful `hasMore` | `limit`: "Defaults to 100 when omitted; there is no upper bound" (R7, 2026-12-01; F2) | page cap: design or cost (no reason in `11_B1` D11 or any ADR) | — | **flip the page cap** (D3); keep the contract | §I.3.8; §I.7 row; REQ-B1-20 |
| 45 Shell · core error envelope (E / X) | `extended` adds `path`, `retryable` | `{requestId, error, tag}` (R4) | additive | — | out of scope | none |
| 46 Shell · non-2xx billing; `Retry-After` on 503 (E / X) | every non-2xx unbilled; `Retry-After` added on 503 | 503: "The request was not processed and is not billed"; 429: "wait for `Retry-After` seconds when present" (R4). Other non-2xx: not stated | parity (503); not recorded (others); the header is additive | INV-6 (ADR-043 text; ADR-070) | keep | none |
| 47 Shell · queue and region headers; beta header; lifecycle extensions (E rename / A) | `<P>` names emitted; the reference names accepted as aliases | the reference documents the `Exa-Beta` request header (R5) | correctness (provenance: emitting Exa-named hosts, headers or pages would point clients at a third party's real pages); operator ruling (Q-38) | `11_B1` D2, no ADR item | keep | none (ADR-080 cites D2's reason, §5.4) |
| 48 Shell · `Deprecation`, `Sunset`; ≥ 90-day notice; profiles (X) | every deprecated operation; promised; `<P>-Profile` | — | additive | ADR-042 item 7 (CF-153) | out of scope | none |
| 49 Shell · regional variant and region-locked keys · HIPAA mode (O · C) | not adopted · a validation profile | — · as row 5 (R15) | operator ruling (Q-43(c)) · parity | ADR-074 | keep | none |
| 50 Shell · MCP tools and auth; `agent_run` protocol (C; E / X) | `web_search`, `web_fetch`, `agent_run` (needs a key) on by default, `web_search_advanced` opt-in (`*_exa` aliases); key auth at C1, OAuth at C2; **no keyless tier**; a per-call idempotency key | the same four tools: `web_search_exa` and `web_fetch_exa` by default, `web_search_advanced_exa` "when opted in", `agent_run` "with OAuth or API key". Keyless: "Trying search and fetch at a free rate limit … `agent_run` is unavailable" (R8, 2026-12-01; F8) | tools: parity (names by alias). Keyless refusal: safety ("an abuse surface outside INV-6") and scope (SC-040 NG) | ADR-042 item 6 (CF-034; Q-38 B3) and its Alternatives | keep | none |
| 51 Shell · SDKs; SDK content default (C / X; C) | retries (≤ 3), key callback, SSE resume; `text.maxCharacters: 10,000` when no content option is set | the reference SDKs add `contents.text = {maxCharacters: 10,000}` (`09_A8` F5, read 2026-11-29) and do not retry (`09_A8` F2). The error page tells clients to retry 429, 500, 503 and 504 with backoff (R4) | content default: parity. Retries: client-side, in SDKs that send `<P>-Profile: extended` (extended-only) | ADR-042 item 4 | keep | none |
| 52 Shell · SSE keep-alive and idle timeout (X) | guaranteed | — | additive | — | out of scope | none |
| 53 Shell · crawler robots precedence (C) | the own-token group, else `*` plus any stricter first-major-engine group; never more permissive than `*` | "respects the Robots Exclusion Protocol" (R18). Where `*` disallows and `Googlebot` allows, "Exa's chain would crawl" (ADR-003 D1's recorded fixture) | safety (site-owner restrictions); operator ruling (Q-39(a)) | ADR-003 D1; INV-187 (ADR-070) | keep | none |
| 54 Shell · `/chat/completions`, `/responses` (C, C3) | façades: documented behaviour compatible, other fields declared | as recorded in the §I.7 row (`69_X9` F3, not re-read) | operator ruling (Q-47(12): undocumented façade behaviours stay declared defaults) | ADR-077; ADR-076 item 7 | keep | none |
| 55 Shell · `/corpora` (X) | the corpus and document API | — | extended-only | ADR-077 | out of scope | none |
| 56 Code context · `POST /context` (C, C1) | deprecated-compatible façade in the archived shape; priced as one `lite` Search; `costDollars {total, search: {neural}}` | listed "Deprecated" (R3); the archived reference page gives the request and response shape (ADR-076 item 8). The pricing page has no `/context` row; the `lite` row is "$4 / 1k requests" (R13; F4) (Q-51; ADR-081) | parity (documented status and archived shape); the price is a design choice | ADR-076 item 8 | keep | none |
| 57 Shell · keyless payments; team management beyond keys (O) | — | — | scope (NG) | — | keep (an O row) | none |

### 3.2 Compat deltas recorded outside §I.7

| Recorded delta | clone behaviour now | reference behaviour (source, date) | reason class | ADR item | ruling | anchors and REQ ids to change |
|---|---|---|---|---|---|---|
| E1 Find Similar excludes the source's near-duplicate cluster (OQ-248) | excludes the source `doc_key` **and the members of its near-duplicate cluster** | not documented (Q-51; ADR-081). The ADR's own reason: "it returns the page the caller already has" (ADR-035 Alternatives), i.e. product quality, as `72_X12` (Open questions) also notes | design or quality | ADR-035 item 7 | **flip in `compat`** (D2); `extended` unchanged | REQ-H3-20; §I.6.3; §I.7 Find Similar row; ADR-035 item 7 and Alternatives; OQ-248; CT-230 |
| E2 A missing key → `401 INVALID_API_KEY`, not `402 X402_PAYMENT_REQUIRED` (CF-154) | 401 | the error page lists both: `INVALID_API_KEY` (401) "The API key is missing, empty, or invalid", and, under "Requests without an API key, or paid through x402 or MPP, can also return", `X402_PAYMENT_REQUIRED` (402) (R4, 2026-12-01; F10) | parity with one documented response; the other belongs to an omitted surface (keyless payment is NG) | ADR-042 item 7 | keep | none |
| E3 Key read-back opt-out: both fields carry `publicId` | `compat` keeps the reference's read-back fields by default, from a sealed copy; a per-team opt-out deletes the copy | the read-back fields (`50_J1` F3, via ADR-040 item 5; not re-read) | safety (secret custody); the team opts in to the divergence | ADR-040 item 5 | keep | none |
| E4 `grounding[].confidence` semantics | the same enum and field; the value is a band of a calibrated probability that the value is correct | "Model-reported reliability for this field" (`46_I1` F1) | correctness (a `high` band never overstates support, INV-127); the estimator is an internal (Q-5) | ADR-046 item 3; `46_I1` D8 | keep | §I.7: add the row ADR-046 item 3 says the matrix records |
| E5 Expanded copies follow their representative | adjacent, in member-level fused-score order | not documented (Q-51; ADR-081) | ranking (not contract); copies tie exactly in the dense list (§IX.3.7 DD-3), so adjacency follows from the scores | ADR-035 item 7; ADR-076 item 1 (Consequences) | keep | none (Consequences text, §5.1 A12) |

## 4. Findings and decisions

### F1 — The reference's `type` enum is open, and its documented example error for an invalid `type` is `400 INVALID_REQUEST_BODY`

**Claim:** `SearchRequest.type` carries `x-exa-enum-open: true` and an "Other values" string branch. The error page's sample error body is `"error": "Invalid request body | Validation error: Invalid value for type"` with `"tag": "INVALID_REQUEST_BODY"`.
**Status:** PARTIALLY VERIFIED. This is one documented example, not a rule. The two statements are consistent if "open" covers values Exa may add and response decoding, which is how `11_B1` §4.1 reads it.
**Evidence class:** E2
**Evidence:** R1 (`type` schema); R4 ("Error response structure").
**Retrieved:** 2026-12-01T01:41:26Z
**Implication for the spec:** §I.7 row 3 keeps its 400. If anything, the C label could be E.
**Outline delta:** CONFIRMS `11_B1` F5 and REQ-B1-34.

### F2 — The reference's Batch list has no page-size upper bound

**Claim:** `GET /batches` `limit` "Defaults to 100 when omitted; there is no upper bound."
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R7.
**Retrieved:** 2026-12-01T01:41:27Z
**Implication for the spec:** The clone's "at most 1,000 per page" is a divergence. Neither `11_B1` D11 nor any ADR gives it a reason, so it flips (D3).
**Outline delta:** CORRECTS §I.3.8 and the §I.7 Batch row.

### F3 — `maxAgeHours: 0` is documented as live within 60 s; the stale fallback is documented for positive values only

**Claim:** The Contents quickstart's value table says "`0` | Return live content, fetched within the last 60 seconds". For a positive integer it says "A failed fetch may return the latest cached copy instead". The API description places the fallback sentence in its general text, before the `0` sentence.
**Status:** VERIFIED (documentation). The reference's behaviour on a failed `0` fetch is not recorded.
**Evidence class:** E2
**Evidence:** R17; R2 (`maxAgeHours`).
**Retrieved:** 2026-12-01T01:48:26Z (R17); 2026-12-01T01:41:26Z (R2)
**Implication for the spec:** Strict `0` matches the specific documented sentence. It is also INV-39's guarantee ("a `0` result has `t_fetch ≥ t_req − 60 s`", ratified by ADR-070). Keep.
**Outline delta:** CONFIRMS `11_B1` D10 (OQ-012).

### F4 — `/context` is priced at the `lite` row

**Claim:** The pricing page lists `/search` (`lite`) at "$4 / 1k requests" and has no `/context` row.
**Status:** VERIFIED (the page)
**Evidence class:** E2
**Evidence:** R13. A live-API observation this finding also cited is omitted from the public edition (Q-51; ADR-081).
**Retrieved:** 2026-12-01T01:41:32Z
**Implication for the spec:** With no `/context` row, §I.6.8's price (one `lite` Search request) is the clone's reading of the documented price book, and the breakdown key `{total, search: {neural}}` is a design choice (ADR-076 item 8).
**Outline delta:** CONFIRMS ADR-076 item 8.

### F5 — Snapshot plan gating uses two tags

**Claim:** The Snapshot page has two plan-gating tags. On Free, "Requests return `403` `SNAPSHOT_NOT_ON_PLAN`". On Enterprise, "Included when your contract covers it; otherwise requests return `403` `SNAPSHOT_NOT_IN_CONTRACT`". The Developer plan's trial returns `SNAPSHOT_TRIAL_EXHAUSTED` or `SNAPSHOT_TRIAL_CAP_EXCEEDED`.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R14.
**Retrieved:** 2026-12-01T01:41:32Z
**Implication for the spec:** §I.6.9 lists `SNAPSHOT_NOT_ON_PLAN` and `SNAPSHOT_TRIAL_*` only. `SNAPSHOT_NOT_IN_CONTRACT` is a parity gap (§6 G1), not a recorded divergence.
**Outline delta:** EXTENDS `03_A3` F30 (read 2026-11-29, before the Enterprise tag was recorded).

### F6 — Highlights are relevance-sized by default; `verbosity` and `dynamic` are gated by a dated token value

**Claim:** "Exa chooses how much text to return from each result based on its relevance to your query". `verbosity` and `dynamic` need `Exa-Beta: dynamic-highlights-2026-08-28`, and requests without it "are rejected".
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R10; R2 (highlights options); R4 (`INVALID_REQUEST`: "a beta feature was used without its `Exa-Beta` header").
**Retrieved:** 2026-12-01T01:41:30Z (R10); 2026-12-01T01:41:26Z (R2, R4)
**Implication for the spec:** §I.7 row 19 is parity. REQ-B1-32 accepts the `Exa-Beta` header name as an alias. It does not say that the reference's dated token values are accepted, so an Exa client's token could be refused (§6 G2).
**Outline delta:** CONFIRMS REQ-H5-10 sizing and REQ-B1-41.

### F7 — `excludeSourceDomain` is documented as "same domain"; the clone reads it as hostname-exact

**Claim:** `FindSimilarRequest.excludeSourceDomain`: "If true, results from the same domain as the source url are excluded."
**Status:** VERIFIED (documentation)
**Evidence class:** E2
**Evidence:** R11. A live-API observation this finding also cited is omitted from the public edition (Q-51; ADR-081).
**Retrieved:** 2026-12-01T01:41:31Z
**Implication for the spec:** "Domain" is ambiguous. The clone's hostname-exact reading is a design choice consistent with the documented semantics (Q-46(b)). D2 rests on Q-46(b), not on this finding.
**Outline delta:** EXTENDS `42_H3` F2 with the documented text.

### F8 — MCP: the reference has the same four tools and a keyless free tier

**Claim:** The four tools are `web_search_exa`, `web_fetch_exa` ("Enabled by default"), `web_search_advanced_exa` ("Available when opted in") and `agent_run` ("Enabled by default with OAuth or API key"). The keyless mode is "Trying search and fetch at a free rate limit, without sign-in or API key. `agent_run` is unavailable."
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R8.
**Retrieved:** 2026-12-01T01:41:29Z
**Implication for the spec:** The tool set is parity, with brand-neutral names and `*_exa` aliases. The clone refuses a keyless tier for an ADR-stated safety reason: ADR-042 rejected the alternative as "an abuse surface outside INV-6". INV-6 requires every expensive unit of work to have a durable owner that can stop it. SC-040 (NG, Q-38 B3) also covers it. Keep.
**Outline delta:** CONFIRMS ADR-042 item 6.

### F9 — Warning and notice codes are open sets that never change status or results

**Claim:** `SearchWarningOutput.code`: "Codes are an open set: tolerate codes you do not recognize". A warning "never changes the status code or the results". Notice codes: "Handle codes you do not recognize without failing". The error page: "The set of tags is open-ended".
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R1; R4.
**Retrieved:** 2026-12-01T01:41:26Z
**Implication for the spec:** The reference itself supports Q-46(c), which lets additive codes appear in `compat`: a client written to the reference must tolerate them. INV-18's sentence "Changes within a lifecycle state are additive and land only in `extended`" needs a carve-out for open-set values (Open question 3).
**Outline delta:** CONFIRMS Q-46(c).

### F10 — The reference documents a 401 for a missing key, and a 402 that keyless requests "can also" return

**Claim:** The account table has `INVALID_API_KEY` (401): "The API key is missing, empty, or invalid". The "Payment protocols" table (introduced as "Requests without an API key, or paid through x402 or MPP, can also return") has `X402_PAYMENT_REQUIRED` (402): "The request carried no API key".
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** R4.
**Retrieved:** 2026-12-01T01:41:26Z
**Implication for the spec:** CF-154's 401 is one of the reference's two documented responses. The other belongs to x402 keyless payment, which is NG. Keep.
**Outline delta:** CONFIRMS ADR-042 item 7 (CF-154), with a stronger reason.

### F11 — Agent and Websets references are silent on three clone choices

**Claim:**
- `DELETE /agent/runs/{id}` is described as "Delete a stored Agent run", and no conflict response is documented.
- `AgentEffort` has no `max`.
- The `userIdentifier` description says nothing about inheritance through `previousRunId`.
- The Websets items list documents no order.
**Status:** VERIFIED (absence in these pages; the behaviour is unknown, not absent)
**Evidence class:** E2
**Evidence:** R6; R5; R12.
**Retrieved:** 2026-12-01T01:41:27Z (R5, R6); 2026-12-01T01:41:31Z (R12)
**Implication for the spec:** Rows 34, 36 and 41 stay as designed ("not recorded"). Row 35 is extended-only.
**Outline delta:** CONFIRMS `11_B1` F6 and D11 ("Exa does not say").

### D1 — Lift the compat syndicated-copy cap (Q-46(a))

**Decision:**
- **`compat`.** After the rerank cut and before the `numResults` cut, each `cluster_id` key's representative is followed by **every** eligible, servable member of that key seen in the execution, with **no per-key cap**. Members are taken after the deny filter, ordered by member-level fused score, each hydrated as its own result, and each counted toward `numResults`.
- **`extended`.** Unchanged: one result per key, plus `alternates[]` naming the first 5 of those members.
- **Unchanged in both profiles.** The `cluster_suspect` rule (a key with more than 100 members seen is not collapsed, and is alarmed), the pipeline order, and the rule that copies never take rerank-window slots.
**Options considered:** (a) keep the ≤ 5 cap (ADR-076 item 1, PROPOSED); (b) **no cap** (chosen; the operator ruled it in Q-46(a)); (c) a cap equal to the page, `numResults − 1`.
**Why not the others:** (a)'s only reason was that it borrowed `alternates[]`'s bound, which is design, and Q-46(a) lifts it. (c) is (b) in effect, because expanded members already count toward `numResults`, so it adds a rule with no behaviour.
**Invariant:** INV-116 (new text in §5.1 A12): no two returned items share a `doc_key`. In `compat`, items that share a `cluster_id` are the expanded members of one key. INV-4: suppressed members are never emitted.
**Failure mode:** A story syndicated to 40 hosts fills a `compat` page with copies of itself. *Mitigation:* this is the composition Q-46(a) rules for parity. `extended` is the collapsed view. H3-FD-2 reads the `compat` duplicate ratio against the reference baseline. Hydration cost is bounded by `numResults`.
**Evidence:** ADR-076 item 1; Q-46(a). The live-API evidence first cited here is omitted from the public edition (Q-51; ADR-081).

### D2 — Find Similar in `compat` excludes only the source document, not its cluster

**Decision:**
- **`compat`.** Find Similar excludes the source `doc_key`. The members of the source's near-duplicate cluster on other hosts are ordinary candidates, so they may rank first. The source `doc_key` is removed before the shard's exact-tie collapse (§IX.3.6 step 1), so the source's cluster is represented by its best remaining eligible member instead of vanishing with the source. With `excludeSourceDomain`, results whose `host_id` equals the source's are excluded (hostname-exact, F7).
- **`extended`.** Keeps ADR-035 item 7's exclusion of the source cluster: it is the de-duplicated profile, as for Search.
- **Unchanged in both profiles.** `score` stays the calibrated cosine, and a seed matching an active suppression is never read (ADR-049 item 8).
**Options considered:** (a) keep the cluster exclusion in both profiles (ADR-035 item 7); (b) **exclude the source `doc_key` only, in `compat`** (chosen); (c) exclude nothing in `compat`; (d) drop the cluster exclusion in both profiles.
**Why not the others:**
- (a) The reason is product quality ("it returns the page the caller already has"; `42_H3` D10 calls it "a fidelity divergence"), and Q-46(b) flips such reasons.
- (c) The reference's treatment of the source URL itself is not documented. By the brief's rule the designed exclusion stays.
- (d) It would change `extended` with no parity reason, and `extended` is where the clone collapses duplicates (ADR-076 item 1).
**Invariant:** No Find Similar result carries the source `doc_key`. INV-4 holds on every result.
**Failure mode:** A heavily mirrored page returns mostly its own copies. *Mitigation:* that is the behaviour Q-46(b) chooses for parity. Callers can set `excludeSourceDomain`, or use `extended`.
**Evidence:** `42_H3` D10; ADR-035 item 7 and Alternatives; R11 (F7); Q-46(b) (Q-51; ADR-081).

### D3 — The Batch list honours any `limit`

**Decision:** `GET /batches` returns min(`limit`, remaining) items per page for any `limit` ≥ 1, as the reference documents (default 100). The keyset cursor, the truthful `hasMore` and `11_B1` D11's stability guarantee are unchanged. A page that cannot be assembled within the request deadline is a `504 DEADLINE_EXCEEDED`, as for any request (R4: 504 "exceeded its processing deadline"). The change applies in both profiles: the cap was never profile-specific, and a per-profile page size would make one list paginate two ways.
**Options considered:** (a) keep ≤ 1,000 per page; (b) **honour `limit`** (chosen); (c) `400` above a bound.
**Why not the others:** (a) has no recorded safety or correctness reason (`11_B1` D11 states none), and the reference says "there is no upper bound". (c) diverges more than (a).
**Invariant:** A traversal never duplicates an item and never skips a surviving one (`11_B1` D11).
**Failure mode:** A team with many batches asks for one huge page. *Mitigation:* the list is team-scoped job metadata at C2. The request runs under its rate class and deadline. No invariant bounds list pages (the invariant register was checked).
**Evidence:** F2; `11_B1` D11; §I.3.8.

## 5. Replacement text for every flip

### 5.1 D1: the ≤ 5 cap (Q-46(a)); every anchor that states it

| # | Anchor | Replace | With |
|---|---|---|---|
| A1 | `docs/spec_src/01_I_charter.md` §I.7, Search "syndicated near-duplicates", Clone cell | "`compat`: cross-host copies are separate results, after their representative, at most 5 per key, after the rerank (ADR-076 item 1); separate results follow Q-44(a), and the ≤ 5 cap is ours (PROPOSED), a residual divergence whose keep-or-drop is a G4 question (O6-consistency-separation-7, O6-coverage-fidelity-6);" | "`compat`: every eligible, servable cross-host member seen in the execution is a separate result after its representative, after the rerank, with no per-key cap (Q-46(a); ADR-076 item 1 as amended by ADR-080); copies are separate and uncapped by design (Q-44(a), Q-46(a)), and the residual difference is ranking only;" (the rest of the cell is unchanged) |
| A2 | `docs/spec_src/05_V_processing.md` §V.3.7.2 | "after their representative and at most 5 per key: the cap is ours (PROPOSED) and a residual divergence whose keep-or-drop is a G4 question (O6-consistency-separation-7)." … "emitted after the rerank as separate results (≤ 5);" | "after their representative, with no per-key cap (Q-46(a))." … "emitted after the rerank as separate results (every eligible member seen);" |
| A3 | `docs/spec_src/09_IX_retrieval-serving.md` §IX.3.2, under REQ-H3-08 | the ADR-076 sub-bullet's "the expanded members (≤ 5) of one key" | "the expanded members of one key, with no per-key cap". Add the sub-bullet: "*Amended by ADR-080 (Q-46(a)):* the ≤ 5 expansion cap is lifted. *Acceptance (added):* a syndicated fixture with 8 cross-host copies and `numResults: 10` returns all 8 after their representative in `compat`, and one result plus `alternates[]` (≤ 5) in `extended`." |
| A4 | the same file, §IX.3.7 DD-3 | "(the `alternates[]` set; ≤ 5, PROPOSED: the cap is ours, a residual divergence from the reference, and keeping or dropping it is a G4 question, §I.7; O6-coverage-fidelity-6)" … "*Revisit when* a REQ-X8-1 probe (ADR-076 item 11 (i)) shows the reference capping or collapsing copies." | "(every eligible, servable member seen in this execution, with no per-key cap: Q-46(a), ADR-080; `extended`'s `alternates[]` names the first 5)" … "*Revisit when* a REQ-X8-1 probe shows the reference capping or collapsing copies." |
| A5 | the same file, §IX.3.9, row "Story syndicated to 20 hosts" | "`compat`: the representative, then ≤ 5 expanded members" | "`compat`: the representative, then every expanded member seen (no cap)" |
| A6 | the same file, §IX.3.12, row REQ-H3-08 | "`cluster_id` shared only by `compat`'s expanded members (≤ 5)" | "`cluster_id` shared only by `compat`'s expanded members (uncapped); an 8-copy syndicated fixture returns all 8 in `compat` (fixture id assigned by O9)" |
| A7 | `docs/spec_src/13_XIII_walkthroughs-drills.md` §XIII.1 walk (a), the ADR-076 item 1 sub-bullet | "at most 5 copies per key," … "so the ≤ 5 cap is ours (PROPOSED), a residual divergence whose keep-or-drop is a G4 question (§I.7; O6-consistency-separation-7)." | "with no per-key cap (Q-46(a); ADR-080)," … "and uncapped emission is a design choice under Q-46(a)." |
| A8 | *(omitted from the public edition)* | — | — |
| A9 | *(omitted from the public edition)* | — | — |
| A10 | `docs/spec_src/00_front-matter.md` §0.3, row 14 | "(≤ 5 per key, after the rerank)" | "(after the rerank; the ≤ 5 cap was lifted by Q-46(a), ADR-080)" |
| A11 | digest sources: `docs/spec_src/_digest/01_I_charter.md` Key decisions; `_digest/05_V_processing.md` §4; `_digest/09_IX_retrieval-serving.md` §3 and §4; `_digest/13_XIII_walkthroughs-drills.md` Key decisions | "≤ 5 per key" · "(≤ 5, PROPOSED)" · "a key's expanded syndicated members, ≤ 5, may share" · "followed by ≤ 5 expanded syndicated members" · "(≤ 5 per key, PROPOSED)" | "uncapped" · "(uncapped; Q-46(a))" · "a key's expanded syndicated members (uncapped) may share" · "followed by every expanded syndicated member seen" · "(uncapped; Q-46(a))" |
| A12 | INV-116 (the invariants register; ADR-076 item 1's INV-116 text, amended by ADR-080 in row X16); ADR-076 item 1's Consequences | "in `compat`, items that share a `cluster_id` are the expanded cross-host members of one key (≤ 5 beside the representative, ADR-076 item 1)" · "The residual differences are ranking only: copies follow their representative, and there are at most 5 per key." | "in `compat`, items that share a `cluster_id` are the expanded cross-host members of one key (every eligible member seen, uncapped; Q-46(a), ADR-080)" · "The residual difference is ranking only: copies follow their representative. Ranking is not contract (ADR-035 item 7)." |
| A13 | Appendices B and E | the regenerated ADR-076 summaries | regenerated by O9, not hand-edited (ADR-076 item 12) |

Part III's invariant table (row 116, "per profile: `compat` expands cross-host members after the rerank") states no cap and needs no change.

### 5.2 D2: Find Similar's source cluster

- **ADR-035 item 7** (ADR-080 amends it): "**Find Similar excludes the source document (OQ-248; amended by ADR-080 under Q-46(b)).** In `compat` it excludes the source `doc_key` only. Members of the source's near-duplicate cluster on other hosts are ordinary candidates (a design choice under Q-46(b); Q-51, ADR-081). The source `doc_key` is removed before the shard's exact-tie collapse, so the cluster is represented by its best remaining eligible member. In `extended` the members of the source's cluster are also excluded. `excludeSourceDomain` excludes results whose `host_id` equals the source's (hostname-exact). `score` stays the calibrated cosine (`42_H3` D10). Ranking is not contract." In ADR-035's Alternatives, "Find Similar keeps the source's copies. Rejected: …" becomes "Adopted for `compat` (ADR-080): the rejection's reason was product quality, which Q-46(b) does not accept for a compat divergence."
- **REQ-H3-20** (`docs/spec_src/09_IX_retrieval-serving.md` §IX.3.2): add "*Amended by ADR-080 (Q-46(b); `76_X14` D2):* in `compat` the exclusions are the source `doc_key` and, with `excludeSourceDomain`, the source's hostname. The source's cross-host cluster members are not excluded, and the source `doc_key` is removed before the shard's tie collapse. `extended` also excludes the source cluster. *Acceptance (added):* a fixture whose source has an indexed copy on another hostname (a mobile host) returns that copy in `compat`, and never the source `doc_key`. With `excludeSourceDomain: true`, a copy on the source's own hostname is excluded, and one on another hostname is not."
- **§I.6.3** (`docs/spec_src/01_I_charter.md`): after "`excludeSourceDomain` matches the **hostname**, not the registrable domain.", add: "In `compat` the source's own `doc_key` is never returned, and its copies on other hosts are ordinary results that may rank first (Q-46(b); ADR-035 item 7 as amended by ADR-080). `extended` also excludes the source's near-duplicate cluster."
- **§I.7 Find Similar row**, Clone cell: "served with `Deprecation`; `compat` excludes only the source `doc_key`, so cross-host copies of the source may rank first (Q-46(b); ADR-080)".

### 5.3 D3: the Batch list page size

- **§I.3.8** (`docs/spec_src/01_I_charter.md`): "The Batch list may return fewer than `limit` items (at most 1,000 per page) while `hasMore` stays truthful." → "The Batch list honours any `limit` ≥ 1 with no upper bound, as the reference documents (default 100). A page holds min(`limit`, remaining) items (Q-46(b); `76_X14` D3)."
- **§I.7 Batch row**, Clone cell: "as reference; ≤ 1,000 per page" → "as reference; `limit` unbounded, as reference (`76_X14` D3)". The fidelity label stays C, because of the contract's C2, beta and Enterprise tiering.
- **REQ-B1-20** (§I.3.8): add "*Amended by ADR-080 (Q-46(b)):* the Batch list's `limit` has no upper bound. *Acceptance (added):* on a team with 1,500 batches, `limit: 1500` returns 1,500 items with `hasMore: false`."

### 5.4 Keep-reasons that ADR-080 should write down

- **Rows 31 and 47 (brand-neutral names).** The reason is `11_B1` D2's correctness argument, ratified at G1 (Q-38): emitting Exa-named hosts, headers or entity pages "would point clients at Exa's real pages", and would "misattribute provenance in a system that is ours". No ADR item states it. ADR-080 should cite D2 as the safety or correctness reason that keeps the rename.
- **Every other keep** in the safety or correctness class already cites an ADR item, or an invariant that ADR-070 ratified: INV-4, INV-6, INV-33, INV-39, INV-127 and INV-187.

## 6. Parity gaps found in passing (not recorded divergences)

| Gap | Reference (source, date) | Clone now | Recommended change |
|---|---|---|---|
| G1 Snapshot's Enterprise tag | `403 SNAPSHOT_NOT_IN_CONTRACT` when a contract does not cover Snapshot (R14, 2026-12-01; F5) | §I.6.9 lists `SNAPSHOT_NOT_ON_PLAN` and `SNAPSHOT_TRIAL_*` only | §I.6.9: add `SNAPSHOT_NOT_IN_CONTRACT` for a contract plan without Snapshot. Amend REQ-B1-50's acceptance with one gate test |
| G2 The reference's beta token values | Dynamic Highlights is gated by `Exa-Beta: dynamic-highlights-2026-08-28` (R2; F6) | the `Exa-Beta` header name is an alias (REQ-B1-32). The reference token value is stated as an alias only for Agent Monitors (§I.6.15) | §I.2: "a reference beta token value is accepted as an alias of the clone's token for the same feature, with `ALIASED_VALUE`" (an amendment to REQ-B1-32) |
| G3 Find Similar's result clusters | not documented (Q-51; ADR-081) | the shard's tie collapse (§IX.3.6 step 1) leaves one member per cluster, and no `compat` expansion is specified for Find Similar | none now; Open question 1 |

## Spec allocation

| Part file | anchor | change |
|---|---|---|
| `docs/spec_src/01_I_charter.md` | §I.7, Search "syndicated near-duplicates" | D1: A1 text |
| `docs/spec_src/01_I_charter.md` | §I.7, Find Similar row; §I.6.3 | D2: §5.2 texts |
| `docs/spec_src/01_I_charter.md` | §I.3.8; §I.7, Batch row; REQ-B1-20 | D3: §5.3 texts |
| `docs/spec_src/01_I_charter.md` | §I.2 paragraph ("Whether every existing §I.7 delta is re-audited … is a G4 question") and REQ-B1-01's O6-consistency-separation-8 sub-bullet ("… is a G4 question") | label: "The re-audit was done in round 3 (`76_X14`): 3 deltas flip and are recorded by ADR-080; every other delta is kept with its reason class, or is additive or extended-only." |
| `docs/spec_src/01_I_charter.md` | §I.7, "undated render-on-request URL" | label: the row's parenthetical → "(documented: one URL always serves the current information, `01_A7` F8; documentation wins, ADR-042 item 1)" (Q-51; ADR-081) |
| `docs/spec_src/01_I_charter.md` | §I.7, new row after "Answer · insufficient evidence" | E4: "\| Answer · Search · Agent \| `grounding[].confidence` \| the same enum; a band of a calibrated probability that the value is correct (`high` ≥ 0.9, `medium` ≥ 0.7), not model-reported (ADR-046 item 3; `46_I1` D8) \| C \| C0 \|" |
| `docs/spec_src/01_I_charter.md` | §I.6.9 | G1 (recommended) |
| `docs/spec_src/01_I_charter.md` | §I.2 beta tokens; REQ-B1-32 | G2 (recommended) |
| `docs/spec_src/05_V_processing.md` | §V.3.7.2 | D1: A2 |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.3.2 REQ-H3-08 and REQ-H3-20; §IX.3.7 DD-3; §IX.3.9; §IX.3.12 | D1: A3–A6; D2: the REQ-H3-20 sub-bullet |
| `docs/spec_src/13_XIII_walkthroughs-drills.md` | §XIII.1 walk (a) | D1: A7 |
| `docs/spec_src/00_front-matter.md` | §0.3 row 14 | D1: A10 |
| `docs/spec_src/_digest/*.md` | 01_I, 05_V, 09_IX, 13_XIII key decisions and invariants | D1: A11 |
| `docs/spec_src/91_appendix-B_decisions.md`, `94_appendix-E_review-dispositions.md` | the ADR-076 rows | regenerated (A13); ADR-080's rows are added by generation |
| ADRs (row X16) | ADR-076 item 1 (INV-116 text, Consequences, the "≤ 5 … PROPOSED" bullet); ADR-035 item 7 and its Alternatives | D1: A12; D2: §5.2. ADR-080 also cites `11_B1` D2 for rows 31 and 47 (§5.4) |

## Open questions

1. **Find Similar's result clusters in `compat` (G3).** Search's `compat` emission (D1) is not specified for Find Similar, and the reference's behaviour is not recorded. The working default stays as designed: one member per cluster from the shard's tie collapse. *Probe for REQ-X8-1 (read-only, one call; only with the reference provider's written permission, ADR-081):* Find Similar on a widely syndicated wire-story URL with `excludeSourceDomain: true`, counting cross-host copies of results other than the source. If copies appear, apply D1's emission to Find Similar by analogy.
2. **The Batch page cap and availability (D3).** No ADR or invariant gives the 1,000-item cap a safety reason, so it flips. If the coordinator judges bounded list responses to be an availability (safety) property, ADR-080 can keep the cap only by stating that reason. *Recommended:* flip as written. The list is team-scoped, and the request deadline bounds it.
3. **INV-18 vs Q-46(c)** (for X16 and O9). INV-18 says "Changes within a lifecycle state are additive and land only in `extended`". Q-46(c) lets new warning and notice codes appear in `compat`, and D1 adds `compat` results. Suggested wording: "new fields land only in `extended`; new values of open sets (warning, notice and error tags) may appear in `compat` (Q-46(c)); a `compat` response always validates against the pinned schema". F9 shows that the reference declares these sets open.
4. **The unknown-`type` evidence is one documented example (F1).** A one-call probe (`type: "bogus"`), made with the reference provider's written permission (ADR-081), would make it VERIFIED. Low priority, because the clone already returns the documented shape.
5. **Find Similar on the source URL itself (D2(c)).** Whether the reference returns the source document when `excludeSourceDomain` is false is not recorded, so the clone keeps excluding it. A one-call probe with the flag false settles it, with the reference provider's written permission (ADR-081).
6. **Deleting a running Agent run (row 34).** Not recorded. Testing it is a paid write (a run create plus a delete), outside Q-46(d)'s read-only grant. It stays as designed.
7. **`/context` response formatting.** The façade writes a `##` title, then the URL (ADR-076 item 8). The `response` string's formatting is not schema, so this is a build note, not a divergence.

No new §Q candidate: no flip weakens a safety or correctness property.

## Spec requirements emitted

None. Each flip's testable obligation is carried by an amendment to an existing requirement:

- D1 by REQ-H3-08 (the uncapped acceptance fixture);
- D2 by REQ-H3-20 (the mobile-copy fixture);
- D3 by REQ-B1-20 (the 1,500-item page).

The recommended gap fixes amend REQ-B1-50 (G1) and REQ-B1-32 (G2).

## Register deltas

- **Sources** (all E2, kind doc, domain exa, read 2026-12-01; the coordinator maps them to existing ids):
  - Re-reads of existing sources:
    - S-046: the OpenAPI YAML (R11), 2026-12-01T01:41:31Z
    - S-050: Deprecations (R3), 01:41:26Z
    - S-052: Pricing (R13), 01:41:32Z
    - S-054: Error Codes (R4), 01:41:26Z
    - S-055: the HIPAA page (R15), 01:41:33Z
    - S-056: Highlights (R10), 01:41:30Z
    - S-057: Companies & People (R16), 01:45:14Z
    - S-058: Agent create-a-run (R5), 01:41:27Z, plus `delete-a-run.md` (R6), 01:41:27Z, new to that group
    - S-060: list batches (R7), 01:41:27Z
    - S-061: Websets items list (R12), 01:41:31Z
    - S-062: SDK quickstart (R9), 01:41:29Z
    - S-065: Exa MCP (R8), 01:41:29Z
  - Provisional, possibly already registered under another id:
    - S-X14-1: `llms.txt` (R0), 01:41:14Z
    - S-X14-2: `reference/search.md` (R1), 01:41:26Z
    - S-X14-3: `reference/get-contents.md` (R2), 01:41:26Z
    - S-X14-4: `search/snapshot.md` (R14), 01:41:32Z
    - S-X14-5: `contents/quickstart.md` (R17), 01:48:26Z
    - S-X14-6: `admin/faqs.md` (R18), 01:51:42Z
  - All of them read (status `read`). No paid call.
- **Claims** (each E2, dated 2026-12-01, status VERIFIED unless noted):
  - CL-X14-1: the Batch list `limit` has no upper bound (F2; R7).
  - CL-X14-2: `type` is an open enum, and the documented example error for an invalid `type` is `400 INVALID_REQUEST_BODY` (F1; PARTIALLY VERIFIED).
  - CL-X14-3: `maxAgeHours: 0` is documented as live within 60 s, with the fallback documented for positive values (F3).
  - CL-X14-4: Snapshot gating uses `SNAPSHOT_NOT_ON_PLAN` (Free) and `SNAPSHOT_NOT_IN_CONTRACT` (Enterprise) (F5).
  - CL-X14-5: default highlights are relevance-sized; Dynamic Highlights needs a dated `Exa-Beta` token value (F6).
  - CL-X14-6: `excludeSourceDomain` is documented as "same domain" (F7; the clone's hostname reading is a design choice).
  - CL-X14-7: the MCP has four tools and a keyless free tier without `agent_run` (F8).
  - CL-X14-8: warning, notice and error-tag codes are open sets, and a warning never changes status or results (F9).
  - CL-X14-9: `INVALID_API_KEY` (401) covers a missing key; `X402_PAYMENT_REQUIRED` (402) "can also" be returned keyless (F10).
  - CL-X14-10: the reference is silent on Agent delete conflicts, `effort: max`, `userIdentifier` inheritance and Websets item order (F11; absence in docs, behaviour unknown).
  - CL-X14-11: `/context` has no pricing-page row; the clone prices it at the `lite` row, "$4 / 1k requests" (F4).
  - CL-X14-12: `numSentences` maps to about 1,333 characters per sentence; `summary.maxTokens` is a documented maximum (R2, R11).
  - CL-X14-13: the `livecrawl` → `maxAgeHours` mapping (R17).
  - CL-X14-14: Find Similar ignores text, domain and date filters for `company`/`people` (R11).
  - CL-X14-15: HIPAA mode's documented behaviour (R15).
- **Conflicts:**
  - CF-246: resolution text updated. "expanded after the rerank (≤ 5 per key)" becomes "expanded after the rerank, uncapped (Q-46(a); ADR-080)". It stays resolved.
  - CF-154: re-confirmed with a stronger reason. The reference documents a 401 for a missing key (F10).
  - CF-010: re-confirmed. The documented behaviour stands, and the row is kept (row 29).
  - New CF-X14-1: §I.6.9 vs R14, a missing `SNAPSHOT_NOT_IN_CONTRACT` (G1). Proposed resolution: add the tag (O9).
  - New CF-X14-2: INV-18 ("additive … land only in `extended`") vs Q-46(c) (Open question 3). Proposed resolution: X16 rewords INV-18.
- **Open questions:**
  - OQ-248: re-answered by `76_X14` D2. `compat` excludes only the source `doc_key`; ADR-080 amends ADR-035 item 7.
  - The O6 findings: O6-consistency-separation-8 (the §I.7 re-audit) is closed by this note. O6-consistency-separation-7 and O6-coverage-fidelity-6 are closed by Q-46(a) and D1.
  - New OQ-X14-1: Find Similar's result-cluster emission in `compat` (Open question 1; probe named).
  - New OQ-X14-2: the reference's treatment of the source URL in Find Similar without `excludeSourceDomain` (Open question 5; probe named).
  - New OQ-X14-3: the reference's beta token values as aliases (G2).
- **Invariants:** INV-116 refined (A12: the `compat` clause is uncapped). INV-18 has a candidate rewording (Open question 3). INV-39, INV-33, INV-127, INV-6, INV-4 and INV-187 are confirmed as the reasons that keep rows 21, 27, 32, 46, 15 and 53.
- **Contracts:**
  - CT-230 `SimilarPlan`: exclusions per profile. `compat`: {source `doc_key`, `excludeSourceDomain` → the source `host_id`}. `extended`: also the source cluster. Amended by ADR-080.
  - CT-046 (list envelope): the Batch list `limit` is unbounded.
  - CT-027 (Search): the `compat` emission of syndicated copies is uncapped.
- **Glossary:** none.
