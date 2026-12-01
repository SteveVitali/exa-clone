# 51_J2 — Developer surfaces & tenancy: SDK, MCP, OpenAPI, dashboard, isolation, data-handling modes, abuse

**Stream:** J (platform shell, thin ⚑ Q-4)
**Ledger rows covered:** J2
**Researched:** 2026-11-29
**Author:** W2 row worker (Claude Opus 5.5), common brief v3
**Depends on notes:** `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen frame); `11_B1` (§4.11–§4.13, D3, D4, D7, D8, D14, §5.5, §6); `14_B3` (D4, D11, D14, INV-1…18); `13_B2` + `docs/design/capacity/` (worksheet rows); `09_A8` (F13–F16); `03_A3` (F2, F33–F36). `dep:` none. The sibling row J1 (gateway, keys, quotas, metering) had no note at writing; the J1 boundary below is an assumption (OQ-J2-1).
**Confidence overall:** medium-high. The product contracts are E2-documented and fresh-fetched; the MCP protocol facts come from the current specification revision. The isolation and retention mechanisms are first-principles (E5) and untested.

---

## Verdict

1. **J2 is mostly policy plumbing, and one object carries all of it.** At ingress the gateway resolves a credential to a **tenant context** `{team, key, principal kind, region, data-handling class, plan, standing, profile}` and binds it exactly once, the way H2 binds a read set (INV-11). Every downstream decision reads that context and never re-derives it: which region may serve, which features are refused, which sinks may hold content, which cache and cursor keys apply. Decision D1 adds a proposed invariant, INV-J2-a, *tenant confinement*.
2. **One OpenAPI source generates every developer surface.** The `compat` bundle (which must equal Exa's pinned spec modulo D2 renames, INV-18), the `extended` bundle, per-region subsets, SDKs, MCP tool schemas, gateway validation tables, docs and the conformance suite are all generated from it. Vendor extensions carry tier, lifecycle, retry class, region availability and **content class**. The content class is what makes ZDR enforceable mechanically rather than by review (D2, D6).
3. **The MCP server is a stateless adapter over the public API.** The current MCP revision (2026-07-28) removed protocol sessions and `Last-Event-ID` resumption, and it treats closing a Streamable HTTP response stream as cancelling *that request*. The clone therefore keeps two lifetimes apart. An MCP request is a disposable wait handle. The Agent run is a durable resource with its own id (INV-19). Closing the stream cancels the wait, never the run (D4). OAuth tokens issued for the MCP server are exchanged at the adapter for an internal principal; they are never forwarded to the core API, which the MCP spec forbids ("MUST NOT accept or transit any other tokens") (D5).
4. **Data-handling modes remove features. They never add copies.** ZDR is a retention class on the tenant context. Every sink declares the content classes it can hold, and the emit libraries drop content-class fields before bytes leave the process. A canary-token audit proves it (D6). Residency is fixed per team at creation, as in Exa's EU design. The key's region is checked in the region that receives the request, from a replicated key directory, and a mismatch is refused before metering (D7). **This row found one conflict in the frozen frame.** `14_B3` D14 writes live-fetch observations from read regions back to the home region, but INV-10 and Exa's EU disclosure say fetched pages stay in the region. D7 resolves it for region-pinned tenants (CF-J2-1, a q-candidate).
5. **The dashboard is just another client of the admin API**, with no private backdoor. It covers keys, usage and credits, the ZDR flag and region display. The admin surface uses separate *service* credentials, as Exa's Team Management API does. A data-plane key can never manage keys, and a secret is never accepted in a URL (D8). Exa's admin API still accepts one there, for backward compatibility.
6. **Abuse prevention is layered and thin.** The layers are an edge geo-block for sanctioned regions, signup and credit-farming limits, the C0 content-policy refusal hook with per-team escalation, **leaked-key detection** (key format with a prefix and checksum, plus a secret-scanning intake), webhook and live-fetch SSRF guards, MCP `Origin` validation, and no keyless tier (D9, D10).

---

## 1. Requirements

### 1.1 What J2 owns (and what it does not)

| J2 owns | J1 owns (assumed; OQ-J2-1) | Other rows |
|---|---|---|
| Tenant model (org → team → keys / service keys / OAuth grants), the tenant context and its binding | Key verification hot path, admission buckets and queues (B1 D7), metering events CT-B1-17, the billing boundary, the error registry runtime | I4: job store and runtime; H2: result cache and read-set binding |
| The OpenAPI source and everything generated from it (bundles, SDKs, MCP schemas, docs, conformance suite) | API versioning *runtime* (profile header parsing, beta tokens) | B1: the contracts themselves |
| The MCP adapter | | C6: live-fetch identity and per-host budget |
| The minimal dashboard and admin API (keys, usage, credits, compliance flags) | | K3: legal posture, RTBF, SSRF guard internals |
| Data-handling classes (standard, ZDR, HIPAA-like) and the sink registry; residency pinning (HD-10 variant) | | K2: regional failover; G5/F5: regional activation |
| Tenant isolation: tenant-scoped keys, cursors, caches, envelope encryption, noisy-neighbour boundaries | Per-tenant fair queueing at the edge | H2/I4: fair queueing inside serving and the runtime |
| Abuse prevention: signup, content-policy escalation, leaked keys, keyless surfaces, webhook SSRF | | K3: content-policy legal obligations |

### 1.2 Functional requirements (from B1, scope-tiered)

- **FR-1 (C0)** Team-scoped API keys with stable public ids, rotation with a grace period, `rateLimit` and `budgetCents` (REQ-B1-54). The content-policy refusal hook (REQ-B1-57).
- **FR-2 (C1)** Generated SDKs implementing D8's retry policy, automatic idempotency keys, open enums and SSE resume (REQ-B1-53, -63).
- **FR-3 (C1)** An MCP adapter with four tools and the `agent_run` resumable protocol, API-key auth, and no keyless tier (REQ-B1-52, -63). OAuth comes in C2 (SC-029).
- **FR-4 (C1)** ZDR as a per-team validation profile (REQ-B1-55).
- **FR-5 (C2)** A residency variant: region endpoint, region-pinned keys, `403 REGION_MISMATCH`, refusal before metering, a surface subset (REQ-B1-56).
- **FR-6 (C0/C1)** A dashboard covering keys and usage only; anything more is a non-goal (SC-B1-NG).
- **FR-7 (C3)** Tenant-private corpora (Q-33 ⚑), a HIPAA-like profile, enterprise-managed MCP auth.

### 1.3 Non-functional requirements (PROPOSED E5 unless cited)

- **NFR-1 Added latency.** Tenant-context resolution adds ≤ 1 ms p99 on a cache hit and ≤ 10 ms p99 on a miss. The lite p99 budget is 600 ms (`slo_lite_p99`), so J2 may spend at most about 0.2% of it on a hit.
- **NFR-2 Revocation latency.** A revoked, deleted or blocked key stops working everywhere within ≤ 60 s p99, and a rotation's revoke-previous within the same bound.
- **NFR-3 Isolation.** No response, cursor, cache entry, job, webhook or log line produced for team A is ever observable by team B. This is a correctness property, not an SLO: the target is zero violations (INV-J2-a).
- **NFR-4 Retention.** Under ZDR, zero bytes of a content-class field persist past the request lifetime, except where D6 names an exception explicitly (the TTL-bounded result cache, and a terminal job output held until retrieved).
- **NFR-5 Residency.** Zero region-pinned content bytes outside the region (INV-10). Identity metadata and aggregate metrics may cross, which is Exa's own disclosed boundary (F4).
- **NFR-6 Availability.** The data plane in a read region keeps authenticating existing keys while the home region is down. Key *management* may be unavailable then (HD-10 trade-off).

---

## 2. Numbers

All figures are at the design point (Q-23) unless marked. Worksheet ids are from `docs/design/capacity/`.

| Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|
| External requests, mean | 4,000 | req/s, all endpoints, all regions | E5 anchored on E1 (Exa ≈ 770 req/s, 2026-10) | `ext_req_per_s` | tenant-context resolution must be a local cache hit, not a directory RPC |
| External requests, peak | 10,000 | req/s | E5 | `ext_peak` (× `peak_factor` 2.5) | directory replica sized for misses only |
| Primary-region share | 0.85 | fraction of traffic | E5 | `region_share_primary` | EU ≈ 600 req/s mean, 1,500 peak |
| Read regions | 2 | regions | E5 on E1 | `regions_read` | key directory replicated to 2 regions |
| Idempotency store | 1.95 GB | bytes, 24 h retention | E5 | `idempotency_bytes` | MCP per-call keys fit the existing store; no separate store |
| Result cache per region | 213 GB | bytes | E5 | `result_cache_bytes` | cache keys must carry tenant scope where the response is tenant-dependent (D3) |
| Agent runs started | 2 | runs/s | E5 | `agent_runs_per_s` | MCP held calls ≈ 0.3 × 2 × 45 s ≈ 27 concurrent (assumption A-J2-3), so the adapter is trivially small |
| Active teams | 10⁵ | teams with ≥ 1 call per 30 days | **hypothetical** (A-J2-1) | this note | context records ≈ 10⁵ × ~3 keys × ~1 KB ≈ 0.3 GB: the whole directory fits in each gateway's memory |
| MCP share of external requests | 0.2 | fraction | **hypothetical** (A-J2-2) | this note | ≈ 800 req/s through the adapter at the mean; a stateless fleet, horizontally scaled |
| Revocation bound | 60 | s, p99, any region | PROPOSED | NFR-2 | push invalidation plus a 60 s TTL backstop (D1) |
| Key entropy | ≥ 160 | bits of random per secret | E5 (GitHub recommends "high entropy random strings", F9) | D9 | a fast keyed hash (HMAC) suffices; no slow password hash |
| Usage lookback | 180 | days | E2 (Exa admin API, F3) | D8 | usage read model retains 180 days of per-key, per-price aggregates |

**Arithmetic checks.**
- *Directory size.* 3×10⁵ keys × (32 B hash + ~1 KB context) ≈ 0.3 GB per replica. That is small enough to hold whole in every gateway process, or in a per-host sidecar if processes are many.
- *Miss rate.* With whole-directory replication, misses are only genuinely unknown keys (attack traffic or typos). A 10,000 req/s brute-force flood is therefore absorbed at the edge by the local negative cache and the IP limiter, without touching any service (D9).
- *Revocation fan-out.* With ~1,000 gateway processes across regions (assumption A-J2-4), one invalidation is 10³ messages. At even 10 revocations/s that is 10⁴ msgs/s on the control bus, so batching by version (a monotone directory epoch) is cheaper than per-key messages (D1).

---

## 3. Interfaces

**Consumed (owner → J2):** CT-B1-15 error registry; CT-B1-16 request id; CT-B1-17 metering events (→ the usage read model); CT-B1-18 admission headers; CT-B1-19 `Idempotency-Key`; CT-B1-06 Agent runs and events (MCP `agent_run`); CT-B1-01/-03 Search and Contents (MCP tools); CT-B1-32 response profile; CT-B3-01 read-set token (region-scoped, INV-10); CT-B3-07 deny epoch (removal reaching tenant stored outputs, OQ-064); CT-018 demand aggregates (ZDR filter, D6); CT-B1-34 webhook delivery policy (SSRF, D9).

**Refined (B1 → J2):** CT-B1-24 MCP (→ CT-J2-07), CT-B1-25 SDK (→ generated from CT-J2-02), CT-B1-26 team keys (data model §4), CT-B1-27 compliance and region profiles (→ CT-J2-03).

**Produced (provisional ids; X2 assigns final ones):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| CT-J2-01 | **TenantContext** (internal principal) | gateway (J1 verifies; J2 defines) → every service, the job runtime, the emit libraries | bound once at ingress; immutable for the request; signed when it crosses a process boundary; carries `team_id, key_public_id, principal_kind ∈ {api_key, service_key, oauth_grant, dashboard_session}, region, data_class ∈ {standard, zdr, hipaa_like}, plan, standing, profile, integration{tool, client}`; never carries the secret |
| CT-J2-02 | **OpenAPI source + generated bundles** | J2 (spec_src) → gateway validators, SDKs, MCP adapter, docs, conformance suite, B1 lint | one source; vendor extensions `x-<P>-tier`, `-lifecycle`, `-retry-class`, `-regions`, `-content-class`, `-mcp`; the `compat` bundle diffed against the pinned Exa spec by sha256 (REQ-A8-16) |
| CT-J2-03 | **Data-handling policy + sink registry** | J2 → every log, trace, event, cache, job and analytics sink; K3 audit | per data class: allowed features, allowed sinks per content class, maximum TTLs; sinks register `(sink id, region, max retention, content classes accepted)`; a sink not registered receives nothing tagged |
| CT-J2-04 | **Key directory replica feed** | home-region control plane → each region's gateways | monotone directory epoch; entries `{hmac(secret), public_id, team_id, region, state, grace_expiry, context}`; hashes only; push + pull; INV-12 fencing on the writer |
| CT-J2-05 | **Team standing + abuse actions** | abuse service → gateway, dashboard | `standing ∈ {good, warned, restricted, blocked}`, with reason codes; `blocked` → `403 TEAM_BLOCKED`; leaked-key intake events |
| CT-J2-06 | **Usage read model** | metering (CT-B1-17) → dashboard, admin API `/api-keys/{id}/usage` | per key × price × hour aggregates, 180-day lookback, no content; region-local per-request lines for residency teams, global aggregates |
| CT-J2-07 | **MCP adapter contract** (refines CT-B1-24) | adapter → MCP clients; adapter → core API as an internal principal | tool catalogue generated from CT-J2-02; `agent_run` wait/resume protocol; per-call idempotency key; stateless |

---

## 4. Data model

The model is deliberately small. Membership, roles and invitations beyond a single owner are non-goals before C3 (B1 §4.13).

```
Organization (C3: SSO, directory sync, managed MCP auth)
  └─ Team                       team_id · name · region (immutable) · data_class · plan · standing
       │                          credit_balance (J1 boundary) · created_at
       ├─ Owner (dashboard login) user_id · email (identity metadata; may live outside a pinned region)
       ├─ ApiKey                 public_id (stable across rotation) · name · kind ∈ {standard, service}
       │                          secret_hmac (current) · prev_secret_hmac · prev_expires_at (≤ 90 d)
       │                          region (= team.region) · rate_limit (≤ team limit) · budget_cents (per period)
       │                          scopes (service keys: admin:*; standard: data-plane only)
       │                          state ∈ {active, exposed, revoked, deleted} · last_used_at (hour granularity)
       ├─ OAuthGrant (C2)        grant_id · client_id (CIMD URL or registered) · scope `tools`
       │                          refresh_token_hmac · audience = MCP canonical URI · revoked_at
       ├─ WebhookEndpoint        (owned by I4/B1; J2 adds the SSRF-validated URL and the secret-once rule)
       └─ TenantKeyring          per-team data-encryption key, wrapped by a per-region master key
                                 (envelope encryption of tenant-scoped stores; destroy = crypto-shred)
