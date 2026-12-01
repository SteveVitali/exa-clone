# 50_J1 — Gateway, auth, quotas, metering and the billing boundary

**Stream:** J (platform shell, thin per Q-4 ⚑)
**Ledger rows covered:** J1
**Researched:** 2026-11-29 (sources fetched 2026-11-29T23:05:34Z–23:07:48Z; note written from 2026-11-29T23:09:33Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief)
**Depends on notes:** Y2 (HLD v1 frame, §4.1 gateway box, §4.3 R1/R9/O3, §6), 11_B1 (D4–D8, D14, §4.13, §5.5 — the contract this row implements), 13_B2 + `docs/design/capacity/` (worksheet rows cited by id), 14_B3 (INV-1…18, D4 read-set token, D12 effects), 03_A3 (F22, documentation), 09_A8 (SDK behaviour, through 11_B1). Upstream `dep:` notes: none (the ledger row lists none).
**Confidence overall:** medium-high. The wire contract is E2 and was re-read today. The mechanisms (GCRA/token buckets, leased quotas, idempotent metering, aggregate export) are E4 with at least two independent source families each. Every number is E5 over the B2 worksheet, and three new assumptions (tenant and key counts, the event size) are flagged for `assumptions.csv`.

> **Scope reminder (Q-4 ⚑).** J1 is *thin*: it implements the shell B1 already specified at contract level (`11_B1` D4–D8, D14, §4.13). This note adds the **mechanisms and data model** behind those contracts, the numbers that shape them, and the failure behaviour. It does not reopen B1's wire decisions except where a fresh E2 read today corrects or extends them (F1–F4). Billing is an **integration boundary**; invoicing, tax and payment collection are out of scope (meta-plan §3.7; SC-B1-NG4).

---

## Verdict

1. **The gateway's hard problem is correctness about money and fairness, not throughput.** At the design point it handles 4,000 req/s mean and 10,000 peak (`ext_req_per_s`, `ext_peak`), which is ≈ 52 vCPU busy at peak including fusion and serialisation (`gateway_cpu_ms` × `exec_peak`) — a handful of nodes. What shapes the design is the **5 ms p50 admission budget on `lite`** (`bud_lite_admit`; lite has 12 ms of total slack, `13_B2` §4.9). That rules out any cross-region or database round trip on the hot path, so authentication, limits and spend checks run from **in-process caches plus at most one in-region limiter call**, and money checks use **pre-leased spend** (D1, D3, D6).
2. **Exa's documented limits are team-wide, per endpoint class, with per-key sub-limits that still count toward the team** (F1). We implement them as two-level GCRA cells (key ∧ team) per class on a sharded in-region limiter, with local token leases for hot tenants (D3). "Queue before reject" falls out of GCRA for free: the limiter returns the exact admit time, so queueing is a computed delay bounded by `maxQueueMs`, not a stored queue (D4).
3. **Exa's balance is documented as lagging usage by up to 5 minutes** (F2), so Exa itself tolerates bounded overspend. We make the bound explicit and smaller: gateway nodes spend from **credit leases** carved out of the team ledger; worst-case overshoot ≤ Σ outstanding leases ≈ a few seconds of the team's maximum spend rate (D6). Durable jobs keep I4's reserve-then-settle budget ledger (INV-6).
4. **Metering is an exactly-once *effect* over at-least-once delivery** (INV-16): one event per billable effect with a deterministic id `H(requestId | jobId, unit, stage)`, deduplicated at aggregation, rolled up hourly per (team, key, unit, region, price version). The billing provider receives **per-team aggregates, never per-request events**: a per-request push would be ≈ 4,250 calls/s against a documented 1,000 calls/s per-account ingestion limit at one major provider (F8), and its dimension-cardinality limits forbid per-key dimensions (D7, D8).
5. **Two fidelity hazards in Exa's key contract** are resolved without breaking `compat`: the usage response's `api_key_id` field and the Get-key `id` field carry the **key secret** (F3). We store secrets so that read-back is possible only on the admin plane (envelope-encrypted, never on the serving hot path, which holds only a keyed hash), and emit the fields schema-exactly (D2).
6. **Versioning stays Exa-exact (unversioned core paths, `/v0/` Websets) plus profiles, lifecycle annotations and dated beta tokens** (`11_B1` D3, D14). Fresh E4 adds one wrinkle: RFC 9745 (March 2025) makes `Deprecation` a structured date (`@<epoch>`). `compat` sends the boolean form `Deprecation: true`, a design choice under Q-44(e); `extended` emits the RFC form plus `Sunset` (D10; Q-51; ADR-081).

---

## 1. Requirements

### 1.1 Functional (what the shell owes; each traces to a B1 contract)

| # | Requirement | Contract (B1) | Tier |
|---|---|---|---|
| FR-1 | Authenticate every request by `x-api-key` or `Authorization: Bearer`; `401 INVALID_API_KEY` otherwise | §4.13; CT-B1-26 | C0 |
| FR-2 | Key lifecycle: create, list, get, update (`name`, `rateLimit`, `budgetCents`), delete, rotate with grace ≤ 90 days, revoke-previous, per-key usage, team credits | CT-B1-26; F11 | C0 (credits with the boundary) |
| FR-3 | Admission: per-class QPS (team and key), queue before reject, job concurrency, polling exemption, abuse ceiling, overload shedding in a fixed order | D7; CT-B1-18 | C0 |
| FR-4 | Spend control: key `budgetCents`, team budget, credit balance; `402` tags | D6 §5 | C0 |
| FR-5 | Metering: one event per billable unit, ZDR-safe, deduplicated; `costDollars` estimates computed by the same rules | D6; CT-B1-17 | C0 |
| FR-6 | Billing boundary: export usage, import credits and plan entitlements; nothing else | §4.13 | C0 (contract), C1 (credits) |
| FR-7 | Error model: one registry, per-surface serialisers, a lint on route status lists | D4; CT-B1-15 | C0 |
| FR-8 | Request identity at ingress; region and processing-region headers; queue headers | D5; CT-B1-16 | C0 |
| FR-9 | Versioning and lifecycle: profiles (`<P>-Profile`), dated beta tokens, `Deprecation`/`Sunset`, 410 for removed surfaces | D3, D14; CT-B1-23, -29, -32 | C0 |
| FR-10 | Compliance and region profile at the edge: content-policy refusal hook, ZDR flag (C1), region-pinned keys (C2), refuse before metering | §4.13; CT-B1-27; INV-10 | C0 / C1 / C2 |
| FR-11 | Serialise the read-set token (`x-<P>-release`) handed back by serving | `14_B3` D4; CT-B3-01 | C0 |
| FR-12 | Emit ZDR-safe request-level demand counters into CT-018 (no raw queries) | Y2 §4.1 | C0 |

### 1.2 Non-functional

| # | Requirement | Number | Source |
|---|---|---|---|
| NFR-1 | Gateway admission + parse within the tier's admission budget | lite 5 ms p50, auto 10 ms p50 | `bud_lite_admit`, `bud_auto_admit` |
| NFR-2 | No non-2xx is billed; a shed request did no work | — | `11_B1` D6 (i), D7 |
| NFR-3 | Bounded overspend against any budget or balance | ≤ Σ outstanding leases (D6); target ≤ 5 s of the team's max spend rate | E5, this note |
| NFR-4 | Metering loss ≤ 0 after reconciliation; duplication 0 after dedup | INV-6, INV-16 | `14_B3` §4 |
| NFR-5 | Revocation takes effect quickly | a revoked or deleted key is refused within ≤ 10 s p99 in every region (PROPOSED) | E5 |
| NFR-6 | Tenant isolation | one tenant's excess never consumes another tenant's admission capacity | `11_B1` D7 invariant |
| NFR-7 | Availability | the gateway's own dependencies (key store, limiter, ledger) failing must not take Search down; each has a declared degraded mode (D1) | E5 |
| NFR-8 | Usage visibility | per-key usage queryable for 180 days; team balance staleness ≤ 60 s (extended; Exa documents ≤ 5 min) | F2, F3 |

---

## 2. Numbers (design point, Q-23)

Worksheet ids are from `docs/design/capacity/` (`13_B2`). Rows marked **new** are assumptions this note needs and proposes for `assumptions.csv` (Register deltas).

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| External requests, mean / peak | 4,000 / 10,000 | req/s, all endpoints | E5 anchored on E1 (≈ 770 req/s at Exa, 2026-10) | small fleet; correctness dominates | `ext_req_per_s`, `ext_peak` |
| Retrieval executions, peak | 10,439 | exec/s (≠ requests) | E5 | admission must be sized on executions for deep/Agent classes, not requests (`13_B2` F-row on requests ≠ executions) | `exec_peak` |
| Gateway + fusion + serialisation CPU | 5 ms × 10,439/s ≈ 52 vCPU busy at peak | vCPU, all regions | E5 | ≈ 6 nodes of 16 vCPU at 60% util across regions; provision ≥ 3 per region for zone redundancy | `gateway_cpu_ms`, `cpu_util` |
| Admission + parse budget | lite 5 ms, auto 10 ms | ms p50, server-side | E5 | no cross-region or DB call on the hot path (D1) | `bud_lite_admit`, `bud_auto_admit` |
| Limiter decisions | ≤ 3 per request (key, team, network) → ≤ 30,000/s at peak before leasing | decisions/s | E5 | a sharded in-region limiter tier; hot tenants switch to local leases (D3) | this note |
| Admission-queue memory | 4.10 MB at peak | bytes | E5 | queueing is a computed delay; memory is per waiting connection, trivially bounded | `queue_bytes_peak` |
| Job idempotency store | 1.95 GB | bytes, 24 h | E5 | owned by I4's job store; J1 routes the header | `idempotency_bytes` |
| Synchronous idempotency (C2 option) | ≈ 34 GB if every sync request carried a key | bytes, 24 h, 100 B/record | E5 (this note) | affordable; still C2 because it changes billing semantics | derived from `req_*` |
| Active teams (**new** `teams_active`) | 10⁵ | teams with ≥ 1 request in a month | E5 hypothetical | ledger and limiter cardinality | this note |
| API keys (**new** `api_keys_total`) | 10⁶ | keys, all states | E5 hypothetical | the whole key table (≈ 0.5 GB at 512 B) fits in every gateway node's memory as a hashed index | this note |
| Metering events | ≈ 4,250 mean / 10,600 peak | events/s (one per billable sync request + ≈ 292/s job-step events) | E5 | streamed into a regional log, never pushed per event to the provider | `ext_req_per_s`, `exec_jobs` |
| Metering event size (**new** `meter_event_bytes`) | 400 | bytes, ~3 unit lines | E5 | ≈ 147 GB/day raw, ≈ 28 TB over 190 days uncompressed | this note |
| Hourly usage aggregates | ≈ 4×10⁵ rows/h (10⁵ active keys × 4 units) ≈ 48 MB/h ≈ 420 GB/yr | rows | E5 | the usage API reads aggregates, not raw events | this note |
| Billing export | ≈ 3×10⁴ teams/h × 8 meters ≈ 67 rows/s | per-team hourly aggregates | E5 | 15× under a 1,000 calls/s provider limit (F8) | this note |
| Team QPS cap on a key | 500 QPS | key `rateLimit` maximum (team limit) | E2 | the default plan ceiling the limiter must hold for one team | `11_B1` F11 |

**Units trap.** A request is not an execution (a deep request is 5–15 executions, an Agent run ≈ 40, a cache hit none; `13_B2` §3), and a metering event is not a billed unit (one event carries several unit lines). Exa's QPS limits count *requests*, with Agent starts counted twice (F1).

---

## 3. Findings (research)

### F1 — Exa's rate limits are team-wide per endpoint class; a key can only be set lower and still counts toward the team

