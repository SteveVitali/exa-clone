# 15_C1 — Discovery & frontier

**Stream:** C (Acquisition)
**Ledger rows covered:** C1
**Researched:** 2026-11-29
**Author:** W2 row worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`)
**Depends on notes:** 13_B2 (capacity worksheet; the `dep:` row), 14_B3 (identities D1, clocks D2, lanes D3, observation commit D7, removal D11), 11_B1 (Contents URL rules, ZDR, coalescing), Y2 (HLD v1, the frozen frame), 01_A7, 04_A4, 05_A5 *(omitted from the public edition)*, 08_A6. No C-stream note exists yet; C2–C4 are downstream and are named here only as consumers.
**Confidence overall:** high for the mechanisms (standards, three crawler papers and two open-source frontier/normaliser codebases agree); medium for the numbers (they rest on B2's design point plus two new E4/E5 inputs: links per page and tracked-URL growth); Exa's frontier internals remain **unknown** (F2).

---

## Verdict

1. **The frontier is three tiers with different populations, owned per virtual bucket of registrable domains.** A cold **URL registry** holds every tracked URL (2×10¹² URLs; 120 TB columnar on object storage). An exact **URL-seen key index** sits on NVMe (24 B/URL, 48 TB per copy). This index is new versus B2. A **hot due set** holds URLs due within 7 days (6.69×10¹⁰ URLs, 13.4 TB KV). An in-memory **host workbench** feeds the fetchers. Its memory is bounded by the number of active hosts (≈10⁶), not by URLs (D3, D4).
2. **The number that shapes the design is link volume, not URL count.** Re-parsing every non-byte-identical fetch yields ≈3.5×10⁶ link occurrences/s (mean). So the seen-test must be **batched per partition and exact**. Per-link RPCs are out, a Bloom-only seen-set is out (it loses URLs silently), and point reads against object storage are out (≈$0.36M/month) (§1, D3).
3. **URL identity is two-level.** The `url_key` is a 128-bit cryptographic hash of the URL normalised under a versioned, network-free, idempotent policy `p`. That policy applies only false-positive-free rewrites plus a small global strip list. Every other equivalence becomes a reversible **alias edge**: redirects, `rel=canonical`, learned host rules, `www`/trailing-slash/parameter order. Alias edges never re-key (D1, D2). This follows RFC 3986's rule "minimize false negatives while strictly avoiding false positives" (F3).
4. **Discovery is a set of source classes with their own trust, verification and provenance:** links, sitemaps, feeds, push (our own submission endpoint; WebSub), bootstrap datasets, partner lists, KE URL claims and demand aggregates. Push and sitemap data are **hints, never observations** (D5).
5. **Tracked ≫ fetchable is arithmetic.** About 10¹⁰ new URLs/day arrive (E5 over E1). The discovery budget is 2.5×10⁹ fetches/day, so at most ~25% of new URLs can be fetched on the day they are found. Discovery is therefore a selection problem. The registry needs an **expiry** rule, or it grows by ≈2.7×10¹² never-fetched URLs a year (D9).
6. **Traps are budget problems.** Each registrable domain gets a discovery budget scaled by reputation from independent referring domains, with defer-not-drop backoff tiers and per-pattern yield feedback (IRLbot's STAR/BEAST mechanisms, re-derived). Fixed per-site caps fail on legitimate "monsters" (F10, D6).
7. **Demand-driven discovery is privacy-gated.** User-requested URLs enter the shared frontier only as aggregates. ZDR traffic never contributes. A URL needs ≥ k distinct tenants or an independent public discovery first, because a user-supplied URL can be a capability URL (F15, D7). This exposes a gap in B3 D7 and B1 ZDR: live-fetch write-back under ZDR is unspecified (conflict delta).
8. **New clock and lanes:** `t_disc` (first discovery of a `url_key`, per source class) and two discovery lanes, LD1 publication→discovered and LD2 discovered→first fetch. These lanes make B3's derived L0 (= discovery + L1i) decomposable (D11).

---

## 0. Requirements

**Functional.** C1 must:
- (R1) accept URL candidates from every discovery source with provenance;
- (R2) map each candidate to a stable URL identity under a versioned policy;
- (R3) decide exactly whether a URL is already tracked;
- (R4) admit new URLs into the tracked set under per-domain budgets that resist traps and infinite spaces;
- (R5) hold the tracked set durably and expose per-URL state and discovery statistics to C2 (priority), C3 (politeness), C4 (fetch), D2/D3 (canonical selection, quality) and K2 (debuggability: "why is URL X tracked / not fetched?");
- (R6) materialise due work into per-host ready queues for dispatch;
- (R7) apply fetch outcomes (redirects, canonical hints, gone) from the observation layer;
- (R8) migrate between normalisation policies without rewriting history;
- (R9) never re-admit suppressed URLs, and never leak tenant-private or capability URLs into the shared crawl.

**Non-functional.** C1 must sustain the link and insert rates of §1 at peak. Probabilistic structures must never permanently lose a URL. Every effect must be idempotent under at-least-once delivery (INV-16). Discovery stays off the request critical path (meta-plan §3.3). The tier must be rebuildable from durable state after a partition loss.

**Boundaries (who owns what).** C1 decides *what is tracked and fetchable*. It owns identity, intake, the seen-test, admission caps against traps, the registry, the hot due set and the workbench data structure. **C2** decides *when*: priority, `next_due` and budget split across crawl classes. C1 stores those fields, and C2 is their single writer. **C3** decides *whether, and how fast*: robots, per-host and per-IP rate, and eligibility. **C4** decides *who fetches*: leases, the generation `g` reserved before dispatch (B3 D1) and fenced egress. **D1** extracts links. **D2/D3** select the serving canonical (`doc_key`) and score quality. **E1** stores the tables.

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (`docs/design/capacity/`, design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| Tracked URLs | 2×10¹² URLs | `tracked_urls` | E1 anchor (01_A7 F22) |
| Served docs | 10¹¹ docs | `served_docs` | E1 |
| Fetch attempts | 9.55×10⁹/day = 110,574/s; peak 143,746/s | `attempts_per_day`, `attempts_per_s`, `attempts_per_s_peak` | E5 |
| Discovery fetches (outside the served set) | 2.5×10⁹/day | `discovery_fetch_per_day` | E5 |
| New docs admitted to serving | 5×10⁸/day | `new_admits_per_day` | E5 |
| Non-byte-identical payload rows | 6.10×10⁹/day | `payload_rows_per_day` | E5 |
| Hot frontier (7-day horizon) | 6.69×10¹⁰ URLs; 13.4 TB | `frontier_hot_urls`, `frontier_hot_bytes` | E5 |
| Cold frontier | 120 TB (60 B/URL) | `frontier_cold_bytes` | E5 |
| All-hot alternative | 400 TB | `frontier_all_hot_bytes` | E5 (why tiering) |
| Seen-set filter at 1% FPR | 2.40 TB | `bloom_bytes` | E5 |
| Host rows | 3×10⁸ | `host_rows` | E5 on E4 |
| KV state, one copy / nodes | 73.9 TB / 12 | `kv_state_bytes`, `kv_nodes` | E5 |
| Lower bound on active hosts | ≥ 1.1×10⁵ at 1 fetch/s/host | `active_hosts_min` | E5 |

**New in this note (E5 unless stated; proposed worksheet rows in Register deltas):**

| # | Quantity | Arithmetic | Value | Kind · source | Decision it drives |
|---|---|---|---|---|---|
| N1 | Outgoing links per parsed page | 43 same-site + 6 external (median, desktop) | **49** | E4 median (F13) used as a central value. The mean is unknown and higher; p75 = 89 + 13 | sizing of the seen-test |
| N2 | Link occurrences extracted | 6.10×10⁹ pages/day × 49 | **2.99×10¹¹/day = 3.46×10⁶/s**; 4.50×10⁶/s at ×1.3 peak | E5 | batching per partition is mandatory (D3) |
| N3 | Cross-domain links | 6/49 = 12% of N2 | 4.2×10⁵/s shuffled between partitions | E5 on F13; cf. Mercator's "about 80% of links are relative" (F9) | partition by registrable domain keeps 88% local |
| N4 | Exact lookups after in-page dedup + partition LRU | N2 × (1 − 0.9) | **≈3.5×10⁵/s** | E5 on E4 (BUbiNG: > 90% discarded at the cache, F11) | an NVMe key index; each node gives 3.2M read IOPS (`ssd_node_iops`) |
| N5 | Same lookups as object-store GETs | 3.46×10⁵/s × $0.0004/1k × 2.59×10⁶ s | **≈$0.36M/month** | E5 on `s3_get_usd_per_1k` | the key index cannot live on object storage |
| N6 | Net tracked-URL growth | (2×10¹² − 5×10¹¹) ÷ 152 days (2026-05-20 → 2026-10-19) | **≈9.9×10⁹/day = 1.14×10⁵ inserts/s** | E5 over E1 (01_A7 F22). Exa's counting may have changed: order of magnitude only | insert path and expiry (D9) |
| N7 | New URLs per parsed page | N6 ÷ 6.10×10⁹ | ≈1.6 | E5; consistency check: IRLbot found 41B unique URLs from 6.3B pages (≈6.5) in a *fresh* crawl (F10) | plausibility of N6 |
| N8 | Share of new URLs fetchable on discovery day | 2.5×10⁹ ÷ 9.9×10⁹ | **≤ 25%** | E5 | discovery is selection (D5, D9) |
| N9 | Never-fetched accrual without expiry | 9.9×10⁹ − 2.5×10⁹ | ≈7.4×10⁹/day ≈ **2.7×10¹²/year** | E5 | expiry rule (D9) |
| N10 | URL-seen key index | 2×10¹² × 24 B (16 B key + 8 B packed state) | **48 TB/copy**; KV total 121.9 TB/copy → **18 NVMe nodes** at ×3 (vs B2's 12) | E5 | worksheet delta |
| N11 | Per virtual bucket (V = 4,096) | 2×10¹² ÷ 4,096, etc. | 4.9×10⁸ tracked URLs; 29 GB cold rows; 11.7 GB index; 1.6×10⁷ hot URLs; ≈27 attempts/s | E5 | partition sizing; rebuild time |
| N12 | Active front at peak | 143,746/s ÷ per-host rate | 1.44×10⁵ hosts at 1/s; 7.2×10⁵ at 0.2/s; 1.44×10⁶ at 0.1/s | E5 (C3 sets the rate) | the workbench holds ~10⁶ host states |
| N13 | Workbench memory | 10⁶ hosts × (1 KB state + 32 URLs × 80 B) | ≈3.6 GB (all partitions) | E5 | memory scales with hosts, not URLs (F11) |
| N14 | Hub/feed/sitemap polling | 10⁶ hubs every 15 min + 3×10⁷ sitemap roots daily | 1,111/s + 347/s = 1.26×10⁸/day = **5.0% of the discovery budget** | hypothetical (counts are ours) | polls draw on the discovery budget |
| N15 | URL-key collisions | n²/2^(b+1) | 64-bit: 1.08×10⁵ colliding pairs; 128-bit: 5.9×10⁻¹⁵ | E5 (confirms B3 N1) | 128 bits |
| N16 | Policy migration | 2×10¹² × 1 µs; 120 TB ÷ 128 GB/s | 556 CPU-hours; 15.6 min scan | E5 (1 µs per URL is hypothetical) | a migration is a routine batch job (D10) |
| N17 | Batched-merge alternative (DRUM-style), 16 B keys | 32 TB ÷ period | 53 GB/s at a 10-min period; 8.9 GB/s hourly | E5 on F10 | the 10¹³ evolution path |
| N18 | At 10¹³ tracked | ×5 | cold 600 TB; index 240 TB/copy; filters 12 TB | E5 | when to switch to batched merges |

**Sensitivity.** N2 is linear in links per page. At the p75 link count (102) the extraction rate is ≈7.2×10⁶/s. The design holds, because batching is per partition and the exact lookups after the cache are ~7×10⁵/s. The cache discard rate (N4) is an E4 figure from one crawler, measured in 2016 on a breadth-first crawl. C1's K2 metrics must measure it (REQ-C1-15).

---

## 2. Findings

### F1 — Exa: 2T tracked URLs, 100B served, its own crawler, and a generic seed description

**Claim:** Exa says its index "tracks 2 trillion URLs as of October 2026" and serves "100 billion pages from the URLs it tracks" (as of August 2026), with ExaSearchBot discovering and refreshing pages. Its crawler explainer lists seeds as "popular sites, previous crawls, sitemaps, and site-owner submissions", and says already-seen URLs are dropped and the rest ranked by importance and update frequency.
**Status:** VERIFIED (re-fetch of S-032, S-033)
**Evidence class:** E1 (blog), E2 (FAQ)
**Evidence:** `https://exa.ai/blog/web-crawlers-explained.md` (2026-10-19): the "How web crawlers work" list and the served-pages sentence. `https://exa.ai/docs/admin/faqs.md`: the tracked and served figures, and the note that the index changes continuously as pages are discovered, refreshed or removed.
**Retrieved:** 2026-11-29T23:06:46Z (blog); 2026-11-29T23:07:06Z (FAQ)
**Implication for the spec:** The seed list is a *generic* explainer of how crawlers work, not a statement about Exa's pipeline. It supports "sitemaps and owner submissions are normal discovery sources" only weakly (E1, generic). The design point (2×10¹² tracked) is confirmed.
**Outline delta:** CONFIRMS meta-plan §3.5 (tracked population) and Q-23.