```

**Key format (D9).** `<p>_<r>_<base62(≥ 160 random bits)>_<base62(crc32)>`, for example `px_eu_…_…`. Here `<p>` is the product prefix and `<r>` the region code. The prefix makes leaked keys findable by pattern scanners. The checksum lets the edge reject typos and random guesses without a lookup. The region code is a *hint* for routing and error messages. The authority is always the directory record (D7).

**Hashing.** `secret_hmac = HMAC-SHA256(pepper_v, secret)`. The pepper is held in the KMS and versioned. Keys are high-entropy random strings, not passwords, so a slow hash would add latency and buy nothing (§8.4).

**What is never stored:** the plaintext secret after creation (it is returned once, as webhook secrets are, REQ-B1-27); secrets in any URL or path; request or response content in any control-plane record.

---

## 5. Design

### 5.1 The shell at the edge, hop by hop

```
client ──TLS (terminated in-region)──▶ edge: geo-block (sanctions) · IP limiter · key checksum
   │                                       │ invalid format/checksum → 401 (no lookup)
   ▼                                       ▼
gateway (J1): verify hmac(secret) in the LOCAL directory replica (CT-J2-04)
   │   unknown → 401 INVALID_API_KEY   · revoked → 401   · standing=blocked → 403 TEAM_BLOCKED
   │   key.region ≠ this region → 403 REGION_MISMATCH (before admission and metering; D7)
   ▼
bind TenantContext (CT-J2-01) ── once; immutable; signed across hops
   ▼
profile validation (CT-J2-03): data_class × endpoint × options
   │   ZDR + Websets → 403 · HIPAA-like + live fetch → 400 · residency + unavailable surface → 403 (before metering)
   ▼
admission (J1, B1 D7) → serving (H) / runtime (I4) with the context attached
   ▼
