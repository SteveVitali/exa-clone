# Part XI — Platform shell (thin)

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §XI.0 Overview: the shell, kept thin (Q-4)

**Role in HLD v2.** The platform shell is the one box in front of serving (Part IX) and the agentic runtime (Part X). Every external request crosses it twice: once on the way in, to be identified, authenticated, admitted and charged against a spend lease, and once on the way out, to be decorated and metered. It owns:
- request identity;
- keys and their verification;
- admission and overload shedding at the edge;
- response profiles and lifecycle signalling;
- the data-class and region profile at the edge;
- spend control, metering and the billing boundary.

The gateway holds no index, no Knowledge Engine state and no tenant content; the one tenant-content store in this Part is §XI.3's corpus tier (C3, S7). Under Q-4 the shell is built thin. It has no billing system (invoices, tax, dunning and payment methods are outside, SC-041), and it has no team management beyond keys, a minimal admin API and a pure-client dashboard (§I.8). The scope tiers are §I.8's: the request pipeline, keys, limits, spend and metering are C0; ZDR, the generated SDKs, the MCP adapter and the dashboard are C1; MCP OAuth is C2; enterprise-managed MCP authorisation and organisations are C3.

**Paths.**
- **Read path.** The shell is hop R1 and the metering tail of every synchronous request (§III.3). The request runtime and the result cache start after dispatch (§IX.2).
- **Agentic path.** Job creates are admitted here. Concurrency and reservations are counted in the job runtime's create transaction (§X.4). Running jobs draw spend through the lease broker (CT-379), which this Part owns, and revalidate their credential at every step (§XI.2.7).
- **Off-path.** The admin host (service keys) and the MCP adapter call the public API as internal principals (§XI.2).

**Component-register boxes** (`Y13` §4.3; ADR-041 item 1).
- **§XI.1 (J1).** The gateway runtime, key verification, admission, spend, metering, the billing boundary and the error-registry runtime.
- **§XI.2 (J2).** The tenant model and the `TenantContext` schema (CT-290), the key-directory feed and key lifecycle, the OpenAPI source and its generated surfaces (SDKs, MCP tools, docs), the admin API and the dashboard, and data-handling classes.
- **§XI.3 (SC-031, C3).** Tenant-private corpora: the intake API, the corpus serving pool, per-corpus publication and the `TC` read-set field, isolation by a leak-channel registry, the tenant tombstone log and crypto-shredding, KE tenant scope and metering (ADR-077). Its read-side hooks live in Parts IX and X.
- **Key custody** (the HMAC lookup key, regional roots, the leaked-key spike rule) belongs to §XII.3 (K3).

**Seams.**
- **Wire contracts** are Part I's: errors §I.3.1, request identity §I.3.2, cost reporting §I.3.3, admission §I.3.4, idempotency §I.3.5, MCP §I.6.11, SDKs §I.6.12, keys, quotas and profiles §I.6.13. This Part implements them and never re-lists fields.
- **Contracts** are rows of §III.15; **invariants** are rows of §III.14; **regions** follow §III.13 (HD-10: one write region, replicated read regions).
- **Removal** is enforced by serving and the removal service (§III.10, §XII.3), not by the gateway. The second region's region-local live-fetch cache is §IV.6's (REQ-C6-12; ADR-002 D1), so the shell owns no removal enforcement point.
- **The exact-repeat result cache** is §IX.2's. Its tenant dimensions come from §XI.2 (REQ-J2-20).
- **The price book** is §XII.4's (CT-372). The shell reads it only for lease sizing and `costDollars`.
- **SLIs and the drill catalogue** are §XII.2's (CT-360). This Part's drills use the global ids `J1-FD-n` and `J2-FD-n` (ADR-059 item 6).
- **Synthesis ruling (drill ids).** `50_J1` §10 numbers its drills `FM-1` … `FM-12`, and `51_J2` §9 numbers its drills `FD-1` … `FD-8`. In this Part, `50_J1`'s `FM-n` is cited globally as `J1-FD-n`, and `51_J2`'s `FD-n` as `J2-FD-n`. The local id is kept in brackets where a verbatim REQ cites it.

**Edge stages are not build stages.** The gateway's pipeline stages S0, S0a, S1 … S11 (ADR-041 item 3) are *edge stages*. In this Part's normative prose they are always written "edge stage S4". Inside the verbatim REQ-J1 texts below, `S0` … `S11` are edge stages (§0.1.9; Appendix §D.3). Build stages appear only in `stage:` tags.

No plane-wide REQ is allocated to this overview.

## §XI.1 Gateway, authentication and metering

### §XI.1.1 Problem & product contract

- **In scope.** One ordered pass per request (edge stages S0–S11): request id, geo-block, route, overload shed, credential check, team-standing check, parse and profile, content-policy hook, admission, spend gate, dispatch, decoration, metering. Also: the credit ledger and lease broker, the regional meter log and its aggregation, the billing boundary, the error-registry runtime and the deprecation headers.
- **Out of scope.** Invoicing, tax, dunning and payment methods (SC-041). The key lifecycle, the `TenantContext` schema and the developer surfaces (§XI.2). Job concurrency and reservations as authorities (§X.4). Suppression (§III.10).
- **Assumptions.** One home region holds the ledger and the key control plane, and read regions are replicas (§III.13). Load is worksheet v4's design point (§XI.1.3).
- **The hard part.** Being correct about money and fairness inside a 5 ms p50 admission budget, with no cross-region or database call on the hot path.

It serves the conventions contracts §I.3.1–§I.3.5 and the keys-and-quotas contract §I.6.13, and it is hop R1 of every surface in §I.6.

### §XI.1.2 Requirements

**Functional (top three first: request identity and order, admission, metering).**

- **REQ-J1-01 (MUST, C0)** `stage: S0` The gateway assigns `x-request-id` before any other stage and returns it on every response including 404, 410, 429, 503 and SSE. *Acceptance:* a fuzz test over every stage's refusal finds no response without the header. *(source: `50_J1`; ADR-041)*
- **REQ-J1-02 (MUST, C0)** `stage: S0` Stages run in the §6.1 [§XI.1.6] order; team-state refusals (S4) occur before parsing, content-policy checks and metering. *Acceptance:* a trace test shows no meter event and no parsed-body log for a `TEAM_BLOCKED` request. *(source: `50_J1`; ADR-041)* *Rewritten by ADR-074 item 7*
   - *Amended by O4 review (O4-consistency-4):* "(S4)" is edge stage S4 (team standing, §XI.1.6), not build stage S4 (§XI.0; §0.1.9).
- **REQ-J1-08 (MUST, C0)** `stage: S0` Admission enforces key ∧ team GCRA cells per endpoint class, with `/answer` and `/chat/completions` sharing the search cell, Agent starts costing 2 search tokens, and polling GETs costing 0. *Acceptance:* per-class conformance tests against S-053's table. *(source: `50_J1`; ADR-043)*
- **REQ-J1-18 (MUST, C0)** `stage: S0` Every billable effect emits one `MeteringEvent` with `eventId = H(source, requestId | jobId, stage, seq)`, `lines[]`, `priceVersion` and no request content; non-2xx and failed `/contents` URLs emit no billable line. *Acceptance:* the duplicate-metering dedup test; a ZDR content scan of the event stream. *(source: `50_J1`; ADR-045)*
   - *Amended by ADR-045 (item 2):* two id formulas. Job steps use `eventId = H(source = I4, jobId, stepId, unit)`; synchronous requests keep `H(source = gateway, requestId, stage, seq)`. The highest-stage collapse applies only to `source = gateway`.
- **REQ-J1-04 (MUST, C0)** `stage: S0` The serving fleet verifies keys by `HMAC(k_lookup, secret)` against a local index and never holds plaintext secrets or unseal permission. *Acceptance:* a static permission audit and a memory-dump test on a gateway node. *(source: `50_J1`; ADR-040)*
- **REQ-J1-06 (MUST, C0)** `stage: S0` Rotation is exact: one previous secret; `409` with `code: previous_secret_active` unless `force`; grace ≤ 90 days; `0` revokes immediately; `publicId` unchanged. *Acceptance:* the F3 rotation sequence as a contract test. *(source: `50_J1`; ADR-040)*
- **REQ-J1-07 (SHOULD, C0)** `stage: S0` Secret read-back fields (`id` on Get API key, `api_key_id` on usage) are served only on the admin host, from envelope-encrypted storage, with an audit record per read; `extended` omits them. *Acceptance:* audit log entries per read; the extended-profile schema test. *(source: `50_J1`; ADR-040)*
   - *Amended by ADR-040 (item 5):* a per-team opt-out deletes the sealed copy; both read-back fields then carry the `publicId`, a documented compatible delta.
- **REQ-J1-10 (MUST, C0)** `stage: S0` The latency SLO metric is measured from dispatch and the disclosed total from ingress; both name their start event. *Acceptance:* the metric-catalogue lint (INV-7). *(source: `50_J1`)*
- **REQ-J1-14 (MUST, C0)** `stage: S0 (job-concurrency clause at S3)` — override: the 51st-run test needs the I4 runtime (§0.1.4). Agent and Websets concurrency are checked in I4's create transaction; synchronous in-flight leases expire at deadline + 5 s. *Acceptance:* a crash-while-holding-lease test; a 51st-run test. *(source: `50_J1`; ADR-043)*
   - *Amended by O4 review (O4-decomposability-4):* the synchronous-lease clause and the crash-while-holding-lease test are S0; the create-transaction concurrency check and the 51st-run test are the S3 clause, built with the I4 runtime (§X.4).
