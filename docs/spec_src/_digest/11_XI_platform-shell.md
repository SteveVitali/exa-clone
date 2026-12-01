# Digest: Part XI — Platform shell (thin)

Companion digest of `docs/spec_src/11_XI_platform-shell.md` (row O8, Q-43(d)). It adds no facts and defines no
requirements. Every `§` anchor resolves to a heading of the full spec (`docs/exa-clone-spec.md`); every `H:` id is a
line of `docs/design/capacity/capacity_output.md` (worksheet v4, price book v2, GCP), quoted at the design point.

## 1. What this Part owns

The shell is the one box in front of serving (Part IX) and the agentic runtime (Part X) (§XI.0). Every external
request crosses it twice: inbound to be identified, authenticated, admitted and charged against a spend lease, and
outbound to be decorated and metered. §XI.1 (J1) owns the gateway runtime, key verification, admission, spend,
metering, the billing boundary and the error-registry runtime; §XI.2 (J2) owns the tenant model and `TenantContext`,
the key directory and key lifecycle, the OpenAPI source and its generated SDK, MCP and docs surfaces, the admin API,
the dashboard and data-handling classes. Under Q-4 it is built thin: the gateway holds no index, no Knowledge Engine
state, no tenant content and no billing system (§XI.0). Key custody belongs to §XII.3, and wire contracts to Part I.
§XI.2 also holds the OpenAI-compatible façades (SC-034), now with a per-endpoint conformance requirement (see
REQ-X9-28, REQ-X9-29). Round 2 adds §XI.3, **tenant-private corpora (SC-031) at full design depth** (Q-33; Q-45(f);
ADR-077): the one tenant-content store in this Part, a C3 extension built at S7 (section 8 below).

The gateway's pipeline stages S0 … S11 are *edge stages*, not build stages (§XI.0); this digest writes them
"edge stage Sn".

## 2. Contracts

Owners per the contracts map (§III.15.5); each is described in its section's item 4.

| Section | CT | One-line interface |
|---|---|---|
| §XI.1.4 | CT-041 | error registry runtime and per-surface serialisers |
| §XI.1.4 | CT-042 | request identity, tracing and timing, assigned at edge stage S0 |
| §XI.1.4 | CT-043 | metering event: one per billable effect, deterministic id |
| §XI.1.4 | CT-044 · CT-049 | admission headers and limits · lifecycle, beta and deprecation annotations |
| §XI.1.4 | CT-053 · CT-055 · CT-058 | compliance and region profile at the edge · `410 ENDPOINT_REMOVED` · `<P>-Profile` header |
| §XI.1.4 | CT-287 | `AdmissionContext`: CT-290 plus admission-time fields, to H2, I4 and C6 |
| §XI.1.4 | CT-288 · CT-289 | `UsageStatementLine` out · `CreditEvent`, `EntitlementChange` in (the billing boundary) |
| §XI.1.4 | CT-295 | usage read model for the dashboard and admin usage API |
| §XI.1.4 | CT-379 | spend- and envelope-lease API: `grant`, `renew`, `settle`, `release` |
| §XI.1.4 | CT-390 | team-affinity routing map: `team → preferred region` at the front door |
| §XI.2.4 | CT-290 | `TenantContext`, bound from the credential only; carries `credential_generation`, never the secret |
| §XI.2.4 | CT-291 · CT-292 | OpenAPI source and generated bundles · data-handling policy and sink registry |
| §XI.2.4 | CT-293 · CT-294 | key-directory replica feed (deny and epoch channels) · team standing and abuse actions |
| §XI.2.4 | CT-296 | MCP adapter contract (refines CT-050) |
| §XI.2.4 | CT-046 · CT-050 · CT-051 · CT-052 | list envelope and cursor · MCP tool surface · SDK surface · team keys API |
| §XI.2.4 | CT-108 | live quota configuration, read by C6 |
| §XI.2.4 | CT-395 · CT-396 | `/chat/completions` façade over Answer (owner I1) · `/responses` create, get, cancel over Agent (owner I4); C3 |
| §XI.3.4 | CT-392 | tenant corpus and document API (`/corpora`, upsert, batch job, one-shot fetch), owner J2 |
| §XI.3.4 | CT-393 | `TenantCorpusManifest` and the corpus registry, owner G5 |
| §XI.3.4 | CT-394 | corpus tombstone log and heartbeat, owner J2 |

