# Y3 — Acquisition stream synthesis (L2): the state of the art in web crawling, and our position

**Stream:** C (Acquisition)
**Ledger row:** Y3 (synthesises all six stream-C rows: C1, C2, C3, C4, C5, C6)
**Written:** 2026-11-30 (first version `date -u` 2026-11-30T01:28:48Z, without a C3 note). **Revised in place:** 2026-11-30T02:49:19Z (`date -u`), to integrate 17_C3 and its fold (CT-332…339, INV-165…168, CF-179…187, OQ-348…355, RK-217…221, CL-689…699). Inputs were read from the folded notes and registers at that time.
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief)
**Mode:** living. Every row of stream C now has a folded note. The ledger row status for C3 is the coordinator's to set, and the C3 spot-check had not yet run at revision (`_meta/SPOTCHECKS.md`). The synthesis freezes when stream C closes (`docs/synthesis/README.md`).
**Confidence overall:** high for the mechanisms (each note rests on standards, papers and open-source code that agree; 17_C3 adds RFC 9309, two IETF WG drafts, Exa's live key directories and two OSS implementations); medium for the numbers (B2's design point plus new E4 anchors and E5 arithmetic; C5's render figures come from a local sample of 106 pages; **C3's AIMD constants, class ceilings and group limits are PROPOSED**, OQ-351); low for the legal posture of AI-usage preferences (drafts plus one CDN's policy text; the EU directive was INACCESSIBLE, 17_C3 F8). Exa's acquisition internals remain **unknown** almost everywhere (§3).

> **No new facts.** This file restates the stream's notes, the registers and HLD v1 (`Y2`). Every statement cites a note finding or decision (`15_C1 D3`, `18_C4 F9`), a worksheet id (`` `attempts_per_s` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `IP-`). The notes were folded at W2 close (C3 in the W2b continuation), so the **final register ids** are used. The table below maps each note's provisional ids to the final ones. Mechanism labels follow meta-plan §5.1: DOCUMENTED (E2), DISCLOSED (E1, dated), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-29 (Q-20), plus 17_C3's re-fetch of Exa's crawler pages and key directories on 2026-11-30. No ADRs exist yet (`docs/adr/` holds only the template), so decisions are cited by their note and D-number. Where this synthesis composes two notes' numbers to expose a contradiction, the arithmetic is labelled **Y3 arithmetic** and uses only cited values.

**Provisional → final ids (from the fold):**

| Note | Invariants | Contracts |
|---|---|---|
| 15_C1 | INV-C1-a → **INV-26**, INV-C1-b → **INV-27** | CT-C1-01…07 → **CT-077…083** |
| 16_C2 | INV-C2-a/b/c → **INV-28/29/30** | CT-C2-01…06 → **CT-084…089** |
| 17_C3 | INV-C3-a/b/c/d → **INV-165/166/167/168** | CT-C3-01…08 → **CT-332…339**; CF-C3-1…9 → **CF-179…187**; oq-c3-1…8 → **OQ-348…355**; rk-c3-1…5 → **RK-217…221**; cl-c3-1…11 → **CL-689…699** |
| 18_C4 | INV-C4-a/b/c → **INV-31/32/33** | CT-C4-01…07 → **CT-090…096** |
| 19_C5 | INV-C5-a/b/c/d → **INV-34/35/36/37** | CT-C5-01…07 → **CT-097…103** |
| 20_C6 | INV-C6-a/b/c → **INV-38/39/40** | CT-C6-01…05 → **CT-104…108** |
| B3 (consumed) | — | CT-B3-07 → CT-071 (deny set); CT-B3-09 → CT-073 (change feed); CT-B3-10 → CT-074 (`ObservationCommitted`); CT-B1-03 → CT-029 (`/contents`) |

---

## 1. Scope & inputs

### 1.1 Rows and notes

| Row | Note | Content used | Findings / decisions | REQs |
|---|---|---|---|---|
| C1 discovery & frontier | `docs/research/15_C1_discovery-and-frontier.md` | Verdict; §0–§11; F1–F17; D1–D11; lens; deltas | 17 F + 11 D | REQ-C1-01…20 |
| C2 scheduling & refresh | `docs/design/16_C2_scheduling-and-refresh.md` | Verdict; §0–§11; F1–F12; D1–D11; lens; deltas | 12 F + 11 D | REQ-C2-01…20 |
| C3 politeness & identity | `docs/research/17_C3_politeness-and-identity.md` | Verdict; §0–§12 (incl. §12 reconciliation); F1–F14; D1–D12; lens; deltas | 14 F + 12 D | REQ-C3-01…24 |
| C4 fetch fleet | `docs/design/18_C4_fetch-fleet.md` | Verdict; §0–§11; F1–F16; D1–D13; lens; deltas | 16 F + 13 D | REQ-C4-01…22 |
| C5 rendering | `docs/design/19_C5_rendering.md` | Verdict; §0–§11; F1–F14; D1–D14; lens; deltas | 14 F + 14 D | REQ-C5-01…24 |
| C6 on-demand fetch | `docs/design/20_C6_on-demand-fetch.md` | Verdict; §0–§11; F1–F12; D1–D11; lens; deltas | 12 F + 11 D | REQ-C6-01…24 |

**Frame:** HLD v1 (`Y2` §4 system shape and hops W1–W3, O1–O2; §6.2 the acquisition row; §7 lanes and clocks; §10 G1 items B12 and B14), frozen at G1 (Q-38).
**Register ids read:** INV-1…40, INV-165…168; CT-017, CT-018, CT-029, CT-071, CT-073, CT-074, CT-077…108, CT-332…339; CF-013, CF-050…069, CF-179…187; OQ-072…101, OQ-348…355; RK-045…066, RK-217…221; CL-002, CL-020, CL-036, CL-041, CL-055, CL-060, CL-063, CL-066…073, CL-082, CL-128, CL-315…362, CL-689…699; DI-045…048 (the A6 design inputs C3 dispositioned).
**Ledger rulings the stream depends on:** HD-11 (separate background and user-fetch identities with shared admission accounting), HD-2 (pointer queues, one engine for streams and backfills), HD-9 (off-the-shelf models only; Q-38 adds "scalar fitting = tuning"), Q-5/Q-21 (shape follows Exa, internals first-principles), Q-23 (Exa-scale design point), Q-33 (tenant-private corpora at C3), Q-15 (the v0 corpus, deferred to G2), Q-38 (HLD v1 frozen; lanes L0–L7 plus removal lanes; B12 Exa-exact robots; B14 internal removal clocks).

### 1.2 How C3 arrived late, and what that changes

Row C3 ("politeness, policy & crawler identity: robots semantics, crawl-delay, per-host/IP concurrency, adaptive backoff, separate identities (HD-11), request signing, opt-out, AI-crawler norms, ToS/legal posture") was written after the other five notes. 16_C2 (OQ 5), 18_C4 (OQ 3), 19_C5 (OQ 5) and 20_C6 (OQ 6) each assumed its interface. The first version of this synthesis collected those assumptions (OQ-082; provisional item Y3-X6).

17_C3 now supplies the real contracts: `HostPolicy` (CT-332), `RobotsVerdict` (CT-333), group-budget leases (CT-334), host readiness (CT-335), policy artefacts (CT-336), `UsagePreference` (CT-337), identity policy (CT-338) and robots sitemap hints (CT-339). Its §12 maps every assumed field onto them and records eight conflict deltas Δ1–Δ8 against C2, C4, C5 and C6 (CF-179…186), plus one against the RFC (CF-187). In the registers, OQ-082 and OQ-079 are "answered; X2 to close".

This revision:
- rewrites §2.5 (state of the art) from 17_C3's findings;
- replaces the assumed interface in §4.6 with C3's actual contracts and records each delta (§4.6, §9.3);
- adds C3's decisions, contracts, invariants, numbers, drills, questions, risks and REQs throughout;
- flags five places where C3's contracts still disagree with downstream notes or with HLD v1 beyond what C3 recorded (§9.3 Y3-X10…X14).

Downstream notes are not edited. Their texts still state the assumed shapes, and X2 ratifies the deltas.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem in one paragraph

A web crawler must find URLs, decide which to fetch and when, fetch them without harming the origin or being turned against its own network, sometimes run their JavaScript, and, for an AI search API, also fetch on demand under a user's deadline. The binding facts are arithmetic. Tracked URLs vastly outnumber fetchable ones. Links outnumber pages by about fifty to one. A daily refresh of a large served set costs more than ten times any realistic budget (16_C2 §1: 1.45M attempts/s against 1.1×10⁵). Every layer is therefore a **selection problem under a budget**, and the classic failures are the ways a selection mechanism silently loses or wastes work.

### 2.2 URL identity and discovery

| Mechanism | What the literature and standards say | Source |
|---|---|---|
| Normalisation | RFC 3986 orders comparison as a ladder (string → syntax → scheme → protocol). Methods "minimize false negatives while strictly avoiding false positives". Protocol-based equivalence is "only appropriate when equivalence is clearly indicated by … the result of accessing the resources". | 15_C1 F3; CL-318 |
| Parsing | The WHATWG URL Standard is the parser of the deployed web. Parse-then-serialise is idempotent. Hosts map through UTS #46. | 15_C1 F4 |
| Registrable domain | The Public Suffix List marks where the user-controlled part begins. A static copy goes wrong. Pay-level-domain graphs are built from it. | 15_C1 F5 |
| Aggressive normalisers | Open-source normalisers sort query parameters and strip session-like hex (StormCrawler, SURT). That is fine for archival lookup but merges distinct pages. | 15_C1 F12; CL-327 |
| Canonical signals | A comparable engine ranks redirects and `rel=canonical` as strong signals and sitemap inclusion as weak. All of them are hints that get consolidated. | 15_C1 F8 |
| Campaign parameters | `utm_*` and `gclid` identify the referrer, not the content. | 15_C1 F16 |
| Sitemaps | ≤ 50,000 URLs and ≤ 50 MB per file, `<loc>` < 2,048 chars, host- and path-scoped, cross-host only via robots.txt. Google ignores `priority` and `changefreq` and uses `lastmod` only if it is consistently accurate. News sitemaps cover two days with ≤ 1,000 entries. | 15_C1 F6; CL-319, CL-320 |
| Push | IndexNow: ≤ 10,000 URLs per POST, ownership proved by a key file; sharing among engines depends on market presence. WebSub: leased subscriptions (10-day default), HMAC-signed distribution. | 15_C1 F7; CL-321 |
| Link volume | The median page has 43 same-site and 6 external links (desktop, 2025); p90 is 174 same-site. | 15_C1 F13; CL-325 |
| Bootstrap datasets | An open crawl publishes per-crawl URL captures (Nov 2026: 2.20B pages, 767.9M new URLs) and host-level ranks (250.6M hosts, 74% dangling). | 15_C1 F14; CL-326 |
| Capability URLs | Share links leak via Referer, third-party scripts and synced histories, and crawlers are one way they reach search results. | 15_C1 F15; CL-328 |

### 2.3 The frontier and the seen-test

- **Mercator (2001)** split the frontier into front-end priority FIFOs and back-end per-host FIFOs, with a heap keyed by "when the web server may be contacted again". An in-memory seen-set cost ≈ 5 GB per 10⁹ URLs. A seek-bound disk seen-set capped the crawl at 75 pages/s. About 80% of links were relative (15_C1 F9; CL-322).
- **IRLbot (2009)** crawled 6.3B pages from 117M hosts, parsed 394B links and found 41B unique URLs. It introduced three mechanisms (15_C1 F10; CL-323):
  - **DRUM**: batched check-and-update over disk buckets in one sequential pass, near-optimal into the trillions;
  - **STAR**: per-pay-level-domain budgets in proportion to in-links from *other* PLDs ("resources spammers must pay for");
  - **BEAST**: over-budget URLs are deferred with exponentially increasing re-check intervals, never discarded.
  It also showed why BFS fails (a fast-branching site dominates after 3–4 levels) and why fixed caps fail (legitimate sites with 10⁸ pages and 10⁷ hosts).
- **BUbiNG (2016)** discards > 90% of discovered URLs at an LRU fingerprint cache. It warns that a Bloom sieve "loses pages" to false positives when volume exceeds sizing. Its workbench (IP → host → URL FIFOs) bounds memory by **hosts, not URLs**. "The front size determines the overall throughput" (15_C1 F11; CL-324).
- **The URL Frontier API** keys queues by host, keeps handed-out URLs "in transit" until updated or timed out, and says the per-message cost limits ingestion, so discovery must be batched (15_C1 F12).

### 2.4 Scheduling and refresh

| Result | Mechanism | Source |
|---|---|---|
| Freshness optimum (Azar et al., 2018) | Value-weighted freshness has a closed-form optimum ρᵢ = √(µᵢΔᵢ/λ) − Δᵢ, which is **zero iff µᵢ/Δᵢ ≤ λ**. Deterministic schedules beat random ones. An EDF carousel reaches 99% of the optimum. | 16_C2 F2; CL-329 |
| Crawl value function (Google write-up, 2018) | V(τ) rises with time since the last crawl. Crawl when V reaches λᵢ + λ₀: a per-host multiplier estimated locally plus a global one. | 16_C2 F3; CL-330 |
| Noisy change signals (Busa-Fekete et al., 2025) | Optimal policies are thresholds on an *effective* age that signals advance by a learned β. Sitemap signals measured at precision < 0.2 and recall < 0.5. Signals saved 10–20% of refresh bandwidth on ≈ 10⁹ URLs. | 16_C2 F4; CL-331 |
| Starvation (Kolobov et al., 2019) | The binary objective starves many sources (ρ* = 0), which is "unacceptable in practice". A harmonic penalty never starves. Uniform and change-proportional policies "did poorly". | 16_C2 F5; CL-332 |
| Identifiability (Upadhyay et al., 2020) | Rates are unlearnable from binary samples whose intervals are all too long or all too short. A clipped moment estimator has confidence bounds. | 16_C2 F6; CL-333 |
| Ephemeral content (Olston & Pandey, 2008) | Ephemeral content is not worth chasing; longevity-aware recrawl is fresher and cheaper. | 16_C2 F7 |
| Open-source schedulers | Nutch and StormCrawler adapt a per-URL interval multiplicatively. They model no value or budget, and rates above 0.4 can destabilise. | 16_C2 F8; CL-334 |
| Crawl budget practice | "Crawl capacity limit and crawl demand" per hostname. Capacity falls on 5xx, 429 and slowdowns. A 304 reuses the cached copy. | 16_C2 F9; 15_C1 F8 |
| Conditional GET (RFC 9110) | A 304 carries validators and no content. `If-None-Match` dominates `If-Modified-Since`. | 16_C2 F10; 18_C4 F3 |
| CDN change lists | A CDN estimated "53% of good bot traffic" as wasted and proposed per-engine change lists. | 16_C2 F11 |

### 2.5 Politeness, robots and crawler identity

**Robots: the standard and how a comparable engine tightens it.**

| Topic | RFC 9309 (E4, 2022) | A comparable engine (Google, E4) | Source |
|---|---|---|---|
| Group selection | match the product token case-insensitively; merge every group naming it; with no match, "MUST obey" `*`; with neither, no rules | "only one group is valid for a particular crawler"; specific groups combined but never with `*` | 17_C3 F3, F4; CL-691, CL-692 |
| Rule match | most octets wins; allow wins ties; `$` and `*`; `/robots.txt` implicitly allowed; other records (Sitemap) never terminate a group | same; rules per exact host, protocol and port | 17_C3 F3, F4 |
| 4xx | "MAY access any resources" (a 429 included, by the letter) | all 4xx **except 429** = no robots | 17_C3 F3, F4 |
| 5xx / network | "MUST assume complete disallow"; after ≈ 30 days MAY treat as unavailable | stop 12 h, then the last good copy for 30 days, then no robots (or a pause) | 17_C3 F3, F4; 18_C4 F7 |
| Cache, size, redirects | ≤ 24 h unless unreachable; parse ≥ 500 KiB; ≥ 5 redirects, rules apply to the initial authority | ≤ 24 h, `max-age` can change it; 500 KiB; ≥ 5 hops, then a 404 | 17_C3 F3, F4 |
| Crawl-delay | not in the standard | "not supported" | 17_C3 F3, F4 |

- **Precedence chains have precedent.** Applebot follows Googlebot's group when it is not named, ignores crawl-delay and "adjusts automatically" when a site slows down (17_C3 F5; CL-693).
- **The union trap.** Google's open-source production matcher, asked about several agents at once, answers "allowed if *any* is allowed". It reports separately whether the file named a specific agent (17_C3 F11; CL-698).
- **Control-only and per-purpose tokens.** Google-Extended and Applebot-Extended govern *use* without crawling. One vendor runs three bots whose settings are "independent of the others", applies a robots change in ≈ 24 h and publishes an IP list per bot. Google, Apple, OpenAI and Common Crawl all publish address ranges or rDNS (17_C3 F5, F6).
- **AI-usage preferences** (IETF WG drafts, 2026-08/09). There are three categories:
  - `train-ai`;
  - `ai-use`: input to a generative model;
  - `search`: select and link, excluding summaries.
  They attach as a robots `Content-Usage` rule or an HTTP header. "Acquisition relies on Allow/Disallow rules; usage preference relies on Content-Usage rules". Statements combine most-restrictive, and absence is "unknown" (17_C3 F7; CL-694). A large CDN's managed robots.txt ships a parallel `Content-Signal` line (`search`, `ai-input`, `ai-train`) and disallows eight AI crawlers by default. It frames the restrictions as reservations under an EU directive whose text was INACCESSIBLE (17_C3 F8; CL-695).
- **Per-host and per-address serialisation** is classical. Mercator has back-end host queues keyed by "when the web server may be contacted again". BUbiNG dequeues a host only when both host and IP politeness allow (15_C1 F9, F11; 17_C3 F13). Nutch and StormCrawler run one thread per host queue (18_C4 F14). In 2026 one CDN fronts 30.5% of sites behind few anycast addresses (18_C4 F13), so a per-IP budget no longer means a per-server budget (17_C3 F13).
- **Adaptive rate.**
  - A comparable engine slows down on 5xx and 429 "across the whole hostname" and speeds up again automatically (17_C3 F4; 18_C4 F10; CL-343).
  - Heritrix sets the delay to 5 × the last fetch's duration, clamped to [3 s, 30 s], and honours crawl-delay up to 300 s (17_C3 F10; CL-697).
  - RFC 6585 says a 429 "MAY include" Retry-After and does not define how the server counts requests. Retry-After is a date or a number of seconds. TCP's multiplicative decrease (RFC 5681) is the transport precedent (17_C3 F12).
  - An open crawl attributes its falling success rate to robots and 403 denials and to exponential backoff (18_C4 F9).
- **Cryptographic identity (Web Bot Auth, WG draft -01, 2026-10-29).**
  - Requests are signed under RFC 9421 with Ed25519 keys and a published key directory. A signature over `@authority` alone is replayable against that origin until it expires (18_C4 F2; CL-338; RK-055).
  - **The Signature-Agent URL is the identifier** that origins "log, rate limit, allowlist, or block". Rotation keeps the URL.
  - **Removing a key is not revocation.** Verifiers stop accepting it when their cached directory expires. "The lever for faster revocation is publishing more often, not signing shorter" (17_C3 F9; CL-696).
- **CDN verification.** A large CDN treats signed agents as verified bots (from 2026-07-01), marks challenges with `cf-mitigated: challenge`, and can demand payment with HTTP 402. `navigator.webdriver` is the standard self-declaration of automation (19_C5 F11; CL-352).
- **User-triggered fetchers.** Three other vendors document that robots "may not apply" or is "generally ignored" for fetches a user requested, and that the user agent does not decide search inclusion (20_C6 F3; CL-359; 17_C3 F6).

### 2.6 Fetching at scale

- **Protocols.** HTTP/2 recommends one connection per host and port, ≥ 100 streams and TLS ≥ 1.2. A 421 refuses cross-origin reuse (18_C4 F4). HTTP/3 is discovered by Alt-Svc, and 0-RTT carries a replay exposure (18_C4 F5). The timers are Happy Eyeballs v2 (50 ms / 250 ms), TLS 1.3 tickets ≤ 7 days, and DNS serve-stale with a 30 s stale TTL and a 1–3-day maximum (18_C4 F6).
- **The measured web (Nov 2026 open crawl).** h2 is 79.9% of fetches with a recorded protocol, TLS 1.3 84.6%, IPv6 33.3%. There are 1.30 network attempts per success. 304s are 0.41% of the fetch total, and text/html is 98.4% of Content-Types (18_C4 F9; CL-339).
- **DNS is the historic bottleneck.** Mercator's DNS was 70% of thread time until a custom resolver cut it to 14% (18_C4 F8; CL-340). A cloud link-local resolver limit of 1,024 packets/s "cannot be increased" (18_C4 F11; CL-342).
- **Caps and redirects in practice.** A comparable engine reads 15 MB by default, 2 MB of HTML and 64 MB of PDF, measured uncompressed, and follows ≤ 10 redirect hops (18_C4 F10; CL-343). Open-source crawlers record redirects instead of following them, and cap bodies at 1 MiB or not at all (18_C4 F14; CL-344).
- **SSRF.** Allow-lists are impossible for arbitrary URLs. Block special-purpose ranges after unmapping IPv4-mapped and NAT64 forms, pin the validated address (keeping the name for Host, SNI and the certificate), re-check retries and fallbacks, and disable inline redirects in the client (18_C4 F11; CL-345).
- **Sockets and keep-alive.** There are 28,232 ephemeral ports and a 60 s TIME_WAIT. Apache's keep-alive is 5 s and nginx's 75 s. One CDN fronts 30.5% of websites (18_C4 F13).
- **Egress price.** Managed NAT processing costs $0.045/GB, and a public IPv4 address $0.005/h (18_C4 F12; CL-341).

### 2.7 Rendering

- **Headless Chrome is the full browser.** The old headless mode is a separate shell binary, and the default UA announces "HeadlessChrome" (19_C5 F1). The DevTools protocol provides per-request interception, disposable contexts, flattened DOM snapshots, screenshots, lifecycle events and virtual time (19_C5 F2).
- **Isolation.** Separate profiles never share a renderer process, and renderers are sandboxed out of the network (19_C5 F3; CL-350). "Containers are not a sandbox". MicroVMs boot in ≤ 125 ms with ≤ 5 MiB overhead, and cgroup v2 gives hard memory and CPU limits (19_C5 F4; CL-351). A browser context is "incognito-like": it isolates state, not a compromised process (19_C5 F7).
- **A comparable engine's renderer** queues every 200 page, renders statelessly with evergreen headless Chromium, re-extracts links, caches aggressively (it ignores cache headers for subresources), never interacts, and skips rendering on noindex or blocked resources (19_C5 F5; CL-347).
- **Value of rendering.** Rendered pages carry a median of only 16–18% more words than raw HTML. A canonical appears only after rendering on ≈ 2% of sites, and 2% inject structured data by script (19_C5 F6; CL-346).
- **Settle.** "There is no way to tell that the page is loaded", and network-idle is "DISCOURAGED" (19_C5 F7; CL-348).
- **Non-determinism.** Page execution depends on server state, client state, client characteristics and the Date, Random and Performance APIs. JavaScript is 44% of median page bytes (19_C5 F8; CL-349).
- **Prices.** Managed browsers cost $0.10–0.12 per browser-hour, and cross-zone transfer $0.01/GB in each direction (19_C5 F12; CL-354).

### 2.8 On-demand fetch and request coalescing

- **RFC 9111** lets caches collapse requests, but waiters that cannot use the response must be forwarded. A client `max-age` refuses stale responses, staleness needs permission or disconnection, and `only-if-cached` yields 504 (20_C6 F5).
- **RFC 5861** defines `stale-if-error` and `stale-while-revalidate`, and staleness must be visible (20_C6 F6).
- **Single-flight** gives one in-flight execution per key, a shared result and an explicit "forget" (20_C6 F7).
- **Two known failure modes:**
  - a lock timeout releases every waiter to the origin at the worst moment (nginx, 5 s; 20_C6 F8);
  - a waiting list re-forms behind each failed or uncacheable fetch and serialises requests, "several minutes" in the worst case (CDN docs, 20_C6 F10; CL-361).
  Releasing a large queue is itself a thundering herd (Varnish, 20_C6 F9).
- **Owner coalescing.** A CDN's "clustering" sends every fetch for an object through one node, which is what makes coalescing effective (20_C6 F10).
- **A competitor's max-age cache** never serves data older than `maxAge`, hits only when fetch options match exactly, and still bills cached results (20_C6 F11).

### 2.9 The classic failure modes (state of the art, by mechanism)

| Failure | Mechanism behind it | Known remedy | Source |
|---|---|---|---|
| Silent URL loss | Bloom false positives at 10¹² keys | exact store decides; filter only certifies novelty | 15_C1 F11, D3 |
| Merged histories | aggressive normalisation (false positives) | safe rewrites + reversible equivalences | 15_C1 F3, F12 |
| Traps / infinite spaces | calendars, facets, spam host farms | PLD reputation budgets; defer, don't drop | 15_C1 F8, F10 |
| Seen-test bottleneck | per-link lookups at 10⁶/s | batched sorted merges per partition | 15_C1 F9, F10, F12 |
| Starved pages | the freshness optimum refuses fast changers | floors or harmonic objective | 16_C2 F2, F5 |
| Unlearnable rates | sampling at one long interval | spread intervals; probes | 16_C2 F6 |
| Signal over-trust | sitemap precision < 0.2 | learned per-source trust | 16_C2 F4 |
| DNS stall | synchronous system resolver; link-local limits | own resolver tier | 18_C4 F8, F11 |
| SSRF / rebinding | check-then-resolve again (TOCTOU) | pin validated address; re-check every hop | 18_C4 F11 |
| Rate limit read as permission | a 429 on robots.txt is a 4xx, so the RFC's letter says "allow all" | treat 429 as unreachable (Google's exception) | 17_C3 F3, F4 |
| Over-permissive precedence | a multi-agent matcher query is a union | evaluate one token at a time; stop at the first named | 17_C3 F11 |
| Serialising a third of the web | per-IP budgets on CDN anycast addresses | exempt anycast; budget real shared servers | 17_C3 F13; 18_C4 F13 |
| A leaked key keeps working | key removal is bounded by verifier caches, not instant | short directory cache; republish | 17_C3 F9 |
| Waiting forever on a page | network-idle never fires | settle on "almost idle" with a cap | 19_C5 F7 |
| Sandbox escape | containers share a kernel | an outer VM-class sandbox | 19_C5 F4 |
| Thundering herd / serial queue | lock timeouts; re-forming waiting lists | shared failure, a bounded successor, fail-fast max wait | 20_C6 F8–F10 |