### F2 — Exa discloses no frontier internals. It does state a coverage requirement that link popularity cannot meet

**Claim:** None of the fetched first-party pages describes frontier storage, URL normalisation, seen-set structures, trap handling or a push/submission endpoint. Exa's indexing explainer says an AI retrieval index needs "coverage beyond the popular web", meaning "documents with few links, including regulatory filings, clinical trial records, changelogs, and court decisions".
**Status:** VERIFIED (presence); UNKNOWN (internals, re-confirming CL-128)
**Evidence class:** E1, E2
**Evidence:** `https://crawler.exa.ai/` (updated 2026-11-13): identification, RFC 9421 signing, robots precedence and removal only. `https://exa.ai/blog/what-is-web-indexing.md` (2026-10-06): the "Coverage beyond the popular web" bullet, and "Exa's Data Index includes SEC filings, … package registries". `https://exa.ai/docs/admin/faqs.md`: noindex "removes the page after its next re-fetch". `https://exa.ai/blog/how-to-find-all-pages-on-a-website.md` (2026-10-06): sitemaps "can be incomplete"; crawlers "can miss links that only appear after JavaScript runs".
**Retrieved:** 2026-11-29T23:06:46Z–23:07:10Z
**Implication for the spec:** Discovery must not be link-popularity-only. Structured registries and feeds need their own source class with a reserved budget. Rendered-DOM links must feed discovery (a C5 interface). Every frontier internal in this note is PROPOSED, and Exa comparisons in the reference-product note are UNKNOWN.
**Outline delta:** CONFIRMS CL-128 (unknown); EXTENDS 04_A4 F14 (demand-driven growth) with a coverage requirement.

### F3 — RFC 3986: comparison is a ladder; normalisers must "strictly avoid false positives"

**Claim:** URI comparison methods "are designed to minimize false negatives while strictly avoiding false positives". The ladder runs from simple string comparison, through syntax-based normalisation (lowercase scheme and host, uppercase percent-encoding hex, decode unreserved characters, remove dot-segments) and scheme-based normalisation (drop the default port; an empty path becomes "/"), up to protocol-based normalisation. The last is "only appropriate when equivalence is clearly indicated by both the result of accessing the resources and the common conventions of their scheme". Fragments "should be excluded" when comparing for retrieval.
**Status:** VERIFIED
**Evidence class:** E4 (standard, 2005-01)
**Evidence:** `https://www.rfc-editor.org/rfc/rfc3986.txt` §6.1, §6.2.2.1–6.2.2.3, §6.2.3, §6.2.4.
**Retrieved:** 2026-11-29T23:06:46Z
**Implication for the spec:** The key-defining policy may contain only syntax- and scheme-based rewrites. Equivalences that need evidence (redirects, observed same content) belong in a separate, reversible layer (D1, D2).
**Outline delta:** EXTENDS 14_B3 D1 (what "normalised under policy `p`" may contain).

### F4 — The WHATWG URL Standard: one parser for the deployed web, idempotent, IDNA via UTS #46

**Claim:** The URL Standard aims to "Align RFC 3986 and RFC 3987 with contemporary implementations and obsolete the RFCs". It guarantees that "a non-failure result of a parse-then-serialize operation will not change with any further parse-then-serialize operations". It maps hosts through UTS #46 (e.g. "☕.example becomes xn--53h.example"). It defines URL equality as equality of serialisations, with an optional "exclude fragments" flag.
**Status:** VERIFIED
**Evidence class:** E4 (living standard, last updated 2026-11-19)
**Evidence:** `https://url.spec.whatwg.org/`: Goals; §3 host parsing (domain to ASCII, UTS46); §4.6 URL equivalence.
**Retrieved:** 2026-11-29T23:06:46Z
**Implication for the spec:** Normalisation step 1 is "parse with the pinned URL-Standard parser version, then serialise". Idempotence (`norm(norm(u)) = norm(u)`) becomes a testable invariant (REQ-C1-02).
**Outline delta:** EXTENDS 14_B3 D1.

### F5 — The Public Suffix List defines registrable domains and must be updated, not baked in

**Claim:** The PSL marks where "the user-controlled section of the domain name begins". Software that incorporates it "in a static manner" without frequent updates "will erroneously think that valid TLDs are not valid". Crawler-Commons uses it. The URL Standard computes a host's registrable domain from the PSL. Common Crawl aggregates its host graph to pay-level domains "based on the public suffix list".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://publicsuffix.org/learn/`; `https://url.spec.whatwg.org/` (public suffix, registrable domain); `https://commoncrawl.org/web-graphs`.
**Retrieved:** 2026-11-29T23:06:46Z; 2026-11-29T23:07:06Z
**Implication for the spec:** Partitioning and budgets key on the registrable domain. The PSL snapshot is a versioned input of the policy (pinned by digest), and a PSL change is a migration for the affected domains (D4, D10).
**Outline delta:** EXTENDS DI-035 (partition key per concern).

### F6 — Sitemaps: hard limits, host-scoped authority, and hints that a major engine half-ignores

**Claim:**
- **Limits.** A sitemap (XML or text) may "have no more than 50,000 URLs and must be no larger than 50MB (52,428,800 bytes)". A sitemap index may list ≤ 50,000 sitemaps. Each `<loc>` "must be less than 2,048 characters".
- **Authority.** A sitemap may list only URLs under its own path, scheme and host. A cross-host sitemap needs the target host's robots.txt to point to it ("implicitly proven that you own" the host).
- **Hints.** `changefreq` "is considered a hint and not a command"; `priority` is relative within a site.
- **Google's reading.** Google "ignores `<priority>` and `<changefreq>`" and uses `<lastmod>` only if it is "consistently and verifiably … accurate".
- **News sitemaps** list articles "created in the last two days", with ≤ 1,000 `news:news` entries.
- **Robots.** RFC 9309 lets crawlers "interpret other records … for example, 'Sitemaps'".

**Status:** VERIFIED
**Evidence class:** E4 (protocol; standard; comparable-product docs)
**Evidence:** `https://www.sitemaps.org/protocol.html` (location, cross-submits, index and field rules). `https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap` (last updated 2026-11-27). `…/sitemaps/news-sitemap` (last updated 2025-12-10). `https://www.rfc-editor.org/rfc/rfc9309.txt` §2.2.4.
**Retrieved:** 2026-11-29T23:06:46Z–23:06:50Z
**Implication for the spec:** Sitemap entries are hints scoped by authority. A URL outside the sitemap's scope is rejected with a named reason. `lastmod` is stored as an untrusted hint, with a per-host accuracy score that C2 may use (D5). News sitemaps and feeds are the fast discovery path for the news population of L0.
**Outline delta:** EXTENDS 14_B3 D3 (L0's "sitemaps or feeds with `lastmod`" population needs a trust score).

### F7 — Push protocols: IndexNow (ownership proven by a key file) and WebSub (leased subscriptions)

**Claim:**
- **IndexNow:** "up to 10,000 URLs per post". Ownership is proved by hosting a key file. A key file in a sub-path limits submissions to that path. Response codes are 200, 202 (key validation pending), 400, 403, 422 (URLs not on the host) and 429 ("potential Spam"). Participating engines "agree that submitted URLs will be automatically shared with all other participating search engines", and to participate they "must have a noticeable presence in at least one market".
- **WebSub** (W3C Recommendation, 2026-06-02 version): publishers advertise `rel=hub` and `rel=self`. Subscriptions are keyed by (topic, callback), with "expiration times akin to DHCP leases which must be periodically renewed". Hubs "SHOULD enforce short lived hub.lease_seconds (10 days is a good default)". Hubs verify intent with a random `hub.challenge`, and an optional `hub.secret` HMAC-signs content distribution.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.indexnow.org/documentation`; `https://www.w3.org/TR/websub/` (§4–§7).
**Retrieved:** 2026-11-29T23:06:46Z
**Implication for the spec:** We cannot assume receipt of IndexNow's shared stream: participation is conditional, so it is an operator/partnership question (OQ). We can offer **our own** submission endpoint with IndexNow-style key-file proof and per-host 429s. We can also act as a WebSub *subscriber*, with lease renewal before expiry and per-subscription secrets. Both produce hints that we verify by fetching (D5).
**Outline delta:** EXTENDS meta-plan §3.2 SOURCES ("push protocols").

### F8 — Comparable-engine practice: canonical signals are ranked hints, crawl budget = capacity × demand per hostname, facets create infinite spaces

**Claim:**
- **Canonical signals.** Google ranks canonical signals: "Redirects: A strong signal"; "rel="canonical" … A strong signal"; "Sitemap inclusion: A weak signal". Signals for duplicate URLs are consolidated, e.g. a `?gclid=ABCD` URL onto the clean one.
- **Crawl budget.** Crawl budget is defined per "unique hostname" as "crawl capacity limit and crawl demand". "Perceived inventory" of duplicate or unwanted URLs "wastes a lot of Google crawling time".
- **Faceted navigation.** Faceted navigation "can generate infinite URL spaces", causing "Overcrawling" and "Slower discovery crawls". Google asks sites to return 404 for empty filter combinations and to keep a stable filter order.

**Status:** VERIFIED
**Evidence class:** E4 (comparable-product documentation)
**Evidence:** `https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls` (last updated 2026-07-10). `…/large-site-managing-crawl-budget` (2026-07-22). `…/crawling-managing-faceted-navigation` (2025-12-18).
**Retrieved:** 2026-11-29T23:06:46Z–23:06:50Z
**Implication for the spec:** Redirects and `rel=canonical` are **observations that create alias edges**, never identity, which matches B3 D1. We cannot rely on sites to fix facets. Our trap control must work on unmodified sites, with yield feedback as the signal (D6).
**Outline delta:** CONFIRMS DI-038 (canonical tags are hints).

### F9 — Mercator (SRC RR-173): front-end priority queues, back-end per-host FIFOs, and batched URL-seen merges

**Claim:**
- **Two-stage frontier.** A "front-end … responsible for prioritizing URLs" (k FIFO queues by priority) feeds a "back-end … responsible for ensuring strong politeness": n FIFO queues each "of only a single host", a host→queue table, and a heap "indexed by a timestamp indicating when the web server … may be contacted again". Production used "3 times as many back-end queues as crawling threads".
- **Seen-test in memory.** The duplicate-URL eliminator stores 8-byte fingerprints. In memory that took "slightly over 5 GB" per 10⁹ URLs.
- **Seen-test on disk.** A seek-bound disk table limited crawling to "75 downloads per second". Buffering and merging sorted fingerprints "performs at least twice as well", but "still deteriorates over time".
- **Locality.** "About 80% of links are relative".

**Status:** VERIFIED
**Evidence class:** E4 (technical report, 2001-09-26)
**Evidence:** Najork & Heydon, "High-Performance Web Crawling", SRC Research Report 173, `https://www.cs.cornell.edu/courses/cs685/2002fa/mercator.pdf` (§2, §3.1, §3.2).
**Retrieved:** 2026-11-29T23:08:26Z
**Implication for the spec:** Separating priority (C2) from politeness readiness (C3) is the canonical shape. At 2×10¹² URLs, an in-memory 8-byte table would be ≈10 TB of RAM, and 64-bit keys collide (N15). So we keep 128-bit keys, store them on NVMe, and batch the lookups.
**Outline delta:** CONFIRMS DI-043 (two-level frontier) and A6-020 (host-then-page scheduling).

### F10 — IRLbot: batched check+update (DRUM), reputation budgets per pay-level domain (STAR), defer-not-discard (BEAST)

**Claim:**
- **Scale.** One server crawled "6.3 billion valid HTML pages (7.6 billion connection requests)" over 41 days. It touched "over 117 million hosts", parsed "394 billion links" and "discovered … 41 billion unique nodes".
- **DRUM** spreads `<key,value,aux>` into disk buckets by key prefix and checks all buckets "in one pass through disk file Z". Its overhead "remains close to the best theoretically possible as N reaches into the trillions".
- **Why BFS fails.** Under BFS, "a quickly branching site … will start to dominate the queue after 3 to 4 levels". Fixed caps fail because legitimate sites have "over a hundred million pages and over a dozen million virtual hosts".
- **STAR** budgets each PLD "in proportion to the number of in-degree links from other PLDs" (resources "spammers must pay for").
- **BEAST**'s goal "is not to discard URLs, but rather to delay their download". It re-checks over-budget queues "at exponentially increasing intervals".
- **Budget function used.** The top 10K domains got budgets of 10–10K pages and all others B₀ = 10. As a result, 90% of domains contributed < 586 pages.

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed, ACM TWEB 3(3), 2009)
**Evidence:** `http://irl.cs.tamu.edu/people/hsin-tsang/papers/tweb2009.pdf` (abstract; §4.3; §6.1–6.2; §7.2; §8).
**Retrieved:** 2026-11-29T23:07:06Z
**Implication for the spec:** Trap control is a reputation-scaled budget per registrable domain with deferral, not a blacklist. Batched merges are the scalable exact seen-test, and they are our 10¹³ evolution path (N17).
**Outline delta:** EXTENDS DI-043 ("per-site/per-pattern admission budgets") with a reputation function and the defer semantics.