The map also assigns CT-013 (admission and region headers) and CT-026 (beta-gating header) to J1, and CT-014 (team
keys API) to J2.

## 3. Invariants

One-line texts are the register's (§III.14.3). Enforced in this Part:

- INV-146 bounded spend (as amended by ADR-043 item 5) (§XI.1.7).
- INV-147 tenant confinement (§XI.2.7).
- INV-148 retention class dominates sinks (§XI.2.7).
- INV-149 no credential passthrough (§XI.2.7).
- INV-10 region-bound execution, through affinity routing and failover (§XI.2.7).
- INV-19 run-id-first, for MCP's request ≠ run split (§XI.2.7).
- INV-205 corpus-derived data stays in scope; INV-206 tenant deletes dominate within the corpus; INV-207 one-way
  statistics (§XI.3.7). INV-147 covers corpus-derived data through INV-205.

Frame invariants it upholds: INV-4, INV-6, INV-7, INV-8, INV-16, INV-18.

## 4. Key decisions

| Decision | Rejected alternative | Where |
|---|---|---|
| GCRA limiter cells on in-region shards, with hot-cell leases | token bucket or windows; central-only cells; divide-by-N | §XI.1.8 (`50_J1` D3) |
| Spend from node-local leases and job envelope chunks | per-request debit (a cross-region serialisable write); post-hoc billing | ADR-043; §XI.1.7 |
| Regional meter log with idempotent aggregation | a synchronous insert on the request path | ADR-045; §XI.1.7 |
| Per-team hourly billing lines with delta revisions | per-request export to the provider | §XI.1.8 (`50_J1` D8) |
| Two revocation channels: deny ≤ 10 s, epoch ≤ 60 s | one 60 s channel; one 2 s channel for everything | ADR-040; §XI.1.7 |
| Replicated key directory with a local HMAC check | a central auth call; JWT-like keys | ADR-040, ADR-041; §XI.2.7 |
| Leaked key enters `exposed` (spend clamped), revoked at 1 h (Q-39(b)) | immediate revoke; notify only | ADR-040; §XI.2.8 |
| One OpenAPI source generating every surface | hand-written or code-first surfaces | ADR-042; §XI.2.8 |
| ZDR as emission-time content classes, a sink registry and a canary audit | per-sink scrubbing; a parallel ZDR stack | ADR-045; §XI.2.7 |
| Team affinity across us-central1 and us-east4 with request-level failover | team pinning (withdrawn after Q-43(c)); per-request latency routing | ADR-074, ADR-056; §XI.2.7 |
| Open KE cursors capped per job (4) and per tenant (4 × the concurrency entitlement); over cap is retryable backpressure inside the job, and only a full queue returns `429`; plan-scaled caps are the ruled default, values PROPOSED until K2 or K4 measures them | unbounded cursors, which hold the KE's `K_floor` | ADR-078; Q-47(9), ADR-080 item 17 (OQ-485 ruled); §XI.1.2 (see REQ-X10-10) |
| Façades map each OpenAI request field onto the engine, accept and list it as ignored, or refuse it with `400` naming the field; conformance per endpoint against the official SDKs | adding engine behaviour behind the façades | ADR-077 item 12; §XI.2.4 (see REQ-X9-28, REQ-X9-29) |

## 5. Numbers