**Claim:** Exa documents QPS limits that "apply to your team as a whole, across all of its API keys", a per-key lower limit whose traffic "still counts toward the team limit", per-endpoint classes per plan, Agent starts counted as two requests, a separate 50-run Agent concurrency limit, polling exempt from QPS, and 429 for a key, team **or network** limit.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** https://exa.ai/docs/admin/billing.md (S-053): plans Starter 10 QPS, Developer 25 QPS ("up to 50 QPS" for 90 days after $1,000 of purchased credits in a 30-day window), Growth 50 QPS, Enterprise custom; per-endpoint table: `/search`, `/answer`, `/chat/completions` 10/25/50; deep types 5/12/25; `/contents` 100/100/100; `/agent/runs`, `/responses` 5/12/25 QPS "and 50 active runs"; `/websets/*` 20. "Some endpoints share rate limit capacity." Agent: each run start counts as two requests, while `GET` requests for run status, events and run lists do not count against QPS and never block dispatch. https://exa.ai/docs/admin/error-codes.md (S-054): `RATE_LIMIT_EXCEEDED` means the API key, team or network exceeded its own rate limit.
**Retrieved:** 2026-11-29T23:05:38Z
**Implication for the spec:** Two-level enforcement (key ∧ team) per class, with `/answer` and `/chat/completions` sharing the search cell and Agent starts costing 2 search tokens; a third, network-scoped limit (source address) for abuse. The "50 QPS for 90 days after a purchase" rule means plan entitlements change on billing-boundary events (D8).
**Outline delta:** CONFIRMS `11_B1` D7's class table; EXTENDS it with the network scope and the purchase-triggered entitlement change.

### F2 — Exa's balance is prepaid, may lag usage by up to five minutes, and is refused at zero unless overage is enabled

**Claim:** Usage draws from prepaid team credits (soonest-expiring first); the reported balance "can lag recent usage by up to 5 minutes"; requests are refused at 0 "unless overage is enabled for the team"; an organisation can bill several teams through one billing team; payments are processed by a third-party provider.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** https://exa.ai/docs/reference/team-management/get-team-credits.md (team-management spec `GET /credits`, S-047): returns the team's remaining prepaid balance in USD and its expiring credits; the balance "can lag recent usage by up to 5 minutes". `credits_usd` is the billing team's balance for a team billed through its organization, and requests are refused at 0 unless overage is enabled; `expiring_credits`: usage draws from the soonest-expiring credits first. S-053: a team that exhausts its credits gets `402 Payment Required`, as does an API key that reaches its assigned budget; payments go through Stripe; the Starter grant resets to $10 on the first day of each calendar month and does not accumulate; auto recharge from $5 to $10,000 with an optional monthly maximum.
**Retrieved:** 2026-11-29T23:05:38Z–23:05:39Z
**Implication for the spec:** The ledger needs credit *lots* with expiry and draw order, a billing-team indirection, an overage flag, and a documented staleness bound. Exa tolerates a bounded overshoot (≤ 5 min of lag); we design a smaller, explicit bound (D6).
**Outline delta:** EXTENDS `11_B1` D6 §5 and §4.13 (credits) with lots, draw order, overage and billing teams.

### F3 — Exa's key contract: a stable `publicId`, at most one previous secret, a 180-day usage window, service keys on a separate admin host, and two fields that echo the secret

**Claim:** A key is addressed by a never-changing `publicId`; rotation keeps name, limit, budget and usage; a key has at most one previous secret and re-rotation during grace is `409` with `code: previous_secret_active` unless `force`; the Team Management API is enabled per team, served from a separate admin host and authenticated by **service** keys; usage is reported per price over at most 180 days; and both the usage response (`api_key_id`) and Get API key (`id`) return the key's **secret** for backward compatibility.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- https://exa.ai/docs/reference/team-management/rotate-api-key.md: a rotated key keeps its `publicId`, name, rate limit, budget and usage history. A key has at most one previous secret; a rotation while one is still active returns `409` with `code` `previous_secret_active` and changes nothing, "so a job that fires twice cannot revoke a secret you are still deploying". If a rotation succeeded but the caller lost the response, it reads the current secret back from the `id` field of Get API key; the `id` path parameter also accepts the current secret or a previous secret still in its grace period, for backward compatibility.
- https://exa.ai/docs/reference/team-management/get-api-key-usage.md: server `https://admin-api.exa.ai/team-management`; "authenticates with a service account API key"; "A `start_date` older than 180 days returns `400`"; response `api_key_id` — "The API key's secret, kept for backward compatibility. Despite the field name it is not an identifier"; `cost_breakdown[{price_id, price_name, quantity, amount_usd}]`; `group_by` "Has no effect on the response".
**Retrieved:** 2026-11-29T23:05:38Z
**Implication for the spec:** (i) The serving hot path must never need the plaintext secret (a keyed-hash index suffices), but `compat` read-back needs recoverable secrets on the admin plane (D2). (ii) The `409 previous_secret_active` is an idempotency guard for scheduled rotation jobs and is kept exact. (iii) Usage aggregates must be keyed by price id and retained ≥ 180 days (D7).
**Outline delta:** EXTENDS `11_B1` F11 and §4.13 (service keys, admin host, read-back, 180 days); flags a **security conflict** between fidelity and secret hygiene (CF-J1-1, resolved in D2).

### F4 — Exa's error page adds X402 and network-scope tags, and keeps 504 outside the OpenAPI

**Claim:** The current error page matches `11_B1` F2 and adds: 429 covers "API key, team, or network"; `X402_*` and `MPP_VERIFICATION_FAILED` tags for keyless payment; `422` for an undecomposable Websets preview; 503 "not processed and is not billed"; 504 "exceeded its processing deadline".
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** S-054 re-read: the status table, the account/billing/access tag table, the payment-protocol tag table (`X402_PAYMENT_REQUIRED` 402, `X402_TOO_MANY_UNPAID` 429, `X402_WALLET_RATE_LIMITED` 429, …), and "Branch on the HTTP status code first and treat unrecognized tags as additional detail rather than parse failures". https://exa.ai/auth.md: a keyless request to `/search` or `/contents` returns `402 X402_PAYMENT_REQUIRED`; keyless MCP is "Rate-limited web search and fetch, without `agent_run`".
**Retrieved:** 2026-11-29T23:05:38Z (error codes); 2026-11-29T23:05:39Z (auth.md)
**Implication for the spec:** Keyless payment stays a non-goal (SC-B1-NG), so a request with **no** key returns `401 INVALID_API_KEY` in our clone, not Exa's `402 X402_PAYMENT_REQUIRED` — a documented `compatible` delta (D9). The registry reserves the X402 tags as `omitted`.
**Outline delta:** EXTENDS `11_B1` F2; CORRECTS nothing.

### F5 — Rate-limit mechanisms: token bucket and GCRA are standard; distributed enforcement trades accuracy for coordination

**Claim:** Token buckets are the common admission primitive (Stripe, AWS, Envoy); GCRA expresses the same policy as one timestamp per key; distributed enforcement uses either a central counter store (consistent-hashed, with a hot-key fallback to local admission), quota division by server count, or periodic quota leasing; a local limiter in front of a global one absorbs bursts.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- Stripe, "Scaling your API with rate limiters" (stripe.com/blog/rate-limiters): "We use the token bucket algorithm … every Stripe user has a bucket"; implemented on Redis; four limiters — request rate, **concurrent requests** ("You can only have 20 API requests in progress at the same time"), **fleet usage load shedder** (reserves capacity for critical methods, rejects with 503), **worker utilization load shedder**; "fail open … if Redis were to go down"; "Dark launch each rate limiter"; kill switches.
- AWS Builders' Library, "Fairness in multi-tenant systems" (published 2020-11-13): token buckets with burst capacity; two stacked buckets bound burst rate; distributed admission by "dividing the quota by the number of servers" (assumes uniform spread), by consistent hashing of throttle keys to a rate-tracker server (with a hot-spot caveat: shift a hot key toward local admission control as its throughput grows), or by periodically sharing observed rates.
- Envoy docs, global rate limiting: two implementations, a per-connection or per-request check against a gRPC service, and a quota-based scheme with periodic load reports that shares a global limit fairly among instances; a local token bucket in front "can absorb very large bursts" that might otherwise overwhelm the global service.
- brandur.org, "Rate Limiting, Cells, and GCRA" (2015-09-18): GCRA "works by tracking remaining limit through a time called the 'theoretical arrival time' (TAT)", from the ATM Forum.
- Cloudflare, "How we built rate limiting capable of scaling to millions of domains" (2017-06-07): a sliding-window approximation over two fixed-window counters; over 400 million requests "0.003% of requests have been wrongly allowed or rate limited".
**Retrieved:** 2026-11-29T23:06:12Z–23:06:16Z
**Implication for the spec:** D3 picks GCRA cells on a sharded in-region limiter with leased local quota for hot keys; D1 adopts Stripe's fail-open-with-bounds stance for the limiter, and its concurrency limiter and fleet shedder as distinct mechanisms.
**Outline delta:** EXTENDS `11_B1` D7 (mechanism behind the contract); CONFIRMS A6-107 (work-aware admission).

### F6 — Overload control: reject cheaply, let clients self-throttle, and shed by criticality

**Claim:** Google SRE's overload chapter: rejecting an out-of-quota request must be much cheaper than serving it, but at high reject rates even rejection costs saturate the backend, so clients throttle adaptively (reject locally once requests exceed K × accepts over two minutes); requests carry one of four criticality levels that drive shedding.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://sre.google/sre-book/handling-overload/: "When a customer is out of quota, a backend task should reject requests quickly"; adaptive throttling tracks `requests` and `accepts` over "the last two minutes"; "Clients can continue to issue requests to the backend until requests is K times as large as accepts"; criticality `CRITICAL_PLUS`, `CRITICAL`, `SHEDDABLE_PLUS`, `SHEDDABLE`.
**Retrieved:** 2026-11-29T23:06:12Z–23:06:16Z
**Implication for the spec:** Our shedding order (batch → deep → auto → lite, `11_B1` D7) is a criticality ladder; the SDK retry policy (REQ-B1-53) should add adaptive throttling so a 503 storm self-limits (D1, failure FM-3).
**Outline delta:** EXTENDS `11_B1` D7 and §4.12.

### F7 — Standard rate-limit headers and problem details exist, and Exa uses neither

**Claim:** The IETF httpapi draft (`draft-ietf-httpapi-ratelimit-headers-12`, published 2026-11-20, active Internet-Draft) defines `RateLimit-Policy` and `RateLimit` fields, a rule tying `Retry-After` to the window, and problem types (`quota-exceeded`, …); RFC 9457 (July 2023, obsoletes RFC 7807) defines problem-details JSON. Exa's errors use `{requestId, error, tag}` and its queue headers are vendor-specific.
**Status:** VERIFIED (the standards); Exa's non-use from S-054 and `11_B1` F1
**Evidence class:** E4 (standards); E2 (Exa)
**Evidence:** https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-ratelimit-headers: "RateLimit-Policy: burst;q=100;w=60,"daily";q=1000;w=86400"; "If a response contains both the Retry-After and the RateLimit header fields, the Retry-After field value SHOULD NOT reference a point in time earlier than the end of the effective window"; problem type "quota-exceeded" with `violated-policies`. https://www.rfc-editor.org/rfc/rfc9457.txt: "Problem Details for HTTP APIs", members `type`, `status`, `title`, `detail`, `instance`.
**Retrieved:** 2026-11-29T23:06:12Z–23:06:16Z
**Implication for the spec:** `compat` keeps Exa's envelopes and headers exactly. `extended` MAY add `RateLimit-Policy`/`RateLimit` (a draft, so the field names are pinned to draft-12 and marked `beta`); problem details is rejected as a body format because it would break `compat` (D9).
**Outline delta:** EXTENDS `11_B1` D4 (alternatives considered).

### F8 — Billing providers ingest usage asynchronously, dedupe on an event identifier, and impose ingestion and cardinality limits

