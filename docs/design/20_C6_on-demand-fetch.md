# 20_C6 — On-demand fetch: deadline-bound live fetch, coalescing, cache tiers, subpages, tenant quotas and the write-back boundary

**Stream:** C (Acquisition)
**Ledger rows covered:** C6
**Researched:** 2026-11-29
**Author:** W2 row worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`), common brief v3
**Depends on notes:** 18_C4 (`dep:`; permits CT-C4-01, gateway fetch API CT-C4-02, `FetchOutcome` CT-C4-03, assignment table CT-C4-07, reserved user share, D2 sub-budget leases, D5 guard, D9 user redirects, D10 outcome enum), 14_B3 (`dep:`; D1 identities, D2 clocks, D3 lane L4, D5 RM-L/RM-C, D7 P-OBS and the write-back rule, D11 removal reach, D14 regions, INV-1…18), 11_B1 (D10 freshness state machine, §4.2 Contents, D6 metering, D15 notices), Y2 (HLD v1, the frozen frame; hop O1/O2), 13_B2 + `docs/design/capacity/` (numbers), 41_H2 (ExecContext CT-H2-1, never-hedge rule, EU weights), 50_J1 (AdmissionContext CT-J1-1, D5 concurrency where the resource lives), 51_J2 (D7 residency, abuse table), 16_C2 (CT-C2-05 stale-miss counters), 15_C1 (D7 demand gate, CT-C1-05 normaliser), 24_E1 (D7 heads and candidate content, CT-E1-1), 08_A6 (A6-021, A6-028…A6-031, A6-036, A6-039, A6-041), 03_A3 (F15, F17). The C3 (politeness) and C5 (rendering) notes were **absent at writing**; their interfaces are assumed and flagged in Open questions.
**Confidence overall:** high for the contract (re-fetched Exa OpenAPI and docs) and for the coalescing mechanisms (RFC 9111, two OSS caches, a CDN's documentation and an OSS library agree on the shape and on the failure modes); medium for the numbers (B2's live-fetch rows are E5; subpage and quota rows are new hypotheticals); Exa's live-fetch internals are **unknown**.

---

## Verdict

1. **C6 is a thin resolution service in front of C4, not a second fleet.** At the design point it handles **1,090 live fetches/s mean and ≈ 2,725/s at peak**, about **1–2% of all fetch attempts** (`live_fetch_per_s` against `attempts_per_s_peak`). Its difficulty is not volume. It is that every fetch is user-visible, bound to a deadline, aimed at whatever host an agent picks, and able to change what other tenants are later served.
2. **Coalescing happens at the URL's owner, because that is where the host budget already lives.** A stateless C6 front in each region resolves each URL through deny check → view shape → content head → a 60 s *recent-live* tier → an in-flight *flight*. Only then does it start a new fetch. In the home region, flights live in a **flight shard co-located with the C4 cell that owns `vbucket(url)`**. One node therefore sees every concurrent request for a URL, and coalescing is exact without a distributed lock. This is the CDN "clustering" pattern (one fetch node per object; F10) on top of C4's ownership (D1).
3. **The flight key is `(url_key, fetch profile)`; freshness is a join predicate, not part of the key.** Any live-path request may join an in-flight flight of its profile, because the flight's `t_fetch` will fall after the joiner's arrival. A completed result is reusable for `maxAgeHours: 0` only while `t_fetch ≥ t_req − 60 s`, and for `N > 0` while its age is ≤ N h. Profiles never mix regions, retention classes (standard vs ZDR) or tenant scopes (D2; B1 D10).
4. **Joiner failure never becomes a stampede or a serial queue.** When a flight fails, every joiner gets the same per-URL outcome. **At most one successor flight** starts, only for transient failure classes, and only for joiners with enough deadline left. A request never refetches on its own. Both well-known failure modes are designed out: nginx's lock timeout releases waiters to the origin (F8), and Fastly's waiting list re-forms behind each failed fetch (F10).
5. **The deadline is managed before the fetch, not discovered after it.** `T` (`livecrawlTimeout`, default 10 s, ≤ 90 s) bounds each URL from request arrival (lane L4). C6 predicts the wait in the host's user queue. A URL that cannot finish inside `T` fails fast, or falls back to a stale copy where `N > 0` permits that, instead of waiting out the deadline. Live fetch is never hedged (H2 D5). Retries happen inside a flight only when the remaining deadline covers them (D4).
6. **Write-back has three outcomes, not one.** A completed standard-profile live fetch always commits an observation through P-OBS on the user-fetch representation (INV-1). It enters the **shared content head** only through an explicit admission predicate: public, standard retention, not region-pinned, no noindex, the *crawler* identity's robots verdict allows the URL, not suppressed, and a quality gate that keeps bot-challenge and error pages out. It **never admits a URL into the served index on its own**: that needs independent discovery or C1's k-tenant demand gate. ZDR fetches write nothing back. Region-pinned tenants write only to a region-local cache (51_J2 D7) (D6).
7. **The user identity follows Exa's documented posture on robots, with two deliberate limits.** A URL the user names is fetched even where generic robots groups disallow it. Exa ("robots.txt rules may not apply"), OpenAI, Google and Perplexity all document this for user-triggered fetchers (F3). Two things are still honoured: an explicit robots group for our user-fetch token, and every removal basis that blocks live fetch (B3 D11). **Subpages are not user-named, so they obey robots** for the user token, falling back to `*` (D7, D8).
8. **Subpages are a bounded crawl whose real limit is politeness × deadline.** Each subpage resolves cache-first under its own freshness rule. Live subpages per host are bounded by `burst + host_user_rate × (T − fetch time)`: about **10 per host at the default T** with a host limit of 1 fetch/s. That is the mechanism behind Exa's "may be limited by system constraints" (F2). The surplus is clamped and disclosed in `extended` (D8).
9. **Tenant fairness is layered.** Per-team live-URL token buckets and an in-flight cap sit in C6, where the resource lives (50_J1 D5). Per-host user queues use deficit round-robin across teams, so one tenant scraping a host cannot starve others. Coalesced callers and cache hits are metered in full (B1 D6), and failed URLs are never billed (D9).
10. **Cross-region:** EU flights run in EU region shards that lease per-host user sub-budgets from the home owner cell (C4 D2). There is never cross-region coalescing. If the home region is unreachable, the EU falls back to a bounded floor: ≤ 25% of the host limit and 1 outstanding request. The overshoot is therefore stated, not unbounded (D10). This also answers C4 OQ 5: EU generations `g = (region, gateway_epoch, seq)` order only region-local cache entries, because no EU live fetch writes into the home observation layer.

---

## 0. Requirements

**Functional.** C6 must:
- (R1) implement B1 D10 rows 1–12 and 18–19 for `/contents` (Snapshot rows 13–15 are E1/G5's), and the live-fetch rows for Search content (rows 3–8b), with the exact `statuses[]` vocabulary (`source ∈ {cached, crawled}`; per-URL error tags);
- (R2) fetch live through the user-fetch identity only (HD-11), via C4's gateway, under the shared per-host accounting (A6-021);
- (R3) bound every live URL by `T` measured from request arrival (lane L4), and the request by `T` + 2 s (B1 §4.2);
- (R4) coalesce `maxAgeHours: 0` (and every live-path request) on `(normalised URL, fetch profile)` within 60 s, never across regions, compliance or retention classes, or tenant scopes (B1 D10; REQ-B1-19);
- (R5) expand `subpages` (0–100) with `subpageTarget` as a bounded on-demand crawl on the user identity (03_A3 F17);
- (R6) enforce per-tenant live-fetch quotas and fairness on top of the per-host budget (51_J2 §5.9; 50_J1 D5);
- (R7) write each completed live fetch back as an observation (INV-1), admit it to shared state only under the rules of B3 D7/D11, and never re-rank the triggering request (B1 D9);
- (R8) enforce the deny set at the live-fetch gateway (an INV-4 enforcement point, B3 D11), including mid-flight epoch changes;
- (R9) report stale-miss and live-changed counters to C2 (CT-C2-05) and demand candidates to C1's gate (15_C1 D7).

**Non-functional.**
- Serve the design point at peak (≈ 2,725 live fetches/s; 5,450 concurrent; §1) with cached-path latency untouched: a Contents request whose URLs all hit the head pays no C6 cost beyond one head lookup.
- A hot URL never multiplies origin load: N concurrent identical live requests cause at most one fetch per 60 s window per profile and owner (INV-C6-a).
- `maxAgeHours: 0` never returns content with `t_fetch < t_req − 60 s` (B1 D10 invariant).
- Per-URL failure stays per-URL inside a 200. A live-fetch storm never becomes a request-level failure (B1 D10 failure mode).
- Politeness beats availability (A6-022). Any overshoot in a degraded mode is stated and bounded.

**Boundaries.**
- **C4** owns *how* bytes are fetched: permits, guard, identity signing, protocols, caps, outcome enum, commit handoff. C6 mints `user_page`/`user_subpage` permits and owns the request semantics.
- **C3** owns robots verdicts and host rate/concurrency numbers, including the reserved user share. C6 consumes them (assumed interface).
- **C5** renders when C6 escalates. Its subresources go through the owner gateway (REQ-C4-12).
- **D1** extracts the Markdown. C6 calls it inline on the live path with the pipeline's extractor version.
- **E1** stores payloads and heads. C6 reads heads (RM-C) and commits through P-OBS.
- **H2/H5** call C6 as the `LiveFetch` operator for Search content, after ranking.
- **J1/J2** admit the request, own QPS limits and residency, and carry the team's live quota configuration.
- **K3** owns removal bases. C6 is an enforcement point.

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (`docs/design/capacity/`, design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| External requests | 4,000 req/s mean; 10,000 peak | `ext_req_per_s`, `ext_peak` (`peak_factor` 2.5) | E5 (anchored E1) |
| Contents requests / URLs | 800 req/s; 4,000 URLs/s | `req_contents`, `contents_urls_per_s` | E5 |
| Contents cache hit | 85% of URLs served from the content store | `contents_cache_hit` | E5 |
| Search with `maxAgeHours` | 5% of auto/deep searches × 5 results | `live_search_fraction`, `live_results_per_search` | E5 |
| **Live fetches (user identity)** | **1,090/s mean** = 600 (Contents misses) + 490 (Search) | `live_fetch_per_s` | E5 |
| Mean live-fetch wall time | 2.0 s | `live_fetch_latency_s` | E5 |
| **Concurrent live fetches at peak** | **5,450** (Little's law) | `live_fetch_concurrency_peak` | E5 |
| Background fetch attempts | 110,574/s mean; 143,746/s peak | `attempts_per_s`, `attempts_per_s_peak` | E5 |
| Politeness rate per host | 1 fetch/s (hypothetical; C3 sets it) | `per_host_max_rate` | E5 |
| Mean HTML transfer | 44,000 B | `html_transfer_bytes` | E4 |
| Observation rows | 7.84×10⁹/day | `obs_rows_per_day` | E5 |
| Contents cached SLO | p50 150 ms, p99 600 ms (≤ 10 URLs) | `slo_contents_p50`, `slo_contents_p99` | E5 (B1 PROPOSED) |
| Primary-region share | 85% | `region_share_primary` | E5 |

**New in this note** (E5 unless stated; proposed worksheet rows in Register deltas):

| # | Quantity | Arithmetic | Value | Kind | Decision it drives |
|---|---|---|---|---|---|
| N1 | Live fetches at peak | 1,090 × 2.5 | **2,725/s** | E5 | sizing; per-cell load |
| N2 | Live share of all fetching at peak | 2,725 ÷ (143,746 + 2,725) | **1.9%** (mean 1.0%) | E5 | C6 rides on C4's cells; no separate fleet (D1) |
| N3 | Per home cell at peak | 2,725 × 0.85 ÷ 15 cells; 5,450 × 0.85 ÷ 15 | ≈ 154 fetches/s, ≈ 309 concurrent per cell | E5 | the flight shard is a small in-memory table (D1) |
| N4 | EU at peak | 2,725 × 0.15; 5,450 × 0.15 | ≈ 409/s, ≈ 818 concurrent | E5 | EU region shards with leased sub-budgets (D10) |
| N5 | Recent-live tier size | entries = rate × 60 s: 65,400 mean, 163,500 peak; × (≈ 130 KB decoded raw, hypothetical, + 4.5 KB parsed and metadata) | ≈ **22 GB fleet-wide at peak**, ≈ 1.3 GB per home cell | E5 on a hypothetical decode ratio | RAM-resident, per owner (D3) |
| N6 | Inbound live bytes | 1,090 × 44 KB; peak × 2.5 | 48 MB/s ≈ 0.38 Gbit/s mean; ≈ 0.96 Gbit/s peak | E5 on E4 | ≈ 0.6% of crawl's 65 Gbit/s; no bandwidth design needed |
| N7 | Write-back observations | 1,090 × 0.85 (EU pinned excluded) × 86,400 | ≈ **8.0×10⁷/day**, ≈ 1.0% of `obs_rows_per_day`; ≈ 3.5 TB/day raw at 44 KB | E5 | rides E1's group commit (C4 D13); no new store |
| N8 | Hot URL with `0` | agents ask for one URL at λ = 20 req/s; fetch 2 s | uncoalesced: 40 concurrent fetches and a 19 req/s backlog at a 1/s host, so nearly all requests miss `T` within seconds; single-flight + 60 s reuse: **1 fetch per 60 s (≈ 0.017/s, a 1,200× cut)** | E5 (template: Fastly's 50 req/s × 500 ms = 25 concurrent, F10) | coalescing is a correctness property under politeness, not an optimisation (D2) |
| N9 | Ten URLs on one host in one request | host rate 1/s, burst 2; fetch 2 s | the last URL starts at ≈ 8 s and ends at ≈ 10 s = `T` | E5 | predictive host-queue admission; cache-first (D4) |
| N10 | Live subpages per host within `T` | burst + rate × (T − fetch) = 2 + 1 × (10 − 2) | **≈ 10** at default `T`; ≈ 30 at `T` = 30 s | E5 | the "system constraints" clamp (D8) |
| N11 | Subpage resolutions | 800 req/s × 2% use subpages (hypothetical) × 10 subpages (hypothetical) | 160/s; at 50% cache hit (hypothetical) **80 live/s (+7% on N1's mean)** | hypothetical | B2 lacks a subpage row; add one (Register deltas) |
| N12 | Live renders | 1,090 × 12% (borrowing `render_fraction`, hypothetical for live) × 6 s (`render_service_s`); peak × 2.5 | ≈ 785 contexts mean, ≈ 1,960 peak ≈ **2% of `render_concurrency_peak`** (95,536) | hypothetical | live renders share C5's fleet under a reserved interactive class (D4) |
| N13 | Per-team live quota (default, PROPOSED) | 50 URLs/s sustained, burst 500; in-flight cap = rate × T = 500 | one tenant at cap = 1.8% of N1 | PROPOSED | quota defaults (D9) |
| N14 | Flight table state | ≤ 5,450 concurrent flights × ≈ 1 KB | ≈ 5.5 MB fleet-wide | E5 | no persistence for flights (D1) |
| N15 | Deny probes | (1,090 + 80) × 2 (admission and response) | ≈ 2,300/s | E5 | negligible against ≈ 10⁷/s per region (B3 D11) |

**Sensitivity.**
- `contents_cache_hit` drives N1 almost linearly. At 70% instead of 85%, Contents live fetches double to 1,200/s and N1 becomes 1,690/s. The EU is the likely low-hit region, because candidate content lives only in the home region (24_E1 D7; OQ-E1-5).
- `live_fetch_latency_s` sets concurrency. At 4 s (heavier rendering), peak concurrency is 10,900. That still fits C4's 15 nodes, but it is the number K2 must measure first.
- The coalescing hit rate is **unknown**. N8 shows its value is concentrated in hot URLs and agent swarms, not in the mean. The spec asks for a measured distribution, not a mean (REQ-C6-19).

---

## 2. Findings

### F1 — Exa's Contents freshness contract: four `maxAgeHours` regimes, a stale fallback only for N > 0, 60 s reuse for `0`, and a 10 s default deadline

**Claim:**
- `maxAgeHours` (−1…720): "Cached content younger than this is used, and older pages are fetched fresh." If that fetch fails, the latest cached copy, if any, is returned whatever its age. `0` returns live content fetched within the last 60 seconds; `-1` always uses the cache; when omitted, a cached copy of any age is used if available and pages without one are fetched live.
- `livecrawlTimeout`: default 10,000 ms, exclusive minimum 0, maximum 90,000.
- "Repeated `maxAgeHours: 0` requests for the same page within 60 seconds can return the same copy of the page."
- Exa's advice: "Most requests should omit this field. Set it when stale page content would be unusable, such as for prices, availability, or frequently updated pages." It also says to raise `livecrawlTimeout` "to 12000–15000 for slow sites".
- `statuses[].source` is the closed enum `{cached, crawled}`.

**Status:** VERIFIED (consistent with 03_A3 F15, 11_B1 D10, 18_C4 F15)
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/get-contents.md` (OpenAPI: `maxAgeHours`, `livecrawlTimeout`, `statuses`); `https://exa.ai/docs/contents/quickstart.md` (§Content freshness).
**Retrieved:** 2026-11-29T23:48:59Z
**Implication for the spec:** C6 implements B1 D10 as written. The 60 s reuse sentence permits a recent-live tier (D3). The "fetch fails → latest cached copy" clause scopes the stale fallback to `N > 0` (B1 D10 row 6). Exa's advice ("most requests should omit this field") supports sizing on a low live share (`live_search_fraction` 5%).
**Outline delta:** CONFIRMS B1 D10; CONFIRMS A6-028.

