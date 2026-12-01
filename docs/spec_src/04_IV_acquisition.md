# Part IV — Acquisition

## §IV.0 Overview: the acquisition plane

**Role in HLD v2.** Acquisition is the shared-stack box that turns the open web into immutable observations (`Y13` §4.3, component register v2; §III.1, §III.2). It has six components, one subsystem section each: discovery and the frontier (row C1, §IV.1), scheduling and refresh (row C2, §IV.2), politeness and crawler identity (row C3, §IV.3), the fetch fleet (row C4, §IV.4), rendering (row C5, §IV.5) and on-demand live fetch (row C6, §IV.6). It produces CT-077…087, CT-089…107 and CT-332…339 (§III.15). The v2 changes to the box are four ADRs: robots precedence never more permissive than `*` (ADR-003, Q-39(a)), live-fetch semantics and the write-back predicate (ADR-005, ADR-002), render and subresource accounting (ADR-004), and the frontier class plan (ADR-006). Every mechanism in this Part is PROPOSED (E5) unless it is labelled otherwise. Exa discloses the system shape at this boundary (two signed actors, per-site rate limits, an aggregate demand loop, an object-store hand-off to a streaming engine) and none of the internals (`Y3` §3.3, §4.4).

**Paths served** (§III.3; `Y13` §4.4.1):
- **Write path, hop W1:** aggregate demand (CT-018, CT-088) reaches C1 and C2. Tier periods are envelopes, and per-URL intervals are value-optimal inside them. C1 drops candidates on the entity-page host set with a counted reason (ADR-073 §1).
- **Hop W2:** C2 hands due work to C3–C5 through single-use fetch permits (CT-090) and the C3 contracts (CT-332…334). The generation `g` is reserved before dispatch, and the gateway rejects stale epochs (INV-12, INV-31).
- **Hop W3:** C4 and C5 commit observations through P-OBS (§III.7; ADR-001 D3) into the observation layer of §VI.1.
- **On-demand hops O1–O2:** C6 serves `/contents` (§I.6.2) and H2's `LiveFetch` operator (§IX.2) through the user-fetch identity. A live result is always disclosed to its requester, and it reaches shared state only through the ADR-002 predicate.

```
 sources ──CT-077──▶ C1 frontier ──CT-078/079──▶ C2 scheduler ──CT-087/089──▶ C4 cell (controller + egress gateway) ──P-OBS──▶ §VI.1
   ▲ E4 outlinks edge      │ C3 verdicts + HostPolicy (CT-332…335) at permit minting ▲            ▲ subresource permits (CT-098)
   │                       └───────────────────────────────────────────────────────────┤            │
 demand aggregates (k-gated)                                       C6 live fetch (user identity) ─┘      C5 render pools (no route)
```

**Plane-wide rules.** Eight threads run through all six sections (`Y3` §4.3):
1. **One ownership unit.** The vbucket (registrable domain mod 4,096) partitions the frontier, the schedule, politeness state, crawl cells, render placement and live-fetch flights. HD-11's shared admission accounting between the background and user identities is therefore realised by routing, not by a distributed counter. The few cross-partition cases (read-region live fetch, shared-hosting addresses, operators, third-party subresource hosts, salted mega-domains) use one lease service (CT-334, §IV.3).
2. **One HTTP client.** The cell's egress gateway (one cell = one node; `70_X10` D1; ADR-078 item 1) is the only process with an internet route (§IV.4).
3. **Observations, never derivations,** for anything that cannot be reproduced: a fetch, a 304 validation, a render and a live fetch (INV-1, INV-35).
4. **Hints are not observations.** Sitemaps, `lastmod`, push, canonicals and demand reorder or price work. Content comes only from our own fetch.
5. **Budgets are prices, and nothing is silently dropped** (INV-26, INV-28, INV-165, INV-8).
6. **Demand and user traffic enter shared state only as gated aggregates** (INV-30, INV-40).
7. **Policy fails toward politeness** (INV-166, INV-168).
8. **Acquisition is not usage.** Robots governs fetching, noindex and owner requests govern removal, and AI-usage preferences govern which surfaces may use a page.

**Seams.** Part I owns the wire (`/contents` §I.6.2; the freshness state machine §I.3.7). §III.4 owns `url_key`, `obs_id` and the clocks, and §III.5 owns the lanes (LD1, LD2, LR1, L0, L4). §III.7 owns P-OBS, and §III.10 the removal model. §III.13 owns regions, §III.14 the invariants and §III.15 the contracts. Downstream, §V.1 extracts links and the insufficiency signal, §V.3 selects the serving canonical, §VI.1 stores observations and heads, and §VI.4 carries the `docs.outlinks → C1` edge (ADR-010). §VIII.5 owns the entity-page host set, §XI.1 the live quotas, §XII.2 the drill catalogue (CT-360), §XII.3 the acquisition posture and `major_engine_tokens`, and Part XIV the crawl-state store product. Numbers are Appendix H lines (`H:<id>`, worksheet v4 · price book v2, GCP; ADR-075; `73_X13`).

**Drill ids.** Drills use the global form `<ROW>-FD-<n>` (ADR-059 item 6). The notes' local ids map mechanically: C1's `C1-Fn` is `C1-FD-n`, C2's `C2-Fn` is `C2-FD-n`, C6's `FD-C6-n` is `C6-FD-n`, and the C3, C4 and C5 banks' `FD-n` are `C3-FD-n`, `C4-FD-n` and `C5-FD-n`. REQ hooks keep the local form verbatim.

**Invariant ids** (O6-consistency-separation-12; the register is §III.14.3). `70_X10`'s provisional ids map as INV-X10-a → INV-31 (refined: one cell is one node), INV-X10-b → INV-208, INV-X10-c → INV-209, INV-X10-d → INV-168 (extended: domain and CDN 429 signals only lower or freeze), INV-X10-e → INV-210. This Part cites the register ids, with the provisional form in parentheses once.

**The plane-wide requirement.** The crawl floor stated in the reference product's public job posting (S-001) is a requirement on this Part. The design point that exceeds it is `H:success_per_day` = 7.64×10⁹ successful fetches/day (design point), against ≥ 10⁸ pages/day (role target, E3, CL-055). The two populations are not ratioed (REQ-A7-05).

- **REQ-A5-08 (MUST)** `stage: spec` — *it constrains the C-stream sections of this spec, and its hook is a crosswalk check.* The C-stream sections size and design for ≥10⁸ pages/day as the posting-anchored floor, with the design point taken from B2. They specify politeness and rate limiting across ≥10³ concurrently active domains, dynamic content and rendering, an anti-bot posture, and coverage-efficiency scheduling. Browser-automation tools appear only as compared options. *Acceptance:* crosswalk rows #1–#6 map to REQs. *(source: Exa's public job postings, S-001, dated by `publishedAt`, retrieved 2026-11-29)*

The public-posting crosswalk rows (phrases from S-001; §0.2.1 says where the numbered crosswalk went) map to this Part's REQs as follows:
- #1, a crawler for 100M+ pages a day → REQ-C1-06, REQ-C4-15, REQ-X2-08;
- #2, politeness and rate limiting across thousands of domains (`H:active_hosts_min` = 114,997 concurrently active hosts, design point) → REQ-C3-07, REQ-C3-09, REQ-A6-04;
- #3, dynamic content, JavaScript rendering and anti-bot measures → REQ-C5-01, REQ-C5-03, REQ-C3-10, REQ-C5-17, REQ-X2-06;
- #4, scheduling for coverage efficiency → REQ-C2-02, REQ-C2-18;
- #5, browser-automation tooling → REQ-C5-24 (a managed provider only if it routes every request through our gateway), with the tools as compared options in §IV.5.8;
- #6, a crawler that works for any website → REQ-C1-02, REQ-C4-10, REQ-C5-01.

## §IV.1 Discovery and the frontier

### §IV.1.1 Problem & product contract

- **In scope:** a stable URL identity under a versioned normalisation policy; intake from every discovery source with provenance; an exact seen-test; budgeted admission that resists traps; the URL registry, the hot due set and the host workbench; applying fetch outcomes; policy migrations.
- **Out of scope:** when to fetch (§IV.2), whether and how fast (§IV.3), who fetches (§IV.4), link extraction (§V.1), the serving canonical `doc_key` (§V.3), table storage (§VI.1).
- **Assumptions:** 2×10¹² tracked URLs against 10¹¹ served documents; links arrive on the E4 `docs.outlinks → C1` edge (ADR-010; §VI.4); the deny set (CT-071) is mirrored into the registry.
- **The hard part:** deciding exactly, at ≈ 3.5×10⁶ link occurrences a second, whether a URL is new, without ever losing one and without letting a trap or one tenant fill the frontier.

C1 serves every surface indirectly through corpus coverage (Search §I.6.1, Contents §I.6.2, Snapshot §I.6.9). It owns no wire field.

### §IV.1.2 Requirements

**Functional.**

- **REQ-C1-01 (MUST)** `stage: S0` The `url_key` is a 128-bit truncation of a collision-resistant hash of `norm_url_p`. `p` is stored per row and not mixed into the hash. *Acceptance:* the key derivation test vectors pass, and a policy bump re-keys only the URLs whose normal form changed. *(source: `15_C1`)*
- **REQ-C1-02 (MUST)** `stage: S0` The normaliser is one versioned library (CT-C1-05 [CT-081]) and is idempotent (`norm(norm(u)) = norm(u)`), deterministic and network-free. Every URL comparer pins the same `p`. *Acceptance:* a property test over ≥ 10⁶ fuzzed URLs; the gateway, C6, C4, D1 and I3 report the same `p` per release. *(source: `15_C1`)*
- **REQ-C1-10 (MUST)** `stage: S0` Every registrable domain has a new-URL admission budget scaled by independent-domain reputation and observed yield. Over-budget and quarantined candidates are deferred, never deleted. *Acceptance:* the calendar-trap drill (C1-F1) caps admissions at `B_d` while a high-yield domain's budget rises within one day. *(source: `15_C1`)*
- **REQ-C1-03 (MUST)** `stage: S0` Policy p₀ contains only the D2 [§IV.1.5] rewrites. Parameter order, `www`, the trailing slash, path case and scheme are never folded into the key. *Acceptance:* a negative test vector suite (pairs that must stay distinct). *(source: `15_C1`)*
  - *Clarified (O5-crawl-2):* "the D2 rewrites" are the seven steps and the strip list of §IV.1.5's **Policy p₀**.
- **REQ-C1-04 (MUST)** `stage: S0` Redirects, `rel=canonical`, sitemap declarations and learned rules create alias edges (CT-C1-04 [CT-080]) with their evidence. Edges are revocable, except `policy_migration` edges, which are permanent. *Acceptance:* the rule-revocation drill (C1-F3) restores independent keys without touching history. *(source: `15_C1`)*
- **REQ-C1-07 (MUST)** `stage: S0` Registry merges of discovery statistics are idempotent (min/max/OR/union). Outcome fields apply in generation order. *Acceptance:* duplicate and reorder injection on the discovery log and on CT-B3-10 leaves the registry unchanged (INV-13, INV-16). *(source: `15_C1`)*
- **REQ-C1-08 (MUST)** `stage: S0` The frontier has three tiers (registry, hot due set, workbench). Hot set and workbench are rebuildable from the registry plus C2's schedule. *Acceptance:* the owner-loss drill (C1-F5) rebuilds one vbucket with no lost or duplicated admitted URL. *(source: `15_C1`)*
- **REQ-C1-09 (MUST)** `stage: S0` Partitioning uses the registrable domain under a pinned PSL snapshot. A PSL change is a scoped migration. *Acceptance:* the PSL-split drill (C1-F9). *(source: `15_C1`)*
- **REQ-C1-11 (MUST)** `stage: S0` Every candidate carries `source_class` and `source_ref`, and the registry answers "why is URL X tracked / not fetched?". *Acceptance:* a K2 debug query returns the first discovery source, budget state and last outcome for sampled URLs. *(source: `15_C1`; ADR-006)*
- **REQ-C1-12 (MUST)** `stage: S0` Push and sitemap data are hints, and content is only ever from our own fetch. Sitemap scope and cross-host rules are enforced. Owner push requires key-file verification. *Acceptance:* off-scope sitemap entries are rejected (counted), and an unverified push gets 403/202, never admission. *(source: `15_C1`; ADR-006)*
  - *Amended by ADR-006 D6:* owner push (CT-083) is C1-tier intake and nothing of it is built at C0; forwarding submissions to or from other engines is out of scope and needs its own K3 review.
- **REQ-C1-13 (MUST)** `stage: S0` Tenant-requested URLs enter the shared frontier only through the D7 [§IV.1.7] gate. ZDR traffic never contributes. Suppressed URLs are never re-admitted by any source. *Acceptance:* a ZDR request produces no candidate; a suppressed URL re-discovered by a link stays `suppressed`. *(source: `15_C1`; ADR-002, ADR-006, ADR-050)*
  - *Amended by ADR-006 D5 and ADR-050 §1–§2:* a demand-only URL enters the shared frontier only when ≥ 3 distinct non-ZDR teams named it (or it was independently discovered), the capability-URL heuristic passes and it is not denied, and it stays flagged `demand_only`; `suppressed` stays absorbing for discovery, and only a CT-071 lift drives `suppressed(do_not_fetch) → lifted → admitted`.
  - *Amended by ADR-074 item 5 (Q-43(c)):* admission counts distinct non-ZDR teams; no team is pinned to a region (REQ-X7-02).
- **REQ-X10-08 (MUST)** `stage: S0` The capability-URL heuristic is `CapabilityHeuristic@v` (CT-X10-2), holding `cap-entropy@1` and `share-patterns@1` as specified in 70_X10 D6. It runs on the URL as supplied, fragment included. C1's demand gate and REQ-K3-33 read one version. Changes that make it fire less need K3 review and a fixture update. *Acceptance:* fixture `C1-FX-1`: every vector classifies as stated, misses on the fixed-seed 96-bit random sets are ≤ 1%, and no positive yields a frontier candidate at k ≥ 3. *(source: `70_X10` D6; ADR-078 item 5)*
  - *Trace:* → §IV.1.7.5 (the estimator, the pattern set and the update rule); §IV.1.9 (C1-FD-7); §IV.1.11 (the K1 firing-share report, the C1-FD-7 incident count).
- **REQ-X2-86 (MUST)** `stage: S1` — *the entity-page host set exists from S1, when the G5 renderer (CT-378) ships.* C1 drops `UrlCandidate`s on the entity-page host set, with the counted reason `ke_self_host`. *Acceptance:* a fixture outlink to an entity page is dropped and counted, and INV-26's audit shows no uncounted loss. *(source: `59_X2`; ADR-073)*
- **REQ-C1-14 (SHOULD)** `stage: S0` Links are extracted from every non-byte-identical fetch, independent of the re-embed gate, including the rendered DOM when C5 renders. *Acceptance:* a hub page whose links changed but whose main-text Simhash did not still yields its new links. *(source: `15_C1`)*
- **REQ-C1-18 (SHOULD)** `stage: S0` A normalisation-policy migration runs as scan → alias edges → dry-run fan-in report → dual-read → forward pointer move, and never rewrites crawl history. *Acceptance:* the C1-F4 drill aborts before the pointer moves. *(source: `15_C1`)*
- **REQ-C1-19 (MAY)** `stage: S0` Bootstrap from open-crawl URL indexes and host ranks as `bootstrap` candidates and priors only. *Acceptance:* no bootstrap row ever carries a `t_fetch`. *(source: `15_C1`)*
- **REQ-C1-20 (MAY)** `stage: S0` WebSub subscriptions for hub-enabled feeds renew before lease expiry, with a per-subscription secret. *Acceptance:* an expiring-lease test renews with no gap, and an unsigned distribution is ignored. *(source: `15_C1`)*

**Non-functional.**

- **REQ-C1-05 (MUST)** `stage: S0` The seen-test is exact. A probabilistic positive never excludes a URL. Every rejected candidate is counted under a named reason. *Acceptance:* injecting a 3× filter overload loses 0 URLs (C1-F2); the rejection-reason counters reconcile with intake counts. *(source: `15_C1`; ADR-007)*
  - *Trace:* → §IV.1.7.1; §IV.1.9 (C1-FD-2, C1-FD-8); §IV.1.11 (filter FPR per run, rejection-reason counters).
- **REQ-C1-06 (MUST)** `stage: S8 (profile at S0)` Discovery lookups and inserts are batched per vbucket, with no per-link RPC. *Acceptance:* at the N2 peak rate in a load test, the message rate to the owners is ≤ 1% of the link rate. *(source: `15_C1`; ADR-007)*
  - *Trace:* → §IV.1.7.1; §IV.1.9 (C1-FD-8); §IV.1.11 (exact lookups/s, per-vbucket skew).
  - *Stage split (O4-decomposability-3):* batching with no per-link RPC is built at S0. The S0 profile runs at the v0 link rate with the same ≤ 1% message budget. The N2 design-point peak (≈ 3.46×10⁶ links/s) is the S8 load test.
- **REQ-C1-16 (SHOULD)** `stage: S0` Clock `t_disc` and lanes LD1 and LD2 exist. LD2 for high-trust fast-path classes targets p50 ≤ 2 min and p99 ≤ 15 min (PROPOSED). *Acceptance:* canary feed items measured end to end, and L0 decomposed into LD1 + LD2 + L1i. *(source: `15_C1`; ADR-006, ADR-059)*
  - *Trace:* → §IV.1.7.3; §IV.1.9 (the LD2 poller-stall drill); §IV.1.11 (LD2 SLI).
- **REQ-C1-17 (SHOULD)** `stage: S0` Never-fetched, low-trust URLs not re-discovered for 180 days expire to tombstones. Fetched URLs never expire from identity. *Acceptance:* the tracked-population projection stays within the ×3 headroom of the design point over a simulated year. *(source: `15_C1`)*
  - *Trace:* → §IV.1.7.2; §IV.1.9 (C1-FD-1); §IV.1.11 (new tracked URLs/day, tracked-population projection).
