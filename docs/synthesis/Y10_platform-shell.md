# Y10 — Platform shell stream synthesis (L2): gateway, keys, admission, spend, metering and the billing boundary; developer surfaces, tenancy, data handling, residency and abuse

**Stream:** J (platform shell, thin per Q-4 ⚑)
**Ledger row:** Y10 (synthesises J1–J2; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T02:24:46Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief)
**Mode:** living until stream J closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:** medium-high on the wire contract and the mechanism families. Exa's product contract is E2, and both notes re-read it on 2026-11-29 (`50_J1` header; `51_J2` header). The mechanisms are E4, and each load-bearing conclusion has at least two source families (`50_J1` §3 triangulation table; `51_J2` F6–F13). Medium on the composition. The two notes were written in parallel: `51_J2` had no J1 note to read (`51_J2` header, OQ-306), and they disagree on four concrete parameters (revocation bound, key format, leaked-key handling, secret storage; §9.3). Medium-low on every PROPOSED number: lease sizes, quota-split floors, revocation bounds, quarantine windows and hold windows are E5 starting points. Three platform cardinalities are hypothetical (`teams_active`, `api_keys_total`, MCP share). Low on Exa internals. Exa documents its limits, ledger semantics and key contract, discloses its EU residency design, and says nothing about its limiter, its spend enforcement, its metering pipeline or its tenant isolation (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`50_J1` D6, `51_J2` F4), a capacity id quoted by a note (`` `bud_lite_admit` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`, `SC-`). The J-stream register deltas are folded (`docs/research/README.md` rows 50_J1, 51_J2: "done (folded)"). This file therefore uses **final register ids**, and gives the note's provisional id on first use where it helps, for example INV-146 = `INV-J1-a`. A line that adds, compares or combines numbers from both notes says "synthesis arithmetic". A line that proposes how X2 might reconcile the notes says "reconciliation proposal (synthesis)". Neither kind adds a fact. Exa facts are as of 2026-11-29 (Q-20), except the EU disclosure, which is dated 2026-11-13. Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1, dated) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:** J1 (gateway, auth, quotas, metering and the billing boundary) and J2 (developer surfaces and tenancy). Both are thin by ruling (Q-4 ⚑; ledger rows J1, J2). Both implement the shell that `11_B1` had already specified at contract level (`50_J1` scope box; `51_J2` §1.1).

**Notes read in full:**

| Note | Path | Findings · decisions · REQs | Folded register ids |
|---|---|---|---|
| 50_J1 | `docs/design/50_J1_gateway-auth-metering.md` | F1–F9 · D1–D11 · FM-1…12 · REQ-J1-01…32 | CT-287 (`CT-J1-1` AdmissionContext), CT-288 (`CT-J1-2` UsageStatementLine), CT-289 (`CT-J1-3` CreditEvent/EntitlementChange); CT-043, CT-044, CT-052 refined; INV-146 (`INV-J1-a`, bounded spend; candidate), INV-6 refined, INV-16 confirmed; CL-628…635; CF-152…154; OQ-302…305 (OQ-043 recommendation); RK-190…192; DI-399…402; S-782…795 (plus re-reads of S-045, S-047, S-053…055, S-066) |
| 51_J2 | `docs/design/51_J2_developer-surfaces-tenancy.md` | F1–F13 · D1–D10 · FD-1…8 · REQ-J2-01…22 | CT-290…296 (`CT-J2-01…07`); CT-018, CT-050, CT-052 refined; INV-147…149 (`INV-J2-a…c`; candidates), INV-10 confirmed with the CF-069 amendment; CL-636…643; CF-069 (`CF-J2-1`), CF-155 (`CF-J2-2`); OQ-306…312; RK-193…196; DI-403…406; S-796…809 (plus re-fetches of S-024, S-065) |
| fold | (coordinator fold of 50_J1 and 51_J2) | — | CF-156, CF-157, CF-158 (fold-detected J1/J2 conflicts) |

**Register rows read:** contracts CT-016, CT-018, CT-041…045, CT-047, CT-050…053, CT-058, CT-060, CT-065, CT-071, CT-102, CT-108, CT-153, CT-155, CT-226, CT-252, CT-271, CT-277, CT-285, CT-287…296; invariants INV-6, INV-10, INV-14, INV-16, INV-19, INV-146…149; conflicts CF-069, CF-152…158; open questions OQ-043, OQ-049, OQ-064, OQ-086, OQ-100, OQ-302…312; risks RK-016, RK-038, RK-048, RK-102, RK-190…196; design inputs DI-399…406; claims CL-628…643; scope SC-010, SC-011, SC-013, SC-019…021, SC-025, SC-029, SC-031, SC-032, SC-034, SC-040, SC-041; sources S-024, S-045, S-047, S-053…055, S-065, S-066, S-630, S-637, S-782…809; glossary rows from "GCRA" to "crypto-shredding". **Frame:** `Y2` §4.1 (the gateway and platform shell box, and the client row with the MCP adapter and SDKs), §4.2 (component register row "Gateway & platform shell"), §4.3 R1, R9, O1–O3, §5 (MCP, SDK, and the auth/keys/quotas/compliance summaries), §10 G1 rulings, §14 REQ index (REQ-B1-52…58).

**Contract-id map used below** (from `contracts.md`; the notes use B-stream provisional ids): CT-B1-15 = CT-041 error registry · -16 = CT-042 request identity · -17 = CT-043 metering event · -18 = CT-044 admission headers · -19 = CT-045 `Idempotency-Key` · -21 = CT-047 job model · -24 = CT-050 MCP · -25 = CT-051 SDK · -26 = CT-052 team keys · -27 = CT-053 compliance and residency profiles · -32 = CT-058 response profile · CT-B3-01 = CT-065 read-set token · CT-B3-07 = CT-071 deny set. CT-B1-34 (webhook delivery) is CT-060.

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger rows J1 and J2 still read `open` (`docs/research-ledger.md` §J table), while the research index lists both notes as "done (folded)".
- OQ-306 (the J1/J2 boundary) reads "open (… 50_J1's D2 covers key verification, consistent with the assumption; X2 to confirm)". This synthesis agrees that the ownership split is consistent. It finds that the two notes still define **two overlapping context objects**, CT-287 and CT-290 (§9.3 X-5).
- OQ-043 (the webhook retry numbers) is closed by `45_I4` D11, and `50_J1` Open question 8 recommends reassigning it to I4 alone. The register row already records both. Nothing remains for J.
- `50_J1` Open question 5 (shipping synchronous `Idempotency-Key`, "an operator call") has no OQ row of its own. It is carried by scope row SC-029 (C2). §9.1 lists it as a q-candidate so that it does not drop out.
- Several other-stream contracts name J1 or J2 as producer or consumer: CT-108, CT-153, CT-155, CT-226, CT-252, CT-271, CT-277 and CT-285. Neither J note cites them, because they were written in parallel. This synthesis has not read those notes. §9.3 X-11 lists the seams for X2 without judging them.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem

A metered multi-tenant API puts a thin shell in front of the expensive work. The shell owes four answers per request: who the caller is, whether they may run now, whether they can pay, and a record of what they used (`50_J1`). It owes them inside a few milliseconds. It also owes developers the surfaces through which they reach the API: a contract document, SDKs, an agent protocol adapter and an admin plane. And it owes tenants isolation and data-handling guarantees, which are correctness properties, not SLOs (`51_J2` NFR-3). The literature treats these as separate problems with well-known mechanism families, as follows.

### 2.2 Admission and rate limiting

- **Token bucket** is the common admission primitive. Stripe gives every user a bucket on a shared store, and runs four distinct limiters: request rate, concurrent requests (its example: 20 in flight), a fleet-usage load shedder that reserves capacity for critical methods, and a worker-utilisation shedder. Stripe fails open if the store goes down, dark-launches each limiter, and keeps kill switches (`50_J1` F5; S-782).
- **GCRA** expresses the same policy with one stored time per key, the theoretical arrival time (TAT). It comes from the ATM Forum (`50_J1` F5; S-792).
- **Window counters.** Fixed windows admit up to 2× the limit across a window boundary. A sliding-window approximation over two fixed-window counters wrongly allowed or limited 0.003% of 400 million requests (`50_J1` D3 "Why not", F5; CL-635; S-791).
- **Distributed enforcement** has three families (`50_J1` F5; S-637, S-785, S-786):
  - a central counter store reached per request, consistent-hashed on the throttle key, which "gradually relies more on local admission" for a hot key;
  - dividing the quota by the server count, which assumes uniform spread;
  - periodic sharing of observed rates, or Envoy's quota-based mode with periodic load reports.

  A local bucket in front of a global one absorbs large bursts.
- **Fairness.** "Every client in a multi-tenant system is provided with a single-tenant experience." An abrupt aggregate rise "is most likely driven by a single tenant", so quotas are per tenant, enforced in several layers, and expensive calls are debited by "true request cost" (`51_J2` F12; `50_J1` F5; S-637).
- **Standard headers.** The IETF httpapi draft-12 (2026-11-20, an active Internet-Draft) defines `RateLimit-Policy` and `RateLimit`, and ties `Retry-After` to the window. RFC 9457 (July 2023) defines problem-details JSON (`50_J1` F7; S-787, S-790).

### 2.3 Overload

Rejecting an out-of-quota request must be much cheaper than serving it. At high reject rates even rejection saturates a backend, so clients throttle adaptively: they reject locally once requests exceed K × accepts over the last two minutes. Requests carry one of four criticality levels, which drive shedding (`50_J1` F6; S-630). Rate limits protect tenants from each other. Overload shedding protects the system (`50_J1` §12 traps).

### 2.4 Metering and billing

The mechanism is at-least-once delivery with deduplication on an event identifier.
- A major billing provider dedupes meter events on a caller-supplied id. It accepts timestamps from the past 35 days to 5 minutes ahead and aggregates asynchronously. It limits ingestion to 1,000 calls/s per account and one concurrent call per customer per meter. It caps dimension combinations at 10,000 per meter-hour and 100 per customer (`50_J1` F8; CL-633; S-793).
- An OSS metering system dedupes CloudEvents on `(source, id)` "so … you can retry or replay events". Its runtime is API and worker processes over a log, a columnar store and a relational store, with an optional cache for distributed deduplication (`50_J1` F8; S-794, S-795).

"Exactly-once metering" is an effect property over at-least-once delivery, not a transport property (`50_J1` §12 traps).

### 2.5 API keys and secrets