**Claim:** A major billing provider's meter-event API dedupes on a per-event identifier, accepts timestamps only within the past 35 days and ≤ 5 minutes ahead, aggregates asynchronously, limits ingestion to 1,000 calls/s per account and one concurrent call per customer per meter, and caps dimension combinations at 10,000 per meter-hour and 100 per customer. An OSS metering system (OpenMeter) dedupes CloudEvents on `(source, id)` and runs on a log plus a columnar store.
**Status:** VERIFIED
**Evidence class:** E4 (vendor docs; OSS docs and README)
**Evidence:**
- https://docs.stripe.com/billing/subscriptions/usage-based/recording-usage-api: "Every meter event corresponds to an identifier that you can specify"; timestamps must fall within the past 35 calendar days and no more than 5 minutes in the future; meter events are processed asynchronously; limits are 1,000 calls per second per account and one concurrent call per customer per meter, with up to 10,000 unique combinations per hour and up to 100 per customer.
- https://openmeter.io/docs/metering/events/usage-events: "OpenMeter deduplicates events by id and source", processing events that share both only once, which makes retries and replays safe; README (raw.githubusercontent.com/openmeterio/openmeter/main/README.md): runtime "API and worker processes plus Kafka, ClickHouse, and PostgreSQL. Redis is optional for distributed deduplication".
**Retrieved:** 2026-11-29T23:06:12Z–23:06:16Z (Stripe); 2026-11-29T23:07:48Z (OpenMeter)
**Implication for the spec:** At ≈ 4,250 events/s our raw stream exceeds such a provider limit 4×, and per-key dimensions would exceed the per-customer cardinality cap for any team with > 100 key × unit combinations. So the boundary exports **per-team hourly aggregates** with deterministic ids, and per-key detail stays in our usage store (D7, D8). Late corrections must land inside the provider's 35-day window (D8).
**Outline delta:** EXTENDS `11_B1` D6 §4 (the event contract) with the export shape.

### F9 — API versioning practice: date-named rolling versions with transformation modules; RFC 9745 and RFC 8594 standardise deprecation signalling

**Claim:** Stripe versions with "rolling versions that are named with the date they're released", pins an account to the latest version at its first request, lets a request override with a header, and implements each breaking change as a "version change module" (a response transformation). RFC 9745 (Standards Track, March 2025) makes `Deprecation` a structured Date (`Deprecation: @1688169599`); RFC 8594 (May 2019) defines `Sunset: <HTTP-date>`. Exa documents Find Similar as deprecated (S-050); the header form it sends is not documented (Q-51; ADR-081).
**Status:** VERIFIED
**Evidence class:** E4 (Stripe engineering blog, 2017-08-05; RFCs); E2 (S-050)
**Evidence:** https://stripe.com/blog/api-versioning: an account is "automatically pinned to the most recent version available" on its first request, and any single request can override it with the Stripe-Version header; each change lives in a version change module holding its documentation, a transformation and the API resource types it may modify. https://www.rfc-editor.org/rfc/rfc9745.txt: "Deprecation is an Item Structured Header Field; its value MUST be a Date … Deprecation: @1688169599". https://www.rfc-editor.org/rfc/rfc8594.txt: "Sunset = HTTP-date"; "Clients SHOULD treat Sunset timestamps as hints". https://exa.ai/docs/reference/deprecations.md (S-050): `POST /findSimilar` is listed as deprecated.
**Retrieved:** 2026-11-29T23:06:12Z–23:06:16Z
**Implication for the spec:** Our profiles (`compat`/`extended`) are already "serialisation filters over one internal model" (`11_B1` D3), the same mechanism as Stripe's transformation modules; dated versions are a later evolution, not C0 (D10). The `Deprecation` value differs between profiles (D10).
**Outline delta:** EXTENDS `11_B1` D14; flags CF-J1-2 (the `compat` header syntax vs RFC 9745).

### Triangulation (≥ 2 source families per load-bearing conclusion)

| Conclusion | Families |
|---|---|
| Two-level per-class limits, polling exempt | Exa E2 (S-053, S-054) · vendor engineering (Stripe blog) · cloud provider (AWS BL) |
| GCRA / token-bucket cells, central + local hybrid | vendor engineering (Stripe, Cloudflare) · OSS docs (Envoy) · cloud provider (AWS) · independent write-up (brandur) |
| Cheap rejection, criticality shedding, client throttling | Google SRE book · Stripe blog · Exa E2 (503 semantics) |
| Idempotent metering, aggregate export | billing vendor docs (Stripe) · OSS (OpenMeter docs + README) · our B3 effect model (`14_B3` D12) |
| Versioning and deprecation signalling | IETF RFCs 9745, 8594 · Stripe blog · Exa E2 (S-050) |

---

## 4. Interfaces

### 4.1 Contracts J1 produces

| Contract | Interface | Consumers | Status |
|---|---|---|---|
| CT-B1-15 | error registry + per-surface serialisers | every surface, SDKs | implemented here (D9) |
| CT-B1-16 | request identity (`x-request-id`, `requestId`), region headers | K2, support, metering | implemented here (D1) |
| CT-B1-17 | metering event | usage store, billing boundary, K4 | implemented here; **refined** (D7: deterministic `eventId`, `stage`, `lines[]`) |
| CT-B1-18 | admission headers (`x-<P>-queued`, `x-<P>-queue-ms`, `Retry-After`) | clients, SDKs | implemented here (D3, D4) |
| CT-B1-26 | team keys (`/api-keys` CRUD, rotate, revoke-previous, usage, credits) | clients (service keys) | implemented here (D2) |
| CT-B1-27 | compliance and region profile at the edge | serving, I4, C6 | edge half here; K3 owns policy content |
| CT-B1-32 | response profile header (`<P>-Profile`) | serving (serialisers) | parsed and bound here (D10) |
| **CT-J1-1** (new) | `AdmissionContext` handed to serving and I4: `{requestId, teamId, keyPublicId, class, profile, region, compliance flags, deadline, queueMs, spendLeaseId, userIdentifier?}` | H2, I4, C6 | new, internal |
| **CT-J1-2** (new) | billing-boundary export: `UsageStatementLine{id, billingAccountId, meter, windowStart, windowEnd, quantity, priceVersion, revision}` | external billing provider | new, external-facing internal |
| **CT-J1-3** (new) | billing-boundary import: `CreditEvent{id, billingAccountId, kind ∈ purchase, grant, refund, expiry, overage_toggle, amountMicros, expiresAt?}`, `EntitlementChange{id, teamId, plan, limits, effectiveAt}` | the ledger, the limiter config | new |
| CT-018 (part) | request-level demand counters (surface, class, tier, region, status, latency histogram; no query text) | C2, D3, K1 | J1 emits the request-level part; H1 owns query-level demand |
| CT-B3-01 (serialisation) | `x-<P>-release` header and `<P>-Release` pin parsing | clients, K1 | J1 serialises; H2 binds (`14_B3` D4) |

### 4.2 Contracts J1 consumes

| Contract | From | Use |
|---|---|---|
| CT-B1-19 `Idempotency-Key` | I4 job store | J1 validates the header shape and routes; I4 checks it in the create transaction (`11_B1` D8) |
| CT-B1-21 job model / budget ledger | I4 | Agent and Websets concurrency counts and job reservations (D5, D6) |
| CT-B3-07 deny set | K3 | not consumed: suppression is enforced by serving, not the gateway (only the content-policy refusal hook runs at the edge) |
| CT-B2-1 worksheet | B2 | sizing rows above |
| price book (new, K4-owned config) | K4 | `priceVersion` → unit prices for `costDollars` and aggregates |

---

## 5. Data model

All records are tenant-scoped. Ids are opaque. Money is integer **micro-dollars** (µ$) internally, rendered as Exa's dollars (`costDollars`, `credits_usd`) or cents (`budgetCents`) at the edge. Clocks follow `14_B3` D2: `t_req` (gateway ingress), ledger commit time, event `occurredAt` (the effect's clock).

| Entity | Key fields | Store and region | Notes |
|---|---|---|---|
| `Team` | `teamId`, `billingAccountId`, `plan`, `status ∈ active, blocked`, `zdr`, `compliance`, `homeRegion`, `overageEnabled`, `entitlementsVersion` | control DB, home region; replicated read-only to every region | `billingAccountId` implements Exa's "billing team" (F2) |
| `ApiKey` | `publicId` (stable), `teamId`, `name`, `lookupHash = HMAC(k_lookup, secret)`, `prevLookupHash?`, `prevExpiresAt?`, `sealedSecret` (envelope-encrypted), `rateLimit?`, `budgetCents?`, `regionPin?`, `status ∈ active, revoked, deleted`, `version` | control DB; the `lookupHash → record` index is pushed to every gateway | serving needs only `lookupHash` (D2) |
| `ServiceKey` | as `ApiKey`, `scope = team-admin` | control DB | only valid on the admin host (F3) |
| `LimitPolicy` | `(scope ∈ team, key, network, class)`, `rate`, `burst`, `maxQueueMs`, `concurrency?` | config, versioned with `entitlementsVersion` | derived from plan + overrides |
| `GcraCell` | `cellKey = (region, scope, id, class)`, `tat` (µs) | limiter shard memory, in region; not durable | losing it is safe (D3) |
| `ConcurrencyLease` | `(teamId, class, leaseId, expiresAt)` | limiter shard (sync); job store (Agent, Websets) | sync leases expire; job counts are authoritative in I4 |
| `CreditLot` | `lotId`, `billingAccountId`, `amountMicros`, `remainingMicros`, `expiresAt?`, `source ∈ purchase, grant, bonus, refund`, `drawOrder` | ledger DB, home region | soonest-expiring first (F2) |
| `SpendLease` | `leaseId`, `scope ∈ team, key`, `holder (gateway node, region)`, `grantedMicros`, `consumedMicros`, `expiresAt`, `epoch` | ledger DB | D6 |
| `Reservation` | `reservationId`, `jobId`, `amountMicros`, `state ∈ held, settled, released` | I4 budget ledger | INV-6; J1 reads totals |
| `MeteringEvent` | `eventId = H(source, requestId \| jobId, stage, seq)`, `teamId`, `keyPublicId`, `userIdentifier?`, `region`, `occurredAt`, `priceVersion`, `lines[{unit, attrs, quantity, estMicros}]`, `stage ∈ final, partial, adjustment` | regional durable log → columnar store | no request content (ZDR-safe) |
| `UsageAggregate` | `(teamId, keyPublicId, unit, priceId, region, priceVersion, hour)` → `quantity`, `amountMicros`, `eventCount`, `revision` | columnar store, region of origin; team totals replicated home | serves `/api-keys/{id}/usage` (180 days) |
| `UsageStatementLine` | CT-J1-2 | outbox to the billing provider | D8 |
| `ErrorEntry` | `tag`, `httpStatus`, `retryClass`, `billable=false`, `lifecycle`, `serialisers{core, agent, agent402, websets, admin}` | code-generated registry | D9 |
| `LifecycleEntry` | `(operation \| field \| enumValue)`, `state`, `replacement?`, `deprecatedAt?`, `sunsetAt?`, `betaToken?` | generated from the OpenAPI annotations | D10 |

---

## 6. Design

### 6.1 The request pipeline (one pass, ordered by cost and by the "refuse before metering" rule)