emit libraries (logs, traces, events) filter by content class × data_class (D6)
```

Every refusal above the admission step is unbilled and processes no work, consistent with D6/INV-6 ("non-2xx never billed").

### 5.2 OpenAPI as the single source (CT-J2-02)

Exa itself names its raw OpenAPI specs "the source of truth for request and response schemas" (F2). The clone extends that from documentation to *generation*. One source under `docs/spec_src/api/` (Q-16 layout) produces:

1. **`compat.json`**: Exa-shaped, D2-renamed. CI diffs it against the pinned Exa spec (sha256 at a date, REQ-A8-16). The only permitted differences are the D2 rename table and the `omitted` set (INV-18).
2. **`extended.json`**: `compat` plus additive fields marked `x-<P>-profile: extended`. A closed enum is never widened (D3).
3. **Per-region bundles**: operations filtered by `x-<P>-regions`. The EU bundle carries Search and Contents with `type ∈ {auto, lite}`, matching Exa's EU subset (F4). Gateways in that region load the region bundle as their allow-list, so "unavailable here" is a table lookup that fails closed.
4. **Gateway validation tables**: the unknown-field policy (REQ-B1-61), lite's allow-list, the per-data-class feature matrix (D6) and `x-<P>-retry-class`. The error registry's retry class is emitted into both the SDK and the docs, so they cannot disagree.
5. **SDKs**: generated models and transport, plus handwritten helpers (pollers, SSE resume, the content default). See §5.3.
6. **MCP tool schemas**: generated from the operations marked `x-<P>-mcp`, with model-facing descriptions kept in the source next to the operation (D4).
7. **Docs and the Markdown docs variants** (Exa serves `.md` variants and an `llms.txt` index, F2). An agent-readable `auth.md` lists every way to get access, which is the shape Exa uses (F1).
8. **The conformance suite**: per profile, per region, per data class.

**The content-class extension** is the load-bearing addition. Every request and response property carries `x-<P>-content-class ∈ {content, identifier, metadata, units}`:
- `query`, `text` and `highlights` are **content**;
- `userIdentifier` and `requestId` are **identifier**;
- `costDollars` and counts are **units**.

The emit libraries and the sink registry (D6) read this table. A new field without a class fails the build. That converts "did anyone remember ZDR?" from code review into a compile-time property. Exa says its residency rules are "checked in code review" with monitoring alerts (F4). Ours are checked by the build, with monitoring as the backstop.

OpenAPI 3.1's schema dialect is a superset of JSON Schema 2020-12 (F10). The source can therefore be validated by stock JSON Schema tooling, and `outputSchema` (B1 §4.1) uses the same dialect.

### 5.3 SDK shape (thin; B1 §4.12 is normative)

J2 adds only what generation implies:
- **Generated transport.** The retry policy comes from `x-<P>-retry-class` (B1 D8 table). Idempotency keys are added automatically for operations marked `x-<P>-idempotent-create`. Typed errors parse every D4 envelope.
- **Handwritten helpers:** `wait_until_finished` (1 h default), SSE iteration with `Last-Event-ID` resume, and the content default `text.maxCharacters: 10,000` (09_A8 F5).
- **A credential provider callback**, called per request, so a rotation never needs a restart (09_A8 F1). A `base_url` per region: Exa's EU example is exactly `Exa(api_key=…, base_url="https://api.eu.exa.ai")` (F4).
- **Versioning.** SDKs pin the bundle sha they were generated from and send it as `x-<P>-sdk-spec`, so K2 can see SDK drift (RK-016). A breaking change is a D14 lifecycle event, never a silent SDK bump.

### 5.4 The MCP adapter (CT-J2-07)

**Deployment.** A stateless Streamable HTTP service at `/mcp` on each region's MCP host. It speaks protocol revision 2026-07-28 and falls back to the initialise-era revisions for older clients (F6). It holds no state beyond the in-flight request: no sessions (the revision removed them, F6), no stored conversation, no cache. Every tool call becomes a public-API call with the internal principal.

**Tools** (B1 §4.11, mirroring Exa v3.5.1, 09_A8 F13):
- default: `web_search`, `web_fetch`, `agent_run`;
- opt-in: `web_search_advanced`;
- `?tools=` replaces the defaults;
- `*_exa` names are aliases.

**Auth modes (C1 → C2 → C3):**

| Mode | Tier | How it works |
|---|---|---|
| API key header | C1 | the adapter verifies the key exactly as the gateway does (same directory replica) and calls the API with the derived context |
| OAuth 2.1 + PKCE | C2 | the adapter is an OAuth protected resource: it publishes RFC 9728 metadata at `/.well-known/oauth-protected-resource/mcp` naming our authorization server; clients use Client ID Metadata Documents (Dynamic Client Registration is deprecated in the current revision but still supported); scope `tools`; tokens audience-bound to the canonical MCP URI (RFC 8707) and validated for audience (F7). This is the shape of Exa's own `auth.md` metadata (F1) |
| Enterprise-managed | C3 | the IdP issues an ID-JAG, which our authorization server exchanges for an MCP access token (F8); usage bills to the member's team (F3). Needs organizations, SSO and directory sync, all C3 |
| Keyless | **NG** | B1 §4.11. Exa runs a per-IP free tier (F1; 09_A8 F14); we do not (D10) |

**No token passthrough (D5).** The MCP access token's audience is the MCP server. The adapter MUST NOT forward it to the core API (F7). It exchanges the token for a short-lived, signed internal TenantContext (CT-J2-01) with `principal_kind = oauth_grant` and calls the API as that principal. The core API never sees OAuth tokens at all, so it has one auth path (key or internal principal). Revoking the grant revokes the derived contexts within NFR-2.

**`agent_run`: two lifetimes (D4).** In Streamable HTTP 2026-07-28, "Closing the SSE response stream MUST be treated by the server as cancellation of that request" (F6). Exa's adapter says "An interrupted tool call is not an explicit cancellation request" (09_A8 F15). These are consistent once the *request* and the *run* are kept apart:

1. `tools/call agent_run {query…}` → the adapter derives `Idempotency-Key = H(team_id, client_id, JSON-RPC id, canonical args)` and calls `POST /agent/runs` with `stream: true`.
2. The first SSE event is `agent_run.created` with the run id (REQ-B1-60; INV-19). The adapter records nothing durable. The run id is durable in I4.
3. The adapter emits `notifications/progress` every 15 s on the request's response stream, until the 45 s window ends (PROPOSED).
4. At the end of the window it returns `{status: "running", id}`. The client resumes with `agent_run {runId}`, which polls `GET /agent/runs/{id}` every 4 s (DI-167) within a new window. There is no `Last-Event-ID` across MCP calls, because the revision dropped resumable SSE (F6).
5. **The client closes the stream** (a timeout or the user navigating away). The adapter stops waiting, sends no more messages for that request (F6), and **does not** cancel the run.
6. **Explicit cancellation** is a separate intent: `agent_run {runId, action: "cancel"}` (extended), which maps to the API's cancel. A model can therefore cancel only by saying so.
7. **Lost before the run id arrived** (the `unrecoverable_stream` hazard, 09_A8 F15). The client retries the same call with the same JSON-RPC id, or the same arguments within 24 h. The idempotency key replays the original run instead of creating a duplicate (B1 D8).

**Output.** Model-facing text: notices become `Note:` lines and warnings are dropped (09_A8 F14). Internal tags are never emitted, because REQ-B1-62 ensures the API does not produce them in the first place.

**Attribution.** The adapter sets `integration{tool, client}` on the TenantContext from the request's `clientInfo` metadata, which the 2026-07-28 revision carries in every request's `_meta` (F6). The "session id" Exa's adapter sends (09_A8 F14) has no protocol meaning in that revision. A client-supplied conversation id may be passed through as metadata, and it is never used for authorisation.

**Security.** The adapter validates `Origin` on every request and answers 403 to an invalid one, as the spec requires against DNS rebinding (F6). It sets `X-Accel-Buffering: no` on SSE (F6). Each call carries its own credential, since the spec requires authorisation on every HTTP request (F7).

### 5.5 The minimal dashboard and admin API

- **Admin API** on a separate host, `admin.<P>…/v1`, the shape of Exa's `admin-api.exa.ai/team-management` (F3). It authenticates with **service keys** (`kind = service`, scope `admin:*`) or with a dashboard session. Its operations are B1's: `/api-keys` CRUD, `/rotate`, `/revoke-previous`, `/usage`, `/credits`, plus `/team` (read the region, data class and standing; toggle ZDR where the plan allows).
- **Dashboard** = a static web client of the admin API, plus a login. It has **no private endpoints**: anything it does, a service key can do. That keeps one authorisation model and lets the conformance suite cover it.
- **Screens:** keys (create, shown once; rotate with a grace slider ≤ 90 days; revoke-previous; delete; `rateLimit` and `budgetCents`; `last_used_at` and state, including `exposed`), usage (per key × price, hour or day, 180 days), credits, team (region, read-only after creation; data class; standing banner: a warned team sees a warning at the top, matching Exa's content policy, F5), and links to docs and the MCP install.
- **Usage read model** (CT-J2-06) folds metering events into `(team, key, price, hour)` counters. For residency teams, per-request lines stay in-region and only the hourly aggregates cross. Exa states that "aggregated service metrics may be kept outside the EU" (F4).
- **Non-goals:** members, roles, invitations (until C3 SSO); invoices; playgrounds beyond a thin debug UI (meta-plan §3.7).

### 5.6 Multi-tenancy isolation

The isolation model is a **bridge** in the SaaS Lens vocabulary (F11): silo where the data is the tenant's, pool where it is shared.

| Resource | Model | Isolation mechanism |
|---|---|---|
| Public web index, KE, content heads | **pool, tenant-free** | contains no tenant data by construction: a tenant-triggered live fetch enters the shared head only if public, not noindex, and not tenant-private (`14_B3` D7, D11). Under residency or ZDR, more restrictive (D6, D7) |
| Request path (gateway, serving, model plane) | pool | per-tenant admission (B1 D7) + fair queueing in H2 and the GPU read pool; per-tenant concurrency caps |
| Job store, events, Webset items, monitors, webhooks | pool storage, **tenant-keyed rows** | the `team_id` is the leading key component of every primary key; all access goes through a repository layer that takes a TenantContext, not a `team_id` argument; per-team envelope encryption |
| Idempotency store | pool | key scoped `(team_id, route, key)` (B1 D8) |
| Result cache | pool | cache identity includes tenant scope whenever the response can differ by tenant: data class, region, plan-gated fields, tenant-private overlay (DI-133). Pure public-web responses for standard tenants may share an entry, keyed by the normalised request + read set; **billing still applies in full** (B1 D6) |
| Live-fetch coalescing | pool | coalesced on (URL, fetch profile) within 60 s, **never across regions or data classes** (REQ-B1-19) |
| Continuation tokens | — | bound to tenant and region, integrity-protected, never authorising (INV-14) |
| Tenant-private corpora (C3, Q-33 ⚑) | **silo** segments in a pooled engine | per-tenant index segments listed in a tenant overlay manifest, never in the public release; read set extended with the overlay id; cache entries for overlay reads are tenant-keyed; separate DEK |
| Logs, traces | pool | content classes filtered per data class (D6); tenant id as a dimension; raw queries never in traces for anyone (DI-133) |

**Why per-tenant envelope encryption in a pool?** It turns the hardest isolation promise into a key-management operation, in two ways:
- "delete this team's data everywhere, including backups" becomes destroying a DEK (crypto-shredding);
- a cross-tenant read through a bug in a repository layer yields ciphertext the caller's context cannot unwrap.

The KMS is called once per DEK per process, then cached. The cost is the KMS round trip on a cold DEK, plus a few percent of CPU for AES-GCM on job-store payloads, which are small next to LLM-bound job steps.

**Noisy neighbours.** The Builders' Library frames fairness as making "every client in a multi-tenant system ... a single-tenant experience". It notes that an abrupt rise in aggregate load "is most likely driven by a single tenant", so quotas must be per tenant and enforced in layers (F12). J1 owns the edge layer. J2 requires the inner layers to use the same tenant identity:
- H2's per-tenant share of shard RPCs;
- I4's per-team active-run cap (50, REQ-B1-44);
- the read-pool GPU scheduler's per-tenant weight.

A tenant is then throttled at whichever layer it saturates first, and a deep-heavy tenant cannot consume the reranker pool through a small QPS share.

### 5.7 Data-handling classes (CT-J2-03)

| Class | Who | Features removed (refused with the B1 status) | Content retention |
|---|---|---|---|
| `standard` | default | none | logs and traces hold **no raw content** (hashes only); job store per product retention; events 60 days (Websets) |
| `zdr` | per team (Growth/Enterprise-like plans); **default for every residency team** (F4) | Websets (403); Agent `previousRunId`, stored events and replay; non-ZDR-eligible Connect providers (F2, Exa ZDR page); HD-8 write-back | none past the request, except (i) the exact-repeat result cache with TTL ≤ 60 s (B1 §4.13), and (ii) a terminal job output, kept encrypted until it is first retrieved or for ≤ 1 h after completion, whichever is first (PROPOSED), then crypto-shredded |
| `hipaa_like` (C3) | per request on enabled teams | live fetch, LLM summaries, non-cache tiers (B1 §4.13; Exa HIPAA page via 03_A3 F35) | as `zdr` |

**What every class retains**, as Exa does: `userIdentifier`, metering units, request id, timestamps, status, and abuse-review metadata (a classifier verdict plus a content hash, never the content; D10).

**Enforcement has three layers, and the first one is the guarantee:**
1. **Emit-time filtering.** The logging, tracing and event libraries take the TenantContext and the content-class table (§5.2). For `zdr` they drop content-class fields. For every tenant they hash `query` before it enters a trace. Sinks never see the bytes, so no sink-side scrubber is trusted.
2. **Sink registry.** Every sink registers its maximum retention and the content classes it accepts. The emit library refuses to send a field to a sink that does not accept its class. An unregistered sink receives nothing tagged.
3. **Audit.** A canary test runs continuously in every region. It sends a ZDR-team request whose query and URL contain unique random tokens, then scans every registered sink, the object-store prefixes and the backups index for the tokens after the request completes. Any hit pages K3 and fails the release gate (REQ-J2-08).

**Demand aggregates (CT-018) and ZDR.** CT-018 already carries "no raw queries". J2 adds two rules:
- **ZDR teams contribute only content-free counters.** These are per-class request counts. They contribute no URL or entity demand, because a URL a tenant asked for is request content.
- **Standard teams' URL demand** enters CT-018 only as k-anonymous aggregates: a URL counted once at least k distinct teams requested it, with k PROPOSED ≥ 3.

The cost is that EU and ZDR traffic do not steer recrawl priority. That is accepted (q-candidate 2).

### 5.8 Residency as a serving variant (HD-10)

**Team region.** A team's region is fixed at creation and never changes. Exa states exactly this: "A team's region is set when the team is created and doesn't change" (F4). Migration means a new team in the new region with new keys, and nothing is moved.

**The region-local data plane.** Each region has its own endpoint, with TLS terminated in-region (F4) and the region bundle (§5.2). The key-directory replica holds hashes for every key (identity metadata is allowed to cross), so each gateway answers locally:
- an unknown key → 401;
- a key whose `region ≠` this region → `403 REGION_MISMATCH`;
- a feature outside the region bundle → 403 `FEATURE_NOT_IN_REGION`, refused before metering.

Exa: "If a feature isn't available in the EU yet, we refuse the request before it's metered. We never serve it from another region" (F4).

**Every response carries** `x-<P>-region` and `x-<P>-processing-region` (B1 §5.5). Read-set tokens, cursors and pins are region-scoped (INV-10).

**Home-region control plane.** Key create, rotate and delete are written in the home region (HD-10: one write region). They reach the regions through CT-J2-04 under the 60 s bound. During a home-region outage, regions keep serving existing keys, but rotation and creation are unavailable (NFR-6). This is the deliberate cost of not running a multi-master directory.

**The CF-J2-1 resolution: live-fetch write-back for pinned tenants.** `14_B3` D14 says a read region's live fetch "writes observations back to the home region through the observation feed". For a region-pinned tenant, that ships fetched page content out of the region. It contradicts INV-10 ("fetched pages never leave its region") and Exa's disclosure ("the page contents all stay in the EU", F4).

**Decision (D7):** for region-pinned tenants, live-fetch results are written only to a **region-local content cache** with the head's TTL rules. They are never written back to the home observation layer, and they do not feed CT-018.

Public pages are still crawled. The home crawler fetches them on its own schedule, under its own crawler identity (HD-11), with no causal link to the tenant's request. The cost is a cold EU cache for long-tail URLs, which the region-local cache amortises. K2 and C6 must amend D14's write-back clause for pinned tenants (Register deltas: Conflicts).

### 5.9 Abuse prevention (thin)

| Threat | Layer | Mechanism | Tier |
|---|---|---|---|
| Sanctioned-region access | edge | geo-block before the API. Exa blocks at the WAF, and a non-JSON block page is possible (03_A3 F35; F4 security page). Ours returns the JSON envelope `403 REGION_BLOCKED` from the edge where the edge can, so SDKs parse it | C0 |
| Credential stuffing / guessing | edge | checksum rejects random keys without a lookup; per-IP limiter on 401s; local negative cache | C0 |
| Credit farming (free signup credits; Exa: "New accounts start with free credits", F2 MCP page) | signup | grant tied to a verified email domain plus one more signal (payment method or phone), per-signal grant caps, velocity rules on signups per network; the grant is small and only the first is free | C1 |
| Prohibited content (CSAM) | serving (H1 classifier hook) + live fetch | `403 PROHIBITED_CONTENT`, never retried, unbilled; strike counter on team standing; `warned` → dashboard banner; `blocked` → `403 TEAM_BLOCKED` on every key, while owners can still sign in (Exa's policy, F5) | C0 hook; C1 escalation |
| Leaked keys | key format + intake | prefix + checksum for pattern scanners; a signed intake endpoint for secret-scanning partners, verifying the scanner's signature over the raw body (GitHub signs with ECDSA P-256, F9); on a verified public match: key → `exposed`, owner notified, revoked after a short grace (D9) | C1 |
| Live fetch as an anonymous scraper | C6 + J2 | per-tenant live-fetch quota (fetches/min) on top of C6's per-host budget; robots honoured for user fetch per C3/C6 policy | C0 (C6) / C1 (quota) |
| Webhooks as an SSRF or amplification vector | I4 dispatcher | the same SSRF guard as Contents (REQ-B1-40) at registration and at every delivery; redirects not followed (B1 F8); per-team endpoint cap | C1 |
| MCP DNS rebinding / drive-by | adapter | `Origin` validation (F6); no keyless tier | C1 |
| Polling floods | gateway | the per-team abuse ceiling on exempt GETs (B1 D7) | C0 |

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 Binding the tenant context once

**Mechanism.** The gateway resolves the credential in the local directory replica (an in-memory map from `hmac(secret)` to the record). It builds the TenantContext and signs it with a region key whenever it crosses a process boundary, or uses mTLS-attested metadata. Services accept the context only from the gateway or from the job runtime, never from a client header. The job runtime persists the context *as of job creation* with the job. Each tool call re-validates `standing` and key `state`, so a job created by a key revoked later stops at its next step. It does not run to completion.

**Invariant (INV-J2-a, proposed): tenant confinement.** Every tenant-scoped read or write is keyed by the `team_id` of exactly one TenantContext bound at ingress, or persisted at job creation and revalidated per step. No tenant-scoped key is constructible without one: cache, cursor, idempotency, coalescing, job, webhook, log partition.

**Why revalidate per step.** An Agent run can last 3 hours (`maxDurationSeconds` up to 10,800, B1 §4.5). Binding the key's validity only at creation would let a revoked key keep spending for hours, which violates NFR-2 and INV-6, since the owner could no longer stop spend. The cost is one local map lookup per step.

**Revocation propagation.** The home control plane writes the change and advances a monotone **directory epoch**. It publishes the delta, which every gateway applies in epoch order. Gateways also pull when their epoch is more than 30 s old. A gateway whose replica is more than 60 s behind fails closed for state-changing admin operations and raises an alarm. For data-plane reads it keeps serving existing keys, accepting a bounded staleness: availability over a tighter revocation bound during partitions. This is decision D1's switch condition.

### 6.2 ZDR as a type-level property

**Mechanism.** §5.2 and §5.7. The content-class table is generated, the emit libraries consult it, and the sink registry gates delivery.

**Invariant (INV-J2-b, proposed): retention class dominates sinks.** No field of content class `content` produced for a request reaches any sink whose retention exceeds the request's data class allowance. Removal (INV-4) still dominates every retained output.

**Why not scrub at the sinks?** Sinks multiply: logs, traces, error trackers, queues, dead-letter queues, analytics, backups. A scrubber per sink has to be right N times. Filtering at emission has to be right once, and the audit tests the union. The residual risk is code that writes bytes without the emit library, such as a raw debug print or a crash dump. Two mitigations: a lint bans raw logging in services, and crash dumps go to a registered sink with a 0-day content allowance under ZDR.

### 6.3 Residency without fallback

**Mechanism.** §5.8. Three checks run in order at the receiving region: key region, region bundle, then the data class implied by the region. All three run before admission and metering. Tokens are region-scoped.

**Invariant.** INV-10, plus INV-8: fail loud, residency is never failed over.

**The subtle failure: a client follows a DNS failover to another region.** The key's region does not match, so the request is a 403, which is the intended outcome. Exa makes the same point: "If a client is misconfigured, the request fails instead of quietly failing over to the US" (F4). The SDK surfaces it as a non-retryable error naming the right endpoint.

### 6.4 MCP: a stateless adapter, durable runs

**Mechanism.** §5.4.

**Invariants:**
- INV-19 (run-id-first);
- INV-16 (one run per logical call, via the derived idempotency key);
- **INV-J2-c (proposed): no token passthrough.** A credential presented to an adapter never reaches the core API. The core sees only an internal principal derived from it.

**Why stateless.** The 2026-07-28 revision removed protocol sessions and the GET stream (F6). A stateful adapter would need sticky routing and session storage the protocol no longer asks for. With durable state only in I4, an adapter instance can die mid-call: the client's retry reaches another instance, and the idempotency key or `runId` reconnects it to the same run.

### 6.5 One spec, many artefacts

**Mechanism.** §5.2.

**Invariant.** INV-18 (wire compatibility in `compat`), extended to the claim that *every* developer surface is generated from the same source, so drift between SDK, MCP, gateway and docs (RK-016) is a build failure.

**Why generation pays here.** Exa's own artefacts drift:
- the GitHub `openapi-spec` repo lags the docs-hosted spec (09_A8 F16);
- the SDKs add a content default the wire lacks (09_A8 F5);
- the MCP adapter strips an internal field the API leaks (09_A8 F14).

The clone avoids each by construction. The generated code is checked in and diffed in review, so generation does not hide changes.

### 6.6 Leaked keys

**Mechanism.** §5.9 and D9.

**Invariant.** INV-6 (a durable owner can stop spend): an exposed key is the case where a stranger spends the owner's budget.

**Decision.** Quarantine, then revoke. The key moves to `exposed` and keeps working for 1 h (PROPOSED). The owner is notified on the dashboard and by email, so they can rotate with a grace period and avoid an outage. After that the key is revoked automatically. `budgetCents` and `rateLimit` still cap the damage window.

**Switch when:** spend on the key rises sharply after exposure, or the match source is a public package. Then revoke immediately. The finding that shapes this: Exa's secrets are typed as UUIDs in its own admin spec (F3). A UUID has no product prefix, so pattern scanners cannot attribute it to Exa with precision. GitHub recommends "a uniquely defined prefix", "high entropy random strings" and "a 32-bit checksum" (F9), and the clone's key format follows that.

---

## 7. Decisions

### D1 — Bind one TenantContext at ingress; replicate the key directory to every region; revalidate per job step
**Decision:** §6.1. A whole-directory in-memory replica per region (hashes only), a monotone epoch, push plus pull, a 60 s revocation bound, and revalidation at every durable job step.
**Options considered:** (a) a central auth service called per request; (b) self-contained signed tokens (JWT-like) as API keys; (c) the replicated directory (chosen).
**Why not the others:** (a) puts a cross-region RPC on the 600 ms lite p99, and it makes read regions depend on the home region for every request (violates NFR-6). (b) cannot be revoked before expiry without a deny list, which is the directory again. Long-lived bearer JWTs also leak claims.
**Invariant:** INV-J2-a; INV-6.
**Failure mode:** a stale replica accepts a revoked key for longer than 60 s during a partition. *Mitigation:* the epoch-age alarm; admin writes fail closed; `budgetCents` bounds spend.

### D2 — One OpenAPI source with vendor extensions generates every developer surface
**Decision:** §5.2.
**Options considered:** (a) hand-written SDKs and MCP tools; (b) code-first, with the spec emitted from server code; (c) a spec-first single source with generation (chosen).
**Why not the others:** (a) is the drift Exa exhibits (§6.5). (b) ties the contract to one server language before X3 (Q-7). It also makes the `compat` diff against Exa's spec a post-hoc check rather than a design input.
**Invariant:** INV-18; INV-J2-b depends on the content-class extension.
**Failure mode:** generator bugs ship to every surface at once. *Mitigation:* the conformance suite runs against the generated SDKs and the MCP adapter on every change.

### D3 — A bridge isolation model: tenant-free pools for shared data, tenant-keyed rows plus per-team envelope encryption for tenant data, silo segments for private corpora
**Decision:** §5.6.
**Options considered:** (a) a full silo per tenant; (b) a pure pool with row-level tenant ids only; (c) the bridge (chosen).
**Why not the others:** (a) would replicate a 10¹¹-document index per tenant, which is absurd. (b) leaves deletion and cross-tenant-bug blast radius to application code alone.
**Invariant:** INV-J2-a; INV-14; INV-4 (removal reaches tenant stored outputs; OQ-064 stays open).
**Failure mode:** a shared result-cache entry keyed without tenant scope serves one tenant's plan-gated or overlay result to another. *Mitigation:* the cache key is built only by a function that takes the TenantContext and the response's dependency set (data class, region, plan-gated fields, overlay). A property test asserts that two contexts which differ in any of those never share a key.

### D4 — MCP: a stateless adapter; the request and the run are separate lifetimes; a stream close never cancels a run
**Decision:** §5.4, steps 1–7.
**Options considered:** (a) the MCP call *is* the run, so a stream close cancels it (the literal reading of the MCP cancellation rule); (b) a stateful adapter holding sessions and replaying events; (c) separate lifetimes with an explicit cancel action (chosen).
**Why not the others:** (a) makes every client timeout cancel paid research, and MCP clients do time out. (b) needs sessions the 2026-07-28 revision removed (F6), plus sticky routing.
**Invariant:** INV-19, INV-16, INV-6 (a run continues only within its reserved budget).
**Failure mode:** orphaned runs that nobody resumes keep spending. *Mitigation:* the budget is reserved at creation and capped (B1 §4.5). The MCP default effort is `low` (09_A8 F15). An optional adapter policy `cancelIfUnresumedAfter` (PROPOSED default off) lets connector owners opt in.

### D5 — No token passthrough: MCP OAuth tokens are exchanged for an internal principal at the adapter
**Decision:** §5.4.
**Options considered:** (a) forward the MCP token to the API; (b) make the API itself an OAuth resource server accepting MCP tokens; (c) an exchange at the adapter (chosen).
**Why not the others:** (a) is forbidden by the spec (F7). (b) gives the core API two auth models, and Exa deliberately keeps its API key-only: "The Exa API authenticates with API keys and does not publish OAuth metadata" (F1).
**Invariant:** INV-J2-c.
**Failure mode:** the internal principal outlives the grant. *Mitigation:* principal lifetime ≤ 5 min (PROPOSED), and grant revocation flows through the CT-J2-04 epoch.

### D6 — Data-handling classes enforced at emission, with a sink registry and a canary audit
**Decision:** §5.7, §6.2.
**Options considered:** (a) per-sink scrubbing; (b) separate ZDR infrastructure (a parallel stack); (c) emission-time filtering plus a registry plus an audit (chosen).
**Why not the others:** (a) is "right N times" (§6.2). (b) doubles operations, and Exa's ZDR shape is feature removal on shared infrastructure, not a separate stack (F2).
**Invariant:** INV-J2-b; INV-10 for residency teams (ZDR by default).
**Failure mode:** a new sink bypasses the emit library. *Mitigation:* the raw-logging lint; the canary audit as a release gate.

### D7 — Residency: immutable team region, a region-local key check, a region bundle allow-list, refusal before metering, no live-fetch write-back for pinned tenants
**Decision:** §5.8.
**Options considered:** for the key check, (a) route every key lookup to the home region, or (b) a per-region directory replica (chosen). For write-back, (a) keep `14_B3` D14's write-back to the home region, (b) write back only URL pointers and let the home crawler refetch, or (c) no write-back and a region-local cache (chosen).
**Why not the others:** a home lookup puts a transatlantic RPC on every EU request, and it fails when the home region does. Write-back (a) moves page content out of the region (INV-10). Write-back (b) moves the tenant's request URLs out of the region, which is request content under D6.
**Invariant:** INV-10, INV-8.
**Failure mode:** the region-local cache serves a page that a removal suppressed. *Mitigation:* the region-local cache is an INV-4 enforcement point with the same deny-epoch freshness rule as heads (`14_B3` D11), and it fails closed when the epoch is stale.

### D8 — Admin surface on its own host with service keys; the dashboard is a pure client; no secrets in URLs
**Decision:** §5.5.
**Options considered:** (a) admin operations on the data-plane API with any key; (b) a dashboard-only private backend; (c) a separate admin API with service keys, and the dashboard as its client (chosen).
**Why not the others:** (a) lets any leaked data-plane key create new keys, so persistence survives rotation. (b) creates a second, untested authorisation path.
**Invariant:** least privilege; INV-J2-c in spirit (one auth path per surface).
**Failure mode:** a service-key leak. *Mitigation:* the same leak detection (D9) with a distinct prefix (`<p>_svc_`), and immediate revocation, with no quarantine.

### D9 — Key format with a prefix, region hint and checksum; HMAC storage; quarantine-then-revoke on a verified leak
**Decision:** §4, §6.6.
**Options considered:** for format, opaque UUIDs (Exa's current format, F3) versus a prefix plus checksum (chosen). For storage, a slow password hash versus a keyed fast hash (chosen). For leaks, notify only, revoke immediately, or quarantine then revoke (chosen).
**Why not the others:** UUIDs cannot be attributed by scanners (F9). A slow hash adds tens of milliseconds per request with no gain on ≥ 160-bit random secrets. Notify-only leaves spend exposed. Immediate revocation causes outages for owners who leaked a key into a public repository but still run it in production.
**Invariant:** INV-6.
**Failure mode:** a false-positive leak report revokes a healthy key. *Mitigation:* the scanner's signature is verified, and the match must hit the directory (the checksum plus HMAC lookup) before any state change.

### D10 — No keyless tier; abuse-review metadata survives ZDR as hashes and verdicts only
**Decision:** §5.9.
**Options considered:** (a) a per-IP free tier like Exa's MCP (09_A8 F14); (b) none (chosen, as B1 already ruled). For evidence: (i) retain refused content for review, (ii) retain nothing, or (iii) retain a hash plus verdict plus timestamp (chosen).
**Why not the others:** (a) is an unattributed abuse surface outside INV-6. (i) breaks ZDR. (ii) makes escalation to `TEAM_BLOCKED` unauditable.
**Invariant:** INV-6, INV-J2-b.
**Failure mode:** a legal reporting obligation requires more than a hash. *Mitigation:* K3 owns the legal analysis (q-candidate 3), and the hook can capture under legal hold if K3 rules so.

---

## 8. Trade-offs and alternatives (by mechanism)

### 8.1 Gateway and auth placement
- **A managed API-gateway product** gives per-key throttling and usage plans for free. It cannot express our per-class admission with queue-before-reject (B1 D7), region bundles or data-class validation without custom authorisers on every request, so the custom logic ends up in a plugin anyway.
- **An edge proxy with a plugin runtime** keeps the hot path in one process and suits local directory replicas.
- **A custom gateway service** gives full control and costs us the operations burden.

The choice is deferred to X3 (Q-7). The contract that matters is that the gateway can hold the directory in memory and run the validation tables in-process.

### 8.2 OAuth authorisation server
- **Build:** small surface (the authorisation code flow with PKCE, CIMD, RFC 8414/9728 metadata, ID-JAG exchange), and security-critical.
- **Buy** a hosted identity provider. Its token-exchange support for ID-JAG must be checked, since Okta is the only IdP Exa supports for EMA today (F3).
- **Self-host an OSS identity server.**

The recommendation for C2 is to buy or self-host, never hand-roll. Exa runs its own authorisation server host (`auth.exa.ai`, F1). Whether it is built or bought is UNKNOWN.

### 8.3 SDK generation
- **Open-source multi-language generators**: free, uneven idiomatic quality, retries and pagination usually hand-added.
- **Commercial SDK generators**: idiomatic code with retries, pagination and SSE, at a licence cost.
- **Hand-written SDKs**: best ergonomics, worst drift.

Exa's SDKs look hand-maintained, with generated-looking types: Pydantic models with `extra: allow`, and helpers (09_A8 F6). We generate the transport and the models, and hand-write the helpers.

### 8.4 Key storage
- **HMAC-SHA256 with a KMS-held pepper** (chosen): microseconds per check, and resistant to an offline dump without the pepper.
- **A slow password hash**: unnecessary for ≥ 160-bit random secrets, and a CPU-DoS vector at 10⁴ req/s.
- **Plain SHA-256**: fine for entropy, but a database dump allows confirming candidate leaked keys offline. The pepper removes that.

### 8.5 Versioning
**Stripe's mechanism** (F13): an account is pinned to a dated version on its first request; a `Stripe-Version` header overrides; responses are built at the current version and "walked back" through version-change modules.
- Pro: breaking changes stay possible without major versions.
- Con: every change must be expressible as a transform, plus per-account version state.

**B1 D14's mechanism:** additive-only changes inside `compat`/`extended`, dated beta tokens, `Deprecation`/`Sunset`, and 410 with a replacement.

We adopt D14 for C0–C2 and reserve a `<P>-Version` header. Switch to Stripe-style transforms the first time a non-additive change to a GA field is unavoidable. Exa today uses dated beta tokens (`Exa-Beta: …-2026-08-28`) and has no account-pinned versions visible in its docs (09_A8 F14; B1 F9).

### 8.6 Tenant isolation
Silo, pool and bridge per the SaaS Lens (F11). The bridge is chosen (D3). The alternative for C3 private corpora is a **separate engine instance per enterprise tenant**: the strongest isolation and simplest compliance story, at the cost of a minimum footprint per tenant. Keep it as an enterprise option above a size threshold, with segments in the shared engine below it.

### 8.7 How Exa appears to do it (labelled, dated)
- **DOCUMENTED** (2026-11-29 fetch). The API is key-only, while the MCP server is an OAuth protected resource with its own authorisation server; keyless MCP is rate-limited; EMA through Okta XAA exists (F1, F2, F3). The admin API sits on a separate host with service keys, stable `publicId`s and a 180-day usage lookback (F3). ZDR removes features. HIPAA is cache-only. Content policy escalates warned → blocked (F2, F5).
- **DISCLOSED** (EU blog, 2026-11-13). The index is replicated, inference runs regionally, Contents are fetched via EU endpoints, refusal comes before metering, keys are region-locked, the team region is immutable, ZDR is the EU default, and residency rules are "checked in code review" with monitoring (F4).
- **UNKNOWN.** How Exa isolates tenant data in its job stores; whether it encrypts per tenant; how revocation propagates; how leaked keys are detected.

---

## 9. Failure modes and drills

| # | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| FD-1 | Partition a read region from the home control plane for 10 min | directory epoch age > 30 s alarm; admin writes refused | keep serving existing keys; on heal, apply the epoch backlog in order; report revocations applied late, with their lag | INV-J2-a, NFR-6 (NFR-2 breach disclosed) |
| FD-2 | Revoke a key while it has a 2 h Agent run in flight | the next step's revalidation fails | the run stops with stop reason `credential_revoked` (extended), the reservation settles, no further spend | INV-6, INV-J2-a |
| FD-3 | Ship a new trace span that includes `query` raw | canary audit finds the token in the trace sink | fail the release gate; purge the sink's retention window; post-incident: add the field to the content-class table | INV-J2-b |
| FD-4 | Misroute an EU key to the US endpoint (DNS failover) | `REGION_MISMATCH` rate alarm per team | none needed server-side: refused before metering; the SDK error names the EU endpoint | INV-10, INV-8 |
| FD-5 | Kill the MCP adapter instance during an `agent_run` call, before the run id is returned | client sees a dropped stream; adapter error rate | client retries the same call; idempotency key replays the original run; no duplicate in I4 | INV-16, INV-19 |
| FD-6 | Post a valid key into a public repository (test account) | secret-scanning intake event; directory hit | key → `exposed`, owner notified, auto-revoke at 1 h; spend on the key graphed | INV-6 |
| FD-7 | A cache-key regression drops the plan-gated dimension | the property test (D3) in CI; in production, a cross-tenant diff sampler on cache hits | disable shared entries (tenant-key everything) via flag; flush; fix | INV-J2-a |
| FD-8 | A suppression arrives while the EU region-local live-fetch cache holds the page | deny-epoch lag metric per enforcement point | the cache is an enforcement point; it fails closed on a stale epoch | INV-4 |

---

## 10. Evolution (v0 → design point)

- **v0 (S0, one region, `standard` only).** Keys with HMAC storage and the prefix format. Directory in the gateway's memory, loaded from the job-store database. The TenantContext passed in-process. The OpenAPI source generating `compat` and `extended` plus the gateway validation tables. No MCP and no dashboard: keys come from a CLI against the admin API. The content-class extension exists from day one, because retrofitting it is the expensive part.
- **C1.** Generated SDKs, the MCP adapter (API-key auth), the dashboard (keys, usage, credits), ZDR with the sink registry and canary audit, content-policy escalation, the leaked-key intake, webhook SSRF.
- **C2 (design point).** The second region: directory replication, region bundles, refusal before metering, region-local caches (D7). MCP OAuth with CIMD and RFC 9728 metadata.
- **C3.** Organizations with SSO, directory sync and enterprise-managed MCP auth. Tenant-private corpora as silo segments with overlay manifests. The HIPAA-like profile. Members and roles.
- **Deliberately not at any tier:** a keyless tier; multi-master key management; per-tenant full index stacks below an enterprise size threshold; a consumer UI.

---

## 11. Invariants upheld

| Invariant | How J2 upholds it |
|---|---|
| INV-4 removal dominates | region-local caches and ZDR job-output holds are enforcement points (D7, §5.7); OQ-064 remains for stored job outputs |
| INV-6 budget ownership | every principal (key, OAuth grant, EMA member) resolves to one team; per-step revalidation (D1); quarantine-then-revoke on leaks (D9); no keyless tier (D10) |
| INV-8 fail loud | region and data-class refusals are explicit 403/400 before metering; never a silent fallback (D7) |
| INV-10 region confinement | immutable team region; local key check; region bundles; no write-back for pinned tenants (D7) |
| INV-14 stable continuation | tokens bound to tenant and region; never authorising |
| INV-16 exactly-once effects | MCP per-call idempotency keys (D4) |
| INV-18 wire compatibility | `compat` bundle diffed against the pinned Exa spec (D2) |
| INV-19 run-id-first | MCP `agent_run` relies on it (D4) |
| **INV-J2-a** (proposed) tenant confinement | D1, D3 |
| **INV-J2-b** (proposed) retention class dominates sinks | D6 |
| **INV-J2-c** (proposed) no credential passthrough | D5, D8 |

---

## Findings (evidence for the design above)

### F1 — Exa's API is key-only; its MCP server is an OAuth protected resource with a separate authorisation server and three modes
**Claim:** `auth.md` lists three hosts (API, MCP, `auth.exa.ai`). It states "The Exa API authenticates with API keys and does not publish OAuth metadata". The MCP server publishes protected-resource metadata `{resource, authorization_servers: [auth.exa.ai], scopes_supported: [mcp:tools], bearer_methods_supported: [header]}`. Clients register via `registration_endpoint` or a Client ID Metadata Document and use PKCE S256. MCP modes are OAuth (`?login`), API key, and no credentials (rate-limited search and fetch, without `agent_run`). Keys can also be provisioned through Stripe Projects, and x402 covers `/search` and `/contents`.
**Status:** VERIFIED (documentation; not probed)
**Evidence class:** E2
**Evidence:** https://exa.ai/auth.md
**Retrieved:** 2026-11-29T23:05:52Z
**Implication for the spec:** D5 (one auth model per surface; exchange at the adapter); §5.4 auth table; the agent-readable `auth.md` pattern in §5.2 item 7.
**Outline delta:** EXTENDS 03_A3 F2 and F33 (metadata shape, CIMD registration, Stripe provisioning).

### F2 — The docs index, the MCP page and the ZDR page: the raw OpenAPI is the source of truth; MCP tools and auth; ZDR removes features
**Claim:**
- `llms.txt` says "The OpenAPI specs at …/exa-spec.yaml and …/team-management-spec.yaml are the source of truth for request and response schemas".
- The OpenAPI page adds that generated reference pages "may omit recipes, migration notes, and recommended defaults".
- The MCP page lists four tools (`agent_run` only with OAuth or a key), `?tools=` replacing the defaults, a local npm package and an `mcp-remote` bridge, and "New accounts start with free credits".
- The ZDR page: Growth and Enterprise, per team; available on Search, Contents, Agent and Answer, not Websets; on Agent, `previousRunId` is unavailable and Connect providers are restricted to ZDR-eligible ones.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:**
- https://exa.ai/docs/llms.txt (fetched 2026-11-29T23:05:46Z);
- https://exa.ai/docs/admin/openapi-spec.md;
- https://exa.ai/docs/get-started/exa-mcp.md;
- https://exa.ai/docs/admin/security/zero-data-retention.md.

**Retrieved:** 2026-11-29T23:05:46Z–23:05:52Z
**Implication for the spec:** D2 (spec-first generation), §5.7 (the ZDR feature matrix), §5.9 (credit farming).
**Outline delta:** CONFIRMS 03_A3 F33 and F35, re-fetched.

### F3 — The admin surface: a separate host, service keys, stable `publicId`, a 180-day usage lookback, UUID-typed secrets, secrets accepted in paths, and EMA through Okta XAA
**Claim:**
- **Host and credentials.** The Team Management API is served at `https://admin-api.exa.ai/team-management` (OpenAPI 3.1.0). It "is enabled per team" and authenticates with "a service account API key … created from the Service keys tab".
- **`publicId`** is the "Stable identifier of the API key … It does not change when the key is rotated".
- **Secret format.** The deprecated `id` field is "Same value as `secret`" and is typed `format: uuid`. Path parameters accept "The key's current secret … for backward compatibility".
- **Usage.** `GET /api-keys/{id}/usage` returns `total_cost_usd` and a `cost_breakdown` by price. A `start_date` older than 180 days is a 400. "Cross-team access is not permitted". `group_by` "Has no effect on the response".
- **Teams.** Teams share the credit balance, plan and keys. Organizations with SSO and directory sync are enterprise-only.
- **EMA.** Enterprise Managed Auth for MCP uses the issuer `https://auth.exa.ai`, the resource `https://mcp.exa.ai/mcp` and the scope `mcp:tools`. Okta is "the only identity provider supported today". It "never creates accounts". "Usage … bills to the member's Exa team".

