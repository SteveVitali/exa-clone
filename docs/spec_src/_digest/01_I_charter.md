# Digest — Part I: Charter, product surfaces and contracts

*Companion digest (ledger row O8, Q-43(d)). It restates nothing new and the full spec governs wherever the two differ. Links point at headings of the assembled full spec, `docs/exa-clone-spec.md`.*

## What this Part owns

Part I states what the API owes its callers: paths, fields, defaults, limits, statuses, errors, headers, events and lifecycle ([§I.1](../../exa-clone-spec.md#i1-thesis-customers-and-goals)). The clone target is the reference product's documented public contract pinned on 2026-11-29, with every deliberate delta listed in one fidelity matrix ([§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle), [§I.7](../../exa-clone-spec.md#i7-fidelity-matrix)). It fixes the cross-surface conventions once (errors, request identity, metering, admission, idempotency, determinism, freshness, lists, notices, SSE; [§I.3](../../exa-clone-spec.md#i3-cross-surface-conventions)), one canonical job model behind every long-running surface ([§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model)), the entity payload and identity rules ([§I.5](../../exa-clone-spec.md#i5-the-entity-payload-and-entity-identity)), and the per-surface contracts ([§I.6](../../exa-clone-spec.md#i6-surface-contracts)). It ends with the scope tiers C0–C3 and the non-goals ([§I.8](../../exa-clone-spec.md#i8-scope-tiers-and-non-goals)). The planes cite a `§I.6.n` contract and never re-list its fields. Round 2 adds the product contract of tenant-private corpora (SC-031, C3, `extended`; [§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended)): intake through `/corpora`, `corpora[]` and `includePublic` on every read surface, private-result serialisation, filters, errors and deletion, implemented by [§XI.3](../../exa-clone-spec.md#xi3-tenant-private-corpora-c3). It also records the review-gate rulings (Q-44; ADR-076) in the fidelity rules and the matrix. Round 3 applies the G4 ratification (Q-46, Q-47; ADR-080): compat parity becomes a general rule and the `76_X14` sweep flips three deltas (the syndicated-copy cap, Find Similar's source cluster and the Batch list page size), additive warning and notice codes appear in `compat`, a tenant's own delete wins over holds, `lite` reads no corpora, and the matrix rows that keep a divergence now name their safety or correctness reason ([§I.7](../../exa-clone-spec.md#i7-fidelity-matrix)).

## Contracts

Part I fixes the wire text of these contracts. The owner (the row that emits it in production) is per the contracts map in [§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398).

| CT | Interface (one line) | Owner | Wire text |
|---|---|---|---|
| CT-027 · CT-028 | `POST /search`, all tiers · its SSE stream | H2 · I1 | [§I.6.1](../../exa-clone-spec.md#i61-search) |
| CT-029 | `POST /contents` | H2 | [§I.6.2](../../exa-clone-spec.md#i62-contents) |
| CT-030 | `POST /findSimilar` (deprecated, C1) | H3 | [§I.6.3](../../exa-clone-spec.md#i63-find-similar-deprecated-compatible) |
| CT-031 | `POST /answer` plus SSE | I1 | [§I.6.4](../../exa-clone-spec.md#i64-answer) |
| CT-032 | Agent runs API plus events | I4 | [§I.6.5](../../exa-clone-spec.md#i65-agent-research-runs) |
| CT-033 · CT-034 · CT-035 | Websets API · Imports (C1) · Websets events and webhooks | I3 | [§I.6.6](../../exa-clone-spec.md#i66-websets) |
| CT-036 · CT-037 | Search Monitors · Websets monitors (C1) | I3 | [§I.6.7](../../exa-clone-spec.md#i67-monitors) |
| CT-038 | Snapshot read mode, `snapshotAsOf` (C2) | H2 | [§I.6.9](../../exa-clone-spec.md#i69-snapshot) |
| CT-039 · CT-040 | entity payload and entity-page namespace · vertical view-shape declaration | F5 | [§I.5](../../exa-clone-spec.md#i5-the-entity-payload-and-entity-identity), [§I.6.10](../../exa-clone-spec.md#i610-vertical-and-library-surfacing) |
| CT-041 | one error registry with per-surface envelopes | J1 | [§I.3.1](../../exa-clone-spec.md#i31-error-model) |
| CT-042 | request identity, tracing, timing and region headers | J1 | [§I.3.2](../../exa-clone-spec.md#i32-request-identity-and-timing) |
| CT-043 | metering event, at least once, deduplicated on `eventId` | J1 | [§I.3.3](../../exa-clone-spec.md#i33-cost-reporting-and-metering) |
| CT-044 | admission headers and per-class limits | J1 | [§I.3.4](../../exa-clone-spec.md#i34-admission-control) |
| CT-045 | `Idempotency-Key` on job-creating POSTs | I4 | [§I.3.5](../../exa-clone-spec.md#i35-idempotency-and-retries) |
| CT-046 | list envelope `{data, hasMore, nextCursor}` and opaque cursor | J2 | [§I.3.8](../../exa-clone-spec.md#i38-lists-and-pagination) |
| CT-047 | canonical job record, state machine and event log | I4 | [§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model) |
| CT-048 · CT-063 | warnings and notices registry · Search notice codes | B1 | [§I.3.9](../../exa-clone-spec.md#i39-warnings-and-notices) |
| CT-049 · CT-055 · CT-058 | lifecycle annotations · 410 `ENDPOINT_REMOVED` · `<P>-Profile` response profile | J1 | [§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle) |
| CT-050 · CT-296 | MCP tool surface · MCP adapter contract (C1) | J2 | [§I.6.11](../../exa-clone-spec.md#i611-mcp) |
| CT-051 | SDK surface (C1) | J2 | [§I.6.12](../../exa-clone-spec.md#i612-sdks) |
| CT-052 · CT-053 | team keys API · compliance profiles (ZDR C1, HIPAA-like C3) | J2 · J1 | [§I.6.13](../../exa-clone-spec.md#i613-keys-quotas-and-compliance-profiles) |
| CT-054 · CT-056 | Batch API (C2) · Connect tool registry (C2) | I4 | [§I.6.14](../../exa-clone-spec.md#i614-batch-and-compatibility-façades), [§I.6.5](../../exa-clone-spec.md#i65-agent-research-runs) |
| CT-059 | release header `x-<P>-release` and the C2 pin | H2 | [§I.3.6](../../exa-clone-spec.md#i36-determinism-release-identity-and-the-result-cache) |
| CT-060 | webhook delivery policy | I4 | [§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model) |
| CT-025 | Agent Monitors API (C2, beta) | I2 | [§I.6.15](../../exa-clone-spec.md#i615-agent-monitors) |
| CT-392 | tenant corpus and document API: `/corpora`, document upsert, batch (a CT-047 job), one-shot fetch; each acknowledgement returns a corpus version token (C3, `extended`) | J2 | [§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended) |
| CT-395 · CT-396 | `/chat/completions` façade over Answer · `/responses` façade over Agent (C3; SC-034) | I1 · I4 | [§I.6.14](../../exa-clone-spec.md#i614-batch-and-compatibility-façades) |

## Invariants

- **INV-B1-a, wire compatibility:** in `compat` every response validates against the pinned schema; within a lifecycle state new fields land only in `extended`, while new and existing values of the reference's open sets (warning and notice codes, error tags) appear in `compat` unless an ADR keeps a code `extended`-only (INV-18 as reworded by ADR-080 item 3; Q-46(c); Q-49); a closed enum is never widened ([§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle)).
- **INV-2 / INV-19 at the edge:** a retried job create with the same key makes at most one job and one set of charges ([§I.3.5](../../exa-clone-spec.md#i35-idempotency-and-retries)).
- **INV-4:** removal is enforced at read time, so a removal is never served from the result cache or a pin ([§I.3.6](../../exa-clone-spec.md#i36-determinism-release-identity-and-the-result-cache), [§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks)).
- **INV-5 at the edge:** one request id identifies one admitted or rejected request across logs, metering, traces and support ([§I.3.2](../../exa-clone-spec.md#i32-request-identity-and-timing)).
- **INV-6:** admission reserves budget; spend limits are checked against committed plus reserved spend ([§I.3.3](../../exa-clone-spec.md#i33-cost-reporting-and-metering), [§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model)).
- **INV-7:** every date field names its clock; `maxAgeHours` uses `t_fetch` ([§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks)).
- **INV-8, fail loud:** every degradation, relaxation, alias or omission that changes the response is disclosed ([§I.3.9](../../exa-clone-spec.md#i39-warnings-and-notices)).
- **INV-9:** entity ids are never reused and stay stable; a merged-away id resolves to the survivor ([§I.5](../../exa-clone-spec.md#i5-the-entity-payload-and-entity-identity)).
- **INV-10:** execution is region-bound; the region headers are on every response ([§I.3.2](../../exa-clone-spec.md#i32-request-identity-and-timing), [§I.6.13](../../exa-clone-spec.md#i613-keys-quotas-and-compliance-profiles)).
- **INV-39:** a `maxAgeHours: 0` result has `t_fetch ≥ t_req − 60 s` ([§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks)).

The full texts are in [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210).

## Key decisions

| Decision | Alternative rejected | Basis |
|---|---|---|
| Target the documented contract as of the pin (OpenAPI, then docs prose, then E1 posts). Compat parity is a general rule: a recorded `compat` divergence from the reference's documented behaviour stays only while an ADR states a safety or correctness reason, and a new divergence states its reason in the ADR that creates it; additive fields, warnings and notices are not divergences. The round-3 sweep flipped three deltas and kept every other one with its reason class | keeping recorded divergences without a stated reason | `11_B1` D1; ADR-076 item 7 as amended by ADR-080 item 2; Q-46(b); `76_X14`; [§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle) |
| Two response profiles, `compat` (default) and opt-in `extended`, as filters over one internal model | separate code paths per profile | `11_B1` D3; CT-058; [§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle) |
| Brand-neutral emitted names; reference names, and since round 3 reference beta token values, accepted as aliases with `ALIASED_VALUE` (a divergence kept for provenance correctness) | emitting the reference brand | `11_B1` D2; Q-38; ADR-080 item 33; [§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle) |
| Extended guarantees where the reference is silent: idempotency keys, release header, stated determinism, tailable cursors, published webhook retries, unbilled non-2xx, 90-day deprecation notice | staying silent where agents need a guarantee | `11_B1` Verdict 1; Q-38; [§I.1](../../exa-clone-spec.md#i1-thesis-customers-and-goals) |
| One per-URL freshness state machine; `maxAgeHours: 0` is a strict 60 s reuse bound with no stale fallback | a stale fallback under `0` (stale fallback is kept only for `N > 0`, disclosed as `STALE_CONTENT`) | `11_B1` D10; ADR-005 D1; ADR-072; [§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks) |
| Queue before reject (per-tenant FIFO up to `maxQueueMs`), shed overload with 503 before any work | immediate 429 on every burst | `11_B1` D7; [§I.3.4](../../exa-clone-spec.md#i34-admission-control) |
| One job model behind Agent, Websets, Monitors and Batch; Websets is a façade over the job runtime | a bespoke runtime per surface | `11_B1` D12; [§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model), [§I.6.6](../../exa-clone-spec.md#i66-websets) |
| Compliance profiles remove features rather than fork code | separate code paths for regulated tenants | CT-053; see REQ-A3-19; [§I.6.13](../../exa-clone-spec.md#i613-keys-quotas-and-compliance-profiles) |
| No team is pinned to a region; front-door routing by team affinity | pinned tenancy refused rather than failed over (withdrawn with REQ-A4-05) | Q-43(c); ADR-074; [§I.6.13](../../exa-clone-spec.md#i613-keys-quotas-and-compliance-profiles) |
| Agent Monitors is the public KE-backed entity-fact surface (C2) | a bespoke public knowledge-query API (SC-035, superseded) | Q-38 B5; ADR-047 item 9; [§I.6.15](../../exa-clone-spec.md#i615-agent-monitors) |
| `/research/*` answers 410 naming the Agent API; `/context` is served deprecated-compatible (C1, `Deprecation: true`) in the last documented shape, as a façade over the code-context recipe (OQ-471 closed) | a 410 for `/context` too (the round-1 reading; the reference documents it as still available) | SC-039 split row; ADR-076 item 8; ADR-080 item 26; [§I.6.8](../../exa-clone-spec.md#i68-code-context), [§I.8](../../exa-clone-spec.md#i8-scope-tiers-and-non-goals) |
| `compat` returns every eligible, servable cross-host syndicated copy as a separate result after the rerank, with no per-key cap; `extended` collapses them with `alternates[]`. On Find Similar, `compat` excludes only the source's own `doc_key`, so its cross-host copies may rank first | collapsing in both profiles (ADR-035 item 5 before the gate); the ≤ 5 cap (round 2, lifted) | Q-44(a); Q-46(a); ADR-076 item 1 and ADR-035 item 7 as amended by ADR-080 items 30–31; [§I.7](../../exa-clone-spec.md#i7-fidelity-matrix), [§I.6.3](../../exa-clone-spec.md#i63-find-similar-deprecated-compatible) |
| A zero-result `200` Search is zero-priced (billing rule (vii), Search only); an empty-gate Answer bills `answer.request{model}` in both profiles (the reference's pricing page has no exemption), and still makes no LLM call, so the saving is COGS, not price; legacy SDK `type` values `neural`, `keyword`, `hybrid` alias to `lite` compute with the full parameter set, priced at the `instant` row; highlights are one string per result in `compat` | pricing an empty Search (ADR-047 item 1 before the gate); a zero-priced empty-gate Answer (round 2, reversed by ADR-080 item 28) | Q-44(e); ADR-076 items 2–4; ADR-080 item 28; [§I.3.3](../../exa-clone-spec.md#i33-cost-reporting-and-metering), [§I.6.1](../../exa-clone-spec.md#i61-search) |
| Tenant-private corpora are an `extended` C3 surface: the key's `defaultCorpora` applies in both profiles (Q-46(h)), so `compat` clients, MCP and the façades read private documents unchanged, on every tier except `lite`, which skips the defaults with `CORPORA_SKIPPED` and answers an explicit `corpora` or `includePublic` with 400 (Q-47(8)); no live fetch of a private document; an unknown or foreign corpus is `404 CORPUS_NOT_FOUND` (no cross-team existence oracle) | connectors holding third-party credentials, intranet crawling, per-end-user ACLs (out of scope) | Q-33; Q-45(f); ADR-077; ADR-080 items 8 and 16; [§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended) |
| A tenant's own delete wins over every hold except a legal preservation obligation: a document delete purges its bytes ≤ 24 h after acceptance, and a corpus or team delete also destroys the corpus key ≤ 24 h; a copy under a court order, a statutory duty (§2258A(h), §2703(f)) or a litigation hold the operator must keep moves to the sealed legal-records store under its own key and is destroyed when the obligation ends; ZDR teams may hold corpora; of the public removal bases only `policy`, `legal_takedown` and `court_order` reach tenant uploads; a per-document delete during home-region loss is accepted in us-east4 as a tombstone and merged at heal | holds deferring a tenant's delete (the W6 working default, reversed); purging legally preserved copies (Q-48, replaced by Q-50) | Q-46(e)–(g); Q-47(4); Q-50; ADR-080 items 5–7 and 12; ADR-081 item 1; legal sufficiency to counsel (OQ-497, OQ-478); [§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended) |
| Batch list `limit` is ≥ 1 with no upper bound (default 100), as the reference documents; a contract plan whose contract does not cover Snapshot gets `403 SNAPSHOT_NOT_IN_CONTRACT` | a 1,000-per-page cap (round 2, flipped by the sweep) | Q-46(b); ADR-080 items 32–33; `76_X14` D3; [§I.6.14](../../exa-clone-spec.md#i614-batch-and-compatibility-façades), [§I.6.9](../../exa-clone-spec.md#i69-snapshot) |

## Numbers

Worksheet values (worksheet v4 · price book v2, design point unless marked):

| Quantity | Value | Line id | Anchor |
|---|---|---|---|
| Tracked URLs | 2.00×10¹² | `H:tracked_urls` | [§I.1](../../exa-clone-spec.md#i1-thesis-customers-and-goals) |
| Served documents | 1.00×10¹¹ | `H:served_docs` | [§I.1](../../exa-clone-spec.md#i1-thesis-customers-and-goals) |
| Search `lite` p50 · p99 · deadline | 200 · 600 · 1,000 ms | `H:slo_lite_p50` · `H:slo_lite_p99` · `H:slo_lite_deadline` | [§I.6.1](../../exa-clone-spec.md#i61-search), [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |
| Search `auto` p50 · p99 · deadline | 1,000 · 2,500 · 5,000 ms | `H:slo_auto_p50` · `H:slo_auto_p99` · `H:slo_auto_deadline` | [§I.6.1](../../exa-clone-spec.md#i61-search), [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |
| Answer `standard` p50 | 2,000 ms | `H:slo_answer_p50` | [§I.6.4](../../exa-clone-spec.md#i64-answer), [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |

Contract constants (wire values, no worksheet line): `numResults` 1–100 (default 10) and domain lists ≤ 1,200 entries ([§I.6.1](../../exa-clone-spec.md#i61-search)); `livecrawlTimeout` default 10,000 ms, maximum 90,000 ms ([§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks)); idempotency keys retained 24 h, PROPOSED ([§I.3.5](../../exa-clone-spec.md#i35-idempotency-and-retries)); ≥ 90 days between a published removal date and removal ([§I.2](../../exa-clone-spec.md#i2-contract-fidelity-naming-response-profiles-and-lifecycle)); Agent budget reservation defaults $5 for `auto` and $20 for `ultra` ([§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model)); exposed keys spend-clamped at once and revoked at 1 h (Q-39(b); [§I.6.13](../../exa-clone-spec.md#i613-keys-quotas-and-compliance-profiles)); tenant corpora: ≤ 10 per request, batch ingest of ≤ 1,000 documents or a ≤ 10 GB upload, one-shot fetch of ≤ 100 URLs, `413 DOCUMENT_TOO_LARGE` above 50 MB or 2×10⁵ extracted tokens, all PROPOSED, and a tenant delete purged ≤ 24 h after acceptance ([§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended)); Batch list `limit` default 100 with no upper bound ([§I.6.14](../../exa-clone-spec.md#i614-batch-and-compatibility-façades)).

## Build

- **Stages.** Part I's REQs are mostly `S0` (the conventions, Search `auto`/`lite`, Contents), then `S1` (entities), `S2` (deep tiers, synthesis, Answer), `S3` (job runtime, Agent, Websets), `S4` (C1: monitors, webhooks, ZDR, MCP, SDKs), `S6` (C2: Snapshot, Batch, Agent Monitors) and `S7` (C3: HIPAA-like, the façades with their per-endpoint conformance, see REQ-X9-28 and REQ-X9-29, and tenant-private corpora). The deprecated-compatible `/context` is C1 at `S4`. SC-031's second-region clauses wait on S5 through the edge "S5 → S7" (see REQ-X9-30). The SC-to-stage map is the table in [§I.8](../../exa-clone-spec.md#i8-scope-tiers-and-non-goals); the stage registry is [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites).
- **Hardening hooks.** Part I owns contracts, not mechanisms, so it has no hook row; its surfaces are hardened through the implementing sections' rows in [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks) (for example J1's lease API and J2's `exposed` clamp).

## Where to read next

[§I.3.7](../../exa-clone-spec.md#i37-freshness-semantics-and-clocks) · [§I.4](../../exa-clone-spec.md#i4-the-canonical-job-model) · [§I.6.1](../../exa-clone-spec.md#i61-search) · [§I.6.6](../../exa-clone-spec.md#i66-websets) · [§I.6.16](../../exa-clone-spec.md#i616-tenant-private-corpora-c3-extended) · [§I.7](../../exa-clone-spec.md#i7-fidelity-matrix) · [§I.8](../../exa-clone-spec.md#i8-scope-tiers-and-non-goals)