- **REQ-C1-15 (SHOULD)** `stage: S0` K2 exports: links per parsed page, the LRU discard rate, exact lookups/s, filter FPR per run, front size, per-vbucket skew, deferred backlog per domain, and new tracked URLs/day. *Acceptance:* the metric catalogue lint finds each, with its population. *(source: `15_C1`)*
  - *Trace:* → §IV.1.11 (the catalogue itself); §IV.1.9 (every drill's detect column).

### §IV.1.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Tracked URLs | 2.00×10¹² | URLs tracked, not fetched, not served | E1 anchor | 128-bit keys; registry ≫ fetched set; expiry of never-fetched URLs | `H:tracked_urls` · design point |
| Served documents | 1.00×10¹¹ | documents in T0–T2 | E1 anchor (E5 split) | most of the frontier is never fetched: discovery is a selection problem | `H:served_docs` · design point |
| Link occurrences | ≈ 3.46×10⁶/s mean | links from non-identical fetches (≈ 49 per page) | derived (E5 on E4) | batched, partition-local exact checks; no RPC per link | `15_C1` N2 · design point |
| Exact lookups after the LRU | ≈ 3.5×10⁵/s | key-index probes | derived | NVMe point reads, not messages | `15_C1` N4 · design point |
| Exact URL-seen index | 48.0 TB per copy | 24 B per tracked URL | derived | exactness lives on NVMe; the filter only accelerates | `H:url_index_bytes` · design point |
| Bloom pre-filter | 2.40 TB | 1% FPR over tracked URLs | derived | "definitely new" only | `H:bloom_bytes` · design point |
| Hot due set | 6.96×10¹⁰ URLs; 13.9 TB | URLs due within 7 days | derived | the hot tier is a cache rebuildable from the registry | `H:frontier_hot_urls`, `H:frontier_hot_bytes` · design point |
| Cold registry | 120.0 TB | tracked URLs at 60 B | derived | columnar object storage, sorted by vbucket | `H:frontier_cold_bytes` · design point |
| Crawl-state KV | 160.2 TB per copy; 439.7 TB stored; 16 storage-dense nodes (z4m-highmem-48; 18 at the ×3 switch) | core × `kv_replicas` 3 plus near-dup state × `dup_state_replicas` 2 | derived | node count and the store role (ADR-007 D5; REQ-X5-05, §II.8) | `H:kv_state_bytes`, `H:kv_stored_bytes`, `H:kv_nodes` · design point |
| One vbucket | 4.9×10⁸ URLs; 29 GB cold | URLs per vbucket at V = 4,096 | derived | an owner-loss rebuild reads one 29 GB slice | `15_C1` N11 · design point |
| Never-fetched accrual without expiry | ≈ 2.7×10¹²/year | URLs | derived | 180-day expiry of never-fetched, low-trust URLs | `15_C1` N9 · design point |
| Reference build | 1.00×10⁷ | URLs tracked | hypothetical | one process with an embedded ordered store | `H:tracked_urls` · v0 |

### §IV.1.4 Interfaces / API

**Core entities.**
- `UrlCandidate`: a URL plus `source_class`, `source_ref`, trust and hints, from any discovery source.
- URL registry row: identity, discovery statistics, state, outcome mirror, schedule fields and policy flags.
- Alias edge: an evidence-carrying, revocable equivalence between two `url_key`s.
- Normalisation policy `p`: the versioned rewrite set.
- Host and domain records: budgets, patterns, feeds, sitemaps and push state.

**Contracts produced:** CT-078 (registry and change feed; field-level single writers, outcomes in `g` order), CT-079 (`GetReady` with a 120 s checkout TTL, at-least-once, once by `g`), CT-080 (alias edges, revocable except `policy_migration`), CT-081 (the normalisation policy artefact, pinned per release), CT-082 (host and domain discovery record), CT-083 (owner push intake, C1 tier) and CT-X10-2 (`CapabilityHeuristic@v`, the versioned capability-URL heuristic; owner C1, reviewer K3; read by REQ-K3-33; ADR-078 item 5).

**Contracts consumed:** CT-077 candidates from D1 over the E4 edge (CT-109 names C1 as a consumer, ADR-010), from C5 rendered links, C3 robots sitemap hints (CT-339), pollers, push and bootstrap. Also CT-074 outcomes (applied in `g` order), CT-071 deny records (mirrored into `suppressed` and `do_not_fetch`), CT-084 schedule fields (stored, written only by C2), CT-335 host readiness from C3, CT-124 host features from D3 (a consumer join, ADR-012), and the entity-page host set from CT-378 (ADR-073 §1). Every effect is idempotent under at-least-once delivery (INV-16).

### §IV.1.5 Data model

- **Identity** (§III.4; ADR-008). `url_key = trunc128(H(norm_url_p))` with H collision-resistant; `p` is stored in the row, not hashed. `host_key = H64(host)`, `domain_key = H64(registrable domain under a pinned PSL)`, `vbucket = H(domain_key) mod 4,096`, with salted sub-partitions for oversized domains. V = 4,096 is a PROPOSED sizing constant (`15_C1` N11; `18_C4` N9): at 2×10¹² tracked URLs, one vbucket holds ≈ 4.9×10⁸ URLs, a 29 GB cold registry slice (the rebuild unit) and an 11.7 GB key-index slice, and carries ≈ 28 attempts/s (`attempts_per_s` ÷ 4,096). At `H:crawl_cells_active` 39 single-node cells that is `H:vbuckets_per_cell` ≈ 105 vbuckets per cell, so losing one node moves ≈ 1/39 of the crawl through one quiet period (ADR-078 item 1; REQ-X10-01; O6-coverage-fidelity-9). If a cell would own fewer than 16 vbuckets (≈ 256 cells), V rises to 16,384 by a split migration (`18_C4` §11). Policy p₀ holds only false-positive-free rewrites plus a small strip list: never parameter order, `www`, the trailing slash, path case or scheme.
- **Policy p₀** (`15_C1` D2; the D2 rewrites REQ-C1-03 names). In order: (1) parse and serialise with the pinned URL-Standard parser, whose version is part of `p`; (2) lowercase the scheme and host, and apply UTS #46 IDNA to ASCII; (3) drop the default port, and turn an empty path into `/`; (4) remove dot-segments, uppercase percent-encoding hex, and decode unreserved characters; (5) drop the fragment; (6) remove the **global strip list**: `utm_*`, `gclid`, `fbclid` and like click identifiers, with a per-host opt-out when sampled digests disagree; (7) accept only `http` and `https`, reject userinfo, reject a normalised length above 8 KiB, and penalise lengths above 2,048 characters in the domain budget. **Never folded into the key:** parameter order, `http` versus `https`, `www.` versus the bare host, the trailing slash, path case, and session-id stripping beyond the strip list. Each of these can become a learned host rule, an alias edge activated only after ≥ 20 agreeing digest pairs and no disagreement (PROPOSED; §IV.1.7.4). p₀ is idempotent (`norm(norm(u)) = norm(u)`) and never fetches.
- **Registry row** (cold, columnar, sorted by vbucket, reversed host, path; ≈ 60 B per URL): identity; discovery statistics merged min/max/OR/union (`t_disc_first`, `t_disc_last`, `src_mask`, `best_src_trust`, `ref_domains_sketch`, `hub_yield`); untrusted hints; the state machine `discovered → admitted | deferred(tier) | excluded(reason) → fetched_ok | fetched_err | redirected | gone | expired | suppressed`, with `demand_only`; the outcome mirror (applied if `g > applied_g`); alias fields; C2's schedule fields; and the policy flags `do_not_fetch` and `capability_risk`.
- **URL-seen key index** (crawl-state KV, NVMe, 24 B per URL): `url_key → {state, hot, src_mask, last_fetch_day, run ref}`. It is rebuildable from the registry, so its replicas are an availability choice.
- **Hot due set** (KV, 200 B per URL): URLs due within 7 days, ordered by `(vbucket, host_key, next_due, −priority)`.
- **Workbench** (RAM per vbucket owner): a heap of hosts keyed by readiness from C3, each with a bounded queue (≤ 32 URLs) in C2 priority order.
- **Host and domain records** (≈ 1 KB per host): `B_d`, referring-domain cardinality, bootstrap prior, trap score, a pattern table with 7-day yield, feeds, sitemaps, WebSub leases, push verification and the soft-404 probe.
- **Discovery log:** batches of CT-077 per producer table version, retained ≥ 7 days for replay.
- **Retention:** fetched URLs never expire from identity; never-fetched, low-trust URLs expire to tombstones after 180 days without re-discovery.

### §IV.1.6 High-level design

**Write path.**
1. Sources emit `UrlCandidate` batches: the E4 outlinks edge (one pointer record per document version), pollers for feeds, sitemaps and hubs, robots `Sitemap:` hints, C5 rendered links, push, bootstrap and the k-gated demand candidates.
2. The stateless intake normalises each URL under the pinned `p`, derives `url_key` and shuffles the batch to the owner of its vbucket (about 88% stay local).
3. The owner sorts each batch by key, removes repeats with an LRU, asks the filter for "definitely new", and checks every remaining key against the exact index in one batched pass.
4. Admission drops entity-page hosts (`ke_self_host`) and suppressed or `do_not_fetch` URLs (counted), then applies the domain budget `B_d`: over-budget and quarantined candidates are deferred into backoff tiers, never deleted.
5. Admitted URLs are appended to the registry and change feed (CT-078). C2 writes their schedule fields.
6. URLs due within 7 days enter the hot due set. The workbench keeps per-host queues in C2 priority order, ready when C3 says so.
7. C4 checks work out through `GetReady` (CT-079). Outcomes return through CT-074 and apply to the mirror in `g` order.

**Read path.** K2's debug query answers "why is URL X tracked, or not fetched?" from `source_class`, `source_ref`, budget state and the last outcome (REQ-C1-11).

**On-demand path.** C6 emits demand candidates for URLs that tenants request. They enter only through the gate of §IV.1.7.

```
 E4 outlinks · pollers · CT-339 · C5 links · push · bootstrap · demand gate
        │ CT-077 batches
        ▼
 intake: normalise (p) → url_key → shuffle by vbucket
        ▼
 vbucket owner: sort → LRU → filter ("definitely new") → EXACT index (NVMe)
        │ drop ke_self_host / suppressed (counted) → budget B_d (defer, never drop)
        ▼
 registry + change feed (CT-078) ◀── C2 schedule fields (CT-084)
        ▼
 hot due set (≤ 7 d) → workbench (per host, C2 order, C3 readiness) → GetReady (CT-079) → C4
        ▲                                                                   │
        └──────────── outcomes in g order (CT-074) ◀── observation layer ◀──┘
```

```mermaid
flowchart TD
  S[Sources: E4 outlinks, pollers, robots sitemaps, C5 links, push, bootstrap, demand gate] -->|CT-077| I[Intake: normalise under p, url_key, shuffle by vbucket]
  I --> O[Owner: sort, LRU, filter, exact index]
  O --> A[Admission: entity-host drop, deny mirror, budget B_d, defer]
  A --> R[Registry and change feed CT-078]
  C2[C2 schedule fields CT-084] --> R
  R --> H[Hot due set]
  H --> W[Workbench per host]
  C3[C3 readiness CT-335] --> W
  W -->|GetReady CT-079| C4[C4 cell]
  C4 -->|CT-074 outcomes in g order| R
```

### §IV.1.7 Deep dives

#### §IV.1.7.1 The seen-test is a stream join, not a lookup

*Discharges* REQ-C1-05 and REQ-C1-06. *Invariant:* INV-26 (no silent URL loss). Each parsed page emits about 49 links, and most repeat on every page of the host. Sorting a batch by `url_key` per vbucket turns millions of random probes a second into sequential merges, the LRU removes cross-batch repeats, and the filter removes known keys only as a certainty about novelty. A probabilistic positive never excludes a URL. The shape is a buffered merge with an index in place of a full rescan, because NVMe random reads are cheap and messages are not (ADR-007 D5 makes the store a role: batched point operations per vbucket, conditional writes, ordered range reads, bulk rebuild). **Chose** an exact, batched index with filters as accelerators; **switch when** the key index passes ≈ 10¹³ keys (240 TB per copy), then move older keys to sorted runs checked by periodic merges.

#### §IV.1.7.2 Traps are a budget, and expiry is arithmetic

*Discharges* REQ-C1-17 (and the functional REQ-C1-10). *Invariants:* INV-26, INV-6. Spam and traps scale by minting hosts under one paid domain, so the admission budget `B_d` is per registrable domain (under the PSL private section), scaled by independent referring domains and observed unique yield, while politeness stays per host (§IV.3). Over-budget candidates are deferred into backoff tiers and re-tested, never deleted. Without expiry, never-fetched URLs accrue at ≈ 2.7×10¹² a year (`15_C1` N9), so never-fetched, low-trust URLs not re-discovered for 180 days become tombstones. **Chose** defer-not-drop budgets plus expiry of never-fetched keys only; **switch when** the tracked-population projection leaves its ×3 headroom, then tighten expiry thresholds.

#### §IV.1.7.3 New URLs within minutes

*Discharges* REQ-C1-16 and REQ-X2-11. *Invariant:* INV-7 (registered clocks; `t_disc` and lanes LD1, LD2 are in registry v2, ADR-059 items 1–2). News sitemaps cover two days with ≤ 1,000 entries, so polling them every few minutes with a conditional GET is cheap. WebSub gives push for feeds with hubs. A definitely-new candidate from a high-trust fast-path class takes the fast path. C2 gives a never-fetched URL a prior-based value `V₀` and a deterministic order, and fast-path first fetches carry `lane_hint = fresh` against the discovery account (ADR-006 D1). LD2 p50 ≤ 2 min plus L1i p50 ≤ 5 min puts a fed article in the index about 7 min after we see the feed. **Chose** source-class fast paths; **switch when** LD2 p99 for fast-path classes misses 15 min for a week, then add poll capacity before widening the fast-path classes.

#### §IV.1.7.4 Normalisation stops at "safe"

*Discharges* REQ-C1-18's migration rule (and the identity REQs). *Invariants:* INV-27, INV-1, INV-12. A false negative (two keys, one resource) costs a wasted fetch and is later repaired by an alias edge. A false positive (one key, two resources) silently merges histories, attributions and removal state, and cannot be undone. Equivalence evidence (redirects, `rel=canonical`, sitemap declarations, learned rules) therefore becomes revocable alias edges, never a re-key. A policy change runs scan → alias edges → dry-run fan-in report → dual-read → forward pointer move, and never rewrites crawl history. **Chose** a conservative p₀ plus edges; **switch when** measured duplicate fetches from unfolded variants exceed the cost of a scoped migration for a rewrite class.

#### §IV.1.7.5 The demand gate and the capability-URL heuristic

*Discharges* REQ-C1-13 (the D7 gate). *Invariants:* INV-4, INV-147 (tenant confinement). A URL a tenant asked for may be a capability URL: a share link or a secret-token path that grants access to whoever holds it. Admitting it to the shared frontier would turn one tenant's request into a cross-tenant disclosure. A user-requested URL (from Contents, Websets imports, agent browsing or live-fetch outlinks) therefore becomes a `demand` candidate only if every condition holds (`15_C1` D7, as amended by ADR-006 D5 and ADR-050): the traffic is non-ZDR; the URL is public scope, not a C3 tenant corpus; ≥ 3 distinct non-ZDR teams named it, or it was independently discovered by `link`, `sitemap` or `feed`; the **capability-URL heuristic** does not fire; and no suppression or deny record covers it. The heuristic fires on either of two things: a path or query token of high estimated entropy (≥ 96 bits), or a known share-link pattern. A firing sets `capability_risk` on the registry row. Demand-only URLs stay flagged `demand_only` until independent discovery arrives. *Fixture set for REQ-C1-13's acceptance* (the `capability-url` vectors): positives are a ≥ 96-bit random path token, a ≥ 96-bit random query token and one URL per listed share-link pattern; negatives are numeric and slug ids, short hex ids and ordinary UTM-tagged URLs. Each must classify as stated, and no positive may produce a frontier candidate even at k ≥ 3; the set is fixture `C1-FX-1` in CT-383 (REQ-X10-11). **The heuristic as configuration** (`70_X10` D6; ADR-078 item 5; REQ-X10-08). One versioned artefact, `CapabilityHeuristic@v` (CT-X10-2; owner C1, reviewer K3), holds the estimator and the pattern set; C1's gate and REQ-K3-33 read the same version. It runs on the URL as supplied, fragment included, before normalisation.

- **Estimator `cap-entropy@1`** (deterministic; a bit count per URL; the URL fires at ≥ `cap_entropy_bits_min` = 96, `15_C1` D7):
  1. *Tokens:* every path segment and every query and fragment value, percent-decoded once; a trailing file extension of ≤ 5 alphanumerics is dropped from the last segment. Query keys are not tokens; the pattern set matches them.
  2. *UUIDs:* a canonical UUID (8-4-4-4-12 hex) scores by version: v4 → 122 bits, v7 → 74, other versions → 0.
  3. *Pieces:* split each token at characters outside `[A-Za-z0-9_-]`. If a piece splits at `-` or `_` into ≥ 2 word-like sub-pieces and those make up at least half of the sub-pieces, it is a slug and the sub-pieces are scored separately (word-like: `[A-Z]?[a-z]{2,}`, `[A-Z]{2,5}` or all digits). Otherwise the piece is scored whole.
  4. *Score a piece of length n:* all digits → 0 bits unless n ≥ 29, then n × log₂10; letters only with uppercase ≤ n/3, or all-uppercase with n ≤ 8 → 0 bits; otherwise take the smallest alphabet A containing the piece (hex 16, which must mix digits and letters; base36; base62; base64url; a mixed-case alphanumeric piece is credited 64). *Shannon gate:* a piece whose empirical Shannon entropy is < 0.70 × log₂ min(n, |A|) scores 0 bits; otherwise it scores n × log₂|A|.
  5. *URL score:* the maximum over its pieces, never the sum (summing makes long slugs fire).
- **Pattern set `share-patterns@1`** (any match fires):

| id | Match |
|---|---|
| SP-1 signed-URL keys | a query key, case-insensitive, equal to `x-goog-signature`, `x-goog-credential`, `sig` (with `se` or `sv` present), `signature` (with `expires` or `awsaccesskeyid` present), or ending in `-signature` |
| SP-2 OAuth artefacts | key `code` in a query that also carries `state`, or key `access_token`, `id_token` or `refresh_token` anywhere (query or fragment) |
| SP-3 JWS-shaped value | any token matching `eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*` |
| SP-4 token-named keys | key ∈ {`token`, `auth`, `auth_token`, `key`, `apikey`, `api_key`, `secret`, `password`, `pwd`, `passwd`, `session`, `sessionid`, `sid`, `invite`, `invite_code`, `share_token`, `otp`, `reset_token`, `login_token`, `magic`} with a value scoring ≥ `cap_entropy_bits_key_min` = 32 bits |
| SP-5 share-marker paths | a path segment ∈ {`s`, `share`, `shared`, `sharing`, `invite`, `join`, `d`, `f`, `file`, `folder`, `view`, `preview`, `dl`, `download`, `reset`, `verify`, `confirm`, `activate`, `unsubscribe`, `magic`, `login`, `auth`, `callback`, `oauth`} followed later in the path by a piece scoring ≥ `cap_entropy_bits_marker_min` = 64 bits |

- **Update rule.** Adding a pattern or lowering a threshold (the heuristic fires more) needs no review. Removing a pattern or raising a threshold needs K3 review and a fixture update (INV-210; `70_X10` INV-X10-e). Every C1-FD-7 incident adds a pattern and a fixture vector within 7 days. A version change re-scores `capability_risk` on `demand_only` registry rows. Product-specific share-link shapes of named services are not listed; they enter through this rule.
- **Measured on a prototype** (`70_X10` D6; not committed; reproducible from the rule): misses at 96 bits are 0.6–0.7% for 16-character base64url and 0.02% for 24-character hex; numeric ids, slugs, short hex ids, UTM parameters, CamelCase titles, UUIDv7 and 11-character video ids do not fire. 24-hex ObjectIds and 40-hex commit hashes do fire; a false positive only withholds demand-only admission, and the URL can still enter through `link`, `sitemap` or `feed`. The cost asymmetry sets the direction: a miss is a cross-tenant disclosure (INV-147), a false positive a delayed admission.

**Chose** the gate plus a conservative heuristic; **switch when** an owner removal of a capability URL admitted through demand occurs (C1-FD-7), then tighten the heuristic and widen the pattern list.

### §IV.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Exact batched key index + filters as accelerators | chosen: no silent loss, NVMe reads are cheap | > 10¹³ keys: sorted runs with periodic merges | ADR-007 |
| Bloom-only seen-set | rejected: a false positive loses a URL forever | never | — |
| Disk-bucket merges for every key | rejected at 2×10¹²: merge-period latency on the fast path | past ≈ 10¹³ keys (5× the design point), for older keys only (row 1) | — |
| Aggressive normalisation (sorted parameters, folded `www`) | rejected: false positives merge histories | a measured rewrite class proves safe | ADR-008 |
| Front/back priority queues bounded by URLs | rejected: memory scales with URLs; we keep its split as C2 priority and C3 readiness | small single-node crawls (v0 shape) | — |
| Per-domain budgets with deferral | chosen: traps scale by hosts under one domain | never for the rule; constants tune | ADR-006 |
| Owner push at C0 | rejected: extension-tier intake, hints only | C1 tier ships (S4) | ADR-006 D6 |
| Demand-derived admission without a gate | rejected: capability URLs and tenant leakage | never | ADR-006 D5, ADR-002 |
| Capability estimator: length × alphabet with word, slug and Shannon gates, plus a versioned pattern set (`CapabilityHeuristic@v`) | chosen: testable by fixture; fires on random tokens of ≥ 96 bits and known share-link shapes | a C1-FD-7 incident occurs, or the K1 firing share on GC-2 URLs exceeds 5% | ADR-078 |
| A fixed per-character Shannon limit (secret-scanner style), length × alphabet with no gates, or a learned classifier | rejected: per-character limits are capped by log₂ n on short tokens; ungated scoring fires on slugs and titles; a classifier is ruled out by HD-9 and is unauditable | never | ADR-078 |

### §IV.1.9 Failure modes & drills

| Fault | Detection (§IV.1.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Calendar trap: an endless `/cal/…` space | pattern growth with low unique yield; deferred backlog per domain | quarantine the pattern into backoff tiers; `B_d` holds | INV-26, INV-6 | C1-FD-1 |
| Filter saturation at 3× sizing | filter FPR > 3% per run | rebuild filters; exact checks absorb the load | INV-26 | C1-FD-2 |
| A bad learned rule strips `?id=` | digest disagreement in sampled verification | revoke the rule; keys become independent; history untouched | INV-1, INV-27 | C1-FD-3 |
| Normaliser regression (p+1 lowercases paths) | dry-run fan-in spike | abort before the pointer moves | INV-12, INV-27 | C1-FD-4 |
| vbucket owner loss | lease expiry; front-size drop | a higher epoch rebuilds hot set and workbench from the 29 GB slice and replays the log | INV-12, INV-16 | C1-FD-5 |
| Push flood from one verified host | submissions ÷ yield | per-host 429; budget cut; deferral | INV-6 | C1-FD-6 |
| A capability URL reaches the index via demand | owner complaint; `capability_risk` re-score | suppression plus `do_not_fetch` for the alias class | INV-4 | C1-FD-7 |
| Link storm: a sitemap index announces 10⁹ URLs | intake backlog per source; scope rejections | scope rules reject off-host entries; `B_d` caps; the log drains durably | INV-26 | C1-FD-8 |
| A PSL update splits a platform | registrable-domain count change in the PSL diff | scoped migration with new `domain_key`s | INV-27 | C1-FD-9 |
| Outcome `g = 42` arrives before `g = 41` | `applied_g` check | 41 goes to history only; the mirror keeps 42 | INV-13 | C1-FD-10 |
| A feed poller stalls | LD2 p99 for fast-path classes | restart the poller; backlog drains through the fresh headroom | INV-7 | the `15_C1` D11 poller-stall drill (global id assigned in CT-360, §XII.2; ADR-059 item 6) |

### §IV.1.10 Evolution

- **v0** (≈ 10⁷ tracked URLs): one process; an embedded ordered store holds registry and key index; the same normaliser, p₀ and test vectors; link, sitemap and seed sources; per-host queues in RAM; B₀-only budgets; no push, demand discovery or bootstrap. The contracts are the design-point ones.
- **Design point** (2×10¹² tracked): 4,096 vbuckets across cells; the crawl-state store at 16 nodes; WebSub; the demand gate; bootstrap priors; expiry; LD1 and LD2 SLIs. Push intake arrives with the C1 tier.
- **Past ≈ 10¹³ keys (5× the design point; the one trigger of §IV.1.7.1 and §IV.1.8):** the key index outgrows NVMe first; recent keys stay indexed and older keys move to sorted runs on object storage, checked by periodic merges; expiry thresholds tighten; V rises by a split migration.
- **Deliberately not built:** a link graph of our own (D3 owns it, ADR-010); a global URL dedup service across vbuckets; any normalisation that cannot be undone. **Does not change:** the identity rules, the contracts, defer-not-drop and the merge rules.

### §IV.1.11 Observability & evaluation

- **Metrics** (REQ-C1-15): links per parsed page; LRU discard rate; exact lookups/s; filter FPR per run; front size; per-vbucket skew; deferred backlog per domain; new tracked URLs/day; rejection counters by named reason (including `ke_self_host`), reconciled against intake counts for INV-26's audit.
- **SLIs:** LD2 per source class (fast-path p50 ≤ 2 min, p99 ≤ 15 min, PROPOSED) has a K2 SLI; LD1 is reported (§III.5; ADR-059 item 5).
- **K1 gate:** C1 ships no model. K1 reports (does not gate) the capability heuristic's firing share on a GC-2 URL sample, and K2 counts C1-FD-7 incidents (REQ-X10-08). Its policy artefacts (normalisation policy, budget constants) are class P diffs under ADR-065 item 4, and a normalisation change also runs the REQ-C1-18 migration with its dry-run report.

### §IV.1.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-C1-01 | S0 | key test vectors → pass; policy bump → only changed normal forms re-key | deterministic | L1 |
| REQ-C1-02 | S0 | ≥ 10⁶ fuzzed URLs → idempotence holds; five consumers → one `p` per release | deterministic | L1, L2 |
| REQ-C1-03 | S0 | negative vector suite → every pair stays distinct | deterministic | L1 |
| REQ-C1-04 | S0 | C1-FD-3 → independent keys restored, history untouched | deterministic | L3 |
| REQ-C1-05 | S0 | 3× filter overload → 0 URLs lost; reason counters reconcile | deterministic | L3 |
| REQ-C1-06 | S8 (profile at S0) | S0: profile at the v0 link rate → owner messages ≤ 1% of links; S8: load test at the N2 peak link rate, same bound | deterministic | L1 at S0; L7 |
| REQ-C1-07 | S0 | duplicate and reorder injection → registry unchanged | deterministic | L3 |
| REQ-C1-08 | S0 | C1-FD-5 → one vbucket rebuilt, no lost or duplicated URL | deterministic | L3 |
| REQ-C1-09 | S0 | C1-FD-9 → scoped migration completes | deterministic | L3 |
| REQ-C1-10 | S0 | C1-FD-1 → admissions capped at `B_d`; high-yield budget rises within a day | deterministic | L3 |
| REQ-C1-11 | S0 | sampled URLs → debug query returns source, budget state, last outcome | deterministic | L4 |
| REQ-C1-12 | S0 | off-scope sitemap fixture → rejected and counted; unverified push → 403/202 | deterministic | L1 |
| REQ-C1-13 | S0 | ZDR request → no candidate; re-discovered suppressed URL → stays suppressed | deterministic | L4 |
| REQ-C1-14 | S0 | hub fixture with new links, same Simhash → new links emitted | deterministic | L1 |
| REQ-C1-15 | S0 | metric-catalogue lint → each metric present with population | deterministic | L0 |
| REQ-C1-16 | S0 | canary feed items → LD1 + LD2 + L1i decomposition reported | agentic | L5, L7 |
| REQ-C1-17 | S0 | simulated year → tracked population within ×3 headroom | deterministic | L3 |
| REQ-C1-18 | S0 | C1-FD-4 → abort before the pointer moves | deterministic | L3 |
| REQ-C1-19 | S0 | bootstrap import → no row carries `t_fetch` | deterministic | L1 |
| REQ-C1-20 | S0 | expiring lease → renewed with no gap; unsigned distribution ignored | deterministic | L4 |
| REQ-X2-86 | S1 | entity-page outlink fixture → dropped, counted; INV-26 audit clean | deterministic | L1 |
| REQ-X10-08 | S0 | fixture `C1-FX-1` → every vector as stated; misses on fixed-seed 96-bit random sets ≤ 1%; no positive yields a candidate at k ≥ 3 | deterministic | L1 |

**Part XIII walks exercising §IV.1:** REQ-X1a-01 (first-fetch order), REQ-X1a-03 (the outlinks edge), REQ-X1a-08 (the canary URL), REQ-X1d-04 (the lift transition), REQ-X1-01 and REQ-X1-08 (stamps and lane SLIs), all in §XIII.1, §XIII.4 and §XIII.6.

**Hardening hook** (`61_X4` §5.5 C1 row; §XV.3): *day-one hook* CT-077…081, the 4,096-vbucket key space in ids, the exact seen-test with named rejections · *configured off at v0* the multi-node registry, push intake, bootstrap priors · *simulation proof* two cells on disjoint vbucket ranges plus a hand-off, with no silent URL loss (INV-26) · *cashed in* S4 (push), S8, S9.

### §IV.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-315, 2026-10): the index tracks about two trillion URLs and serves about a hundred billion pages.
> - **DISCLOSED** (S-032, crawler explainer, 2026-10-19): seeds are popular sites, previous crawls, sitemaps and owner submissions, and already-seen URLs are dropped.
> - **UNKNOWN** (CL-316, 2026-11-29): frontier storage, normalisation, seen-set, trap handling and push intake.

## §IV.2 Scheduling and refresh

### §IV.2.1 Problem & product contract

- **In scope:** when each admitted URL is fetched next (C2 is the single writer of `next_due`, `priority`, `refresh_class`, `crawl_class`); the budget split across crawl classes and hosts; change-rate estimation; the acquisition half of the fresh path (lane LR1, §III.5); aggregate demand as a value signal; hygiene ceilings; targeted recrawl requests; the "why was X fetched at t?" record.
- **Out of scope:** what is tracked (§IV.1), whether and how fast a host may be fetched (§IV.3), who fetches (§IV.4), render escalation (§IV.5), live fetch (§IV.6), value tiers (§V.3), the index half of the fresh path (lane L1i; §VI.4, §VIII.5).
- **Assumptions:** tier periods T0 daily, T1 weekly, T2 45 days are envelopes, not intervals (CF-055); the materiality verdict is computed downstream (ADR-009), and C2 reads it.
- **The hard part:** spending about 1.1×10⁵ attempts a second (mean; ≈ 1.5×10⁵ at peak) where a daily refresh of the served set would need 1.5×10⁶, while still bounding how stale any served page can become.

C2 serves the freshness clauses of Search and Contents (§I.6.1, §I.6.2; the state machine of §I.3.7) through the age of the indexed observation.

### §IV.2.2 Requirements

**Functional.**

- **REQ-C2-01 (MUST)** `stage: S0` C2 is the single writer of `next_due`, `priority`, `refresh_class` and `crawl_class`. Writes carry `sched_gen` and `owner_epoch` and are rejected when stale. *Acceptance:* the zombie-owner drill (C2-F10) produces zero accepted stale writes. *(source: `16_C2`; ADR-006, ADR-007)*
- **REQ-C2-02 (MUST)** `stage: S0` Scheduling is a threshold policy: `next_due = t_last + ι(Λ_eff)` from the crawl value V(τ) = (µ̂/Δ̂)·R₁(Δ̂τ). Λ_eff = Λ_class + λ_host + Λ_render·r. *Acceptance:* a simulator over a 10⁶-URL synthetic set reaches ≥ 97% of the Azar continuous optimum's freshness at equal budget. *(source: `16_C2`)*
  - *Clarified (O5-crawl-1; `16_C2` F2, D2):* "the Azar continuous optimum" is the stationary value-weighted freshness optimum of Azar et al. (PNAS 2018): crawl rates ρᵢ = √(µᵢΔᵢ/λ) − Δᵢ, with ρᵢ = 0 exactly when µᵢ/Δᵢ ≤ λ. R₁ and the closed form of ι(Λ_eff), including its ∞ case, are defined in §IV.2.7.1.
- **REQ-C2-03 (MUST)** `stage: S0` Every served `doc_key` is re-observed within T_max(tier) (PROPOSED 3/21/120 d), or carries a counted `host_unavailable`/`blocked` reason (INV-C2-b [INV-29]). *Acceptance:* the age-at-serve tail per tier never exceeds T_max outside counted reasons in a 30-day soak. *(source: `16_C2`; ADR-006)*
  - *Amended by ADR-006 D3:* the counted reasons are the closed, additive-only `miss_reason` enum (`host_blocked`, `host_unavailable`, `host_backoff`, `robots_unknown`, `crawl_delay`, `capacity_limited`); `blocked` reads `host_blocked`, and a miss with none of them is an alarm, not a count.
- **REQ-C2-04 (MUST)** `stage: S0` The class plan (CT-C2-04 [CT-087]) enforces floors and ceilings per class over 1-min windows, and total attempts ≤ `attempts_per_s_peak` (INV-C2-a [INV-28]). *Acceptance:* the C2-F1 and C2-F2 drills keep T0 and hygiene at or above their floors. *(source: `16_C2`; ADR-004, ADR-006)*
  - *Amended by ADR-004 D2:* INV-28's population is C2-dispatched logical requests (refresh tiers, discovery including polls and robots, fresh headroom, hygiene, probe, audit and recrawl); render subresource attempts and user-fetch attempts are separate populations with their own fleet bounds.
- **REQ-C2-05 (MUST)** `stage: S0` "Changed" is defined by D1's projection hash plus the materiality gate, compared only within one `change_def_version`. 304s and identical digests count as unchanged. *Acceptance:* the C2-F11 extractor-release drill produces no change wave, and the C2-F4 fake-change drill is contained. *(source: `16_C2`)*
- **REQ-C2-08 (MUST)** `stage: S0` Every refresh sends stored validators (If-None-Match before If-Modified-Since). A 304 commits a validation observation that advances `t_fetch` and the content head. *Acceptance:* a `maxAgeHours` request after a 304 refresh is served from cache with the new `observedAt`. *(source: `16_C2`)*
- **REQ-C2-09 (MUST)** `stage: S0` A `do_not_fetch` basis (owner, legal, erasure) is never scheduled. A basis-`noindex` URL is rechecked only at hygiene cadence. *Acceptance:* a schedule scan finds no due entry with a fetch-barring basis. *(source: `16_C2`; ADR-050)*
  - *Amended by ADR-050 §1:* `suppressed(recheck, basis ∈ {noindex, usage_pref})` is rechecked at the tier's T_max and lifted by the removal service when a newer observation lacks the directive; `suppressed(do_not_fetch)` is never scheduled, and a lift arrives as a CT-086 `suppression_lift` request.
- **REQ-C2-10 (MUST)** `stage: S0` Demand enters scheduling only as aggregates (CT-018 parts, CT-C2-05 [CT-088]). ZDR traffic and read-region executions contribute no per-document rows (ADR-006 D5). A per-document row requires ≥ k distinct tenants. *Acceptance:* the CT-C2-05 [CT-088] producer test drops one- and two-tenant documents, and a ZDR canary contributes nothing. *(source: `16_C2`; ADR-006)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the exclusion clause is folded as amended.
  - *Amended by ADR-006 D5:* one gate at the regional aggregator for every CT-018 part (k = 3 distinct teams; ZDR teams contribute only content-free counters; read-region executions contribute nothing; no query text and no tenant id).
- **REQ-C2-11 (MUST)** `stage: S0` Every observation records `crawl_class`, `sched_reason`, and V/Λ at dispatch. *Acceptance:* a K2 query answers "why was X fetched at t?" for sampled observations. *(source: `16_C2`; ADR-006)*
  - *Amended by ADR-006 D4:* these fields, plus `lane_hint`, `url_provenance` and the robots mode, are immutable observation-row metadata read through the version log; CT-074 stays a pointer message.
- **REQ-C2-19 (SHOULD)** `stage: S0` `RecrawlRequest` (CT-C2-03 [CT-086]) accepts the D9 [§IV.2.4] reasons, idempotently, with per-class admission and coalescing. *Acceptance:* duplicate requests yield one fetch; an owner-removal check is fetched within its 1 h deadline. *(source: `16_C2`)*
- **REQ-C2-20 (MAY)** `stage: S0` At v0, the scheduler may use bounded multiplicative interval adaptation (factors ≤ 0.4) behind the same contracts. *Acceptance:* the v0 contract tests pass against the design-point schemas. *(source: `16_C2`)*
- **REQ-X2-11 (MUST)** `stage: S0` Never-fetched URLs have a prior-based priority and a deterministic order. Fast-path first fetches carry `lane_hint = fresh`. *Acceptance:* X1a's 10⁴-candidate fixture; LD2 p50 ≤ 2 min for canary news-sitemap URLs. *(source: `59_X2`, was X2AS-11)*
  - *Amended by ADR-006 D1 (O4-fidelity-3):* the 10% exploration share of discovery stays reserved for low-prior and cold domains, so ordering by `V₀` cannot starve them (§IV.2.7.1). The acceptance adds: in the 10⁴-candidate fixture, exploration dispatches are ≥ 10% of discovery dispatches.
- **REQ-X2-12 (MUST)** `stage: S0` `robots` is a named CT-087 class with a floor equal to its due work, and T_max misses carry a `miss_reason`. *Acceptance:* a cold-start drill stays within the 2% per-cell robots cap; an uncounted miss raises an alarm. *(source: `59_X2`, was X2AS-12)*
- **REQ-X2-13 (MUST)** `stage: S0` Every CT-018 part passes one gate, and `DocUtilityAggregate` is CT-088's hourly projection. *Acceptance:* a below-k, ZDR and read-region fixture contributes nothing per document. *(source: `59_X2`, was X2AS-13)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the acceptance fixture is folded as amended.

**Non-functional.**

- **REQ-C2-06 (MUST)** `stage: S8 (simulation at S0)` — *the estimator is configured off at v0 (REQ-C2-20; `61_X4` §5.5 C2 row).* Change rates are estimated by the censored-Poisson MLE (or the clipped moment estimator) over decayed log-interval buckets, with smoothing and a host × pattern × tier prior. *Acceptance:* on simulated Poisson pages with known Δ, the median relative error is ≤ 20% after 10 observations. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.2; §IV.2.9 (C2-FD-9); §IV.2.11 (Δ̂ distribution per tier, forecast error).
- **REQ-C2-07 (MUST)** `stage: S8 (simulation at S0)` — *probes belong to the estimator, configured off at v0 (`61_X4` §5.5 C2 row).* Saturated URLs receive identifiability probes, and all intervals carry jitter. Probes are ≤ 2% of refresh. *Acceptance:* the C2-F9 drill narrows the Δ̂ confidence interval for the saturated cohort within 30 days. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.2; §IV.2.9 (C2-FD-9); §IV.2.11 (saturated share).
- **REQ-C2-12 (SHOULD)** `stage: S0` Change-indicating signals shorten effective age by β per (host, source), learned from fetch outcomes, with pessimistic class priors until n ≥ 20. *Acceptance:* the C2-F5 lastmod-flood drill returns the host to its periodic cadence within 24 h with no manual block. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.3; §IV.2.9 (C2-FD-5); §IV.2.11 (signal precision per source class).
- **REQ-C2-13 (SHOULD)** `stage: S8 (simulation at S0)` — *LR1 and the fresh headroom are configured off at v0 (`61_X4` §5.5 C2 row).* The fresh class has 5% work-conserving reserved headroom. Each fetch charges the URL's own account. Lane LR1 (`t_signal` → `t_fetch`) targets p50 ≤ 2 min and p99 ≤ 15 min for signals with learned precision ≥ 0.5. *Acceptance:* canary feeds measured end to end; LR1 + L1i reported. *(source: `16_C2`; ADR-006)*
  - *Trace:* → §IV.2.7.3; §IV.2.9 (C2-FD-1); §IV.2.11 (LR1 SLI).
- **REQ-C2-14 (SHOULD)** `stage: S8 (simulation at S0)` — *the demand feed is configured off at v0 (`61_X4` §5.5 C2 row).* µ̂ is a shrunk posterior over CT-C2-05 [CT-088], capped at 16× its prior, with recency-share sensitivity. A feed outage holds µ̂ static and then decays it to the prior. *Acceptance:* the C2-F6 and C2-F7 drills. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.4; §IV.2.9 (C2-FD-6, C2-FD-7); §IV.2.11 (`µ_as_of` lag, stale-miss rate).
- **REQ-C2-15 (SHOULD)** `stage: S0` Per-host multipliers keep each host's planned rate within C3's capacity, and overdue work drains in descending value. *Acceptance:* a capacity-collapse test shows planned rate ≤ capacity within one controller period. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.1; §IV.2.9 (C2-FD-2); §IV.2.11 (Λ per class, planned rate vs capacity).
- **REQ-C2-16 (SHOULD)** `stage: S0` The budget controller adjusts Λ in bounded steps (≤ 5%/h) with hysteresis, and fails static on loss. *Acceptance:* the C2-F3 drill shows no sustained oscillation. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.1; §IV.2.9 (C2-FD-3); §IV.2.11 (Λ variance, forecast error).
- **REQ-C2-17 (SHOULD)** `stage: S0` K2 exports the Δ̂ distribution per tier, the saturated share, Λ per class, the forecast error, the age-at-serve histograms, LR1, signal precision per source class, and the stale-miss rate. *Acceptance:* the metric-catalogue lint finds each, with population and clock. *(source: `16_C2`)*
  - *Trace:* → §IV.2.11 (the catalogue itself); §IV.2.9 (every drill's detect column).
- **REQ-C2-18 (SHOULD)** `stage: S0` Staleness-at-serve is measured daily by ≈ 10⁵ impression-weighted audit fetches over stratified slices, and a schedule change ships only if no slice regresses by more than 1 pp. *Acceptance:* the K1 gate blocks a seeded regressing plan. *(source: `16_C2`)*
  - *Trace:* → §IV.2.7.1; §IV.2.9 (C2-FD-8); §IV.2.11 (staleness-at-serve per slice).

### §IV.2.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Fetch attempts | 114,997/s mean; 149,496/s peak | network attempts incl. retries and hops | derived | the class plan's total and INV-28's cap | `H:attempts_per_s`, `H:attempts_per_s_peak` · design point |
| Daily full refresh, for contrast | 1.50×10⁶/s | attempts | derived | refresh is an allocation problem: a threshold scheduler with envelopes | `H:daily_full_refresh_attempts_per_s` · design point |
| One sweep of the served set | 13.1 days | at the success rate | derived | uniform refresh is dominated | `H:sweep_days` · design point |
| Refresh fetches | 5.14×10⁹/day | successful refreshes of served docs | derived | the refresh tier floors | `H:refresh_per_day` · design point |
| Robots fetches | 578.7/s (0.5% of attempts) | robots fetches, not page attempts | derived | `robots` is a named discovery sub-class at 2% (ADR-006 D2) | `H:robots_fetch_per_s`, `H:robots_share_of_attempts` · design point |
| Freshness of one fetch per change period | 63% | time-averaged, one page | literature (E4) | intervals follow the threshold optimum, not ∝ 1/Δ | `16_C2` N1 |
| Hygiene ceiling cost | 7.5×10⁸/day = 37.5% of T2's envelope | T2 re-observations at 120 d | derived | per-tier ceilings 3/21/120 d, not one ceiling | `16_C2` N8 · design point |
| Fresh headroom | 5% of attempts | reserved, work-conserving | PROPOSED | LR1 p50 ≤ 2 min is reachable | `16_C2` N6 · design point |
| Schedule and estimator state | 48 B per doc → 4.8 TB per copy | served docs | derived | lives inside the feature row | `16_C2` N5 · design point |
| Staleness audit | ≈ 10⁵ fetches/day | impression-weighted audit fetches | PROPOSED | ±1 pp per slice for the ship gate | `16_C2` N13 · design point |
| Reference build | 2.07×10⁵/day | refresh fetches | hypothetical | multiplicative adaptation at v0 (REQ-C2-20) | `H:refresh_per_day` · v0 |

### §IV.2.4 Interfaces / API

**Core entities.**
- Schedule fields on the registry row: `next_due` (clock `t_due`), `priority`, `refresh_class`, `crawl_class`, `sched_reason`, `sched_gen`, `owner_epoch`.
- Change model (≈ 32 B): decayed interval buckets of changed/unchanged samples per `change_def_version`.
- Value model (≈ 12 B): `µ_prior`, `µ̂`, freshness sensitivity, `µ_as_of`.
- Class ledger: floor, ceiling, borrow order, Λ_class and consumption per class.
- `RecrawlRequest`: a targeted fetch with reason, deadline and idempotency key.

**Contracts produced:** CT-084 (schedule fields; single writer; `sched_gen` and `owner_epoch` fencing), CT-085 (the change and value model, read by D3, K1, K2 and the F-stream), CT-087 (budget plan and class ledger, with `robots` as a named class, ADR-006 D2), CT-089 (`crawl_class`, `sched_reason`, `lane_hint` on dispatch items and observation metadata) and the `miss_reason` enum carried in CT-084 (ADR-006 D3).

**Contracts consumed:** CT-086 `RecrawlRequest` (reasons `owner_removal_check` with a 1 h deadline, `ke_staleness`, `audit`, `probe`, `revalidate`, `push_verified`, and `suppression_lift` from ADR-050), CT-088 `ServedDocAggregate` with `DocUtilityAggregate` as its hourly projection (ADR-006 D5), CT-107 live-fetch signals, CT-332 `HostPolicy` (C2 plans against `crawler_rate_max` and fences on `policy_epoch`, ADR-003 D4), CT-100 render share per template, CT-074 outcomes, and the materiality verdict on D1's projection (§V.1).

### §IV.2.5 Data model

- **Schedule fields** live in the C1 registry row and hot-set entry (§IV.1.5). Writes are conditional on `sched_gen` and `owner_epoch` (ADR-007 D5).
- **Change-model record** (feature store): 8 interval buckets spaced ×4 (≈ 15 min to 170 d) with exponentially decayed counts (half-life 90 days, PROPOSED), `last_change_t_fetch`, `change_def_version`, `saturated`.
- **Value record** (feature store): prior, posterior, freshness sensitivity, `µ_as_of`.
- **Host schedule record** (inside C1's host record): `λ_host`, demanded rate and capacity from C3, per-source signal statistics `(λ, ν, n)`, render share, overdue backlog, a bounded `T_max` override.
- **Class ledger** (control plane): per class, minute-level consumption and backlog; the plan is a versioned, forward-only artefact (CT-087).
- **Durability:** schedule and model records are durable rows written under the vbucket owner's epoch. Per-host threshold state in memory is a cache (REQ-C1-08).
- **Partitioning:** co-located with the C1 vbucket owner (`16_C2` D11).

### §IV.2.6 High-level design

**Write path (rescheduling on every outcome).**
1. An outcome arrives (CT-074) in `g` order. C2 updates the change model only when the sample's `change_def_version` matches; a 304 or an identical digest is "unchanged".
2. C2 computes the crawl value V(τ) = (µ̂/Δ̂)·R₁(Δ̂τ) and the interval ι(Λ_eff) at which V crosses the effective price Λ_eff = Λ_class + λ_host + Λ_render·r.
3. `next_due = t_last + ι`, clamped by the tier's `T_max`, with jitter. Saturated URLs get a probe at a quarter of the interval.
4. Signals (feeds, news sitemaps, WebSub, push, trusted `Last-Modified`) advance effective age by a learned β and can make a URL due at once inside the fresh headroom.
5. The dispatcher hands due work to C4 per host in descending value, inside C3's readiness, and records `crawl_class`, `sched_reason` and V/Λ at dispatch.
6. A slow budget controller moves each Λ_class in bounded steps so that consumption tracks the class plan's floors and ceilings.

**Read path.** K2 answers "why was X fetched at t?" from the observation-row metadata (REQ-C2-11).

**On-demand path.** A `RecrawlRequest` is coalesced with any earlier due time and charged to `recrawl_request` or `hygiene`.

```
 outcome (CT-074, g order) ─▶ change model (Δ̂, decayed buckets) ─┐
 demand (CT-088, k-gated) ──▶ value model (µ̂ ≤ 16× prior) ──────┼─▶ V(τ) vs Λ_eff ─▶ next_due = t_last + ι (≤ T_max, jitter)
 signals (feeds, WebSub…) ──▶ effective age + β ──────────────────┘          │
 HostPolicy (CT-332) ─▶ λ_host ;  render share (CT-100) ─▶ Λ_render          ▼
 budget controller (≤ 5%/h) ─▶ Λ_class per class (CT-087 floors/ceilings) ─▶ dispatcher ─▶ C4 (crawl_class, sched_reason, V/Λ)
```

```mermaid
flowchart TD
  O[Outcome CT-074 in g order] --> CM[Change model: censored-Poisson estimate]
  D[Demand CT-088 k-gated] --> VM[Value model: shrunk posterior, 16x cap]
  S[Signals: feeds, news sitemaps, WebSub, push] --> EA[Effective age plus beta]
  CM --> V[Crawl value vs effective price]
  VM --> V
  EA --> V
  HP[HostPolicy CT-332] --> L[lambda_host]
  R[Render share CT-100] --> LR[Lambda_render]
  BC[Budget controller, bounded steps] --> LC[Lambda_class per CT-087]
  L --> V
  LR --> V
  LC --> V
  V --> N[next_due, clamped by T_max, jittered]
  N --> DP[Dispatcher per host, descending value]
  DP --> C4[C4 cell]
```

### §IV.2.7 Deep dives

#### §IV.2.7.1 A threshold policy with envelopes, floors and a worst-slice gate

*Discharges* REQ-C2-15, REQ-C2-16 and REQ-C2-18. *Invariants:* INV-28 (budget conservation over C2-dispatched logical requests, ADR-004 D2), INV-6, INV-12. A fetch buys freshness only until the next change, so the binary-freshness optimum is a threshold: crawl when V(τ) ≥ Λ. C2 encodes it as due times, not a global re-solve. One multiplier per scarce resource prices it: Λ_class per crawl class, λ_host per host (computed locally from C3's capacity) and Λ_render per render share. The class plan (CT-087) holds floors and ceilings: refresh T0/T1/T2 21%/12%/21% floors, discovery 26% (with ADR-006 D2's split: hubs, feeds and sitemaps 5%, robots 2%, verified push 5%, re-tests 10%, exploration 10%, ranked new 68%), fresh headroom 5% reserved, hygiene with probe, audit and recrawl 4%, and an 11% floating pool. The fresh class (its reserved headroom) borrows from discovery, then from T2, never from T0 or hygiene. The controller steps Λ by ≤ 5%/h with hysteresis and fails static. A plan or parameter change ships only if no staleness-at-serve slice regresses by more than 1 pp. **Chose** a threshold with envelopes; **switch when** K1's harmonic-staleness challenger beats it on every slice (`16_C2` OQ 3).

**The interval in closed form** (`16_C2` D2, N3). R₁(x) = 1 − e^{−x}(1 + x). The crawl value V(τ) = (µ̂/Δ̂)·R₁(Δ̂τ) rises from 0 towards µ̂/Δ̂, so it crosses Λ_eff at ι = R₁⁻¹(Λ_eff·Δ̂/µ̂)/Δ̂, which a tabulated inverse returns in one lookup. If µ̂/Δ̂ ≤ Λ_eff, the value never reaches the price: ι = ∞, and only the tier's `T_max` (REQ-C2-03) brings the URL back. With Λ set so that a page changing once a day is crawled daily (N3), the intervals are: once a year → 14.1 d (freshness 0.98); once a month → 4.2 d (0.93); once a week → 2.1 d (0.86); once a day → 1.0 d (0.63); **four times a day or faster → never**. Intervals are therefore not monotone in Δ. Starving the fastest changers is what the optimum is designed to do, which is why the floors, `T_max` and live fetch (§IV.6) are ours, not the optimum's.

**Where the floors come from** (`16_C2` D6). Each floor is 80% of its B2 envelope, taken as a share of `attempts_per_day` (9.94×10⁹) at `attempts_per_success` = 1.30. T0: `refresh_t0` 2.00×10⁹ × 1.30 ÷ 9.94×10⁹ = 26.2%, so the floor is 21%. T1: `refresh_t1` 1.14×10⁹ gives 14.9%, so 12%. T2: `refresh_t2` 2.00×10⁹ gives 26.2%, so 21%. Discovery: `discovery_fetch_per_day` 2.50×10⁹ gives 32.7%, so 26%. Fresh headroom (5%) and hygiene (4%) are configured shares (`16_C2` D7, D9), and the floating pool is the remainder: 100 − 21 − 12 − 21 − 26 − 5 − 4 = 11%. Each refresh ceiling is its floor + 50%; the discovery ceiling is 40%, fresh 10% and hygiene 8%. Worksheet v3 leaves every share unchanged.

**Exploration is reserved** (ADR-006 D1; `15_C1` D9). Inside discovery, the 10% exploration share stays reserved for low-prior and cold domains, and ranked-new never borrows it. Ranked-new orders never-fetched URLs by `V₀`, with ADR-006 D1's deterministic tie-breaks. Without the reservation, a new domain with a low prior would never be fetched, so its yield could never raise its prior. K2 reports the exploration share consumed per day (§IV.2.11).

#### §IV.2.7.2 Change rates from censored samples, with probes

*Discharges* REQ-C2-06 and REQ-C2-07. *Invariants:* INV-2, INV-24 (one materiality gate shared with re-embedding). A fetch only says "changed since last time or not", so rates come from a censored-Poisson estimate over decayed interval buckets, smoothed and pooled with a host × pattern × tier prior. If every interval is long, every sample says "changed" and the rate is unidentifiable, which is exactly the cohort the optimum is about to stop crawling. Saturated URLs therefore get a probe at a/4, and every interval carries jitter, for ≤ 2% of refresh. "Changed" means D1's projection hash plus the materiality gate within one `change_def_version`, so an extractor release cannot fake a change wave. **Chose** the estimator with pooled priors; **switch when** a pattern's µ/Δ is constant enough to drop per-URL rates (the 10× evolution step).

#### §IV.2.7.3 Signals move age, not the queue

*Discharges* REQ-C2-12 and REQ-C2-13. *Invariants:* INV-5 (the signal source is recorded), INV-7 (`t_signal` and LR1 are registered, ADR-059 items 1–2). A signal of precision p shifts P(fresh) by a factor equivalent to β extra seconds of age. A perfect signal makes the URL due now; a useless one moves nothing. β is learned per (host, source) from our own outcomes, with pessimistic class priors until n ≥ 20 (sitemaps start at precision 0.2). The fresh class has 5% reserved, work-conserving headroom, and each fetch charges its URL's own account. LR1 (`t_signal` → `t_fetch`) targets p50 ≤ 2 min, p99 ≤ 15 min for signals with learned precision ≥ 0.5. **Chose** learned effective age; **switch when** a source class's learned precision stays above 0.9 for a quarter, then it may enter the fast path directly.

#### §IV.2.7.4 Demand is a gated aggregate, and live fetch is not free refresh

*Discharges* REQ-C2-14 (and the functional REQ-C2-10, REQ-X2-13). *Invariants:* INV-30, INV-10. Demand is what was served, not what was asked: `ServedDocAggregate` (CT-088), behind one gate (k = 3 distinct teams, ZDR traffic and read-region executions excluded, no query text, no tenant id), with `DocUtilityAggregate` as its hourly projection (ADR-006 D5). µ̂ is shrunk to the prior and capped at 16× it; a feed outage holds µ̂, then decays it to the prior after 14 days. Live fetches per URL are bounded near one per `N` hours only for URLs whose live result is admitted to the head (ADR-002 D4). For refused-head URLs every miss is a live fetch, so C2 never assumes live traffic refreshes the head. **Chose** served-impression demand with one gate; **switch when** K1 shows the demand weight regresses a gated slice, then lower the cap.

### §IV.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Binary-freshness threshold + floors | chosen: value-weighted freshness under one budget | a challenger wins every slice | ADR-006 |
| Uniform period per tier | rejected at scale: dominated; kept as envelopes | v0 and tiny corpora | — |
| Interval ∝ 1/Δ | rejected: never optimal for freshness | never | — |
| Bounded multiplicative adaptation | v0 policy behind the same contracts (REQ-C2-20) | the estimator ships (S8) | — |
| A single global currency for new and known URLs | rejected: starves discovery and hygiene | never | ADR-006 D1 |
| Signals as truth | rejected: sitemap precision < 0.2 | a source proves precision ≈ 1 | — |
| No hygiene ceiling | rejected: gone and noindex pages served indefinitely | never | ADR-050 |
| Two demand feeds (CT-088 and a separate aggregate) | rejected: two gates and two privacy reviews | never | ADR-006 D5 |
| Robots inside the polls share | rejected: polls already fill it | never | ADR-006 D2 |

### §IV.2.9 Failure modes & drills

| Fault | Detection (§IV.2.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| News surge: ×10 signals for 6 h on 10³ hosts | fresh backlog; LR1 p99 breach | headroom → borrow discovery → borrow T2; host capacity holds | INV-28, INV-6 | C2-FD-1 |
| Fleet loss: C4 capacity −50% for 2 h | Λ_class rise; class backlog | floors hold for T0 and hygiene; T2 lengthens at reschedule | INV-28 | C2-FD-2 |
| Controller oscillation | Λ variance; forecast error | clamp steps, hysteresis, freeze, roll back the plan version | INV-12 | C2-FD-3 |
| Fake-change site | change share ≫ embedding drift for the host | raise the template's materiality gate; decay counts | INV-24, INV-2 | C2-FD-4 |
| `lastmod` flood | per-host signal precision drop | ν rises, β → 0 | INV-5 | C2-FD-5 |
| Demand inflation by 2 tenants | k-gate holds; cap reached | nothing below k reaches C2 | INV-30 | C2-FD-6 |
| Demand-feed outage for 3 days | `µ_as_of` lag | fail static; decay to prior after 14 d | INV-30 | C2-FD-7 |
| `T_max` clamping lost | age-at-serve tail > T_max per tier; uncounted `miss_reason` alarm | hotfix; hygiene catch-up inside its 8% ceiling | INV-29 | C2-FD-8 |
| Saturated estimator cohort | saturated share per tier | probes at a/4 | INV-2 | C2-FD-9 |
| Zombie owner resumes | epoch rejects | no-op; the new owner reschedules | INV-12, INV-16 | C2-FD-10 |
| Extractor release bumps the projection version | samples-skipped counter | no fake change wave | INV-2 | C2-FD-11 |
| Cold start: every robots snapshot expired | robots class backlog | borrow from the floating pool up to ≈ 3,472/s, never from T0 or hygiene; per-cell cap 2% | INV-166, INV-28 | REQ-X2-12's cold-start drill (§IV.3.9, C3-FD-10) |

### §IV.2.10 Evolution

- **v0** (≈ 2×10⁵ refresh fetches/day): tier periods as intervals with bounded multiplicative adaptation; conditional GET and validation observations; `crawl_class` tags; a one-row class plan; no demand feed and no signals. The contracts are the design-point ones.
- **Design point:** the estimator, threshold encoding and controller; per-host multipliers and render pricing; demand; fresh headroom and LR1; probes; recrawl producers (K3, KE, D3); the staleness audit.
- **100×:** per-URL estimator state moves to cold columns for T2 with pattern-level estimates for the tail; crawl-value recomputation is tiered; the controller shards by hash range.
- **Deliberately not built:** a learned (trained) revisit model (HD-9; probes keep the explore-and-commit idea); a per-request global re-solve. **Does not change:** the objective's form, the due-time encoding, aggregate-only demand, floors and fencing.

### §IV.2.11 Observability & evaluation

- **Metrics** (REQ-C2-17): Δ̂ distribution per tier; saturated share; Λ per class; forecast error; age-at-serve histograms; signal precision per source class; stale-miss rate; samples skipped by version; the `miss_reason` counts and the uncounted-miss alarm (INV-29).
- **SLIs:** LR1 (p50 ≤ 2 min, p99 ≤ 15 min, PROPOSED) has a K2 SLI (§III.5; ADR-059 item 5). Staleness-at-serve per slice is a daily measurement (≈ 10⁵ audit fetches).
- **Staleness-at-serve (SAS) defined** (`16_C2` D10, N13). Each day, ≈ 10⁵ audit fetches are drawn impression-weighted from CT-088. They are stratified into ≈ 16 slices: tier × freshness sensitivity × region × render. Each audit re-fetches at once and asks whether the source changed since the **indexed** observation, by the REQ-C2-05 test (D1's projection hash plus the materiality gate, within one `change_def_version`). SAS is the impression-weighted share that changed. *Power:* n = 1.96²·p(1 − p)/0.01² at p = 0.2 gives ≈ 6,150 audits per slice for a ±1 pp half-width, and 16 slices × 6,150 ≈ 10⁵. A difference between two such estimates widens the half-width by √2 (≈ 1.4 pp). The worst-slice gate's comparison window must therefore pool ≥ 2 days per side to resolve a 1 pp regression at 95% (derived). *Failed audits* (blocked or rate-limited) are excluded from both numerator and denominator and reported as a count. Audit error-rate parity with background fetches is an alarm, because the audit identity can bias the measure (D10 failure mode). The audit class is charged to `hygiene`.
- **Exploration share consumed per day** (ADR-006 D1): exploration dispatches as a share of discovery dispatches, alarmed below 10% while low-prior or cold-domain work is due.
- **K1 gate:** schedule constants, Λ steps, β priors and the class plan are class P diffs (ADR-060's C-policy; ADR-065 item 4). The worst-slice rule of REQ-C2-18 is their acceptance evidence. Freshness itself is a census plus lanes, not a paired replay (ADR-065 item 2).

### §IV.2.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-C2-01 | S0 | C2-FD-10 → 0 accepted stale writes | deterministic | L3 |
| REQ-C2-02 | S0 | 10⁶-URL simulator → ≥ 97% of the continuous optimum's freshness | deterministic | L3 |
| REQ-C2-03 | S0 | 30-day soak → no age-at-serve tail beyond T_max outside counted reasons | agentic | L7 |
| REQ-C2-04 | S0 | C2-FD-1 and C2-FD-2 → T0 and hygiene stay at or above floors | deterministic | L3 |
| REQ-C2-05 | S0 | C2-FD-11 → no change wave; C2-FD-4 → contained | deterministic | L3 |
| REQ-C2-06 | S8 (sim S0) | simulated Poisson pages → median relative error ≤ 20% after 10 samples | deterministic | L1 |
| REQ-C2-07 | S8 (sim S0) | C2-FD-9 → Δ̂ interval narrows within 30 days | deterministic | L3 |
| REQ-C2-08 | S0 | `maxAgeHours` request after a 304 → served from cache with the new `observedAt` | deterministic | L4 |
| REQ-C2-09 | S0 | schedule scan → no due entry with a fetch-barring basis | deterministic | L4 |
| REQ-C2-10 | S0 | producer test → one- and two-tenant documents dropped; ZDR canary contributes nothing | deterministic | L2 |
| REQ-C2-11 | S0 | sampled observations → "why fetched at t?" answered | deterministic | L4 |
| REQ-C2-12 | S0 | C2-FD-5 → periodic cadence within 24 h, no manual block | deterministic | L3 |
| REQ-C2-13 | S8 (sim S0) | canary feeds → LR1 + L1i reported end to end | agentic | L5, L7 |
| REQ-C2-14 | S8 (sim S0) | C2-FD-6, C2-FD-7 → cap holds; fail static, then decay | deterministic | L3 |
| REQ-C2-15 | S0 | capacity-collapse test → planned rate ≤ capacity within one period | deterministic | L3 |
| REQ-C2-16 | S0 | C2-FD-3 → no sustained oscillation | deterministic | L3 |
| REQ-C2-17 | S0 | metric-catalogue lint → each with population and clock | deterministic | L0 |
| REQ-C2-18 | S0 | seeded regressing plan → K1 gate blocks it | agentic | L6 |
| REQ-C2-19 | S0 | duplicate requests → one fetch; owner-removal check fetched within 1 h | deterministic | L4 |
| REQ-C2-20 | S0 | v0 contract tests → pass against design-point schemas | deterministic | L2 |
| REQ-X2-11 | S0 | X1a's 10⁴-candidate fixture → deterministic order; canary news-sitemap URLs → LD2 p50 ≤ 2 min | deterministic + agentic | L1, L5 |
| REQ-X2-12 | S0 | cold-start drill → within the 2% per-cell robots cap; uncounted miss → alarm | deterministic | L3 |
| REQ-X2-13 | S0 | below-k, ZDR and read-region fixture → contributes nothing per document | deterministic | L2 |

**Part XIII walks exercising §IV.2:** REQ-X1a-01 (first-fetch value and order), REQ-X1d-04 (the lift recrawl), REQ-X1-01 and REQ-X1-08 (stamps; the LR1 and LD2 SLIs), in §XIII.1, §XIII.4 and §XIII.6.

**Hardening hook** (`61_X4` §5.5 C2 row; §XV.3): *day-one hook* `crawl_class`, `lane_hint`, the budget ledger and `miss_reason` · *configured off at v0* the estimator, the demand feed, LR1 · *simulation proof* budget conservation with floors across classes (INV-28) · *cashed in* S8, S9.

### §IV.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-060, talk 2026-11-05): a per-page Simhash from the previous crawl gates re-embedding, and a feature store holds domain and URL scores.
> - **DISCLOSED** (CL-012; S-003, talk, 2026-11-05): about three minutes crawl-to-retrievable at p50, a different clock from refresh frequency.
> - **UNKNOWN** (`16_C2` F1, 2026-11-29): revisit policy, change-rate model, budget split and signal use.

## §IV.3 Politeness and crawler identity

### §IV.3.1 Problem & product contract

- **In scope:** robots fetch, parse, cache and verdicts per authority and identity mode; per-host capacity (one shared bucket plus an outstanding cap across identities); adaptation to server signals; crawl-delay; group budgets for shared hosting and operators; the render-view budget; the four identities' semantics; site-owner controls (robots, `do_not_fetch`, AI-usage preferences, challenges, 402); robots sitemap hints.
- **Out of scope:** enforcement at egress (§IV.4), scheduling by value (§IV.2), removal bases and the legal posture (§III.10, §XII.3), key custody (§XII.3).
- **Assumptions:** HD-11 — two actors (background crawler, user fetch) with different robots semantics and one shared load account; Q-39(a) — the crawler's effective verdict is never more permissive than `*`; `major_engine_tokens` is a K3-owned signed artefact (CT-336).
- **The hard part:** a host sees the sum of every identity, class, render and subresource we send, so one budget has to bound all of them with no network call on the decision path at ≈ 1.5×10⁵ attempts a second at peak (≈ 1.1×10⁵ mean).

C3 serves the crawler and user-fetch identity pages and the "robots controls crawling, not indexing" behaviour that Part I's surfaces inherit (§I.6.2; §I.7 for the registered precedence deviation).

### §IV.3.2 Requirements

**Functional.**

- **REQ-C3-01 (MUST)** `stage: S0` Robots is fetched once per authority `(scheme, host, port)` by the owner cell under the crawler identity, cached ≤ 24 h (`clamp(max-age, 1 h, 24 h)`), refreshed ahead at 80% of TTL for hosts with due work, and committed as an observation. *Acceptance:* a fixture with `max-age` 2 h refreshes at ≈ 1 h 36 min; the robots observation exists with `t_robots`. *(source: `17_C3`)*
- **REQ-C3-04 (MUST)** `stage: S0` Group selection follows D3's [§IV.3.7] table, evaluated as an ordered chain, one token at a time. *Acceptance:* test 1, "own `Disallow: /` + `Googlebot Allow: /` → crawler DISALLOW"; test 2, "only `*` Disallow → user named ALLOW, user subpage DISALLOW"; test 3, "user-token Disallow → user named DISALLOW". *(source: `17_C3`; ADR-003)*
  - *Amended by ADR-003 D1 (Q-39(a)):* for the crawler, an own-token group governs alone; otherwise the verdict is the `*` verdict AND the first `major_engine_tokens` group the file names when that group is stricter for the path, so it is never more permissive than `*` (INV-187).
- **REQ-C3-07 (MUST)** `stage: S0` One token bucket (`cap_rate`, `burst`) and one outstanding-request cap per host are shared across all identities and non-render classes. Background never takes the `user_reserve_tokens`. The user never exceeds `user_rate_max` ≤ 0.5 × `cap_rate`. *Acceptance:* a mixed-load trace replay shows total ≤ `cap_rate × t + burst` and a user wait ≤ 1 token interval at steady state. *(source: `17_C3`; ADR-004, ADR-005)*
  - *Amended by ADR-005 D3:* `user_rate_max = min(0.5 × cap_rate, 1 / crawl_delay_user)`, floored at 0.1/s where `cap_rate` allows, with `user_reserve_tokens` = 1.
- **REQ-C3-02 (MUST)** `stage: S0` The robots state machine is §4's [§IV.3.5]: 4xx except 429 → ALLOW all; 5xx, 429 or network → 12 h hold, then the last good copy ≤ 30 days old; HTML-200 with no rules → suspect. *Acceptance:* fixtures for 404, 403, 429, 503 and an HTML login page, plus a 31-day unreachable simulation. *(source: `17_C3`)*
- **REQ-C3-03 (MUST)** `stage: S0` The parser follows RFC 9309 (merge per token, most-octets match, allow on ties, `$`/`*`, percent-encoding, ≥ 500 KiB, other records never terminate groups) and accepts `crawl-delay`, `Sitemap`, `Content-Usage` and `Content-Signal`. *Acceptance:* the RFC's §2.2 and §5 examples, plus a differential corpus against a reference implementation. *(source: `17_C3`)*
- **REQ-C3-06 (MUST)** `stage: S0` A Disallow stops background fetching within 24 h + one dispatch cycle and never de-indexes. Blocked URLs yield `robots_disallowed` with no network attempt (G1 B12). *Acceptance:* a robots flip fixture plus a served-set diff showing no removal. *(source: `17_C3`)*
- **REQ-C3-10 (MUST)** `stage: S0` 403 bursts, challenges and 402 move a host to `blocked` (1 probe per hour) and never change identity, address, UA or fingerprint. *Acceptance:* FD-5; a config lint shows no rotation path. *(source: `17_C3`; ADR-003)*
- **REQ-C3-11 (SHOULD)** `stage: S0` Crawl-delay from the selected group sets that identity's minimum interval (concurrency 1), clamped to [0.1 s, 86,400 s]. *Acceptance:* a `Crawl-delay: 10` fixture shows ≥ 10 s spacing for the crawler, while user named is unaffected. *(source: `17_C3`; ADR-003)*
  - *Amended by ADR-003 D3:* crawl-delay is a share limit inside the host's shared bucket (`cap_rate` unchanged), `limit_reasons = crawl_delay` is exported, and the T_max misses it causes are counted.
- **REQ-C3-13 (MUST)** `stage: S0` Renders are admitted per host by `render_view_rate` with ≤ 6 outstanding first-party requests per render. Every subresource is counted in host accounting. Third-party subresources draw on their host's leased subresource budget, and zonal cache hits are free. *Acceptance:* a fixture render with 40 first-party requests completes within the settle cap at default rates and appears in the attempt log. *(source: `17_C3`; ADR-004)*
- **REQ-C3-14 (MUST)** `stage: S0` Every observation from an admitted fetch records `robots_obs_id`, `policy_version` and `policy_epoch` (INV-C3-c [INV-167]). *Acceptance:* the audit query returns the governing robots bytes for a sampled observation. *(source: `17_C3`; ADR-003)*
  - *Amended by ADR-003 D6:* the observation also records `robots_state`, the robots mode and `url_provenance`; `robots_obs_id` is null only when `robots_state = unknown`, which only `named` mode admits.
- **REQ-C3-16 (MUST)** `stage: S0` Four identities are defined as in D10 [§IV.3.4], each with a distinct Signature-Agent URL and key directory. Directories are served with `max-age` 300 s and self-signed responses valid 24 h. Request signatures expire ≤ 300 s. *Acceptance:* a verifier test per identity; FD-8 shows rejection ≤ 10 min after key removal. *(source: `17_C3`)*
- **REQ-C3-17 (MUST)** `stage: S0` Each identity has a published page stating its token, user agent, purpose, robots chain, verification and the control matrix of D11 [§IV.3.4]. No identity claims AI-training use. *Acceptance:* a K3 review of the pages; a lint that the token appears in the UA. *(source: `17_C3`; ADR-003)*
- **REQ-C3-18 (MUST)** `stage: S0` `Content-Usage` (robots rule and HTTP header) and `Content-Signal` are parsed into a `UsagePreference` record on each observation, combined most-restrictive. *Acceptance:* fixtures with conflicting rules yield `n`; the header survives C4's allow-list. *(source: `17_C3`)*
- **REQ-C3-19 (SHOULD)** `stage: S0 (Answer clause at S2)` The default usage mapping of D11 [§IV.3.7] is applied at serving time as a versioned policy artefact. *Acceptance:* an `ai-use=n` fixture page appears in Search with highlights and is absent from Answer citations. *(source: `17_C3`)*
  - *Stage split (O4-decomposability-4):* the Search half of the acceptance runs at S0. The "absent from Answer citations" half runs at S2, when Answer exists.
- **REQ-C3-20 (MUST)** `stage: S0` `do_not_fetch` (host or URL) blocks readiness for every identity, before any verdict. *Acceptance:* an owner-request fixture shows zero attempts after RM1. *(source: `17_C3`)*
- **REQ-C3-21 (MUST)** `stage: S0` Robots `Sitemap:` records are emitted as CT-077 hints, never as observations. *Acceptance:* a fixture robots with two sitemaps yields two candidates with `source = robots_sitemap`. *(source: `17_C3`)*
- **REQ-C3-23 (MUST, v0)** `stage: S0` v0 implements REQ-C3-01…08, 10, 14 and 16 with a fixed r₀ = 1/s and 1 outstanding, and no AIMD increase. *Acceptance:* the X4 v0 stage runs those tests. *(source: `17_C3`)*
- **REQ-X2-05 (MUST)** `stage: S0` Robots precedence and modes follow ADR-003. *Acceptance:* the three D1 fixtures; `job_selected` and missing provenance map to `subpage`; UNKNOWN in `subpage` admits nothing. *(source: `59_X2`, was X2AS-05)*

**Non-functional.**

- **REQ-C3-05 (MUST)** `stage: S0` No background, subresource or subpage fetch is admitted without an ALLOW verdict valid at permit minting. Verdicts are evaluated at every redirect hop (INV-C3-b [INV-166]). *Acceptance:* a cold-cache drill shows zero page attempts before the robots outcome. *(source: `17_C3`; ADR-003)*
  - *Trace:* → §IV.3.7.1; §IV.3.9 (C3-FD-1, C3-FD-2); §IV.3.11 (pre-verdict page attempts = 0, `robots_unreachable` share).
- **REQ-C3-08 (MUST)** `stage: S0` The gateway applies an immediate reflex on 429/503 (pause until Retry-After, clamped to [1 s, 24 h], default 60 s; halve the host rate) regardless of identity. *Acceptance:* a fixture server returns 429 with Retry-After 30; the next request to the host is ≥ 30 s later from either identity. *(source: `17_C3`; ADR-003)*
  - *Trace:* → §IV.3.7.3; §IV.3.9 (C3-FD-6); §IV.3.11 (reflex events, clamp counter).
- **REQ-C3-09 (MUST)** `stage: S8 (simulation at S0)` — *v0 runs no AIMD increase (REQ-C3-23; `61_X4` §5.5 C3 row).* AIMD follows D6's [§IV.3.7] table. Increase happens only while the host is demand-bound. No signal path raises a rate (INV-C3-d [INV-168]). *Acceptance:* a simulated host with capacity 5/s and demand 10/s converges to [2.5, 5]/s and never exceeds 5/s for more than one window. A non-demand-bound host stays at its rate. *(source: `17_C3`; ADR-004)*
  - *Trace:* → §IV.3.7.3; §IV.3.9 (C3-FD-5, C3-FD-6); §IV.3.11 (rate and cuts per day per host).
- **REQ-C3-12 (MUST)** `stage: S8 (simulation at S0)` — *group leases exist only with N > 1 cells (`61_X4` §5.5 C3 row).* Shared-hosting (≥ 20 domains per non-CDN address in 7 days) and operator groups are budgeted through the group-budget lease service (≤ 10 s leases). The check uses the pinned address at connect time. CDN anycast is exempt from address budgets. *Acceptance:* FD-4 and FD-12. *(source: `17_C3`; ADR-003)*
  - *Trace:* → §IV.3.7.4; §IV.3.9 (C3-FD-4, C3-FD-12); §IV.3.11 (per-group rate, lease expiries).
- **REQ-C3-15 (MUST)** `stage: S0` HostPolicy is versioned by a monotone `policy_epoch` with `valid_until` 60 s. Gateways freeze on staleness and clamp to r₀ after 10 min. *Acceptance:* FD-7. *(source: `17_C3`)*
  - *Trace:* → §IV.3.7.3; §IV.3.9 (C3-FD-7); §IV.3.11 (`policy_epoch` progress, clamp events).
- **REQ-X10-05 (MUST)** `stage: S0` When ≥ 3 distinct hosts of one registrable domain receive a 429 or 503 in one CT-093 window, C3 halves `cap_rate` for every host of that domain active in the window. Each host pauses only on its own `Retry-After`. The signal never raises a rate. *Acceptance:* drill C3-FD-13 (a): a GC-0 zone rule counted over five subdomains halves all five within one window. *(source: `70_X10` D4; ADR-078 item 4)*
  - *Trace:* → §IV.3.7.3; §IV.3.9 (C3-FD-13 (a)); §IV.3.11 (`domain_429_signals`).
- **REQ-X10-06 (SHOULD)** `stage: S8 (simulation at S0)` K2 runs a CDN-scoped 429 detector over CT-093 windows keyed `(cdn_network, identity)`. On a trip (≥ 20 registrable domains, > 3× the 7-day baseline and ≥ 1%), C3 sets `raise_frozen` on that network's hosts for 1 h, renewable, and opens a K2 alarm and a K3 outreach item. It never cuts rates across a network and never changes identity, address or fingerprint. *Acceptance:* drill C3-FD-13 (b): raises are frozen, the alarm fires, there are no cuts beyond per-host reflexes, and identity is unchanged. (Reason for the tag: cross-cell aggregation needs ≥ 2 cells, S8.) *(source: `70_X10` D4; ADR-078 item 4)*
  - *Amended by O6-decomposability-9 (§0.1.4, two obligations; Q-45(a)'s form for REQ-X6-08):* retagged from `S8` to `S8 (simulation at S0)`. The detector's aggregation over ≥ 2 simulated cells is ticketed at S0, as REQ-X10-01's hook scenario is; the production drill stays at S8.
  - *Trace:* → §IV.3.7.4; §IV.3.9 (C3-FD-13 (b)); §IV.3.11 (`cdn_raise_freezes{network}`, freeze hours).
- **REQ-C3-22 (MUST)** `stage: S8 (simulation at S0)` — *cell failover exists only with N > 1 cells.* On cell failover, robots snapshots and HostPolicy are reloaded from durable copies. Robots re-fetches are capped at 2% of the cell's attempts. *Acceptance:* FD-10. *(source: `17_C3`; ADR-006)*
  - *Trace:* → §IV.3.7.4; §IV.3.9 (C3-FD-10); §IV.3.11 (robots re-fetch share per cell).
- **REQ-A6-04 (MUST)** `stage: S0` Origin budgets are enforced at the egress boundary per logical HTTP request, including redirects and subresources, with stale-epoch rejection. The design states its bound on overshoot during failover. *Acceptance:* the C4 spec names the enforcement point, the permit semantics and the bound P. A zombie-worker test sends no new request under an old epoch (A6-022, A6-023). *(source: `08_A6`)*
  - *Trace:* → §IV.3.7.2, §IV.4.7.1; §IV.3.9 (C3-FD-12), §IV.4.9 (C4-FD-1); §IV.3.11 (overshoot against outstanding leases and permits).
- **REQ-X2-07 (MUST)** `stage: S0` Per-host accounting applies both INV-165 budgets with coupled decreases. *Acceptance:* a 429 on a render request lowers both `cap_rate` and `render_view_rate`. *(source: `59_X2`, was X2AS-07)*
  - *Trace:* → §IV.3.7.2; §IV.3.9 (the coupled-decrease fixture); §IV.3.11 (combined per-host bound).
- **REQ-C3-24 (MUST)** `stage: S0` K2 exports per host: `limit_reasons`, rate, health state, robots state, cuts per day and the `robots_suspect`/`robots_unreachable` shares among the top 10⁴ hosts. *Acceptance:* a dashboard exists; X1 cites the measured AIMD behaviour. *(source: `17_C3`)*
  - *Trace:* → §IV.3.11 (the export itself); §IV.3.9 (every drill's detect column).

### §IV.3.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Concurrently active hosts | ≥ 114,997 | hosts, at r₀ = 1 fetch/s | derived | per-host state lives in the owning cell; zero-RPC decisions | `H:active_hosts_min`, `H:per_host_max_rate` · design point |
| Robots fetches | 578.7/s (0.5% of attempts) | robots fetches over ≈ 5×10⁷ authorities/day | derived (authorities hypothetical) | robots is a named class with a floor equal to its due work | `H:robots_fetch_per_s`; `17_C3` N1 · design point |
| Robots cold-start bound | ≈ 3,472/s (≈ 3.1%) | robots fetches | derived | failover re-fetch cap 2% per cell | `17_C3` N3 · design point |
| A large host's demand | 16.5/s | one host with 10⁷ weekly docs | derived | class ceilings `default` 4/s, `large` 20/s, `platform` 200/s | `17_C3` N9 |
| AIMD ramp 1 → 20 fetch/s | 190 min | one demand-bound host | derived on PROPOSED constants | additive +0.1/s per clean minute is fast enough | `17_C3` N10 |
| Concurrency for a rate | 31 at 20/s and p90 1.5 s | outstanding requests per host | derived (Little's law) | outstanding cap scales with the earned rate | `17_C3` N12 |
| Shared-hosting address | 5,000 domains → 5,000/s at default rates | one non-CDN address | derived | a 10/s group budget through leases | `17_C3` N15 |
| First-party requests per render | ≈ 24 → ≈ 24 s at 1/s | one render | hypothetical | renders are budgeted as page views, not per request | `17_C3` N11 |
| Combined per-host bound | ≈ 5.8 requests/s | a continuously rendered default host | derived | published in HostPolicy (ADR-004 D1) | ADR-004 D1 |
| Key kill window | ≤ ≈ 10 min | verifier cache 300 s + request signature 300 s | E2 + E4 | revocation is a cache, not a signature | `17_C3` N13 |
| Compiled robots cache | ≈ 50 GB fleet; ≈ 3.3 GB RAM per node | 1 KB per authority | hypothetical size | robots lives in cell RAM, persisted for cold start | `17_C3` N5 |
| Reference build | 3.87/s | attempts at r₀ = 1/s and 1 outstanding | derived | fixed r₀, no AIMD increase at v0 (REQ-C3-23) | `H:attempts_per_s` · v0 |

### §IV.3.4 Interfaces / API

**Core entities.**
- Robots snapshot per authority `(scheme, host, port)`: committed as an observation, compiled to the groups our chains can select.
- `Verdict(identity, mode, url)` with provenance `(robots_obs_id, policy_version, policy_epoch)`; modes `background`, `subresource`, `admission`, `named`, `subpage`.
- `HostPolicy`: robots state, `cap_rate`, `burst`, `cap_concurrency`, `user_reserve_tokens`, `crawler_rate_max`, `user_rate_max`, `render_view_rate`, health, groups, `policy_epoch`, `valid_until`.
- Group-budget lease of kind `ip`, `operator`, `subresource_host` or `user_region`, ≤ 10 s.
- `UsagePreference` per observation (`Content-Usage`, `Content-Signal`, most-restrictive).

**Contracts produced** (ratified by ADR-003 D4): CT-332 `HostPolicy` (the single per-host record for C2, C4, C5, C6 and K2), CT-333 `RobotsVerdict`, CT-334 group-budget lease, CT-335 host readiness, CT-336 policy artefacts (engine tokens, CDN networks, operators, ceilings, AIMD constants, the usage mapping), CT-337 `UsagePreference`, CT-338 identity policy (the semantic half of CT-094) and CT-339 robots sitemap hints.

**Identities** (D10). Four identities: crawler, crawler-images (reserved), user, user-images (reserved). Each has its own token, user agent, robots chain, Signature-Agent URL and key directory (directory `max-age` 300 s, self-signed directory response valid 24 h, request signatures ≤ 300 s, monthly rotation). Each identity page states its purpose and a control matrix (D11): robots groups per token, `do_not_fetch` by owner request, noindex for removal, `Content-Usage` and `Content-Signal` for AI use, and the stance on challenges and 402. No identity claims AI-training use. The page publishes the robots chain and its registered deviation.

**Contracts consumed:** CT-093 host and address feedback from the gateway, CT-071 deny records (`do_not_fetch` blocks readiness for every identity before any verdict), CT-092 status and parse flags for robots fetches (C3 owns the mapping), CT-098 `render_view_token` requests from C5, and CT-272/CT-221 `url_provenance` carried by the I4 tool envelope and H2's `ExecContext` into C6 (ADR-003 D2).

### §IV.3.5 Data model

- **Robots snapshot** (durable observation under profile `{actor: crawler, fetch_class: robots}`; compiled ≈ 1 KB): `authority_key`, `robots_obs_id`, `t_robots`, status class, state, per-token rule tries (longest match, `*`, `$`), crawl-delay, content-usage rules, the `*` group, sitemaps, content signals, parse warnings, truncation.
- **Robots state machine** (per authority):

| State | Entered on | Background crawler | User `named` | Exit |
|---|---|---|---|---|
| `unknown` | first sight; cache lost | not ready | proceeds (records `robots_state = unknown`) | fetch completes |
| `fresh` | 2xx with rules, or a text body with no rules | evaluate rules | evaluate the user-token group | TTL → refresh |
| `unavailable` | 4xx except 429; > 5 redirects | ALLOW all | ALLOW | TTL 24 h |
| `unreachable_hold` | 5xx, 429, timeout, DNS or connect failure | blocked for 12 h | proceeds; subpages blocked | success → `fresh`; 12 h → `stale_last_good` |
| `stale_last_good` | unreachable 12 h with a copy ≤ 30 days old | evaluate the last good copy | same | success; copy > 30 days → `unreachable_hold` |
| `suspect` | 2xx `text/html` with zero rule lines, or a challenge marker | last good copy ≤ 30 days, else ALLOW at r₀ with a flag | as `fresh` with no rules | next fetch |

- **Host policy** (≈ 256 B per host; mutable AIMD state persisted with C1's host row): rate, baseline latency (24 h min-filtered TTFB), window counters, backoff timers on the gateway's monotonic clock, probe schedule.
- **Group budgets** (group-budget service, sharded by `group_key`): kind, `cap_rate`, `cap_concurrency`, AIMD state, members seen, leases. At most ≈ 10⁵ hot groups.
- **Clocks** (INV-7): `t_robots` = the robots observation's `t_fetch`; `robots_expires_at = t_robots + clamp(max-age, 1 h, 24 h)`; `policy_epoch` is logical, not a time.
- **Outcome classes added to CT-092:** `robots_disallowed(token, rule_id)` and `robots_unreachable_hold` (no network attempt); `host_backoff(reason)` and `group_budget_wait` (non-attempts in the `policy_skipped` family, ADR-003 D5).

### §IV.3.6 High-level design

**Write path (admission of one page attempt).**
1. C1's workbench asks for readiness. `do_not_fetch` blocks every identity first.
2. The owner cell evaluates `Verdict(identity, mode, url)` from the compiled snapshot in RAM. An expired or UNKNOWN snapshot makes the host not ready for automation, and C2's `robots` class schedules the robots fetch.
3. HostPolicy gives the host's tokens: one bucket and one outstanding cap shared by every identity and non-render class, with one user reserve token background cannot take. Group leases cover shared-hosting addresses and operators.
4. The controller mints a permit carrying `(robots_obs_id, policy_version, policy_epoch)`. The gateway re-checks the verdict at every redirect hop and enforces HostPolicy per logical request (§IV.4).
5. The gateway applies the reflex on 429/503 and returns feedback (CT-093). C3 reconciles within one 10 s window: AIMD lowers on any signal from any identity, and raises only while the host is demand-bound.
6. The observation records the verdict provenance and the parsed usage preferences (CT-337).

**Read path.** Usage preferences are applied at serving time by a versioned mapping artefact: `search=n` becomes suppression basis `usage_pref`, and `ai-use=n` excludes the page from generative inputs while it stays a Search result (ADR-050 §3; §IX.5).

**On-demand path.** C6 asks for `named` or `subpage` verdicts and the user share. Read regions lease a per-host `user_region` sub-budget from the home owner cell.

```
 C1 workbench ─▶ do_not_fetch? ─▶ Verdict(identity, mode, url) from compiled robots (RAM, ≤ 24 h)
                                     │ UNKNOWN → not ready; C2 `robots` class fetches robots (crawler identity)
                                     ▼
                         HostPolicy: shared bucket (cap_rate, burst) + outstanding cap
                         user reserve token · render_view_rate · group leases (≤ 10 s)
                                     ▼
 controller mints permit (robots_obs_id, policy_version, policy_epoch) ─▶ gateway: verdict per hop, reflex on 429/503
                                     ▲                                          │ CT-093 feedback
                                     └──── AIMD (down on any signal; up only if demand-bound) ◀─┘
```

```mermaid
flowchart TD
  W[C1 workbench] --> DN{do_not_fetch?}
  DN -->|yes| X[not ready, every identity]
  DN -->|no| V[Verdict from compiled robots in RAM]
  V -->|UNKNOWN or expired| RF[C2 robots class: fetch robots as crawler]
  V -->|ALLOW| HP[HostPolicy: shared bucket, outstanding cap, user reserve, render-view budget]
  G[Group-budget leases] --> HP
  HP --> P[Permit with verdict provenance]
  P --> GW[Gateway: verdict per hop, reflex on 429 and 503]
  GW -->|CT-093 feedback| A[AIMD: down on any signal, up only when demand-bound]
  A --> HP
```

### §IV.3.7 Deep dives

#### §IV.3.7.1 Robots is a chain, evaluated one token at a time, and fails closed

*Discharges* REQ-C3-05 (and the functional REQ-C3-02, REQ-C3-04, REQ-X2-05). *Invariants:* INV-166 (fail-closed robots for automation), INV-187 (most-restrictive composition), INV-167. RFC 9309 merges groups only for the same token, and a matcher asked about several tokens answers "allowed if any is allowed". Evaluated as a union, `own Disallow /` plus a major engine's `Allow /` would crawl. So the matcher is asked about one token at a time. For the crawler (ADR-003 D1): an own-token group governs alone; otherwise the verdict is `*` AND the first named major-engine group when it is stricter, never more permissive than `*`. For the user identity (ADR-003 D2): `named` mode (customer-named URLs and results of the customer's own synchronous request) follows the user token, then no rules; `subpage` mode (subpage expansion and every job-originated URL) follows the user token, then `*`, and fails closed on UNKNOWN. The failure ladder deviates from the RFC's letter in two places: a 429 is unreachable, not allow-all, and an HTML 200 with no rules is suspect. A Disallow stops background fetching within 24 h plus one dispatch cycle and never de-indexes. **Chose** the chain with the `*` floor; **switch when** the operator overrules Q-39(a), by artefact mode with no code change (`compose: most_restrictive_with_star`).

#### §IV.3.7.2 One shared budget with a user reserve, and two coupled terms

*Discharges* REQ-X2-07 and REQ-A6-04 (with the functional REQ-C3-07, REQ-C3-13). *Invariant:* INV-165. The server sees the sum of our identities, so two buckets would double the load. One bucket with no reserve would make a user fetch wait behind background work, and C6's fail-fast admission would then refuse URLs it could serve. One reserve token that background cannot take gives the user an immediate token, and background still uses the whole rate when users are idle. ADR-004 D1 states INV-165 with two terms: (a) the page budget (`cap_rate`, `burst`, `cap_concurrency`) for every identity and non-render class, and (b) the render-view budget (`render_view_rate`, ≤ 6 outstanding first-party requests per render, ≤ 150 requests per grant). A decrease signal from either lowers both; increases are earned per budget. HostPolicy publishes the combined bound (≈ 5.8 requests/s on defaults). Third-party subresources draw their own host's leased `subresource_rate`. Any degraded-mode overshoot is bounded by the outstanding leases and permits and stated in advance. **Chose** one bucket plus a reserve token and a render-view term; **switch when** origin feedback on rendered hosts exceeds non-rendered hosts' by 2× at equal page rate (ADR-004 revisit trigger), then tighten the render term.

#### §IV.3.7.3 Signals are shared, raises are earned, stale policy only lowers

*Discharges* REQ-C3-08, REQ-C3-09 and REQ-C3-15. *Invariant:* INV-168 (monotone-down signals). A server's limiter counts us however it likes, so a 429 to one identity slows both. The gateway's reflex pauses until `Retry-After` (clamped to [1 s, 24 h], default 60 s) and halves the host rate within one round trip, whatever the identity. The controller raises by +0.1/s per clean 60 s only while `demanded_rate > crawler_rate_max`, so it never probes hosts that need nothing, and it lowers on error bursts (×0.5) and latency inflation (×0.75). A 403 burst, challenge or 402 moves the host to `blocked` with one probe an hour and never changes identity, address, user agent or fingerprint (INV-37). **A registrable-domain signal, local to the cell** (`70_X10` D4; ADR-078 item 4; REQ-X10-05): when ≥ `domain_429_hosts_min` (3) distinct hosts of one registrable domain receive a 429 or 503 in one CT-093 10 s time window, C3 halves `cap_rate` for every host of that domain active in the time window, while each host still pauses only on its own `Retry-After`. All hosts of a registrable domain share one vbucket, so the signal needs no lease and no cross-cell state; a salted mega-domain spread across cells rides the cross-cell domain lease its salting already requires (§IV.4.7.2). It is the correlated-failure group signal with the domain as an implicit group: a CDN's rate limit is normally one customer's zone rule (`70_X10` F2), and a zone usually spans one registrable domain, so per-host halving alone would miss a limit counted across many subdomains. Per-host AIMD stays the control loop; the domain signal only lowers, and only C3's additive step raises (INV-168, extended as INV-X10-d). HostPolicy carries a monotone `policy_epoch` with `valid_until` 60 s: a stale policy cannot raise, and past 10 min the gateway clamps to `min(current, r₀)`. **Chose** demand-bound AIMD with a gateway reflex and the domain signal; **switch when** measured per-host error response versus rate shows the constants are mis-set (OQ-351), by artefact.

#### §IV.3.7.4 Address budgets in a CDN-concentrated web, and failover

*Discharges* REQ-C3-12 and REQ-C3-22. *Invariants:* INV-165 at group level, INV-12. Per-address politeness assumed one address per server; behind a large CDN it would serialise a large share of the web. The shared resource is a shared-hosting server (≥ 20 domains per non-CDN address in 7 days; 10/s, 8 outstanding) or a platform operator (200/s, 64 outstanding). CDN anycast is exempt. These budgets are leased (≤ 10 s) from one service, checked on the pinned address at connect; on partition a cell keeps its last lease, then one outstanding request per group. On cell failover, robots snapshots and HostPolicy reload from durable copies, robots re-fetches are capped at 2% of the cell's fetch attempts, AIMD restarts from the persisted rate, and nothing is sent during the handover quiet period (§IV.4.7.1). **A CDN-scoped detector that never cuts** (`70_X10` D4; ADR-078 item 4; REQ-X10-06): because anycast stays exempt from address budgets, a CDN-wide throttle of our identity shows only as correlated 429s across many unrelated domains. K2 aggregates CT-093 time windows by `(cdn_network, identity)`. The detector trips when the 429 share across ≥ `cdn_429_domains_min` (20) registrable domains on one network over 10 minutes exceeds `cdn_429_baseline_mult` (3×) its 7-day baseline and is ≥ 1%. Its only actions are lower-only or neutral: a `raise_frozen{cdn_network}` flag on the HostPolicy of that network's hosts for `cdn_raise_freeze_h` (1 h), renewed while the condition holds, so AIMD may not raise them; a K2 alarm; and a K3 outreach item (for example the CDN's verified-bot programme). It never cuts rates across a network and never changes identity, address or fingerprint (INV-37). The absolute ≥ 1% floor guards against a baseline that drifts upward during a long campaign, and K3 reviews any freeze held longer than 24 h. The thresholds are PROPOSED until K2 measures them (OQ-X10-1). **Chose** classified groups plus leases, and a freeze-only CDN detector; **switch when** the hot-group count passes ≈ 10⁵, then shard the lease service further.

### §IV.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Chain with a `*` floor (own, else `*` AND stricter engine group) | chosen: owner intent and Q-39(a) | operator overrules Q-39(a) (artefact mode) | ADR-003 D1 |
| The documented chain exactly (own → engines → `*`) | rejected by Q-39(a): crawls sites that excluded all but one engine | Q-39(a) reversed | ADR-003 |
| RFC-strict (own → `*`) | rejected: ignores a stricter engine group | — | ADR-003 |
| Chain as a multi-token union | rejected: over-permissive | never | — |
| Job-originated URLs as `named` | rejected: automates generic-group bypass at job scale | never | ADR-003 D2 |
| Separate budgets per identity | rejected: the host sees the sum | never | ADR-003 |
| Charge every render subresource to the page bucket | rejected: renders would fail by construction past the 10 s settle cap | never | ADR-004 |
| Crawl-delay ignored, or capped at 300 s | rejected: owners' one rate knob lost, or fetching 12× faster than asked | never | ADR-003 D3 |
| Per-address budgets everywhere | rejected: throttles CDNs | never | — |
| A registrable-domain 429 signal, local to the cell (O5-crawl-9) | chosen: catches a zone rule counted across many subdomains; no lease and no cross-cell state, because a domain's hosts share one vbucket | a false trigger rate that AIMD's additive raise does not absorb | ADR-078 |
| A CDN-scoped 429 detector that only freezes raises, alarms and opens K3 outreach (O5-crawl-9) | chosen: detects a CDN-wide throttle of our identity without throttling unrelated customers | the detector freezes raises for more than 24 h on any network, or never trips while K3 receives CDN complaints | ADR-078 |
| A CDN-scoped group budget under AIMD, leased like the shared-hosting groups | rejected: halves unrelated customers on one customer's rule, and puts a lease on the hot path of a third of the web (`17_C3` D8) | never | ADR-078 |
| Per-host AIMD only, or an address-scoped 429 signal | rejected: per-host misses zone limits and is silent on CDN throttles; an address signal is meaningless on anycast | never | ADR-078 |
| Address lists + reverse DNS as the only verification | rejected as the sole mechanism: ties identity to egress; published as a flagged supplement (REQ-C4-18) | — | — |
| Signed requests against per-identity key directories | chosen: address-independent verification | the protocol changes | — |

### §IV.3.9 Failure modes & drills

| Fault | Detection (§IV.3.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| robots 503 on a top host for 6 h | `robots_unreachable` share | background stops at once; user `named` continues within budget; nothing marked gone | INV-166 | C3-FD-1 |
| robots 200 with an HTML login page | `robots_suspect` count | last good copy, else ALLOW at r₀ with a flag | INV-166 | C3-FD-2 |
| own `Disallow /` + an engine group's `Allow /` | conformance test | DISALLOW for the crawler | INV-187 | C3-FD-3 |
| 5,000 domains on one non-CDN address | group formation; per-address rate | group budget 10/s; overshoot ≤ outstanding leases | INV-165 | C3-FD-4 |
| A CDN challenges every crawler request | 403 burst and challenge rate per network | hosts `blocked`; hourly probes; K3 queue; no identity or address change | INV-37 | C3-FD-5 |
| 429 with `Retry-After` of a year | clamp counter | pause 24 h, then one probe; URLs kept | INV-168 | C3-FD-6 |
| C3 controller stall in one cell | `policy_epoch` progress | freeze 60 s, clamp to r₀ at 10 min; verdicts expire to not-ready | INV-168 | C3-FD-7 |
| Signing-key leak | foreign-source signatures | remove the key; verification ends ≤ ≈ 10 min | INV-32 | C3-FD-8 |
| Matcher regression to union semantics | K2 differential replay | fix; list affected fetches; `policy_error` basis | INV-167 | C3-FD-9 |
| Cell failover | robots re-fetch rate | reload snapshots; re-fetch ≤ 2% of the cell's attempts | INV-165 | C3-FD-10 |
| `Crawl-delay: 3600` on a T0 host | `limit_reasons` | 24 background fetches/day; live fetch still served; misses counted as `crawl_delay` | INV-165, INV-29 | C3-FD-11 |
| Group-budget service partition | lease expiry | last lease, then 1 outstanding per group | INV-165 | C3-FD-12 |
| A 429 on a render request | `cap_rate` and `render_view_rate` both drop | coupled decrease (ADR-004 D1) | INV-165, INV-168 | REQ-X2-07's coupled-decrease fixture (also the C5 hook's simulation, §IV.5.12) |
| (a) A GC-0 zone rule counts five subdomains of one registrable domain; (b) a simulated CDN throttle across 25 fixture domains | (a) `domain_429_signals`; (b) `cdn_raise_freezes{network}`, freeze hours | (a) all five hosts halve within one time window, each pausing on its own `Retry-After`; (b) raises frozen, K2 alarm, K3 item, no cuts beyond per-host reflexes, identity unchanged | INV-168 (INV-X10-d), INV-37 | C3-FD-13 |

### §IV.3.10 Evolution

- **v0** (one cell): the same `HostPolicy`, `Verdict` and identity contracts; robots fetched inline at first dispatch, 24 h TTL, the full failure ladder; fixed r₀ = 1/s and 1 outstanding; the 429/503 reflex only; no AIMD climb and no group service, because one cell sees every host; crawler and user identities signed and published.
- **Design point:** AIMD with class ceilings; group budgets; usage preferences recorded and mapped; read-region user sub-budgets through the same lease service.
- **100×:** robots load moves only with the count of distinct authorities; compiled robots RAM per node stays roughly constant because cells scale with hosts; the lease service shards further; owner-verified rate settings (C1 tier) and per-tenant authenticated identities (C3 tier) arrive as new identities, never sharing the public crawler's.
- **Deliberately not built:** paying for 402 at C0; any evasion path (rotation, stealth, solving challenges); a learned per-host rate model (HD-9; scalar fitting only).

### §IV.3.11 Observability & evaluation

- **Metrics** (REQ-C3-24): per host `limit_reasons`, rate, health state, robots state and cuts per day; the `robots_suspect` and `robots_unreachable` shares among the top 10⁴ hosts; reflex and clamp counters; `domain_429_signals`, `cdn_raise_freezes{network}` and freeze hours (REQ-X10-05, REQ-X10-06); `policy_epoch` progress per cell; group rates and lease expiries; robots re-fetch share per cell; the combined per-host bound; verdicts where the documented chain and our rule differ (the divergence counter, ADR-003 D1); live fetches per URL among refused-head URLs (ADR-002).
- **SLIs:** none of C3's metrics is a freshness lane; robots freshness is bounded by the 24 h TTL and audited, and politeness is a safety property checked by drills (C3-FD-1…13).
- **K1 gate:** policy artefacts (engine tokens, ceilings, AIMD constants, the usage mapping) are class P diffs (ADR-065 item 4). K1 attributes any gated-slice regression to precedence-divergent hosts (ADR-003 revisit trigger).

### §IV.3.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-A6-04 | S0 | C4 spec names point, permit semantics and bound P; zombie worker → no request under an old epoch | deterministic | L0, L3 |
| REQ-C3-01 | S0 | `max-age` 2 h fixture → refresh at ≈ 1 h 36 min; robots observation with `t_robots` | deterministic | L1 |
| REQ-C3-02 | S0 | 404/403/429/503/HTML fixtures and a 31-day simulation → the state machine's verdicts | deterministic | L1, L3 |
| REQ-C3-03 | S0 | RFC examples and a differential corpus → match the reference | deterministic | L1 |
| REQ-C3-04 | S0 | tests 1–3 → the stated verdicts | deterministic | L1 |
| REQ-C3-05 | S0 | cold-cache drill → zero page attempts before the robots outcome | deterministic | L3 |
| REQ-C3-06 | S0 | robots flip fixture → crawling stops; served-set diff shows no removal | deterministic | L4 |
| REQ-C3-07 | S0 | mixed-load replay → total ≤ `cap_rate × t + burst`; user wait ≤ 1 token interval | deterministic | L3 |
| REQ-C3-08 | S0 | 429 with Retry-After 30 → next request ≥ 30 s later from either identity | deterministic | L4 |
| REQ-C3-09 | S8 (sim S0) | simulated 5/s host at 10/s demand → converges to [2.5, 5]/s | deterministic | L3 |
| REQ-C3-10 | S0 | C3-FD-5 → `blocked`; config lint → no rotation path | deterministic | L0, L3 |
| REQ-C3-11 | S0 | `Crawl-delay: 10` fixture → ≥ 10 s spacing for the crawler; user `named` unaffected | deterministic | L4 |
| REQ-C3-12 | S8 (sim S0) | C3-FD-4, C3-FD-12 → group bound holds | deterministic | L3 |
| REQ-C3-13 | S0 | 40-request render fixture → within the settle cap; in the attempt log | deterministic | L4 |
| REQ-C3-14 | S0 | sampled observation → governing robots bytes returned | deterministic | L4 |
| REQ-C3-15 | S0 | C3-FD-7 → freeze, then clamp | deterministic | L3 |
| REQ-C3-16 | S0 | verifier test per identity; C3-FD-8 → rejection ≤ 10 min after removal | deterministic | L4 |
| REQ-C3-17 | S0 | K3 review of the pages; token-in-UA lint | agentic + deterministic | L0 |
| REQ-C3-18 | S0 | conflicting-rule fixtures → `n`; header survives C4's allow-list | deterministic | L1 |
| REQ-C3-19 | S0 (Answer clause at S2) | `ai-use=n` fixture → in Search with highlights (S0), absent from Answer citations (S2) | deterministic | L5 |
| REQ-C3-20 | S0 | owner-request fixture → zero attempts after RM1 | deterministic | L4 |
| REQ-C3-21 | S0 | robots with two sitemaps → two `robots_sitemap` candidates | deterministic | L1 |
| REQ-C3-22 | S8 (sim S0) | C3-FD-10 → re-fetch ≤ 2% | deterministic | L3 |
| REQ-C3-23 | S0 | X4 v0 stage → the listed tests pass | deterministic | L1–L4 |
| REQ-C3-24 | S0 | dashboard exists; X1 cites measured AIMD behaviour | agentic | L7 |
| REQ-X2-05 | S0 | three ADR-003 D1 fixtures; `job_selected` and missing provenance → `subpage`; UNKNOWN in `subpage` → nothing admitted | deterministic | L1 |
| REQ-X2-07 | S0 | 429 on a render request → both `cap_rate` and `render_view_rate` drop | deterministic | L3 |
| REQ-X10-05 | S0 | C3-FD-13 (a) → all five subdomains halve within one time window | deterministic | L3 |
| REQ-X10-06 | S8 (simulation at S0) | C3-FD-13 (b) → raises frozen, alarm fires, no cuts beyond per-host reflexes, identity unchanged | deterministic | L3 at S8; L7 |

**Part XIII walks exercising §IV.3:** REQ-X1c-04 (job-originated live fetch never more permissive than `*`, §XIII.3) and REQ-X1-01 (stamps per hop, §XIII.0).

**Hardening hook** (`61_X4` §5.5 C3 row; §XV.3): *day-one hook* `HostPolicy`, `Verdict` and the group-budget lease API with one holder · *configured off at v0* AIMD, the group service, read-region sub-budgets · *simulation proof* two cells contend for a shared-hosting group under fenced leases (INV-165) · *cashed in* S8, S5.

### §IV.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-689, crawler page updated 2026-11-13): robots is checked before fetch, with the precedence own group → rules set for major search engines → `*`, and robots controls crawling, not indexing.
> - **DOCUMENTED** (CL-337, 2026-11-13): every request is signed and verified against a key directory regardless of IP address.
> - **DOCUMENTED** (CL-358, 2026-11-02): the user fetcher's robots rules "may not apply", and it is not used for search inclusion.
> - **UNKNOWN** (CL-066, 2026-11-29): the rate mechanism behind "rate-limited per site", back-off, crawl-delay handling and shared-hosting budgets.

## §IV.4 Fetch fleet

### §IV.4.1 Problem & product contract

- **In scope:** crawl cells that own whole vbuckets (one node and one egress gateway each, `H:crawl_cells_provisioned`; REQ-X10-01); reserving the generation `g` before dispatch; fenced, single-use permits; the egress gateway as the only HTTP client (identity, signing, destination guard, per-request politeness enforcement, protocols, caps, redirects); the DNS tier; owned egress addresses; one outcome observation per checkout, committed before acknowledgement.
- **Out of scope:** what and when (§IV.1, §IV.2), whether and how fast (§IV.3), render decisions (§IV.5), live-fetch semantics (§IV.6), extraction (§V.1), payload storage (§VI.1).
- **Assumptions:** C3's numbers arrive as HostPolicy (CT-332) and are enforced here; the observation layer exposes P-OBS (§III.7; ADR-001 D3); digests are SHA-256 over the decoded body (ADR-001 D2).
- **The hard part:** an origin cannot check a fencing token, so a stale fetcher after failover is a politeness and safety breach that only the last component before the wire can stop, per request, at ≈ 1.5×10⁵ attempts a second at peak (≈ 1.1×10⁵ mean).

C4 serves every surface that reads fetched content, and the Contents SSRF and redirect rules (REQ-B1-40, §I.6.2) for user-supplied URLs.

### §IV.4.2 Requirements

**Functional.**

- **REQ-C4-01 (MUST)** `stage: S0` Every egress to the web goes through a cell's egress gateway, which is the HTTP client. No other process has an internet route. *Acceptance:* a network-policy test from worker, renderer and parser namespaces shows no route; only gateway sockets appear in flow logs. *(source: `18_C4`)*
- **REQ-C4-04 (MUST)** `stage: S0` `g = (assignment_epoch, seq)` is reserved at permit minting, compared as unsigned 64-bit, and never reused after a restart (a new epoch). *Acceptance:* the A6-015 concurrent-generation test with 41/42 in either order, plus a restart test. *(source: `18_C4`; ADR-005)*
- **REQ-C4-14 (MUST)** `stage: S0` Each checkout produces exactly one outcome observation (closed enum, §4 [§IV.4.5]) committed through P-OBS before the checkout is acknowledged. Retries are attempts in CT-C4-06 [CT-095], and every attempt is charged to host budgets. *Acceptance:* a crash-before-commit test (D10 [§IV.4.9] failure mode) shows no duplicate observation and an attempt log with both attempts. *(source: `18_C4`; ADR-005)*
- **REQ-A6-03 (MUST)** `stage: S0` A per-representation acquisition generation is reserved before dispatch. Every completed observation is appended to history. The head advances only by compare-and-swap on an admissible observation with a greater generation. *Acceptance:* the C4 tests cover concurrent generations 41/42 with either order of completion and failure (A6-015). *(source: `08_A6`)*
- **REQ-C4-05 (MUST)** `stage: S0` The destination guard (D5 [§IV.4.7] steps 1–9) runs on every connection for every identity and class, including redirects, retries, Happy Eyeballs alternates and renderer subresources, with address pinning. *Acceptance:* the FD-3 SSRF corpus passes for crawler and user identities; the firewall log shows no packet to special-purpose ranges. *(source: `18_C4`)*
- **REQ-C4-06 (MUST)** `stage: S0` The guard is one library with the IANA special-purpose registries as a versioned artefact, shared by the gateway and the webhook dispatcher (CT-B1-34). *Acceptance:* both report the same guard version per release. *(source: `18_C4`)*
- **REQ-C4-07 (MUST)** `stage: S0` Identity (user agent, signature key, source pool) is attached by the gateway from `permit.identity_id`. The identity–class binding is enforced. Each request and each hop is signed (Web Bot Auth: `@authority`, `@target-uri`, `signature-agent`, `expires` ≤ 300 s). *Acceptance:* FD-9 (wrong identity rejected); a verifier test against the published directory. *(source: `18_C4`)*
- **REQ-C4-09 (SHOULD)** `stage: S0` Protocol defaults: ALPN h2/HTTP/1.1, TLS ≥ 1.2 with verification, a session-ticket cache ≤ 7 days, Happy Eyeballs (50 ms / 250 ms), `Accept-Encoding: gzip, deflate, br`, no HTTP/3 or 0-RTT at C0, and the D6 [§IV.4.4] timers. *Acceptance:* a config snapshot; protocol-mix metrics. *(source: `18_C4`)*
- **REQ-C4-10 (MUST)** `stage: S0` Type caps apply to decoded bytes (16 MiB text, 32 MiB office, 64 MiB PDF, 50 MiB sitemap, 512 KiB robots), plus the 100:1 ratio guard. Truncation keeps the prefix and sets `truncated`. Unsupported types abort after sniffing. *Acceptance:* the FD-4 fixtures; D1 receives `truncated` for an oversized fixture. *(source: `18_C4`; ADR-001)*
- **REQ-C4-11 (MUST)** `stage: S0` Refreshes send `If-None-Match` and `If-Modified-Since` from the head. A 304 produces a validation outcome that references the prior digest, with no body. *Acceptance:* a fixture server shows 304 handling and no re-derivation downstream. *(source: `18_C4`; ADR-001, ADR-006)*
- **REQ-C4-12 (MUST)** `stage: S0` C5 renderers fetch every subresource through the owning cell's gateway by request interception, under `subresource` permits with their own budget. *Acceptance:* a render of a fixture page with cross-origin subresources shows every request in the gateway attempt log. *(source: `18_C4`; ADR-004)*
- **REQ-C4-13 (MUST)** `stage: S0` Background cross-host redirects are recorded (`redirect_to`), not followed. Same-host hops are followed inline ≤ 5. User fetch follows ≤ 5 hops with the guard and the destination's counters per hop. *Acceptance:* redirect-chain fixtures per class. *(source: `18_C4`)*
- **REQ-C4-16 (MUST)** `stage: S8` — *the resolver tier is configured off at v0 (`18_C4` §11; `61_X4` §5.5 C4 row).* DNS goes through the fleet's own caching recursive resolvers, with negative caching and background-only serve-stale ≤ 24 h. User fetch never uses an answer older than TTL + 30 s. *Acceptance:* a resolver-outage drill (FD-5). *(source: `18_C4`)*
- **REQ-C4-17 (MUST)** `stage: S0` The crawl path uses no managed NAT. Gateways egress from per-identity pools of owned addresses, and addresses are never rotated in response to blocks. *Acceptance:* a network diagram review; a block-response runbook routes to C3/K3, not to address changes. *(source: `18_C4`)*
- **REQ-C4-18 (SHOULD)** `stage: S0` Per-identity address ranges and reverse DNS names are published alongside the signature key directories (flagged; OQ 2). *Acceptance:* the published files validate against the live pools. *(source: `18_C4`)*
- **REQ-C4-20 (MUST)** `stage: S0` Stored headers follow the §4 [§IV.4.5] allow-list. `Set-Cookie` and credential echoes are never stored. User-fetch cookies live only for one redirect chain on one host. *Acceptance:* a header-store test with a cookie-setting fixture. *(source: `18_C4`; ADR-003)*
  - *Amended by ADR-003 D5:* the allow-list adds `Content-Usage` and `cf-mitigated`.
- **REQ-C4-22 (MUST, v0)** `stage: S0` v0 runs the same gateway process boundary, guard, permits, outcome enum and CT-C4-01…07 [CT-090…096] with one cell. *Acceptance:* the X4 v0 stage runs REQ-C4-02, 05, 10 and 14 tests. *(source: `18_C4`)*
- **REQ-X2-06 (MUST)** `stage: S0` The outcome enum carries `challenge(kind)` and `payment_required_402`, and the header allow-list carries `Content-Usage` and `cf-mitigated`. *Acceptance:* a challenge fixture and a 402 fixture map to their classes with no retry or render. *(source: `59_X2`, was X2AS-06)*

**Non-functional.**

- **REQ-C4-02 (MUST)** `stage: S0` The gateway admits a request only with an unexpired, unused permit whose `assignment_epoch` equals its current view, while that view is ≤ V (3 s) old on its monotonic clock and `now ≥ quiet_until`. *Acceptance:* a zombie test (FD-1) sends zero requests under an old epoch after V. A partition test shows no host above its concurrency limit across handover. *(source: `18_C4`)*
  - *Trace:* → §IV.4.7.1; §IV.4.9 (C4-FD-1, C4-FD-2); §IV.4.11 (attempt-log epochs vs assignment, view age).
- **REQ-C4-03 (MUST)** `stage: S8 (simulation at S0)` — *a handover exists only with N > 1 cells (`61_X4` §5.5 C4 row).* The handover quiet period Q ≥ V + the maximum background request duration. The spec states the overshoot bound outside the assumptions (≤ admitted permits). *Acceptance:* config lint; drill FD-2 report (REQ-A6-04). *(source: `18_C4`)*
  - *Trace:* → §IV.4.7.1; §IV.4.9 (C4-FD-2); §IV.4.11 (handover overshoot against admitted permits).
- **REQ-X10-01 (MUST)** `stage: S8 (simulation at S0)` A crawl cell is one node and one egress gateway. The cell count equals `H:egress_gateway_nodes_provisioned` (39 active and 3 spares at the design point), each cell owning whole vbuckets with its own session lease and epoch view. No cell's admission spans more than one node. *Acceptance:* a topology lint asserts `crawl_cells_provisioned = egress_gateway_nodes_provisioned` and every vbucket assigned to exactly one live node; the C4 hook scenario (a zombie cell rejected by epoch) passes with ≥ 3 cells. (Reason for the split tag: more than one cell exists only from S8; the simulation runs at S0.) *(source: `70_X10` D1; ADR-078 item 1)*
  - *Trace:* → §IV.4.7.4; §IV.4.9 (C4-FD-11 at 39 cells); §IV.4.11 (per-cell gateway CPU at peak against `cpu_util`; deferred fetch attempts per node loss).
- **REQ-C4-08 (MUST)** `stage: S0` Concurrency and rate are counted per logical request, per host, across identities and connections, with a reserved user share that never raises the host limit. *Acceptance:* an h2 test with `MAX_CONCURRENT_STREAMS` = 100 and `host_concurrency` = 2 shows ≤ 2 outstanding requests. *(source: `18_C4`; ADR-004)*
  - *Amended by ADR-004 D1:* the count adds first-party render requests against the host's render-view budget.
  - *Trace:* → §IV.4.7.2; §IV.4.9 (C4-FD-6, C4-FD-11); §IV.4.11 (outstanding requests per host).
- **REQ-C4-19 (MUST)** `stage: S0` Outcomes are spooled locally and handed to E1's group commit. Background dispatch slows at 50% spool and stops at 90%, and the spool is replayed with dedup on restart. *Acceptance:* FD-7. *(source: `18_C4`)*
  - *Trace:* → §IV.4.7.3; §IV.4.9 (C4-FD-7); §IV.4.11 (spool depth, commit latency).
- **REQ-C4-21 (MUST)** `stage: S0` The gateway stamps `t_fetch` only while its clock offset is ≤ 1 s, and otherwise stops admitting (B3 W3). *Acceptance:* FD-10. *(source: `18_C4`)*
  - *Trace:* → §IV.4.7.3; §IV.4.9 (C4-FD-10); §IV.4.11 (clock offset per gateway).
- **REQ-X2-08 (MUST)** `stage: S0` The gateway is provisioned for page, user and subresource attempts, and K2 measures subresource attempts per render and CPU per subresource. *Acceptance:* the capacity report shows three populations. *(source: `59_X2`, was X2AS-08)*
  - *Trace:* → §IV.4.7.4; §IV.4.9 (C4-FD-6); §IV.4.11 (subresource attempts per render, CPU per subresource).
- **REQ-C4-15 (MUST)** `stage: S0` K2 measures per cell: attempts per success, mean fetch latency, CPU per attempt, TLS resumption rate, DNS cache hit rate, the 304 rate by refresh tier, bytes by type, and per-destination new-connection rates. The worksheet rows are updated from them. *Acceptance:* a dashboard exists, and B2 rows cite the measurements at X1. *(source: `18_C4`)*
  - *Trace:* → §IV.4.11 (the measurement set itself); §IV.4.3 (the worksheet rows it updates).

### §IV.4.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Attempts | 9.94×10⁹/day; 114,997/s mean; 149,496/s peak | network attempts incl. retries and hops, at 1.30 attempts per success | derived (ratio E4) | permits per request; INV-28's cap | `H:attempts_per_day`, `H:attempts_per_s_peak`, `H:attempts_per_success` · design point |
| Open connections at peak | 152,221 | connections at 1.0 s latency (doubles at 2 s) | derived (Little's law) | connection-bound above 1 s; K2 measures latency first | `H:fetch_concurrency_peak`, `H:fetch_latency_s` · design point |
| Fetch nodes, page and user attempts (subresources excluded) | 12 floor; 15 provisioned | nodes; provisioned = N+1 per zone over 3 zones on the 12-node floor; a CPU floor, not the crawl-cell count (Appendix H label, `73_X13` D7) | derived | the page fetch attempt share of gateway CPU; the cell count follows the gateway nodes (next rows) | `H:fetch_nodes`, `H:fetch_nodes_provisioned` · design point |
| Subresource attempts | 499,970/s | gateway attempts from renders (≈ 47 per render) | derived (working value, measured range 4.2–9.9×10⁵/s) | the gateway is sized for three populations | `H:subresource_attempts_per_s` · design point |
| Egress gateway nodes | 25 for subresources; 42 provisioned in all | nodes for page, user and subresource attempts (N+1); `H:fetch_nodes` and `H:gateway_subresource_nodes` are CPU floors, not cell counts | derived | gateway fleet size | `H:gateway_subresource_nodes`, `H:egress_gateway_nodes_provisioned` · design point |
| Crawl cells | 42 provisioned = 42 gateway nodes; 39 active + 3 spares | cells (one node and one gateway each; N+1 per zone over 3 zones) | derived | one fencing protocol; node-loss blast radius 1/39 of the crawl (§IV.4.7.4; ADR-078 item 1) | `H:crawl_cells_provisioned`, `H:crawl_cells_active` · design point |
| vbuckets per active cell | 105 | of 4,096 vbuckets over 39 active cells | derived | well above the 16-vbucket split floor (§IV.4.10) | `H:vbuckets_per_cell` · design point |
| Gateway CPU per active cell at peak | 55.6% | page, user and subresource attempts on one cell node | derived | the cell is CPU-bound, inside the 0.6 target; re-size trigger (§IV.4.7.4) | `H:cell_gateway_cpu_util_peak` · design point |
| Per-cell spool; deferred fetch attempts per cell loss | 162.8 GB; 97,305 fetch attempts | spool at 600 s of the peak inbound rate per active cell; fetch attempts deferred over one quiet period | derived | REQ-C4-19's spool size; K2's handover report | `H:cell_spool_bytes`, `H:cell_loss_deferred_attempts` · design point |
| Inbound bandwidth | 65.1 Gbit/s mean; 84.6 peak; 703.1 TB/day | fetch bytes | derived | owned addresses, no managed NAT | `H:fetch_gbps`, `H:fetch_gbps_peak`, `H:fetch_bytes_per_day` · design point |
| Managed NAT avoided | a per-GB processing charge on 703.1 TB/day of inbound bytes | at a list per-GB price | not priced at price book v2: Cloud NAT's price was not read (`65_X6` F10) | per-identity owned address pools (per-node external addresses on GKE, `65_X6` §5 row 20) | `18_C4` N5 (method) |
| Payload-free outcome rows | 2.29×10⁹/day | outcome observations without payload | derived | one outcome per checkout is a population of its own | `H:outcome_rows_nopayload_per_day` · design point |
| Handover quiet period | ≈ 33 s | 3 s view + 30 s max fetch | PROPOSED | the overshoot bound is "zero within assumptions; ≤ admitted permits outside" | `18_C4` N16; `H:handover_quiet_s` |
| DNS worst case | 2.9×10⁵ queries/s | resolver queries | derived | DNS is its own tier | `18_C4` N10 |
| Reference build | 3.87/s | attempts | derived | one cell owning all 4,096 vbuckets | `H:attempts_per_s` · v0 |

### §IV.4.4 Interfaces / API

**Core entities.**
- Assignment row per vbucket: owner node, `assignment_epoch`, `quiet_until`.
- Fetch permit: single-use, epoch-fenced, identity-bound, carrying `g = (assignment_epoch, seq)`, class, verdict provenance and an expiry.
- Gateway request and `FetchOutcome`: one per checkout, in a closed enum.
- Attempt-log row: every network attempt, not an observation.
- Identity registry entry: user agent, key, source pool, signature profile.

**Contracts produced:** CT-090 permit, CT-091 gateway fetch API (per-request admission, guard, caps, per-class redirect rules), CT-092 `FetchOutcome` (the producer side of CT-074; dedup by actor per ADR-005 D5), CT-093 host and address feedback (including the reflex; 10 s time windows; gains a `cdn_network` field from the pinned address's ASN through C3's `cdn_networks` artefact, `70_X10` D4), CT-094 identity registry and public artefacts, CT-095 attempt log, CT-096 vbucket assignment table.

**Contracts consumed:** CT-079 `GetReady` from C1, CT-089 dispatch fields from C2, CT-332…334 from C3, CT-098 `RenderGrant` from C5 (subresource permits), C6's `user_page` and `user_subpage` permits, the head's validators (projected into the representation head record, ADR-006 D4) and E1's group commit.

**Protocol defaults** (D6): ALPN `h2` or `http/1.1`; TLS ≥ 1.2 with verification; a per-host session-ticket cache ≤ 7 days; Happy Eyeballs with 50 ms and 250 ms timers; `Accept-Encoding: gzip, deflate, br`; no HTTP/3 or 0-RTT at C0. Background timers: DNS 2 s, connect 5 s, TLS 5 s, first byte 15 s, total 30 s, slow body < 2 KB/s for 10 s aborts. User fetch uses `min(timer, T − elapsed)`.

### §IV.4.5 Data model

- **Assignment** (coordination store; 4,096 rows): `vbucket`, `owner_node`, `assignment_epoch` (monotone), `t_assigned`, `quiet_until`, `op_id`. Node session leases: TTL 10 s, renewed every 1 s.
- **Generation:** `g = (assignment_epoch:32 | seq:32)` per vbucket; `seq` in memory, reset per epoch; a restart takes a new epoch. Read-region live fetch draws `(region, gateway_epoch, seq)`.
- **Permit** (gateway RAM, never persisted): a used-set of `permit_id`s, and at most P outstanding permits per cell (P = host concurrency × active hosts in the cell, monitored).
- **Gateway host state** (RAM): outstanding background and user requests, reserved user share, connection pool, TLS ticket, error counters for CT-093.
- **DNS cache entry** (per cell): A and AAAA, TTL clamped to [30 s, 3,600 s], negative caching ≤ 1 h, serve-stale ≤ 24 h for background only, per-address validation.
- **Outcome classes** (closed enum, CT-092): `ok_200`, `not_modified_304`, `redirect_3xx`, `client_4xx(status)`, `rate_limited_429`, `server_5xx(status)`, `dns_nxdomain`, `dns_fail`, `connect_fail`, `tls_fail(reason)`, `timeout(phase)`, `reset`, `guard_refused(reason)`, `robots_disallowed`, `policy_skipped`, `unsupported_type(mime)`, `cap_truncated(kind)`, `decode_fail`, plus `challenge(kind)` and `payment_required_402` (ADR-003 D5).
- **Stored-header allow-list:** `Content-Type`, `Content-Length`, `Content-Encoding`, `Content-Language`, `ETag`, `Last-Modified`, `Date`, `Cache-Control`, `Expires`, `Vary`, `Location`, `Link`, `X-Robots-Tag`, `Retry-After`, `Refresh`, `Content-Disposition`, `Content-Usage`, `cf-mitigated`. `Set-Cookie` and credential echoes are never stored.
- **Caps** (decoded bytes; ADR-001 D7): HTML, text, XML, JSON-LD and feeds 16 MiB; office 32 MiB; PDF 64 MiB; sitemaps 50 MiB; robots 512 KiB; unsupported types sniff the first 64 KiB, then abort; a decoded ÷ wire ratio guard of 100 after the first 1 MiB. A cap keeps the prefix with `truncated = true`, and caps are part of the observation's `policy_version`.

### §IV.4.6 High-level design

**Write path (one background attempt).**
1. The cell's controller checks out ready work (CT-079) for vbuckets it owns, under C3 readiness.
2. It reserves `g` and mints a single-use permit with identity, class, verdict provenance and expiry (CT-090).
3. The gateway admits the request only if the permit is unused and unexpired, its epoch equals the gateway's current view, the view is ≤ 3 s old, and `now ≥ quiet_until`.
4. The gateway enforces HostPolicy per logical request (rate, outstanding cap, user reserve, group leases), applies class priority and the user connection reserve (§IV.6.7.4; REQ-X10-02), and runs the destination guard: parse with the pinned normaliser, scheme and port, resolve through the cell resolver, normalise each address, check the special-purpose registries, refuse mixed answers, pin, and re-run for every hop, retry, fallback and subresource.
5. It attaches the identity from the permit and signs each request and hop.
6. It fetches with conditional headers from the head, applies the caps to decoded bytes, records cross-host redirects (not followed) and follows ≤ 5 same-host hops.
7. It writes one outcome per checkout to the local spool, hands it to E1's group commit through P-OBS, and acknowledges the checkout only after the commit. Every network attempt goes to the attempt log.

**Read path.** Not applicable: C4 serves no reads. K2 reads the attempt log and outcome metrics.

**On-demand path.** C6 mints `user_page` and `user_subpage` permits on the owner cell, and C5's renderers send every subresource through the same gateway under `subresource` permits.

```
 C1 GetReady ─▶ controller (owns vbuckets) ─ reserve g = (epoch, seq) ─▶ permit (single-use, epoch-fenced, identity)
                                                                              ▼
 EGRESS GATEWAY (only process with a route): epoch == view ∧ view ≤ 3 s ∧ now ≥ quiet_until
   ▸ HostPolicy per logical request ▸ destination guard every hop (resolve → unmap → check → pin)
   ▸ identity + signature at egress ▸ conditional GET ▸ decoded-byte caps ▸ redirect rules
                                                                              ▼
 one FetchOutcome per checkout ─▶ local spool ─▶ E1 group commit (P-OBS) ─▶ ack ;  attempt log (every attempt)
   ▲ C6 user permits                     ▲ C5 subresource permits (interception)
```

```mermaid
flowchart TD
  R[C1 GetReady] --> C[Controller: reserve g, mint permit]
  C6[C6 user permits] --> G
  C5[C5 subresource permits] --> G
  C --> G[Egress gateway: epoch and view check]
  G --> HP[HostPolicy per logical request]
  HP --> DG[Destination guard per hop: resolve, unmap, check, pin]
  DG --> ID[Identity and signature at egress]
  ID --> F[Fetch: conditional GET, caps, redirect rules]
  F --> SP[Local spool]
  SP --> E1[E1 group commit via P-OBS]
  E1 --> ACK[Ack checkout]
  F --> AL[Attempt log CT-095]
```

### §IV.4.7 Deep dives

#### §IV.4.7.1 Split brain at the network edge

*Discharges* REQ-C4-02, REQ-C4-03 and the C4 half of REQ-A6-04. *Invariants:* INV-31 (fenced, per-request, single-gateway egress), INV-12. Leases expire on the coordinator's clock while a paused process acts on its own. A database fence stops a stale writer at the database, but a stale fetcher's damage is a request to an origin that cannot check tokens. So the enforcement point is the gateway, per request, because one h2 connection carries many requests. Node session leases are 10 s, the gateway self-fences when its view is 3 s stale, and a new owner waits a quiet period Q ≥ V + the longest background request (≈ 33 s). The bound is stated: zero within assumptions, and at most the admitted permits outside them (≤ P per cell, ≤ `host_concurrency` per host). The assumptions (`18_C4` D2) are: clock drift < 1 s per 10 s, and a process pause < 7 s, which is the margin between the 10 s lease and the 3 s view. A pause longer than 7 s *after* the per-request check is the residual: its sends are bounded by the permits already admitted, and attempt-log epochs older than the assignment raise a K2 alarm. **Chose** per-request epoch fencing at egress plus a quiet period; **switch when** measured pauses exceed the margin (C4-FD-2 breaches), then lower V.

#### §IV.4.7.2 Shared admission accounting by routing, not a counter

*Discharges* REQ-C4-08. *Invariants:* INV-165, INV-6. HD-11 wants different robots semantics but one per-host load account. A shared counter across nodes is either a round trip per request or eventually consistent with overshoot. Routing every request for a host to its owner cell makes the counter local and exact, for background, live and subresource requests alike. Concurrency counts outstanding logical requests across connections and identities, so an h2 `MAX_CONCURRENT_STREAMS` of 100 never becomes a politeness budget. Only cross-region live fetch, shared-hosting addresses and salted mega-domains need leased tokens with a stated overshoot (§IV.3.7.4). **Chose** routing; **switch when** a mega-domain's per-cell skew passes 2× the median (C4-FD-11), then salt sub-partitions with a cross-cell domain lease.

#### §IV.4.7.3 One outcome per checkout, committed before ack, on a fenced clock

*Discharges* REQ-C4-19 and REQ-C4-21 (with the functional REQ-C4-14, REQ-A6-03). *Invariants:* INV-1, INV-16, INV-7, INV-13. An at-least-once checkout can fail between fetch and commit. Each checkout therefore produces exactly one outcome observation, committed through P-OBS before the checkout is acknowledged; retries are attempts in the attempt log, each charged to host budgets. The head advances only by compare-and-swap on an admissible observation with a greater `g`, so a zombie's older `g` lands in history but never the head. Outcomes spool locally: background dispatch slows at 50% spool and stops at 90%, and the spool replays with dedup on restart. The gateway stamps `t_fetch` only while its clock offset is ≤ 1 s, and otherwise stops admitting. **Chose** spool plus group commit; **switch when** per-object writes would be cheaper than packs (they are not: one object per payload would cost ≈ $0.93M a month in requests, `18_C4` §7.5).

#### §IV.4.7.4 The guard everywhere, and a gateway sized for three populations

*Discharges* REQ-X2-08 (with the functional REQ-C4-05, REQ-C4-06). *Invariant:* INV-33 (every connected address validated and pinned, every hop and fallback). The guard's hard parts are parser differentials (check and connect use one parser), check-to-connect races (pin the address), alternative encodings of private addresses (unmap and decode first), fallback paths (Happy Eyeballs alternates, retries and redirects are all guarded) and out-of-band steering (alternative-service records are unused at C0). Discovered links are attacker-controlled input too, so the background crawler gets the same guard as user URLs, backed by a network with no route to private space. Renders multiply gateway requests: subresources run at about 4–9× the page attempt rate, so the gateway is provisioned for page, user and subresource attempts as three populations (ADR-004 D3), with ≈ 23 extra nodes until K2 measures per-request CPU. **Topology (`70_X10` D1; ADR-078 item 1; REQ-X10-01).** A crawl cell is one node and one egress gateway, so the cell count follows the gateway node count: `H:crawl_cells_provisioned` = `H:egress_gateway_nodes_provisioned` = 42, which is 39 active cells and 3 spares (N+1 per zone over 3 zones). Each cell is unchanged from `18_C4` D1 and D2: it owns whole vbuckets (`H:vbuckets_per_cell` ≈ 105), runs the workbench slice, the C3 policy cache, the controller and the gateway (a separate process in its own network namespace), and holds its own session lease and per-vbucket epoch view. It admits every request for its hosts: background, robots, sitemaps, feeds, live, and the subresources of renders whose top-level page it owns (REQ-C4-12). `H:fetch_nodes` and `H:gateway_subresource_nodes` stay CPU-floor lines, not cell counts. At peak each active cell runs at `H:cell_gateway_cpu_util_peak` (≈ 56%) of one node's CPU, with ≈ 3,900 connections against the 20,000-connection node limit, so the cell is CPU-bound as the worksheet assumes. The rule keeps the three properties any topology must keep: each host's requests are admitted by exactly one gateway process at a time (INV-31, refined as INV-X10-a), that process holds the host's counter and permit used-set, and it fences on the vbucket's assignment epoch with its own fresh view (§IV.4.7.1). Rejected: (a) host_key-sharded gateway nodes inside a cell, which need a second fencing level and put the permit RPC on the network at ≈ 1.5×10⁵/s; (b) larger cell nodes, since no GCP shape read in `65_X6` F2 fits the ≈ 530 vCPU a 12-cell layout needs, and a node loss would cost 1/12 of the crawl instead of 1/39; (d) a shared subresource gateway pool, which breaks REQ-C4-12 and the single per-host account (HD-11). *Amends ADR-004 D3:* the cell count follows the gateway node count, and subresources still go through the owning cell's gateway. The side effect is more TLS handshakes to third-party subresource hosts (39 cells instead of 12), which ADR-004's 6 ms per-request trigger watches; deferred fetch attempts per node loss fall to `H:cell_loss_deferred_attempts` (≈ 9.7×10⁴). v0 keeps one cell. **Chose** one guard library shared with the webhook dispatcher, and one cell per gateway node; **switch when** K2 measures subresource attempts above 7.2×10⁵/s or CPU above 6 ms per request (ADR-004 revisit trigger), per-cell gateway CPU above `cpu_util` at peak, or a mega-domain's skew alarm more than weekly at 39 cells (ADR-078 revisit trigger), then re-size the cell count.

### §IV.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Per-request epoch fence at the gateway | chosen: the origin cannot check tokens | never for the rule | ADR-004, ADR-005 |
| Lease fencing at storage only | rejected: stops stale writes, not stale sockets | never | — |
| Routing to the owner cell for shared accounting | chosen: local, exact counters | cross-cell domains (lease) | — |
| One cell per egress-gateway node (42 cells: 39 active + 3 spares) | chosen: one fencing protocol; node-loss blast radius ≈ 3.25× smaller | per-cell gateway CPU above `cpu_util` at peak, or weekly mega-domain skew alarms (re-size the cell count) | ADR-078 |
| host_key-sharded gateway nodes inside a cell | rejected: a second fencing level and a network hop per permit | never | ADR-078 |
| Larger cell nodes (15 cells) | rejected: no GCP shape read fits ≈ 530 vCPU; a larger blast radius | never | ADR-078 |
| A shared subresource gateway pool | rejected: breaks REQ-C4-12 and the single per-host account | never | ADR-078 |
| A distributed host counter | rejected: a round trip per request, or overshoot | never | — |
| URL-string validation only, or validate-then-re-resolve | rejected: misses rebinding and encodings; a check-to-connect race | never | — |
| Network isolation alone | rejected: fails open on a routing mistake; no typed error | — (kept as the backstop layer) | — |
| HTTP/3 at C0 | rejected: a second transport to guard; gains are cold-handshake latency only | measured user-fetch latency gain justifies it | — |
| Managed NAT egress (Cloud NAT) | rejected: shared addresses and a per-GB charge on every inbound byte (unpriced at price book v2) | never | — |
| Rotate addresses when blocked | rejected: evasion (INV-37) | never | ADR-003 |
| One object per payload | rejected: request costs above the fleet's compute | never | ADR-001 |

### §IV.4.9 Failure modes & drills

| Fault | Detection (§IV.4.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A cell partitioned from the coordinator but not the internet | view age > 3 s; attempt-log epochs older than the assignment | self-fence at 3 s; reassign at 10 s; new owner sends after Q | INV-31, INV-12 | C4-FD-1 |
| A gateway paused 15 s mid-flight | attempt-log rows with an old epoch | bounded by admitted permits; integrity alarm; tune V | INV-31 (bounded) | C4-FD-2 |
| SSRF corpus (encoded loopback, mapped IPv6, rebinding, redirect to private space, metadata names, mixed answers) | every case refused with its class; empty firewall log | n/a (a test) | INV-33 | C4-FD-3 |
| Decompression bomb, slow body, endless stream | `cap_truncated(ratio)`, `timeout(slow_body)` | abort; flag the host to C3 | INV-8 | C4-FD-4 |
| Resolver zone outage | `dns_fail` spike per resolver | fail over to the other zone; serve-stale for background | INV-6 | C4-FD-5 |
| Port exhaustion toward one CDN address | per-destination rate alarm | widen the source spread; h2 reuse; lower that CDN's rate | INV-6 | C4-FD-6 |
| E1 committer stall for 5 min | spool depth; commit latency | backpressure, then no background permits; drain | INV-1, INV-16 | C4-FD-7 |
| Signing key leaked | foreign-address signatures | remove from the directory; promote the next key | INV-32 | C4-FD-8 |
| A user permit minted for a crawler class | identity–class check rejects | no request leaves | INV-32 | C4-FD-9 |
| Gateway clock skews +2 s | offset > 1 s | stop stamping and admitting until in bounds | INV-7 | C4-FD-10 |
| A mega-domain lands in one cell | per-cell skew > 2× median | salt sub-partitions; cross-cell domain lease | INV-6 | C4-FD-11 |

### §IV.4.10 Evolution

- **v0** (≈ 3.9 attempts/s): one process and one cell owning all 4,096 vbuckets; the gateway is still a separate process in its own network namespace with the full guard, because the guard is a security property; a static assignment with epoch 1, bumped on restart; the OS resolver is acceptable, the cell cache and pinning are not optional; the same contracts and outcome enum.
- **Design point:** 42 single-node cells across 3 zones (39 active + 3 spares; `H:crawl_cells_provisioned`), each cell's gateway sized for three populations; the resolver tier; per-identity owned address pools; group leases for shared hosting; user sub-budget leases for read regions.
- **100×:** cells scale out (raise V by a split migration if a cell owns fewer than 16 vbuckets); the resolver tier scales out; HTTP/3 for user fetch only if measured latency justifies the guard surface.
- **Deliberately not built:** a shared egress proxy pool, managed NAT, address rotation, any per-attempt durable write. **Does not change:** per-request permits, the guard, one outcome per checkout and identity at egress.

### §IV.4.11 Observability & evaluation

- **Metrics** (REQ-C4-15): per cell attempts per success, mean fetch latency, CPU per attempt, TLS resumption rate, DNS cache hit rate, 304 rate by refresh tier, bytes by type, per-destination new-connection rates; subresource attempts per render and CPU per subresource (REQ-X2-08); view age and attempt-log epoch integrity; spool depth and commit latency; clock offset per gateway; outstanding requests per host. The worksheet rows (`H:attempts_per_success`, `H:fetch_latency_s`, `subresource_attempts_per_render`, `subresource_cpu_ms`) are updated from these measurements.
- **SLIs:** C4 owns no lane end; it stamps `t_fetch` for LD2, LR1, L1i and L4 (§III.5).
- **K1 gate:** none applies (no artefact kind in ADR-065 item 4); releases pass the L0–L3 tiers and the drill programme, with the guard version reported per release (REQ-C4-06).

### §IV.4.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-A6-03 | S0 | concurrent generations 41/42, either order with failure → head by greater `g` only | deterministic | L3 |
| REQ-C4-01 | S0 | network-policy test from worker, renderer and parser namespaces → no route; only gateway sockets in flow logs | deterministic | L4 |
| REQ-C4-02 | S0 | C4-FD-1 → zero requests under an old epoch after V | deterministic | L3 |
| REQ-C4-03 | S8 (sim S0) | config lint; C4-FD-2 report | deterministic | L0, L3 |
| REQ-C4-04 | S0 | generation test 41/42 plus restart → new epoch, no reuse | deterministic | L1 |
| REQ-C4-05 | S0 | C4-FD-3 for crawler and user → all refused; firewall log empty | deterministic | L4 |
| REQ-C4-06 | S0 | gateway and webhook dispatcher → same guard version per release | deterministic | L0 |
| REQ-C4-07 | S0 | C4-FD-9 → rejected; verifier test against the directory → valid | deterministic | L4 |
| REQ-C4-08 | S0 | h2 test (100 streams, concurrency 2) → ≤ 2 outstanding | deterministic | L4 |
| REQ-C4-09 | S0 | config snapshot; protocol-mix metrics present | deterministic | L0 |
| REQ-C4-10 | S0 | C4-FD-4 fixtures → caps applied; D1 receives `truncated` | deterministic | L1 |
| REQ-C4-11 | S0 | 304 fixture → validation outcome, no downstream re-derivation | deterministic | L4 |
| REQ-C4-12 | S0 | cross-origin render fixture → every request in the attempt log | deterministic | L4 |
| REQ-C4-13 | S0 | redirect-chain fixtures per class → recorded or followed as stated | deterministic | L1 |
| REQ-C4-14 | S0 | crash before commit → no duplicate observation; both attempts logged | deterministic | L3 |
| REQ-C4-15 | S0 | dashboard exists; B2 rows cite measurements at X1 | agentic | L7 |
| REQ-C4-16 | S8 | resolver-outage drill (C4-FD-5) → serve-stale for background only | deterministic | L7 |
| REQ-C4-17 | S0 | network diagram review; block runbook routes to C3/K3 | agentic | — (review) |
| REQ-C4-18 | S0 | published ranges → validate against live pools | deterministic | L4 |
| REQ-C4-19 | S0 | committer-stall drill (C4-FD-7) → backpressure, replay with dedup | deterministic | L3 |
| REQ-C4-20 | S0 | cookie-setting fixture → cookie never stored | deterministic | L1 |
| REQ-C4-21 | S0 | C4-FD-10 → stamping stops above 1 s offset | deterministic | L3 |
| REQ-C4-22 | S0 | X4 v0 stage → REQ-C4-02, 05, 10, 14 tests pass | deterministic | L1–L4 |
| REQ-X2-06 | S0 | challenge and 402 fixtures → their classes, no retry or render | deterministic | L1 |
| REQ-X2-08 | S0 | capacity report → three populations shown | agentic | L7 |
| REQ-X10-01 | S8 (sim S0) | topology lint → cells = gateway nodes, every vbucket on exactly one live node; C4 hook scenario with ≥ 3 cells → zombie rejected by epoch | deterministic | L0, L3 at S0; L7 |

**Part XIII walks exercising §IV.4:** REQ-X1-01 (stamps at the fetch hop, §XIII.0) and the walk (a) hop W2–W3 assertions (REQ-X1a-08's canary, §XIII.1).

**Hardening hook** (`61_X4` §5.5 C4 row; §XV.3): *day-one hook* permits with generation `g`, the epoch check at the gateway, the attempt log · *configured off at v0* the coordinator, the resolver tier, the IP-budget service · *simulation proof* a zombie cell after reassignment is rejected by epoch (INV-31) · *cashed in* S8, S9.

### §IV.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-003, talk, 2026-11-05): the crawler drops files into an object-store location that a streaming engine reads.
> - **DOCUMENTED** (CL-337, 2026-11-13): requests are signed and verified at the edge regardless of IP address.
> - **UNKNOWN** (`18_C4` §8, 2026-11-29): leases and fencing, egress topology, DNS, redirect policy, body caps and the SSRF mechanism.

## §IV.5 Rendering

### §IV.5.1 Problem & product contract

- **In scope:** deciding per URL and request whether a static fetch is enough or a browser render is worth its price, and recording why; running bulk, interactive and evaluation render pools; routing every renderer request through the owning cell's gateway; isolation; settle and capture; committing a render as its own observation; publishing the render share and capacity record; paired static/render samples.
- **Out of scope:** network execution (§IV.4), politeness numbers and robots for subresource hosts (§IV.3), the render price Λ_render's budget (§IV.2), live-fetch semantics (§IV.6), extraction of the rendered DOM (§V.1), evaluation execution (§XII.1).
- **Assumptions:** `render_fraction` = 12% of successful background fetches (REQ-B2-07, §II.5); D1's insufficiency reasons are advisory evidence only, and D1 never requests a render (ADR-004 D4); no trained classifier (HD-9).
- **The hard part:** a render costs about 160 times a page attempt (§IV.5.3) and makes dozens of network requests, so the fleet has to spend its browser-seconds where they change text, without the browser ever touching the network directly.

C5 serves the Contents promise that JavaScript-rendered pages are handled automatically (§I.6.2) and the render-direct path for live requests.

### §IV.5.2 Requirements

**Functional.**

- **REQ-C5-01 (MUST)** `stage: S0` Every background URL is fetched statically before any render, except host templates with `render_policy = always`, whose render-direct navigation is also committed as the static observation. *Acceptance:* a trace audit shows no render without a static observation of the same `g` or an older one. *(source: `19_C5`)*
- **REQ-X10-04 (MUST)** `stage: S0` A never-fetched URL takes a predicted `template_id` from `TemplateShapeIndex` (CT-X10-1) only when its shape, at the first qualifying back-off level, has ≥ `template_pred_support_min` (20) fetched URLs and purity ≥ `template_pred_purity_min` (0.95). Otherwise it takes the static-first path. Predictions are read only by C5, C6 and C2, never by D1. The first observation stamps the true template, and a shape whose miss rate over its last 100 predictions exceeds 5% is suspended for 7 days. *Acceptance:* drill C5-FD-12; a trace audit finds no D1 output that references a predicted template; REQ-C5-01's audit still passes. *(source: `70_X10` D3; ADR-078 item 3)*
  - *Trace:* → §IV.5.5 (`template_id`); §IV.5.9 (C5-FD-12); §IV.5.11 (`template_pred_hit_rate`, `render_direct_share_new_urls`, static fetch attempts saved per day).
- **REQ-C5-03 (MUST)** `stage: S8 (simulation at S0)` — *template posteriors are configured off at v0 (`61_X4` §5.5 C5 row).* Escalation renders iff `p_gain × V_i ≥ Λ_render × E[service_s]`, with `p_gain` from the host-template posterior (CT-C5-04 [CT-100]) adjusted by D1 reasons, and records the inputs in CT-C5-01 [CT-097] `reason`. *Acceptance:* a replay of logged decisions reproduces them; render volume tracks the budget within ±10% under a Λ step test. *(source: `19_C5`; ADR-004)*
- **REQ-C5-05 (MUST)** `stage: S0` A render is committed through P-OBS as one observation of `(url_key, profile{render_mode = rendered}, g)` with `t_fetch`, `t_render`, `render_profile` and `settle` (CT-C5-03 [CT-099]). It is never stored as a derived artifact. *Acceptance:* schema validation; a duplicate-render test produces two observations with distinct `g` and no INV-2 artifact. *(source: `19_C5`; ADR-001)*
- **REQ-C5-02 (MUST)** `stage: S0` Escalation applies the hard refusals (challenge, 402, non-200, `noindex`, suppression, robots, `empty_legitimate`) before any browser starts, and records `policy_refused(reason)`. *Acceptance:* a fixture per refusal yields no browser session. *(source: `19_C5`; ADR-004)*
- **REQ-C5-04 (MUST)** `stage: S0` Exploration renders ≥ 1 paired sample per active host template per 30 days and ε = 1% of eligible fetches, within ≤ 5% of render volume. *Acceptance:* a coverage report of paired records per template. *(source: `19_C5`)*
- **REQ-C5-06 (MUST)** `stage: S0` The content head selects the rendered representation when the template policy is `always` or the newest static copy is `empty_suspected_client_rendered` and a rendered copy within `T_max` exists. *Acceptance:* FD-10 passes (pending X2, cf2). *(source: `19_C5`; ADR-001)*
  - *Amended by ADR-001 D1:* this is the primary-representation rule; W1 (newest admissible by `t_fetch`) applies within the primary representation, and the X2 item (cf2) is closed by the ADR.
- **REQ-C5-07 (SHOULD)** `stage: S0` Escalations following a static observation ≤ 10 min old fulfil the navigation from the stored body. *Acceptance:* the gateway attempt log shows no document request for such renders. *(source: `19_C5`)*
- **REQ-C5-08 (MUST)** `stage: S0` Every renderer HTTP(S) request is intercepted and executed by the owning cell's gateway under a `subresource` permit derived from a `RenderGrant`, or served from the zonal cache, or failed. *Acceptance:* every network request of a fixture render appears in CT-C4-06 [CT-095] or the cache log; REQ-C4-12 test. *(source: `19_C5`)*
- **REQ-C5-10 (MUST)** `stage: S0` Subresource policy: block image, media, font, ping, beacon, WebSocket, EventSource, prefetch, CSP reports and listed third-party tracker hosts; cache only script and stylesheet responses without cookies or private caching; cap 150 requests and 8 MiB per render. *Acceptance:* a fixture page shows each class handled; `grant_exhausted` on an over-cap fixture. *(source: `19_C5`; ADR-004)*
- **REQ-C5-11 (MUST)** `stage: S0` Subresources under the crawler identity obey their own host's robots verdict and are charged to host budgets (same-site to the page host; third-party to leased subresource budgets). *Acceptance:* a robots-disallowed script fixture is not fetched and is counted; per-host counters include subresources. *(source: `19_C5`)*
- **REQ-C5-14 (MUST)** `stage: S0` Settle at `load` + network-almost-idle (≤ 2 in flight for 500 ms) with a 10 s cap (live: `min(10 s, T − elapsed − 0.5 s)`), recording `settle`. *Acceptance:* FD-2; the settle distribution is exported. *(source: `19_C5`)*
- **REQ-C5-16 (MUST)** `stage: S0` Capture the flattened DOM (shadow DOM flattened, same-origin frames inlined) as `rendered_dom`; screenshots only for ≤ 0.1% samples, K1 gold and challenge triage, in a 30-day evidence store. *Acceptance:* a shadow-DOM fixture's content appears in D1's extraction; screenshot volume ≤ the sample rate. *(source: `19_C5`)*
- **REQ-C5-17 (MUST)** `stage: S0` The script-visible user agent equals the wire identity's user agent; `navigator.webdriver` is not altered; no stealth, proxy rotation, CAPTCHA solving, form submission or consent clicking. *Acceptance:* a fixture page echoes `navigator.userAgent` and `navigator.webdriver` into the captured DOM; config audit. *(source: `19_C5`)*
- **REQ-C5-18 (MUST)** `stage: S0` `cf-mitigated: challenge`, interstitial fingerprints and HTTP 402 yield `challenge(kind)` / `payment_required_402`, a C3 signal, and template policy `never` until a clean static fetch; they never trigger escalation. *Acceptance:* FD-5; a 402 fixture. *(source: `19_C5`; ADR-003)*
- **REQ-C5-22 (MUST)** `stage: S0` C5 publishes CT-C5-07 [CT-103] every 5 s and CT-C5-04 [CT-100]'s render share for C2; live escalation requires `remaining ≥ p75_service(interactive) + 0.5 s`, else `LIVE_RENDER_SKIPPED`. *Acceptance:* a deadline test (FD-11). *(source: `19_C5`; ADR-004)*
- **REQ-C5-24 (MUST, v0)** `stage: S0` v0 runs the same interception path, grant, outcome enum, fail-closed network and isolation on one node or a provider that routes every request back through our gateway. *Acceptance:* the X4 v0 stage runs REQ-C5-08, 09, 12 and 17 tests. *(source: `19_C5`)*

**Non-functional.**

- **REQ-C5-09 (MUST)** `stage: S0` Browsers run with no network route and no usable resolver; WebSocket, WebRTC, QUIC, DNS prefetch and service workers are disabled. *Acceptance:* FD-3; the render-node firewall log shows only drops. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.3; §IV.5.9 (C5-FD-3); §IV.5.11 (render-node firewall drops, `guard_refused` from renders).
- **REQ-C5-12 (MUST)** `stage: S0` Isolation: one context per render, disposed after; browsers recycled after ≤ 50 renders or on crash or RSS breach; each browser inside an outer sandbox (microVM or user-space kernel) with no credentials and no metadata access; browser builds updated within 7 days of a security release. *Acceptance:* a config audit; FD-4. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.3; §IV.5.9 (C5-FD-4, C5-FD-1); §IV.5.11 (crash and recycle rates).
- **REQ-C5-13 (MUST)** `stage: S8 (simulation at S0)` — *separate pools exist only with N > 1 pools.* Pools `interactive`, `bulk` and `eval` share no browser; tenant-scoped renders run in browsers dedicated to that scope. *Acceptance:* a placement audit; a cross-tenant leakage test. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.3; §IV.5.9 (C5-FD-4); §IV.5.11 (placement audit per pool).
- **REQ-C5-15 (MUST)** `stage: S0` Per-browser cgroup memory and CPU limits, a 15 s absolute kill timer per render, a 300,000-node DOM cap, and dialog auto-dismissal; every cap yields a typed outcome. *Acceptance:* FD-1 and cap fixtures. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.4; §IV.5.9 (C5-FD-1, C5-FD-2); §IV.5.11 (typed cap outcomes per template).
- **REQ-C5-19 (MUST)** `stage: S0` Every render reserves browser-seconds against its owner before start and settles after; expired queue items are dropped and released. *Acceptance:* a concurrent-overspend test on a class budget (REQ-A6-09 pattern); FD-6. *(source: `19_C5`; ADR-004)*
  - *Trace:* → §IV.5.7.1; §IV.5.9 (C5-FD-6); §IV.5.11 (render volume against budget, queue age).
- **REQ-C5-21 (MUST)** `stage: S8 (simulation at S0)` — *zone placement exists only with N > 1 zones.* Render items are placed in the same zone as the owning cell; cross-zone renders are counted and alarmed above 2%. *Acceptance:* a placement metric. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.2; §IV.5.9 (C5-FD-9); §IV.5.11 (cross-zone render share).
- **REQ-C5-23 (MUST)** `stage: S0` Browser builds, `render_profile_version`, blocklists and settle policies ship only after the canary corpus and shadow sample pass K1's per-slice gates, including the SPA, challenge and nonce negative controls. *Acceptance:* a release record per change with the gate result. *(source: `19_C5`)*
  - *Trace:* → §IV.5.7.4; §IV.5.9 (C5-FD-7, C5-FD-8); §IV.5.11 (canary diff, K1 slice gates).
- **REQ-C5-20 (MUST)** `stage: S0` K2 measures per pool and zone: service time distribution, memory and CPU per context, network requests and bytes per render, cache hit rate, settle outcomes, crash and challenge rates; the B2 worksheet rows `render_service_s`, `render_ctx_mem_gib`, `render_ctx_vcpu`, `render_extra_bytes` and the new `render_net_requests` are updated from them. *Acceptance:* a dashboard; worksheet rows cite the measurements at X1. *(source: `19_C5`)*
  - *Trace:* → §IV.5.11 (the measurement set itself); §IV.5.3 (the worksheet rows it updates).

### §IV.5.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Renders | 9.17×10⁸/day = 10,615/s | background renders, 12% of successful fetches | derived | the render price holds the fraction | `H:rendered_per_day`, `H:render_per_s` · design point |
| Concurrent renders provisioned | 95,536 | browser contexts at the provisioning service time × burst | derived (Little's law) | fleet size | `H:render_concurrency_peak` · design point |
| Render nodes | 218 provisioned (at 6 s); 127 on the measured 3.5 s basis | render-fleet nodes | derived (service time E5, n = 106) | provision at 6 s until K2 measures (ADR-004 D6) | `H:render_nodes`, `H:render_nodes_measured_basis`, `H:render_service_s` · design point |
| Render fleet cost | $1.19M/month | list, price book v2 (GCP, 2026-11-30) | derived | static-first, priced escalation | `H:cost_render_fleet` · design point |
| Subresource attempts | 499,970/s (≈ 47 per render) | gateway attempts from renders | derived on measured range | block, cache, cap per render; gateway sized for it | `H:subresource_attempts_per_s` · design point |
| Render vs page cost | ≈ 160× a page attempt (≈ $43 per 10⁶ renders vs ≈ $0.27 per 10⁶ attempts) | one render | derived: `19_C5` N1–N2's method on `H:cost_render_fleet`, `H:render_per_s` and 15 fetch nodes at `H:cpu_node_usd_h` (price book v2) | rendering everything is unaffordable | `19_C5` N1, N2 · design point |
| Rendered observations | 9.17×10⁸ rows/day | their own history rows (INV-35) | derived | a render is an observation, not a derivation | `H:render_obs_rows_per_day` · design point |
| Rendered DOM per observation | 71,400 B | stored bytes (measured, n = 106) | measurement | flattened DOM, screenshots sampled at 0.1% | `H:rendered_dom_bytes` · design point |
| Crawl-history growth, every kind | 337.8 TB/day | bytes before expiry | derived | rendered DOM is a separate population | `H:history_growth_per_day` · design point |
| Settle | ≥ 5% text growth after almost-idle on 2 of 100 pages; full idle fails on 16% | measured pages | measurement | almost-idle with a 10 s cap | `19_C5` N9, N11 |
| `TemplateShapeIndex` | 3.00×10⁶ rows; 144 MB fleet-wide | URL shapes at ≈ 3 per host template over ≈ 10⁶ host templates (hypothetical), ≈ 48 B per row | derived (hypothetical) | pre-fetch template prediction fits in each cell's policy cache (REQ-X10-04) | `H:template_shape_rows`, `H:template_shape_bytes`, `H:host_templates` · design point |
| Reference build | 0.357/s; 3.21 contexts | renders | derived | one node or a gateway-routed provider | `H:render_per_s`, `H:render_concurrency_peak` · v0 |

### §IV.5.4 Interfaces / API

**Core entities.**
- `RenderRequest`: URL, owner, reason, deadline, idempotency key.
- `RenderGrant`: epoch-fenced subresource authority with a `render_view_token`, ≤ 150 requests and ≤ 8 MiB of decoded subresource bytes.
- Rendered observation: `(url_key, profile{render_mode = rendered}, g)` with `t_fetch`, `t_render`, `render_profile`, `settle`, its own `obs_id` and `base_obs_id`.
- Host-template policy: a Beta posterior on render gain, the policy (`always`, `on_signal`, `never`) and service time.
- `TemplateShapeIndex` (CT-X10-1, owner C5; `70_X10` D3): `(host_key, shape_key, level) → {template_id: count}`, learned from fetched URLs; read only by C5's render decision, C6's live escalation and C2's render-share planning as `template_id_pred`.
- Render budget ledger entry: reserve, then settle, in browser-seconds.

**Contracts produced:** CT-X10-1 `TemplateShapeIndex` (the pre-fetch template lookup beside CT-100; ADR-078 item 3), CT-097 `RenderRequest`, CT-098 `RenderGrant`, CT-099 `RenderOutcome` (one observation, own `obs_id`, ADR-001 D4), CT-100 render policy per host template (read by C2 and C6), CT-101 paired comparison record (to K1 and C1), CT-102 render budget ledger, CT-103 render capacity and latency record (every 5 s; free slots, queue age, p50 and p75 per pool).

**Contracts consumed:** CT-111 `ContentInsufficiency` from D1 (advisory likelihood ratios, ADR-004 D4), Λ_render and class budgets from C2 (CT-087), CT-332 and CT-333 from C3 (render-view budget, subresource verdicts), CT-091 gateway interception from C4, and live render requests from C6 under ADR-004 D5.

### §IV.5.5 Data model

- **Representation:** `(url_key, profile)` with `render_mode ∈ {static, rendered}`; a rendered representation has its own head candidate set, generation sequence (same vbucket) and observations.
- **Render job** (render host RAM; durable only as queue item and outcome): grant, slot, the timestamps `t_admit`, `t_start`, `t_nav_commit`, `t_load`, `t_settle`, `t_capture`, intercepted requests, counters.
- **Outcome classes** (closed enum): `ok(settle ∈ almost_idle | load_only | deadline)`; `nav_failed(C4 class)`; `challenge(kind)`, `payment_required_402`; `crashed(kind)`; `capture_failed`, `dom_cap_truncated`, `grant_exhausted` (also a flag on `ok`); `policy_refused(reason)` with no browser started.
- **Host-template policy:** one row per `(host_key, template_id)`, ≈ 10⁶ rows of ≈ 100 B, cell-partitioned by vbucket.
  - **`template_id`** (O5-crawl-5) is D1's `host_template_id`, carried on CT-111 (`ContentInsufficiency`: `{obs_id, url_key, reason, score, host_template_id}`; `21_D1` CT-D1-03; `19_C5` CT-C5-04). D1 derives it after a fetch, by clustering a host's pages on subdomain and DOM structure, the same clusters as the C1 template-profile store (`21_D1` §7, CT-D1-06 `template_cluster_id`). A URL that has been fetched carries the `template_id` of its latest observation. A never-fetched URL takes a template only by prediction (`70_X10` D3; ADR-078 item 3; REQ-X10-04):
    - **URL shape.** `url_shape@1(url)` = (`host_key`, path depth, the first path segment as a lowercased literal ≤ 32 characters, a class for each later segment, the sorted set of query keys with values dropped, the file extension). The segment classes are `num`, `hex`, `uuid`, `slug`, `word` and `token` (≥ 64 bits by `cap-entropy@1`, §IV.1.7.5), plus `other`.
    - **Index.** C5's policy job, the single writer of CT-100, maintains `TemplateShapeIndex` (CT-X10-1): `(host_key, shape_key, level) → {template_id: count}`, learned from fetched URLs through CT-111's `host_template_id`, partitioned by vbucket; `H:template_shape_rows` (3×10⁶) rows, `H:template_shape_bytes` (144 MB) fleet-wide (hypothetical).
    - **Prediction with back-off.** Level 1 is the exact shape, level 2 `(host_key, first segment)`, level 3 `host_key`. The first level whose support is ≥ `template_pred_support_min` (20 fetched URLs) and whose purity (the top template's share) is ≥ `template_pred_purity_min` (0.95) predicts `template_id_pred`. Otherwise the URL has no template and takes REQ-C5-01's static-first path. A URL is rendered directly only when the predicted template's policy is `always`.
    - **Readers.** Only C5's render decision, C6's live escalation and C2's render-share planning read `template_id_pred`. D1 never does: it derives `host_template_id` after the fetch, and the first observation always stamps the true template (INV-209; `70_X10` INV-X10-c). REQ-C5-01's audit still holds, because the render-direct navigation is committed as the static observation.
    - **Misprediction guard.** A first observation whose template differs from the prediction increments `template_pred_miss{host_key, shape}`. A shape whose miss rate over its last 100 predictions exceeds `template_pred_miss_max` (0.05) is suspended for 7 days and must then re-qualify on support and purity (drill C5-FD-12).
- **Render profile and settle policy** (versioned artefacts): viewport, locale, UTC, blocked types, tracker blocklist version, caps, the identity id. A `render_profile_version` change is a new acquisition policy recorded per observation.
- **Zonal subresource cache:** only `script` and `stylesheet` responses without cookies or private caching, keyed by URL and `Vary` headers, TTL ≤ 24 h unless content-hashed.
- **Captured payload:** the flattened DOM (shadow DOM flattened, same-origin frames inlined) as `rendered_dom`, a layout sidecar and rendered links; screenshots only for ≤ 0.1% samples, K1 gold and challenge triage, kept 30 days.

### §IV.5.6 High-level design

**Write path (one background escalation).**
1. C4 fetches the URL statically and commits the static observation; templates with policy `always` render directly and commit both observations from one origin request.
2. Hard refusals run first: challenge, 402, non-200, `noindex`, suppression, robots, `empty_legitimate` → `policy_refused(reason)`, no browser.
3. The price test: render iff `p_gain × V_i ≥ Λ_render × E[service_s]`, with `p_gain` from the template posterior shifted by D1's reasons. The inputs go into the request's `reason`.
4. The render reserves browser-seconds against its owner (CT-102) and gets a grant drawing the host's render-view budget.
5. A zone-local render host opens a fresh context in a sandboxed browser with no route. Navigation is fulfilled from the stored body when it is ≤ 10 min old. Every other request is intercepted and executed by the owning cell's gateway under `subresource` permits, served from the zonal cache, or failed.
6. Settle at `load` plus network-almost-idle (≤ 2 in flight for 500 ms), capped at 10 s. Capture the flattened DOM.
7. Commit the rendered observation through P-OBS; settle the reservation; update the template posterior from paired samples.

**Read path.** The content head picks the policy-designated primary representation (ADR-001 D1); search hydration reads what the bound release indexed.

**On-demand path.** C6 escalates a live fetch only if the template policy allows and `remaining ≥ p75_service(interactive) + 0.5 s` with a free slot; otherwise `LIVE_RENDER_SKIPPED` (ADR-004 D5).

```
 static observation (C4) ─▶ hard refusals? ─yes─▶ policy_refused(reason)
                               │ no
                               ▼
              p_gain × V ≥ Λ_render × E[s] ?  (template posterior + D1 reasons; CT-100)
                               │ yes: reserve browser-seconds (CT-102), grant (CT-098)
                               ▼
 zone-local render host: sandbox VM, browser with NO route, fresh context
   every request ─intercept─▶ owning cell's gateway (subresource permit) | zonal cache | fail
   settle: load + almost-idle (10 s cap) ─▶ capture flattened DOM ─▶ P-OBS (own obs_id) ─▶ settle reservation
 C6 live: policy allows ∧ remaining ≥ p75 + 0.5 s ∧ free slot → interactive pool, else LIVE_RENDER_SKIPPED
```

```mermaid
flowchart TD
  S[Static observation from C4] --> HR{Hard refusal?}
  HR -->|yes| PR[policy_refused reason]
  HR -->|no| PT{Price test: p_gain times V vs Lambda_render times service}
  PT -->|no| ST[Static stays]
  PT -->|yes| RV[Reserve browser-seconds and grant]
  RV --> RH[Zone-local render host: sandboxed browser, no route]
  RH -->|every request intercepted| GW[Owning cell gateway or zonal cache or fail]
  RH --> SE[Settle: load plus almost-idle, 10 s cap]
  SE --> CA[Capture flattened DOM]
  CA --> PO[P-OBS: own obs_id]
  C6[C6 live escalation: policy, p75 plus 0.5 s, free slot] --> RH
```

### §IV.5.7 Deep dives

#### §IV.5.7.1 The render decision is a price, not a classifier threshold

*Discharges* REQ-C5-19 (with the functional REQ-C5-01, REQ-C5-03, REQ-C5-04). *Invariants:* INV-36 (renders reserved before start; volume set by Λ_render), INV-6. Three scarce resources bind independently: a class's fetch envelope, a host's capacity and the render fleet. A fixed score threshold ignores fleet load, so the queue either grows without bound or drops renders arbitrarily. A shadow price on browser-seconds turns the threshold into the marginal value of a render-second: C2 raises Λ_render when the queue ages and lowers it when slots idle. The estimator's job shrinks to an honest `p_gain` per host template, a Beta posterior fed by paired samples (≥ 1 per active template per 30 days, plus 1% exploration, within 5% of render volume). Every render reserves before start and settles after; expired items are dropped and released. REQ-B2-07's 1.25× alarm is the backstop. **Chose** a priced escalation with per-template posteriors; **switch when** the paired samples show a template class whose gain the posterior cannot separate, then add a template-level policy override, not a trained model.

#### §IV.5.7.2 A render is an observation, in its own representation, in its own zone

*Discharges* REQ-C5-21 (with the functional REQ-C5-05, REQ-C5-06). *Invariants:* INV-35, INV-1, INV-11, INV-10. A browser run reads the clock, randomness and live API responses, so two renders a minute apart differ; keyed as a derived artifact (INV-2), the second would be a silent duplicate or a conflict. The non-determinism is captured once, at acquisition: a render commits its own observation with its own `obs_id`, and everything downstream is deterministic again. The content head chooses the primary representation first (rendered when the template policy is `always`, or when the newest static copy is a suspected client-rendered shell and a rendered copy within `T_max` exists), then the newest admissible observation within it (ADR-001 D1). A static re-fetch of a shell therefore cannot empty the served text. Render items run in the owning cell's zone; cross-zone renders are counted and alarmed above 2%, because cross-zone transfer would cost ≈ $223k a month (`19_C5` N23). **Chose** separate observations and a policy-designated head; **switch when** `head_mode_flip` exceeds 1% of head advances on a template class per week (ADR-001 revisit trigger).

#### §IV.5.7.3 Fail-closed networking and layered isolation

*Discharges* REQ-C5-09, REQ-C5-12 and REQ-C5-13 (with the functional REQ-C5-08, REQ-C5-10, REQ-C5-11). *Invariants:* INV-34 (fail-closed renderer egress), INV-33, INV-147 (tenant confinement: tenant-scoped renders in dedicated browsers; re-pointed from INV-10 v3, which now means region-bound execution only, O4-consistency-11). Interception is an allow path; anything that bypasses it would be a direct connection if the browser had a route. With no route and no usable resolver, a bypass becomes a failed request, so the security property depends on simple, testable network configuration rather than on the interceptor's completeness. WebSocket, WebRTC, QUIC, DNS prefetch and service workers are disabled. Subresources obey their own host's robots verdict and budgets; images, media, fonts, beacons and listed trackers are blocked; only cookie-free scripts and stylesheets are cached. Isolation is layered: one context per render, browsers recycled after ≤ 50 renders, each browser inside an outer sandbox with no credentials or metadata access, builds updated within 7 days of a security release, and separate `interactive`, `bulk` and `eval` pools (tenant-scoped renders in dedicated browsers). A context is not a sandbox. **Chose** no-route browsers behind gateway interception; **switch** never for the rule.

#### §IV.5.7.4 Settle, caps and honest identity

*Discharges* REQ-C5-15 and REQ-C5-23 (with the functional REQ-C5-14, REQ-C5-17, REQ-C5-18). *Invariants:* INV-8, INV-37, INV-2 (downstream). After `load` and almost-idle, text grew ≥ 5% on 2 of 100 measured pages, while waiting for full network idle failed on 16%. Each extra second of settle on every render costs 10,615 context-seconds per second, tens of nodes (`19_C5` §7.5), so settle stops at almost-idle with a 10 s cap (live: `min(10 s, T − elapsed − 0.5 s)`), and the outcome records which. The browser is the cap unit: cgroup memory and CPU, a 15 s kill timer, a 300,000-node DOM cap and dialog auto-dismissal, each a typed outcome. The script-visible user agent equals the wire identity's, `navigator.webdriver` is untouched, and there is no stealth, proxy rotation, CAPTCHA solving, form submission or consent clicking. A challenge or 402 is detected, never worked around, and moves the template to `never` until a clean static fetch. Browser builds, render profiles, blocklists and settle policies ship only after the canary corpus and shadow sample pass K1's per-slice gates, including the SPA, challenge and nonce negative controls. **Chose** almost-idle with a cap; **switch when** paired history proves late content on a template, by per-template override.

### §IV.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Static first, priced escalation | chosen: ≈ 160× cost per render; 12% budget held by price | never for the rule | ADR-004 |
| Render everything | rejected: unaffordable; renders multiply gateway load | never | — |
| A trained render classifier | rejected: HD-9; posteriors plus D1 reasons suffice | never | ADR-004 D4 |
| Charge first-party subresources to the page bucket | rejected: renders fail by construction past the settle cap | never | ADR-004 D1 |
| Newest observation across render modes as the head | rejected: an empty shell displaces a good render | never | ADR-001 D1 |
| Always prefer rendered | rejected: pins stale renders after a site stops needing scripts | — | ADR-001 |
| Render as a second record under the static `obs_id` | rejected: one id would name two byte sequences | never | ADR-001 D4 |
| Wait for network idle | rejected: fails on 16% of pages, pushes the mean to the cap | never | — |
| Self-run bulk fleet | chosen: a managed-browser fleet would cost ≈ $4.65M a month (`19_C5` N24, a vendor per-browser-hour price), ≈ 3.9× the self-run fleet's $1.19M (`H:cost_render_fleet`, price book v2) | — | — |
| URL-shape template prediction with back-off, support ≥ 20 and purity ≥ 0.95 | chosen: saves a static fetch attempt and a render hop on `always` templates without over-rendering mixed hosts | the miss rate passes 5% on more than 1% of predicting shapes, or saved static fetch attempts fall below the renders wasted on mispredictions | ADR-078 |
| Static-first for every never-fetched URL | rejected as the rule: wastes one static fetch attempt per new URL on `always` templates and adds a render hop to LD2's fast path; kept as the fallback | — | ADR-078 |
| Inherit the linking page's template, or host-level policy only | rejected: links cross templates; host-level rendering over-renders hosts that mix SPA and static sections (≈ 47 subresource attempts per render) | never | ADR-078 |
| Managed browser provider for eval and v0 | allowed only if every request routes back through our gateway (REQ-C5-24); browser-automation tools are compared options, chosen in Part XIV | a provider changes egress (contained to eval) | — |

### §IV.5.9 Failure modes & drills

| Fault | Detection (§IV.5.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A memory-leaking template | browser RSS per slot; `crashed(browser_oom)` rate | cgroup kill; recycle at 50 renders; template cap override | INV-8, INV-6 | C5-FD-1 |
| A page that never settles | `settle = deadline` share per template | 10 s cap; heartbeats excluded from in-flight | INV-8 | C5-FD-2 |
| Escape fixtures (WebSocket, WebRTC, private and metadata targets, DNS prefetch) | gateway `guard_refused`; firewall drops; zero packets to private space | n/a (a test) | INV-34, INV-33 | C5-FD-3 |
| Renderer exploit simulation | VM syscall audit; no route; no secrets | kill the VM; quarantine the template | INV-34 | C5-FD-4 |
| A CDN challenges every render | challenge rate, renders vs static | template `never`; C3 back-off; K3 outreach; no fingerprint change | INV-37 | C5-FD-5 |
| Λ_render too low: escalations flood the queue | render volume > 1.25× budget; queue age | C2 raises Λ_render; expired items released | INV-36 | C5-FD-6 |
| A blocklist update breaks a framework's boot | paired gain drops on affected templates | canary gate; per-template allow-list; roll back | INV-8 | C5-FD-7 |
| A browser build changes DOM serialisation | canary corpus diff in D1 sections | hold the build in canary | INV-2 | C5-FD-8 |
| One zone's render pool lost | queue age in the zone; CT-103 shed state | bulk pauses there, static still served; interactive fails over within the region | INV-10, INV-6 | C5-FD-9 |
| The static re-fetch of an `always` template is a shell | `head_mode_flip` counter | the rendered head stays | INV-8, INV-11 | C5-FD-10 |
| Live render deadline pressure (T = 3 s) | `LIVE_RENDER_SKIPPED` rate | static extraction with a notice | INV-8 | C5-FD-11 |
| Template-flip storm: a GC-0 host's URL shape flips template (SPA → server-rendered) at t₀ | `template_pred_miss{host_key, shape}`; `template_pred_hit_rate` | the shape is suspended within 100 predictions and re-learned from new observations; no D1 output references a predicted template | INV-209, INV-8 | C5-FD-12 |

### §IV.5.10 Evolution

- **v0** (≈ 0.36 renders/s): one render node, or a managed browser that routes every request back through our gateway; the host agent, interception, grant, outcome enum, policy table and fail-closed network are in place because they are safety properties; a static `on_signal` policy from D1's reasons with 5% exploration; no zonal cache; screenshots only for evaluation.
- **Design point:** ≈ 127–218 bulk nodes over three zones (measured versus provisioned basis), an interactive pool and an eval pool; posteriors and Λ_render live; leased third-party subresource budgets; the canary pool.
- **100×:** Λ_render keeps the fraction honest, so the fleet grows only with fetches; per-template DOM-stability early exit and virtual time (if measured safe) cut service time; the subresource cache becomes a shared, content-addressed script store across zones.
- **Deliberately not built:** a script archive; virtual time at C0; any interaction with pages (forms, consent, challenges). **Does not change:** static-first, renders as observations, the gateway as the only HTTP client, honest identity.

### §IV.5.11 Observability & evaluation

- **Metrics** (REQ-C5-20): per pool and zone, the service-time distribution, memory and CPU per context, network requests and bytes per render, cache hit rate, settle outcomes, crash and challenge rates; render volume against `render_fraction` with the 1.25× alarm and per-host attribution (REQ-B2-07); queue age; cross-zone share; `head_mode_flip`; `LIVE_RENDER_SKIPPED` rate; firewall drop counters on render nodes; `template_pred_hit_rate`, `template_pred_miss{host_key, shape}`, `render_direct_share_new_urls` and static fetch attempts saved per day (REQ-X10-04). The worksheet rows `render_service_s`, `render_ctx_mem_gib`, `render_ctx_vcpu`, `render_extra_bytes` and `render_net_requests` are updated from them.
- **SLIs:** renders sit inside L1i's acquisition hop and L4 for live renders (§III.5); C5 owns no lane of its own.
- **K1 gate:** render profiles, browser builds, blocklists and settle policies are class X artefacts: a CT-345 record of class X plus CT-354 template-drift verdicts on the shadow output (ADR-065 item 4; REQ-C5-23).

### §IV.5.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-C5-01 | S0 | trace audit → no render without a static observation of the same or older `g` | deterministic | L4 |
| REQ-C5-02 | S0 | a fixture per refusal → no browser session | deterministic | L1 |
| REQ-C5-03 | S8 (sim S0) | replay of logged decisions → reproduced; Λ step → volume within ±10% | deterministic | L3 |
| REQ-C5-04 | S0 | coverage report → paired records per template | agentic | L6 |
| REQ-C5-05 | S0 | schema validation; duplicate render → two observations, no INV-2 artifact | deterministic | L1 |
| REQ-C5-06 | S0 | C5-FD-10 → rendered head kept | deterministic | L4 |
| REQ-C5-07 | S0 | attempt log → no document request for ≤ 10 min escalations | deterministic | L4 |
| REQ-C5-08 | S0 | fixture render → every request in CT-095 or the cache log | deterministic | L4 |
| REQ-C5-09 | S0 | C5-FD-3 → render-node firewall shows only drops | deterministic | L4 |
| REQ-C5-10 | S0 | fixture page → each class handled; over-cap → `grant_exhausted` | deterministic | L1 |
| REQ-C5-11 | S0 | robots-disallowed script → not fetched, counted; host counters include subresources | deterministic | L4 |
| REQ-C5-12 | S0 | config audit; C5-FD-4 | deterministic + agentic | L4 |
| REQ-C5-13 | S8 (sim S0) | placement audit; cross-tenant leakage test | deterministic | L3, L4 |
| REQ-C5-14 | S0 | C5-FD-2 → 10 s cap; settle distribution exported | deterministic | L4 |
| REQ-C5-15 | S0 | C5-FD-1 and cap fixtures → typed outcomes | deterministic | L4 |
| REQ-C5-16 | S0 | shadow-DOM fixture → content in D1's extraction; screenshots ≤ sample rate | deterministic | L4 |
| REQ-C5-17 | S0 | echo fixture → `navigator.userAgent` and `navigator.webdriver` as sent; config audit | deterministic | L4 |
| REQ-C5-18 | S0 | C5-FD-5; 402 fixture → `payment_required_402`, no escalation | deterministic | L1 |
| REQ-C5-19 | S0 | concurrent-overspend test; C5-FD-6 | deterministic | L3 |
| REQ-C5-20 | S0 | dashboard; worksheet rows cite measurements at X1 | agentic | L7 |
| REQ-C5-21 | S8 (sim S0) | placement metric → cross-zone share reported, alarmed > 2% | deterministic | L3 |
| REQ-C5-22 | S0 | deadline test (C5-FD-11) → `LIVE_RENDER_SKIPPED` below p75 + 0.5 s | deterministic | L4 |
| REQ-C5-23 | S0 | release record per change → gate result attached | agentic | L6 |
| REQ-C5-24 | S0 | X4 v0 stage → REQ-C5-08, 09, 12, 17 tests pass | deterministic | L1–L4 |
| REQ-X10-04 | S0 | C5-FD-12 → shape suspended within 100 predictions; trace audit → no D1 output references a predicted template; REQ-C5-01 audit passes | deterministic | L3, L4 |

**Part XIII walks exercising §IV.5:** walk (a) variant V3 (render) under REQ-X1-01's per-hop stamps (§XIII.0, §XIII.1).

**Hardening hook** (`61_X4` §5.5 C5 row; §XV.3): *day-one hook* the grant and outcome contracts, Λ_render, the fail-closed network · *configured off at v0* posteriors, the zonal cache, the interactive pool · *simulation proof* render-budget exhaustion and the coupled 429 decrease (REQ-X2-07, §IV.3) · *cashed in* S8.

### §IV.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-082, 2026-11-29): Contents handles JavaScript-rendered pages, PDFs and complex layouts automatically.
> - **DISCLOSED** (CL-355, 2026-03-23): evaluation gold pages are rendered in a managed cloud browser, screenshotted and read with the DOM.
> - **UNKNOWN** (`19_C5` F13, 2026-11-29): the render classifier, fleet, isolation and settle policy.

## §IV.6 On-demand (live) fetch

### §IV.6.1 Problem & product contract

- **In scope:** the `/contents` freshness rows that need a fetch (B1 D10 rows 1–12 and 18–19) and the Search live rows through H2's `LiveFetch`; fetching through the user-fetch identity only; deadline-bounded, coalesced flights at the owner cell; subpage expansion; per-team quotas and per-host fairness; write-back as an observation gated by the ADR-002 predicate; the deny check at admission and response; stale-miss and live-changed signals.
- **Out of scope:** how bytes are fetched (§IV.4), robots and host numbers (§IV.3), rendering (§IV.5), extraction (§V.1), heads and payload storage (§VI.1), request admission and QPS limits (§XI.1), the wire fields (§I.6.2), Snapshot rows (§I.6.9).
- **Assumptions:** `contents_cache_hit` = 0.85 (E5); the head store answers in the cached-path budget; read regions egress locally (INV-10); the read-region and ZDR rules of ADR-002.
- **The hard part:** a hot URL requested by fifty agents at once, with different deadlines and a slow origin, has to cost the origin about one fetch, never stall every caller, and never let one tenant's view of the page become everyone's.

C6 implements the Contents state machine (§I.3.7, §I.6.2; REQ-B1-19, REQ-B1-39, REQ-B1-40) and the live replacement step of Search (§I.6.1).

### §IV.6.2 Requirements

**Functional.**

- **REQ-C6-02 (MUST)** `stage: S0 (HIPAA clause at S7)` C6 implements B1 D10 rows 1–12 and 18–19 with exact `statuses[]` values, and the Search live rows through H2's `LiveFetch`. Under `compliance: hipaa`, an omitted `maxAgeHours` on `/contents` behaves as `-1`. *Acceptance:* the 19-row conformance suite plus a HIPAA omitted-miss test returning `CONTENT_NOT_CACHED`. *(source: `20_C6`; ADR-072)*
  - *Ratified by ADR-072 item 2:* the HIPAA omitted-`maxAgeHours` rule stands as written.
  - *Stage split (O4-consistency-5):* the 19-row conformance suite is the S0 acceptance. The HIPAA omitted-miss test needs `compliance: hipaa`, a C3 item (SC-032), so it runs at S7.
- **REQ-C6-01 (MUST)** `stage: S0` Live URLs route to a flight shard on the cell that owns `vbucket(url)` (home region) or to the region's `url_key` shard (read regions). No other component starts user-identity fetches. *Acceptance:* the gateway attempt log shows every `user_page` permit minted by a C6 shard; a front-only deployment cannot reach the gateway. *(source: `20_C6`)*
- **REQ-C6-07 (MUST)** `stage: S0` Resolution order is deny → view shape → head → recent-live → flight → new flight. View shapes (b), (c) and entity pages never trigger a web fetch. *Acceptance:* trace order checks; a render-on-request URL with `0` shows no gateway attempt. *(source: `20_C6`)*
- **REQ-C6-03 (MUST)** `stage: S0 (cross-region clause at S5; tenant-private clause at S7)` Flights are keyed by `(url_key@p, profile)`, with profile = {region, retention, tenant scope, render mode, fetch class}. No join crosses profiles. *Acceptance:* a cross-region, ZDR-vs-standard and tenant-private isolation test. *(source: `20_C6`; ADR-005)*
  - *Stage split (O4-consistency-5, O4-decomposability-4):* the profile key and the ZDR-vs-standard isolation test are S0. The cross-region case needs a second region (S5), and the tenant-private case needs C3 private corpora (S7).
  - *Tenant-private clause (`69_X9` §Spec allocation; ADR-077):* exercised by REQ-X9-26 (§XI.3): a tenant's one-shot public-URL fetch runs under the tenant fetch profile, is never coalesced across tenants and never writes a shared head.
  - *Amended by O6-e2e-crawl-1 (`69_X9` D1; §XI.3.5):* the tenant fetch profile is its own retention class: a flight under it commits no observation and no admission record to E1 and writes its bytes only to the corpus prefix; the S7 fixture also checks that the observation layer holds nothing for the fetched URL.
  - *Amended by ADR-080 item 14 (Q-47(6); O6-e2e-crawl-1; ADR-077 item 1):* instead of fetching, a tenant-profile flight may read a fresh public copy: a public head, or a recent live fetch within C6's reuse rule (ADR-005; REQ-C6-04). The read is read-only: it never writes a shared head, CT-107 or any public record (REQ-X9-26), and its bytes go only to the corpus prefix. It reads a copy and joins no flight, so no join crosses profiles. The S7 fixture adds a tenant fetch of a URL with a fresh public head and checks that no public record changed.
- **REQ-C6-04 (MUST)** `stage: S0` A `maxAgeHours: 0` result has `t_fetch ≥ t_req − 60 s`. *Acceptance:* a property test over joins, reuse and validation; L4 per-URL audit. *(source: `20_C6`; ADR-005)*
  - *Amended by ADR-005 D1:* this is a reuse bound: a copy fetched within 60 s for the same `(url_key, profile)` may serve any caller of that profile; coalescing is a mechanism, not a contract.
  - *Amended by ADR-080 item 14 (Q-49):* a tenant-profile flight may read a standard-profile recent-live copy (fetched within the 60 s bound) or a public head instead of fetching. This is a read of a copy, never a flight join, so REQ-C6-03 holds: no join crosses profiles, and the read writes no public record (REQ-X9-26).
- **REQ-C6-05 (MUST)** `stage: S0` A failed flight shares its outcome with all joiners. At most one successor flight starts per failure episode, only for transient classes, and only for joiners with ≥ `min_successor_budget` remaining. *Acceptance:* FD-C6-2 shows ≤ 2 origin requests. *(source: `20_C6`)*
  - *Clarified (O5-crawl-4; `20_C6` D2):* the transient classes are `timeout(connect | ttfb)`, `connect_fail`, `reset`, `dns_fail`, and `server_5xx` without `Retry-After`. `min_successor_budget` = 3 s (PROPOSED). The successor's joiners are the subset with that budget, and the successor's own failure is final for the request: no chain.
- **REQ-C6-06 (MUST)** `stage: S0` A flight's fetch deadline is fixed at mint. Joiners release on their own deadline without cancelling the flight. A flight with zero interest is cancelled if headers have not arrived. *Acceptance:* a mixed-deadline join test. *(source: `20_C6`)*
  - *Clarified (O5-crawl-4; `20_C6` D2):* the flight's `fetch_deadline` is the leader's remaining `T` at mint. It is immutable because the permit's deadline is (CT-090). A flight whose response headers have arrived completes within that deadline even at zero interest, so its cost becomes a write-back rather than waste.
- **REQ-C6-08 (MUST)** `stage: S0` `T` is measured from `t_req`. The request deadline is `T` + 2 s. *Acceptance:* L4 histograms; a 90 s `T` test. *(source: `20_C6`)*
- **REQ-C6-11 (SHOULD)** `stage: S0` Live-path permits carry head validators. A 304 yields a validation observation. For `0`, validators are sent only to hosts with validator reliability ≥ 0.99. *Acceptance:* FD-C6-10 plus a reliability metric in K2. *(source: `20_C6`; ADR-005)*
- **REQ-C6-12 (MUST)** `stage: S0` Every completed standard-profile flight commits exactly one observation (`dedup_key = (url_key, profile, flight_id)`) carrying the CT-C6-03 [CT-106] admission record. ZDR flights commit nothing. Flights executed outside the home region write only to the region-local cache (ADR-002 D1). *Acceptance:* duplicate-delivery and canary tests (FD-C6-9). *(source: `20_C6`; ADR-002, ADR-005)*
  - *Amended by ADR-002 D1:* every read-region execution (affinity traffic and region-loss spillover alike) writes only to the region-local cache T6, never to the home observation layer.
  - *Amended by ADR-074 §7 (Q-43(c)):* the region-local clause is folded as amended.
- **REQ-C6-13 (MUST)** `stage: S0` `shared_head` requires all nine D6 [§IV.6.7] conditions, including the crawler-identity robots allow and the quality and regression gates. `index_eligible` additionally requires independent tracking. Otherwise C6 emits only a C1 demand candidate. *Acceptance:* FD-C6-3 and FD-C6-4; a capability-URL test shows no index admission from one tenant. *(source: `20_C6`; ADR-002)*
  - *Amended by ADR-002 D3:* the predicate is the single eight-condition text of ADR-002 D3; UNKNOWN robots state admits nothing.
  - *Clarified (O5-crawl-19):* read "all nine D6 conditions" in the base text as the eight conditions of ADR-002 D3 (§IV.6.7.3). Eight is the count that binds.
- **REQ-C6-14 (MUST)** `stage: S4` — *`subpages` is scope tier C1 (`11_B1` fidelity rows).* Subpages are candidates from the start page's same-site links (depth ≤ 2), ranked by `subpageTarget`, resolved per their own freshness, and live-bounded per host by the D8 [§IV.6.7] budget. They are nested in `results[].subpages[]`, and clamping is disclosed in `extended`. *Acceptance:* a fixture site with 200 links and a 1/s limit returns ≈ 10 live subpages at the default `T`. *(source: `20_C6`; ADR-005)*
  - *Amended by ADR-005 D3:* at an unlearned default host (`cap_rate` 1/s, user rate 0.5/s, `T` = 10 s) the live subpage figure is ≈ 5–6, not ≈ 10.
- **REQ-C6-15 (MUST)** `stage: S0` Subpage fetches obey robots for the user token, falling back to `*`. User-named URLs ignore generic groups, but an explicit user-token Disallow refuses the URL. *Acceptance:* a robots matrix fixture. *(source: `20_C6`; ADR-003)*
  - *Amended by ADR-003 D2:* `named` mode covers only `customer_named` and `request_result` URLs; every job-originated URL, and any URL with missing provenance, is fetched in fail-closed `subpage` mode.
- **REQ-C6-16 (MUST)** `stage: S0` Per-team live-URL GCRA and in-flight caps apply after head resolution. Joins and reuse cost tokens. A request with no servable URL returns a request-level 429. *Acceptance:* a quota test with cached, joined and fresh URLs. *(source: `20_C6`)*
- **REQ-C6-22 (MUST)** `stage: S0` Metering bills every successful URL per content type (cache hit, join or fresh) and never a failed URL, with deterministic event ids. *Acceptance:* the 50-joiner test yields 50 metering events and one origin fetch. *(source: `20_C6`)*
- **REQ-C6-23 (MUST)** `stage: S0` C6 emits CT-C6-04 [CT-107] signals (stale miss, live changed) excluding ZDR traffic and read-region executions, under the k-tenant gate. *Acceptance:* a canary ZDR request leaves no signal. *(source: `20_C6`; ADR-002)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the exclusion clause is folded as amended.
- **REQ-C6-24 (MUST, v0)** `stage: S0` v0 runs the same keys, resolution order, admission record and 19-row behaviour in one process with C4's one cell. *Acceptance:* the X4 v0 stage runs REQ-C6-02, 04, 05, 12 and 13. *(source: `20_C6`)*
- **REQ-X2-04 (MUST)** `stage: S0` Live-fetch write-back follows ADR-002: nothing from ZDR, nothing home-bound from read-region execution, and the shared head only through the predicate. *Acceptance:* FD-C6-9's ZDR canary is absent everywhere; a read-region write attempt to the home table is refused. *(source: `59_X2`, was X2AS-04)*
- **REQ-X2-09 (MUST)** `stage: S0` C6 live escalation follows ADR-004 D5 (CT-100 policy, CT-103 p75 + 0.5 s and a free slot). *Acceptance:* a `never` template is never rendered live; a short-deadline fixture returns `LIVE_RENDER_SKIPPED`. *(source: `59_X2`, was X2AS-09)*
- **REQ-X2-10 (MUST)** `stage: S0` Observation dedup follows ADR-005 D5's per-actor table. *Acceptance:* a replayed flight commits once; a crawler retry and a user flight on one URL never collide. *(source: `59_X2`, was X2AS-10)*

**Non-functional.**

- **REQ-C6-09 (MUST)** `stage: S0` A URL whose predicted host-queue wait plus p50 fetch time exceeds the remaining deadline fails at admission with `CRAWL_LIVECRAWL_TIMEOUT`, or the N > 0 fallback. *Acceptance:* FD-C6-7. *(source: `20_C6`; ADR-004, ADR-005)*
  - *Trace:* → §IV.6.7.2; §IV.6.9 (C6-FD-7); §IV.6.11 (predicted vs actual waits).
- **REQ-C6-10 (MUST)** `stage: S0` User-class retries are ≤ 1, only for connect, reset and DNS failures, and only within budget. Live fetch is never hedged. *Acceptance:* the attempt log under fault injection. *(source: `20_C6`)*
  - *Trace:* → §IV.6.7.2; §IV.6.9 (C6-FD-2); §IV.6.11 (attempts per flight, successor rate).
- **REQ-C6-17 (SHOULD)** `stage: S8` — *DRR is configured off at v0 (`61_X4` §5.5 C6 row).* Host user queues use DRR across teams, with a per-(team, host) cap under contention. *Acceptance:* FD-C6-12. *(source: `20_C6`)*
  - *Trace:* → §IV.6.7.4; §IV.6.9 (C6-FD-12); §IV.6.11 (DRR share per team).
- **REQ-C6-18 (MUST)** `stage: S5` — *a REQ about a second region (`61_X4` §5.3); S9 at scale.* Read-region live fetches egress locally under leased per-host sub-budgets, with a stated floor (≤ 25% of the limit, ≤ 1 outstanding) when leases fail. There is no cross-region coalescing. *Acceptance:* FD-C6-8; the egress-region audit. *(source: `20_C6`; ADR-002, ADR-005)*
  - *Trace:* → §IV.6.7.4; §IV.6.9 (C6-FD-8); §IV.6.11 (floor-mode time per region, egress-region audit).
- **REQ-C6-20 (MUST)** `stage: S0` The deny check runs at admission and at response. C6 stops live fetching when its deny replica is beyond `D_max`. *Acceptance:* FD-C6-5 and FD-C6-11. *(source: `20_C6`)*
  - *Trace:* → §IV.6.7.3; §IV.6.9 (C6-FD-5, C6-FD-11); §IV.6.11 (deny-replica epoch lag).
- **REQ-C6-21 (MUST)** `stage: S0` Overload sheds per URL in the D11 [§IV.6.7] order, always with a typed per-URL outcome, never a request-level failure from C6. *Acceptance:* a surge test keeps the cached-path SLOs (`slo_contents_p99`). *(source: `20_C6`)*
  - *Trace:* → §IV.6.7.4; §IV.6.9 (C6-FD-1, C6-FD-6); §IV.6.11 (shed counts by order, `slo_contents_p99`).
- **REQ-X10-02 (MUST)** `stage: S0` The egress gateway serves `user` permits before `background` permits for dispatch, a reserved slice of connection slots (`user_conn_reserve_per_cell`) and a priority CPU lane, up to `user_class_ceiling` (10%). The controller stops minting background permits at `gateway_bg_stop_cpu` (0.85) and resumes at 0.75. In-flight background requests are never aborted. *Acceptance:* drill C6-FD-13. With background at 1.3× peak and live at peak, user-class gateway wait p99 ≤ 100 ms, background minting pauses at 85% CPU, and zero priority inversions are logged. *(source: `70_X10` D2; ADR-078 item 2)*
  - *Trace:* → §IV.6.7.4; §IV.4.6 step 4; §IV.6.9 (C6-FD-13); §IV.6.11 (`gateway_wait_ms{class}`, `bg_mint_paused{reason}`, `priority_inversions`).
- **REQ-X10-03 (MUST)** `stage: S0` K2 records `gateway_wait_ms{class, cell}` as the gateway component of lane L4. It alarms when user-class p99 exceeds `gateway_user_wait_p99_alarm_ms` (100 ms) for 5 minutes, and pages on any priority inversion (a user permit refused or expired while the same gateway admitted background work in the same 10 s window). *Acceptance:* an injected inversion pages within one window; the SLI appears in the SLO registry with lane L4. *(source: `70_X10` D2; ADR-078 item 2)*
  - *Amended by O6-e2e-crawl-6:* an inversion counts only while the user class is below `user_class_ceiling` (§IV.6.7.4 (iv)); a user permit queued or shed at the ceiling is counted in `user_ceiling_sheds`, which alarms and never pages. *Acceptance* adds an above-ceiling case to C6-FD-13: a user surge past the ceiling raises `user_ceiling_sheds` and pages nothing.
  - *Trace:* → §IV.6.7.4; §IV.6.9 (C6-FD-13); §IV.6.11 (the L4 gateway component, alarm and page).
- **REQ-C6-19 (MUST)** `stage: S0` K2 measures per region: live fetches by policy row, coalescing join and reuse distribution per URL, successor rate, predicted vs actual waits, L4 by outcome, admission-predicate reasons, and stale-fallback rate. *Acceptance:* a dashboard; B2 rows updated at X1. *(source: `20_C6`; ADR-005)*
  - *Trace:* → §IV.6.11 (the measurement set itself); §IV.6.3 (the worksheet rows it updates).

### §IV.6.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|---|
| Live fetches | 1,090/s mean | user-identity fetches (Contents misses + Search live results) | derived | flight shards on the existing cells, not a separate fleet | `H:live_fetch_per_s` · design point |
| Concurrent live fetches at peak | 5,450 | fetches in flight | derived (Little's law at 2 s) | per-cell flight tables; the recent-live tier is ≈ 1.3 GB per cell at 15 cells (`20_C6` N5) and ≈ 0.5 GB at 39 active cells (`70_X10` D1) | `H:live_fetch_concurrency_peak`; `20_C6` N5 · design point |
| User connection reserve per cell | 280 slots | ⌈2 × 5,450 ÷ 39 active cells⌉; ≈ 1.4% of the 20,000-connection node limit | derived | background never takes a reserved slot (REQ-X10-02) | `H:user_conn_reserve_per_cell` · design point |
| User class at the gateway | ≈ 0.34% of gateway requests at peak (subresources included); ceiling 10% | requests; share of a cell's gateway CPU and slots | derived (`70_X10` D2); PROPOSED ceiling | strict priority costs background almost nothing; a user surge cannot starve background | `70_X10` D2; `H:user_class_ceiling` · design point |
| Contents URLs | 4,000/s | URLs requested | derived | 85% are answered from the head | `H:contents_urls_per_s` · design point |
| Contents cache hit | 0.85 | URLs with a servable head | hypothetical | at 0.70, live fetches rise to ≈ 1,690/s (RK-066) | `H:contents_cache_hit` · design point |
| Live share of fetching | ≈ 1% mean, ≈ 1.9% peak | of fetch attempts | derived | coalescing at the owner costs nothing extra | `20_C6` N2 · design point |
| Hot URL with `maxAgeHours: 0` | 20 requests/s → 1 fetch per 60 s | one URL | derived | a 1,200× cut from the reuse bound | `20_C6` N8 |
| Live subpages per default host | ≈ 5–6 within `T` = 10 s; 5.5 planned per request | subpages | derived | the subpage clamp and its disclosure | `H:subpages_per_req_effective`; ADR-005 D3 · design point |
| Write-back observations | ≈ 8.0×10⁷/day | live observations (≈ 1% of observation rows) | derived | asynchronous commit; the response never waits | `20_C6` N7 · design point |
| Reference build | 1.36/s | live fetches | derived | one process with an in-memory flight map | `H:live_fetch_per_s` · v0 |

### §IV.6.4 Interfaces / API

**Core entities.**
- Fetch profile: `{actor: user_fetch, region, retention, tenant_scope, render_mode, fetch_class}`; extraction options are not in it.
- Flight: key `(url_key@p, profile)`, state, a deadline fixed at mint, interest set, permit, outcome, flags; never persisted.
- Recent-live entry: ≤ 60 s from `t_fetch`, with negative entries on their own TTLs.
- Head-admission record (CT-106): `actor`, `flight_id`, `shared_head`, `index_eligible`, reasons; immutable observation metadata.
- Per-team live quota: GCRA state and in-flight leases per region.

**Contracts produced:** CT-104 `Resolve` (per-URL compat source, origin, `observedAt`, notices; never re-ranks), CT-105 flight protocol (`JoinOrStart`, `Release`, streamed states), CT-106 head-admission record, CT-107 live-fetch signals (stale miss, live changed; ZDR and pinned excluded; k-gated).

**Contracts consumed:** CT-108 live quota configuration from J1/J2, CT-090 and CT-091 (C6 mints `user_page` and `user_subpage` permits on the owner cell's gateway), CT-332 and CT-333 (user share, `named` or `subpage` verdicts, the crawler's `admission` verdict), CT-100 and CT-103 for live escalation (ADR-004 D5), CT-071 deny records, the head store and P-OBS (§VI.1), D1 inline extraction (§V.1), and the `url_provenance` carried by I4 and H2 (ADR-003 D2).

**Error mapping** (C4 outcome → per-URL status; the codes themselves are §I.6.2's): 404, 410 and NXDOMAIN → `CRAWL_NOT_FOUND`; other 4xx, 429 and 5xx → `CRAWL_HTTP_{n}`; hop cap → `CRAWL_HTTP_{last 3xx}`; a phase timeout → `CRAWL_TIMEOUT`; the deadline reached or predicted → `CRAWL_LIVECRAWL_TIMEOUT`; scheme or port refused → `UNSUPPORTED_URL`; private or mixed addresses, a blocking deny basis, or an explicit user-token Disallow → `SOURCE_NOT_AVAILABLE` (suppression is never disclosed); connection, TLS, DNS or decode failures → `CRAWL_UNKNOWN_ERROR`; quota exhausted → stale fallback under `N > 0`, else `LIVE_FETCH_QUOTA_EXCEEDED`.

### §IV.6.5 Data model

- **Flight** (RAM, owner flight shard): `flight_id = H(region, leader request_id, ordinal)`, key, state ∈ {`HOST_QUEUED`, `FETCHING`, `EXTRACTING`, `RENDERING`, `DONE`, `FAILED`, `CANCELLED`}, monotonic `t_created` and `fetch_deadline`, interest map (request, team, deadline, live-path flag), permit, `g`, validators used, outcome, `t_fetch`, raw and parsed handles, flags (`noindex`, `crawler_disallowed`, `requester_only`), `successor_of`.
- **Recent-live entry** (RAM, ≤ 60 s): key, `t_fetch`, outcome, digest, handles, `requester_only` and `head_admitted` flags, `obs_id`. Negative entries: not found 60 s; 5xx and timeouts 10 s; 429 until `Retry-After`; guard refusals 60 s.
- **Host user queue** (inside the gateway's host state): per-team deficit counters and FIFOs; predicted wait = position in the user DRR ÷ the user rate.
- **Committed observation** (E1): dedup by actor (ADR-005 D5) — crawler `(url_key, profile, g)`; home-region user fetch `(url_key, profile, flight_id)`, one per flight; read-region execution none (T6 only, ordered by `(region, gateway_epoch, seq)`); a flight under the tenant fetch profile (`documents:fetch`, C3) none: it commits no observation and no admission record to E1, and its bytes go only to the corpus's own prefix (`69_X9` D1: tenant ingest never passes the observation layer; §XI.3.5; O6-e2e-crawl-1).
- **Retention:** flights and recent-live entries are memory only; the observation and its admission record follow §VI.1's retention; ZDR leaves nothing, and its attempt-log record carries `host_key`, timings and outcome class only (ADR-002 D2); the tenant fetch profile leaves nothing in E1 (above).

### §IV.6.6 High-level design

**On-demand path (one URL).**
1. A stateless regional front receives the URL and routes it to the flight shard on the cell that owns `vbucket(url)` (home region) or the region's `url_key` shard (read regions).
2. Resolution order: deny check at the request's epoch → view shape (entity pages and render-on-request URLs never fetch) → content head (`cached` if the policy allows) → recent-live tier → join an in-flight flight → start a new flight under quota and host-queue prediction.
3. A new flight mints a `user_page` permit with the head's validators (for `0`, only at hosts with validator reliability ≥ 0.99) and fetches through the owner gateway under the user identity; the deadline is fixed at mint.
4. If the template policy and CT-103 allow, the flight escalates to a live render; otherwise `LIVE_RENDER_SKIPPED`.
5. D1 extracts inline with the pipeline's extractor version; the deny check runs again at response; every joiner gets the shared outcome.
6. Asynchronously, a standard-retention, home-region flight commits one observation with its admission record; `shared_head` and `index_eligible` follow the ADR-002 predicate; ZDR commits nothing, and read-region executions fill only T6.
7. C6 emits CT-107 signals (non-ZDR, home-region executions only, k-gated) and, for untracked URLs, a demand candidate to C1's gate.

**Write path.** Only step 6: write-back is a trust boundary, never a cache fill.

**Read path.** Contents and Search content requests whose URLs hit the head pay one head lookup and nothing else.

```
 front (stateless, regional) ──route by vbucket(url)──▶ owner flight shard (on the C4 cell)
   deny@E → view shape → head c (cached?) → recent-live ≤ 60 s → join flight → new flight (quota, predicted wait)
                                                                               │ user_page permit (+ validators)
                                                                               ▼
                                       owner gateway (user identity, guard, host budget) ─▶ [live render if CT-100 ∧ CT-103]
                                                                               ▼
                         inline extraction → deny re-check → shared outcome to all joiners
                                                                               ▼ async
   ZDR: nothing · read region: T6 only · home standard: one observation (flight_id) + CT-106 → head only via ADR-002 predicate
```

```mermaid
flowchart TD
  F[Regional front] -->|route by vbucket| SH[Owner flight shard]
  SH --> D{Deny check}
  D -->|blocked| SNA[SOURCE_NOT_AVAILABLE]
  D --> VS{View shape?}
  VS -->|entity or render-on-request| VR[Serve from view, no fetch]
  VS --> H{Head meets bound?}
  H -->|yes| CA[cached]
  H -->|no| RL{Recent-live within 60 s?}
  RL -->|yes| RU[reuse]
  RL -->|no| JF{Flight in progress?}
  JF -->|yes| J[join]
  JF -->|no| NF[New flight: quota, predicted wait, permit]
  NF --> GW[Owner gateway, user identity]
  GW --> EX[Inline extraction, deny re-check]
  J --> EX
  EX --> WB{Write-back}
  WB -->|ZDR| N0[nothing]
  WB -->|read region| T6[T6 only]
  WB -->|home standard| OB[One observation plus CT-106; head via predicate]
```

### §IV.6.7 Deep dives

#### §IV.6.7.1 Coalescing lives at the owner

*Discharges* REQ-C6-01 and REQ-C6-03 (with the functional REQ-C6-05, REQ-C6-06, REQ-X2-10). *Invariants:* INV-38 (one flight per key and owner; ≤ 1 successor per failure episode), INV-16. Coalescing only works where all concurrent requests for an object meet. A per-process single-flight meets only the requests on one process; the crawl cell that owns the host already sees every request to it, because the per-host budget is enforced there. So the flight table sits in the owner cell, at zero extra cost. Flights are keyed by `(url_key@p, profile)` and never join across regions, retention classes, tenant scopes, render modes or fetch classes. A failed flight shares its outcome; at most one successor starts per failure episode, only for transient classes and only for joiners with budget left; a joiner never fetches alone. This avoids both classic failure modes: a lock timeout that releases every waiter to the origin at the worst moment, and a serial waiting list that re-forms behind each failure. **Chose** owner-routed flights; **switch when** one URL's joiners exceed one node's fan-out (> 10⁴/s), then stream the shared result through a fan-out cache.

#### §IV.6.7.2 Deadlines are predicted at admission, never hedged

*Discharges* REQ-C6-09 and REQ-C6-10 (with the functional REQ-C6-04, REQ-C6-08). *Invariants:* INV-39 (`0` ⇒ `t_fetch ≥ t_req − 60 s`; `-1` never fetches), INV-8, INV-165. `T` is measured from `t_req`, and the request deadline is `T` + 2 s. A URL whose predicted host-queue wait plus p50 fetch time exceeds the remaining deadline fails at admission (or falls back stale under `N > 0`), so ten URLs on one unlearned host fail their tail fast instead of at `T`. User retries are ≤ 1, only for connect, reset and DNS failures, within budget; live fetch is never hedged, because a hedge doubles origin load exactly when the origin is slow. `0` is a reuse bound, not an age at delivery: a long `T` can deliver content fetched 90 s after `t_req` and still meet it. A 304 satisfies `0` only at validator-reliable hosts and then commits a validation observation whose `t_fetch` is the validation instant (ADR-005 D2). **Chose** fail-fast prediction; **switch when** K2 shows more than 10% of multi-URL same-host requests losing URLs to admission timeouts on hosts below the `default` ceiling (ADR-005 revisit trigger).

#### §IV.6.7.3 Write-back is a trust boundary, not a cache fill

*Discharges* REQ-C6-20 (with the functional REQ-C6-12, REQ-C6-13, REQ-C6-15, REQ-X2-04). *Invariants:* INV-40 (gated write-back), INV-4, INV-1, INV-10. A user fetch differs from a crawl in who chose the URL (a tenant, so it may be a capability URL), which policy it bypassed (generic robots groups, for `named` URLs), and what it saw (perhaps a challenge served to an unfamiliar client). A completed standard-retention, home-region flight therefore always commits one observation with its admission record (a flight under the tenant fetch profile is not standard retention and commits none, §IV.6.5), and enters the shared head only if all eight ADR-002 D3 conditions hold: standard retention and home-region execution; public tenant scope; `ok_200` or a validated 304; no noindex; the crawler identity's `Verdict(crawler, admission, url)` is ALLOW (UNKNOWN admits nothing, and C3 schedules the robots fetch); not suppressed at the deny epoch current at commit; the quality gate (no challenge, interstitial, login wall, soft-404 or error template); the regression gate (new text below 20% of a crawler head's length waits for crawler confirmation). `index_eligible` additionally needs independent tracking; otherwise C6 emits only a demand candidate to C1's gate. The deny check runs at admission and at response, and C6 stops live fetching when its deny replica is beyond `D_max` (§III.10). A live fetch can always tell its requester the truth; it tells everyone else only after the gates the crawler would have passed. **Chose** the single predicate; **switch when** K2 measures more than 5% of live fetches going to refused-head URLs on hosts the crawler may fetch (ADR-002 revisit trigger), then re-tune the quality or regression gate.

#### §IV.6.7.4 Fairness, regions and shedding

*Discharges* REQ-C6-17, REQ-C6-18 and REQ-C6-21 (with the functional REQ-C6-14, REQ-C6-16, REQ-C6-22). *Invariants:* INV-6, INV-10, INV-8, INV-165. Team quotas (GCRA plus in-flight caps) apply after head resolution, and joins and reuse cost tokens. Host user queues use DRR across teams with a per-(team, host) cap. The user rate is `min(0.5 × cap_rate, 1 / crawl_delay_user)` with one reserved token (ADR-005 D3), so at an unlearned host about 5–6 live subpages fit in `T` = 10 s, and the clamp is disclosed with `CLAMPED_VALUE`. **Inside the owner cell**, live fetch shares the gateway with background work and is protected in three places. (1) At the host, the user permit takes the reserved token ahead of background work (`17_C3` D5; ADR-005 D3). (2) Under spool pressure, background dispatch slows at 50% and background permits stop at 90%, while user permits continue within their reserved share and their payloads go straight to C6 (`18_C4` D13). (3) Live fetch is ≈ 1% of gateway page attempts (`live_fetch_per_s` 1,090 ÷ `attempts_per_s` 114,997). **Class priority at the gateway (`70_X10` D2; ADR-078 item 2; REQ-X10-02, REQ-X10-03).** Each cell's gateway has two classes: `user` (`user_page`, `user_subpage`) and `background` (page, robots, sitemap, feed, and the subresources of background renders). (i) *Dispatch:* admitted permits wait in two queues, and the `user` queue is served first, with strict priority up to the user ceiling; fairness across teams stays upstream, in the host user queues with DRR. (ii) *Connections:* `H:user_conn_reserve_per_cell` (280) slots per cell are reserved for the user class; background never takes a reserved slot, and user traffic may use free background slots. (iii) *CPU:* user-class requests run on a priority lane of the gateway's worker pool; when gateway CPU passes `gateway_bg_stop_cpu` (0.85) the controller stops minting background permits, and it resumes at `gateway_bg_resume_cpu` (0.75), the same mechanism as the 90% spool stop. In-flight background requests are never aborted, because a sent request has already loaded the origin. (iv) *Ceiling:* the user class may use at most `user_class_ceiling` (10%) of a cell's gateway CPU and connection slots; above it, user permits queue among themselves and C6 sheds in the D11 order below, so a user surge cannot starve background. The host-level reserved token is unchanged. K2 records `gateway_wait_ms{class, cell}` (gateway admission to first byte sent) as lane L4's gateway component, alarms when user-class p99 exceeds `gateway_user_wait_p99_alarm_ms` (100 ms, 1% of the default `T`) for 5 minutes on any cell, and pages on any priority inversion: a user permit refused or expired at a gateway while the user class is below `user_class_ceiling` and that gateway admitted a background permit in the same 10 s time window (INV-208; `70_X10` INV-X10-b). Sheds at the ceiling are by design (iv): they are counted as `user_ceiling_sheds` and alarm, but never page (O6-e2e-crawl-6). Admission-time deadline prediction (§IV.6.7.2) reads the user-class gateway wait as an input. Rejected: relying on the ≈ 1% mean share (a mean says nothing about saturation, which is exactly when live fetches would miss `T`); a separate user gateway fleet (breaks INV-31's single gateway per host and HD-11's single per-host account); weighted fair queueing (a weight tuned on nothing). Read regions egress locally under leased per-host `user_region` sub-budgets (≤ 10 s); if the home lease service is unreachable, a region falls back to ≤ 25% of the host's user limit and ≤ 1 outstanding request, a stated overshoot, and never routes egress through the home region. Overload is defended in order — coalescing, negative tier, predictive admission, team quota, regional concurrency limit — then shed per URL in the D11 order: subpages; Search live replacements (indexed content plus `STALE_CONTENT`); Contents `N > 0` (stale); Contents omitted without a head; Contents `0` last. A shed URL gets its fallback or `CRAWL_LIVECRAWL_TIMEOUT`, never a request-level failure. **Chose** per-URL, value-ordered shedding; **switch when** the cached-path SLO (`slo_contents_p99`) moves under a surge, then lower the regional concurrency limit.

### §IV.6.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Coalescing at the owner cell | chosen: exact, no lock, zero extra hop | fan-out beyond one node (streaming miss) | ADR-005 |
| Per-process single-flight | rejected: misses requests on other processes | never | — |
| Lock with a timeout | rejected: releases everyone to the origin at the worst moment | never | — |
| Coalescing promised in the contract | rejected: freezes a mechanism; the contract is a 60 s reuse bound | never | ADR-005 D1 |
| Always trust a 304 for `0` | rejected: static ETags would serve silent stale copies | never | ADR-005 D2 |
| Fail closed on a home partition | rejected: second-region (us-east4) Contents unavailable for every uncached URL | never | ADR-005 D4 |
| Route read-region fetches through home | rejected: violates regional egress and INV-10 | never | ADR-005 D4 |
| Write-back under HLD v1's looser predicate | rejected: challenge pages and capability URLs into shared state | never | ADR-002 |
| ZDR writes without request linkage | rejected: the observation still reveals the fetch | never | ADR-002 D2 |
| A classifier-driven live render with a 6 s median | rejected: unmeasured; replaced by CT-100 policy and CT-103 p75 + 0.5 s | — | ADR-004 D5 |
| Hedged live fetch | rejected: doubles origin load when the origin is slow | never | — |
| Strict user-class priority at the gateway with a 10% ceiling, a connection reserve and background-first shedding | chosen: protects `T` exactly when the crawl is busiest, at ≈ 0.34% of gateway requests | any priority inversion pages in production, or user wait p99 stays above 100 ms with background paused | ADR-078 |
| Rely on the ≈ 1% mean live share | rejected: says nothing about saturation | never | ADR-078 |
| A separate user-fetch gateway fleet | rejected: breaks INV-31 and the single per-host account | never | ADR-078 |
| Weighted fair queueing between the classes | rejected: a weight tuned on nothing; strict priority with a ceiling gives the same protection | measured contention the ceiling does not bound | ADR-078 |

### §IV.6.9 Failure modes & drills

| Fault | Detection (§IV.6.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| 500 concurrent `0` requests for one URL from 50 tenants | origin requests per minute; join counts | one flight; 60 s reuse; each caller metered | INV-38, INV-16 | C6-FD-1 |
| 503 with a 4 s first byte behind 30 joiners with mixed `T` | successors per episode | ≤ 1 successor for the long-`T` subset; short-`T` callers time out or fall back | INV-38, INV-8 | C6-FD-2 |
| A live fetch hits a challenge page for a URL with a good head | quality-gate rejections per host | served to the requester, flagged; head unchanged | INV-40 | C6-FD-3 |
| A noindex header on a live fetch | admission reason `noindex_header`; RM1 fast path | requester and live joiners only; suppression record inserted | INV-4 | C6-FD-4 |
| An owner removal accepted mid-flight | response-time deny re-check | `SOURCE_NOT_AVAILABLE` to all joiners; no write-back | INV-4 | C6-FD-5 |
| The owner cell crashes with ≈ 120 flights open (5,450 × 0.85 ÷ 39 active cells at peak, `20_C6` N3's form re-based on `H:crawl_cells_active`; O6-e2e-crawl-7) | stream breaks; cell lease expiry | per-URL stale fallback or timeout; new owner after Q | INV-38, INV-6 | C6-FD-6 |
| Ten URLs on one cold host at the default `T` | predicted vs actual waits | the tail fails fast at admission | INV-8 | C6-FD-7 |
| Home-region partition during second-region traffic | lease refresh failures; floor-mode timer | floor ≤ 25%, 1 outstanding; fail-fast rises | INV-10, INV-6 | C6-FD-8 |
| A ZDR team's live fetch | canary token audit | absent from history, heads, signals and logs | INV-40, INV-30 | C6-FD-9 |
| A static-ETag origin changes content under `0` validation | reliability drop on the next full fetch | host excluded from `0` validation | INV-39 | C6-FD-10 |
| Deny replica 12 min behind | epoch-lag alarm | stop live fetching; `-1` semantics only | INV-4 | C6-FD-11 |
| One tenant sends 10⁴ live URLs/s at one host | DRR share per team; quota refusals | the tenant is capped; others keep their share | INV-6 | C6-FD-12 |
| Background saturates one cell's gateway at 1.3× peak while live fetches run at peak | `gateway_wait_ms{class=user}` p99; `bg_mint_paused{reason}`; `priority_inversions` | user class served first from its reserve; background minting stops at 85% CPU and resumes at 75%; nothing in flight aborted; user wait p99 ≤ 100 ms and L4 p99 within `T`; in the above-ceiling case (user demand past `user_class_ceiling`), user permits queue and shed in the D11 order, `user_ceiling_sheds` rises and no inversion pages (O6-e2e-crawl-6) | INV-208, INV-165, INV-6 | C6-FD-13 |

### §IV.6.10 Evolution

- **v0** (≈ 1.4 live fetches/s): one process — the front plus an in-memory flight map keyed exactly as at the design point — against C4's single cell; the head read, P-OBS write-back with the admission record, the deny check, the resolution order and the 19-row behaviour; no quotas beyond J1's QPS; no subpages (C1 tier). The contracts are the design-point ones.
- **Design point:** flight shards on the 39 active home cells (`H:crawl_cells_active`; ≈ 0.5 GB recent-live tiers, `70_X10` D1), with user-class priority and the per-cell connection reserve at each gateway; read-region shards with leases and the floor; DRR fairness; render escalation; the full shedding order.
- **100×:** still ≈ 2% of a 10× crawl; flight shards scale with cells; raw bodies of the recent-live tier move to the existing local spool; a fan-out cache streams one URL's result to fronts beyond 10⁴ joiners/s.
- **Deliberately not built:** stale-while-revalidate; ZDR write-back of any kind; a cross-region coalescing layer; promising coalescing in the contract. **Does not change:** the owner as the coalescing point, predicate-gated write-back and the deadline semantics.

### §IV.6.11 Observability & evaluation

- **Metrics** (REQ-C6-19): per region, live fetches by policy row, coalescing join and reuse distribution per URL, successor rate, predicted versus actual waits, L4 by outcome, admission-predicate reasons, stale-fallback rate; validator reliability per host (REQ-C6-11); live fetches per URL among refused-head URLs (ADR-002); floor-mode time per region; deny-replica epoch lag; DRR share per team; shed counts by order.
- **SLIs:** L4 (`t_fetch − t_req` per URL, by outcome) and the cached-path `slo_contents_p99` (§III.5, §XII.2); the `0` reuse bound is a per-URL audit (REQ-C6-04). L4 gains a gateway component, `gateway_wait_ms{class, cell}` (REQ-X10-03): **alarm** when user-class p99 > 100 ms for 5 minutes on any cell; **page** on any priority inversion. Related metrics: `bg_mint_paused{reason ∈ cpu, conn_reserve, spool}`, `priority_inversions` (below the ceiling only), `user_ceiling_sheds` (an alarm, not a page; O6-e2e-crawl-6), and the user-class share against its ceiling.
- **K1 gate:** none of its own (no artefact kind in ADR-065 item 4); the quality gate inside the predicate uses D1's classification, which ships under D1's class X gate (§V.1).

### §IV.6.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-C6-01 | S0 | attempt log → every `user_page` permit minted by a C6 shard; front-only deployment cannot reach the gateway | deterministic | L4 |
| REQ-C6-02 | S0 (HIPAA clause at S7) | 19-row conformance suite (S0); HIPAA omitted miss → `CONTENT_NOT_CACHED` (S7) | deterministic | L2 |
| REQ-C6-03 | S0 (cross-region clause at S5; tenant-private clause at S7) | ZDR-vs-standard (S0), cross-region (S5) and tenant-private (S7) fixtures → no join across profiles; a tenant read of a fresh public copy writes no public record (ADR-080 item 14) | deterministic | L3 |
| REQ-C6-04 | S0 | property test over joins, reuse and validation → `t_fetch ≥ t_req − 60 s`; L4 audit | deterministic | L1, L3 |
| REQ-C6-05 | S0 | C6-FD-2 → ≤ 2 origin requests | deterministic | L3 |
| REQ-C6-06 | S0 | mixed-deadline join test → joiners release, flight continues; zero-interest flight cancelled before headers | deterministic | L3 |
| REQ-C6-07 | S0 | trace order checks; render-on-request URL with `0` → no gateway attempt | deterministic | L4 |
| REQ-C6-08 | S0 | L4 histograms; a 90 s `T` test | deterministic | L4 |
| REQ-C6-09 | S0 | C6-FD-7 → tail fails at admission | deterministic | L3 |
| REQ-C6-10 | S0 | attempt log under fault injection → ≤ 1 retry, no hedge | deterministic | L3 |
| REQ-C6-11 | S0 | C6-FD-10; reliability metric present | deterministic | L4 |
| REQ-C6-12 | S0 | duplicate-delivery and canary tests (C6-FD-9) → one observation; ZDR nothing | deterministic | L3, L4 |
| REQ-C6-13 | S0 | C6-FD-3, C6-FD-4; capability-URL test → no index admission from one tenant | deterministic | L4 |
| REQ-C6-14 | S4 | 200-link fixture site at 1/s → the clamp holds and is disclosed | deterministic | L4 |
| REQ-C6-15 | S0 | robots matrix fixture → verdicts per mode | deterministic | L1 |
| REQ-C6-16 | S0 | quota test with cached, joined and fresh URLs; no servable URL → request-level 429 | deterministic | L4 |
| REQ-C6-17 | S8 | C6-FD-12 → others keep their share | deterministic | L3 |
| REQ-C6-18 | S5 | C6-FD-8; egress-region audit → local egress, floor honoured | deterministic | L3, L7 |
| REQ-C6-19 | S0 | dashboard; B2 rows updated at X1 | agentic | L7 |
| REQ-C6-20 | S0 | C6-FD-5, C6-FD-11 → fail closed | deterministic | L3 |
| REQ-C6-21 | S0 | surge test → cached-path SLO kept | agentic | L7 |
| REQ-C6-22 | S0 | 50-joiner test → 50 metering events, one origin fetch | deterministic | L4 |
| REQ-C6-23 | S0 | ZDR canary → no signal | deterministic | L4 |
| REQ-C6-24 | S0 | X4 v0 stage → REQ-C6-02, 04, 05, 12, 13 tests pass | deterministic | L1–L4 |
| REQ-X2-04 | S0 | C6-FD-9 canary absent everywhere; read-region write to the home table → refused | deterministic | L3, L4 |
| REQ-X2-09 | S0 | `never` template → never rendered live; short deadline → `LIVE_RENDER_SKIPPED` | deterministic | L4 |
| REQ-X2-10 | S0 | replayed flight → commits once; crawler retry and user flight → never collide | deterministic | L3 |
| REQ-X10-02 | S0 | C6-FD-13 (background 1.3× peak, live at peak) → user wait p99 ≤ 100 ms; minting pauses at 85% CPU; zero inversions | deterministic | L3 |
| REQ-X10-03 | S0 | injected inversion → page within one time window; SLI in the SLO registry with lane L4 | deterministic | L3, L0 |

**Part XIII walks exercising §IV.6:** REQ-X1c-04 (job-originated live fetch in `subpage` mode, §XIII.3), REQ-X1c-10 (cancel propagation cancels C6 fetches, §XIII.3) and REQ-X1-01 (walk (a) variant V5 stamps, §XIII.0).

**Hardening hook** (`61_X4` §5.5 C6 row; §XV.3): *day-one hook* the flight key, the head-admission record, the SSRF guard per hop · *configured off at v0* flight shards, read-region shards, DRR · *simulation proof* coalescing within a region and never across two simulated regions (REQ-B1-19) · *cashed in* S5, S8.

### §IV.6.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-020, CL-356, OpenAPI as of 2026-11-29): four `maxAgeHours` regimes, a stale fallback only for positive values, 60 s reuse for `0`, `livecrawlTimeout` default 10 s and ≤ 90 s, per-URL statuses.
> - **DOCUMENTED** (CL-357, 2026-11-29): 0–100 subpages, "may be limited by system constraints".
> - **UNKNOWN** (`20_C6` F4, 2026-11-29): coalescing placement, write-back rules, live quotas, the subpage clamp and how ZDR interacts with caching.