**Status:** VERIFIED (documentation and spec text). The runtime key format was not probed.
**Evidence class:** E2
**Evidence:**
- https://exa.ai/docs/team-management-spec.yaml (fetched 2026-11-29T23:07:43Z; lines 105–120, 182–187, 237–238);
- https://exa.ai/docs/reference/team-management/get-api-key-usage.md;
- https://exa.ai/docs/admin/team-management.md;
- https://exa.ai/docs/admin/mcp-enterprise-managed-auth.md.

**Retrieved:** 2026-11-29T23:05:52Z; 2026-11-29T23:07:43Z
**Implication for the spec:** D8 (separate admin host and service keys; never secrets in URLs); D9 (prefix format instead of UUIDs); CT-J2-06 (180 days); EMA at C3.
**Outline delta:** EXTENDS 11_B1 F11 and §4.13 (service keys, admin host, `publicId`, lookback, EMA).

### F4 — Exa's EU residency design, in its own words
**Claim:** The EU post, dated 2026-11-13, says:
- data is "stored and processed in AWS Stockholm (eu-north-1)";
- "We replicated our main web index into the EU", and "API routers, vector databases, inference, rerankers and highlights services all run on our own GPUs in Stockholm";
- "Contents are retrieved from the EU and fetched via EU endpoints", and "the page contents all stay in the EU";
- "TLS connections to api.eu.exa.ai are terminated only in EU data centers";
- "An EU team's API key works only on the EU endpoint and is refused everywhere else";
- "If a feature isn't available in the EU yet, we refuse the request before it's metered";
- "Every EU team runs with zero data retention by default";
- "Every residency rule is baked into our codebase and checked in code review. Monitoring alerts us if EU data ever shows up where it shouldn't";
- "Account and identity metadata and aggregated service metrics may be kept outside the EU";
- "A team's region is set when the team is created and doesn't change".