### F11 — BUbiNG: a cache before the sieve, a lossy Bloom sieve, and a host-bounded workbench

**Claim:**
- **Cache.** URLs are first checked against "an approximate LRU cache containing 128-bit fingerprints: more than 90% of the URLs discovered are discarded at this stage".
- **Bloom sieves lose pages.** A Bloom-filter sieve "has no theoretical guarantees … If the discovered URLs are significantly more than expected, several pages are likely to be lost because of false positives".
- **Workbench** "is a priority queue of priority queues of FIFO queues" (IP entry → host visit state → URLs). It dequeues a host "if and only if" both host and IP politeness allow.
- **Memory bound.** Memory "cannot grow unboundedly in the number of the discovered URLs, but only in the number of hosts". Overflow goes to an on-disk virtualizer, "the front size determines the overall throughput", and hosts are assigned to agents by consistent hashing.

**Status:** VERIFIED
**Evidence class:** E4 (arXiv 1601.06919v1, 2016-01-26)
**Evidence:** `https://arxiv.org/pdf/1601.06919` (§3, §4.1, §4.2, §4.6, §4.7, §4.10).
**Retrieved:** 2026-11-29T23:07:06Z
**Implication for the spec:** The Bloom filter is a fast-path accelerator, never the authority (REQ-C1-05). The workbench is sized by hosts (N13), and the front size is a K2 metric.
**Outline delta:** *(omitted from the public edition)*

### F12 — Open-source practice: normalisers are aggressive, and frontier APIs are host-keyed with batched discovery

**Claim:**
- **StormCrawler's `BasicURLNormalizer`** (commit `6f64162d`, 2026-11-23) removes the fragment and repairs "&"-for-"?" queries. It drops configured query parameters, optionally drops 32-hex values (session ids), lowercases the host, optionally applies IDNA, and **sorts query parameters** (`pairs.sort(comp)`).
- **SURT** (`internetarchive/surt` @ `45587ad8`) writes hosts reversed and also sorts parameters (`'org,archive)/goo?a=1&a=2&b'`).
- **The URL Frontier API** (`crawler-commons/url-frontier` @ `c3878096`, 2026-11-13) defines `GetURLs`, `PutURLs` and `PutDiscovered`, queues keyed by a client-chosen key ("the hostname being the default") and crawl namespaces. URLs handed out stay "in transit" until updated or until `delay_requestable` elapses ("30 seconds in the reference implementation"). Its README says "What limits the ingestion rate of a service is the per-message cost, so grouping the discovered URLs … is what a client should do". URL filtering and robots are out of its scope.

**Status:** VERIFIED
**Evidence class:** E4 (OSS code at pinned commits)
**Evidence:** `https://raw.githubusercontent.com/apache/stormcrawler/6f64162d5e92a041cba2199fcfea781f9db3322f/core/src/main/java/org/apache/stormcrawler/filtering/basic/BasicURLNormalizer.java`; `https://raw.githubusercontent.com/internetarchive/surt/master/README.rst`; `https://raw.githubusercontent.com/crawler-commons/url-frontier/master/API/README.md` and `…/API/src/main/protobuf/urlfrontier.proto`; commit SHAs from the GitHub API.
**Retrieved:** 2026-11-29T23:06:46Z (README); 2026-11-29T23:11:45Z (proto, SURT, SHAs); 2026-11-29T23:12:01Z (normaliser)
**Implication for the spec:** Parameter sorting is common practice, but by RFC 3986's test it is a false-positive risk. We keep it out of the key and allow it only as a validated host rule (D2). The in-transit timeout shape matches our checkout semantics (CT-C1-03), and batched `PutDiscovered` matches N2. Reversed-host (SURT) order is our *sort key* for the cold registry. It is never our identity.
**Outline delta:** EXTENDS DI-038 with a concrete rule split.

### F13 — Link volume: a median page has 43 same-site and 6 external outgoing links

**Claim:** In 2025, "at the median, desktop pages contained 43 links to the same site and mobile pages 39, while at the 90th percentile those numbers jumped to 174 and 161". External links had a median of 6 (p75 13, p90 25).
**Status:** VERIFIED
**Evidence class:** E4 (measurement report; HTTP Archive crawl population, biased to popular sites)
**Evidence:** `https://almanac.httparchive.org/en/2025/seo` (Outgoing links, Figs 5.41–5.42).
**Retrieved:** 2026-11-29T23:13:45Z
**Implication for the spec:** N1–N4. The measured population is the HTTP Archive set, not our crawl. C1 must measure its own links per parsed page (REQ-C1-15).
**Outline delta:** EXTENDS 13_B2 (a missing input: link volume).

### F14 — Open datasets for bootstrap: Common Crawl's URL captures and host-level ranks

**Claim:**
- **The November 2026 crawl** has "2.20 billion web pages … from 41.2 million hosts or 34.2 million registered domains and include 767.9 million new URLs, not visited in any of our prior crawls".
- **The September–November 2026 host graph** has "250.6 million nodes and 2.2 billion edges", of which "185.7 million dangling nodes (74.12%)". It ships host ranks ("harmonic centrality and pagerank"). The domain graph is PSL-based (145.6M nodes).
- **Opt-outs.** Common Crawl publishes an "Opt-Out Ledger" of legal opt-out requests.

**Status:** VERIFIED
**Evidence class:** E4 (dataset announcements; `graphinfo.json`)
**Evidence:** `https://commoncrawl.org/blog/november-2026-crawl-archive-now-available` (2026-11-23; refreshes S-201). `https://commoncrawl.org/blog/host--and-domain-level-web-graphs-september-october-and-november-2026` (2026-11-25). `https://index.commoncrawl.org/graphinfo.json`. `https://commoncrawl.org/blog/common-crawl-foundation-opt-out-registry`. `https://commoncrawl.org/get-started` (CDXJ and URL index).
**Retrieved:** 2026-11-29T23:10:36Z–23:10:52Z
**Implication for the spec:** A cold start can seed ~10⁹ URLs and a reputation prior for ~2.5×10⁸ hosts at the cost of a download. Dangling nodes (74%) are hosts known only by in-links, i.e. exactly the tracked-but-unfetched population. Using the dataset is a licensing and opt-out question for C3/K3, and Q-15 (v0 corpus) is related (OQ).
**Outline delta:** EXTENDS meta-plan §3.2 SOURCES ("open crawl datasets for bootstrap").

### F15 — Capability URLs leak, and crawlers are one of the ways they surface in search results

**Claim:** Capability URLs leak via Referer headers, third-party scripts and synced histories. "Any of these sources of URLs can be used by search engines and other crawlers, and may therefore result in pages protected through capability URLs being shown within search results."
**Status:** VERIFIED
**Evidence class:** E4 (W3C TAG First Public Working Draft, 2014-02-18; never advanced, so cited as practice guidance)
**Evidence:** `https://www.w3.org/TR/capability-urls/` (§ risks; § mitigations: "The path under which capability URLs are found should be listed within robots.txt").
**Retrieved:** 2026-11-29T23:13:45Z
**Implication for the spec:** Unlinked URLs supplied by tenants (Contents requests, Websets imports, agent browsing) must not enter the public frontier on one tenant's say-so (D7).
**Outline delta:** EXTENDS 11_B1 (tenant-supplied URL handling) and Q-33 (private corpora).

### F16 — Campaign parameters identify the referrer, not the content

**Claim:** Google Analytics documents `utm_id`, `utm_source`, `utm_medium`, `utm_campaign`, `utm_source_platform`, `utm_term` and `utm_content` as parameters added "to the destination URLs … [so] you can view which campaigns refer traffic". Google's canonicalisation guide uses `?gclid=ABCD` as the duplicate of a clean product URL.
**Status:** VERIFIED
**Evidence class:** E4 (vendor documentation)
**Evidence:** `https://support.google.com/analytics/answer/10917952` ("URL builders: Collect campaign data with custom URLs"); the F8 canonicalisation page.
**Retrieved:** 2026-11-29T23:13:45Z
**Implication for the spec:** A small global strip list (`utm_*`, `gclid`, `fbclid`-class) is justified as a policy rule with a very low false-positive rate. It is versioned in `p`, and a per-host opt-out exists if digests disagree (D2).
**Outline delta:** EXTENDS 14_B3 D1.

### F17 — Sources not read (recorded so they are not cited)

**Claim:** Three standard references could not be fetched:
- Olston & Najork's "Web Crawling" survey (`http://infolab.stanford.edu/~olston/publications/crawling_survey.pdf`: "Empty reply from server"; HTTPS: `SSL_ERROR_SYSCALL`).
- Bar-Yossef et al., "Do not crawl in the DUST" (Technion URL: HTTP 404; ACM DL: HTTP 403; `www2007.org`: expired TLS certificate).
- Dasgupta et al., KDD 2008 rewrite-rule learning (HTTP 404).

**Status:** INACCESSIBLE
**Evidence class:** —
**Evidence:** curl outcomes at the stated URLs.
**Retrieved:** 2026-11-29T23:07:06Z; 2026-11-29T23:08:26Z; 2026-11-29T23:10:21Z
**Implication for the spec:** The learned host-equivalence rules in D2 are our own E5 design. Literature on rewrite-rule learning exists but is not cited here. A later row may fetch it.
**Outline delta:** —

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C1** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C1-01** | `UrlCandidate` (event, batched per producer) | C1 intake (producers: D1 link column, the C5 rendered-DOM link column, C1 sitemap/feed pollers, the push intake, bootstrap importer, partner/vendor URL lists (F2), KE URL claims (F-stream), demand aggregator) | `{raw_url, source_class ∈ {link, link_rendered, sitemap, feed, push_owner, websub, bootstrap, partner, ke_claim, demand}, source_ref (obs_id \| delivery_id \| submission_id \| aggregate_id), referring_host_key?, referring_domain_key?, hints{lastmod?, changefreq?, sitemap_priority?, news_pub?, rel ∈ {nofollow, ugc, sponsored}?, link_zone ∈ {main, nav, footer}?}, scope = public}`. At-least-once; **idempotent** effect (INV-16). Tenant-private candidates are rejected at intake with a counted reason |
| **CT-C1-02** | URL registry (table) + its change feed | C2 (priority, `next_due`), C3, C4, D2/D3, E5 (removal/backfill), K2 ("why is X tracked?") | One row per `url_key` (data model §4). Field-level single writers: C1 owns identity, discovery and state fields; C2 owns `priority`, `next_due` and `refresh_class`; outcome fields are applied from CT-B3-10 in generation order (INV-13). The change feed follows the CT-B3-09 pattern |
| **CT-C1-03** | Frontier dispatch (RPC + checkout semantics) | C4 (with C3 eligibility) | `GetReady(vbucket, now, max_hosts, max_per_host) → [{host_key, items[{url_key, norm_url, crawl_class, priority, profile_hint}]}]`. A checked-out item is *in transit* until its outcome arrives through CT-B3-10, or until `checkout_ttl` (PROPOSED 120 s) returns it. Dispatch is at least once; C4's generation `g` makes the effect once (B3 D1, A6-015) |
| **CT-C1-04** | Alias / equivalence edges (table) | D2/D3 (canonical selection → `doc_key`), G5, serving Contents lookup (URL → `url_key` → head), E5, C2 | `{from_key, to_key, kind ∈ {policy_migration, redirect_observed, rel_canonical_observed, sitemap_declared, learned_rule}, evidence[], rule_id?, confidence, valid_from_version, revoked_at?}`. Edges never delete history. `policy_migration` edges are permanent |
| **CT-C1-05** | Normalisation policy artefact (versioned library + test vectors) | every URL producer and comparer: gateway Contents coalescing (B1 D10), C6 live fetch, C4 redirect handling, D1 link extraction, I3 imports | `{p, url_standard_version, psl_digest, strip_list, rules, vectors_digest}`. One implementation. Every component pins the same `p` per release |
| **CT-C1-06** | Host/domain discovery record (feature-store rows) | C2, C3, D3, K2 | Per host: tracked counts, new-URL growth, fetch and unique-digest yield, trap score, pattern table, sitemaps and feeds with ETags and lastmod accuracy, WebSub leases, push verification, wildcard-probe result. Per registrable domain: reputation inputs and discovery budget |
| **CT-C1-07** | Owner push intake (external API; extension tier C1) | site owners → C1 | IndexNow-shaped: `{host, key, keyLocation?, urlList ≤ 10,000}`. Key-file verification before acceptance (202 while pending). 422 for off-host URLs. Per-host 429. Hints only |

