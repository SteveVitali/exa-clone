# 58_X1a — Walkthrough (a): one URL from discovery to a cited search result

**Stream:** X (cross-stream convergence, W4 → G2)
**Ledger rows covered:** X1, walkthrough (a) "one URL from discovery to a cited search result"
**Researched:** 2026-11-30 (program files read 2026-11-30T05:07Z–05:22Z; written from 2026-11-30T05:22:48Z)
**Author:** X1 walkthrough worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`); common brief v3; effort xhigh (Q-24)
**Depends on notes:** frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1: §4.1–§4.3 hop ids W1–W7 and R1–R9, §6, §7; frozen by Q-38); syntheses Y3, Y4, Y5, Y7, Y8, Y10, Y11 (§4.1, §5, §6 and §9.3 of each); notes read by section: `15_C1` (§3–§5, D2, D6, D9, D11), `16_C2` (§3–§5, D5–D7, §7.5), `17_C3` (through Y3 §4.6 and §5), `18_C4` (Verdict, §4 header allow-list), `21_D1` (§5 IR head and links), `23_D3` (§4 CT-D3-01/02, §6 per-doc path, §7.3 election, §7.9 planner), `24_E1` (§3 identity table, D6, D7), `25_E2` (§3 derivation DAG, D9, D10), `27_E4` (§2 edge register, D6, D7, D9), `39_G5` (§1.3, D2, D3, D6, D8), `35_G1` (D8, D9 and drill 8), `44_H5` (Verdict 7, §1.4 budget, D14), `46_I1` (Verdict, §1.4, §3), `53_K2` (§5.4 URL dossier), `54_K3` (D5), `14_B3` (D1 identity table, D3 lanes, D11 §8), `11_B1` (§4.1 response shape, D10 clock table, §4.4 Answer response), `12_B4` (QC-07 rows); registers `contracts.md`, `conflicts.md`, `invariants.md`, `open-questions.md`, `design-inputs.md`, `risks.md`; ledger §Q (Q-7, Q-37, Q-38, Q-39, Q-41).
**Confidence overall:** medium-high. Every hop below cites a note section read in this run, and every "no note specifies" claim was checked by searching `docs/design`, `docs/research` and `docs/synthesis` for the relevant terms. Every timing and capacity figure is the notes' PROPOSED E5 design-point value (Q-23), so the composition is sound but the numbers stay unmeasured.

> **How to read this note.** It is a design composition (E5) over the program's notes. It adds no external facts, and no web source was read. §0 fixes the scenario and the rulings applied. §1 is the walk on one diagram. §2 walks 30 hops in time order. For each hop it names the component and owning note, the contract crossed, the identifiers carried, the invariants upheld, the timing and capacity, the most likely failure and how it is handled, and the items met. §3 rolls up the timing and capacity. §4 covers the variants. §5 lists the items already registered or ruled, which this note cites and does not re-log. §6 states the **seven new items** (X1a-G-1…7) in finding format. §7 cross-checks the walk against K2's URL dossier. The four required closing sections follow. Ids: `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-` are register ids. `Y3-X11`, `Y4 §9.3 N8`, `Y8 §9.3 X-2` and similar are items already logged in an L2 synthesis but not yet folded into the conflicts register. They count as already logged and are cited, not re-logged. Language-neutral throughout (Q-7).

---

## Verdict

1. **The walk completes on the HLD v1 frame, and three of its edges have no owner.** One URL goes from discovery to a cited `/search` result and an `/answer` citation in **30 hops**: 19 on the write side and 11 on the read and citation side. Every hop has an owning note and a named contract, except three edges that the producer and consumer notes each assume and no note transports or specifies. They are D1's outlinks to C1's intake (**X1a-G-3**), a parse-time meta-robots `noindex` to the removal service (**X1a-G-5**), and the D3 admission verdict that gates embedding (**X1a-G-2**).
2. **Discovery → searchable composes to ≈ 4 min p50 for a fast-path news URL**, made of LD2 ≤ 2 min (`15_C1` D11) plus L1i ≈ 115 s (`27_E4` D6). Within that, content-visible (L1c) takes ≈ 15 s, and the HLD v1 targets are L1i p50 ≤ 5 min and p99 ≤ 30 min (`14_B3` D3). An **ordinary link-discovered URL has no first-fetch target**: at most 25% of new URLs can be fetched on their discovery day (`15_C1` N8). The rule that ranks which ones get fetched is not specified anywhere (**X1a-G-1**).
3. **The release cadence Δ dominates L1i, not the pipeline.** Of the ≈ 115 s p50, Δ/2 + build + activation take ≈ 80 s (`27_E4` D6). But G5 and E4 book the publish segment into different budget lines with different activation figures (**X1a-G-6**), and E4's hop table omits D3's ≈ 10 s selection step (Y4 §9.3 N8, sharpened by X1a-G-2).
4. **Identity is the walk's spine.** The chain is `raw_url → norm_url@p → url_key → g → obs_id → (doc_key, obs_id) → cluster → Search id → cite_id`, and two links in it are contested. `doc_key` has two definitions, and the walk cannot apply one of them at the moment the row is written (**X1a-G-4**). The public `id` stays under CF-074 / OQ-115.
5. **The read path is fully specified.** The read-set token (CT-065) binds one `{region, R, K_R, C, E, M}`. The deny set runs before every cut and again at hydration (CT-071, INV-4). The token makes the result explainable by replay (INV-5), and K2's URL dossier (CT-355) walks the same stage order as this note (§7). The registered ordering fix (Y8 §9.3 X-2: cache, then bind, then classify) is the only R-hop correction.
6. **Citation is attribution under one read set.** `/answer` cites only items in the request's own `ContextPack`, and every factual statement is verified before it is delivered (INV-127, INV-128; `46_I1` Verdict 3–5). One gate has no consumer: an express `ai-use=n` reservation must keep a page *out of* the pack while leaving it in Search, and no serving note reads it (Y3-X11; OQ-349 open; `54_K3` D5 assigns H5 and I1 as readers).
7. **Rulings applied.**
   - Q-39(a) changes the verdict at the politeness hop: it is never more permissive than `*` (INV-187).
   - Q-39(c) sets the T2 variant's dense recall floor at 0.90 under K1 slice gates.
   - Q-39(d) raises a minor entity-join gap (**X1a-G-7**).
   - Q-39(b) touches the gateway hop only through the key directory.
   - Q-41(f)'s working defaults stand for removal across regions (Y11 §9.3 X-1).
   - Q-41(c): numbers lead with worksheet values.
8. **Counts.** 7 new items: 0 blockers, 5 major, 2 minor. About 75 registered or synthesis-logged items were met on the walk and are cited in §5.

---

## 0. Scenario, frame and assumptions

**Frame (Q-38).** HLD v1 is frozen. Hop labels W1–W7 (write path), R1–R9 (read path), O1–O9 (on-demand) and E1–E8 (entity) are `Y2` §4.3's. The lanes are `14_B3` D3's (Q-38 C8) plus the decompositions LD1, LD2 (`15_C1` D11) and LR1 (`16_C2` D7). Registering those three is itself a logged item (Y3-X4).

**The URL.** `https://news.example.org/2026/11/30/widget-recall?utm_source=rss` is a news article on an established, already-tracked news host. Its robots file is cached and it has a host profile. It appears in two places:
- (i) the host's news sitemap, which C1 polls (`source_class = sitemap`, the fast path, `15_C1` §5);
- (ii) as an outlink on the host's section front, which a T0 refresh fetches minutes later (`source_class = link`).

Both candidates merge into one registry row (§2 hop 2). `utm_source` is on p₀'s global strip list (`15_C1` D2 rule 6), so `norm_url = https://news.example.org/2026/11/30/widget-recall`.

**The reader.** An agent in the home (primary) region calls:
- `POST /search` with `type: auto`, query "widget recall announced today", `numResults: 10` and `contents.highlights`;
- then `POST /answer` (alias `standard`) on the same question.

The query is class QC-07 (recency/news) with a time facet (`12_B4` taxonomy table, row QC-07).