### 2.10 Canonical numbers (literature and measurement, before our design)

| Quantity | Value | Population · kind | Source |
|---|---|---|---|
| Links per page | 43 same-site + 6 external (median) | desktop pages, HTTP Archive 2025 · E4 | 15_C1 F13 |
| LRU discard before the sieve | > 90% | discovered URLs, one crawler, 2016 · E4 | 15_C1 F11 |
| Unique URLs per crawled page | ≈ 6.5 (41B ÷ 6.3B) | a fresh crawl · E4 | 15_C1 F10, N7 |
| Freshness at τ = 1/Δ | 63% time-averaged | per page, closed form · E4 | 16_C2 N1 |
| Sitemap signal quality | precision < 0.2, recall < 0.5 | sitemap-declared URLs · E4 | 16_C2 F4 |
| Attempts per success | 1.30 (2026); 1.17–1.23 (2000) | network attempts ÷ successes · E4 | 18_C4 N1, N2 |
| Protocol mix | h2 80%, TLS 1.3 85%, IPv6 33% | fetches with a recorded protocol · E4 | 18_C4 F9 |
| Rendered vs raw words | +16–18% median | home and inner pages · E4 | 19_C5 F6 |
| Requests per render | mean 93, median 65; 41% third-party | after blocking images, fonts, media · measured (n = 106) | 19_C5 F10, N15 |
| Never network-idle within 20 s | 16% | renders · measured (n = 106) | 19_C5 N9 |
| Robots cache and failure ladder | ≤ 24 h cache; 12 h stop on 5xx, then last good ≤ 30 days; ≥ 500 KiB | per authority · E4 | 17_C3 F3, F4 |
| Archival politeness default | 5 × fetch duration in [3 s, 30 s]; crawl-delay ≤ 300 s | per host, one OSS crawler · E4 | 17_C3 F10 |
---

## 3. Exa's position (evidence-labelled, dated)

### 3.1 What is DISCLOSED (E1) or DOCUMENTED (E2)