- API keys are high-entropy random strings, not passwords. A fast keyed hash (HMAC with a secret pepper) is enough and costs microseconds. A slow password hash adds latency and becomes a CPU-DoS vector at 10⁴ req/s. A plain hash allows offline confirmation of candidate leaked keys from a database dump, and a pepper removes that (`51_J2` §8.4; `50_J1` D2).
- Secret-scanning partner programmes scan public repositories and packages for registered formats. They recommend "a uniquely defined prefix", "high entropy random strings" and "a 32-bit checksum", and they POST signed match payloads (ECDSA P-256 over the raw body) to the provider (`51_J2` F9; S-805).
- Self-contained signed tokens (JWT-like) used as API keys cannot be revoked before expiry without a deny list, which is a directory again (`51_J2` D1 "Why not").

### 2.6 API versioning and lifecycle

- **Stripe** uses dated rolling versions. An account is pinned to the latest version at its first request, a header overrides per request, and each breaking change is a "version change module": a response transformation that "walks back" from the current version (`50_J1` F9; `51_J2` F13; S-784).
- **RFC 9745** (March 2025) makes `Deprecation` a structured Date (`@<epoch>`). **RFC 8594** (May 2019) defines `Sunset: <HTTP-date>` as a hint (`50_J1` F9; S-788, S-789).

### 2.7 Developer surfaces: the contract document, SDKs, and the agent protocol

- **OpenAPI 3.1.** Its schema dialect is a superset of JSON Schema 2020-12, and it has a top-level `webhooks` map. One dialect can therefore cover request schemas, structured-output schemas and webhook payloads (`51_J2` F10; S-806).
- **SDK generation** has three families (`51_J2` §8.3): OSS multi-language generators (free, uneven idioms, retries hand-added), commercial generators (idiomatic, licensed), and hand-written SDKs (best ergonomics, worst drift).
- **MCP, revision 2026-07-28** (`51_J2` F6; CL-641; S-799…802):
  - the revision removed the GET stream and protocol-level sessions;
  - each JSON-RPC message is its own POST, answered with JSON or a request-scoped SSE stream, with client metadata in every request's `_meta`;
  - "Closing the SSE response stream MUST be treated by the server as cancellation of that request";
  - resumable SSE via `Last-Event-ID` is not supported;
  - servers MUST validate `Origin`, SHOULD send `X-Accel-Buffering: no`, and SHOULD enforce a maximum timeout regardless of progress notifications.
- **MCP authorisation** (`51_J2` F7; CL-642; S-803):
  - OAuth 2.1, with RFC 9728 protected-resource metadata;
  - Client ID Metadata Documents preferred, and Dynamic Client Registration deprecated;
  - RFC 8707 `resource` in both authorisation and token requests, with audience validation;
  - "MCP servers MUST NOT accept or transit any other tokens";
  - authorisation on every HTTP request.
- **MCP enterprise-managed authorisation.** The organisation's IdP issues an ID-JAG, which the client exchanges for an MCP access token. Revocation at the IdP takes effect at once (`51_J2` F8; S-804).

### 2.8 Multi-tenant isolation and data handling

The SaaS Lens has three models (`51_J2` F11; S-807, S-808):
- **silo:** dedicated resources, with shared identity and operations;
- **pool:** shared resources;
- **bridge:** a mix steered per service by the data's regulatory profile and its noisy-neighbour attributes.

Crossing the isolation boundary is "a significant and potentially unrecoverable event". Fairness has to be layered: a tenant is throttled at whichever layer it saturates first (`51_J2` §5.6; S-637).

### 2.9 Canonical numbers (literature and comparables; not ours)

| Quantity | Value | Unit · population | Source |
|---|---|---|---|
| Sliding-window approximation error | 0.003% | of 400 M requests wrongly allowed or limited | `50_J1` F5; CL-635 |
| Concurrent-request limiter example | 20 | requests in flight per user (Stripe) | `50_J1` F5 |
| Adaptive throttling window | 2 min; reject once requests > K × accepts | per client | `50_J1` F6 |
| Billing-provider meter ingestion | 1,000 calls/s per account; 1 concurrent call per customer per meter | calls | `50_J1` F8; CL-633 |
| Meter timestamp window | past 35 days to ≤ 5 min ahead | event time | `50_J1` F8 |
| Dimension cardinality | 10,000 per meter-hour; 100 per customer | unique combinations | `50_J1` F8 |
| Secret-scanning checksum | 32 | bits | `51_J2` F9 |
| Deprecation / Sunset standards | RFC 9745 (2025-03); RFC 8594 (2019-05) | — | `50_J1` F9 |

### 2.10 Classic failure modes

- **Fixed-window edge bursts** (2×). **Divide-by-N local limits** that refuse wrongly when traffic is skewed or the limit is small. **Hot keys** on a central limiter store (`50_J1` D3 "Why not").
- **Rejection that costs as much as service**, so overload persists. **Synchronised client retries** (a 503 storm) (`50_J1` F6, FM-3).
- **Double billing** after a retry or crash. **Lost meter events** when the meter path fails open (`50_J1` D7, FM-6, FM-7).
- **Per-request pushes to a billing provider** that exceed its ingestion and cardinality limits (`50_J1` F8).
- **Per-sink scrubbing**, which must be right N times. **Raw debug prints and crash dumps** that bypass the scrubbers (`51_J2` §6.2).
- **Token passthrough** from an adapter to an upstream API. **DNS rebinding** against a local protocol server (`51_J2` F6, F7).
- **Unrevocable bearer tokens.** **Unattributable leaked keys** (no prefix) (`51_J2` D1, D9).
- **Shared cache entries** keyed without the tenant-dependent dimensions (`51_J2` D3 failure mode).

---

## 3. Exa's position (evidence-labelled, dated)

**DOCUMENTED (E2, docs fetched 2026-11-29):**