**Consumed by C1:** CT-B3-10 `ObservationCommitted` (fetch outcomes, redirect targets, and pointers to the `outlinks` and `rel_canonical` derived columns); CT-B3-09 change feeds over D1/D2 derived columns; **CT-018** demand aggregates (refinement below); CT-B3-07 deny set (suppression mirror); C3's parsed robots `Sitemap:` records; D3 verdicts (dup-cluster yield per host, soft-404 flags) via CT-C1-06 feedback.

**Refinement proposed for CT-018** (the gateway is the producer; C1 is a new consumer):
- `DemandGap{window, topic_id | entity_id | host_key, demand_bucket, coverage_signals{live_fallback_rate, low_score_rate, zero_result_rate}}`, with k-anonymity ≥ k.
- `RequestedUrlAggregate{window, url_key, distinct_tenant_bucket}`, from non-ZDR, public traffic only, emitted only when distinct tenants ≥ k (PROPOSED k = 3).

There are no raw queries and no tenant ids (04_A4 F14; B1 ZDR).

---

## 4. Data model

**Identity (refines 14_B3 D1).**
- `norm_url_p(raw)`: deterministic, network-free and idempotent (D2).
- `url_key = trunc128(H(norm_url_p))`, where H is a collision-resistant cryptographic hash. A non-adversarial fingerprint is not enough, because spammers can craft inputs (D1).
- The policy version is **stored in the row, not mixed into the hash**. So a policy change re-keys only the URLs whose normal form actually changes.
- `host_key = H64(host)`.
- `domain_key = H64(registrable_domain_psl)`.
- `vbucket = H(domain_key) mod V` (V = 4,096, PROPOSED), with salt sub-partitions for oversized domains (D4).
- **Term fix:** 14_B3 D1 calls the normalised URL `canonical_url`. This note uses **`norm_url`**, and reserves "canonical" for D2/D3's serving selection (glossary delta).

**URL registry row** (cold, columnar, object storage; sorted by vbucket, then reversed host (SURT-style), then path; ≈60 B/URL compressed per `frontier_cold_bytes_per_url`):

| Field group | Fields | Writer | Merge rule (idempotent) |
|---|---|---|---|
| identity | `url_key`, `norm_url`, `p`, `host_key`, `domain_key`, `vbucket`, `pattern_id` | C1 | set once (per `p`) |
| discovery | `t_disc_first` (min), `t_disc_last` (max), `src_mask` (bit-OR), `best_src_trust` (max), `ref_domains_sketch` (bottom-4 of H32(referring domain), union), `hub_yield` (EWMA of new URLs per fetch of this URL) | C1 | CRDT-style (min/max/OR/union), so replays never inflate |
| hints | `hint_lastmod` (max; untrusted), `hint_changefreq`, `hint_news_pub`, `push_last` (max) | C1 | max / last-by-source-seq |
| state | `state ∈ {discovered, admitted, deferred(tier), excluded(reason), fetched_ok, fetched_err, redirected, gone, expired, suppressed}`, `demand_only` | C1 | a monotone state machine per key. Outcomes apply in `g` order (INV-13) |
| outcome mirror | `last_obs_id`, `last_t_fetch`, `last_status_class`, `consec_failures`, `redirect_to_key`, `rel_canonical_key` | C1, from CT-B3-10 | apply if `g > applied_g` |
| equivalence | `alias_of`, `rule_id` | C1 | versioned edges (CT-C1-04) |
| schedule | `priority`, `next_due`, `refresh_class`, `crawl_class` | **C2** | C2 is the single writer |
| policy flags | `do_not_fetch` (removal basis), `capability_risk` | C1 (from deny set, D7) | sticky until the basis is lifted |

**URL-seen key index** (NVMe KV per vbucket; 24 B/URL): `url_key → {state:4b, hot:1b, src_mask:8b, last_fetch_day:16b, registry_run_ref}`. It is rebuildable from the registry, so its replicas are an availability choice, not a durability one.

**Hot due set** (KV; 200 B/URL per `frontier_hot_bytes_per_url`): URLs with `next_due ≤ now + 7 d`, ordered by `(vbucket, host_key, next_due, −priority)`, carrying `norm_url`, `crawl_class` and the profile hint.

**Workbench** (RAM, per vbucket owner): a heap of hosts keyed by `max(host_ready_at, ip_ready_at)` (readiness from C3). Each host holds a bounded queue (PROPOSED ≤ 32 URLs) ordered by C2 priority (F9, F11).

**Host record** (feature store, ≈1 KB per `host_feature_bytes`) and **domain record** (CT-C1-06): `B_d` (discovery budget), `ref_paying_domains` (HyperLogLog), `ext_prior` (bootstrap rank), `trap_score`, a pattern table (top-N templates with `new_urls_7d` and `unique_digest_yield_7d`), sitemaps and feeds (`url`, ETag, `last_fetch`, `lastmod_accuracy`), WebSub (`hub`, `lease_expiry`, `secret_ref`), `push_verified_at`, `wildcard_200` (soft-404 probe).

**Discovery log** (durable; queue = pointers per HD-2): batches of CT-C1-01 per producer table version. It is retained ≥ 7 days for replay.

---

## 5. Design

```
 SOURCES (producers of CT-C1-01)                C1 DISCOVERY & FRONTIER (per vbucket owner)                     CONSUMERS
 ─────────────────────────────                  ───────────────────────────────────────────                    ─────────
 D1 outlinks column (every non-identical fetch)─┐
 C5 rendered-DOM links ────────────────────────┤   ┌────────┐   ┌────────────────┐   shuffle by      ┌────────────────────────────┐
 sitemap / feed / hub pollers (C1, polite) ─────┤   │ intake │──▶│ normalise (p)  │── vbucket ──────▶│ 1 LRU (recent keys)        │
 owner push CT-C1-07 · WebSub callbacks ───────┼──▶│ (durable│   │ classify, scope│   (batched,       │ 2 filters → exact key index│──▶ CT-C1-02 change feed ─▶ C2
 bootstrap (open-crawl URLs, host ranks) ──────┤   │  log)  │   │ reject+reason  │    sorted)        │ 3 budget gate (D6)         │
 partner / vendor URL lists ───────────────────┤   └────────┘   └────────────────┘                   │ 4 registry merge (CRDT)    │──▶ CT-C1-04 alias edges ─▶ D2/D3, G5
 KE URL claims (website, profile) ─────────────┤                                                      └─────────────┬──────────────┘
 demand aggregates (CT-018, gated, D7) ────────┘                                                                    │
                                                    registry (cold, object store) ◀── compaction ────────────────┤
 ObservationCommitted (CT-B3-10) ──▶ outcome apply (g order): state, redirect/canonical hints ──▶ registry        │
                                                    hot due set (KV, ≤ 7 d) ◀── C2 writes next_due, priority ─────┤
                                                    workbench (RAM, per host) ◀── C3 readiness ──▶ GetReady (CT-C1-03) ─▶ C4
```

**The write path for one discovered link.**
1. D1 commits an `outlinks` artifact for observation `o`. The change feed hands C1 a pointer.
2. Intake resolves the batch, normalises each URL under `p` (or rejects it with a reason: unsupported scheme, length > 8 KiB, malformed, private scope) and computes `url_key`, `domain_key` and `vbucket`.
3. Candidates are grouped by vbucket and sent as one batch per destination, so 88% stay local (N3).
4. The owner drops repeats seen in the last minutes (LRU) and checks the rest against the per-run filters and the exact key index in sorted order.
5. **Unknown** keys are budget-gated (D6): admitted, deferred to a backoff tier, or excluded with a reason. Their row is inserted with `t_disc_first`.
6. **Known** keys get an idempotent stats merge (src_mask, `ref_domains_sketch`, hints). A merge never changes the key.
7. A batch is acknowledged only after its registry delta and the key-index update commit together, under the owner's lease epoch, with an `op_id` (INV-12, INV-16). Replays are no-ops because every merge is min/max/OR/union.

**The dispatch path.**
1. C2 writes `next_due` and `priority` for the URLs it wants.
2. C1 materialises URLs due within the horizon into the hot set and refills each host's workbench queue from it.
3. C3 supplies host and IP readiness.
4. `GetReady` hands C4 batches per host. C4 reserves `g` and fetches.
5. The outcome returns through the observation layer, never through a frontier RPC, so it is durable (B3 D7).

**Fast path for definite-new, high-trust URLs** (news sitemaps, feeds, owner push). A miss on every filter is a certain "new". Such URLs are inserted and offered to C2 at once, without waiting for compaction. The LD2 target is p50 ≤ 2 min (PROPOSED).

---

## 6. Decisions

### D1 — URL identity is two-level: a policy-versioned key plus reversible alias edges

**Decision:** `url_key = trunc128(H(norm_url_p))`, with `p` stored per row. Only the safe rewrites of D2 change `norm_url`. Redirects, `rel=canonical`, sitemap declarations and learned host rules create **alias edges** (CT-C1-04) between keys. Crawl-time deduplication fetches one representative per alias class and samples the rest (PROPOSED 1%) to verify the rule. Serving identity (`doc_key`) stays with D2/D3 (14_B3 D1).
**Options considered:** (a) aggressive normalisation inside the key (sorted parameters, `www`/trailing-slash folding, path case-folding); (b) RFC-minimal keys with no aliasing; (c) a key plus alias edges.
**Why not the others:** (a) produces false positives that merge two resources' histories **irreversibly** under one key. RFC 3986 says to avoid them "strictly" (F3), and B3 rejects silent history merges (D1, N1). (b) wastes politeness and discovery budget on aliases, e.g. `?gclid=` duplicates (F8, F16).
**Evidence class:** E4 (F3, F4, F8, F12), E5
**Invariant:** INV-1 (history is keyed by the `url_key` that was fetched and is never re-keyed); proposed INV-C1-b (identity is policy-versioned and network-free).
**Failure mode:** A learned rule wrongly aliases distinct pages, e.g. `?id=` mistaken for a tracking parameter. *Detect:* sampled verification fetches show digest disagreement within the class. *Recover:* revoke the rule (`revoked_at`). The affected keys become independent again, and nothing in history moves.
**Implication for the spec:** D2/D3 consume CT-C1-04. Serving Contents resolves a user URL through `p` and then the alias edges.
**Outline delta:** REFINES 14_B3 D1 (what the key covers; the term `norm_url`).

### D2 — Normalisation policy p₀: what is in the key, and what is deliberately not

**Decision:** p₀ consists of:
1. Parse and serialise with the pinned URL-Standard parser (F4).
2. Lowercase the scheme and host; apply UTS #46 IDNA to ASCII.
3. Drop the default port; an empty path becomes `/`.
4. Remove dot-segments; uppercase percent-encoding hex; decode unreserved characters (F3).
5. Drop the fragment.
6. Remove the **global strip list**: `utm_*`, `gclid`, `fbclid` and like click identifiers (F16), with a per-host opt-out when sampled digests disagree.
7. Accept only `http` and `https`; reject userinfo; reject a normalised length above 8 KiB, and penalise lengths above 2,048 characters (the sitemap limit, F6) in the budget.

**Deliberately not in the key:**
- parameter order (StormCrawler and SURT sort it, F12);
- `http` versus `https`;
- `www.` versus the bare host;
- the trailing slash;
- path case;
- session-id stripping beyond the strip list.

Each of these becomes a learned host rule (D1), and it is activated only after ≥ N agreeing digest pairs and no disagreement (PROPOSED N = 20).
**Options considered:** (a) RFC syntax only; (b) p₀; (c) StormCrawler-style defaults inside the key.
**Why not the others:** (a) leaves campaign duplicates, which are the most common alias class Google names (F8). (c) sorts parameters and drops 32-hex values, and either can merge distinct resources (F3).
**Evidence class:** E4 (F3, F4, F6, F12, F16), E5
**Invariant:** `norm(norm(u)) = norm(u)` (idempotence, F4). Normalisation never fetches.
**Failure mode:** A parser upgrade changes serialisations for some IDN hosts. *Mitigation:* the parser version is part of `p`, so the upgrade is a D10 migration with an alias edge per changed key. A test-vector suite (REQ-C1-02) blocks an unannounced change.
**Implication for the spec:** CT-C1-05 is shared by the gateway (B1 D10 coalescing on the "normalised URL"), C6, C4 and I3.
**Outline delta:** EXTENDS 11_B1 D10 (which normaliser coalescing uses).

### D3 — The seen-test is exact, batched per partition, and accelerated by filters it never trusts

**Decision:**
- **Authority.** An exact **NVMe key index** per vbucket (24 B/URL, N10). Its runs carry filters with a total budget of `bloom_bytes`, 2.4 TB at 1% FPR.
- **In front of it.** A per-owner LRU of recently seen keys, which BUbiNG reports discards > 90% of discoveries (F11).
- **Batching.** Lookups arrive in sorted batches per vbucket. There is no per-link RPC.
- **Filter semantics.** A filter **negative** is authoritative ("new") and feeds the fast path. A filter **positive** always goes to the exact index. **Nothing is ever dropped on a probabilistic positive.**