```
 client ──TLS──▶ ┌──────────────────────── GATEWAY (per region, stateless nodes) ─────────────────────────┐
                 │ S0 ingress: assign requestId (≥128-bit); start t_req; region header; size caps          │
                 │ S1 route match: unknown → 404; removed → 410 ENDPOINT_REMOVED (no auth needed)           │
                 │ S2 overload gate: system shed by criticality → 503 SERVICE_OVERLOADED + Retry-After     │
                 │ S3 authn: lookupHash(secret) in local key index → 401 INVALID_API_KEY                  │
                 │ S4 team state: blocked → 403 TEAM_BLOCKED; region pin ≠ region → 403 REGION_MISMATCH   │
                 │ S5 parse + validate + profile + beta tokens → 400 (named field); FEATURE_DISABLED 403   │
                 │ S6 content-policy hook (K3) → 403 PROHIBITED_CONTENT                                    │
                 │ S7 admission: network cell → team∧key class cells (GCRA) → wait ≤ maxQueueMs or 429    │
                 │    concurrency lease (sync classes) → 429 CONCURRENCY_LIMIT_REACHED (Agent: in I4)     │
                 │ S8 spend gate: debit estimate from local SpendLease → 402 *_BUDGET_EXCEEDED / NO_MORE_*│
                 │ S9 dispatch AdmissionContext (CT-J1-1) with deadline ──▶ serving (H2) / I4 / C6         │
                 │ S10 decorate: x-request-id, region, queue headers, x-<P>-release, Deprecation, costDollars│
                 │ S11 meter: emit MeteringEvent (deterministic id) to the regional log; true-up the lease │
                 └───────────────────────────────────────────────────────────────────────────────────────┘
   side tiers (in region): key-index feed · limiter shards (GCRA cells, leases) · lease broker → ledger (home)
   async: regional meter log → dedup + hourly aggregation → usage store → billing outbox (CT-J1-2)
```

**Why this order.**
- **S0 first:** every response, including a shed one, carries an id (`11_B1` D5).
- **S1 before auth:** 404/410 cost nothing and need no key; removed endpoints answer uniformly.
- **S2 before auth:** system overload must shed before *any* work, including key lookup, so the rejection is cheaper than the work (F6). Shedding is by route criticality only (batch → deep → auto → lite), which S1 already knows.
- **S4 before S5–S8:** residency is refused before metering and before any content is parsed into logs (INV-10; `11_B1` §4.13 "refuse before metering").
- **S5 before S7:** an invalid request should not consume quota. This is a deliberate choice against Exa's opaque order (UNKNOWN); it means a client sending malformed requests at a high rate is bounded only by the network cell and the overload gate, which is acceptable because S5 is CPU-cheap.
- **S7 before S8:** a request that will be rate-limited should not touch spend.
- **S11 after the effect:** metering records what was delivered (`11_B1` D6 rule (vi) for streams).

### 6.2 What runs where

| Concern | Hot-path state | Authority | Propagation |
|---|---|---|---|
| Keys | local in-memory index `lookupHash → ApiKey` (~0.5 GB at 10⁶ keys) | control DB, home region | change feed pushed to every gateway; full snapshot on boot; staleness alarm at 10 s |
| Limits | limiter shard RPC (in region), or a local lease for hot cells | limiter shards (soft state) | config by `entitlementsVersion` |
| Spend | local `SpendLease` per (team, node) | ledger DB, home region | lease broker per region |
| Jobs' concurrency and budgets | none at the gateway | I4 job store | gateway forwards; I4 answers 429/402 in the create transaction |
| Metering | local append to the regional log client | aggregation + ledger | at-least-once |

---

## 7. Decisions

### D1 — Gateway stage order, latency budget and per-dependency degraded modes

**Decision:** The pipeline in §6.1, with a hard budget: S0–S8 complete in ≤ 5 ms p50 / 15 ms p99 for `lite` and ≤ 10 ms p50 for other classes (`bud_lite_admit`, `bud_auto_admit`), achieved by (a) authentication from a local key index (no RPC), (b) at most one in-region limiter RPC (zero for leased hot cells), (c) spend from a local lease (no RPC), and (d) no call to any home-region service on the request path. Each dependency has a declared failure mode:

