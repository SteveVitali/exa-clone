# 16_C2 — Scheduling and refresh under budget

**Stream:** C (Acquisition)
**Ledger rows covered:** C2
**Researched:** 2026-11-29
**Author:** W2 row worker (fresh context, common brief v3, effort xhigh after operator re-dispatch) / Claude Opus 5.5 (`claude-opus-5-5`)
**Depends on notes:** 15_C1 (frontier, registry, schedule-field ownership, discovery budget split; the `dep:` row), 14_B3 (clocks D2, lanes D3, observation commit D7, removal D11, effects and fencing D12; the `dep:` row), 13_B2 + `docs/design/capacity/` (refresh portfolio D2, attempt and render envelopes), Y2 (HLD v1, the frozen frame), 11_B1 (D10 freshness state machine, coalescing, ZDR), 21_D1 (projection hashes, the materiality gate), 24_E1 (doc scalars in the feature store), 40_H1 and 50_J1 (their halves of CT-018), 51_J2 (ZDR and k-anonymity rules on CT-018), 01_A7, 04_A4, 08_A6.
**Confidence overall:** high for the mechanisms (four papers, one Google engineering write-up, two open-source schedulers and two standards agree on the model and its failure modes); medium for the numbers (B2's envelopes plus new E5 inputs: headroom, probe and audit shares, hygiene floors); Exa's scheduler internals remain **unknown** (F1).

---

## Verdict

1. **C2 is a budgeted value-of-information scheduler, not a cadence table.** B2's tier periods (T0 daily, T1 weekly, T2 45 days) become **budget envelopes**. Inside each envelope, every URL gets its own interval from its value µ (expected use) and change rate Δ. The literature's optimum (Azar et al., the Google write-up) is a **threshold rule**: crawl page *i* when its crawl value `V_i(τ) = (µ_i/Δ_i)·(1 − e^{−Δ_iτ}(1 + Δ_iτ))` reaches a Lagrange multiplier Λ. We encode that rule as a due time, `next_due = t_last + ι_i(Λ)`, which is exactly the field C1's hot set is ordered by (D1, D2).
2. **The optimum deliberately starves some pages, so the product needs a floor.** A page with µ/Δ ≤ Λ is never refreshed, and a page that never changes gets an unbounded interval (F2, F5). A search index cannot accept either. Removal on re-fetch (Exa's noindex contract), gone detection and redirect repair all need a **hygiene ceiling per tier** (PROPOSED T0 ≤ 3 d, T1 ≤ 21 d, T2 ≤ 120 d). At most 37.5% of T2's envelope pays for it (D9).
3. **One multiplier per scarce resource.** The fetch envelope of a crawl class, the host's politeness capacity (from C3) and the render fleet are separate constraints. A URL is dispatched when `V_i ≥ Λ_class + λ_host + Λ_render·r_i`. A host's own multiplier is computed locally, as in Google's write-up (F3), so 10⁶ hosts never need a central solve (D3).
4. **Change rates are estimated, never assumed.** A per-URL Poisson MLE runs over irregular, censored binary observations ("changed since last time?"). Its sufficient statistics are compressed into 32 B of decayed log-interval buckets, with a hierarchical prior (host → pattern → tier) and smoothing. A 2% **probe** share keeps the rate identifiable, because sampling at a single long interval provably cannot learn a fast rate (F6). "Changed" means a material change of D1's projection hash, the same gate as INV-24. Ads and timestamps do not count (D4; F7).
5. **The fresh lane (T3) is a priority class with reserved headroom, not a separate budget.** Change-indicating signals (news sitemaps, feeds, WebSub, owner push, trusted `Last-Modified`) shorten a URL's effective elapsed time by a learned, per-host amount. Measured sitemap signals are noisy (precision < 0.2, recall < 0.5 in Google's measurement), so a signal earns trust per host (F4, D7). The lane holds 5% of attempts as work-conserving headroom (5,529 attempts/s) and charges each fetch to the URL's own tier or discovery account. New lane **LR1**, signal → refetch, targets p50 ≤ 2 min.
6. **Demand flows back as aggregates of what was served, not what was asked.** A new CT-018 part, `ServedDocAggregate`, counts per document the rerank-finalist and returned-result impressions, Contents reads, stale-miss live fetches and the share of recency-facet traffic. It carries ≈ 3×10⁹ events/day into ≈ 10⁹ rows/day, with ZDR and region-pinned traffic excluded and a k-tenant gate. C2 shrinks these counts towards priors from D3 value and caps the multiplier, so the popularity feedback loop cannot run away (D5, D8).
7. **Freshness is measured at the point of use.** The north-star metric is **staleness-at-serve**: an impression-weighted audit (10⁵ immediate re-fetches/day) of served results whose source has changed since the indexed observation. It is reported alongside age-at-serve on `t_fetch` (INV-7). A schedule change ships only if it does not regress the per-tier worst slice (D10).

---

## 0. Requirements (order: requirements → numbers → interfaces → data model → design)

**Functional.** C2 must:
- (R1) decide **when** each admitted URL is fetched next, and write `next_due`, `priority`, `refresh_class` and `crawl_class` as their single writer (C1 §0; CT-C1-02);
- (R2) keep the fetch rate inside B2's envelopes per crawl class and in total (`attempts_per_s`, `attempts_per_s_peak`), and inside every host's politeness capacity from C3;
- (R3) maximise the freshness of what is **used**: results returned to agents, and Contents reads;
- (R4) estimate change rates from partial observations, and use change-indicating signals without trusting them blindly;
- (R5) run a **fresh lane**: minutes-level refetch of pages that signal a change and of high-demand, recency-sensitive pages;
- (R6) consume demand signals from serving, privacy-safely (CT-018; ZDR; INV-10);
- (R7) bound the staleness of every served document so that removal-on-refetch, gone detection and redirect repair happen within a stated time;
- (R8) accept targeted recrawl requests from removal (K3), the KE (F-stream), evaluation (K1) and corpus selection (D3);
- (R9) explain every fetch: "why was URL X fetched now, and why not earlier?"

**Non-functional.** Rescheduling must keep up with every fetch outcome (≈ 1.1×10⁵/s), stay decentralised by vbucket, be idempotent under at-least-once delivery (INV-16) and be fenced against zombie owners (INV-12). Scheduling is off the request critical path (meta-plan §3.3).

**Boundaries.** C1 decides *what is tracked and fetchable* and stores the schedule. **C2 decides *when*** and splits the budget across crawl classes and hosts. C3 decides *whether and how fast* a host may be fetched. C4 decides *who fetches*, reserving generation `g` before dispatch. C5 decides render escalation. C6 owns live fetch (a separate identity, HD-11). It shares per-host accounting with C2 but never takes C2's budget. D3 assigns value tiers. G5 and E4 own the index-side half of the fresh lane (delta segments, Δ ≈ 60 s; change propagation).

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| Fetch attempts | 9.55×10⁹/day = 110,574/s; peak 143,746/s | `attempts_per_day`, `attempts_per_s`, `attempts_per_s_peak` | E5 |
| Successful fetches | 7.64×10⁹/day = 88,459/s | `success_per_day`, `success_per_s` | E5 |
| Refresh of served docs | 5.14×10⁹/day = T0 2.0×10⁹ + T1 1.14×10⁹ + T2 2.0×10⁹ | `refresh_per_day`; `refresh_days_t0…t2` = 1/7/45 | E5 |
| Discovery fetches | 2.5×10⁹/day | `discovery_fetch_per_day` | E5 |
| Served docs T0/T1/T2 | 2×10⁹ / 8×10⁹ / 9×10¹⁰ | `served_t0…t2` | E1 total, E5 split |
| Byte-identical refreshes | 30% | `identical_refresh_fraction` | E5 |
| Refreshes that change enough to re-embed | 25% | `change_fraction` | E5 on E1 (Simhash gate, 04_A4 F16) |
| Render share / rate | 12% of successes; 10,615/s; 166 nodes | `render_fraction`, `render_per_s`, `render_nodes` | E5 |
| Daily full refresh, for contrast | 1.45M attempts/s; one sweep every ≈ 13 days | `daily_full_refresh_attempts_per_s`, `sweep_days` | E5 |
| Feature-store row per URL | 64 B | `feature_store_bytes` | E5 |
| External requests; executions | 4,000 req/s; 4,176 exec/s | `ext_req_per_s`, `exec_total` | E5 |

**New in this note** (E5 unless stated; worksheet rows proposed in Register deltas):

| # | Quantity | Arithmetic | Value | Decision it drives |
|---|---|---|---|---|
| N1 | Time-averaged freshness of a page crawled every τ | F(x) = (1 − e^{−x})/x with x = Δτ (Azar eq. 6, F2) | daily crawl: Δ = 1/d → 0.632; Δ = 1/h → 0.042 | fetching a page faster than it can be kept fresh buys almost nothing (D1) |
| N2 | Freshness implied by B2's `change_fraction` | c = 1 − e^{−x} = 0.25 → x = 0.288 → F = 0.869 | **≈ 87%** time-averaged per refreshed doc, if Δ were homogeneous within a tier | a consistency check on B2: the envelope is plausible, not generous |
| N3 | Optimal interval under one Λ (µ fixed; Λ set so a Δ = 1/d page is crawled daily) | ι = R₁⁻¹(ΛΔ/µ)/Δ, R₁(x) = 1 − e^{−x}(1 + x) | Δ = 1/yr → 14.1 d (F 0.98); 1/mo → 4.2 d (0.93); 1/wk → 2.1 d (0.86); 1/d → 1.0 d (0.63); **4/d or faster → never** | intervals are non-monotone in Δ; starvation is the optimum's design, so floors are ours (D1, D9) |
| N4 | Rescheduling writes | one per attempt outcome | ≈ 1.1×10⁵/s (peak 1.44×10⁵/s) into the hot set | co-locate with the C1 vbucket owner (4,096 vbuckets → ≈ 27/s each, N11 of 15_C1) |
| N5 | Schedule + change-model state | 16 B schedule + 32 B estimator (8 log₄-spaced interval buckets × {changed, unchanged} × fp16) | 48 B × 10¹¹ served = **4.8 TB** per copy | fits inside B2's 64 B feature row; no new store |
| N6 | Fresh-lane headroom | 5% of attempts | **5,529 attempts/s ≈ 4.8×10⁸/day** | work-conserving reserve (D7) |
| N7 | Fresh-lane demand (hypothetical sizing) | 10⁷ new news-like URLs/day + 5×10⁷ signal-driven refetches/day | ≈ 6×10⁷/day ≈ 700/s; a ×5 surge is 3,500/s | the 5% reserve absorbs a ×5 surge before borrowing (D6) |
| N8 | Hygiene floor cost (upper bound) | 9×10¹⁰ ÷ T_max | T_max = 90 d → 10⁹/day (50% of T2's envelope); **120 d → 7.5×10⁸/day (37.5%)**; 180 d → 5×10⁸/day (25%) | T_max(T2) = 120 d (D9; q-candidate) |
| N9 | Removal-by-refetch wait (noindex path) | uniform phase in an interval τ | mean τ/2, max τ: T0 0.5/1 d; T1 3.5/7 d; T2 22.5/45 d mean, 120 d max | Exa's "after the next re-fetch" has no clock; ours is bounded by T_max plus RM1 (D9) |
| N10 | Probe (identifiability) share | 2% of refresh successes | ≈ 1.0×10⁸/day | estimator stays consistent for saturated URLs (D4) |
| N11 | Serving demand events | (lite 1,000 + auto 1,800 + deep-lite 120 + deep 40 + Answer 160) req/s × ~10 results + Contents 4,000 URLs/s | ≈ 3.5×10⁴/s ≈ **3.0×10⁹/day**; rerank-finalist impressions 4,176 × 50 = 2.1×10⁵/s | daily per-doc aggregate ≈ 10⁹ rows ≈ 24 GB/day (D8) |
| N12 | Mean impressions per served doc | 3.0×10⁹ ÷ 10¹¹ | ≈ 0.03/doc/day; heavy-tailed | priors dominate T2; demand re-orders T0/T1 and promotes T2 outliers (D5) |
| N13 | Staleness-at-serve audit | n = 1.96²·p(1−p)/0.01² at p = 0.2 | ≈ 6,150 samples per slice for ±1 pp; ~16 slices → **10⁵ fetches/day** | the audit is cheap: 0.001% of attempts (D10) |
| N14 | Render cost multiplier | (44 KB + 800 KB × 0.5) ÷ 44 KB bytes; 6 s vs 1 s wall time | ≈ 10× bytes, 6× wall time | a separate render multiplier Λ_render (D3) |

**Sensitivity.** N3 and N8 move with the Δ distribution, which nobody publishes for a 10¹¹-document served set. K2 must measure it (REQ-C2-17). The headroom (N6) and the probe and audit shares (N10, N13) are configuration, and K4 retunes them against cost.

---

## 2. Findings

### F1 — Exa discloses that it schedules and refreshes, a disclosed demand loop, change-gated re-embedding and minutes-level freshness, but no scheduler internals

**Claim:** Exa's public material establishes that a scheduler exists and what it serves, but not how it works.
- A Web Crawling posting asks for "intelligent crawl scheduling and prioritization algorithms for maximum coverage efficiency" (E3).
- An Index Intelligence posting lists "what has gone stale" among the decisions "worth more than most ranking work" (E3).
- The index "grows around what our customers search for", using aggregate, anonymised demand (E1).
- Simhashes from the previous crawl gate re-embedding, and a feature store holds domain and URL scores (E1).
- Crawl → retrievable is ≈ 3 min p50 (E1). The 2025 "refresh them every minute" has no denominator (CF-013).
- The crawler page (fetched fresh) says ExaSearchBot is "Rate-limited per site", drops a noindexed page "after it next re-fetches it", and gives no schedule.

**Status:** VERIFIED (disclosures); scheduler internals UNKNOWN
**Evidence class:** E1, E2, E3
**Evidence:** A5 (public job postings, dated); 04_A4 F14, F16; 01_A7 F18, F20; CF-013. Fresh: `https://crawler.exa.ai/` ("Last Updated: November 13, 2026").
**Retrieved:** 2026-11-29T23:37Z (crawler.exa.ai); the others via the cited notes
**Implication for the spec:** Demand-weighted priority, a cheap change signal and a refetch-driven removal clock all have an Exa basis. The scheduling algorithm is ours (Q-5/Q-21). Exa's removal-on-refetch makes the **maximum** refetch interval a product parameter (D9).
**Outline delta:** CONFIRMS meta-plan §2.1 consequence 3; EXTENDS 04_A4 F14 (the demand loop now targets refresh as well as growth).

### F2 — Azar et al. (PNAS 2018): the value-weighted freshness optimum is closed-form, thresholded on µ/Δ, and deterministic schedules beat random ones

**Claim:** For pages with request (utility) rate µᵢ, Poisson change rate Δᵢ and total bandwidth R:
- the stationary optimum of F₂(ρ) = Σ µᵢρᵢ/(ρᵢ + Δᵢ) is ρᵢ = √(µᵢΔᵢ/λ) − Δᵢ, found in O(n log n);
- ρᵢ* = 0 "if and only if µᵢ/Δᵢ ≤ λ".

The paper quotes Cho and Garcia-Molina's earlier finding, via Castillo: the freshness optimum "includes ignoring the pages that change too often", and is neither uniform nor proportional to the change rate ("we should penalize the elements that change too often"). A deterministic (fixed-interval) schedule has freshness F(ρ) = Σ µᵢ(1 − e^{−Δᵢ/ρᵢ})/(Δᵢ/ρᵢ) ≥ F₂. An earliest-deadline-first carousel built from the optimal rates "attains 99% of the optimum" in experiments. Remark 4 shows that the binary objective equals an exponentially decaying freshness objective.
**Status:** VERIFIED (read in full). The Cho and Garcia-Molina results are cited **through** this paper. Their own papers were not read (F12).
**Evidence class:** E4
**Evidence:** `https://www.erichorvitz.com/Crawl_1801519115.full.pdf` (author-hosted copy of PNAS 115(32):8099–8103, DOI 10.1073/pnas.1801519115): Problems 1–2, Algorithm 2, Eqs. 6 and 11, Remark 4, Algorithm 3.
**Retrieved:** 2026-11-29T23:31:36Z
**Implication for the spec:** The objective, the threshold structure and the starvation property are known and provable. Use deterministic due times, not random sampling (D1, D2).
**Outline delta:** EXTENDS A6-025/DI-050 (the refresh model now has a fetched E4 anchor).

### F3 — Google's engineering write-up: a per-page "crawl value function", a global multiplier plus per-host multipliers, decentralised per-host workers

**Claim:** Richoux (2018) gives the same model with importance weights w and change rates δ, and maximises Σ (w/(δΔ))(1 − e^{−δΔ}) subject to per-host limits kᵢ and a global limit k₀. Key points:
- The crawl value as a function of time τ since the last crawl is V(τ) = (w/δ)(1 − e^{−δτ}) − w·τ·e^{−δτ}.
- A page is recrawled when V reaches λᵢ + λ₀. Here λᵢ is a per-host multiplier, estimated by a per-host worker from recently crawled pages, and is 0 for unconstrained hosts. λ₀ is estimated centrally and propagated.
- The scheduler is "scan a list and find the top N".
- The post cautions that parameters update asynchronously and host capacities change, so the static solution "is never truly optimal".
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up)
**Evidence:** `https://www.unofficialgoogledatascience.com/2018/07/by-bill-richoux-critical-decisions-are.html`
**Retrieved:** 2026-11-29T23:30Z (between the 23:29:10Z and 23:31:36Z stamps)
**Implication for the spec:** Politeness enters as a **per-host Lagrange multiplier**, computed where the host's queue lives. That matches C1's per-vbucket workbench and C3's per-host capacity (D3).
**Outline delta:** EXTENDS A6-020/DI-045 (host-then-page scheduling gets its optimality argument).

### F4 — Google (Busa-Fekete et al., 2025): threshold policies are optimal with noisy change signals; sitemap signals are poor; decentralised greedy dispatch works at a billion URLs

**Claim:**
- **Model.** Change-indicating signals (CIS) arrive with recall λᵢ and false-positive rate νᵢ. The freshness probability is exp(−αᵢτ_eff), where τ_eff = τ_elap + βᵢ·n_cis, αᵢ = (1 − λᵢ)Δᵢ, βᵢ = −log(νᵢ/γᵢ)/αᵢ and γᵢ = λᵢΔᵢ + νᵢ.
- **Policy.** Any optimal policy is a threshold policy on τ_eff (Lemma 1). The discrete policy "crawl argmaxᵢ V(τ_eff,i)" is "fully decentralized except for the arg max".
- **Signal quality.** For sitemap signals on a Bing dataset, "precision … is below 0.2, and their recall … is below 0.5". Only 4% of URLs had side information, but they carried 26.4% of importance-weighted mass. Treating noisy signals as noiseless (Greedy-CIS) "overly relies on the side information".
- **Production test.** On ≈ 10⁹ URLs from ≈ 10⁴ hosts at 10K pages/s, using signals saved "roughly 10-20% of refresh-crawling bandwidth" on the affected hosts at the same or better freshness. Crawl values were recomputed more often for higher-tier URLs.
- **Waste.** The paper cites an estimate that "up to 53%" of major engines' crawling is redundant.
**Status:** VERIFIED (read: abstract, §2–§6, Appendices E–F)
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/2502.02430v2` (Busa-Fekete, Zimmert, György, Qiu, Sung, Shen, Choi, Subramaniam, Xiao; arXiv v2, 2025-03-19)
**Retrieved:** 2026-11-29T23:29Z–23:31Z
**Implication for the spec:** Signals move a URL's **effective age**, with a per-host learned trust. They never act as a "fetch now" bit. That is the fresh lane's core mechanism (D7). Tiered recomputation of crawl values is a production practice (D2).
**Outline delta:** EXTENDS 15_C1 D5 (hints get a quantitative model: lastmod accuracy becomes (λ, ν) per host).

### F5 — Kolobov et al. (NeurIPS 2019): binary freshness starves sources; complete change observations cut cost by ≥ 50% where they exist

**Claim:** Under the binary penalty C(n) = 1{n > 0}, "for many sources, the optimal ρ* is 0 … This is unacceptable in practice". The harmonic penalty H(n) never starves a changing source. On 18,532,314 URLs crawled daily for 14 weeks:
- the harmonic-optimal policy was near-optimal on the binary cost as well, while the converse failed;
- uniform and change-rate-proportional heuristics "did poorly" (harmonic costs 1,268 and 2,144);
- on the 4% of URLs with complete change observations from sitemaps and other signals, using them gave at least 50% lower cost.

Estimation uses the MLE Σ_{zⱼ=1} aⱼ/(e^{aⱼΔ} − 1) − Σ_{zⱼ=0} aⱼ = 0 (from Cho and Garcia-Molina). Three practical rules accompany it: smooth it with imaginary 0.5 intervals, because the estimate is infinite when every crawl saw a change; use a history *suffix*, because rates are non-stationary; and generalise rates across sources.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.erichorvitz.com/scheduling_reinforcement_learning.pdf` (author copy of NeurIPS 2019 pp. 579–589). The NeurIPS proceedings PDF failed (F12).
**Retrieved:** 2026-11-29T23:32:09Z
**Implication for the spec:** Either change the objective (harmonic) or keep binary value plus an explicit floor. We keep binary value with a floor (D1, D9), because the floor is needed anyway for removal and gone detection, and we name harmonic as the K1 alternative. Estimation follows the MLE with smoothing, suffix decay and pooled priors (D4).
**Outline delta:** EXTENDS A6-025 (censored estimation: now a concrete estimator with known singularities).

### F6 — Upadhyay et al. (AAAI 2020): change rates are only learnable if observation intervals are spread; a clipped moment estimator has confidence bounds

**Claim:** With binary observations, if the intervals are all too short (Σ_{w<1} w < ∞) **and** all too long (Σ_{w≥1} e^{−ξw} < ∞), "any statistic for estimating ξ has non-vanishing bias" (Lemma 2). The paper's estimator works as follows:
- solve p̂ = (1/N)Σ e^{−ξ̃wₙ}, where p̂ is the share of unchanged observations, then clip ξ̃ to [ξ_min, ξ_max];
- this equals the MLE when the intervals are equal, and has a Hoeffding-style confidence interval (Lemma 3);
- explore-and-commit reaches O(√T) regret.

The authors also note that the Azar optimum "does not allocate bandwidth for pages that are changing very frequently", which makes those pages hard to learn.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/1905.12781` ("Learning to Crawl", Upadhyay, Busa-Fekete, Kotłowski, Pál, Szörényi; AAAI 2020)
**Retrieved:** 2026-11-29T23:31:36Z
**Implication for the spec:** Exploration is a correctness requirement for the estimator, not a nicety. Saturated URLs (every observation "changed") get short-interval probes, and intervals are jittered (D4).
**Outline delta:** EXTENDS A6-025 ("an exploration share" now has a stated reason and a target population).

### F7 — Olston & Pandey (WWW 2008): ephemeral content is not worth chasing; longevity-aware recrawl gives better freshness at lower cost

**Claim:** A crawler must "distinguish between ephemeral and persistent content". A "quote of the day" is usually not worth crawling, while content "that persists across multiple page updates" is. Longevity-aware policies "obtain better freshness at lower cost" on real web data.
**Status:** PARTIALLY VERIFIED (abstract and paper page read; the full PDF was not read, so no numbers are cited)
**Evidence class:** E4
**Evidence:** `https://archives.iw3c2.org/www2008/papers/fp597.html`
**Retrieved:** 2026-11-29T23:33Z–23:37Z
**Implication for the spec:** The change definition must measure **persistent main content**: boilerplate-free projection hashes plus materiality. Raw bytes are not the measure. Otherwise the estimator learns the ad-rotation rate (D4).
**Outline delta:** EXTENDS 21_D1 D3 (projection hashes double as the scheduler's change signal).

### F8 — Open-source schedulers adapt a per-URL interval multiplicatively and model neither value nor budget

**Claim:**
- **Apache Nutch `AdaptiveFetchSchedule`** shrinks the interval by `DEC_RATE` (0.2) on change and grows it by `INC_RATE` (0.2) otherwise. Its bounds are 1 minute to 365 days, with optional per-host bounds. `SYNC_DELTA` shifts the next fetch towards the observed modification time. The source warns that rates above 0.4 "may destabilize the algorithm, so that the fetch interval either increases or decreases infinitely".
- **Apache StormCrawler `AdaptiveScheduler`** compares page signatures, handles 304, writes `If-Modified-Since` dates and adapts between 1 h and 2 weeks at configurable rates (0.5).
- Neither has a global budget or an importance weight.
**Status:** VERIFIED (source read)
**Evidence class:** E4 (OSS code)
**Evidence:** `https://raw.githubusercontent.com/apache/nutch/master/src/java/org/apache/nutch/crawl/AdaptiveFetchSchedule.java`; `https://raw.githubusercontent.com/apache/incubator-stormcrawler/main/core/src/main/java/org/apache/stormcrawler/persistence/AdaptiveScheduler.java`
**Retrieved:** 2026-11-29T23:32:21Z
**Implication for the spec:** Multiplicative adaptation is a fine **v0** (one machine, no budget contention), but it is the "change-rate-directed" heuristic that F5 measured as poor once a budget binds. Its instability warning applies to our Λ controller too: bounded steps and hysteresis (D2).
**Outline delta:** none (comparison and evolution material).

### F9 — Google's crawl-budget documentation: budget = capacity limit × demand; demand from popularity and staleness; 304 reuses the cached copy

**Claim:** "A site's crawl budget is determined by two main elements: crawl capacity limit and crawl demand."
- Capacity falls on 5xx, on 429 and on slowdowns.
- Demand comes from perceived inventory, from popularity ("URLs that are more popular … tend to be crawled more often to keep them fresher") and from staleness.
- An unchanged page answering `304` "tells Google to reuse the cached version".
**Status:** VERIFIED
**Evidence class:** E2 (official docs of a comparable engine)
**Evidence:** `https://developers.google.com/crawling/docs/crawl-budget`
**Retrieved:** 2026-11-29T23:32Z
**Implication for the spec:** C3 owns capacity and C2 owns demand. They meet in the per-host multiplier (D3). Popularity-weighted refresh is industry practice, not an invention (D5).
**Outline delta:** CONFIRMS 15_C1 F8's reading.

### F10 — RFC 9110: conditional GET semantics

**Claim:** A 304 means the request "would have resulted in a 200 (OK) response if it were not for the fact that the condition evaluated to false". It carries ETag, Date, Cache-Control and similar fields, and no content. "A recipient MUST ignore If-Modified-Since if the request contains an If-None-Match header field".
**Status:** VERIFIED
**Evidence class:** E4 (standard)
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9110.txt` §13.1.3, §15.4.5 (June 2022)
**Retrieved:** 2026-11-29T23:32:51Z
**Implication for the spec:** Every refresh sends the stored validators, ETag first. A 304 commits a **validation observation** that references the stored body. It advances `t_fetch` and the content head, and it counts as an "unchanged" sample (D9).
**Outline delta:** CONFIRMS A6-025 (conditional GET).

### F11 — Cloudflare Crawler Hints (2021): CDNs can publish change lists per engine; 53% of good-bot traffic is estimated as wasted

**Claim:** Cloudflare estimates "53% of this good bot traffic is wasted". It proposes per-search-engine lists of changed URLs, detected "by hash value or timestamp", signalled "in almost real-time".
**Status:** VERIFIED (blog post 2021-07-28; modified 2026-07-15)
**Evidence class:** E4 (engineering write-up; the figure is the vendor's own estimate)
**Evidence:** `https://blog.cloudflare.com/crawler-hints-how-cloudflare-is-reducing-the-environmental-impact-of-web-searches/`
**Retrieved:** 2026-11-29T23:32Z
**Implication for the spec:** CDN change feeds are one more CIS source class with learned (λ, ν) (D7). The 53% figure supports a cheap change signal. It is not our measurement (`identical_refresh_fraction` stays an E5 assumption).
**Outline delta:** EXTENDS 15_C1 D5 (a candidate source class `cdn_hint`, partner-gated).

### F12 — Sources not read (recorded so they are not cited)

- Cho & Garcia-Molina, "Synchronizing a database to improve freshness" (SIGMOD 2000): `https://courses.cs.washington.edu/courses/cse591d/00sp/cho.pdf` returned a UW login page. **INACCESSIBLE.**
- Cho & Garcia-Molina, "Effective page refresh policies" (TODS 2003) and "Estimating frequency of change" (TOIT 2003): the author host `oak.cs.ucla.edu` gave `curl: (52) Empty reply from server`. **INACCESSIBLE.** Their results appear here only as quoted in F2, F5 and F6.
- NeurIPS proceedings PDF of Kolobov 2019: `SSL_ERROR_SYSCALL` / "Socket is closed". The author copy was read instead (F5).
- Olston & Pandey full PDF; Kolobov et al. SIGIR 2019 (politeness constraints); Coffman–Liu–Weber 1998: not read.

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C2** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C2-01** | Schedule fields in the URL registry and hot set (table fields inside CT-C1-02) | C1 (hot-set materialisation, workbench order), C4 (class tag), K2 | `{next_due (t_due clock), priority (V_cap = µ̂/Δ̂, quantised), refresh_class, crawl_class, sched_reason, sched_gen, owner_epoch}`. C2 is the single writer. A write applies only if `sched_gen` > the stored value and `owner_epoch` is current (INV-12, INV-16) |
| **CT-C2-02** | Change-and-value model (feature-store rows) | D3 (staleness and "gone stale" signals, tier moves), K1, K2, F-stream (source volatility) | Per `url_key`: `{Δ̂, Δ̂_ci, µ̂, µ_prior, freshness_sensitivity, est_buckets[8×2], last_change_t_fetch, change_def_version, saturated}`. Per host: `{λ_host, demanded_rate, cis[source]{recall λ, false rate ν, n}, lastmod_trust, render_share}` |
| **CT-C2-03** | `RecrawlRequest` intake (internal RPC + durable log) | producers: K3 (owner-removal recheck), F-stream (KE source staleness, conflicting claims), K1 (audit/eval probes), D3 (soft-404 or dup re-validation), C1 (verified push) | `{url_key, reason, budget_class, not_before, deadline, request_id}`. Idempotent on `(url_key, reason, request_id)`. Admission is per class against its ceiling. The reply is `ACCEPTED{due}`, `COALESCED{existing_due}` or `REJECTED{reason ∈ do_not_fetch, robots, class_full}` |
| **CT-C2-04** | Budget plan and class ledger (control-plane artefact + telemetry) | C4 dispatcher, C1 workbench, K2, K4 | Versioned `{class → floor, ceiling, borrow_order}`; live `{Λ_class, Λ_render, consumption per window, backlog}`. Changes go through the plan version (forward-only, `op_id`) |
| **CT-C2-05** | `ServedDocAggregate`, a refinement of **CT-018** (H2/H5 produce; C2 defines) | C2, D3, K1 | `{window (UTC day), region, doc_key, finalist_imps_bucket, returned_imps_bucket, contents_reads_bucket, stale_miss_count, live_changed_count, recency_share_bucket, distinct_tenant_bucket}`. Excludes ZDR and region-pinned traffic. A row is emitted only if distinct tenants ≥ k (k = 3, PROPOSED, as 51_J2); otherwise it folds into a `host_key` row under the same gate |
| **CT-C2-06** | `crawl_class` + `sched_reason` on dispatch items and observations (fields added to CT-C1-03 items and CT-B3-10 metadata) | C4, E4 (pipeline priority hint), K2 (lane populations), lineage (INV-5) | `crawl_class ∈ {refresh_t0, refresh_t1, refresh_t2, fresh, discovery_new, discovery_retest, discovery_explore, poll, push_verify, hygiene, probe, audit, recrawl_request, campaign}`; `lane_hint ∈ {fresh, normal, bulk}` |

**Consumed by C2:**
- CT-C1-02 registry change feed (new admissions, state, hints);
- CT-C1-06 host and domain records (discovery budgets `B_d`, `hub_yield`, `lastmod_accuracy`);
- **CT-B3-10** `ObservationCommitted` (folded CT-074: status, digest, validators, projection hashes from 21_D1, `g`);
- C3's per-host capacity record (a C3 contract, assumed shape `{host_key, ip_group, max_rate, crawl_delay, health, epoch}`; flagged for X2);
- D3's value-tier assignment and quality scalars (24_E1 doc scalars);
- CT-018 parts from J1 (request counters), H1 (class × facet counts) and C1 (`DemandGap`, `RequestedUrlAggregate`);
- CT-B3-07 deny set (folded CT-071), mirrored as `do_not_fetch`;
- CT-064 worksheet envelopes.

---

## 4. Data model

**Schedule fields** (in the CT-C1-02 row and the hot-set entry; C2 writes them):

| Field | Meaning | Bytes |
|---|---|---|
| `next_due` | planned dispatch time on the new physical clock `t_due` (minutes since epoch) | 4 |
| `priority` | quantised V_cap = µ̂/Δ̂ (orders a host's overdue work; D3) | 2 |
| `refresh_class`, `crawl_class` | tier envelope and current class (CT-C2-06) | 1 |
| `sched_reason` | enum: periodic, signal, demand, floor, probe, request, explore | 1 |
| `sched_gen` | monotone per URL; makes schedule writes idempotent | 4 |
| `owner_epoch` | vbucket lease epoch (from C1) | 4 (shared) |

**Change-model record** (feature store, ≈ 32 B):
- `est_buckets`: 8 interval buckets spaced ×4 (≈ 15 min, 1 h, 4 h, 16 h, 2.7 d, 10.7 d, 43 d, 170 d). Each holds exponentially decayed counts of {changed, unchanged} observations whose interval fell in the bucket (fp16 each). Decay half-life is PROPOSED at 90 days. That is F5's history suffix, and it bounds non-stationarity.
- `last_change_t_fetch`; `change_def_version` (the D1 projection version the counts refer to); `saturated` (the last m ≥ 4 observations all changed).

**Value record** (feature store, ≈ 12 B): `µ_prior` (from D3 tier and quality, host demand and topic), `µ̂` (the posterior), `freshness_sensitivity` ∈ [0, 1] (the recency-facet share), `µ_as_of` (the last aggregate day folded in).

**Host schedule record** (≈ 1 KB, inside C1's host record): `λ_host` (the politeness multiplier), `demanded_rate` and `capacity` (from C3), per-source CIS statistics `(λ, ν, n)` for sitemap, feed, websub, push, cdn_hint and http_last_modified, `render_share`, the overdue backlog, and the `T_max` override (bounded by policy).

**Class ledger** (control plane): per class, `floor`, `ceiling`, `borrow_order`, `Λ_class`, a minute-level consumption histogram and the backlog.

**Durability.** Schedule fields and model records are durable rows: registry and feature-store versions, written under the vbucket owner's epoch. The in-memory structures (C1's workbench, and C2's per-host threshold state) are caches and are rebuildable (REQ-C1-08).

---

## 5. Design

```
  CT-018 parts ─────────────┐        ┌──────────── C2 SCHEDULER (per vbucket owner, co-located with C1) ─────────────┐
  (J1, H1, C1, CT-C2-05)    │        │                                                                               │
  D3 tier + quality ────────┼──────▶ │ value model  µ̂ = shrink(demand, prior) · (1 + s·freshness_sensitivity)       │
  CT-B3-10 outcomes ────────┼──────▶ │ change model Δ̂ (MLE over decayed log-interval buckets; host/pattern prior)   │
  (304, digest, projection) │        │ CIS model    τ_eff = τ + β_host,src · n_signals                               │
  C1 hints (lastmod, feed,  │──────▶ │ crawl value  V(τ_eff) = (µ̂/Δ̂)·R₁(Δ̂·τ_eff)                                   │
   websub, push, cdn_hint)  │        │ due time     next_due = t_last + ι(Λ_class + λ_host + Λ_render·r)            │
  C3 host capacity ─────────┼──────▶ │ floors       next_due ≤ t_last + T_max(tier) · probes · RecrawlRequest       │
  CT-C2-03 requests ────────┘        └──────────────┬─────────────────────────────────────────────┬──────────────────┘
                                                    │ CT-C2-01 schedule fields (sched_gen, epoch)  │ demanded-rate forecast
                                                    ▼                                               ▼
                       C1 hot due set (≤ 7 d) → workbench per host ◀── C3 readiness       BUDGET CONTROLLER (central)
                                                    │                                     Λ_class, Λ_render per window
                               GetReady (CT-C1-03, crawl_class) → C4 fetch (g) → observation layer (CT-B3-10)
                                                    └────────────────── outcomes loop back to the change model ─┘
```

**The reschedule path for one outcome** (≈ 1.1×10⁵/s):
1. CT-B3-10 arrives for `(url_key, g)`. Skip it unless `g` > `applied_g` (INV-13, INV-16).
2. Classify the outcome against the previous observation of the same change-definition version. The classes are: unchanged (304, identical digest, or projection below the materiality gate), changed (material projection change), or a status event (gone, redirect, robots, noindex, error).
3. Fold the sample (interval a, changed?) into its bucket. Re-solve Δ̂ (a 1-D monotone root, ≈ 20 iterations, sub-microsecond). Update the CIS statistics for any signals that arrived in the interval.
4. Compute ι from the current Λ values, the host multiplier and the render cost. Clamp it by `T_max` and by the probe rule. Write `next_due`, `priority` and `sched_gen + 1`.
5. Status events take their own ladders (D9): a gone retry ladder, redirect handling to C1, and a noindex recheck cadence.

**The dispatch path.**
- C1 materialises URLs with `next_due ≤ now + 7 d` into the hot set. The workbench holds per-host queues.
- When a class's due work falls below its capacity, the dispatcher is **work-conserving**: it takes the next items early, in `next_due` order.
- When due work exceeds capacity, overdue items within a host are served in descending `V(now)` order.
- Signals and requests (fresh lane) insert with `next_due = now`, inside the reserved headroom.

**The budget-controller loop** (every 5 min):
- Each vbucket reports a forecast histogram of due counts per class for the next 24 h, plus its backlog.
- The controller moves Λ_class to equate the forecast with the class envelope. Its steps are bounded (≤ 5% per hour) with hysteresis (F8's instability warning).
- It publishes a new CT-C2-04 version. New Λ values apply at each URL's next reschedule.
- A daily re-time pass covers hot-set entries whose due time would move by more than 10%.

---

## 6. Decisions

### D1 — The objective: value-weighted freshness by a crawl-value threshold, plus floors and exploration

**Decision:**
- **Maximise** Σᵢ µᵢ·P(fresh) under the envelopes. µᵢ is the expected use rate (D5). A page is fresh when no **material** change has happened since its last observation (D4).
- **Policy:** crawl when the crawl value V_i(τ_eff) = (µᵢ/Δᵢ)·R₁(Δᵢτ_eff) reaches the summed multipliers of D3.
- **Add-ons:** a hygiene ceiling `T_max(tier)` (D9), a probe share (D4) and an exploration share for discovery (C1 D9's 10%).

**Options considered:**
- (a) uniform cadence per tier (B2's literal periods);
- (b) interval proportional to change rate;
- (c) multiplicative adaptive intervals (Nutch/StormCrawler, F8);
- (d) the harmonic-staleness objective (F5);
- (e) age (time since change) minimisation;
- (f) model-free RL;
- (g) the chosen threshold policy with floors.

**Why not the others:**
- (a) and (b) are dominated: F2 quotes the result that neither is optimal, and F5 measured both as poor.
- (c) ignores value and budget. It is our v0 only.
- (d) avoids starvation inside the objective, but costs a per-source equation solve, and we need T_max anyway for removal and gone detection. It stays the named K1 challenger (OQ 3).
- (e) favours fast-changing pages, which is the opposite of what agents' top-k needs.
- (f) is "computationally infeasible in large-scale environments" (F4) and needs training (HD-9).

**Evidence class:** E4 (F2–F6), E5
**Invariant:** INV-6 (every fetch is charged to a class envelope); proposed **INV-C2-b** (bounded staleness for served docs).
**Failure mode:** The optimum starves exactly the fast-changing, valuable-looking pages that an agent asks about with `maxAgeHours`. *Detect:* the stale-miss rate in CT-C2-05 per host. *Recover:* the stale-miss count raises µ̂ (D5), and live fetch (C6) covers the residual, disclosed by `observedAt` (B1 D10).
**Implication for the spec:** K1 owns the objective's evaluation (D10). B2's tier periods become envelopes (CT-C2-04).
**Outline delta:** EXTENDS 13_B2 D2 (from "periods per tier" to "envelopes per tier, value-optimal inside"); EXTENDS A6-025.

### D2 — Encoding: due times from the threshold, a slow budget controller and a work-conserving dispatcher

**Decision:**
- **Due time.** By Lemma 1 of F4, the optimal policy crawls when τ_eff ≥ ιᵢ. So C2 stores `next_due = t_last + ιᵢ`, where ι = R₁⁻¹(Λ_eff·Δ̂/µ̂)/Δ̂. A tabulated inverse costs one lookup. If µ̂/Δ̂ ≤ Λ_eff, then ι = ∞, clamped by `T_max`.
- **Controller.** Λ_class is set by a central controller from the forecast due histograms (§5). The steps are bounded.
- **Dispatcher.** It is work-conserving: early pick when under capacity, `V(now)` order when over.
- **Recomputation.** Crawl values are recomputed at each outcome, and in a daily re-time pass over the hot set. Higher-value URLs are recomputed more often (F4 Appendix F practice).

**Options considered:**
- (a) a global greedy argmax over all URLs at every slot (F4's Algorithm 1);
- (b) solve Azar's rates centrally, then an EDF carousel (F2);
- (c) periodic batch re-solve of all intervals;
- (d) the chosen due-time encoding.

**Why not the others:**
- (a) needs a global priority structure over 10¹¹ URLs. F4 itself shards the bandwidth and tiers the recomputation.
- (b) needs a global solve whenever any µ or Δ moves (F4 §5 says exactly this).
- (c) lags by a day for fresh-lane events.
- (d) reuses C1's hot set, ordered by `next_due`, unchanged. It is decentralised, and Λ changes propagate within one refetch cycle per URL.

**Evidence class:** E4 (F2, F3, F4, F8), E5
**Invariant:** proposed **INV-C2-a** (budget conservation: per class and window, dispatched ≤ ceiling; no class below its floor while it has due work); INV-12 (schedule writes fenced by `owner_epoch` + `sched_gen`).
**Failure mode:** Controller oscillation: Λ chases a diurnal backlog and intervals swing (F8's instability). *Detect:* the variance of Λ_class and of the due-rate forecast error. *Recover:* clamp steps, widen hysteresis, freeze Λ, and fall back to the last plan version.
**Implication for the spec:** C1's hot set needs no new index. K2 exports Λ per class and the forecast error.
**Outline delta:** REFINES 15_C1 §5 dispatch step 1 ("C2 writes `next_due` and `priority`").

### D3 — One multiplier per scarce resource: class envelope, host capacity, render fleet

**Decision:**
- **Dispatch rule.** Dispatch when Vᵢ ≥ Λ_class(i) + λ_host(i) + Λ_render·rᵢ, where rᵢ = 1 if the URL's expected profile renders (C5's per-host render share), else 0. Byte and time costs are ≈ 10× and 6× (N14).
- **λ_host** is computed by the vbucket owner for each host whose demanded rate exceeds C3's capacity: it is the smallest multiplier that brings that host's due rate under capacity. For unconstrained hosts it is 0 (F3).
- **IP groups.** Shared-IP groups spanning vbuckets get an IP-group multiplier from C3's cross-partition budget (15_C1 open question 9).
- **`priority`** stores the cap µ̂/Δ̂, so a host's backlog is drained in value order.

**Options considered:** (a) hard quotas only (per class, per host); (b) round-robin within a host; (c) the multiplier form.
**Why not the others:**
- (a) wastes capacity whenever one constraint binds and another does not.
- (b) spends a constrained host's few fetches on its least valuable pages.
- (c) is the KKT condition of the constrained problem (F3), and it decomposes per host.

**Evidence class:** E4 (F3, F9), E5
**Invariant:** INV-6; C3's politeness bound is never exceeded by C2's plan (C3 enforces it again at dispatch).
**Failure mode:** A host's capacity collapses (5xx/429; F9). Its backlog grows and λ_host rises until its intervals lengthen. *Detect:* overdue backlog per host versus capacity. *Recover:* λ_host lengthens intervals at the next reschedule, and `T_max` breaches are counted as `host_unavailable`, not as scheduler faults.
**Implication for the spec:** C3 publishes capacity as a versioned record. C5 publishes the per-host render share.
**Outline delta:** EXTENDS A6-020 (weighted fair host selection now has a value basis).

### D4 — The change model: material change, censored MLE with pooled priors, decayed buckets, and probes

**Decision:**
- **What "changed" means.** The D1 embedding or dedup projection hash differs from the previous observation's, **and** the materiality gate passes. This is the same gate as INV-24. Separately, `claim_changed` (exact claim-projection hash) and `links_changed` (the outlink set; hubs) are tracked.
  - Comparisons happen only within one `change_def_version`. A projection-version change contributes no sample, so an extractor release never looks like a change wave.
  - 304s and identical digests are "unchanged".
- **Samples.** Background fetches, probes and audits contribute. So do live-fetch observations admitted through write-back, because request times are independent of the change process and the MLE handles irregular intervals.
- **Estimator.** The MLE of F5, Σ_{changed} a/(e^{aΔ} − 1) = Σ_{unchanged} a, is evaluated over the 8 buckets at their representative intervals. Imaginary 0.5 intervals smooth it, and it is clipped to [Δ_min, Δ_max] (F6).
  - A hierarchical prior (host × `pattern_id` from C1 × tier) enters as pseudo-counts that decay as real samples accrue.
  - New URLs start at their pattern's posterior.
  - News-class hosts get a young-document schedule (refetch at ≈ 1 h, 6 h, 24 h after `t_disc`), because early edits are common. This is E5, PROPOSED, and K2 measures it.
- **Identifiability.** A URL is *saturated* when ≥ 4 consecutive observations changed. Saturated URLs with V_cap above Λ/4 get one probe at a/4. All intervals carry ±10% jitter. The probe share is 2% of refresh (N10).
- **Trusted `Last-Modified`.** Where a host's header is accurate (per-host trust, the same scoring as C1's `lastmod_accuracy`), the header date is recorded as the change time inside the interval, which tightens the estimate.

**Options considered:**
- (a) a binary EWMA of "changed?" per URL;
- (b) the Nutch multiplicative interval (F8);
- (c) a per-URL full observation log;
- (d) a trained change predictor from page features;
- (e) the chosen bucketed MLE with priors.

**Why not the others:**
- (a) and (b) confound the interval with the rate: the same 50% "changed" share means different rates at different intervals.
- (c) costs 10× the bytes for no gain past the decay horizon.
- (d) is model training (HD-9). Fitting scalar statistics is tuning (Q-38 ruling).

**Evidence class:** E4 (F5, F6, F7), E2 (21_D1 D3), E5
**Invariant:** INV-2 (the change definition is versioned); INV-13/INV-16 (one sample per `(url_key, g)`); INV-24 (one shared materiality gate).
**Failure mode:** A site injects per-request noise into its main text (a token, a counter) to look "always changed" and attract crawl. *Detect:* the host's change share is high while `claim_changed` and the embedding distance stay negligible. *Recover:* raise the materiality threshold for that host template (a D1 profile), and decay the counts.
**Implication for the spec:** D1 exposes the projection hashes and the materiality verdict in CT-B3-10. E1 stores the 32 B record. K2 exports the Δ̂ distribution per tier (REQ-C2-17).
**Outline delta:** EXTENDS A6-025 (censored estimation) and 21_D1 D3.

### D5 — The value model: demand shrunk to priors, freshness sensitivity, and loop controls

**Decision:**
- **µ̂** = Gamma–Poisson posterior: (a·µ_prior + Σ_w impressions_w·decay) ÷ (a + Σ_w decay).
  - Impressions are a weighted sum: rerank-finalist impressions at weight 0.25, returned results at 1, Contents reads at 1, and stale-miss live fetches at 2.
  - `µ_prior` comes from D3's tier and quality scores, the host's served-document demand and the topic's `DemandGap` level.
  - `a` = 7 pseudo-days (PROPOSED).
- **Freshness sensitivity.** The multiplier (1 + s·recency_share) gives value to documents served to time-faceted queries (`recency`, `window`, `live`; 12_B4 facets, CT-061). s = 3 is PROPOSED.
- **Loop controls.**
  - µ̂/µ_prior ≤ 16 (cap).
  - Finalist impressions count too, which dilutes position bias.
  - The 10% exploration share stays out of the demand path.
  - A doc's demand weight cannot change its value tier; only D3 can.

**Options considered:** (a) static value from tier and link reputation only; (b) raw demand counts; (c) the shrunk, capped posterior.
**Why not the others:**
- (a) ignores the disclosed demand loop (F1) and agents' heavy-tailed usage (N12).
- (b) is a rich-get-richer loop: fresher docs get served more and refreshed more. It can also be gamed by a few tenants.
- (c) lets demand reorder within envelopes without moving them.

**Evidence class:** E1 (F1), E2 (F9 "popularity"), E5
**Invariant:** proposed **INV-C2-c** (scheduling consumes aggregates only; no single tenant can raise a URL's weight past the k-gate and the cap); INV-10.
**Failure mode:** A feedback runaway: a cluster of near-duplicate pages wins impressions and takes T1's envelope. *Detect:* the share of the envelope held by the top 1% µ̂/µ_prior. *Recover:* the cap and dedup-cluster collapsing (D3 counts one impression per cluster).
**Implication for the spec:** H2/H5 emit impressions (CT-C2-05). D3 publishes µ_prior inputs.
**Outline delta:** EXTENDS 04_A4 F14.

### D6 — Budget allocation across crawl classes: floors, ceilings, a floating pool and a borrow order

**Decision:** CT-C2-04 plan v1 (PROPOSED shares of 9.55×10⁹ attempts/day):

| Class | Floor | Ceiling | Notes |
|---|---|---|---|
| refresh_t0 / t1 / t2 | 21% / 12% / 21% | +50% each | floors are 80% of B2 D2's envelopes (T0 26.2%, T1 15.0%, T2 26.2% of attempts, at attempts = successes × 1.25) |
| discovery (new, retest, explore, poll, push_verify) | 26% | 40% | 80% of B2's 32.7%; C1 D9's split inside it |
| fresh headroom | 5% (reserved) | 10% | charges the URL's own tier or discovery account (D7) |
| hygiene + probe + audit + recrawl_request | 4% | 8% | D9, D4, D10 |
| floating pool | 11% | — | allocated by marginal crawl value across classes, then work-conserving |

- **Borrow order under pressure:** the fresh lane borrows from discovery first and from refresh_t2 second (B2 D2), and never from refresh_t0 or hygiene.
- **Retuning:** K4 retunes the shares monthly from cost per newly useful document (A6-042 funnel).

**Options considered:** (a) fixed quotas only; (b) one global currency (a single Λ across all classes); (c) floors and ceilings plus a floating pool.
**Why not the others:**
- (a) idles budget when a class runs dry.
- (b) needs commensurable value across refresh and discovery. A new URL's value is an exploration estimate, so a single currency systematically starves discovery and hygiene, which have no freshness value at all.

**Evidence class:** E5 over E4 (F3, F4) and B2 D2
**Invariant:** INV-C2-a; INV-6.
**Failure mode:** A news surge plus a fleet loss at once. *Detect:* fresh-lane backlog and LR1 breach. *Recover:* the borrow order applies, floors hold, and K2 reports which envelope paid.
**Implication for the spec:** B2 gains the plan's shares as assumptions. X4's v0 has a one-row plan.
**Outline delta:** REFINES 13_B2 D2 failure-mode mitigation into a plan artefact; CONSUMES 15_C1 D9.

### D7 — The fresh lane (T3), acquisition half: effective age from signals, reserved headroom, and lane LR1

**Decision:**
- **Signal model.** Each change-indicating signal for URL *i* from source class *s* adds β_{h,s} = −ln(ν_{h,s}/γ_{h,s})/α to τ_eff (F4). Here (λ, ν) per host and source are estimated by the MLE of F4 Appendix E from our own fetch outcomes after signals.
  - Sources: news sitemaps and feeds (C1), WebSub, verified push, trusted `Last-Modified` deltas, `cdn_hint` (partner-gated; F11) and KE events (an entity in breaking change via a `RecrawlRequest`).
  - Until n ≥ 20 signals, a host uses its source class's prior (sitemaps pessimistic: precision 0.2, recall 0.5; F4).
  - A high-precision signal makes β large, so the URL is due at once. A noisy signal gives a bounded bump.
- **Demand trigger.** A host or topic whose `stale_miss_count` or `DemandGap` spikes beyond 4σ of its weekly baseline gets a temporary freshness-sensitivity boost for 24 h, applied to its served documents.
- **Headroom.** 5% of attempts (5,529/s) are reserved for `fresh`. They are work-conserving, so unused headroom drains the floating pool. Each fetch is charged to the URL's own account (tier or discovery), so B2's totals are not double-counted.
- **Lane and lineage.** New lane **LR1 signal → refetch**, from `t_signal` (a new clock: durable receipt of the signal) to `t_fetch`. PROPOSED p50 ≤ 2 min and p99 ≤ 15 min for signals with learned precision ≥ 0.5. Observations carry `lane_hint = fresh` (CT-C2-06), so E4 may prioritise them. Update-to-searchable is then LR1 + L1i, as C1's LD2 + L1i is for new URLs.

**Options considered:**
- (a) a separate fresh index and crawl budget (the superseded "batch-first + fresh lane", CF-027);
- (b) treat every signal as "changed now" (F4's Greedy-CIS);
- (c) poll-only;
- (d) the chosen effective-age mechanism.

**Why not the others:**
- (a) contradicts HD-2 (one engine; the index half is a short Δ in G5) and duplicates accounting.
- (b) over-crawls hosts whose sitemaps touch `lastmod` daily (precision < 0.2).
- (c) wastes the 10–20% bandwidth saving that signals measurably buy (F4), and the ≥ 50% cost reduction on complete-observation URLs (F5).

**Evidence class:** E4 (F4, F5, F11), E5
**Invariant:** INV-7 (`t_signal` registered; LR1 names its start, end and population); INV-5 (`sched_reason = signal`, with the source recorded).
**Failure mode:** A sitemap flood: a CMS bug stamps every URL's `lastmod` hourly. *Detect:* a fall in signal precision per host (fetch-after-signal found unchanged). *Recover:* ν rises and β falls toward 0, and the signals stop moving due times. No manual block is needed.
**Implication for the spec:** C1 forwards hint events with receipt time. E4 honours `lane_hint`. G5's delta cadence stays the index half (HD-2; 14_B3 D6).
**Outline delta:** EXTENDS HD-2 (the fresh lane's acquisition half); resolves T3's "change- and demand-driven recrawl"; consistent with CF-027 (no delta-index claim here).

### D8 — The demand-feedback contract: what serving reports, and how privacy holds

**Decision:**
- **Production.** CT-C2-05 is produced per region by an in-memory aggregator fed by H2/H5's per-request finalist and result lists. Lists are held ≤ 1 h in memory and never persisted as rows. Hourly partials merge into a daily table: ≈ 10⁹ rows/day, ≈ 24 GB, 90-day retention (N11).
- **Exclusions.**
  - ZDR teams contribute nothing per document: only J1's content-free counters (51_J2's rule).
  - Region-pinned tenants contribute nothing (51_J2 D7).
  - A row needs ≥ k distinct tenants. Below k it folds into the `host_key` row under the same gate.
- **Stale-miss counters** come from C6: a `maxAgeHours` request found the head too old (B1 D10 rows 2/5/8b). `live_changed` means the live copy differed from the head by the D4 gate.
- **Direction.** Aggregates flow to the home region only as aggregates (INV-10). Nothing flows back per request.

**Options considered:** (a) consume raw query logs; (b) only C1's topic gaps and requested-URL aggregates; (c) per-document served aggregates.
**Why not the others:**
- (a) violates ZDR and the "never read raw queries" posture (F1).
- (b) cannot rank refresh among documents already served, which is where 87% of the budget goes.
- (c) uses output the system already chose to show. The document is in the public index, so there is no capability-URL risk (unlike 15_C1 D7).

**Evidence class:** E1 (F1), E2 (51_J2, 11_B1 ZDR), E5
**Invariant:** INV-C2-c; INV-10; the ZDR profile.
**Failure mode:** A demand-feed outage. *Detect:* `µ_as_of` lag. *Recover:* fail static. µ̂ holds, flagged stale, and after 14 days decays to µ_prior. It never drops to zero.
**Implication for the spec:** H2/H5 add the emission hook. J2's RK-J2-4 (EU and ZDR demand starvation) applies. EU served-set refresh relies on priors and topic gaps.
**Outline delta:** EXTENDS CT-018 (a fourth part, next to J1, H1 and C1's).

### D9 — Hygiene and correctness scheduling: ceilings, status ladders, conditional GET and targeted requests

**Decision:**
- **Ceilings.** T_max = 3 d (T0), 21 d (T1), 120 d (T2), PROPOSED. Every served `doc_key`'s head is re-observed within T_max unless its host is blocked or unavailable (counted). Cost ≤ 37.5% of T2's envelope (N8). Removal-by-refetch latency for noindex is then ≤ T_max + RM1 (N9).
- **Conditional GET.** Every refresh sends `If-None-Match` (the ETag) and `If-Modified-Since` (F10). A 304 commits a **validation observation**: same body digest, new `t_fetch`. It advances the content head (W1) and counts as "unchanged". `maxAgeHours` correctness depends on this.
- **Status ladders.**
  - **Gone (404/410):** refetch at 1 d, 7 d and 30 d, then hand to D3 for de-serving.
  - **5xx and timeouts:** exponential backoff inside C3's capacity.
  - **Redirect:** handed to C1 (alias edge). The target is scheduled as `discovery_retest`.
  - **Noindex-suppressed URLs** (basis `noindex`, which an observation can lift) are rechecked at the tier's T_max, so a lifted noindex is eventually observed. Owner, legal and erasure bases are never fetched (`do_not_fetch`).
- **`RecrawlRequest`.** Accepted reasons: `owner_removal_check` (K3; deadline 1 h), `ke_staleness` (F-stream), `audit`/`probe` (K1), `revalidate` (D3), `push_verified` (C1). Each charges `recrawl_request` or `hygiene` and is coalesced with any earlier due.

**Options considered:** (a) no ceiling: trust value; (b) a uniform ceiling for all tiers; (c) per-tier ceilings plus ladders.
**Why not the others:**
- (a) leaves static and low-value pages unobserved indefinitely (F2's ρ = 0, and ι → ∞ as Δ → 0). Gone and noindex pages would then be served indefinitely.
- (b) at 45 d costs 100% of T2's envelope; at 180 d it leaves T0 removals slow.

**Evidence class:** E2 (F1 crawler page; 14_B3 D11), E4 (F2, F10), E5
**Invariant:** INV-C2-b; INV-4 (a removal basis that bars fetching is never scheduled); INV-1 (a validation observation is a new immutable row).
**Failure mode:** A T2 host blocks crawling (robots or firewall). Its documents age past T_max. *Detect:* the age-at-serve tail per host. *Recover:* report the breach as `host_unavailable`. D3 may demote or de-serve after policy N days. Robots does not de-index (Exa-exact; 14_B3 D11).
**Implication for the spec:** C4 stores validators per representation. E1 supports validation observations (pointer rows). K3 gets a recrawl hook for owner requests.
**Outline delta:** EXTENDS 14_B3 D11 (the refetch clock behind noindex removal is now bounded); REFINES 15_C1 D9 ("suppressed" stays absorbing for discovery, but basis-`noindex` URLs keep a hygiene recheck; flagged for X2).

### D10 — Measurement: staleness-at-serve audits, age-at-serve, lineage and lane metrics

**Decision:**
- **Staleness-at-serve (SAS).** Each day, 10⁵ audit fetches go out, impression-weighted from CT-C2-05, stratified into ~16 slices (tier × freshness sensitivity × region × render). Each re-fetches immediately and measures whether the D4 gate says the source changed since the **indexed** observation. SAS is the impression-weighted share that changed, with ±1 pp per slice (N13).
- **Age-at-serve.** For every impression, now − `t_fetch` of the indexed observation, as mergeable histograms per tier (INV-7).
- **Model-based freshness** Σ µ̂·e^{−Δ̂·age} is reported and checked against SAS. Calibration error is itself an alarm.
- **Change gate.** A plan or parameter change ships only if no slice's SAS regresses by more than 1 pp (worst-slice rule, like Q-38 B16).
- **Lineage.** Every observation carries `crawl_class`, `sched_reason`, and V/Λ at dispatch, which answers "why fetched now?" (INV-5).
- **Lanes:** LR1; LD1/LD2 (C1); L1c, L1i (B3); the funnel admitted → scheduled → fetched → changed → indexed → served (A6-042).

**Options considered:** (a) model-based freshness only; (b) the change share among refreshes; (c) impression-weighted audits.
**Why not the others:** (a) is circular, because it trusts the model it evaluates. (b) measures the scheduler's sampling, not what agents read: a scheduler that refreshes only static pages scores perfectly.
**Evidence class:** E5 over E4 (F2's objective is defined per request)
**Invariant:** INV-7; INV-5.
**Failure mode:** The audit is biased by its own fetch identity (blocked or rate-limited audits look "unchanged"). *Detect:* audit error-rate parity with background fetches. *Recover:* exclude failed audits from the numerator **and** the denominator, and report them counted.
**Implication for the spec:** K1 owns SAS and gates. K2 owns the histograms. The audit class charges `hygiene`.
**Outline delta:** EXTENDS 14_B3 D3 (lane LR1; a user-facing freshness quality metric next to the latency lanes).

### D11 — Partitioning, fencing and recovery

**Decision:**
- **Placement.** The C2 scheduler runs inside each C1 vbucket owner (4,096 vbuckets; ≈ 27 reschedules/s each), under the same lease epoch.
- **Writes.** Schedule writes carry `sched_gen` and `owner_epoch`. The registry and hot set reject a stale epoch (INV-12).
- **Controller.** The budget controller is a single leased service publishing CT-C2-04 versions with `op_id`. If it is lost, vbuckets keep the last plan (fail static).
- **Recovery.** A new owner rebuilds per-host λ_host and the threshold state from the host records and the hot set within one controller period.

**Options considered:** (a) a separate scheduler service with its own copy of URL state; (b) co-location.
**Why not the others:** (a) doubles the 10¹¹-row state and adds a cross-service consistency problem between due times and the hot set.
**Evidence class:** E5 over 15_C1 D4, 14_B3 D12
**Invariant:** INV-12, INV-16; REQ-C1-08 (caches rebuildable).
**Failure mode:** A zombie owner (lease lost during a GC pause) writes due times. *Detect:* epoch rejects at the hot set. *Recover:* none needed. A rejected write is a no-op, and the new owner reschedules on the next outcome.
**Implication for the spec:** C1's owner process hosts C2 logic; E1's feature store holds C2 records.
**Outline delta:** CONFIRMS 15_C1 D4 partitioning.

---

## 7. Deep dives (mechanism → invariant → decision)

**7.1 Why the optimal scheduler refuses some pages.**
- *Mechanism.* A fetch of page *i* buys freshness only until the next change. At interval τ the time-averaged freshness is (1 − e^{−Δτ})/(Δτ) (N1). For a page changing hourly, a daily fetch buys 4.2% freshness, while the same fetch on a daily-changing page buys 63%.
- The crawl value saturates at µ/Δ as τ → ∞. If even the saturated value is below the price Λ, no interval is worth paying for (F2).
- In N3's example, intervals *shrink* as Δ rises from 1/yr to 1/d, then jump to "never" at 4/d.
- *Invariant.* INV-C2-b keeps "never" from meaning "never observed".
- *Decision.* D1, D9. The product consequence is disclosure: the page is served with `observedAt`, and an agent that needs it current asks with `maxAgeHours` (B1 D10).

**7.2 Why live fetch is a refresh, and what proactive refresh then buys.**
- *Mechanism.* With write-back admitted (public, non-ZDR, not noindex; 14_B3 D7), a `maxAgeHours: N` request that misses triggers a live fetch, and that fetch becomes the head. Later requests within N hours hit the cache. So live fetches per URL are already bounded near one per N hours (plus coalescing within 60 s; B1 D10).
- Proactive refresh therefore saves **latency**: `T` up to 10 s versus a 150 ms cached read. It also smooths per-host load. It does not save fetches.
- Where write-back is not admitted (ZDR, region-pinned, tenant-private), every miss is a live fetch.
- *Invariant.* INV-1 (live observations are ordinary observations); INV-10.
- *Decision.* D5 weights stale misses ×2 as a latency-value proxy. D8 counts them only from non-ZDR, non-pinned traffic, and D4 accepts admitted live observations as change samples.

**7.3 Why sampling at one long interval cannot learn a fast rate.**
- *Mechanism.* If every observation interval is long (e^{−Δa} ≈ 0), each sample says "changed", so the likelihood is flat for all large Δ. The rate is unidentifiable (F6 Lemma 2), and the MLE diverges (F5).
- *Decision.* D4 gives saturated URLs a probe at a/4 and jitters every interval. The cost is 2% of refresh, and it is what keeps the estimate honest for exactly the URLs the optimum is about to stop crawling.

**7.4 Why signals move age, not the queue.**
- *Mechanism.* A signal of precision p means the page changed with probability p. Its Bayes-optimal effect on P(fresh) is a multiplicative factor ν/γ, equivalent to β extra seconds of age (F4).
- A perfect signal (ν = 0) makes β infinite, so the URL is due now. A useless one (ν/γ → 1) makes β zero.
- *Invariant.* INV-5 (the signal source is recorded).
- *Decision.* D7. Learned β per host and source turns sitemap quality into a number C1's `lastmod_accuracy` can share.

**7.5 How a news update gets in within minutes.** Take a feed item edited at 10:00:00:
1. The WebSub ping is received at 10:00:05 (`t_signal`).
2. β for that host's WebSub channel is large (measured precision 0.9), so the URL's τ_eff passes ι at once and `next_due = now`, inside the fresh headroom.
3. C3 readiness permits it at 10:00:40, and `t_fetch` = 10:00:41. LR1 ≈ 36 s.
4. The observation carries `lane_hint = fresh`. L1i p50 ≤ 5 min gives retrievable by ≈ 10:05. Exa's ≈ 3 min crawl→retrievable p50 is context, not our target (14_B3 D3).

---

## 8. Trade-offs and alternatives (by mechanism)

| Choice | Mechanism | How it works | Fits when | Our position |
|---|---|---|---|---|
| Revisit policy | Uniform per tier | every doc of a tier at the same period | v0; tiny corpora; no change data | rejected at scale: dominated (F2, F5) |
| | Change-proportional | interval ∝ 1/Δ | never optimal for freshness | rejected (F2's quoted result; F5 measured) |
| | Multiplicative adaptive (Nutch 0.2 / StormCrawler 0.5, F8) | shrink on change, grow on no change, bounded | single node, no budget contention | **v0** policy, with conditional GET |
| | Binary-freshness threshold (Azar; Google blog; F2–F4) | crawl when V(τ) ≥ Λ | known µ, Δ; global budget; tolerates starvation | **chosen**, plus floors (D1) |
| | Harmonic staleness (F5) | penalise each uncrawled change, concave | when "monitor everything" matters more than top value | K1 challenger (OQ 3) |
| | RL / bandits (F5, F6) | learn rates online with regret bounds | small to medium URL sets | the explore-and-commit idea is kept as probes; no model training (HD-9) |
| Discretisation | EDF carousel of optimal rates (F2) | global solve → deterministic sequence | static parameters | rejected: a global re-solve on every change |
| | Greedy argmax per slot (F4) | the highest crawl value now | shardable bandwidth | used *inside* a host's overdue queue |
| | Due times from thresholds | `next_due = t_last + ι` | the frontier is already due-ordered | **chosen** (D2) |
| Signals | Treat as truth (Greedy-CIS) | signal ⇒ due now | precision ≈ 1 sources | rejected for sitemaps (precision < 0.2) |
| | Effective age τ_eff (F4) | learned (λ, ν) per host and source | noisy, heterogeneous sources | **chosen** (D7) |
| Change detection | Byte digest | any byte changes | 304 / identical detection only | first gate |
| | Main-content projection + materiality (21_D1) | boilerplate-free hash plus near-dup gate | persistent-content change (F7) | **chosen** change definition (D4) |
| Politeness coupling | Hard per-host quota | cap fetches/s per host | simple | C3 enforces it at dispatch |
| | Per-host multiplier (F3) | λ_host prices host capacity | value-aware use of scarce hosts | **chosen** in planning (D3) |
| **Exa (disclosed)** | Simhash gate; feature-store domain/URL scores; demand loop; "per-site" limits; noindex on refetch | — | — | consistent with our shape; internals UNKNOWN (F1) |

---

## 9. Invariants upheld

| INV | How C2 upholds it |
|---|---|
| INV-1 | Validation observations (304) and probes are new immutable observation rows. Schedule state never mutates history |
| INV-2 | The change definition is versioned (`change_def_version` = D1 projection version). Samples compare only within one version |
| INV-4 | `do_not_fetch` bases are never scheduled. Noindex-basis rechecks never re-admit content without a new observation passing D11 |
| INV-5 | `crawl_class`, `sched_reason`, and V/Λ at dispatch are recorded on every observation: "why fetched now" |
| INV-6 | Every attempt is charged to exactly one class account in CT-C2-04. Fresh-lane fetches charge the URL's own envelope |
| INV-7 | New clocks `t_due`, `t_signal`; lane LR1; age-at-serve on `t_fetch` only |
| INV-10 | Demand aggregates are region-scoped. Region-pinned traffic never contributes |
| INV-12 | Schedule writes are fenced by `owner_epoch` + `sched_gen`. Plan versions move forward with an `op_id` |
| INV-13 / INV-16 | One estimator sample per `(url_key, g)`. Replays and reorders are no-ops (`applied_g`) |
| INV-24 | The scheduler's "changed" shares the materiality gate with re-embedding |
| **INV-C2-a (proposed)** | Budget conservation: per class and 1-min window, dispatched attempts ≤ ceiling, and total ≤ `attempts_per_s_peak`. A class with due work is never held below its floor |
| **INV-C2-b (proposed)** | Bounded staleness: every served `doc_key` has an admissible observation younger than T_max(tier), or a counted `host_unavailable` / `blocked` reason |
| **INV-C2-c (proposed)** | Aggregate-only demand: scheduling consumes no per-request or per-tenant data. One tenant cannot raise a URL's weight past the k-gate and the 16× cap |

---

## 10. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| C2-F1 News surge | ×10 feed signals for 6 h on 10³ hosts | fresh backlog; LR1 p99 breach | headroom → borrow discovery → borrow T2; per-host capacity holds | INV-C2-a, INV-6 |
| C2-F2 Fleet loss | C4 capacity −50% for 2 h | Λ_class rise; class backlog | floors hold (T0, hygiene); T2 intervals lengthen at reschedule; recovery without oscillation | INV-C2-a |
| C2-F3 Controller oscillation | step bound removed in a canary | Λ variance; forecast error | clamp steps, add hysteresis, freeze, roll back the plan version | INV-12 |
| C2-F4 Fake-change site | a token injected in the main text on every fetch | change share ≫ claim/embedding drift for the host | raise that template's materiality gate; decay counts | INV-24, INV-2 |
| C2-F5 Sitemap lastmod flood | every `lastmod` bumped hourly | per-host signal precision drop | ν rises, β → 0, signals stop moving due times | INV-5 |
| C2-F6 Demand inflation | 2 tenants hammer one URL | k-gate holds the row; cap reached | nothing reaches C2 below k; the cap bounds the rest | INV-C2-c |
| C2-F7 Demand-feed outage | CT-C2-05 stops for 3 days | `µ_as_of` lag | fail static; decay to prior after 14 d | INV-C2-c |
| C2-F8 Floor breach | a scheduling bug drops `T_max` clamping | age-at-serve tail > T_max per tier | hotfix; hygiene class catch-up inside its 8% ceiling | INV-C2-b |
| C2-F9 Saturated estimator | a cohort always "changed" at 45 d | `saturated` share per tier | probes at a/4; the Δ̂ confidence interval narrows | INV-2 |
| C2-F10 Zombie owner | an old owner resumes after its lease expires | epoch rejects | no-op; the new owner reschedules | INV-12, INV-16 |
| C2-F11 Extractor release | D1 projection version bump on 10⁹ docs | samples skipped (version mismatch) counter | no fake change wave; counts resume under the new version | INV-2 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0 (5×10⁶ served, 2.6×10⁵ fetches/day; one host):**
  - tier periods as intervals with Nutch-style multiplicative adaptation (0.2, bounded by tier T_max);
  - conditional GET and validation observations;
  - `crawl_class` tags and a one-row CT-C2-04;
  - no demand feed, no signals.
  - The **contracts** (CT-C2-01, -03, -04, -06) are the design-point ones.
- **S1 (10⁹ served):** the D4 estimator with host and pattern priors; the threshold encoding (D2) with Λ per tier; the budget controller; feeds and news sitemaps as signals with learned trust; the SAS audit.
- **Design point (10¹¹ served, 9.55×10⁹ attempts/day):** per-host multipliers and render pricing (D3); CT-C2-05 demand; the fresh headroom and LR1; probes; RecrawlRequest producers (K3, KE, D3).
- **10× (10¹² served or 10¹¹ attempts/day):**
  - per-URL estimator state at 48 TB moves to cold columns for T2, with pattern-level estimates for its tail (F5's Prop. 9: if µ/Δ is constant across a pattern, rates need not be learned per URL);
  - crawl-value recomputation is tiered more aggressively (F4);
  - the controller shards per region of the hash space.
- **What deliberately does not change:** the objective's form, the due-time encoding, aggregate-only demand, floors and the fencing.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (role postings, E3): "intelligent crawl scheduling and prioritization … maximum coverage efficiency"; Index Intelligence decides "what has gone stale".
> - **DISCLOSED** (Skeleton talk, 2026-11; 04_A4 F16): Simhash from the previous crawl gates re-embedding; a feature store holds domain and URL scores.
> - **DISCLOSED** (2026-10; 04_A4 F14): the index "grows around what our customers search for", using aggregate demand.
> - **DOCUMENTED** (crawler page, 2026-11-13): per-site rate limits; noindex dropped "after it next re-fetches".
> - **UNKNOWN**: revisit policy, change-rate model, budget split, signal use.

---

## Open questions

1. **T_max values and their publication (q-candidate).** T_max(T2) = 120 d bounds noindex removal-by-refetch at ≤ 120 d + RM1 for tail pages (N9), and costs ≤ 37.5% of T2's envelope. Exa states no clock. *Hedge:* adopt 3/21/120 d internally, and do not publish a removal SLA beyond "after the next re-fetch" (Exa-exact). Owner requests take the K3 path (RM1 ≤ 15 min) plus an expedited recheck (D9).
2. **Freshness objective weighting (q-candidate, minor).** Value-weighted freshness serves agents' top-k, but rarely served tail pages may sit near T_max. *Hedge:* binary value + floors now; harmonic penalty as the K1 challenger.
3. **Harmonic vs binary objective.** K1 should compare them on the audit's worst slice once S1 data exists (F5).
4. **Noindex-basis recheck versus C1's absorbing `suppressed` state.** C1 D9 makes `suppressed` absorbing for discovery. D9 keeps a hygiene recheck for basis `noindex`, so a lifted noindex is observable. X2 reconciles the state machine (it is likely a sub-state `suppressed(noindex, recheck_due)`).
5. **C3's capacity contract** (shape assumed in §3) and the cross-vbucket IP-group budget are C3/C4's to define. C2 consumes them.
6. **ZDR/region exclusions starve demand for EU and ZDR-heavy topics** (RK-J2-4). *Hedge:* priors plus topic gaps. Revisit if K1 shows an EU freshness gap.
7. **Δ distribution at the design point** is unpublished. N2 suggests ≈ 87% time-averaged freshness under B2's `change_fraction`, if rates were homogeneous. K2 must measure the real distribution and the young-document change profile before thresholds are tuned.
8. **All thresholds** (shares, s, a, the 16× cap, k, the probe rule, the decay half-life, β priors, LR1 targets) are PROPOSED, for tuning on v0/S1 data.
9. **CT-B3-10 fields.** `crawl_class`, `sched_reason`, validators and the D1 materiality verdict must be present in or reachable from `ObservationCommitted`. E1/E4 confirm the field placement.

## Spec requirements emitted

1. **REQ-C2-01 (MUST)** C2 is the single writer of `next_due`, `priority`, `refresh_class` and `crawl_class`. Writes carry `sched_gen` and `owner_epoch` and are rejected when stale. *Acceptance:* the zombie-owner drill (C2-F10) produces zero accepted stale writes.
2. **REQ-C2-02 (MUST)** Scheduling is a threshold policy: `next_due = t_last + ι(Λ_eff)` from the crawl value V(τ) = (µ̂/Δ̂)·R₁(Δ̂τ). Λ_eff = Λ_class + λ_host + Λ_render·r. *Acceptance:* a simulator over a 10⁶-URL synthetic set reaches ≥ 97% of the Azar continuous optimum's freshness at equal budget.
3. **REQ-C2-03 (MUST)** Every served `doc_key` is re-observed within T_max(tier) (PROPOSED 3/21/120 d), or carries a counted `host_unavailable`/`blocked` reason (INV-C2-b). *Acceptance:* the age-at-serve tail per tier never exceeds T_max outside counted reasons in a 30-day soak.
4. **REQ-C2-04 (MUST)** The class plan (CT-C2-04) enforces floors and ceilings per class over 1-min windows, and total attempts ≤ `attempts_per_s_peak` (INV-C2-a). *Acceptance:* the C2-F1 and C2-F2 drills keep T0 and hygiene at or above their floors.
5. **REQ-C2-05 (MUST)** "Changed" is defined by D1's projection hash plus the materiality gate, compared only within one `change_def_version`. 304s and identical digests count as unchanged. *Acceptance:* the C2-F11 extractor-release drill produces no change wave, and the C2-F4 fake-change drill is contained.
6. **REQ-C2-06 (MUST)** Change rates are estimated by the censored-Poisson MLE (or the clipped moment estimator) over decayed log-interval buckets, with smoothing and a host × pattern × tier prior. *Acceptance:* on simulated Poisson pages with known Δ, the median relative error is ≤ 20% after 10 observations.
7. **REQ-C2-07 (MUST)** Saturated URLs receive identifiability probes, and all intervals carry jitter. Probes are ≤ 2% of refresh. *Acceptance:* the C2-F9 drill narrows the Δ̂ confidence interval for the saturated cohort within 30 days.
8. **REQ-C2-08 (MUST)** Every refresh sends stored validators (If-None-Match before If-Modified-Since). A 304 commits a validation observation that advances `t_fetch` and the content head. *Acceptance:* a `maxAgeHours` request after a 304 refresh is served from cache with the new `observedAt`.
9. **REQ-C2-09 (MUST)** A `do_not_fetch` basis (owner, legal, erasure) is never scheduled. A basis-`noindex` URL is rechecked only at hygiene cadence. *Acceptance:* a schedule scan finds no due entry with a fetch-barring basis.
10. **REQ-C2-10 (MUST)** Demand enters scheduling only as aggregates (CT-018 parts, CT-C2-05). ZDR and region-pinned traffic contribute no per-document rows. A per-document row requires ≥ k distinct tenants. *Acceptance:* the CT-C2-05 producer test drops one- and two-tenant documents, and a ZDR canary contributes nothing.
11. **REQ-C2-11 (MUST)** Every observation records `crawl_class`, `sched_reason`, and V/Λ at dispatch. *Acceptance:* a K2 query answers "why was X fetched at t?" for sampled observations.
12. **REQ-C2-12 (SHOULD)** Change-indicating signals shorten effective age by β per (host, source), learned from fetch outcomes, with pessimistic class priors until n ≥ 20. *Acceptance:* the C2-F5 lastmod-flood drill returns the host to its periodic cadence within 24 h with no manual block.
13. **REQ-C2-13 (SHOULD)** The fresh class has 5% work-conserving reserved headroom. Each fetch charges the URL's own account. Lane LR1 (`t_signal` → `t_fetch`) targets p50 ≤ 2 min and p99 ≤ 15 min for signals with learned precision ≥ 0.5. *Acceptance:* canary feeds measured end to end; LR1 + L1i reported.
14. **REQ-C2-14 (SHOULD)** µ̂ is a shrunk posterior over CT-C2-05, capped at 16× its prior, with recency-share sensitivity. A feed outage holds µ̂ static and then decays it to the prior. *Acceptance:* the C2-F6 and C2-F7 drills.
15. **REQ-C2-15 (SHOULD)** Per-host multipliers keep each host's planned rate within C3's capacity, and overdue work drains in descending value. *Acceptance:* a capacity-collapse test shows planned rate ≤ capacity within one controller period.
16. **REQ-C2-16 (SHOULD)** The budget controller adjusts Λ in bounded steps (≤ 5%/h) with hysteresis, and fails static on loss. *Acceptance:* the C2-F3 drill shows no sustained oscillation.
17. **REQ-C2-17 (SHOULD)** K2 exports the Δ̂ distribution per tier, the saturated share, Λ per class, the forecast error, the age-at-serve histograms, LR1, signal precision per source class, and the stale-miss rate. *Acceptance:* the metric-catalogue lint finds each, with population and clock.
18. **REQ-C2-18 (SHOULD)** Staleness-at-serve is measured daily by ≈ 10⁵ impression-weighted audit fetches over stratified slices, and a schedule change ships only if no slice regresses by more than 1 pp. *Acceptance:* the K1 gate blocks a seeded regressing plan.
19. **REQ-C2-19 (SHOULD)** `RecrawlRequest` (CT-C2-03) accepts the D9 reasons, idempotently, with per-class admission and coalescing. *Acceptance:* duplicate requests yield one fetch; an owner-removal check is fetched within its 1 h deadline.
20. **REQ-C2-20 (MAY)** At v0, the scheduler may use bounded multiplicative interval adaptation (factors ≤ 0.4) behind the same contracts. *Acceptance:* the v0 contract tests pass against the design-point schemas.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- s1 · Azar, Horvitz, Lubetzky, Peres, Shahaf, "Tractable near-optimal policies for crawling" (PNAS 115(32)) · paper · crawl scheduling · E4 · 2018 · 2026-11-29T23:31:36Z · https://www.erichorvitz.com/Crawl_1801519115.full.pdf · read
- s2 · Richoux, "Crawling the internet: data science within a large engineering system" (Unofficial Google Data Science Blog) · engineering write-up · crawl scheduling · E4 · 2018-07-17 · 2026-11-29T23:30Z · https://www.unofficialgoogledatascience.com/2018/07/by-bill-richoux-critical-decisions-are.html · read
- s3 · Busa-Fekete et al., "A Scalable Crawling Algorithm Utilizing Noisy Change-Indicating Signals" (arXiv 2502.02430v2) · paper · crawl scheduling · E4 · 2025-03-19 · 2026-11-29T23:29Z–23:31Z · https://arxiv.org/pdf/2502.02430v2 · read
- s4 · Kolobov, Peres, Lu, Horvitz, "Staying up to Date with Online Content Changes Using Reinforcement Learning for Scheduling" (NeurIPS 2019; author copy) · paper · crawl scheduling · E4 · 2019 · 2026-11-29T23:32:09Z · https://www.erichorvitz.com/scheduling_reinforcement_learning.pdf · read
- s5 · Upadhyay, Busa-Fekete, Kotłowski, Pál, Szörényi, "Learning to Crawl" (AAAI 2020; arXiv 1905.12781) · paper · change-rate estimation · E4 · 2020 · 2026-11-29T23:31:36Z · https://arxiv.org/pdf/1905.12781 · read
- s6 · Olston, Pandey, "Recrawl Scheduling Based on Information Longevity" (WWW 2008) · paper page · crawl scheduling · E4 · 2008 · 2026-11-29T23:33Z–23:37Z · https://archives.iw3c2.org/www2008/papers/fp597.html · read (abstract and page only)
- s7 · Apache Nutch `AdaptiveFetchSchedule.java` · OSS code · crawl scheduling · E4 · master · 2026-11-29T23:32:21Z · https://raw.githubusercontent.com/apache/nutch/master/src/java/org/apache/nutch/crawl/AdaptiveFetchSchedule.java · read
- s8 · Apache StormCrawler `AdaptiveScheduler.java` · OSS code · crawl scheduling · E4 · main · 2026-11-29T23:32:21Z · https://raw.githubusercontent.com/apache/incubator-stormcrawler/main/core/src/main/java/org/apache/stormcrawler/persistence/AdaptiveScheduler.java · read
- s9 · Google Search Central, "Crawl budget management" · official docs · crawl budget · E2 (comparable engine) · — · 2026-11-29T23:32Z · https://developers.google.com/crawling/docs/crawl-budget · read
- s10 · RFC 9110 HTTP Semantics §13, §15.4.5 · standard · HTTP · E4 · 2022-06 · 2026-11-29T23:32:51Z · https://www.rfc-editor.org/rfc/rfc9110.txt · read
- s11 · Cloudflare, "Crawler Hints" · engineering blog · change signals · E4 · 2021-07-28 · 2026-11-29T23:32Z · https://blog.cloudflare.com/crawler-hints-how-cloudflare-is-reducing-the-environmental-impact-of-web-searches/ · read
- s12 · Exa crawler page (ExaSearchBot) · first-party docs · acquisition · E2 · updated 2026-11-13 · 2026-11-29T23:37Z · https://crawler.exa.ai/ · read
- s13 · Cho & Garcia-Molina, SIGMOD 2000 copy · paper · — · E4 · 2000 · 2026-11-29T23:29Z · https://courses.cs.washington.edu/courses/cse591d/00sp/cho.pdf · INACCESSIBLE (UW login page)
- s14 · Cho & Garcia-Molina TODS 2003 / TOIT 2003 author copies · paper · — · E4 · 2003 · 2026-11-29T23:31Z · http://oak.cs.ucla.edu/~cho/papers/cho-tods03.pdf · INACCESSIBLE (`curl: (52) Empty reply from server`)
- s15 · NeurIPS 2019 proceedings PDF (Kolobov et al.) · paper · — · E4 · 2019 · 2026-11-29T23:30Z · https://proceedings.neurips.cc/paper_files/paper/2019/file/ad13a2a07ca4b7642959dc0c4c740ab6-Paper.pdf · INACCESSIBLE (`SSL_ERROR_SYSCALL`; WebFetch "Socket is closed"); superseded by s4

### Claims (load-bearing)

- cl1 · The value-weighted freshness optimum is ρᵢ = √(µᵢΔᵢ/λ) − Δᵢ, zero iff µᵢ/Δᵢ ≤ λ; deterministic schedules beat random ones; an EDF carousel reaches 99% · E4 · C2 · 2018 · VERIFIED · s1
- cl2 · Crawl value V(τ) = (w/δ)(1 − e^{−δτ}) − wτe^{−δτ}; recrawl at λᵢ + λ₀, with per-host multipliers estimated by host workers · E4 · C2 · 2018 · VERIFIED · s2
- cl3 · Sitemap change signals measured at precision < 0.2 and recall < 0.5 (Bing dataset); signals saved 10–20% of refresh bandwidth on ≈10⁹ URLs / 10⁴ hosts at 10K pages/s · E4 · C2 · 2025 · VERIFIED · s3
- cl4 · The binary-freshness optimum starves many sources (ρ* = 0); harmonic staleness avoids it; complete change observations on 4% of URLs cut cost ≥ 50% · E4 · C2 · 2019 · VERIFIED · s4
- cl5 · Rates are unidentifiable from binary samples whose intervals are all too long or too short; the clipped moment estimator has a Hoeffding-style bound · E4 · C2 · 2020 · VERIFIED · s5
- cl6 · Multiplicative interval adaptation above 0.4 can destabilise (Nutch source comment) · E4 · C2 · current · VERIFIED · s7
- cl7 · Exa's crawler is rate-limited per site and drops noindexed pages after the next re-fetch; no schedule is published · E2 · acquisition · 2026-11-13 · VERIFIED · s12
- cl8 · B2's `change_fraction` = 0.25 implies ≈ 87% time-averaged freshness under homogeneous rates · E5 · C2 · 2026-11-29 · derived · this note N2

### Glossary

- **Crawl value V(τ):** the marginal freshness value of crawling a page τ after its last crawl, (µ/Δ)·R₁(Δτ).
- **Λ (class multiplier), λ_host, Λ_render:** prices of the class envelope, the host capacity and the render fleet.
- **Effective age τ_eff:** elapsed time plus β per change-indicating signal received.
- **Change-indicating signal (CIS):** a hint that a page changed (sitemap `lastmod`, feed item, WebSub ping, push, `Last-Modified`, CDN hint), with learned recall and false-positive rate.
- **Hygiene ceiling T_max:** the maximum re-observation interval per value tier.
- **Validation observation:** an observation from a 304 that references the stored body and advances `t_fetch`.
- **Saturated URL:** one whose recent observations all show change, so its rate is unidentifiable without probes.
- **Staleness-at-serve (SAS):** the impression-weighted share of served results whose source changed materially since the indexed observation.
- **Fresh lane (acquisition half):** the `fresh` crawl class with reserved headroom and lane LR1.
- **New clocks:** `t_due` (scheduler due time), `t_signal` (signal receipt).

### Contracts

- CT-C2-01 schedule fields (inside CT-C1-02) · C2 → C1, C4, K2 · single writer; `sched_gen` + `owner_epoch` fencing.
- CT-C2-02 change-and-value model (feature store) · C2 → D3, K1, K2, F-stream.
- CT-C2-03 `RecrawlRequest` · K3, F-stream, K1, D3, C1 → C2 · idempotent on `(url_key, reason, request_id)`; per-class admission; coalescing.
- CT-C2-04 budget plan and class ledger · C2 → C4, C1, K2, K4 · versioned, forward-only.
- CT-C2-05 `ServedDocAggregate` (refines CT-018) · H2/H5 → C2, D3, K1 · ZDR and region-pinned excluded; k-tenant gate; daily, per region.
- CT-C2-06 `crawl_class`, `sched_reason`, `lane_hint` fields on CT-C1-03 items and CT-B3-10 (CT-074) metadata · C2 → C4, E4, K2.
- Consumed, shape assumed: C3 host capacity record `{host_key, ip_group, max_rate, crawl_delay, health, epoch}` (for X2).

### Invariants

- INV-C2-a (proposed) budget conservation per class and window; floors guaranteed while due work exists.
- INV-C2-b (proposed) bounded staleness of served docs (T_max per tier, or a counted reason).
- INV-C2-c (proposed) aggregate-only demand; the single-tenant influence bound.
- Confirmed/refined: INV-6 (class accounts), INV-7 (new clocks `t_due`, `t_signal`; lane LR1), INV-12 (schedule fencing), INV-13/16 (one sample per `(url_key, g)`), INV-24 (shared materiality gate with the scheduler).

### Conflicts

- cf1 · 15_C1 D9 "`suppressed` is absorbing" vs C2 D9's basis-`noindex` recheck · proposed: a `suppressed(noindex)` sub-state with a hygiene recheck · open → X2.
- cf2 · 13_B2 D2 treats tier periods as refresh periods; C2 treats them as envelopes with per-URL intervals inside · proposed: worksheet keeps the periods as envelope definitions (no number changes) · open → B2/X2 (wording only).
- cf3 · 15_C1 cf4 (polls not itemised in attempts) · C2 counts polls inside the discovery class of CT-C2-04 · resolves cf4 as proposed by C1.

### Open questions

- oq1 (q-candidate) T_max per tier and whether any removal-by-refetch clock is published (Open questions 1).
- oq2 (q-candidate, minor) value-weighted freshness with floors vs a harmonic objective (2, 3).
- oq3 C3 capacity contract shape; the cross-vbucket IP budget (5).
- oq4 field placement of `crawl_class`, `sched_reason`, validators and the materiality verdict in CT-B3-10 (9).
- oq5 the design-point Δ distribution and the young-document profile (7).

### Risks

- rk1 · The demand feedback loop concentrates refresh on already-popular clusters · mitigation: shrinkage, the 16× cap, cluster-level counting, exploration share · K1.
- rk2 · Starved-but-requested pages surface as stale results for agents that don't set `maxAgeHours` · mitigation: the stale-miss weight, the audit's worst slice, `observedAt` disclosure · K1.
- rk3 · Estimator drift under non-stationarity (redesigns, seasonal sites) · mitigation: 90-day decay, probes, pattern priors · K2.
- rk4 · Λ controller instability under diurnal load · mitigation: bounded steps, hysteresis, fail static · K2.

### Design inputs (dispositions)

- DI-050 / A6-025 (refresh model) · **accepted and specified** (D1, D4; E4 anchors s1–s5 fetched).
- DI-051 / A6-026 (refresh feasibility) · **accepted** (N-table; D1 envelopes).
- DI-045 / A6-020 (host-then-page scheduling) · **accepted**: the per-host multiplier gives its value basis (D3).
- DI-067 / A6-042 (funnel metrics) · **accepted** (D10; the K4 retune input in D6).
- DI-185 (B2 refresh portfolio) · **refined** to envelopes (D1, D6).
- Worksheet rows proposed for B2: `fresh_headroom_share` = 0.05; `probe_share` = 0.02; `audit_fetch_per_day` = 1×10⁵; `hygiene_max_days_t0/t1/t2` = 3/21/120; `sched_state_bytes_per_doc` = 48; `served_doc_agg_rows_per_day` = 1×10⁹; `lr1_target_p50_s` / `lr1_target_p99_s` = 120 / 900.