| Fact | Cite |
|---|---|
| QPS limits apply to the **team as a whole**, per endpoint class: Starter 10 / Developer 25 / Growth 50 QPS. Deep 5/12/25. `/contents` 100. `/agent/runs` and `/responses` 5/12/25 plus 50 active runs. `/websets/*` 20. Some endpoints share capacity. A key's lower limit still counts toward the team. Agent starts count as two requests. Polling GETs never count. 429 can be key-, team- or **network**-scoped | `50_J1` F1; CL-628; S-053, S-054 |
| The Developer plan rises to 50 QPS for 90 days after $1,000 of purchased credits in a 30-day window | `50_J1` F1; CL-629 |
| The team balance is prepaid and drawn soonest-expiring first. It "can lag recent usage by up to 5 minutes". Requests are refused at 0 unless overage is enabled. A billing team can fund other teams. Payments go through a named third-party processor (Stripe). The Starter grant resets monthly and does not accumulate. Auto-recharge runs from $5 to $10,000 | `50_J1` F2; CL-630; S-047, S-053 |
| A key has a stable `publicId` and at most one previous secret. Re-rotation during grace is `409 previous_secret_active` unless `force`. The Team Management API is enabled per team, on `admin-api.exa.ai`, with **service keys**. Usage is reported per price for at most 180 days. Get-key `id` and usage `api_key_id` **return the secret** for backward compatibility | `50_J1` F3; `51_J2` F3; CL-631, CL-632, CL-637 |
| Secrets are typed `format: uuid` (no product prefix), and admin path parameters accept the current secret for backward compatibility. The runtime format was not probed | `51_J2` F3; CL-638 |
| The error page adds network-scoped 429, the `X402_*` and `MPP_VERIFICATION_FAILED` tags, 422 for an undecomposable Websets preview, 503 "not processed and is not billed", and 504 "exceeded its processing deadline". A keyless `/search` or `/contents` returns `402 X402_PAYMENT_REQUIRED` | `50_J1` F4; S-054, S-066 |
| The API is key-only ("does not publish OAuth metadata"). The MCP server is an OAuth protected resource with `auth.exa.ai`, scope `mcp:tools`, CIMD or a registration endpoint, and PKCE S256. MCP modes are OAuth, API key, and keyless (rate-limited search and fetch, without `agent_run`). Keys can also be provisioned through a payments-platform project flow, and x402 covers `/search` and `/contents` | `51_J2` F1; CL-636; S-066 |
| Enterprise Managed Auth for MCP: Okta is the only IdP today; it "never creates accounts"; usage bills to the member's team | `51_J2` F3; CL-643; S-796 |
| The raw OpenAPI specs are "the source of truth for request and response schemas". The MCP page lists four tools and says "New accounts start with free credits". ZDR is available on Growth and Enterprise, per team, on Search, Contents, Agent and Answer but not Websets; under ZDR, Agent `previousRunId` is unavailable and Connect providers are restricted | `51_J2` F2; S-045, S-065, S-798, S-055 |
| Content policy: `403 PROHIBITED_CONTENT` (the team's other requests are served) or `403 TEAM_BLOCKED` (every key refused), with "Do not retry". Per-team review, then a warning, then a permanent block. Members of a blocked team can still sign in. Integrators should send an opaque hashed `userIdentifier` | `51_J2` F5; CL-640 |
| RFC 9745 requires `Deprecation` to be a structured Date (`@epoch`). `compat` keeps the reference-compatible header form, and `extended` emits the RFC form plus `Sunset` (CF-153; ADR-042 §5, §7) | `50_J1` F9; CL-634 |

**DISCLOSED (E1, EU blog dated 2026-11-13; S-024):**
- **Where the data lives.** Storage and processing are in one EU cloud region. The main web index is replicated into the EU. Routers, vector databases, inference, rerankers and highlights run on Exa's own GPUs there.
- **What stays in the region.** Contents are fetched via EU endpoints, and "the page contents all stay in the EU". TLS for the EU endpoint terminates only in EU data centres.
- **Keys and refusals.** An EU key "works only on the EU endpoint and is refused everywhere else". An unavailable feature is refused "before it's metered", never served from another region.
- **Policy.** ZDR is the EU default. "Every residency rule is baked into our codebase and checked in code review", with monitoring alerts. Account and identity metadata and aggregated metrics may be kept outside the EU. A team's region "is set when the team is created and doesn't change".
- **Measurements.** The nearer endpoint saved "more than 100ms", and benchmarks across the two endpoints differed by ≤ 3 points.

(`51_J2` F4; CL-639.)

**INFERRED:**
- Exa's ≤ 5-minute balance lag is *consistent with* post-hoc spend enforcement from an aggregated usage stream. This is an inference, not a disclosure (`50_J1` D6 option (b), §8; misreading "Exa enforces budgets post hoc", §8.3).
- Exa's SDKs look hand-maintained with generated-looking types (`51_J2` §8.3; 09_A8 F6).
- Exa's artefacts drift from each other: the GitHub spec repo lags the docs spec, the SDKs add a content default, and the MCP adapter strips a leaked field (`51_J2` §6.5; 09_A8 F5, F14, F16).

**UNKNOWN:**
- the limiter algorithm and topology, the spend-enforcement mechanism, the metering pipeline, and whether validation precedes admission (`50_J1` §8; OQ-303);
- how tenant data is isolated in job stores, whether it is encrypted per tenant, how revocation propagates, and how leaked keys are detected (`51_J2` §8.7);
- whether the MCP authorisation server is built or bought (`51_J2` §8.2);
- whether ZDR Agent outputs are retained (OQ-311).

---

## 4. Our position

### 4.1 The shell on one page

The merged edge pipeline is below. It is a composition of `51_J2` §5.1, which covers edge and tenancy, and `50_J1` §6.1, which covers stages S0–S11. The merge order is a reconciliation proposal (synthesis). Stages that only one note has are marked.

```
client ──TLS (terminated in-region, 51_J2 §5.8)──▶
 EDGE   geo-block for sanctioned regions → JSON 403 REGION_BLOCKED          [51_J2 §5.9 only]
        per-IP limiter on 401s · key-format checksum → 401 without lookup    [51_J2 §5.1, D9 only]
 S0     requestId (≥128-bit), t_req, region header, size caps                 [50_J1 D1; REQ-J1-01]
 S1     route match: 404 · 410 ENDPOINT_REMOVED (no auth needed)
 S2     overload gate: shed batch → deep → auto → lite → 503 + Retry-After   (before auth: rejection is cheap, F6)
 S3     authn: HMAC(secret) in the LOCAL key directory replica → 401         [J1 "key index" = J2 CT-293 replica]
 S4     team standing / key state: 403 TEAM_BLOCKED · key.region ≠ region → 403 REGION_MISMATCH (before parse + meter)
        → bind ONE TenantContext (CT-290) · immutable · signed across hops   [51_J2 D1]
 S5     parse · validate · profile (compat|extended) · beta tokens · data-class × endpoint matrix
        (ZDR + Websets 403 · HIPAA-like + live fetch 400 · not in region bundle 403, before metering) [J1 S5 + J2 §5.7/§5.8]
 S6     content-policy hook (K3) → 403 PROHIBITED_CONTENT, never retried, unbilled
 S7     admission: network cell → key ∧ team GCRA cells per class → wait ≤ maxQueueMs or 429
        sync in-flight lease (deep) · Agent/Websets concurrency counted in I4's create transaction
 S8     spend gate: debit the estimate from the node's local SpendLease → 402 tags
 S9     dispatch AdmissionContext (CT-287) with deadline → H2 serving / I4 runtime / C6 live fetch
 S10    decorate: x-request-id, region + processing-region, queue headers, x-<P>-release, Deprecation, costDollars
 S11    meter: MeteringEvent with deterministic eventId → regional log; true up the lease
 side tiers (per region): key-directory feed (epoch) · revocation deny list · limiter shards · lease broker → home ledger
 async:  regional meter log → dedup (48 h) → hourly UsageAggregate → usage read model (CT-295) → billing outbox (CT-288)
 off-path: admin host (service keys) ← dashboard (pure client) · MCP adapter (stateless) → public API as an internal principal
```

Three ordering rules come from the notes:
- **Refuse before metering.** S1–S6 refusals do no work and are unbilled (`50_J1` D1, D9; `51_J2` §5.1; INV-6, INV-10).
- **Shed before authenticating.** S2 runs before S3, because system overload must shed before any work (`50_J1` §6.1 "Why this order"; F6).
- **Validate before admission.** S5 precedes S7, so an invalid request does not consume quota. This deliberately departs from Exa's unknown order (`50_J1` §6.1; OQ-303).

### 4.2 Decisions

The decisions are note decisions; ADRs are created later in the program (`docs/adr/` holds only the template).

**J1 (gateway, keys, admission, spend, metering, billing boundary):**

| Id | Decision | Rejected alternatives (why) | Invariant · drill |
|---|---|---|---|
| `50_J1` D1 | Stage order as above. S0–S8 must finish in ≤ 5 ms p50 / 15 ms p99 on `lite` and ≤ 10 ms p50 elsewhere. Authentication uses a local index, the limiter at most one in-region RPC, and spend a local lease. Nothing calls the home region on the hot path. Each dependency has a declared degraded mode: key feed → last snapshot plus revocation fast path; limiter → **fail open to rate/N with 2× burst**; ledger → run the lease, then one grace lease; meter log → spool ≥ 1 h, then **shed billable traffic with 503**; content hook → fail closed for mandatory categories | one central policy RPC per request (an RTT and a SPOF; misses the 5 ms p99); all-local with reconciliation (a 10 QPS limit over 10–20 nodes gives each node 0.5–1 QPS) | INV-6, INV-10, NFR-6 · FM-1, FM-4…6 |
| `50_J1` D2 | Key format `<P>_<env>_<publicIdShort>_<secret>` with ≥ 128 random bits. Verification by `HMAC-SHA-256(k_lookup, secret)` against a local index. For `compat` read-back, a **sealed secret** is envelope-encrypted under a team data key, unsealable only on the admin host, with an audit record per unseal. `extended` omits the read-back fields. Rotation is exact. A **revocation fast-path deny list** is polled every ≤ 2 s, for ≤ 10 s p99 in every region | hash-only storage (breaks Exa's documented read-back recovery recipe, a C0 fidelity loss); secrets readable everywhere (any serving compromise leaks every key) | "serving can verify but never disclose"; CF-152 · FM-10 |
| `50_J1` D3 | Rate limits are **two-level GCRA cells** (key ∧ team) per class, after a network cell (default 10× the team's search QPS). Classes: `search` (shared by lite, auto, legacy, `/answer` and `/chat/completions`), `search-deep`, `contents`, `agent-start` (2 tokens), `websets`, `jobs-control`, `team-admin`. Polling costs 0. `burst = max(1 s of rate, 5)`. Cells are consistent-hashed over ≥ 3 in-region shards. **Hot cells** (> 200 decisions/s) switch to 100 ms token leases. A team limit is **split across regions** by recent share, rebalanced every 10 s, with a 10% floor | fixed window (2× at edges); sliding window (a rate estimate, no exact admit time); token bucket (same policy, two fields); central-only (hot shards); divide-by-N (fails small limits); rate sharing (over-admits at fresh nodes) | NFR-6 · FM-1, FM-2 |
| `50_J1` D4 | **Queue before reject is a computed GCRA delay.** The limiter reserves the slot at `t_admit`, and the gateway holds the connection on an idle timer. `maxQueueMs = min(1,000 ms, 25% of tier deadline)`: lite 250 ms, auto 1,000 ms. Queueing is FIFO per cell, and the remaining deadline shrinks by the queued time. The SLO is measured from dispatch, the disclosed total from ingress | a real per-tenant FIFO (a wake-up mechanism and an extra hop); reject at once (turns bursts into retries) | INV-7; "never extends a tier deadline" |
| `50_J1` D5 | **Concurrency is counted where the resource lives.** Agent (50/team) and Websets limits are counted in I4's create transaction. Synchronous in-flight leases (an extension; for deep, e.g. 500 at Growth) expire at deadline + 5 s | gateway counters for jobs (drift; a lost decrement leaks a slot); no sync in-flight limit (deep is 5–15 executions per request) | "leases always expire" |
| `50_J1` D6 | **Spend control** has three parts: a home-region credit ledger of `CreditLot`s; I4 reservations for jobs; and gateway `SpendLease`s of `L = max(1 s × max spend rate, $0.05)`, valid 30 s, for synchronous traffic. S8 debits the estimate and S11 trues up. Overage allows a negative balance. Overshoot ≤ Σ outstanding leases, ≈ 6 s of the team's maximum spend rate. Under a partition, a node runs to lease expiry, takes one grace lease, then returns **503, not 402**, unless the cached balance is ≤ 0 | a synchronous ledger debit (a cross-region serialisable write per request); post-hoc enforcement (overshoot = lag × rate: 15,000 requests at 50 QPS × 5 min) | INV-6 refined, INV-146, INV-8 · FM-5 |
| `50_J1` D7 | **Metering:** one event per billable effect. `eventId = H(source, requestId \| jobId, stage, seq)`, `stage ∈ final \| partial \| adjustment`, `lines[]` per unit. A regional log (at-least-once, partitioned by team) with a local disk spool. Dedup over 48 h, then hourly `UsageAggregate` upserts with a monotone revision. Events older than 48 h are quarantined. Reconciliation runs hourly (reservation vs metered) and daily (raw vs aggregates). Raw events are kept 190 days, aggregates 25 months. Raw events stay in their region | a synchronous ledger counter; per-request pushes to the provider (4× its ingestion limit; cardinality caps) | INV-16, INV-6, INV-10 · FM-6…8, FM-11 |
| `50_J1` D8 | **The billing boundary** is three message types. Out: per-account hourly `UsageStatementLine` (CT-288) with idempotent ids and **delta** revisions, sent within 24 h and corrected within 30 days, inside the provider's 35-day window. In: `CreditEvent` and `EntitlementChange` (CT-289), the latter pushed to the limiter within 60 s. Invoices, tax, dunning, payment methods and receipts are outside | build invoicing (non-goal, SC-041); push raw events | "idempotent both ways; the ledger is the truth for admission, the provider for money collected" · FM-9 |
| `50_J1` D9 | **The error registry is data.** Route status lists, serialisers and SDK retry classes are generated from it, and a CI lint closes Exa's 504-not-in-OpenAPI gap. The gateway-owned tags are fixed. A missing key → `401 INVALID_API_KEY`, not Exa's 402. `X402_*` and `MPP_*` are registered as `omitted`. RFC 9457 bodies are not offered | RFC 9457 problem details (breaks `compat`) | INV-6, INV-8; CF-154 |
| `50_J1` D10 | **Versioning:** paths stay Exa-exact (core unversioned; Websets `/v0/`; the admin host separate). Profiles are Stripe-style transformations over one model. Beta tokens are dated. `compat` sends `Deprecation: true`; `extended` sends RFC 9745 `@epoch`, `Link rel="deprecation"` and RFC 8594 `Sunset`. Dated account pinning is **not** built at C0 | path versions (diverge from Exa); dated pinned versions (machinery for breaking changes we do not plan) | INV-18, INV-8; CF-153 |
| `50_J1` D11 | **Request-level demand and telemetry** go into mergeable per-minute histograms, with no query text, URL or free-text attribution. Attribution headers map to an enumerated allow-list | logging full requests with a ZDR exception | ZDR; INV-7 |

**J2 (developer surfaces, tenancy, data handling, residency, abuse):**

| Id | Decision | Rejected alternatives (why) | Invariant · drill |
|---|---|---|---|
| `51_J2` D1 | **Bind one TenantContext at ingress** (CT-290): `{team, key, principal kind, region, data class, plan, standing, profile, integration}`, never the secret. The whole key directory (hashes only) is replicated in memory per region (CT-293) with a monotone epoch, push plus pull, pull when > 30 s old, and a **60 s** revocation bound. Durable jobs **revalidate key state and team standing at every step**. More than 60 s behind → admin writes fail closed, while data-plane reads keep serving | a central auth service per request (a cross-region RPC on the 600 ms lite p99; read regions depend on home); JWT-like keys (unrevocable without a deny list; claims leak) | INV-147 · FD-1, FD-2 |
| `51_J2` D2 | **One OpenAPI source** with vendor extensions (`x-<P>-tier`, `-lifecycle`, `-retry-class`, `-regions`, `-content-class`, `-mcp`) generates the `compat` bundle (diffed by sha256 against the pinned Exa spec), the `extended` bundle, per-region bundles, the gateway validation tables, the SDKs, the MCP tool schemas, the docs (with `.md` variants and an agent-readable `auth.md`) and the conformance suite. A property without a content class fails the build | hand-written surfaces (Exa's drift); code-first (ties the contract to a server language before X3, Q-7) | INV-18, INV-148 |
| `51_J2` D3 | **Bridge isolation** (CT-290, §5.6). The public index, KE and heads are pooled and tenant-free by construction. Job, event, item, webhook and idempotency rows lead with `team_id`, behind a repository that takes a TenantContext, under **per-team envelope encryption** (deletion is crypto-shredding). Result-cache keys include every tenant-dependent dimension. Live-fetch coalescing never crosses regions or data classes. Private corpora (C3) are **silo segments** in the pooled engine, with a dedicated engine above a size threshold | a silo per tenant (replicates a 10¹¹-document index); a pure pool (deletion and cross-tenant bugs left to application code) | INV-147, INV-14, INV-4 · FD-7 |
| `51_J2` D4 | **The MCP adapter is stateless.** The request and the run are **separate lifetimes**. The idempotency key is `H(team, client, JSON-RPC id, canonical args)`. The run id comes first. Progress is sent every 15 s within a 45 s window, then the adapter returns `{status: running, id}`, and the client resumes by run id (polling every 4 s). **A stream close cancels the wait, never the run.** Explicit cancel is `action: "cancel"` (extended). An optional `cancelIfUnresumedAfter` is off by default | the MCP call *is* the run (every client timeout cancels paid research); a stateful adapter (sessions the revision removed, plus sticky routing) | INV-19, INV-16, INV-6 · FD-5 |
| `51_J2` D5 | **No token passthrough.** MCP OAuth tokens (C2) are audience-validated and exchanged at the adapter for a signed internal principal living ≤ 5 min. The core API has one auth path | forward the token (forbidden by the MCP spec); make the core an OAuth resource server (two auth models; Exa keeps its API key-only) | INV-149 |
| `51_J2` D6 | **Data-handling classes** (`standard`, `zdr`, `hipaa_like`) are enforced **at emission**. The logging, tracing and event libraries drop content-class fields per class. A sink registry declares each sink's region, retention and accepted classes. A continuous **canary-token audit** scans every sink, object prefix and backup index, and is a release gate. ZDR removes features: Websets, Agent `previousRunId` and replay, non-eligible Connect providers, HD-8 write-back. It keeps only an exact-repeat cache (TTL ≤ 60 s) and a terminal job output held ≤ 1 h or until first retrieval | per-sink scrubbing (right N times); a parallel ZDR stack (doubles operations; Exa's ZDR is feature removal on shared infrastructure) | INV-148, INV-10 · FD-3 |
| `51_J2` D7 | **Residency.** The team region is immutable. The key region is checked locally in the receiving region. The **region bundle** is the allow-list. Refusal comes before metering. ZDR is the default for residency teams. For pinned tenants, live-fetch results go only to a **region-local cache** (an INV-4 enforcement point that fails closed on a stale deny epoch), are never written back to home, and never feed CT-018 | a home-region key lookup (a transatlantic RPC; fails with home); keep `14_B3` D14 write-back (moves page content out of the region); pointer-only write-back (moves request URLs out) | INV-10, INV-8, INV-4; CF-069 · FD-4, FD-8 |
| `51_J2` D8 | **The admin API sits on its own host.** It authenticates with service keys (`admin:*`, prefix `<p>_svc_`) or a dashboard session. The dashboard is a pure client with no private endpoints. Data-plane keys get 403. Secrets are never accepted in URLs | admin on the data plane (a leaked key persists by minting keys); a private dashboard backend (a second, untested auth path) | least privilege; INV-149 in spirit |
| `51_J2` D9 | **Key format** `<p>_<r>_<base62(≥ 160 bits)>_<base62(crc32)>`. The region code is a routing hint; the authority is the directory. Storage is `HMAC-SHA256(pepper_v, secret)`, shown once. A **signed secret-scanning intake** verifies signatures. A verified hit → `exposed` → owner notified → auto-revoke after **1 h**, or immediately for service keys or on a spend spike | UUIDs (unattributable by scanners); a slow hash (tens of ms per request); notify-only (spend exposed); immediate revocation (outages for owners still running the key) | INV-6 · FD-6 |
| `51_J2` D10 | **No keyless tier.** Abuse-review evidence survives ZDR only as a classifier verdict, a content hash and a timestamp | a per-IP free tier (unattributed abuse surface); retaining refused content (breaks ZDR); retaining nothing (escalation becomes unauditable) | INV-6, INV-148; OQ-309 |

### 4.3 The patterns the two notes converged on

The notes were written independently and arrive at the same five structural rules. That agreement is the stream's strongest evidence that the shell's shape is right.

1. **Nothing on the hot path leaves the region, and nothing on it touches a database.** J1 reaches this from the 5 ms `bud_lite_admit` budget (`50_J1` Verdict 1, D1). J2 reaches it from the 600 ms lite p99 and read-region availability (`51_J2` NFR-1, NFR-6, D1). Both conclude that the key directory is a whole in-memory replica per gateway with hashes only (`50_J1` §6.2; `51_J2` §2 arithmetic; DI-401, DI-404).
2. **A fast keyed hash, not a password hash**, for high-entropy secrets (`50_J1` D2; `51_J2` §8.4, D9).
3. **Refuse before metering, and never bill a refusal.** Region, standing, data-class and feature refusals all precede admission and metering (`50_J1` D1, D9, REQ-J1-02; `51_J2` §5.1, D7, REQ-J2-12; INV-6, INV-10).
4. **Long-lived work gets its own lifetime and owner.** J1 counts Agent and Websets concurrency in I4's create transaction (`50_J1` D5). J2 revalidates the key and standing at every job step and separates the MCP request from the run (`51_J2` D1, D4). Both rely on I4's reservation ledger for jobs (`50_J1` D6; `51_J2` D4 invariant).
5. **One source of truth, many generated artefacts.** J1 generates route status lists, serialisers and SDK retry classes from the error registry (`50_J1` D9). J2 generates every developer surface, plus the content-class table, from one OpenAPI source (`51_J2` D2). These compose: the registry's retry class is emitted into both the SDK and the docs through the OpenAPI extension `x-<P>-retry-class` (`51_J2` §5.2 item 4).

### 4.4 System-shape consistency check (Q-21)

- **The gateway and platform shell box** of HLD v1 §4.1 is unchanged in placement: one shell in front of serving and agentic, owning keys, admission, request identity, `Idempotency-Key` routing, response profiles, the compliance and region profile, metering and demand aggregates (`Y2` §4.1, §4.2). J1 and J2 add **side tiers inside the box** without adding stacks:
  - in each region: the limiter shards, the lease broker, the key-directory replica feed and the revocation deny list;
  - in the home region: the ledger and control plane;
  - the regional meter log, the aggregation and the billing outbox (`50_J1` §6.1, §6.2; `51_J2` §5.8).
- **The admin host is a separate surface.** This follows Exa's documented `admin-api` host with service keys (CL-637; `50_J1` F3; `51_J2` D8). HLD v1 does not draw it, so it is an addition to the drawing, not to the shape. X2 should add it to §4.1.
- **The MCP adapter** stays where HLD v1 puts it, among the clients, over the public API (`Y2` §4.1 client row). J2 makes it stateless and gives it an internal principal (`51_J2` D4, D5).
- **HD-10** (one write region, replicated read regions; residency as a serving variant) is **confirmed** for keys: they are written in the home region and replicated as hashes (`51_J2` §5.8; CT-293). It is confirmed for usage too: raw events stay in their region and per-team aggregates replicate home (`50_J1` D7; REQ-J1-25). The cost is accepted: no key management during a home outage (`51_J2` NFR-6).
- **One frame amendment.** HLD v1 O2 and the §4.1 annotation "C6 live-fetch write-back" inherit `14_B3` D14's write-back from read regions to the home observation layer (`Y2` §4.1, §4.3 O2). `51_J2` D7 removes that write-back for region-pinned tenants (CF-069). C6 has already adopted the change from its side, and operator confirmation is OQ-307 (CF-069 row). See §9.3 X-1.
- **Two refinements of the HLD v1 MCP summary.** `Y2` §5 says an interrupted `agent_run` "is not a cancellation". MCP 2026-07-28 says a closed stream MUST cancel *that request*. `51_J2` D4 reconciles the two by separating the lifetimes (CL-641). `11_B1` §4.11's `x-<P>-mcp-session-id` becomes optional client metadata (CF-155, resolved, proposed).

### 4.5 First-principles internals (Q-5)

Every internal mechanism here is ours, compared against literature alternatives, because Exa's are UNKNOWN (§3):
- GCRA cells and hot-cell leases (`50_J1` D3; S-782, S-785, S-792, S-637);
- spend leases, which apply Envoy's quota mode to money (`50_J1` D6);
- deterministic-id metering, in OpenMeter's shape (`50_J1` D7; S-795);
- HMAC directories with an epoch (`51_J2` D1);
- per-team envelope encryption (`51_J2` D3);
- content-class tags, emission-time filtering and the canary audit (`51_J2` D6);
- transformation-module profiles (`50_J1` D10; S-784).

Only the **contracts** are Exa-exact: limits, tags, key semantics, the read-back fields, `Deprecation: true`, the region-locked keys and refuse-before-meter (`50_J1` F1–F4; `51_J2` F3–F5). Where the notes deliberately deviate from an Exa contract, each deviation is a registered delta:
- a missing key returns 401, where Exa returns 402 (CF-154);
- the clone has no keyless MCP tier (SC-040; `51_J2` D10);
- `extended` drops the read-back fields (`50_J1` D2);
- J2 proposes not accepting secrets in URLs (`51_J2` D8). That clashes with Exa's documented compatibility behaviour (CL-638) and with J1's `compat` stance (§9.3 X-4).

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`)

| Id | Contract | Producer → consumers | Key semantics | Cite |
|---|---|---|---|---|
| CT-287 | `AdmissionContext` (internal; `CT-J1-1`) | gateway → H2, I4, C6 | `{requestId, teamId, keyPublicId, class, profile, region, compliance flags, deadline, queueMs, spendLeaseId, userIdentifier?}` | `50_J1` §4.1 |
| CT-288 | `UsageStatementLine` (`CT-J1-2`) | J1 → external billing provider | per account × meter × hour; `id = H(account, meter, windowStart, revision)`; delta revisions | `50_J1` D8 |
| CT-289 | `CreditEvent`, `EntitlementChange` (`CT-J1-3`) | billing provider → ledger, limiter config | idempotent on `id`; credit lots; `entitlementsVersion` effective at `effectiveAt` | `50_J1` D8 |
| CT-290 | `TenantContext` (`CT-J2-01`) | gateway → all services, job runtime, emit libraries | bound once; immutable; signed across hops; never the secret; principal kinds `api_key`, `service_key`, `oauth_grant`, `dashboard_session` | `51_J2` §3, D1 |
| CT-291 | OpenAPI source + generated bundles (`CT-J2-02`) | J2 → gateway, SDKs, MCP, docs, conformance | vendor extensions; `compat` diffed by sha256 (REQ-A8-16) | `51_J2` D2 |
| CT-292 | Data-handling policy + sink registry (`CT-J2-03`) | J2 → every sink, K3 | per class: features, sinks per content class, maximum TTLs; unregistered sinks receive nothing tagged | `51_J2` D6 |
| CT-293 | Key directory replica feed (`CT-J2-04`) | home control plane → regional gateways | hashes only; monotone epoch; push + pull; INV-12 fencing on the writer | `51_J2` D1 |
| CT-294 | Team standing + abuse actions (`CT-J2-05`) | abuse service → gateway, dashboard | `good`, `warned`, `restricted`, `blocked`, with reason codes; leaked-key intake events | `51_J2` §3, §5.9 |
| CT-295 | Usage read model (`CT-J2-06`) | metering → dashboard, admin usage API | per key × price × hour; 180 days; no content | `51_J2` §5.5 |
| CT-296 | MCP adapter contract (`CT-J2-07`; refines CT-050) | adapter → MCP clients; adapter → API as an internal principal | stateless; separate request and run lifetimes; per-call idempotency key | `51_J2` D4 |

### 5.2 Contracts refined or consumed

| Id | Change from this stream | Cite |
|---|---|---|
| CT-041 error registry | the gateway-owned tag table; generated constants; the route-status lint; missing key → 401; X402/MPP `omitted` | `50_J1` D9 |
| CT-042 request identity | `x-request-id` before any stage, on every response including SSE | REQ-J1-01 |
| CT-043 metering event | **refined:** deterministic `eventId`, `stage`, `lines[]`, `priceVersion`, no content | `50_J1` D7 |
| CT-044 admission headers | **refined:** the queue delay is the GCRA computed admit time; `maxQueueMs = min(1 s, 25% of tier deadline)` | `50_J1` D4 |
| CT-045 `Idempotency-Key` | consumed: the gateway validates its shape and routes it; I4 checks it in the create transaction | `50_J1` §4.2 |
| CT-047 job model / budget ledger | consumed: concurrency counts and reservations | `50_J1` D5, D6 |
| CT-050 MCP tool surface | **refined:** drops the protocol-session assumption (CF-155); → CT-296 | `51_J2` F6 |
| CT-051 SDK surface | generated from CT-291; credential-provider callback; `x-<P>-sdk-spec` bundle sha | `51_J2` §5.3 |
| CT-052 team keys | **refined twice, inconsistently:** J1 adds the `lookupHash` hot path, the sealed secret and ≤ 10 s revocation; J2 adds the key format, service keys and `exposed` state (CF-156, CF-157) | `50_J1` D2; `51_J2` D8, D9 |
| CT-053 compliance + residency profiles | refined into data classes (CT-292) and region bundles | `51_J2` D6, D7 |
| CT-058 response profile | parsed and bound at S5; implemented as transformations | `50_J1` D10 |
| CT-065 read-set token | serialised by J1, never authorising; region-scoped (INV-10, INV-14) | `50_J1` §4.1; `51_J2` §5.8 |
| CT-071 deny set | not consumed by the gateway, which only runs the content-policy hook. J2's region-local live-fetch cache **is** an enforcement point | `50_J1` §4.2; `51_J2` D7 |
| CT-018 demand aggregates | J1 emits the request-level part with no content (D11). J2 adds the filter: ZDR teams contribute content-free counters only; standard URL demand needs k ≥ 3 teams | `50_J1` D11; `51_J2` §5.7; OQ-308 |
| CT-060 webhook delivery | J2 adds the SSRF guard at registration and delivery, no redirects, and a per-team cap. J1 only rate-limits webhook CRUD | `51_J2` §5.9; REQ-J2-21; OQ-043 |

### 5.3 Invariants

| INV | Status | How the shell upholds it |
|---|---|---|
| INV-6 budget ownership | **refined** at the edge by J1 | billable sync work is admitted only against a recorded spend lease, jobs only against reservations; overshoot ≤ Σ outstanding leases; non-2xx never billed (`50_J1` D6). J2 adds that every principal resolves to one team, per-step revalidation, quarantine-then-revoke and no keyless tier (`51_J2` §11) |
| INV-7 named clocks | upheld | the SLO runs from dispatch and the disclosed total from ingress; `generated_at` on balances (`50_J1` D4, §9) |
| INV-8 fail loud | upheld | every refusal has one registry tag; a dependency failure is 503, never 402 (`50_J1` D6, D9); residency refusals are explicit (`51_J2` D7) |
| INV-10 region confinement | **confirmed, with the CF-069 amendment** | S4 refuses before parse and meter; raw usage stays in region (`50_J1` D7); immutable team region, local key check, region bundles, no write-back for pinned tenants (`51_J2` D7) |
| INV-14 stable continuation | upheld | tokens are bound to tenant and region and never authorise; every request re-authenticates (`50_J1` §9; `51_J2` §5.6) |
| INV-16 exactly-once effects | **confirmed** | the deterministic `eventId` and idempotent aggregation and boundary (`50_J1` D7, D8); the MCP per-call idempotency key (`51_J2` D4) |
| INV-18 wire compatibility | upheld | profiles as transformations (`50_J1` D10); the `compat` bundle diffed against the pinned Exa spec (`51_J2` D2) |
| INV-19 run-id-first | relied on | MCP `agent_run` (`51_J2` D4) |
| **INV-146** bounded spend (`INV-J1-a`) | candidate, X2 to ratify | per billing account, overspend ≤ outstanding leases, and every lease is ledger-recorded before use (`50_J1` §9) |
| **INV-147** tenant confinement (`INV-J2-a`) | candidate | every tenant-scoped read or write is keyed by one TenantContext's team; no tenant-scoped key is constructible without one (`51_J2` §6.1) |
| **INV-148** retention class dominates sinks (`INV-J2-b`) | candidate | no `content`-class field reaches a sink whose retention exceeds the allowance (`51_J2` §6.2) |
| **INV-149** no credential passthrough (`INV-J2-c`) | candidate | the core API sees only internal principals (`51_J2` §6.4, D5) |

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations

| Quantity | Value | Unit · population | Kind | Cite |
|---|---|---|---|---|
| External requests | 4,000 mean / 10,000 peak | req/s, all endpoints, all regions | E5 anchored on E1 (≈ 770 req/s at Exa, 2026-10) | `ext_req_per_s`, `ext_peak` (`50_J1` §2; `51_J2` §2) |
| Retrieval executions, peak | 10,439 | exec/s (≠ requests) | E5 | `exec_peak` (`50_J1` §2) |
| Primary-region share | 0.85 → EU ≈ 600 req/s mean, 1,500 peak | fraction · req/s | E5 | `region_share_primary` (`51_J2` §2) |
| Read regions | 2 | regions | E5 on E1 | `regions_read` (`51_J2` §2) |
| Active teams | 10⁵ | teams with ≥ 1 request in a month (J1) / ≥ 1 call per 30 days (J2) | **hypothetical** (both notes) | `teams_active` (DI-402); A-J2-1 |
| API keys | **10⁶** (J1) vs **3×10⁵** (J2) | keys, all states (J1) / ~3 per team (J2) | hypothetical | `api_keys_total` (DI-402); `51_J2` §2 — **differs; §9.3 X-6** |
| MCP share of external requests | 0.2 → ≈ 800 req/s mean | fraction | hypothetical (A-J2-2) | `51_J2` §2 |
| Agent runs started | 2 | runs/s | E5 | `agent_runs_per_s` (`51_J2` §2) |

**Units trap.** A request is not an execution: a deep request is 5–15 executions, an Agent run ≈ 40, and a cache hit none. A metering event is not a billed unit, because one event carries several unit lines. Exa's QPS limits count requests, with Agent starts counted twice (`50_J1` §2; `51_J2`).

### 6.2 The gateway hot path

| Quantity | Value | Unit · population | Kind | Decision | Cite |
|---|---|---|---|---|---|
| Admission + parse budget | lite 5 ms p50 / 15 ms p99; auto 10 ms p50 | ms, server-side, S0–S8 | E5 | no cross-region or DB call (D1) | `bud_lite_admit`, `bud_auto_admit`; REQ-J1-03 |
| Tenant-context resolution | ≤ 1 ms p99 on a hit; ≤ 10 ms p99 on a miss (≈ 0.2% of the lite p99 on a hit) | ms | PROPOSED | the local replica (D1) | `51_J2` NFR-1; `slo_lite_p99` 600 ms |
| Gateway + fusion + serialisation CPU | 5 ms × 10,439/s ≈ 52 vCPU busy at peak → ≈ 6 nodes of 16 vCPU at 60%; ≥ 3 per region | vCPU, all regions | E5 | a small fleet; correctness dominates | `gateway_cpu_ms`, `cpu_util` (`50_J1` §2) |
| Limiter decisions | ≤ 3 per request → ≤ 30,000/s at peak before leasing; ~1 µs CPU each (RPC-bound) | decisions/s | E5 | ≥ 3 shards per region (D3) | `50_J1` §2, D3 |
| Hot-cell threshold · lease | 200 decisions/s · `⌈rate × 100 ms⌉` tokens valid 100 ms | per cell | PROPOSED | REQ-J1-12 | `50_J1` D3 |
| Queue bounds | lite 250 ms; auto and deep-lite 1,000 ms; memory 4.10 MB at peak | ms · bytes | E5 | the computed delay (D4) | `queue_bytes_peak`; `slo_lite_deadline` |
| Cross-region quota split | 10% floor per region; 10 s rebalance | fraction · s | PROPOSED | REQ-J1-13; OQ-305 | `50_J1` D3 |
| Network abuse cell | 10× the team's search QPS | QPS | PROPOSED | REQ-J1-31 | `50_J1` D3 |
| Team QPS cap on a key | 500 | QPS (team limit) | E2 | the limiter must hold one team at 500 | `11_B1` F11 via `50_J1` §2 |

### 6.3 Keys, revocation and the directory

| Quantity | Value | Unit · population | Kind | Cite |
|---|---|---|---|---|
| Directory size | ≈ 0.5 GB (10⁶ keys × 512 B, J1) · ≈ 0.3 GB (3×10⁵ keys × (32 B + ~1 KB), J2) | bytes per replica | E5 | `50_J1` §2; `51_J2` §2; DI-404 |
| Revocation bound | **≤ 10 s p99** via a deny list polled ≤ 2 s (J1) · **≤ 60 s p99** via epoch push + pull at 30 s (J2) | s, any region | PROPOSED | `50_J1` NFR-5, D2; `51_J2` NFR-2, §6.1 — **CF-156** |
| Key-index staleness alarm | 10 s (J1) · epoch age 30 s alarm, 60 s fail-closed for admin (J2) | s | PROPOSED | `50_J1` §6.2; `51_J2` §6.1, FD-1 |
| Secret entropy | ≥ 128 bits (J1) · ≥ 160 bits + 32-bit checksum (J2) | bits | E5 | `50_J1` D2; `51_J2` D9 — **CF-157** |
| Revocation fan-out | ~1,000 gateway processes (A-J2-4) → 10³ messages per invalidation; 10⁴ msgs/s at 10 revocations/s → batch by epoch | messages | hypothetical | `51_J2` §2 — compare the J1 fleet of ≈ 6 busy nodes (§9.3 X-6) |
| Rotation grace | ≤ 7,776,000 s (90 days); `0` revokes at once | s | E2 | `50_J1` D2; REQ-J1-06 |
| Leaked-key quarantine | 1 h, then auto-revoke (J2) · immediate (J1 FM-10) | h | PROPOSED | `51_J2` D9; `50_J1` FM-10 — **CF-158** |
| Internal MCP principal lifetime | ≤ 5 min | min | PROPOSED | `51_J2` D5 |
| Usage lookback | 180 days | per key, per price | E2 | CL-631, CL-637 |

### 6.4 Spend, metering and the billing boundary

| Quantity | Value | Unit · population | Kind | Cite |
|---|---|---|---|---|
| Spend lease | `L = max(1 s × max spend rate, $0.05)`, valid 30 s | µ$ per (team or key, node) | PROPOSED | `50_J1` D6; OQ-304 |
| Overshoot bound | ≈ 6 nodes × 1 s ≈ **6 s of max spend rate** (vs Exa's ≤ 5 min lag) | per billing account | E5 | `50_J1` D6; INV-146 |
| `GET /credits` staleness | ≤ 60 s (extended); `generated_at` exact | s | PROPOSED | REQ-J1-17 |
| Metering events | ≈ 4,250 mean / 10,600 peak (≈ 292/s of them job steps) | events/s (not billed units) | E5 | `ext_req_per_s`, `exec_jobs` (`50_J1` §2) |
| Event size · raw volume | 400 B · ≈ 147 GB/day · ≈ 28 TB over 190 days uncompressed | bytes | E5 (`meter_event_bytes`, new) | `50_J1` §2; DI-402 |
| Dedup state | ≈ 4,250/s × 172,800 s × 24 B ≈ 17.6 GB | bytes, 48 h, region set | E5 | `50_J1` D7 |
| Hourly aggregates | ≈ 4×10⁵ rows/h ≈ 48 MB/h ≈ 420 GB/yr | rows (10⁵ active keys × 4 units) | E5 | `50_J1` §2 |
| Billing export | ≈ 3×10⁴ teams/h × 8 meters ≈ 67 lines/s (≈ 15× under 1,000/s) | per-team hourly lines | E5 | `50_J1` §2, D8 |
| Provider-outage backlog | ≈ 5.8×10⁶ lines per day of outage | lines | E5 | `50_J1` D8 |
| Meter spool | ≥ 1 h at peak per node | time | PROPOSED | REQ-J1-21 |
| Retention | raw 190 days; aggregates 25 months | days | E5 on E2 (180-day lookback) | `50_J1` D7; DI-402 |
| Job idempotency store | 1.95 GB | bytes, 24 h | E5 | `idempotency_bytes` (both notes) |
| Synchronous idempotency (C2 option) | ≈ 34 GB | bytes, 24 h, 100 B/record | E5 | `50_J1` §2; SC-029 |

### 6.5 Tenancy, data handling and MCP

| Quantity | Value | Unit · population | Kind | Cite |
|---|---|---|---|---|
| ZDR exact-repeat cache TTL | ≤ 60 s | s | E2 via B1 §4.13 | `51_J2` §5.7 |
| ZDR terminal job-output hold | until first retrieval or ≤ 1 h | per job | PROPOSED | `51_J2` §5.7; OQ-311 |
| k-anonymity for URL demand | k ≥ 3 distinct teams | teams | PROPOSED | `51_J2` §5.7; OQ-308 |
| MCP `agent_run` window | 45 s window, progress every 15 s, poll every 4 s | per tool call | E1 (Exa adapter code, 09_A8 F15) + PROPOSED | `51_J2` §5.4 |
| MCP held calls | ≈ 0.3 × 2 runs/s × 45 s ≈ 27 concurrent | calls | hypothetical (A-J2-3) | `51_J2` §2 |
| Result cache per region | 213 GB (tenant scope in the key where responses differ) | bytes | E5 | `result_cache_bytes` (`51_J2` §2) |
| Agent maximum duration | 10,800 s | s | E2 via B1 §4.5 | `51_J2` §6.1 |
| Exa EU endpoint saving | > 100 ms | from the EU, vs the US endpoint | E1 measurement | `51_J2` F4 |

### 6.6 Worksheet deltas the stream proposes

- **New `assumptions.csv` rows** (REQ-B2-02; DI-402): `teams_active` = 10⁵, `api_keys_total` = 10⁶, `meter_event_bytes` = 400, `meter_dedup_window_h` = 48, `meter_raw_retention_days` = 190.
- **Not yet proposed as rows:** J2's hypotheticals A-J2-1…4 (teams, MCP share, held-call fraction, gateway process count). Their key count conflicts with `api_keys_total` (§9.3 X-6).

---

## 7. Failure modes & drills

| # | Inject | Detect | Recover | Invariant kept | Cite |
|---|---|---|---|---|---|
| FM-1 | a limiter shard dies at peak | shard health; local-fallback counter | nodes enforce rate/N with 2× burst; the shard restarts empty (safe: empty = admit) | NFR-6, bounded at 2× | `50_J1` §10 |
| FM-2 | a 500 QPS tenant from one region hits one shard | per-cell decision rate > 200/s | the cell switches to 100 ms token leases | NFR-6 | `50_J1` §10 |
| FM-3 | a 503 storm, with all clients retrying | 503 rate; retry ratio | `Retry-After`; SDK full-jitter backoff plus adaptive throttling; the overload gate sheds before auth | a shed request did no work | `50_J1` §10, F6 |
| FM-4 | the key-index feed stalls for 10 min | staleness alarm (> 10 s) | serve from the snapshot; the revocation fast path still flows; new keys get 401 with a propagation hint | revocation ≤ 10 s via the fast path | `50_J1` §10 |
| FM-5 | the ledger is partitioned from a region | lease-renewal failures | run to lease expiry, take one grace lease, then 503 for paid work (402 only if the cached balance ≤ 0) | INV-6, INV-8 | `50_J1` §10 |
| FM-6 | the meter log is unavailable (90 min at peak) | spool fill and emit latency | spool ≥ 1 h; when full, shed billable classes with 503; drain on recovery, with dedup absorbing re-emissions | INV-6 (no unmetered work), INV-16 | `50_J1` §10 |
| FM-7 | duplicate emission after a crash mid-response | dedup hit rate | dedup on the deterministic `eventId` | INV-16 | `50_J1` §10 |
| FM-8 | late events beyond the 48 h window | quarantine count | reconcile; emit `adjustment` | INV-16 | `50_J1` §10 |
| FM-9 | the billing provider is down for 24 h | outbox depth | drain on recovery; corrections within 30 days; admission unaffected | boundary idempotency | `50_J1` §10, D8 |
| FM-10 | a leaked key | scanner alert on the prefix; usage anomaly | revoke via the fast-path deny list ≤ 10 s; rotate with grace 0 (**differs from FD-6**, CF-158) | NFR-5 | `50_J1` §10 |
| FM-11 | a rolling deploy changes the `eventId` derivation | step change in the daily raw-vs-aggregate reconciliation | roll back; replay with the versioned derivation | INV-16 | `50_J1` §10 |
| FM-12 / FD-4 | an EU-pinned key arrives in the US region (e.g. after a DNS failover) | `REGION_MISMATCH` counter per team | none server-side: refused before parse and meter; the SDK error names the EU endpoint | INV-10, INV-8 | `50_J1` §10; `51_J2` §9, §6.3 |
| FD-1 | a read region is partitioned from home for 10 min (plus a revocation) | epoch age > 30 s; admin writes refused | serve existing keys; on heal, apply the backlog in order and report late revocations with their lag; budgets cap spend meanwhile | INV-147, NFR-6 (the NFR-2 breach disclosed) | `51_J2` §9 |
| FD-2 | revoke a key with a 2 h Agent run in flight | the next step's revalidation fails | stop with `credential_revoked` (extended); the reservation settles | INV-6, INV-147 | `51_J2` §9 |
| FD-3 | a new trace span carries raw `query` | the canary audit finds the token | fail the release gate; purge the sink window; add the field's content class | INV-148 | `51_J2` §9 |
| FD-5 | kill the MCP adapter before the run id is returned | the client sees a dropped stream | the client retries; the idempotency key replays the original run; no duplicate | INV-16, INV-19 | `51_J2` §9 |
| FD-6 | post a valid test key to a public repository | intake event plus a directory hit | `exposed`, owner notified, auto-revoke at 1 h; spend graphed | INV-6 | `51_J2` §9 |
| FD-7 | a cache-key regression drops the plan-gated dimension | the CI property test; a production cross-tenant diff sampler | flag to tenant-key everything; flush; fix | INV-147 | `51_J2` §9 |
| FD-8 | a suppression arrives while the EU region-local cache holds the page | deny-epoch lag per enforcement point | the cache fails closed on a stale epoch | INV-4 | `51_J2` §9 |

**Ordering of degraded modes** (`50_J1` D1, synthesised). Two dependencies **fail open with a bound**: the limiter (to rate/N, 2× burst) and the key feed (to the snapshot, plus the fast path). Two **fail closed**: the meter log (shed billable work with 503) and mandatory content-policy categories. The ledger fails **soft for a bounded time** (a grace lease, then 503). Each choice protects a different invariant: availability and fairness for the first two, INV-6 for the meter log, K3's policy for the content hook, and INV-6 with INV-8 for the ledger.

---

## 8. Summary and misreadings

### 8.1 In brief (the edge of every request)

A merge of the summaries in `50_J1` and `51_J2`, restated:

The shell owes four answers per request: who you are, whether you may run now, whether you can pay, and a record of what you used. It has about five milliseconds on the cheapest tier, so nothing on the hot path crosses a region or touches a database.

We resolve the key against an in-memory replica of the key directory: hashes only, a fast HMAC, because the secrets are high-entropy. Then we bind one tenant context, once: team, region, data class, plan, standing. Everything downstream reads it and never re-derives it. Region, standing and data-class refusals happen before admission and metering, and are never billed.

Limits are per team and per key, per endpoint class. We use GCRA cells on a sharded in-region limiter. GCRA gives us the exact admit time, so 'queue before reject' is just a computed delay. Hot tenants get short token leases.

Money is the subtle part. Each gateway node spends from a small lease carved out of the tenant's balance, so overspend is bounded by outstanding leases: seconds of spend, not minutes. Durable jobs reserve their budget up front.

Metering is an exactly-once effect over at-least-once delivery: a deterministic event id, a regional log, dedup and hourly roll-ups. The billing provider sees only per-tenant hourly aggregates.

Isolation is a bridge. The public index holds no tenant data. Tenant rows are keyed by team under per-team envelope encryption. ZDR is a field-level type property enforced at emission and proven by canary tokens. Residency pins the team and refuses rather than fails over.

The MCP server is a stateless adapter. A closed stream cancels the wait, not the research run, and the client resumes by run id.

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

From `50_J1` and `51_J2`:
- **"Rate limits protect the system."** They protect tenants from each other. System protection is the overload shedder, which runs before auth.
- **"4,000 QPS means 4,000 retrievals."** Requests ≠ executions ≠ metering events ≠ billed units.
- **"Exactly-once metering via log transactions."** The sinks share no coordinator. The accurate statement is "at-least-once with idempotent effects on a deterministic key".
- **Naming a product for the limiter store.** The mechanism is "a sharded in-memory limiter holding one timestamp per cell, compare-and-set".
- **"Exa enforces budgets post hoc."** Exa documents a ≤ 5-minute lag. How it enforces is UNKNOWN.
- **"Residency means geo-routing to the nearest region."** It means pinned, and refused rather than rerouted.
- **"ZDR means logging is off."** Identifiers and metering units are kept. Content, and the features that need it, are removed.
- **"The MCP session holds the run."** The current revision has no protocol sessions. Durable state lives in the job runtime.
- **"Forward the user's OAuth token to the API."** That is forbidden. Exchange it for an internal principal.
- **"Use a slow password hash for API keys."** Unnecessary for random secrets, and a CPU-DoS vector.

### 8.4 *(omitted from the public edition)*

### 8.5 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (q-candidates)

| Id | Question | Working default in the notes | Cite |
|---|---|---|---|
| OQ-302 | Secret read-back in `compat`: keep Exa's secret-returning `id` / `api_key_id` (sealed, admin host, audited) or deviate with a non-secret id? | keep, sealed (`50_J1` D2) — but J2 assumes hash-only storage (X-4) | CF-152; RK-191 |
| OQ-307 | Remove live-fetch write-back to home for region-pinned tenants (amends `14_B3` D14 / HLD v1 O2) | remove; region-local cache (`51_J2` D7) | CF-069 |
| OQ-308 | ZDR teams contribute only content-free counters to CT-018, and standard URL demand needs k ≥ 3: accept the lost refresh signal? | accept | RK-196 |
| OQ-309 | Is hash-plus-verdict evidence enough for legal obligations under ZDR, or is a legal-hold capture needed? (K3) | hash + verdict | `51_J2` D10 |
| OQ-310 | Leaked-key default: a 1 h quarantine then revoke, or immediate revocation? | the notes disagree (CF-158) | `51_J2` D9; `50_J1` FM-10 |
| (SC-029; `50_J1` OQ 5) | Ship synchronous `Idempotency-Key` at C2? It is affordable (≈ 34 GB) but changes billing semantics: a duplicate becomes free | not shipped at C0/C1 | no OQ row exists (§1) |

### 9.2 Non-operator open questions (for plane rows and X2)

- **OQ-303** — validation before admission vs Exa's unknown order. A K1 probe decides, and the S5/S7 swap is local (`50_J1` Open question 2).
- **OQ-304** — the spend-lease size, the grace lease and the dollar overshoot bound for the largest tenant, once prices exist (K4).
- **OQ-305** — the quota-split floor and rebalance period; the spurious-429 rate after failover (K2; RK-192).
- **OQ-306** — the J1/J2 boundary. Ownership is consistent. The duplicated context object remains (X-5).
- **OQ-311** — the ZDR terminal job-output hold. Exa's behaviour is UNKNOWN (I4, K3).
- **OQ-312** — how many initialise-era MCP revisions to support, and for how long (J2, X2).
- **OQ-064** (carried) — removal reach into tenants' stored job outputs. Neither J2's encryption nor its holds settles it (`51_J2` §11).
- **OQ-086, OQ-100** — publishing egress ranges, and default live quotas. Both are assigned to J2 by the C stream, and **J2 addresses neither** (§9.3 X-11).
- **OQ-049** — ratifying the scope tiers. The J notes assume them throughout.

### 9.3 Contradictions and gaps (each becomes an X2 item)

**X-1 — CF-069: write-back from read regions vs INV-10 (a contradiction with HLD v1).** HLD v1 §4.1 and §4.3 O2 carry `14_B3` D14's live-fetch write-back from read regions to the home observation layer. `51_J2` D7 and REQ-J2-13 remove it for region-pinned tenants, citing INV-10 and Exa's "page contents all stay in the EU" (CL-639). C6 has adopted the change. HLD v2 must amend O2 and the §4.1 annotation, and the operator must confirm (OQ-307). The proposed rule is scoped to *pinned* tenants. Whether standard tenants served from a read region still write back is left as in `14_B3` D14, and X2 should state this explicitly.

**X-2 — CF-156: the revocation bound (between notes).**
- J1: ≤ 10 s p99, by a separately replicated deny list of lookup hashes polled every ≤ 2 s (`50_J1` NFR-5, D2; REQ-J1-05).
- J2: ≤ 60 s p99, by a directory epoch with push plus pull at 30 s (`51_J2` NFR-2, D1; REQ-J2-04).

The REQs are incompatible as written. *Reconciliation proposal (synthesis), matching CF-156's register text:* make the deny-list fast path the revocation mechanism with the 10 s bound, and the epoch the bound for everything else (creation, rotation, metadata), at 60 s. J2's partition behaviour stays the same either way: keep serving, with budgets capping spend. The deny list then also needs a partition rule, which J1 does not state.

**X-3 — CF-158: leaked-key handling (between notes).** J1 FM-10 revokes at once. J2 D9 quarantines (`exposed`) for 1 h, then revokes, except for service keys or on a spend spike. This is operator question OQ-310. J1's key states (`active`, `revoked`, `deleted`) also lack J2's `exposed` (`50_J1` §5; `51_J2` §4).

**X-4 — Secret storage and secrets in URLs (between notes; not yet registered as a fold conflict).**
- **What J1 decides.** `50_J1` D2 and REQ-J1-07 store a **recoverable sealed secret**, because Exa's `compat` read-back fields return it (CL-631).
- **What J2 decides.** `51_J2` §4 ("What is never stored: the plaintext secret after creation, returned once"), D9 and REQ-J2-03 store **only** `HMAC-SHA256(pepper_v, secret)`, "shown once". REQ-J2-03 and D8 also make a secret in a URL path a 400. Exa's admin API accepts the secret as the `id` path parameter for backward compatibility (CL-638; `50_J1` F3). J1 does not say whether `compat` keeps accepting that.

The two notes therefore cannot both hold: J2's REQ-J2-03 breaks a documented `compat` behaviour, and J1's REQ-J1-07 contradicts "shown once". This is the same question as OQ-302 (CF-152), seen from J2's side. X2 should register it as a new conflict linked to CF-152, and decide both halves together: storage, and secrets in paths.

**X-5 — Two context objects (between notes; OQ-306).** CT-287 `AdmissionContext` (J1) and CT-290 `TenantContext` (J2) overlap on team, key, region, compliance or data class, and profile. Both are handed to H2, I4 and C6.
- *Reconciliation proposal (synthesis):* one object. CT-290 is the identity and policy part, bound at S4. CT-287 is CT-290 plus the admission-time fields (class, deadline, `queueMs`, `spendLeaseId`), attached at S9.
- J2's signing rule ("signed when it crosses a process boundary") then applies to both. So does J2's rule that services accept the context only from the gateway or the job runtime.

**X-6 — Platform cardinalities and fleet size (between notes; worksheet).**
- *Key counts.* J1 proposes `api_keys_total` = 10⁶ (DI-402). J2 uses 3×10⁵ keys (≈ 3 per team) for the same 10⁵ teams (DI-404). Both conclude the directory fits in memory (≈ 0.5 GB vs ≈ 0.3 GB), so no decision changes. B2 should still carry one value.
- *Fleet size.* J1 sizes the gateway at ≈ 6 busy 16-vCPU nodes, with ≥ 3 per region (`50_J1` §2). J2's revocation fan-out argument assumes ~1,000 gateway processes (A-J2-4). The populations differ (nodes vs processes), and the conclusion (batch by epoch) holds at either scale. The assumption should still be one worksheet row.

**X-7 — Key format and entropy (CF-157).**

| | J1 (`50_J1` D2) | J2 (`51_J2` §4, D9; DI-405) |
|---|---|---|
| Format | `<P>_<env>_<publicIdShort>_<secret>` | `<p>_<r>_<base62(≥ 160 bits)>_<base62(crc32)>` |
| Random bits | ≥ 128 | ≥ 160 |
| Checksum | none | 32-bit |
| Embedded fields | environment, public-id fragment | region hint |
| HMAC key | `k_lookup`, in the regional KMS, rotated by dual-indexing | `pepper_v`, versioned in the KMS |

J2's edge stage "checksum rejects random keys without a lookup" depends on the checksum (`51_J2` §5.1, §5.9). The two HMAC keys are the same mechanism under two names. *Reconciliation proposal (synthesis):* take J2's checksum and entropy, and decide whether J1's `publicIdShort` and `env` fields are kept alongside J2's region hint.

**X-8 — Error-registry coverage (between notes).** J2 introduces refusals that J1's gateway-owned tag table (`50_J1` D9) does not list:
- `403 REGION_BLOCKED` (edge geo-block);
- `403 FEATURE_NOT_IN_REGION` (J1 has `FEATURE_DISABLED`);
- the stop reason `credential_revoked` (extended);
- a 400 for a secret in a path.

J2 also places a geo-block and a key checksum *before* J1's S0. That ordering is unstated in J1, and REQ-J1-01 says a request id is assigned "before any other stage" (`51_J2` §5.1, §5.9, FD-2; REQ-J1-01). X2 should add the tags to CT-041 and fix where the edge stages sit relative to S0.

**X-9 — The usage store (between notes; minor).**
- **Overlap.** J1's `UsageAggregate`, keyed `(team, key, unit, priceId, region, priceVersion, hour)`, serves `/api-keys/{id}/usage` (REQ-J1-23). J2's CT-295, keyed `(team, key, price, hour)`, serves the same endpoint and the dashboard (REQ-J2-16).
- **Residency mismatch.** J1 keeps per-key aggregates in the region of origin and replicates only team totals home (`50_J1` §5). J2 lets "hourly aggregates" and "global aggregates" cross (`51_J2` §3, §5.5).
- **Proposal.** One store (CT-295 as the read model over J1's aggregates), with an explicit rule for whether **per-key** aggregates of a pinned team may leave the region. Exa's exemption covers only "aggregated service metrics" (CL-639).

**X-10 — Dashboard scope vs SC-041 (scope).** SC-041 makes "a dashboard beyond keys and usage" a non-goal, and J2 FR-6 repeats that. Yet J2 §5.5 adds a credits screen and a team screen: region display, a ZDR toggle where the plan allows, and a standing banner. J1 FR-2 also lists team credits. These are small, but they sit outside the SC-041 text. OQ-049 (tier ratification) should absorb them.

**X-11 — Cross-stream seams neither J note addresses (register-level; not judged here).**
- **CT-226** — H2's `admit()` on execution units, with its own shed order and a "503 before work". J1's S2 overload gate also sheds batch → deep → auto → lite with 503. X2 should state which layer sheds what, so the two do not double-shed (Y8 §4.2 H2 D10; `50_J1` D1).
- **CT-271** — I4's budget ledger, with "an envelope lease against J1's ledger". J1 D6 says I4 reservations "draw from the same credit ledger" but defines no envelope-lease API.
- **CT-108** — live quota config "J1/J2 key directory → C6". J2 names a per-tenant live-fetch quota (C1). Neither note defines CT-108.
- **CT-155 and CT-153** — the E4 broadcast table and outbox relay name J1 as a producer. J1's revocation deny list, J2's directory epoch (CT-293) and J1's billing outbox look like instances, but neither note says so.
- **CT-252, CT-277** — consumed by J1 (effort caps, COGS) and not mentioned. **CT-285** — consumed by J2 (the code-context SDK helper) and not mentioned.
- **RK-048** — normaliser drift between gateway and crawler.
- **RK-102** — J2's sink registry and canary audit, which are a natural mitigation.
- **OQ-086, OQ-100** — assigned to J2 and unaddressed.

**X-12 — HLD v1 MCP wording (refinement, not a conflict).** `Y2` §5 ("an interrupted call is not a cancellation") should be re-worded in HLD v2 to the two-lifetime form of `51_J2` D4. That keeps it consistent with MCP 2026-07-28 (CL-641) and CF-155.

### 9.4 Risks

| Id | Risk | Likelihood / impact | Mitigation | Owners |
|---|---|---|---|---|
| RK-190 | a meter-log outage sheds billable traffic (availability traded for INV-6) | low / medium | spool ≥ 1 h; replicated log | J1, K2 |
| RK-191 | secret read-back fields expose keys to any service-key holder | low / high | admin host only, audit, rate limit; `extended` omits; OQ-302 | J1, K3 |
| RK-192 | the quota split mis-tunes after a region failover (spurious 429s) | medium / low | the queue absorbs; early rebalance on a 429 rate > 1% | J1, K2 |
| RK-193 | a new sink or raw log bypasses the emit libraries and breaks ZDR | not rated | raw-logging lint; canary audit as a release gate | J2 |
| RK-194 | directory staleness in a partition extends revocation beyond 60 s | not rated | epoch-age alarm; budget caps (and X-2's fast path, if adopted) | J2 |
| RK-195 | orphaned MCP-created Agent runs keep spending | not rated | reserved, capped budgets; low default effort; opt-in `cancelIfUnresumedAfter` | J2, I4 |
| RK-196 | k-anonymous demand and the ZDR exclusion starve refresh of EU and ZDR signal | not rated | accepted pending OQ-308 | J2, C2 |
| RK-016 | SDKs and adapters drift from the OpenAPI | open | generation from one source (`51_J2` D2) plus the `x-<P>-sdk-spec` sha | A8, B1, J2 |
| RK-038 | a deep- or job-heavy mix multiplies executions | medium / medium | per-class cells (`50_J1` D3) plus H2's execution-unit admission | J1, H2, K1 |
| (synthesis) | the four J1/J2 parameter conflicts (X-2, X-3, X-4, X-7) ship as contradictory REQs if X2 does not reconcile them first | — | X2 items above | X2 |

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream J emitted **54 REQs**: REQ-J1-01…32 and REQ-J2-01…22. Y10 emits none (no new facts). The Part targets are this synthesis's mapping onto meta-plan §7. Part XI (platform shell) is primary for every row. The other Parts listed are where the REQ is enforced, measured or consumed. O1 ratifies the targets. Rows marked ⚠ are in conflict (§9.3).

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-J1-01 | request id before any stage, on every response | XI, XII |
| REQ-J1-02 | §6.1 stage order; S4 refusals before parse, content hook and meter | XI, III |
| REQ-J1-03 | S0–S8 ≤ 5 ms p50 / 15 ms p99 lite, 10 ms p50 others; no cross-region call | XI, II |
| REQ-J1-04 | HMAC lookup index; serving never holds plaintext or unseal permission | XI, XII |
| REQ-J1-05 ⚠ X-2 | revocation ≤ 10 s p99 in every region | XI, XII |
| REQ-J1-06 | exact rotation semantics (`409 previous_secret_active`, grace ≤ 90 days) | XI, I |
| REQ-J1-07 ⚠ X-4 | sealed read-back on the admin host only, audited; `extended` omits | XI, XII |
| REQ-J1-08 | key ∧ team GCRA cells per class; shared search cell; Agent start = 2; polling = 0 | XI |
| REQ-J1-09 | queue-before-reject as a computed admit time; queue headers; 429 + `Retry-After` | XI, I |
| REQ-J1-10 | SLO from dispatch, total from ingress; named start events | XII, XI |
| REQ-J1-11 | limiter outage → rate/N with ≤ 2× burst | XI, XII |
| REQ-J1-12 | hot-cell token leases | XI |
| REQ-J1-13 | cross-region quota split (C2) | XI, XII |
| REQ-J1-14 | Agent and Websets concurrency in I4's create transaction; sync lease expiry | XI, X |
| REQ-J1-15 | billable work only against a lease or reservation; overshoot ≤ Σ leases | XI, III |
| REQ-J1-16 | ledger or broker failure → 503, never 402 unless balance ≤ 0 | XI |
| REQ-J1-17 | credit lots, draw order, overage, `GET /credits` ≤ 60 s stale | XI |
| REQ-J1-18 | one `MeteringEvent` per effect, deterministic id, no content | XI, III |
| REQ-J1-19 | SSE metering per delivered stage | XI, IX |
| REQ-J1-20 | 48 h dedup, hourly aggregates with revisions, quarantine | XI, VI |
| REQ-J1-21 | meter spool ≥ 1 h, then shed billable classes | XI, XII |
| REQ-J1-22 | hourly and daily reconciliation via adjustments | XI, XII |
| REQ-J1-23 ⚠ X-9 | per-key usage from aggregates, 180 days; raw ≥ 190 days | XI |
| REQ-J1-24 | billing boundary: hourly statement lines out; credits and entitlements in | XI, XII |
| REQ-J1-25 | raw events stay in region; per-team aggregates home (C2) | XI, XII |
| REQ-J1-26 | gateway error table; generated tags; route-status lint | XI, I |
| REQ-J1-27 | missing key → 401; X402/MPP omitted | XI, I |
| REQ-J1-28 | profiles as transformations; `Deprecation` per profile; `Sunset` | XI, I |
| REQ-J1-29 | draft-12 `RateLimit` headers in `extended`, beta (MAY, C1) | XI |
| REQ-J1-30 | ZDR-safe telemetry and CT-018 request records; attribution allow-list | XI, XII, IV |
| REQ-J1-31 | network-scoped abuse cell (C1) | XI, XII |
| REQ-J1-32 | dark launch and kill switch for every limiter, shedder and spend gate | XI, XII |
| REQ-J2-01 | one TenantContext per request; forged contexts rejected | XI, III |
| REQ-J2-02 | every tenant-scoped key carries `team_id`; context-taking access APIs | XI, III, X |
| REQ-J2-03 ⚠ X-4, X-7 | key format; shown once; HMAC-only storage; no secret in URLs | XI, XII |
| REQ-J2-04 ⚠ X-2 | revocation ≤ 60 s via the directory epoch; per-step job revalidation | XI, X |
| REQ-J2-05 | one OpenAPI source; content class on every property; `compat` diff | XI, I, XV |
| REQ-J2-06 | generated SDKs and MCP schemas; `x-<P>-sdk-spec` | XI, XV |
| REQ-J2-07 | ZDR retention rules and feature removals | XI, XII |
| REQ-J2-08 | continuous canary audit as a release gate | XII, XI |
| REQ-J2-09 | sink registry; emit-library delivery rules; raw-logging lint | XII, XI |
| REQ-J2-10 | stateless MCP adapter, §5.4 steps 1–7 | XI, X |
| REQ-J2-11 | no OAuth token passthrough; audience validation; RFC 9728 metadata (C2) | XI, XII |
| REQ-J2-12 | immutable team region; local region check; region bundle; refusal before metering (C2) | XI, III |
| REQ-J2-13 ⚠ X-1 | no live-fetch write-back for pinned tenants; region-local cache is an INV-4 point (C2) | XI, IV, III |
| REQ-J2-14 | ZDR content-free counters; k-anonymous URL demand in CT-018 | XI, IV |
| REQ-J2-15 ⚠ X-10 | separate admin API with service keys; dashboard as a pure client | XI |
| REQ-J2-16 ⚠ X-9 | usage read model, 180 days, no content; per-request lines in region | XI |
| REQ-J2-17 ⚠ X-3 | signed secret-scanning intake; `exposed`; revoke after 1 h | XI, XII |
| REQ-J2-18 | standing → `TEAM_BLOCKED`; refusal evidence as verdict, hash, timestamp | XI, XII |
| REQ-J2-19 | per-team envelope encryption; crypto-shred on delete | XI, XII, VI |
| REQ-J2-20 | cache keys from the TenantContext dependency set; property test | XI, IX |
| REQ-J2-21 | webhook SSRF guard at registration and delivery; no redirects; cap | XI, X, XII |
| REQ-J2-22 | enterprise-managed MCP auth via the same principal exchange (MAY, C3) | XI |