### F2 — Subpages are nested in each result, capped at 100, and "may be limited by system constraints"

**Claim:**
- `subpages` is an integer 0–100, default 0: "The number of subpages to crawl. The actual number crawled may be limited by system constraints."
- `subpageTarget` is a string of 1–100 characters or an array of ≤ 100 strings: "Term to find specific subpages of search results."
- Each result carries `subpages[]`, an array of result-shaped objects (title, url, publishedDate, …). Subpages are nested in their start URL's result and do not appear as separate `statuses[]` entries.
- The quickstart says `subpages` "follow[s] links from each starting URL", and `subpageTarget` is for when "you want Exa to prioritize particular site sections". `subpages` on `/search` is deprecated in favour of passing result URLs to `/contents`.

**Status:** VERIFIED (docs only; no probe in this row, which holds no API-key grant)
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/get-contents.md` (request `subpages`, `subpageTarget`; response `results[].subpages`); `https://exa.ai/docs/contents/quickstart.md` (§Crawl subpages).
**Retrieved:** 2026-11-29T23:48:59Z
**Implication for the spec:**
- A subpage's failure is not a per-URL status. It is an absent or shorter `subpages[]` array. In `extended`, a notice can report it.
- "System constraints" leaves the clamp to us. D8 grounds it in politeness × deadline.

**Outline delta:** EXTENDS B1 §4.2 (response nesting; per-subpage failure semantics).

### F3 — User-triggered fetchers across four vendors: robots "may not apply" to user-named fetches, and the user identity does not decide search inclusion

**Claim:**
- **Exa (ExaUser, page updated 2026-11-02):** ExaUser fetches a page live when a user, or an application built on the Exa API, asks for its current content, and is not used for automatic crawling. "Because fetches are initiated by a user, robots.txt rules may not apply." ExaUser does not decide whether content may appear in Exa search; site owners manage search opt-outs and automatic crawling through ExaSearchBot in robots.txt. Every request is signed (RFC 9421), there is no scheduled or background crawling, and it does not bypass logins, paywalls or CAPTCHAs.
- **ExaSearchBot (2026-11-13):** "Pages Exa fetches on a user's request, rather than by crawling, go out as ExaUser." noindex removes a page "after it next re-fetches it".
- **OpenAI (ChatGPT-User):** "not used for crawling the web in an automatic fashion. Because these actions are initiated by a user, robots.txt rules may not apply." "ChatGPT-User is not used to determine whether content may appear in Search." Exa's wording mirrors this almost word for word.
- **Google (user-triggered fetchers):** "Because the fetch was requested by a user, these fetchers generally ignore robots.txt rules." Google publishes their IP ranges separately.
- **Perplexity (Perplexity-User):** "Since a user requested the fetch, this fetcher generally ignores robots.txt rules."