**Options considered:**
- (a) Bloom-only;
- (b) per-link RPC to a KV store;
- (c) point reads against the object-store registry;
- (d) DRUM-style periodic sorted merges with no index;
- (e) the chosen exact index with filters and batching.

**Why not the others:**
- (a) silently loses about 1% of new URLs forever, and more when the filter is undersized (F11). At N6 that is ≈10⁸ URLs/day.
- (b) the binding cost is the per-message rate (F12): ~3.5–4.5×10⁶ messages/s (N2).
- (c) ≈$0.36M/month in GETs (N5).
- (d) is sound and cheaper in RAM, but adds the merge period to discovery latency. At 2×10¹² keys it needs 9–53 GB/s of sequential reads (N17). It is the 10¹³ path (§11).

**Evidence class:** E4 (F9, F10, F11, F12), E5 (N2–N5, N10)
**Invariant:** proposed **INV-C1-a**: no silent URL loss. A valid candidate ends either in the registry or in a counted rejection reason. Probabilistic structures can only cause extra exact work.
**Failure mode:** A filter saturates because tracked URLs exceed the sizing. *Detect:* fill ratio and observed FPR per run (K2). *Recover:* rebuild the filters per run. Correctness is unaffected, because positives are verified.
**Implication for the spec:** B2 adds `url_index_bytes_per_url` = 24 B. KV nodes rise from 12 to 18 (N10).
**Outline delta:** EXTENDS 13_B2 §4.1 (a missing exact store).

### D4 — Three tiers, partitioned by registrable domain into virtual buckets; memory bounded by hosts

**Decision:**
- **Tiers.** Registry (cold, authoritative), hot due set (≤ 7 days, KV) and workbench (RAM).
- **Partitioning.** `vbucket = H(domain_key) mod 4,096`. The vbucket map is shared with C4's lease protocol, so scheduling and fetch ownership co-locate (A6-020).
- **Oversized domains** get salt sub-partitions by `host_key`. Their logical owner, which holds the domain budget, stays one, and more partitions never raise an origin's allowed rate (DI-035).
- **Workbench.** Per-host queues of ≤ 32 URLs (PROPOSED), with a ready-heap over hosts (F9, F11).
- **Rebuild.** A lost owner rebuilds its hot set by scanning its registry slice (29 GB, N11) for `next_due ≤ now + 7 d`, and its workbench from the hot set.

**Options considered:** (a) one large KV holding everything hot (400 TB, `frontier_all_hot_bytes`); (b) a queue per URL in a broker; (c) Mercator's front/back queues (in memory, bounded by URLs); (d) the chosen tiers.
**Why not the others:** (a) costs ~30× the hot set in KV for URLs that are not due. (b) turns scheduling state into undeletable, unqueryable messages, and HD-2 says queues carry pointers only. (c) is the right shape at one node, but its memory grows with URLs. (d) keeps memory proportional to active hosts (N13), which is BUbiNG's design goal (F11).
**Evidence class:** E4 (F5, F9, F11), E5 (N11–N13)
**Invariant:** the workbench and hot set are caches of the registry plus C2's schedule. Losing them loses no state (INV-1 for the history; INV-C1-a for URLs).
**Failure mode:** A mega-domain (a hosting platform before its PSL entry exists) concentrates one vbucket. *Detect:* per-vbucket skew > 4× the median. *Recover:* salt by host with the budget owner unchanged. The PSL update itself is a D10 migration.
**Implication for the spec:** C4 consumes the vbucket function. K2 alarms on front size, skew and refill misses.
**Outline delta:** CONFIRMS DI-043 and DI-035; EXTENDS 13_B2 §4.1.

### D5 — Discovery is a set of source classes with trust, verification and provenance; push data are hints

**Decision:** Every candidate carries `source_class` and `source_ref` (CT-C1-01), so "why is this URL tracked?" is answerable (INV-5). The per-class rules follow.

| Class | Verification | Trust prior (PROPOSED) | Fast path | Notes |
|---|---|---|---|---|
| `link` | from our own observation | by referring domain reputation; `nofollow`/`ugc`/`sponsored` count at ¼ and never raise reputation | no | **Extract links on every non-byte-identical fetch**, independent of the Simhash re-embed gate. Hub pages change their links while their main text looks unchanged |
| `link_rendered` | from a C5 render | as `link` | no | some links appear only after JavaScript runs (F2) |
| `sitemap` | location and scope rules; cross-host only via robots `Sitemap:` (F6) | high for in-scope URLs | yes for news sitemaps | `lastmod` is stored with a per-host accuracy score; `priority` is used only within a site; `changefreq` is ignored by default (F6) |
| `feed` | Atom/RSS from discovered `<link rel=alternate>` or sitemaps | high | yes | polled with conditional GET; hub-yield-driven cadence (N14) |
| `websub` | subscription verified, HMAC secret per subscription (F7) | high | yes | the payload is a **hint**: we fetch the items ourselves; leases renewed before expiry |
| `push_owner` | IndexNow-style key file (F7) | medium | yes | per-host 429; budgeted; never bypasses D6 |
| `bootstrap` | dataset provenance (F14) | prior only | no | URLs and host ranks only; no content in C1 |
| `partner` | contract + delivery manifest (F2) | contractual | per contract | licensing metadata carried from the delivery |
| `ke_claim` | KE claim with evidence (`website`, `careers`, profile URLs) | by claim confidence | no | entity-driven coverage (Q-22) |
| `demand` | the D7 gate | low until fetched | no | aggregates only |