Benchmarks across the US and EU endpoints differed by ≤ 3 points, and the nearer endpoint saved "more than 100ms".
**Status:** VERIFIED (disclosure; the EU endpoint was not probed)
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/eu-data-residency (publication date 2026-11-13)
**Retrieved:** 2026-11-29T23:05:52Z
**Implication for the spec:** D7 in full; the identity-metadata boundary (NFR-5); the immutable team region; the CF-J2-1 resolution (no write-back of page contents out of the region).
**Outline delta:** CONFIRMS 03_A3 F36 and HD-10. EXTENDS them with TLS-in-region, the immutable team region, the metadata exemption and the monitoring practice. **CONTRADICTS `14_B3` D14**'s write-back clause for region-pinned tenants (CF-J2-1).

### F5 — Content policy: refusal tags, per-team review, warning then permanent block, and opaque user identifiers
**Claim:**
- A refused request returns `403` with `PROHIBITED_CONTENT` ("Other requests from your team are served") or `TEAM_BLOCKED` ("every request with its API keys is refused"), and the instruction "Do not retry a refused request".
- Exa "reviews refused requests by team". Repeated violations produce a dashboard warning and may lead to permanent revocation. A blocked team's members can still sign in.
- Integrators should send an opaque, hashed `userIdentifier`.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** https://exa.ai/docs/reference/content-policy.md
**Retrieved:** 2026-11-29T23:05:52Z
**Implication for the spec:** team standing (CT-J2-05); the escalation ladder (§5.9); D10 (review metadata survives ZDR). Per-team review needs a per-team record of refusals, which must be ZDR-compatible.
**Outline delta:** EXTENDS 11_B1 §4.13 (content policy) with the escalation semantics.

