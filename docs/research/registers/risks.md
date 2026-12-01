# Design & evidence risks

**Register id prefix:** `RK-###` · **Mode:** living, append-mostly (rows are corrected by a status change or a
superseding row, never silently deleted) · **Writer:** the coordinator only, folding each note's
`## Register deltas` at wave close (meta-plan §5.4, §9) · **Owner row:** every row; K-stream consolidates

Risks to the *design* (technical, evidence, cost, compliance). Program-level risks stay in meta-plan §10.

> **Public edition.** A note id followed by *(omitted)* cites a note that is not part of the public edition. Rows that existed only for that material are kept as stubs where other files cite them; a few ids are absent. Rows and cells that recorded live calls to the reference API are stubs or cite that note as *(omitted)* (Q-51, ADR-081).

| id | risk | likelihood | impact | mitigation / control | owner row | status |
|---|---|---|---|---|---|---|
| RK-001 | Privacy screen of the import was keyword-driven for the large files; a missed personal line would need a superseding import note | — | — | superseding import note if found; spot reads | A1 | open |
| RK-002 | Contract churn: 19 Exa product changes in 11 months, including removals; the clone target can drift during the program | — | — | Q-20 as-of pin, plus a delta round before O1 | A3 | open |
| RK-003 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-004 | Model-fidelity gap: Exa attributes quality to trained embeddings and rerankers; under HD-9 (off-the-shelf only) clone quality may not track Exa's | — | — | eval plane measures the gap (REQ-A4-08); keep models pluggable | A4 / K1 | open; 36_G2: unchanged (D11 measures the gap per slice); 52_K1: measured monthly via the comparison run record (CT-349) |
| RK-005 | Reference-product staleness: Exa mechanisms churn (exa-d → Skeleton; Fast/Instant → Lite; /research and /context retired) | — | — | dated citations (REQ-A4-09) and the Q-20 delta round | A4 | open; instance recorded by RK-189 (RK-I5-5) (49_I5) |
| RK-006 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-007 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-008 | Posting drift: titles and text change while publishedAt stays fixed | — | — | date-stamp every posting quote; L2 re-fetches before G4 | A5 / L2 | open |
| RK-009 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-010 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-011 | HD-2's internal mechanisms lean on upstream Lance/S3/SQS semantics that are still LEAD (dr:D44–D52) | — | — | the E1 and E4 briefs list these rows explicitly; 24_E1 re-verified six of seven LEAD rows (F1, F4): CL-171 partial, CL-176 stays LEAD | A2 / E1 / E4 | largely retired (24_E1) |
| RK-012 | Reference-product notes go stale from 2024–2025 internals | — | — | REQ-A2-06 (dated citations) | A2 | open |
| RK-013 | Laundering E5 protocols as Exa facts in reference-product notes | — | — | REQ-A6-01 and REQ-A4-09 | A6 / O4 | open |
| RK-014 | Anchoring on prior numbers (10⁹, 2k QPS, 500 ms) | — | — | REQ-A6-11 (B2 re-bases every template) | A6 / B2 | open |
| RK-015 | Over-engineering: importing the strongest prior protocol (global strict release, retained cursors) into every surface | — | — | per-surface read modes (A6-003), strict modes only where a contract needs them | A6 / B3 | open |
| RK-016 | Fidelity drift: SDKs and adapters lag or lead the OpenAPI (D6–D12, D22) | — | — | B1 binds to the hashed docs-hosted spec (REQ-A8-16) | A8 / B1 | open |
| RK-017 | Duplicate expensive runs on client retry without idempotency keys (F15) | — | — | REQ-A8-01/15 | A8 / I4 | open; mitigated by 45_I4 (REQ-I4-02) |
| RK-018 | Latency comparisons through SDKs silently include content hydration (F5, F19) | — | — | REQ-A8-19 | A8 / K1 | open |
| RK-019 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-020 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-021 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-022 | The two response profiles drift apart | — | — | one internal model; profiles as serialisation filters; per-profile conformance tests | B1 | open |
| RK-023 | The extended guarantees carry capacity costs: the idempotency store, release retention (C2), webhook retries | — | — | B2 sizes them; release pinning is deferred to C2 | B1 | open |
| RK-024 | Exa may unify vocabularies or document `place` after the pin (reinforces RK-002) | — | — | the delta round before O1 | B1 | open |
| RK-025 | Strict third-party clients might reject `compat`'s `place` entities, as they would Exa's own responses; Exa's SDKs do not (09_A8 F6) | — | — | documented; X2 | B1 | open |
| RK-026 | C0 is too large for the first ladder stages | — | — | X4 stages C0 internally (D16) | B1 | closed (answered by 61_X4 D1: C0 staged internally S0 → S3, with 11 WPs in S0) [61_X4] |
| RK-027 | Router misclassification on multi-intent queries (~25%) degrades quality | high | medium | additive routing, top-2 union, S-router regret gate; extended by 40_H1: calibrated abstention and regret gate (D4, D10) | H1 | open |
| RK-028 | Entity lookup on dense-only entity indices fails on rare names (EntityQuestions) | medium | high (wrong entity) | lexical name/alias index (D7b), the S-QC05 homonym control | F5/G1 | open |
| RK-029 | Semantic-cache false hits return the wrong or a stale answer | medium | high on time-sensitive classes | per-class enablement, freshness and removal keys (D10); mitigated by 41_H2 (semantic cache deferred to C1 opt-in, D9) | H2 | open |
| RK-030 | Eval mix is not representative of real agent traffic (no Exa mix) | high | medium | per-slice and worst-slice reporting; demand-seeded sets | K1 | open; 52_K1 D4: query-set provenance |
| RK-031 | LLM token cost, unpriced here, dominates total cost (~8×10¹¹ tokens/day) | high | high | K4 prices `tok_*` per product; per-effort budgets (B1 §4.5) and Websets concurrency limits (B1 D7) cap it | K4, I4 | open; partly mitigated by 45_I4 (self-hosted bulk lanes, caching, discounted lanes); K4 still prices; downgraded by 55_K4: LLM priced at $2.54M/month on D3 routing; high-impact if routing drifts to mid class (×16); worksheet v2 restates LLM at $3.17M/month (CL-774) [62_X5] |
| RK-032 | 1024-bit binary codes from an off-the-shelf MRL model lose recall on some slices (Q-31) | medium | medium | Rescoring (INV-B2-c), over-fetch, a 2-bit fallback (+9% cost), K1 slice gate | G2, G3, K1 | open; refined by 36_G2 (retention is model-specific, F6; likelihood depends on the D11 winner; mitigation adds a profile revert as a re-derive, hours); refined by 37_G3 (index recall R_idx separated from representation retention; the T2 bandwidth cap adds an index-side contributor) |
| RK-033 | The example light cross-encoder is English-only | high | medium | A multilingual light model; K1 language slices; refined by RK-157 (RK-H4-2) (43_H4) and RK-161 (RK-H5-1) (44_H5) | H4, H5 | open |
| RK-034 | E5 per-stage costs and MFU are off by ~2×; GPU and CPU lines swing ±20–70% | medium | medium | Measurements replace them (REQ-B2-16); the sensitivity table bounds them | open | open |
| RK-035 | On-demand list prices overstate cost; unread fees (NAT, monitoring) understate it | high | low | K4 applies committed prices and reads the missing fees | K4 | open; re-based by 65_X6: inter-zone transfer ($0.01/GiB) and customer egress (≈ $0.08/GiB) remain unpriced; the EU deltas are gone (66_X7) [65_X6] · prior: open; resolved by 55_K4: committed prices applied (×0.50); 66_X7: EU deltas withdrawn (Q-43(c)); X6 re-prices [66_X7] |
| RK-036 | NVMe-resident T2 postings push the lite p99 past 600 ms on tail-only queries | medium | medium | Tier-first routing, cache, head-term promotion; the lite p99 slice gate; mitigated by 41_H2 (lazy or speculative T2 and the lite caps) | G1, H1, H2 | open; mitigated in part by 35_G1 D6 (tier routing via df_tier, impact prefixes) |
| RK-037 | Crawl-history expiry stalls and storage grows 271 TB/day | low | medium | Byte budget and alarm (REQ-B2-03) | E1, E5 | open |
| RK-038 | The real query mix is deep- or job-heavy, multiplying executions | medium | medium | Per-class buckets (B1 D7); K1 measures the mix; mitigated by 41_H2 (execution-unit admission, D10) | J1, H2, K1 | open |
| RK-039 | Pin retention memory cost at Exa scale (N5) | — | — | D4 retention classes; B2 sizing; q_candidate 3 | B3 | open; mitigated by 39_G5 D7 (pins on object storage) |
| RK-040 | Fail-closed on a stale deny set reduces availability under partitions | — | — | a small, cheaply replicated set; `D_max` tuned; K2 drills | B3 | open |
| RK-041 | The KE commit-timestamp service is a throughput and availability choke point | — | — | batching (≈ 10× headroom per F4); a leased HA oracle; OQ-B3-05 | B3 | open |
| RK-042 | Read-time claim-provenance checks add KE query cost | — | — | filter-first probes (N8); F5 sizes them | B3 | open |
| RK-043 | Δ = 60 s means 1,440 manifests per day per region, with metadata and activation churn | — | — | small immutable manifests; incremental segment fetch; G5 sizing | B3 | open; mitigated by 39_G5 D7 (≈ 90 MB/day/region of manifests) |
| RK-044 | Read-set threading through every DAG node and job step is easy to break | — | — | an H2 lint plus the trace audit (REQ-B3-06); mitigated by 41_H2 (`ReadSet` typing and the trace audit, D3) | B3 | open |
| RK-045 | PROPOSED discovery thresholds (B₀, G, Y, k) mis-tuned: traps leak or legitimate large sites starve | — | — | deferral (no loss) and the backlog alarms (REQ-C1-15) | C1, K2 | open |
| RK-046 | Key-index growth outpaces NVMe at > 5×10¹² tracked URLs | — | — | expiry (15_C1 D9) and the batched-merge path (§11) | C1, B2 | open |
| RK-047 | A capability URL is admitted through the demand gate | — | — | k, the entropy heuristic, a default-off flag and suppression | C1, K3 | open |
| RK-048 | Normaliser drift across components (gateway vs crawler) breaks Contents coalescing and cache hits | — | — | one library and `p` pinned per release (REQ-C1-02) | C1, J1, C6 | open |
| RK-049 | The demand feedback loop concentrates refresh on already-popular clusters | — | — | shrinkage, the 16× cap, cluster-level counting, an exploration share | C2, K1 | open |
| RK-050 | Starved-but-requested pages surface as stale results for agents that do not set `maxAgeHours` | — | — | the stale-miss weight, the audit's worst slice, `observedAt` disclosure | C2, K1 | open |
| RK-051 | Change-rate estimator drift under non-stationarity (redesigns, seasonal sites) | — | — | 90-day decay, probes, pattern priors | C2, K2 | open |
| RK-052 | Λ controller instability under diurnal load | — | — | bounded steps, hysteresis, fail static | C2, K2 | open |
| RK-053 | `fetch_latency_s` at 2 s makes the fleet connection-bound (≈ 2.9×10⁵ connections) | — | — | measure early (REQ-C4-15) | C4, K2 | open |
| RK-054 | CDN concentration causes per-destination port exhaustion or blanket challenges | — | — | source-address pools, monitoring, C3 policy (18_C4 D11) | C4, C3 | open |
| RK-055 | Web Bot Auth is an IETF draft and may change its profile | — | — | a versioned signature profile in the identity registry (18_C4 D4) | C4, K3 | open |
| RK-056 | Pauses beyond the 7 s margin can still overshoot (bounded by permits) | — | — | K2 epoch-mismatch alarm (drill FD-2) | C4, K2 | open |
| RK-057 | Subresource load overwhelms the gateways when rendering is switched on | — | — | size first (CF-060), cap per render, cache | C5, C4 | open |
| RK-058 | Render bytes per page are 2–3× B2's assumption, making renders the majority of inbound bandwidth | — | — | blocklist, cache, in-fleet measurement | C5, K4 | open |
| RK-059 | CDNs fingerprint headless browsers and challenge renders broadly | — | — | honest identity and signatures; per-CDN back-off; static fallback | C5, C3 | open |
| RK-060 | A browser zero-day in a fleet that runs hostile code at 10⁴ pages/s | — | — | layered sandboxing, no route, no secrets, fast patching | C5, K3 | open |
| RK-061 | The experimental DOMSnapshot API changes | — | — | versioned serialiser, canary gate | C5 | open |
| RK-062 | Head poisoning by user-fetched challenge or error pages | — | — | 20_C6 D6 quality and regression gates; residual: classifier misses | C6 | open |
| RK-063 | Capability-URL leakage via live-fetch write-back | — | — | index eligibility requires independent tracking and C1's k-gate | C6, C1 | open |
| RK-064 | Site-owner friction over user fetches that ignore `*` groups | — | — | the user-token group, published identity and `do_not_fetch` | C6, C3, K3 | open |
| RK-065 | Mispredicted host waits inflate live-fetch timeouts | — | — | per-host EWMA and margin; K2 measures | C6, K2 | open |
| RK-066 | A low second-region cache-hit rate raises live fetches beyond B2's mean (OQ-E1-5) | — | — | region-split hit-rate worksheet row (`contents_cache_hit_secondary`) | C6, B2 | open; 66_X7: text re-based [66_X7] |
| RK-067 | A cascade from an extractor change (re-embed ≈ 181k GPU-h; KE re-extraction) | — | — | mitigated by projection-keyed cascades (21_D1 D3) and the gate | D1, G2, F2 | open |
| RK-068 | A template-profile drift storm after a popular CMS update | — | — | per-cluster fallback | D1 | open |
| RK-069 | OCR hallucination in numeric tables | — | — | document anchoring and audit | D1, K1 | open |
| RK-070 | Benchmark-author bias in WCXB and MainWebBench | — | — | own rendered gold and multiple anchors | D1, K1 | open |
| RK-071 | Under-measured `text_bytes_per_doc` drives a +34% total cost swing | — | — | v0 served-population measurement (REQ-D1-22) | D1, B2 | open |
| RK-072 | Date quality on the served mix is unmeasured beyond a news/blog sample (n = 102); evergreen fabrication could pollute date filters | — | — | 22_D2 D3/D11; measure at v0 | D2, K1 | open |
| RK-073 | Category precision for `personal site` depends on host profiles with enough pages per host; small hosts stay `abstain` | — | — | K1 slice | D2, K1 | open |
| RK-074 | The off-the-shelf format classifier is English-only; non-English category quality relies on rules and kNN | — | — | K1 per-language slice | D2, K1 | open |
| RK-075 | Gazetteer memory grows with the KE; the per-worker cap may bind before 10× | — | — | shard by prefix | D2, F3 | open |
| RK-076 | Excluding undated documents from date filters may lose recall versus Exa if Exa imputes dates | — | — | OQ-D2-1 probe | D2 | retired for the undated-document case [*(omitted)*] · prior: open |
| RK-077 | A self-inflicted eviction wave (challenge pages, CDN errors) | — | — | 23_D3 D7 (confirmations, challenge exclusion, host breaker) | D3, C4 | open |
| RK-078 | Quality models encode pretraining or English bias and starve slices | — | — | per-slice calibration and gates (23_D3 D9) | D3, K1 | open |
| RK-079 | Without `DocUtilityAggregate`, tiering falls back to priors and becomes less accurate | — | — | OQ-D3-1 | D3, K3 | open |
| RK-080 | Canonical churn destabilises Search ids and Monitor seen-sets | — | — | incumbency margin; OQ-D3-7 | D3, I3 | open |
| RK-081 | The secondary share exceeds 5% and consumes the quota | — | — | measure at S1; re-plan | D3, K2 | open |
| RK-082 | A selection-quality gap versus Exa's trained signals (Q-31) | — | — | tracked by K1 | D3, K1 | open |
| RK-083 | Snapshot/eval read growth makes S4 read fees dominate (≈ $1.2k/month per Snapshot QPS) | medium | medium | K4 alarm + switch condition (24_E1 D8) | E1, K4 | open |
| RK-084 | Compaction debt under high delete-mask rates degrades scans | medium | medium | rebase-not-retry; compaction-debt SLO (24_E1 D6) | E1 | open |
| RK-085 | An unregistered copy class survives a purge | low | high (legal) | INV-52 (INV-E1-b) static check (24_E1 D10) | E1, K3 | open |
| RK-086 | A whole-history re-parse costs ≈ $1.2M in retrieval fees | low | high | lineage-scoped reprocessing (E5) | E1, E5 | open |
| RK-087 | An incomplete definition digest causes silent wrong reuse | medium | high | perturbation CI + recompute audit (25_E2 D3, D11) | E2 | open |
| RK-088 | An impact-plan underestimate makes a backfill overrun | medium | medium | budget reservation; pause at 1.5× (25_E2 D6) | E2, K4 | open |
| RK-089 | Small-file growth from per-second patches outpaces compaction | medium | medium | sealing classes, seal target, compaction-debt SLO (25_E2 D9; with the 24_E1 compaction-debt risk) | E2, E1 | open |
| RK-090 | A stochastic-column replay mismatch if persistence is skipped for "cheap" models | low | high | determinism class enforced at registration (25_E2 D11) | E2 | open |
| RK-091 | Aggregate mass changes (a tier-threshold bug) cascade into predicates | low | high | per-publish change limits + K1 tier-stability slice (25_E2 D10) | E2, K1 | open |
| RK-092 | Lending forecast misses cause reclaim latency on the read path | — | — | 1.25 forecast buffer, the lent cap and reactive triggers (26_E3 D7) | E3 | open |
| RK-093 | Burst capacity at 10³ GPUs may be unavailable when a migration is planned | — | — | block reservation ≤ 8 weeks ahead; resumable backfills (26_E3 D8) | E3, K4 | open |
| RK-094 | Prefix-cache regressions silently inflate the largest GPU line | — | — | hit-rate alarm (26_E3 D9) | E3, F2 | open |
| RK-095 | Unmeasured MFU (0.10–0.25) off by ~2× moves read and write GPU counts proportionally (inherits B2's MFU risk) | — | — | bake-offs measure MFU | E3, K4 | open |
| RK-096 | Small-file pressure from feed fragments (≈ 5.5×10⁶/day before hourly compaction) | — | — | hourly fragment compaction; a fragment-count SLO | E4 | open |
| RK-097 | Control-loop oscillation between the pressure register and crawl admission | — | — | hysteresis, GREEN dwell, AIMD, flip alarm | E4, C2 | open |
| RK-098 | A high alias or `rel=canonical` share makes most of the streaming lane cross-shard | — | — | measure; the forwarding path is bounded; co-partition only pays when the share is low | E4, D3 | open |
| RK-099 | A 24 h table-version retention is short for G5 or consumer outages, and resyncs are expensive (a 10¹¹-row diff) | — | — | cursor roots, 6 h paging, resync drills | E4, E1 | open |
| RK-100 | A misconfigured id-registry horizon silently re-applies duplicates | — | — | the horizon lint (REQ-E4-10) | E4 | open |
| RK-101 | A regression surfaces after the bake; the forward migration back costs ≈ $0.25M plus a multi-day dense-recall gap | medium | medium | K1 online canaries daily during the bake; bake length is a parameter | E5, K1 | open |
| RK-102 | An unregistered copy class retains removed content past RM2 | medium | high | static check, canary purges, the sink audit | E5, K3, J2 | open; mitigated by CT-292 and the canary audit (ADR-041) [59_X2] |
| RK-103 | A detection lag turns a cheap repair into a migration-scale event (≈ $0.8M for a week-long whole-corpus defect) | medium | medium | shadow gates, `VALID_NULL` drift gates, per-source canaries | E5, E2, F6, K2 | open |
| RK-104 | Merge-admission pauses push forced compactions to the deadline under RAM pressure | low | medium | reserved headroom for forced compactions; deadline monitor | E5, G5 | open |
| RK-105 | An identity-policy change resurrects erased URLs through rediscovery | low | high | derive-before-move, derive-on-sight, the resurrection fixture | E5, C1, K3 | open |
| RK-106 | Mention-signature instability drives claim churn and ER load (29_F1 RK-F1-1) | — | — | roles, `sigver`, the churn alarm (D4) | F2, F3 | open |
| RK-107 | Ontology sprawl splits recall across overlapping predicates (29_F1 RK-F1-2) | — | — | activation gate, duplicate checks and retirement (D2) | F1, F6 | open |
| RK-108 | Closed-world misuse: a non-authoritative source's "none" is treated as false (29_F1 RK-F1-3) | — | — | declared scopes (D4) | F4 | open |
| RK-109 | Hub entities make inverse adjacency unbounded (29_F1 RK-F1-4) | — | — | degree counts and F5 caps (D8; GAP-L2-1) | F5 | open |
| RK-110 | Citation quality beyond 180 days degrades to URL level (29_F1 RK-F1-5) | — | — | accepted (D7) | K1 | open |
| RK-111 | E5 population shares for entity-primary pages may be off by 2× or more; core use of the cap moves from 40% to 80% (30_F2 RK-F2-1) | — | — | the long tail absorbs it; v0 measures (REQ-F2-24) | F2, K1 | open |
| RK-112 | Grounding drops valid inferential facts (industry, category) (30_F2 RK-F2-2) | — | — | separate derived predicates with their own slices | F2, F1 | open |
| RK-113 | Wrapper drift faster than the shadow rate detects (30_F2 RK-F2-3) | — | — | type-range checks; a shadow-rate increase per volatile host | F2 | open |
| RK-114 | A vendor declares truncated partitions complete and stays within σ (30_F2 RK-F2-4) | — | — | dataset-level guard, checksums vs vendor-reported totals, F6 sampled absence audits | F2 | open |
| RK-115 | Licence data entry lags contracts (a manual process at Partnerships) (30_F2 RK-F2-5) | — | — | default `license_class` for unregistered terms is `internal_only` | F2, K3 | open |
| RK-116 | The 1.5B cap leaves per-predicate precision below the floors for relation templates (30_F2 RK-F2-6) | — | — | NER + rules for events; escalate per template to the operator with F6 evidence | F2, X3 | open; 60_X3: not a technology risk; stays with F2 and F6 [60_X3] |
| RK-117 | The precision of a ≤ 1.5B verifier on ER is unmeasured (F9 tested ≥ 8×7B-class models) (31_F3 RK-F3-1) | — | — | FS cross-checks, nominate-only for structural operations, F6 adversarial sets, the escalation band | F3, F6 | open |
| RK-118 | FS independence violations make the top bands overconfident (31_F3 RK-F3-2) | — | — | measured-band thresholds and joint comparisons | F3, F6 | open |
| RK-119 | Order dependence of incremental ER (31_F3 RK-F3-3) | — | — | component reconcile, weekly bases and the disagreement gate | F3 | open |
| RK-120 | Human capacity (≈ 10⁻⁵ of decisions) cannot absorb systematic errors (31_F3 RK-F3-4) | — | — | expected-loss priority and batch fixes | F3, F6 | open |
| RK-121 | Identity hijacking through self-asserted `sameAs` and write-back (31_F3 RK-F3-5) | — | — | the breadth rule and trust classes (D13) | F3, K3 | open |
| RK-122 | Id churn on policy re-runs breaks consumers' references (31_F3 RK-F3-6) | — | — | plurality inheritance and the id-move gate (D7) | F3 | open |
| RK-123 | Do-not-resurrect hashes are themselves retained personal data (31_F3 RK-F3-7) | — | — | pending 31_F3 q-candidate 4 | K3 | open |
| RK-124 | Rates are E5 placeholders (NIL share, band share, merge and split rates) (31_F3 RK-F3-8) | — | — | v0 measures them (REQ-F3-35) | F3, B2 | open |
| RK-125 | Trust estimates without enough audit anchors entrench popular stale sources (32_F4 RK-F4-1) | — | — | audit anchors, from-scratch weekly EM, drift alarms, lag discount | F4, F6 | open |
| RK-126 | Statistical copy detection has false positives on near-equal values (32_F4 RK-F4-2) | — | — | exact-rare-value counting, a bounded discount and an A/B gate | F4 | open |
| RK-127 | Re-run churn amplifies into FC-2 re-renders and Agent Monitors change feeds (32_F4 RK-F4-3) | — | — | the diff gate, margin filtering and paced backfill | F4, G5 | open; 58_X1: add the `ke_cut` consequence (X1-G-09; CF-212, RK-250); mitigated by ADR-026 §9 [59_X2] |
| RK-128 | Calibration needs labels the program does not yet have (32_F4 RK-F4-4) | — | — | null probabilities until calibrated | F6 | open |
| RK-129 | The coordinated-campaign defence depends on F2's burst alarm and D3 clustering coverage (32_F4 RK-F4-5) | — | — | — | F2, D3, F4 | open |
| RK-130 | Contested and disputed shares, lag distributions and publisher counts are E5 placeholders (32_F4 RK-F4-6) | — | — | v0 measures them (REQ-F4-31) | F4, B2 | open |
| RK-131 | Omitting non-leaning disputes in `compat` lowers field coverage versus Exa's payloads (32_F4 RK-F4-7) | — | — | accepted for precision; measured by K1 | H5, F4 | open |
| RK-132 | Hub and category traversals blow interactive budgets (33_F5 RK-F5-1) | — | — | D9 caps, direction choice and attribute/closure postings | F5 | open |
| RK-133 | Correlated misestimates inflate latency (33_F5 RK-F5-2) | — | — | measure-first planning, re-planning and the regret gate (D6, D7, D14) | F5, K1 | open |
| RK-134 | 94.6% RAM fill leaves no room for full-base double-buffering (33_F5 RK-F5-3) | — | — | per-partition swaps, blue/green by replica, and the product-scope q-candidate | F5, B2 | open; mitigated by ADR-030 [59_X2] |
| RK-135 | `K_R` ages toward the MVCC window under L7 stalls (33_F5 RK-F5-4) | — | — | `K_floor` and the 45-min alarm | F5, G5 | open |
| RK-136 | The grounder picks a wrong predicate (33_F5 RK-F5-5) | — | — | residual margins, an eval slice and sampled verification | F5, F6 | open |
| RK-137 | Label capacity below 80 h/day lengthens gates and stales reservoirs (34_F6 RK-F6-1) | — | — | priority order, paired diffs, judge strata | F6 | open |
| RK-138 | Judge and extractor errors correlate, so the "looks right" stratum hides errors (34_F6 RK-F6-2) | — | — | Neyman share still labelled; cross-family judge | F6 | open |
| RK-139 | Reviewer anchoring makes ER precision optimistic (34_F6 RK-F6-3) | — | — | 20% blind tasks; report bounds | F6 | open |
| RK-140 | Fit/eval leakage through re-sampled entities (34_F6 RK-F6-4) | — | — | partition fixed per unit hash | F6 | open |
| RK-141 | Anchor populations ingested as sources make coverage tautological (34_F6 RK-F6-5) | — | — | lineage-based exclusion | F6 | open |
| RK-142 | Non-determinism inflates diffs and blocks gates (34_F6 RK-F6-6) | — | — | weekly determinism canary | F6, E2 | open |
| RK-143 | A soft temporal or source prior is too weak, so recency and source-type queries underperform (40_H1 RK-H1-1) | medium | medium | facet slices; weight tuning; an explicit mode if needed (40_H1 D5) | H1, K1 | open |
| RK-144 | Exemplar coverage is thin for non-English agent traffic, so abstention rises and plans stay generic (40_H1 RK-H1-2) | medium | medium | per-language exemplar sets; abstention-rate monitor by language | H1, K1 | open |
| RK-145 | Contingency storms after tier reshuffles inflate the `lite` p99 (40_H1 RK-H1-3) | low | medium | contingency-rate alarms; the `lite` p99 gate (with RK-036) | H1, H2, G5 | open |
| RK-146 | Deep-tier LLM interpretation adds latency variance (p99) that eats the 8 s `deep-lite` p99 (40_H1 RK-H1-4) | medium | medium | sub-deadline with fallback to the original + `additionalQueries` (40_H1 D7) | H1, H4 | open |
| RK-147 | Hedges amplify load under correlated slowness or N−1 capacity (41_H2 RK-H2-1) | medium | high | budget, off-switch, probation | H2, G5 | open |
| RK-148 | Partial results become routine and invisible (41_H2 RK-H2-2) | medium | high | partiality SLO, per-reason alarms | H2, K2 | open |
| RK-149 | Executor overhead consumes lite's 12 ms slack (41_H2 RK-H2-3) | medium | medium | ≤ 2 ms budget, speculative starts, measured self-time | H2 | open |
| RK-150 | Trace data leaks query content for ZDR tenants (41_H2 RK-H2-4) | low | high | no raw text in spans; replay requires resubmission | H2, K2, K3 | open |
| RK-151 | The release-bound cache hit rate is lower than assumed (41_H2 RK-H2-5) | medium | low | +3.5% executions budgeted; K1 measures | H2, K1 | open; 52_K1 D14: v0 measurement campaign |
| RK-152 | Reserved slots or weights mis-tuned per class, admitting noise or starving evidence (42_H3 RK-H3-1) | — | — | per-slice window-recall gates (REQ-H3-21) | H3, K1 | open |
| RK-153 | `represents` links wrong, merging distinct results (42_H3 RK-H3-2) | — | — | link lineage and the entity slice | H3 | open; 58_X1: its root is X1-G-08 (CF-211); trigger added in ADR-027 [59_X2] |
| RK-154 | Weaker WAND pruning with variant heaps raises lexical CPU (42_H3 RK-H3-3) | — | — | the 2-heap lint and the split CPU line | H3, G1 | open |
| RK-155 | Fidelity divergence if Exa does not collapse duplicates or crowd sites (42_H3 RK-H3-4) | — | — | display crowding off; collapse changes no wire field | H3 | open |
| RK-156 | Fidelity gap: Exa trains multi-objective rerankers; we blend bounded features over off-the-shelf models (43_H4 RK-H4-1) | — | — | class instructions, features and K1 slices; accepted by HD-9 | H4, K1 | open |
| RK-157 | Light-stage recall loss for non-English queries (refines RK-033) (43_H4 RK-H4-2) | — | — | `light_ml` and the heavy-direct path | H4 | open |
| RK-158 | Prompt injection through documents into `LlmSelect` (43_H4 RK-H4-3) | — | — | selector-only semantics, highlights-only input and I1 grounding | H4, I1 | open |
| RK-159 | GPU numerics drift breaks ranking stability (43_H4 RK-H4-4) | — | — | quantisation, total key and the drift certificate | H4, E3 | open |
| RK-160 | Heavy-pool brownout makes `auto` light-only for long periods (43_H4 RK-H4-5) | — | — | the partiality SLO and K1's fallback-quality metric | H4, K1 | open |
| RK-161 | The English-only light scorer degrades non-English highlights (extends RK-033) (44_H5 RK-H5-1) | high | medium | lexical profile by language; a multilingual scorer behind K1 | H5, K1 | open |
| RK-162 | Prefilter recall loss on very long pages hides the answering passage (44_H5 RK-H5-2) | medium | medium | lead and hint windows always kept; REQ-H5-08 | H5 | open |
| RK-163 | The length-distribution tail is heavier than assumed (GPU line and caps) (44_H5 RK-H5-3) | medium | medium | K2 histograms; caps as profile values | H5, K2 | open |
| RK-164 | The snippet policy diverges from Exa's (unknown) behaviour (44_H5 RK-H5-4) | medium | low | configurable policy; operator ruling (OQ-256 (OQ-H5-1)) | H5 | open |
| RK-165 | Verifier false accepts (paraphrased numbers, negation) deliver unsupported text (46_I1 RK-I1-1) | medium | high | Tier 1 literals, K1 independent judge, thresholds via K1 | I1, K1 | open |
| RK-166 | Faithful citation of an adversarial or wrong page (support ≠ truth) (46_I1 RK-I1-2) | medium | high | corpus selection, H4 penalties, conflict rule, injection slice | D3, H4, I1 | open |
| RK-167 | Over-dropping makes answers terse; customers perceive lower quality than an ungated competitor (46_I1 RK-I1-3) | medium | medium | re-attribution, coherence note, dropped-per-answer SLO, optional `annotate` (OQ-265 (OQ-I1-4)) | I1, K1 | open |
| RK-168 | Provider TTFT and decode variance break the 2 s p50 output budget (46_I1 RK-I1-4) | medium | medium | output caps, fast-TTFT classes, in-class failover | I1, I4 | open |
| RK-169 | The verifier GPU line (≈ 37) is unbudgeted in 13_B2 (46_I1 RK-I1-5) | high | low | design-input delta (DI-360) | E3, K4 | open |
| RK-170 | Fixed prices vs model cost drift: a model change makes hard tasks hit caps more often, degrading fixed-effort quality silently (47_I2 RK-I2-1) | medium | medium | per-profile stop-reason gates; K4 re-pricing | I2, K1, K4 | open |
| RK-171 | Over-nulling (assembly refuses correct but poorly extracted values) lowers row F1 (47_I2 RK-I2-2) | medium | medium | null-rate vs gold tracking; verification rounds at xhigh/ultra | I2, K1 | open |
| RK-172 | Injection via findings' arguments (misleading leads) burns budget (47_I2 RK-I2-3) | medium | low | caps; novelty stop; source-quality priors | I2 | open |
| RK-173 | Internal eval suites overfit to the controller or get memorized (47_I2 RK-I2-4) | medium | medium | committee-built gold, regeneration every 3–6 months, memorization checks | K1 | open; 52_K1 D4: dev / gate / sealed partitions; regeneration |
| RK-174 | Ultra concentration (1% of runs ≈ 25% of agent tokens) causes tenant unfairness at the quota layer (47_I2 RK-I2-5) | medium | medium | per-tenant in-flight caps, quota partitions (I4) | I2, I4 | open |
| RK-175 | Verification COGS per candidate exceeds Exa's implied retail on hard queries unless Stage 0 coverage is high (48_I3 RK-I3-1) | high | high | Stage 0 investment, narrow escalation, self-hosted Stage 1 | I3, F5, K4 | open; stands per 55_K4: hard Websets searches $1.5–1.7 on the PROPOSED cascade vs $0.835 retail; $0.52–0.57 on the target cascade; 58_X1: confirmed; X1-G-24 (CF-217) is the billed-unit contradiction beside it; stays; disclosed in Part X (ADR-055 §6) [59_X2]; 62_X5: escalations ≈ 21% of v2 LLM cost (RK-282) [62_X5]; 65_X6: unchanged in mechanism; Websets' self-hosted lane is ≈ 1.6× dearer per token on 3-year A3, which widens the hard-example gap [65_X6] |
| RK-176 | The capture–recapture recall bound misleads under route dependence (48_I3 RK-I3-2) | medium | medium | lower-bound labelling, K1 known-population slices, certified sampling at C2 | I3, K1 | open |
| RK-177 | Verifier drift under unchanged model names changes membership silently (48_I3 RK-I3-3) | medium | high | pinned versions, canaries, `successRate` alarms | I3, I4, K1 | open |
| RK-178 | Write-back leaks tenant research interest (48_I3 RK-I3-4) | low | high | opt-in, delay, de-identification, k-threshold (OQ-285 (OQ-I3-9)) | I3, J2 | open |
| RK-179 | Provider capacity at the design point (≈ 56× one top self-serve tier) (45_I4 RK-I4-1) | high | high | multi-provider custom capacity, self-hosted lanes, partitions; 60_X3: the mitigation is now configuration in the D12 gateway adapter [60_X3] | I4, K4, X3 | open; 60_X3: status unchanged (capacity remains a contract matter) [60_X3] |
| RK-180 | Reconciling uncertain attempts against minute-aggregated usage is imprecise when many holds share a pool-minute (45_I4 RK-I4-2) | medium | low | residual allocation; separate pools per criticality; per-request ids where a provider offers per-request usage | I4, J1 | open |
| RK-181 | A provider changes model behaviour under a stable name (45_I4 RK-I4-3) | medium | medium | pinned versions or snapshots; K1 canary per class | I4, K1 | open |
| RK-182 | A timing side channel through shared provider prompt caches across our tenants (45_I4 RK-I4-4) | low | medium | tenant boundary marker; per-tenant workspaces for sensitive tenants; salts on self-hosted lanes | I4, K3 | open |
| RK-183 | Monitor herds trigger ramp-limit 429s (45_I4 RK-I4-5) | medium | medium | jitter in slack; pre-warm | I4 | open |
| RK-184 | Controller version skew across 3-hour runs (45_I4 RK-I4-6) | medium | medium | pinned versions; compatibility declarations; replay tests | I4 | open |
| RK-185 | Version mis-attribution at scale produces confident wrong-version context (49_I5 RK-I5-1) | — (not rated) | — (not rated) | per-host version-correctness metric, rule overrides, labels (D3, FD-2) | I5 | open |
| RK-186 | Context harm on high-frequency APIs (49_I5 RK-I5-2) | — (not rated) | — (not rated) | omission floor, harm gate (D9, FD-5) | I5, K1 | open |
| RK-187 | Supply-chain exposure via typosquatted packages in examples (49_I5 RK-I5-3) | — (not rated) | — (not rated) | extractive packs, catalogue verification (D13, FD-7) | I5, K3 | open |
| RK-188 | Licence exposure for repository content (49_I5 RK-I5-4) | — (not rated) | — (not rated) | operator ruling (OQ-295 (OQ-I5-2)) | I5 | open |
| RK-189 | Reference-product staleness: Exa's code surface changed from an endpoint to a recipe within ≈ 7 months (49_I5 RK-I5-5; instance of RK-005) | — (not rated) | — (not rated) | dated labels (RK-005) | I5 | open |
| RK-190 | A meter-log outage sheds billable traffic (availability traded for INV-6) (50_J1 RK-J1-1) | low | medium | spool ≥ 1 h; replicated log | J1, K2 | open |
| RK-191 | Secret read-back fields expose keys to anyone holding a service key (50_J1 RK-J1-2) | low | high | admin host only, audit, rate limit, `extended` omits them (CF-152) | J1, K3 | open; mitigation now includes the opt-out (ADR-040) [59_X2] |
| RK-192 | The quota split mis-tunes after a region failover, causing spurious 429s (50_J1 RK-J1-3) | medium | low | the queue absorbs; early rebalance on 429 rate (OQ-305) | J1, K2 | open |
| RK-193 | A new sink or a raw log bypasses the emit libraries and breaks ZDR (51_J2 RK-J2-1) | — (not rated) | — (not rated) | the lint plus the canary audit release gate (INV-148) | J2, K3 | open |
| RK-194 | Directory replica staleness during a partition extends revocation beyond 60 s (51_J2 RK-J2-2) | — (not rated) | — (not rated) | the epoch-age alarm and budget caps (CF-156) | J2, K2 | open; the deny channel and add-only regional denies bound staleness to 10 s (ADR-040) [59_X2] |
| RK-195 | Orphaned MCP-created Agent runs keep spending (51_J2 RK-J2-3) | — (not rated) | — (not rated) | reserved budgets; the low default effort; the opt-in `cancelIfUnresumedAfter` | J2, I4 | open; orphaned MCP runs are bounded by rolling envelopes (ADR-043) [59_X2] |
| RK-196 | k-anonymous demand, the ZDR exclusion and the read-region exclusion starve the refresh portfolio of second-region and ZDR demand signal (51_J2 RK-J2-4) | — (not rated) | — (not rated) | operator ruling (OQ-308) | J2, C2 | open; stays open; accepted by ADR-006 D5 [59_X2]; 66_X7: text re-based; open; accepted by ADR-006 D5 (re-based) [66_X7] |
| RK-197 | Measured bytes per posting ≥ 2.0 with the +10 postings/doc of identifier compounds puts T1 over its 17.7 GB slack (35_G1 RK-G1-1) | medium | +1 T1 shard per replica (≈ +5 nodes ≈ $40k/month) | REQ-G1-03 measurement | G1, B2 | open |
| RK-198 | T2 common-only queries often fail impact-prefix certification, saturating IOPS (35_G1 RK-G1-2) | medium | — (not rated) | prefixes to RAM; cache; routing (REQ-G1-10/11) | G1, H2 | open |
| RK-199 | Lexical CPU on long agent queries exceeds the T0 share (8 of 20 ms) (35_G1 RK-G1-3) | medium | — (not rated) | term cap, BMW for short queries, codec profile (REQ-G1-20, REQ-G1-24) | G1, H2 | open |
| RK-200 | The lexical gate hides a new identifier (D_rare too high) (35_G1 RK-G1-4) | low | — (not rated) | new-literal eval slice (REQ-G1-13) | G1, K1 | open |
| RK-201 | A silent runtime numerics or pooling drift corrupts vectors (36_G2 G2-RK-1, FM-2) | medium | high | equivalence certificates, drift monitors, quarantine by `runtime_cert_id` | G2, E3, K1 | open |
| RK-202 | An upstream model licence change or withdrawal (36_G2 G2-RK-2) | low | medium | digest mirror, licence field, a challenger ready | G2 | open |
| RK-203 | The T2 dense scan is memory-bandwidth-bound at peak; recall or latency degrade under load spikes (37_G3 G3-RK-1) | medium | medium | bandwidth metric, probe-depth cap, hedging, the D11 trigger | G3, K2 | open |
| RK-204 | T0 churn (25%/day) outpaces compaction, inflating RAM and scan bytes (37_G3 G3-RK-2) | medium | medium | compaction priority, a high-water alarm | G3, G5 | open |
| RK-205 | The T2 shard ordinal space nears u32; overflow breaks builds (37_G3 G3-RK-3) | low | high | shard cap or u40 (39_G5 D9 caps segments) | G3, G5 | open |
| RK-206 | An anti-correlated filter workload drives a high `budget_exhausted` rate, a silent recall loss (37_G3 G3-RK-4) | medium | medium | S-QC13 bucket alarms, escalation, OQ-328 | G3, K1 | open |
| RK-207 | An HD-9 ruling against fitted centroids forces random centroids with worse balance (37_G3 G3-RK-5) | low | medium | fallback measured in the D8 gate (OQ-326) | G3 | open |
| RK-208 | Domain-filter semantics differ from Exa's, so migrating agents get more or fewer results (38_G4 RK-G4-1) | medium | medium | probe the contract before C0 (REQ-G4-03; OQ-334) | G4, B1 | open |
| RK-209 | T2 nodes are at 695 of 717 GiB usable; any growth in per-doc RAM (ranking features, tags) adds T2 nodes (38_G4 RK-G4-2) | medium | medium | worksheet rows (REQ-G4-22); `obs_id` to NVMe lever (OQ-339) | G4, B2 | open; mitigated by ADR-014's admission rule [59_X2]; restated by 62_X5: 6.4 GiB per node to the 99% alarm (RK-285) [62_X5] |
| RK-210 | Anti-correlated large allow-lists cause escalation storms (38_G4 RK-G4-3) | low | medium | per-segment cache, per-tenant escalation caps | G4, H2 | open |
| RK-211 | Host canonicalisation drift between H1 and the build silently mis-filters (38_G4 RK-G4-4) | low | high | shared versioned policy CT-320, admission check, golden tests | G4, H1 | open |
| RK-212 | The filter latency figures (80 ns misses, 20 GB/s scans) are unmeasured (38_G4 RK-G4-5) | medium | medium | microbenchmarks with G3's bandwidth benchmark (REQ-G3-27) | G4, K4 | open |
| RK-213 | RAM headroom contention among merges, the hot window and structural staging (39_G5 RK-G5-1) | medium | high | merge admission, the headroom rule, FD-13 alarms | G5, K2 | open |
| RK-214 | Write amplification above 6× doubles transfer and segment-store cost (39_G5 RK-G5-2) | medium | low | measure; tune `deletesPctAllowed`-like thresholds | G5, K4 | open |
| RK-215 | A compaction backlog in a link-constrained region raises segment counts and per-query cost (39_G5 RK-G5-3) | low | medium | variant (c) switch-over | G5 | open |
| RK-216 | A stats-generation bias for surging terms (≤ 1 day) (39_G5 RK-G5-4) | medium | low | early rotation trigger; QC-07 slice | G5, K1 | open |
| RK-217 | A robots matcher implemented as a multi-agent union silently over-permits (17_C3 rk-c3-1) | medium | high | conformance tests; K2 differential replay (D3) | C3, K2 | open |
| RK-218 | Usage-preference drafts change semantics after adoption (17_C3 rk-c3-2) | medium | medium | versioned mapping applied at serving time (D11) | C3, K3 | open |
| RK-219 | Class ceilings too low for platform hosts delay T0 refresh (17_C3 rk-c3-3) | medium | medium | K2 `limit_reasons` monitoring; reviewed allow-list path (D5) | C3, K2 | open |
| RK-220 | A CDN's default AI-crawler block list grows to include search-purpose agents (17_C3 rk-c3-4) | medium | high | honest purpose statements; signed identity; K3 outreach (D10; F8) | C3, K3 | open |
| RK-221 | Shared-hosting misclassification during a domain's first days (17_C3 rk-c3-5) | medium | low | signal-triggered group formation (D8) | C3 | open |
| RK-222 | LLM judge unreliable among strong systems and under circularity (52_K1 RK-K1-1) | high | high | independence rule; human diffs; PPI | K1 | open |
| RK-223 | Judge drift under a stable provider model name (52_K1 RK-K1-2) | medium | high | pinned versions; daily drift canary | K1, I4 | open |
| RK-224 | Multiplicity false blocks lead to a waiver culture (52_K1 RK-K1-3) | high | medium | power for multiplicity; top-up; waiver limits | K1, K2 | open |
| RK-225 | Synthetic suites diverge from real agent queries (52_K1 RK-K1-4) | medium | medium | aggregate-distribution comparison; opt-in calibration (C2) | K1 | open |
| RK-226 | Human label capacity below ≈ 20 h/day lengthens M/A-class gates (52_K1 RK-K1-5) | medium | medium | priority order; judge-only for P where allowed | K1 | open |
| RK-227 | Competitor benchmarking blocked by terms (52_K1 RK-K1-6) | unknown | low | internal suites still gate; the Q-31 gap is then unmeasured | K1, K3 | open |
| RK-228 | Frames expire before multi-release comparisons finish (52_K1 RK-K1-7) | low | low | monthly frames; label reuse by content_key | K1, G5 | open |
| RK-229 | Home-region loss becomes global through `D_max` if D9 is not adopted (53_K2 RK-K2-1) | low | very high | 53_K2 D9 cross-region removal quorum | K2, K3 | open |
| RK-230 | Untested restores fail when needed (53_K2 RK-K2-2) | medium | high | monthly restore tests (INV-178) | K2, owners | open |
| RK-231 | Alert fatigue from cause-based alarms (53_K2 RK-K2-3) | medium | medium | burn-rate-only paging | K2 | open |
| RK-232 | Canaries take a special path and pass while real items fail (53_K2 RK-K2-4) | low | high | ordinary hosts; rotation | K2, K3 | open |
| RK-233 | The tail-sampling tier is costlier than budgeted (dozens to hundreds of nodes) (53_K2 RK-K2-5) | medium | low | 3% retention; K4 pricing | K2, K4 | open |
| RK-234 | False automatic promotion, if automation is later enabled (53_K2 RK-K2-6) | low | high | operator-initiated promotion only | K2 | open |
| RK-235 | Policy erasure over-suppresses public-interest material (54_K3 k3-rk1) | medium | medium | the public-interest review at intake (product policy); K1 suppressed-share alerts | K3, K1 | open; 66_X7: text and mitigation re-based (prior mitigation: Art. 17(3)(a) balancing at review) [66_X7] |
| RK-236 | The review queue backs up and RM0 breaches one month (54_K3 k3-rk2) | medium | high | staffing parameter; bulk verified-owner tooling; expedited lane only for orders | K3, K2 | open |
| RK-237 | A provider retention change silently exceeds class 31's bound (54_K3 k3-rk3) | low | medium | quarterly registry review; contract-change intake | K3, I4 | open |
| RK-238 | Removal-channel abuse (fraudulent takedowns) (54_K3 k3-rk4) | medium | medium | element validation, literal scope, sender reliability, owner console | K3 | open |
| RK-239 | The robots departure (D5) reduces coverage versus Exa (54_K3 k3-rk5) | medium | low | measured; one artefact line to revert | K3, K1 | open |
| RK-240 | A free-text claim leaks a special-category value past the predicate lint (54_K3 k3-rk6) | medium | high | F6 probe; E5 repair | F2, F6, K3 | open; 66_X7: text re-based [66_X7] |
| RK-241 | Stranded commitments after measured fleet reductions (render −30%, extraction −37%) (55_K4 RK-K4-1) | medium | medium | D2 portfolio rule; re-homing (FM-4) | K4 | open |
| RK-242 | Class-S quality insufficient for deep or Answer premium aliases, forcing a ceiling-breaking class (55_K4 RK-K4-2) | medium | high | K1 gates; separate SKUs (OQ-381) | K4, K1 | open |
| RK-243 | Provider repricing or cache-hit collapse silently erodes fixed-price margins (55_K4 RK-K4-3) | medium | medium | weekly re-read; prefix lint; ceilings recomputed (FM-1, FM-2) | K4 | open |
| RK-244 | `deep` has a negative fully loaded margin at worksheet tokens and per-execution allocation (55_K4 RK-K4-4) | high | medium | pool-then-rerank; token cap (REQ-K4-11) | K4, I2 | open |
| RK-245 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-246 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-247 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-248 | *(omitted from the public edition)* | — | — | — | — | — |
| RK-249 | Removal leaks through derived copies: entity pages, view (d) documents, job outputs, novelty memory, a meta-only `noindex` page (X1-G-06, -13, -15, -45; merges X1a's meta-noindex risk and rk-x1d-3) (58_X1 rk-x1-1) | medium | high (legal) | REQ-X1-04 and derived-class canaries | K3, H5, F5 | open |
| RK-250 | KE freshness in Search and Answer is bounded by L7 plus activation, which rest on an unowned renderer, and can freeze for days under a policy promotion (X1-G-01, -09; merges X1b's new risk; RK-127 gains this consequence) (58_X1 rk-x1-2) | high if unresolved | high | an X1-G-01 owner (OQ-392) and an L7 SLI | G5, F5 | open |
| RK-251 | The migration cutover re-prices: a T0 temporary group, extra replicas, gate time and an owned dual-write pool (X1-G-02, -27, -33, -34) (58_X1 rk-x1-3) | high | medium (≈ $10⁵ per migration) | the DC-1 ADR and a K4 re-derivation | G5, E5, K4 | open |
| RK-252 | Corrections fixed in Search but never in the KE, and errata recorded as history (X1-G-17, -18; merges rk-x1d-1 and rk-x1d-2) (58_X1 rk-x1-4) | high if unresolved | high (served facts) | — (CF-216, OQ-400) | F2, F4 | open |
| RK-253 | Websets spend escapes its owner: a leaked key past the clamp, a cancel throttled behind creates, and invoices over-counting searches against Exa (X1-G-21, -48, -24; merges X1c's three candidates) (58_X1 rk-x1-5) | medium | medium to high (trust) | — (OQ-403, OQ-417, CF-217) | J1, I3, K4 | open |
| RK-254 | `K_floor` pressure from a frozen `ke_cut` and unreleased cursors makes KE joins fail loud (F6; X1-G-09, -53) (58_X1 rk-x1-6) | medium | medium | REQ-X1-09 | F5 | open |
| RK-255 | Partial register fold: Part III drafts from cluster-local owners (59_X2; 59_X2 (1)) | medium | medium | REQ-X2-77 and REQ-X2-78 lints | X2, Y13 | open (candidate) [59_X2] |
| RK-256 | Worksheet v2 slips past Y13, so HLD v2 §6.2 carries v1 numbers (59_X2; 59_X2 (2)) | medium | medium | Q-41(c) two-number rule; dispatch ADR-054 as the next unit | B2, K4, Y13 | open (candidate) [59_X2]; mitigated: worksheet v2 exists (62_X5); Y13 §8 update pending (62_X5 §5.1) [62_X5] |
| RK-257 | A generated output holds a newly `ai-use=n` page's content for up to one result-cache lifetime (59_X2; 59_X2 (3)) | certain | low | bounded at ≤ 600 s by ADR-073 §4 | H2 | open (candidate) [59_X2] |
| RK-258 | Gateway subresource CPU is unmeasured (59_X2; acquisition-storage) | — | — | K2 measures subresource attempts per render and CPU per subresource (ADR-004 D3; REQ-X2-08) | C4, K2 | open (candidate) [59_X2] |
| RK-259 | Surge-node availability at booking for a model-set swap (59_X2; model-migration) | — | — | — | G5, K4 | open (candidate) [59_X2] |
| RK-260 | Lending shortfall at the read peak delays migration parity (59_X2; model-migration) | — | — | — | E3, K2 | open (candidate) [59_X2] |
| RK-261 | The second region needs 2 surge groups at h_min = 2 (59_X2; model-migration) | — | — | ADR-034 | G5, E5 | open (candidate) [59_X2]; 66_X7: text re-based [66_X7] |
| RK-262 | The KE sidecar's witness supply depends on ADR-031; currency stays pessimistic until it is carried (59_X2; ke-internal) | — | — | ADR-031 | F4, F2 | open (candidate) [59_X2] |
| RK-263 | The entity id registry grows without bound (≈ 3×10⁹ entries plus history; never-delete) (59_X2; ke-internal) | — | — | — | F3 | open (candidate) [59_X2] |
| RK-264 | Licence-limited corroboration tips public truth statuses (pending Q-C) (59_X2; ke-internal) | — | — | G2 decision Q-C (ADR-023 §5) | F4 | open (candidate) [59_X2] |
| RK-265 | Content-store churn about 3.4× the `24_E1` D7 write rate (59_X2; dataflow-index-publication) | — | low | priced via ADR-054 (ADR-009) | E1, K4 | open (candidate) [59_X2] |
| RK-266 | Whole-page fallback over-hides entity pages until ADR-026 ships per-field provenance (59_X2; removal-compliance) | medium | low | ADR-026 per-field `support_sources` (ADR-049) | G5, K3 | open (candidate) [59_X2] |
| RK-267 | The typo-distance erratum trigger misreads a short real rename (59_X2; removal-compliance) | low | medium | the F6 audit | F4 | open (candidate) [59_X2] |
| RK-268 | The removal quorum's witness site adds an operated location (59_X2; removal-compliance) | certain | low | — (accepted; ADR-048) | K2 | open (candidate) [59_X2] |
| RK-269 | 176-token light windows may lose paraphrased answers (59_X2; serving-runtime) | — | — | REQ-H4-19 | H4 | open (candidate) [59_X2] |
| RK-270 | Second-region N−1 saturation on the surviving replica (59_X2; serving-runtime) | — | — | K2 measures; degraded binding disclosed (ADR-034); steer affinity traffic to the primary (ADR-034) [66_X7] | H2, K2 | open (candidate) [59_X2]; 66_X7: text re-based; mitigation adds steering to the primary [66_X7] |
| RK-271 | Collapse-by-default may diverge from Exa (59_X2; serving-runtime) | — | — | the OQ-027 probe | H3, B1 | open (candidate) [59_X2] |
| RK-272 | The KE warm tier's product query share is unmeasured (59_X2; ke-boundary) | — | — | ADR-030 revisit trigger | F5 | open (candidate) [59_X2] |
| RK-273 | Rust agent-build throughput below plan (60_X3 RK-X3-1) | — | — | DD3; the D3 switch condition | X3, X4 | open [60_X3] |
| RK-274 | `tikv-client` maturity (0.4.0) (60_X3 RK-X3-2) | — | — | D8 adapter, sidecar fallback, DynamoDB runner-up | X3, C1 | open [60_X3] |
| RK-275 | Lance and vLLM API churn (v15 majors; removed fields) (60_X3 RK-X3-3) | — | — | pins, adapters, certificates | X3, E1, E3 | open [60_X3] |
| RK-276 | Upstream relicensing or abandonment (60_X3 RK-X3-4) | — | — | D2 gates, DR-1, DR-2 | X3 | open [60_X3] |
| RK-277 | Simulation optimism: fault semantics kinder than reality (61_X4 RK-X4-1) | medium | high | calibrate against L4; sim–real parity ACs in S8 (D3) | X4, K2 | open [61_X4] |
| RK-278 | The live crawl draws a complaint or legal exposure (61_X4 RK-X4-2) | low | medium | MG-LIVE, identity page, kill switch, small approved seed set (D8) | X4, C3, K3 | open [61_X4] |
| RK-279 | Label scarcity keeps judged slices as monitors, so quality evidence stays thin (61_X4 RK-X4-3) | high | medium | tripwires + ratchet; OQ-442 | X4, K1 | open [61_X4] |
| RK-280 | S0 overflows the decomposition (≈ 45–60 tickets) (61_X4 RK-X4-4) | medium | medium | S0-A owns shared decisions; coarse granularity for adapters; run-time splits | X4 | open [61_X4] |
| RK-281 | Upstream archive or benchmark terms change (61_X4 RK-X4-5) | low | medium | the CT-370 terms registry; manifests by digest; the re-sample protocol (D7) | X4, K3 | open [61_X4] |
| RK-282 | Websets escalations at class M are ≈ 21% of LLM cost on worksheet v2 (62_X5 RK-X5-1) | — | — | class routing; self-hosted ≈ 30B lane (ADR-055 §4); OQ-451; ties to RK-175 | K4, I3 | open [62_X5] |
| RK-283 | Unapplied DI-345 and DI-361 would add ≈ +10% LLM tokens (≈ +720k and ≈ +192k tokens/s) (62_X5 RK-X5-2) | — | — | an owning ADR before v3 (OQ-452) | K4, coordinator | open [62_X5] |
| RK-284 | KE support index ≈ 24 TB per replica of NVMe is unplaced and unpriced (≈ 2 NVMe nodes per replica) (62_X5 RK-X5-3) | — | — | an owning ADR before v3 (OQ-452) | F1, K4 | closed by 71_X11 D8 (support index on node-attached Hyperdisk Balanced, ≈ $10.6k/month list, CL-816; ADR-079) [71_X11] · prior: open [62_X5] |
| RK-285 | T2 has 6.4 GiB per node to the 99% alarm on worksheet v2 (RK-209 restated) (62_X5 RK-X5-4) | — | — | ADR-014's admission rule; worksheet rows | G4, B2 | open [62_X5] |
| RK-286 | Render fleet sized at 200 nodes until K2 measures; ≈ −$0.5M/month at the measured 3.5 s basis (62_X5 RK-X5-5) | — | — | K2 measurement; OQ-450 | C5, K2 | open [62_X5] |
| RK-287 | The reference's behaviour can drift from its own documentation, so fidelity defaults are dated readings, not stable facts | — | — | REQ-X8-1: a dated conformance check at S0 and each C-stage sign-off against the reference's documentation, with live calls only under the reference provider's written permission (ADR-081); a contradiction opens an ADR amendment | X8 | open [*(omitted)*] |
| RK-288 | US state privacy law beyond California is unread; a duty elsewhere to delete or correct publicly available information would change the erasure basis (66_X7 RK-X7-1) | low | medium | counsel review; ADR-074 revisit trigger | K3 | open [66_X7] |
| RK-289 | Both serving regions are in the US, so a correlated US-wide event is not covered (66_X7 RK-X7-2) | low | high | accepted (ADR-074); the 99.99% path does not cover it | K2 | open [66_X7] |
| RK-290 | Affinity routing plus a region loss means the lost region's region-scoped cursors and pins are refused during failover (66_X7 RK-X7-3) | medium | low | explicit INV-8 errors; REQ-X7-02's test | J1, K2 | open [66_X7] |
| RK-291 | GPU price exposure: GPU lines are 55% of list infrastructure on A3; a GCP A3 price change moves COGS more than any architectural lever except model-class routing (65_X6 RK-X6-1) | — | — | the ADR-075 revisit trigger; the flex-start, L4 and M3 levers (65_X6 §4.3) | K4 | open [65_X6] |
| RK-292 | Spot multipliers move up to daily; committed totals with Spot shares (render 70%, CPU fleets 50%, write GPUs 20%) can drift (65_X6 RK-X6-2) | — | — | REQ-X6-07 (re-read ≤ 30 days; staleness alarm) | K4 | open [65_X6] |
| RK-293 | The DWS calendar-mode lead time (≥ 87 h) and ≤ 80-VM requests can delay a migration (65_X6 RK-X6-3) | — | — | ADR-017's ≤ 8-weeks-ahead booking absorbs it | E5, K4 | open [65_X6] |
| RK-294 | The T2 segment-store reload time is unmeasured (65_X6 RK-X6-4; D5) | — | — | REQ-X6-08: K2 records `t2_reload_s`; > 30 min per replica raises the D5 lever | K2, G5 | open [65_X6] |
| RK-295 | The `/context` façade is pinned to an archived schema the reference no longer publishes; the live endpoint may differ or be removed without an OpenAPI change (72_X12 RK-X12-1) | — | — | REQ-X8-1's gate re-read and probe (iv) (OQ-471) | I5, X8 | open [72_X12] |
| RK-296 | `compat` result pages fill with syndicated copies on widely republished stories (72_X12 RK-X12-2) | — | — | the cap of 5 per key, the per-profile K1 duplicate ratio and probe (i) (OQ-472) | H3, K1 | open [72_X12] |
| RK-297 | A join-scope stall ages every entity payload in a region for up to 7 h (disclosed after 60 min) (71_X11 RK-X11-1) | — | — | the bounded gate and held cut (ADR-079 item 1); disclosure past the L7 p99; omission with a notice when the delta budget runs out | F5, G5 | open [71_X11] |
| RK-298 | The hypothetical plan-class mix may under-state KE partition RPCs; peak CPU ≈ 2.4% against the 50% `shard_cpu_util` target (≈ 20× headroom), so the risk is to latency budgets, not capacity (71_X11 RK-X11-2) | — | — | v0 measurement of the plan mix; per-class tail budgets (D5) | F5, K2 | open [71_X11] |
| RK-299 | Repeated catch-up drains starve long-tail KE coverage (71_X11 RK-X11-3) | — | — | metric `ke_coverage_debt_docs`; OQ-475 | F2, K2 | open [71_X11] |
| RK-300 | Losing a zonal Hyperdisk volume drops citations on one replica until it is rebuilt (71_X11 RK-X11-4) | — | — | replica redundancy; rebuild drill (D8) | F1, K2 | open [71_X11] |
| RK-301 | A new shared store or cache is added without a leak-registry rule and leaks tenant-derived data (69_X9 RK-X9-1) | medium | high | the registry lint plus the cross-tenant canary as a release gate (REQ-X9-09/-10) | J2, K2 | open [69_X9] |
| RK-302 | Many tiny corpora make the per-corpus floor dominate pool cost (69_X9 RK-X9-2) | — | medium | bin-packing; offloading cold corpora (69_X9 §1.10) | J2, K4 | open [69_X9] |
| RK-303 | A large corpus stalls an embedding cutover's retirement of `M_from` (69_X9 RK-X9-3) | — | medium | gating with priority re-embed; a dual-`M` replica for dedicated corpora (69_X9 D10) | E3, G2 | open [69_X9] |
| RK-304 | The public-basis reach rule and the tenant-as-owner framing are legal readings not confirmed by counsel (69_X9 RK-X9-4) | — | medium | K3 review; OQ-478 | K3 | open [69_X9]; 77_X16: stays open (OQ-478 counsel half) [77_X16] |
| RK-305 | Private documents are systematically under- or over-ranked by neutral features and reserved slots (69_X9 RK-X9-5) | — | medium | the K1 mixed slice gates per class (69_X9 §1.11) | H4, K1 | open [69_X9] |
| RK-306 | OpenAI's API adds fields quickly, and the façades' lists drift (69_X9 RK-X9-6) | high | low | refuse by default; versioned lists in CT-291 | I1, I4 | open [69_X9] |
| RK-307 | SP-4's breadth withholds demand-only admission from some benign URLs, so demand-driven coverage shrinks (70_X10 RK-X10-1) | — | — | the K1 firing-share report; independent discovery still admits them | C1, K1 | open [70_X10] |
| RK-308 | Lite's light rerank runs on partial content when T1 cache hits fall (70_X10 RK-X10-2) | — | — | the T0 pin, `lite_content_partial_share`, the K1 lite slice switch | H3, K1 | open [70_X10] |
| RK-309 | 39 cells fragment connections to third-party subresource hosts, raising TLS work (70_X10 RK-X10-3) | — | — | ADR-004's 6 ms per-request revisit trigger | C4 | open [70_X10] |
| RK-310 | Hypothetical inputs now sit in the base: `snapshot_qps` 50 ($59k/month) and worst-case KE bases ($16.7k/month); a measured Snapshot rate near the 275 QPS crossover changes the cold class, not only the fee (73_X13 RK-X13-1) | — | — | the crossover is a worksheet line (CL-841); re-derive when K2 measures the Snapshot rate | B2, K2 | open [73_X13] |
| RK-311 | The KE plan-class mix and RPC counts (DI-514) are hypothetical; the per-class p99 budgets (ADR-079 item 7) assume them (73_X13 RK-X13-2) | — | — | replica sizing is insensitive below ≈ 21× today's KE CPU | F5, K2 | open [73_X13] |
| RK-312 | Under Q-46(e) as first ruled, a tenant's own delete purged within 24 h a held or preserved copy of its upload, including a §2258A preservation capture (REQ-K3-20) or a court-ordered preservation export; exposure: statutory preservation duty, spoliation or contempt (77_X16 RK-X16-1) | low (residual, after Q-50) | high | Q-50 (ADR-081): a copy under a legal preservation obligation (a court order or other legal process; a statutory duty under 18 U.S.C. §2258A(h) or §2703(f); a litigation hold the operator is legally obliged to keep) survives the tenant's delete, moved to the sealed legal-records store (CT-364) and re-encrypted under that store's key, so the corpus key is still destroyed within 24 h; counsel review (OQ-497) before S7 | K3 | mitigated by Q-50 (ADR-081) · prior: open, accepted by operator ruling [77_X16] |
| RK-313 | Until OQ-496 lands, long KE enumerations re-pin: an entity that changes between pins appears in its later state, so INV-14 holds per pin segment only (77_X16 RK-X16-2) | — | — | `pin_kind` disclosure and dedup on `entity_id` (REQ-I3-06) | F5 | open [77_X16] |