**Options considered:** (a) links only, with sitemaps as seeds; (b) treat push payloads as observations; (c) the class model.
**Why not the others:** (a) misses low-link documents, which Exa names as an agent requirement (F2), and news latency. (b) would serve content we did not fetch, bypassing robots, noindex and attribution (INV-4, INV-5).
**Evidence class:** E4 (F6, F7, F14), E1 (F2), E5
**Invariant:** every served version comes from our own fetch or a vendor contract (INV-1, INV-5). A hint can reorder work, but it never creates content.
**Failure mode:** A push flood from a newly verified host. *Detect:* submissions per host versus its yield. *Recover:* 429, a budget cut and deferral. Verified hosts keep their key; spam does not.
**Implication for the spec:** D1 must emit `outlinks` for every payload row (B2's parse stage already runs on every success). C5 must emit rendered links. C3 must hand C1 the robots `Sitemap:` records.
**Outline delta:** EXTENDS meta-plan §3.2 SOURCES; REFINES 13_B2 D2 (the discovery budget has sub-classes; split in D9).

### D6 — Trap and infinite-space control: reputation-scaled domain budgets, defer-not-drop, pattern yield feedback

**Decision:**
- **Budget.** Each registrable domain `d` has a rolling new-URL admission budget `B_d = B₀ + β · log2(1 + r_d) · y_d`, where:
  - `r_d` = distinct referring *paying* registrable domains (an HLL over `link` sources), with the bootstrap rank as a prior;
  - `y_d` ∈ [0, 1] = recent yield = (fetches with a new digest, not soft-404, not a dup cluster) ÷ fetches, using D3 verdicts.
  - Defaults (PROPOSED): B₀ = 1,000 new URLs/day; β tuned so that the top 10⁴ domains reach ~10⁷/day.
- **Over budget.** Candidates are **deferred** into exponentially spaced backoff tiers (1 d, 2 d, 4 d … 64 d), and re-tested when `r_d` or `y_d` changes (F10, BEAST). They are never deleted for being over budget.
- **Within a domain,** a **pattern table** generalises paths (digit runs → `#`, hex runs → `h`, query keys sorted for the template only) and tracks `new_urls_7d` and `unique_digest_yield_7d` per pattern.
- **Patterns are quarantined** (deferred, not dropped) when growth > G (PROPOSED 10⁴/day) and yield < Y (PROPOSED 5%). This covers:
  - calendar-like increments, facet combinations and sort permutations (F8);
  - repeating path segments (`/a/b/a/b/…`);
  - depth > 16 segments;
  - more than 8 query parameters.
- **Wildcard probe.** A per-host fetch of a random path detects hosts that answer 200 for every path (soft-404 wildcards). Their unseen paths then need a link from a different host or a sitemap.

**Options considered:** (a) fixed per-site caps; (b) BFS depth limits; (c) PageRank-like importance at crawl time; (d) the chosen budget + defer + pattern-yield design.
**Why not the others:**
- (a) and (b) fail on legitimate "monsters" with 10⁸ pages or 10⁷ virtual hosts, while spam dominates BFS after 3–4 levels (F10).
- (c) is disk-heavy at this scale and can be manipulated by link farms (F10).
- (d) uses resources that spammers must pay for, plus a yield signal they cannot fake without producing unique content.

**Evidence class:** E4 (F8, F10, F11), E5
**Invariant:** proposed INV-C1-a (deferral is not loss). INV-6 (discovery fetches are charged to the `discovery` crawl class and the domain budget). The trap bound is a consequence: no domain's admitted-URL growth exceeds `B_d`.
**Failure mode:** A legitimate news site launches 10⁶ new URLs in a day and hits B₀. *Detect:* a deferred-backlog alarm for domains with high `r_d`. *Recover:* yield above Y lifts `B_d` within a day. A sitemap or feed with an accurate history bypasses the pattern quarantine for in-scope URLs.
**Implication for the spec:** D3 feeds `y_d` (CT-C1-06). C2 fetches only admitted URLs. K2 exports budgets and quarantines per domain.
**Outline delta:** EXTENDS DI-043 (per-site/per-pattern budgets now have a formula and defer semantics).

### D7 — Demand-driven discovery is aggregate-only and gated against capability-URL leaks

**Decision:**
- **Topic gaps** (`DemandGap`, CT-018) raise the discovery budget of hosts whose served documents match the topic, and add those hosts' sitemaps and hubs to the poll set. They never add URLs directly.
- **User-requested URLs** (Contents, Websets imports, agent browsing, live-fetch outlinks) become `demand` candidates **only** if *all* of these hold:
  - the traffic is non-ZDR;
  - the URL is public scope (not a C3 tenant corpus);
  - `distinct_tenant_bucket ≥ k` (k = 3, PROPOSED), **or** the URL is independently discovered via `link`/`sitemap`/`feed`;
  - no `capability_risk` heuristic fires (a high-entropy path or query token ≥ 96 bits, or known share-link patterns);
  - no active suppression covers it.
- **Demand-only URLs** are flagged `demand_only` until independent discovery arrives.

**Options considered:** (a) every requested URL feeds the frontier; (b) no demand signal at all; (c) the gate.
**Why not the others:** (a) publishes capability URLs into a shared index (F15) and turns one tenant's request into a cross-tenant disclosure. It also contradicts B1 ZDR ("no request or response content is retained … beyond the request's lifetime"). (b) contradicts the disclosed demand→index-growth loop (04_A4 F14) and agents' coverage needs (F2).
**Evidence class:** E4 (F15), E1 (04_A4 F14), E2 (11_B1 ZDR), E5
**Invariant:** INV-4 (suppression dominates: discovery never re-admits a suppressed URL); INV-10 (region confinement: aggregates are region-scoped); the ZDR profile.
**Failure mode:** A capability URL passes the heuristic via k colluding or innocent tenants. *Detect:* an owner removal request, or a `capability_risk` re-score. *Recover:* suppression (RM1) plus `do_not_fetch`; the alias class is suppressed together.
**Implication for the spec:** CT-018 gains `RequestedUrlAggregate`. **Conflict:** 14_B3 D7 admits live-fetch write-back to the shared head when "public, not tenant-private … not noindex" and does not mention ZDR. Under B1's ZDR profile, write-back looks like retention of response content. X2 must rule (q-candidate).
**Outline delta:** EXTENDS 04_A4 F14 (the demand loop gets a privacy gate); CONFLICTS-WITH 14_B3 D7 on ZDR (flagged).

### D8 — Bootstrap from open datasets and our own crawl history; content is not imported by C1

**Decision:**
- **Cold start.** Seed the registry from an open-crawl URL index (≈2.2×10⁹ URLs per monthly crawl) and the host graph (2.5×10⁸ hosts with harmonic-centrality and PageRank ranks) as `bootstrap` candidates and `ext_prior` (F14).
- **Steady state.** The authoritative re-seed is our own crawl history (every `url_key` ever observed) plus the discovery log.
- **Content.** Importing archive content (an external-archive observation source) is an E1/B2 decision, not C1's.

**Options considered:** (a) start from hand-picked seeds only; (b) import external content as observations; (c) URLs and priors only.
**Why not the others:** (a) takes months to reach host breadth, while throughput needs ≥ 10⁵–10⁶ hosts in the front (N12). (b) mixes another crawler's clock and policy into INV-1/INV-7 (`t_fetch` is *our* fetch) and raises licensing questions (C3/K3).
**Evidence class:** E4 (F14), E1 (F1), E5
**Invariant:** INV-7 (a bootstrap prior never stamps `t_fetch`).
**Failure mode:** An opt-out or a robots change makes a seeded domain off-limits. *Mitigation:* C3 checks robots at dispatch. Seeds are only candidates.
**Implication for the spec:** relates to Q-15 (v0 corpus, deferred to G2). C3/K3 own the dataset terms.
**Outline delta:** EXTENDS meta-plan §3.2 SOURCES.

### D9 — Registry lifecycle: a monotone state machine, an expiry rule, and a default split of the discovery budget

**Decision:**
- **State machine.** `discovered → admitted | deferred(t) | excluded(reason)`. Then `admitted → fetched_ok | fetched_err | redirected | gone`. Any state goes to `suppressed`, and only unfetched states go to `expired`.
- **Expiry.** `expired` applies to never-fetched URLs with `best_src_trust < τ` that have not been re-discovered for 180 days (PROPOSED, aligned with `history_retention_days`). The key-index entry is dropped. The registry row moves to a cheap tombstone run, so a re-discovery restores `t_disc_first`.
- **Default split of the 2.5×10⁹/day discovery budget** (offered to C2, which owns the allocation):

| Share | Purpose |
|---|---|
| 5% | hubs, feeds and sitemaps (N14) |
| 5% | verified push |
| 10% | admission re-tests of deferred URLs |
| 10% | exploration of low-prior domains (A6-018's reserved allocation) |
| 70% | ranked new URLs |

**Options considered:** (a) keep everything forever; (b) delete unfetched URLs after a fixed age; (c) expire to tombstones.
**Why not the others:** (a) accrues ≈2.7×10¹² unfetched URLs a year (N9), doubling the key index about every 9 months. (b) loses the discovery history and re-admits trap URLs as new.
**Evidence class:** E5 (N6–N9), E4 (F10: tracked ≫ crawled is normal)
**Invariant:** state transitions are monotone per key (INV-13). `suppressed` is absorbing for discovery (INV-4).
**Failure mode:** Expiry removes a key that a pinned Snapshot or a history row still references. *Mitigation:* expiry applies only to **never-fetched** keys. A fetched key's identity lives in crawl history forever (INV-1), and the version index keys on `url_key` (CT-017).
**Implication for the spec:** C2 consumes the split as a default. B2 adds `never_fetched_expiry_days` and `tracked_growth_per_day`.
**Outline delta:** EXTENDS 13_B2 D2.

### D10 — Policy migration (p → p+1) re-keys by scan, writes alias edges, dual-reads, and never touches history

**Decision:**
1. Ship the policy p+1 artefact with test vectors (CT-C1-05).
2. Scan the registry. Every key whose `norm_url` changes gets a new row plus a permanent `policy_migration` alias edge (old → new). This takes ≈556 CPU-hours over a 15-minute I/O scan (N16).
3. During cutover, readers resolve through the alias edge and intake writes under p+1. Releases (G5) switch only when both the alias table and the re-keyed views are output-complete (14_B3 D1, D6).
4. Crawl history keeps the old keys (INV-1).
5. A PSL change is a scoped migration of the affected domains: `domain_key` and `vbucket` move, and budgets are split.

**Options considered:** (a) mix `p` into the hash and re-key everything; (b) rewrite history; (c) scoped re-key plus aliases.
**Why not the others:** (a) re-keys 2×10¹² URLs and every downstream join for a handful of changed rules. (b) violates INV-1.
**Evidence class:** E5, over 14_B3 D1
**Invariant:** INV-1, INV-3 (no release mixes policies without a complete alias view), INV-12 (the policy pointer only moves forward).
**Failure mode:** The new policy has a false-positive bug that maps many keys to one. *Detect:* a key fan-in spike per host during the migration dry run, which is mandatory. *Recover:* abort before the pointer moves. After the move, roll forward to p+2 with inverse edges.
**Implication for the spec:** E5 (migrations) and G5 consume this. K2 owns the dry-run fan-in report.
**Outline delta:** REFINES 14_B3 D1's failure-mode mitigation into a protocol.

### D11 — A discovery clock and two discovery lanes

**Decision:**
- **New clock.** `t_disc`: the time C1 durably accepted the first candidate for a `url_key`. It is stored per source class as min.
- **LD1 publication→discovered** runs from `t_pub` (trusted: news sitemaps, feeds and canaries) to `t_disc`. It is reported, not an SLO.
- **LD2 discovered→first fetch** runs from `t_disc` to `t_fetch` of the first observation, for admitted URLs. PROPOSED targets for high-trust fast-path classes: p50 ≤ 2 min, p99 ≤ 15 min. Other classes are reported only.
- **Composition.** B3's L0 is then LD1 + LD2 + L1i, each with its own population.

**Options considered:** (a) leave L0 opaque; (b) add the lanes.
**Why not the others:** with (a), a news-freshness regression cannot be localised to discovery, scheduling or indexing. This is the same diagnosability argument B3 makes for splitting L1 (14_B3 D3).
**Evidence class:** E5 over E2 (14_B3 D2, D3), E4 (F6 news sitemaps)
**Invariant:** INV-7 (every freshness statement names its clock).
**Failure mode:** A feed poller stalls. LD1 holds, LD2 rises for the `feed` class, and the alarm fires on the poller.
**Implication for the spec:** K2 adds two lane metrics, and B3's D2 clock registry gains `t_disc`.
**Outline delta:** EXTENDS 14_B3 D2 and D3.

---

## 7. Deep dives (mechanism → invariant → decision)

**7.1 Why the seen-test is a stream join, not a lookup.**
- *Mechanism:* each parsed page emits ~49 links (F13), and most are site navigation that repeats on every page of the host. Within a batch, sorting by `url_key` per vbucket turns 3.5×10⁶ random probes/s into sequential merges. The LRU removes repeats across batches. The filters remove most remaining "known" probes *only as a certainty about novelty*.
- *Invariant:* INV-C1-a.
- *Decision:* D3. The shape is Mercator's buffered merge (F9) and IRLbot's DRUM (F10), with an index instead of a full rescan, because NVMe random reads are cheap (3.2M IOPS per node) while messages are not (F12).

**7.2 Why the budget is per registrable domain but politeness is per host.**
- *Mechanism:* spam and traps scale by minting hosts under one paid domain. IRLbot saw 641M hosts and budgets by PLD (F10). Politeness protects a *server* (host or IP; F9, F11).
- The PSL private section treats each tenant of a hosting platform as its own registrable domain. Without it, one platform's millions of hosts would share one budget (F5).
- *Decision:* D4 and D6 partition and budget by registrable domain. C3 enforces rate per host and per IP inside it.

**7.3 Why normalisation stops at "safe".**
- *Mechanism:* a false negative (two keys, one resource) costs one wasted fetch and is later repaired by an alias edge. A false positive (one key, two resources) silently merges histories, attributions and removal state (INV-4, INV-5), and cannot be undone without knowing which observation belonged to which resource.
- RFC 3986 makes exactly this asymmetry the rule (F3).
- *Decision:* D1 and D2.

**7.4 How news gets in within minutes.** News sitemaps cover the last two days with ≤ 1,000 entries (F6), so polling them every few minutes with conditional GET is cheap. Feeds with `rel=hub` give push via WebSub, with ≤ 10-day leases (F7). Hubs (section fronts) are polled on a cadence driven by `hub_yield`. Candidates that are definitely new take the fast path (§5). The end-to-end budget is LD1 + LD2 + L1i: if LD2 p50 ≤ 2 min and L1i p50 ≤ 5 min, a fed article is retrievable in ~7 min p50 after we see the feed.

---

## 8. Trade-offs and alternatives (by mechanism)

| Concern | Alternative | Mechanism | Where it wins | Why not our default |
|---|---|---|---|---|
| Frontier shape | Mercator front/back queues (F9) | k priority FIFOs → per-host FIFOs + a next-contact heap | single node, ≤ 10⁸–10⁹ URLs | memory bounded by URLs; we keep its split as C2 (priority) / C3 (readiness) |
| | BUbiNG workbench + virtualizer (F11) | heap of IP entries → host visit states → FIFOs; disk-spill per host | breadth-first, very high fetch rates per agent | breadth-first bias; we need C2-priority order inside hosts |
| | URL Frontier API service (F12) | host-keyed queues, in-transit timeouts, batched `PutDiscovered` | a pluggable frontier service shared by crawlers | no exact seen-test at 10¹², no trap budgets; we adopt its checkout semantics (CT-C1-03) |
| Seen-test | IRLbot DRUM (F10) | bucketed disk batches; one sequential pass per merge | 10¹³ keys, minimal RAM | merge-period latency; our 10¹³ path |
| | LSM key-value store with per-run filters | memtable + sorted runs + filters; point and multi-get | generic, off-the-shelf (an X3 choice) | it *is* our default shape; the product is chosen in X3 (Q-7) |
| | Bloom-only sieve | probabilistic membership | tiny RAM | loses URLs silently (F11) |
| Identity | aggressive normalisation (StormCrawler, SURT; F12) | sort parameters, strip hashes | archival replay lookup, small crawls | false positives (F3) |
| Traps | IRLbot STAR/BEAST (F10) | PLD in-degree budgets; exponential re-check queues | spam farms, infinite spaces | adopted, plus pattern-level yield |
| | robots/facet hygiene by sites (F8) | site-side disallow and 404s | cooperative sites | we cannot depend on site cooperation |
| Push | IndexNow network (F7) | shared submissions among participating engines | breadth of submissions | participation is conditional; we run our own endpoint |
| | WebSub (F7) | leased hub subscriptions with HMAC | feeds with hubs | covers only hub-enabled feeds; hints only |
| **Exa (labelled)** | UNKNOWN | no frontier, normaliser, trap or push internals disclosed (F2; CL-128). DISCLOSED: 2T tracked and 100B served (F1); a feature store of domain and URL scores (01_A7 F20); demand-driven index growth (04_A4 F14) | — | comparison only (Q-5) |

---

## 9. Invariants upheld

| INV | How C1 upholds it |
|---|---|
| INV-1 | Discovery never writes observations. Crawl history keeps the `url_key` it was fetched under, and migrations add alias edges (D1, D10) |
| INV-2 | The normaliser is a versioned transformation (CT-C1-05). Identical (raw URL, `p`) gives an identical key |
| INV-4 | The deny set is mirrored into `suppressed` and `do_not_fetch`. Discovery and demand never re-admit a suppressed URL (D7, D9) |
| INV-5 | `source_class`, `source_ref` and `t_disc` per URL answer "why is X tracked?". Alias edges carry their evidence |
| INV-6 | Discovery fetches and polls are charged to the `discovery` crawl class and to domain budgets (D6, D9) |
| INV-7 | New clock `t_disc`; lanes LD1 and LD2. Hints (`lastmod`, `news_pub`) are untrusted and never stamped as `t_fetch` |
| INV-12 | Registry batches commit under the vbucket owner's lease epoch with an `op_id`. The policy pointer only moves forward |
| INV-13 | Outcome fields apply in generation order. State transitions are monotone per key |
| INV-16 | Discovery merges are min/max/OR/union, so at-least-once delivery yields exactly-once effects |
| **INV-C1-a (proposed)** | No silent URL loss: a valid candidate is recorded or counted under a named rejection reason. Probabilistic structures never cause exclusion |
| **INV-C1-b (proposed)** | URL identity is policy-versioned, network-free and idempotent. Evidence-based equivalences are reversible alias edges and never re-key |

---

## 10. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| C1-F1 Calendar trap | a site generates `/cal/2026/11/30`, `/cal/2026/12/01`, … without end | pattern growth > G with yield < Y; deferred backlog for the domain | quarantine the pattern into backoff tiers; the budget stays at `B_d` | INV-C1-a, INV-6 |
| C1-F2 Filter saturation | tracked URLs reach 3× the filter sizing | observed FPR > 3% per run | rebuild the run filters; exact checks absorb the extra load | INV-C1-a |
| C1-F3 Bad learned rule | a rule strips `?id=` on one host | digest disagreement in sampled class verifications | revoke the rule; keys become independent | INV-1, INV-C1-b |
| C1-F4 Normaliser regression | p+1 lowercases paths | dry-run key fan-in spike | abort before the pointer moves | INV-12, INV-C1-b |
| C1-F5 vbucket owner loss (C-F8) | an owner node dies | lease expiry; front-size drop | a new owner (higher epoch) rebuilds hot set and workbench from a 29 GB registry slice and replays the discovery log since the last committed `op_id` | INV-1, INV-12, INV-16 |
| C1-F6 Push flood | 10⁷ submissions/hour from one verified host | submissions ÷ yield | per-host 429; budget cut; deferral | INV-6 |
| C1-F7 Capability-URL leak | a share link reaches the index via demand | owner complaint; `capability_risk` re-score | suppression + `do_not_fetch` for the alias class | INV-4 |
| C1-F8 Link storm | a sitemap index announces 10⁹ URLs on a new domain | intake backlog per source; scope rejects | scope rules reject off-host entries; `B_d` caps admissions; the log is durable, so nothing is lost while it drains | INV-C1-a |
| C1-F9 PSL update splits a platform | a hosting platform adds itself to the PSL | registrable-domain count change in the PSL diff | scoped migration (D10): new `domain_key`s, budgets split | INV-C1-b |
| C1-F10 Late outcome reorder | the outcome of `g = 42` arrives before `g = 41` | `applied_g` check | 41 is stored in history, but the registry mirror keeps 42 | INV-13 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0 (reference build, ~10⁷ tracked; Q-15 decides the corpus):**
  - one process; an embedded ordered key-value store serves as registry and key index together;
  - the same normaliser library and policy `p₀` with test vectors;
  - link, sitemap and seed-list sources;
  - per-host queues in RAM; B₀-only budgets;
  - no push, no demand discovery, no bootstrap import.
  - The contracts (CT-C1-01…05) are the same as at the design point. **This is what keeps v0 a slice of the real system.**
- **S1 (10⁹–10¹⁰ tracked):** vbuckets across a few nodes; the cold registry is split from the key index; pattern tables and yield feedback; feeds and hubs; alias edges from redirects and canonicals.
- **Design point (2×10¹² tracked):** 4,096 vbuckets; 18 KV nodes (N10); push intake (C1 extension); WebSub; the D7 gate; bootstrap priors; expiry (D9); LD1 and LD2.
- **10× (10¹³ tracked):** the key index would be 240 TB per copy (N18). Keep recently seen keys (the active ~10¹² subset) in the NVMe index. Move older keys to sorted runs on object storage, checked by DRUM-style hourly merges (F10, N17). Expiry thresholds tighten.
- **What deliberately does not change:** the identity rules, the contracts, the defer-not-drop semantics and the CRDT-style merges.

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-032, 2026-10-19; S-033): the index tracks 2T URLs and serves 100B pages; ExaSearchBot discovers and refreshes them.
> - **DISCLOSED** (Skeleton talk, 2026-11-05; 01_A7 F20): a feature store holds domain and URL scores.
> - **DISCLOSED** (04_A4 F14, 2026-10): the index "grows around what our customers search for", using aggregate demand only.
> - **UNKNOWN** (CL-128): frontier storage, normalisation policy, trap handling, push intake.

---

## Open questions

1. **ZDR and live-fetch write-back (conflict, q-candidate).** 14_B3 D7 admits live-fetch observations to the shared head without a ZDR condition. B1's ZDR profile retains no response content beyond the request's lifetime. *Hedge:* C1 never takes discovery hints from ZDR traffic. X2 must rule on write-back.
2. **Demand-derived URLs (q-candidate).** Should tenant-requested URLs feed the shared crawl at all, and with what k? *Hedge:* D7's gate (k = 3, non-ZDR, public, no capability risk) with the flag off by default until K3 reviews it.
3. **Owner push intake as a public surface.** Should we offer an IndexNow-shaped endpoint (a new API → B1 scope register, extension tier C1), or try to join the IndexNow network, where participation is conditional (F7)? *Hedge:* specify CT-C1-07 as C1-tier and off by default.
4. **Tracked-URL growth rate.** N6 derives ≈10¹⁰/day from two dated totals. A counting change at Exa would invalidate it. *Hedge:* design for 10¹⁰/day inserts with ×3 headroom. K2 measures our own rate.
5. **Links that appear only after rendering.** Their share is unknown (F2). C5 must report the delta between rendered and raw link sets per host class.
6. **Link-graph ownership.** The registry keeps per-URL sketches only. The full edge list (≈3×10¹¹ edges/day) is a derived column. Whether D3 or E1 owns the host-level graph build is for X2.
7. **Bootstrap dataset terms.** Use of open-crawl URL indexes and host ranks is for C3/K3. It relates to Q-15.
8. **Thresholds** (B₀, β, G, Y, N = 20 agreeing pairs, k, τ, expiry days) are PROPOSED and need tuning on v0/S1 data. K1/K2 own the measurement.
9. **IP-level politeness across vbuckets.** Shared-hosting IPs span many registrable domains. C3/C4 must define a cross-partition IP budget. C1 only groups by host.

## Spec requirements emitted

1. **REQ-C1-01 (MUST)** The `url_key` is a 128-bit truncation of a collision-resistant hash of `norm_url_p`. `p` is stored per row and not mixed into the hash. *Acceptance:* the key derivation test vectors pass, and a policy bump re-keys only the URLs whose normal form changed.
2. **REQ-C1-02 (MUST)** The normaliser is one versioned library (CT-C1-05) and is idempotent (`norm(norm(u)) = norm(u)`), deterministic and network-free. Every URL comparer pins the same `p`. *Acceptance:* a property test over ≥ 10⁶ fuzzed URLs; the gateway, C6, C4, D1 and I3 report the same `p` per release.
3. **REQ-C1-03 (MUST)** Policy p₀ contains only the D2 rewrites. Parameter order, `www`, the trailing slash, path case and scheme are never folded into the key. *Acceptance:* a negative test vector suite (pairs that must stay distinct).
4. **REQ-C1-04 (MUST)** Redirects, `rel=canonical`, sitemap declarations and learned rules create alias edges (CT-C1-04) with their evidence. Edges are revocable, except `policy_migration` edges, which are permanent. *Acceptance:* the rule-revocation drill (C1-F3) restores independent keys without touching history.
5. **REQ-C1-05 (MUST)** The seen-test is exact. A probabilistic positive never excludes a URL. Every rejected candidate is counted under a named reason. *Acceptance:* injecting a 3× filter overload loses 0 URLs (C1-F2); the rejection-reason counters reconcile with intake counts.
6. **REQ-C1-06 (MUST)** Discovery lookups and inserts are batched per vbucket, with no per-link RPC. *Acceptance:* at the N2 peak rate in a load test, the message rate to the owners is ≤ 1% of the link rate.
7. **REQ-C1-07 (MUST)** Registry merges of discovery statistics are idempotent (min/max/OR/union). Outcome fields apply in generation order. *Acceptance:* duplicate and reorder injection on the discovery log and on CT-B3-10 leaves the registry unchanged (INV-13, INV-16).
8. **REQ-C1-08 (MUST)** The frontier has three tiers (registry, hot due set, workbench). Hot set and workbench are rebuildable from the registry plus C2's schedule. *Acceptance:* the owner-loss drill (C1-F5) rebuilds one vbucket with no lost or duplicated admitted URL.
9. **REQ-C1-09 (MUST)** Partitioning uses the registrable domain under a pinned PSL snapshot. A PSL change is a scoped migration. *Acceptance:* the PSL-split drill (C1-F9).
10. **REQ-C1-10 (MUST)** Every registrable domain has a new-URL admission budget scaled by independent-domain reputation and observed yield. Over-budget and quarantined candidates are deferred, never deleted. *Acceptance:* the calendar-trap drill (C1-F1) caps admissions at `B_d` while a high-yield domain's budget rises within one day.
11. **REQ-C1-11 (MUST)** Every candidate carries `source_class` and `source_ref`, and the registry answers "why is URL X tracked / not fetched?". *Acceptance:* a K2 debug query returns the first discovery source, budget state and last outcome for sampled URLs.
12. **REQ-C1-12 (MUST)** Push and sitemap data are hints, and content is only ever from our own fetch. Sitemap scope and cross-host rules are enforced. Owner push requires key-file verification. *Acceptance:* off-scope sitemap entries are rejected (counted), and an unverified push gets 403/202, never admission.
13. **REQ-C1-13 (MUST)** Tenant-requested URLs enter the shared frontier only through the D7 gate. ZDR traffic never contributes. Suppressed URLs are never re-admitted by any source. *Acceptance:* a ZDR request produces no candidate; a suppressed URL re-discovered by a link stays `suppressed`.
14. **REQ-C1-14 (SHOULD)** Links are extracted from every non-byte-identical fetch, independent of the re-embed gate, including the rendered DOM when C5 renders. *Acceptance:* a hub page whose links changed but whose main-text Simhash did not still yields its new links.
15. **REQ-C1-15 (SHOULD)** K2 exports: links per parsed page, the LRU discard rate, exact lookups/s, filter FPR per run, front size, per-vbucket skew, deferred backlog per domain, and new tracked URLs/day. *Acceptance:* the metric catalogue lint finds each, with its population.
16. **REQ-C1-16 (SHOULD)** Clock `t_disc` and lanes LD1 and LD2 exist. LD2 for high-trust fast-path classes targets p50 ≤ 2 min and p99 ≤ 15 min (PROPOSED). *Acceptance:* canary feed items measured end to end, and L0 decomposed into LD1 + LD2 + L1i.
17. **REQ-C1-17 (SHOULD)** Never-fetched, low-trust URLs not re-discovered for 180 days expire to tombstones. Fetched URLs never expire from identity. *Acceptance:* the tracked-population projection stays within the ×3 headroom of the design point over a simulated year.
18. **REQ-C1-18 (SHOULD)** A normalisation-policy migration runs as scan → alias edges → dry-run fan-in report → dual-read → forward pointer move, and never rewrites crawl history. *Acceptance:* the C1-F4 drill aborts before the pointer moves.
19. **REQ-C1-19 (MAY)** Bootstrap from open-crawl URL indexes and host ranks as `bootstrap` candidates and priors only. *Acceptance:* no bootstrap row ever carries a `t_fetch`.
20. **REQ-C1-20 (MAY)** WebSub subscriptions for hub-enabled feeds renew before lease expiry, with a per-subscription secret. *Acceptance:* an expiring-lease test renews with no gap, and an unsigned distribution is ignored.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- s1 · RFC 3986 URI Generic Syntax (§6 normalisation) · standard · URLs · E4 · 2005-01 · 2026-11-29T23:06:46Z · https://www.rfc-editor.org/rfc/rfc3986.txt · read
- s2 · WHATWG URL Living Standard · standard · URLs · E4 · last updated 2026-11-19 · 2026-11-29T23:06:46Z · https://url.spec.whatwg.org/ · read
- s3 · Public Suffix List, "Learn" · reference · DNS · E4 · undated · 2026-11-29T23:06:46Z · https://publicsuffix.org/learn/ · read
- s4 · Sitemaps XML protocol · protocol · crawling · E4 · undated (0.9) · 2026-11-29T23:06:46Z · https://www.sitemaps.org/protocol.html · read
- s5 · Google: Build and submit a sitemap · comparable-product docs · crawling · E4 · last updated 2026-11-27 · 2026-11-29T23:06:46Z · https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap · read
- s6 · Google: News sitemaps · comparable-product docs · crawling · E4 · last updated 2025-12-10 · 2026-11-29T23:06:46Z · https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap · read
- s7 · Google: Consolidate duplicate URLs (rel=canonical) · comparable-product docs · crawling · E4 · last updated 2026-07-10 · 2026-11-29T23:06:46Z · https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls · read
- s8 · Google: Large site owner's guide to managing crawl budget · comparable-product docs · crawling · E4 · last updated 2026-07-22 · 2026-11-29T23:06:46Z · https://developers.google.com/search/docs/crawling-indexing/large-site-managing-crawl-budget · read
- s9 · Google: Managing crawling of faceted navigation URLs · comparable-product docs · crawling · E4 · last updated 2025-12-18 · 2026-11-29T23:06:46Z · https://developers.google.com/search/docs/crawling-indexing/crawling-managing-faceted-navigation · read
- s10 · IndexNow documentation · protocol · crawling · E4 · undated · 2026-11-29T23:06:46Z · https://www.indexnow.org/documentation · read
- s11 · W3C WebSub Recommendation · standard · feeds · E4 · 2026-06-02 (this version) · 2026-11-29T23:06:46Z · https://www.w3.org/TR/websub/ · read
- s12 · RFC 4287 Atom Syndication Format · standard · feeds · E4 · 2005-12 · 2026-11-29T23:13:45Z · https://www.rfc-editor.org/rfc/rfc4287.txt · read (ids/updated only)
- s13 · Najork & Heydon, "High-Performance Web Crawling" (Mercator), SRC RR-173 · technical report · crawling · E4 · 2001-09-26 · 2026-11-29T23:08:26Z · https://www.cs.cornell.edu/courses/cs685/2002fa/mercator.pdf · read
- s14 · Lee, Leonard, Wang, Loguinov, "IRLbot: Scaling to 6 Billion Pages and Beyond", ACM TWEB 3(3) · paper · crawling · E4 · 2009 · 2026-11-29T23:07:06Z · http://irl.cs.tamu.edu/people/hsin-tsang/papers/tweb2009.pdf · read
- s15 · Boldi, Marino, Santini, Vigna, "BUbiNG: Massive Crawling for the Masses" · paper (arXiv) · crawling · E4 · 2016-01-26 · 2026-11-29T23:07:06Z · https://arxiv.org/pdf/1601.06919 · read
- s16 · crawler-commons URL Frontier API README + proto @ c3878096 · OSS · crawling · E4 · commit 2026-11-13 · 2026-11-29T23:06:46Z / 23:11:45Z · https://github.com/crawler-commons/url-frontier · read
- s17 · Apache StormCrawler BasicURLNormalizer @ 6f64162d · OSS · crawling · E4 · commit 2026-11-23 · 2026-11-29T23:12:01Z · https://github.com/apache/stormcrawler/blob/6f64162d5e92a041cba2199fcfea781f9db3322f/core/src/main/java/org/apache/stormcrawler/filtering/basic/BasicURLNormalizer.java · read
- s18 · Internet Archive SURT README @ 45587ad8 · OSS · web archiving · E4 · commit 2026-11-18 · 2026-11-29T23:11:45Z · https://github.com/internetarchive/surt · read
- s19 · HTTP Archive Web Almanac 2025, SEO (Outgoing links) · measurement report · web · E4 · 2025 edition · 2026-11-29T23:13:45Z · https://almanac.httparchive.org/en/2025/seo · read
- s20 · Common Crawl host- and domain-level web graphs, Sep–Nov 2026 · dataset announcement · crawling · E4 · 2026-11-25 · 2026-11-29T23:10:52Z · https://commoncrawl.org/blog/host--and-domain-level-web-graphs-september-october-and-november-2026 · read
- s21 · Common Crawl `graphinfo.json` · dataset index · crawling · E4 · rolling · 2026-11-29T23:10:36Z · https://index.commoncrawl.org/graphinfo.json · read
- s22 · Common Crawl Opt-Out Ledger announcement · post · crawling/legal · E4 · undated · 2026-11-29T23:10:52Z · https://commoncrawl.org/blog/common-crawl-foundation-opt-out-registry · read
- s23 · Common Crawl web graphs page and get-started page · docs · crawling · E4 · rolling · 2026-11-29T23:07:06Z · https://commoncrawl.org/web-graphs ; https://commoncrawl.org/get-started · read
- s24 · W3C TAG, Good Practices for Capability URLs (FPWD) · guidance · security/web · E4 · 2014-02-18 · 2026-11-29T23:13:45Z · https://www.w3.org/TR/capability-urls/ · read
- s25 · Google Analytics: URL builders (UTM parameters) · vendor docs · web analytics · E4 · undated · 2026-11-29T23:13:45Z · https://support.google.com/analytics/answer/10917952 · read
- s26 · Exa blog, "How to find all pages on a website: 7 methods" · post · exa · E1 (generic explainer) · 2026-10-06 · 2026-11-29T23:07:06Z · https://exa.ai/blog/how-to-find-all-pages-on-a-website.md · read
- Re-reads (refresh retrieval stamps): S-026 crawler.exa.ai (2026-11-29T23:06:46Z); S-032 web-crawlers-explained (2026-11-29T23:06:46Z); S-033 Exa FAQ (2026-11-29T23:07:06Z); S-108 what-is-web-indexing (2026-11-29T23:07:06Z); S-201 Common Crawl November 2026 (2026-11-29T23:10:43Z); S-246 RFC 9309 (2026-11-29T23:06:46Z)
- INACCESSIBLE: Olston & Najork "Web Crawling" survey (`http://infolab.stanford.edu/~olston/publications/crawling_survey.pdf`: empty reply; HTTPS SSL_ERROR_SYSCALL; 2026-11-29T23:07:06Z, 23:08:26Z); Bar-Yossef et al. DUST (Technion 404; ACM DL 403; www2007.org expired TLS certificate; 2026-11-29T23:07:06Z–23:10:21Z); Dasgupta et al. KDD 2008 (cs.cmu.edu 404; 2026-11-29T23:10:21Z)

### Claims (load-bearing)
- c1 · Exa tracks 2T URLs (October 2026) and serves 100B pages (August 2026) · E1/E2 · acquisition · 2026-10 · VERIFIED · S-032, S-033 (re-read)
- c2 · Exa discloses no frontier, normalisation, trap-handling or push-intake internals (re-confirms CL-128) · E1 (absence) · acquisition · 2026-11-29 sweep · VERIFIED (unknown, not absent) · S-026, S-032, S-033, S-108, s26
- c3 · Exa states that agents need coverage of low-link documents (filings, trials, changelogs, court decisions) · E1 · acquisition/corpus · 2026-10-06 · VERIFIED · S-108
- c4 · URI normalisation must "minimize false negatives while strictly avoiding false positives"; protocol-based equivalence only when access results indicate it · E4 · identity · 2005 · VERIFIED · s1
- c5 · A sitemap holds ≤ 50,000 URLs and ≤ 50 MB; `<loc>` < 2,048 chars; host/path-scoped; cross-host only via robots.txt · E4 · discovery · — · VERIFIED · s4
- c6 · Google ignores sitemap `priority` and `changefreq` and uses `lastmod` only if consistently accurate · E4 · discovery · 2026-11-27 · VERIFIED · s5
- c7 · IndexNow accepts ≤ 10,000 URLs per POST with key-file ownership proof; sharing among engines is conditional on market presence · E4 · discovery · — · VERIFIED · s10
- c8 · Mercator's in-memory URL-seen needed ≈5 GB per 10⁹ URLs (8-byte fingerprints); a seek-bound disk version limited the crawl to 75 pages/s · E4 · frontier · 2001 · VERIFIED · s13
- c9 · IRLbot crawled 6.3B pages from 117M hosts, parsed 394B links and found 41B unique URLs; budgets by PLD in-degree; it defers rather than discards over-budget URLs · E4 · frontier/traps · 2009 · VERIFIED · s14
- c10 · BUbiNG discards > 90% of discovered URLs at an LRU fingerprint cache; Bloom-based sieves lose pages to false positives; memory bounded by hosts · E4 · frontier · 2016 · VERIFIED · s15
- c11 · The median web page has 43 same-site and 6 external outgoing links (desktop, 2025) · E4 · link volume · 2025 · VERIFIED · s19
- c12 · Common Crawl's November 2026 crawl: 2.20B pages, 41.2M hosts, 34.2M registered domains, 767.9M new URLs; host graph 250.6M nodes, 74.12% dangling · E4 · bootstrap · 2026-11 · VERIFIED · S-201, s20
- c13 · StormCrawler's basic normaliser sorts query parameters and can strip 32-hex values · E4 · identity · 2026-11-23 · VERIFIED · s17
- c14 · Search engines and crawlers can surface leaked capability URLs in results · E4 · privacy · 2014 · VERIFIED · s24

### Glossary
- **norm_url**: the URL normalised under policy `p`; the input to `url_key`. Replaces 14_B3 D1's `canonical_url` in that role.
- **policy `p`**: the versioned normalisation artefact (parser version, PSL digest, strip list, rules, test vectors).
- **alias edge**: a reversible, evidence-carrying equivalence between two `url_key`s (redirect, `rel=canonical`, sitemap, learned rule, policy migration).
- **URL registry**: the authoritative table of tracked URLs. Distinct from a Monitor's **seen-set** (11_B1), and the URL-seen structure is called the **URL-seen key index** to avoid the clash.
- **URL-seen key index**: the exact NVMe index `url_key → packed state`, rebuildable from the registry.
- **hot due set**: tracked URLs with `next_due` within the horizon (7 d).
- **workbench**: per-host in-memory ready queues plus a readiness heap (after BUbiNG).
- **vbucket**: a virtual partition of registrable domains; the unit of frontier and fetch-scheduling ownership.
- **registrable domain**: the PSL public suffix plus one label; the unit of discovery budgets.
- **discovery budget `B_d`**: the per-domain new-URL admission rate, scaled by reputation and yield.
- **deferral tier**: an exponential backoff queue for over-budget or quarantined candidates (after IRLbot BEAST).
- **pattern table**: per-host URL templates with growth and unique-content yield.
- **front size**: the number of hosts ready for dispatch; it determines throughput.
- **`t_disc`**: the discovery clock. **LD1 / LD2**: the publication→discovered and discovered→first-fetch lanes.
- **capability URL**: a URL whose secrecy is its access control.
- **source class**: link, link_rendered, sitemap, feed, websub, push_owner, bootstrap, partner, ke_claim, demand.

### Contracts
- CT-C1-01 `UrlCandidate` (event) · producers D1, C5, C1 pollers, push intake, bootstrap, partner ingest (F2), KE (F2/F3), demand aggregator → C1 · provenance, hints, public scope only; at-least-once, idempotent.
- CT-C1-02 URL registry + change feed (table) · C1 → C2, C3, C4, D2/D3, E5, K2 · field-level single writers (C2 owns schedule fields); outcomes in `g` order.
- CT-C1-03 Frontier dispatch `GetReady` + checkout TTL (RPC) · C1 → C4 (C3 readiness) · at-least-once dispatch; effects once via C4's `g`.
- CT-C1-04 Alias / equivalence edges (table) · C1 → D2/D3, G5, serving Contents lookup, E5, C2 · revocable except `policy_migration`.
- CT-C1-05 Normalisation policy artefact (library + vectors) · C1 → gateway (B1 D10 coalescing), C6, C4, D1, I3 · one implementation, `p` pinned per release.
- CT-C1-06 Host/domain discovery record (feature-store rows) · C1 → C2, C3, D3, K2 (D3 → C1 yield feedback).
- CT-C1-07 Owner push intake (external API, extension tier C1) · site owners → C1 · IndexNow-shaped; verified hints.
- **CT-018 refined:** adds `DemandGap` and `RequestedUrlAggregate` (non-ZDR, public, ≥ k tenants); C1 becomes a consumer.
- **14_B3 D2 clock registry:** add `t_disc`.

### Invariants
- CONFIRMED with mechanism: INV-1, INV-2, INV-4, INV-5, INV-6, INV-7, INV-12, INV-13, INV-16 (§9).
- PROPOSED **INV-C1-a** No silent URL loss: every syntactically valid candidate is either recorded in the registry or counted under a named rejection reason; probabilistic structures can only add exact work, never exclude.
- PROPOSED **INV-C1-b** Policy-versioned URL identity: `url_key` depends only on `norm_url_p`; normalisation is idempotent and network-free; evidence-based equivalences are reversible alias edges and never re-key.

### Conflicts
- cf1 · 14_B3 D7 (live-fetch write-back to the shared head when public and not noindex) vs 11_B1 ZDR ("no request or response content is retained … beyond the request's lifetime"): write-back of ZDR live fetches is unspecified. C1 takes no hints from ZDR traffic · open → X2.
- cf2 · 14_B3 D1 names the normalised URL `canonical_url`, which collides with D2/D3 canonical selection (`doc_key`) · proposed resolution: rename it `norm_url` · open → X2/glossary.
- cf3 · 13_B2 §4.1 sizes a Bloom pre-filter but no exact URL-seen store; KV sizing omits ≈48 TB/copy (18 vs 12 nodes) · proposed: add `url_index_bytes_per_url` = 24 · open → B2 worksheet owner.
- cf4 · 13_B2 attempts do not itemise hub, feed and sitemap polls (≈1.26×10⁸/day) · proposed: count them inside `discovery_fetch_per_day` (5%) · open → C2/B2.

### Open questions
- oq1 · ZDR and write-back (cf1) · X2, K3 · q-candidate.
- oq2 · Demand-derived URL admission policy and k · operator / K3 · q-candidate.
- oq3 · Owner push endpoint as a public surface; IndexNow participation · B1 scope / operator.
- oq4 · The tracked-growth rate (10¹⁰/day) depends on Exa's counting method · K2 to measure our own.
- oq5 · The share of links visible only after rendering · C5.
- oq6 · Link-graph (edge list) ownership, D3 vs E1 · X2.
- oq7 · Terms for bootstrap datasets · C3/K3 (relates to Q-15).
- oq8 · Cross-vbucket IP-level budgets for shared hosting · C3/C4.

### Risks
- rk1 · PROPOSED thresholds (B₀, G, Y, k) mis-tuned: either traps leak or legitimate large sites starve · mitigated by deferral (no loss) and the backlog alarms (REQ-C1-15) · C1/K2.
- rk2 · Key-index growth outpaces NVMe at > 5×10¹² tracked · mitigated by expiry (D9) and the batched-merge path (§11) · C1/B2.
- rk3 · A capability URL is admitted through the demand gate · mitigated by k, the entropy heuristic, a default-off flag and suppression · C1/K3.
- rk4 · Normaliser drift across components (gateway vs crawler) breaks Contents coalescing and cache hits · mitigated by one library and `p` pinned per release (REQ-C1-02) · C1/J1/C6.

### Design inputs (dispositions)
- DI-038 identity separation · **accepted and specified** (D1, D2; `norm_url`; alias edges).
- DI-043 two-level frontier · **accepted, extended to three tiers** (D4) with exact seen-test semantics (D3) and the budget formula (D6).
- DI-044 frontier bytes · **accepted as re-based by B2**; adds the 48 TB key index (N10).
- DI-035 partition keys · **accepted**: registrable domain → vbucket, salted by host for mega-domains (D4).
- DI-066 crawl drill bank · **extended** with C1-F1…F10.
- DI-185 (B2 D2 discovery budget) · **refined** with a default split by sub-class (D9).