### F6 — MCP 2026-07-28: stateless Streamable HTTP, no protocol sessions, no resumable SSE, and a stream close cancels the request
**Claim:**
- The current revision, 2026-07-28, removed "the GET stream endpoint" and "protocol-level sessions".
- Each JSON-RPC message is its own POST, answered with JSON or a request-scoped SSE stream. All metadata, including client info and capabilities, travels in each request's `_meta` and is mirrored to headers such as `MCP-Protocol-Version`.
- "Closing the SSE response stream MUST be treated by the server as cancellation of that request". Progress notifications flow only on the request's own response stream.
- "Resumable SSE streams via `Last-Event-ID` are not supported".
- Servers "MUST validate the `Origin` header" (403 if invalid) and "SHOULD include the `X-Accel-Buffering: no` header".
- Implementations "SHOULD always enforce a maximum timeout, regardless of progress notifications".
- Earlier initialise-era revisions are handled by a backward-compatibility fallback.

**Status:** VERIFIED
**Evidence class:** E4 (protocol specification)
**Evidence:**
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.md;
- https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md;
- https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation.md;
- https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/progress.md.

(The `latest` URLs redirect to 2026-07-28.)
**Retrieved:** 2026-11-29T23:06:24Z
**Implication for the spec:** D4 (separate lifetimes; stateless adapter); §5.4 security items. Exa's adapter at v3.5.1 sends an `mcp-session-id` (09_A8 F14), which this revision makes protocol-meaningless.
**Outline delta:** CORRECTS 11_B1 §4.11's implicit assumption of an MCP session (`x-<P>-mcp-session-id`): demoted to optional client metadata. EXTENDS 09_A8 F15.

### F7 — MCP authorisation: OAuth 2.1, RFC 9728 discovery, RFC 8707 audience binding, CIMD preferred, and no token passthrough
**Claim:**
- Authorisation servers "MUST implement OAuth 2.1". MCP servers "MUST implement OAuth 2.0 Protected Resource Metadata (RFC9728)".
- Clients "SHOULD support" Client ID Metadata Documents, while Dynamic Client Registration "is deprecated and retained for backwards compatibility".
- The `resource` parameter (RFC 8707) "MUST be included in both authorization requests and token requests". Servers "MUST validate that access tokens were issued specifically for them as the intended audience".
- "MCP servers MUST NOT accept or transit any other tokens". "Access tokens MUST NOT be included in the URI query string". Authorisation "MUST be included in every HTTP request".
- An STDIO transport "SHOULD NOT follow this specification".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization.md
**Retrieved:** 2026-11-29T23:06:24Z
**Implication for the spec:** D5 (exchange, not passthrough); the C2 OAuth design; the API-key header mode stays a non-OAuth option for clients without OAuth, which is Exa's own practice (F1).
**Outline delta:** EXTENDS 11_B1 §4.11 (OAuth at C2) with the normative constraints.

### F8 — The MCP Enterprise-Managed Authorization extension: the IdP issues an ID-JAG, exchanged at the MCP authorisation server
**Claim:** The extension `io.modelcontextprotocol/enterprise-managed-authorization` makes "the organization's IdP … the authoritative decision-maker". The client exchanges its ID token for an "Identity Assertion JWT Authorization Grant, or ID-JAG", then exchanges the ID-JAG for an MCP access token. Revocation at the IdP takes "effect immediately across all MCP clients".
**Status:** VERIFIED (extension overview page; the full extension specification on GitHub was not read)
**Evidence class:** E4
**Evidence:** https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization.md
**Retrieved:** 2026-11-29T23:06:24Z
**Implication for the spec:** EMA at C3, reusing the D5 exchange path: the ID-JAG becomes another input to the same principal exchange.
**Outline delta:** EXTENDS 11_B1 §6 (a new C3 item).

### F9 — Secret-scanning partner programs: prefixed, high-entropy, checksummed tokens, and signed match payloads
**Claim:** GitHub's partner program scans public repositories and npm packages for registered secret formats and POSTs matches `{token, type, url, source}` to the provider's endpoint. It recommends "A uniquely defined prefix", "High entropy random strings" and "A 32-bit checksum". It signs payloads, verified with ECDSA NIST P-256 SHA-256 over the raw body using `Github-Public-Key-Identifier` and `Github-Public-Key-Signature`.
**Status:** VERIFIED
**Evidence class:** E4 (official documentation)
**Evidence:** https://docs.github.com/en/code-security/secret-scanning/secret-scanning-partnership-program/secret-scanning-partner-program
**Retrieved:** 2026-11-29T23:07:02Z
**Implication for the spec:** D9 (key format; the intake verifies signatures over the raw body).
**Outline delta:** EXTENDS 11_B1 §4.13 (key format, which was unspecified).