| Quantity | Value (design point) | Line |
|---|---|---|
| External requests/s, mean · peak | 4,000 · 10,000 | `H:ext_req_per_s`, `H:ext_peak` |
| Retrieval executions/s, peak | 11,151 | `H:exec_peak` |
| Admission budget, edge stages S0–S8: `lite` · `auto` | 5.00 ms · 10.0 ms | `H:bud_lite_admit`, `H:bud_auto_admit` |
| `lite` p99 · deadline | 600.0 ms · 1,000 ms | `H:slo_lite_p99`, `H:slo_lite_deadline` |
| Admission-queue memory at peak | 4.10 MB | `H:queue_bytes_peak` |
| API keys | 1.00×10⁶ | `H:api_keys_total` |
| Agent runs started/s · concurrent | 2.00 · 360.0 | `H:agent_runs_per_s`, `H:agent_concurrent` |
| Idempotency store · result cache per region | 1.95 GB · 35.5 GB | `H:idempotency_bytes`, `H:result_cache_bytes` |
| Read regions · primary-region share | 2.00 · 0.85 | `H:regions_read`, `H:region_share_primary` |
| Open KE cursors per job, maximum | 4 | `H:ke_cursors_per_job_max` |

Sources: §XI.1.3, §XI.2.3. The corpus numbers are in section 8.

## 6. Build

- **S0-B Shell minimal** (§XV.1): the edge order, admission, request id, error registry, metering events, response
  profiles, `TenantContext`, and the key lifecycle `active → exposed → revoked → deleted` tested on the virtual clock.
  Most REQs carry `stage: S0`; seventeen are S4 (the C1 surfaces), with a few at S5, S6 and S7.
- **Stage shapes** (§XI.1.8, §XI.2.8): v0 is one process with in-process GCRA cells and a single-holder lease API;
  C1 (S4) adds generated SDKs, the MCP adapter, the dashboard and ZDR; the second region (S5) adds directory
  replication, affinity routing and per-region quota split; C2 (S6) adds MCP OAuth; C3 (S7) adds organisations, SSO,
  the OpenAI-compatible façades and tenant-private corpora (§XI.3). The open-cursor cap is S3 (see REQ-X10-10).
- **Hardening hooks** (§XV.3):
  - J1: day-one lease API with a single holder; off at v0 stateless multi-node gateways, limiter shards and real leases; proof is three gateway nodes holding leases within the overshoot bound (INV-146); cashed in S8, S5 (§XI.1.12).
  - J2: day-one key lifecycle with `exposed`, the content-class field and the OpenAPI source; off at v0 directory replication, organisations and SSO; proof is the `exposed` clamp then revocation at 1 h on the virtual clock; cashed in S4, S5, S7 (§XI.2.12). Its fixtures are CT-383 rows `J2-FX-1`… (see REQ-X10-11).
  - X9: see section 8.

## 7. Where to read next

- §XI.0 — scope, paths, seams, and the edge-stage naming rule.
- §XI.1.7 — admission without a round trip, bounded spend, exactly-once metering, revocation in seconds.
- §XI.1.8 — limiter, spend, meter and versioning options with switch points.
- §XI.2.7 — binding the tenant once, ZDR as a type property, two regions without pinning, MCP lifetimes.
- §XI.2.8 — the J2 options and the stage-by-stage shape.
- §XI.3.1 and §XI.3.7 — the tenant-corpus contract and its four deep dives (isolation, retrieval, KE, deletion).
- §XI.3.3 — the corpus scenario column and why placement is decided by isolation, not cost.

## 8. SC-031 — Tenant-private corpora (§XI.3; C3, S7)

**What it is.** A tenant corpus is a team-owned, encrypted collection of documents the tenant pushes, or asks us to
fetch once. It is searchable beside the public web and never visible outside the team's grants (§XI.3.1; product
contract in §I.6.16). The section owns the intake API, the corpus serving pool and per-corpus publication, fusion with
public retrieval, isolation, the tenant KE scope, deletion and its interaction with Part XII removal, metering and the
C3 stage. Out of scope: connectors that hold third-party credentials, authenticated or intranet crawling, per-end-user
ACLs inside a team, corpora shared across teams, Snapshot over corpora, Find Similar seeded by a private document and
any training on tenant data (§XI.3.1, §XI.3.10). Every population, latency target and threshold is PROPOSED, and every
tenant population is hypothetical (§I.6.16, §XI.3.3).

**Contracts.** CT-392 intake (`extended`; ids `corp_…`, never reused; an upsert is idempotent on corpus, `docId` and
payload digest; batch ingest is a CT-047 job); CT-393 `TenantCorpusManifest`, one per corpus version, never named by
a public release manifest; CT-394 the tombstone log and heartbeat; the read-set field `TC` (§XI.3.4, §III.6.3).