| Dependency down | Behaviour | Bound |
|---|---|---|
| key-index feed | keep serving from the last snapshot; refuse keys created after it (401 with `x-<P>-retry-hint: key-propagation`); alarm | new and revoked keys lag by the outage; revocation additionally checked against a small *revocation fast-path* list pushed separately (D2) |
| limiter shard | **fail open to local limits**: each node enforces `rate / N_nodes_region` locally (AWS's "divide by servers", F5) with a 2× burst allowance | over-admission ≤ 2× the limit for the outage; never unlimited |
| lease broker / ledger | keep spending the current lease until it expires; renewals refused → 402 only if the cached balance is ≤ 0, else **grace** up to one extra lease per node | overshoot ≤ 2 leases per node (D6) |
| meter log | spool to local disk (bounded, ≥ 1 h at peak per node), then **shed billable traffic with 503** if the spool fills | no unmetered billable work (INV-6) |
| content-policy hook | fail **closed** for the categories K3 marks mandatory; fail open otherwise | K3's policy |

**Options considered:** (a) a single remote policy call (auth + limit + spend in one RPC to a central service); (b) everything local with periodic reconciliation; (c) the hybrid above.
**Why not the others:** (a) puts a cross-service RTT and a single point of failure on every request and cannot meet 5 ms p99 at the tail once the central service queues. (b) cannot hold a 10 QPS team limit with 10–20 gateway nodes per region (each would get 0.5–1 QPS, so bursts are refused wrongly — AWS's uniformity caveat, F5).
**Invariant:** INV-10 (refused before metering); INV-6 (no unmetered billable work: the meter log failing closes billable admission, not the other way round); NFR-6 (fairness).
**Failure mode:** a limiter-shard outage plus a client burst: each node admits up to 2× its share. *Mitigation:* the overload gate (S2) still protects serving; the limiter is dark-launched and has a kill switch (Stripe, F5).
**Evidence class:** E5 over E4 (F5, F6) and the B2 budget rows.
**Outline delta:** EXTENDS `11_B1` D5, D7 (pipeline and degraded modes are new).

### D2 — Key format, storage and verification

**Decision:**
- **Format:** `<P>_<env>_<publicIdShort>_<secret>`, where `secret` is ≥ 128 random bits (base62) and the prefix makes leaked keys scannable. Exa-format keys are not imported (no migration requirement).
- **Verification:** `lookupHash = HMAC-SHA-256(k_lookup, secret)`; the gateway's local index maps `lookupHash → ApiKey`. A fast hash is correct here because the secret is high-entropy (a slow password hash protects low-entropy secrets and would cost milliseconds per request). `k_lookup` lives in the region's KMS and is rotated by dual-indexing.
- **Read-back (compat):** Exa returns the secret from Get API key (`id`) and in usage (`api_key_id`) (F3). We store `sealedSecret` envelope-encrypted with a team-scoped data key; **only the admin host** can unseal it, authenticated by a service key, with an audit record per unseal. The serving fleet never holds plaintext secrets or the unseal permission. In `extended`, the read-back fields are omitted and `<P>-Profile: extended` documents that.
- **Rotation:** exact (F3, `11_B1` F11): one previous secret with `prevExpiresAt`; `409 previous_secret_active` unless `force`; `gracePeriodSeconds ≤ 7,776,000` (90 days); `0` revokes immediately.
- **Revocation fast path:** delete, revoke-previous and `TEAM_BLOCKED` publish to a small, separately replicated *deny list of lookup hashes* that every gateway polls every ≤ 2 s and checks after the index lookup. Target: refused in every region ≤ 10 s p99 (NFR-5).
- **Bearer and `x-api-key`** are equivalent (exact). A request carrying both with different values is `401` (extended; Exa is silent).

**Options considered:** (a) hash-only storage (show the secret once, as most modern key systems do); (b) plaintext or reversibly encrypted secrets readable everywhere; (c) a keyed-hash hot path plus sealed secrets on the admin plane.
**Why not the others:** (a) breaks two documented `compat` behaviours (Exa's recovery recipe "read the current secret back from the `id` field") — a fidelity loss in a C0 surface. (b) makes any serving-fleet compromise a full key leak.
**Invariant:** the serving plane can verify but never disclose a secret; one key has one stable `publicId` across rotations (`11_B1` §4.13).
**Failure mode:** a key leaked through the read-back fields of a usage response (a third party with a service key reads secrets). *Mitigation:* service keys are team-scoped and admin-host-only; unseals are audited and rate-limited (`team-admin` class, 5 QPS); `extended` removes the fields. Flagged as CF-J1-1 and Q-candidate 1 (should `compat` deliberately deviate here?).
**Evidence class:** E2 (F3) + E5.
**Outline delta:** EXTENDS CT-B1-26; raises CF-J1-1.

### D3 — Rate limiting: two-level GCRA cells per class on a sharded in-region limiter, with leased local quota for hot cells

**Decision:**
- **Cells.** For each request, check in order: the **network cell** (source /24 or /48, abuse ceiling, PROPOSED 10× the team's search QPS, `11_B1` D7), then for the endpoint **class** the **key cell** (if the key has `rateLimit`) and the **team cell**, both of which must admit (key ∧ team). Classes and costs follow F1 and `11_B1` D7: `search` (lite/auto/legacy, `/answer`, `/chat/completions` share it); `search-deep`; `contents`; `agent-start` (costs 2 search tokens, F1); `websets`; `jobs-control`; `team-admin`. Polling GETs consume no tokens and are bounded only by the abuse ceiling.
- **Algorithm: GCRA.** One `tat` per cell; emission interval `T = 1/rate`; burst tolerance `τ = (burst − 1) × T` with `burst = max(1 s of rate, 5)` (PROPOSED). Admit at `now` iff `tat − τ ≤ now`; then `tat = max(tat, now) + cost × T`. One compare-and-set per cell; no timer, no refill job.
- **Topology.** Cells are consistent-hashed across a limiter tier **in each region** (≥ 3 shards, replicated soft state). A team's limit is global but enforced per region by **quota split**: the team's rate is divided across the regions it used in the last 10 minutes in proportion to their recent share, re-balanced every 10 s by the lease broker; a region with no recent traffic holds a floor of 10% (PROPOSED). Region-pinned keys (C2) live entirely in one region, so the split is degenerate for them.
- **Hot cells.** When a cell exceeds 200 decisions/s (PROPOSED; a single team at its 500 QPS cap, F1/`11_B1` F11), the shard grants **token leases** to gateway nodes (Envoy's quota-based mode, AWS's "gradually rely more on local admission", F5): each node receives `⌈rate × 100 ms⌉` tokens valid for 100 ms and admits locally. Error ≤ one lease per node per window.
- **Headers.** Exact: `429 RATE_LIMIT_EXCEEDED` with integer `Retry-After ≥ 1`; `x-<P>-queued`, `x-<P>-queue-ms` on every response. Extended (beta): `RateLimit-Policy` and `RateLimit` per draft-12 (F7), only in `extended`.

**Numbers:** ≤ 3 decisions per request → ≤ 30,000/s at peak across regions before leasing, of which the primary region carries 85% (`region_share_primary`). At ~1 µs of CPU per GCRA update the limiter is RPC-bound, not CPU-bound; three small shards per region suffice, and the binding constraint is the ≤ 1 in-region RTT inside the 5 ms lite budget.

**Options considered:** (a) fixed-window counters; (b) the sliding-window approximation (Cloudflare, F5); (c) classic token bucket (two fields: tokens, last refill); (d) GCRA; (e) concurrency-only limits; and for topology (i) central store, (ii) divide-by-N local, (iii) periodic rate sharing, (iv) central + hot-cell leases.
**Why not the others:** (a) admits 2× the limit across a window boundary. (b) is accurate (0.003% error) but it is a *rate estimate*, so it cannot return an exact "admit at t" for queue-before-reject (D4). (c) is equivalent to GCRA in policy but needs two fields and a refill computation per check; GCRA's single timestamp makes the CAS smaller and the wait time explicit. (e) is complementary, not a replacement (D5). (i) alone creates hot shards for large tenants; (ii) alone fails small limits (D1); (iii) is accurate only after the sharing interval, so a burst at a fresh node over-admits.
**Invariant:** NFR-6: a tenant's excess is refused at its own cells and never reaches shared capacity; the limit is never exceeded by more than the declared error (one lease per node per 100 ms; 2× during a limiter outage).
**Failure mode:** a team bursting from a new region at the 10% floor gets spurious 429s for ≤ 10 s until rebalancing. *Mitigation:* the queue absorbs ≤ `maxQueueMs`; the split rebalances early on a 429 rate > 1%.
**Evidence class:** E4 (F5, F7) + E2 (F1) + E5.
**Outline delta:** EXTENDS `11_B1` D7 (mechanism); refines CT-B1-18.

### D4 — Queue before reject as a computed GCRA delay

**Decision:** If a cell would admit at `t_admit = tat − τ > now` and `t_admit − now ≤ maxQueueMs`, the limiter **reserves the slot** (advances `tat` as if admitted at `t_admit`) and returns the delay; the gateway holds the request (an idle timer on the connection, no worker) and dispatches at `t_admit`. Otherwise `429` with `Retry-After = ⌈t_admit − now⌉` seconds. `maxQueueMs` = min(1,000 ms, 25% of the tier deadline) — lite 250 ms, auto 1,000 ms, deep-lite 1,000 ms (`11_B1` D7 PROPOSED; `slo_lite_deadline` 1 s). Reserved slots make the wait **FIFO per cell** (arrival order = `tat` order). The deadline the request carries into serving is reduced by the time queued.
**SLO accounting:** queue time is self-inflicted by the tenant, so K2's latency SLO population is measured from **dispatch** (S9) for the SLO and from ingress for the disclosed total; both are emitted (INV-7: each metric names its start event). `searchTime` stays server compute, exact.
**Options considered:** (a) a real per-tenant FIFO of parked requests polled when tokens free; (b) reject immediately; (c) computed delay.
**Why not the others:** (a) needs a wake-up mechanism per tenant and adds memory and a scheduling hop; (b) converts sub-second bursts into client retries (`11_B1` D7).
**Invariant:** a queued request either dispatches by `t_admit` with its remaining deadline, or is refused before work; queueing never extends a tier deadline.
**Failure mode:** a client disconnects while queued: its reserved slot is wasted (slight under-admission, ≤ `maxQueueMs` × rate). Accepted.
**Numbers:** 10% of peak requests queued × 1 s × 4 KB = 4.10 MB (`queue_bytes_peak`): negligible.
**Evidence class:** E5 over E4 (GCRA, F5).
**Outline delta:** EXTENDS `11_B1` D7 (queue semantics are now exact).

### D5 — Concurrency limits live where the resource lives

**Decision:**
- **Agent active runs (50/team, F1) and Websets `maxConcurrent`/`maxQueued`** are counted by I4 in the job store and checked **inside the create transaction** (with `Idempotency-Key`, `11_B1` D8); the gateway does not count them. Over the limit: `429 CONCURRENCY_LIMIT_REACHED` in the Agent envelope (exact).
- **Synchronous in-flight limits** (an extension; Exa documents none): a per-team in-flight cap per class (PROPOSED: `search-deep` 2× its QPS × its p50 seconds, e.g. 25 QPS × 10 s × 2 = 500 for deep at Growth) as a lease in the limiter with a TTL = the tier deadline + 5 s, released at response. This is Stripe's concurrent-requests limiter (F5), protecting expensive classes from a tenant's slow-request pile-up.
**Options considered:** (a) gateway counters for everything; (b) counts in the resource owner; (c) no sync in-flight limit.
**Why not the others:** (a) a gateway counter for job concurrency drifts from the job store (a run finishing in I4 must decrement the gateway; a lost decrement leaks a slot forever). (c) leaves deep, which costs 5–15 executions per request (`13_B2` §3), unprotected against a tenant holding hundreds of open deep requests.
**Invariant:** a concurrency count is maintained by the system that owns the resource's lifecycle; leases always expire.
**Failure mode:** a gateway node crashes holding sync leases: they expire at TTL, a ≤ 1-minute under-admission for that tenant. Accepted.
**Evidence class:** E2 (F1) + E4 (F5) + E5.
**Outline delta:** CONFIRMS `11_B1` D7; refines the J1/I4 split stated in `11_B1` D12 ("J1: concurrency").

### D6 — Spend control: a credit ledger, job reservations, and bounded gateway spend leases

**Decision:**
- **Ledger** (home region, serialisable per billing account): `CreditLot`s drawn soonest-expiring first (F2); a key's `budgetCents` and the team's budget are *limits* over **committed + reserved + leased** spend in the current billing period.
- **Synchronous requests** cannot reserve per request inside 5 ms from the home region. Instead the regional **lease broker** grants each gateway node a `SpendLease` per active (team, key-with-budget) of `L = max(1 s × the cell's max spend rate, $0.05)` (PROPOSED), valid 30 s. S8 debits the request's *estimate* (price book × requested units, e.g. `numResults` pages) from the local lease; S11 trues up to the actual metered amount. When the lease runs low the node renews asynchronously; when the broker refuses (balance, key budget or team budget exhausted) the node returns `402 NO_MORE_CREDITS`, `API_KEY_BUDGET_EXCEEDED` or `TEAM_BUDGET_EXCEEDED` (exact tags).
- **Durable jobs** reserve their budget in I4's ledger at admission and settle per step (INV-6; `14_B3` D12). The I4 reservation draws from the same credit ledger, so jobs and synchronous traffic share one balance.
- **Overage:** if `overageEnabled` (F2), a zero balance does not refuse; it accrues a negative balance reported at the boundary.
- **Bound:** worst-case overspend for one team ≤ Σ outstanding leases ≈ (gateway nodes serving the team) × L ≈ 6 × 1 s = **≈ 6 s of the team's maximum spend rate** at the design point, versus Exa's documented ≤ 5-minute balance lag (F2). The `GET /credits` balance is ≤ 60 s stale (extended); `metadata.generated_at` is exact.
**Options considered:** (a) a synchronous ledger debit per request; (b) post-hoc enforcement from the aggregated usage stream (check every minute; refuse afterwards), which is what a 5-minute lag suggests Exa does (INFERRED, not disclosed); (c) leases.
**Why not the others:** (a) puts a home-region, serialisable write (cross-region RTT for the EU) on every request: incompatible with the 5 ms budget and with ≈ 4,000 writes/s concentrated on a few large accounts. (b) bounds overshoot only by the aggregation lag × spend rate (at 50 QPS × 5 min = 15,000 requests of overshoot for one team).
**Invariant (INV-6 refined at the edge):** every billable unit is either covered by a lease or reservation **before** dispatch, or refused; overshoot is bounded by outstanding leases, which are visible in the ledger.
**Failure mode:** the broker is partitioned from the ledger: nodes run to lease expiry, then get one grace lease (D1), then refuse new paid work with 402 only when the cached balance is ≤ 0, otherwise `503` (a dependency failure must not be reported as the customer's lack of credit). *Drill:* FM-5.
**Evidence class:** E2 (F2) + E5; the lease pattern mirrors Envoy's quota mode (E4, F5) applied to money.
**Outline delta:** EXTENDS `11_B1` D6 §5 and INV-6 (bounded overshoot, leases).

### D7 — Metering pipeline: deterministic event ids, a regional log, idempotent hourly aggregation

**Decision:**
- **Where events are produced:** the gateway for synchronous requests (S11, one event per request, `lines[]` per unit: `search.request{type}`, `contents.page{contentType}`, `summary.page`, `answer.request{model}`, …, from `11_B1` D6 §2); I4 for job steps (`agent.compute_unit`, `websets.search`, contact units, …). Each unit line carries `estMicros` at `priceVersion`.
- **Event id:** `eventId = H(source, requestId | jobId, stage, seq)`, deterministic, so a re-emission after a crash or retry dedupes. `stage ∈ final | partial | adjustment` implements `11_B1` D6 rule (vi): an SSE stream that delivered `results` but not `done` emits a `partial` event for the search; a later `final` for the same request never co-exists with `partial` (the aggregator keeps the highest stage per request).
- **Non-billable paths** emit nothing: every non-2xx (registry `billable=false`, D9); failed URLs inside a `/contents` 200 are excluded from `contents.page` (exact); a shed request performed no work.
- **Transport:** a replicated regional log (at-least-once, partitioned by `teamId`); the node spools to local disk when the log is unavailable (D1).
- **Aggregation:** a stream job deduplicates on `eventId` over a 48 h window (a keyed state store of ≈ 4,250/s × 172,800 s × 24 B ≈ 17.6 GB per region set), then upserts `UsageAggregate` rows per (team, key, unit, priceId, region, priceVersion, hour) with a monotone `revision`. Late events (≤ 48 h) update their hour's row and bump its revision; events older than the dedup window are **quarantined** for reconciliation, never auto-applied (they could be duplicates).
- **Reconciliation:** hourly, every terminal job's settled reservation (I4) must equal its metered sum; daily, the sum of hourly aggregates equals the sum of raw events per team; differences produce `adjustment` events, never silent edits.
- **Residency:** raw events stay in their region; only per-team hourly aggregates (numbers, ids, no content) replicate to the home region for the ledger and the boundary. Under ZDR, `userIdentifier` and units are retained (exact, `11_B1` §4.13); attribution headers (`x-<P>-integration`, …) are retained only as enumerated values, never raw strings.
- **Retention:** raw events 190 days (≥ the 180-day usage lookback, F3; ≈ 28 TB uncompressed at the design point, columnar-compressed far less); aggregates 25 months.
**Options considered:** (a) the meter is a counter in the ledger, incremented synchronously; (b) per-request events pushed straight to the billing provider; (c) log + idempotent aggregation.
**Why not the others:** (a) is D6's rejected option (a). (b) fails the provider's ingestion limit (≈ 4,250/s vs 1,000/s) and cardinality limits (F8), and couples our availability to theirs.
**Invariant:** INV-16 (exactly-once effects): each billable effect has one `eventId` and contributes once to each aggregate; INV-6: non-2xx never billed; INV-10: raw usage stays in region.
**Failure mode:** a bug changes `eventId` derivation between gateway versions during a rolling deploy, so a retried emission dedupes as two events. *Mitigation:* the id derivation is versioned and covered by a cross-version replay test; the daily raw-vs-aggregate reconciliation catches a step change.
**Evidence class:** E4 (F8) + E5 over `14_B3` D12.
**Outline delta:** REFINES CT-B1-17 (deterministic id, `stage`, `lines[]`); EXTENDS `14_B3` D12's effect-key table with the metering key.

### D8 — The billing integration boundary

**Decision:** The boundary is three message types and nothing else:
1. **Out: `UsageStatementLine`** (CT-J1-2): per billing account × meter × hour, `id = H(billingAccountId, meter, windowStart, revision)`, quantity and `priceVersion`. Sent through an outbox, at-least-once, the provider deduplicating on `id` (F8). A revision > 1 is sent as a **delta line** (`adjustment`) rather than a replacement, because providers aggregate sums. Every line is sent within 24 h of its window and corrections within 30 days, inside a 35-day provider window (F8).
2. **In: `CreditEvent`** (CT-J1-3): purchases, grants (the monthly Starter-style grant that resets and does not accumulate, F2), bonuses, refunds, expiries, overage toggles. Idempotent on `id`; applied to `CreditLot`s.
3. **In: `EntitlementChange`**: plan changes and purchase-triggered entitlements (Exa's "50 QPS for 90 days after $1,000 in 30 days", F1) become a new `entitlementsVersion` of the team's `LimitPolicy`, effective at `effectiveAt`, pushed to the limiter within 60 s.

Invoices, tax, dunning, payment methods, auto-recharge execution and receipts are **outside**: the provider owns them; our only coupling is that an auto-recharge purchase arrives as a `CreditEvent`. Exa's processor is disclosed (Stripe, F2); ours is unnamed (Q-7).
**Options considered:** (a) build invoicing; (b) push raw events; (c) aggregates + credit/entitlement events.
**Why not the others:** (a) is a non-goal (meta-plan §3.7). (b) fails F8's limits and leaks our internal unit cardinality into the provider.
**Invariant:** the boundary is idempotent in both directions; the ledger is our source of truth for admission, the provider for money collected; the two reconcile daily per billing account.
**Failure mode:** the provider is down for a day: the outbox backs up (≈ 67 lines/s × 86,400 ≈ 5.8×10⁶ lines, trivially stored) and drains on recovery; admission is unaffected because it reads our ledger. A credit purchase is delayed until the provider recovers, so a team at zero stays refused (or in overage): the same behaviour as Exa's prepaid model.
**Evidence class:** E2 (F1, F2) + E4 (F8) + E5.
**Outline delta:** EXTENDS `11_B1` §4.13 ("the metering event stream is the whole interface") to a two-way boundary: usage out, credits and entitlements in.

### D9 — The error registry as data, with gateway-owned errors fixed

**Decision:** The registry (`11_B1` D4) is a generated artifact: one table, from which the per-route OpenAPI status lists, the serialisers and the SDK retry classes are generated; a CI lint fails a route whose handlers can return a status its OpenAPI omits (closing Exa's 504 gap, `11_B1` F2). The gateway owns these entries:

| Stage | Status · tag | Envelope | Billed | Retry class |
|---|---|---|---|---|
| S1 | 404 (none) · 410 `ENDPOINT_REMOVED` | core | no | do not retry |
| S2 | 503 `SERVICE_OVERLOADED` + `Retry-After` | core / Agent `SERVER_ERROR` | no | backoff + jitter |
| S3 | 401 `INVALID_API_KEY` (also for a missing key: F4 delta from Exa's 402 `X402_PAYMENT_REQUIRED`) | core / Agent `AUTHENTICATION_ERROR` | no | do not retry |
| S4 | 403 `TEAM_BLOCKED`, 403 `REGION_MISMATCH` | core | no | do not retry |
| S5 | 400 `INVALID_REQUEST_BODY` / `INVALID_REQUEST` (beta token) / 403 `FEATURE_DISABLED` | core / Agent `INVALID_REQUEST` | no | fix the request |
| S6 | 403 `PROHIBITED_CONTENT` | core | no | **never** retry |
| S7 | 429 `RATE_LIMIT_EXCEEDED` + `Retry-After`; 429 `CONCURRENCY_LIMIT_REACHED` (from I4) | core / Agent `RATE_LIMIT_ERROR` | no | after `Retry-After` |
| S8 | 402 `NO_MORE_CREDITS`, `API_KEY_BUDGET_EXCEEDED`, `TEAM_BUDGET_EXCEEDED` | core / Agent 402 shape | no | after a balance change |
| S9 | 504 `DEADLINE_EXCEEDED` (gateway-enforced backstop at deadline + 1 s) | core | no | reads: retry or reduce scope |

`X402_*` and `MPP_*` tags are registered as `omitted` (NG). `extended` adds `retryable` and `path` to the core envelope (`11_B1` §5.5). Problem-details JSON (RFC 9457, F7) is **not** offered, even in `extended`, because it would replace the `error` string with a different body shape.
**Options considered / Why not:** as `11_B1` D4; plus (d) RFC 9457 bodies, rejected above.
**Invariant:** every gateway-generated response carries `x-request-id` and exactly one registry tag; none is billed (INV-6, INV-8).
**Failure mode:** a stage emits an unregistered tag. *Mitigation:* tags are enum constants generated from the registry; the build fails on a literal.
**Evidence class:** E2 (F4; `11_B1` F1, F2) + E4 (F7).
**Outline delta:** CONFIRMS `11_B1` D4; records the missing-key delta (CF-J1-3).

### D10 — API versioning: Exa-exact paths, profiles as transformations, dated beta tokens, RFC deprecation signalling in `extended`

**Decision:**
- **Paths** stay Exa-exact: core unversioned; Websets `/v0/`; the admin API on its own host (F3). No `/v1` prefix (`11_B1` D14).
- **Profiles** (`<P>-Profile: compat | extended`, `11_B1` D3) are implemented as Stripe-style transformation modules (F9): one internal response model; each profile is an ordered list of transformations; a new additive field is a transformation that `compat` omits. INV-18 is tested per profile.
- **Beta tokens** (`<P>-Beta`, alias `Exa-Beta`) are dated and checked at S5 (exact).
- **Deprecation signalling:** `compat` sends the boolean form `Deprecation: true`, a design choice under Q-44(e) (Q-51; ADR-081); `extended` sends the RFC 9745 form `Deprecation: @<epoch>` plus `Link: <doc>; rel="deprecation"`, and `Sunset: <HTTP-date>` (RFC 8594) once a removal date exists; removal requires ≥ 90 days' notice (`11_B1` D14).
- **Dated version pinning** (Stripe's model: pin an account at first request, override per request) is **deliberately not** built at C0; it becomes an option only if we ever need a *breaking* change inside `compat`, which INV-18 forbids. Recorded as an evolution step.
**Options considered:** (a) path versions (`/v1`, `/v2`); (b) dated account-pinned versions; (c) profiles + lifecycle + beta tokens.
**Why not the others:** (a) diverges from Exa's paths (fidelity) and duplicates routing for no current need. (b) is the right tool for planned breaking changes, which our charter (mirror Exa; additive in `extended`) does not have.
**Invariant:** INV-18 (wire compatibility in `compat`); INV-8 (deprecated inputs honoured or loudly ignored).
**Failure mode:** a strict client parses `Deprecation` as RFC 9745 and fails on `true`. *Mitigation:* that client opts into `extended`; `compat` keeps the boolean form by design. Flagged as CF-J1-2.
**Evidence class:** E4 (F9) + E2 (S-050).
**Outline delta:** EXTENDS `11_B1` D14.

### D11 — Request-level demand and observability emission (CT-018 part, K2)

**Decision:** Per request the gateway emits a ZDR-safe record `{surface, class, tier, region, status, tag, queued, queueMs, dispatchMs, totalMs, profile, sdk/integration enum}` into mergeable histograms per minute (INV-7), and **no** query text, URL or user content. Query-level demand (normalised query hashes, classes) is H1's half of CT-018. Keys appear only as `keyPublicId` in metering, never in demand aggregates.
**Options considered:** (a) log full requests for analytics with a ZDR exception; (b) counters only.
**Why not the others:** (a) violates ZDR (`11_B1` §4.13) and makes the demand feed a privacy liability.
**Invariant:** ZDR: no request content leaves the request's lifetime through the gateway's telemetry.
**Failure mode:** an attribution header carries free text (a customer puts PII in `x-<P>-integration`). *Mitigation:* attribution values are matched against an enumerated allow-list; others become `other`.
**Evidence class:** E5 over `11_B1` D5, §4.13.
**Outline delta:** CONFIRMS Y2 §4.1 (demand aggregates, no raw queries).

---

## 8. Trade-offs and alternatives (by mechanism)

| Concern | Option | Mechanism | Pro | Con | Verdict |
|---|---|---|---|---|---|
| Limiter algorithm | fixed window | counter per window | trivial | 2× burst at window edges | no |
| | sliding-window approximation (Cloudflare, F5) | weighted previous + current counter | 0.003% error; works on GET/SET/INCR stores | estimates a rate; no exact admit time | acceptable fallback |
| | token bucket (Stripe, AWS, Envoy local, F5) | tokens + refill timestamp | universal, burst-friendly | two fields per CAS | equivalent policy |
| | **GCRA** (brandur, F5) | one TAT per cell | one field; exact wait time for D4 | less familiar | **chosen** |
| Limiter topology | central store per request (Envoy RLS, Redis-style, F5) | RPC per decision | exact | RTT on path; hot shards | base mode |
| | divide-by-N local (AWS, F5) | local buckets at rate/N | no RPC | breaks small limits and skewed traffic | outage fallback (D1) |
| | **central + hot-cell leases** (Envoy quota mode, AWS hot-key note, F5) | leased tokens per node | RPC only for cold cells; bounded error | lease bookkeeping | **chosen** |
| Spend | per-request ledger debit | serialisable write | exact | home-region RTT; hot rows | no |
| | post-hoc from usage stream (Exa's 5-min lag suggests this; INFERRED) | periodic check | cheap | overshoot = lag × rate | no |
| | **leases + job reservations** | escrow | bounded, explicit overshoot | lease broker | **chosen** |
| Meter transport | synchronous DB insert | per-request write | simple | couples request path to DB | no |
| | **regional log + idempotent aggregation** (OpenMeter's shape, F8) | at-least-once + dedup on id | scalable, replayable | dedup state, reconciliation | **chosen** |
| Billing export | per-request events | provider ingestion | provider-side detail | 4× over a 1,000/s limit; cardinality caps (F8) | no |
| | **per-team hourly aggregates with delta revisions** | outbox | fits limits; idempotent | detail lives in our store | **chosen** |
| Error bodies | **Exa envelopes per surface** | registry + serialisers | compat-exact | four shapes | **chosen** (`11_B1` D4) |
| | RFC 9457 problem details (F7) | one standard shape | standard | breaks compat | no |
| Versioning | path versions | `/v1/…` | familiar | diverges from Exa | no |
| | dated pinned versions (Stripe, F9) | per-account version + transformations | safe breaking changes | machinery we do not need yet | evolution |
| | **profiles + lifecycle + beta tokens** | transformations over one model | compat-exact + additive extensions | no path for breaking changes | **chosen** |
| Key storage | hash-only | show once | best hygiene | breaks Exa read-back (F3) | no (C0) |
| | **keyed-hash hot path + sealed secrets on the admin plane** | HMAC index + envelope encryption | compat + serving fleet never holds secrets | KMS dependency on the admin path | **chosen** |

**Exa's disclosed approach (label per Q-14).** DOCUMENTED (E2, 2026-11-29): the limits, classes, 2× Agent start cost, polling exemption, 402/429/503 semantics, the ≤ 5-minute balance lag, rotation semantics and the secret read-back (F1–F4). UNKNOWN: Exa's limiter algorithm and topology, its spend-enforcement mechanism (the 5-minute lag is consistent with post-hoc enforcement, but that is an inference), its metering pipeline, and whether it validates before or after admission. Exa's payment processor is DOCUMENTED as Stripe (S-053).

---

## 9. Invariants upheld

| INV | How J1 upholds it |
|---|---|
| INV-4 removal dominates | not enforced at the gateway (serving owns it), but the gateway's result-cache key and telemetry never bypass serving's deny filter; the content-policy hook is a separate, earlier refusal |
| INV-5 attribution | `requestId` at ingress links logs, metering events, traces and support; `eventId` links usage to the request (D5 of `11_B1`, D7 here) |
| INV-6 budget ownership | every billable unit is covered by a lease (sync) or reservation (jobs) before dispatch; non-2xx unbilled; overshoot bounded (D6) |
| INV-7 named clocks | latency metrics name start events (ingress vs dispatch, D4); `occurredAt` is the effect clock; `generated_at` on balances |
| INV-8 fail loud | every refusal has a registry tag; a dependency failure is never reported as the customer's fault (503, not 402, in D6's failure mode) |
| INV-10 region confinement | S4 refuses a region-pinned key before parsing or metering; raw usage events stay in region (D7) |
| INV-14 stable continuation | the token is serialised by J1 but never authorises: every request re-authenticates by key |
| INV-16 exactly-once effects | deterministic `eventId`, idempotent aggregation, idempotent boundary messages (D7, D8) |
| INV-18 wire compatibility | profiles as transformations; registry-generated envelopes; per-profile validation (D9, D10) |

**Proposed new invariant (INV-J1-a, for the fold):** *Bounded spend.* For every billing account, `spent − (balance + overage allowance + Σ limits)` never exceeds the sum of outstanding spend leases, and every lease is recorded in the ledger before its holder admits against it.

---

## 10. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FM-1 | a limiter shard dies at peak | shard health; local-fallback admission counter | nodes enforce rate/N with 2× burst; shard restarts with empty cells (safe: empty = admit) | NFR-6 bounded at 2× |
| FM-2 | a hot tenant (500 QPS) from one region hits one shard | per-cell decision rate > 200/s | the shard switches the cell to 100 ms token leases | NFR-6 |
| FM-3 | a 503 storm: all clients retry at once | 503 rate; retry-ratio metric | `Retry-After` on 503; SDK full-jitter backoff + adaptive throttling (F6); the overload gate sheds before auth | shed request did no work |
| FM-4 | the key-index feed stalls 10 min | index staleness alarm (> 10 s) | serve from snapshot; revocation fast-path list still flows; new keys get 401 with a propagation hint | revocation ≤ 10 s via the fast path |
| FM-5 | ledger partitioned from a region | lease-renewal failures | run to lease expiry + one grace lease; then 503 for paid work unless cached balance ≤ 0 (402) | INV-6, INV-8 |
| FM-6 | meter log unavailable | spool fill level | spool ≥ 1 h; on full, shed billable classes with 503 | INV-6 (no unmetered work) |
| FM-7 | duplicate event emission after a gateway crash mid-response | dedup hit rate | dedup on deterministic `eventId` | INV-16 |
| FM-8 | late events beyond the 48 h dedup window | quarantine count | reconcile by hand or rule; emit `adjustment` | INV-16 |
| FM-9 | billing provider down 24 h | outbox depth | drain on recovery; corrections within 30 days | boundary idempotency |
| FM-10 | a leaked key | secret-scanner alert on the key prefix; anomaly in key usage | revoke → fast-path deny list ≤ 10 s; rotate with `gracePeriodSeconds: 0` | NFR-5 |
| FM-11 | a rolling deploy changes `eventId` derivation | daily raw-vs-aggregate reconciliation step change | roll back; replay with the versioned derivation | INV-16 |
| FM-12 | an EU-pinned key is presented in the US region | `REGION_MISMATCH` counter | refused before parse/meter | INV-10 |

---

## 11. Evolution (v0 → design point)

| Stage | Gateway | Limits | Spend | Metering | Boundary |
|---|---|---|---|---|---|
| **v0** (X4 S0; 5 req/s, one host) | one process in front of serving | in-process GCRA cells (exact: one node) | synchronous ledger debit (one DB, trivially fast) | events appended to a local table; hourly SQL rollup | none: credits set by an admin call |
| **C0 build** (one region) | stateless gateway nodes ×3 | limiter shards ×3; leases off | leases on (one region) | regional log + stream aggregation | usage export + credit import |
| **C1** | + ZDR profile, MCP/SDK attribution | + network cells, sync in-flight limits | — | ZDR-safe attribution enums | entitlement changes |
| **C2** (EU read region) | + region pins, region egress | + per-region quota split | + per-region lease brokers | raw events stay in region | — |
| **Design point** (4,000/10,000 req/s, 2 regions) | ≈ 6 busy nodes, ≥ 3 per region | hot-cell leases | ≈ 6 s overshoot bound | ≈ 4,250 events/s, 190-day raw | ≈ 67 lines/s |
| **10×** | gateway scales linearly; nothing structural | more shards; more cells leased | lease size unchanged (per node) | log partitions ×10 | per-team aggregates still ≪ provider limits |

What deliberately does not change: the wire contract, the stage order, the leases-not-debits rule, and the aggregate-not-event export.

---

## 12. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-053, S-054, team-management spec; read 2026-11-29): team-wide QPS per endpoint class, per-key lower limits that count toward the team, Agent starts cost two, polling exempt, 50 active Agent runs, 429/402/503 semantics, balance lag ≤ 5 min, one previous secret during rotation.
> - **UNKNOWN**: limiter algorithm and topology, spend enforcement, metering pipeline, admission-before-validation order.

---

## Open questions

1. **CF-J1-1 / Q-candidate: secret read-back in `compat`.** Exa's Get-key `id` and usage `api_key_id` return the secret (F3). D2 keeps them on the admin plane with sealed storage. Should `compat` instead deliberately deviate (return a non-secret UUID, documented as a compatible delta) for security? *Hedge:* the spec ships D2; the deviation is a one-line serialiser change.
2. **Validation before admission (§6.1).** Exa's order is unknown. If K1 or a probe shows Exa charges quota for invalid requests, the S5/S7 order flips with no other change.
3. **Spend-lease size and grace (D6)** are PROPOSED. K4 must confirm the overshoot bound in dollars for the largest plausible tenant once prices are set.
4. **Quota split across regions (D3)**: the 10% floor and 10 s rebalance are PROPOSED; K2 measures spurious-429 rates after region failover.
5. **Synchronous `Idempotency-Key` (C2, `11_B1` D8)** is affordable (≈ 34 GB); whether to ship it changes billing semantics (a duplicate becomes free) and stays an operator call.
6. **Missing key → 401 vs Exa's 402 `X402_PAYMENT_REQUIRED`** (F4; CF-J1-3): a documented `compatible` delta because keyless payment is NG. Confirm at the next fidelity review.
7. **`Deprecation` header form (CF-J1-2)**: compat `true`, extended RFC 9745. Re-check if Exa adopts the RFC form (delta round, RK-002).
8. **Webhook retry numbers (OQ-B1-02)** were listed for I4 and J1; J1 does not own webhook delivery (I4 does); J1 only rate-limits webhook CRUD (`jobs-control`). Recommend reassigning OQ-B1-02 to I4 alone.
9. **New worksheet rows** (`teams_active`, `api_keys_total`, `meter_event_bytes`) are hypothetical; B2 should add them (Register deltas).

## Spec requirements emitted

1. **REQ-J1-01 (MUST, C0)** The gateway assigns `x-request-id` before any other stage and returns it on every response including 404, 410, 429, 503 and SSE. *Acceptance:* a fuzz test over every stage's refusal finds no response without the header.
2. **REQ-J1-02 (MUST, C0)** Stages run in the §6.1 order; region and team-state refusals (S4) occur before parsing, content-policy checks and metering. *Acceptance:* a trace test shows no meter event and no parsed-body log for a `REGION_MISMATCH` or `TEAM_BLOCKED` request.
3. **REQ-J1-03 (MUST, C0)** S0–S8 complete within 5 ms p50 and 15 ms p99 for `lite` and 10 ms p50 for other classes at the design-point load, with no cross-region call. *Acceptance:* a load test at 10,000 req/s with a dependency-latency tracer.
4. **REQ-J1-04 (MUST, C0)** The serving fleet verifies keys by `HMAC(k_lookup, secret)` against a local index and never holds plaintext secrets or unseal permission. *Acceptance:* a static permission audit and a memory-dump test on a gateway node.
5. **REQ-J1-05 (MUST, C0)** A revoked or deleted key, or a blocked team, is refused in every region within 10 s p99. *Acceptance:* a revoke-then-request test across regions.
6. **REQ-J1-06 (MUST, C0)** Rotation is exact: one previous secret; `409` with `code: previous_secret_active` unless `force`; grace ≤ 90 days; `0` revokes immediately; `publicId` unchanged. *Acceptance:* the F3 rotation sequence as a contract test.
7. **REQ-J1-07 (SHOULD, C0)** Secret read-back fields (`id` on Get API key, `api_key_id` on usage) are served only on the admin host, from envelope-encrypted storage, with an audit record per read; `extended` omits them. *Acceptance:* audit log entries per read; the extended-profile schema test.
8. **REQ-J1-08 (MUST, C0)** Admission enforces key ∧ team GCRA cells per endpoint class, with `/answer` and `/chat/completions` sharing the search cell, Agent starts costing 2 search tokens, and polling GETs costing 0. *Acceptance:* per-class conformance tests against S-053's table.
9. **REQ-J1-09 (MUST, C0)** Queue-before-reject uses the limiter's computed admit time with a reserved slot, bounded by `maxQueueMs = min(1,000 ms, 25% of the tier deadline)`; `x-<P>-queued` and `x-<P>-queue-ms` are on every response; a refusal is `429 RATE_LIMIT_EXCEEDED` with integer `Retry-After ≥ 1`. *Acceptance:* a burst test verifies FIFO order and the bounds.
10. **REQ-J1-10 (MUST, C0)** The latency SLO metric is measured from dispatch and the disclosed total from ingress; both name their start event. *Acceptance:* the metric-catalogue lint (INV-7).
11. **REQ-J1-11 (MUST, C0)** A limiter outage degrades to per-node local cells at `rate / N_nodes` with ≤ 2× burst, never to unlimited admission. *Acceptance:* a fault-injection test bounds the over-admission at 2×.
12. **REQ-J1-12 (SHOULD, C0)** Cells above 200 decisions/s switch to 100 ms token leases; over-admission ≤ one lease per node per window. *Acceptance:* a hot-tenant load test.
13. **REQ-J1-13 (SHOULD, C2)** A team's limit is split across active regions by recent share, rebalanced every ≤ 10 s, with a per-region floor. *Acceptance:* a two-region test with a traffic shift shows convergence ≤ 10 s.
14. **REQ-J1-14 (MUST, C0)** Agent and Websets concurrency are checked in I4's create transaction; synchronous in-flight leases expire at deadline + 5 s. *Acceptance:* a crash-while-holding-lease test; a 51st-run test.
15. **REQ-J1-15 (MUST, C0)** Synchronous billable work is admitted only against a recorded `SpendLease`; jobs only against an I4 reservation; worst-case overspend per billing account ≤ Σ outstanding leases. *Acceptance:* the concurrent-overspend test (REQ-A6-09) extended to N gateway nodes.
16. **REQ-J1-16 (MUST, C0)** A ledger or broker failure never yields `402` unless the cached balance is ≤ 0; otherwise paid work gets `503` after the grace lease. *Acceptance:* a partition test.
17. **REQ-J1-17 (MUST, C0)** Credit lots are drawn soonest-expiring first; `overageEnabled` permits a negative balance; `GET /credits` reports `generated_at` and is ≤ 60 s stale. *Acceptance:* ledger unit tests; a staleness probe.
18. **REQ-J1-18 (MUST, C0)** Every billable effect emits one `MeteringEvent` with `eventId = H(source, requestId | jobId, stage, seq)`, `lines[]`, `priceVersion` and no request content; non-2xx and failed `/contents` URLs emit no billable line. *Acceptance:* the duplicate-metering dedup test; a ZDR content scan of the event stream.
19. **REQ-J1-19 (MUST, C0)** SSE streams meter per delivered stage (`partial` after `results`, `final` after `done`), never both for one request. *Acceptance:* a disconnect-at-each-stage test.
20. **REQ-J1-20 (MUST, C0)** Aggregation dedupes on `eventId` over ≥ 48 h, upserts hourly aggregates with a monotone `revision`, and quarantines older late events. *Acceptance:* replay of a day's log twice yields identical aggregates.
21. **REQ-J1-21 (MUST, C0)** If the meter log is unavailable, nodes spool ≥ 1 h at peak and then shed billable classes with `503`; no billable work is served unmetered. *Acceptance:* a log-outage drill (FM-6).
22. **REQ-J1-22 (MUST, C0)** Reconciliation runs hourly (job reservations vs metered sums) and daily (raw vs aggregates; ledger vs provider); differences become `adjustment` events. *Acceptance:* injected discrepancies are detected and corrected by adjustments only.
23. **REQ-J1-23 (MUST, C0)** Per-key usage (`/api-keys/{id}/usage`) is served from aggregates by price id for 180 days; raw events are retained ≥ 190 days. *Acceptance:* a contract test against the usage schema; a retention check.
24. **REQ-J1-24 (MUST, C0)** The billing boundary exports only per-billing-account hourly `UsageStatementLine`s with idempotent ids and delta revisions, sent within 24 h and corrected within 30 days; it imports `CreditEvent` and `EntitlementChange` idempotently. *Acceptance:* an at-least-once delivery test in both directions.
25. **REQ-J1-25 (MUST, C2)** Raw metering events stay in their region; only per-team aggregates replicate to the home region. *Acceptance:* the residency test (REQ-A4-05) extended to the meter log.
26. **REQ-J1-26 (MUST, C0)** Gateway-owned errors follow the D9 table; tags are generated constants; a CI lint fails any route whose handlers can return a status missing from its OpenAPI. *Acceptance:* the lint over the generated spec.
27. **REQ-J1-27 (MUST, C0)** A request with no key returns `401 INVALID_API_KEY`; `X402_*`/`MPP_*` tags are registered as omitted. *Acceptance:* a keyless request test.
28. **REQ-J1-28 (MUST, C0)** Profiles are transformations over one response model; `compat` emits `Deprecation: true` and `extended` emits RFC 9745 `@<epoch>` with `Link rel="deprecation"` and RFC 8594 `Sunset` once dated. *Acceptance:* per-profile header tests on Find Similar.
29. **REQ-J1-29 (MAY, C1)** `extended` MAY add draft-12 `RateLimit-Policy`/`RateLimit` headers marked beta. *Acceptance:* header parse test against draft-12 examples.
30. **REQ-J1-30 (MUST, C0)** Gateway telemetry and CT-018 request-level records carry no query text, URL or free-text attribution; attribution headers map to an enumerated allow-list. *Acceptance:* a ZDR scan with PII-bearing headers.
31. **REQ-J1-31 (MUST, C1)** A network-scoped abuse cell (default 10× the team's search QPS) applies before team cells and returns `429 RATE_LIMIT_EXCEEDED`. *Acceptance:* a single-source flood test.
32. **REQ-J1-32 (SHOULD, C0)** Every limiter, shedder and spend gate ships dark-launched with a kill switch and trigger-rate metrics. *Acceptance:* a config test toggling each.

## Register deltas

### Sources

- Billing and Rate Limits · doc · exa · E2 · rolling · 2026-11-29T23:05:38Z · https://exa.ai/docs/admin/billing.md · read (re-read of **S-053**)
- Error Codes · doc · exa · E2 · rolling · 2026-11-29T23:05:38Z · https://exa.ai/docs/admin/error-codes.md · read (re-read of **S-054**)
- Get API key usage (team-management spec) · doc/spec · exa · E2 · rolling · 2026-11-29T23:05:38Z · https://exa.ai/docs/reference/team-management/get-api-key-usage.md · read (part of **S-047**)
- Get team credits (team-management spec) · doc/spec · exa · E2 · rolling · 2026-11-29T23:05:38Z · https://exa.ai/docs/reference/team-management/get-team-credits.md · read (part of S-047)
- Rotate API key (team-management spec) · doc/spec · exa · E2 · rolling · 2026-11-29T23:05:38Z · https://exa.ai/docs/reference/team-management/rotate-api-key.md · read (part of S-047)
- Zero Data Retention; Content policy · doc · exa · E2 · rolling · 2026-11-29T23:05:39Z · https://exa.ai/docs/admin/security/zero-data-retention.md ; https://exa.ai/docs/reference/content-policy.md · read (re-read of **S-055**)
- Exa authentication for agents · doc · exa · E2 · rolling · 2026-11-29T23:05:39Z · https://exa.ai/auth.md · read (new)
- Exa docs index · doc · exa · E2 · rolling · 2026-11-29T23:05:34Z · https://exa.ai/docs/llms.txt · read (re-read of **S-045**)
- Scaling your API with rate limiters · blog · rate limiting · E4 · undated in fetched text · 2026-11-29T23:06:12Z · https://stripe.com/blog/rate-limiters · read
- Designing robust and predictable APIs with idempotency · blog · idempotency/retries · E4 · — · 2026-11-29T23:06:12Z · https://stripe.com/blog/idempotency · read
- APIs as infrastructure: future-proofing Stripe with versioning · blog · versioning · E4 · 2017-08-05 · 2026-11-29T23:06:12Z · https://stripe.com/blog/api-versioning · read
- Envoy: Global rate limiting · docs · rate limiting · E4 · rolling (1.41.0-dev) · 2026-11-29T23:06:12Z · https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/other_features/global_rate_limiting · read
- Envoy: Local rate limit filter · docs · rate limiting · E4 · rolling · 2026-11-29T23:06:12Z · https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_filters/local_rate_limit_filter · read
- RateLimit header fields for HTTP (draft-ietf-httpapi-ratelimit-headers-12) · Internet-Draft · HTTP · E4 · 2026-11-20 · 2026-11-29T23:06:12Z · https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-ratelimit-headers · read
- RFC 9745 The Deprecation HTTP Response Header Field · RFC · HTTP · E4 · 2025-03 · 2026-11-29T23:06:12Z · https://www.rfc-editor.org/rfc/rfc9745.txt · read
- RFC 8594 The Sunset HTTP Header Field · RFC · HTTP · E4 · 2019-05 · 2026-11-29T23:06:12Z · https://www.rfc-editor.org/rfc/rfc8594.txt · read
- RFC 9457 Problem Details for HTTP APIs · RFC · HTTP · E4 · 2023-07 · 2026-11-29T23:06:12Z · https://www.rfc-editor.org/rfc/rfc9457.txt · read
- Fairness in multi-tenant systems · engineering article · admission control · E4 · 2020-11-13 · 2026-11-29T23:06:12Z · https://aws.amazon.com/builders-library/fairness-in-multi-tenant-systems/ · read
- Site Reliability Engineering, ch. "Handling Overload" · book chapter · overload · E4 · 2016 (book) · 2026-11-29T23:06:12Z · https://sre.google/sre-book/handling-overload/ · read
- How we built rate limiting capable of scaling to millions of domains · blog · rate limiting · E4 · 2017-06-07 · 2026-11-29T23:06:12Z · https://blog.cloudflare.com/counting-things-a-lot-of-different-things/ · read
- Rate Limiting, Cells, and GCRA · blog · rate limiting · E4 · 2015-09-18 · 2026-11-29T23:06:16Z · https://brandur.org/rate-limiting · read
- Record usage for billing with the API (meter events) · docs · billing · E4 · rolling · 2026-11-29T23:06:16Z · https://docs.stripe.com/billing/subscriptions/usage-based/recording-usage-api · read
- OpenMeter README · OSS code repo · metering · E4 · rolling · 2026-11-29T23:07:48Z · https://raw.githubusercontent.com/openmeterio/openmeter/main/README.md · read
- OpenMeter: Usage events (deduplication) · OSS docs · metering · E4 · last updated 2026-08-21 · 2026-11-29T23:07:48Z · https://openmeter.io/docs/metering/events/usage-events · read

### Claims

- CL-J1-1 · Exa QPS limits are team-wide per endpoint class; per-key limits can only be lower and count toward the team; 429 can be key-, team- or network-scoped · E2 · gateway/admission · 2026-11-29 · VERIFIED · S-053, S-054
- CL-J1-2 · Exa's Developer plan rises to 50 QPS for 90 days after $1,000 of purchased credits in a 30-day window · E2 · entitlements · 2026-11-29 · VERIFIED · S-053
- CL-J1-3 · Exa's team credit balance can lag usage by up to 5 minutes; refused at 0 unless overage is enabled; soonest-expiring credits drawn first; billing-team indirection · E2 · ledger · 2026-11-29 · VERIFIED · S-047 (`GET /credits`)
- CL-J1-4 · Exa's Get API key `id` and usage `api_key_id` return the key's secret for backward compatibility; usage lookback is 180 days; Team Management is per-team-enabled on an admin host with service keys · E2 · keys · 2026-11-29 · VERIFIED · S-047
- CL-J1-5 · A key has at most one previous secret; re-rotation in grace is `409 previous_secret_active` unless `force` · E2 · keys · 2026-11-29 · VERIFIED · S-047
- CL-J1-6 · A major billing provider limits meter-event ingestion to 1,000 calls/s per account, one concurrent call per customer per meter, timestamps within 35 days, and 10,000 dimension combinations per meter-hour (100 per customer) · E4 · billing boundary · 2026-11-29 · VERIFIED · Stripe meter-events docs
- CL-J1-7 · RFC 9745 requires `Deprecation` to be a structured Date (`@epoch`); the reference's header form is not documented *(observation omitted from the public edition; Q-51)* · E4 · versioning · 2026-11-29 · VERIFIED (RFC half) · RFC 9745
- CL-J1-8 · Sliding-window approximation error 0.003% over 400M requests (Cloudflare) · E4 · rate limiting · 2017-06-07 · VERIFIED · Cloudflare blog

### Glossary

- **GCRA** — generic cell rate algorithm; one theoretical arrival time (TAT) per cell; equivalent policy to a token bucket.
- **Cell** — one rate-limit state `(region, scope, id, class)`.
- **Spend lease** — a pre-authorised slice of a billing account's balance held by a gateway node; bounds overshoot.
- **Billing account** — the entity whose credits fund one or more teams (Exa's "billing team").
- **Service key** — an admin-plane credential for the Team Management API (distinct from an API key).
- **Usage statement line** — a per-account hourly aggregate sent across the billing boundary.

### Contracts

- CT-B1-17 metering event · gateway, I4 → usage store, billing boundary · **refined**: `eventId = H(source, requestId|jobId, stage, seq)`, `stage ∈ final|partial|adjustment`, `lines[]`, `priceVersion`; no content.
- CT-B1-18 admission headers · **refined**: queue delay = GCRA computed admit time; `maxQueueMs = min(1 s, 25% of tier deadline)`.
- CT-B1-26 team keys · **refined**: `lookupHash` hot path; sealed secret on admin host; revocation ≤ 10 s.
- CT-J1-1 `AdmissionContext` · gateway → H2, I4, C6 · new internal.
- CT-J1-2 `UsageStatementLine` · J1 → external billing provider · new.
- CT-J1-3 `CreditEvent`, `EntitlementChange` · billing provider → J1 ledger and limiter config · new.

### Invariants

- INV-6 **refined** at the edge: billable sync work admitted only against a recorded spend lease; jobs against reservations; overshoot ≤ Σ outstanding leases.
- INV-16 **confirmed**: metering key = deterministic `eventId`.
- **INV-J1-a (proposed): Bounded spend** — per billing account, overspend never exceeds outstanding leases, and every lease is ledger-recorded before use.

### Conflicts

- **CF-J1-1** · Exa's key read-back fields return secrets (F3) vs secret-hygiene best practice · resolved for now by D2 (sealed, admin-only, audited); Q-candidate 1.
- **CF-J1-2** · the `compat` boolean `Deprecation: true` (a design choice) vs RFC 9745 `@epoch` · resolved by profile (D10).
- **CF-J1-3** · Exa's keyless `402 X402_PAYMENT_REQUIRED` vs our `401 INVALID_API_KEY` (keyless NG) · documented compatible delta (D9).

### Open questions

- OQ-J1-1 · secret read-back in compat (Open questions 1) · operator.
- OQ-J1-2 · validation-before-admission order vs Exa (Open questions 2) · K1 probe.
- OQ-J1-3 · lease size, grace and the dollar overshoot bound (Open questions 3) · K4.
- OQ-J1-4 · cross-region quota split parameters (Open questions 4) · K2.
- OQ-B1-02 · recommend reassigning to I4 only (Open questions 8).

### Risks

- RK-J1-1 · a meter-log outage sheds billable traffic (availability traded for INV-6) · likelihood low, impact medium · spool ≥ 1 h; log replicated · J1, K2.
- RK-J1-2 · secret read-back fields expose keys to anyone holding a service key · low / high · admin-host only, audit, rate limit, `extended` omits · J1, K3.
- RK-J1-3 · quota split mis-tunes after a region failover (spurious 429s) · medium / low · queue absorbs; early rebalance on 429 rate · J1, K2.

### Design inputs

- DI-J1-1 · Exa plan/class table (F1) seeds `LimitPolicy` defaults · → J1 config, X4.
- DI-J1-2 · 1,000 calls/s provider ingestion limit (F8) forces aggregate export · → J1 D8, K4.
- DI-J1-3 · `bud_lite_admit` 5 ms forces local caches and leases · → J1 D1, H2.
- **New `assumptions.csv` rows for B2 (REQ-B2-02):** `teams_active` = 10⁵ (E5); `api_keys_total` = 10⁶ (E5); `meter_event_bytes` = 400 (E5); `meter_dedup_window_h` = 48 (E5); `meter_raw_retention_days` = 190 (E5 on E2: 180-day usage lookback).