**Status:** VERIFIED
**Evidence class:** E2 (Exa), E4 (other vendors' official docs)
**Evidence:** `https://exauser.crawler.exa.ai/`; `https://crawler.exa.ai/`; `https://platform.openai.com/docs/bots`; `https://developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers`; `https://docs.perplexity.ai/guides/bots`.
**Retrieved:** 2026-11-29T23:49:35Z (Exa); 2026-11-29T23:50:09Z (others)
**Implication for the spec:**
- (a) For a URL the user names, generic robots groups do not block the fetch (D7).
- (b) Fetches by the user identity must not, by themselves, put content into search. That is the head-admission and index-eligibility rule in D6.
- (c) Exa's "may not apply" leaves room to honour an explicit opt-out aimed at the user token, which we do (D7).

**Outline delta:** CORRECTS 11_B1 D10's "live fetches … obey robots" (CF-C6-1); CONFIRMS HD-11's "own policy semantics (robots …)".

### F4 — Compliance profiles: ZDR is available for Contents; HIPAA is cached retrieval only, and omitting freshness fields counts as cache-only

**Claim:**
- ZDR "is available on Growth and Enterprise plans and enabled per team". Contents: "Available". Websets: "Not currently supported".
- HIPAA mode (per request, `compliance: "hipaa"`, Enterprise) "supports cached retrieval only". Compatible: "Use cache-only content: omit freshness fields, or set `maxAgeHours: -1` on `/contents`". Incompatible (400): "Freshness settings that require a live fetch, such as `maxAgeHours: 0` or a positive `maxAgeHours`", and `summary`. HIPAA "includes Zero Data Retention … Exa does not persist PHI."
- How ZDR interacts with live-fetch caching or write-back is **not documented** (unknown).

**Status:** VERIFIED (docs); the ZDR × write-back behaviour is UNVERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/admin/security/zero-data-retention.md`; `https://exa.ai/docs/admin/security/hipaa.md`.
**Retrieved:** 2026-11-29T23:49:10Z
**Implication for the spec:**
- Under HIPAA, an omitted `maxAgeHours` on `/contents` must behave as `-1`: no live fall-through on a miss. B1 D10 row 17 rejects only explicit live options. This refines it (CF-C6-4).
- The ZDR write-back rule is ours to set (D6; q-candidate).

**Outline delta:** REFINES 11_B1 D10 row 17.

### F5 — RFC 9111: caches may collapse requests; a client's `max-age` refuses stale responses; staleness needs permission or disconnection; `only-if-cached` yields 504

**Claim:**
- §4: a cache may "'collapse requests' — or combine multiple incoming requests into a single forward request upon a cache miss … Note, however, that if the cache cannot use the returned response for some or all of the collapsed requests, it will need to forward the requests in order to satisfy them, potentially introducing additional latency."
- §5.2.1.1: the `max-age` request directive means "the client prefers a response whose age is less than or equal to the specified number of seconds. Unless the max-stale request directive is also present, the client does not wish to receive a stale response."
- §4.2.4: "A cache MUST NOT generate a stale response unless it is disconnected or doing so is explicitly permitted by the client or origin server (e.g., by the max-stale request directive …)".
- §5.2.1.7: under `only-if-cached` a cache responds "with either a stored response … or a 504 (Gateway Timeout)".
- §4.3: validation (conditional requests) lets the origin confirm a stored response.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9111.txt` (June 2022).
**Retrieved:** 2026-11-29T23:50:09Z
**Implication for the spec:**
- `maxAgeHours: N` is the request `max-age` with an explicit, documented stale-on-error permission (F1). That is RFC-shaped as long as staleness is **visible** (D3: `STALE_CONTENT` notice; `observedAt` in `extended`).
- `-1` is `only-if-cached`, with `CONTENT_NOT_CACHED` in place of 504.
- Collapsed requests that cannot use the shared response must be forwarded. That is exactly the profile-mismatch and requester-only cases (D2, D3).
- Validation is a legitimate way to meet freshness (D5).

**Outline delta:** EXTENDS B1 D10 with the HTTP-cache analogy and the visible-staleness rule.

### F6 — RFC 5861: `stale-if-error` and `stale-while-revalidate` bound staleness and require it to be visible

**Claim:**
- `stale-if-error`: "when an error is encountered, a cached stale response MAY be used to satisfy the request, regardless of other freshness information". "An error is any situation that would result in a 500, 502, 503, or 504". Stale responses "SHOULD still be visibly stale when sent".
- `stale-while-revalidate`: caches "MAY serve the response … after it becomes stale, up to the indicated number of seconds", while revalidating "without blocking".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc5861.txt` (May 2010).
**Retrieved:** 2026-11-29T23:50:09Z
**Implication for the spec:**
- Exa's `N > 0` fallback is a `stale-if-error` with unbounded age. Ours triggers on fetch failure, timeout or C6 shedding, and always discloses (D3, D11).
- **Stale-while-revalidate is not allowed on the request path.** Exa's contract says "older pages are fetched fresh" (F1), so serving stale first would break `N`. Background revalidation is allowed only as a C2 refresh hint (D6).

**Outline delta:** CONFIRMS B1 D10 option (b) for `0`.

### F7 — An OSS single-flight primitive: one in-flight execution per key, shared results, and an explicit "forget"

**Claim:** Go's `x/sync/singleflight` "provides a duplicate function call suppression mechanism". `Do` keeps only one execution in flight per key; a duplicate caller waits for the original to complete and receives the same results. A `shared` flag reports whether the value went to several callers. `DoChan` returns a channel instead of blocking. `Forget` makes future calls start a new execution "rather than waiting for an earlier call to complete".
**Status:** VERIFIED
**Evidence class:** E4 (OSS library documentation)
**Evidence:** `https://pkg.go.dev/golang.org/x/sync/singleflight`.
**Retrieved:** 2026-11-29T23:50:09Z
**Implication for the spec:**
- The primitive has **no deadline, cancellation or per-caller policy**, and it is process-local. C6 needs all three: joiners with different deadlines, interest counting, and owner-routed placement so that "process-local" means "one per URL fleet-wide" (D1, D2).
- `Forget` is the successor-flight hook (D2).

**Outline delta:** EXTENDS A6-030 (coalescing) with the deadline and cancellation semantics a library primitive lacks.

### F8 — nginx's cache lock: one request populates, others wait up to 5 s, then go to the origin themselves

**Claim:**
- `proxy_cache_lock` (default off): "only one request at a time will be allowed to populate a new cache element". Other requests for that element wait for the response to appear in the cache, or for the lock to be released, up to `proxy_cache_lock_timeout` (default 5 s).
- `proxy_cache_lock_age` (default 5 s): if the populating request "has not completed for the specified time, one more request may be passed to the proxied server".
- `proxy_cache_use_stale … updating` "permits using a stale cached response if it is currently being updated", and `proxy_cache_background_update` updates "while a stale cached response is returned".

**Status:** VERIFIED
**Evidence class:** E4 (official docs of an OSS server)
**Evidence:** `https://nginx.org/en/docs/http/ngx_http_proxy_module.html`.
**Retrieved:** 2026-11-29T23:50:09Z
**Implication for the spec:**
- A lock timeout shorter than the origin's latency turns coalescing back into a stampede at exactly the moment the origin is slow.
- C6's joiners therefore wait for the flight's own outcome, never for a fixed lock timeout.
- `lock_age`'s "one more request" is the right shape for a successor, but only for transient failures and only once (D2).

**Outline delta:** EXTENDS A6-030.

### F9 — Varnish: request coalescing is automatic; releasing a large waiting queue is itself a thundering herd; grace serves stale while one fetch runs

**Claim:**
- When several clients request the same page, Varnish sends one request to the backend and holds the others; this is "request coalescing", and Varnish does it automatically.
- At thousands of hits per second the queue of waiting requests "can get huge", with two problems: a thundering herd when a thousand waiting threads are released at once, and the wait itself.
- Grace serves an object "for some time after the TTL has expired, while Varnish fetches a new version". If grace has run out and a backend request is ongoing, "the request will wait until the backend request finishes".

**Status:** VERIFIED
**Evidence class:** E4 (OSS documentation)
**Evidence:** `https://www.varnish.org/docs/users-guide/vcl-grace/` (the old `varnish-cache.org` URL redirects there).
**Retrieved:** 2026-11-29T23:51:43Z
**Implication for the spec:**
- Release joiners with a completed result, not with permission to fetch (D2).
- Grace is the analogue of our `N > 0` fallback, but Exa's contract allows it only after a failed fetch (F1, F6).

**Outline delta:** EXTENDS A6-030.

### F10 — A CDN's waiting list: uncacheable responses serialise the queue, a maximum wait time fails fast, and "clustering" sends every fetch for an object through one node

**Claim:**
- Request collapsing combines "multiple requests for the same object into a single request to origin". The example given: 50 req/s at a 500 ms fetch means "25 concurrent requests for the same object" without it.
- If the response is not cacheable, the next queued request goes to origin and the rest form a new queue, so requests are sent "consecutively, not concurrently"; this can create response times of several minutes.
- On timeouts or errors, queued requests "likely [create] new fetches and new queues". The documented fix is a maximum wait: "fail such requests quickly … rather than leaving them in a lengthy queue", which gives "much faster and more predictable end user latency, and much lower origin traffic when the origin is exhibiting problems".
- "Clustering" forwards each request to the server in the POP responsible for storing that object (the fetch server), so all fetches for one object go through a single cache node that collapses them. Disabling it reduces "the ability to collapse concurrent requests that originate on different delivery servers".
- A response marked `private` "is good for only one user": queued requests "must now be dequeued and their requests processed individually".

**Status:** VERIFIED
**Evidence class:** E4 (vendor engineering documentation)
**Evidence:** `https://www.fastly.com/documentation/guides/concepts/edge-state/cache/request-collapsing/`.
**Retrieved:** 2026-11-29T23:51:43Z
**Implication for the spec:**
- (a) Route each URL to one owner, which is our cell (D1).
- (b) Never let a failure re-form a serial queue: share the outcome, plus at most one successor (D2).
- (c) Fail fast against the deadline (D4).
- (d) "Requester-only" results (noindex, crawler-disallowed) behave like `private`: they are shared only with live-path joiners who are themselves asking for a live fetch, and never with cached-path readers (D3).

**Outline delta:** EXTENDS A6-030; CONFIRMS C4 D1's routing as the coalescing placement.

### F11 — A competitor's max-age cache: no stale data, cache hits only when fetch options match, cached results still billed

**Claim:** Firecrawl's scrape `maxAge` defaults to 172,800,000 ms (2 days), soft-capped at 7 days. `maxAge: 0` "bypasses the cache entirely". "You'll never get data older than your specified maxAge." "For a cache hit, these parameters must match exactly between the original and subsequent requests: url, mobile, location, waitFor, blockAds, screenshot …, and enhanced proxy mode." Caching is skipped for custom headers or browser actions. "Cached results still cost 1 credit per page." `storeInCache: false` keeps a result out of the cache, and ZDR keeps content from being stored at all.
**Status:** VERIFIED
**Evidence class:** E2 (competitor docs; class as in 03_A3)
**Evidence:** `https://docs.firecrawl.dev/features/fast-scraping`.
**Retrieved:** 2026-11-29T23:50:09Z
**Implication for the spec:**
- The cache key must include every option that changes the fetched bytes (fetch profile, D2), and none that only change post-processing (extraction options).
- Billing cache hits in full is industry practice (B1 D6).
- Exa differs from Firecrawl in having a stale fallback for `N > 0`. That is an Exa-exact behaviour we keep.

**Outline delta:** CONFIRMS B1 D6 (cache hits billed in full); CONFIRMS 03_A3's "table stakes" classification.

### F12 — Sources fetched but not used

- *Scaling Memcache at Facebook* (NSDI 2013; leases against thundering herds): the PDF was fetched, but its text could not be extracted (compressed font streams; no PDF tool available locally). **INACCESSIBLE** for content, so no claim from it is made.
- Parallel's fetch-policy page (`https://docs.parallel.ai/search/fetch-policy`) returned **HTTP 404** at 2026-11-29T23:51:43Z. The comparison relies on 03_A3's earlier read (`fetch_policy.max_age_seconds`) and is not re-cited as fresh.

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C6** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C6-01** | `Resolve` (RPC, region-local) | Contents front (CT-B1-03), H2 `LiveFetch` operator for Search content, I4 tools (through CT-B1-03) | `Resolve(ExecContext CT-H2-1, AdmissionContext CT-J1-1, items[{url or id, policy ∈ {omitted, N, 0, -1}, T}], subpages?, subpageTarget?, need{raw, parsed, extractor_version}) → per item {state ∈ success/error, compat_source ∈ cached/crawled/omitted, content_origin ∈ index_cache/live_fetch/render/entity_revision, observed_at (t_fetch), obs_id?, content_ref (blob ref or RAM handle), error{tag, http_status?}, notices[] (STALE_CONTENT, CLAMPED_VALUE, LIVE_TRUNCATED…), subpages[]}`. Never re-ranks. Pure from the caller's view: a retry with the same inputs returns an equivalent result, with no second write-back effect (INV-16) |
| **CT-C6-02** | Flight protocol (RPC/stream, front → owner flight shard) | C6 fronts | `JoinOrStart(key, need{min_t_fetch, max_age?}, interest{request_id, team, deadline_remaining_ms, criticality}) → stream{QUEUED(predicted_wait), FETCHING, DONE(outcome, handle), FAILED(outcome), REJECTED(reason)}`; `Release(interest_id)`. The shard owns the flight's lifetime. Idempotent on `interest_id` |
| **CT-C6-03** | Head-admission record (fields on CT-C4-03 → CT-B3-10) | E1 head service, docs pipeline (D3), C1, K2 | `actor = user_fetch`, `flight_id`, `admission{shared_head: bool, index_eligible: bool, reasons[] ⊆ {noindex_header, noindex_meta, crawler_robots_disallow, robots_unknown, tenant_private, retention_zdr, region_pinned, suppressed, quality_gate, regression_gate, non_200}}`. Computed once at commit and stored with the observation, so the policy versions are recorded (INV-1 metadata) |
| **CT-C6-04** | Live-fetch signals (event stream, aggregated) | C2 (CT-C2-05 `stale_miss_count`, `live_changed_count`), C1 demand gate (15_C1 D7), K2 | per region, hour and `doc_key` or `host_key`: stale misses (B1 rows 2/5/8b), live-changed by C2's gate, live failures by class. ZDR and region-pinned traffic are excluded, and the k-tenant gate applies (16_C2 D8) |
| **CT-C6-05** | Live-quota and fairness config (per team) | read from J1/J2's key directory | `{live_rate, live_burst, live_inflight_cap, host_share_cap}`, defaults per plan (N13), changed through the key directory (CT-J2-04) |

**Consumed by C6:**
- CT-C4-01 permits (classes `user_page`, `user_subpage`; C6 mints them in its role as admission authority for the user identity).
- CT-C4-02 gateway fetch API.
- CT-C4-07 assignment table, read by the C6 router to find the owner cell.
- CT-C4-03 → E1 commit (P-OBS).
- CT-B3-07 deny set (C6 is an enforcement point).
- Content head store (24_E1 §interfaces; RM-C at `C`) and CT-E1-1 blob read.
- CT-C1-05 normaliser `p`, which the gateway also uses for the coalescing key (15_C1).
- C3 policy: robots verdicts per identity, host rate and concurrency, reserved user share and backoff. This is **assumed** (C3 note absent).
- D1 extractor at its pinned version.
- C5 render request (assumed; C5 note absent).
- CT-J1-1 AdmissionContext and CT-H2-1 ExecContext.

**Contract consequences.**
- For H2: `LiveFetch` is a single non-hedged node per result, after hydration, with its own `T`. Its timeout reason is `live_fetch_timeout` in CT-H2-4.
- For E1: an ingest flag that the head service must honour (`shared_head = false` means history only).
- For C4: a `user_page` permit may carry validators from the head (D5), and the user-class retry policy is deadline-bounded (D4).

---

## 4. Data model

**Fetch profile** (the coalescing and cache-key dimension; extends B3 D1's representation profile):
`profile = {actor: user_fetch, region, retention: standard | zdr, tenant_scope: public | tenant:<id> (C3), render_mode: auto | static (internal), fetch_class: user_page | user_subpage}`.
Extraction options (`text.maxCharacters`, `includeHtmlTags`, sections, `linkStyle`, `verbosity`), highlights and summaries are **not** in the profile. They are computed per request from the shared raw payload (A6-031).

**Flight** (RAM, owner flight shard; never persisted):
`{flight_id = H(region, leader request_id, ordinal), key = (url_key@p, profile_hash), state ∈ {HOST_QUEUED, FETCHING, EXTRACTING, RENDERING, DONE, FAILED, CANCELLED}, t_created (monotonic), fetch_deadline (monotonic; fixed at mint), interest{interest_id → (request_id, team, deadline, live_path: bool)}, permit_id, g, validators_used?, outcome (CT-C4-03 class), t_fetch (gateway clock, W3), raw_handle, parsed_handle, flags{noindex, crawler_disallowed, requester_only}, successor_of?}`.

**Recent-live entry** (RAM, owner shard; TTL ≤ 60 s from `t_fetch`):
`{key, t_fetch, outcome, digest, raw_handle, parsed_handle (extractor artifact key), flags{requester_only, head_admitted}, obs_id?}`.
- `requester_only` entries serve only requests on the live path (D3).
- **Negative entries** keep their own TTL: `CRAWL_NOT_FOUND` (404/410, NXDOMAIN) 60 s; 5xx and timeouts 10 s; 429 until `Retry-After`, as a host-level signal to C3; guard refusals 60 s.

**Host user queue** (inside C4's gateway host state, extended):
- C4 already holds `outstanding_user` and `reserved_user_share`.
- C6 adds per-team deficit counters and a FIFO per team.
- The predicted wait is `ŵ = position_in_user_DRR ÷ user_rate`, where `user_rate` is the share of the host limit currently available to user work. That share is at least the reserved share and up to the full host limit when background work yields (A6-021: user work may jump the queue but never exceed the host limit).

**Tenant live quota** (C6 limiter; region-local soft state, the J1 pattern):
`{team, region} → {GCRA tat for live URLs, in_flight lease count (TTL = T_max + 5 s)}`.

**Committed observation** (E1, through CT-C4-03; the B3 D1 dedup key refined):
- `dedup_key = (url_key, profile, flight_id)`: one observation per flight, never one per joiner.
- `g` in the home region is the owner vbucket's `(assignment_epoch, seq)`, the same domain as the crawler's, so one vbucket orders both. In a read region, `g = (region, gateway_epoch, seq)` and appears only on region-local cache entries.
- The CT-C6-03 admission record.

**Error mapping** (C4 outcome class → B1 per-URL tag; `httpStatusCode` describes the target page):

| C4 outcome (CT-C4-03) | Per-URL result | `httpStatusCode` |
|---|---|---|
| `ok_200` (+ `cap_truncated`) | success, `crawled`; truncation is an `extended` notice | — |
| `not_modified_304` (validated, D5) | success, `crawled`, head body with the new `observedAt` | — |
| `client_4xx(404 \| 410)`, `dns_nxdomain` | `CRAWL_NOT_FOUND` | 404/410; null for NXDOMAIN |
| `client_4xx(other)`, `rate_limited_429`, `server_5xx` | `CRAWL_HTTP_{n}` | n |
| redirect hop cap (> 5) | `CRAWL_HTTP_{last 3xx}` (C4 D5) | last 3xx |
| `timeout(phase)` before `T` (C4 timers) | `CRAWL_TIMEOUT` | null |
| the deadline `T` reached (including predicted, D4) | `CRAWL_LIVECRAWL_TIMEOUT` | null |
| `guard_refused(scheme \| port)` | `UNSUPPORTED_URL` | null |
| `guard_refused(private_address \| mixed_answers)`; deny basis blocks live fetch; explicit user-token robots Disallow | `SOURCE_NOT_AVAILABLE` (suppression never disclosed, B3 D11) | null |
| `unsupported_type(mime)` | `UNSUPPORTED_URL` (PROPOSED; Exa's semantics for the tag are undocumented) | the page's status |
| `connect_fail`, `reset`, `tls_fail`, `dns_fail`, `decode_fail` | `CRAWL_UNKNOWN_ERROR` | null |
| live quota exhausted (D9) | `N > 0` with `c`: stale fallback; otherwise `LIVE_FETCH_QUOTA_EXCEEDED` (new tag in the open set, B1 D4) | null |

---

## 5. Design

```
                     GATEWAY (J1): auth · QPS · AdmissionContext (CT-J1-1) · request deadline T+2 s
                                         │
   ┌─────────────────────────────────────▼───────────────────────────────────────────────┐
   │ C6 FRONT (stateless, per region; also H2's LiveFetch operator target)                │
   │  per URL: ① normalise (p) ② deny check (E) ③ view shape: entity page / render → no   │
   │  fetch (rows 18–19) ④ content head at C (age = t_req − t_fetch) ⑤ policy → cached?   │
   │  ⑥ live path: team quota (GCRA + in-flight) ⑦ route by vbucket(url) (CT-C4-07)       │
   └───────────────┬─────────────────────────────────────────────────┬────────────────────┘
                   │ JoinOrStart (CT-C6-02)                          │ (EU region)
   ┌───────────────▼─────────────────────────────────────────────┐   ▼ EU flight shard (by url_key)
   │ CRAWL CELL (owner of vbucket) — C4 D1                        │   + leased per-host user
   │  C6 FLIGHT SHARD: recent-live tier (≤ 60 s) · negative tier  │     sub-budget from home
   │   · in-flight table (key → flight, interest set)             │     owner (C4 D2); floor
   │   · successor rule · requester-only flags                    │     25%·limit on partition
   │        │ new flight: mint user_page permit (g, T, validators)│
   │        ▼                                                     │
   │  EGRESS GATEWAY (C4): permit check → host queue (user DRR    │
   │   per team, reserved share, never > host limit) → guard →    │
   │   sign as user identity → fetch (≤ 5 hops) → caps            │
   │        │ outcome                                             │
   │  extract (D1, pinned version) → [render via C5 if needed and │
   │   deadline allows] → admission predicate (D6)                │
   │        │                         │                           │
   │        ▼ results to all joiners   ▼ P-OBS via spool → E1 (history; head iff admitted)
   └─────────────────────────────────────────────────────────────┘         │
                                                                           ▼ CT-C6-04 → C2, C1 gate
```

**A Contents request with `maxAgeHours` omitted, 5 URLs (the common path).**
1. The front normalises each URL and checks the deny set.
2. Four URLs have a head `c`, so B1 row 1 applies: they are served from the content store (RM-C) and pay no C6 fetch cost.
3. One URL has no `c`, so row 2 applies. The front checks the team's live quota, then routes to the owner shard.
4. The shard finds no recent-live entry and no flight. It mints a `user_page` permit with fetch deadline `T − elapsed`.
5. The gateway queues the request on the host's user DRR. The predicted wait is 0.4 s, so the request is admitted. The fetch takes 1.6 s.
6. D1 extracts the body, the admission predicate passes, and the result streams back. `source: crawled`; `extended` adds `contentOrigin: live_fetch` and `observedAt`.
7. The observation commits asynchronously through C4's spool. The head advances by W1.

**A Search `auto` request with `maxAgeHours: 1`.**
1. H2 ranks against the bound release `R` as usual. H5 hydrates the indexed observations.
2. For each of the top results whose **indexed** `t_fetch` is older than 1 h (B3 D7), H2 calls `Resolve`. C6 first checks whether the **content head** holds a newer admissible copy within 1 h. If so, it serves that copy, which is a content replacement like a live fetch, disclosed by `observedAt` (refines B3 D7; CF-C6-3).
3. Otherwise C6 fetches live. If the fetch fails, row 6 applies: H5 keeps the indexed content and emits `STALE_CONTENT` (on Search, in both profiles).
4. Ranking never changes (B1 D9).

**Twenty agents ask for one product page with `maxAgeHours: 0` within 3 s.**
1. All 20 route to the owner shard.
2. The first starts a flight, and 19 join it.
3. One fetch runs. All 20 receive the same bytes and `observedAt`, and each is metered in full.
4. Requests in the next 57 s reuse the recent-live entry (`t_fetch ≥ t_req − 60 s`).
5. The origin sees one request per minute (N8).

**Contents with `subpages: 10, subpageTarget: ["pricing"]`.**
1. The start page resolves first: from cache or live.
2. Its same-site links are ranked, with `pricing` matches first.
3. Each subpage resolves under the request's freshness rule. Cached ones are free. Live ones join that host's user DRR within the budget of N10.
4. Results nest under the start URL. If budget runs out, fewer than 10 are returned, with `CLAMPED_VALUE` in `extended` (D8).

---

## 6. Decisions

### D1 — Owner-routed flights: a stateless C6 front per region, and flight shards co-located with C4's crawl cells

**Decision:**
- **The front** is stateless and runs in every region. It normalises, checks the deny set, resolves view shapes and heads, applies quotas, and routes live work.
- **Routing.** A live URL routes to the **flight shard on the C4 cell that owns `vbucket(url)`** (CT-C4-07). The shard holds the recent-live tier, the negative tier and the in-flight table, all in RAM.
- **Ownership changes.** A vbucket handover moves the shard's responsibility. In-flight flights finish on the old owner only if its gateway still admits them. Otherwise they fail as `CRAWL_LIVECRAWL_TIMEOUT` or as a stale fallback (C4 D2's quiet period also applies to user permits). Recent-live entries are dropped. That is safe: an empty tier means one extra fetch, never a stale serve.
- **Read regions.** Flight shards are partitioned by `url_key` across the region's gateway nodes (D10).

**Options considered:**
- (a) coalesce in each front process, as a library single-flight (F7);
- (b) a distributed lock or lease per URL in a shared KV;
- (c) a dedicated live-fetch fleet with its own egress;
- (d) owner-routed shards on the C4 cell (chosen).

**Why not the others:**
- (a) gives up to *F* concurrent fetches for one URL with *F* fronts. Coalescing degrades exactly when the URL is hot. This is the "disabling clustering" loss that F10 describes.
- (b) adds a KV round trip to every live URL, needs fencing anyway, and still has to reach the owner gateway for the host budget.
- (c) duplicates the guard, identity and egress, and splits per-host accounting across two fleets. That is precisely what HD-11's "shared admission accounting" forbids (C4 §7.2).
- (d) adds no hop beyond the one C4 already requires, because a user fetch must reach the owner gateway anyway. It makes the URL's coalescing point and the host's budget the same node.

**Evidence class:** E4 (F7, F10), E5 (C4 D1)
**Invariant:** **INV-C6-a** (at most one flight per (key, owner) at any instant; at most one completed live fetch per (key, owner) per 60 s for any one profile, except an explicit successor); INV-6 (a host budget is charged once per flight).
**Failure mode:** **The owner cell is lost mid-flight.** *Effect:* its joiners see a stream break. *Recover:* the front returns, per URL, a stale fallback (`N > 0`) or `CRAWL_LIVECRAWL_TIMEOUT`. It does not retry on the new owner unless the remaining deadline ≥ the new owner's quiet period plus the predicted fetch time, which at Q ≈ 33 s is almost never. A cell loss costs one quiet period of live fetches for 1/15 of hosts.
**Implication for the spec:** C4 hosts the flight shard as a module of the cell (REQ-C6-01). The front reads CT-C4-07 with the same freshness rule as gateways.
**Outline delta:** REALISES HD-11 for user fetch; CONFIRMS 18_C4 "Contract consequence for C6".

### D2 — The flight key is (url_key, fetch profile); freshness is a join predicate; deadlines and failures follow explicit rules

**Decision:**
- **Key.** `(url_key under p, profile)` (§4). Extraction options are not part of the key (F11). Profiles never mix regions, retention classes or tenant scopes (B1 D10; INV-10; Q-33).
- **Join predicate.**
  - A live-path request (rows 2, 5, 8, 8b) joins any in-flight flight of its key. The flight's `t_fetch` will exceed the joiner's `t_req`, so `0`'s 60 s bound holds automatically.
  - It reuses a recent-live entry if `t_fetch ≥ t_req − 60 s` for `0`, or `t_req − t_fetch ≤ N` h for `N`.
- **Fixed flight deadline.** A flight's `fetch_deadline` is fixed at mint as the leader's remaining `T`. Joiners never extend it, because a permit's deadline is immutable (CT-C4-01).
- **Interest counting.**
  - A joiner whose own deadline passes stops waiting (`Release`) and gets `CRAWL_LIVECRAWL_TIMEOUT` or a stale fallback. The flight continues (A6-030).
  - When interest reaches zero, the flight is cancelled if response headers have not arrived. Otherwise it completes, bounded by its deadline, so that the fetch's cost becomes a write-back rather than waste.
- **Failure sharing.** On `FAILED`, every joiner receives the same outcome.
- **Successor rule.** Exactly one **successor flight** may start, and only if:
  - the failure class is transient (`timeout(connect | ttfb)`, `connect_fail`, `reset`, `dns_fail`, `server_5xx` without `Retry-After`);
  - and at least one joiner has remaining deadline ≥ `min_successor_budget` (PROPOSED 3 s).
  
  The successor's joiners are the subset with that budget. A successor never begins a chain: its own failure is final for the request (F8 `lock_age`; F10's warning).
- **Requester-only results** (noindex, crawler-disallowed, D3) are shared with joiners and recent-live readers **on the live path only**.

**Options considered:**
- (a) the freshness bound in the key (one flight per (key, N));
- (b) joiners extend the flight's deadline;
- (c) per-joiner refetch after a failure (nginx after its lock timeout; Fastly's re-queue);
- (d) the chosen predicate, fixed deadline and single successor.

**Why not the others:**
- (a) fragments hot URLs across N values and gains nothing: any fresh flight satisfies every live-path N.
- (b) breaks C4's single-use, deadline-bound permit, and lets one long-`T` caller hold a host slot for 90 s on behalf of short-`T` callers.
- (c) is the stampede or serial queue the evidence warns against: 19 joiners refetching a host limited to 1 fetch/s guarantees 18 timeouts and 19 wasted host slots (N8).

**Evidence class:** E4 (F5, F7–F10), E2 (F1), E5
**Invariant:** INV-C6-a; **INV-C6-b** (a `0` response never carries `t_fetch < t_req − 60 s`); INV-10 (no cross-region join); INV-16 (one observation per flight).
**Failure mode:** **A short-`T` leader starts a flight, and long-`T` joiners pile on while the origin is slow.** *Effect:* the flight times out at the leader's deadline. *Recover:* one successor runs with the long-`T` joiners. The origin sees two requests, not N.
**Implication for the spec:** REQ-C6-03…06. B1's coalescing rule is realised at the owner and is cross-tenant for public profiles.
**Outline delta:** EXTENDS A6-030 (deadlines, successor, requester-only); CONFIRMS REQ-B1-19.

### D3 — The resolution order and cache tiers

**Decision.** Per URL, in this order:
1. **Deny check** at the request's bound epoch `E` (the current epoch; B3 D4/D11). A basis that blocks live fetch (owner request, legal, erasure, blocking policy) returns `SOURCE_NOT_AVAILABLE` on every row. noindex is not blocking.
2. **View shape.** Entity-page URLs serve the current revision (row 19). Render-on-request URLs render from the live store (row 18). Neither ever triggers a web fetch, whatever the freshness bound (a design choice; Q-51; ADR-081).
3. **Content head `c` at `C`.** This is the newest admissible observation by W1, read through the head store; noindex and suppressed copies are not admissible. `age = t_req − c.t_fetch`, with `t_req` the gateway arrival time (B3 D2).
   - Policy omitted with `c`, `-1` with `c`, or `N` with `age ≤ N` h: return `cached`.
   - `-1` without `c` → `CONTENT_NOT_CACHED`.
   - **Under `compliance: hipaa`, omitted is treated as `-1`** (F4).
4. **Recent-live tier** (owner shard; ≤ 60 s). Live-path requests reuse it per D2's predicate, and requester-only entries are honoured. Negative entries answer with their stored outcome.
5. **In-flight flight**, by join.
6. **New flight**, under quota (D9) and the host-queue prediction (D4).

**Fallbacks.**
- Under `N > 0`, a failed, timed-out, quota-refused or shed live attempt returns `c` if it exists (row 6, `STALE_CONTENT`).
- Under `0`, there is never a fallback (row 8b).
- Omitted with no `c` returns the per-URL error (row 2).

**Tiers (and what each caches):**

| Tier | Where | Key | Holds | Lifetime | Shared across tenants |
|---|---|---|---|---|---|
| T1 content head | E1 head store (per region) | `url_key` | the newest admissible observation | until superseded (W1) | yes (public, admitted only) |
| T2 recent-live | owner shard RAM | `(url_key, profile)` | raw + parsed body, flags | ≤ 60 s from `t_fetch` | public profiles yes; requester-only entries live-path only |
| T3 negative | owner shard RAM | `(url_key, profile)` | error outcome | 10–60 s by class | yes |
| T4 in-flight | owner shard RAM | `(url_key, profile)` | the flight | its fetch deadline | as T2 |
| T5 parsed content | E1 / NVMe cache | `(obs_id, extractor artifact)` | D1 output | per E1 | yes |
| T6 region-local cache (pinned tenants) | read region | `(url_key, profile)` | live results of pinned tenants | head TTL rules (51_J2 D7) | within region and profile |

**Options considered:**
- (a) one cache (the head) for everything;
- (b) a stale-while-revalidate tier on the request path (F6, F9);
- (c) the tiered order above.

**Why not the others:**
- (a) forces every requester-only result (noindex) through the shared head, which B3 forbids (FS-26), or forces a refetch per request.
- (b) breaks Exa's "older pages are fetched fresh" (F1): a stale-first answer violates `N`.

**Evidence class:** E2 (F1, F4), E4 (F5, F6, F10), E5
**Invariant:** INV-4 (the deny check runs before any tier and again at response, D11); INV-7 (age on the observation clock only); INV-8 (stale fallback disclosed); INV-C6-b.
**Failure mode:** **The head store is slow or down.** *Effect:* the cached path fails. *Recover:* the front treats an unreachable head as "no `c`" **only** for policies that permit a live fetch (omitted, `N`, `0`). `-1` returns `CONTENT_NOT_CACHED`. The live share then spikes, and D11's shedding protects the hosts. K2 alarms on the head-store error rate.
**Implication for the spec:** E1 exposes a head read that returns `{obs_id, t_fetch, admissible flags}` (REQ-C6-07). H5 calls C6 for Search freshness after hydration.
**Outline delta:** REFINES B1 D10 row 17 (HIPAA omitted → `-1`); REFINES B3 D7 (Search may take a newer head copy before fetching live); CONFIRMS A6-031 (raw vs parsed tiers).

### D4 — Deadline budgeting and predictive host-queue admission

**Decision:**
- **Clock.** `T` runs from `t_req` (lane L4: `t_fetch − t_req ≤ T`). The flight's fetch deadline is `T − elapsed − extract_reserve`, where `extract_reserve` is PROPOSED at 300 ms for HTML and 1 s for PDF and office files (D1 measures it). The request deadline is `T` + 2 s (B1 §4.2).
- **Predict before queueing.** At the gateway, `ŵ = queue position ÷ available user rate`. If `ŵ + p50_fetch(host) > remaining`, the URL fails fast, before any network work. It gets `CRAWL_LIVECRAWL_TIMEOUT`, or a stale fallback under `N > 0`. Fastly's documented fix is to fail early rather than wait (F10). `p50_fetch(host)` comes from C4's per-host timings, with a global default of 1 s.
- **Retries inside a flight** (refining C4 D10 for the user classes): at most **one** retry, only for `connect_fail`, `reset` and `dns_fail`, with 250 ms jittered backoff, and only if `remaining ≥ 2 × p50_fetch`. There is no retry on a TTFB timeout or a 5xx: the host is slow, and a retry costs another slot. `429`/`503` with `Retry-After` set host backoff in C3, and the URL fails with `CRAWL_HTTP_{n}`.
- **Render escalation.** If D1 or C5's classifier says the static HTML is a script shell, C6 escalates to C5 only if `remaining ≥ render_p50` (PROPOSED 6 s, `render_service_s`). Otherwise it returns the static extraction, with `LIVE_RENDER_SKIPPED` in `extended`. Live renders use C5's interactive class, about 2% of the render fleet at peak (N12).
- **Never hedge** live fetch (H2 D5). Hedging doubles origin load, and coalescing is the latency tool instead.

**Options considered:**
- (a) wait in the queue until `T` expires;
- (b) a fixed lock or queue timeout (F8);
- (c) predictive admission against the remaining deadline (chosen).

**Why not the others:**
- (a) holds a host slot and a caller for a request that cannot succeed. With N9's ten-URL request, URLs 8–10 time out at exactly `T` after consuming capacity.
- (b) ignores per-request `T`, which ranges from milliseconds up to 90 s.

**Evidence class:** E4 (F10), E2 (F1), E5
**Invariant:** INV-8 (timeouts are typed per URL); A6-021 (user work may preempt background, never exceed the host limit); INV-6 (no attempt without an owner and a budget).
**Failure mode:** **Mispredicted waits** (a host's p50 jumps). *Effect:* some admitted URLs still time out at `T`. *Detect:* the per-host ratio of predicted to actual wait. *Recover:* p50 is an EWMA over 60 s. Persistent mispredictions raise the prediction margin per host.
**Implication for the spec:** REQ-C6-08…10. C4 exports per-host p50 and queue position at the gateway (an extension to CT-C4-02).
**Outline delta:** EXTENDS 18_C4 D10 (deadline-bounded retries for user classes).

### D5 — Conditional revalidation on the live path

**Decision:**
- When a head `c` exists but is too old (rows 5 and 8b with `c`), the `user_page` permit carries `c`'s validators (ETag, Last-Modified).
- A `304` produces a **validation observation**: no body, `dedup_of = c.obs_id` (24_E1 pointer observations), and `t_fetch` = now. The response is `c`'s bytes with the new `observedAt`, and `source: crawled`.
- **For `maxAgeHours: 0`,** validators are sent only to hosts whose **validator reliability** is ≥ 0.99. Reliability is measured by C2/C4 as the fraction of 304s that a later full fetch confirms by an unchanged digest. Other hosts get an unconditional GET.

**Options considered:**
- (a) never send validators on the live path;
- (b) always send them;
- (c) send them gated by host reliability for `0`, always for `N` (chosen).

**Why not the others:**
- (a) wastes bytes and latency on unchanged pages. RFC 9111 §4.3 treats validation as a legitimate way to refresh.
- (b) trusts origins that emit static ETags while the content changes. Under `0` the agent asked for *live* content, and a wrong 304 is a silent stale serve.

**Evidence class:** E4 (F5; 18_C4 F3), E5
**Invariant:** INV-C6-b (`observedAt` is the validation instant, and the validation is an observation); INV-1.
**Failure mode:** **An origin returns 304 while its content changed.** *Detect:* the reliability metric falls as later digests differ. *Recover:* the host drops below the threshold for `0`, and C2 also distrusts its validators for refresh.
**Implication for the spec:** REQ-C6-11; K2 measures reliability per host (q-candidate: does a 304 satisfy `0` at all?).
**Outline delta:** EXTENDS 18_C4 D8 to the live path.

### D6 — Write-back: always an observation; the shared head only through an admission predicate; never index admission on its own

**Decision.** For each completed flight:
- **Standard retention, home region.** One observation is committed through P-OBS on the user-fetch representation (`dedup_key = (url_key, profile, flight_id)`; `g` from the owner vbucket). This is asynchronous through C4's spool. The response never waits for the commit (B3 D14).
- **`shared_head = true`** iff all of these hold:
  1. public web, `tenant_scope = public` (Q-33);
  2. `retention = standard`;
  3. not a region-pinned tenant;
  4. outcome `ok_200` or a validated `304`;
  5. no `X-Robots-Tag: noindex` header and no meta noindex (detected inline by D1);
  6. **the crawler identity's robots verdict allows the URL**. The verdict comes from C3's cache. If it is unknown, admit nothing; C3 may fetch robots asynchronously;
  7. not suppressed at commit time;
  8. the **quality gate** passes. D1 must not classify the page as a bot challenge, interstitial, login wall, soft-404 or error template.
  9. the **regression gate** passes: if the head is a crawler observation and the new text is < 20% of the head's length (PROPOSED), the copy stays out of the head until a crawler fetch confirms it.
- **`index_eligible = true`** iff `shared_head` holds **and** the URL is already tracked by C1 through an independent path (crawler discovery, sitemap or feed). Otherwise C6 emits a demand candidate to C1's gate: ≥ k distinct tenants, no capability risk, non-ZDR (15_C1 D7). The docs pipeline (D3) consumes user-fetch observations only when `index_eligible`.
- **noindex is detected inline.** C6 forwards the detection to the removal fast path (B3 D11 RM1, which starts the clock at `t_accept`).
- **ZDR:** nothing is written back. No observation, no demand signal, no stale-miss counter. The result exists only in the request's lifetime and in a ZDR-profile flight (q-candidate).
- **Region-pinned tenants:** the region-local cache T6 only (51_J2 D7). It is an INV-4 enforcement point.
- **C2 signals.** `stale_miss` (a head was too old, or there was none) and `live_changed` (the live digest differs from the head under C2's change gate) flow through CT-C6-04 for non-ZDR, non-pinned traffic.

**Options considered:**
- (a) write every live result into the shared head (the literal B1 D10 reading);
- (b) never write back (live fetch is purely transient);
- (c) the three-outcome rule (chosen).

**Why not the others:**
- (a) **poisons the shared head.** A user fetch that hits a bot challenge would replace good content for every tenant. It would put content that the crawler's robots rules exclude into search, against Exa's "ExaUser is not used to determine whether content may appear in Exa search" (F3). It would also turn one tenant's capability URL into shared, indexable content (15_C1 F15).
- (b) wastes ≈ 8×10⁷ fresh observations a day (N7), and C2 loses its best signal for pages agents need fresh.

**Evidence class:** E2 (F3, F4), E5 (B3 D7, D11; 15_C1 D7; 51_J2 D7)
**Invariant:** INV-1 (every committed fetch is an immutable observation, with its admission record as metadata); INV-4 (noindex content is never in a shared head); **INV-C6-c** (user-fetch content enters a shared head only through the predicate, and the served index only through independent tracking or the demand gate); INV-10; INV-16.
**Failure mode:** **The robots verdict cache is cold for a host** (a new site). *Effect:* the live result is served but not admitted, so the next tenant fetches again. *Recover:* C3 fetches robots asynchronously, and the next flight admits. The cost is one extra fetch, never a policy breach.
**Implication for the spec:** E1's head service honours `shared_head`. D1 exposes inline noindex and quality classifications. C1's gate consumes CT-C6-04. B3 D1's user-fetch dedup key becomes `flight_id` (CF-C6-2).
**Outline delta:** REFINES 14_B3 D7 (the admission predicate); REFINES 11_B1 D10 ("writes back" now has exceptions for ZDR and pinned tenants); CONFIRMS 51_J2 D7; resolves 18_C4 OQ 7 and 15_C1's ZDR gap.

### D7 — Robots semantics for the user identity

**Decision:**
- **User-named URLs** (the `urls`/`ids` of a Contents request, or Search results the caller chose to fetch live) are fetched even where generic groups (`*`, other bots' groups or the crawler's group) disallow them. This follows Exa's documented posture (F3).
- **An explicit group for our user-fetch token** (e.g. `User-agent: <P>User`) is honoured: a Disallow gives `SOURCE_NOT_AVAILABLE`. This gives site owners a control that costs us nothing to honour. Exa's "may not apply" does not forbid it.
- Robots files are fetched and cached under RFC 9309 rules by C3. A user fetch never waits on a robots fetch for a *named* URL. If the user-token verdict is unknown, the fetch proceeds and the group is applied from the next fetch on. If a user-token Disallow is cached, the URL is refused.
- **Subpages** (D8) obey robots for the user token, falling back to `*`. They are automated link-following on the user's behalf, not URLs the user named.
- **Removal bases** that block live fetch (owner request, legal takedown, erasure, blocking policy) always win (B3 D11). noindex does not block the fetch (D6 handles the head).
- **Rate politeness applies regardless of robots:** host limits are shared with the crawler (HD-11).

**Options considered:**
- (a) full robots compliance as the crawler does (B1 D10's text);
- (b) ignore robots entirely, as Google and Perplexity document "generally";
- (c) named URLs exempt, explicit user-token group honoured, subpages compliant (chosen).

**Why not the others:**
- (a) diverges from Exa's documented behaviour. Exa says robots "may not apply", so a page an agent explicitly asks for would fail where Exa returns it: a product-fidelity regression on a C0 surface.
- (b) gives owners no lever, and treats a 100-page subpage crawl as user-named, which it is not.

**Evidence class:** E2 (F3 Exa), E4 (F3 OpenAI, Google, Perplexity), E5
**Invariant:** INV-C4-b (the identity on the wire matches the policy applied); A6-021.
**Failure mode:** **A site owner complains that our user fetcher ignored their `*` Disallow.** *Recover:* point them to the user-token group and the published identity page (C4 REQ-C4-18). K3 records the complaint. A host-level `do_not_fetch` is available through the removal service.
**Implication for the spec:** C3 provides `robots_verdict(identity = user, url, mode ∈ {named, subpage})`. K3 ratifies the policy and publishes the user-token semantics (q-candidate).
**Outline delta:** CORRECTS 11_B1 D10 rules ("obey robots"); CF-C6-1.

### D8 — Subpage expansion: a bounded, cache-first, politeness-limited crawl

**Decision:**
- **Candidates.** Links come from the start page's D1 `extras.links`. They are kept if they are on the start URL's registrable domain (PSL via `p`) or match a `subpageTarget` path (B1 §4.2, PROPOSED). They are de-duplicated by `url_key`, and the start URL itself is excluded.
- **Ranking.**
  1. `subpageTarget` matches in path segments or anchor text;
  2. then main-content links before navigation and footer links (D1 sections);
  3. then document order.
  
  Depth is 1 by default. Depth 2 is allowed only if depth 1 yields fewer candidates than requested and budget remains.
- **Resolution.** Each subpage applies the request's freshness policy to its own URL (B1 §4.2), so the cached ones are free. Live subpages use fetch class `user_subpage` with D7's robots rule.
- **Budget.** Per host, `n_live ≤ host_user_tokens + user_rate × (remaining − p50_fetch)` (N10: ≈ 10 at default `T` and 1 fetch/s). Per request, ≤ 100 in total (contract) and ≤ the team's remaining live quota. Subpage flights coalesce like any other.
- **Response.**
  - `results[i].subpages[]` holds the successful subpages in rank order (F2).
  - A failed or clamped subpage is simply absent. `extended` adds `CLAMPED_VALUE` (with the count) or `SUBPAGES_PARTIAL`.
  - `subpages` > 100 gives `SUBPAGES_LIMIT_EXCEEDED` (exact).
- **Billing.** Each returned subpage content type is a billable page unit (B1 §4.2). An absent one is not billed.

**Options considered:**
- (a) fetch up to the requested count regardless of host limits;
- (b) a fixed cap (e.g. 10) for everyone;
- (c) a budget derived from politeness and deadline (chosen).

**Why not the others:**
- (a) breaks the host limit, which is HD-11's shared accounting.
- (b) is too strict for well-cached sites, where 100 cached subpages cost nothing, and too lax for slow hosts.

**Evidence class:** E2 (F2; 03_A3 F17), E5
**Invariant:** INV-6; A6-021; INV-C4-c (the guard runs on every subpage and hop, C4 D5).
**Failure mode:** **A subpage trap** (calendar or faceted links). *Effect:* bounded by depth ≤ 2, ≤ 100 pages and the host budget. C1's trap heuristics also flag the host.
**Implication for the spec:** REQ-C6-14, 15. B2 adds subpage rows (N11). D1 exposes link sections.
**Outline delta:** EXTENDS 11_B1 §4.2 (the clamp mechanism; nesting); CONFIRMS 03_A3 F17.

### D9 — Per-tenant quotas, fairness and metering

**Decision:**
- **Layer 1 (gateway, J1):** Contents QPS per team (100, exact default) and execution units (0.2 per live URL, 41_H2).
- **Layer 2 (C6, region-local):** a per-team **live-URL GCRA** (PROPOSED defaults `live_rate` 50/s, `live_burst` 500) and an **in-flight cap** (500, a lease with TTL `T_max` + 5 s), where the resource lives (50_J1 D5).
  - Tokens are taken after head resolution, so only URLs actually on the live path are counted.
  - Joining a flight or a recent-live entry still costs a token. Coalescing saves origin load, not the tenant's quota, which keeps quota behaviour predictable.
  - A URL refused by quota takes the D3 fallback, or `LIVE_FETCH_QUOTA_EXCEEDED`.
  - If **no** URL of the request can proceed and none is cached, the request gets a request-level `429` in Contents' envelope (exact for rate limiting).
- **Layer 3 (gateway host queue):** deficit round-robin across teams within each host's user share. There is a per-(team, host) cap of 50% of the host's user share under contention (PROPOSED).
- **Metering** (B1 D6; INV-6):
  - every successful URL is billed per content type, whether it was a cache hit, a coalesced join or a fresh fetch;
  - failed URLs are never billed;
  - a stale fallback is billed as a cached page.
  - Metering event ids are `H(requestId, url index, unit)` (50_J1).

**Options considered:**
- (a) gateway QPS only;
- (b) quota on origin fetches only (coalesced joins free);
- (c) layered, with joins charged (chosen).

**Why not the others:**
- (a) lets one team send 100 req/s × 100 URLs = 10⁴ live URLs/s, ≈ 9× the fleet's mean (the "anonymous scraper" threat, 51_J2 §5.9).
- (b) makes a tenant's quota depend on what other tenants happen to request, which is unpredictable and an information side channel.

**Evidence class:** E2 (B1 D6; F11 billing practice), E4 (50_J1 F5, F12), E5
**Invariant:** INV-6; INV-16 (one metering effect per URL per request).
**Failure mode:** **One team floods one host.** *Effect:* DRR keeps other teams' share, the team's own requests fail fast by D4, and that team's limit is never exceeded.
**Implication for the spec:** REQ-C6-16, 17; J2's quota configuration (CT-C6-05).
**Outline delta:** REALISES 51_J2 §5.9 "per-tenant live-fetch quota".

### D10 — Regions: region-local flights, leased host sub-budgets, a bounded partition floor, no cross-region coalescing

**Decision:**
- In a read region, C6 runs its fronts and flight shards (partitioned by `url_key` over the region's gateways). User fetches egress from the region (04_A4 F18; INV-10).
- **Host budget.** Each region's gateway leases a per-host user sub-budget from the home owner cell: tokens with an expiry, refreshed on demand (C4 D2). The overshoot is bounded by the outstanding lease.
- **Home unreachable.** The region falls back to a static **floor**: ≤ 25% of the host's limit and ≤ 1 outstanding request per host (PROPOSED). The worst-case overshoot is then ≤ 25% of the limit per read region, stated in advance.
- **Write-back.** Region-pinned tenants' results go only to the region-local cache T6 (51_J2 D7). Since every read-region team is region-pinned (team region fixed at creation, 51_J2 §5.8), read regions never write into the home observation layer. EU `g = (region, gateway_epoch, seq)` orders T6 entries only (answers C4 OQ 5).
- **No cross-region coalescing** (B1 D10). Two regions fetching the same URL concurrently is accepted and is bounded by the leases.

**Options considered:**
- (a) route EU live fetches to the home owner (egress in the home region);
- (b) EU fails closed when leases are unavailable;
- (c) leases plus a bounded floor (chosen).

**Why not the others:**
- (a) violates the disclosed regional egress and INV-10.
- (b) makes EU Contents unavailable for every uncached URL during a home outage, which is a long-tail availability cliff for a small politeness gain.
- (c)'s 25% floor keeps the stated-bound discipline of A6-022.

**Evidence class:** E1 (04_A4 F18, via 18_C4), E5 (C4 D2; 51_J2 D7)
**Invariant:** INV-10; INV-6 (bounded overshoot, stated); INV-4 (T6 enforces the deny set and fails closed past `D_max`).
**Failure mode:** **A home-region partition during an EU traffic spike.** *Effect:* EU live fetches run at the floor, more URLs fail fast or fall back stale, and the overshoot is ≤ 25% of each host's limit. *Recover:* leases resume when the partition heals.
**Implication for the spec:** REQ-C6-18; K2 measures floor-mode time per region.
**Outline delta:** resolves CF-A6-5 / A6-039 and 18_C4 OQ 5; CONFIRMS 51_J2 D7.

### D11 — Overload and degradation policy

**Decision.**
- **Order of defences:** coalescing → negative tier → predictive host admission → team quota → regional live concurrency limit (PROPOSED at 2 × `live_fetch_concurrency_peak` per region) → shedding.
- **Shedding order within C6:**
  1. subpages first;
  2. then Search live replacements, which fall back to the indexed content plus `STALE_CONTENT`, because Search always has content;
  3. then Contents `N > 0`, which falls back stale;
  4. then Contents omitted without `c`;
  5. last, Contents `0`.
  
  Shed URLs return their D3 fallback or `CRAWL_LIVECRAWL_TIMEOUT`, never a request-level failure.
- **Deny lag.** If the deny replica is more than `D_max` behind, C6 stops all live fetches and serves only what `-1` would allow, fail-closed (B3 D11; INV-4).

**Options considered:**
- (a) a 503 for the whole request on overload;
- (b) FIFO shedding;
- (c) value-ordered, per-URL shedding (chosen).

**Why not the others:**
- (a) turns a per-URL problem into a request failure, against B1 D10's failure-mode rule.
- (b) sheds the requests that have a cheap honest fallback at the same rate as those that have none.

**Evidence class:** E2 (B1 D10), E4 (41_H2 F-SRE criticality), E5
**Invariant:** INV-8 (every degradation is typed and disclosed); INV-4.
**Failure mode:** **A global live-fetch surge** (a viral URL set). *Effect:* coalescing absorbs most of it (N8). The remainder is shed by value, and the cached path is untouched.
**Implication for the spec:** REQ-C6-20, 21.
**Outline delta:** CONFIRMS 41_H2's "never hedge live fetch"; EXTENDS 11_B1 D7 shedding to per-URL granularity.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Why coalescing must live at the owner

*Mechanism.* Coalescing only works where all concurrent requests for an object meet. A per-process single-flight (F7) meets only the requests that land on one process. CDNs solve this with "clustering" to a fetch node per object (F10). Our crawl cell already *is* the one node that must see every request to a host, because the per-host budget is enforced there (C4 D1).

*Invariant.* INV-C6-a: at most one flight per (key, owner).

*Decision.* D1 puts the flight table in the owner cell. The extra cost is zero, because a user fetch had to reach that gateway anyway.

### 7.2 Joiners, deadlines and the two classic failure modes

*Mechanism.*
- **The lock-timeout stampede.** nginx releases waiters to the origin when its lock times out (F8). On a slow origin that is exactly when they all arrive at once.
- **The serial waiting list.** Fastly re-forms the queue behind each failed or uncacheable fetch, which "can create extreme response times of several minutes" (F10). Varnish names the release of a large waiting queue as a thundering herd in its own right (F9).

Agents with heterogeneous `T` make both worse: the leader's `T` is arbitrary.

*Invariant.* The origin sees at most two fetches per (key, owner) per failure episode: the flight and one successor. A joiner never fetches alone.

*Decision.* D2: shared outcomes, a fixed flight deadline, interest counting, a single transient-only successor, and D4's fail-fast prediction.

### 7.3 Write-back is a trust boundary, not a cache fill

*Mechanism.* A user fetch differs from a crawl in three ways that matter:
- **Who chose the URL.** A tenant chose it, so it may be a capability URL (15_C1 F15).
- **Which policy it bypassed.** Robots may not apply (F3).
- **What it saw.** The response may be a challenge page served to an unfamiliar client.

Each of these, unchecked, turns a private or degraded observation into shared state.

*Invariant.* INV-C6-c: shared heads and the index admit user-fetch content only through the predicate. INV-1 holds regardless: the observation is kept, with its admission record.

*Decision.* D6. In one sentence: "a live fetch can always tell its requester the truth, but it only gets to tell everyone else after the same gates the crawler would have passed."

### 7.4 The "system constraints" in subpages, derived

*Mechanism.* At a host limit of r fetches/s, a token burst b and a deadline T, one request can make at most b + r × (T − t_fetch) live fetches to one host. At the defaults (1/s, 2, 10 s, 2 s) that is ≈ 10. Exa's undocumented clamp (F2) has to be something like this unless it breaks politeness.

*Invariant.* The host limit holds (A6-021).

*Decision.* D8: cache-first resolution makes 100 subpages feasible for well-cached sites, and the clamp is disclosed.

### 7.5 What "fetched within the last 60 seconds" means operationally

*Mechanism.* Three clocks are involved:
- `t_req`, the gateway arrival;
- `t_fetch`, the fetch completion on the gateway's fenced clock (B3 W3);
- the response time.

`0` promises `t_fetch ≥ t_req − 60 s`. It does not promise that the content is ≤ 60 s old at delivery: a long `T` can deliver it 90 s after `t_req`. A coalesced join always satisfies the promise. A recent-live reuse satisfies it by construction. A 304 validation satisfies it only if validators are honest (D5).

*Invariant.* INV-C6-b, INV-7.

*Decision.* D2, D3, D5. Lane L4 measures `t_fetch − t_req` per URL, labelled by outcome.

---

## 8. Trade-offs and alternatives (by mechanism)

| Mechanism | Alternatives compared (by mechanism) | Chosen and why | Exa (labelled) |
|---|---|---|---|
| Coalescing placement | per-process single-flight (F7) · KV lock/lease · dedicated fleet · owner-routed shard | owner shard: exact and free, because the owner gateway must be reached anyway (D1) | **UNKNOWN** mechanism; **DOCUMENTED** "repeated `0` requests within 60 s can return the same copy" (F1) |
| Waiter semantics | lock timeout then origin (nginx, F8) · re-forming waiting list (F10) · shared outcome + one successor | the last: bounded origin load under failure (D2) | **UNKNOWN** |
| Freshness on the request path | stale-while-revalidate (F6, F9 grace) · max-age with stale-if-error (F5, F6) · strict, no fallback (Firecrawl, F11) | max-age + disclosed stale-on-error for `N > 0`; strict for `0` (D3) | **DOCUMENTED** stale fallback for N > 0; `0` failure wording ambiguous (03_A3 F15) |
| Revalidation | none · always · reliability-gated (D5) | gated for `0`, always for N | **UNKNOWN** |
| Deadline handling | wait until T · fixed queue timeout · predictive admission (D4) | predictive, with fail-fast | **DOCUMENTED** `livecrawlTimeout` default 10 s, ≤ 90 s (F1) |
| Robots for user fetch | crawler-equal · ignore · named-exempt + user token + subpages compliant (D7) | the last | **DOCUMENTED** "robots.txt rules may not apply" (F3, 2026-11-02) |
| Write-back | none · everything to head · predicate-gated, three outcomes (D6) | predicate-gated | **DOCUMENTED** "ExaUser is not used to determine whether content may appear in Exa search" (F3); write-back mechanics **UNKNOWN** |
| Subpage clamp | none · fixed · politeness × deadline (D8) | politeness × deadline | **DOCUMENTED** "may be limited by system constraints" (F2) |
| Tenant limits | QPS only · origin-fetch quota · layered with joins charged (D9) | layered | **DOCUMENTED** Contents 100 QPS default (11_B1); live quotas **UNKNOWN** |
| Regions | home egress · fail closed · leases + bounded floor (D10) | leases + floor | **DISCLOSED** EU contents "fetched via EU endpoints" (04_A4 F18, via 18_C4) |

---

## 9. Invariants upheld

- **INV-1:** each completed standard-profile flight commits one immutable observation, with its admission record as metadata (D6).
- **INV-4:** the deny check runs at admission, before any tier, and again at response. Removal bases block live fetch. noindex content never enters shared heads or caches beyond live-path joiners. C6 stops fetching past `D_max` (D3, D6, D11).
- **INV-6:** each flight is charged once to the host budget and owned by its owner cell. Each URL is charged to the tenant quota. Overshoot bounds are stated (D1, D9, D10).
- **INV-7:** ages are on the observation clock (`t_fetch`), and deadlines on `t_req` (D3, §7.5).
- **INV-8:** stale fallbacks, clamps, skipped renders, quota refusals and timeouts are typed and disclosed. Suppression is the one silent case (B3 D11).
- **INV-10:** no cross-region join, region-local egress, no write-back out of a read region (D10).
- **INV-12/13:** heads advance only forward, by W1 and CAS. `g` is from the owner vbucket epoch (D6).
- **INV-16:** one observation per flight (`flight_id`), one metering effect per URL per request, and `Resolve` is idempotent from the caller's view (D2, D9).
- **Proposed INV-C6-a:** at most one flight per (key, owner) at any instant, and at most one successor per failure episode.
- **Proposed INV-C6-b:** a `maxAgeHours: 0` result never has `t_fetch < t_req − 60 s`, and a `-1` result never triggers a fetch.
- **Proposed INV-C6-c:** user-fetch content enters a shared head only through the D6 predicate. It enters the served index only for URLs tracked by an independent path or admitted by C1's demand gate.

---

## 10. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-C6-1 | 500 concurrent `maxAgeHours: 0` requests for one URL from 50 tenants | origin-side request count per minute; flight join counts | one flight; 60 s reuse; each caller metered | INV-C6-a, INV-16 |
| FD-C6-2 | The origin returns 503 with no `Retry-After` and a 4 s TTFB, behind 30 joiners with `T` ranging 2–30 s | successor count per episode | ≤ 1 successor, joined by the long-`T` subset; short-`T` callers time out or fall back stale | INV-C6-a, INV-8 |
| FD-C6-3 | A live fetch hits a bot-challenge page for a URL whose head is good | quality-gate rejections per host | served to the requester (flagged in `extended`); the head is unchanged | INV-C6-c |
| FD-C6-4 | A noindex header on a live fetch | admission record `noindex_header`; RM1 fast path | the requester and live-path joiners get it; never the head or cached readers; the suppression record is inserted | INV-4 |
| FD-C6-5 | An owner removal is accepted mid-flight (the deny epoch advances) | response-time deny re-check | `SOURCE_NOT_AVAILABLE` to all joiners; no write-back to the head | INV-4 |
| FD-C6-6 | The owner cell crashes with 300 flights open | stream breaks; cell lease expiry | per-URL stale fallback or timeout; new owner after Q; recent-live tier lost (extra fetches only) | INV-C6-a, INV-6 |
| FD-C6-7 | A ten-URL, one-host request at the default `T` with a cold cache | predicted vs actual waits | the last 1–2 URLs fail fast at admission instead of at `T` | INV-8 |
| FD-C6-8 | A home-region partition during EU traffic | lease refresh failures; floor-mode timer | floor ≤ 25% of the host limit; fail-fast rises | INV-10, INV-6 |
| FD-C6-9 | A ZDR team's live fetch | canary token in URL and body (51_J2 audit) | absent from history, heads, CT-C6-04 and logs | ZDR (51_J2 D6) |
| FD-C6-10 | A static-ETag origin changes content, and a `0` request revalidates | the reliability metric drops on the next full fetch | the host is excluded from `0` validation | INV-C6-b |
| FD-C6-11 | A deny replica 12 min behind | epoch-lag alarm | C6 stops live fetches (fail closed); `-1` semantics only | INV-4 |
| FD-C6-12 | One tenant sends 10⁴ live URLs/s at one host | DRR share per team; quota refusals | the tenant is capped; other teams keep their share | INV-6 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0** (B2 v0: `live_fetch_per_s` 1.36/s).
  - One process: the front plus an in-memory flight map keyed exactly as at the design point, against C4's single cell.
  - The head read, P-OBS write-back with the admission record, the deny check, D3's order and B1 D10's 19 rows are all present.
  - No quotas beyond J1's QPS, and no subpages (C1).
  - Same CT-C6-01…05 shapes.
- **Mid** (≈ 545 live/s, `prior` scenario). Flight shards per cell, team quotas, subpages, D5 validation, CT-C6-04 signals.
- **Design point.**
  - 15 home cells, each with a ≈ 1.3 GB recent-live tier.
  - EU region shards with leases and the floor.
  - DRR fairness, render escalation and the full shedding order.
- **10×** (≈ 27,000 live/s peak).
  - Still ≈ 2% of a 10× crawl. Flight shards scale with cells.
  - The recent-live tier is ≈ 13 GB per cell. Move raw bodies to the local NVMe spool, which already exists (C4 D13), and keep parsed records in RAM.
  - If one URL's joiners exceed one node's fan-out (> 10⁴/s), stream the shared result from the shard to fronts through a fan-out cache, the "streaming miss" pattern (F10).
  - What does **not** change: the owner as coalescing point, the predicate-gated write-back and the deadline semantics.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (Contents docs, retrieved 2026-11-29): the four `maxAgeHours` regimes, the stale fallback for N > 0, "repeated `0` requests within 60 s can return the same copy", `livecrawlTimeout` 10 s default and ≤ 90 s, `subpages` ≤ 100 "limited by system constraints".
> - **DOCUMENTED** (ExaUser page, 2026-11-02): a separate signed identity; "robots.txt rules may not apply"; "not used to determine whether content may appear in Exa search".
> - **DISCLOSED** (04_A4 F18): EU contents fetched via EU endpoints.
> - **UNKNOWN:** coalescing placement, write-back rules, live quotas, subpage clamp mechanics.

---

## Open questions

1. **ZDR live fetches write nothing back (q-candidate).** Exa documents ZDR for Contents but not its effect on caching (F4). D6 chooses no observation, no head and no signals. *Cost:* ZDR traffic never warms caches. *Hedge:* a flag to allow head admission without any request linkage, off by default. K3 and the operator rule.
2. **Robots semantics for the user identity (q-candidate).** D7 exempts user-named URLs from generic groups (Exa-documented), honours an explicit user-token group, and makes subpages compliant. C3 (absent at writing) and K3 must ratify, and decide whether to publish the user-token semantics.
3. **Does a 304 satisfy `maxAgeHours: 0`? (q-candidate).** D5 says yes, only on validator-reliable hosts. The alternative is unconditional GETs for `0` always.
4. **The EU partition floor (q-candidate).** D10 chooses 25% of the host limit with 1 outstanding request, against failing closed.
5. **Default per-team live quotas** (N13: 50/s, burst 500, in-flight 500) are PROPOSED. K4 prices them, and J2 sets the plan tiers.
6. **C3 and C5 notes absent.** Assumed: robots verdicts per identity and mode, host rate and concurrency, the reserved user share, and a C5 interactive render class with a "needs render" classifier. X2 reconciles.
7. **B2 has no subpage rows** (N11), and its `contents_cache_hit` is region-blind (OQ-E1-5). Proposed rows are in Register deltas.
8. **`UNSUPPORTED_URL` for unsupported content types** is PROPOSED. Exa's tag semantics are undocumented. A probe row with key access could check them.
9. **The quality and regression gates** (D6) need D1 classifiers for challenge, interstitial and soft-404 pages, and a measured threshold (20% is PROPOSED).

## Spec requirements emitted

1. **REQ-C6-01 (MUST)** Live URLs route to a flight shard on the cell that owns `vbucket(url)` (home region) or to the region's `url_key` shard (read regions). No other component starts user-identity fetches. *Acceptance:* the gateway attempt log shows every `user_page` permit minted by a C6 shard; a front-only deployment cannot reach the gateway.
2. **REQ-C6-02 (MUST)** C6 implements B1 D10 rows 1–12 and 18–19 with exact `statuses[]` values, and the Search live rows through H2's `LiveFetch`. Under `compliance: hipaa`, an omitted `maxAgeHours` on `/contents` behaves as `-1`. *Acceptance:* the 19-row conformance suite plus a HIPAA omitted-miss test returning `CONTENT_NOT_CACHED`.
3. **REQ-C6-03 (MUST)** Flights are keyed by `(url_key@p, profile)`, with profile = {region, retention, tenant scope, render mode, fetch class}. No join crosses profiles. *Acceptance:* a cross-region, ZDR-vs-standard and tenant-private isolation test.
4. **REQ-C6-04 (MUST)** A `maxAgeHours: 0` result has `t_fetch ≥ t_req − 60 s`. *Acceptance:* a property test over joins, reuse and validation; L4 per-URL audit.
5. **REQ-C6-05 (MUST)** A failed flight shares its outcome with all joiners. At most one successor flight starts per failure episode, only for transient classes, and only for joiners with ≥ `min_successor_budget` remaining. *Acceptance:* FD-C6-2 shows ≤ 2 origin requests.
6. **REQ-C6-06 (MUST)** A flight's fetch deadline is fixed at mint. Joiners release on their own deadline without cancelling the flight. A flight with zero interest is cancelled if headers have not arrived. *Acceptance:* a mixed-deadline join test.
7. **REQ-C6-07 (MUST)** Resolution order is deny → view shape → head → recent-live → flight → new flight. View shapes (b), (c) and entity pages never trigger a web fetch. *Acceptance:* trace order checks; a render-on-request URL with `0` shows no gateway attempt.
8. **REQ-C6-08 (MUST)** `T` is measured from `t_req`. The request deadline is `T` + 2 s. *Acceptance:* L4 histograms; a 90 s `T` test.
9. **REQ-C6-09 (MUST)** A URL whose predicted host-queue wait plus p50 fetch time exceeds the remaining deadline fails at admission with `CRAWL_LIVECRAWL_TIMEOUT`, or the N > 0 fallback. *Acceptance:* FD-C6-7.
10. **REQ-C6-10 (MUST)** User-class retries are ≤ 1, only for connect, reset and DNS failures, and only within budget. Live fetch is never hedged. *Acceptance:* the attempt log under fault injection.
11. **REQ-C6-11 (SHOULD)** Live-path permits carry head validators. A 304 yields a validation observation. For `0`, validators are sent only to hosts with validator reliability ≥ 0.99. *Acceptance:* FD-C6-10 plus a reliability metric in K2.
12. **REQ-C6-12 (MUST)** Every completed standard-profile flight commits exactly one observation (`dedup_key = (url_key, profile, flight_id)`) carrying the CT-C6-03 admission record. ZDR flights commit nothing. Region-pinned flights write only to the region-local cache. *Acceptance:* duplicate-delivery and canary tests (FD-C6-9).
13. **REQ-C6-13 (MUST)** `shared_head` requires all nine D6 conditions, including the crawler-identity robots allow and the quality and regression gates. `index_eligible` additionally requires independent tracking. Otherwise C6 emits only a C1 demand candidate. *Acceptance:* FD-C6-3 and FD-C6-4; a capability-URL test shows no index admission from one tenant.
14. **REQ-C6-14 (MUST)** Subpages are candidates from the start page's same-site links (depth ≤ 2), ranked by `subpageTarget`, resolved per their own freshness, and live-bounded per host by the D8 budget. They are nested in `results[].subpages[]`, and clamping is disclosed in `extended`. *Acceptance:* a fixture site with 200 links and a 1/s limit returns ≈ 10 live subpages at the default `T`.
15. **REQ-C6-15 (MUST)** Subpage fetches obey robots for the user token, falling back to `*`. User-named URLs ignore generic groups, but an explicit user-token Disallow refuses the URL. *Acceptance:* a robots matrix fixture.
16. **REQ-C6-16 (MUST)** Per-team live-URL GCRA and in-flight caps apply after head resolution. Joins and reuse cost tokens. A request with no servable URL returns a request-level 429. *Acceptance:* a quota test with cached, joined and fresh URLs.
17. **REQ-C6-17 (SHOULD)** Host user queues use DRR across teams, with a per-(team, host) cap under contention. *Acceptance:* FD-C6-12.
18. **REQ-C6-18 (MUST)** Read-region live fetches egress locally under leased per-host sub-budgets, with a stated floor (≤ 25% of the limit, ≤ 1 outstanding) when leases fail. There is no cross-region coalescing. *Acceptance:* FD-C6-8; the egress-region audit.
19. **REQ-C6-19 (MUST)** K2 measures per region: live fetches by policy row, coalescing join and reuse distribution per URL, successor rate, predicted vs actual waits, L4 by outcome, admission-predicate reasons, and stale-fallback rate. *Acceptance:* a dashboard; B2 rows updated at X1.
20. **REQ-C6-20 (MUST)** The deny check runs at admission and at response. C6 stops live fetching when its deny replica is beyond `D_max`. *Acceptance:* FD-C6-5 and FD-C6-11.
21. **REQ-C6-21 (MUST)** Overload sheds per URL in the D11 order, always with a typed per-URL outcome, never a request-level failure from C6. *Acceptance:* a surge test keeps the cached-path SLOs (`slo_contents_p99`).
22. **REQ-C6-22 (MUST)** Metering bills every successful URL per content type (cache hit, join or fresh) and never a failed URL, with deterministic event ids. *Acceptance:* the 50-joiner test yields 50 metering events and one origin fetch.
23. **REQ-C6-23 (MUST)** C6 emits CT-C6-04 signals (stale miss, live changed) excluding ZDR and region-pinned traffic, under the k-tenant gate. *Acceptance:* a canary ZDR request leaves no signal.
24. **REQ-C6-24 (MUST, v0)** v0 runs the same keys, resolution order, admission record and 19-row behaviour in one process with C4's one cell. *Acceptance:* the X4 v0 stage runs REQ-C6-02, 04, 05, 12 and 13.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- Exa Get Contents (OpenAPI) · docs · exa.ai · E2 · rolling · 2026-11-29T23:48:59Z · https://exa.ai/docs/reference/get-contents.md · read
- Exa Contents quickstart (freshness, subpages) · docs · exa.ai · E2 · rolling · 2026-11-29T23:48:59Z · https://exa.ai/docs/contents/quickstart.md · read
- Exa docs index · docs · exa.ai · E2 · rolling · 2026-11-29T23:48:59Z · https://exa.ai/docs/llms.txt · read
- Exa Zero Data Retention · docs · exa.ai · E2 · rolling · 2026-11-29T23:49:10Z · https://exa.ai/docs/admin/security/zero-data-retention.md · read
- Exa HIPAA · docs · exa.ai · E2 · rolling · 2026-11-29T23:49:10Z · https://exa.ai/docs/admin/security/hipaa.md · read
- Exa Security overview · docs · exa.ai · E2 · rolling · 2026-11-29T23:49:10Z · https://exa.ai/docs/admin/security/overview.md · read (no live-fetch content)
- Exa FAQs · docs · exa.ai · E2 · rolling · 2026-11-29T23:49:10Z · https://exa.ai/docs/admin/faqs.md · read
- ExaUser identity page · docs · crawler.exa.ai · E2 · 2026-11-02 · 2026-11-29T23:49:35Z · https://exauser.crawler.exa.ai/ · read
- Exa Search Crawler page · docs · crawler.exa.ai · E2 · 2026-11-13 · 2026-11-29T23:49:35Z · https://crawler.exa.ai/ · read
- RFC 9111 HTTP Caching · standard · IETF · E4 · 2022-06 · 2026-11-29T23:50:09Z · https://www.rfc-editor.org/rfc/rfc9111.txt · read
- RFC 5861 HTTP Cache-Control Extensions for Stale Content · standard · IETF · E4 · 2010-05 · 2026-11-29T23:50:09Z · https://www.rfc-editor.org/rfc/rfc5861.txt · read
- Go x/sync singleflight · OSS docs · go.dev · E4 · rolling · 2026-11-29T23:50:09Z · https://pkg.go.dev/golang.org/x/sync/singleflight · read
- nginx ngx_http_proxy_module · OSS docs · nginx.org · E4 · rolling · 2026-11-29T23:50:09Z · https://nginx.org/en/docs/http/ngx_http_proxy_module.html · read
- Varnish grace mode and keep · OSS docs · varnish.org · E4 · rolling · 2026-11-29T23:51:43Z · https://www.varnish.org/docs/users-guide/vcl-grace/ · read
- Fastly request collapsing · vendor engineering docs · fastly.com · E4 · rolling · 2026-11-29T23:51:43Z · https://www.fastly.com/documentation/guides/concepts/edge-state/cache/request-collapsing/ · read
- Google user-triggered fetchers · vendor docs · developers.google.com · E4 · rolling · 2026-11-29T23:50:09Z · https://developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers · read
- OpenAI crawlers overview · vendor docs · platform.openai.com · E4 · rolling · 2026-11-29T23:50:09Z · https://platform.openai.com/docs/bots · read
- Perplexity crawlers · vendor docs · docs.perplexity.ai · E4 · rolling · 2026-11-29T23:50:09Z · https://docs.perplexity.ai/guides/bots · read
- Firecrawl faster scraping (maxAge) · competitor docs · docs.firecrawl.dev · E2 (competitor) · rolling · 2026-11-29T23:50:09Z · https://docs.firecrawl.dev/features/fast-scraping · read
- Scaling Memcache at Facebook (NSDI 2013) · paper · usenix.org · E4 · 2013 · 2026-11-29T23:50:09Z · https://www.usenix.org/system/files/conference/nsdi13/nsdi13-final170_update.pdf · INACCESSIBLE (text not extractable)
- Parallel fetch policy · competitor docs · docs.parallel.ai · — · — · 2026-11-29T23:51:43Z · https://docs.parallel.ai/search/fetch-policy · INACCESSIBLE (HTTP 404)

### Claims (load-bearing)
- cl-c6-1 · Exa `maxAgeHours` semantics (N > 0 with stale fallback "whatever its age"; `0` fetched ≤ 60 s; `-1` cache only; omitted cache-else-live on /contents) and `livecrawlTimeout` 10,000 ms default, ≤ 90,000 · E2 · Contents · 2026-11-29 · VERIFIED · Exa get-contents.md (supports CL-A3-05)
- cl-c6-2 · `subpages` 0–100 "may be limited by system constraints"; subpages are nested in `results[].subpages[]` · E2 · Contents · 2026-11-29 · VERIFIED · Exa get-contents.md
- cl-c6-3 · ExaUser: user-initiated only; "robots.txt rules may not apply"; "not used to determine whether content may appear in Exa search" · E2 · acquisition · 2026-11-02 · VERIFIED · exauser.crawler.exa.ai
- cl-c6-4 · OpenAI, Google and Perplexity user-triggered fetchers document that robots generally does not apply to them · E4 · acquisition · 2026-11-29 · VERIFIED · three vendor docs
- cl-c6-5 · HIPAA mode is cached retrieval only; omitting freshness fields is compatible · E2 · compliance · 2026-11-29 · VERIFIED · Exa hipaa.md
- cl-c6-6 · A collapsing cache whose waiters cannot use the response must forward them (RFC 9111 §4); a re-forming waiting list serialises on uncacheable or failed fetches (Fastly) · E4 · caching · 2026-11-29 · VERIFIED · RFC 9111; Fastly docs
- cl-c6-7 · Live fetches ≈ 1.0% of fetch attempts mean, 1.9% at peak · E5 · C6 · 2026-11-29 · PROPOSED · this note N2

### Glossary
- **Flight:** one in-progress live fetch for a (url_key, fetch profile) at its owner shard, with an interest set of joiners.
- **Fetch profile:** {region, retention, tenant scope, render mode, fetch class} for the user identity. It is the coalescing and cache-key dimension; extraction options are excluded.
- **Recent-live tier:** owner-local results with `t_fetch` ≤ 60 s old, reusable by live-path requests.
- **Requester-only result:** a live result that may be returned to live-path requesters but never admitted to shared heads or cached reads (noindex, crawler-disallowed, quality-gated).
- **Successor flight:** the single re-fetch allowed after a transient flight failure, joined only by callers with sufficient deadline.
- **Live path / cached path:** whether a URL's policy row requires a fetch (rows 2, 5, 8, 8b) or is answered from stored state (rows 1, 4, 9, 10).
- **Validator reliability:** per host, the share of 304 validations later confirmed by an unchanged digest.

### Contracts
- CT-C6-01 `Resolve` · C6 → Contents front, H2 `LiveFetch`, I4 tools · per-URL resolution with compat source, origin, observedAt, notices; never re-ranks.
- CT-C6-02 flight protocol · fronts → owner shard · JoinOrStart/Release, streamed states, idempotent on interest id.
- CT-C6-03 head-admission record (on CT-C4-03 / CT-B3-10) · C6 → E1 heads, docs pipeline, C1, K2 · `actor`, `flight_id`, `shared_head`, `index_eligible`, reasons.
- CT-C6-04 live-fetch signals · C6 → C2 (CT-C2-05), C1 demand gate, K2 · stale miss, live changed; ZDR and pinned traffic excluded; k-gated.
- CT-C6-05 live quota config · J1/J2 key directory → C6.
- **Changed:** CT-C4-02 gains per-host p50 and queue position for user permits, plus validators on `user_page`. CT-B3-10's user-fetch dedup key becomes `(url_key, profile, flight_id)`.

### Invariants
- INV-C6-a (new) · at most one flight per (key, owner) at any instant; at most one successor per failure episode.
- INV-C6-b (new) · a `0` result has `t_fetch ≥ t_req − 60 s`; `-1` never fetches.
- INV-C6-c (new) · user-fetch content reaches shared heads only through the D6 predicate, and the served index only via independent tracking or C1's gate.
- INV-1, INV-4, INV-6, INV-7, INV-8, INV-10, INV-16: confirmed for the live path (§9). INV-1 is refined: an observation carries its admission record as immutable metadata.

### Conflicts
- CF-C6-1 · `11_B1` D10 "live fetches … obey robots" vs Exa's ExaUser "robots.txt rules may not apply" (F3) · resolved by D7 (named URLs exempt from generic groups; user-token group honoured; subpages compliant) · owners B1, C3, K3.
- CF-C6-2 · `14_B3` D1 user-fetch dedup key `(url_key, profile, request_id)` vs coalescing (one fetch, many requests) · resolved: `flight_id` · owner B3/X2.
- CF-C6-3 · `14_B3` D7 "Search age test uses the indexed observation; live fetch replaces content" vs serving a newer admissible head copy before fetching · resolved: allowed as a disclosed content replacement (D3) · owner B3.
- CF-C6-4 · `11_B1` D10 row 17 rejects only explicit live options under HIPAA vs Exa's "omit freshness fields" = cache-only (F4) · resolved: omitted → `-1` under HIPAA · owner B1.
- CF-J2-1 (existing) · `14_B3` D14 write-back from read regions vs INV-10 · C6 adopts 51_J2 D7 (no home write-back from read regions) · closed from C6's side.
- C4 OQ 5 (existing) · `g` for non-vbucket profiles · answered (D10).

### Open questions
- oq-c6-1 ZDR write-back (none) · K3, operator (q-candidate).
- oq-c6-2 user-identity robots semantics · C3, K3 (q-candidate).
- oq-c6-3 does a 304 satisfy `0` · K2, operator (q-candidate).
- oq-c6-4 the EU partition floor of 25% · K2, operator (q-candidate).
- oq-c6-5 default live quotas · K4, J2.
- oq-c6-6 C3/C5 interfaces assumed · X2.
- oq-c6-7 the `UNSUPPORTED_URL` semantics for content types · a probe row.

### Risks
- rk-c6-1 · Head poisoning by user-fetched challenge or error pages · mitigated by D6's quality and regression gates; residual: classifier misses.
- rk-c6-2 · Capability-URL leakage via write-back · mitigated by index eligibility requiring independent tracking and C1's k-gate.
- rk-c6-3 · Site-owner friction over user fetches that ignore `*` · mitigated by the user-token group, published identity and `do_not_fetch`.
- rk-c6-4 · Mispredicted host waits inflate timeouts · per-host EWMA and margin; K2 measures.
- rk-c6-5 · A low EU cache-hit rate raises live fetches beyond B2's mean (OQ-E1-5).

### Design inputs (dispositions)
- A6-021 → D4, D9 (user work jumps the queue, never exceeds the host limit; DRR across teams).
- A6-028 → D3 (contract facts, re-verified F1).
- A6-029 → rejected as public modes (Q-5); `0`'s strictness is B1 D10 row 8b; the "validate after request start" idea → D5.
- A6-030 → D2 (refined with fixed deadlines, a successor and requester-only results).
- A6-031 → D3 tiers (raw vs parsed; negative caching with distinct TTLs; a timeout never implies deletion).
- A6-036 → consumed via C4 D5.
- A6-039 / CF-A6-5 → D10.
- A6-041 → §10 drills (coalesced demand, origin slowdown, client timeout).

### Proposed worksheet rows (`assumptions.csv`, for B2/X1)
- `subpage_req_fraction` 0.02 (hypothetical) · `subpages_per_req` 10 (hypothetical) · `subpage_cache_hit` 0.5 (hypothetical) → derived `subpage_live_per_s`.
- `live_render_fraction` 0.12 (hypothetical; replaces borrowing `render_fraction`).
- `recent_live_window_s` 60 (E2) · `live_raw_decoded_bytes` 130,000 (hypothetical) → derived `recent_live_tier_bytes`.
- `live_quota_rate_default` 50, `live_quota_burst_default` 500 (PROPOSED).
- `contents_cache_hit_secondary` (a region-split hit rate; OQ-E1-5).