**Assumptions** (no operator ruling needed; each is the notes' own default):
- **A1** The page is static HTML with sufficient main content, so there is no render escalation. §4 covers the render variant.
- **A2** The page carries no `noindex`, no `search=n` and no `ai-use=n`. §4 covers these variants, and X1a-G-5 the meta-tag case.
- **A3** D3's probation rule places a new article from a trusted news host directly in **T0** (`23_D3` §7.9 "news from trusted hosts can enter T0 directly"). §4 gives the T2 long-tail variant.
- **A4** The serving region is the home region. §4 gives the EU reader.
- **A5** The tenant is not ZDR, so the impression feeds demand aggregates (CT-245 → CT-088).
- **A6** Steady state. No pressure-register level above GREEN (`27_E4` D7).

**Rulings applied:** Q-38 (frame); Q-39(a)–(d); Q-41(c) (lead with worksheet values) and (f) (W3 working defaults stand for X2); Q-7 (no technologies named); Q-37 (public-readiness rules; repo-relative paths only).

---

## 1. The walk on one page

```mermaid
sequenceDiagram
  autonumber
  participant SRC as "Publisher host"
  participant C1 as "C1 frontier"
  participant C2 as "C2 scheduler"
  participant C3 as "C3 politeness"
  participant C4 as "C4 cell and gateway"
  participant E1 as "E1 observation layer"
  participant DP as "E2 E4 dataflow and D1 D2"
  participant D3 as "D3 selection"
  participant E3 as "E3 write pool and G2"
  participant G5 as "G5 publisher and replicas"
  participant GW as "J1 gateway"
  participant RP as "H1 to H5 read path"
  participant I1 as "I1 synthesis"
  participant AG as "Agent client"
  SRC->>C1: "news sitemap entry and hub outlink as UrlCandidate CT-077"
  C1->>C1: "normalise p0, url_key, exact seen-test, budget gate, registry CT-078"
  C1->>C2: "registry change feed, fast-path new URL"
  C2->>C1: "schedule fields CT-084, crawl_class and lane_hint CT-089"
  C3->>C1: "HostPolicy CT-332 and readiness CT-335"
  C1->>C4: "GetReady CT-079, checkout TTL 120 s"
  C4->>C3: "Verdict CT-333 at permit minting, never more permissive than star"
  C4->>SRC: "GET via gateway, permit CT-090, generation g"
  SRC-->>C4: "200 text/html"
  C4->>E1: "FetchOutcome CT-092 into P-OBS"
  E1-->>C4: "ack after commit, ObservationCommitted CT-074"
  E1->>DP: "doorbell CT-149, work descriptor CT-135"
  DP->>DP: "G-CPU D1 D2 passages lexical, docs append, content head, FC-1"
  DP->>D3: "selection features, dedup, value prior"
  D3-->>DP: "SelectionVerdict CT-122 tier T0 probation"
  DP->>E3: "embed via CT-016, DocEmbedding CT-306"
  E3-->>DP: "column patch, completion CT-138"
  DP->>G5: "cut V_n, P1 to P5, manifest CT-066"
  G5->>G5: "stage, verify, self-test, activate CT-075"
  Note over SRC,G5: "L1i about 115 s p50 from t_fetch to t_act"
  AG->>GW: "POST /search CT-027"
  GW->>RP: "AdmissionContext CT-287 and TenantContext CT-290"
  RP->>G5: "bind read set CT-065, shard RPCs CT-222"
  G5-->>RP: "lexical and dense candidates, deny applied"
  RP->>RP: "fuse, rerank on content by obs_id, hydrate, highlights"
  RP-->>AG: "results with id, url, highlights, x-P-release token"
  AG->>GW: "POST /answer CT-031"
  GW->>RP: "same plan, ContextPack CT-242"
  RP->>I1: "SynthesizeRequest CT-246"
  I1->>I1: "GroundingVerifier CT-247 per statement"
  I1-->>AG: "answer with citations including the article"
  RP->>C2: "impression feed CT-245 into ServedDocAggregate CT-088"
```

---

## 2. The walk, hop by hop

Each hop lists: **Component · owner**, **Contract(s)**, **Identifiers carried**, **Invariants**, **Timing · capacity** (the design point, worksheet ids in backticks where the notes give them), **Most likely failure → handling**, and **Items** (registered or synthesis-logged items cited; new items in bold).

### Phase A — Discovery, frontier and scheduling (HLD W1, upstream of W2)

#### Hop 1 — The URL becomes a candidate
- **Component · owner:** C1 intake (`15_C1` §5). It has two producers. The first is C1's own news-sitemap poller. The second is D1's `outlinks[]` from the section-front observation (`21_D1` §5: "also feeds C1 discovery").
- **Contracts:** CT-077 `UrlCandidate`. For the outlink producer, **no transport contract exists** (**X1a-G-3**).
- **Identifiers:**
  - `raw_url` and `source_class ∈ {sitemap, link}`;
  - `source_ref`: the poll id, or the hub observation's `obs_id`;
  - `referring_host_key`;
  - hints `{news_pub, lastmod, link_zone}`;
  - `scope = public`.
- **Invariants:** INV-16 (an idempotent effect over at-least-once delivery), INV-26 (no silent URL loss: recorded or counted under a named reason).
- **Timing · capacity:**
  - link occurrences ≈ 3.46×10⁶/s mean, 4.5×10⁶/s peak (`15_C1` N2);
  - news sitemaps hold ≤ 1,000 entries over two days and are polled every few minutes with conditional GET (`15_C1` §7.4);
  - LD1 (publication → discovered) is reported, not an SLO (`15_C1` D11).
- **Most likely failure → handling:** a poller stall. LD1 holds, LD2 rises for the `sitemap` class, and the alarm fires on the poller (`15_C1` D11). A malformed or over-length URL is rejected with a counted reason (INV-26).
- **Items:** **X1a-G-3**; Y3-X4 (new lanes and clocks must be registered).

#### Hop 2 — Normalise, key, seen-test, admit
- **Component · owner:** C1 vbucket owner (`15_C1` §5 write path, D1–D6).
- **Contracts:** CT-081 (normalisation policy `p`), CT-078 (URL registry and its change feed), CT-080 (alias edges), CT-082 (host/domain record carrying `B_d`).
- **Identifiers:**
  - `norm_url@p`;
  - `url_key = trunc128(H(norm_url))`;
  - `host_key` and `domain_key`;
  - `vbucket = H(domain_key) mod 4,096`;
  - registry fields `t_disc_first`, `src_mask` (sitemap ∨ link), `best_src_trust` and `ref_domains_sketch`.
- **Invariants:**
  - INV-27 (policy-versioned identity; `norm(norm(u)) = norm(u)`);
  - INV-26;
  - INV-12, INV-16 (a batch is acknowledged only after the registry delta and the key-index update commit together under the lease epoch, with an `op_id`);
  - INV-13 (a monotone state machine).
- **Timing · capacity:**
  - exact key-index lookups ≈ 3.5×10⁵/s after the LRU (`15_C1` N4);
  - new tracked URLs ≈ 9.9×10⁹/day (N6);
  - exact URL-seen index 48 TB per copy, 18 KV nodes (N10);
  - the fast path for a definite-new, high-trust URL inserts it and offers it to C2 "at once" (`15_C1` §5).
- **Most likely failure → handling:** the domain's admission budget `B_d = B₀ + β·log2(1 + r_d)·y_d` is exhausted. The candidate is **deferred** into a backoff tier, never dropped (`15_C1` D6). A sitemap with an accurate history bypasses pattern quarantine for in-scope URLs.
- **Items:** CF-051 (`canonical_url` vs `norm_url` naming); CF-052 (B2 omits the exact seen store: 12 → 18 KV nodes).

#### Hop 3 — Schedule the first fetch
- **Component · owner:** C2 scheduler (`16_C2` §5, D6, D7).
- **Contracts:** CT-084 (schedule fields, single writer C2), CT-087 (budget plan and class ledger), CT-089 (`crawl_class`, `sched_reason`, `lane_hint`), CT-085 (change-and-value model). Demand enters through CT-018 / CT-088.
- **Identifiers:** `next_due` (`t_due` clock), `priority`, `crawl_class`, `lane_hint`, `sched_reason`, `sched_gen` and `owner_epoch`.
- **Invariants:** INV-28 (budget conservation per class), INV-12/INV-16 (a schedule write applies only if `sched_gen` is greater and the epoch is current), INV-30 (aggregate-only demand).
- **Timing · capacity:**
  - discovery fetches 2.5×10⁹/day (`discovery_fetch_per_day`), split 5% hubs/feeds/sitemaps · 5% verified push · 10% re-tests · 10% exploration · 70% "ranked new URLs" (`15_C1` D9);
  - the discovery class has a 26% floor and a 40% ceiling of attempts, plus 5% fresh headroom = 5,529 attempts/s (`16_C2` D6, D7);
  - LD2 target p50 ≤ 2 min, p99 ≤ 15 min for fast-path classes only (`15_C1` D11).
- **Most likely failure → handling:**
  - the URL waits behind other new URLs, because at most 25% are fetchable on day one (`15_C1` N8);
  - under RED pressure, `discovery_new` is halved every 5 min, and discovery is the first class shed (`27_E4` D7).
- **Items:** **X1a-G-1** (how never-fetched URLs are ranked, and how a fast-path URL maps to `fresh` vs `discovery_new`, is unspecified); CF-055 (tier periods vs envelopes).

#### Hop 4 — Host readiness and the robots verdict
- **Component · owner:** C3, an in-cell library and the cell controller (`17_C3` via Y3 §4.6).
- **Contracts:** CT-332 `HostPolicy`, CT-335 host readiness, CT-333 `Verdict(identity, mode, url)`, CT-334 group-budget lease, CT-336 policy artefacts (`major_engine_tokens`, owned by K3 under `54_K3` D5).
- **Identifiers:**
  - `host_key` and `policy_epoch` (monotone), `valid_until` 60 s;
  - `robots{authority_key, robots_obs_id, ruleset_digest, expires_at}`;
  - `matched_token` and `policy_version`.
- **Invariants:**
  - INV-165 (politeness bound);
  - INV-166 (an UNKNOWN robots state never admits a background fetch);
  - INV-167 (verdict provenance travels into the observation);
  - INV-168 (monotone-down signals);
  - **INV-187 under Q-39(a)**: the own-token group governs if present; otherwise `*` governs, plus any stricter first-major-engine restriction. The verdict is never more permissive than `*` (`54_K3` D5).
- **Timing · capacity:**
  - robots cache ≤ 24 h with refresh-ahead at 80%;
  - starting host rate r₀ = 1 fetch/s, burst 2, 2 outstanding;
  - ≥ 110,574 active hosts (`per_host_max_rate`, `active_hosts_min`);
  - robots fetches ≈ 579/s, ≈ 0.52% of attempts (Y3 §6.1).
- **Most likely failure → handling:**
  - the robots file returns 503 for hours: background fetching stops and nothing is marked gone (C3-FD-1);
  - an HTML-200 "robots" body with no rules is `suspect`: the last good copy is used, otherwise ALLOW at r₀ with a flag (C3-FD-2; Y3 §4.6, §7);
  - a host with `* Disallow /` and a permissive major-engine group is **not** crawled under Q-39(a) (C3-FD-3; `54_K3` D5).
- **Items:**
  - CF-187 and CF-198 (resolved by Q-39(a); X2 applies);
  - OQ-351 (AIMD constants and ceilings PROPOSED);
  - Y3-X14 (robots is a fetch class that neither the worksheet nor CT-087 itemises);
  - Y3-X13 (one counted-reason enum).

#### Hop 5 — Dispatch to the owning cell
- **Component · owner:** C1 workbench → C4 crawl cell (`15_C1` §5 dispatch; `18_C4` Verdict 1).
- **Contracts:** CT-079 `GetReady` with checkout TTL 120 s; CT-096 vbucket assignment table.
- **Identifiers:** `{host_key, items[{url_key, norm_url, crawl_class, priority, profile_hint}]}` and the assignment epoch.
- **Invariants:** INV-12 (assignment epochs are monotone), INV-13 (an outcome applies in `g` order), INV-31 (fenced single-gateway egress).
- **Timing · capacity:**
  - 110,574 attempts/s mean, 143,746/s peak (`attempts_per_s`, `attempts_per_s_peak`);
  - per vbucket ≈ 27 attempts/s (`15_C1` N11);
  - handover quiet period ≈ 33 s (`18_C4` N16).
- **Most likely failure → handling:** vbucket owner loss. On lease expiry, a higher epoch rebuilds the hot set and replays the log, and stale writes are no-ops (C1-F5, C4-FD-1). An unreturned checkout comes back after the 120 s TTL, and `g` makes the effect once.
- **Items:** Y3-X5 (fetch-node count, 11 vs 15).

### Phase B — Fetch and observation (HLD W2, W3, W7)

#### Hop 6 — Permit and egress
- **Component · owner:** C4 fetch controller and egress gateway (`18_C4` Verdict 2–4).
- **Contracts:** CT-090 fetch permit (single-use, epoch-fenced, identity-bound); CT-091 gateway fetch API; CT-094 + CT-338 identity registry and policy.
- **Identifiers:** acquisition generation `g = (assignment epoch, seq)`, reserved before dispatch; `identity_id = crawler`; the governing `(robots_obs_id, policy_version, policy_epoch)`; the pinned destination address.
- **Invariants:** INV-31, INV-32 (identity bound and signed at egress), INV-33 (every address validated and pinned at every hop), INV-37 (honest identity), INV-7 (no `t_fetch` stamp from a host skewed > 1 s).
- **Timing · capacity:**
  - 1.46×10⁵ concurrent connections at peak at 1.0 s fetch latency;
  - 15 provisioned nodes, ≈ 9,600 attempts/s per node at peak;
  - 65 Gbit/s mean inbound;
  - HTML capped at 16 MiB decoded (`18_C4` Verdict 8, 10).
- **Most likely failure → handling:** a 429/503 from the origin. The gateway reflex pauses and halves the rate, and C3 decides the recovery (CF-181 resolved; INV-168). If fetch latency drifts to 2 s, the fleet becomes connection-bound (RK-053).
- **Items:** CF-207 (`attempts_per_success` 1.25 vs 1.30); CF-056 (row-text scale).

#### Hop 7 — One outcome per checkout
- **Component · owner:** C4 (`18_C4` Verdict 9).
- **Contracts:** CT-092 `FetchOutcome`; CT-093 host feedback; CT-095 attempt log.
- **Identifiers:** dedup key `(url_key, profile, g)`; status class; header allow-list (including `X-Robots-Tag` and `Link` canonical, `18_C4` §4); body digest.
- **Invariants:** INV-1 (the outcome becomes an immutable observation), INV-16, INV-6 (every attempt is charged to its owner).
- **Timing · capacity:** ≈ 1.30 network attempts per success (E4 anchor); 88,459 successes/s (`success_per_s`).
- **Most likely failure → handling:** a slow or bombed body. The ratio guard and caps apply, and a truncated body is kept and flagged (C4-FD-4). A retry is an attempt, not an observation.
- **Items:** Y3-X8 (the CT-092 dedup key vs the user-fetch `flight_id` exception); CF-057 (digest of raw vs decoded bytes); CF-062 and CF-183 (header allow-list gaps).

#### Hop 8 — Observation commit (P-OBS)
- **Component · owner:** E1 observation layer (`24_E1` D2–D4; Y5 §4.1).
- **Contracts:**
  - CT-074 `ObservationCommitted` (a pointer to a committed version range; the version log is the authority);
  - CT-131 table commit; CT-129 blob ref;
  - CT-017 version index (upsert);
  - CT-337 `UsagePreference` on the metadata;
  - the noindex-header fast path → CT-071 (HLD W7; `27_E4` edge register).
- **Identifiers:**
  - `obs_id` (minted at acceptance);
  - payload ref `{pack_id, offset, length, codec, digest}`;
  - `t_fetch` and `t_accept`;
  - `crawl_class` and `lane_hint`;
  - robots provenance.
- **Invariants:** INV-1, INV-3 (metadata and outbox commit together), INV-13, INV-63 (an accepted observation is never dropped), INV-167.
- **Timing · capacity:**
  - E4 hop H1 fetch → accepted: 8 s p50, 15 s p99 (pack fill ≤ 10 s, PUT, group commit ≈ 1 s across S = 64 shard committers; `27_E4` D6);
  - 7.84×10⁹ observation rows/day (`obs_rows_per_day`);
  - ≈ 1,418 rows per shard-commit (CF-086).
- **Most likely failure → handling:** a committer stall. Backpressure applies, then no new permits are issued (C4-FD-7). The checkout returns after its TTL and is deduplicated by `g`.
- **Items:** CF-049 (INV-1 text: policy expiry); CF-086 (rows/s vs commits/s); CF-085 (`bud_l1_commit` spent twice); CF-058 (payload-free outcome rows); Y5 §9.3 X-1 (`history_growth_per_day`) and X-8 (P-OBS wording).

#### Hop 9 — Render escalation (not taken under A1; §4 covers the variant)
- **Component · owner:** C5 (`19_C5` via Y3 §4.1).
- **Contracts:** CT-111 `ContentInsufficiency`; CT-097…CT-099.

#### Hop 10 — Outcome applied back to the frontier and the scheduler
- **Component · owner:** C1 outcome apply and the C2 change model (`27_E4` edge register rows "obs → C1 outcome apply" and "obs → C2 change model").
- **Contracts:** CT-074 version log; CT-078 state `admitted → fetched_ok`; CT-084 rewritten.
- **Identifiers:** `(url_key, g)`; `applied_g`.
- **Invariants:** INV-13 (apply iff `g > applied_g`), INV-16.
- **Timing · capacity:** ≈ 1.1×10⁵ outcomes/s (`16_C2` §5).
- **Most likely failure → handling:** a late, reordered outcome becomes a no-op (C1-F10).
- **Items:** CF-054 (`suppressed` absorbing vs the noindex recheck; it matters only if A2 fails).

### Phase C — Processing and derivation (HLD W4)

#### Hop 11 — Doorbell, planner, work queue
- **Component · owner:** E4 transport and the E2 planner (`27_E4` D1, D5; `25_E2` D7).
- **Contracts:** CT-149 doorbell (a hint, never the authority); CT-135 work descriptor; CT-151 leased queue per (stage group, class); CT-152 pressure register.
- **Identifiers:** `work_id`, `attempt_id`, base version, row range, expected input keys, class (`fresh` from `lane_hint`).
- **Invariants:** INV-61 (a notification is never the authority), INV-16, INV-63.
- **Timing · capacity:** E4 hop H2 accepted → dispatched: 2 s p50, 10 s p99. Doorbells ≈ 128/s (Y5 §6.5).
- **Most likely failure → handling:** queue backlog. The age-based pressure register drives one admission ladder (`27_E4` D7).
- **Items:** Y5 §9.3 X-4 (priority-class vocabularies differ across E2, E3, E4, E5); CF-088 (GPU ladder ±10% vs AIMD).

#### Hop 12 — G-CPU derivations
- **Component · owner:** E2 stage group G-CPU, running D1 (`21_D1`), D2 (`22_D2`), D3's row-local fingerprints and quality, H5's `passages` (definition `44_H5`) and G1's `lexical` (`35_G1`) (`25_E2` §3 DAG).
- **Contracts:**
  - CT-109 `ContentDocument`; CT-110 `TextRendering`; CT-113 `SpanLocator`;
  - CT-115/116/117 (evidence, `DocMetadata`, `MentionSet`);
  - CT-238 `PassageUnits`; CT-298 `lexical` column;
  - CT-134/136/137 (registry, candidate output, bindings).
- **Identifiers:**
  - `artifact_key = H(definition digest, immediate input value ids)` (CF-072 resolved by `25_E2` D3);
  - `content_key`; block ids; projection hashes {main, embed, claim, dedup};
  - `t_pub` (publication clock, D2 cascade);
  - `analyzer_id`.
- **Invariants:** INV-2, INV-41 (extraction determinism), INV-42, INV-43 (locator stability), INV-44 (metadata agreement), INV-45 (date stickiness), INV-53/54/55.
- **Timing · capacity:**
  - E4 hop H3 dispatched → derived: 5 s p50, 30 s p99, including a ≤ 2 s group commit of ≈ 1,100-row batches;
  - 70,579 docs/s mean need extraction after byte-identical reuse (Y4 §6.1);
  - D1 at 25 ms/doc ≈ 1,765 vCPU, which needs a native implementation (CF-070, an X3 constraint);
  - D2 at 3 ms/doc ≈ 212 vCPU.
- **Most likely failure → handling:** a guard trips or the main content is empty. A `ContentInsufficiency` record (CT-111) goes to C5 for render escalation, and the binding state is recorded.
- **Items:** CF-082 (two materialisation vocabularies); CF-071 (text bytes per doc); CF-132 (content record = markdown + extras vs IR); Y4 §9.3 N5 (`content_extras_bytes` double count) and N7 (pre-reuse throughput).

#### Hop 13 — Docs append, content-head advance, FC-1
- **Component · owner:** the E1 docs shard committer under E2's commit authority (`25_E2` D8, D9; `24_E1` D6, D7).
- **Contracts:**
  - CT-131 append (`(doc_key, obs_id)` with its CPU columns, in one commit);
  - content pack via CT-129;
  - content-head CAS (rule W1, `14_B3` D7);
  - CT-150 keyed feed log realising FC-1 (CT-068) → F2.
- **Identifiers:** `doc_key` (**contested: X1a-G-4**), stable row id, `content_ref`, head epoch, `doc_gen`.
- **Invariants:** INV-3, INV-11, INV-51 (physical addresses stay local), INV-13 (the head moves forward only).
- **Timing · capacity:**
  - **L1c ends here**: ≈ 15 s p50 and ≈ 55 s p99 against a target of 120 s / 600 s (`27_E4` D6);
  - FC-1 ≤ 70,602 upserts/s (`25_E2` D13).
- **Most likely failure → handling:** a meta-robots `noindex` in the page head. D1 records it (`head.robots_meta`), but no edge carries it to the removal service before admission (**X1a-G-5**). Under A2 it does not arise.
- **Items:** **X1a-G-4**; **X1a-G-5**; CF-087 (FC-1 at 88,459 vs 70,602/s); CF-061 and Y3-X1 (which representation the head holds; it matters in the render variant).

#### Hop 14 — The selection verdict
- **Component · owner:** D3 per-doc streaming path (`23_D3` §6, §7.9).
- **Contracts:** CT-122 `SelectionVerdict`; CT-123 `DupCluster`; CT-125 `TierPlan`; CT-124 `HostQuality`; CT-127 policy suppression.
- **Identifiers:**
  - `verdict_gen`; `cluster_id@gen` and `canonical_doc_key`;
  - `value_score` with components; `tier_target = T0`;
  - `probation_until = +7 d`; `plan_id`.
- **Invariants:** INV-17 (exactly one tier per release), INV-47 (last servable copy), INV-48 (reversible selection), INV-49 (quota ± 1%), INV-50 (filter before collapse).
- **Timing · capacity:**
  - ≤ 10 s p50 after the D1 commit (proposed `bud_l1_select`, Y4 §6.5), **absent from E4's hop table**;
  - near-dup lookups 43,808/s mean against ≈ 41 TB of state per copy in 20 Simhash tables (Y4 §6.4);
  - admits = evictions ≈ 5×10⁸/day.
- **Most likely failure → handling:**
  - the article is a syndicated copy of an earlier version on another host. It joins that cluster as `member` or `secondary`, and the cluster canonical's URL becomes the public `id`;
  - under a GPU backlog, D3's GPU-aware admission raises θ_served, so the new doc may wait (`23_D3` §7.9).
- **Items:** **X1a-G-2**; Y4 §9.3 N8 (no `bud_l1_select` row); CF-076 (4 vs 20 Simhash tables); CF-074 / OQ-115 (Search `id` = canonical, election in D3); Y4 §9.3 N4 (three host records).

#### Hop 15 — Embedding
- **Component · owner:** G2 definitions executed on E3's write pool through E2's G-EMB stage (`36_G2`; `26_E3`; `25_E2` D9).
- **Contracts:**
  - CT-016 model gateway with the encode profile CT-307;
  - CT-305 `EmbeddingSpace`; CT-306 `DocEmbedding`/`PassageEmbedding` (T0 gets passage slots);
  - CT-141/144 model registry and model set; CT-146 batch execution (with a canary).
- **Identifiers:** `space_id`, `model_id = H(weights, tokenizer, config)`, `runtime_cert_id`, `artifact_key = H(space_id, input_digest)`.
- **Invariants:** INV-24 (no expensive work for byte-identical refreshes; this is a new doc, so the work runs), INV-57 (read isolation), INV-58 (no silent model substitution), INV-60 (canary-verified batches).
- **Timing · capacity:**
  - E4 hop H4: 20 s p50, 60 s p99, cut at hold H = 90 s, with a 5 s flush for `fresh`;
  - 20,668 docs/s embedded, 4,081 GPU-h/day ≈ 170 GPUs (`embed_gpu_h_day`);
  - the write pool is provisioned at ≈ 540 (Y5 §9.3 X-3).
- **Most likely failure → handling:** a write-pool backlog. For a T0 **insert** the vector view is optional (`39_G5` D3). Past H = 90 s the doc enters lexical-only and the stamp records `hold_expired` (`27_E4` D6). K2 alarms above 1% per hour per tier.
- **Items:** Y5 §9.3 X-5 / Y7 §9.3 X-9 / CF-089 (T0 vector required for *updates*; it does not bind this insert); Y5 §9.3 X-2, X-3 (GPU counts).

### Phase D — Build and publication (HLD W5, W6)

#### Hop 16 — Completion and the cut
- **Component · owner:** the E2 completion ranges feed the G5 coordinator's P1 (`25_E2` D13; `39_G5` D2).
- **Contracts:** CT-138 derivation completion; CT-130 table cut record (`V_n`).
- **Identifiers:** completion ranges `(V_{n−1}, V_n]` per view; `ke_cut K_n`; the deny epoch at build `E_b`.
- **Invariants:** INV-3 (output-complete at an admissible cut), INV-11 (a new version enters only when every *required* view has it), INV-65.
- **Timing · capacity:** E4 hop H5: 30 s p50 (Δ/2), 60 s p99. G5 books the same wait inside `bud_l1_publish` (**X1a-G-6**).
- **Most likely failure → handling:** an optional view is late, so the doc enters without it at H (above).
- **Items:** **X1a-G-6**; CF-085.

#### Hop 17 — Build segments
- **Component · owner:** 55 stateless G5 builders, one per tier-shard, using the G1, G3 and G4 formats (`39_G5` D2; Y7 §4.1).
- **Contracts:**
  - CT-299 `LexicalView` segment; CT-311 `VectorSegment` under CT-310 codebook;
  - CT-318 `FilterView`; CT-325 `SegmentRef`; CT-326 `ShardMap@gen`;
  - CT-304 / CT-329 statistics.
- **Identifiers:** `segment_id` (put-if-absent), shard id from 2¹⁶ hash buckets, ordinals, `codebook_id`, `analyzer_id`, `stats_gen`, `sort_key_policy`.
- **Invariants:** INV-2 (segment identity from inputs), INV-151, INV-152, INV-153 (a new rare term is indexed in the next release), INV-155 (codebook closure), INV-162.
- **Timing · capacity:**
  - build ≤ 12 s (`39_G5` §1.3);
  - 1.24×10⁶ index upserts per release;
  - new segment bytes ≈ 6.8 TB/day per copy;
  - builders ≈ 880 vCPU, ≈ 15% utilised.
- **Most likely failure → handling:** a builder task fails. It is idempotent and re-run, with the same inputs giving the same `segment_id` (INV-16).
- **Items:** CF-171 / Y7 §9.3 X-1 (ordinal order); CF-160 / Y7 X-3 (who consumes `CollectionStats`); Y7 X-12 (HLD v1 omits components). A breaking-news term absent from the daily stats generation takes df = 1, so its IDF is overstated for a day (`35_G1` drill 8). That is handled, not a gap.

#### Hop 18 — Manifest and the fenced CAS
- **Component · owner:** the G5 coordinator, leased and fenced (`39_G5` D2; `14_B3` D6 P4–P5).
- **Contracts:** CT-066 release manifest and registry (`analyzer_id`, `QueryEncoderConfig`, `codebook_id`, `model_set_id`, `renderer_version`, `selection{policy_version, plan_id}`, router-release handle); CT-356 membership change log (`op = add`, tier T0).
- **Identifiers:** release `n`, `op_id`, coordinator epoch, parent + diff.
- **Invariants:** INV-12 (forward-only, fenced), INV-3, INV-169 (kind-matched gate evidence; a data release carries manifest-checker evidence only).
- **Timing · capacity:** manifest + CAS ≤ 2 s; ≈ 42 KB of diff per release; Δ = 60 s.
- **Most likely failure → handling:** the coordinator lease expires mid-publish. The registry rejects the zombie's stale epoch, and the new coordinator re-cuts from the last published release (`39_G5` D2).
- **Items:** Y11 §9.3 X-6 (two activation-time evidence artifacts, CT-345 vs CT-354).

#### Hop 19 — Stage, verify, activate
- **Component · owner:** G5 replicas and the serving directory (`39_G5` D6, D8).
- **Contracts:** CT-075 activation report; CT-327 serving directory (in-sync set, `R_bind`); CT-154 replication stream and replicated cut (for read regions).
- **Identifiers:** `(replica, release n)` and `R_bind` per shard group.
- **Invariants:** INV-161 (residency precedes activation), INV-164 (bounded residency window), INV-10.
- **Timing · capacity:**
  - E4 hop H7: 20 s p50, 60 s p99 (G5 §1.3 says ≤ 10 s; **X1a-G-6**);
  - **L1i ≈ 115 s p50, ≈ 5–6 min steady p99** (`27_E4` D6);
  - 5 replica groups × 55 shards (3 primary + 2 EU);
  - `R_bind` = the newest release on ≥ h_min = 2 replicas per shard group.
- **Most likely failure → handling:**
  - a replica that misses T_lag = 3Δ becomes `lagging` and gets no traffic;
  - if 2 of 3 primary replicas of a group fail, the directory reports `degraded` and H2 binds with h = 1 and no hedge target (`39_G5` D6).
- **Items:** CF-178 (B3's binding text); Y8 §9.3 X-6 (h_min in the EU); Y7 X-8 (transport text); CF-193 (region concentration).

### Phase E — Query and serving (HLD R1–R9)

#### Hop 20 — Gateway (R1)
- **Component · owner:** J1 and J2 edge pipeline S0–S11 (Y10 §4.1).
- **Contracts:**
  - CT-027 `POST /search`;
  - CT-042 request identity; CT-044 / CT-226 admission;
  - CT-052 + CT-293 key directory replica; CT-290 `TenantContext`;
  - CT-053 compliance profile; CT-058 response profile; CT-287 `AdmissionContext`.
- **Identifiers:** `requestId` (≥ 128 bits), `t_req`, region, team and key ids (inside `TenantContext`), class `auto`, `maxQueueMs`, spend lease.
- **Invariants:** INV-147 (tenant confinement), INV-146 (bounded spend), INV-10, INV-6 (refuse before metering).
- **Timing · capacity:**
  - admit + parse 10 ms p50 for `auto` (`bud_auto_admit`);
  - queue bound 1,000 ms;
  - 4,000 req/s mean, 10,000 peak (`ext_req_per_s`, `ext_peak`);
  - ≈ 6 gateway nodes.
- **Most likely failure → handling:**
  - per-class admission waits ≤ `maxQueueMs`, then 429 with `Retry-After`;
  - overload sheds batch → deep → auto → lite with a 503;
  - a key in Q-39(b)'s `exposed` state is spend-clamped and still served until revoked at 1 h.
- **Items:** CF-156 (revocation bound 10 s vs 60 s); CF-157 (key format); Q-39(b) (CF-158 resolved).

#### Hop 21 — Normalise, result cache, bind the read set (R2–R3, as corrected)
- **Component · owner:** H1 S0 normalisation, then H2's cache and binding (`40_H1` D1–D2; `41_H2` §5.1, DD3).
- **Contracts:** CT-065 read-set token `{region, R, K_R, C, E, M}` (M names models and the router release); CT-327.
- **Identifiers:** `normalizedRequestKey`, `R` (this article's release or later), `E_min`, `model_set_id`.
- **Invariants:** INV-11 (one read set per request), INV-4 (`E` is never pinnable), INV-107.
- **Timing · capacity:** S0 ≈ 50 µs. Result-cache hit 10% (`result_cache_hit`; H2 lowers it to 5%).
- **Most likely failure → handling:** a cache entry made before release n would hide the article. The strict-R key prevents that: a new R is a new key.
- **Items:**
  - Y8 §9.3 X-2 (HLD v1 R2 → R3 order: cache and binding precede classification);
  - CF-126 (TTL 3,600 s vs a release-bound cache); CF-127 (bounded-staleness cache reuse; the reference's cache lifetime is undocumented, Q-51);
  - Y8 X-8 (two cache-key definitions); CF-124 (tenant scope in the key).

#### Hop 22 — Classify and route
- **Component · owner:** H1 S1–S3 under the bound `RouterRelease` (`40_H1`).
- **Contracts:** CT-061 `QueryClassification`; CT-218 `RouterRelease`; CT-062 / CT-223 plan template; CT-228 `FusionPolicy`; CT-232 `RerankPolicy`; CT-016 query encode.
- **Identifiers:** class QC-07 with a time facet (the inferred window "today" is a **soft** publication-clock prior, `40_H1` D6); plan template id; encoder `(model_id, instruction_id, dims)`.
- **Invariants:** INV-20/INV-109 (no hard constraint from inference), INV-21 (additive routing: baseline lexical + dense always present), INV-108 (encoder/view agreement), INV-107.
- **Timing · capacity:** route 5 ms and encode 15 ms of the `auto` budget; encode ≈ 0.115 GPU-ms (Y8 §6.2).
- **Most likely failure → handling:**
  - misclassification. Baseline generators stay in the plan, so the article is still reachable lexically (INV-21);
  - encoder down: an `ENCODER_DOWN` lexical-heavy plan, disclosed.
- **Items:**
  - Y8 X-1 (HLD v1 §8 "escalate the tier" vs H1's advisory `recommendedTier`; QC-07's row says "auto → deep-lite");
  - Y8 X-9 ("fresh-lane segments" vs a soft-prior variant list);
  - CF-122 (query-language filtering); CF-173 (selectivity statistics).

#### Hop 23 — Scatter to the shards (R4, R6)
- **Component · owner:** the H2 executor → G5 shard processes (`41_H2`; `35_G1`, `37_G3`, `38_G4`).
- **Contracts:**
  - CT-221 `ExecContext`;
  - CT-222 shard RPC carrying CT-300 `LexicalQuery`, CT-312 `DenseSearch`, CT-316 `FilterSpec` → CT-317 `FilterOrdinalSet`;
  - CT-304 term weights; CT-313 `CoarseProbe`;
  - CT-071 deny set before heap insertion;
  - CT-301 / CT-227 candidate lists with coverage.
- **Identifiers:** read-set token per call; remaining deadline; segment ordinals → `doc_key`; `(doc_key, obs_id)` from R's doc→obs view.
- **Invariants:** INV-150 (rank safety), INV-154 (space closure), INV-156 (filter exactness), INV-157 (deterministic shard response), INV-110 (deadline safety), INV-113 (bounded amplification), INV-4.
- **Timing · capacity:**
  - retrieve 150 ms of the `auto` budget;
  - ≈ 47 shard RPCs per execution, of which 62.6% are all on time without help (`p_all_shards_on_time`), so H2 hedges at p95 (≤ 5%);
  - 486k shard RPCs/s at peak;
  - `cpu_ms_shard_t0` 20 ms.
- **Most likely failure → handling:** late shards are fused out and disclosed as `PARTIAL_RESULTS` (CT-224). T0 is the article's tier, so it is unaffected unless its own shard is late.
- **Items:** CF-161 (score completion in T2); CF-162 (T2 IOPS); CF-163 (lexical lead rule); CF-172 / CF-174 (filter counts); Y7 §9.3 X-11 (per-shard CPU not summed).

#### Hop 24 — Fuse
- **Component · owner:** H3 (`42_H3`).
- **Contracts:** CT-227 → CT-229 `FusedCandidateList`.
- **Identifiers:** result key (entity / cluster / `doc_key`); representative; bands 0/1/2; per-generator provenance.
- **Invariants:** INV-115 (deterministic fusion), INV-116 (one result per key), INV-117 (fused scores internal), INV-50.
- **Timing · capacity:**
  - fusion arithmetic ≈ 0.1–0.3 ms, inside a 5 ms allocation;
  - weighted RRF with k = 60;
  - window W = 55, with a site cap of ⌈W/4⌉.
- **Most likely failure → handling:** a near-duplicate of the article collapses into the same cluster, and the cluster representative is returned (INV-116).
- **Items:** CF-128 (collapse after or before fusion); CF-129 (filter and deny placement); CF-134 ("window" homonym).

#### Hop 25 — Rerank (R7)
- **Component · owner:** H4 (`43_H4`), with content reads through H2's memo.
- **Contracts:** CT-129 blob read by `obs_id` (the **indexed** observation); CT-016 `score` with CT-234 pair profile; CT-233 `RankedList`.
- **Identifiers:** `obs_id`, window ids, `model_set_id`.
- **Invariants:** INV-122 (rerank reads indexed text only), INV-118 (stage monotonicity), INV-119, INV-120, INV-112 (a declared fallback only).
- **Timing · capacity:**
  - content 60 + light 40 + heavy 120 ms of the `auto` budget;
  - light cross-encoder over W = 55 at 3.05 GPU-ms, heavy over 15 at 14.6 GPU-ms (Y8 §4.1);
  - 184,179 content reads/s (`content_reads_per_s`);
  - 270 read GPUs (HLD v1) or 279 (E3).
- **Most likely failure → handling:** heavy-reranker overload. The fallback order is heavy → light → fused, each disclosed as `rerank_fallback:*`, and the heavy reranker is never hedged.
- **Items:** CF-130 / Y8 X-4 (band-1 containment owner); Y8 X-3 (H4/H5 pair geometry); Y8 X-12 (over-fetch factor); Y8 X-13 / Y5 X-2 (read GPU count).

#### Hop 26 — Hydrate, highlights, entities (R8)
- **Component · owner:** H5 (`44_H5` Verdict 7, D14).
- **Contracts:**
  - CT-240 `HydrateRequest`/`HydratedResult`;
  - CT-238 units and CT-239 window plan → CT-241 `HighlightSet`, verbatim with CT-113 locators;
  - CT-244 provenance (`extended`);
  - `entities[]` from R's entity-link view (CT-187) and F5 at `K_R` (CT-202).
- **Identifiers:** `obs_id`, `content_key`, `renderer_version`, span locators `{content_key, block_id, start, end}`, highlight model id.
- **Invariants:** INV-4 (deny re-check at the current epoch before any rendering), INV-44, INV-123/124/125 (verbatim excerpts, reproducing locators, no hidden-block text), INV-126 (≤ one L-pool batch per request).
- **Timing · capacity:**
  - ≈ 15–35 ms p50 against a 100 ms allocation;
  - BM25 prefilter ≤ 24 units/doc and ≤ 128 per request, then the light cross-encoder;
  - the `entities[]` join is a parallel branch, ≈ 10–30 ms (an H5 assumption).
- **Most likely failure → handling:**
  - the content GET misses the cache: one hedged GET is memoised from rerank;
  - the highlight scorer is unavailable: lexical highlights are used first and disclosed (`highlights_fallback:lexical`);
  - the F5 join is slow: `ke_partial` (`44_H5` D14).
- **Items:** CF-132; OQ-259 (locator offset unit); Y8 X-5 (scorer language coverage); Y8 X-11 (SLO membership of the lexical-highlight reason); CF-107 (disputed values); **X1a-G-7**.

#### Hop 27 — Respond (R9)
- **Component · owner:** the serialiser in H2, then J1 S10–S11.
- **Contracts:** the CT-027 response `results[{title, url, id, publishedDate, author, …, highlights?, entities?}]` (`11_B1` §4.1); CT-065 / CT-059 `x-<P>-release`; CT-048 / CT-224 notices; CT-043 metering; CT-245 impression feed.
- **Identifiers:**
  - `id` is the cluster canonical URL (CF-074);
  - `url` is the served URL;
  - `publishedDate` on the publication clock (`11_B1` D10 table);
  - the read-set token;
  - the metering `eventId`.
- **Invariants:** INV-5 (every field resolves through the token), INV-7 (named clocks), INV-8 (fail loud), INV-18 (`compat` wire schema).
- **Timing · capacity:** serialise 20 ms. **The `auto` total allocation is 525 ms of a 1,000 ms p50 target**, with p99 ≤ 2.5 s and a 5 s deadline (Y8 §6.2).
- **Most likely failure → handling:** schema drift in `compat`. The INV-18 validator fails loud.
- **Items:** Y8 X-7 (`score` for the legacy `neural` alias); CF-042 (error envelope shapes).

### Phase F — Citation and feedback

#### Hop 28 — The Answer plan and the context pack
- **Component · owner:** I1, a plan template inside H2 (`46_I1` Verdict 1, 7).
- **Contracts:** CT-031 `/answer`; CT-242 `ContextPack` + `resolve()`; CT-246 `SynthesizeRequest`; CT-270 LLM gateway call (I4); CT-248 alias profile.
- **Identifiers:** the read-set token (one per request); `pack_id`; `cite_id`s resolved server-side to `(doc_key, obs_id, span)`; profile `standard@v`; reservation id.
- **Invariants:** INV-128 (citations ⊆ ContextPack ⊆ hydrated results of one read set), INV-129 (no tenant instruction or page can disable citation or verification), INV-131 (untrusted content never steers), INV-6.
- **Timing · capacity:**
  - ingress, bind and classify 15 ms; retrieval to heavy rerank 390 ms; hydrate + pack 100 ms; gateway 5 ms; queue + prefill of ≈ 6.1k tokens 500 ms (`46_I1` §1.4);
  - Answer 160 req/s (Y2 §6.2 surface mix).
- **Most likely failure → handling:** an empty pack (no segment above the floor). A deterministic "no evidence found" answer is returned **without** an LLM call (`46_I1` Verdict 6).
- **Items:** Y3-X11 / OQ-349 (the `ai-use=n` exclusion from generative inputs has no consumer at H5 or I1); CF-138 (pack order for time-sensitive questions); CF-136 (REQ-H4-01 lists Answer under `auto` only).

#### Hop 29 — Verify and cite
- **Component · owner:** the I1 engine and `GroundingVerifier` (`46_I1` Verdict 3–5).
- **Contracts:** CT-247 `GroundingVerifier` (Tier 0–2 at `standard`); CT-249 / CT-250 `SynthEvent` and `SynthesisRecord`; CT-251 notice codes; `citations[{title, url, publishedDate, author, id, …}]` (`11_B1` §4.4).
- **Identifiers:** statement ids, `cite_ids[]`, verdicts, `verifier@v`.
- **Invariants:** INV-127 (no delivered factual statement without a `supported` verdict), INV-128, INV-8 (drops and repairs disclosed in `extended`).
- **Timing · capacity:**
  - the client sees TTFT ≈ 1,145 ms;
  - p50 total ≈ 1,895 ms for a 150-token answer (target p50 2 s, p99 6 s);
  - ≈ 10⁴ statement–evidence checks/s ≈ 9 busy, ≈ 37 provisioned GPUs.
- **Most likely failure → handling:** a statement is not supported by its cited segments. It is repaired once or dropped, and the status becomes `partial` with `PARTIAL_ANSWER{dropped_statements}`.
- **Items:** CF-149 (two `verify_model_*` rows); CF-150 ("statement" homonym); CF-137 (answer tokens per call); CF-135 (generated-answer caching).

#### Hop 30 — Feedback and audit
- **Component · owner:** the H5 impression feed → C2's value model; K2's dossier (`16_C2` D5, D8; `53_K2` §5.4).
- **Contracts:** CT-245 → CT-088 `ServedDocAggregate` (daily, per region, k ≥ 3 tenants, ZDR excluded); CT-355 URL dossier; CT-356 membership log; CT-156 propagation stamps.
- **Identifiers:** `doc_key`, window (UTC day), region, impression buckets.
- **Invariants:** INV-30 (aggregate-only demand; a 16× cap on µ̂/µ_prior), INV-173 (no tenant text in evaluation data), INV-176.
- **Timing · capacity:** ≈ 3.0×10⁹ demand events/day → ≈ 10⁹ aggregate rows/day (`16_C2` N11). The article's µ̂ moves the next day and shapes its T0 refresh cadence. Its tier is re-decided after the 7-day probation.
- **Most likely failure → handling:** the demand feed is down. Scheduling fails static and decays to the prior (C2-F7).
- **Items:** Y4 §9.3 N3 (`DocUtilityAggregate` vs CT-088).

---

## 3. Roll-up: timing and capacity along the walk

**Write side, steady state, home region** (p50 per hop; p99 values do not add, A6-006 via `27_E4` D6):

| Segment | Lane / hop | p50 | p99 (steady) | Source |
|---|---|---|---|---|
| publication → discovered | LD1 | reported, no SLO | — | `15_C1` D11 |
| discovered → first fetch, fast path | LD2 | ≤ 2 min (target) | ≤ 15 min (target) | `15_C1` D11 (PROPOSED) |
| discovered → first fetch, ordinary link | LD2 | **no target**; ≤ 25% fetchable on day one | — | `15_C1` N8; X1a-G-1 |
| fetch → accepted | E4 H1 (hops 7–8) | 8 s | 15 s | `27_E4` D6 |
| accepted → dispatched | H2 (hop 11) | 2 s | 10 s | `27_E4` D6 |
| G-CPU + append (**L1c ends**) | H3 (hops 12–13) | 5 s (L1c ≈ 15 s) | 30 s (L1c ≈ 55 s) | `27_E4` D6 |
| selection verdict | (hop 14) | ≤ 10 s | unstated | `23_D3` NFR-2; **not in E4's table** (Y4 N8; X1a-G-2) |
| embedding | H4 (hop 15) | 20 s (fresh 5 s flush) | 60 s, cut at H = 90 s | `27_E4` D6 |
| completion → cut | H5 (hop 16) | 30 s (Δ/2) | 60 s | `27_E4` D6; G5 books it in publish (X1a-G-6) |
| build → publish | H6 (hops 17–18) | 30 s (G5: ≤ 17 s) | 60 s | `27_E4` D6; `39_G5` §1.3 |
| activation | H7 (hop 19) | 20 s (G5: ≤ 10 s) | 60 s | X1a-G-6 |
| **crawl → retrievable** | **L1i** | **≈ 115 s** (+ ≈ 10 s select ≈ 125 s) | ≈ 5–6 min | target ≤ 5 min / ≤ 30 min (`14_B3` D3) |
| fresh class | L1i[fresh] | ≤ 120 s (target) | ≤ 300 s (target) | `27_E4` D6 |
| **discovery → retrievable, news fast path** | LD2 + L1i | **≈ 4 min** | — | composition; matches `27_E4` D6 "signal → retrievable p50 ≈ 4 min" |
| read region (EU) | + replication + activation | + ≤ 60 s p99 replication lag | activation lag p99 ≤ 60 s | `27_E4` D9; `14_B3` D6 |

**Read side, `auto` + `standard` Answer:**

| Stage | p50 allocation | Source |
|---|---|---|
| admit + bind | 10 ms | `bud_auto_*` |
| route + encode | 5 + 15 ms | `bud_auto_*` |
| retrieve (≈ 47 shard RPCs) | 150 ms | `bud_auto_*` |
| fuse + filters + deny | 5 ms | `bud_auto_*` |
| content reads + light + heavy | 60 + 40 + 120 ms | `bud_auto_*` |
| hydrate + highlights | 100 ms (≈ 15–35 ms estimate) | `bud_auto_*`; `44_H5` §1.4 |
| serialise | 20 ms | `bud_auto_*` |
| **Search `auto` total** | **525 of 1,000 ms** (p99 ≤ 2.5 s, deadline 5 s) | Y8 §6.2 |
| **Answer `standard`** | **≈ 1,895 ms** (TTFT ≈ 1,145 ms; p99 ≤ 6 s) | `46_I1` §1.4 |

**Capacity at the hops the URL crosses** (design point, worksheet values per Q-41(c); populations kept separate):
- links 3.46×10⁶/s;
- seen-test lookups 3.5×10⁵/s;
- attempts 110,574/s; successes 88,459/s;
- robots fetches ≈ 579/s;
- observation rows 7.84×10⁹/day;
- extraction 70,579 docs/s; near-dup lookups 43,808/s;
- embedded docs 20,668/s (≈ 170 GPUs);
- index upserts 1.24×10⁶ per release, one release per 60 s, 55 shards × 5 replica groups;
- external requests 4,000/s mean, 10,000/s peak; executions 4,176/s mean, 10,439/s peak;
- shard RPCs 486k/s at peak; content reads 184,179/s;
- read GPUs 270 (HLD v1) vs 279 (E3); verifier ≈ 37 GPUs.

K4's reconciled cost (≈ $8.68M/month infrastructure + $2.54M LLM, Y11 §9.3 X-11) sits beside B2's $8.25M list figure.

---

## 4. Variants (where the walk branches, and what changes)

| Variant | What changes | Contracts / invariants | Items |
|---|---|---|---|
| **V1 — Long-tail page lands in T2** (most new URLs: T2 is 90% of the served set) | hop 14: `tier_target = T2`. Hop 17: T2 postings on NVMe, page-level summaries, one vector per doc. Hop 23: the T2 dense **index-recall floor is 0.90**, guarded by K1's per-slice release gates on T2-served traffic (**Q-39(c)**). The lexical baseline is always present (INV-21). Refresh period 45 days, T_max 120 days | INV-150, INV-21, INV-174 | RK-036 (NVMe T2 vs the lite p99); Y7 X-13 (whether `lite` reaches T2: a hint adds a tier, never removes one); CF-164; Y7 X-10 (T2 RAM) |
| **V2 — New host** | hop 4: robots state UNKNOWN until the crawler fetches robots, so the URL is not ready (INV-166). Host rate starts at r₀ = 1/s with an AIMD ramp (≈ 190 min from 1 to 20/s) | CT-333, CT-335 | Y3-X14 (no robots class in the budget); OQ-351 |
| **V3 — Page needs rendering** | hop 12 emits CT-111 → C5 (CT-097 → CT-098 → CT-099). The render is its **own observation** (INV-35), reserved before start (INV-36), and costs ≈ 115× a page attempt. The subresources go through the same gateway (INV-34) | CT-097…103 | CF-061 / Y3-X1 (which representation the content head and index use); Y3-X10 (INV-165's render term); CF-060 (gateway sizing for subresources); CF-063, CF-064 |
| **V4 — EU reader** | hop 19 + replication: L1i(EU) = home path + replication lag (p99 ≤ 60 s) + EU activation. Hydration reads the EU content store through replicated cuts only (`27_E4` D9). h_min = 2 with 2 EU replicas makes every EU replica load-bearing | CT-154, INV-10, INV-161 | Y8 X-6; Y11 X-7 (K4 lever vs EU capacity); CF-193 |
| **V5 — Contents `maxAgeHours: 0` before the crawl reaches the URL** | O1–O2: C6 live fetch through the user identity, coalesced on (URL, profile) within 60 s. Write-back as an observation; shared-head admission through CT-106's predicate, with the crawler's robots verdict as a condition | CT-104…108, INV-38/39/40 | Y3-X2 (HLD v1 O2 text looser than C6's predicate); CF-050 (ZDR write-back); CF-069 |
| **V6 — Syndicated duplicate** | hop 14: joins an existing cluster. Hop 24: collapsed. Hop 27: `id` = the incumbent canonical, displaced only by a margin (`23_D3` §7.3) | CT-123, INV-116, INV-47 | CF-074 / OQ-115; **X1a-G-4**; OQ-125 (Monitor seen-sets across canonical changes) |
| **V7 — The page carries `noindex`** | header: in-commit outbox to the removal fast path (W7; RM1 p99 ≤ 15 min from `t_accept`). Meta tag: **no specified edge** | CT-071, CT-361, INV-4 | **X1a-G-5**; CF-054 |
| **V8 — The page carries `ai-use=n`** | Search may return it; Answer must exclude it from the pack (`54_K3` D5 mapping) | CT-337 | Y3-X11 / OQ-349 |
| **V9 — Home region lost after publication** | read regions keep serving until the deny-set freshness proof ages past `D_max` (10 min); then they fail closed. The working defaults stand under Q-41(f) until the operator rules q1 | CT-071, INV-4, INV-180/182 | CF-191 / Y11 X-1, X-2; OQ-369 |
| **V10 — The result's primary subject is a product entity** (C3 tier) | hop 26: the `entities[]` join reads a KE tier that Q-39(d) moves out of the hot set | CT-202, INV-8 | **X1a-G-7**; Y8 X-14 |

---

## 5. Items met on the walk that are already registered or ruled (cited, not re-logged)

| Hop(s) | Registered conflict / open question / risk | Synthesis-logged (not yet in a register) | Ruled in §Q |
|---|---|---|---|
| 1–2 | CF-051, CF-052 | Y3-X4 | — |
| 3 | CF-055 | — | — |
| 4 | CF-187, CF-198, OQ-348 (ruled), OQ-351 | Y3-X13, Y3-X14 | **Q-39(a)** |
| 5–7 | CF-056, CF-057, CF-062, CF-181 (resolved), CF-183, CF-207, RK-053 | Y3-X5, Y3-X8 | — |
| 8 | CF-049, CF-058, CF-085, CF-086 | Y5 X-1, X-8 | — |
| 9 (V3) | CF-060, CF-061, CF-063, CF-064, OQ-091 | Y3-X1, Y3-X9, Y3-X10 | — |
| 10 | CF-054 | — | — |
| 11 | CF-088 | Y5 X-4 | — |
| 12–13 | CF-070, CF-071, CF-072 (resolved), CF-082, CF-087, CF-132 | Y4 N5, N7 | — |
| 14 | CF-074, CF-076, OQ-115 | Y4 N4, N8 | — |
| 15 | CF-089 | Y5 X-2, X-3, X-5; Y7 X-9 | — |
| 16–18 | CF-085, CF-160, CF-171 | Y7 X-1, X-3, X-12; Y11 X-6 | — |
| 19 | CF-178, CF-193 | Y7 X-8; Y8 X-6 | — |
| 20 | CF-156, CF-157, CF-158 (resolved) | — | **Q-39(b)** |
| 21 | CF-123 (resolved), CF-124, CF-126, CF-127, OQ-240 | Y8 X-2, X-8 | — |
| 22 | CF-122, CF-173 | Y8 X-1, X-9 | — |
| 23 | CF-161, CF-162, CF-163, CF-172, CF-174, OQ-327 (ruled) | Y7 X-11 | **Q-39(c)** (V1) |
| 24 | CF-128, CF-129, CF-134 | — | — |
| 25 | CF-130, CF-131 | Y8 X-3, X-4, X-12, X-13 | — |
| 26 | CF-107, CF-132, OQ-259 | Y8 X-5, X-11, X-14 | **Q-39(d)** (V10) |
| 27 | CF-042 | Y8 X-7 | — |
| 28–29 | CF-135, CF-136, CF-137, CF-138, CF-149, CF-150, OQ-349 | Y3-X11 | — |
| 30 | — | Y4 N3 | — |
| V5, V9 | CF-050, CF-069, CF-191, OQ-369 | Y3-X2; Y11 X-1, X-2, X-7 | **Q-41(f)** working defaults |

---

## 6. New items found by the walk

Each item is stated in the CONVENTIONS finding format. **Status VERIFIED** means the gap or contradiction was confirmed by reading the cited sections and by searching the three note trees for the relevant terms. The evidence class is E5 (our analysis of program files). All files were read on 2026-11-30 between 05:07Z and 05:22Z.

### X1a-G-1 — How never-fetched URLs reach their first fetch is unspecified (gap · major · owner C2, with C1 and D3, at X2)

**Claim:** No note specifies how never-fetched URLs inside the 70% "ranked new URLs" share are ordered for dispatch, or which class and `lane_hint` a fast-path new URL is dispatched under.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- **C1 hands the ranking to C2.**
  - `15_C1` D9 splits the 2.5×10⁹/day discovery budget, giving 70% to "ranked new URLs", and says it is "offered to C2, which owns the allocation".
  - `15_C1` §5 dispatch step 1: "C2 writes `next_due` and `priority` for the URLs it wants".
- **C2's priority is undefined for a never-fetched URL.**
  - `16_C2` §4 defines `priority` as "quantised V_cap = µ̂/Δ̂". For such a URL, Δ̂ has no observations and µ̂ has no impressions.
  - `16_C2` D6 says "a new URL's value is an exploration estimate" but gives no formula.
  - `16_C2` §5's reschedule path starts from an outcome (CT-074), which a never-fetched URL does not have.
  - `23_D3` §7.9 computes `V_prior` only for processed documents.
- **The class mapping for a fast-path URL is unstated.**
  - `16_C2` D7 defines the fresh lane and LR1 as `t_signal → t_fetch` re-fetches of known URLs.
  - `15_C1` D11 gives LD2 the same p50/p99 targets for first fetches of fast-path classes.
  - Neither says whether such a URL dispatches as `fresh` or as `discovery_new`. It matters: `fresh` gets the 5% headroom and E4's fresh class, while `discovery_new` is halved first at RED (`27_E4` D7).
- **Search.** `discovery_new` appears only in `16_C2` CT-C2-06 and `27_E4` D7. "Ranked new" appears only in `15_C1`. No register row covers it (DI-185 is the budget split only).

**Retrieved:** 2026-11-30T05:12Z (files read)
**Implication for the spec:**
- C2 defines a first-fetch value over fields that already exist:
  - C1's `best_src_trust`, `src_mask`, `ref_domains_sketch`, `hint_news_pub`/`lastmod` and `ext_prior`;
  - the host value prior from CT-124 and CT-085;
  - `DemandGap` (CT-018).
- It states the tie order and the exploration share inside the 70%.
- It states the class rule: definite-new, high-trust fast-path URLs dispatch with `lane_hint = fresh`, charged to the discovery account per `16_C2` D7, so that LD2 is reachable. Everything else is `discovery_new`.
- Without this, LD2 has no mechanism behind it, and the ≤ 25% day-one selection is arbitrary.

**Outline delta:** EXTENDS `16_C2` D1/D5 and `15_C1` D9 (a ranking function for the 70% share); REFINES CT-084 / CT-089.

### X1a-G-2 — Where the admission verdict sits on the streaming lane (contradiction · major · owner X2 with E2, D3, E4)

**Claim:** Three notes place D3's admission verdict on the L1i path in three incompatible ways, so it is unspecified whether embedding waits for admission.
- `23_D3` makes the verdict a per-document streaming step (≤ 10 s) that **precedes** embedding.
- `25_E2` models `selection` as a per-cut aggregate, gates `doc_vec` on "candidate admitted", and maps no stage for it.
- `27_E4`'s hop table goes from G-CPU straight to G-EMB.

**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- **D3's reading.**
  - `23_D3` §6: the "per-doc streaming path (≈ 70.6k docs/s; ≤ 10 s p50)"; "Admission happens *before* embedding, since B2 embeds only admitted and changed docs".
  - `23_D3` NFR-2 and Y4 §6.5 give `bud_l1_select` = 10 s.
- **E2's reading.**
  - `25_E2` §3 DAG: `selection`, `value_tier` and `dedup_cluster` are kind "aggregate", "deterministic per cut", in the "KV narrow group" or "late".
  - The same table gives `doc_vec` the predicate "candidate admitted to the served set".
  - `25_E2` D10: aggregates run "at a cut … or incrementally where its owner (D3) specifies", with cadence "within the lane budget".
  - `25_E2` D9's `bud_l1_*` stage mapping has no selection line.
- **E4's reading.** `27_E4` D6's hop table goes H3 G-CPU → H4 G-EMB.
- **K2's reading.** `53_K2` §5.4 orders the dossier stages Selection (8) before Derivation (9).
- **Already logged.** Y4 §9.3 N8 logs only the missing budget row, not the dependency edge or its capacity consequence.

**Retrieved:** 2026-11-30T05:15Z
**Implication for the spec:**
- **Two readings, two different costs.**
  - (a) G-EMB waits for an incremental verdict. That adds ≈ 10 s p50 to L1i, plus an unbudgeted p99, and puts the near-dup lookup against ≈ 41 TB of per-copy state on the L1i critical path.
  - (b) G-EMB embeds candidates before admission. That is ≈ 70,579 docs/s instead of the worksheet's 20,668/s (`stage_embed_docs_per_s`), ≈ 3.4× the ≈ 170-GPU embedding line, against B2's sizing and INV-24's intent.
- **Proposal.** X2 adopts (a):
  - add the edge `selection(verdict_gen) → doc_vec`, a streaming per-row diff under `25_E2` D10, to the E2 DAG;
  - add a "select" hop to `27_E4` D6, funded from its 70 s reserve;
  - state that G-EMB batches only rows that are eligible with a tier target at the current `verdict_gen`;
  - D3's post-embedding refinement (`23_D3` §6) stays as `verdict_gen + 1`.

**Outline delta:** CONTRADICTS `25_E2` §3 (node kind and stage mapping) vs `23_D3` §6; EXTENDS Y4 §9.3 N8.

### X1a-G-3 — The D1 outlinks → C1 discovery edge has no transport owner (gap · major · owner E4 and C1, at X2)

**Claim:** The edge that carries link-discovered URLs from D1's `outlinks` to C1's intake has no transport, consumer class, effect key, retention or backpressure rule in any note. It is the largest event edge in acquisition, at ≈ 3.46×10⁶ link occurrences/s.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- **Producer and consumer both assume it.**
  - CT-077's register row names D1 (and C5) as producers, with C1 as consumer.
  - `15_C1` §5: "D1 commits an `outlinks` artifact for observation `o`. The change feed hands C1 a pointer"; §3 says it consumes "CT-B3-09 change feeds over D1/D2 derived columns".
  - `21_D1` §5 IR: `outlinks[] … also feeds C1 discovery`.
- **No note carries it.**
  - CT-109's consumer list omits C1.
  - `25_E2` §3 DAG has no emission node for candidates. It has only the `link_features` aggregate and the FC-1 emission.
  - `27_E4` §2's edge register ("every edge E4 transports") lists `obs → C1 outcome apply` and `C1 registry feeds` but no `docs.outlinks → C1 intake`.
- **Search.** "outlink" appears only in `21_D1`, `15_C1`, `25_E2` (`link_features`), Y3 §4.1 and Y4 §5.1. No register row covers the edge.

**Retrieved:** 2026-11-30T05:18Z
**Implication for the spec:**
- Unstated today:
  - the consumer class (V or R in `27_E4` D3 terms);
  - the effect key (C1's CRDT merge on `url_key`, with `source_ref = obs_id`);
  - the partitioning (by the *target* vbucket, so 88% stays local per `15_C1` N3);
  - the retention (C1's discovery log ≥ 7 days);
  - what happens under `27_E4` D7 pressure (buffer or shed);
  - the region (home only).
- **Proposal.** E4 adds the edge as a keyed feed (CT-150 pattern) emitted in the G-CPU commit, the way FC-1 is. CT-109 adds C1 as a consumer, and CT-077 names E4 as its transport for the `link` and `link_rendered` source classes.

**Outline delta:** EXTENDS `27_E4` §2 and `25_E2` §3; REFINES CT-077 and CT-109.

### X1a-G-4 — `doc_key` has two definitions (contradiction · major · owner X2 with B3, E1, D3)

**Claim:** `14_B3` D1 defines `doc_key` as the url_key of the canonical URL selected for serving, changing on dedup-cluster re-selection. `23_D3`, `24_E1` and `25_E2` instead give every member URL's document its own `doc_key` and identify a cluster by its canonical `doc_key`. The walk's hop 13 cannot apply B3's definition, because the row is written before D3 elects anything.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- **B3's definition.** `14_B3` D1 identity table:
  - "**Document (web-index unit)**: `doc_key = url_key` of the canonical URL selected for serving … minted by docs pipeline (D2/D3)";
  - "Not stable across: canonical re-selection (e.g. a dedup-cluster change)";
  - "Near-duplicate cluster ids are derived artifacts and unstable".
- **The other three notes' definition.**
  - `23_D3` CT-D3-02: `DupCluster{cluster_id@gen, canonical_doc_key, members[{doc_key, role …}]}`.
  - `25_E2` D10: "A dedup cluster is identified by its canonical `doc_key`, not by a run-local cluster number".
  - `24_E1` §3 and D6: the `docs` table is sharded by H(`doc_key`), and the primary-key KV holds "≈ 1.75×10¹¹" keys, more than the 10¹¹ served, so non-served candidates have doc_keys too.
- **The timing.** `25_E2` D9: G-CPU's first commit appends `(doc_key, obs_id)` before any D3 verdict.
- **Already logged nearby.** CF-051 covers only the `canonical_url` naming, and CF-074 / OQ-115 the public `id`.

**Retrieved:** 2026-11-30T05:20Z
**Implication for the spec:**
- The two readings disagree on:
  - INV-116 (one result per `doc_key`);
  - INV-17 (one tier per `doc_key`);
  - the doc→obs view;
  - Monitor seen-sets (`23_D3` §7.3: they "key on `doc_key`").
- Under B3's reading, a canonical change re-keys a row, which contradicts "logical keys: forever" in B3's own row/fragment line.
- **Proposal.** X2 ratifies the D3/E1/E2 reading:
  - `doc_key` = the url_key of the document's URL after URL-level canonicalisation (C1 alias edges), immutable;
  - the serving representative is `cluster.canonical_doc_key`, the public `id` is its URL (CF-074), and stability comes from the incumbency margin (`23_D3` §7.3);
  - amend `14_B3` D1's row and the glossary, together with CF-051.

**Outline delta:** CONTRADICTS `14_B3` D1 vs `23_D3` §4, `24_E1` §3 and D6 and `25_E2` D10.

### X1a-G-5 — A meta-robots `noindex` has no emission edge on the background path (gap · major · owner D1 with E2/E4 and K3, at X2)

**Claim:** `14_B3` D11 requires a suppression record "as soon as the directive is detected … a meta tag at the first parse". No note specifies the producer or the edge that carries a parse-time meta `noindex` to the removal service on the background crawl path. Only the header form has one.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- **The obligation and its assignment.**
  - `14_B3` D11 §8 and RM1's start event (`t_accept` of the observation that carries the directive).
  - `54_K3` intake diagram: "noindex (D1/D2 parse, C4 header)".
- **What the producers actually do.**
  - `21_D1` §5 records `head.robots_meta` and states no rule on it.
  - `22_D2` has no noindex handling (search).
  - `23_D3` §6's eligibility gates list a deny-set hit (mirror only), not noindex.
- **What the transport covers.**
  - `25_E2` §3 has no emission node for it.
  - `27_E4` §2's edge register has only "obs → removal fast path (**noindex header**)".
  - `18_C4` §4 stores `X-Robots-Tag` for the header case.
  - `20_C6` D6 covers the **live** path only ("meta noindex (detected inline by D1)").

**Retrieved:** 2026-11-30T05:21Z
**Implication for the spec:**
- For a page whose only directive is the meta tag, nothing specified stops D3 admitting it or G5 publishing it, and INV-4 / RM1 have no producer. It could be served until a human or a later process notices.
- **Proposal.**
  - E2 adds a row-local emission node on `content_doc.head.robots_meta` (and the stored `X-Robots-Tag`). It writes a machine-basis `RemovalRequest` (CT-361, basis `noindex`) through the G-CPU commit's outbox, in the same transaction as the docs append, so suppression precedes any release that could include the version.
  - D3 adds `noindex` to its eligibility gates as defence in depth.
  - K2 adds a meta-noindex canary to its suppression canaries.
- Proposed invariant (candidate): *a directive detected at parse reaches the removal service in the commit that makes the version visible to any downstream stage*.

**Outline delta:** EXTENDS `25_E2` §3, `27_E4` §2 and `21_D1` §5; implements `14_B3` D11 §8 and `54_K3` D1.

### X1a-G-6 — Two allocations of the publish segment of L1i (contradiction · minor · owner X2 / B2 worksheet, with G5 and E4)

**Claim:** `39_G5` and `27_E4` book the same publication hops into different `bud_l1_*` lines with different activation figures. G5 wrote without reading E4.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- `39_G5` §1.3: the p50 inside `bud_l1_publish` = 60 s is cut wait 30 + P1 ≤ 3 + build ≤ 12 + manifest/CAS ≤ 2 + P6 activation ≤ 10 ≈ 57 s. REQ-G5-04's acceptance uses that sum. G5's header does not list `27_E4` among the notes it depends on.
- `27_E4` D6 books:
  - H5 completion → cut (Δ/2) 30 s under `bud_l1_commit`;
  - H6 build → publish 30 s under `bud_l1_publish`;
  - H7 activation 20 s p50 under a new `bud_l1_activate` = 30 s (DI-258).
- CF-085 is a different pair (`24_E1` vs `25_E2` on `bud_l1_commit`).

**Retrieved:** 2026-11-30T05:22Z
**Implication for the spec:**
- The Δ/2 wait is counted in two lines, and activation p50 is 10 s or 20 s depending on the note.
- The walk's L1i p50 is ≈ 115 s on E4's figures or ≈ 92 s on E4's H1–H4 plus G5's 57 s, before D3's 10 s. Both are inside the 300 s target, so this is accounting, not design.
- **Proposal.** Adopt E4's line split (the reconciled one, with CF-085). Restate REQ-G5-04 as "P1 + build + manifest + CAS ≤ `bud_l1_publish`; P6 ≤ `bud_l1_activate`", and state one activation p50.

**Outline delta:** CONTRADICTS `39_G5` §1.3 vs `27_E4` D6.

### X1a-G-7 — Q-39(d)'s "warm tier" is unspecified where the result's entity join reads it (gap · minor · owner F5, with H5 and B2, at X2)

**Claim:** Q-39(d) serves `product` entities "from the warm tier", but no note defines a KE warm tier, its latency or how it keeps `K_R` consistency for the `entities[]` join.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:**
- Ledger §Q Q-39(d), and OQ-211, ruled.
- Searching `33_F5` and Y6 for "warm" returns nothing.
- `44_H5` §1.4 prices the `entities[]` join at "≈ 10–30 ms | F5 has no note; assumption", and D14 puts a soft cap on it with a `ke_partial` fallback.
- `11_B1` D13 places products at C3. Y8 §9.3 X-14 already logs H5's join assumption in general terms.

**Retrieved:** 2026-11-30T05:16Z
**Implication for the spec:**
- C0 is unaffected. At C3, a result whose `primary_subject` is a product joins against a tier with no specified latency, MVCC window or `K_R` floor.
- INV-8 holds through `ke_partial`, but the miss rate is unknown.
- **Proposal.** F5 specifies the warm tier (placement, latency, behaviour at `K_R` under its MVCC window) when F5 and B2 re-size for Q-39(d), and H5 restates its join budget per tier.

**Outline delta:** EXTENDS Q-39(d)'s implementation note (F5 and the B2 worksheet re-size) and Y8 §9.3 X-14.

---

## 7. Cross-check: the walk against K2's URL dossier

`53_K2` §5.4 answers "why did URL X disappear?" as a deterministic walk over single-writer records in pipeline order (CT-355). Our 30 hops map onto its 13 stages without residue, which is evidence that the composed system has one stage order:

| Dossier stage (`53_K2` §5.4) | Record | Our hops |
|---|---|---|
| 0 Suppression | CT-071 | 8 (W7), 23, 26 |
| 1 Identity | CT-081 policy@v | 2 |
| 2 Frontier | CT-078 | 1–2, 10 |
| 3 Schedule | CT-084 | 3 |
| 4 Politeness | CT-332 | 4 |
| 5 Fetch | CT-095 | 5–7 |
| 6 Observation and heads | observation table, CT-106 | 8, 13 |
| 7 Processing | CT-111, D2 records | 12 |
| 8 Selection | CT-122 | 14 |
| 9 Derivation | CT-140 + bindings | 15–16 (supports X1a-G-2's reading: selection before embedding) |
| 10 Release membership | CT-356 | 17–18 |
| 11 Regional activation | CT-075, CT-359 | 19 |
| 12 Read path | H2 explain replay at R | 20–27 |

**Two observations follow.** First, the dossier has no stage for "cited or not" (hops 28–29). `SynthesisRecord` (CT-250) holds the statement → `cite_id` → verdict lineage, so a stage 13 "Citation" reading CT-250 would complete the walk (REQ-X1a-09). Second, the dossier's stage 0 has no producer for a meta-tag `noindex` until X1a-G-5 is closed.

---

## Open questions

1. **First-fetch value (X1a-G-1).** Which features rank never-fetched URLs, and is any share reserved for URLs with no prior (cold domains)? *Hedge:* until C2 rules, rank by `best_src_trust`, then `ref_domains_sketch` cardinality, then `ext_prior`, inside C1 D9's split. Dispatch fast-path classes as `fresh`. Not an operator question.
2. **Selection on the streaming lane (X1a-G-2).** Is D3's verdict incremental per row (reading (a)) for all tiers, or only for T0/T1? *Hedge:* reading (a) everywhere; G-EMB is gated on the verdict.
3. **`doc_key` (X1a-G-4).** Does any surface (Monitors' seen-sets, Websets items) depend on B3's per-cluster reading? *Hedge:* the D3/E1/E2 reading. Monitors alias seen-set entries on `canonical_changed` (OQ-125).
4. **Meta noindex (X1a-G-5).** Should D3 also hold back admission until the removal service acknowledges a parse-time directive, or is the same-commit outbox enough? *Hedge:* the same-commit outbox, plus the D3 gate.
5. **§Q candidates:** none. Every new item is X2-owned and within ruled frames (Q-38, Q-39, Q-41). No operator question arises from this walk.

## Spec requirements emitted

1. **REQ-X1a-01 (MUST)** C2 defines the first-fetch value and order for never-fetched URLs within the discovery class, and the class and `lane_hint` rule for fast-path new URLs (X1a-G-1). *Acceptance:* a fixture of 10⁴ new candidates with known priors yields a deterministic dispatch order. Canary news-sitemap URLs meet LD2 p50 ≤ 2 min in a soak.
2. **REQ-X1a-02 (MUST)** The E2 DAG carries the edge `selection → doc_vec`. E4's L1i hop budget includes a select hop with an allocation (`bud_l1_select`). G-EMB embeds only rows admitted at the current `verdict_gen` (X1a-G-2). *Acceptance:* in a replay, the embedded-docs rate equals admitted ∧ changed docs (± 1%). The L1i component metrics show the select hop.
3. **REQ-X1a-03 (MUST)** E4's edge register includes `docs.outlinks → C1 intake` with transport, consumer class, effect key, partitioning by target vbucket, retention ≥ 7 days and a backpressure rule. CT-077 and CT-109 name it (X1a-G-3). *Acceptance:* a replayed outlinks batch has no second effect on the registry. Under RED, accepted link candidates are buffered, not dropped (INV-26, INV-63).
4. **REQ-X1a-04 (MUST)** One definition of `doc_key` (per document URL after URL-level canonicalisation, immutable), with `cluster.canonical_doc_key` as the serving representative. `14_B3` D1 is amended (X1a-G-4). *Acceptance:* the identity-table lint finds one definition. A canonical re-election re-keys no `docs` row.
5. **REQ-X1a-05 (MUST)** A parse-time robots directive (meta `noindex`, and `X-Robots-Tag` from the stored headers) writes a machine-basis `RemovalRequest` in the same commit as the docs append. D3 treats `noindex` as ineligible (X1a-G-5). *Acceptance:* a canary page with only a meta `noindex` never appears in any release's membership log (CT-356) as `add`, and RM1 is measured from `t_accept`.
6. **REQ-X1a-06 (SHOULD)** One allocation of the publish segment: `bud_l1_commit` (cut wait), `bud_l1_publish` (P1 + build + manifest + CAS) and `bud_l1_activate` (P6), with one activation p50. REQ-G5-04 is restated (X1a-G-6). *Acceptance:* the worksheet's L1i allocation sums to ≤ 300 s with each hop in exactly one line.
7. **REQ-X1a-07 (SHOULD)** F5 specifies the warm tier that Q-39(d) introduces (placement, latency, `K_R` behaviour), and H5's `entities[]` join budget names it (X1a-G-7). *Acceptance:* a C3 fixture with product primary subjects reports join latency and `ke_partial` rate per tier.
8. **REQ-X1a-08 (MUST)** An end-to-end **canary URL** test runs this walk continuously at v0 and at the design point: a controlled page is published and listed in a controlled news sitemap. Propagation stamps (CT-156) are recorded at every hop, and an agent query must return it and an Answer must cite it. *Acceptance:* LD2, L1c, L1i, the read-path budget and the Answer citation are reported per run. A miss returns the dossier's first blocking stage.
9. **REQ-X1a-09 (SHOULD)** K2's URL dossier gains a stage 13 "Citation" reading CT-250 (`SynthesisRecord`): cited or not, under which `cite_id`, with which verifier verdict. *Acceptance:* the dossier explains a dropped citation with a closed reason code.
10. **REQ-X1a-10 (MUST)** X2 folds the HLD v1 R1–R3 reordering (Y8 X-2) and the lane additions (Y3-X4) into HLD v2, so that this walk's order is the canonical one. *Acceptance:* HLD v2 §4.3 matches §2 of this note hop for hop.

## Register deltas

- **Sources:** none. No external source was read, and all inputs are program files (notes, syntheses, registers, ledger §Q).
- **Claims:** none new (composition only).
- **Glossary:**
  - "walkthrough hop": one producer → consumer crossing with a named contract, used by X1;
  - "first-fetch value": proposed with X1a-G-1;
  - for the `doc_key` entry, record the two readings until X2 rules (X1a-G-4, with CF-051).
- **Contracts:**
  - **CT-077** gains transport E4 (keyed feed, X1a-G-3);
  - **CT-109** gains consumer C1;
  - **CT-084** gains a first-fetch `priority` rule for never-fetched URLs (X1a-G-1);
  - **CT-134** (the E2 DAG) gains the edge `selection → doc_vec` (X1a-G-2) and an emission node for parse-time robots directives → **CT-361** (X1a-G-5);
  - **CT-355** gains a stage 13 reading CT-250 (REQ-X1a-09).
- **Invariants:** one candidate, *"a robots directive detected at parse reaches the removal service in the commit that makes the version visible downstream"* (X1a-G-5, refines INV-4). INV-24 is confirmed with the rider "embedding follows admission" (X1a-G-2). No other new invariants.
- **Conflicts (new, coordinator to assign CF ids):**
  - X1a-G-2: `23_D3` §6 vs `25_E2` §3/D9 vs `27_E4` D6, on selection's place before embedding;
  - X1a-G-4: `14_B3` D1 vs `23_D3` CT-D3-02 / `24_E1` §3 / `25_E2` D10, on the `doc_key` definition;
  - X1a-G-6: `39_G5` §1.3 vs `27_E4` D6, on the publish-segment allocation.
- **Open questions (new):**
  - X1a-G-1 first-fetch ranking (owner C2);
  - X1a-G-3 outlinks edge (owner E4, C1);
  - X1a-G-5 meta-noindex emission (owner D1, E2/E4, K3);
  - X1a-G-7 KE warm tier (owner F5).

  All are non-operator.
- **Risks:** RK-candidate "a meta-only `noindex` page is published and served until re-fetch" (likelihood medium, impact high: compliance; mitigation REQ-X1a-05).
- **Design inputs:** `bud_l1_select` = 10 s (already DI-234) placed in E4's hop table; `bud_l1_activate` = 30 s (DI-258) adopted over G5's ≤ 10 s activation inside `bud_l1_publish` (X1a-G-6); the canary-URL harness (REQ-X1a-08) is an input to X4's test strategy.