| Plane | Statement | Label · date | Ids |
|---|---|---|---|
| Scale | The index "tracks 2 trillion URLs as of October 2026" and serves "100 billion pages" (August 2026) | DISCLOSED (blog) + DOCUMENTED (FAQ) | CL-315; 15_C1 F1 |
| Seeds and queueing | Seeds are "popular sites, previous crawls, sitemaps, and site-owner submissions". "Already-seen URLs are dropped, and the rest are ranked by importance and update frequency" | DISCLOSED (crawler explainer) | 15_C1 F1 |
| Coverage requirement | An AI index needs "coverage beyond the popular web": filings, trial records, changelogs, court decisions | DISCLOSED, 2026-10-06 | CL-317; 15_C1 F2 |
| Demand loop | The index "grows around what our customers search for", from aggregate demand | DISCLOSED, 2026-10 | 04_A4 F14 via 15_C1 D7, 16_C2 F1 |
| Change detection | A per-page Simhash from the previous crawl gates re-embedding. A feature store holds domain and URL scores | DISCLOSED, talk 2026-11-05 | CL-060; 01_A7 F18, F20 |
| Freshness | Crawl → retrievable ≈ 3 min p50. The 2025 "refresh them every minute" has no denominator, and the two are different clocks | DISCLOSED | CF-013; 16_C2 F1 |
| Handoff to storage | The crawler drops files into an object-store location that the streaming engine reads | DISCLOSED, talk 2026-11-05 | 01_A7 F14/F15 via 18_C4 §8 |
| Regions | EU Contents are "fetched via EU endpoints" | DISCLOSED, 2026-11-13 | CL-041; 04_A4 F18 |
| Background identity | ExaSearchBot UA and product token. Every request is signed (RFC 9421, Web Bot Auth, Ed25519 key directory), validated "automatically at the edge" by supporting CDNs; "verification … holds regardless of the request's IP address". Robots is "checked before fetch", with the precedence **own group → "the rules you've set for major search engines" → `*`** (the engines are not named). "Rate-limited per site". No bypassing logins, paywalls or CAPTCHAs; no forms | DOCUMENTED, crawler page updated 2026-11-13; re-fetched 2026-11-30 | CL-337, CL-066…070, CL-689; 18_C4 F1; 17_C3 F1 |
| Four tokens, two actors | ExaSearchBot, **ExaSearchBot-Images**, ExaUser and **ExaUser-Images** (corrects 18_C4 F1's "three identities") | DOCUMENTED | CL-689; 17_C3 F1; CF-182 |
| Key directories | One Ed25519 key per directory, `Cache-Control: max-age=300`, a self-signed directory response with a 300 s lifetime; separate directories for the crawler and the user fetcher. `crawler.exa.ai/robots.txt` returned "not found" | OBSERVED (live artefact), 2026-11-30 | CL-690; 17_C3 F2 |
| Robots vs index | "robots.txt controls crawling, not indexing". A noindexed page is dropped "after it next re-fetches it"; no schedule is published | DOCUMENTED, 2026-11-13 | CL-069, CL-335; 16_C2 F1; 17_C3 F1 |
| User identity | ExaUser fetches live only when a user or an app asks. It is signed with its own key directory. "robots.txt rules may not apply". It is "not used to determine whether content may appear in Exa search. Use ExaSearchBot in robots.txt to manage search opt-outs" | DOCUMENTED, 2026-11-02 | CL-358, CL-071…073, CL-689; 20_C6 F3; 17_C3 F1 |
| Contents contract | Four `maxAgeHours` regimes, a stale fallback only for N > 0, 60 s reuse for `0`, `livecrawlTimeout` 10 s default and ≤ 90 s, `statuses[].source ∈ {cached, crawled}`, ≤ 100 URLs of ≤ 2,048 chars | DOCUMENTED (OpenAPI) | CL-020, CL-356; 20_C6 F1; 18_C4 F15 |
| Subpages | 0–100, nested in each result; "the actual number crawled may be limited by system constraints" | DOCUMENTED | CL-357; 20_C6 F2 |
| JS and PDFs | Contents handles "JavaScript-rendered pages, PDFs, and complex layouts automatically" | DOCUMENTED | CL-082, CL-355; 19_C5 F13 |
| Eval gold | Pages are rendered in a managed cloud browser, screenshotted end to end and read with the DOM by a multimodal model | DISCLOSED, 2026-03-23 | CL-355; 19_C5 F13 |
| Compliance | ZDR is available for Contents. HIPAA is cached retrieval only, and omitted freshness fields count as cache-only | DOCUMENTED | CL-360; 20_C6 F4 |

### 3.2 Role text (E3; targets, not measurements)

- KE construction consumes "a 100k docs/s web crawl" (CL-002). The Web Crawling posting (2025-07-23) targets 100M+ pages/day (CL-055). These are role targets on different populations and are never ratioed against our design point (REQ-A7-05).
- The postings ask for "intelligent crawl scheduling and prioritization algorithms for maximum coverage efficiency" and "what has gone stale" (16_C2 F1), and for "dynamic content, JavaScript rendering, and anti-bot measures", naming Playwright and CDP (19_C5 F13).

### 3.3 What is UNKNOWN (never "absent")

- **Frontier:** storage, normalisation policy, seen-set, trap handling, push intake (CL-316 re-confirming CL-128; 15_C1 F2).
- **Scheduler:** revisit policy, change-rate model, budget split, signal use (16_C2 F1).
- **Fetch fleet:** leases and fencing, egress topology, DNS, redirect policy, body caps, SSRF mechanism (04_A4 F16 via 18_C4 §8). Whether address ranges are published: Exa's verification is signature-only (18_C4 F1, OQ-086).
- **Rendering:** the render classifier, fleet, isolation and settle policy (19_C5 F13).
- **Live fetch:** coalescing placement, write-back rules, live quotas, subpage clamp mechanics, and how ZDR interacts with caching (20_C6 F4, reference product).
- **Politeness:** beyond "rate-limited per site", the robots precedence and the identity artefacts, nothing. The rate mechanism, back-off, crawl-delay handling, shared-hosting budgets and the handling of AI-usage preferences are all unknown (CL-066, CL-067; 17_C3 reference product). Which "major search engines" the precedence consults is unknown, so our list is a guess (17_C3 OQ 1; OQ-348). Exa documents no owner-facing rate control beyond robots and email (17_C3 F1). It publishes signatures but no address ranges (17_C3 F6; OQ-086).

### 3.4 How the evidence constrains us

- **Contracts** are clone targets (Q-5): the Contents freshness state machine, subpages, JS and PDF handling, ExaUser's robots posture and its non-role in search inclusion, the crawler's robots precedence, and "robots controls crawling, not indexing" (G1 B12).
- **System shape** follows Exa where E1 or E2 speaks:
  - two signed actors (HD-11), each with its own key directory, and four product tokens (two image tokens reserved);
  - per-site rate limits;
  - a demand loop on aggregates;
  - a change signal reused across crawl and embedding;
  - region-local user egress;
  - an object-store handoff from fetch to the streaming engine.
- **Internals** are ours, and every one of them is first-principles (Q-21; §4.5).

---

## 4. Our position

### 4.1 The acquisition plane in one picture

```
 SOURCES: links (D1 outlinks, C5 rendered links) · sitemaps/feeds/hubs · owner push · WebSub · bootstrap · partner/KE URL claims · demand aggregates (k-gated)
     │ CT-077 UrlCandidate (batched, provenance, public scope only)
     ▼
 C1 DISCOVERY & FRONTIER  (per vbucket = H(registrable domain) mod 4,096)
   normalise under policy p (CT-081) → url_key = trunc128(H(norm_url_p)) → shuffle by vbucket → LRU → filters → EXACT key index (NVMe)
   → budget gate B_d (defer, never drop) → registry (cold, 2×10¹² rows) · alias edges CT-080 · hot due set (≤ 7 d) · host workbench (RAM, ~10⁶ hosts)
     │ CT-078 registry (C2 single writer of schedule fields CT-084)          ▲ outcome apply in g order (CT-074)
     ▼                                                                       │
 C2 SCHEDULER: next_due = t_last + ι(Λ_class + λ_host + Λ_render·r) · floors/ceilings/borrow (CT-087) · hygiene T_max 3/21/120 d · probes · fresh headroom 5%
     │ CT-079 GetReady (checkout TTL 120 s)          ◀── CT-088 ServedDocAggregate / CT-107 live signals (aggregate, ZDR-excluded)
     ▼
 C3 POLITENESS & IDENTITY (in-cell library; CT-332…339) — Verdict(identity, mode, url) per authority snapshot (≤ 24 h, refresh-ahead 80%)
   HostPolicy per host: shared token bucket + outstanding cap, user reserve token, crawler_rate_max, render_view_rate · AIMD on CT-093
   readiness → C1 workbench (CT-335) · group-budget leases ≤ 10 s for shared hosting / operators (CT-334) · usage prefs → CT-074 (CT-337)
     ▼
 C4 CRAWL CELL (owns whole vbuckets): fetch controller mints single-use permits (CT-090, epoch-fenced, g = (epoch, seq))
   EGRESS GATEWAY = the only HTTP client with a route: permit check per logical request · destination guard every hop (INV-33) · identity + signature at egress (INV-32)
   enforces HostPolicy per logical request · reflex on 429/503 (pause + halve) · group lease on the pinned address · stale policy freezes, then clamps
   own resolver tier · ALPN h2/HTTP 1.1 · conditional GET · decoded-byte caps · one FetchOutcome per checkout (CT-092) → spool → E1 group commit → ack
     ▲ subresource permits (CT-098 RenderGrant)                     ▲ user_page / user_subpage permits
     │                                                               │
 C5 RENDER POOLS (zone-local; bulk · interactive · eval)        C6 LIVE FETCH: stateless regional front → owner flight shard on the C4 cell
   static first; render iff p_gain·V ≥ Λ_render·E[s]              deny → view shape → head → 60 s recent-live → join flight → new flight
   browser has NO route; every request intercepted → gateway       flight key (url_key, profile); ≤ 1 successor; deadline predicted at admission
   render = its own observation (CT-099, render_mode = rendered)   write-back: always an observation; shared head via a 9-condition predicate (CT-106)
     │                                                               │
     └──────────────▶ OBSERVATION LAYER (P-OBS, CT-074; crawl history 1.41×10¹² rows) ◀──────┘
```

**Sources:** 15_C1 §5, D1–D4; 16_C2 D2, D3, D6, D9; 17_C3 §5, D1, D2, D5, D6, D8, D11, D12; 18_C4 Verdict 1–4, D1–D5, D13; 19_C5 Verdict 1, 3, 5, D4, D10; 20_C6 Verdict 2–6, D1–D3, D6. HLD v1 places the same boxes in its acquisition band and hops W1–W3, O1–O2 (`Y2` §4.1, §4.3).

### 4.2 Decisions by row

#### C1 — discovery and frontier

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 15_C1 D1 | Two-level identity: a policy-versioned `url_key` (128-bit cryptographic hash, `p` stored per row) plus reversible alias edges | INV-1, INV-27 | a learned rule wrongly aliases pages: revoke, keys separate, history untouched |
| D2 | Policy p₀ holds only false-positive-free rewrites plus a small strip list. Never parameter order, `www`, trailing slash, path case or scheme | idempotence (INV-27) | a parser upgrade changes IDN serialisations: a D10 migration |
| D3 | The seen-test is exact and batched per partition. Filters only certify novelty | INV-26 | filter saturation: rebuild; correctness unaffected |
| D4 | Three tiers (registry, hot due set, host workbench), partitioned by registrable domain into 4,096 vbuckets; memory bounded by hosts | caches rebuildable | a mega-domain skews one vbucket: salt by host |
| D5 | Discovery sources carry trust, verification and provenance. Push and sitemaps are hints, never observations | INV-1, INV-5 | push flood: 429, budget cut, deferral |
| D6 | Trap control by reputation-scaled domain budgets `B_d`, defer-not-drop tiers and per-pattern yield feedback | INV-26, INV-6 | a legitimate news site hits B₀: yield lifts `B_d` within a day |
| D7 | Demand-driven discovery is aggregate-only: ≥ k = 3 tenants, non-ZDR, public, capability-risk-gated, off by default | INV-4, INV-10 | a capability URL slips through: suppression + `do_not_fetch` |
| D8 | Bootstrap from open URL datasets and host ranks as candidates and priors only | INV-7 | a seeded domain opts out: C3 checks at dispatch |
| D9 | A monotone registry state machine. Never-fetched, low-trust URLs expire after 180 days. Default split of the discovery budget | INV-13, INV-4 | expiry of a referenced key: only never-fetched keys expire |
| D10 | Policy migration: scan → alias edges → dry-run fan-in → dual-read → forward pointer; history never rewritten | INV-1, INV-3, INV-12 | a false-positive policy bug: abort before the pointer moves |
| D11 | New clock `t_disc`; lanes LD1 (publication → discovered) and LD2 (discovered → first fetch) | INV-7 | a stalled feed poller shows in LD2 |

#### C2 — scheduling and refresh

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 16_C2 D1 | Objective: value-weighted freshness by a crawl-value threshold, plus floors and exploration | INV-6, INV-29 | the optimum starves pages agents ask about: stale-miss raises µ̂; C6 covers the residual |
| D2 | Encoding: due times from the threshold, a slow budget controller (bounded steps), a work-conserving dispatcher | INV-28, INV-12 | controller oscillation: clamp, hysteresis, freeze |
| D3 | One multiplier per scarce resource: class envelope Λ_class, host λ_host (computed locally), render Λ_render | INV-6 | a host's capacity collapses: λ_host lengthens intervals |
| D4 | Change model: material change (D1 projection hash + materiality gate), censored-Poisson MLE in 32 B of decayed buckets, pooled priors, 2% probes | INV-2, INV-13/16, INV-24 | fake-change injection: raise the template's gate |
| D5 | Value model: demand shrunk to priors, freshness sensitivity, a 16× cap | INV-30, INV-10 | feedback runaway: cap and cluster-level counting |
| D6 | Class budgets: floors, ceilings, an 11% floating pool, a borrow order (fresh borrows from discovery, then T2; never T0 or hygiene) | INV-28, INV-6 | news surge plus fleet loss: floors hold |
| D7 | Fresh lane (T3) = a priority class with 5% reserved headroom. Signals advance effective age by a learned β. Lane LR1 (signal → refetch) | INV-7, INV-5 | lastmod flood: precision falls, β → 0 |
| D8 | Demand feedback = `ServedDocAggregate` (what was served, not asked), k-gated, ZDR and region-pinned excluded | INV-30, INV-10 | feed outage: fail static, decay to prior after 14 d |
| D9 | Hygiene ceilings T_max 3/21/120 d; conditional GET always (a 304 is a validation observation); status ladders; `RecrawlRequest` | INV-29, INV-4, INV-1 | a T2 host blocks crawling: counted `host_unavailable`; robots does not de-index |
| D10 | Measurement: staleness-at-serve audit (≈ 10⁵ fetches/day, impression-weighted), age-at-serve, lane metrics, worst-slice ship gate | INV-7, INV-5 | audit bias from its own identity: exclude failed audits from both sides |
| D11 | Partitioning, fencing and recovery co-located with the C1 vbucket owner | INV-12, INV-16 | zombie owner: epoch rejects, a no-op |

C3 changes the input to D3: C2 plans against `crawler_rate_max` (the crawler's share after the user reserve and crawl-delay), not a single `max_rate`. Its host `epoch` becomes `policy_epoch` (per host), distinct from the vbucket `owner_epoch` (17_C3 Δ1; CF-179).

#### C3 — politeness, policy and identity

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 17_C3 D1 | C3 is an in-cell policy **library**, beside C1's workbench and C4's gateway, with three small shared services off the hot path: the robots store, the group-budget lease service and the policy registry. C3 decides, C4 enforces, C2 only plans | INV-31, INV-165 | cell failover: reload snapshots and HostPolicy; send nothing for Q ≈ 33 s; AIMD restarts from the persisted rate |
| D2 | One robots snapshot per authority `(scheme, host, port)`, always fetched by the owner cell under the **crawler** identity (the user fetcher never fetches robots). TTL `clamp(max-age, 1 h, 24 h)`, refresh-ahead at 80% for hosts with due work. Google's ladder: 12 h hold, then the last good copy ≤ 30 days. **429 = unreachable** and **HTML-200 with no rules = suspect** (deviations from the RFC's letter) | INV-166, INV-1, INV-7 | robots 503 for 6 h on a top host: background stops; user-named continues within budget; nothing marked gone |
| D3 | Group selection is an ordered **chain, evaluated one token at a time**. Crawler: own → `major_engine_tokens` (PROPOSED `Googlebot`, `Bingbot`; an artefact) → `*`. User `named`: own user token → no rules. User `subpage`: own → `*`. RFC-exact matching within a token; one matcher everywhere | INV-32, INV-37, INV-166 | the chain implemented as a multi-agent union: over-permits; conformance test + K2 differential replay |
| D4 | A Disallow stops background fetching within ≤ 24 h, yields `robots_disallowed` outcomes with no network attempt, and **never de-indexes** (G1 B12). `Sitemap:` records become CT-077 hints (CT-339) | INV-8, INV-26 | `Disallow: /` by mistake for a day: crawling pauses; served pages stay |
| D5 | One shared per-host token bucket (`cap_rate`, `burst` 2) plus an outstanding cap (2) across every identity and non-render class. Start r₀ = 1 fetch/s. Background may not take the **user reserve token**; `user_rate_max ≤ 0.5 × cap_rate`. Class ceilings `default` 4/s, `large` 20/s (earned in 7 clean days), `platform` 200/s (reviewed allow-list) | INV-165, INV-6 | a large host's demand (16.5/s) exceeds 4/s: λ_host rises until `large` is earned |
| D6 | **AIMD**, with demand-bound increase (+0.1/s per clean 60 s only if `demanded_rate > crawler_rate_max`). A 429/503 triggers an immediate **gateway reflex**: pause per Retry-After ([1 s, 24 h], default 60 s) and halve. Error bursts halve; latency inflation ×0.75. A 403 burst, challenge or 402 → `blocked` (1 probe/h, never evade). The host is the unit across identities | INV-168, INV-8 | bimodal latency oscillates: min-filtered baseline, stricter threshold after 3 cuts |
| D7 | Crawl-delay is honoured, although not in RFC 9309: from the selected group, for the identity that group governs, as a minimum interval with 1 outstanding, clamped to [0.1 s, 1 day] | INV-165 | `Crawl-delay: 3600` on a news host: 24 background fetches/day; live fetch still served |
| D8 | **C3 owns group budgets** (answers OQ-079). Address classes: `cdn_anycast` (exempt), `shared_hosting` (≥ 20 domains per non-CDN address in 7 days; 10/s, 8 outstanding), `dedicated`, `unknown`. `operator` groups for PSL private-suffix platforms (200/s, 64 outstanding). Leases ≤ 10 s, checked on the **pinned** address at connect; on partition the last lease, then 1 outstanding per group | INV-165, INV-6 | a shared host misclassified as dedicated: correlated 5xx forms the group |
| D9 | Renders are budgeted as **page views**: `render_view_rate` 0.2 renders/s per host and ≤ 6 outstanding first-party requests per render. Every subresource is still counted in the host's accounting and AIMD. Third parties draw a leased `subresource_rate` (`static_asset_cdn` ≈ 500/s fleet-wide); zonal cache hits are free; robots per subresource host | INV-6, INV-165 | 120 first-party XHRs per render: grant caps at 150, concurrency 6, AIMD lowers the view rate |
| D10 | Four identities (crawler, crawler-images reserved, user, user-images reserved), each with its own token, UA, robots chain and **Signature-Agent URL and key directory**. Directory `max-age` 300 s, directory response signature 24 h, request signature ≤ 300 s. Monthly rotation. Honest purpose statements; no identity seeks AI-training use. Address lists behind a flag | INV-32, INV-37, INV-167 | key leak: verification ends within ≈ 10 min (cache + signature), not immediately |
| D11 | Site-owner controls are a published matrix. AI-usage preferences (`Content-Usage`, `Content-Signal`) are recorded per observation (CT-337) and mapped by a versioned artefact applied at serving time: `train-ai` recorded only (HD-9); `search=n` → suppression basis `usage_pref`; `ai-use=n` → excluded from generative inputs. A 402 is never paid at C0 | INV-4, INV-5 | `ai-use=n` page cited by an Answer request: it stays a Search result, not an Answer input |
| D12 | HostPolicy carries a monotone `policy_epoch` and `valid_until` = 60 s. A stale policy **cannot raise**; past 10 min the gateway clamps to `min(current, r₀)`. A verdict past its snapshot's expiry is refused. Failover robots re-fetches are capped at 2% of the cell's attempts. Every permit carries `(robots_obs_id, policy_version, policy_epoch)` into the observation | INV-12, INV-167, INV-168 | controller deadlock: rates freeze, then clamp; verdicts expire to not-ready |

#### C4 — fetch fleet

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 18_C4 D1 | Crawl cells own whole vbuckets. Workbench, readiness, controller and gateway are co-located. Home-region live fetch is routed to the owning cell: **shared admission accounting by routing, not a distributed counter** | INV-31, INV-6 | a mega-domain overloads a cell: salt + a cross-cell domain lease |
| D2 | Node session leases plus per-vbucket assignment epochs. The gateway fences per request, self-fences at a 3 s stale view, and a new owner waits a ≈ 33 s quiet period | INV-12, INV-31 | partition with internet but no coordinator: self-fence; residual bounded by permits (RK-056) |
| D3 | `g = (assignment epoch, sequence)`, reserved at permit minting without a durable write per attempt | INV-13, INV-16 | a zombie's older `g` commits: history only, never the head |
| D4 | The gateway is the identity boundary: identity from the permit, signing at egress, keys never on workers | INV-32 | key leak: remove from the directory; 300 s expiry ends replay. **Corrected by 17_C3 D10:** removal is bounded by verifier directory caches as well, ≈ 10 min end to end (CF-182) |
| D5 | One destination guard for all egress, every hop and fallback (parse, scheme/port, own resolver, unmap, IANA check, refuse mixed answers, pin, re-run per hop), backed by a network with no route to private space | INV-33 | DNS rebinding: no effect, because the socket is pinned |
| D6 | ALPN h2 or HTTP/1.1, certificates verified, TLS resumption, Happy Eyeballs, no HTTP/3 or 0-RTT at C0, politeness counted per logical request | INV-31, INV-7 | h2 stream refusal: fall back to HTTP/1.1 for the host |
| D7 | DNS is its own tier: caching recursive resolvers per zone, cell cache, negative caching, bounded serve-stale (background only) | INV-33 | authoritative provider outage: serve-stale; a DNS failure is never a 404 |
| D8 | Conditional GET always. Caps on **decoded** bytes by type (16 MiB text, 32 MiB office, 64 MiB PDF) plus a 100:1 ratio guard. Truncation kept and flagged | INV-1, INV-8 | gzip bomb: `cap_truncated(ratio)` |
| D9 | Background cross-host redirects are recorded and re-enqueued. Same-host ≤ 5 inline. User fetch ≤ 5 inline. Every hop is a new permit | INV-31, INV-33 | loop or internal hop: cap, then `guard_refused` |
| D10 | One outcome observation per checkout. Attempts are logged (CT-095), not observed | INV-1, INV-6, INV-16 | crash before commit: TTL returns the URL; no duplicate observation |
| D11 | Public addresses on gateways, per-identity published pools, rDNS, never evasive rotation, source-address pools against port exhaustion | INV-10, INV-32 | a CDN challenges our addresses: C3 lowers rates; K3 outreach; no address change |
| D12 | PDFs, office documents, feeds, sitemaps and robots are first-class fetch classes with their own caps and accounting | INV-6 | a 50 MB feed every minute: cap + conditional GET |
| D13 | Spool locally, hand to E1's group commit, acknowledge after commit; dispatch slows at 50% spool and stops at 90% | INV-1, INV-16 | committer stall: backpressure, not loss |

17_C3 amends C4 in five places (none edited in 18_C4):
- per-IP limits move from inline fields and D1's "small IP-budget service" to C3's group leases (Δ2; CF-180);
- CT-093 is no longer purely advisory: the gateway applies the 429/503 reflex and enforces HostPolicy `valid_until` with freeze-then-clamp (Δ3; CF-181);
- key removal is cache-bounded, and there are four identities (Δ4; CF-182);
- the header allow-list must add `Content-Usage` (Δ5; CF-183, **open**);
- F7's robots mapping gains the 429 and suspect-body rules (Δ7; CF-185).

#### C5 — rendering

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 19_C5 D1 | Static first. Render iff `p_gain × V_i ≥ Λ_render × E[browser-seconds]`, with `p_gain` from a per-host-template Beta posterior refreshed by paired samples. No trained model | INV-6, INV-36 | a redesign turns a template into a shell: D1 reasons flip it |
| D2 | A render is an acquisition observation in its own representation. The content head picks the **policy-designated** representation, not merely the newest | INV-1, INV-7, INV-11, INV-35 | a shell static refetch would empty the head: the head stays rendered |
| D3 | Fulfil the navigation from the committed static body (≤ 10 min old). `always` templates render directly, and one origin request yields two observations | INV-6, INV-7 | nonce-bound CSP: mark `nav_fetch_required` |
| D4 | The browser has no network: every request is intercepted and executed by the owning cell's gateway; misses fail closed | INV-34, INV-31, INV-33 | WebSocket or HTTP/3 escape: no route, so it fails |
| D5 | Subresources: block by type and list, cache scripts and styles per zone, cap 150 requests / 8 MiB per render, obey robots per subresource host, charge every request; size the gateway for it | INV-6, INV-31 | a blocked analytics script breaks boot: per-template allow-list |
| D6 | Layered isolation: single-use contexts, browsers recycled (≤ 50 renders), an outer microVM-class sandbox with no route and no secrets, separate bulk, interactive and eval pools | INV-34, INV-10 | renderer exploit: the attacker holds a VM with no route or secrets |
| D7 | Settle on `load` + network-almost-idle (≤ 2 in flight for 500 ms) with a 10 s cap; never network-idle; no virtual time at C0 | INV-8 | content after 15 s: captured at the cap, disclosed |
| D8 | The browser is the cap unit (cgroups, a 15 s kill timer, a DOM-node cap); every cap is a typed outcome | INV-8, INV-6 | memory leak: OOM, retry once, recycle |
| D9 | Capture the flattened DOM plus a layout sidecar and rendered links. Screenshots sampled at 0.1%. No script archive | INV-1, INV-5 | snapshot API format change: canary diff |
| D10 | Zone-local render pools beside their cells, queues with a maximum age, autoscaled on depth | INV-6, INV-10 | zone flood: Λ_render rises; static stays served |
| D11 | Anti-bot posture: identify honestly (wire UA = script-visible UA; `navigator.webdriver` untouched), sign, detect challenges and 402, back off, never evade, never interact | INV-32, INV-37 | a CDN challenges renders only: template `never`, static served |
| D12 | Live rendering: deadline-aware escalation (`remaining ≥ p75 + 0.5 s`), render-direct for `always`, a reserved interactive pool | INV-8, INV-10 | interactive pool saturates: C6 quotas shed first |
| D13 | Paired samples are the classifier's ground truth. Render-profile changes are K1-gated. Gold capture is a C5 mode | INV-2, INV-3 | a browser upgrade shifts DOM sections: hold the build |
| D14 | Build the bulk fleet. Buy or build the eval pool. v0 on a managed or single-node browser | INV-34 | a managed provider changes egress: contained to eval |

17_C3 D9 replaces D5's accounting for first-party subresources. They are admitted by the host's render-view budget, not one token each from the page bucket, and `RenderGrant` (CT-098) gains a `render_view_token` (Δ6; CF-184). At 1/s, a render's ≈ 24 first-party requests would take ≈ 24 s, past D7's 10 s settle cap (17_C3 N11).

#### C6 — on-demand fetch

| Decision | Choice (one line) | Invariant | Failure mode it names |
|---|---|---|---|
| 20_C6 D1 | A stateless regional front; flight shards co-located with the C4 cell that owns `vbucket(url)`, so coalescing is exact without a lock | INV-38, INV-6 | owner cell lost mid-flight: stale fallback or timeout; no retry inside Q |
| D2 | Flight key `(url_key, fetch profile)`; freshness is a join predicate; shared failure; ≤ 1 successor, only for transient classes and joiners with deadline left | INV-38, INV-39, INV-10, INV-16 | short-`T` leader, long-`T` joiners: one successor, two origin requests, not N |
| D3 | Resolution order: deny → view shape → content head → 60 s recent-live → in-flight flight → new flight; six cache tiers; no stale-while-revalidate; HIPAA omitted = `-1` | INV-4, INV-7, INV-8, INV-39 | head store down: live share spikes, shedding protects hosts |
| D4 | Deadline budgeting: predict the host-queue wait and fail fast at admission (or N > 0 stale fallback); never hedge; ≤ 1 retry within budget | INV-8, INV-6 | mispredicted waits: EWMA + per-host margin |
| D5 | Conditional revalidation on the live path; for `0` only on validator-reliable hosts (≥ 0.99) | INV-39, INV-1 | a 304 while content changed: host loses `0` validation |
| D6 | Write-back: always an observation (standard retention, home region); the shared head only through a 9-condition predicate (incl. the **crawler's** robots verdict, a quality gate and a regression gate); the served index only with independent tracking or C1's gate; ZDR writes nothing | INV-1, INV-4, INV-40, INV-10, INV-16 | cold robots cache: served but not admitted; one extra fetch, never a breach |
| D7 | User identity robots: user-named URLs ignore generic groups (Exa-documented); an explicit user-token group is honoured; subpages obey robots; removal bases always win; rate politeness always applies | INV-32, A6-021 | owner complaint: point to the user-token group; `do_not_fetch` |
| D8 | Subpages: a bounded, cache-first crawl (depth ≤ 2, ≤ 100); live per host ≈ burst + rate × (T − fetch), ≈ 10 at defaults; clamp disclosed | INV-6, INV-33 | subpage trap: depth, count and host budget bound it |
| D9 | Per-team GCRA quotas and in-flight caps; DRR across teams per host queue; joins and cache hits metered in full; failed URLs never billed | INV-6, INV-16 | one team floods one host: DRR keeps the others' share |
| D10 | Region-local flights; leased per-host sub-budgets from the home cell; floor ≤ 25% of the host limit and 1 outstanding request on partition; no cross-region coalescing; EU `g = (region, gateway_epoch, seq)` | INV-10, INV-6, INV-4 | home partition during an EU spike: floor mode |
| D11 | Overload sheds per URL by value with typed outcomes, never a request-level failure from C6 | INV-8, INV-4 | viral URL set: coalescing absorbs most of it |

17_C3 confirms D7 (its D3 rows 3–4) and D6 condition 6: `Verdict(·, admission, url)` evaluates the crawler chain whoever calls it. It changes D8 and N10: the subpage clamp uses the variable `user_rate_max`, and subpage mode obeys a `*` crawl-delay (Δ8; CF-186; see Y3-X12). D10's regional user sub-budgets are served by the same lease service (CT-334, kind `user_region`), with the floor unchanged.

### 4.3 The design principles that unify the stream

These eight threads recur across the six notes. They are what makes the plane explainable.

1. **One ownership unit end to end.** The vbucket (registrable domain → 4,096 buckets) partitions the frontier (15_C1 D4), the scheduler (16_C2 D11), politeness state (17_C3 D1), crawl cells (18_C4 D1), render placement (19_C5 D10, REQ-C5-21) and live-fetch flights (20_C6 D1). Per-host politeness, coalescing and background/user accounting are therefore local and exact. HD-11's "shared admission accounting" is realised **by routing**, not by a distributed counter (18_C4 §7.2), and C3's decision path makes no network call (17_C3 §0). Only cross-region live fetch, shared-hosting addresses, multi-domain operators, third-party subresource hosts and salted mega-domains need leased tokens with stated overshoot. All of them now use **one lease service** that C3 owns (17_C3 D8; CT-334; OQ-079 answered).
2. **One gateway is the only HTTP client.** Background pages, robots, feeds, renderer subresources and user fetches all pass one per-cell gateway. It checks a single-use, epoch-fenced permit per logical request, runs the destination guard at every hop, attaches and signs the identity, and enforces C3's HostPolicy numbers (18_C4 D2, D4, D5; 19_C5 D4; 20_C6 REQ-C6-01; 17_C3 D1). Robots verdicts are checked when each permit is minted, for every hop (17_C3 D1; REQ-C3-05). Fencing must sit at egress because "the origin can't check your fencing token" (18_C4 §7.1).
3. **Observations, never derivations, for anything non-reproducible.** A fetch, a 304 validation, a render and a live fetch are each an immutable observation (INV-1). A render is excluded from INV-2 by construction, because pages read the clock and live APIs (19_C5 D2; INV-35). A live fetch carries its admission record as immutable metadata (20_C6 D6; CT-106).
4. **Hints are not observations.** Sitemaps, `lastmod`, push, `rel=canonical` and demand only reorder or price work. Content comes only from our own fetch or a vendor contract (15_C1 D5; 16_C2 D7). Alias edges are evidence-carrying and revocable (15_C1 D1; CT-080).
5. **Budgets are prices, and nothing is silently dropped.** Discovery has `B_d` with deferral (15_C1 D6; INV-26). Refresh uses Λ_class, λ_host and Λ_render with floors (16_C2 D3, D6; INV-28). Politeness is one shared host bucket with a user reserve, plus group leases (17_C3 D5, D8; INV-165). Rendering uses `p_gain·V ≥ Λ_render·E[s]` with reservations (19_C5 D1; INV-36), and a render-view budget per host (17_C3 D9). Live fetch uses tenant GCRA and host DRR (20_C6 D9). Every shed, cap, truncation, robots block or backoff is a typed, counted outcome (INV-8; 17_C3 D4, §4).
6. **Demand and user traffic enter shared state only as gated aggregates.** No raw queries, no tenant ids, ZDR excluded, ≥ k tenants (15_C1 D7; 16_C2 D8; INV-30). A user-fetched URL never enters the served index on one tenant's request, because it may be a capability URL (15_C1 F15; 20_C6 D6; INV-40).
7. **Policy fails toward politeness.** Server signals and stale policy can only lower a rate. Only the C3 controller raises, by an additive step, and only when demand needs it (INV-168; 17_C3 D6, D12). An unknown robots state admits no automated fetch (INV-166). A robots failure never means "gone" (17_C3 D2; 18_C4 D10).
8. **Acquisition is not usage.** Robots Allow/Disallow governs fetching. noindex and owner requests govern removal (G1 B12; 17_C3 D4). AI-usage preferences govern which surfaces may use a page, and they are recorded per observation and applied at serving time (17_C3 D11; CT-337). Each is a separate control with its own clock.

### 4.4 System-shape consistency check (Q-21)

| Exa evidence (§3) | Our shape | Consistent? |
|---|---|---|
| Two signed actors, four tokens, separate key directories; IP-independent verification (CL-337, CL-689, CL-690) | identity bound at the gateway from the permit; four identities with distinct Signature-Agent URLs and directories, image identities reserved (18_C4 D4, D11; 17_C3 D10; INV-32; CT-338) | yes. Publishing IP ranges is additive and flagged (OQ-086). The directory response signature (24 h vs Exa's observed 300 s) is an internal parameter, and either value keeps the public behaviour (17_C3 D10) |
| "Rate-limited per site" (CL-066) | one shared per-host bucket + outstanding cap, AIMD, enforced at the owning gateway per logical request (17_C3 D5, D6; 18_C4 D1, D6) | yes. The mechanism is ours |
| Crawler precedence own → major engines → `*`; "checked before fetch" (CL-689) | chain evaluated one token at a time, at permit minting per hop (17_C3 D3; CT-333) | yes. Departs from RFC 9309's MUST-obey-`*` (CF-187, open; OQ-348). The engine list is our guess |
| "robots.txt controls crawling, not indexing" (CL-689; G1 B12) | Disallow → `robots_disallowed` outcomes, no de-index (17_C3 D4) | yes |
| ExaUser robots "may not apply"; not used for search inclusion (CL-358) | user-named URLs exempt from generic groups; an explicit user-token group honoured; subpages obey `*`; the head and index admit only through the crawler's verdict (20_C6 D6, D7; 17_C3 D3) | yes. Deviates from B1 D10's text (CF-065) |
| Demand grows the index (04_A4 F14) | k-gated aggregates into discovery and refresh (15_C1 D7; 16_C2 D8) | yes |
| Simhash gates re-embedding (CL-060) | one materiality gate shared by the scheduler and re-embedding (16_C2 D4; INV-24) | yes. It extends Exa's use to change-rate estimation |
| Noindex dropped "after it next re-fetches" (CL-069) | the refetch ceiling T_max bounds that clock; noindex detected inline on live fetch goes to RM1 (16_C2 D9; 20_C6 D6) | yes. T_max is not published (OQ-080; G1 B14) |
| EU Contents via EU endpoints (CL-041) | region-local live egress and render pools; no cross-region coalescing (20_C6 D10; 19_C5 D10) | yes |
| Crawler → object store → streaming engine (01_A7 F14/F15) | spool → E1 group commit → `ObservationCommitted` (18_C4 D13; CT-074) | yes |
| Contents handles JS "automatically" (CL-082) | static-first with priced escalation, plus an interactive pool on the live path (19_C5 D1, D12) | yes. "Automatically" is met by escalation, not by rendering everything |
| 2T tracked vs 100B served (CL-315) | registry ≫ fetched set; expiry of never-fetched URLs (15_C1 D9) | yes. Arithmetic, not an Exa mechanism |

**Shape deltas vs HLD v1:** none at the box level. The acquisition band (`Y2` §4.1) holds C1–C6 as drawn. C3 lands as a library inside each cell plus three small shared services (17_C3 D1). HLD v1 draws it as one box ("C3 politeness, robots ≤ 24 h"), which is consistent. HLD v1's "two fetch identities" (`Y2` §12.2) counts actors; 17_C3 adds two reserved image tokens, a wording point only. Number and hop-text deltas are listed in §9.3.

### 4.5 First-principles internals (Q-5): what is ours, not Exa's

Exa discloses none of these, so each is justified from E4 and E5 alone:
- URL identity and normalisation policy (15_C1 D1, D2, D10);
- the exact batched seen-test and three-tier frontier (D3, D4);
- trap budgets (D6) and expiry (D9);
- the threshold scheduler, change model, probes and class plan (16_C2 D1–D6);
- the robots failure ladder's 429 and suspect-body rules, the chain-not-union evaluation, the shared bucket with a user reserve, demand-bound AIMD with a gateway reflex, crawl-delay up to a day, group leases with the CDN exemption, render-view budgets, the identity parameters and the usage-preference mapping (17_C3 D2–D12);
- fencing at egress and `g = (epoch, seq)` (18_C4 D2, D3);
- the destination guard (D5), the DNS tier (D7), caps (D8), the redirect split (D9) and the egress addressing (D11);
- render pricing, interception, isolation, settle and capture (19_C5 D1, D4, D6, D7, D9);
- owner-routed flights, the join and successor rules, deadline prediction, the write-back predicate and the subpage clamp derivation (20_C6 D1–D8).

None trains a model (HD-9). The render posterior, the change-rate estimator and C3's EWMA latency baselines are "scalar fitting = tuning" (Q-38; 17_C3 D6 rejects a learned per-host rate model on this ground).

### 4.6 The C3 contracts, and how they replace the assumed interface (OQ-082 answered)

The first version of this section collected four slightly different interfaces that 16_C2, 18_C4, 19_C5 and 20_C6 had assumed. 17_C3 §12 replaces them with one record (`HostPolicy`, CT-332) and one call (`RobotsVerdict`, CT-333), backed by group leases (CT-334).

**The contracts C3 actually provides** (17_C3 §3; register CT-332…339; all `proposed`):

| Final id | Contract | Shape that matters downstream |
|---|---|---|
| CT-332 | `HostPolicy` (per `host_key`; single writer = the cell's C3 controller) | `policy_epoch` (monotone per host), `owner_epoch`, `valid_until` (60 s); `robots{authority_key, state, robots_obs_id, t_robots, expires_at, ruleset_digest, crawl_delay_s{crawler?, user?}}`; `capacity{cap_rate, burst, cap_concurrency, crawler_rate_max, user_reserve_tokens, user_rate_max, render_view_rate, render_concurrency, subresource_rate, subresource_concurrency}`; `health ∈ {healthy, degraded, backoff, unavailable, blocked}` + `backoff_until`; `groups{ip_group_key?, ip_class ∈ dedicated/shared_hosting/cdn_anycast/unknown, operator_group_key?}`; `cdn_class ∈ none/origin_behind_cdn/static_asset_cdn`; `host_class ∈ default/large/platform`; `limit_reasons[]` |
| CT-333 | `Verdict(identity_id, mode, url@p)` | `mode ∈ {background, subresource, named, subpage, admission}` → `{ALLOW, DISALLOW(rule_id), UNKNOWN, BLOCKED_UNREACHABLE, BLOCKED_SUSPECT}` + `matched_token`, `robots_obs_id`, `policy_version`, `valid_until`. `admission` always evaluates the crawler chain. In-process in the owner cell; read-through RPC for non-owners (third-party subresource hosts, read-region C6), cached to `valid_until` |
| CT-334 | Group-budget lease | `Lease(group_key{kind ∈ ip/operator/subresource_host/user_region}, cell, want) → {tokens, rate, concurrency_slots, lease_id, expires_at ≤ 10 s}`; overshoot bounded by outstanding leased tokens |
| CT-335 | Host readiness | `next_eligible_at(host, class)` from bucket, backoff, robots freshness and group leases. UNKNOWN or BLOCKED robots → not ready for background classes |
| CT-336 | Policy artefacts | `major_engine_tokens`, `cdn_networks`, `platform_operators`, `host_class_ceilings`, `aimd_constants`, `usage_pref_mapping`, `challenge_fingerprints`; the version is recorded in every verdict |
| CT-337 | `UsagePreference` (CT-074 metadata) | `{scope, path_rule?, prefs{train-ai, ai-use, search ∈ y/n/unknown}, raw, vocab_version, source_obs_id}`, combined most-restrictive |
| CT-338 | Identity policy (semantic half of CT-094) | per identity: token, UA, purpose, robots chain, allowed classes, Signature-Agent URL, directory cache and signature TTLs, `ip_ranges_published` |
| CT-339 | Robots sitemap hints | CT-077 candidates with `source = robots_sitemap`; hints only |

**Assumed field → C3 answer** (from 17_C3 §12; status as C3 records it):

| Assumed by | Assumed | C3 answer | Status · conflict |
|---|---|---|---|
| 16_C2 (D3; Register deltas) | `{host_key, ip_group, max_rate, crawl_delay, health, epoch}` | `ip_group` → `groups.ip_group_key`; **`max_rate` → `crawler_rate_max`**; `crawl_delay` → `robots.crawl_delay_s.crawler`; `health` (5 states); **`epoch` → `policy_epoch`**. An IP-group multiplier comes from the group lease rate | satisfied with Δ1 · CF-179 resolved |
| 18_C4 §3, D1, OQ 3 | verdict(identity, url); host rate and concurrency; `ip_rate?`, `ip_concurrency?`; `backoff_until`; crawl-delay; CDN anycast exempt | verdict gains `mode`; `host_rate` → `cap_rate`; `ip_*` → **group lease** (subsumes D1's IP-budget service; adds `operator` groups); CDN exemption confirmed | satisfied with Δ2 · CF-180 resolved |
| 18_C4 CT-C4-04 | "Advisory: C3 decides" | C3 decides, except an immediate **gateway reflex** on 429/503 | differs (Δ3) · CF-181 resolved |
| 18_C4 D4, F1 | removal "ends verification at the edge immediately"; three identities | cache-bounded (≤ ≈ 10 min); four identities | differs (Δ4) · CF-182 resolved |
| 18_C4 §4 | header allow-list | add `Content-Usage` | differs (Δ5) · **CF-183 open** |
| 18_C4 F7 | robots 4xx = allow | 429 → `unreachable_hold`; HTML-200 with no rules → `suspect` | differs (Δ7) · CF-185 resolved |
| 19_C5 §3, D5 | verdict per subresource host; `subresource_capacity`; `cdn_class`; first-party requests charged to the page host's counters | `Verdict(crawler, subresource, url)`; `subresource_rate/concurrency`; `cdn_class` (3 values); first-party **admitted by `render_view_rate`** + per-render concurrency, still counted | differs (Δ6) · CF-184 resolved |
| 20_C6 §3, D6 cond. 6, D7 | verdicts per identity and mode; host rate and concurrency; reserved user share; backoff; crawler verdict for head admission; no wait on robots for named URLs | modes `named`, `subpage`, `admission`; `user_reserve_tokens` + `user_rate_max`; the user fetcher never fetches robots (the crawler does, for every identity) | satisfied |
| 20_C6 N9–N10, D8 | `per_host_max_rate` = 1/s for the subpage clamp | r₀ = 1/s kept as a starting value; `user_rate_max` varies and is lower on crawl-delayed hosts | differs (Δ8) · CF-186 resolved (but see Y3-X12) |
| 20_C6 D10 | leased per-host user sub-budgets; 25% floor on partition | CT-334 kind `user_region`; floor unchanged | satisfied |
| B2 worksheet | `per_host_max_rate` = 1 | kept as r₀; ceilings and AIMD constants are new PROPOSED rows | satisfied, extended |
| 15_C1 §3 | `Sitemap:` records | CT-339 | satisfied |

**What the first version of this section flagged, now answered:**
- *Four different field sets* (Y3-X6): one record serves all four (17_C3 §12). X2 ratifies Δ1–Δ8.
- *Who owns the cross-vbucket IP-group budget* (OQ-079): C3, through the group-budget lease service (17_C3 D8).
- *How the user token's verdicts are cached separately from the crawler's*: they are not cached separately. One compiled snapshot per authority serves every identity, and the chain is selected at evaluation time by `(identity, mode)` (17_C3 D2, D3).

**What remains open after C3:** CF-183 (C4's header allow-list), CF-187 (precedence vs RFC; OQ-348), and the cross-note items Y3-X3, Y3-X10…X14 in §9.3.

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced by the stream (all `proposed`; X2 ratifies)

| Final id | Name | Producer → consumers | Key semantics | Note |
|---|---|---|---|---|
| CT-077 | `UrlCandidate` | D1, C5, C1 pollers, push, bootstrap, partner, KE, demand → C1 | provenance, hints, public scope only; at-least-once, idempotent | 15_C1 CT-C1-01 |
| CT-078 | URL registry + change feed | C1 → C2, C3, C4, D2/D3, E5, K2 | field-level single writers; outcomes in `g` order | CT-C1-02 |
| CT-079 | `GetReady` + checkout TTL (120 s) | C1 → C4 (C3 readiness) | at-least-once dispatch; once via `g` | CT-C1-03 |
| CT-080 | Alias / equivalence edges | C1 → D2/D3, G5, Contents lookup, E5, C2 | revocable except `policy_migration` | CT-C1-04 |
| CT-081 | Normalisation policy artefact | C1 → gateway coalescing, C6, C4, D1, I3 | one implementation; `p` pinned per release | CT-C1-05 |
| CT-082 | Host/domain discovery record | C1 → C2, C3, D3, K2 | D3 yield feedback | CT-C1-06 |
| CT-083 | Owner push intake (extension tier C1) | site owners → C1 | IndexNow-shaped; verified hints; off by default | CT-C1-07 |
| CT-084 | Schedule fields | C2 → C1, C4, K2 | single writer; `sched_gen` + `owner_epoch` | 16_C2 CT-C2-01 |
| CT-085 | Change-and-value model | C2 → D3, K1, K2, F-stream | Δ̂, µ̂, signal reliability | CT-C2-02 |
| CT-086 | `RecrawlRequest` | K3, F, K1, D3, C1 → C2 | idempotent; per-class admission; coalescing | CT-C2-03 |
| CT-087 | Budget plan + class ledger | C2 → C4, C1, K2, K4 | floors, ceilings, floating pool; forward-only | CT-C2-04 |
| CT-088 | `ServedDocAggregate` (refines CT-018) | H2/H5 → C2, D3, K1 | ZDR and pinned excluded; k-gated; daily per region | CT-C2-05 |
| CT-089 | `crawl_class`, `sched_reason`, `lane_hint` | C2 → C4, E4, K2 | on CT-079 items and CT-074 metadata | CT-C2-06 |
| CT-332 | `HostPolicy` | C3 → C2, C4, C5, C6, K2 | per host: robots state, capacity, health, groups; monotone `policy_epoch`; `valid_until` 60 s; supersedes the four assumed shapes (§4.6) | 17_C3 CT-C3-01 |
| CT-333 | `RobotsVerdict` | C3 → C4 controller, C6 admission, C5, C1 | `Verdict(identity, mode, url)` with provenance | CT-C3-02 |
| CT-334 | Group-budget lease | C3 service → gateways (home and read regions) | kinds ip / operator / subresource_host / user_region; ≤ 10 s | CT-C3-03 |
| CT-335 | Host readiness | C3 → C1 workbench, C4 controller | eligible time per host and class | CT-C3-04 |
| CT-336 | Policy artefacts | C3 / K3 / K2 → all cells | engine tokens, CDN networks, operators, ceilings, AIMD constants, usage mapping | CT-C3-05 |
| CT-337 | `UsagePreference` | C3 → D3, K3, H5/I1, B3 | on CT-074 metadata; most-restrictive; mapping applied at serving time | CT-C3-06 |
| CT-338 | Identity policy | C3 → C4, public pages, K3 | semantic half of CT-094; four identities | CT-C3-07 |
| CT-339 | Robots sitemap hints | C3 → C1 | CT-077 with `source = robots_sitemap` | CT-C3-08 |
| CT-090 | Fetch permit | controller / C6 → gateway | single-use, epoch-fenced, identity-bound | 18_C4 CT-C4-01 |
| CT-091 | Gateway fetch API | gateway → controller, C6, C5 | per-request admission, guard, caps, redirect rules per class | CT-C4-02 |
| CT-092 | `FetchOutcome` | C4 → E1 (producer side of CT-074) | one per checkout; dedup `(url_key, profile, g)`; ack after commit | CT-C4-03 |
| CT-093 | Host/address feedback | C4 → C3, C2, K2 | per-host signal classes; `Retry-After` | CT-C4-04 |
| CT-094 | Identity registry + public artefacts | C4/K3 → gateway, public | key directories, ranges, rDNS; versioned signature profile | CT-C4-05 |
| CT-095 | Attempt log | C4 → K2, K4, C3 | every network attempt (not observations) | CT-C4-06 |
| CT-096 | vbucket assignment table | coordinator → cells, C1, C6, gateways | monotone epochs, `quiet_until` | CT-C4-07 |
| CT-097 | `RenderRequest` | C5, C1/C2, C6, K1, D3 → render queues | idempotent; deadline; owner and reason | 19_C5 CT-C5-01 |
| CT-098 | `RenderGrant` | cell controller → agent → gateway | epoch-fenced; 150 requests / 8 MiB caps | CT-C5-02 |
| CT-099 | `RenderOutcome` | C5 → E1 (CT-074) | one observation; `render_mode = rendered`; `t_render` | CT-C5-03 |
| CT-100 | Render policy per host template | C5 → C2 (`r_i`), C6, K2 | posterior, policy, service time | CT-C5-04 |
| CT-101 | Paired comparison record | C5/D1 → K1, C1 | gain metrics; link delta | CT-C5-05 |
| CT-102 | Render budget ledger | C5 → C2, J1/C6, K4 | reserve then settle in browser-seconds | CT-C5-06 |
| CT-103 | Render capacity/latency record | C5 → C6, C2, K2 | free slots, queue age, p50/p75, every 5 s | CT-C5-07 |
| CT-104 | `Resolve` | C6 → Contents front, H2 `LiveFetch`, I4 | per-URL compat source, origin, `observedAt`, notices; never re-ranks | 20_C6 CT-C6-01 |
| CT-105 | Flight protocol | fronts → owner shard | JoinOrStart/Release; streamed states | CT-C6-02 |
| CT-106 | Head-admission record | C6 → E1 heads, docs pipeline, C1, K2 | `shared_head`, `index_eligible`, reasons | CT-C6-03 |
| CT-107 | Live-fetch signals | C6 → C2, C1 gate, K2 | stale miss, live changed; ZDR/pinned excluded; k-gated | CT-C6-04 |
| CT-108 | Live quota config | J1/J2 → C6 | per-team rate, burst, in-flight cap | CT-C6-05 |

**Refined by 17_C3 inside the stream** (register "refined by" notes; the producing notes are unchanged):
- CT-092 `FetchOutcome`: adds `robots_unreachable_hold`, `host_backoff` and `group_budget_wait` (not network attempts; counted); every admitted permit carries `(robots_obs_id, policy_version, policy_epoch)` into the observation (17_C3 D12; INV-167).
- CT-093 host/address feedback: gains the immediate gateway reflex on 429/503 (Δ3; CF-181).
- CT-094 identity registry: gains `directory_cache_max_age_s` (300) and `directory_sig_ttl_s` (24 h) and four identities; CT-338 is its semantic half (Δ4).
- CT-098 `RenderGrant`: gains `render_view_token` and the first-party concurrency cap (Δ6).
- CT-077 `UrlCandidate`: gains `source = robots_sitemap` (CT-339).

**Consumed or refined:**
- CT-018 demand feed: refined by CT-088, plus C1's `DemandGap` and `RequestedUrlAggregate`.
- CT-074 `ObservationCommitted`:
  - outcome classes without payload (18_C4 D10);
  - `render_mode`, `t_render` (CT-099);
  - the admission record (CT-106);
  - user-fetch dedup `(url_key, profile, flight_id)` (CF-066).
- CT-071 deny set: mirrored into `suppressed`/`do_not_fetch` (15_C1 D9); checked at admission and response by C6 (20_C6 D3); `do_not_fetch` blocks readiness for every identity before any verdict (17_C3 REQ-C3-20). 17_C3 D11 adds a suppression basis `usage_pref` (for `search=n`).
- CT-073 change feeds: links and projections from D1.
- CT-017 version index: keyed on `url_key` (15_C1 D9).
- CT-029 `/contents`: the B1 D10 state machine that C6 implements.

### 5.2 Invariants

**Confirmed with a mechanism by the stream:** INV-1 (every outcome, validation, render and live fetch is an immutable observation), INV-2 (versioned normaliser and change definition; renders excluded by construction), INV-4 (suppression mirrored, never re-admitted, checked before any browser or tier), INV-5 (source class, schedule reason and admission reasons answer "why"), INV-6 (every attempt, poll, subresource, render and flight charged to an owner), INV-7 (registered clocks; new `t_disc`, `t_due`, `t_signal`; `t_fetch` stamped only within 1 s of true time), INV-8 (typed outcomes for every cap, skip and shed), INV-10 (region-scoped aggregates, egress and pools), INV-11 (one primary representation per result), INV-12 (forward-only epochs, schedule fencing, policy pointer), INV-13 (`g`-ordered outcome apply), INV-16 (min/max/OR/union merges; dedup keys), INV-24 (one materiality gate for the scheduler and re-embedding).

**17_C3 confirms for politeness** (17_C3 §9): INV-1 (robots fetches are observations), INV-4 (`do_not_fetch` at readiness; new basis `usage_pref`), INV-6 (every class, render and subresource charged to a host or group budget), INV-7 (`t_robots`, `robots_expires_at`; `backoff_until` on the monotonic clock), INV-8 (`robots_disallowed`, `host_backoff`, `group_budget_wait`, `blocked` typed), INV-10 (leased read-region user sub-budgets; robots replication carries no tenant data), INV-12 (`policy_epoch` monotone), INV-26 (blocked URLs stay recorded), INV-29 (blocked or unavailable hosts are counted reasons), INV-31, INV-32 and INV-37 (verdicts per hop, per-identity chains, never evade).

**New from this stream (candidates, X2 to ratify):**

| Id | Statement (short) | Owner | Enforced by |
|---|---|---|---|
| INV-26 | No silent URL loss: recorded or counted under a named reason | 15_C1 | exact seen-test; deferral tiers |
| INV-27 | Policy-versioned URL identity; equivalences are reversible edges | 15_C1 | CT-081; alias edges |
| INV-28 | Budget conservation per class and window; floors hold while work is due | 16_C2 | CT-087 |
| INV-29 | Bounded staleness: re-observed within T_max(tier) or a counted reason | 16_C2 | hygiene class; audit |
| INV-30 | Aggregate-only demand; one tenant's influence bounded | 16_C2 | CT-088 k-gate; 16× cap |
| INV-31 | Fenced, per-request, single-gateway egress | 18_C4 | CT-090, CT-096 |
| INV-32 | Identity bound at egress | 18_C4 | CT-094; gateway signing |
| INV-33 | Every connected address validated and pinned, every hop and fallback | 18_C4 | destination guard |
| INV-34 | Fail-closed renderer egress | 19_C5 | interception + no route |
| INV-35 | A render is an observation, not a derivation | 19_C5 | CT-099 |
| INV-36 | Renders reserved before start; volume set by Λ_render | 19_C5 | CT-102 |
| INV-37 | Honest identity; no render to work around a challenge or 402 | 19_C5 | D11 posture |
| INV-38 | One flight per (key, owner); ≤ 1 successor per failure episode | 20_C6 | owner-routed flights |
| INV-39 | `0` ⇒ `t_fetch ≥ t_req − 60 s`; `-1` never fetches | 20_C6 | join predicate; resolution order |
| INV-40 | Gated write-back: head via the predicate, index via independent tracking or C1's gate | 20_C6 | CT-106 |
| INV-165 | Politeness bound: load on every host and host group ≤ its budget summed across identities and classes; degraded overshoot stated (see Y3-X10 on renders) | 17_C3 | shared bucket + outstanding cap; CT-334 leases |
| INV-166 | Fail-closed robots for automation: UNKNOWN never admits a background, subresource or subpage fetch; verdict at every hop | 17_C3 | CT-333 at permit minting |
| INV-167 | Verdict provenance: every observation from an admitted fetch records `robots_obs_id`, `policy_version`, `policy_epoch` (refines INV-5) | 17_C3 | permit → CT-092 → CT-074 |
| INV-168 | Monotone-down signals: feedback and stale policy only lower rates; only the C3 controller raises | 17_C3 | gateway reflex; freeze-then-clamp |

---

## 6. Numbers (the capacity rows this stream owns)

All values are at the B2 design point unless marked (`docs/design/capacity/`; Q-23). Populations are never ratioed against one another (REQ-A7-05).

### 6.1 Populations and rates

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Tracked URLs | 2×10¹² | URLs tracked (not fetched, not served) | E1 anchor | `tracked_urls`; CL-315 |
| Served docs | 10¹¹ | documents (T0 2×10⁹ / T1 8×10⁹ / T2 9×10¹⁰) | E1 total, E5 split | `served_docs`, `served_t0…t2` |
| Fetch attempts | 9.55×10⁹/day = 110,574/s; peak 143,746/s | network attempts incl. retries and hops | E5 | `attempts_per_day`, `attempts_per_s_peak` |
| Successful fetches | 7.64×10⁹/day = 88,459/s: 5.14×10⁹ refresh + 2.5×10⁹ discovery | successes | E5 | `success_per_day`, `refresh_per_day`, `discovery_fetch_per_day` |
| Daily full refresh, for contrast | 1.45M attempts/s; one sweep every ≈ 13 days | attempts | E5 | `daily_full_refresh_attempts_per_s`, `sweep_days` |
| Link occurrences | ≈ 3.46×10⁶/s mean; 4.5×10⁶/s peak | links from non-identical fetches (49/page median) | E5 on E4 | 15_C1 N2 |
| Exact lookups after LRU | ≈ 3.5×10⁵/s | key-index probes | E5 on E4 | 15_C1 N4 |
| New tracked URLs | ≈ 9.9×10⁹/day | inserts (order of magnitude; E5 over E1) | E5 | 15_C1 N6; OQ-075 |
| Share of new URLs fetchable on day one | ≤ 25% | new URLs vs the discovery budget | E5 | 15_C1 N8 |
| Never-fetched accrual without expiry | ≈ 2.7×10¹²/year | URLs | E5 | 15_C1 N9 |
| Renders | 9.17×10⁸/day = 10,615/s; 12% of successes | background renders | E5 | `rendered_per_day`, `render_fraction` |
| Subresource attempts | 9.9×10⁵ / 7.2×10⁵ / 4.2×10⁵ per s (none / cache / cache + blocklist + cap) | gateway attempts from renders | E5 on measured | 19_C5 N17 |
| Live fetches | 1,090/s mean; ≈ 2,725/s peak; 5,450 concurrent at peak | user-identity fetches | E5 | `live_fetch_per_s`; 20_C6 N1 |
| Live share of fetching | 1.0% mean, 1.9% peak | of fetch attempts | E5 | 20_C6 N2; CL-362 |
| Write-back observations | ≈ 8.0×10⁷/day | live observations (≈ 1% of `obs_rows_per_day`) | E5 | 20_C6 N7 |
| Demand events | ≈ 3.0×10⁹/day → ≈ 10⁹ aggregate rows/day | served impressions and reads | E5 | 16_C2 N11 |
| Authorities touched per day | 5×10⁷ | distinct `(scheme, host, port)` | hypothetical (between 41.2M hosts per open crawl and `host_rows` 3×10⁸) | 17_C3 N1 |
| Robots fetches | ≈ 579/s ≈ 0.52% of `attempts_per_s`; bound ≈ 3,472/s ≈ 3.1% | robots fetches, not page attempts | E5 on N1 | 17_C3 N2, N3; CL-699 |
| Robots bytes | ≈ 100 GB/day ≈ 0.014% of fetch bytes | transfer (2 KB mean, hypothetical) | hypothetical | 17_C3 N4 |
| Feedback events | ≤ 10⁵/s fleet; ≈ 6,700/s per node | CT-093 host windows (10 s) | E5 | 17_C3 N8 |
| Starting host rate | r₀ = 1 fetch/s, burst 2, 2 outstanding; ≥ 110,574 active hosts | per host, all identities | E5 (B2 hypothetical, kept) | `per_host_max_rate`, `active_hosts_min`; 17_C3 D5 |
| A large host's demand | 16.5/s (10⁷ docs weekly); 115.7/s (daily) | one host | E5 | 17_C3 N9 |
| AIMD ramp 1 → 20 fetch/s | 190 min | one demand-bound host | E5 on PROPOSED constants | 17_C3 N10 |
| Concurrency for a rate | 31 at 20/s and p90 1.5 s (`⌈r × p90⌉ + 1`) | per host | E5 (Little's law) | 17_C3 N12 |
| Shared-hosting address at default host rate | 5,000/s from 5,000 domains → group budget 10/s | one non-CDN address | E5 | 17_C3 N15, D8 |
| First-party requests per render | ≈ 24 (≈ 40 allowed × 59% first party) → ≈ 24 s at 1/s | one render | hypothetical | 17_C3 N11 |

### 6.2 State and fleet sizing

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Cold registry | 120 TB (60 B/URL) | E5 | `frontier_cold_bytes` |
| Exact URL-seen key index | **48 TB per copy** (24 B/URL) → KV total 121.9 TB/copy, **18 NVMe nodes** (B2 had 12) | E5 | 15_C1 N10; CF-052 |
| Hot due set | 6.69×10¹⁰ URLs, 13.4 TB | E5 | `frontier_hot_urls`, `frontier_hot_bytes` |
| Bloom at 1% FPR | 2.40 TB (accelerator only) | E5 | `bloom_bytes` |
| Workbench | ≈ 3.6 GB for ~10⁶ hosts | E5 | 15_C1 N13 |
| Per vbucket (V = 4,096) | 4.9×10⁸ URLs; 29 GB cold; 11.7 GB index; ≈ 27 attempts/s | E5 | 15_C1 N11 |
| Schedule + estimator state | 48 B/doc → 4.8 TB per copy (inside the 64 B feature row) | E5 | 16_C2 N5 |
| Fresh-lane headroom | 5% = 5,529 attempts/s | PROPOSED | 16_C2 N6 |
| Hygiene ceiling cost | T2 at 120 d = 7.5×10⁸/day = 37.5% of T2's envelope | E5 | 16_C2 N8 |
| Staleness-at-serve audit | ≈ 10⁵ fetches/day | E5 | 16_C2 N13 |
| Fetch nodes | **15 provisioned** (N+1 per zone over 3 zones) vs B2's 11-node floor; ≈ 9,583 attempts/s and 5.6 Gbit/s per node at peak | E5 | 18_C4 N8 |
| Concurrent connections at peak | 146,471 (at 1.0 s latency; doubles at 2 s) | E5 | `fetch_concurrency_peak`; RK-053 |
| Inbound bandwidth | 65.1 Gbit/s mean, 84.6 peak; 703 TB/day | E5 on E4 | `fetch_gbps` |
| DNS worst case | 2.9×10⁵ queries/s | E5 | 18_C4 N10 |
| Managed NAT avoided | ≈ $0.96M/month (≈ 14× the fetch fleet's compute) | E5 on E4 price | 18_C4 N5, N6; CL-341 |
| Handover quiet period | ≈ 33 s (3 s view + 30 s max fetch) | PROPOSED | 18_C4 N16 |
| Render cost | $37 per 10⁶ renders ≈ **115×** a page attempt | E5 | 19_C5 N1, N2 |
| Render fleet | B2: 166 nodes (6 s, 0.5 GiB). C5 measured: 3.46 s mean, ≈ 0.6 GiB → **115 nodes**, $0.72M/month; provision at 6 s until K2 measures | E5 on measured | 19_C5 N10, N12, N14; CF-063 |
| Managed browsers instead | ≈ $4.65M/month (4.5× self-run); v0 ≈ $156/month | E5 on E4 price | 19_C5 N24 |
| Rendered DOM storage | ≈ 11.8 PB over 180 days; screenshots always would be ≈ 54 PB | E5 on measured | 19_C5 N21, N22 |
| Cross-zone transfer if renders were not zone-local | ≈ $223k/month | E5 on E4 price | 19_C5 N23 |
| Live recent-live tier | ≈ 22 GB fleet-wide at peak (≈ 1.3 GB per cell) | E5 on a hypothetical ratio | 20_C6 N5 |
| Hot-URL coalescing | 20 req/s for one `0` URL → 1 fetch per 60 s (a 1,200× cut) | E5 | 20_C6 N8 |
| Live subpages per host | ≈ 10 at T = 10 s and a 1 fetch/s *user* rate (20_C6's assumption; lower under C3's `user_rate_max`, see Y3-X12) | E5 | 20_C6 N10; CF-186 |
| Compiled robots cache | ≈ 50 GB fleet; ≈ 3.3 GB RAM per node (1 KB per authority ÷ 15 nodes) | hypothetical size | 17_C3 N5 |
| HostPolicy records | ≈ 256 MB hot (10⁶ workbench hosts × 256 B); ≈ 77 GB cold, inside `host_feature_bytes` | E5 | 17_C3 N6, N7 |
| Group-budget service | ≈ 10⁵ hot groups at most; ≤ ≈ 10⁴ lease RPCs/s fleet-wide | hypothetical / E5 | 17_C3 §4, D8 |
| Failover robots budget | ≤ 2% of a cell's attempts | PROPOSED | 17_C3 D12 |
| Key kill window | ≤ ≈ 10 min (verifier cache 300 s + request signature 300 s) | E2 + E4 | 17_C3 N13 |
| Robots stop after a Disallow | ≤ 24 h + one dispatch cycle | E4 | 17_C3 N14 |

### 6.3 Proposed worksheet rows (for B2/X1)

- **15_C1:** `url_index_bytes_per_url` = 24 (CF-052). Polls counted inside the discovery budget, ≈ 5% (CF-053, resolved).
- **16_C2:** `fresh_headroom_share` 0.05 · `probe_share` 0.02 · `audit_fetch_per_day` 10⁵ · `hygiene_max_days_t0/t1/t2` 3/21/120 · `sched_state_bytes_per_doc` 48 · `served_doc_agg_rows_per_day` 10⁹ · `lr1_target_p50_s` / `p99_s` 120 / 900.
- **17_C3:** `robots_authorities_per_day` 5×10⁷ (hypothetical) → `robots_fetch_per_s` ≈ 579 · `robots_transfer_bytes` 2,000 and `robots_compiled_bytes` 1,000 (hypothetical) · `host_policy_bytes` 256 · `host_rate_ceiling_default/large/platform` 4/20/200 · `aimd_increase_per_min` 0.1, `aimd_decrease_factor` 0.5, `latency_decrease_factor` 0.75 · `render_view_rate_default` 0.2, `render_first_party_concurrency` 6, `render_first_party_requests` 24 (hypothetical) · `shared_hosting_domain_threshold` 20, `group_rate_shared_hosting` 10, `group_rate_operator` 200 · `directory_cache_max_age_s` 300 (E2), `directory_sig_ttl_s` 86,400. All rate constants are PROPOSED (OQ-351).
- **18_C4:** `fetch_nodes_provisioned` 15 · `attempts_per_success` anchor 1.30 (E4) · `dns_qps_peak_worst` 2.9×10⁵ · `nat_cost_avoided_usd_month` 9.6×10⁵ · `outcome_rows_nopayload_per_day` ≤ 1.91×10⁹ (CF-058) · `pdf_mean_bytes` (unmeasured).
- **19_C5:**
  - `render_service_s` 6 → 3.5 for planning, with provisioning held at 6;
  - `render_ctx_mem_gib` 0.5 → 0.6;
  - new `render_net_requests` 93, `subresource_attempts_per_s` (CF-060), `rendered_dom_bytes` 71,400 and `render_screenshot_sample` 0.001.
- **20_C6:** `subpage_req_fraction` 0.02 · `subpages_per_req` 10 · `subpage_cache_hit` 0.5 · `live_render_fraction` 0.12 · `recent_live_window_s` 60 · `live_raw_decoded_bytes` 130,000 · `live_quota_rate_default` 50 / `burst` 500 · `contents_cache_hit_secondary` (RK-066).

### 6.4 The numbers K2 must measure first (they move fleets)

| Number | Why it matters | Source |
|---|---|---|
| `fetch_latency_s` | at 2 s the fleet becomes connection-bound (≈ 2.9×10⁵ connections) | 18_C4 §1; RK-053 |
| subresource attempts per render, and per-attempt gateway CPU | adds 7–41 gateway nodes | 19_C5 N17, N18; OQ-090 |
| render service time, memory and bytes on the real mix | 115 vs 166 nodes; bytes may exceed static fetch bytes | 19_C5 OQ 4, 9; OQ-093, OQ-096 |
| the Δ distribution per tier | sets N3/N8 and every threshold | 16_C2 OQ 7; OQ-084 |
| links per page (mean), LRU discard rate | the seen-test rate | 15_C1 Sensitivity; REQ-C1-15 |
| coalescing join distribution per URL | the value of coalescing is in the tail, not the mean | 20_C6 Sensitivity; REQ-C6-19 |
| `contents_cache_hit` by region | at 70% instead of 85%, live fetches rise to 1,690/s | 20_C6 Sensitivity; RK-066 |
| per-host error response vs rate (AIMD constants, class ceilings) | lowering r₀ to 1 per 3 s triples active hosts to ≥ 3.3×10⁵ and lengthens T0 refresh on mid-sized hosts | 17_C3 Sensitivity, OQ 4; OQ-351; REQ-C3-24 |
| distinct authorities touched per day | the only input that moves robots load (0.5% → 3.1%) | 17_C3 Sensitivity |

---

## 7. Failure modes & drills

The six notes define about 67 drills. They group into eight classes. Drill ids are the notes' own. **18_C4 and 19_C5 both number theirs FD-1…FD-11, and 17_C3 numbers its FD-1…FD-12**, so this table prefixes them `C3-`, `C4-` and `C5-` (an id clash for X2, §9.3 Y3-X7).

| Class | Representative drill | Inject → detect → recover | Invariant kept |
|---|---|---|---|
| **Silent loss and identity** | C1-F2 filter saturation; C1-F3 bad learned rule; C1-F4 normaliser regression; C1-F9 PSL split | 3× filter overload → FPR > 3% → rebuild filters, exact checks absorb it. A rule strips `?id=` → digest disagreement → revoke. p+1 lowercases paths → dry-run fan-in spike → abort | INV-26, INV-27, INV-12 |
| **Traps and floods** | C1-F1 calendar trap; C1-F6 push flood; C1-F8 link storm (10⁹-URL sitemap); C6 subpage trap (20_C6 D8) | growth > G with yield < Y → quarantine into backoff tiers; scope rules reject off-host entries; `B_d` caps admissions; the durable log drains | INV-26, INV-6 |
| **Budget and scheduling** | C2-F1 news surge; C2-F2 fleet loss −50%; C2-F3 controller oscillation; C2-F5 lastmod flood; C2-F8 floor breach; C2-F9 saturated estimator; C2-F11 extractor release | headroom → borrow discovery → borrow T2, floors hold; Λ clamps and hysteresis; precision collapse drives β → 0; probes at a/4; version-mismatch samples skipped (no fake change wave) | INV-28, INV-29, INV-2, INV-5 |
| **Demand and privacy** | C1-F7 capability-URL leak; C2-F6 demand inflation; C2-F7 demand-feed outage; FD-C6-9 ZDR canary; FD-C6-3 challenge page vs a good head | k-gate holds the row; fail static, decay to prior; ZDR canary absent from history, heads, signals and logs; quality gate keeps the head unchanged | INV-30, INV-40, INV-4 |
| **Ownership and fencing** | C1-F5 vbucket owner loss; C2-F10 zombie owner; C4-FD-1 partition with internet; C4-FD-2 15 s pause; C1-F10 late outcome reorder; FD-C6-6 owner cell crash with 300 flights | lease expiry → a higher epoch rebuilds the hot set from a 29 GB registry slice and replays the log; the gateway self-fences at 3 s; the new owner sends after Q; stale writes are no-ops; joiners get stale fallback or timeout | INV-12, INV-13, INV-16, INV-31, INV-38 |
| **Egress safety and identity** | C4-FD-3 SSRF corpus; C5-FD-3 renderer escape fixtures; C5-FD-4 exploit simulation; C4-FD-8 key leak; C4-FD-9 wrong identity; C4-FD-10 clock skew | every SSRF case refused with an empty firewall log; no route from browser VMs; key removed from the directory (300 s expiry); identity–class check rejects; the gateway stops stamping past 1 s skew | INV-33, INV-34, INV-32, INV-7 |
| **Politeness and owner controls** | C3-FD-1 robots 503 on a top host for 6 h; C3-FD-2 robots 200 with an HTML login page; C3-FD-3 own `Disallow /` + `Googlebot Allow /`; C3-FD-4 5,000 domains on one non-CDN address; C3-FD-5 a CDN challenges every crawler request; C3-FD-6 429 with `Retry-After: 31536000`; C3-FD-7 C3 controller stall; C3-FD-8 key leak; C3-FD-9 matcher regression to union semantics; C3-FD-10 cell failover; C3-FD-11 `Crawl-delay: 3600` on a T0 host; C3-FD-12 group-budget service partition | background stops at once, user-named continues, nothing marked gone; last good copy, else ALLOW at r₀ with a flag; DISALLOW for the crawler; group budget 10/s, overshoot ≤ leases; `blocked`, hourly probes, K3 queue, no identity or address change; pause clamped to 24 h then one probe; freeze 60 s, clamp to r₀ at 10 min; verification ends ≤ ≈ 10 min; differential replay lists affected fetches (`policy_error` basis); re-fetch ≤ 2% of the cell's attempts; 24 background fetches/day while live fetch is served; last lease, then 1 outstanding per group | INV-165, INV-166, INV-167, INV-168, INV-32, INV-37 |
| **Resource and dependency faults** | C4-FD-4 gzip bomb / slow body; C4-FD-5 resolver outage; C4-FD-6 CDN port exhaustion; C4-FD-7 E1 committer stall; C5-FD-1 leak; C5-FD-2 never-settling page; C5-FD-5 CDN challenges all renders; C5-FD-6 Λ_render too low; C5-FD-9 zone pool lost; FD-C6-2 slow origin behind 30 joiners; FD-C6-7 ten URLs on one host; FD-C6-8 home partition; FD-C6-11 deny replica lag; FD-C6-12 one tenant floods a host | ratio guard; serve-stale and zone failover; widen the source spread; backpressure, then no permits; recycle at 50 renders; 10 s cap; template `never` and static served; expired items released; ≤ 1 successor; fail fast at admission; 25% floor; fail closed past `D_max`; DRR | INV-8, INV-6, INV-1, INV-36, INV-37, INV-10, INV-4 |

**Four representative drills** (one per discriminator):
1. **Split brain at the edge** (C4-FD-1): "the origin can't check your token".
2. **Hot URL with `maxAgeHours: 0` behind a slow origin** (FD-C6-1 + FD-C6-2): one flight, a shared failure, one successor.
3. **Calendar trap / link storm** (C1-F1, C1-F8): budgets and deferral, not caps and deletion.
4. **A CDN starts challenging every crawler request** (C3-FD-5, with C5-FD-5): hosts go `blocked` with hourly static probes and K3 outreach under the signed identity. Never rotate addresses or fingerprints (INV-37, INV-168; 17_C3).

---

## 8. Summary and misreadings

### 8.1 In brief: the crawler for an AI search engine

> Three numbers set the design. We track about two trillion URLs but serve a hundred billion pages, so most of the frontier is never fetched, and discovery is a selection problem. The budget is about a hundred thousand fetch attempts a second, while a daily refresh of the served set would need one and a half million, so refresh is an allocation problem too. And every changed page we parse emits about fifty links, about three and a half million link occurrences a second, so the seen-test can't be an RPC per link.
>
> Everything is partitioned by registrable domain into a few thousand buckets, and one cell owns each bucket end to end. That one choice makes per-site politeness, background-versus-user accounting and live-fetch coalescing local and exact. The frontier keys each URL by a 128-bit hash of a conservatively normalised URL under a versioned policy. Redirects and canonicals become reversible alias edges. The seen-test is exact and batched per bucket, and a Bloom filter only says 'definitely new'. Traps are a budget: each domain gets a new-URL allowance scaled by independent in-links and observed yield, and anything over it is deferred, never deleted.
>
> The scheduler gives each page its own interval from how much it's used and how fast it changes, using the known threshold optimum, with a separate price for host capacity and for rendering. That optimum starves fast changers, so every served page still gets re-observed within a ceiling, because removal happens on re-fetch. Sitemaps and feeds are noisy hints with learned trust.
>
> Politeness is a per-host budget that the crawler and the user fetcher share, because the server sees the sum. It is a token bucket plus a cap on outstanding requests, starting at one fetch a second. The user gets a reserved token, so a live fetch never waits behind background work, but never more than half the rate. The rate is AIMD: the gateway halves it and honours Retry-After the moment it sees a 429 or 503, and it climbs slowly, and only when the scheduler actually wants more from that host. Robots is one cached file per scheme, host and port, never more than a day old. A 429 on robots is not 'allow everything'. For the crawler we evaluate own group, then the major engines' groups, then star, as a chain, not a union. Disallow stops crawling but doesn't de-index.
>
> Each cell's egress gateway is the only HTTP client. It checks a single-use, epoch-fenced permit per request, runs an SSRF guard that resolves, unmaps, checks, pins and re-checks every hop, and signs every request with the crawler's or the user's identity. Rendering is a priced escalation, about 12% of fetches. The browser has no network: every request it makes goes through the same gateway, and anything else fails closed. Live fetch for the Contents API is routed to the same owner cell. Concurrent requests for one URL share one fetch, deadlines are checked before queueing, and the result becomes an observation that reaches the shared cache only through the crawler's own gates, never the index on one tenant's say-so.

**Sources:** 15_C1; 16_C2; 17_C3; 18_C4; 19_C5; 20_C6. The numbers are in §6.

### 8.2 *(omitted from the public edition)*

### 8.3 *(omitted from the public edition)*

### 8.4 *(omitted from the public edition)*

### 8.5 Misreadings to avoid

1. "Dedupe URLs with a Bloom filter": false positives drop URLs forever (15_C1).
2. "We crawl 2 trillion pages": 2×10¹² is tracked URLs; served pages, attempts and history rows are other populations (15_C1; 18_C4).
3. "Sort the query parameters, it's standard" / "rel=canonical is the identity": both risk irreversible merges or treat a hint as truth (15_C1).
4. "Recrawl the most-changed pages most often": the optimum penalises pages that change too fast (16_C2).
5. "Exa refreshes everything every minute": a 2025 statement with no denominator; ≈ 3 min is crawl → retrievable, a different clock (CF-013).
6. "Leases prevent split brain": they stop stale writes at storage, not stale fetches (18_C4).
7. "HTTP/2 lets us send 100 requests per site": the stream limit is not a politeness budget (18_C4).
8. "Rotate IPs when blocked" / "use a stealth plugin": that is evasion (18_C4; 19_C5).
9. "Wait for network idle" / "incognito isolates tenants" (19_C5).
10. "Renders are 12% of fetches, so 12% of gateway load": by request count they are several times the page load (19_C5).
11. "`maxAgeHours: 0` means under 60 s old when you get it": it means fetched no earlier than 60 s before your request arrived (20_C6).
12. "Coalesce with a lock and a timeout": the timeout releases everyone to the origin at the worst moment (20_C6 F8).
13. "A 4xx robots means allow, so a 429 does too": that is the RFC's letter but the wrong behaviour (17_C3).
14. "We pass all the bot names to the robots library": a multi-agent query is a union (17_C3 F11).
15. "Disallow removes pages from the index": robots controls crawling, not indexing (CL-689; G1 B12).
16. "Removing the key revokes it immediately": there is no revocation, only cache expiry (17_C3 F9).
17. "Hosts" and "authorities" are different populations (`http` and `https` differ), and robots fetches are not page attempts (17_C3).
18. **Product names instead of mechanisms** (Q-7): the spec says "a partitioned LSM-shaped key index", "a per-cell egress gateway that is the HTTP client", "protocol-level request interception", "single-flight at the object's owner" and "edge verifiers check Web Bot Auth signatures against our per-identity key directory" instead of product names (15_C1, 17_C3, 18_C4, 19_C5, 20_C6).

---

## 9. Open questions & risks

### 9.1 Open questions (registered)

| Id | Question | Resolver | Operator? |
|---|---|---|---|
| OQ-082 | The C3 interface, assumed by C2, C4, C5 and C6 | X2 to close | — · **answered** by 17_C3 §12 (CT-332, CT-334; §4.6) |
| OQ-348 | Robots precedence: Exa's chain vs RFC-strict; the major-engine token list (CF-187) | K3, operator | q-candidate |
| OQ-349 | Usage-preference mapping per surface, including Contents (raw text for a customer's model is a grey zone) | K3, operator | q-candidate |
| OQ-350 | Crawl-delay honoured up to one day? (stricter than Google, Apple and Heritrix) | operator | q-candidate |
| OQ-351 | AIMD constants and class ceilings (r₀, +0.1/s, halving, 4/20/200) | K2, X1 | — |
| OQ-352 | Owners and review cadence of `major_engine_tokens`, `cdn_networks`, `platform_operators` | K3, K2 | — |
| OQ-353 | Owner-verified rate controls (extension tier C1) | B1, K3 | — |
| OQ-354 | Robots chains for the image identities | C3, when images enter scope | — |
| OQ-355 | Tenant-private authenticated identities (Q-33, C3 tier), with 18_C4 OQ 8 | C3, C4 | — |
| OQ-072 | Do ZDR live fetches write back? (CF-050; C6 proposes none) | X2, K3 | q-candidate |
| OQ-073 | Demand-derived URL admission policy and k | operator / K3 | q-candidate |
| OQ-074 | Owner push endpoint as a public surface; IndexNow participation | B1 scope / operator | — |
| OQ-075 | Tracked-growth rate depends on Exa's counting | K2 | — |
| OQ-076 | Share of links visible only after rendering | C5/K2 | — |
| OQ-077 | Link-graph edge-list ownership (D3 vs E1) | X2 | — |
| OQ-078 | Terms for bootstrap datasets (relates to Q-15); **not addressed by 17_C3** | C3, K3 | — |
| OQ-079 | Cross-vbucket IP-level budgets for shared hosting and CDNs | X2 to close | — · **answered** by 17_C3 D8 (CT-334; CDN anycast exempt) |
| OQ-080 | T_max per tier, and whether any removal-by-refetch clock is published | K3, B3 | q-candidate |
| OQ-081 | Value-weighted freshness with floors vs a harmonic objective | K1 | q-candidate (minor) |
| OQ-083 | Field placement of `crawl_class`, `sched_reason`, validators and the materiality verdict in CT-074 | X2, B3 | — |
| OQ-084 | The design-point Δ distribution and the young-document profile | K2, B2 | — |
| OQ-085 | TLS-invalid policy (fetch, flag or skip) | K3 | q-candidate |
| OQ-086 | Publish egress address ranges and rDNS? (17_C3 F5, F6: Google, Apple, OpenAI and Common Crawl publish them; Exa does not; D10 keeps the flag) | K3, J2 | q-candidate |
| OQ-087 | `g` for non-vbucket profiles | — | answered by 20_C6 D10 |
| OQ-088 | Measurements: latency, CPU/attempt, resumption, DNS hit rate, 304 rate, PDF/office bytes | K2, K4 | — |
| OQ-089 | Internet ingress transfer price (not read) | K4 | — |
| OQ-090 | Gateway subresource sizing (CF-060) | C4, K2, B2 | — |
| OQ-091 | Head rule across render modes (CF-061) | B3, E1, D1 | — |
| OQ-092 | HTTP 402 / pay-per-crawl policy (17_C3 D6, D11 default: `blocked`, never paid at C0) | K3 | q-candidate |
| OQ-093 | Render transfer bytes above B2's assumption | K2, K4 | — |
| OQ-094 | Layout sidecar size and use | D1, E1 | — |
| OQ-095 | Live render share (C5 15% vs C6 12%) | C6, K2 | — |
| OQ-096 | Representativeness of the 106-render measurement | K2 | — |
| OQ-097 | Robots semantics for the user identity (CF-065); 17_C3 D3 confirms 20_C6 D7's matrix, so C3's part is done and K3 remains | C3, K3 | q-candidate |
| OQ-098 | Does a 304 satisfy `maxAgeHours: 0`? | K2, operator | q-candidate |
| OQ-099 | The EU partition floor of 25% | K2, operator | q-candidate |
| OQ-100 | Default live quotas | K4, J2 | — |
| OQ-101 | `UNSUPPORTED_URL` semantics for content types | a probe row | — |

**Raised in note Open questions but not registered as separate OQs** (for the coordinator):
- tenant-private authenticated fetch and render, credential custody at the gateway (18_C4 OQ 8; 19_C5 OQ 10; Q-33, C3 tier). The identity half is now registered as OQ-355; credential custody is not;
- the quality and regression gates' D1 classifiers and the 20% threshold (20_C6 OQ 9);
- C5's ledger row has no numeric design point (19_C5 OQ 8).

### 9.2 Risks (registered)

| Id | Risk | Mitigation | Owner |
|---|---|---|---|
| RK-045 | Discovery thresholds mis-tuned: traps leak or large sites starve | deferral (no loss); backlog alarms | C1, K2 |
| RK-046 | Key-index growth outpaces NVMe at > 5×10¹² tracked | expiry; DRUM-style merges at 10× | C1, B2 |
| RK-047 | Capability URL admitted through the demand gate | k, entropy heuristic, default-off flag, suppression | C1, K3 |
| RK-048 | Normaliser drift between gateway and crawler breaks coalescing and cache hits | one library, `p` pinned per release | C1, J1, C6 |
| RK-049 | Demand loop concentrates refresh on popular clusters | shrinkage, 16× cap, cluster counting, exploration | C2, K1 |
| RK-050 | Starved-but-requested pages served stale to agents without `maxAgeHours` | stale-miss weight, audit worst slice, `observedAt` | C2, K1 |
| RK-051 | Estimator drift under non-stationarity | 90-day decay, probes, pattern priors | C2, K2 |
| RK-052 | Λ controller instability | bounded steps, hysteresis, fail static | C2, K2 |
| RK-053 | `fetch_latency_s` at 2 s → connection-bound | measure early | C4, K2 |
| RK-054 | CDN concentration → port exhaustion or blanket challenges | source pools, monitoring, C3 policy | C4, C3 |
| RK-055 | Web Bot Auth draft changes its profile | versioned signature profile | C4, K3 |
| RK-056 | Pauses beyond the 7 s margin overshoot (bounded by permits) | epoch-mismatch alarm | C4, K2 |
| RK-057 | Subresource load overwhelms gateways when rendering starts | size first, cap, cache | C5, C4 |
| RK-058 | Render bytes 2–3× B2's assumption | blocklist, cache, measure | C5, K4 |
| RK-059 | CDNs fingerprint headless browsers broadly | honest identity, per-CDN back-off, static fallback | C5, C3 |
| RK-060 | Browser zero-day in a fleet running hostile code | layered sandbox, no route, no secrets, fast patching | C5, K3 |
| RK-061 | DOMSnapshot API changes | versioned serialiser, canary gate | C5 |
| RK-062 | Head poisoning by user-fetched challenge or error pages | quality and regression gates | C6 |
| RK-063 | Capability-URL leakage via write-back | index eligibility needs independent tracking or C1's gate | C6, C1 |
| RK-064 | Site-owner friction over user fetches ignoring `*` | user-token group, published identity, `do_not_fetch` | C6, C3, K3 |
| RK-065 | Mispredicted host waits inflate timeouts | per-host EWMA and margin | C6, K2 |
| RK-066 | Low EU cache-hit rate raises live fetches | region-split hit-rate row | C6, B2 |
| RK-217 | A robots matcher implemented as a multi-agent union silently over-permits | conformance tests; K2 differential replay (17_C3 D3) | C3, K2 |
| RK-218 | Usage-preference drafts change semantics after adoption | versioned mapping applied at serving time (D11) | C3, K3 |
| RK-219 | Class ceilings too low for platform hosts delay T0 refresh | K2 `limit_reasons` monitoring; reviewed allow-list (D5) | C3, K2 |
| RK-220 | A CDN's default AI-crawler block list grows to include search-purpose agents | honest purpose statements; signed identity; K3 outreach (D10; F8) | C3, K3 |
| RK-221 | Shared-hosting misclassification during a domain's first days | signal-triggered group formation (D8) | C3 |

C3 also gives mitigations to earlier risks: RK-054 (CDN concentration) gets the anycast exemption and `blocked` handling (17_C3 D6, D8). RK-059 (headless fingerprinting) and RK-064 (owner friction over user fetches) get the published identity pages and control matrix (D10, D11).

**Stream-level risk (not a register row), updated:** the politeness layer now has an owner note. But its numbers are PROPOSED: r₀, the AIMD step and factors, the class ceilings, the group budgets and the render-view rate (OQ-351). Its deltas against four notes are also unratified (CF-179…186). Until X2 ratifies Δ1–Δ8 and K2 measures per-host error response against rate, the plane's "never overload a site" claim rests on a stated mechanism with unmeasured constants. The render path also adds load outside the page bucket (Y3-X10).

### 9.3 Contradictions (become X2 items)

**A. Registered conflicts the stream raised** (open unless marked):

| Id | Between | Issue | Proposed resolution |
|---|---|---|---|
| CF-050 | 14_B3 D7 vs 11_B1 ZDR | ZDR live-fetch write-back unspecified | C6: none (OQ-072) |
| CF-051 | 14_B3 D1 `canonical_url` vs D2/D3 canonical selection | name collision | rename to `norm_url` |
| CF-052 | 13_B2 §4.1 vs 15_C1 N10 | no exact URL-seen store in B2; KV 12 → 18 nodes | add `url_index_bytes_per_url` = 24 |
| CF-053 | 13_B2 attempts vs 15_C1 | polls not itemised | **resolved**: inside the discovery class |
| CF-054 | 15_C1 D9 vs 16_C2 D9 | `suppressed` absorbing vs a noindex recheck | sub-state `suppressed(noindex)` |
| CF-055 | 13_B2 D2 vs 16_C2 D1/D6 | tier periods vs envelopes | wording only |
| CF-056 | ledger C4 text vs B2 design point | "10⁸–10⁹/day" vs 9.55×10⁹ | amend the row text |
| CF-057 | 14_B3 D1 vs 24_E1 | digest of raw vs decoded body | C4 follows E1 (decoded) |
| CF-058 | 13_B2 `obs_rows_per_day` vs 18_C4 D10 | ≤ 1.91×10⁹/day payload-free outcome rows | worksheet delta |
| CF-059 | 21_D1 vs 18_C4 D8 | PDF cap 50 MB vs 64 MiB | D1 adopts 64 MiB |
| CF-060 | 18_C4 §1 / 13_B2 vs 19_C5 N17 | gateway sized for pages only | new row; resize C4 (OQ-090) |
| CF-061 | 21_D1 §7.7 vs 19_C5 D2 | head = newest admissible vs policy-designated | B3/E1/X2 (OQ-091); see Y3-X1 |
| CF-062 | 18_C4 §4 vs 19_C5 D11 | no `cf-mitigated`, 402 or challenge classes | C4 amendment |
| CF-063 | 13_B2 render rows vs 19_C5 F9 | 6 s / 0.5 GiB vs 3.46 s / 0.6 GiB | after K2 confirms |
| CF-064 | 20_C6 vs 19_C5 D12 | live escalation `render_p50` 6 s vs `p75` ≈ 4 s | C6 adopts CT-103 |
| CF-065 | 11_B1 D10 vs ExaUser | "live fetches obey robots" vs "may not apply" | 20_C6 D7; still a q-candidate (OQ-097) |
| CF-066 | 14_B3 D1 vs 20_C6 D2 | user dedup key `request_id` vs coalescing | **resolved**: `flight_id` (B3/X2 ratify) |
| CF-067 | 14_B3 D7 vs 20_C6 D3 | Search age test vs a newer head copy first | allowed, disclosed (B3 ratifies) |
| CF-068 | 11_B1 D10 row 17 vs HIPAA docs | omitted freshness under HIPAA | **resolved**: omitted → `-1` |
| CF-069 | 14_B3 D14 vs INV-10 | write-back from read regions | C6 adopts 51_J2 D7 |
| CF-179 | 16_C2 vs 17_C3 (Δ1) | `max_rate` / `epoch` vs `crawler_rate_max` / `policy_epoch` | **resolved** by C3 (C2 / X2 ratify) |
| CF-180 | 18_C4 §3, D1 vs 17_C3 (Δ2) | inline `ip_rate?` / `ip_concurrency?` and an IP-budget service vs group-budget leases with operator groups | **resolved** (CT-334; C4 / X2 ratify) |
| CF-181 | 18_C4 CT-C4-04 vs 17_C3 (Δ3) | "Advisory: C3 decides" vs an immediate gateway reflex on 429/503 | **resolved** (C4 ratifies) |
| CF-182 | 18_C4 D4, F1 vs 17_C3 F9, F1 (Δ4) | immediate key removal and three identities vs cache-bounded removal and four tokens | **resolved** (C4 / K3 ratify) |
| CF-183 | 18_C4 §4 vs 17_C3 (Δ5) | header allow-list lacks `Content-Usage` | C4 amendment (cf. CF-062); **open** |
| CF-184 | 19_C5 D5 vs 17_C3 (Δ6) | first-party subresources on the page host's counters vs a render-view budget | **resolved** (C5 / X2 ratify); see Y3-X10 |
| CF-185 | 18_C4 F7 vs 17_C3 D2 (Δ7) | "4xx = allow" vs 429 = unreachable and the suspect body | **resolved** (C3 owns the mapping) |
| CF-186 | 20_C6 N10, D8 vs 17_C3 (Δ8) | fixed 1/s user rate vs a variable `user_rate_max` and `*` crawl-delay for subpages | **resolved** (C6 ratifies); see Y3-X12 |
| CF-187 | Exa's precedence (S-026) vs RFC 9309 (S-246) | own → major engines → `*` vs MUST-obey-`*` | Exa's chain adopted pending the operator (OQ-348); **open** |

**B. Contradictions found in this synthesis** (provisional ids; not yet in the conflicts register; the coordinator assigns CF ids). Y3-X1…X9 come from the first version. The C3 revision narrows Y3-X3, closes Y3-X6, extends Y3-X7 and adds Y3-X10…X14:

| Id | Between | Issue | Suggested owner |
|---|---|---|---|
| **Y3-X1** | **HLD v1** (`Y2` §7: "content head by rule W1, the newest admissible observation by `t_fetch`") vs 19_C5 D2 | CF-061 is registered against 21_D1 §7.7 only. The rule C5 changes is also stated in the **G1-frozen** HLD v1 consistency model and in 14_B3 D7. A per-representation primary needs an amendment to W1's statement (for example "newest admissible observation *of the policy-designated representation*"), not just a D1 fix | X2, B3 |
| **Y3-X2** | **HLD v1** hop O2 ("admitted to the shared head only if public, not tenant-private and not noindex") vs 20_C6 D6 | C6's predicate adds standard retention (ZDR writes nothing), not region-pinned, ok/304 only, the **crawler identity's robots verdict**, not suppressed at commit, a quality gate and a regression gate, plus a separate `index_eligible` test. The frozen hop text is looser. **16_C2 §7.2** reasons from the looser predicate ("that fetch becomes the head", so live fetches are bounded near one per N hours). Under C6's predicate that bound holds only for admitted fetches. Where the head is refused (crawler robots disallow, unknown robots verdict, quality gate), each `maxAgeHours` miss is a live fetch | X2 (amend O2); C2 to restate §7.2's premise |
| **Y3-X3** (narrowed by C3) | 19_C5 D5 (every subresource charged to host budgets; same-site to the page host) vs 16_C2 INV-28 ("total ≤ `attempts_per_s_peak`") and D3 (λ_host from C3 capacity) | CF-060 covers gateway *sizing*. **17_C3 D9 answers the per-host half:** first-party subresources are admitted by the host's render-view budget and still counted in its accounting and AIMD. Third parties draw leased `subresource_rate`. C2 plans against `crawler_rate_max`, which excludes renders. **Still unstated:** whether subresource attempts (4.2–9.9×10⁵/s) count toward INV-28's fleet total. If they do, that cap is exceeded by construction | X2, C2, C5 |
| **Y3-X4** | 15_C1 D11 and 16_C2 D7 (new lanes LD1, LD2, LR1; new clocks `t_disc`, `t_due`, `t_signal`) vs Q-38 (G1 froze "lanes L0–L7 + removal lanes") | the additions are compatible (they decompose L0 and precede L1i), but the frozen lane and clock registry must be amended explicitly (INV-7) | X2, B3 |
| **Y3-X5** | `Y2` §6.2 ("11 fetch nodes", "166 nodes" render, "12 nodes" KV) vs 18_C4 N8 (15 provisioned), 19_C5 N14 (115 measured-basis, provisioned at 6 s) and 15_C1 N10 (18 KV nodes) | 11 is B2's CPU floor and 15 adds the failure-domain rule. The HLD v1 row should name which one it states. Render and KV are already registered (CF-063, CF-052). The fetch-node difference is not, and it does not yet include the subresource load (CF-060) | B2, X1 |
| ~~Y3-X6~~ **closed from C3's side** | 16_C2, 18_C4, 19_C5 and 20_C6 assumed C3 interfaces | 17_C3 §12 makes one record (CT-332) serve all four and registers the differences as CF-179…186 (§4.6). Nothing remains except X2's ratification | X2 (close OQ-082) |
| **Y3-X7** | 17_C3 §10 vs 18_C4 §10 vs 19_C5 §10 | three drill banks use ids FD-1…FD-11/12 for different drills; a whole-system drill index (X1, Part XIII) would collide | coordinator: prefix `C3-FD-n`, `C4-FD-n`, `C5-FD-n` |
| **Y3-X8** | CT-092 `FetchOutcome` register row ("dedup `(url_key, profile, g)`") vs CF-066's resolved user-fetch dedup `(url_key, profile, flight_id)` | the register row does not carry the per-actor exception, while 20_C6 D6 still takes `g` from the owner vbucket for ordering | X2 (CT-092 / CT-074 text) |
| **Y3-X9** | 20_C6 OQ 6 (assumes "a C5 interactive render class with a 'needs render' classifier") vs 19_C5 D1 ("no trained model"; rules plus a Beta posterior, priced at Λ_render) | terminology. C6's live escalation should consume CT-100 and CT-103 rather than a classifier verdict (adjacent to CF-064) | C6 |
| **Y3-X10** | INV-165's register text ("bounded by its budget summed across all identities **and crawl classes**") vs 17_C3 D5 and REQ-C3-07 ("shared across all identities and **non-render** classes") and D9 (renders admitted by a separate `render_view_rate`) | The per-host bound has two budgets, and the invariant names one. **Y3 arithmetic** on 17_C3's own defaults: 0.2 renders/s × ≈ 24 first-party requests (N11) ≈ 4.8 first-party requests/s. That is on top of `cap_rate` = 1/s, so up to ≈ 5.8 requests/s to one host while it is rendered continuously. Every request is counted and feeds AIMD. Either INV-165 states the render-view term explicitly, or `render_view_rate × requests_per_render` is bounded by `cap_rate`. 18_C4 REQ-C4-08 (rate and concurrency "counted per logical request, per host, across identities") has no render term either | X2, C3, C5 |
| **Y3-X11** | 17_C3 D11 (`ai-use=n` → excluded from generative inputs; `search=n` → suppression basis `usage_pref`) vs HLD v1's removal model (INV-4 "removal dominates on **every** read path"; `Y2` §7 removal anchors; 14_B3 D11 bases) | `search=n` fits INV-4 as a new basis. `ai-use=n` is a **per-surface** exclusion (allowed in Search, refused as an Answer, summary, research or enrichment input), which INV-4 and B3's suppression model do not express. It puts new obligations on streams outside C: H5/I1 at hydration, D3 corpus selection and B3 bases. C3 notes them, but no serving note has consumed them yet | X2; serving (H5, I1), B3, D3; OQ-349 |
| **Y3-X12** | 17_C3 D5 (`user_rate_max ≤ 0.5 × cap_rate`, r₀ = 1/s) vs 20_C6 N9, N10, D8 (subpage clamp and ten-URL arithmetic at a 1 fetch/s user rate) | CF-186 records that ≈ 10 subpages per host "holds only where the user rate is ≥ 1/s". **Y3 arithmetic:** at C3's defaults the user rate is 0.5/s, so that holds only on hosts with `cap_rate ≥ 2/s`, not at the default host. 20_C6's own formula `user tokens + user_rate × (T − fetch)` then gives ≈ 1–2 + 0.5 × 8 ≈ 5–6, not ≈ 10. N9's ten URLs on one host no longer finish inside `T` = 10 s, so D4's fail-fast admission refuses more of them. The disclosed clamp (`CLAMPED_VALUE`) still covers it, but the published default and C6's quoted numbers change | C6, X2 |
| **Y3-X13** | 17_C3 D4 ("C2 counts a blocked host's T_max misses as `host_blocked`") and its health states (`blocked`, `unavailable`) vs 16_C2 D9 / INV-29 / REQ-C2-03 (`host_unavailable` / `blocked` reasons) | naming only: one counted-reason enum should serve INV-29 and C3's health states | X2, C2 |
| **Y3-X14** | 17_C3 N2, D12 (robots ≈ 579/s, ≤ 3,472/s; failover re-fetches ≤ 2% of a cell's attempts) vs B2 `attempts_per_s` and 16_C2 D6 / CT-087 (the class plan) | robots is a fetch class (18_C4 D12), but neither the worksheet nor C2's class plan itemises it. This is the same gap CF-053 closed for polls. At ≈ 0.5% it fits, but it needs a named class or an explicit place inside an existing envelope | B2, C2, X1 |

### 9.4 Operator-question candidates (from the notes; unchanged here)

OQ-072 (ZDR write-back), OQ-073 (demand-derived URL admission and k), OQ-080 (T_max values and publication), OQ-081 (harmonic vs binary objective, minor), OQ-085 (invalid TLS), OQ-086 (publish address ranges), OQ-092 (HTTP 402 / pay-per-crawl), OQ-097 (user-identity robots), OQ-098 (304 for `0`), OQ-099 (EU partition floor), and from C3: OQ-348 (Exa's robots chain vs RFC-strict, and the engine list), OQ-349 (usage-preference mapping per surface), OQ-350 (crawl-delay up to a day). The earlier need to "dispatch row C3 before X2" is met. X2 now ratifies C3's deltas (CF-179…186) instead of an assumed interface.

---

## 10. REQ index

Stream C emitted **134 REQs**: REQ-C1-01…20, REQ-C2-01…20, REQ-C3-01…24, REQ-C4-01…22, REQ-C5-01…24, REQ-C6-01…24. Y3 emits none (no new facts). Targets are this synthesis's E5 mapping onto meta-plan §7's Parts (IV Acquisition unless stated). O1 ratifies them.

| REQ ids | Level | Topic | Proposed Part |
|---|---|---|---|
| REQ-C1-01, 02, 03 | MUST | `url_key` derivation; one versioned idempotent normaliser pinned per release; p₀ contents and negative vectors | IV, III |
| REQ-C1-04 | MUST | alias edges with evidence; revocable except policy migration | IV |
| REQ-C1-05, 06, 07 | MUST | exact seen-test, named rejections; batched per vbucket; idempotent merges and `g`-ordered outcomes | IV |
| REQ-C1-08, 09 | MUST | three tiers, rebuildable caches; PSL-pinned partitioning, PSL change as migration | IV, XIII |
| REQ-C1-10 | MUST | per-domain admission budgets; defer, never delete | IV |
| REQ-C1-11, 12 | MUST | provenance per candidate ("why tracked"); push and sitemaps as hints; push key verification | IV, XII |
| REQ-C1-13 | MUST | demand gate; ZDR contributes nothing; suppressed never re-admitted | IV, XII |
| REQ-C1-14 | SHOULD | links from every non-identical fetch, rendered DOM included | IV, V |
| REQ-C1-15 | SHOULD | discovery metrics catalogue | XII |
| REQ-C1-16 | SHOULD | `t_disc`; lanes LD1, LD2; LD2 targets | III, IV |
| REQ-C1-17 | SHOULD | expiry of never-fetched low-trust URLs at 180 days | IV, II |
| REQ-C1-18 | SHOULD | policy-migration procedure | IV, VI |
| REQ-C1-19, 20 | MAY | bootstrap as candidates only; WebSub renewal and signatures | IV |
| REQ-C2-01 | MUST | single writer of schedule fields; `sched_gen` + `owner_epoch` fencing | IV, III |
| REQ-C2-02 | MUST | threshold policy with Λ_class + λ_host + Λ_render; simulator acceptance | IV |
| REQ-C2-03 | MUST | T_max per tier or a counted reason | IV, III |
| REQ-C2-04 | MUST | class plan floors and ceilings; total ≤ peak attempts | IV, II |
| REQ-C2-05, 06, 07 | MUST | material-change definition; censored-Poisson estimator with priors; probes and jitter | IV |
| REQ-C2-08 | MUST | validators on every refresh; 304 = validation observation | IV, VI |
| REQ-C2-09 | MUST | never schedule a `do_not_fetch` basis; noindex recheck at hygiene cadence | IV, XII |
| REQ-C2-10 | MUST | demand only as k-gated aggregates; ZDR and pinned excluded | IV, XII |
| REQ-C2-11 | MUST | `crawl_class`, `sched_reason`, V/Λ on every observation | IV, XII |
| REQ-C2-12, 13 | SHOULD | learned signal trust; fresh headroom and lane LR1 | IV, III |
| REQ-C2-14, 15, 16 | SHOULD | shrunk and capped µ̂; per-host multipliers within C3 capacity; bounded controller | IV |
| REQ-C2-17, 18 | SHOULD | scheduler metrics; staleness-at-serve audit and ship gate | XII |
| REQ-C2-19 | SHOULD | `RecrawlRequest` intake | IV, XII |
| REQ-C2-20 | MAY | v0 multiplicative adaptation behind the same contracts | XV |
| REQ-C3-01, 02, 03 | MUST | robots once per authority under the crawler identity, ≤ 24 h, refresh-ahead, committed as an observation; the §4 state machine (429 → hold, HTML-200 → suspect); RFC-exact parser accepting crawl-delay, Sitemap, `Content-Usage`, `Content-Signal` | IV |
| REQ-C3-04, 05 | MUST | chain group selection, one token at a time (three conformance tests); no automated fetch without a valid ALLOW, per hop | IV, XII |
| REQ-C3-06 | MUST | Disallow stops crawling ≤ 24 h + one cycle, never de-indexes; `robots_disallowed` without a network attempt | IV, III |
| REQ-C3-07, 08, 09, 10 | MUST | shared host bucket + outstanding cap with user reserve and `user_rate_max ≤ 0.5 × cap_rate`; the gateway 429/503 reflex; demand-bound AIMD, no signal raises; `blocked` on 403 bursts, challenges and 402, never evade | IV |
| REQ-C3-11 | SHOULD | crawl-delay from the selected group, [0.1 s, 1 day] | IV |
| REQ-C3-12, 13 | MUST | group-budget leases on the pinned address, CDN anycast exempt; render-view budget, subresources counted, third-party leased, cache hits free (see Y3-X10) | IV |
| REQ-C3-14, 15 | MUST | verdict provenance on every observation; monotone `policy_epoch`, freeze then clamp | IV, III, VI |
| REQ-C3-16, 17 | MUST | four identities with distinct Signature-Agent URLs and directories (300 s cache, 24 h response signature, ≤ 300 s request signature); published identity pages, no AI-training claim | IV, XII |
| REQ-C3-18, 19 | MUST / SHOULD | `UsagePreference` per observation, most-restrictive; the default mapping applied at serving time (see Y3-X11) | IV, IX, X, XII |
| REQ-C3-20, 21 | MUST | `do_not_fetch` blocks readiness for every identity; robots sitemaps as hints only | IV, XII |
| REQ-C3-22 | MUST | failover reload; robots re-fetch ≤ 2% of the cell's attempts | IV, XIII |
| REQ-C3-23 | MUST (v0) | v0 implements REQ-C3-01…08, 10, 14, 16 with fixed r₀ and no AIMD increase | XV |
| REQ-C3-24 | MUST | per-host politeness metrics exported to K2 | XII |
| REQ-C4-01, 02, 03 | MUST | gateway is the only client; per-request epoch fence with view freshness; quiet period and stated bound | IV, III |
| REQ-C4-04 | MUST | `g = (epoch, seq)` | IV, III |
| REQ-C4-05, 06 | MUST | destination guard on every connection and hop; one guard library shared with webhooks | IV, XII |
| REQ-C4-07 | MUST | identity attached and signed at the gateway (Web Bot Auth) | IV, XII |
| REQ-C4-08 | MUST | per-logical-request counting across identities; reserved user share | IV |
| REQ-C4-09 | SHOULD | protocol defaults (ALPN h2/1.1, TLS, tickets, Happy Eyeballs, encodings; no h3/0-RTT at C0) | IV |
| REQ-C4-10, 11 | MUST | decoded-byte type caps and ratio guard; conditional GET and validation outcomes | IV, V |
| REQ-C4-12 | MUST | renderer subresources through the owning gateway | IV |
| REQ-C4-13 | MUST | redirect policy per class | IV |
| REQ-C4-14 | MUST | one outcome observation per checkout, committed before ack; attempts logged | IV, VI |
| REQ-C4-15 | MUST | fleet measurements that update the worksheet | XII, II |
| REQ-C4-16 | MUST | own resolver tier; bounded serve-stale | IV |
| REQ-C4-17, 18 | MUST / SHOULD | no managed NAT; per-identity pools, no evasive rotation; publish ranges and rDNS (flagged) | IV, XIV, XII |
| REQ-C4-19 | MUST | spool, group commit, backpressure thresholds | IV, VI |
| REQ-C4-20 | MUST | header allow-list; no stored cookies or credentials | IV, XII |
| REQ-C4-21 | MUST | `t_fetch` stamping only within 1 s clock offset | IV, III |
| REQ-C4-22 | MUST (v0) | v0 keeps the gateway boundary, guard, permits and contracts | XV |
| REQ-C5-01, 02, 03, 04 | MUST | static first; hard refusals before any browser; priced escalation with recorded inputs; exploration coverage | IV |
| REQ-C5-05, 06 | MUST | render as one observation; head selection across representations (pending X2, Y3-X1) | IV, III, VI |
| REQ-C5-07 | SHOULD | navigation fulfilled from the stored body | IV |
| REQ-C5-08, 09 | MUST | every request through the gateway; no route, risky protocols disabled | IV, XII |
| REQ-C5-10, 11 | MUST | subresource policy and caps; robots and host budgets for subresources | IV |
| REQ-C5-12, 13 | MUST | layered isolation and patch cadence; separate pools, tenant-dedicated browsers | IV, XII |
| REQ-C5-14, 15 | MUST | settle rule; per-browser caps and typed outcomes | IV |
| REQ-C5-16 | MUST | flattened DOM capture; sampled screenshots | IV, V |
| REQ-C5-17, 18 | MUST | honest identity, no evasion; challenge and 402 handling | IV, XII |
| REQ-C5-19 | MUST | reserve and settle browser-seconds | IV, XII |
| REQ-C5-20 | MUST | render measurements that update the worksheet | XII, II |
| REQ-C5-21, 22 | MUST | zone-local placement; capacity record and live escalation gate | IV, IX |
| REQ-C5-23 | MUST | browser and profile changes gated by K1 | XII |
| REQ-C5-24 | MUST (v0) | v0 keeps interception, grant, enum, fail-closed network and isolation | XV |
| REQ-C6-01 | MUST | owner-routed flight shards; no other user-identity fetch path | IV |
| REQ-C6-02 | MUST | B1 D10 rows and the HIPAA omitted rule | IX, IV |
| REQ-C6-03, 04, 05, 06 | MUST | flight key and profile isolation; the `0` freshness property; shared failure, ≤ 1 successor; fixed flight deadlines | IV, IX |
| REQ-C6-07, 08, 09, 10 | MUST | resolution order; `T` from `t_req`; fail-fast admission; ≤ 1 retry, never hedged | IV, IX |
| REQ-C6-11 | SHOULD | live revalidation on reliable hosts | IV |
| REQ-C6-12, 13 | MUST | one observation per flight with its admission record; the head and index predicates | IV, VI, III |
| REQ-C6-14, 15 | MUST | subpage expansion and clamp disclosure; robots matrix for named URLs and subpages | IV, IX |
| REQ-C6-16, 17 | MUST / SHOULD | per-team quotas and in-flight caps; DRR fairness | XI, IV |
| REQ-C6-18 | MUST | read-region egress with leased sub-budgets and a stated floor | IV, III |
| REQ-C6-19 | MUST | live-fetch measurements | XII |
| REQ-C6-20, 21 | MUST | deny check at admission and response, fail closed past `D_max`; per-URL shedding | IV, XII |
| REQ-C6-22 | MUST | metering per URL, joins included, failures never billed | XI |
| REQ-C6-23 | MUST | live signals, ZDR and pinned excluded, k-gated | IV, XII |
| REQ-C6-24 | MUST (v0) | v0 keeps keys, order, admission record and the 19 rows | XV |

**Part coverage:** IV holds the plane (all 134). III takes the identity, fencing, clock, lane, head-rule and policy-provenance REQs that X2 must ratify. XII takes measurement, privacy, security, identity and owner controls. XV takes the five v0 REQs (REQ-C2-20, C3-23, C4-22, C5-24, C6-24). IX and XI take the Contents-facing and metering REQs of C6. IX and X also take C3's serving-time usage-preference gate (REQ-C3-18, 19; Y3-X11). XIII (drills) draws on §7.
