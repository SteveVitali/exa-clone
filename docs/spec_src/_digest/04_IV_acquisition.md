# Digest: Part IV — Acquisition

Companion digest of `docs/spec_src/04_IV_acquisition.md` (row O8, Q-43(d)). It adds no facts and defines no
requirements. Every `§` anchor resolves to a heading of the full spec (`docs/exa-clone-spec.md`); every `H:` id is a
line of `docs/design/capacity/capacity_output.md` (worksheet v4, price book v2, GCP), quoted at the design point.

## 1. What this Part owns

Part IV turns the open web into immutable observations (§IV.0). Six components, one section each: discovery and the
frontier (C1, §IV.1), scheduling and refresh (C2, §IV.2), politeness and crawler identity (C3, §IV.3), the fetch fleet
(C4, §IV.4), rendering (C5, §IV.5) and on-demand live fetch (C6, §IV.6). One ownership unit, the vbucket
(registrable domain mod 4,096), partitions the frontier, the schedule, politeness state, cells, render placement and
live-fetch flights, so shared admission accounting is done by routing, not by a distributed counter (§IV.0, §IV.4.7.2).
A crawl cell is one node and one egress gateway (ADR-078 item 1), and the cell's gateway is the only process with an internet route; content comes only from our own fetch, and
hints (sitemaps, `lastmod`, push, demand) only reorder or price work (§IV.0). The Part feeds P-OBS (§III.7) into the
observation layer of §VI.1 and serves `/contents` live fetch to Part I and H2 (§IV.6). Round 2 (ADR-078) closes the
review's crawl gaps here: the cell topology, user-class priority at the gateway, pre-fetch template prediction (§IV.5.5),
domain- and CDN-scoped 429 signals and a specified capability-URL heuristic (§IV.1.7.5, §IV.3.7.3, §IV.3.7.4,
§IV.4.7.4, §IV.6.7.4). Round 3 (Q-47(6); ADR-080 item 14) lets a tenant-profile `documents:fetch` flight read a fresh public
copy (a public head, or a recent live fetch within C6's reuse rule) instead of fetching; the read is read-only, writes no
public observation or admission record, and joins no flight, so no join crosses profiles (§IV.6.2, see REQ-X9-26).

## 2. Contracts

Owners per the contracts map (§III.15.5); each is described in its section's item 4.

| Section | CT | One-line interface |
|---|---|---|
| §IV.1.4 | CT-077 | `UrlCandidate` event from every discovery source, with provenance |
| §IV.1.4 | CT-078 | URL registry and change feed; field-level single writers, outcomes in `g` order |
| §IV.1.4 | CT-079 | `GetReady` frontier dispatch with a 120 s checkout TTL |
| §IV.1.4 | CT-080 · CT-081 | alias edges (revocable) · the normalisation-policy artefact, pinned per release |
| §IV.1.4 | CT-082 · CT-083 | host and domain discovery record · owner push intake (C1 tier) |
| §IV.1.7.5 | CT-398 | `CapabilityHeuristic@v`: versioned config holding `cap-entropy@1` and `share-patterns@1`; loosening needs K3 review |
| §IV.2.4 | CT-084 · CT-085 | schedule fields (single writer, `sched_gen` fencing) · change-and-value model |
| §IV.2.4 | CT-086 · CT-087 | `RecrawlRequest` · budget plan and class ledger (`robots` a named class) |
| §IV.2.4 | CT-089 | `crawl_class`, `sched_reason`, `lane_hint` on dispatch items |
| §IV.3.4 | CT-332 · CT-333 | `HostPolicy` (one per-host record) · `RobotsVerdict` |
| §IV.3.4 | CT-334 · CT-335 | group-budget lease · host readiness |
| §IV.3.4 | CT-336 · CT-337 | policy artefacts (engine tokens, CDN networks, AIMD constants) · `UsagePreference` |
| §IV.3.4 | CT-338 · CT-339 | identity policy (semantic half of CT-094) · robots sitemap hints |
| §IV.4.4 | CT-090 · CT-091 | fetch permit · gateway fetch API (admission, SSRF guard, caps, redirects) |
| §IV.4.4 | CT-092 · CT-093 | `FetchOutcome` (producer side of CT-074) · host and address feedback (gains `cdn_network`) |
| §IV.4.4 | CT-094 · CT-095 · CT-096 | identity registry and public artefacts · attempt log · vbucket assignment table |
| §IV.5.4 | CT-397 | `TemplateShapeIndex`: `(host_key, shape_key, level) → {template_id: count}`, read only by C5, C6 and C2 |
| §IV.5.4 | CT-097 · CT-098 · CT-099 | `RenderRequest` · `RenderGrant` · `RenderOutcome` (own `obs_id`) |
| §IV.5.4 | CT-100 · CT-101 | render policy per host template · paired comparison record |
| §IV.5.4 | CT-102 · CT-103 | render budget ledger · render capacity and latency record (every 5 s) |
| §IV.6.4 | CT-104 · CT-105 | `Resolve` (per-URL source, `observedAt`; never re-ranks) · flight protocol |
| §IV.6.4 | CT-106 · CT-107 | head-admission record · live-fetch signals (k-gated; ZDR excluded) |

## 3. Invariants

One-line texts are the register's (§III.14.3). Enforced in this Part:

- INV-26 no silent URL loss; INV-27 policy-versioned URL identity (§IV.1.7.1, §IV.1.7.4).
- INV-28 budget conservation per class and window; INV-29 bounded staleness of served docs (§IV.2.7.1).
- INV-30 aggregate-only demand; INV-40 gated write-back (§IV.2.7.4, §IV.6).
- INV-31 fenced, single-gateway egress (refined: one cell is one node); INV-32 identity bound at egress; INV-33 validated, pinned destinations (§IV.4.7).
- INV-34 fail-closed renderer egress; INV-35 a render is an observation; INV-36 renders reserved before start (§IV.5.7).
- INV-37 honest identity, no evasion; INV-38 one flight; INV-39 freshness modes hold (§IV.4.8, §IV.6.7).
- INV-165 politeness bound; INV-166 fail-closed robots for automation; INV-167 verdict provenance;
  INV-168 monotone-down signals (extended: domain and CDN 429 signals only lower or freeze); INV-187 most-restrictive
  composition (§IV.3.7).
- Round 2: INV-208 no priority inversion at a gateway (§IV.6.7.4); INV-209 a predicted template never feeds extraction
  (§IV.5.5); INV-210 the capability heuristic loosens only with review (§IV.1.7.5).

Frame invariants it upholds: INV-1, INV-6, INV-7, INV-8, INV-10, INV-12, INV-16 (cited per deep dive).

## 4. Key decisions

| Decision | Rejected alternative | Where |
|---|---|---|
| Exact batched URL-seen key index on NVMe; filters only accelerate | Bloom-only seen-set (a false positive loses a URL forever) | ADR-007; §IV.1.8 |
| Conservative normalisation that stops at "safe" | aggressive rewrites (sorted parameters, folded `www`) that merge histories | ADR-008; §IV.1.7.4 |
| Per-domain admission budgets with deferral against traps | URL-bounded front/back priority queues | ADR-006; §IV.1.7.2 |
| Value-weighted freshness threshold with tier envelopes and floors | uniform period per tier; interval ∝ 1/Δ | ADR-006; §IV.2.7.1 |
| Robots chain with a `*` floor: own group, else `*` plus any stricter engine group (Q-39(a)) | the documented chain exactly; RFC-strict own → `*` | ADR-003 D1; §IV.3.7.1 |
| One shared host budget across identities, with a user reserve | separate budgets per identity (the host sees the sum) | ADR-003; §IV.3.7.2 |
| Per-request epoch fence at the egress gateway | lease fencing at storage only; address rotation when blocked | ADR-004, ADR-005; §IV.4.7.1 |
| Static first, priced render escalation; render is its own observation | render everything; render as a second record under the static `obs_id` | ADR-004, ADR-001 D4; §IV.5.7.2 |
| Coalescing at the owner cell; deadlines predicted at admission, never hedged | per-process single-flight; hedged live fetch | ADR-005; §IV.6.7.2 |
| Live write-back only through the gated predicate | HLD v1's looser predicate (challenge pages and capability URLs reach shared state) | ADR-002; §IV.6.8 |
| One crawl cell per egress-gateway node (42 cells: 39 active + 3 spares) | gateway nodes sharded by `host_key` inside a cell (a second fencing level); 15 larger cell nodes | ADR-078 item 1; §IV.4.7.4 |
| Strict user-class priority at the gateway, with a 10% ceiling, a connection reserve and background-first shedding | relying on the ≈ 1% mean live share; a separate user-fetch gateway fleet; weighted fair queueing | ADR-078 item 2; §IV.6.7.4 |
| URL-shape template prediction with back-off (support ≥ 20, purity ≥ 0.95), suspended above 5% mispredictions | static-first for every never-fetched URL (kept as the fallback); inheriting the linking page's template | ADR-078 item 3; §IV.5.5, §IV.5.8 |
| A cell-local registrable-domain 429 signal, plus a CDN-scoped detector that only freezes raises and alarms | a CDN-scoped group budget under AIMD (halves unrelated customers); per-host AIMD only | ADR-078; §IV.3.7.3, §IV.3.7.4 |
| Capability estimator: length × alphabet with word, slug and Shannon gates, plus a versioned pattern set | a fixed per-character Shannon limit; ungated scoring; a learned classifier (HD-9) | ADR-078; §IV.1.7.5 |

## 5. Numbers

| Quantity | Value (design point) | Line |
|---|---|---|
| Tracked URLs vs served documents | 2.00×10¹² vs 1.00×10¹¹ | `H:tracked_urls`, `H:served_docs` |
| Successful fetches/day | 7.64×10⁹ (floor ≥ 10⁸ pages/day, see REQ-A5-08) | `H:success_per_day` |
| Fetch attempts/s, mean · peak | 114,997 · 149,496 | `H:attempts_per_s`, `H:attempts_per_s_peak` |
| Concurrently active hosts, lower bound | 114,997 | `H:active_hosts_min` |
| One sweep of the served set | 13.1 days | `H:sweep_days` |
| Exact URL-seen index · crawl-state KV per copy | 48.0 TB · 160.2 TB on 16.0 nodes | `H:url_index_bytes`, `H:kv_state_bytes`, `H:kv_nodes` |
| Fetch nodes · egress-gateway nodes provisioned | 15.0 · 42.0 | `H:fetch_nodes_provisioned`, `H:egress_gateway_nodes_provisioned` |
| Inbound bandwidth, mean | 65.1 Gbit/s | `H:fetch_gbps` |
| Renders/s · render nodes · render fleet cost | 10,615 · 218.0 · $1.19M/month | `H:render_per_s`, `H:render_nodes`, `H:cost_render_fleet` |
| Live fetches/s · concurrent at peak | 1,090 · 5,450 | `H:live_fetch_per_s`, `H:live_fetch_concurrency_peak` |
| Crawl cells provisioned · active · vbuckets per active cell | 42.0 · 39.0 · 105.0 | `H:crawl_cells_provisioned`, `H:crawl_cells_active`, `H:vbuckets_per_cell` |
| Gateway CPU per active cell at peak · spool per cell · attempts deferred per cell loss | 55.6% · 162.8 GB · 97,305 | `H:cell_gateway_cpu_util_peak`, `H:cell_spool_bytes`, `H:cell_loss_deferred_attempts` |
| User connection reserve per cell · user-class ceiling | 280.0 slots · 0.1 | `H:user_conn_reserve_per_cell`, `H:user_class_ceiling` |
| `TemplateShapeIndex` rows · bytes (hypothetical) | 3.00×10⁶ · 144.0 MB | `H:template_shape_rows`, `H:template_shape_bytes` |

Sources: §IV.1.3, §IV.2.3, §IV.3.3, §IV.4.3, §IV.5.3, §IV.6.3.

## 6. Build

- **S0-F Acquisition** (§XV.1) builds the C0 core on one host: frontier on the embedded KV, scheduler v0, politeness
  per ADR-003, one fetch cell owning all 4,096 vbuckets at epoch 1, a separate gateway with the full SSRF guard,
  render on one node and live fetch, all against the fixture web. MG-LIVE turns the live polite crawl on. Most of the Part's REQs carry `stage: S0`; outliers are S1
  (entity-page outlink drop, REQ-X2-86), S4 (owner push), S5 (read-region live-fetch shards) and S8 (scale profiles).
  Round 2's gateway priority, template prediction, domain 429 signal and capability heuristic are S0 (see REQ-X10-02,
  REQ-X10-04, REQ-X10-05, REQ-X10-08); the cell topology and the CDN detector are `S8 (simulation at S0)` (see
  REQ-X10-01, REQ-X10-06).