### F10 — OpenAPI 3.1's schema dialect is a superset of JSON Schema 2020-12, and the document supports top-level `webhooks`
**Claim:** The OAS 3.1.1 specification defines the Schema Object as "a superset of the JSON Schema Specification Draft 2020-12", with a `jsonSchemaDialect` field and a top-level `webhooks` map.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://spec.openapis.org/oas/v3.1.1.html
**Retrieved:** 2026-11-29T23:07:02Z
**Implication for the spec:** D2. One schema dialect for API schemas, `outputSchema` and webhook payloads (CT-B1-34), validated by stock tooling.
**Outline delta:** CONFIRMS 11_B1's OpenAPI-first stance.

### F11 — SaaS isolation vocabulary: silo, pool, bridge
**Claim:** The AWS Well-Architected SaaS Lens defines three models:
- **silo:** "tenants are provided dedicated resources", while still relying on "a shared identity, onboarding, and operational experience";
- **pool:** "tenants share resources";
- **bridge:** a "mixed mode", where "The regulatory profile of a service's data and its noisy neighbor attributes might steer a microservice to a silo model".

It calls crossing the isolation boundary "a significant and potentially unrecoverable event".
**Status:** VERIFIED
**Evidence class:** E4 (vendor architecture guidance)
**Evidence:**
- https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/silo-pool-and-bridge-models.html;
- https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/tenant-isolation.html.

(The tenant-isolation-strategies whitepaper URL redirected to the SaaS Lens landing page.)
**Retrieved:** 2026-11-29T23:07:02Z–23:07:43Z (the second fetch batch was not separately stamped)
**Implication for the spec:** D3 (bridge: pool for the public index, silo segments for private corpora).
**Outline delta:** EXTENDS Q-33's C3 design hook.

### F12 — Fairness in multi-tenant systems: per-tenant quotas, layered admission, cost-adjusted debiting
**Claim:** Amazon's Builders' Library article:
- "Fairness means that every client in a multi-tenant system is provided with a single-tenant experience".
- An abrupt aggregate load rise "is most likely driven by a single tenant", so quotas are enforced "at a per-tenant or per-workload granularity".
- Services use "multiple layers of admission control".
- Expensive calls get lower quotas, or are debited by "true request cost" after completion.
- Distributed admission splits the quota by fleet size, or uses consistent hashing to rate-tracker servers.

**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up)
**Evidence:** https://aws.amazon.com/builders-library/fairness-in-multi-tenant-systems/
**Retrieved:** 2026-11-29T23:07:02Z
**Implication for the spec:** §5.6 (every inner layer uses the same tenant identity). J1 owns the edge buckets. Cost-adjusted debiting matches B1's "agent-start costs 2 tokens".
**Outline delta:** CONFIRMS 11_B1 D7.

### F13 — Stripe's API versioning: dated rolling versions, account pinning on first request, and backward-walking change modules
**Claim:** Stripe's rolling versions are "named with the date they're released". "The first time a user makes an API request, their account is automatically pinned to the most recent version available", and a `Stripe-Version` header overrides. A response is built "at the current version", and the system "walks back through time and applies each version change module".
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up)
**Evidence:** https://stripe.com/blog/api-versioning
**Retrieved:** 2026-11-29T23:07:02Z
**Implication for the spec:** §8.5. Keep B1 D14 now. Reserve `<P>-Version` and the transform mechanism for the first unavoidable breaking change.
**Outline delta:** EXTENDS 11_B1 D14 (a named evolution path).

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (EU blog, 2026-11-13; F4): main index replicated into the EU, region-locked keys, refusal before metering, ZDR by default, immutable team region, residency rules checked in code review with monitoring.
> - **DOCUMENTED** (docs, fetched 2026-11-29; F1, F3): key-only API, OAuth only on the MCP server, a separate admin host with service keys, enterprise-managed MCP auth via the IdP.
> - **UNKNOWN**: tenant-data isolation inside job stores, revocation propagation, leaked-key detection.

---

## Open questions