- **REQ-J1-19 (MUST, C0)** `stage: S0` SSE streams meter per delivered stage (`partial` after `results`, `final` after `done`), never both for one request. *Acceptance:* a disconnect-at-each-stage test. *(source: `50_J1`)*
- **REQ-J1-22 (MUST, C0)** `stage: S0` Reconciliation runs hourly (job reservations vs metered sums) and daily (raw vs aggregates; ledger vs provider); differences become `adjustment` events. *Acceptance:* injected discrepancies are detected and corrected by adjustments only. *(source: `50_J1`)*
- **REQ-J1-24 (MUST, C0)** `stage: S0` The billing boundary exports only per-billing-account hourly `UsageStatementLine`s with idempotent ids and delta revisions, sent within 24 h and corrected within 30 days; it imports `CreditEvent` and `EntitlementChange` idempotently. *Acceptance:* an at-least-once delivery test in both directions. *(source: `50_J1`)*
- **REQ-J1-26 (MUST, C0)** `stage: S0` Gateway-owned errors follow the D9 [§XI.1.4] table; tags are generated constants; a CI lint fails any route whose handlers can return a status missing from its OpenAPI. *Acceptance:* the lint over the generated spec. *(source: `50_J1`; ADR-041)*
- **REQ-J1-27 (MUST, C0)** `stage: S0` A request with no key returns `401 INVALID_API_KEY`; `X402_*`/`MPP_*` tags are registered as omitted. *Acceptance:* a keyless request test. *(source: `50_J1`; ADR-042)*
- **REQ-J1-28 (MUST, C0)** `stage: S0` Profiles are transformations over one response model; `compat` emits `Deprecation: true` and `extended` emits RFC 9745 `@<epoch>` with `Link rel="deprecation"` and RFC 8594 `Sunset` once dated. *Acceptance:* per-profile header tests on Find Similar. *(source: `50_J1`; ADR-042)*
- **REQ-J1-29 (MAY, C1)** `stage: S4` `extended` MAY add draft-12 `RateLimit-Policy`/`RateLimit` headers marked beta. *Acceptance:* header parse test against draft-12 examples. *(source: `50_J1`)*
- **REQ-J1-31 (MUST, C1)** `stage: S4` A network-scoped abuse cell (default 10× the team's search QPS) applies before team cells and returns `429 RATE_LIMIT_EXCEEDED`. *Acceptance:* a single-source flood test. *(source: `50_J1`)*
- **REQ-A8-14 (MUST)** `stage: S0` — stage derived: J1 owns the response allow-list at C0 (§0.1.4). Public responses never contain internal routing or tagging fields. Attribution headers (`integration`, `session`, `client`) are accepted and used only in aggregate, ZDR-safe analytics. *Acceptance:* a response-schema allow-list test. *(source: `09_A8`)*
- **REQ-X10-10 (MUST)** `stage: S3` A job holds ≤ `ke_cursors_per_job_max` (4) open CT-072 cursors, and a tenant holds ≤ 4 × its concurrency entitlement over cursor-opening job kinds (200 at the default plan). An over-cap `open` returns the internal, retryable `CURSOR_LIMIT_REACHED` with `retry_after`. I4 treats it as backpressure inside the job. At job start, a team at its cap is queued under `maxQueued`, and only a full queue returns `429 CONCURRENCY_LIMIT_REACHED` with `Retry-After`. Only cursors with router-held state (frozen lists, timestamp pins) count. *Acceptance:* drill J1-FD-13: a release failure for one tenant makes its jobs back off and queue, other tenants' p95 time-to-first-item moves by < 20%, and expiry reclaims every leaked cursor within its validity bound (15-minute idle TTL for frozen lists; the MVCC window for timestamp pins). *(source: `70_X10` D9; ADR-078 item 9)* → §XI.1.7 DD1, §XI.1.9 J1-FD-13, §XI.1.11
  - *Ratified by Q-47(9) (ADR-080 item 17; ADR-078 item 9):* plan-scaled cursor caps are the ruled default (OQ-485 ruled). The values (4 per job; 4 × the concurrency entitlement per tenant) stay PROPOSED until K2 or K4 measures them.

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-J1-03 (MUST, C0)** `stage: S8 (profile at S0)` — override: the acceptance runs at the design-point load (O4-decomposability-3). S0–S8 complete within 5 ms p50 and 15 ms p99 for `lite` and 10 ms p50 for other classes at the design-point load, with no cross-region call. *Acceptance:* a load test at 10,000 req/s with a dependency-latency tracer. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
   - *Amended by O4 review (O4-consistency-4, O4-decomposability-3):* "S0–S8" are edge stages S0–S8 (§XI.1.6), not build stages. The S0 profile runs the same budgets and tracer at `H:ext_peak` (15 req/s at v0, §H); the 10,000 req/s load test (`H:ext_peak` at the design point) is the S8 clause.
- **REQ-J1-05 (MUST, C0)** `stage: S0 (cross-region clause at S5)` — override: its acceptance needs a second region (§0.1.4). A revoked or deleted key, or a blocked team, is refused in every region within 10 s p99. *Acceptance:* a revoke-then-request test across regions. *(source: `50_J1`; ADR-040)* → §XI.1.7, §XI.1.9, §XI.1.11
   - *Amended by O4 review (O4-consistency-5):* at S0 the acceptance is a single-region revoke-then-request test against the 10 s p99 bound; the across-regions run is the S5 clause, when the read region exists. The deny-channel mechanism exists from S0.
- **REQ-J1-09 (MUST, C0)** `stage: S0` Queue-before-reject uses the limiter's computed admit time with a reserved slot, bounded by `maxQueueMs = min(1,000 ms, 25% of the tier deadline)`; `x-<P>-queued` and `x-<P>-queue-ms` are on every response; a refusal is `429 RATE_LIMIT_EXCEEDED` with integer `Retry-After ≥ 1`. *Acceptance:* a burst test verifies FIFO order and the bounds. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-11 (MUST, C0)** `stage: S8 (simulation at S0)` — override: per-node fallback cells exist only with N > 1 gateway nodes (§0.1.4). A limiter outage degrades to per-node local cells at `rate / N_nodes` with ≤ 2× burst, never to unlimited admission. *Acceptance:* a fault-injection test bounds the over-admission at 2×. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-12 (SHOULD, C0)** `stage: S8 (simulation at S0)` — override: hot-cell leases exist only with N > 1 gateway nodes (§0.1.4). Cells above 200 decisions/s switch to 100 ms token leases; over-admission ≤ one lease per node per window. *Acceptance:* a hot-tenant load test. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-13 (SHOULD, C2)** `stage: S5` — override: a REQ about a second region is S5 functional (§0.1.4). A team's limit is split across active regions by recent share, rebalanced every ≤ 10 s, with a per-region floor. *Acceptance:* a two-region test with a traffic shift shows convergence ≤ 10 s. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-15 (MUST, C0)** `stage: S0` Synchronous billable work is admitted only against a recorded `SpendLease`; jobs only against an I4 reservation; worst-case overspend per billing account ≤ Σ outstanding leases. *Acceptance:* the concurrent-overspend test (REQ-A6-09) extended to N gateway nodes. *(source: `50_J1`; ADR-043)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-16 (MUST, C0)** `stage: S0` A ledger or broker failure never yields `402` unless the cached balance is ≤ 0; otherwise paid work gets `503` after the grace lease. *Acceptance:* a partition test. *(source: `50_J1`; ADR-043)* → §XI.1.7, §XI.1.9, §XI.1.11
   - *Amended by ADR-043 (item 5):* the rule names the `HOME_OUTAGE` mode. Exhausting the regional outage allowance returns `402` only if the cached balance is ≤ 0 and overage is off, otherwise `503`.
- **REQ-J1-17 (MUST, C0)** `stage: S0` Credit lots are drawn soonest-expiring first; `overageEnabled` permits a negative balance; `GET /credits` reports `generated_at` and is ≤ 60 s stale. *Acceptance:* ledger unit tests; a staleness probe. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-20 (MUST, C0)** `stage: S0` Aggregation dedupes on `eventId` over ≥ 48 h, upserts hourly aggregates with a monotone `revision`, and quarantines older late events. *Acceptance:* replay of a day's log twice yields identical aggregates. *(source: `50_J1`; ADR-045)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-21 (MUST, C0)** `stage: S0` If the meter log is unavailable, nodes spool ≥ 1 h at peak and then shed billable classes with `503`; no billable work is served unmetered. *Acceptance:* a log-outage drill (FM-6 [J1-FD-6]). *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-23 (MUST, C0)** `stage: S0` Per-key usage (`/api-keys/{id}/usage`) is served from aggregates by price id for 180 days; raw events are retained ≥ 190 days. *Acceptance:* a contract test against the usage schema; a retention check. *(source: `50_J1`; ADR-041)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-25 (MUST, C2)** `stage: S5` — override: a REQ about a second region is S5 (§0.1.4). Raw metering events stay in their region; only per-team aggregates replicate to the home region. *Acceptance:* a cross-region transfer audit of the meter log: no raw event leaves its region. *(source: `50_J1`; ADR-041)* *Rewritten by ADR-074 item 7* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-30 (MUST, C0)** `stage: S0` Gateway telemetry and CT-018 request-level records carry no query text, URL or free-text attribution; attribution headers map to an enumerated allow-list. *Acceptance:* a ZDR scan with PII-bearing headers. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11
- **REQ-J1-32 (SHOULD, C0)** `stage: S0` Every limiter, shedder and spend gate ships dark-launched with a kill switch and trigger-rate metrics. *Acceptance:* a config test toggling each. *(source: `50_J1`)* → §XI.1.7, §XI.1.9, §XI.1.11

### §XI.1.3 Back-of-envelope

Only the numbers that drive a decision are listed. Every value is a worksheet v4 line (Appendix H; REQ-X13-01). Populations are never ratioed against one another (§II.2).

| Quantity | Value | Unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|---|
| External requests, mean / peak | 4,000 / 10,000 | req/s · all endpoints, all regions | derived (E5, anchored on E1) | a small stateless fleet; correctness, not throughput, shapes the design | `H:ext_req_per_s`, `H:ext_peak` · design point |
| Retrieval executions, peak | 11,151 | exec/s · not requests | derived (E5) | limits count requests; serving capacity counts executions | `H:exec_peak` · design point |
| Admission budget, edge stages S0–S8 | 5 ms (`lite`), 10 ms (`auto`) | ms p50 · server-side | role target (E5) | no cross-region or database call; a local key index, at most one in-region limiter call, a local spend lease | `H:bud_lite_admit`, `H:bud_auto_admit` · all scenarios |
| `lite` p99 and deadline | 600 / 1,000 | ms · server-side | role target (E5) | `maxQueueMs` for `lite` is 250 ms (25% of the deadline) | `H:slo_lite_p99`, `H:slo_lite_deadline` · all scenarios |
| Admission-queue memory | 4.10 MB | bytes at peak · open connections | derived (E5) | queueing is a computed delay on an open connection, not a stored queue | `H:queue_bytes_peak` · design point |
| API keys | 10⁶ | keys · all states | hypothetical | the whole lookup index fits in memory on every gateway (ADR-041 item 6) | `H:api_keys_total` · design point |
| Agent runs started / concurrent | 2 / 360 | runs/s · runs | derived (E5) | concurrency lives in the job store's create transaction, not in gateway counters | `H:agent_runs_per_s`, `H:agent_concurrent` · design point |
| Job idempotency store | 1.95 | GB · 24 h | derived (E5) | the gateway validates and routes `Idempotency-Key`; the job runtime holds the store | `H:idempotency_bytes` · design point |

**Metering volume.** About one metering event per billable synchronous request plus one per job step. Its drivers are `H:ext_req_per_s` and `H:exec_jobs`. The event-size, dedup-horizon and raw-retention rows that `50_J1` proposed are not worksheet lines: DI-402 is applied only in part (Appendix §H.3). They therefore stay as REQ text (48 h, 190 days) and are not restated as numbers here.

### §XI.1.4 Interfaces / API

**Core entities.**
- `AdmissionContext` (CT-287): CT-290 plus the admission-time fields, attached at edge stage S9.
- `SpendLease`: a slice of a billing account's balance owned by one gateway node or one job envelope chunk.
- `MeteringEvent` (CT-043): one per billable effect, with a deterministic id.
- `UsageAggregate`: the single usage store; CT-295 is its read model.
- `UsageStatementLine` (CT-288): the only thing the billing provider receives.

**Produced.**
- CT-041 (error registry runtime). The gateway-owned rows, including ADR-041 item 4's additions `REGION_BLOCKED`, `FEATURE_NOT_IN_REGION`, `SECRET_IN_URL` and `detail.reason ∈ {budget, key_exposed}`. `FEATURE_NOT_IN_REGION` (403, edge stage S5, unbilled) is retry-later: a home-only operation (Snapshot) reached another region, which happens only on misrouting or home loss (ADR-007 D2; ADR-074). Each tag is a generated constant. The wire envelope is §I.3.1. Stop reasons are not error tags.
- CT-042 (request identity, assigned at edge stage S0).
- CT-043 (metering events).
- CT-044 (admission headers, with the computed queue delay).
- CT-049 (lifecycle and deprecation headers).
- CT-053 (the compliance and region profile at the edge).
- CT-055 (`410 ENDPOINT_REMOVED`, at edge stage S1).
- CT-058 (`<P>-Profile`, parsed at edge stage S5).
- CT-287 (to H2, I4 and C6).
- CT-288 and CT-289 (the billing boundary, out and in).
- CT-295 (usage read model; J1 is its producer-owner, ADR-041 item 5).
- CT-379 (the spend- and envelope-lease API: `grant`, `renew`, `settle`, `release`). §X.4 consumes it for job envelopes.
- CT-390 (the team-affinity routing map, owned by J1 at the front door; ADR-074 item 2; REQ-X7-02). `team → preferred region` by a stable hash at the `H:region_share_primary` weight; token-, cursor- and pin-carrying requests go to their issuing region and home-only operations go home; failover is request-level. H2, K2 and the J2 dashboard consume it (§XI.2.7 DD3).

**Consumed.**
- CT-290 (bound by §XI.2 at the end of edge stage S4).
- CT-293 (key-directory feed, deny channel and epoch channel; ADR-040 item 3).
- CT-294 (team standing).
- CT-045 (`Idempotency-Key`, validated and routed; the job runtime checks it).
- CT-047 (job concurrency counts and reservations).
- CT-226 (H2's admission signal; edge stage S2 never computes its own estimate of backend load, ADR-041 item 7).
- CT-372 (the price book, for `priceVersion` and lease sizing).
- CT-155 (the broadcast table, of which both key channels are instances; §VI.4).

**Emitted, part.** The request-level part of CT-018: content-free counters and latency histograms.

Field-level definitions are in §III.15 and the contracts register. They are not copied here.

### §XI.1.5 Data model

- **Money.** Integer micro-dollars (µ$) internally; dollars or cents only at the wire.
- **Clocks.** `t_req` (ingress), ledger commit time, and the event's `occurredAt` (the effect clock) (§III.4).
- **Directory and limits** (in-memory, regional, soft state).
  - The lookup index `lookupHash → credential` is replicated whole per gateway and holds hashes only.
  - `GcraCell` is keyed `(region, scope, id, class)`, with one theoretical-arrival time per cell. It is not durable, and losing it is safe.
  - `ConcurrencyLease` (synchronous classes) expires at deadline + 5 s.
- **Ledger** (home region, durable).
  - `CreditLot` is drawn soonest-expiring first.
  - `SpendLease {leaseId, scope ∈ team | key | job, holder, grantedMicros, consumedMicros, expiresAt, epoch}` is recorded before use. In `HOME_OUTAGE` mode it is recorded in the regional outage journal, which the home ledger replays by lease id (ADR-043 item 5, amending INV-146).
- **Metering** (regional).
  - `MeteringEvent` goes to a durable regional log, partitioned by team. It carries no request content.
  - `UsageAggregate` is keyed `(team, key, unit, priceId, region, priceVersion, hour)`, with a monotone `revision`.
  - Raw events are kept 190 days and aggregates 25 months. Dedup state covers 48 h.
  - Raw events stay in their region of origin (REQ-J1-25, kept as data minimisation). Per-key hourly aggregates and per-team hourly totals replicate to the home region as ids and numbers, so the home region serves CT-295 for teams whose traffic spans both regions (ADR-041 item 5, as amended by ADR-074).
- **Generated registries** (code, not data): `ErrorEntry {tag, status, retryClass, billable = false, lifecycle, serialisers}` and `LifecycleEntry`.

### §XI.1.6 High-level design

**Data flow.**
1. **Read, edge stages S0–S5.**
   - Edge stage S0 assigns the request id and `t_req`, applies size caps and redacts the path. Edge stage S0a applies the geo-block, and edge stage S1 matches the route.
   - Edge stage S2 sheds on gateway-local overload or H2's published signal (CT-226).
   - Edge stage S3a checks the credential's format and checksum without a lookup. Edge stage S3 does the HMAC lookup in the local index, then the deny channel.
   - Edge stage S4 checks team standing (`403 TEAM_BLOCKED`) and binds CT-290 (ADR-074 item 2 withdrew region-pinned keys and `REGION_MISMATCH`). Edge stage S5 parses and validates the request and its profile, beta tokens and data class.
2. **Read, edge stages S6–S9.**
   - Edge stage S6 runs the content-policy hook.
   - Edge stage S7 runs the network cell, then the key and team GCRA cells per class, and waits for at most `maxQueueMs`.
   - Edge stage S8 debits the estimate from the local `SpendLease`.
   - Edge stage S9 dispatches CT-287 with the remaining deadline.
3. **Read, edge stages S10–S11.** Edge stage S10 decorates the response (request id, region headers, queue headers, release token, deprecation, `costDollars`). Edge stage S11 emits one `MeteringEvent` and trues up the lease.
4. **Write (asynchronous).** Regional meter log → dedup over 48 h → hourly `UsageAggregate` upserts → CT-295 → billing outbox (CT-288). Inbound CT-289 updates the ledger and the limiter configuration.
5. **On demand.**
   - Lease-broker renewals for gateway nodes and job envelope chunks (CT-379).
   - Hourly and daily reconciliation, whose differences become `adjustment` events.

```
client ─TLS(in-region)─▶ GATEWAY node (stateless; per region)
  S0  id · t_req · caps · path redaction        S0a geo-block → 403 REGION_BLOCKED
  S1  route → 404 / 410                         S2  shed (local + CT-226) → 503
  S3a format/checksum → 401                     S3  HMAC lookup → deny channel → 401
  S4  team standing → 403 TEAM_BLOCKED  ── bind CT-290
  S5  parse · profile · data class → 400/403    S6  content policy → 403
  S7  network cell → key∧team GCRA → queue ≤ maxQueueMs | 429
  S8  spend gate (local SpendLease) → 402 | 503
  S9  dispatch CT-287 ─────────────▶ H2 serving · I4 jobs · C6 live fetch
  S10 decorate                    S11 MeteringEvent → regional log
side (region): key index + deny/epoch channels (CT-293) · limiter shards · lease broker
home:          credit ledger (CreditLot, SpendLease) ◀── broker; outage journal on HOME_OUTAGE
async:         meter log → dedup 48 h → UsageAggregate → CT-295 → outbox CT-288 ⇄ provider CT-289
```

```mermaid
flowchart TD
  C[client] --> S0[S0 id, caps, redaction] --> S0a[S0a geo-block] --> S1[S1 route] --> S2[S2 overload shed]
  S2 --> S3a[S3a format and checksum] --> S3[S3 HMAC lookup and deny channel] --> S4[S4 team standing; bind CT-290]
  S4 --> S5[S5 parse, profile, data class] --> S6[S6 content policy] --> S7[S7 network, key and team cells]
  S7 --> S8[S8 spend lease] --> S9[S9 dispatch CT-287]
  S9 --> H2[serving] & I4[job runtime] & C6[live fetch]
  S9 --> S10[S10 decorate] --> S11[S11 meter]
  KD[(key index and channels CT-293)] -.-> S3
  LIM[(limiter shards)] -.-> S7
  BR[lease broker CT-379] -.-> S8
  BR --> LED[(home credit ledger)]
  S11 --> LOG[(regional meter log)] --> AGG[dedup and hourly aggregates] --> RM[usage read model CT-295] --> OUT[billing outbox CT-288]
```

**Why this order** (`50_J1` §6.1; ADR-041 item 3).
- Edge stage S0 runs first, so every response, refusals included, carries `x-request-id`.
- Shedding (edge stage S2) precedes authentication, because rejecting must cost less than the work.
- Standing and data-class refusals (edge stages S4–S5) precede metering and parsing into logs.
- Validation (edge stage S5) precedes admission (edge stage S7), so an invalid request consumes no quota. This deliberately departs from Exa's unknown order (OQ-303).
- Admission precedes the spend gate.
- Metering (edge stage S11) follows the effect.

### §XI.1.7 Deep dives

**DD1 — Admission without a round trip.**
- *Discharges:* REQ-J1-03, REQ-J1-09, REQ-J1-11, REQ-J1-12, REQ-J1-13, REQ-J1-32. *Invariants:* INV-7 (named clocks: the SLO is measured from dispatch, the disclosed total from ingress), INV-8.
- **Cells.** Each class has two GCRA cells (key ∧ team) on in-region limiter shards. A cell holds one timestamp and is updated by compare-and-set. Because GCRA returns the exact admit time, queue-before-reject is a reserved slot plus a timer, bounded by `maxQueueMs`, and FIFO per cell.
- **Hot cells.** A cell above 200 decisions/s moves to 100 ms token leases.
- **Limiter outage.** The fallback is per-node cells at `rate / N` with at most 2× burst. Admission never becomes unlimited.
- **Two regions.** A team's limit is split by recent share, rebalanced every ≤ 10 s, with a per-region floor.
- **Open KE cursors** (O5 scenario review, O5-ke-query-16). Admission also limits each tenant's open Knowledge Engine enumeration cursors (CT-072), because an open cursor holds the KE's `K_floor` (`33_F5` D10, "J1 limits open cursors per tenant"; §III.9.2). Cursors are released through CT-072's `release(cursor)` at job cancel and at terminal, with expiry as the backstop (ADR-044 item 5). The caps are REQ-X10-10's (ADR-078 item 9; `70_X10` D9):
  - **Per job:** at most `ke_cursors_per_job_max` = 4 open CT-072 cursors; `33_F5` N17's planning value becomes an enforced cap.
  - **Per tenant:** at most 4 × the team's concurrency entitlement summed over the job kinds that open cursors (Agent active runs, Websets `maxConcurrent`, Agent Monitor runs): 200 at the default plan, with Agent active runs at 50 (§I.3.4; `H:ke_cursors_per_tenant_default`), which is 0.5% of the design cursor population (`H:ke_cursor_tenant_share`).
  - **What counts:** cursors the router holds state for: frozen ranked lists in the cursor store, and timestamp-pinned cursors, which enter `K_floor`. A keyset cursor that is only a MAC'd token holds nothing and is not counted. A cursor is counted at `open` and released at cancel and at terminal (ADR-044 item 5); its own validity is the backstop: a 15-minute idle TTL for frozen lists, the MVCC window (≈ 1 h) for timestamp pins (`33_F5` D10).
  - **Refusal.** An `open` over either cap returns `CURSOR_LIMIT_REACHED` on CT-072: internal, retryable, with `retry_after` = the time until the tenant's oldest held cursor expires. I4 treats it as backpressure inside the job's deadline; it is never a public error mid-job. At job start, when a team is at its cursor cap and the job kind enumerates, admission queues the job under `maxQueued`; only a full queue returns `429 CONCURRENCY_LIMIT_REACHED` with `Retry-After`, the code the reference documents for concurrency (§I.3.4). No new public error code is minted: the reference documents `429 CONCURRENCY_LIMIT_REACHED` for concurrency, and §I.2's clone-target precedence keeps the documented code (Q-44; ADR-042 item 1 as amended by ADR-076 item 7; O6-consistency-separation-2).
  - **Why a per-tenant cap when job concurrency already bounds cursors:** it counts leaked cursors that have not yet expired, so a release bug cannot let one tenant fill the cursor store (≈ 6.4 GB per region at 10⁴ open jobs × 4; alarm at 80%) or hold `K_floor`. *Rejected:* a flat per-tenant cap (unrelated to the plan bought), a per-job cap only (does not bound leaks), and reserving 4 cursors at every admission (wastes slots on runs that never enumerate). Ranked-cursor end and router loss are the KE's (ADR-079 item 5, §VII.5).
- **Decision.** Chose central cells plus hot-cell leases. *Switch when* the per-cell decision rate makes even leased shards hot, then lengthen the lease. *Deliberately not* a cross-region global counter.

**DD2 — Bounded spend.**
- *Discharges:* REQ-J1-15, REQ-J1-16, REQ-J1-17. *Invariants:* INV-6, INV-146 (as amended by ADR-043 item 5), INV-8.
- **Synchronous work** spends from a node-local lease of `L = max(1 s × max spend rate, $0.05)`, valid 30 s (PROPOSED, `50_J1` D6; OQ-304). Overspend per billing account is therefore at most Σ outstanding leases, which is seconds of spend rather than Exa's documented ≤ 5-minute lag.
- **Jobs** spend from rolling envelope chunks of ≤ 60 s of spend, granted by the same broker (CT-379). Each renewal re-reads the ceiling, the key budget, the team's available balance and any `exposed` clamp (ADR-043 item 1; ADR-040 item 2).
- **Home-region loss.** The region grants from a journalled outage allowance of min(cached balance, p95 hourly spend × `T_promote`). It returns `402` only when the cached balance is ≤ 0 and overage is off, and `503` otherwise.
- **Decision.** Chose leases plus reservations. *Switch when* a tenant needs zero-overshoot hard caps: route that tenant through synchronous reservations and accept the latency. *Deliberately not* a per-request ledger write.

**DD3 — Exactly-once metering over at-least-once delivery.**
- *Discharges:* REQ-J1-20, REQ-J1-21, REQ-J1-23, REQ-J1-25, REQ-J1-30. *Invariants:* INV-16, INV-10.
- **Ids.** Event ids are deterministic: the synchronous formula, or the job-step formula of ADR-045 item 2. Aggregation dedupes on `eventId` over 48 h and upserts hourly with a monotone `revision`. Late events are quarantined and turned into `adjustment` events, never edits.
- **Log outage.** A node spools ≥ 1 h. When the spool is full it sheds billable classes with `503`, because no billable work is served unmetered.
- **Content.** Telemetry and CT-018 carry no query text, URL or free-text attribution. Attribution headers map to an enumerated allow-list.
- **Decision.** Chose the regional log plus idempotent aggregation. *Switch when* never for per-request export, since the provider sees per-team hourly lines only.

**DD4 — Verify without disclosing; revoke in seconds.**
- *Discharges:* REQ-J1-04, REQ-J1-05. *Invariants:* INV-6, INV-147.
- **Verification.** The fleet holds only `lookupHash = HMAC(k_lookup_v, secret)` (ADR-040 items 4–5). Secrets are ≥ 160-bit random strings, so a fast keyed hash is right and a password hash would only add a CPU-denial vector.
- **Revocation channels.** A *deny channel* carries refusal-class changes (revoke, revoke-previous, delete, `TEAM_BLOCKED`, `exposed` with its allowance and `revoke_deadline`). It is polled every ≤ 2 s and checked after the index lookup, for ≤ 10 s p99 in every region. An *epoch channel* carries every other change, for ≤ 60 s p99 (ADR-040 item 3).
- **Partitions.** Deny entries are add-only in any region and removed only by the home control plane. Adds merge by union on heal.
- **Decision.** Chose two channels. *Switch when* a regulated tenant needs instant revocation: move to short-lived signed principals. *Deliberately not* one 2 s channel for every change.

### §XI.1.8 Trade-offs & alternatives

| Concern | Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|---|
| Limiter algorithm | **GCRA** · token bucket · sliding window · fixed window | GCRA keeps one field per cell and gives the exact wait time that queue-before-reject needs. A token bucket is the same policy in two fields. A sliding window only estimates. A fixed window bursts 2× at its edges | — | — (`50_J1` D3) |
| Limiter topology | **central cells + hot-cell leases** · central-only · divide-by-N | Central-only puts an RPC on every decision and makes shards hot. Divide-by-N breaks small limits, so it is the outage fallback only | lease contention grows | — |
| Spend | **leases + job reservations** · per-request debit · post-hoc | A debit needs a cross-region serialisable write per request. Post-hoc overshoot is lag × rate | hard caps are contracted | ADR-043 |
| Meter transport | **regional log + idempotent aggregation** · synchronous insert | A synchronous insert couples the request path to a database | — | ADR-045 |
| Billing export | **per-team hourly lines with delta revisions** · per-request events | Per-request export exceeds a provider's ingestion and cardinality limits | — | — (`50_J1` D8) |
| Error bodies | **per-surface envelopes from one registry** · RFC 9457 | RFC 9457 breaks `compat` | a dated breaking version exists | ADR-041 |
| Versioning | **profiles + lifecycle + dated beta tokens** · path versions · dated account pinning | Path versions diverge from Exa. Account pinning is machinery for breaking changes that are not planned | the first planned breaking change | ADR-042 |
| Revocation | **deny channel ≤ 10 s + epoch channel ≤ 60 s** · one 60 s channel · one 2 s channel for all | One slow channel leaves an exposed key unclamped for a minute. One fast channel polls everything at 10⁶ keys for no benefit | — | ADR-040 |
| Missing key | **`401 INVALID_API_KEY`** · Exa's keyless `402 X402_*` | Keyless payment is a non-goal. This is a registered compatible delta (CF-154) | keyless payment enters scope | ADR-042 |

### §XI.1.9 Failure modes & drills

| Fault | Detection (§XI.1.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A limiter shard dies at peak | shard health; fallback-admission counter | per-node `rate / N` with ≤ 2× burst; the shard restarts empty (empty = admit) | INV-8 (bounded, declared) | J1-FD-1 |
| A hot tenant on one shard | per-cell decision rate > 200/s | the cell moves to 100 ms leases | — | J1-FD-2 |
| A `503` retry storm | `503` rate; retry ratio | `Retry-After`; jittered SDK backoff (REQ-A8-02); edge stage S2 sheds before authentication | a shed request did no work | J1-FD-3 |
| The key feed stalls for 10 min | epoch age > 10 s alarm | serve from the snapshot; the deny channel still flows | INV-6 | J1-FD-4 |
| The ledger is partitioned from a region | lease-renewal failures | run to lease expiry, take one grace lease, then `HOME_OUTAGE` allowance; `402` only at a cached balance ≤ 0 | INV-6, INV-8, INV-146 | J1-FD-5 |
| The meter log is unavailable | spool fill; emit latency | spool ≥ 1 h, then shed billable classes with `503` | INV-6, INV-16 | J1-FD-6 |
| Duplicate emission after a crash | dedup hit rate | dedup on `eventId` | INV-16 | J1-FD-7 |
| Events later than 48 h | quarantine count | reconcile; `adjustment` event | INV-16 | J1-FD-8 |
| The billing provider is down for 24 h | outbox depth | drain on recovery; corrections within 30 days; admission unaffected | INV-16 | J1-FD-9 |
| A leaked data-plane key | scanner intake hit (§XI.2) | `exposed`: clamp via the deny channel ≤ 10 s, revoke at 1 h (Q-39(b); ADR-040) | INV-6, INV-146 | J1-FD-10, J2-FD-6 |
| A deploy changes the `eventId` derivation | daily raw-vs-aggregate step change | roll back; replay with the versioned derivation | INV-16 | J1-FD-11 |
| Withdrawn (Q-43(c)) | — | — | — | J1-FD-12 |
| Home lost during a Websets run | broker loses the home ledger | `HOME_OUTAGE` journal, then replay and reconciliation | INV-146 | the K2 catalogue entry of ADR-073 item 5 (id assigned by K2, CT-360) |
| A release bug leaks KE cursors at job terminal | open cursors with a terminal owner job; `cursor_limit_refusals` per tenant | the tenant reaches its cap and new enumerating jobs back off, then queue; expiry reclaims every leaked cursor within its validity bound; fix the release | INV-6 | J1-FD-13 (`70_X10` D9) |

### §XI.1.10 Evolution

| Stage | Shape |
|---|---|
| **v0** (S0, one host) | One process. In-process GCRA cells, exact on one node. The lease API exists with a single holder. Events go to a local table with an hourly roll-up. Credits are set by an admin call |
| **C0 build** | Stateless gateway nodes ×3 and limiter shards ×3. Leases on in one region. Regional log and stream aggregation. Usage export and credit import |
| **C1** (S4) | ZDR-safe attribution enums, the network abuse cell, synchronous in-flight limits, entitlement changes |
| **Second region** (S5) | Team-affinity routing (REQ-X7-02), the per-region quota split, a lease broker per region, raw events in region, the `HOME_OUTAGE` allowance |
| **Design point** | A small fleet of ≥ 3 nodes per region, hot-cell leases, an overshoot bound of a few seconds of spend |
| **10×** | Nodes, shards and log partitions scale linearly. The lease size per node is unchanged, and the export stays per-team hourly |

**Deliberately not built, at any scale.**
- A per-request ledger write.
- A global cross-region rate counter.
- Per-request billing export.
- Dated account pinning (until a breaking change is planned).
- Any change to the stage order or the wire contract.

### §XI.1.11 Observability & evaluation

- **Metrics.**
  - Admission latency for edge stages S0–S8 per class (REQ-J1-03).
  - Queue delay and the queued fraction.
  - The 429/402/503 mix per tag.
  - Fallback-admission and over-admission counters (REQ-J1-11, REQ-J1-12).
  - Deny-channel age and epoch age per gateway (REQ-J1-05).
  - Lease grants, renewals, outstanding leases and overshoot per billing account (REQ-J1-15).
  - `GET /credits` staleness (REQ-J1-17).
  - Spool fill and meter emit latency (REQ-J1-21).
  - Dedup hit rate, quarantine count and reconciliation deltas (REQ-J1-20, REQ-J1-22).
  - Trigger rates of every limiter, shedder and spend gate (REQ-J1-32).
  - A ZDR content scan of telemetry (REQ-J1-30).
  - `ke_cursors_open{tenant}`, `cursor_limit_refusals` and cursor-store fill, alarmed at 80% (REQ-X10-10).
- **SLIs.** The interactive availability and latency SLIs, measured from dispatch, are §XII.2's. Lanes are not applicable here: the shell is on no freshness lane (§III.5).
- **K1 gate class.** Gateway route versions pass class **N** (numerical equivalence: a route canary, CT-308; ADR-065 item 4). No other shell artifact is quality-bearing. The shell's release gates are the `compat` conformance diff (INV-18, §XI.2) and the ZDR canary audit (REQ-J2-08).

### §XI.1.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test level (§XV.5) |
|---|---|---|---|---|
| REQ-J1-01 | S0 | fuzz over every edge stage's refusal → no response lacks `x-request-id` | deterministic | L1 property |
| REQ-J1-02 | S0 | trace of `TEAM_BLOCKED` requests → zero meter events, zero parsed-body logs | deterministic | L4 |
| REQ-J1-03 | S8 (profile at S0) | S0: load run at `H:ext_peak` (15 req/s) with a dependency tracer → p50/p99 within bounds, zero cross-region calls; S8: the same run at 10,000 req/s | deterministic | L7 |
| REQ-J1-04 | S0 | static permission audit + memory dump of a gateway node → no plaintext secret, no unseal permission | deterministic | L0 + L4 |
| REQ-J1-05 | S0 (cross-region clause at S5) | S0: revoke, then request in the region → refused ≤ 10 s p99; S5: the same in each region | deterministic | L3 (virtual clock) + L7 |
| REQ-J1-06 | S0 | the rotation sequence as a contract test → exact statuses and `publicId` stable | deterministic | L2 |
| REQ-J1-07 | S0 | read-back → one audit record per read; `extended` schema omits both fields | deterministic | L2 |
| REQ-J1-08 | S0 | per-class conformance against the documented limit table → pass | deterministic | L2 |
| REQ-J1-09 | S0 | burst test → FIFO order, `maxQueueMs` bound, `Retry-After ≥ 1` | deterministic | L1 property |
| REQ-J1-10 | S0 | metric-catalogue lint → every latency metric names its start event | deterministic | L0 |
| REQ-J1-11 | S8 (sim S0) | fault injection at N = 3 → over-admission ≤ 2× | deterministic | L3 |
| REQ-J1-12 | S8 (sim S0) | hot-tenant load → over-admission ≤ one lease per node per lease period | deterministic | L3 + L7 |
| REQ-J1-13 | S5 | two regions with a traffic shift → convergence ≤ 10 s | deterministic | L3 |
| REQ-J1-14 | S0 (job-concurrency clause at S3) | S0: crash while holding a lease → lease expires; S3: a 51st run → refused in I4's create transaction | deterministic | L3 |
| REQ-J1-15 | S0 | concurrent overspend at N gateway nodes → overspend ≤ Σ outstanding leases | deterministic | L3 |
| REQ-J1-16 | S0 | partition test → `503`, never `402`, while the cached balance is > 0 | deterministic | L3 |
| REQ-J1-17 | S0 | ledger unit tests; staleness probe → ≤ 60 s | deterministic | L1 + L7 |
| REQ-J1-18 | S0 | duplicate emission; ZDR scan → one aggregate count; zero content | deterministic | L3 |
| REQ-J1-19 | S0 | disconnect at each SSE stage → exactly one billable stage | deterministic | L4 |
| REQ-J1-20 | S0 | replay one day's log twice → identical aggregates | deterministic | L4 replay |
| REQ-J1-21 | S0 | log-outage drill J1-FD-6 → no unmetered billable response | deterministic | L7 drill |
| REQ-J1-22 | S0 | injected discrepancies → corrected by `adjustment` events only | deterministic | L4 |
| REQ-J1-23 | S0 | usage-schema contract test; retention check → pass | deterministic | L2 |
| REQ-J1-24 | S0 | at-least-once delivery both ways → no duplicate effect | deterministic | L3 |
| REQ-J1-25 | S5 | cross-region transfer audit of the meter log → no raw event leaves its region | deterministic | L4 |
| REQ-J1-26 | S0 | route-status lint over the generated spec → zero undeclared statuses | deterministic | L0 |
| REQ-J1-27 | S0 | keyless request → `401 INVALID_API_KEY` | deterministic | L2 |
| REQ-J1-28 | S0 | per-profile headers on Find Similar → exact forms | deterministic | L2 |
| REQ-J1-29 | S4 | header parse against draft-12 examples → pass | deterministic | L1 |
| REQ-J1-30 | S0 | ZDR scan with PII-bearing headers → zero hits | deterministic | L4 |
| REQ-J1-31 | S4 | single-source flood → `429` from the network cell before team cells | deterministic | L4 |
| REQ-J1-32 | S0 | config test toggling each gate → each has a kill switch and a trigger metric | deterministic | L1 |
| REQ-A8-14 | S0 | response-schema allow-list test → no internal field emitted | deterministic | L2 |
| REQ-X10-10 | S3 | drill J1-FD-13: one tenant's release failure → its jobs back off and queue; other tenants' p95 time-to-first-item moves < 20%; every leaked cursor reclaimed within its validity bound | deterministic | L3 (virtual clock) + L7 drill |

No acceptance hook in this section names a fixture, so no fixture id applies (REQ-X4-23).

**Part XIII walk REQs that exercise this section:**
- REQ-X1-01;
- REQ-X1a-08 (walk (a), hop 20, §XIII.1);
- REQ-X1c-02, REQ-X1c-03, REQ-X1c-05, REQ-X1c-07, REQ-X1c-18 and REQ-X1c-19 (walk (c), hops A1, B1 and B6, §XIII.3).

**Hardening hook** (`61_X4` §5.5, J1 row; §XV.3).
- **Day-one hook:** the lease API with a single holder.
- **Configured off at v0:** stateless multi-node gateways, limiter shards and real leases.
- **Simulation proof (N ≥ 2):** three gateway nodes holding leases, asserting the overshoot bound (INV-146).
- **Cashed in:** S8 (scale-out) and S5 (the second region).

### §XI.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-053, S-054, 2026-11-29): team-wide limits per endpoint class, per-key limits that only go lower, Agent starts counted twice, polling exempt, a balance that lags usage by up to 5 minutes (CL-628, CL-630).
> - **UNKNOWN** (`50_J1` §8, 2026-11-29): the limiter algorithm, spend enforcement, the metering pipeline, and whether validation precedes admission (OQ-303).

## §XI.2 Developer surfaces and tenancy

### §XI.2.1 Problem & product contract

- **In scope.**
  - The tenant model and the one `TenantContext` (CT-290), bound once per request.
  - The key lifecycle (`active → exposed → revoked → deleted`, Q-39(b)) and the key-directory feed (CT-293).
  - The single OpenAPI source and everything generated from it (CT-291): bundles, validation tables, SDKs, MCP tool schemas and docs.
  - The stateless MCP adapter (CT-296) and the admin API with its pure-client dashboard.
  - Data-handling classes and the sink registry (CT-292), tenant isolation and thin abuse controls.
  - The OpenAI-compatible façades (SC-034; C3, `stage: S7`; depth "thin", §I.8; owner J2 per `11_B1` SC-B1-34): `/chat/completions` → Answer and `/responses` → Agent, mapped as §I.6.14 states (`11_B1` §4.14). They are route-level shape mappings onto §X.1 and §X.2; no engine behaviour is added. REQ-X9-28 and REQ-X9-29 (§XI.2.2) state them with per-endpoint conformance against the official OpenAI SDKs, and §XI.2.4 holds the map, ignore and refuse lists (ADR-077 item 12; `69_X9` §2).
  - Tenant-private corpora (SC-031; C3, `stage: S7`; depth "full"): §XI.3. This section supplies their tenancy hooks: `corpus_grants` in CT-290, the `corpus:<id>:read|write` key scopes and `defaultCorpora` in CT-052, the content class `tenant_corpus` in CT-292, and the leak-channel registry (ADR-077 item 5).
- **Out of scope.** Members, roles and invitations before C3. Invoices. A keyless tier (non-goal). Key custody (§XII.3). Admission and metering (§XI.1).
- **Assumptions.** One home region writes keys. No team is pinned to a region; the front door routes by team affinity (REQ-X7-02; CT-390; ADR-074).
- **The hard part.** Making isolation and ZDR mechanical properties of one bound context and one generated contract, rather than code-review promises.

It serves §I.6.11 (MCP), §I.6.12 (SDKs) and §I.6.13 (keys, quotas and compliance profiles).

### §XI.2.2 Requirements

**Functional (top three first: bind once, tenant-keyed storage, the key format).**

- **REQ-J2-01 (MUST, C0)** `stage: S0` The gateway binds exactly one TenantContext (CT-J2-01 [CT-290]) per request at ingress, from the credential only. Services reject a context not issued by the gateway or the job runtime. *Acceptance:* a test that forges a context header gets 401; the trace shows one binding per request. *(source: `51_J2`; ADR-041)*
- **REQ-J2-02 (MUST, C0)** `stage: S0` Every tenant-scoped storage key (job, event, item, idempotency, webhook, cursor, tenant-dependent cache entry, coalescing key) includes the `team_id` from the bound context, and access goes through an API that takes the context. *Acceptance:* a static check finds no tenant-store access taking a raw `team_id`; a cross-tenant fuzz test returns zero foreign rows. *(source: `51_J2`; ADR-041)*
- **REQ-J2-03 (MUST, C0)** `stage: S0` API key secrets use the point 4 [ADR-040 item 4] format. They are stored for authentication only as an HMAC, with a sealed copy for `compat` read-back unless the team opted out. They are never accepted in a URL, except the `compat` admin `id` parameter. *(text as amended by ADR-040 item 5)* *Acceptance:* key-lifecycle tests; a gateway test that a secret in a path is a 400 and is never logged. *(source: `51_J2`; ADR-040)*
- **REQ-J2-05 (MUST, C0)** `stage: S0` One OpenAPI source generates the `compat` and `extended` bundles and the gateway validation tables. Every schema property carries `x-<P>-content-class`, and the build fails on a property without one. *Acceptance:* the CI lint; the `compat` diff against the pinned Exa spec (INV-18). *(source: `51_J2`; ADR-042)*
- **REQ-J2-06 (SHOULD, C1)** `stage: S4` SDKs and MCP tool schemas are generated from the same source, and SDKs report the bundle sha in `x-<P>-sdk-spec`. *Acceptance:* a drift test that regenerates from source and finds no diff; the K2 dashboard of SDK spec shas. *(source: `51_J2`; ADR-042)*
- **REQ-J2-10 (SHOULD, C1)** `stage: S4` The MCP adapter is stateless and implements §5.4 [§XI.2.6] steps 1–7: idempotency key `H(team, client, JSON-RPC id, canonical args)`; run id first; a stream close cancels only the wait; explicit cancel via `action: "cancel"`; `Origin` validated. *Acceptance:* FD-5 [J2-FD-5] (kill mid-call, no duplicate run); a stream-close test (the run continues); an `Origin` test (403). *(source: `51_J2`; ADR-042)*
- REQ-J2-12 — withdrawn (Q-43(c), EU de-scope; ADR-074 item 7). Listed in §0.2; not defined.
- **REQ-J2-15 (MUST, C1)** `stage: S4` The admin API is a separate surface authenticated by service keys (`admin:*`) or dashboard sessions. Data-plane keys get 403 on it. The dashboard uses only public admin API operations. *Acceptance:* an authorisation matrix test; a check that the dashboard's network calls are all in the admin OpenAPI. *(source: `51_J2`; ADR-041)*
- **REQ-J2-17 (SHOULD, C1)** `stage: S4` A signed secret-scanning intake verifies the provider's signature over the raw body. On a directory hit it marks the key `exposed`, notifies the owner, and revokes after 1 h (PROPOSED), or immediately for service keys. *Acceptance:* FD-6 [J2-FD-6]; a forged-signature test with no state change. *(source: `51_J2`; ADR-040)*
   - *Amended by ADR-040 (item 1):* a spend spike while `exposed` (K3's `exposed_spike_rule`) and a service-key leak revoke at once; `revoke_deadline = t_exposed + 1 h` is data on the credential record and on the deny-channel entry.
- **REQ-J2-18 (MUST, C0)** `stage: S0` Team standing (CT-J2-05 [CT-294]) drives `403 TEAM_BLOCKED` on every key. Refusals record only a classifier verdict, a content hash and a timestamp in every data class. *Acceptance:* the refusal fixture (REQ-B1-57); a ZDR test proving no refused content is retained. *(source: `51_J2`)*
- **REQ-J2-21 (SHOULD, C1)** `stage: S4` Webhook endpoint URLs pass the Contents SSRF guard at registration and at every delivery. Redirects are not followed, and endpoints are capped per team. *Acceptance:* SSRF fixtures (private ranges, metadata IPs, a redirect to private). *(source: `51_J2`)*
- **REQ-J2-22 (MAY, C3)** `stage: S7` Enterprise-managed MCP authorisation (ID-JAG exchange) maps an IdP-asserted member to their team through the same principal exchange as REQ-J2-11, and never creates accounts. *Acceptance:* an unprovisioned-member test that is refused. *(source: `51_J2`)*
- **REQ-X9-28 (SHOULD, C3)** `stage: S7` `POST /chat/completions` is a façade over Answer per §2.1 [§XI.2.4, the `/chat/completions` table]. It covers authentication (Bearer or `x-api-key`), model aliases, the `messages` mapping, `text`, `user`/`safety_identifier` → `userIdentifier`, `response_format` → `outputSchema`, `stream` as `chat.completion.chunk` frames ending with `data: [DONE]`, and citations in `choices[0].message.citations`. Fields on the ignore list are listed in `x-<P>-ignored-fields`, and any other unmapped field is `400` with `error.param` naming it. It bills `answer.request{model}` at the search rate class. *Acceptance:* **per-endpoint conformance** with the official OpenAI Python and JS SDKs:
  - a non-streaming call, a streaming call and a `text: true` call;
  - one call per refused field (400 naming it) and one per ignored field (header lists it);
  - a response-schema validation against the pinned OpenAI shape.

  *(source: `69_X9` §2.1; ADR-077 item 12)*
- **REQ-X9-29 (SHOULD, C3)** `stage: S7` `POST /responses`, `GET /responses/{id}` and `POST /responses/{id}/cancel` form a façade over Agent per §2.2 [§XI.2.4, the `/responses` table]. It covers `input`/`instructions`, `reasoning.effort` → `effort` (synchronous `high`/`xhigh`/`ultra` → 400), streaming with `sequence_number` ending at `response.completed` without `[DONE]`, `background` with poll and cancel, `previous_response_id` → `previousRunId`, `text.format` → `outputSchema`, the status mapping, and no `budget` field. It uses the same ignore and refuse rule, and bills Agent units at the agent rate class. *Acceptance:* **per-endpoint conformance** with the official SDKs:
  - one synchronous `low` run and one synchronous `high` run (400);
  - a streaming run whose events have monotonic `sequence_number`;
  - a background run, polled to completion, plus a background run cancelled;
  - a `previous_response_id` continuation;
  - one call per refused and per ignored field.

  *(source: `69_X9` §2.2; ADR-077 item 12)*
- **REQ-A8-13 (MUST)** `stage: S4` — stage derived: the MCP adapter is C1 (`51_J2` §10; §I.6.11). The clone's MCP surface provides `web_search`, `web_fetch` and `agent_run` by default and an opt-in advanced search, with the read-only/idempotent annotations and the input schemas in the catalogue table [§I.6.11]. Tool selection is by URL parameter, and legacy names are accepted as aliases. *Acceptance:* `tools/list` golden. *(source: `09_A8`)*
- **REQ-A8-02 (SHOULD)** `stage: S4` — stage derived: the generated SDKs are C1 (`51_J2` §10). The reference SDK retries only 429 (honouring `Retry-After`), 503 and 504, with jittered exponential backoff and a bounded number of attempts. It never retries any other 4xx, and never retries a job create without an idempotency key. *Acceptance:* SDK unit tests over a fault-injecting double. *(source: `09_A8`)*
- **REQ-A8-07 (SHOULD)** `stage: S4` — stage derived: the generated SDKs are C1 (`51_J2` §10). The reference SDK accepts an API-key provider function, called per request, to support rotation without restarting the client. *Acceptance:* rotation test. *(source: `09_A8`)*

**Non-functional.**

- **REQ-J2-04 (MUST, C0)** `stage: S0 (cross-region clause at S5)` — override: its acceptance needs a second region (§0.1.4). Key revocation, deletion, revoke-previous and team blocking take effect in every region within 60 s p99 (PROPOSED) via a monotone directory epoch (CT-J2-04 [CT-293]). Durable jobs revalidate the key's state and the team's standing before each step. *Acceptance:* the revocation-latency test across regions; drill FD-2 [J2-FD-2]. *(source: `51_J2`; ADR-040)* → §XI.2.7, §XI.2.9, §XI.2.11
   - *Amended by ADR-040 (item 3):* the 60 s p99 bound applies to epoch-channel changes (create, rotation, metadata, `rateLimit`, `budgetCents`, plan, quotas). Revocation-class changes (revoke, revoke-previous, delete, `TEAM_BLOCKED`, `exposed`) move to the deny channel and REQ-J1-05's 10 s p99 bound.
   - *Amended by O4 review (O4-consistency-5):* at S0 the acceptance is the single-region revocation-latency test and drill J2-FD-2; the across-regions run is the S5 clause. The directory epoch exists from S0.
- **REQ-J2-07 (MUST, C1)** `stage: S4` Under the `zdr` data class, no `content`-class field persists past the request lifetime in any sink, except (i) the exact-repeat result cache with TTL ≤ 60 s and (ii) a terminal job output held encrypted until first retrieval or ≤ 1 h (PROPOSED). The features in §5.7 [§XI.2.7] are refused with B1's statuses. *Acceptance:* the profile-by-option matrix; REQ-J2-08. *(source: `51_J2`; ADR-045, ADR-047)* → §XI.2.7, §XI.2.9, §XI.2.11
   - *Amended by ADR-045 (item 6):* the terminal job-output hold is 10 min after the job reaches a terminal state (not ≤ 1 h); encrypted per-job intermediate state is crypto-shredded at terminal + 10 min (G2 took this default (Q-43(e)); OQ-286).
   - *Amended by ADR-033 item 2 and ADR-045 §6 (O4 review, O4-consistency-1):* exception (i) does not apply: ZDR requests never populate or hit the exact-repeat result cache (§IX.2.5; REQ-I1-30). Exception (ii) is the 10-minute terminal hold of REQ-K3-17 (§XII.3), as the ADR-045 item 6 bullet above states.
   - *Amended by O6 review (O6-consistency-separation-11; REQ-X9-19; ADR-077 item 8; `69_X9` D8):* exception (iii): content of class `tenant_corpus` that a ZDR team uploads persists in that team's corpus stores until deleted (REQ-X9-19). `tenant_corpus` is a class distinct from `content` (CT-292, §III.15.5), so this rule, which governs `content`, does not reach those corpus stores. Queries over corpora stay under it (no result cache, no stored events).
- **REQ-J2-08 (MUST, C1)** `stage: S4` A canary audit runs continuously in every region. It issues ZDR requests carrying unique tokens and scans every registered sink, object-store prefix and backup index. Any hit fails the release gate and pages. *Acceptance:* a seeded-leak test proves the audit detects a planted token. *(source: `51_J2`)* → §XI.2.7, §XI.2.9, §XI.2.11
   - *Amended by O4 review (O4-consistency-13):* REQ-K2-09 (§XII.2) is the canary harness and REQ-J2-08 is its ZDR population; the ZDR canary runs from S4 (ZDR is C1, SC-019), on the harness that exists from S0.
   - *Amended by O6 review (O6-consistency-separation-11):* for a ZDR team that holds corpora, the scan excludes that team's own corpus stores, where its uploads persist by contract (REQ-X9-19; CT-292). Every other sink, prefix and backup index is scanned as before, and REQ-X9-10's cross-tenant canary covers the corpus stores against other teams.
- **REQ-J2-09 (MUST, C1)** `stage: S4` Sinks register `(id, region, max retention, accepted content classes)`. The emit libraries deliver a field only to sinks accepting its class under the tenant's data class. Raw logging that bypasses the libraries is lint-banned in services. *Acceptance:* a unit test with an unregistered sink receiving nothing tagged; the lint. *(source: `51_J2`)* → §XI.2.7, §XI.2.9, §XI.2.11
- **REQ-J2-11 (MUST, C2)** `stage: S6` The MCP adapter never forwards client-presented OAuth tokens to the core API. It exchanges them for an internal principal with a lifetime ≤ 5 min (PROPOSED), validates audience per RFC 8707, and publishes RFC 9728 metadata. *Acceptance:* a test that the core API receives no `Authorization` header from the adapter; an audience-mismatch test. *(source: `51_J2`; ADR-042)* → §XI.2.7, §XI.2.9, §XI.2.11
- REQ-J2-13 — withdrawn (Q-43(c), EU de-scope; ADR-074 item 7). Its topology half lives in ADR-002 D1 and in REQ-C6-12 as amended (§IV.6). Listed in §0.2; not defined.
- **REQ-J2-14 (SHOULD, C1)** `stage: S4` ZDR teams contribute only content-free counters to CT-018. Standard teams' URL demand enters CT-018 only when at least k distinct teams requested the URL (k ≥ 3, PROPOSED). *Acceptance:* a CT-018 producer test with one-team URLs absent. *(source: `51_J2`)* → §XI.2.7, §XI.2.9, §XI.2.11
- **REQ-J2-16 (SHOULD, C1)** `stage: S4` The usage read model (CT-J2-06 [CT-295]) serves per key × price × hour aggregates for 180 days, with no content. *Acceptance:* a lookback test (> 180 days → 400). *(source: `51_J2`; ADR-041)* *Rewritten by ADR-041 item 5 and ADR-074 item 7* → §XI.2.7, §XI.2.9, §XI.2.11
- **REQ-J2-19 (SHOULD, C1)** `stage: S4` Tenant-scoped stores encrypt payloads under a per-team data key wrapped by a per-region master key. Deleting a team destroys its data key. *Acceptance:* a crypto-shred test proving a deleted team's job outputs are undecryptable from a backup. *(source: `51_J2`)* → §XI.2.7, §XI.2.9, §XI.2.11
- **REQ-J2-20 (SHOULD, C1)** `stage: S4` Result-cache keys are built only by a function of the request's normalised form, the read set and the TenantContext's response-dependency set. A property test asserts that contexts differing in data class, region, plan-gated fields or overlay never share a key. *Acceptance:* the property test; the FD-7 [J2-FD-7] sampler in production. *(source: `51_J2`)* → §XI.2.7, §XI.2.9, §XI.2.11

### §XI.2.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|---|
| External requests, peak | 10,000 | req/s · all regions | derived (E5) | authentication is a local lookup, never a remote call | `H:ext_peak` · design point |
| `lite` p99 target | 600 | ms · server-side | role target (E5) | tenant-context resolution has to be negligible, so the directory is replicated whole | `H:slo_lite_p99` · all scenarios |
| Primary-region share | 0.85 | fraction of requests | hypothetical | a read region carries about a sixth of traffic, so its key check is regional | `H:region_share_primary` · design point |
| Read regions | 2 | regions | E5 on E1 | the directory feed is needed from the second region (us-east4) | `H:regions_read` · design point |
| API keys | 10⁶ | keys · all states | hypothetical | about 0.5 GB per replica, kept in memory (ADR-041 item 6) | `H:api_keys_total` · design point |
| Agent runs started | 2 | runs/s | derived (E5) | the MCP adapter holds tens of concurrent waits, not sessions | `H:agent_runs_per_s` · design point |
| Result cache per region | 35.5 | GB | derived (E5) | the tenant dimensions in its key matter more than its size | `H:result_cache_bytes` · design point |

**Not worksheet lines.** `teams_active`, the MCP share and the gateway process count stay hypotheticals in `51_J2` §2 (A-J2-1…4). DI-402 is applied only in part. ADR-041 item 6 replaces A-J2-4's process count with `gateway_nodes_region` × `gateway_procs_per_node`, which are not yet worksheet rows. No decision here depends on them.

### §XI.2.4 Interfaces / API

**Core entities.**
- `Team`: data class, plan, standing (no team region; routing is by team affinity, ADR-074).
- `ApiKey`: a stable `publicId` and one credential generation per secret, with state `active | exposed | revoked | deleted`.
- `TenantContext` (CT-290).
- `SinkRegistration`: `(id, region, max retention, accepted content classes)`.
- `OAuthGrant` (C2).

**Produced.**
- CT-290 `TenantContext`, bound at the end of edge stage S4. Its fields are those of ADR-041 item 2: it carries `credential_generation`, never the secret, and is signed whenever it crosses a process boundary.
- CT-291, the OpenAPI source and generated bundles.
- CT-292, the data-handling policy and sink registry.
- CT-293, the key-directory feed: a deny channel and an epoch channel, both instances of CT-155.
- CT-294, team standing and abuse actions.
- CT-296, the MCP adapter contract (refines CT-050).
- CT-046, the list envelope and cursor.
- CT-050, CT-051 and CT-052: the MCP, SDK and team-keys surfaces, whose wire is §I.6.11–§I.6.13.

**Consumed.**
- CT-041 and CT-042 (§XI.1).
- CT-295, the usage read model, owned by J1 and exposed by the admin API.
- CT-065, the read-set token: region-scoped and never authorising.
- CT-071, the deny epoch, at the region-local live-fetch cache.
- CT-018, to which this section applies the ZDR and k-anonymity filters.
- CT-060, webhook delivery: SSRF guard and per-team cap.

**OpenAI-compatible façades** (SC-034, C3, `stage: S7`; REQ-X9-28, REQ-X9-29; ADR-077 item 12; `69_X9` §2). The façades are route-level shape mappings onto §X.1 (Answer) and §X.2 (Agent). They add no engine behaviour, and they bill and rate-limit as the surface they map to: the search class for `/chat/completions` and the agent class for `/responses` (`03_A3` rate table). Authentication accepts `Authorization: Bearer` and `x-api-key` (§I.6.13; `69_X9` F3). Per-key `defaultCorpora` apply. The `extended` fields `corpora` and `includePublic` are accepted top-level (the OpenAI SDKs' `extra_body` merges them there). CT-X9-4 (`/chat/completions`, owner I1) and CT-X9-5 (`/responses`, owner I4) are the contracts; J2 owns the routes and their conformance.

*The default rule.* A request field is one of three kinds:
- **mapped**, onto the engine;
- **accepted and ignored**, listed in the response header `x-<P>-ignored-fields`. Headers are open in both profiles, so the ignore is loud (INV-8) without touching the OpenAI body shape;
- **refused**, with `400` naming it in `error.param`.

A field on neither list is refused. OpenAI's API adds fields often, so refusing by default fails loud instead of silently ignoring a semantic the client relies on. Documented reference behaviour is `compat` (`69_X9` F3); undocumented choices are declared and governed by ADR-076 item 7's precedence rule.

*`POST /chat/completions` → Answer (§I.6.4).*

| OpenAI field | Disposition |
|---|---|
| `model` | mapped. Answer's model set with reference aliases: `exa` (documented, `69_X9` F3), `exa-pro`, `exa-research`, `exa-fast` → `standard`, `pro`, `research`, `fast`. Anything else → 400 |
| `messages` | mapped. `system` and `developer` → `systemPrompt`, concatenated in order. The **last** `user` message → `query`. Earlier user and assistant turns → conversation context for synthesis only, ≤ 8 KiB (PROPOSED); over that → 400 naming `messages`. Non-text content parts → 400 |
| `stream` | mapped. Answer SSE becomes `chat.completion.chunk` frames (`choices[0].delta.content`), then a final chunk with `finish_reason: "stop"`, then `data: [DONE]` (`69_X9` F4) |
| `text` (top-level / `extra_body`) | mapped to Answer `text` (`69_X9` F3) |
| `user`, `safety_identifier` | mapped to `userIdentifier` |
| `response_format: {type: json_schema}` | mapped to `outputSchema` (Answer's budget check applies; `message.content` is the JSON string). Declared behaviour; the reference page is silent (`69_X9` F3) |
| `stream_options.include_usage` | mapped: a final usage chunk with the synthesis stage's token counts (`69_X9` F4) |
| `temperature`, `top_p`, `max_tokens`, `max_completion_tokens`, `presence_penalty`, `frequency_penalty`, `seed`, `stop`, `n: 1`, `store`, `metadata`, `service_tier`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `reasoning_effort`, `verbosity`, `parallel_tool_calls` | accepted and ignored (header) |
| `tools`, `tool_choice`, `functions`, `function_call`, `n > 1`, `logprobs: true`, `top_logprobs`, `logit_bias`, `modalities` ≠ text, `audio`, `prediction`, `web_search_options`, `moderation` | refused (400, `param` named) |

- **Response:** `{id: "chatcmpl-<requestId>", object: "chat.completion", created, model, choices: [{index: 0, message: {role: "assistant", content, citations[]}, finish_reason: "stop", logprobs: null}], usage?}`. `citations[]` carries Answer's citation objects, private ones included (`69_X9` F3).
- **While streaming,** citations ride the final content chunk as `choices[0].delta.citations`. This is a declared default (Q-47(12); ADR-080 item 20): the reference is silent, and later documentation, or a check made with the reference provider's written permission (ADR-081 item 2), that contradicts it enters under ADR-076 item 7 as amended (Q-46(b)).
- **Errors** use OpenAI's envelope `{error: {message, type, param, code}}` (`69_X9` F5's fields). `code` carries our registry tag. The façade routes join ADR-042 item 3's per-route envelope list (amended by ADR-077).

*`POST /responses`, `GET /responses/{id}`, `POST /responses/{id}/cancel` → Agent (§I.6.5).*

| OpenAI field | Disposition |
|---|---|
| `model` | mapped. `exa-agent` (documented) as an alias of our agent model id. Anything else → 400 |
| `input` | mapped. A string → `query`. A message list → the last user item's text is `query`, and system or developer items → `systemPrompt`. Non-text items → 400 |
| `instructions` | mapped → `systemPrompt`, prepended |
| `reasoning.effort` | mapped → `effort` (`minimal` … `ultra`; `69_X9` F3). Synchronous `high`, `xhigh` and `ultra` → 400 (exact, F3). `max` is not reachable through the façade |
| `stream` | mapped. Responses SSE events with monotonic `sequence_number`, ending with `response.completed`, with no `[DONE]` and `: keep-alive` comments allowed (`69_X9` F3) |
| `background` | mapped. Returns `status: in_progress` at once. `GET /responses/{id}` polls and `POST /responses/{id}/cancel` → Agent cancel (idempotent; `69_X9` F5: only background responses cancel) |
| `previous_response_id` | mapped → `previousRunId` (refused under ZDR, as Agent's is) |
| `text.format: {type: json_schema}` | mapped → `outputSchema` |
| `metadata` | mapped → Agent `metadata` |
| `safety_identifier` | mapped → `userIdentifier` |
| `store` | `true` or absent: accepted. `false` from a non-ZDR team → 400 naming `store` (an Agent run is durable by design; a ZDR team already gets the 10-minute hold, ADR-045 item 6) |
| `temperature`, `max_output_tokens`, `max_tool_calls`, `parallel_tool_calls`, `service_tier`, `prompt_cache_key`, `prompt_cache_options`, `prompt_cache_retention`, `include` (empty), `stream_options` | accepted and ignored (header) |
| `tools`, `tool_choice`, `conversation`, `prompt`, `context_management`, `background_options`, `image`, `access_programs`, `moderation`, a `budget` field | refused (400). There is "no `budget` field" (`69_X9` F3) |
| `top_p`, `truncation`, `user` | refused by the default rule until read (`69_X9` F5 did not reach them; Open question 8) |

- **Response object:** `{id: "resp_<runId>", object: "response", created_at, status, model, output: [{type: "message", role: "assistant", content: [{type: "output_text", text, annotations: [citations]}]}], output_text, error?, usage?}`.
- **Status mapping:** Agent `queued → queued`; `running → in_progress`; `completed → completed`; `failed → failed`; `cancelled → cancelled`; a budget stop → `incomplete` with `incomplete_details.reason` from the stop reason. The id form follows `69_X9` F3's `resp_…`.

### §XI.2.5 Data model

- **Ownership.** `Organization` (C3) → `Team {team_id, data_class ∈ standard | zdr | hipaa_like, plan, standing}`.
- **Tenant policy flags** (ADR-064 item 2; REQ-X2-73, §XII.1). `Team` also carries `eval_logging` and `eval_exploration`, both off by default. `eval_logging` allows queries and results to be logged as query-set provenance and allows shadow execution; `eval_exploration` allows randomised plan choice among additive-safe plans and requires `eval_logging`.
- **`ApiKey`.**
  - `{public_id, kind ∈ standard | service, lookup_hash(current), prev_lookup_hash, prev_expires_at ≤ 90 d, rate_limit ≤ team limit, budget_cents, scopes, state, last_used_at (hour granularity)}`.
  - Plus, unless the team opted out, a sealed secret envelope-encrypted under the team key. Only the admin host can unseal it (ADR-040 item 5).
- **Key format.** Data-plane keys are `<p>_<r>_<base62(secret)>_<base62(crc32)>`, and service keys `<p>_svc_<r>_…`. The secret is ≥ 160 random bits. `<r>` is a routing hint only, and the directory record is the authority (ADR-040 item 4).
- **`TenantKeyring`.** A per-team data key wrapped by a per-region master key. Deleting the team destroys the key (crypto-shredding).
- **Partitioning.** Every tenant-scoped row (job, event, item, idempotency, webhook, cursor, tenant-dependent cache entry, coalescing key) leads with `team_id` and is reached only through a repository that takes a context.
- **Never stored.** The plaintext secret after creation, outside the sealed `compat` copy. Any secret in a URL. Request or response content in a control-plane record.

### §XI.2.6 High-level design

**Data flow.**
1. **Read (every request).** The directory replica resolves the credential (§XI.1, edge stages S3a–S3). Edge stage S4 binds one CT-290 from the credential only. Edge stage S5 applies the data-class × endpoint × option matrix and the home-only-operation rule (`FEATURE_NOT_IN_REGION`, ADR-041 item 4), and refuses before metering. Downstream services accept the context only from the gateway or the job runtime. The emit libraries filter fields by content class × data class before any byte leaves the process.
2. **Write (control plane, home region).** Key create, rotate, revoke and delete, and team standing, go through the admin API. The deny channel or the epoch channel of CT-293 propagates each change to every region.
3. **On demand (MCP `agent_run`, CT-296).** The adapter is stateless and keeps the request and the run apart:
   1. It derives `Idempotency-Key = H(team, client, JSON-RPC id, canonical args)` and creates the run with streaming.
   2. The first event carries the run id (INV-19).
   3. It sends progress every 15 s for up to 45 s.
   4. It then returns `{status: running, id}`, and the client resumes by run id.
   5. A closed stream cancels the wait, never the run.
   6. Cancellation is explicit (`action: "cancel"`).
   7. A call lost before the run id arrived is retried, and the idempotency key replays the original run.

   `Origin` is validated on every call. OAuth tokens (C2) are exchanged for an internal principal with a lifetime ≤ 5 min and are never forwarded.

```
            ┌───────────── home region ─────────────┐
 admin API ─┤ control plane: teams · keys · standing ├─ deny channel (≤ 10 s) ─┐
 (service   └────────────────────────────────────────┘─ epoch channel (≤ 60 s) ┤
  keys;                                                                         ▼
  dashboard)   region R: gateway ── S3 lookup ── S4 bind CT-290 ── S5 profile ── S7…
                     │                                  │
                     │                emit libs ── sink registry (CT-292) ── canary audit
                     ▼
               MCP adapter (stateless) ── internal principal ──▶ public API ──▶ I4 run (durable)
               tenant stores: team_id-keyed rows · per-team data key · region-local live-fetch cache
```

```mermaid
flowchart TD
  ADM[admin API and dashboard] --> CP[home control plane: teams, keys, standing]
  CP -->|deny channel| GW[regional gateway]
  CP -->|epoch channel| GW
  GW --> BIND[bind TenantContext CT-290]
  BIND --> PROF[data class profile]
  PROF --> SVC[services: H2, I4, C6]
  SVC --> EMIT[emit libraries] --> REG[(sink registry CT-292)]
  REG --> AUD[canary audit]
  MCP[MCP adapter, stateless] -->|internal principal| GW
  SVC --> TS[(tenant stores keyed by team_id, per-team data key)]
  SVC --> RLC[(region-local live-fetch cache)]
```

### §XI.2.7 Deep dives

**DD1 — Bind the tenant once.**
- *Discharges:* REQ-J2-01, REQ-J2-02, REQ-J2-20, and, with §XI.1, REQ-J2-04. *Invariant:* INV-147 (tenant confinement).
- **Binding.** The context is derived from the credential only. It is immutable for the request and signed across hops. H2, I4 and C6 receive it inside CT-287, while stores and emit libraries take the embedded CT-290.
- **Jobs.** A job persists CT-290 as of creation, with `credential_ref = (publicId, generation)`. It revalidates the credential's *state* at every step (ADR-040 item 2):
  - on `exposed`, the unconsumed envelope chunk is truncated to the remaining clamp allowance, where `clamp_allowance = min(plan_floor_usd, $5)` of billable spend counted from `t_exposed` (ADR-040 item 2; Q-39(b)). The spike rule that revokes at once (`exposed_spike_rule`) is K3's (§XII.3; ADR-040 item 1);
  - on `revoked` for any cause but `rotated`, the job stops with `credential_revoked`. A routine rotation never stops a long run.
- **Cache keys.** Result-cache keys are a function of the normalised request, the read set and the context's response-dependency set, and nothing else.
- **Decision.** Chose a replicated directory with local checks. *Switch when* revocation must be instantaneous: use short-lived signed principals. *Deliberately not* multi-master key management. Key writes stop during a home outage.

**DD2 — ZDR as a type property.**
- *Discharges:* REQ-J2-07, REQ-J2-08, REQ-J2-09, REQ-J2-14, REQ-J2-19. *Invariant:* INV-148 (retention class dominates sinks).
- **Content classes.** Every schema property carries a content class (REQ-J2-05).
- **Sinks.** Every sink registers its region, retention and accepted classes. The emit libraries deliver a field only to sinks that accept it under the tenant's class.
- **Audit.** A continuous canary-token audit is a release gate.
- **What ZDR removes.** Features, not copies: Websets, Agent `previousRunId` and replay, ineligible connectors and live-fetch write-back are refused with §I.6's statuses.
- **What ZDR keeps.**
  - Not the exact-repeat result cache: ZDR tenants never populate or hit it or the coalescing table, and get the request-scope memo only (ADR-033 item 2; §IX.2.5). REQ-J2-07's exception (i) is amended accordingly.
  - A terminal job output, kept 10 min after terminal (ADR-045 item 6).
  - Encrypted per-job intermediate state for crash recovery, shredded at terminal + 10 min (G2 took this default (Q-43(e)); OQ-286).
- **Decision.** Chose emission-time filtering. *Switch when* never to per-sink scrubbing, which has to be right N times. *Deliberately not* a parallel ZDR stack.

**DD3 — Two regions, no pinning.**
- *Discharges:* REQ-J2-16, and REQ-J1-25 in §XI.1 (with REQ-X7-02; ADR-074 item 2). *Invariants:* INV-10 (region-bound execution), INV-4, INV-8.
- **Routing.** No team is pinned. The front door maps each team to a preferred serving region (us-central1 or us-east4) by a stable hash weighted by `H:region_share_primary`. A request carrying a region-scoped read-set token, cursor or pin goes to its issuing region. Home-only operations (Snapshot) go home, and one that reaches the other region is refused before metering with `403 FEATURE_NOT_IN_REGION` (ADR-041 item 4).
- **Keys.** Every key is valid in both regions and is checked locally against the receiving region's directory replica.
- **Failover** is request-level at the front door (ADR-056). On a region loss its affinity traffic moves to the survivor, and the lost region's region-scoped tokens are refused (INV-8).
- **Live fetches executed in the second region.**
  - Results go only to a region-local cache, which fails closed on a stale deny epoch.
  - They never write to the home observation layer, the home content head, CT-018 or CT-107 at C0 (ADR-002 D1, re-based on topology by ADR-074 item 5).
- **Cross-region traffic.** Only identity metadata and per-key and per-team usage aggregates cross regions; raw meter events stay in their region (ADR-041 item 5).
- **Decision.** Chose team affinity with request-level failover. *Switch when* a region outside the US is added (ADR-074's revisit trigger). *Deliberately not* a home-region key lookup on the hot path, which is a cross-region call that fails with home, and not per-request latency routing, which splits a team's paginated reads across regions.

**DD4 — MCP: two lifetimes, no token passthrough.**
- *Discharges:* REQ-J2-10, REQ-J2-11, REQ-A8-13. *Invariants:* INV-19, INV-16, INV-149 (no credential passthrough).
- **Lifetimes.** The current MCP revision treats a closed stream as cancelling *that request*, and the run is a separate durable resource. Keeping the two apart lets a client time out without cancelling paid research.
- **Tokens.** OAuth tokens are audience-validated and exchanged at the adapter, so the core API has one authentication path.
- **Decision.** Chose a stateless adapter. *Switch when* a protocol revision restores sessions with a resumable stream: the run model is unchanged. *Deliberately not* "the call is the run".

### §XI.2.8 Trade-offs & alternatives

| Concern | Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|---|
| Authentication placement | **replicated directory + local check** · central auth call · JWT-like keys | A central call adds a cross-region RPC on a 600 ms p99 path and depends on home. JWTs cannot be revoked without a deny list, and their claims leak | — | ADR-040, ADR-041 |
| Key storage | **HMAC hot path + sealed `compat` copy (opt-out)** · hash-only · fleet-readable | Hash-only breaks two documented `compat` read-back fields. A fleet-readable secret leaks every key on one compromise | G2 rules OQ-302 the other way | ADR-040 |
| Leak handling | **`exposed` clamp, revoke at 1 h** · immediate revoke · notify only | Immediate revocation takes down owners still using the key in production. Notify-only leaves spend open (Q-39(b)) | — | ADR-040 |
| Surface generation | **one OpenAPI source** · hand-written · code-first | Hand-written surfaces drift. Code-first ties the contract to a server language (Q-7) | — | ADR-042 |
| Isolation | **bridge: pooled public data, tenant-keyed encrypted rows, a segment set per corpus on a pooled corpus tier (§XI.3; ADR-077)** · silo per tenant · pure pool | A silo per tenant replicates a 10¹¹-document index. A pure pool leaves deletion to application code | a private corpus passes 256 GiB per copy, or a contract requires dedicated hardware: dedicated corpus nodes | ADR-077 |
| ZDR | **emission-time classes + sink registry + canary audit** · per-sink scrubbing · parallel stack | Scrubbing must be right N times. A parallel stack doubles operations | — | ADR-045 |
| Region routing | **team affinity, request-level failover** · pinning (withdrawn) · per-request latency routing | Pinning has no requirement behind it after Q-43(c). Latency routing splits a team's paginated reads, and region-scoped cursors would then be refused | a region outside the US is added | ADR-074, ADR-056 |
| MCP | **stateless adapter; request ≠ run** · call = run · stateful sessions | Every client timeout would cancel paid research. Sessions were removed by the protocol | — | ADR-042 |

### §XI.2.9 Failure modes & drills

| Fault | Detection (§XI.2.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A read region is partitioned from home for 10 min | epoch age > 30 s; admin writes refused | serve existing keys; deny entries stay add-only locally; on heal, apply the backlog in order and report late changes with their lag | INV-147, INV-6 | J2-FD-1 |
| A key is revoked with a 2 h Agent run in flight | the next step's revalidation fails | stop with `credential_revoked`; the reservation settles | INV-6, INV-147 | J2-FD-2 |
| A trace span ships raw `query` | the canary audit finds the token | fail the release gate; purge the sink's retention period; classify the field | INV-148 | J2-FD-3 |
| Withdrawn (Q-43(c)) | — | — | — | J2-FD-4 |
| The MCP adapter dies before the run id is returned | adapter error rate; dropped stream | the client retries; the idempotency key replays the run | INV-16, INV-19 | J2-FD-5 |
| A valid key is posted publicly | intake event plus directory hit | `exposed`, clamp, owner notified, revoke at 1 h (at once on a spike or for a service key) | INV-6, INV-146 | J2-FD-6 |
| A cache-key regression drops a plan-gated dimension | CI property test; production diff sampler | flag to tenant-key everything; flush; fix | INV-147 | J2-FD-7 |
| A suppression arrives while the region-local cache holds the page | deny-epoch lag per enforcement point | the cache fails closed on a stale epoch | INV-4 | J2-FD-8 |
| An exposed key's running job keeps spending | spend after `t_exposed` per credential | per-step revalidation truncates the envelope; stop at `key_exposed_clamp` | INV-6, INV-146 | REQ-X1c-03's acceptance (§XIII.3) |

### §XI.2.10 Evolution

| Stage | Shape |
|---|---|
| **v0** (S0) | `standard` class only. HMAC keys in the ADR-040 format. The directory in the gateway's memory. The context passed in-process. One OpenAPI source generating `compat`, `extended` and the validation tables, with the content-class extension from day one (retrofitting it is the expensive part). Keys come from a CLI against the admin API |
| **C1** (S4) | Generated SDKs, the MCP adapter (API-key mode), the dashboard, ZDR with the sink registry and canary audit, the leaked-key intake, webhook SSRF |
| **Second region** (S5) | Directory replication with both channels, region-local caches, affinity routing |
| **C2** (S6) | MCP OAuth with RFC 9728 metadata and audience binding |
| **C3** (S7) | Organisations, SSO, enterprise-managed MCP authorisation, tenant-private corpora (SC-031, §XI.3), the OpenAI-compatible façades (SC-034; REQ-X9-28, REQ-X9-29), the HIPAA-like class |

**Deliberately not built, at any tier.**
- A keyless tier.
- Multi-master key management.
- Per-tenant index stacks below an enterprise size threshold.
- A consumer UI.

At 10× tenants the directory still fits in memory. What changes is the fan-out, which is already epoch-batched.

### §XI.2.11 Observability & evaluation

- **Metrics.**
  - Deny-channel and epoch age per gateway (REQ-J2-04).
  - Credential-state transitions and spend after `t_exposed` per credential (REQ-J2-17).
  - Canary-audit hits per sink (REQ-J2-08), a paging, release-gating signal.
  - Unregistered-sink emissions, which should be zero (REQ-J2-09).
  - `FEATURE_NOT_IN_REGION` rate per team, a misrouting signal (ADR-041 item 4).
  - Region-local cache deny-epoch lag (ADR-002 D1; REQ-C6-12).
  - Results of the CT-018 k-anonymity filter (REQ-J2-14).
  - Cross-tenant cache diff-sampler hits, which should be zero (REQ-J2-20).
  - MCP adapter: wait-period outcomes, resumes, duplicate-run count and `Origin` refusals (REQ-J2-10).
  - Internal-principal lifetime (REQ-J2-11).
  - SDK spec shas seen in `x-<P>-sdk-spec` (REQ-J2-06).
- **SLIs.** §XII.2 owns the SLIs. The ZDR audit is a correctness SLI that pages.
- **K1 gate class.** None is quality-bearing. The `compat` bundle diff against the pinned contract (INV-18) and the canary audit gate every release.

### §XI.2.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test level (§XV.5) |
|---|---|---|---|---|
| REQ-J2-01 | S0 | forged context header → `401`; trace shows one binding per request | deterministic | L4 |
| REQ-J2-02 | S0 | static check + cross-tenant fuzz → no raw-`team_id` access; zero foreign rows | deterministic | L0 + L1 property |
| REQ-J2-03 | S0 | key-lifecycle tests; secret in a data-plane path → `400`, never logged | deterministic | L2 |
| REQ-J2-04 | S0 (cross-region clause at S5) | S0: single-region revocation latency; J2-FD-2 → bounds met; run stops; S5: the same across regions | deterministic | L3 + L7 |
| REQ-J2-05 | S0 | build with an unclassified property → fails; `compat` diff → clean | deterministic | L0 |
| REQ-J2-06 | S4 | regenerate from source → no diff | deterministic | L0 |
| REQ-J2-07 | S4 | profile-by-option matrix → refusals and holds as specified | deterministic | L2 + L4 |
| REQ-J2-08 | S4 | seeded leak `J2-FX-3` → the audit detects the planted token in the sink, the object-store prefix and the backup index, and fails the release gate | deterministic | L4 |
| REQ-J2-09 | S4 | unregistered sink → receives nothing tagged; lint passes | deterministic | L0 + L1 |
| REQ-J2-10 | S4 | J2-FD-5; stream close; bad `Origin` → no duplicate run; run continues; `403` | deterministic | L3 + L4 |
| REQ-J2-11 | S6 | the core API sees no `Authorization` from the adapter; audience mismatch refused | deterministic | L4 |
| REQ-J2-14 | S4 | CT-018 producer test → one-team URLs absent | deterministic | L1 |
| REQ-J2-15 | S4 | authorisation matrix; dashboard calls ⊆ admin OpenAPI → pass | deterministic | L2 |
| REQ-J2-16 | S4 | lookback > 180 days → `400` | deterministic | L2 |
| REQ-J2-17 | S4 | J2-FD-6; forged signature → no state change | deterministic | L3 + L4 |
| REQ-J2-18 | S0 | refusal fixture `J2-FX-1`; ZDR retention test → `403 PROHIBITED_CONTENT` and `403 TEAM_BLOCKED`; verdict, hash and timestamp only | deterministic | L4 |
| REQ-J2-19 | S4 | crypto-shred test on a backup → outputs undecryptable | deterministic | L4 |
| REQ-J2-20 | S4 | property test across context dimensions → no shared key | deterministic | L1 property |
| REQ-J2-21 | S4 | SSRF fixture `J2-FX-2` (private and special-purpose ranges, mapped forms, metadata IPs, redirect to private, mixed DNS answers) → all refused at registration and at each delivery | deterministic | L1 + L4 |
| REQ-J2-22 | S7 | unprovisioned member → refused | deterministic | L4 |
| REQ-X9-28 | S7 | official OpenAI Python and JS SDKs: non-streaming, streaming and `text: true` calls; one call per refused field (400 naming it) and per ignored field (header lists it); response schema against the pinned OpenAI shape | deterministic | L2 conformance + L4 |
| REQ-X9-29 | S7 | official SDKs: synchronous `low` run and synchronous `high` (400); streaming with monotonic `sequence_number`; background run polled to completion and one cancelled; `previous_response_id` continuation; refused and ignored fields | deterministic | L2 conformance + L4 |
| REQ-A8-13 | S4 | `tools/list` golden → matches | deterministic | L2 |
| REQ-A8-02 | S4 | SDK against a fault-injecting double → retries only on 429/503/504 | deterministic | L1 |
| REQ-A8-07 | S4 | rotation test with a key-provider callback → no restart | deterministic | L1 |

Three hooks name fixtures. Their ids are CT-383 rows in the `<ROW>-FX-<n>` form (REQ-X10-11; ADR-078 item 6; `70_X10` D10): `J2-FX-1` (refusal: a refuse verdict and a `TEAM_BLOCKED` team, under ZDR and non-ZDR; REQ-B1-57, REQ-J2-18), `J2-FX-2` (SSRF set; REQ-J2-21, reusable by REQ-X2-08's guard tests) and `J2-FX-3` (seeded leak; REQ-J2-08). The fixtures are synthetic (INV-X4-d).

**Part XIII walk REQs that exercise this section:**
- REQ-X1c-03 (per-step credential revalidation, walk (c), §XIII.3);
- REQ-X1-11 (the Q-39(b) enforcement rows, §XIII.6);
- REQ-X1a-08 (the gateway hop of walk (a), §XIII.1).

**Hardening hook** (`61_X4` §5.5, J2 row; §XV.3).
- **Day-one hook:** the key lifecycle including `exposed`, the content-class field and the OpenAPI source.
- **Configured off at v0:** directory replication, and organisations and SSO.
- **Simulation proof (N ≥ 2):** the `exposed` clamp, then revocation at 1 h on the virtual clock (Q-39(b)).
- **Cashed in:** S4, S5 and S7.

### §XI.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-066, S-796, 2026-11-29): a key-only API, OAuth only on the MCP server, a separate admin host with service keys, enterprise-managed MCP authorisation through the identity provider (CL-636, CL-637, CL-643).
> - **UNKNOWN** (`51_J2` §8.7, 2026-11-29): job-store isolation, revocation propagation and leaked-key detection.

## §XI.3 Tenant-private corpora (C3)

<!-- source: docs/design/69_X9_tenant-private-corpora.md §1 (row X9, O6); ADR-077; capacity: worksheet v4 (73_X13 D2) -->

This section is SC-031 at full depth (Q-33; Q-45(f)). It is a C3 extension built at `stage: S7`, with its second-region clauses after S5 (ADR-077 item 13). The tenant corpus is the one place in this Part that holds tenant content; the gateway (§XI.1) still holds none. The OpenAI-compatible façades (SC-034) are §XI.2's (REQ-X9-28, REQ-X9-29).

### §XI.3.1 Problem & product contract

- **In scope.**
  - The **tenant corpus**: a team-owned, encrypted collection of documents the tenant pushes (or asks us to fetch once). It is searchable beside the public web and never visible outside the team's grants.
  - Its intake API, its serving placement and per-corpus publication, and fusion with public retrieval.
  - Isolation, its Knowledge Engine scope, deletion and the interaction with Part XII removal, metering, and the C3 build stage.
- **Out of scope.**
  - Connectors that hold third-party credentials, and authenticated or intranet crawling (`18_C4` OQ 8, `17_C3` OQ 8; ADR-077 item 1).
  - Per-end-user document ACLs inside a team (§XI.3.10).
  - Corpora shared across teams or organisations.
  - Snapshot and history over corpora.
  - Find Similar seeded by a private document.
  - Any training on tenant data (HD-9).
- **Assumptions.**
  - Two serving regions, with team affinity and no pinning (ADR-074).
  - One write (home) region (HD-10).
  - The public serving engine and segment formats of Part VIII.
  - The populations in §XI.3.3 are hypotheticals until K1 or the market measures them (REQ-X13-02 keeps them in a scenario column outside the base).
- **The hard part.** Admitting tenant text to every plane that ranks, caches, extracts, counts or logs, while proving mechanically that none of it reaches another tenant or a shared artifact, and that a delete reaches all of them.

**The product contract (`extended`, C3).**

| Surface | What it does over private plus public data |
|---|---|
| **Intake** (`/corpora`, new) | Create, list, get, patch and delete a corpus. Upsert, get, list and delete documents by a tenant-chosen `docId`. Batch ingest runs as a job (CT-047). There is a one-shot public-URL fetch. Each acknowledgement returns a corpus version token |
| **Search** (every tier except `lite`) | `corpora[]` (≤ 10) and `includePublic` (default `true`) in `extended`; the key's `defaultCorpora` applies in both profiles (Q-46(h); ADR-080 item 8). On `lite`, `corpora` or `includePublic` is `400 INVALID_REQUEST_BODY` naming the field in both profiles, and the key's `defaultCorpora` are skipped with the warning `CORPORA_SKIPPED` (Q-47(8); ADR-080 item 16; §I.6.1). Private documents are fused with public results (§XI.3.7 DD2) and serialised as ordinary results. Filters follow §XI.3.4's table |
| **Contents** | By private result `id`: the tenant's current indexed text, highlights and summary. No live fetch, because the tenant's latest push is the current version by definition. An unknown or foreign id gets the same per-item status as an unknown URL |
| **Answer** | Retrieval and citations over the selected corpora and the web. A private citation carries the private `url` and `id`. Generation over corpus content runs only on ZDR-eligible deployments (ADR-077 item 8) |
| **Agent** | `corpora` is fixed at run creation and persisted with the run. Every search tool call binds `TC` per call (INV-11 per tool call). Stored outputs are encrypted, and citations to deleted documents are redacted at read (ADR-077 item 7) |
| **Websets** | Corpora are an evidence route for criteria and enrichments. Items resolve in tenant scope and never mint shared ids (`31_F3`). Websets stay refused under ZDR (§I.6.13) |
| **Monitors** | Search Monitors with corpora deliver new matching private documents |

**What the reference discloses:** `69_X9` F1 and F2 (the reference-product note, §XI.3.13, only). Its API, isolation, fusion and deletion behaviour are UNKNOWN.

It serves §I.6.1, §I.6.2, §I.6.4–§I.6.7 and §I.6.16 (the tenant-private corpora contract). Parts IX and X carry the read-side hooks: `TC` binding and corpus generators (§IX.2.6), fusion (§IX.3.7), neutral features (§IX.4.6), and the product pass-throughs (§X.1.1, §X.2.1, §X.3.1, REQ-I4-20's amendment).

### §XI.3.2 Requirements

Every REQ below is C3 and `stage: S7` unless its tag says otherwise; the texts are `69_X9`'s, verbatim, with note-local references resolved in brackets. Acceptance rows are §XI.3.12's. This trace table maps every non-functional REQ to a deep dive, a drill and a metric (the §0.1.7 trace rule).

| REQ | Kind | Deep dive (§XI.3.7) | Drill (§XI.3.9) | Metric (§XI.3.11) |
|---|---|---|---|---|
| REQ-X9-01 corpus and document API | functional (top 1) | — | X9-FD-6 | `corpus_ingest_queue_depth` |
| REQ-X9-02 selection, authorisation, serialisation | functional (top 2) | DD1 | X9-FD-1 | `cross_tenant_canary_hits` |
| REQ-X9-03 separate placement; never in a public release | functional (top 3) | DD1, DD2 | X9-FD-9 | `public_manifest_corpus_refs` (= 0) |
| REQ-X9-04 … REQ-X9-12, -14, -15, -17 … -21, -24 … -27 | functional | DD1–DD4 | per row in §XI.3.9 | per row in §XI.3.11 |
| REQ-X9-13 per-document delete ≤ 30 s p99, fail closed at 5 min | non-functional | DD4 | X9-FD-3 | `lt2_delete_to_invisible_s`, `corpus_tombstone_age_s` |
| REQ-X9-16 ingest → searchable p99 ≤ 60 s (home), ≤ 120 s (second region) | non-functional | DD2 (publication) | X9-FD-6 | `lt1_ingest_to_searchable_s` |
| REQ-X9-22 admission: 2,000 docs/s per team; per-corpus RPC share | non-functional | DD2 | X9-FD-8 | `corpus_ingest_rate_by_team`, `corpus_rpc_share_by_team` |
| REQ-X9-23 corpus generator adds ≤ 50 ms to the tier's p99 | non-functional | DD2 | X9-FD-2 | `corpus_generator_p99_ms` |

**Functional (top three first: the intake API, selection, separate placement).**

- **REQ-X9-01 (MUST, C3)** `stage: S7` The corpus and document intake API (CT-X9-1) as §1.4 [§XI.3.4] states:
  - corpus create, list, get, patch and delete, with ids never reused;
  - document upsert by tenant `docId`, with a per-document monotone version, `If-Match` and digest-idempotence;
  - get, list and delete;
  - batch ingest as a CT-047 job (≤ 1,000 inline documents, or an upload of ≤ 10 GB);
  - the §V.1 formats;
  - each acknowledgement returns a `corpusVersionToken`.

  *Acceptance:* the intake contract suite; an identical-digest upsert creates no new version; an `If-Match` mismatch → `409 VERSION_MISMATCH`; batch job counts and per-item failures match a fixture. *(source: `69_X9`; ADR-077)*
- **REQ-X9-02 (MUST, C3)** `stage: S7` Read surfaces select corpora:
  - by `corpora` and `includePublic` in `extended`, and by the key's `defaultCorpora` in both profiles;
  - authorised by the CT-290 `corpus_grants` resolved from key scopes;
  - a corpus of another team, or an unknown one, answers `404 CORPUS_NOT_FOUND`, and a foreign private `id` answers like an unknown URL;
  - private results serialise per §1.4 [§XI.3.4] and validate against the pinned schema in `compat` (INV-18).

  *Acceptance:* the profile × selection matrix; a cross-team 404 test with identical latency class; `compat` schema validation over mixed results. *(source: `69_X9`; ADR-077)*
  - *Amended by ADR-080 items 8 and 16 (Q-46(h), Q-47(8); ADR-077 item 5 as amended):* per-key `defaultCorpora` apply in `compat` (OQ-479 closed), except on `lite`. `lite`'s closed allow-list carries neither `corpora` nor `includePublic`: either one on `lite` is `400 INVALID_REQUEST_BODY` naming the field, in both profiles. On `lite` the key's `defaultCorpora` are skipped, and the response carries the warning `CORPORA_SKIPPED` (`details{tier: "lite", corpora: n}`; a CT-048 code, emitted in both profiles under Q-46(c)). `lite` reserves no corpus rerank slots. *Acceptance adds:* the `lite` rows of the tier × selection matrix: explicit `corpora` → 400 in both profiles; a key with `defaultCorpora` → public-only results plus `CORPORA_SKIPPED`.
- **REQ-X9-03 (MUST, C3)** `stage: S7 (replica, shard and dedicated-node clauses at S8, simulation at S7)` — Round 2 runs one `ref`-like host per region (§XV.9), and the worksheet's v0 column holds one corpus replica per region (`H:corpus_replicas_per_region` = 1 at v0), so the N > 1 clauses follow §0.1.4's default rule. Corpora are served from a corpus serving pool, separate from the public shard fleet, as one segment set per corpus. The pool uses the public engine and formats, has 2 replicas per region and a 1 GiB-per-replica floor, and uses the `ram` profile below 10⁷ docs and `nvme` at or above. Above 256 GiB per copy, or by contract, a corpus gets dedicated nodes. No public release manifest (CT-066), public statistics artifact (CT-304, CT-319) or public process ever references a corpus segment. *Acceptance:* a manifest and statistics lint; a public build run beside canary corpora shows 0 canary terms in public statistics. *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-decomposability-1):* the S7 ticket builds the pool, one segment set per corpus, the profile rule and the public-isolation lint on one pool node per region. Two replicas per region, multi-shard corpora (§XI.3.5) and dedicated placement are the S8 clause, simulated at S7 (§XI.3.12 hook).
- **REQ-X9-04 (MUST, C3)** `stage: S7` Each corpus publishes a `TenantCorpusManifest` (CT-X9-2): materialise, then readiness at an IntakeLog cut, then a fenced, forward-only CAS with `op_id` and epoch. There is a micro-release per corpus every ≤ 10 s while there is work (PROPOSED). Each region activates independently. *Acceptance:* a crash after each step recovers per the publication table; registry pointers never move backward. *(source: `69_X9`; ADR-077)*
- **REQ-X9-05 (MUST, C3)** `stage: S7` The read set (CT-065) carries `TC: {corpus_id → v}`, bound once at admission per corpus by ADR-034's rule. Cursor pages and job tool calls bind their own `TC`. Corpus versions stay loaded for the 900 s hot window and are not pinnable beyond it. Result-cache and coalescing keys include `TC` (ADR-033 item 1 as amended). *Acceptance:* a trace audit finds one `TC` per request and per tool call; REQ-J2-20's property test extended to `TC`. *(source: `69_X9`; ADR-077)*
- **REQ-X9-06 (MUST, C3)** `stage: S7` Fusion follows D4 [`69_X9` D4; ADR-077 item 4; §XI.3.7 DD2]:
  - each selected corpus contributes its lexical and dense lists as separate RRF inputs (`scores_comparable = corpus_local`) under a per-class weight budget `w_corpus` split across corpora;
  - ⌈W/5⌉ rerank-window slots are reserved for corpus candidates when any exist;
  - H4 reranks the union, with absent features at their neutral value;
  - no raw score is compared across scopes, and cross-scope near-duplicates are not collapsed in `compat`.

  *Acceptance:* the explain record shows separate inputs; a reserved-slot test; the K1 mixed slice passes per class by worst slice. *(source: `69_X9`; ADR-077)*
- **REQ-X9-07 (MUST, C3)** `stage: S7` Corpus lexical statistics are corpus-local, computed at each corpus version, and smoothed toward the bound public release's df with N₀ = 10⁴ pseudo-documents (PROPOSED). Public statistics never include corpus documents, and corpus statistics are readable only by the owning team (INV-X9-c). *Acceptance:* a statistics provenance check; a ranking golden on a 10³-document corpus. *(source: `69_X9`; ADR-077)*
- **REQ-X9-08 (MUST, C3)** `stage: S7` Filters over private documents follow §1.4's [§XI.3.4's] table, including `snapshotAsOf` with explicit `corpora` → `400` naming both fields. *Acceptance:* the filter × private-document matrix. *(source: `69_X9`; ADR-077)*
- **REQ-X9-09 (MUST, C3)** `stage: S7` The leak-channel registry: every sink and store in CT-292 declares `corpus_rule ∈ {owner_only, never}`. Content of class `tenant_corpus` is accepted only by corpus stores. Derived-artifact keys (`content_key`, E2 artifact keys, cache keys) include the corpus scope, so no artifact is shared across scopes. The 14 channels of §1.7 DD1 [§XI.3.7 DD1] are registered. *Acceptance:* the registry lint fails the build on a store without a rule; an unregistered sink receives nothing tagged. *(source: `69_X9`; ADR-077)*
- **REQ-X9-10 (MUST, C3)** `stage: S7` A cross-tenant canary audit runs continuously in every region on the REQ-K2-09 harness. Canary corpora with unique tokens are queried by other canary teams and by public-only requests on every read surface and façade. Every registered shared store is scanned. Any hit pages K3 and fails the release gate. *Acceptance:* a seeded-leak test (a token planted in the public term dictionary) is detected and blocks the release. *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-e2e-crawl-1):* the scanned shared stores include the observation layer and crawl history (§XI.3.5 "Never stored"), so a URL a tenant fetched through `documents:fetch` is caught if it reaches them. The canary corpora and teams are fixture `X9-FX-3` (§XI.3.12).
- **REQ-X9-11 (MUST, C3)** `stage: S7` Corpus payloads, content records, segments, statistics and backups are encrypted under a per-corpus DEK wrapped by the team key. Deleting a corpus destroys its DEK. *Acceptance:* a crypto-shred test: a deleted corpus's backup and segment files are undecryptable. *(source: `69_X9`; ADR-077)*
- **REQ-X9-12 (MAY, C3)** `stage: S7` A corpus may name a tenant-held key (`cmekKeyRef`) that additionally wraps its DEK. Replicas re-check the grant every ≤ 5 min (PROPOSED) and unload on revocation. Reads then fail with `403 CORPUS_KEY_UNAVAILABLE` (explicit corpora) or warn `CORPUS_UNAVAILABLE` (default corpora). *Acceptance:* revoke the grant → unload ≤ 5 min and the error or warning, never a silent public-only result. *(source: `69_X9`; ADR-077)*
- **REQ-X9-14 (MUST, C3)** `stage: S7` Corpus and team deletion write CT-071 `{scope: tenant_corpus (additive), scope_key: H(team_id, corpus_id), basis: tenant_delete}` through the quorum. Every enforcement point stops binding the corpus within RM1's bound. Replicas unload, the DEK is destroyed ≤ 24 h after acceptance (LT3), and the corpus id is reserved. Team deletion applies this to every corpus, then REQ-J2-19. *Acceptance:* no read path returns corpus content after RM1; the shred-lag metric ≤ 24 h; re-creating the id is refused. *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-consistency-separation-1), as reversed by ADR-080 item 5 (Q-46(e)) and scoped by ADR-081 item 1 (Q-50; INV-186 and ADR-053 item 1 as amended; ADR-077 item 7 as amended):* a tenant's own delete wins over every hold except a legal preservation obligation. No hold covering the corpus or the team defers DEK destruction: LT3's clock starts at acceptance whatever holds exist, and the purge reaches every registered copy of the corpus's bytes, including a class-27 export of them. A copy under a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep; the §2258A capture of REQ-K3-20 is one) moves to the sealed legal-records store and is re-encrypted under that store's key at seal time, so the DEK is still destroyed ≤ 24 h; it is never served and is destroyed when the obligation ends (REQ-K3-21 scope note). The §512(g) put-back hold and any voluntary or policy hold lose to the delete. A team delete counts as the tenant's own delete for every corpus the team holds; the deleted team's other tenant-scoped stores (REQ-J2-19) hold no tenant-uploaded content and keep INV-186 unchanged. Suppression and unload are unchanged: no read path returns the corpus after RM1. The shred produces class-35 receipts (REQ-E5-24; ADR-080 item 13). The residual legal risk is logged for counsel (RK-312, mitigated by Q-50; OQ-497). *Acceptance (replaces the held-corpus case):* a corpus under a put-back or policy hold, deleted by its tenant → unbound after RM1 and its DEK destroyed ≤ 24 h after acceptance; a corpus holding a document under a legal preservation hold → the same, with that document's copy readable only in the sealed legal-records store.
  - *Amended by O6 review (O6-e2e-crawl-5; §III.10.4):* a corpus or team delete is a CT-071 add, so either region may propose it to the quorum, including during a home outage, and RM1 then unbinds the corpus in both regions.
- **REQ-X9-15 (MUST, C3)** `stage: S7` Corpus readers enforce `policy`, `legal_takedown` and `court_order` suppressions matched on the document's probe keys: `content_digest`, plus URL keys for documents that entered by `documents:fetch`. The other bases do not reach tenant uploads. A `documents:fetch` of a URL blocked under §III.10.2 is refused with `SOURCE_NOT_AVAILABLE`. *Acceptance:* the basis × corpus matrix; a blocked-URL fetch test. *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-consistency-separation-1, O6-e2e-crawl-9; REQ-K3-09; ADR-053 item 1; §III.10.1):* a `legal_takedown` of a corpus document (tenant-hosted material) suppresses at once, holds purge through the §512(g) put-back hold window (a CT-364 hold) unless the tenant deletes the document, which purges it and its quotes ≤ 24 h (Q-46(e); ADR-080 item 5; the put-back hold carries no legal preservation obligation, so Q-50 leaves this unchanged), and records a repeat-infringer strike on CT-294, which a tenant delete does not remove. The probe keys are the corpus document's tuple of §III.10.1: `content_digest` is the §III.4.1 body digest (SHA-256) over the stored decoded body for `origin: fetch` and over the uploaded bytes for a push, and a fetched document also carries the `url_key`, host key and path-prefix keys of its final URL under p₀. The basis × corpus matrix gains host- and prefix-scope cases.
  - *Ruled by Q-46(g) (ADR-080 item 7):* only `policy`, `legal_takedown` and `court_order` reach tenant uploads, as product policy. Counsel confirmation stays open (OQ-478; RK-304). *Acceptance adds:* a `legal_takedown` put-back hold on a document its tenant then deletes → bytes purged ≤ 24 h, the strike kept.
- **REQ-X9-17 (SHOULD, C3)** `stage: S7` With `keExtraction: on`, F2 extracts in tenant scope into tenant KE partitions. F3 attaches tenant mentions to public entities only as overlay links, or mints tenant-scoped ids, and never changes shared memberships or ids or counts toward merge breadth. F4 receives no tenant evidence. Reads with `scope.tenant` see public ∪ own, and `t_safe` covers both. Entity pages never render tenant facts, and HD-8 write-back never carries private evidence into shared KE. *Acceptance:* no tenant row in a shared partition; no shared id minted from tenant input; an entity-page golden unchanged; a foreign tenant entity id → not found. *(source: `69_X9`; ADR-077)*
  - *Amended by ADR-080 items 10 and 11 (Q-47(2), Q-47(3); ADR-077 item 6 and ADR-079 item 6 as amended; O6-ke-hybrid-1, -2):* a `scope.tenant` read binds a timestamp pin only. Tenant partitions keep no retained bases, so base pins never cover tenant data and LT3 shreds no tenant base. A traversal longer than the timestamp-pin cap checkpoints and re-pins (REQ-I3-06), and REQ-O6-202's per-page tombstone check runs at every pin. *Acceptance adds:* a `scope.tenant` cursor that declares `traversal_wall_s` above 1,800 s gets `pin_kind = timestamp` on page 1; no retained base holds a tenant partition.
- **REQ-X9-18 (MUST, C3)** `stage: S7` Every LLM gateway call whose prompt carries `tenant_corpus` content reaches only deployments with `zdr_eligible = true` (CT-I4-6). With none, the call fails with a typed error and is never rerouted. Prefix and KV caches are salted per tenant (REQ-I4-24). *Acceptance:* a routing test with no eligible deployment → typed error; a cache-salt test. *(source: `69_X9`; ADR-077)*
- **REQ-X9-19 (MUST, C3)** `stage: S7` A ZDR team may hold corpora. Uploads persist only in corpus stores, under class `tenant_corpus`, until deleted. Queries over corpora follow ZDR: no result cache, no stored events, ADR-045 item 6's hold. The HIPAA-like profile applies unchanged. *Acceptance:* the ZDR canary is clean outside corpus stores for a ZDR team with a corpus; a corpus query is never cached. *(source: `69_X9`; ADR-077)*
- **REQ-X9-20 (MUST, C3)** `stage: S7` — the second-region clauses need S5's replication, which the S5 → S7 ladder edge already orders (§XV.1; O6-decomposability-7). Corpus writes are home-only operations: the front door routes them home, and one reaching us-east4 is refused with `403 FEATURE_NOT_IN_REGION` before metering. Corpus segments replicate content-addressed, and each region binds `TC` locally (INV-10). *Acceptance:* a misrouted-write test; a second-region read after replication; the home-loss drill X9-FD-6 (reads continue, intake refused). *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-consistency-separation-10, O6-e2e-crawl-5; `69_X9` D9):* while home is serving, a corpus write misrouted to us-east4 gets `403 FEATURE_NOT_IN_REGION`. While home is unreachable, intake is unavailable: a corpus write gets `503` with `Retry-After`, which SDKs retry, as drill X9-FD-6 states. Corpus and team deletes still reach the quorum from either region (REQ-X9-14 as amended). *Ruled by Q-47(4) (ADR-080 item 12; ADR-077 item 9 as amended):* per-document deletes are the exception to home-only writes. While home is unreachable, a document delete reaching us-east4 is accepted as a region-originated tombstone and enforced there at once (LT2). At heal it is merged into home's tombstone log, and home applies it before it serves the corpus again (INV-4). Intake writes stay home-only. *Acceptance adds:* drill X9-FD-6's document-delete case.
- **REQ-X9-21 (MUST, C3)** `stage: S7` Corpora are in the embedding-cutover gating set. A corpus manifest records its model sets, corpora re-embed at BATCH class, and no region retires `M_from` while an active corpus lacks new-`M` vectors (ADR-016 Rule T as amended). *Acceptance:* drill X9-FD-7. *(source: `69_X9`; ADR-077)*
- **REQ-X9-24 (MUST, C3)** `stage: S7` An unreadable corpus is never silently dropped (INV-8). The causes are replica loss, a revoked key, deletion in progress or a stale watermark.
  - Explicit `corpora` → an error naming the corpus (`503`, `403` or `409` per cause).
  - Default corpora, or partial coverage → the warning `CORPUS_UNAVAILABLE` or `CORPUS_PARTIAL`, in both profiles.

  *Acceptance:* drills X9-FD-2 and X9-FD-5. *(source: `69_X9`; ADR-077)*
- **REQ-X9-25 (SHOULD, C3)** `stage: S7` Metering units `corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc` and `corpus.fetch_page` (CT-043). Searches, Answers, Agent runs and Websets over corpora bill their ordinary units. Prices come from the rate card (INV-188). *Acceptance:* a metering matrix, including a deleted corpus that stops accruing `document_month`. *(source: `69_X9`; ADR-077)*
- **REQ-X9-26 (MAY, C3)** `stage: S7` `documents:fetch` fetches ≤ 100 public URLs once through C6 under the tenant fetch profile (REQ-C6-03's tenant-private clause). It applies the SSRF guard and user-fetch robots posture, is never coalesced across tenants, and never writes to a shared head or CT-107. *Acceptance:* the REQ-C6-03 tenant-private isolation fixture; a shared-head write audit finds none. *(source: `69_X9`; ADR-077)*
  - *Amended by O6 review (O6-e2e-crawl-1; `69_X9` D1; §XI.3.5 "Never stored"):* a tenant-profile flight commits no observation and no admission record to the observation layer, and its bytes go only to the corpus prefix: corpus documents are not observations (`69_X9` D1; INV-1 untouched). `documents:fetch` returns a CT-047 job with a per-URL status, as `documents:batch` does (PROPOSED). Instead of fetching, the flight may read a fresh public copy: a public head, or a recent live fetch within C6's reuse rule (ADR-005). That read never writes a shared head, CT-107 or any public record (Q-47(6); ADR-080 item 14; REQ-C6-03's tenant clause, Part IV). *Acceptance adds:* an observation-layer audit after a fetch finds no record for the fetched URLs.
- **REQ-X9-27 (SHOULD, C3)** `stage: S7` §1.11's [§XI.3.11's] lanes LT1–LT3, clocks and metrics exist in the K2 catalogue. `cross_tenant_canary_hits`, `leak_registry_unregistered_sinks` and `public_manifest_corpus_refs` are paging, release-gating signals. *Acceptance:* the metric-catalogue lint. *(source: `69_X9`; ADR-077)*
- **REQ-O6-201 (MUST, C3)** `stage: S7` Job and monitor surfaces carry corpora, as the §XI.3.1 contract table states (O6-decomposability-4):
  - Agent run creation, Webset creation and Search Monitor creation accept `corpora` and `includePublic` in `extended`, or take the key's `defaultCorpora` in both profiles, authorised as REQ-X9-02, and persist the selection with the run, Webset or monitor;
  - each tool call, Webset search and monitor run binds its own `TC` (REQ-X9-05), and `corpus_grants` are resolved from the key's scopes at that bind (CT-290), so a revoked grant takes effect at the next bind;
  - a Search Monitor run over corpora reports a private document when the corpus version that first indexed its current version lies in `(TC_prev[c], TC_now[c]]`, the versions bound by the previous and the current run, committed with the Monitor window as REQ-I3-25 commits `(r_prev, r_now]`.

  *Acceptance:* a create-then-read test per surface shows the persisted selection; a grant revoked mid-run is not used at the next bind; on fixture `X9-FX-5`, two monitor runs deliver each newly indexed private document once and none twice. *(source: `69_X9` §1.1 contract table; ADR-077 items 3–4; REQ-I3-25)*

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-X9-13 (MUST, C3)** `stage: S7` A document delete or replacement is written to the corpus tombstone log (CT-X9-3) and enforced at read time against the current watermark, whatever `TC` is bound. It reaches:
  - pool replicas (live deletion bitmaps), hydration and result-cache hits (re-check, then miss);
  - stored job outputs (citations and quotes redacted);
  - KE tenant partitions (claims withdrawn).

  LT2 p99 ≤ 30 s in both regions (PROPOSED). A replica whose applied watermark is older than `D_max_corpus` = 5 min stops serving the corpus. Bytes are purged ≤ 24 h, and backups are kept ≤ 30 days and restored only after the log is applied. *Acceptance:* the delete-then-read matrix within the p99; a stale-watermark test; a restore test. *(source: `69_X9`; ADR-077)* → §1.7 DD4 [§XI.3.7 DD4], X9-FD-3, `lt2_delete_to_invisible_s`.
  - *Amended by O6 review (O6-consistency-separation-1), as reversed by ADR-080 item 5 (Q-46(e)) and scoped by ADR-081 item 1 (Q-50; INV-186 and ADR-053 item 1 as amended; ADR-077 item 7 as amended):* a tenant's own delete wins over every hold except a legal preservation obligation. No hold, whatever its scope (document, corpus or team), defers the ≤ 24 h byte purge or the backup expiry (≤ 30 days), and the purge reaches every registered copy of the deleted bytes: class 35, class 21's quotes and a class-27 export of them. A copy under a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep; the §2258A capture of REQ-K3-20 is one) moves to the sealed legal-records store, re-encrypted under that store's key; it is never served and is destroyed when the obligation ends (REQ-K3-21 scope note). Visibility goes within LT2, as before. A `legal_takedown` of a corpus document that the tenant has not deleted still holds purge through the §512(g) put-back hold window (REQ-K3-09; REQ-X9-15 as amended). The residual legal risk is logged for counsel (RK-312, mitigated by Q-50; OQ-497). *Acceptance (replaces the held-document case):* a document under a put-back or policy hold, deleted by its tenant → invisible within LT2, and its bytes absent from every corpus store and from any export ≤ 24 h; a document under a legal preservation hold → invisible within LT2, absent from every corpus store ≤ 24 h, and present only in the sealed legal-records store under that store's key.
  - *Amended by O6 review (O6-e2e-crawl-2):* the purge is measured and audited. `corpus_purge_lag_h` (§XI.3.11) runs from `t_tenant_del` until the document's bytes are absent from every corpus store (segments, payloads and content records, KE tenant partitions); no hold excludes a document (ADR-080 item 5). The corpus compaction that purges them writes a byte-absence audit record per store. The restore test stays in the acceptance (§XI.3.12). Stored job outputs redact citations and quotes at read (§XI.3.7 DD4), and the class-21 rewrite removes the deleted document's quoted bytes ≤ 24 h after `t_tenant_del`, not on the cycle + 3 d bound. Corpus stores are CT-161 class 35, and REQ-E5-24's per-store receipts are built from the byte-absence audit records, `corpus_purge_lag_h` and the shred-lag metric (Q-47(5); ADR-080 item 13; §VI.5.5).
  - *Amended by O6 review (O6-ke-hybrid-1):* the KE reach is a read-time check, not only withdrawal: a read with `scope.tenant`, at any pin, treats a tenant-sourced KE statement whose `source_key` names a document past the corpus's current tombstone watermark as absent, per page and per plan (REQ-O6-202, §VII.5.2; §III.9.2).
- **REQ-X9-16 (SHOULD, C3)** `stage: S7` LT1, tenant ingest → retrievable: p50 ≤ 10 s and p99 ≤ 60 s at home, p99 ≤ 120 s in the second region, for single-document upserts ≤ 1 MB (PROPOSED). With `x-<P>-corpus-after: <token>`, a read waits ≤ 2 s for a bindable version covering the token, else serves with `CORPUS_BEHIND`. *Acceptance:* the LT1 histogram at reference scale; a wait-then-warn test. *(source: `69_X9`; ADR-077)* → §1.7 DD2 [§XI.3.7 DD2], X9-FD-6, `lt1_ingest_to_searchable_s`.
- **REQ-X9-22 (SHOULD, C3)** `stage: S7` Admission:
  - ingest ≤ 2,000 docs/s per team (PROPOSED), with `429 CORPUS_INGEST_RATE` above it;
  - single upserts embed at INTERACTIVE class and batch jobs at BATCH class on the write pool;
  - the pool enforces a per-tenant share of corpus shard RPCs (`41_H2` layer 2);
  - ≤ 20 corpora per team and ≤ 10 per request (PROPOSED).

  *Acceptance:* overload drill X9-FD-8: no other tenant's corpus p99 degrades beyond tolerance. *(source: `69_X9`; ADR-077)* → §1.7 DD2 [§XI.3.7 DD2], X9-FD-8, `corpus_rpc_share_by_team`.
  - *Amended by O6 review (O6-decomposability-6):* the tolerance is REQ-X9-23's bound: during X9-FD-8, another tenant's corpus-including requests stay within the tier's server-side p99 plus 50 ms (`H:corpus_added_p99_ms`). The drill runs at L7 on `ref`, in the §XI.3.3 `ref` envelope.
- **REQ-X9-23 (SHOULD, C3)** `stage: S7` Including corpora adds ≤ 50 ms to the server-side p99 of the request's tier at reference scale (PROPOSED). A corpus generator that misses its sub-deadline yields `CORPUS_PARTIAL`. *Acceptance:* a latency A/B with and without corpora. *(source: `69_X9`; ADR-077)* → §1.7 DD2 [§XI.3.7 DD2], X9-FD-2, `corpus_generator_p99_ms`.

REQ-X9-30 (the scope-register and §I.8 record) is Part I's (§I.8). The façade REQs REQ-X9-28 and REQ-X9-29 are §XI.2.2's.

### §XI.3.3 Back-of-envelope

Every figure is a worksheet v4 line (`73_X13` D2; price book v2, GCP list, us-central1, 730 h) unless its row says otherwise. Every tenant population is a **hypothetical** (E5, DI-X9-1…17), and the whole corpus group is a **scenario column outside the base**: nothing here feeds `H:cost_total_ex_llm` (REQ-X13-02). The per-GiB prices are RAM class $8.624 per usable GiB-month (c3-highmem-176 at 70% usable) and NVMe class $10.613 per usable RAM GiB-month (c4-highmem-192-lssd) (`69_X9` §1.3).

| Quantity | Value | Unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|---|
| Index bytes per doc, RAM profile | 7,744 | bytes/doc · RAM, per copy | derived (E5) | corpora under 10⁷ docs use the T0 layout (passage vectors, rescoring in RAM) | `H:ram_per_doc_t0` · design point |
| Index bytes per doc, NVMe profile | 1,224 RAM + 1,040 NVMe | bytes/doc · per copy | derived (E5) | corpora ≥ 10⁷ docs use the T1 layout | `H:ram_per_doc_t1`, `H:ssd_per_doc_t1` · design point |
| Embedding per corpus doc | 1,714 tokens; ≈ 2.29 GPU-h and ≈ $25 list per 10⁶ docs | tokens/doc; GPU-h | derived (E5) | ingest is cheap and storage dominates | `H:corpus_embed_tokens_per_doc` (= `H:embed_tokens_per_day` ÷ `H:docs_embedded_per_day`); `H:embed_gpu_h_day` · design point |
| KE extraction per doc (opt-in) | 5.55 | GPU-h per 10⁶ docs | derived (E5) | ≈ $61 list per 10⁶ docs, so KE is opt-in and metered separately | `H:ke_gpu_h_day` ÷ `H:ke_docs_per_day` · design point |
| Parse CPU per doc | 31 | vCPU-ms/doc | derived (E5) | ≈ $0.37 per 10⁶ docs; never a decision driver | `H:proc_vcpu` ÷ `H:stage_parse_per_s` · design point |
| Corpora at the design point | 1,000 (600 small · 350 median · 50 large) | corpora | hypothetical | a pooled tier, not an engine per tenant | `H:corpora_active`, `H:corpus_share_*` · scenario |
| Mean size per class | 3×10⁴ · 10⁶ · 3×10⁷ (max 10⁸) | docs/corpus | hypothetical | the profile and dedicated thresholds | `H:corpus_docs_small`, `_median`, `_large`, `_max` · scenario |
| Corpus docs, all tenants | 1.87×10⁹ (3.68×10⁸ T0 layout, 1.50×10⁹ T1 layout) | docs · indexed | derived (E5) | 1.9% of `H:served_docs` | `H:corpus_docs_total`, `H:corpus_docs_ram_profile`, `H:corpus_docs_nvme_profile` · scenario |
| Corpus index per copy | 4.69 TB RAM (bytes only); 1.56 TB NVMe | bytes · per copy | derived (E5) | the floor adds ≈ 0.50 TB per copy: 3.35 TB + 1.84 TB allocated against 4.69 TB of bytes (the 600 small corpora's 1 GiB floors are 0.64 TB of that allocation) | `H:corpus_ram_bytes_per_copy`, `H:corpus_ssd_bytes_per_copy`, `H:corpus_ram_alloc_ram_profile`, `H:corpus_ram_alloc_nvme_profile` · scenario |
| Copies | 2 per region × 2 regions = 4 | replicas | E5 | availability, not load, sets replicas (550 corpus shard RPC/s at peak) | `H:corpus_copies`, `H:corpus_shard_rpcs_peak` · scenario |
| Pool nodes | 7 RAM-class + 4 NVMe-class per region; 22 in all | nodes | derived (E5) | whole nodes, replicas bin-packed with anti-affinity | `H:corpus_pool_nodes_ram`, `H:corpus_pool_nodes_nvme`, `H:corpus_pool_nodes_all` · scenario |
| Corpus index RAM, all copies | 18.7 | TB | derived (E5) | 8% of `H:index_ram_all` (232 TB): a side tier, not a redesign | `H:corpus_ram_bytes_all` · scenario |
| Largest corpus | 114 GiB RAM per copy; 2 shards | GiB; shards | derived (E5) | below the 256 GiB dedicated threshold | `H:corpus_max_gib_per_copy`, `H:corpus_max_shards` · scenario |
| Corpus churn | 2% of docs per day = 3.74×10⁷ docs/day; deletes 9.34×10⁶ docs/day | docs/day | hypothetical rate; derived volume | 85.4 GPU-h/day of embedding (2.1% of `H:embed_gpu_h_day`), in write-pool troughs | `H:corpus_churn_docs_per_day`, `H:corpus_deletes_per_day`, `H:corpus_embed_gpu_h_day` · scenario |
| Opt-in KE extraction | 41.5 | GPU-h/day | derived (E5) on a hypothetical 20% opt-in | metered separately (`corpus.ke_extract_doc`) | `H:corpus_ke_gpu_h_day` · scenario |
| Large-tenant onboarding | 10⁸ docs at 2,000 docs/s = 13.9 h; 228.5 GPU-h | h; GPU-h | derived (E5) | runs at BATCH criticality in the 74 trough GPUs | `H:corpus_onboard_max_h`, `H:corpus_onboard_max_gpu_h`, `H:write_troughs_gpus` · scenario |
| Requests that include corpora | 5% of `H:ext_peak` = 500 | req/s at peak | hypothetical | the corpus tier is RAM-bound, not CPU-bound | `H:corpus_query_peak` · scenario |
| Index COGS per 10⁶ doc-months, 4 copies | $248.8 (T0 layout) · $48.4 (T1 layout) | USD, list | derived (E5) | a metering unit per profile (`corpus.document_month{profile}`) | `H:corpus_cogs_ram_per_mdoc_month`, `H:corpus_cogs_nvme_per_mdoc_month` · scenario |
| Scenario cost | index $207.4k + storage $3.79k + GPU $42.7k = $253.9k list; $128.4k committed | USD/month | derived (E5) | 2.2% of `H:cost_total_ex_llm` ($11.6M), kept outside the base | `H:scenario_corpus_index_list`, `H:scenario_corpus_storage_list`, `H:scenario_corpus_gpu_list`, `H:scenario_corpus_list`, `H:scenario_corpus_committed`, `H:scenario_corpus_share_of_infra` · scenario |

The GPU term is priced at list. Corpus embedding runs in write-pool troughs (`H:write_troughs_gpus`), so its marginal cost may be ≈ 0 and the scenario is an upper bound on that term (`73_X13` D2).

**The `ref` corpus envelope** (worksheet v4, v0 column; §XV.9's `ref` profile runs that column on one host; O6-decomposability-6). `H:corpora_active` = 2 corpora; `H:corpus_docs_total` = 3.74×10⁶ docs (`H:corpus_docs_ram_profile` 736,000 at the T0 layout, `H:corpus_docs_nvme_profile` 3.00×10⁶ at the T1 layout); `H:corpus_replicas_per_region` = 1 and `H:corpus_copies` = 1; `H:corpus_ram_bytes_per_copy` = 9.37 GB; `H:corpus_query_share` 5% of `H:ext_peak`, so `H:corpus_query_peak` = 0.75 req/s. "Reference scale" in §XI.3.2 and §XI.3.12 means this envelope; on `ref2` (S5) each region holds one copy.

**The cost of either path, per corpus** (list, per month, index bytes only; `69_X9` §1.3 arithmetic at price book v2, not worksheet lines):

| Tenant size | Separate segment set, pooled (4 copies) | Filtered shared shards (5 public copies) | Engine per tenant (2 small nodes × 2 regions) | Shard RPCs per query, separate vs shared |
|---|---|---|---|---|
| small, 10⁴ docs (RAM profile, 77 MB per copy) | $34.5 (the 1 GiB-per-replica floor; bytes alone are $2.5) | $3.1 | ≈ $1,545 (4 × c3-highmem-8 at $0.529/h) | 1 vs 15 (all of T0) |
| median, 10⁶ docs (RAM profile, 7.7 GB per copy) | $249 | $311 | ≈ $1,545 | 1 vs 15 |
| large, 10⁸ docs (NVMe profile, 122 GB RAM + 104 GB NVMe per copy) | $4.8k (RAM profile: $24.9k) | $6.0k ($31.1k) | dedicated anyway | 1–2 vs 15–45 |

**What the tables decide.**
- **Bytes do not separate the paths.** Shared shards carry the public replica count (5 against 4) and so cost slightly more.
- **The per-tenant engine is ruled out by its floor.** At 600 small corpora, engines cost ≈ $0.93M/month against ≈ $21k pooled. This is `69_X9` F6's "each collection carries its own resource overhead".
- **Profile matters 5×.** COGS per 10⁶ document-months is $248.8 (RAM profile) against $48.4 (NVMe profile). Hence the profile threshold (`H:corpus_profile_threshold_docs`) and a metering unit per profile.
- **Whole nodes and the floor cost more than bytes.** The pool's list cost is $207.4k against ≈ $164k for bytes alone; a tenant mix dominated by small corpora makes the floor dominate (`73_X13` D2; ADR-077's revisit trigger).
- **The placement is decided by isolation, statistics, deletion and release coupling** (§XI.3.7 DD2), not by cost.

### §XI.3.4 Interfaces / API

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
- `POST /corpora/{id}/documents:fetch {urls[≤ 100]}` (MAY) fetches public URLs once through the live-fetch path under the tenant fetch profile (REQ-C6-03's tenant-private clause). It is never written back to a shared head and commits no observation. It returns a CT-047 job with a per-URL status, as `documents:batch` does (PROPOSED; REQ-X9-26 as amended).
- `GET /corpora/{id}/documents/{docId}` returns metadata, `version`, `state: accepted | indexed | failed{reason} | deleted` and `indexedVersion`.
- `GET /corpora/{id}/documents?cursor` uses CT-046.
- `DELETE /corpora/{id}/documents/{docId}` → `202 {tombstoneSeq}`.

**Selection on the read surfaces.**
- `corpora: [corp_…]` (≤ 10) and `includePublic: bool` are request fields in `extended`. The SDKs and MCP send `extended` by default (`11_B1` D3).
- `ApiKey.defaultCorpora` (CT-052, set through the admin API) applies in both profiles. A request without `corpora` uses it, so `compat` clients, MCP and the façades read private documents unchanged (ruled by Q-46(h); ADR-080 item 8). On `lite` the defaults are skipped with the warning `CORPORA_SKIPPED` (Q-47(8); ADR-080 item 16).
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
- `403 FEATURE_NOT_IN_REGION`: an intake write reached the non-home region while home is serving. While home is unreachable, intake writes get `503` with `Retry-After`, except deletes: corpus and team deletes go to the quorum, and a document delete is accepted in us-east4 as a region-originated tombstone, merged at heal (REQ-X9-20 and REQ-X9-14 as amended; ADR-080 item 12; X9-FD-6).
- **Warnings** (Search's open set, so they appear in `compat` under §I.2's rule, ratified by Q-46(c) (ADR-080 item 3); no ADR keeps them `extended`-only): `CORPUS_UNAVAILABLE` (a default corpus could not be read), `CORPUS_PARTIAL`, `CORPUS_BEHIND`, and `CORPORA_SKIPPED` (`details{tier: "lite", corpora: n}`: the key's default corpora were skipped on `lite`; Q-47(8), ADR-080 item 16).

**Idempotency.**
- `Idempotency-Key` on creates and batch jobs (CT-045).
- An upsert is naturally idempotent on `(corpus, docId, payload digest)`.
- A delete is idempotent (a second delete returns the same `tombstoneSeq`).

**Contracts** (ADR-077; the §III.15.5 rows are Part III's).

| Direction | Contracts |
|---|---|
| **Produced (new)** | CT-X9-1 the corpus and document API (owner J2); CT-X9-2 `TenantCorpusManifest` and the corpus registry (owner G5); CT-X9-3 the corpus tombstone log and heartbeat (owner J2, intake) |
| **Changed** | CT-065 (read set `TC`); CT-290 (`corpus_grants`); CT-052 (scopes, `defaultCorpora`); CT-071 (additive scope `tenant_corpus`); CT-292 (content class `tenant_corpus` and leak-channel scope rules); CT-043 (metering units); CT-201 (scope `tenant` resolves to tenant partitions) |
| **Consumed** | CT-047 (ingest jobs); CT-109 (`ContentDocument`); CT-016 (model plane); CT-I4-6 (`zdr_eligible`); CT-155 (broadcast table); CT-316 (`FilterSpec`) |

The provisional ids map to the registers as CT-X9-1…5 = CT-392…396 (§III.15.5) and INV-X9-a, -b, -c = INV-205, INV-206, INV-207 (§III.14.3); this section keeps the provisional forms, as the verbatim REQ texts use them. `TenantCorpusManifest` is not `CorpusManifest@v` (CT-382, the test corpora of §XV); the names keep them apart (`69_X9` Open question 7).

### §XI.3.5 Data model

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
       stats_id (corpus-local, smoothed), model_sets {M} (two during a cutover), 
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
- **Encryption.** Payloads, content records, segments, statistics and backups are encrypted under the corpus DEK. The DEK is wrapped by the team key (`TenantKeyring`, §XI.2.5), and optionally by a tenant-held key as well (`69_X9` F8).
- **Retention.**
  - The current version of each document is kept.
  - A superseded or deleted version stays only while a bound version references it: the hot window, 900 s, or a job pin. It is purged ≤ 24 h after that.
  - Backups are kept ≤ 30 days (PROPOSED, the RM2 bound; `H:corpus_backup_retention_days`) and restored only after the tombstone log is applied (the INV-178 analogue).
- **Never stored.**
  - Corpus content in any public store: the observation layer, crawl history, content heads, the version index, near-dup tables or quality priors.
  - Corpus content in a shared cache entry, log, trace, evaluation set or demand aggregate.
- **Probe keys** (REQ-X9-15 as amended; §III.10.1). `content_digest` is the §III.4.1 body digest (SHA-256), over the stored decoded body for `origin: fetch` and over the uploaded bytes for a push. A fetched document also keeps the `url_key`, host key and path-prefix keys of its final URL under p₀.
- **Logical vs physical.**
  - Logically, one manifest per corpus version.
  - Physically, a corpus with `ram` profile and ≤ 64 GiB per copy is one shard. Larger corpora are hash-partitioned into ⌈footprint ÷ 64 GiB⌉ shards (PROPOSED; `H:corpus_shard_target_gib`). Pooled shards are bin-packed onto pool nodes. A dedicated corpus owns its nodes.

### §XI.3.6 High-level design

**Data flow.**
1. **Write (home region).**
   1. The front door routes intake to home. It is a home-only operation (REQ-X7-02; ADR-041 item 4).
   2. The intake service validates against CT-290 grants and writes the payload to the corpus prefix (encrypted). It then commits the document row and an IntakeLog entry in one transaction, then acknowledges with `corpusVersionToken = (corpus_id, seq)`.
   3. A corpus worker extracts with D1 (CT-109) and embeds on the write pool at the tenant-ingest class: INTERACTIVE for single upserts, BATCH for jobs (ADR-019).
   4. If KE is on, F2 extracts in tenant scope (§XI.3.7 DD3).
   5. The corpus builder (G5's pure builders) writes segments and corpus-local statistics, proves readiness, and CASes the corpus registry pointer with `op_id` and the fencing epoch (INV-3, INV-12). There is one micro-release per corpus, every ≤ 10 s while there is work (PROPOSED).
   6. Pool replicas load the version. Segments replicate content-addressed to us-east4 (`39_G5` D8), and that region activates independently.
2. **Read (either region).**
   1. The gateway binds CT-290, including `corpus_grants`.
   2. H1 adds one lexical and one dense **corpus generator** per selected corpus.
   3. H2 binds `{R, M, K, TC}` at admission. For each corpus it takes the newest version bindable on `h_target` in-sync pool replicas (§IX.2.6 step 3).
   4. The scatter runs the public shards and the corpus shards in parallel.
   5. H3 rank-fuses, with corpora as separate inputs and reserved slots (§IX.3.7).
   6. Hydration reads tenant content under the corpus DEK and checks the corpus tombstone watermark.
   7. H4 reranks the union (§IX.4.6). Results serialise per §XI.3.4.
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

### §XI.3.7 Deep dives

**DD1 — Isolation as a registry of leak channels** (ADR-077 item 5; `69_X9` D5).
- *Discharges:* REQ-X9-02, -03, -07, -09, -10, -11, -18. *Invariants:* INV-147 (tenant confinement), INV-X9-a (corpus-derived data stays in scope), INV-X9-c (one-way statistics).
- **Principle.** Isolation is enumerated, not assumed. Every channel through which tenant-derived data could reach another principal is registered with a scope rule. The cross-tenant canary (REQ-X9-10) proves the registry is complete.

| # | Channel | Rule | Enforced by |
|---|---|---|---|
| 1 | Index segments | per-corpus segment sets on the pool; never named by a public manifest (CT-066) | a manifest-checker lint (REQ-X9-03) |
| 2 | Result cache, coalescing, memo | key = ADR-033 item 1 + `TC`; ZDR as before | REQ-J2-20's property test extended to `TC` |
| 3 | Lexical and filter statistics | `CollectionStats`, `TermStatsLookup` (CT-304) and `FilterStatistics` (CT-319) never include corpus docs; corpus statistics are visible only to the team | statistics provenance check; the canary terms |
| 4 | Embeddings and model state | off-the-shelf stateless encoders (HD-9); cross-tenant batching is allowed; vectors live only in corpus segments; no text-digest-keyed vector cache across scopes | HD-9 lint; scope-salted `content_key` |
| 5 | LLM prefix and KV caches | salted per tenant (REQ-I4-24); corpus content only to `zdr_eligible` deployments | ADR-077 item 8; REQ-X9-18 |
| 6 | Near-dup, quality, selection, host features (§V.3) | corpus docs never enter them | not in the leak registry's allowed sinks |
| 7 | Demand feeds (CT-018, CT-088, CT-107) | no private doc id and no corpus query text, ever; the public results of a mixed query count as usual (k-gated, INV-30) | producer test |
| 8 | KE | tenant partitions only; no shared KE statement, membership, id, truth or entity page (DD3) | REQ-X9-17 |
| 9 | HD-8 write-back (SC-033) | an `agent_job` claim whose evidence includes a private doc never enters shared KE | the write-back gate |
| 10 | Logs, traces, sinks | content class `tenant_corpus`, accepted only by corpus stores (CT-292) | emit libraries; REQ-J2-09 |
| 11 | Evaluation data | corpus text never enters a shared set; `eval_logging` covers private result ids and queries only, region-confined and team-scoped (ADR-064 as amended by ADR-077) | INV-173 provenance validator |
| 12 | Highlights cache (H5) | keyed by `content_key`, which carries the corpus scope | REQ-X9-09 |
| 13 | Errors and existence | a foreign corpus or id answers 404 or "not found", like an unknown one | REQ-X9-02 |
| 14 | Backups and NVMe residue | encrypted under the corpus DEK; destroyed by shredding | REQ-X9-11 |

- **Decision.** Chose a registry, a content class and a canary.
  - *Switch when:* a regulated tenant needs hardware isolation → dedicated placement (DD2) plus CMEK.
  - *Deliberately not:* per-tenant processes on shared nodes. They add overhead without closing any registered channel.

**DD2 — Retrieval: placement, fusion and score comparability** (ADR-077 items 2–4; `69_X9` D2–D4).
- *Discharges:* REQ-X9-03, -04, -05, -06, -07, -16, -22, -23. *Invariants:* INV-11 (one read set per request, `TC` included), INV-17 (unchanged for public tiers), INV-X9-c.
- **Placement.** Corpora sit on a pooled tier, so a corpus query is one RPC to a segment set sized to the corpus, not a filter evaluated by 15–45 public shards. Public shards, releases and statistics are untouched, so "the public index holds no tenant data by construction" (`51_J2` §5.6) stays a structural fact.
- **Publication.**
  - Each corpus publishes like a tiny release: materialise, prove output-complete at an IntakeLog cut, then CAS a fenced, forward-only pointer.
  - Binding follows ADR-034's rule per corpus, and `TC` joins the read-set token (CT-065).
  - A cursor or job tool call binds `TC` per page or call.
  - Corpus versions are not pinnable beyond the hot window: a pinned public release binds the current corpus versions and records them.

  - Crash recovery follows the web publication protocol's steps (P1–P7, §III.7.2), scaled to one corpus: an unfinished materialise or readiness step leaves the pointer unmoved, and a retried CAS with the same `op_id` is a no-op while a stale epoch is refused (INV-3, INV-12).
- **Fusion** (§IX.3.7 states the H3 side).
  - Each corpus contributes its lexical and dense lists as **separate RRF inputs**, with `scores_comparable = corpus_local` (`42_H3` D1). The private weight budget `w_corpus` (per class, CT-H3-02) is split evenly across the selected corpora.
  - **Reserved slots:** when any corpus returns candidates, ⌈W/5⌉ rerank window slots (11 of `auto`'s 55; `lite` reads no corpora and reserves none, Q-47(8), ADR-080 item 16) go to the best corpus candidates in fused order (`42_H3` D4). The rerank pair count is unchanged, so GPU cost per query is unchanged.
  - H4's cross-encoders then score query–passage pairs. Their scores do not depend on corpus statistics, so cross-scope order is decided there, on comparable scores.
  - H4 D6's authority and quality features do not exist for private docs. Those docs take the feature's neutral value, never 0 (§IX.4.6). A K1 mixed slice gates the blend (§XI.3.11).
- **Statistics.** Corpus BM25 uses corpus-local document frequencies, smoothed toward the bound public release's df with a pseudo-count of N₀ = 10⁴ documents (PROPOSED). A 10³-document corpus then scores sanely, and a 10⁷-document corpus is barely affected. The flow is one-way: public → tenant only (INV-X9-c).
- **Near-duplicates across scopes.** None are collapsed in `compat`: a private copy and a public copy are separate results, which matches Q-44(a)'s parity reading. In `extended`, a private doc whose content digest equals a public result's is collapsed with `alternates[]`, the private copy first.
- **Latency.**
  - The corpus RPC runs inside the public scatter's deadline. A corpus generator that misses its sub-deadline yields `CORPUS_PARTIAL`, never a silent drop (INV-8).
  - Target: ≤ 50 ms added to the tier's p99 (REQ-X9-23; `H:corpus_added_p99_ms`). A small corpus shard answers in a few ms against ≈ 20 ms CPU for a 1.3×10⁸-document public T0 shard (`H:cpu_ms_shard_t0`; `H:served_t0` ÷ `H:nodes_t0`).
- **Admission.** Single upserts embed at INTERACTIVE class and batch jobs at BATCH class on the write pool; ingest is capped per team (`H:corpus_ingest_cap_docs_s_team`), and the pool enforces a per-tenant share of corpus shard RPCs (`41_H2` layer 2), so one tenant's flood cannot move another's p99 (REQ-X9-22).
- **Decision.** Chose separate rank-fused inputs, reserved slots and corpus-local smoothed statistics.
  - *Switch when:* multi-corpus requests exceed 20% and K1 shows RRF dilution across a tenant's corpora → a DFS pre-phase across the tenant's own selected corpora (`69_X9` F7) and score-merging inside the tenant scope.
  - *Deliberately not:* score-merging public and private lists after normalisation (`42_H3` D2(d)).

**DD3 — The Knowledge Engine: tenant scope without shared contamination** (ADR-077 item 6; `69_X9` D6).
- *Discharges:* REQ-X9-17. *Invariants:* INV-9 (shared ids), INV-15, INV-X9-a.
- **Opt-in.** Extraction runs only when `keExtraction: on`. Search over corpora needs no KE, and extraction costs ≈ 2.4× embedding per document (§XI.3.3).
- **Pipeline.**
  - F2 runs its templates on tenant docs, and claims carry scope `tenant:<team_id>` (`29_F1` D10).
  - F3 resolves mentions in tenant scope. They may attach to public entities only as tenant overlay links, or mint a tenant-scoped id (`ent_t…`). They never change shared memberships, never mint shared ids and never count toward merge breadth (`31_F3` tenancy rule).
  - Tenant claims and KE statements live in **tenant KE partitions** keyed `(tenant scope, primary type, H(entity_id) mod n)`. They never live in shared partitions, so shredding and `t_safe` stay per tenant.
- **Truth.** There is no truth fusion across scopes at C3. A tenant view shows the public KE statement and the tenant-sourced KE statement side by side, each with its scope and citation, and a conflict is disclosed, not resolved. F4 never sees tenant evidence.
- **Reads.**
  - A KQ plan with `scope.tenant` reads public ∪ own partitions (CT-201). `t_safe(scope)` takes the minimum over both, so a stalled tenant partition ages only that tenant's plans (`33_F5` D5 option (b)).
  - Entity pages (view a) are public and never render tenant facts.
  - Another team's tenant-scoped entity id answers like an unknown id.
- **Decision.** Chose an opt-in tenant scope in tenant partitions.
  - *Switch when:* tenants ask for Agent Monitors over their own entities → the C2 surface with `scope.tenant`.
  - *Deliberately not:* tenant evidence in shared truth discovery, which would let one tenant's documents move every customer's facts.

**DD4 — Deletion and removal** (ADR-077 item 7; `69_X9` D7).
- *Discharges:* REQ-X9-13, -14, -15. *Invariants:* INV-4 (removal dominates; the tenant reach row), INV-X9-b (tenant deletes dominate within the corpus).
- **Per-document deletes** use the corpus tombstone log (CT-X9-3), not the global deny set.
  - Enforcement is at read time against the **current** tombstone watermark, whatever `TC` is bound:
    - the pool's live deletion bitmap (not versioned);
    - the hydration gate;
    - the result-cache re-check (a hit whose private members include a deleted doc is a miss, as ADR-033 item 6(b) does for deny hits);
    - job-output readers (citations and quotes redacted, ADR-049 §5);
    - KE tenant partitions (claims whose `source_key = (corpus, doc, version)` are withdrawn).
  - Target LT2 p99 ≤ 30 s in both regions.
  - A replica whose applied watermark lags the tombstone heartbeat by more than `D_max_corpus` = 5 min (`H:d_max_corpus_s`) stops serving that corpus (fail closed, `CORPUS_PARTIAL`).
  - Bytes go at the next corpus compaction, ≤ 24 h, which writes a byte-absence audit record (`corpus_purge_lag_h`). No hold defers the purge of a tenant's own delete: a §512(g) put-back hold or a voluntary or policy hold never delays it, and a copy under a legal preservation obligation is moved to the sealed legal-records store, under that store's key, by the same compaction (Q-50; ADR-081 item 1; REQ-X9-13 as amended). The compaction also drives the class-21 removal of the document's quotes from stored job outputs ≤ 24 h, and its audit records feed the class-35 receipts (Q-47(5); ADR-080 item 13).
- **Why not the deny set for documents.** CT-071 is replicated to every enforcement point in both regions, including public shards that never hold tenant docs, and is committed by a 5-voter quorum sized for public removals.
  - A tenant bulk-deleting 10⁷ docs would inflate the global set and the quorum's write rate.
  - It would also expose tenant document keys to planes with no business holding them.
  - A tenant-local log keeps tenant deletes inside the tenant boundary.
- **Corpus and team deletes** use CT-071 with an additive scope value `tenant_corpus` (Q-38 C6 allows additive enum values) and the existing basis `tenant_delete`.
  - The record is quorum-committed, enforced everywhere within RM1's hard bound (≈ 10 min 20 s, §III.10.4; typically one epoch), and then unloaded.
  - The DEK is destroyed ≤ 24 h after acceptance, which makes segments, payloads, NVMe residue and backups undecryptable (`69_X9` F8). The corpus id stays reserved.
  - Team deletion deletes every corpus, then destroys the team key (REQ-J2-19).
- **Public bases' reach into corpora** (product policy, ruled by Q-46(g), ADR-080 item 7; K3 review and counsel confirmation open, OQ-478, RK-304).
  - Corpus content is the tenant's upload, held for the tenant.
  - Corpus readers enforce `policy` (safety, including §2258A handling), `legal_takedown` and `court_order` suppressions, matched on `content_digest`, and on URL keys for documents that entered through `documents:fetch` (the §III.10.1 tuple: `url_key`, host key and path-prefix keys of the final URL). A `legal_takedown` of a corpus document also holds purge through the §512(g) put-back hold window, unless the tenant deletes the document (Q-46(e)), and records a CT-294 strike (REQ-K3-09; ADR-053 item 1 as amended).
  - `noindex`, `owner_request`, `erasure`, `usage_pref` and `vendor_withdrawal` govern our public index and do not reach a tenant's uploads. A removal request about corpus content is routed to the tenant.
  - A one-shot fetch of a URL that is suppressed under a blocking basis is refused (`SOURCE_NOT_AVAILABLE`), as live fetch is (§III.10.2).
- **ZDR and compliance profiles** (ADR-077 item 8; ruled by Q-46(f), ADR-080 item 6; OQ-477 closed). A ZDR team may hold corpora: storing its uploads is the retention contract it asked for, under class `tenant_corpus` until deleted. Queries over corpora stay ZDR (no result cache, no stored events, ADR-045 item 6's hold), and any LLM call carrying corpus content reaches only `zdr_eligible` deployments (REQ-X9-18, REQ-X9-19).
- **Regions and model cutover** (ADR-077 items 9–10). Intake writes are home-only; both regions serve, binding `TC` locally (REQ-X9-20). During a home outage intake answers `503` with `Retry-After`, while corpus and team deletes still reach the quorum from either region, and a document delete is accepted in us-east4 as a region-originated tombstone, merged into home's log at heal and applied by home before it serves (Q-47(4); ADR-080 item 12; REQ-X9-20 and REQ-X9-14 as amended). Corpora are in the embedding-cutover gating set: no region retires `M_from` while an active corpus lacks new-`M` vectors (REQ-X9-21; ADR-016 Rule T as amended).
- **Decision.** Chose a tenant-local tombstone log for documents and the quorum plus crypto-shredding for corpora.
  - *Legal holds* are CT-364 `LegalHold`s on the document, corpus or team. They never defer a tenant's own delete: a document delete purges its bytes ≤ 24 h after acceptance, a corpus or team delete also destroys the corpus DEK ≤ 24 h after acceptance, and the purge reaches a class-27 export of the deleted bytes. A hold that records a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep) keeps its copy, but only in the sealed legal-records store: the copy is moved there and re-encrypted under that store's key at seal time, never served, read only under restricted and audited access, and destroyed when the obligation ends. A hold with no legal obligation behind it (the §512(g) put-back hold, a voluntary or policy hold) loses to the delete (Q-50; ADR-081 item 1, amending ADR-080 items 5 and 35; INV-186 as amended; REQ-K3-20; REQ-X9-13 and REQ-X9-14 as amended). Holds still defer purges driven by another basis, such as a `legal_takedown` of a document the tenant keeps. The residual legal risk is logged for counsel (RK-312, mitigated by Q-50; OQ-497).
  - *Deliberately not:* history or Snapshot over corpora.

### §XI.3.8 Trade-offs & alternatives

| Concern | Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|---|
| Placement | **pooled corpus serving tier, a segment set per corpus; dedicated above 256 GiB per copy** · filtered shared shards · an engine per tenant | Shared shards fold tenant terms into public statistics, cannot crypto-shred, fan out 15–45 RPCs and leak on one missed filter. An engine per tenant has a ≈ $1.5k/month floor (`69_X9` F6's per-collection overhead) | a regulated tenant requires dedicated hardware: dedicated placement plus CMEK | ADR-077 item 2 |
| Intake | **push API plus one-shot public-URL fetch** · managed connectors · authenticated crawl | Connectors and authenticated fetch need third-party credential custody and per-tenant robots and identity (`18_C4` OQ 8) | ≥ 3 enterprise tenants ask for the same source system: a connector framework with K3 review | ADR-077 item 1 |
| Federation | **index tenant text (SC-031)** · query-only federation to the tenant's own index (`69_X9` F2's pattern, via Connect C2) | Federation keeps text out but cannot fuse, rerank or extract over it | a tenant forbids any copy of its text: a Connect provider pointing at its endpoint | ADR-077 item 1 |
| Cross-scope fusion | **separate RRF inputs, reserved slots, union rerank** · normalised score merge · public and private dense merged by cosine | No common scale across statistics domains (`69_X9` F7; `42_H3` D2(d)). Cosine merging is possible (same `M`) but loses the reserved-slot guarantee and calibrates poorly across domains | K1 shows the reserved slots over-serve private docs on a public-intent slice | ADR-077 item 4 |
| Tenant lexical statistics | **corpus-local, smoothed toward the public prior (N₀ = 10⁴)** · public statistics only · a pure local IDF | Public-only mis-weights tenant jargon. Pure local is noisy below 10³ docs | measured nDCG on small corpora | ADR-077 item 4 |
| Per-document delete | **tenant tombstone log, read-time, never pinnable** · CT-071 per document | The global deny set would carry tenant keys to every plane and inflate the quorum | — | ADR-077 item 7 |
| ZDR teams | **corpora allowed as an explicit retention contract** · refused like Websets | Refusal blocks the Enterprise combination `69_X9` F2 advertises. Explicit retention of uploads is the feature itself | — (ruled by Q-46(f)) | ADR-077 item 8; ADR-080 item 6 |
| KE | **opt-in tenant partitions, overlay reads** · no KE · shared KE | Shared KE lets one tenant poison or reveal facts. No KE loses typed entities over private docs | — | ADR-077 item 6 |
| Corpus regions | **both regions serve; intake writes go home** · home-only corpora | Home-only corpora would force a corpus-including request's affinity and break region-loss availability (ADR-056) | — | ADR-077 item 9 |
| Capacity accounting | **a scenario column outside the base, sized with the floor and whole nodes** · fold into the base · bytes-only per-GiB pricing | Folding commits the base to a market no signal supports. Bytes-only pricing understates a pooled tier at small scale | K1 or a market signal replaces the hypothetical populations (REQ-X13-02) | ADR-077; `73_X13` D2; ADR-080 item 19 (Q-47(11)) |

### §XI.3.9 Failure modes & drills

| Fault | Detection (§XI.3.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A cache-key regression drops `TC` or the tenant | REQ-J2-20 property test; production diff sampler | flag to tenant-key everything; flush; fix | INV-147, INV-X9-a | X9-FD-1 |
| Both pool replicas of a corpus are lost in one region (at S7 the region's one pool node; the two-replica case is REQ-X9-03's S8 clause, simulated at S7) | `corpus_generator_errors`; replica health | `CORPUS_PARTIAL` (explicit corpora → `503` naming the corpus), never a silent public-only answer; re-load from the segment store | INV-8 | X9-FD-2 |
| The tombstone feed stalls at a replica | `corpus_tombstone_age_s` > 5 min | the replica stops serving the corpus; others serve; catch up from the log | INV-X9-b | X9-FD-3 |
| A corpus is deleted while an Agent run cites it | CT-071 epoch at job-output readers | in-flight tool calls drop the corpus at hydration; stored outputs redact citations; the run continues on the public web | INV-4, INV-X9-b | X9-FD-4 |
| A tenant revokes its CMEK grant | `cmek_grant_failures` | replicas unload within the 5-min re-check; requests get `403 CORPUS_KEY_UNAVAILABLE`, or the warning `CORPUS_UNAVAILABLE` for default corpora | INV-8 | X9-FD-5 |
| Home region loss during a bulk ingest | front-door health; ingest job stalls | intake refuses with `503` and `Retry-After` (writes are home-only; a misrouted write while home serves gets `403`, REQ-X9-20); corpus and team deletes still reach the quorum (REQ-X9-14); a document delete is accepted in us-east4 as a region-originated tombstone, invisible there within LT2 and present in home's log after heal (REQ-X9-20; ADR-080 item 12); reads continue in us-east4 on the last replicated versions; the job resumes on heal by IntakeLog position | INV-10, INV-16 | X9-FD-6 |
| An embedding cutover with a large corpus lagging | `corpus_reembed_progress` | the old `M` is not retired while any active corpus lacks new-`M` vectors (Rule T extended); the corpus re-embeds at BATCH class | INV-164 v2, INV-11 | X9-FD-7 |
| One tenant floods ingest or queries | `corpus_ingest_rate_by_team`; `corpus_rpc_share_by_team` | `429 CORPUS_INGEST_RATE`; the per-tenant RPC share at the pool (`41_H2` layer 2) | INV-6 | X9-FD-8 |
| A new shared store is added without registration | the cross-tenant canary finds a token | fail the release gate; purge the store; register the channel | INV-X9-a | X9-FD-9 |

Drill ids `X9-FD-n` are the global ids of ADR-059 item 6; K2's catalogue (CT-360, §XII.2) registers them.

### §XI.3.10 Evolution

| Stage | Shape |
|---|---|
| **v0 → S6** | Hooks only, all present from S0: the TenantContext; `tenant_id` in the cache key; the KQ `scope.tenant?` field; the fetch profile's tenant scope (REQ-C6-03); the CT-071 basis `tenant_delete`; the content-class field; F1's scope column. No corpus API |
| **S7 (C3), reference scale** | The intake API; a corpus serving pool of one node per region (the §XI.3.3 `ref` envelope; 2 replicas, multi-shard corpora and dedicated placement are REQ-X9-03's S8 clause); per-corpus publication; `TC`; rank fusion with reserved slots; the tombstone log; per-corpus DEKs; the cross-tenant canary; opt-in KE tenant partitions; metering; both façades (§XI.2). The second-region clauses follow S5 (the ladder edge "S5 → S7 for S7's second-region clauses only") |
| **Design point** (scenario) | 1,000 corpora, 1.87×10⁹ docs; 22 pool nodes (7 RAM-class + 4 NVMe-class per region; `H:corpus_pool_nodes_all`); dedicated placement for any corpus > 256 GiB per copy; optional CMEK |
| **100× tenants** (10⁵ corpora) | Cold corpora offload to the segment store and load on first query (`69_X9` F6's `OFFLOADED` state), with a disclosed first-query latency; pool bin-packing by recency |

**Deliberately not built, at any tier above.**
- **Credential-holding connectors and authenticated crawling.** Credential custody and per-tenant robots and identity are a K3-reviewed project of their own.
- **Per-end-user document ACLs.** Audiences are separated by corpus plus key scopes. *Switch when* ≥ 3 tenants need per-user permissions: an `aclTags` hard filter bound to a signed end-user claim, never a caller-supplied list.
- **Corpora shared across teams.** Organisations are C3 too. Revisit with org-scoped grants.
- **Snapshot over corpora.**
- **Any training on tenant data** (HD-9).

### §XI.3.11 Observability & evaluation

- **Lanes (ADR-059 registry as amended by ADR-077; INV-7).** The rows of lanes LT1, LT2 and LT3 are registered in §III.5.

  | Lane | Clocks | Target |
  |---|---|---|
  | **LT1** tenant ingest → retrievable | `t_tenant_ack` → `t_corpus_act` of the first corpus version indexing that doc version, per region | p50 ≤ 10 s, p99 ≤ 60 s home; p99 ≤ 120 s second region (PROPOSED) |
  | **LT2** tenant delete → invisible | `t_tenant_del` → every in-scope replica's applied tombstone watermark | p99 ≤ 30 s (PROPOSED) |
  | **LT3** corpus delete → shredded | `t_rm_accept` → DEK destroyed | ≤ 24 h; no hold defers it, and a copy under a legal preservation obligation is re-encrypted into the sealed legal-records store first (Q-50; ADR-081 item 1) |

  New clocks: `t_tenant_ack`, `t_corpus_act`, `t_tenant_del`.
- **Metrics.**
  - Freshness and deletion: `lt1_ingest_to_searchable_s`, `lt2_delete_to_invisible_s`, `corpus_tombstone_age_s` (alarm at 2 min, fail closed at 5 min), `corpus_manifest_age_s`.
  - Leaks: `cross_tenant_canary_hits` (must be 0; pages and gates), `leak_registry_unregistered_sinks` (must be 0), `public_manifest_corpus_refs` (must be 0).
  - Serving: `corpus_generator_p99_ms`, `corpus_partial_rate`, `CORPUS_UNAVAILABLE` and `CORPUS_BEHIND` rates, `reserved_slot_fill_rate`.
  - Load: `corpus_ingest_queue_depth`, `corpus_ingest_rate_by_team`, `corpus_rpc_share_by_team`, pool RAM fill per node.
  - Capacity: the floor share `H:corpus_ram_alloc_ram_profile` ÷ `H:corpus_ram_bytes_per_copy`, measured against the scenario (`73_X13` D2).
  - Keys: `kms_unwrap_ms`, `cmek_grant_failures`.
  - Lifecycle: `corpus_reembed_progress`, `shred_lag_h`, `corpus_purge_lag_h` (`t_tenant_del` → the document's bytes absent from every corpus store; ≤ 24 h whatever holds exist, because a legally preserved copy lives in the sealed legal-records store, not a corpus store; Q-50) and the per-compaction byte-absence audit record (REQ-X9-13 as amended).
- **The cross-tenant canary audit** (REQ-X9-10) runs on the K2 canary harness (REQ-K2-09):
  1. Canary teams own canary corpora seeded with unique tokens.
  2. Other canary teams and public-only requests query for those tokens continuously, through Search, Contents, Answer and the façades.
  3. Every registered shared store is scanned: the public term dictionary, the observation layer and crawl history, near-dup tables, CT-018/CT-088 outputs, shared KE partitions, evaluation sets and log sinks.
  4. Any hit pages K3 and fails the release gate.
- **K1 gate class.** A **mixed slice** (fixture `X9-FX-1`): a fixed synthetic corpus we own (no tenant data), with private-only, public-only and mixed-intent queries. It gates the fusion weights and reserved slots per class, by worst slice (REQ-B4-12). A public-only regression > the slice tolerance blocks.

### §XI.3.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test level (§XV.5) |
|---|---|---|---|---|
| REQ-X9-01 | S7 | contract suite; identical-digest upsert → no new version; `If-Match` mismatch → 409; batch job counts | deterministic | L2 |
| REQ-X9-02 | S7 | profile matrix (`corpora` in `extended`; `defaultCorpora` in both); foreign corpus → 404; compat schema validation; `lite`: explicit `corpora` or `includePublic` → 400 in both profiles, `defaultCorpora` skipped with `CORPORA_SKIPPED` (ADR-080 item 16) | deterministic | L2 + L4 |
| REQ-X9-03 | S7 (replica, shard and dedicated-node clauses at S8, simulation at S7) | manifest lint: no corpus segment in any public manifest; public build with canary corpora → 0 canary terms in public statistics | deterministic | L0 + L3 |
| REQ-X9-04 | S7 | crash after each publication step → recovery per the P1–P7 steps (§III.7.2; §XI.3.7 DD2); a forward-only registry | deterministic | L3 |
| REQ-X9-05 | S7 | trace audit: one `TC` per request and per tool call; cache property test over `TC` | deterministic | L1 property + L4 |
| REQ-X9-06 | S7 | explain record shows separate inputs; reserved-slot test; K1 mixed slice passes | deterministic + eval | L2 + K1 |
| REQ-X9-07 | S7 | statistics provenance; a 10³-doc corpus ranking golden | deterministic | L1 |
| REQ-X9-08 | S7 | filter matrix over private docs | deterministic | L2 |
| REQ-X9-09 | S7 | registry lint: every sink and store declares a corpus rule; unregistered → receives nothing tagged | deterministic | L0 + L1 |
| REQ-X9-10 | S7 | seeded leak → detected; release gate fails | deterministic | L4 |
| REQ-X9-11 | S7 | crypto-shred test: a deleted corpus's backup is undecryptable | deterministic | L4 |
| REQ-X9-12 | S7 | grant revoked → unload ≤ 5 min; `403 CORPUS_KEY_UNAVAILABLE` | deterministic | L4 |
| REQ-X9-13 | S7 | delete-then-read matrix (Search, Contents, cache hit, Answer, stored Agent output, KE) within the p99; stale-watermark → corpus not served; restore test → a backup restored only after the log is applied; byte-absence audit → `corpus_purge_lag_h` ≤ 24 h; a document under a put-back or policy hold deleted by its tenant → its bytes purged ≤ 24 h, its export included (ADR-080 item 5; a document delete destroys no corpus DEK); a document under a legal preservation hold deleted by its tenant → absent from every corpus store ≤ 24 h and present only in the sealed legal-records store (Q-50; ADR-081 item 1); its quotes in stored job outputs → purged ≤ 24 h (class 21; ADR-080 item 13); tenant-scope KE pages → no deleted document's KE statements (REQ-O6-202) | deterministic | L3 + L4 |
| REQ-X9-14 | S7 | corpus delete → no read path returns it after RM1; DEK destroyed ≤ 24 h; id not reusable; a held corpus deleted by its tenant → unbound after RM1, purged and shredded ≤ 24 h whatever hold exists, a legally preserved copy having been sealed under the legal-records store's key first (ADR-080 item 5; Q-50, ADR-081 item 1); a delete proposed from us-east4 → unbound in both regions | deterministic | L3 + L4 |
| REQ-X9-15 | S7 | basis × corpus matrix: policy, legal and court suppressions reach; the others do not; host- and prefix-scope cases; `legal_takedown` → put-back hold and CT-294 strike; a put-back-held document deleted by its tenant → purged ≤ 24 h, strike kept (ADR-080 item 5); fetch of a blocked URL refused | deterministic | L2 |
| REQ-X9-16 | S7 | LT1 histogram meets target at reference scale (the §XI.3.3 `ref` envelope); `x-<P>-corpus-after` wait and `CORPUS_BEHIND` | deterministic | L7 on `ref` |
| REQ-X9-17 | S7 | tenant claim never in a shared partition; no shared id minted; entity page unchanged; foreign tenant entity id → not found; a `scope.tenant` cursor with `traversal_wall_s` > 1,800 s → `pin_kind = timestamp`, no tenant base (ADR-080 items 10–11) | deterministic | L2 + L3 |
| REQ-X9-18 | S7 | routing test: corpus-content call with no eligible deployment → typed error, never rerouted | deterministic | L2 |
| REQ-X9-19 | S7 | ZDR team with a corpus: ZDR canary clean outside corpus stores; corpus queries never cached | deterministic | L4 |
| REQ-X9-20 | S7 | intake at us-east4 → routed home or 403; home unreachable → `503` with `Retry-After`; corpus served from us-east4 after replication; a document delete during the home loss → invisible in us-east4 within LT2 and in home's log after heal (ADR-080 item 12) | deterministic | L4 + L7 |
| REQ-X9-21 | S7 | cutover drill X9-FD-7: old `M` retained until the corpus is re-embedded | deterministic | L3 |
| REQ-X9-22 | S7 | overload drill X9-FD-8: no foreign tenant's corpus-including p99 moves beyond REQ-X9-23's +50 ms | deterministic | L7 on `ref` |
| REQ-X9-23 | S7 | latency test: tier p99 with and without corpora at reference scale (the §XI.3.3 `ref` envelope) | measured | L7 on `ref` |
| REQ-X9-24 | S7 | X9-FD-2 and X9-FD-5: error or warning, never a silent public-only result | deterministic | L4 |
| REQ-X9-25 | S7 | metering matrix for the corpus units | deterministic | L2 |
| REQ-X9-26 | S7 | tenant-fetch isolation test (REQ-C6-03's S7 clause); no shared-head write; no observation or admission record for the fetched URLs | deterministic | L3 |
| REQ-X9-27 | S7 | metric-catalogue lint for §XI.3.11's metrics and lanes LT1–LT3 | deterministic | L0 |
| REQ-O6-201 | S7 | per surface (Agent, Websets, Search Monitors): the persisted selection read back; a grant revoked mid-run unused at the next bind; on `X9-FX-5`, each newly indexed private document delivered once across two monitor runs | deterministic | L2 + L4 |

Five hooks name fixtures. Their ids are CT-383 rows in the `<ROW>-FX-<n>` form (REQ-X10-11; O6-decomposability-5, O6-coverage-fidelity-10), and S7-C and S7-D build them: `X9-FX-1` (the K1 mixed slice of §XI.3.11: a synthetic corpus we own, with private-only, public-only and mixed-intent queries; REQ-X9-06); `X9-FX-2` (the 10³-document ranking golden; REQ-X9-07); `X9-FX-3` (canary corpora with unique tokens and canary teams, the population the seeded-leak test of REQ-X9-10 runs on the harness of `J2-FX-3`, §XI.2.12); `X9-FX-4` (the batch-ingest set with expected counts and per-item failures; REQ-X9-01); `X9-FX-5` (two monitor runs over a corpus with documents indexed between them; REQ-O6-201). REQ-X9-26's fixture is REQ-C6-03's tenant-private isolation fixture and takes its id with REQ-C6-03 (Part IV).

**Part XIII walk REQs that exercise this section:** the tenant-corpus walk that Q-47(16) adds to Part XIII (ADR-080 item 24; OQ-481 closed) runs ingest → search → delete → cross-tenant canary through this section; the REQ-X9 ids it exercises are listed with the walk.

**Hardening hook** (§XV.3 row X9).
- **Day-one hook:** §XI.3.10's v0 row.
- **Configured off at S7** (nothing in this section runs before S7, §XI.3.10): pool replicas, multi-shard corpora and dedicated placement (REQ-X9-03's S8 clause; O6-decomposability-1).
- **Simulation proof (N ≥ 2), at S7:** two replicas of one corpus and a two-shard corpus on the virtual clock, with one replica held at a stale tombstone watermark (it stops serving the corpus, REQ-X9-13) and both replicas lost (X9-FD-2); plus two teams' corpora on one pool node running the cross-tenant canary and a delete-then-read.
- **Cashed in:** S7 (one pool node per region), S8 and S9 (replicas, shards and dedicated placement). The §XV.3 X9 row is Part XV's share.

### §XI.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-379, re-read 2026-11-30): "searches the public web and select private data sources".
> - **DISCLOSED** (S-108, `what-is-enterprise-search`, 2026-11-24, re-read 2026-11-30): on Enterprise plans it "can also index proprietary, private, or domain-specific sources alongside the public web", and it advises sending "only the query in the web call, never internal document text".
> - **UNKNOWN** (S-379, S-108, as of 2026-11-30): the API, isolation, fusion and deletion.