- **Hardening hooks** (§XV.3; each section's item 12):
  - C1: day-one 4,096-vbucket key space and named rejections; proof with two cells and a hand-off, no URL lost (INV-26); cashed in S4, S8, S9 (§IV.1.12).
  - C2: day-one `crawl_class`, `lane_hint`, the budget ledger and `miss_reason`; proof is budget conservation (INV-28); S8, S9 (§IV.2.12).
  - C3: day-one `HostPolicy`, `Verdict` and the lease API with one holder; proof is fenced shared-group leases (INV-165); S8, S5 (§IV.3.12).
  - C4: day-one permits with generation `g` and the gateway epoch check; proof is a zombie cell rejected by epoch (INV-31), in a hook scenario with ≥ 3 cells; S8, S9 (§IV.4.12).
  - C5: day-one grant and outcome contracts and the fail-closed network; proof is render-budget exhaustion with the coupled 429 decrease; S8 (§IV.5.12).
  - C6: day-one flight key, head-admission record, per-hop SSRF guard; proof is coalescing within one region, never across two; S5, S8 (§IV.6.12).

## 7. Where to read next

- §IV.0 — plane-wide rules, the paths served and the seams with Parts III, V and VI.
- §IV.1.7.1 — the seen-test as a stream join, not a lookup.
- §IV.1.7.5 — the demand gate and the capability-URL heuristic.
- §IV.3.7.1 — robots as a chain evaluated one token at a time, failing closed.
- §IV.4.7.3 — one outcome per checkout, committed before ack, on a fenced clock.
- §IV.5.7.2 — a render as an observation in its own representation and zone.
- §IV.6.7.2 — live-fetch deadlines predicted at admission.
- §IV.6.7.4 — fairness, regions and shedding, with user-class priority at the gateway.