- **OQ-J2-1 (J1 boundary).** J1's note did not exist at writing. This note assumes J1 owns key *verification* runtime, admission, metering and the error registry runtime, and J2 owns the tenant model, the context definition and the directory feed. X2 reconciles. *Hedge:* CT-J2-01/-04 are defined so either row can own the hot path.
- **OQ-J2-2 (CF-J2-1, q-candidate 1).** For region-pinned tenants, live-fetch write-back to the home observation layer is removed (D7). This amends `14_B3` D14. K2, C6 and the operator should confirm. The alternatives are a write-back of public-page content (which Exa's wording "page contents all stay in the EU" excludes for EU teams) or pointer-only write-back (which ships request URLs).
- **OQ-J2-3 (q-candidate 2).** ZDR teams contribute only content-free counters to CT-018, and standard teams' URL demand is k-anonymous (k ≥ 3). This reduces demand signal for C2's refresh portfolio. Accept the loss?
- **OQ-J2-4 (q-candidate 3).** Does content-policy evidence retention (a hash plus verdict) satisfy K3's legal obligations under ZDR, or must refused content be captured under legal hold? K3 decides. This note did not research the legal requirement.
- **OQ-J2-5 (q-candidate 4).** Leaked-key default: quarantine 1 h then revoke (D9), versus immediate revocation. Operator preference?
- **OQ-J2-6.** ZDR terminal job-output hold: "until first retrieval or ≤ 1 h" is PROPOSED. Exa's behaviour is UNKNOWN: its ZDR page lists Agent as available without stating output retention.
- **OQ-J2-7.** MCP backward compatibility. How many initialise-era revisions do we support, and for how long? Exa's adapter at v3.5.1 predates or straddles 2026-07-28 (09_A8 read the code, not the protocol version).
- **OQ-064 (carried).** Removal reach into tenants' stored job outputs. J2's encryption and holds do not settle it.

## Spec requirements emitted

1. **REQ-J2-01 (MUST, C0)** The gateway binds exactly one TenantContext (CT-J2-01) per request at ingress, from the credential only. Services reject a context not issued by the gateway or the job runtime. *Acceptance:* a test that forges a context header gets 401; the trace shows one binding per request.
2. **REQ-J2-02 (MUST, C0)** Every tenant-scoped storage key (job, event, item, idempotency, webhook, cursor, tenant-dependent cache entry, coalescing key) includes the `team_id` from the bound context, and access goes through an API that takes the context. *Acceptance:* a static check finds no tenant-store access taking a raw `team_id`; a cross-tenant fuzz test returns zero foreign rows.
3. **REQ-J2-03 (MUST, C0)** API key secrets use the format `<p>_<r>_<≥ 160-bit base62>_<crc32>`, are shown once, are stored only as `HMAC-SHA256(pepper_v, secret)`, and are never accepted in a URL path or query. *Acceptance:* key-lifecycle tests; a gateway test that a secret in a path is a 400 and is never logged.
4. **REQ-J2-04 (MUST, C0)** Key revocation, deletion, revoke-previous and team blocking take effect in every region within 60 s p99 (PROPOSED) via a monotone directory epoch (CT-J2-04). Durable jobs revalidate the key's state and the team's standing before each step. *Acceptance:* the revocation-latency test across regions; drill FD-2.
5. **REQ-J2-05 (MUST, C0)** One OpenAPI source generates the `compat` and `extended` bundles and the gateway validation tables. Every schema property carries `x-<P>-content-class`, and the build fails on a property without one. *Acceptance:* the CI lint; the `compat` diff against the pinned Exa spec (INV-18).
6. **REQ-J2-06 (SHOULD, C1)** SDKs and MCP tool schemas are generated from the same source, and SDKs report the bundle sha in `x-<P>-sdk-spec`. *Acceptance:* a drift test that regenerates from source and finds no diff; the K2 dashboard of SDK spec shas.
7. **REQ-J2-07 (MUST, C1)** Under the `zdr` data class, no `content`-class field persists past the request lifetime in any sink, except (i) the exact-repeat result cache with TTL ≤ 60 s and (ii) a terminal job output held encrypted until first retrieval or ≤ 1 h (PROPOSED). The features in §5.7 are refused with B1's statuses. *Acceptance:* the profile-by-option matrix; REQ-J2-08.
8. **REQ-J2-08 (MUST, C1)** A canary audit runs continuously in every region. It issues ZDR requests carrying unique tokens and scans every registered sink, object-store prefix and backup index. Any hit fails the release gate and pages. *Acceptance:* a seeded-leak test proves the audit detects a planted token.
9. **REQ-J2-09 (MUST, C1)** Sinks register `(id, region, max retention, accepted content classes)`. The emit libraries deliver a field only to sinks accepting its class under the tenant's data class. Raw logging that bypasses the libraries is lint-banned in services. *Acceptance:* a unit test with an unregistered sink receiving nothing tagged; the lint.
10. **REQ-J2-10 (SHOULD, C1)** The MCP adapter is stateless and implements §5.4 steps 1–7: idempotency key `H(team, client, JSON-RPC id, canonical args)`; run id first; a stream close cancels only the wait; explicit cancel via `action: "cancel"`; `Origin` validated. *Acceptance:* FD-5 (kill mid-call, no duplicate run); a stream-close test (the run continues); an `Origin` test (403).
11. **REQ-J2-11 (MUST, C2)** The MCP adapter never forwards client-presented OAuth tokens to the core API. It exchanges them for an internal principal with a lifetime ≤ 5 min (PROPOSED), validates audience per RFC 8707, and publishes RFC 9728 metadata. *Acceptance:* a test that the core API receives no `Authorization` header from the adapter; an audience-mismatch test.
12. **REQ-J2-12** — removed (Q-43(c), EU de-scope)
13. **REQ-J2-13** — removed (Q-43(c), EU de-scope)
14. **REQ-J2-14 (SHOULD, C1)** ZDR teams contribute only content-free counters to CT-018. Standard teams' URL demand enters CT-018 only when at least k distinct teams requested the URL (k ≥ 3, PROPOSED). *Acceptance:* a CT-018 producer test with one-team URLs absent.
15. **REQ-J2-15 (MUST, C1)** The admin API is a separate surface authenticated by service keys (`admin:*`) or dashboard sessions. Data-plane keys get 403 on it. The dashboard uses only public admin API operations. *Acceptance:* an authorisation matrix test; a check that the dashboard's network calls are all in the admin OpenAPI.
16. **REQ-J2-16 (SHOULD, C1)** The usage read model (CT-J2-06) serves per key × price × hour aggregates for 180 days, with no content. For residency teams, per-request lines stay in-region. *Acceptance:* a lookback test (> 180 days → 400); a residency test.
17. **REQ-J2-17 (SHOULD, C1)** A signed secret-scanning intake verifies the provider's signature over the raw body. On a directory hit it marks the key `exposed`, notifies the owner, and revokes after 1 h (PROPOSED), or immediately for service keys. *Acceptance:* FD-6; a forged-signature test with no state change.
18. **REQ-J2-18 (MUST, C0)** Team standing (CT-J2-05) drives `403 TEAM_BLOCKED` on every key. Refusals record only a classifier verdict, a content hash and a timestamp in every data class. *Acceptance:* the refusal fixture (REQ-B1-57); a ZDR test proving no refused content is retained.
19. **REQ-J2-19 (SHOULD, C1)** Tenant-scoped stores encrypt payloads under a per-team data key wrapped by a per-region master key. Deleting a team destroys its data key. *Acceptance:* a crypto-shred test proving a deleted team's job outputs are undecryptable from a backup.
20. **REQ-J2-20 (SHOULD, C1)** Result-cache keys are built only by a function of the request's normalised form, the read set and the TenantContext's response-dependency set. A property test asserts that contexts differing in data class, region, plan-gated fields or overlay never share a key. *Acceptance:* the property test; the FD-7 sampler in production.
21. **REQ-J2-21 (SHOULD, C1)** Webhook endpoint URLs pass the Contents SSRF guard at registration and at every delivery. Redirects are not followed, and endpoints are capped per team. *Acceptance:* SSRF fixtures (private ranges, metadata IPs, a redirect to private).
22. **REQ-J2-22 (MAY, C3)** Enterprise-managed MCP authorisation (ID-JAG exchange) maps an IdP-asserted member to their team through the same principal exchange as REQ-J2-11, and never creates accounts. *Acceptance:* an unprovisioned-member test that is refused.

## Register deltas

### Sources
- Exa — auth.md (hosts, OAuth metadata, auth methods) · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/auth.md · read
- Exa — docs index llms.txt · docs · exa.ai · E2 · undated · 2026-11-29T23:05:46Z · https://exa.ai/docs/llms.txt · read
- Exa — Exa MCP (install, auth modes, tools) · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/get-started/exa-mcp.md · read (re-fetch of S-051 family)
- Exa — Enterprise Managed Auth for MCP · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/mcp-enterprise-managed-auth.md · read
- Exa — Content Policy · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/reference/content-policy.md · read
- Exa — Security Overview · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/security/overview.md · read
- Exa — Zero Data Retention · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/security/zero-data-retention.md · read (re-fetch of S-055 family)
- Exa — Managing Your Team · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/team-management.md · read
- Exa — Get API key usage · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/reference/team-management/get-api-key-usage.md · read
- Exa — OpenAPI Specification page · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/openapi-spec.md · read
- Exa — Billing and Rate Limits · docs · exa.ai · E2 · undated · 2026-11-29T23:05:52Z · https://exa.ai/docs/admin/billing.md · fetched, not used beyond B1's reading (S-053)
- Exa — Team Management OpenAPI (3.1.0) · spec · exa.ai · E2 · undated · 2026-11-29T23:07:43Z · https://exa.ai/docs/team-management-spec.yaml · read (key schema sections)
- Exa — "Exa Search, now in the EU" · blog · exa.ai · E1 · 2026-11-13 · 2026-11-29T23:05:52Z · https://exa.ai/blog/eu-data-residency · read (re-fetch of S-024)
- MCP — Transports (2026-07-28) · spec · modelcontextprotocol.io · E4 · 2026-07-28 · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/specification/2026-07-28/basic/transports.md · read
- MCP — Streamable HTTP binding (2026-07-28) · spec · modelcontextprotocol.io · E4 · 2026-07-28 · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md · read
- MCP — Cancellation (2026-07-28) · spec · modelcontextprotocol.io · E4 · 2026-07-28 · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation.md · read
- MCP — Progress (2026-07-28) · spec · modelcontextprotocol.io · E4 · 2026-07-28 · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/progress.md · read
- MCP — Authorization (2026-07-28) · spec · modelcontextprotocol.io · E4 · 2026-07-28 · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization.md · read
- MCP — Enterprise-Managed Authorization extension (overview) · spec · modelcontextprotocol.io · E4 · undated · 2026-11-29T23:06:24Z · https://modelcontextprotocol.io/extensions/auth/enterprise-managed-authorization.md · read (overview only)
- GitHub — Secret scanning partner program · docs · docs.github.com · E4 · undated · 2026-11-29T23:07:02Z · https://docs.github.com/en/code-security/secret-scanning/secret-scanning-partnership-program/secret-scanning-partner-program · read
- OpenAPI Initiative — OAS 3.1.1 · spec · spec.openapis.org · E4 · undated · 2026-11-29T23:07:02Z · https://spec.openapis.org/oas/v3.1.1.html · read (Schema Object and fixed fields)
- AWS — SaaS Lens: silo, pool, bridge · docs · docs.aws.amazon.com · E4 · 2023-04-04 (lens publication) · 2026-11-29T23:07:02Z–23:07:43Z · https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/silo-pool-and-bridge-models.html · read
- AWS — SaaS Lens: tenant isolation · docs · docs.aws.amazon.com · E4 · 2023-04-04 · 2026-11-29T23:07:02Z–23:07:43Z · https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/tenant-isolation.html · read
- AWS — SaaS tenant isolation strategies whitepaper · docs · docs.aws.amazon.com · E4 · — · 2026-11-29T23:07:02Z · https://docs.aws.amazon.com/whitepapers/latest/saas-tenant-isolation-strategies/saas-tenant-isolation-strategies.html · INACCESSIBLE as itself (redirected to the SaaS Lens landing page; not cited)
- Amazon Builders' Library — Fairness in multi-tenant systems · write-up · aws.amazon.com · E4 · undated · 2026-11-29T23:07:02Z · https://aws.amazon.com/builders-library/fairness-in-multi-tenant-systems/ · read
- Stripe — APIs as infrastructure: future-proofing Stripe with versioning · write-up · stripe.com · E4 · undated · 2026-11-29T23:07:02Z · https://stripe.com/blog/api-versioning · read

### Claims
- CL-J2-1 · Exa's API is key-only, and OAuth applies only to the MCP server (`auth.exa.ai`, scope `mcp:tools`) · E2 · platform: auth · 2026-11-29 · VERIFIED · auth.md
- CL-J2-2 · Exa's admin API is a separate host authenticated by service keys; `publicId` is stable across rotation; usage lookback 180 days · E2 · platform: admin · 2026-11-29 · VERIFIED · team-management spec and docs
- CL-J2-3 · Exa API key secrets are typed `format: uuid` (no prefix), and admin paths accept the secret for backward compatibility · E2 · platform: keys · 2026-11-29 · VERIFIED (spec text; runtime not probed) · team-management-spec.yaml
- CL-J2-4 · Exa EU: TLS terminated in the EU; team region immutable; identity metadata and aggregated metrics may leave the EU; page contents stay in the EU · E1 · topology · 2026-11-13 · VERIFIED · EU blog
- CL-J2-5 · Exa content policy: per-team review; warning then permanent `TEAM_BLOCKED`; members can still sign in · E2 · platform: abuse · 2026-11-29 · VERIFIED · content-policy.md
- CL-J2-6 · MCP 2026-07-28 removed protocol sessions and resumable SSE; closing a Streamable HTTP response stream cancels that request · E4 · protocol · 2026-07-28 · VERIFIED · MCP spec
- CL-J2-7 · MCP servers must not accept or transit tokens not issued for them, and must validate audience (RFC 8707) · E4 · protocol · 2026-07-28 · VERIFIED · MCP authorization
- CL-J2-8 · Exa supports Enterprise Managed Auth for MCP via Okta XAA (ID-JAG); Okta is the only IdP today · E2 · platform: auth · 2026-11-29 · VERIFIED · EMA docs

### Glossary
- **TenantContext:** the immutable principal bound at ingress (CT-J2-01).
- **Data class:** `standard | zdr | hipaa_like`; the retention and feature profile on the context.
- **Content class:** a per-field tag `content | identifier | metadata | units` in the OpenAPI source.
- **Sink registry:** the registry of sinks with their region, retention and accepted content classes.
- **Directory epoch:** the monotone version of the replicated key directory.
- **Region bundle:** the OpenAPI subset served in a region.
- **Service key:** an admin-scoped credential.
- **ID-JAG:** the Identity Assertion JWT Authorization Grant (MCP EMA).
- **CIMD:** Client ID Metadata Document.
- **Quarantine (key):** the `exposed` state before automatic revocation.
- **Crypto-shredding:** deletion by destroying a data key.

### Contracts
- CT-J2-01 TenantContext · gateway → all services, job runtime, emit libraries · bound once; immutable; signed across hops; never carries the secret.
- CT-J2-02 OpenAPI source + generated bundles · J2 → gateway, SDKs, MCP, docs, conformance · vendor extensions for tier, lifecycle, retry class, regions, content class, MCP exposure.
- CT-J2-03 Data-handling policy + sink registry · J2 → every sink, K3 · per-class allowed features, sinks and TTLs.
- CT-J2-04 Key directory replica feed · home control plane → regional gateways · hashes only; monotone epoch; push + pull.
- CT-J2-05 Team standing + abuse actions · abuse service → gateway, dashboard.
- CT-J2-06 Usage read model · metering → dashboard, admin usage API · 180 days; no content.
- CT-J2-07 MCP adapter contract (refines CT-B1-24) · adapter → MCP clients; adapter → API as an internal principal · stateless; separate request and run lifetimes.
- **Changed:** CT-B1-24 drops the protocol-session header assumption (F6). CT-B1-26 gains the key format and service keys. CT-018 gains the ZDR and k-anonymity filter.

### Invariants
- **INV-J2-a (proposed) Tenant confinement:** every tenant-scoped read or write is keyed by the team of exactly one TenantContext, bound at ingress or persisted at job creation and revalidated per step. No tenant-scoped key is constructible without one.
- **INV-J2-b (proposed) Retention class dominates sinks:** no `content`-class field reaches a sink whose retention exceeds the tenant's data-class allowance.
- **INV-J2-c (proposed) No credential passthrough:** a credential presented to an adapter never reaches the core API. The core sees only an internal principal.
- **Confirmed:** INV-10 (with the CF-J2-1 amendment), INV-14, INV-16, INV-19.

### Conflicts
- **CF-J2-1:** `14_B3` D14 (a read-region live fetch writes observations back to the home region) vs INV-10 and Exa's EU disclosure (page contents stay in the EU; F4). This note proposes no write-back for region-pinned tenants (D7, REQ-J2-13). Owners: K2, C6, the operator.
- **CF-J2-2:** `11_B1` §4.11 (`x-<P>-mcp-session-id` attribution) vs MCP 2026-07-28 (no protocol sessions; F6). Resolved here: the header becomes optional client metadata, never used for authorisation.

### Open questions
- OQ-J2-1 … OQ-J2-7 above. OQ-J2-2, -3, -4 and -5 are q-candidates.

### Risks
- **RK-J2-1:** a new sink or a raw log bypasses the emit libraries and breaks ZDR. *Mitigation:* the lint plus the canary audit release gate.
- **RK-J2-2:** directory replica staleness during a partition extends revocation beyond 60 s. *Mitigation:* the epoch-age alarm and budget caps.
- **RK-J2-3:** orphaned MCP-created Agent runs keep spending. *Mitigation:* reserved budgets; the low default effort; the opt-in `cancelIfUnresumedAfter`.
- **RK-J2-4:** k-anonymous demand and the ZDR exclusion starve the refresh portfolio of EU and ZDR demand signal.

### Design inputs
- **DI-J2-1:** content-class tagging in the OpenAPI source is a C0 requirement, because retrofitting it is the expensive part (§10).
- **DI-J2-2:** a whole-directory in-memory key replica per region (≈ 0.3 GB at the hypothetical 10⁵ teams).
- **DI-J2-3:** the key format follows the secret-scanning best practice (prefix, ≥ 160-bit entropy, 32-bit checksum).
- **DI-J2-4:** DI-133 cache identity is extended with the TenantContext response-dependency set.