**How it works.** Home intake (CT-392) feeds a corpus builder that runs Part VIII's pure builders per corpus and
publishes one micro-release per corpus by fenced CAS. Segments load onto a pooled corpus serving tier, a segment set
per corpus beside the public shards. A request binds `TC` once at admission per corpus; H1 adds one lexical and one
dense generator per selected corpus; fusion keeps each corpus a separate RRF input with reserved slots, and the
cross-encoder orders the union (§XI.3.6, §XI.3.7 DD2). Both regions serve corpora; intake writes go home, and during a
home outage intake returns `503` while reads continue on the last replicated versions, and a document delete reaching
us-east4 is accepted there as a region-originated tombstone, enforced at once (LT2) and merged into home's log at heal
before home serves the corpus again (Q-47(4); ADR-080 item 12; §I.6.16, §XI.3.2).

**Invariants.** INV-205, INV-206 and INV-207 (section 3), plus INV-4's tenant reach and INV-11 per tool call.

**Key decisions** (§XI.3.8; ADR-077):

| Decision | Rejected alternative | Where |
|---|---|---|
| Pooled corpus serving tier, a segment set per corpus; dedicated placement above 256 GiB per copy | filtered shared shards (fold tenant terms into public statistics, cannot crypto-shred, fan out 15–45 RPCs); an engine per tenant (≈ $1.5k/month floor) | item 2; §XI.3.3, §XI.3.8 |
| Push API plus a one-shot public-URL fetch under the tenant fetch profile | managed connectors; authenticated crawl (third-party credential custody) | item 1; §XI.3.8 |
| Index tenant text | query-only federation to the tenant's own index (cannot fuse, rerank or extract) | item 1; §XI.3.8 |
| Separate RRF inputs, reserved slots, union rerank | a normalised score merge; merging dense lists by cosine | item 4; §XI.3.7 DD2 |
| Corpus-local lexical statistics smoothed toward the public prior (N₀ = 10⁴) | public statistics only; a pure local IDF | item 4; §XI.3.8 |
| Isolation as a registry of leak channels, proven by a continuous cross-tenant canary that blocks the release gate | assumed isolation | item 5; §XI.3.7 DD1 (see REQ-X9-10) |
| Opt-in tenant KE partitions with overlay reads | no KE over private documents; a shared KE (one tenant could poison or reveal facts) | item 6; §XI.3.7 DD3 |
| Per-document deletes on a tenant tombstone log, read-time, never pinnable; corpus or team delete by crypto-shredding | CT-071 per document (inflates the global deny set and the 5-voter quorum) | item 7; §XI.3.7 DD4 |
| A tenant's own delete wins over every hold except a legal preservation obligation: a document delete purges its bytes ≤ 24 h after acceptance, a corpus or team delete also destroys the DEK ≤ 24 h, and no hold defers either; the purge reaches class 35, class 21's quotes and a class-27 export; a copy under a legal preservation obligation moves to the sealed legal-records store, re-encrypted under that store's key, and is destroyed when the obligation ends; holds still defer purges on another basis; residual risk to counsel (OQ-497; RK-312, mitigated by Q-50) | holds deferring purge and shred until they expire (the W6 working default); purging legally preserved copies | Q-46(e); Q-50; ADR-080 items 5 and 13; ADR-081 item 1; §XI.3.2, §XI.3.7 DD4 |
| Only `policy`, `legal_takedown` and `court_order` reach tenant uploads, as product policy (counsel confirmation open, OQ-478; RK-304) | every public removal basis reaching corpus content | Q-46(g); ADR-080 item 7; §XI.3.2 |
| Corpora allowed for ZDR teams as an explicit retention contract (ratified; OQ-477 closed) | refusing them, as Websets are refused | item 8; Q-46(f), ADR-080 item 6; §XI.3.8 |
| A key's `defaultCorpora` apply in both profiles on every tier except `lite`, which skips them with `CORPORA_SKIPPED` and refuses an explicit `corpora` or `includePublic` with 400 | per-key defaults only in `extended`; corpus fan-out on `lite` | Q-46(h), Q-47(8); ADR-080 items 8 and 16; §XI.3.2 |
| A tenant `documents:fetch` flight may read a fresh public copy instead of fetching, read-only, writing no public observation or admission record | always fetching; writing the tenant fetch into public state | Q-47(6); ADR-080 item 14; §XI.3.2 |
| `scope.tenant` KE reads bind timestamp pins only; tenant partitions keep no retained bases, and a longer traversal checkpoints and re-pins | retained tenant bases (and their LT3 shredding) | Q-47(2)–(3); ADR-080 items 10–11; §XI.3.2 |
| One corpus pool node per region first; replicas, multi-shard corpora and dedicated nodes at S8, simulated at S7 | full corpus scale-out at S7 | O6-decomposability-1, confirmed by Q-47(7); §XI.3.12 |
| A scenario column outside the base, sized with the floor and whole nodes | folding the corpus lines into the base; bytes-only pricing | §XI.3.8 (see REQ-X13-02) |

**Numbers** (worksheet v4, scenario column outside the base; hypothetical populations):

| Quantity | Value | Line |
|---|---|---|
| Corpora · corpus docs, all tenants | 1,000 · 1.87×10⁹ | `H:corpora_active`, `H:corpus_docs_total` |
| Pool nodes, both read regions · corpus index RAM, all copies | 22.0 · 18.7 TB | `H:corpus_pool_nodes_all`, `H:corpus_ram_bytes_all` |
| Largest corpus RAM per copy · corpus shard RPCs/s at peak | 114.0 GiB · 550.0 | `H:corpus_max_gib_per_copy`, `H:corpus_shard_rpcs_peak` |
| Requests including corpora at peak · largest-corpus onboarding | 500.0 req/s · 13.9 h | `H:corpus_query_peak`, `H:corpus_onboard_max_h` |
| Index COGS per 10⁶ doc-months, T0 · T1 layout | $248.8 · $48.4 | `H:corpus_cogs_ram_per_mdoc_month`, `H:corpus_cogs_nvme_per_mdoc_month` |
| Scenario cost, list · committed · share of base infrastructure | $253.9k · $128.4k · 2.2% | `H:scenario_corpus_list`, `H:scenario_corpus_committed`, `H:scenario_corpus_share_of_infra` |
| LT1 p50 · p99 home · p99 second region; LT2 p99; LT3 | 10.0 s · 60.0 s · 120.0 s; 30.0 s; 24.0 h | `H:slo_lt1_p50_s`, `H:slo_lt1_p99_s`, `H:slo_lt1_p99_second_s`, `H:slo_lt2_p99_s`, `H:slo_lt3_h` |
| Added p99 for a request with corpora · tombstone fail-closed bound · CMEK re-check | 50.0 ms · 300.0 s · 300.0 s | `H:corpus_added_p99_ms`, `H:d_max_corpus_s`, `H:cmek_recheck_s` |

**Build.** Nothing runs before S7 (§XI.3.10). From S0 only hooks exist: `TenantContext`, `tenant_id` in the cache
key, the KQ `scope.tenant?` field, the tenant fetch profile, the CT-071 basis `tenant_delete`, the content-class field
and F1's scope column. S7 builds the intake API, a corpus pool of one node per region (the `ref` envelope), per-corpus
publication, `TC`, fusion, the tombstone log, per-corpus DEKs, the canary, opt-in KE tenant partitions and metering; replicas, multi-shard corpora and dedicated placement are
S8 and S9 (see REQ-X9-03). Second-region clauses wait on S5 through the "S5 → S7" edge (see REQ-X9-30). The §XV.3 X9
hook's simulation proof runs two replicas with one held at a stale tombstone watermark, and two teams' corpora on one
pool node under the canary and a delete-then-read (§XI.3.12). Fixtures are CT-383 rows `X9-FX-1`… (see REQ-X10-11).
The requirements are REQ-X9-01 … REQ-X9-27 in §XI.3.2.
