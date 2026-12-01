# 23_D3 — Quality, spam, dedup and corpus selection: what to serve, and in which value tier

**Stream:** D (document processing)
**Ledger rows covered:** D3
**Researched:** 2026-11-29 (fetches 2026-11-29T23:29:31Z–23:33:08Z; written from 2026-11-29T23:40:00Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort as dispatched)
**Depends on notes:** 21_D1 (dep; `ContentDocument`, projections, quality vector, materialisation states), 15_C1 (dep; identity, alias edges CT-C1-04, host record CT-C1-06, the `y_d` yield loop, link-graph ownership question), Y2 (HLD v1, frozen frame), 13_B2 + `docs/design/capacity/`, 14_B3 (D1 identities, D6 publication and INV-17, D7 hydration, D9 FC-1, D11 removal), 24_E1 (D4 deferral of cross-URL dedup to D3; doc-scalar storage), 11_B1 (domain filters, `moderation`, Search `id`), 12_B4 / 40_H1 (CT-018 producers), 01_A7 (F18, F20–F22), 04_A4 (F2, F14). **Absent and assumed:** D2 (language, dates, category, `rel=canonical` interpretation), C2 (refresh scheduler), C4/C5 (challenge-page signals), G5 (release builder), F4 (copy detection). Assumptions are flagged in Open questions.
**Confidence overall:** medium. The mechanisms (shingling and min-wise sketches, Simhash, LSH banding, union-find clustering, trust propagation, collapse) are well documented in E4 papers, OSS code and comparable-product docs, and they agree. Exa discloses the *shape* (gates between crawl and serve, value-tiered mutually exclusive indexes, Simhash change detection, a feature store of domain and URL scores, demand-driven growth) but no internals. The value-score weights, thresholds and funnel shares are PROPOSED and must be tuned on v0/S1 data.

> **Labels.** DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids introduced here: `CT-D3-01…07`, `INV-D3-a…d`, `REQ-D3-01…26`, `OQ-D3-1…9`, `RK-D3-1…6`, `CF-D3-1…3`, `DI-D3-1…8`, `CL-D3-1…12`, `S-D3-01…22`. The coordinator assigns final ids at fold. Facts about Exa are as of 2026-11-29 (Q-20).

---

## 0. Verdict

1. **Corpus selection is a decision system over versioned verdicts, not a filter.** Every processed document gets one `SelectionVerdict` (CT-D3-01): hard eligibility gates, a duplicate-cluster role, a value score, and a target value tier. The verdict is a derived artifact keyed on its inputs (INV-2), it becomes visible only through a release (INV-3), and it never deletes an observation or content (INV-1, INV-D3-b). That is the only way to satisfy Exa's own framing of the job: deciding which pages to index, which links to follow, which pages duplicate pages already held, what has gone stale and what should never have been picked up, where "a signal only counts if a decision changes and search gets better" (F1, E3).
2. **The served set is a quota, so admission is a threshold, not a rate.** The served set is held at 10¹¹ docs (T0 2×10⁹ / T1 8×10⁹ / T2 9×10¹⁰; `served_t0…t2`). B2's 5×10⁸ admits/day (`admit_rate` 0.2 × `discovery_fetch_per_day`) therefore forces **5×10⁸ evictions/day at steady state**: 0.5% of the served set per day, a mean residence of ≈ 200 days. A daily tier planner turns value scores into quantile cut-offs (θ_T0, θ_T1, θ_served) with hysteresis and per-release move budgets. Admission, tier moves and eviction all read the same plan (D11).
3. **Dedup is four decisions, and D3 owns two and a half of them.** C1 owns URL-seen and alias edges; E1 owns byte-identical refreshes within a representation. D3 owns cross-URL exact dedup (on D1's main-text projection hash), near-duplicate clustering, and the fingerprint used for per-URL change detection (DI-089). Each purpose gets its own fingerprint (D2).
4. **B2's near-duplicate state is under-sized by about 5× for the operating point it implies.** Four permuted 64-bit Simhash tables (`simhash_copies` = 4, 3.2 TB) give 16-bit exact-match prefixes. At 10¹¹ fingerprints each probe matches ≈ 1.5×10⁶ entries, so one k = 3 query scans ≈ 6×10⁶ fingerprints, which is infeasible at 4.4×10⁴ queries/s. With 20 tables (6 blocks, choose 3), each probe matches ≈ 23 entries and a query checks ≈ 470. The near-dup state is then ≈ 41 TB per copy on NVMe (tables 16 TB, sketches 12.8 TB, exact index 3.2 TB, map and verdicts 8.8 TB), at ≈ 0.5% of total cost (§3 N-6…N-9; CF-D3-1).
5. **Cluster, elect, collapse; never drop.** Clusters are canonical-anchored stars, not transitive closures, because union-find chaining is what turns one template change into a giant cluster (F7, F8). The canonical is elected from *eligible* members only, by a deterministic, ranked-signal policy with an incumbency margin. Same-site variants are never indexed. Cross-domain copies on trusted hosts are indexed as **collapsed secondaries** at T2 cost, because `includeDomains`/`excludeDomains` and date filters are hard constraints (11_B1 §4.1; INV-20) that must see the URL actually returned. Collapse runs after filters (INV-D3-d).
6. **Quality under HD-9 is a cascade of off-the-shelf models and rules, used as features.** Rules and released CPU classifiers run on all ≈ 70,600 non-identical docs/s. Exemplar-centroid scores over the embeddings G2 already computes cost no extra GPU. A released GPU classifier runs only on the uncertain band and on T0 candidates, at ≈ 6–8 H100-class GPUs. Pretraining-quality classifiers measure "educational value" or "looks like curated Q&A" (F10). That is not what an agent retrieving product pages, docs and listings needs, so they are features, never gates (D9).
7. **Utility is the value signal Exa's disclosures point to, and it needs two corrections.** The index "grows around what our customers search for" (04_A4 F14, E1). D3 consumes k-anonymous, non-ZDR per-document utility aggregates (a proposed CT-018 extension). It corrects them for **exposure bias** (lite searches T0 + T1 first, so T2 documents are under-exposed; RK-B2-6) and for the **rich-get-richer loop**, using an exploration floor and eval-plane counterfactual replays (D11).
8. **Spam, mirrors and soft-404s are mostly host-level problems, and their costliest failure is self-inflicted.** D3 owns the host-level link graph (answering 15_C1 OQ 6): ≈ 3×10⁸ host nodes, ≈ 10¹⁰ edges, TrustRank-style propagation in ≈ 30 core-minutes per run (F5). The worst failure is not spam. It is a bot-challenge or CDN error wave that looks like 10⁷ soft-404s or one giant cluster, and that would evict good pages. So eviction has hysteresis, challenge fingerprints are classified as fetch failures, and a host circuit breaker pauses evictions (D7, FD-5).

---

## 1. Scope and boundaries

**D3 owns** the transformation *processed document version (+ host, link and demand aggregates) → selection verdict, duplicate-cluster membership, host quality record, tier plan*, and the policy that interprets them.

| Concern | Owner | D3's interface to it |
|---|---|---|
| URL identity, seen-test, alias edges (redirects, `rel=canonical`, learned rules) | C1 | consumes CT-C1-04 alias edges and CT-C1-02 registry state; supplies **dup evidence for learned alias rules** and per-domain yield `y_d` (CT-C1-06 feedback) |
| Byte-identical refresh as a pointer observation | E1 (D4) | consumes `dedup_of`; byte-identical refreshes reuse the previous verdict and run no D3 work |
| Main-content extraction, quality vector, projections | D1 | consumes CT-D1-01 (`quality`, `projections`, `materialization`, `layout_type`, `outlinks`); D1 never drops content (D1 D5), so every gate lives here |
| Language, dates, semantic category, `rel=canonical` / hreflang interpretation | D2 (absent) | consumes as features (assumed interface, OQ-D3-8) |
| When to refetch | C2 (absent) | supplies tier, duplicate role and value score; C2 refreshes non-canonical members less often |
| Release build, manifests, tier segments | G5 (absent), G1–G4 | supplies verdict columns at cut `V_n` (CT-E1-2); G5 enforces INV-17 in the manifest |
| Serve-time collapse and hard filters | H3 (fusion), H2 | supplies `cluster_id` and `role` as a filter/metadata view; H3 collapses after filters |
| Removal, suppression, never-serve policy | K3 (W3), removal service CT-B3-07 | D3 **requests** policy suppressions; it never enforces removal. Re-election never promotes a suppressed member |
| Copy-aware truth discovery | F4 | supplies cluster membership and origin (CT-D3-02 change feed) |
| Selection evaluation gates, replay | K1 | D3 defines the slices and the counterfactual-replay gate (D14); K1 runs them |
| Model serving | E3 (Q-38 C5), CT-016 | consumes released classifiers through the model gateway; GPU reservations are charged to the `selection` crawl class (INV-6) |

**Out of scope:** training or fine-tuning any model (HD-9); human labelling operations beyond seed lists and eval sets; ranking features at query time (H4); entity-level dedup (F3).

---

## 2. Requirements

**Functional.** D3 must:
- (R1) decide, for every processed document version, whether it is **eligible** to serve, with reasons;
- (R2) detect **exact and near-duplicate** documents across URLs, and assign each to a cluster with a role (canonical, secondary, member);
- (R3) **elect** a canonical per cluster that is stable, deterministic and never a suppressed or ineligible member;
- (R4) detect **soft-404s, dead pages, mirrors, spam pages and link farms**, and produce host-level quality and authority;
- (R5) label **safety** classes, both filterable (for `moderation: true`, default false, E2 exact; F2) and never-serve (submitted to K3 as suppressions);
- (R6) score **value** and assign each served doc to **exactly one** value tier under quotas and byte budgets (HD-12, INV-17, REQ-B2-04);
- (R7) keep the served set at its target size by **admission and eviction**, and age out pages that can no longer be refreshed (14_B3 D11's robots rule);
- (R8) feed acquisition (C1, C2) and the KE (F4), and explain every decision ("trace a bad search result back to the page-level prediction that caused it", F1).

**Non-functional.**

| # | Requirement | Source |
|---|---|---|
| NFR-1 | Per-doc path ≥ 91,800 docs/s at peak (70,579/s mean non-identical docs), CPU only, ≤ 2 ms/doc target | §3 N-1; 21_D1 E-1b |
| NFR-2 | Per-doc verdict within **10 s p50** of the D1 commit, out of the 100 s L1i slack (`bud_l1_*`) | 13_B2 §4.4; proposed `bud_l1_select` |
| NFR-3 | Near-dup lookups ≥ 5.7×10⁴/s at peak (new + materially changed docs), batched | §3 N-4 |
| NFR-4 | Determinism: the same inputs, definition and plan give the same verdict on any host (INV-2) | 14_B3 INV-2 |
| NFR-5 | Reversibility: every verdict is recomputable from committed inputs; a bad policy is rolled back by recomputation, never by re-crawl | INV-D3-b |
| NFR-6 | Tier quotas within ±1% per release; per-day tier moves ≤ 1% of each tier | §7.9 |
| NFR-7 | Selection changes ship only through per-slice gates, including language and page-type slices | REQ-A4-08; Q-38 (per-slice evals) |

---

## 3. Numbers

Design point (Q-23). Worksheet ids are cited where they exist. New rows are proposed in Register deltas.

| # | Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|---|
| N-1 | Docs needing D3's per-doc path | **70,579/s mean, 91,752/s peak** (6.10×10⁹/day) | non-identical successful fetches (discovery 2.5×10⁹ + non-identical refreshes 3.6×10⁹) | E5 | CPU-only per-doc path; byte-identical refreshes (1.54×10⁹/day) reuse the verdict | `payload_rows_per_day`; 21_D1 E-1b |
| N-2 | Per-doc CPU at a 2 ms target | ≈ 141 vCPU mean, ≈ 184 peak | vCPU | E5, hypothetical (unmeasured) | measure at v0 (REQ-D3-24) | — |
| N-3 | Change classes of refreshes | material 1.29×10⁹/day (14,873/s); cosmetic 2.31×10⁹/day (26,771/s); identical 1.54×10⁹/day | refresh fetches of served docs | E5 on `change_fraction` 0.25, `identical_refresh_fraction` 0.3 | three classes, not two (D2; CF-D3-2) | `refresh_per_day` |
| N-4 | Near-dup lookups | **43,808/s mean, ≈ 57,000/s peak** (discovery + material refreshes) | queries | E5 | online, batched per table; cosmetic refreshes keep their cluster | — |
| N-5 | Admissions = evictions at steady state | 5×10⁸/day; 0.5%/day of the served set; mean residence ≈ 200 days | docs | E5 (`admit_rate` 0.2) | admission is a quota threshold (D11) | `new_admits_per_day`, `served_docs` |
| N-6 | Simhash tables, B2 design (4 tables, 16-bit prefix) | ≈ 1.5×10⁶ matches per probe, ≈ 6.1×10⁶ per query | fingerprint comparisons | E5 on Manku's table method (F4) | **infeasible**: ≈ 2.7×10¹¹ checks/s, ≈ 2 TB/s of scanned fingerprints | `simhash_copies` |
| N-7 | Simhash tables, D3 design (6 blocks choose 3 = 20 tables, ≈ 32-bit prefix) | ≈ 23 per probe, ≈ 470 per query; 8.8×10⁵ probes/s mean (1.14×10⁶ peak); 16 TB uncompressed | fingerprints; NVMe 4 KB reads | E5 | NVMe-resident sorted tables with an in-RAM block index (≈ 32 GB); ≈ 7% of one node's IOPS budget per 5 nodes | `ssd_node_iops` (15_C1 N4) |
| N-8 | Near-dup state per copy | tables 16 TB + exact projection-hash index 3.2 TB + fingerprint→doc map 2.4 TB + 32×32-bit MinHash sketch 12.8 TB + cluster/verdict records 6.4 TB ≈ **41 TB** | bytes, 10¹¹ docs | E5 | ×2 replicas (rebuildable from derived columns) ≈ 82 TB ≈ 5 NVMe nodes ≈ $40k/month ≈ 0.5% of the $8.25M total | `kv_*` (B2 ≈ $8k per KV node-month) |
| N-9 | LSH alternative (FineWeb parameters: 112 MinHashes, 14 bands × 8) | P(candidate) = 1 − (1 − s⁸)¹⁴: 0.05 at s = 0.5, 0.21 at 0.6, 0.77 at 0.75, 0.92 at 0.8, 0.99 at 0.85 | probability per pair | E5 on E4 (F6) | 14 band keys per doc ≈ 18 TB; similar bytes, and hot buckets on templated hosts; kept as the switch option | — |
| N-10 | Host graph | ≈ 3×10⁸ hosts (`host_rows`), ≈ 10¹⁰ distinct host edges (E5; Common Crawl's 3-month host graph is 2.5×10⁸ nodes / 2.2×10⁹ edges, 15_C1 F14) | nodes, edges | E5 on E4 | TrustRank / PageRank at 20 iterations ≈ 2×10¹¹ edge-ops ≈ 33 core-minutes per run; daily | 15_C1 F14; F5 |
| N-11 | Page-level link graph (if ever needed) | ≈ 10¹² edges × 20 iterations ≈ 56 core-hours | edge-ops | E5 | not needed at C0: page in-link breadth comes from C1's `ref_domains_sketch` | 15_C1 §4 |
| N-12 | Released GPU classifier throughput | 15×10¹² tokens in 6,000 H100-h ≈ 2.5×10⁹ tokens/H100-h | tokens, a 110M-parameter BERT-class model at ≤ 512 tokens | E4 (F10) | all embedded docs (1.79×10⁹/day × 512) would need ≈ 15 GPUs; the uncertain band (10%) ≈ 1.5; T0 material changes ≈ 4.3 | `docs_embedded_per_day` |
| N-13 | D3 GPU budget | ≈ 6–8 H100-class GPUs (≈ 170 GPU-h/day) | GPUs, write pool | E5 | < 2% of the write pool (≈ 444); charged to the `selection` class | 13_B2 §4.5 |
| N-14 | Tier moves | ≤ 1%/day of each tier: T0↔T1 ≤ 2×10⁷/day, T1↔T2 ≤ 8×10⁷/day; promotions to T0 add 3 passage vectors ≈ 2×10¹⁰ tokens/day (0.7% of the 3×10¹² embed tokens/day) | docs, tokens | E5 | move budgets are cheap; the binding constraint is churn of Search ids and Monitor seen-sets, not GPU | `vectors_per_doc_t0` |
| N-15 | Per-release D3 volume at Δ = 60 s | ≈ 3.5×10⁵ admits + evictions and ≈ 7×10⁴ tier moves per release | docs | E5 | ≈ 6% of the ≈ 1.24×10⁶ upserts per release that B2 already sizes | 13_B2 §4.4 |
| N-16 | Cross-domain secondaries | **5% of served docs** (5×10⁹), indexed at T2 cost (232 B RAM + ≈ 2 KB NVMe) | docs | E5, hypothetical | within the 10¹¹ quota (they displace tail docs); +0 GPU (the vector is reused from the canonical) | `ram_per_doc_t2` |
| N-17 | Literature duplicate rates (not ours) | FineWeb: per-snapshot MinHash dedup at ≥ 75% similarity took 36T → 20T tokens (≈ 44% of tokens) | tokens, base-filtered Common Crawl | E4 (F6) | duplicate share is large, so collapse matters. **Our served-population rate is unknown**, and K2 measures it | — |

**What the numbers say.** CPU and GPU are small for D3. The binding constraints are (a) the probe fan-out of the near-dup index, which fixes the table design; (b) the steady-state churn implied by the admission rate, which forces a threshold-based planner with hysteresis; and (c) the stability of public identifiers (canonical URL = Search `id`, 11_B1 §4.1), which forces incumbency margins.

---

## 4. Interfaces

**Produced** (provisional ids):

| Contract | Consumers | Semantics |
|---|---|---|
| **CT-D3-01** `SelectionVerdict` (derived column `selection` + KV doc scalar, exported to the cut) | G5 (P1/P2: admit, evict, tier move), C2 (refresh class), H3 (via the filter/metadata view), K1, K2 | `{doc_key, obs_id, eligible, reasons[], cluster_id, role, value_score, components{utility, prior, quality, authority, penalties}, tier_target, tier_prev, probation_until?, plan_id, policy_version, feature_versions, verdict_gen}`. Keyed on `H(doc version, feature versions, policy_version, plan_id, prev verdict_gen)` (INV-2). Applied in `verdict_gen` order (INV-13) |
| **CT-D3-02** `DupCluster` table + change feed (CT-B3-09 pattern) | G5, H3 (collapse key), F4 (copy detection), C2 (crawl duplicates less), C1 (alias-rule evidence), K1 | `{cluster_id@gen, canonical_doc_key, members[{doc_key, role ∈ canonical \| secondary \| member \| ineligible, sim_to_canonical{J̃, containment}, origin_clock_value, host_key}], election{reason, margin}, verdict_gen}`. Cluster ids are generation-scoped and unstable (14_B3 D1). The feed emits `canonical_changed{old, new}` |
| **CT-D3-03** `HostQuality` (feature-store rows) | C1 (`y_d`, mirror, soft-404 prior), C2, C3 (host health), F4 (source-trust prior), H4 (optional ranking feature), K2 | per host and registrable domain: `{trust, distrust, spam_score, mirror_of?, soft404_rate, wildcard_200 (from C1), unique_content_yield, served_by_tier, value_prior, challenge_rate, policy_version}` |
| **CT-D3-04** `TierPlan` | G5 (quotas, byte budgets per REQ-B2-04), C2 (tier refresh quotas, 13_B2 D2), K4, K1 | `{plan_id, cut_id, served_target, quota{T0,T1,T2}, cutoffs{θ_T0, θ_T1, θ_served}, hysteresis h, move_budget{per tier pair, per day, per release}, exploration_frac, computed_from{utility window, feature versions}}`. Forward-only, fenced (INV-12) |
| **CT-D3-05** `SafetyLabels` (part of CT-D3-01, plus a filter posting) | G4/G5 filter view, H2 (`moderation`, compliance profile CT-B1-27) | `{labels: bitset{adult, violence, hate, self_harm, …}, confidence, label_version}`. `unknown` is a distinct state |
| **CT-D3-06** Policy-suppression request | removal service (CT-B3-07, basis `policy`), K3 | `{scope (url \| host \| content_digest), class, evidence, policy_version, request_id}`. Idempotent on `(scope, basis, request_id)` |
| **CT-D3-07** Selection definition registry | control plane, K1, E2 | `{policy_version, features@v, models (CT-016 ids), thresholds, weights, exemplar sets@v, seed lists@v, eval report id}`. Activation is a gated desired generation (D1 D4 pattern) |

**Consumed:** CT-B3-10 (`ObservationCommitted`, status, `dedup_of`); CT-D1-01 (quality vector, projections, layout type, outlinks); CT-C1-02 (state, `ref_domains_sketch`, `t_disc_first`); CT-C1-04 (alias edges); CT-C1-06 (host record: `wildcard_200`, trap score, push and sitemap facts); CT-018 demand aggregates (DemandGap from 15_C1, class counts from 40_H1, request counters from 50_J1) plus the **proposed `DocUtilityAggregate`** below; CT-B3-07 deny set (eligibility mirror); CT-E1-2 table cut; CT-016 model gateway; D2 metadata (assumed).

**Proposed CT-018 extension (ZDR-safe; PROPOSED; q-candidate OQ-D3-1):** `DocUtilityAggregate{window (1 h), region, doc_key, tier_searched_mask, impressions_bucket, exposures_bucket, distinct_tenant_bucket}`. It is emitted from non-ZDR, public-corpus executions only, with `distinct_tenant_bucket ≥ k` (k = 3), and holds no query text and no tenant id. `exposures` counts executions that *searched* the doc's tier, which is what corrects lite's tier-first bias (D11).

**Contract change proposed:** CT-B3-02 manifest gains `selection{policy_version, plan_id, verdict_gen range}` so a pinned read names the selection it was built with ("a snapshot pins the verdict version").

---

## 5. Data model

```
selection_features (derived column per document version; INV-2)
  doc_key, obs_id, features_version
  fp      {proj_hash128 (D1 main_text_projection_hash), simhash64 (main-text projection, weighted word 1- and 2-grams),
           minhash32x32 (word 5-shingles, 32 seeds), shingle_count}
  content {main_chars, boilerplate_char_ratio, link_density_main, hidden_text_chars, template_repeat_ratio,
           layout_type (D1), materialization (D1), lang + conf (D2), category (D2), t_pub? (D2)}
  rules   {stopword_ratio(lang), symbol_ratio, dup_line_ratio, max_term_freq, punct_line_ratio, …}   -- Gopher/C4-class
  models  {cpu_quality (released fastText-class), knn_scores{exemplar set → cosine} (post-embedding),
           gpu_quality? (band only), safety{labels, conf}}   -- each with its CT-016 model id
  status  {final_http, redirect_sink?, challenge_match?, soft404{verdict ∈ no|suspected|yes, reasons[]}}

dup_index (KV, NVMe; rebuildable from selection_features)
  exact:   proj_hash128 → [doc_key]                                    -- cross-URL exact (16 B + refs)
  tables:  T_1…T_20: sorted π_i(simhash64) blocks + RAM block index      -- Manku-style (F4)
  fpmap:   simhash64 → [doc_key]
  sketch:  doc_key → minhash32x32 (128 B)
dup_cluster (KV + table export, CT-D3-02)
  cluster_id@gen, canonical, members[{doc_key, role, sim{J̃, c}, origin, host_key}], election{reason, margin}
selection_verdict (KV doc scalar; versioned export into the cut; CT-D3-01)  -- 24_E1 §3 "fast-changing doc scalars"
host_quality (feature store; CT-D3-03), host_graph (derived table: host_src → host_dst, weight, first_seen)
tier_plan (registry; CT-D3-04), decision_log (append-only: verdict_gen, inputs, reasons; the lineage for INV-5)
```

**Rules.**
- `selection_features` is computed once per non-identical observation and is immutable. A byte-identical refresh points at the previous features (E1 D4).
- `selection_verdict` depends on the previous verdict only through hysteresis state. It is therefore a deterministic fold over `verdict_gen` (INV-13).
- The near-dup index stores **served and recently admitted docs only** (≈ 10¹¹). Rejected candidates are not indexed; their fingerprints remain in `selection_features` for batch re-clustering.

---

## 6. Design: the selection pipeline

```
 CT-D1-01 ContentDocument ─┐            per-doc streaming path (≈ 70.6k docs/s; ≤ 10 s p50)
 CT-B3-10 status, dedup_of ┼─▶ [1 features: fp · rules · CPU classifier · status] ─▶ [2 soft-404 / challenge]
 CT-C1-04 alias edges ─────┤      ─▶ [3 exact + near-dup lookup (batched) → verify → cluster assign]
 CT-C1-06 / CT-D3-03 host ─┘      ─▶ [4 eligibility gates] ─▶ [5 value score V (priors + utility + quality)]
                                  ─▶ [6 tier_target from TierPlan + hysteresis] ─▶ commit selection verdict (outbox)
                                          │                                    └─▶ CT-D3-06 policy suppression (never-serve)
                                          ▼
                       G5 P1 cut V_n reads verdicts ─▶ admit / evict / move (one manifest, INV-17)
 post-embedding refine (minutes): exemplar kNN on G2 vectors; GPU classifier on the uncertain band ─▶ verdict_gen+1
 batch (daily unless stated): host graph → trust/distrust · mirror detection · DocUtility roll-up · TierPlan ·
                              weekly deterministic re-cluster · counterfactual replay gate (K1) for any policy change
```

**The per-doc path (one document version).**
1. **Features.** From D1's main-text projection, compute the fingerprints (D2), the rule features and the released CPU quality classifier. Status comes from the observation: the final HTTP status, redirect chain and challenge-page fingerprint match.
2. **Soft-404 and challenge check** (§7.5). A challenge or interstitial is a *fetch failure*: the doc keeps its previously indexed observation, and no new version is admitted (INV-8).
3. **Dedup.** Probe the exact index first, then the 20 Simhash tables, both in sorted batches per table. Verify each candidate against its **cluster's canonical** with the MinHash sketch (and an exact shingle comparison from the content store when the estimate falls in the ambiguity band). Then join that cluster or found a new one (§7.3).
4. **Eligibility gates** (hard, with reasons): deny-set hit (mirror only; removal enforcement stays with K3); final status not 2xx; soft-404 confirmed; `materialization ∉ {ok, empty_legitimate}` or main content below the minimum; never-serve safety class; spam score above the hard threshold; an alias of a servable URL (C1 alias edge or a same-cluster same-host variant).
5. **Value score** `V` (§7.9).
6. **Tier target** from the current `TierPlan`, with hysteresis against `tier_prev`, a probation rule for new docs, and the release move budget. Then commit the verdict and its outbox record. The release builder picks it up at its next cut.

**Post-embedding refinement.** Admission happens *before* embedding, since B2 embeds only admitted and changed docs. Exemplar-centroid scores and the GPU band classifier therefore run after G2 commits a vector. They can demote or evict a wrongly admitted doc within one refinement cycle. The cost of a wrong admission is bounded by one embedding.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Four dedup decisions, and a fingerprint per purpose

**Mechanism.** Byte equality, text equality, near-equality and "changed since last time" are different questions with different error costs.
- Broder defines **resemblance** r(A,B) = |S(A)∩S(B)| / |S(A)∪S(B)| over w-shingles and **containment** c(A,B) = |S(A)∩S(B)| / |S(A)|, both estimable from fixed-size min-wise samples (F3).
- Charikar's Simhash maps weighted features to an f-bit fingerprint where near-duplicates differ in few bits (F4).
- Main-content input shifts near-dup detection toward recall, and full content toward precision (21_D1 F19).

**Decision (D2).**
- *Cross-URL exact:* D1's 128-bit `main_text_projection_hash`. A mirror whose chrome differs but whose article is identical is caught at zero false-positive cost.
- *Near-dup candidates:* a 64-bit Simhash over the main-text projection (weighted word unigrams and bigrams). This is recall-oriented by design. False candidates are removed by verification, not by the fingerprint.
- *Verification:* a 32×32-bit MinHash over word 5-shingles of the main-text projection gives resemblance and **containment**. Containment catches the "article reprinted inside a page with comments" case that resemblance misses.
- *Change detection* (per URL, against its own previous version): three classes. **identical** (same projection hash); **cosmetic** (hash differs, Simhash Hamming ≤ h_change = 3); **material** (otherwise).
  - Embeddings and claims cascade on *material* (D1 D3; REQ-B2-08).
  - Exa's disclosed mechanism is this one: per-page Simhash "from a previous crawl" to decide re-embed or skip (DISCLOSED, 01_A7 F18; CL-060).
  - CF-D3-2: B2 treats *cosmetic* refreshes as metadata-only. Under B3 D7's hydration rule, the release then keeps indexing the *old* observation, and Search shows text up to one material change stale (a changed price, for example). The lexical, doc→obs and highlight inputs should follow *cosmetic*, and vectors should follow *material*. That adds ≈ 26,800 lexical upserts/s (CPU only) and is G1/G5's call (OQ-D3-4).

**Invariant.** INV-2: every fingerprint is a derived artifact keyed on `(projection, definition)`, so a fingerprint change is a migration, not a mutation. INV-1: no dedup verdict touches an observation.

### 7.2 Sizing the near-duplicate index at 10¹¹

**Mechanism (Manku et al., F4).** Keep t sorted tables of permuted fingerprints. For f = 64 and k = 3, a query probes each table on its leading p bits and checks Hamming distance on the matches. The tables must make p ≈ log₂ N (≈ 36.5 at 10¹¹) for the matches per probe to stay small. With the bits split into 6 blocks, any ≤ 3 differing bits leave at least 3 blocks intact, so the C(6,3) = 20 block-triples guarantee a probe with a ≈ 32-bit exact prefix.

**Numbers.** B2's 4 tables (16-bit prefix) produce ≈ 6×10⁶ comparisons per query (N-6). The 20-table design checks ≈ 470 (N-7). 35 tables (7 blocks choose 4) would reach ≈ 34 per query at 28 TB. The 20-table design is the knee.

**Decision (D3).**
- 20 NVMe-resident sorted tables with an in-RAM block index, plus the exact index, map and sketches: ≈ 41 TB per copy, 2 replicas.
- Lookups are batched per table in sorted order (the 15_C1 D3 pattern).
- Candidates within Hamming ≤ 3 are verified at resemblance J̃ ≥ 0.80, or containment ≥ 0.90 with the shorter doc ≥ 30% of the longer.
- The sketch's standard error at J = 0.8 with 32 hashes is ≈ 0.07. Estimates within ±0.1 of a threshold get an exact shingle comparison from the content store. This is a minority path, and K2 meters it.

**Switch when** the K1 near-dup slice shows Simhash recall loss on heavily templated hosts. Then add MinHash-LSH banding (F6's 14 × 8 parameters: 0.77 candidate probability at s = 0.75) for those host classes only (N-9).

**Invariant.** The index is a cache of `selection_features`. Losing it never loses a verdict, which is recomputable (NFR-5). While it rebuilds, dedup **fails open**: new docs are admitted with `cluster = provisional`, capped by the admission budget, and reconciled after the rebuild (FD-10).

### 7.3 Clusters without chaining, and canonical election

**Mechanism.** FineWeb and datatrove cluster transitively: A, B and C share one duplicate cluster when A–C and B–C are duplicate pairs, "even if A and B do not" (F6). Datatrove's own docstring states the consequences:
- the kept document is the union-find root, so "the result depends on the order in which pairs are processed";
- "No quality ranking or source preference is applied";
- quality filters applied after dedup "can remove the kept document even when the discarded copies would have passed, so the cluster loses every copy" (F7).

Those are acceptable for a training set. For a served index they are three bugs: chaining (a template drift links unrelated pages into one giant cluster), an arbitrary canonical, and a lost last copy.

**Decision (D4, D5).**
- **Canonical-anchored star clusters.** A doc joins a cluster only if it verifies against that cluster's *canonical*. Cluster diameter is bounded, and chaining is impossible by construction.
- **Online assignment, weekly batch re-cluster.** Between batches, assignment is incremental (order-dependent, like any online clustering). A weekly deterministic batch re-cluster over the full fingerprint set, with total-order tie-breaks, publishes a new cluster generation.
- **Cluster growth caps.** A cluster may grow by at most G_c members per day per host (PROPOSED 10⁴). Growth beyond the cap freezes merges for that host and alarms (FD-1).
- **Election among eligible members only** (INV-D3-a). The signals are ranked:
  1. the declared target, when it is in the cluster: redirect target, then `rel=canonical` target, then sitemap inclusion ("Redirects: A strong signal … rel=canonical … A strong signal … Sitemap inclusion: A weak signal", F8; a hint, never a rule);
  2. host trust (CT-D3-03);
  3. **originality**: the earliest of D2's `t_pub` (publication clock) and the first observation's `t_fetch`, with clocks named per INV-7;
  4. completeness (`main_chars`);
  5. HTTPS over HTTP (F8);
  6. shorter normalised URL;
  7. lowest `doc_key`.

  An incumbent canonical is displaced only by a margin (PROPOSED: a higher rank class, or ≥ 2 positions within the same class). That margin matters because the canonical URL *is* the public Search `id` (11_B1 §4.1), and Monitors' seen-sets key on `doc_key` (14_B3 D12).

**Invariant.** INV-D3-a (last servable copy): a cluster with at least one eligible member always has exactly one served canonical. INV-4: re-election never promotes a member that the deny set covers, and suppression of the canonical triggers re-election at the next cut (the deny set already hides it at read time).

### 7.4 Collapse, not drop: what the index holds for a cluster

**Mechanism.** A served result must satisfy hard filters: domains (≤ 1,200 entries, host, path prefix or `*.`), published dates, and `moderation` (11_B1 §4.1; INV-20). Syndicated copies differ exactly on domain and date. An index holding only the canonical (apnews.com) silently fails a query restricted to the syndicator (reuters.com). That violates INV-20, not just recall. Elasticsearch's collapse shows the serve-time primitive: "selecting only the top sorted document per collapse key", with optional `inner_hits` to expand groups (F9).

**Decision (D6).**
- **Same-host variants** (protocol, parameters, print views) are aliases. They are never indexed, and C1's alias edges plus D3 evidence feed C1's learned rules.
- **Cross-domain members on hosts above a trust threshold** are indexed as **secondaries** at T2-class cost, whatever the canonical's tier. Their lexical postings are their own (their text is nearly the same), and the dense vector is the canonical's (no GPU).
- **Other members** (scrapers, low-trust copies) are recorded as members only.
- **Fusion collapses by `cluster_id` *after* hard filters** (INV-D3-d). It keeps the highest fused score, the canonical on ties, and over-fetches k + δ (as 14_B3 D11 already does for suppression).
- The `extended` profile MAY expose `alternates[]` (OQ-D3-6).
- Exa's behaviour on syndicated duplicates is **UNKNOWN** (OQ-027). A one-query probe would settle fidelity (q-candidate).

**Why not drop non-canonicals** (FineWeb's choice): it breaks hard filters and attribution (agents cite the URL they were given), and it makes errors irreversible. **Why not index everything and collapse:** members are ≈ 44% of tokens in base-filtered Common Crawl (N-17), so indexing all of them would spend the served-set quota on copies.

### 7.5 Soft-404s, dead pages and aging

**Mechanism.**
- Google reports a soft 404 when a 2xx response's content "suggests an error … an empty page or an error message". It removes already-indexed URLs that return 4xx (except 429) and preserves 5xx URLs "but eventually dropped" when errors persist (F11).
- Large redirect studies find "sink" URIs where many redirects converge, and custom 404 pages of which "almost half [are] soft 404s" (F12).
- C1 already probes a random path per host (`wildcard_200`).

**Decision (D7).** The soft-404 verdict is `yes` when any strong signal holds:
- J̃ ≥ 0.9 against the host's probe response;
- a redirect to a sink (a host root or a target shared by ≥ 50 distinct sources);
- an error pattern in the title or headings with `main_chars` < 500;
- D1 `materialization = empty_*` on a host with `wildcard_200`.

Weaker combinations give `suspected`. Eviction rules (PROPOSED, aligned with F11):

| Condition | Action |
|---|---|
| 410 | evict at the next cut |
| 404 / other 4xx except 429 | evict after 2 confirmations ≥ 24 h apart |
| soft-404 `yes` | evict after 2 confirmations, or 1 plus host `wildcard_200` |
| 5xx, timeouts | keep; evict if persistent ≥ 30 days and ≥ 3 attempts |
| robots-disallowed (no refresh possible; 14_B3 D11, G1 B12) | keep until the last successful fetch is > 90 days old, then evict |
| challenge / interstitial match, consent wall (D1 `consent_wall`) | **never evict**; a fetch failure, sent to C4/C5 |

**Host circuit breaker:** if more than 5% of a host's served docs turn soft-404/4xx within 24 h, evictions for that host pause, K2 alarms, and C5 re-fetches a sample under the rendered profile.

**Invariant.** INV-8 (fail loud): a blocked fetch is never mistaken for content. INV-D3-b: an eviction is a verdict, reversible on the next good fetch.

### 7.6 Spam, link farms, mirrors and authority

**Mechanism.**
- TrustRank rests on "approximate isolation of the good set: good pages seldom point to bad ones". It propagates trust from a small expert-checked seed set (178 good seeds selected from an inverse-PageRank ordering over 31M sites) with dampening and splitting, on a site-level graph in 20 iterations (F5).
- Google's spam policies name the content-side patterns: cloaking, doorway abuse, expired-domain abuse, hidden text and link abuse, keyword stuffing, link spam, scaled content abuse, scraping, site-reputation abuse and thin affiliation (F13).
- Exa's research postings name "pages written to be found rather than read" and "AI-generated and machine-spun content" as unsolved (F1).

**Decision (D8).** D3 owns the **host-level link graph** (C1 OQ 6: E1 stores the edge column; D3 builds and scores it). Signals:
- **Authority:** host TrustRank from a seed list (PROPOSED: ≈ 10⁴ curated reputable hosts, bootstrapped from Common Crawl host harmonic-centrality ranks and checked by people), harmonic centrality as a prior, and per-URL distinct referring domains (C1's sketch).
- **Distrust:** inverse propagation from confirmed spam hosts. **Link-farm score:** reciprocal-edge density and in-link concentration among young hosts that share IP or ASN ranges (from C3/C4).
- **Content spam:** D1's `hidden_text_chars`; keyword-stuffing and repetition rules; cloaking as disagreement between the crawler and rendered or user-fetch observations (21_D1 FD-7); **scaled or doorway content** as clusters whose members share a template and differ by place or product tokens across many hosts; **thin affiliation and scraping** as clusters where the low-trust member is younger than a trusted origin, so it is never canonical and never a secondary.
- **Expired-domain abuse:** a host whose content-centroid (exemplar space) jumps after a 4xx/parked gap has its trust reset to the prior.
- **Mirrors:** host pairs whose served docs co-occur in clusters at overlap ≥ 0.8 of the smaller host (with ≥ 100 shared clusters) are declared mirrors. A primary is elected by the same signals. C1 and C2 crawl the mirror less ("duplicates are crawled less frequently", F8).

**Invariant.** INV-5: every spam or authority input is a versioned feature with lineage, so "why was this host demoted?" has an answer. INV-6: graph jobs are charged to the `selection` class.

### 7.7 Quality signals under HD-9

**Mechanism and evidence.**
- FineWeb's pipeline is URL blocklist → extraction → language ID → MassiveText repetition/quality rules → C4 rules → MinHash dedup (F6).
- The released FineWeb-Edu classifier is a regression head on a frozen 768-d BERT-class embedder (512 positions), trained on Llama-3 annotations of *educational value*. It is English-only, and it reached binary F1 82% at threshold 3 (F10).
- The released DCLM fastText classifier separates "high-quality" (OH-2.5, ELI5) from Common Crawl text and is used with a percentile threshold (F10).
- Both are off-the-shelf, but both encode a *pretraining* notion of quality.

**Decision (D9): a cascade where models are features.**

| Stage | Population | Signals | Cost |
|---|---|---|---|
| S0 rules + lists | all 70.6k docs/s | Gopher/C4-class ratios per language, D1 quality vector, URL/host blocklists | CPU |
| S1 released CPU classifiers | all | quality prior (fastText-class), language (D2) | CPU |
| S2 exemplar centroids | admitted docs after G2 embeds | cosine to versioned exemplar sets (good per page type; spam; safety topics) | ≈ 0 GPU |
| S3 released GPU classifier | uncertain band (≤ 10%) + T0 material changes | quality / safety | ≈ 6–8 GPUs |

- **Calibration is per language and per page type**, by quantile normalisation inside each slice. That keeps an English-trained classifier from starving other languages (the Content Understanding posting asks for "every page on the web, in every language", F1).
- Weights and thresholds are scalars, which Q-38 (B15) rules is tuning. Exemplar centroids are averages of labelled vectors, not fitted weights (OQ-D3-2 confirms the boundary).

**Why not an LLM judge per page:** at 1.79×10⁹ embedded docs/day × 1,333 tokens ≈ 2.4×10¹² prompt tokens/day, it costs about as much as the whole embedding fleet, for a signal we cannot calibrate without labels.

### 7.8 Safety: never-serve and filterable are different mechanisms

- **Filterable classes** (adult, violence, hate, self-harm, …) become `SafetyLabels` and a filter posting.
  - Under `moderation: true` (default false, E2 exact, F2) or a compliance profile, H2 excludes docs with a label ≥ τ, **and docs whose label is `unknown`**. This is conservative: the filter is opt-in, so a miss costs the opted-in user.
  - Labels come from URL/host lists (FineWeb's adult blocklist is the E4 precedent, F6), S2 centroids and S3.
  - 11_B1 tiers filtering at C1. C0 carries the labels and the refusal hook.
- **Never-serve classes** (hash-list matches, malware and phishing hosts, legal lists) do **not** become labels. D3 submits a `policy` suppression (CT-D3-06), and the removal service makes it a deny-set entry, read-time and fail-closed (14_B3 D11; RM1 ≤ 15 min). D3 never holds a second removal mechanism.

### 7.9 Value score, tier planner, hysteresis and exploration

**Value score** (PROPOSED; scalar weights): `V = w_u·log(1+Û) + w_p·prior + w_q·Q + w_a·A − penalties`.
- `Û` is exposure-corrected utility: impressions in final top-k per exposure. It is counted only from executions that searched the doc's tier, smoothed over 28 days, and blended with K1's counterfactual "would retrieve" counts from demand-seeded replays that search every tier (04_A4 F13–F14).
- `prior` combines host value prior, page type, DemandGap topic match (CT-018), referring-domain breadth and sitemap/news hints.
- `Q` is the §7.7 composite and `A` the host trust.
- Penalties cover spam score, a staleness penalty for unrefreshable docs, and a secondary role (capped at T2).

**Planner** (daily, on a cut; CT-D3-04):
1. Rank all served and candidate docs by `V`.
2. Set θ_T0, θ_T1 and θ_served at the quota quantiles (2% / 8% / 90% of `served_docs`).
3. Fix hysteresis `h` so that the expected moves stay within the N-14 budgets.

Streaming verdicts between plans use the current cut-offs:
- promote when `V ≥ θ + h`, demote when `V < θ − h`;
- admit a new doc when `V_prior ≥ θ_served + h`; evict the lowest-`V` T2 docs to hold the quota;
- **probation**: new docs take the tier their prior implies (news from trusted hosts can enter T0 directly, which is where B2 puts news), and are re-tiered after 7 days of exposure;
- **exploration floor**: 2% of each day's promotion budget goes to docs with low exposure, which breaks the rich-get-richer loop;
- **GPU-aware admission**: if the embedding queue exceeds its budget, θ_served rises temporarily, so admission never outruns the write GPU pool (INV-6).

**Exa's version:** two mutually exclusive indexes "that have a different value, and … a different serving stack with different kind of cost and quality attributes" (DISCLOSED, 01_A7 F20). What partitions them is UNKNOWN (OQ-003). We propose three tiers (B2).

**Invariant.** INV-17 is satisfied by construction: a verdict names exactly one tier, and the manifest applies the add and the delete together (14_B3 D6). INV-D3-c: per-release tier counts and bytes stay within quota ± 1% (REQ-B2-04).

### 7.10 Interplay with publication, removal and the KE

- **Publication.** Verdicts are columns at cut `V_n`. A tier move is part of the document's version set, so per-document agreement holds (INV-11), and the manifest records `selection{policy_version, plan_id}`.
- **Rollback** of a bad policy means pinning the previous `policy_version` (a new desired generation), recomputing verdicts from `selection_features` and publishing forward (14_B3 D6).
- **Removal.** The deny set is authoritative at read time; D3 is hygiene. Re-election excludes suppressed members. A lifted noindex makes a member eligible again only through a newer observation (14_B3 D11 §7).
- **KE.** FC-1 delivers every processed doc *before* selection (14_B3 D9), so the KE sees duplicates. F4 consumes CT-D3-02 to treat a cluster as **one witness** and its origin member as the source ("copies are not independent witnesses", DI-059).

---

## 8. Trade-offs and alternatives (by mechanism)

| Concern | Options compared | Chosen | Exa (labelled) |
|---|---|---|---|
| Near-dup candidates | Simhash tables (8 B/doc/table, Hamming; F4) · MinHash-LSH banding (F6; 14 × 8) · embedding similarity (SemDeDup removes 50% of LAION "with minimal performance loss", F14) · line or 3-line window dedup (C4/OSCAR, F6) | Simhash + MinHash verification; LSH as the switch option | change detection by Simhash DISCLOSED (01_A7 F18); cross-URL UNKNOWN |
| Why not semantic dedup | Embedding near-neighbours merge *different* sources on the same event. The training-set objective ("halve training time") is not the serving objective. Exa's own project text: dedup "without collapsing pages that a user would want to see separately" (F1) | candidate-only research at C2 | listed as an example project (E3) |
| Why not line-level dedup | it rewrites documents and destroys attribution and highlights | rejected | — |
| Clustering | transitive union-find (F7) · star around the canonical · correlation clustering (batch-only, costly) | star + weekly deterministic batch | UNKNOWN |
| Canonical | obey `rel=canonical` · ranked signals as hints (F8) · first-seen only · authority only | ranked hints + originality + incumbency | UNKNOWN |
| Serving duplicates | drop (F6, F7) · index all and collapse (F9) · canonical + trusted cross-domain secondaries, collapse after filters | the last | UNKNOWN (OQ-027) |
| Quality | rules (Gopher/C4) · fastText-class (DCLM) · transformer head (FineWeb-Edu) · exemplar kNN · LLM judge | cascade S0–S3, models as features | "learned signals and thresholds someone picked" (E3, F1); Exa trains its own models (outside HD-9) |
| Authority | PageRank · TrustRank (F5) · harmonic centrality (15_C1 F14) · referring domains | host TrustRank + harmonic prior + referring domains | "domain and URL scores" in a feature store DISCLOSED (01_A7 F20) |
| Tiering | static score quantiles · cost-aware knapsack per byte · cache-like LFU admission · learned tier predictor | quantiles + hysteresis; knapsack at C2 if byte budgets bind | value-partitioned, mutually exclusive DISCLOSED; criterion UNKNOWN |
| Safety | labels + opt-in filter · drop at ingest · suppression | labels for filterable classes; suppression for never-serve | `moderation` default false DOCUMENTED (F2) |

---

## 9. Decisions

Each decision states options, why not the others, its invariant and its failure mode. Compact form.

**D1 — Selection is a versioned verdict system.** *Decision:* one `SelectionVerdict` per document version (eligibility + cluster role + value + tier). It is derived, published through releases and never destructive. *Options:* (a) filter at ingest; (b) a static list rebuilt per index build; (c) **versioned verdicts (chosen)**. *Why not:* (a) is invisible to lineage and irreversible (D1 D5's argument applies twice over); (b) ties selection to build cadence and cannot explain a single doc. *Invariant:* INV-1, INV-2, INV-3, INV-5, INV-D3-b. *Failure:* a verdict-policy bug evicts a slice. *Mitigation:* the counterfactual replay gate (D14), and rollback by re-pointing `policy_version`.

**D2 — A fingerprint per purpose; three change classes.** *Decision:* projection hash (exact), 64-bit Simhash (candidates, change), 32×32 MinHash (verification, containment), all on D1's main-text projection; identical / cosmetic / material. *Options:* (a) one hash of raw HTML; (b) one Simhash for everything; (c) **per purpose (chosen)**. *Why not:* (a) misses every near-dup; (b) cannot estimate containment and has P ≈ R ≈ 0.75 at k = 3 (F4). *Invariant:* INV-2. *Failure:* the projection changes under an extractor release, so every fingerprint moves. *Mitigation:* fingerprints are keyed on `dedup_input_version` (D1 D3); a projection change is a planned re-fingerprint that rides the refresh sweep, never a silent drift.

**D3 — Near-dup index: 20 permuted tables on NVMe, batched, with sketch verification.** *Options:* (a) B2's 4 tables; (b) **20 tables (chosen)**; (c) 35 tables; (d) LSH bands. *Why not:* (a) scans ≈ 6×10⁶ per query (N-6); (c) costs +12 TB for little gain; (d) has similar bytes but hot buckets on templated hosts, so it is kept as the switch. *Invariant:* NFR-5 (rebuildable). *Failure:* index loss. *Mitigation:* fail open with `provisional` clusters capped by the admission budget; rebuild from features (FD-10).

**D4 — Canonical-anchored star clusters; online assignment, weekly deterministic re-cluster; growth caps.** *Options:* (a) transitive union-find; (b) **star (chosen)**; (c) correlation clustering. *Why not:* (a) chains and is order-dependent (F7); (c) is batch-only and costly at 10¹¹. *Invariant:* INV-D3-a. *Failure:* an extractor regression makes one CMS hash alike. *Mitigation:* growth caps freeze merges; the cluster-size alarm fires; pin the prior D1 generation and recompute.

**D5 — Election among eligible members by ranked signals, with an incumbency margin.** *Options:* (a) obey declarations; (b) first-seen; (c) **ranked signals (chosen)**. *Why not:* (a) a scraper can declare itself canonical, and declarations are hints (F8); (b) loses to fast scrapers and to re-publication. *Invariant:* INV-4 (never elect a suppressed member), INV-D3-a. *Failure:* canonical flapping changes Search ids and re-fires Monitors. *Mitigation:* the incumbency margin, and `canonical_changed` events for seen-set aliasing (OQ-D3-7).

**D6 — Collapse, never drop; trusted cross-domain secondaries; filter before collapse.** *Options:* (a) drop; (b) index all; (c) **canonical + secondaries (chosen)**. *Why not:* (a) breaks hard domain and date filters (INV-20) and attribution; (b) spends a large share of the quota on copies (N-17). *Invariant:* INV-D3-d, INV-20. *Failure:* the top-10 fills with copies whose `cluster_id`s differ (verification missed them). *Mitigation:* the per-query duplicate-ratio metric and a K1 slice that feeds threshold tuning.

**D7 — Soft-404 and dead-page policy with hysteresis, challenge exclusion and a host circuit breaker** (§7.5 table). *Options:* (a) evict on first error; (b) never evict (age only); (c) **confirmations + breaker (chosen)**. *Why not:* (a) one CDN incident evicts a host; (b) serves dead pages for months. *Invariant:* INV-8, INV-D3-b. *Failure:* a bot-challenge wave. *Mitigation:* challenge fingerprints are fetch failures; the breaker pauses evictions (FD-5).

**D8 — D3 owns the host graph; TrustRank + distrust + mirror detection; content-spam rules.** *Options:* (a) page-level PageRank; (b) in-link counts only; (c) **host-level trust (chosen)**. *Why not:* (a) costs 56 core-hours per run for little extra signal and is gameable by farms; (b) is trivially gamed. *Invariant:* INV-5, INV-6. *Failure:* a link farm reaches a seed through a hijacked forum. *Mitigation:* trust splitting and dampening (F5); per-host caps on trust gain per day; distrust propagation.

**D9 — Quality cascade S0–S3 under HD-9; models are features, calibrated per language and page type.** *Options:* (a) a gate on one classifier; (b) an LLM judge; (c) **cascade (chosen)**. *Why not:* (a) imports a pretraining notion of "quality" and English bias (F10); (b) costs about as much as the embedding fleet. *Invariant:* HD-9, INV-6. *Failure:* a classifier update shifts its score distribution. *Mitigation:* quantile cut-offs absorb global shifts; slice gates catch local ones.

**D10 — Safety: labels for filterable classes; suppression for never-serve; `unknown` is excluded under moderation.** *Options:* (a) drop unsafe at ingest; (b) **labels + suppression (chosen)**; (c) labels for everything. *Why not:* (a) breaks the `moderation: false` default (E2 exact); (c) would put illegal content behind a flag. *Invariant:* INV-4. *Failure:* a label backlog under `moderation: true`. *Mitigation:* `unknown` is excluded and the gap is disclosed by count in the extended profile (INV-8).

**D11 — Value score + daily quantile planner + hysteresis + probation + exploration + GPU-aware admission.** *Options:* (a) fixed `admit_rate`; (b) LFU-like admission on utility only; (c) **planner (chosen)**. *Why not:* (a) cannot hold the quota; (b) never admits the long tail and cannot cold-start. *Invariant:* INV-17, INV-D3-c, INV-6. *Failure:* a planner bug moves 10% of T0. *Mitigation:* move budgets per release, a plan diff gate and plan rollback (FD-6).

**D12 — Eviction and aging.** *Decision:* evict by value to hold the quota and by the §7.5 rules. Evicted docs stay tracked (C1) and in history. Re-admission tests draw on the discovery budget. *Options:* (a) TTL eviction; (b) **value + condition rules (chosen)**. *Why not:* (a) evicts evergreen docs and keeps junk. *Invariant:* INV-1. *Failure:* an eviction storm after a utility-pipeline outage (zero utility everywhere). *Mitigation:* when the utility feed is stale, `Û` is held at its last value, never zeroed (FD-7).

**D13 — Feedback contracts.** *Decision:* `y_d`, soft-404 rate, mirrors and alias-rule evidence go to C1; tier, value and duplicate role go to C2; cluster membership and origin go to F4. *Options:* (a) acquisition infers these itself; (b) **D3 publishes them (chosen)**. *Why not:* (a) duplicates the logic and lets crawl and serve disagree about what a duplicate is. *Invariant:* INV-16 (feeds are at-least-once, idempotent on `(key, verdict_gen)`). *Failure:* a feedback loop starves a domain (low yield → less crawl → less yield). *Mitigation:* C1's defer-not-drop and the exploration floor (15_C1 D6).

**D14 — Every selection change ships through a counterfactual replay gate.** *Decision:* replay the new policy on a frozen cut and on demand-seeded eval tasks. Report the per-slice change in what is served (by language, page type, tier, host trust band) and the eval delta. "A signal only counts if a decision changes and search gets better" (F1). Every verdict writes a decision-log row for lineage. *Options:* (a) ship thresholds by judgement ("thresholds someone picked", F1); (b) **replay gate (chosen)**. *Invariant:* INV-5, REQ-A4-08. *Failure:* the eval set ages and a change "passes" on stale tasks. *Mitigation:* K1 refreshes tasks from demand clusters (04_A4 F13).

---

## 10. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | An extractor release strips main content on one CMS; its pages hash alike | cluster growth cap trips; cluster-size distribution alarm; per-host unique-content yield drop | freeze merges for the host; pin the previous D1 generation; recompute verdicts from features; republish | INV-1, INV-2, INV-D3-a |
| FD-2 | Two members' signals oscillate | `canonical_changed` rate per cluster | incumbency margin; damp election to the weekly batch for that cluster | INV-12 (forward-only), B1 `id` stability |
| FD-3 | 10⁶ scraped copies of top articles appear on new domains | clusters with many young low-trust members; originality loses | never canonical, never secondary; host spam score raised; C1 budgets fall via `y_d` | INV-5 |
| FD-4 | A link farm inflates a host's authority | reciprocal-density and young-host in-link concentration alarms | distrust propagation; cap trust gain per day | INV-5 |
| FD-5 | A CDN or bot-challenge wave: 10⁷ URLs return a 200 challenge page | challenge fingerprint matches; host breaker (> 5% in 24 h) | classify as fetch failure; keep indexed observations; re-fetch rendered samples | INV-8, INV-D3-b |
| FD-6 | The tier planner writes θ_T0 too low | plan diff gate (> 1% of T0 would move); move budget saturation | reject the plan; keep the previous `plan_id`; fix and replay | INV-17, INV-D3-c |
| FD-7 | The utility feed stalls for 6 h | feed watermark lag (K2) | hold `Û` at its last value; no utility-driven evictions while stale | INV-8 |
| FD-8 | A classifier update shifts scores | admission composition by language and page type | shadow-run, slice gate, quantile recalibration before activation | INV-2 |
| FD-9 | The canonical of a syndicated cluster gets an owner-request suppression | deny set hides it at once; re-election at the next cut | a secondary surfaces immediately (already indexed); the cluster re-elects among unsuppressed members | INV-4, INV-D3-a |
| FD-10 | The near-dup index loses a replica set | KV health | fail open with `provisional` clusters within the admission budget; rebuild from `selection_features`; reconcile | NFR-5 |

---

## 11. Evolution (v0 → design point)

| Stage | Selection | Scale |
|---|---|---|
| **v0** (X4 S0; 5×10⁶ docs) | exact + Simhash in RAM (20 tables ≈ 0.8 GB), S0 rules only, bootstrap host ranks as authority, static quantile tiers from priors, daily batch | one host |
| **C0 design point** | streaming per-doc path; NVMe dup index; star clusters; secondaries + collapse; soft-404 policy and breaker; host graph + TrustRank; utility aggregates; planner with hysteresis; replay gate | §3 |
| **C1** | S3 GPU band; mirror detection; learned-alias evidence to C1; `moderation` filtering live; `alternates[]` in `extended` | + ≈ 6–8 GPUs |
| **C2** | LSH banding for templated host classes; knapsack tiering if byte budgets bind; semantic-dup research (candidate generation only) | — |
| **10× (deliberately unchanged)** | near-dup becomes sorted batch joins over table shards instead of online probes for refreshes; cluster-not-drop, filter-before-collapse and quantile planning stay | linear in fetch rate, not served size |

---

## 12. Invariants upheld

| Invariant | How D3 upholds it |
|---|---|
| INV-1 immutable observations | verdicts annotate; nothing is deleted or rewritten (D1) |
| INV-2 versioned derivation | features, fingerprints, verdicts and plans keyed on inputs + definition (D1, D2) |
| INV-3 explicit publication | verdicts take effect only through a release cut (§7.10) |
| INV-4 removal dominates | never elect a suppressed member; never-serve → suppression; deny set at read time (D5, D10) |
| INV-5 attribution | decision log; members keep their URLs; F4 gets clusters (D14, D13) |
| INV-6 budget ownership | GPU and graph jobs charged to `selection`; GPU-aware admission (D11) |
| INV-7 clocks | originality names `t_pub` vs `t_fetch`; utility windows on the request clock |
| INV-8 fail loud | challenges are fetch failures; `unknown` labels are explicit (D7, D10) |
| INV-11, INV-17 | one tier per doc per release; moves inside one manifest |
| INV-13, INV-16 | verdicts applied in `verdict_gen` order; feeds idempotent on `(key, verdict_gen)` |
| INV-20 | hard filters evaluated before collapse (D6) |
| **INV-D3-a** (new) | **last servable copy:** a cluster with ≥ 1 eligible member has exactly one served canonical |
| **INV-D3-b** (new) | **reversible selection:** every verdict is recomputable from committed inputs; none destroys data |
| **INV-D3-c** (new) | **quota adherence:** per-release tier counts and bytes within plan ± 1% |
| **INV-D3-d** (new) | **filter before collapse:** collapse never hides a servable member that alone satisfies a hard filter, and never returns one that violates it |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; 01_A7 F20, F22; 04_A4 F2): "We only want to serve maybe like 100 billion, but we're crawling way more. So we want to have some kind of gates"; two mutually exclusive value-tiered indexes with different serving stacks; a feature store holding domain and URL scores.
> - **DISCLOSED** (01_A7 F18): per-page Simhash from the previous crawl to decide whether to re-embed.
> - **DOCUMENTED** (`moderation`, default false; F2).
> - **UNKNOWN:** cross-URL dedup, canonical policy, whether Search collapses syndicated copies, and the tier criterion.

---

## Findings (evidence)

### F1 — Exa's research postings frame corpus selection as decisions with measurable impact, including semantic dedup that must not collapse distinct pages

**Claim:** The Index Intelligence posting says Exa crawls the web continuously and "cannot keep all of it, refresh all of it, or spend a GPU on all of it", so something must decide which pages to index, which links to follow, which pages duplicate pages already held, what has gone stale and what should never have been picked up. It says these decisions run today on a mix of learned signals and hand-picked thresholds, that "a signal only counts if a decision changes and search gets better", and lists a project to deduplicate the web without collapsing pages a user would want to see separately. The Content Understanding posting adds pages "written to be found rather than read", coverage of every page in every language, and tracing a bad search result back to the page-level prediction that caused it.
**Status:** VERIFIED (re-fetch; confirms A5)
**Evidence class:** E3
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa?includeCompensation=false`, postings `67310301-d019-4290-9c79-e8d6e70d5d50` (SF, publishedAt 2026-10-01), `1c2d19a3-60ab-454b-a196-ee63757c618c` (Zurich, 2026-10-29), `508f3b2e-980b-41e9-ae02-26c72ce6b775` (Content Understanding, SF, 2026-10-01).
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** verdicts with reasons and lineage (D1, D14); dedup that collapses rather than drops (D6); per-language calibration (D9).
**Outline delta:** CONFIRMS HD-12; EXTENDS A5 (decision system → versioned verdicts).

### F2 — Exa's Search contract has an opt-in `moderation` flag, default false, also allowed on `lite`

**Claim:** `moderation` is a boolean, "Enable content moderation to filter unsafe content from search results", default `false`, and it is in `lite`'s closed parameter allow-list.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/search.md` (HTTP 200, 104,090 bytes). Consistent with 03_A3 and 11_B1 §4.1 (filtering C1, refusal hook C0).
**Retrieved:** 2026-11-29T23:29:31Z
**Implication for the spec:** safety is labels plus a read-time filter, not ingest deletion (D10). Labels must be available to `lite`'s cache-only path, so they live in the filter view.
**Outline delta:** CONFIRMS 11_B1.

### F3 — Broder: resemblance and containment over shingles, estimated from fixed-size min-wise samples

**Claim:** Broder defines resemblance r(A,B) and containment c(A,B) over the set of w-shingles. Resemblance "can be evaluated using a fixed size sample for each document", and the minimum s elements under a random permutation give an unbiased estimate. Containment needs a sketch proportional to the document unless precision is traded off. 1 − r is a metric. It was tested by clustering "over 30,000,000 documents". Shingle size trades permutation sensitivity against sensitivity to small edits ("the change in one token affects w shingles").
**Status:** VERIFIED (full text, decoded locally from LZW streams)
**Evidence class:** E4 paper (Compression and Complexity of Sequences, 1997)
**Evidence:** `https://www.cs.princeton.edu/courses/archive/spring13/cos598C/broder97resemblance.pdf` (HTTP 200).
**Retrieved:** 2026-11-29T23:29:55Z
**Implication for the spec:** verification uses resemblance and containment (§7.1). The containment test catches reprints inside larger pages.
**Outline delta:** *(omitted from the public edition)*

### F4 — Manku et al.: 64-bit Simhash at 8B pages, k = 3, answered by permuted sorted tables whose prefixes approach log₂ N

**Claim:** "With simhash, for 8B web pages, 64-bit fingerprints suffice". For an online query the system must "ascertain within a few milliseconds whether any of the existing 8B 64-bit fingerprints differs from F in at most k = 3 bit-positions". The method builds t tables, each with a permutation πᵢ and a prefix length pᵢ. Each table is sorted and "compressed … and stored in main-memory". The intuition: with 2^d fingerprints, a probe on d′ ≈ d leading bits returns few matches. Broder-style shingle fingerprints "require 24 bytes per fingerprint". The P ≈ R ≈ 0.75 operating point at k = 3 was verified in this program (CL-061).
**Status:** VERIFIED (re-fetch; partial text extraction, with the operating point from a note omitted from the public edition)
**Evidence class:** E4 paper (WWW 2007)
**Evidence:** `https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/33026.pdf` (HTTP 200).
**Retrieved:** 2026-11-29T23:29:55Z
**Implication for the spec:** at 10¹¹ fingerprints, B2's 4 tables are under-sized for k = 3; 20 tables (D3; CF-D3-1).
**Outline delta:** CORRECTS 13_B2 `simhash_copies` = 4.

### F5 — TrustRank: approximate isolation, seed selection by inverse PageRank, dampening and splitting, on a site graph

**Claim:** The paper relies on "approximate isolation of the good set: good pages seldom point to bad ones". Seeds are chosen by inverse PageRank (α = 0.85, 20 iterations, "enough to achieve convergence on the relative ordering of the sites"). Of 1,250 evaluated sites, 178 good seeds were selected. The evaluation is "based on 31 million sites crawled by the AltaVista search engine". Trust attenuates by dampening and splitting. The paper notes that good pages can be "tricked" (unmoderated boards, honey pots).
**Status:** VERIFIED
**Evidence class:** E4 paper (VLDB 2004)
**Evidence:** `https://www.vldb.org/conf/2004/RS15P3.PDF` (HTTP 200).
**Retrieved:** 2026-11-29T23:29:55Z
**Implication for the spec:** host-level trust with a curated seed list and per-day caps on trust gain (D8). Propagation is graph computation, not training (HD-9).
**Outline delta:** none (no prior link-spam mechanism).

### F6 — FineWeb: the open pipeline's dedup and filter choices, and the finding that global dedup up-samples low-quality data

**Claim:**
- Base filtering is "URL filtering using a blocklist … to remove adult content", fastText language ID, and MassiveText quality and repetition filters.
- MinHash uses word 5-grams and "112 hash functions in total, split into 14 buckets of 8 hashes each — targeting documents that are at least 75% similar", with transitive clustering, and "One (randomly chosen) document is kept per duplicate cluster".
- Global dedup across 96 snapshots "removed as much as 90%" of old snapshots, and "the data from it that was kept … was actually of worse quality than the 90% of data that was removed".
- Per-snapshot dedup produced "20 trillion tokens" from ≈ 36 trillion base-filtered tokens.
**Status:** VERIFIED
**Evidence class:** E4 paper (arXiv 2406.17557, published 2024-06-25; v2 2024-10-31)
**Evidence:** `https://arxiv.org/html/2406.17557v2` (HTTP 200); `http://export.arxiv.org/api/query?id_list=2406.17557`.
**Retrieved:** 2026-11-29T23:29:55Z
**Implication for the spec:** the LSH S-curve (N-9) and the duplicate-share anchor (N-17, tokens). Aggressive global dedup keeps the wrong member, which is why election is explicit (D5) and nothing is dropped (D6).
**Outline delta:** *(omitted from the public edition)*

### F7 — datatrove (OSS): union-find keeps an order-dependent root, applies no source preference, and post-dedup filters can lose every copy

**Claim:** `MinhashConfig` defaults to `n_grams = 5`, `num_buckets = 14`, `hashes_per_bucket = 8`. `MinhashDedupCluster` builds "union-find (union by size)" with `world_size == 1`. The kept root means "the result depends on the order in which pairs are processed. No quality ranking or source preference is applied". "Quality filters applied after `MinhashDedupFilter` can remove the kept document even when the discarded copies would have passed, so the cluster loses every copy."
**Status:** VERIFIED (source read)
**Evidence class:** E4 OSS code
**Evidence:** `https://raw.githubusercontent.com/huggingface/datatrove/main/src/datatrove/pipeline/dedup/minhash.py` (HTTP 200, 33,295 bytes; main branch at retrieval).
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** star clusters (D4), election among eligible members only (D5), and INV-D3-a.
**Outline delta:** new.

### F8 — Google: canonicalisation clusters pages by primary content, ranks declared signals as hints, prefers HTTPS, and crawls duplicates less

**Claim:** Google clusters pages that seem the same or whose primary content is very similar, then picks the one that is "objectively the most complete and useful" as canonical. The canonical page is crawled most regularly and duplicates less often. A canonical preference "is a hint, not a rule". Redirects and `rel="canonical"` annotations are strong signals; sitemap inclusion is a weak one. HTTPS is preferred except under listed conflicts.
**Status:** VERIFIED
**Evidence class:** E4 (comparable-product documentation)
**Evidence:** `https://developers.google.com/search/docs/crawling-indexing/canonicalization` (last updated 2026-08-20); `https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls` (last updated 2026-07-10; also read by 15_C1 F8).
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** the election signal ranking (D5); C2 crawls non-canonicals less (D13).
**Outline delta:** CONFIRMS DI-038 and 15_C1 F8.

### F9 — Elasticsearch collapse: the top sorted document per collapse key, with optional inner hits

**Claim:** "The collapsing is done by selecting only the top sorted document per collapse key". The field must be single-valued with doc values. `inner_hits` expands groups. "The total number of hits in the response indicates the number of matching documents without collapsing".
**Status:** VERIFIED
**Evidence class:** E4 (OSS engine documentation)
**Evidence:** `https://www.elastic.co/guide/en/elasticsearch/reference/current/collapse-search-results.html` (HTTP 200).
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** collapse is applied to matched (already-filtered) documents, which is the filter-before-collapse order (INV-D3-d), and `alternates[]` is the inner-hits analogue (OQ-D3-6).
**Outline delta:** *(omitted from the public edition)*

### F10 — Released quality classifiers encode a pretraining notion of quality, and their cost is known

**Claim:**
- The FineWeb-Edu classifier "judg[es] the educational value of web pages". It is a regression head on frozen Snowflake-arctic-embed-m (BERT, 768 hidden, 12 layers, 512 positions). It was trained on 450k Llama-3-70B annotations, and reached "an F1 score of 82% when converted to a binary classifier using a score threshold of 3". The FineWeb paper reports "Applying the classifier to the 15 trillion tokens of FineWeb required 6,000 H100 GPU hours".
- The DCLM fastText model "classifies between `__label__hq` and `__label__cc`" (OH-2.5 and ELI5 vs Common Crawl), used "via a percentile-based threshold".
**Status:** VERIFIED
**Evidence class:** E4 (model cards, config, paper)
**Evidence:** `https://huggingface.co/HuggingFaceFW/fineweb-edu-classifier/raw/main/README.md`, `…/config.json`; `https://huggingface.co/mlfoundations/fasttext-oh-eli5/raw/main/README.md`; F6's paper.
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** models as features with per-slice quantile calibration (D9); the GPU cost basis (N-12).
**Outline delta:** new (HD-9: released heads are off-the-shelf; OQ-D3-2).

### F11 — Google: soft 404s, 4xx removal and persistent-5xx dropping

**Claim:** Content that looks like an error, an empty page or an error message is reported as a "soft 404". Indexed URLs that return a 4xx status (429 excepted) are removed from the index. For 5xx, indexed URLs "are preserved in the index, but eventually dropped", and URLs that persistently return a server error are removed.
**Status:** VERIFIED
**Evidence class:** E4 (comparable-product documentation)
**Evidence:** `https://developers.google.com/search/docs/crawling-indexing/http-network-errors` (last updated 2026-02-04).
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** the §7.5 eviction table (D7).
**Outline delta:** new.

### F12 — Redirect studies: sink URIs and a high soft-404 share among custom 404s

**Claim:** In 11 million redirecting URIs, the study finds "'sink' URIs, where multiple redirects converged", and "62,000 custom 404 URIs, almost half being soft 404s".
**Status:** VERIFIED (abstract only)
**Evidence class:** E4 paper (arXiv 2507.22019, 2025-07-29)
**Evidence:** `http://export.arxiv.org/api/query?search_query=all:%22soft%20404%22&max_results=10`.
**Retrieved:** 2026-11-29T23:32:54Z
**Implication for the spec:** redirect-to-sink is a soft-404 signal (D7). The share is for that study's population, not ours.
**Outline delta:** new.

### F13 — Google's spam policies: the content-side taxonomy

**Claim:** The policies (last updated 2026-11-23) define cloaking, doorway abuse, expired domain abuse, hidden text and link abuse ("Using CSS to position text off-screen … font size or opacity to 0"), keyword stuffing, link spam, scaled content abuse ("many pages are generated for the primary purpose of manipulating search rankings … no matter how it's created"), scraping (including "automated transformations like synonymizing, translating"), site-reputation abuse and thin affiliation.
**Status:** VERIFIED
**Evidence class:** E4 (comparable-product documentation)
**Evidence:** `https://developers.google.com/search/docs/essentials/spam-policies`.
**Retrieved:** 2026-11-29T23:31:34Z
**Implication for the spec:** the content-spam signal list (D8). Several patterns (scraping, thin affiliation, doorways) are detectable *through clusters*, which is why dedup feeds spam.
**Outline delta:** new.

### F14 — SemDeDup: embedding-based dedup removes half of a training set with little loss, for a training objective

**Claim:** SemDeDup "leverages embeddings from pre-trained models to identify and remove semantic duplicates: data pairs which are semantically similar, but not exactly identical", and "can remove 50% of the data with minimal performance loss, effectively halving training time".
**Status:** VERIFIED (abstract)
**Evidence class:** E4 paper (arXiv 2303.09540, 2023-03-16)
**Evidence:** `http://export.arxiv.org/api/query?id_list=2303.09540`.
**Retrieved:** 2026-11-29T23:33:08Z
**Implication for the spec:** semantic duplicates are redundant for training but distinct sources for retrieval, so they are not serving dedup (§8).
**Outline delta:** new.

### F15 — Sources that could not be read (recorded so they are not cited)

**Claim:** —
**Status:** INACCESSIBLE
**Evidence:**
- Henzinger, "Finding near-duplicate web pages: a large-scale evaluation of algorithms" (SIGIR 2006): `http://ltaa.epfl.ch/monika/mpapers/nearduplicates2006.pdf` and its https variant returned HTTP 000 with 0 bytes (2026-11-29T23:30:29Z, 23:30:38Z). `…/pubs/archive/32726.pdf` returned a *different* paper (Featherstitch), so it is not cited.
- Bar-Yossef et al. WWW 2004 (soft-404 / web decay): `https://www2004.org/proceedings/docs/1p328.pdf` returned HTTP 404 (23:29:55Z; http retry 23:30:38Z).
- Leskovec, Rajaraman, Ullman, MMDS ch. 3: three URLs returned HTTP 000 (23:29:55Z–23:30:38Z). The banding formula in N-9 is our arithmetic.
- Ntoulas et al. WWW 2006 (content-based spam): HTTP 403 (23:30:38Z).
**Retrieved:** as listed
**Implication for the spec:** no Simhash-vs-shingle head-to-head figure and no soft-404 detection accuracy figure is used. K1 measures ours.
**Outline delta:** —

---

## Open questions

- **OQ-D3-1 (q-candidate) Per-document utility aggregates.** May the gateway/serving plane emit `DocUtilityAggregate` (per `doc_key` impression and exposure buckets; non-ZDR, public corpus, k ≥ 3 tenants, no query text)? *Assumption:* yes, off by default until K3 reviews it. Without it, `V` relies on priors and K1 replays, and tiering quality drops (RK-D3-3).
- **OQ-D3-2 (q-candidate) HD-9 boundary for selection models.** Are released classifier heads trained by third parties (FineWeb-Edu, DCLM fastText) "off-the-shelf"? Are exemplar centroids over frozen embeddings "configuration"? *Assumption:* yes to both, consistent with Q-38 B15 and OQ-D1-1. We fit nothing beyond scalars.
- **OQ-D3-3 (q-candidate) Duplicate fidelity.** Collapse syndicated near-duplicates to one result by default (with filter-before-collapse and indexed secondaries), or return them separately as Exa might? *Assumption:* collapse. A one-query probe with a syndicated wire story (≈ $0.01; this row has no key grant) would settle OQ-027.
- **OQ-D3-4 Cosmetic changes (CF-D3-2).** Should lexical, doc→obs and highlight inputs advance on *cosmetic* changes (≈ +26,800 lexical upserts/s) while vectors wait for *material* ones? *Recommendation:* yes, so Search text is never one material change stale. G1/G5 decide; B2 resizes.
- **OQ-D3-5 Secondary share.** 5% of served docs is hypothetical (N-16). K2 measures the cross-domain cluster share at v0/S1 and re-plans.
- **OQ-D3-6 `alternates[]`** in the `extended` profile (collapsed members' URLs). An X2/B1 scope item; C1 tier.
- **OQ-D3-7 Monitor seen-sets across canonical changes.** I3 should alias seen-set entries on `canonical_changed`; otherwise a re-election re-notifies. An I3 item.
- **OQ-D3-8 Absent upstream notes.** D2 (language, `t_pub`, category, `rel=canonical` parsing), C2 (consumption of tier and duplicate role), C4/C5 (challenge fingerprints, rendered re-fetch) and G5 (verdict consumption at P1) are assumed. X2 reconciles.
- **OQ-D3-9 Thresholds** (k = 3, J̃ 0.80, containment 0.90, growth cap 10⁴/day, breaker 5%, aging 90 days, 5xx 30 days, hysteresis, exploration 2%, probation 7 days) are PROPOSED. Tune them on v0/S1 data via D14's replay gate.

---

## Spec requirements emitted

1. **REQ-D3-01 (MUST)** Every non-identical processed document version receives exactly one `SelectionVerdict` (CT-D3-01) with eligibility reasons, cluster role, value score, tier target, `plan_id` and `policy_version`. *Acceptance:* a coverage audit per cut: verdict rows = document versions at `V_n`.
2. **REQ-D3-02 (MUST)** No selection decision deletes or mutates an observation, payload or derived content; every verdict is recomputable from committed inputs (INV-D3-b). *Acceptance:* a replay test recomputes a cut's verdicts byte-identically.
3. **REQ-D3-03 (MUST)** Byte-identical refreshes reuse the previous verdict and run no D3 work. *Acceptance:* D3 work rate ≤ non-identical fetch rate + 1%.
4. **REQ-D3-04 (MUST)** Cross-URL exact dedup uses D1's main-text projection hash; near-dup candidates use a 64-bit Simhash on the same projection; verification uses a MinHash sketch with resemblance and containment. *Acceptance:* fixtures for mirror, reprint-with-comments and ad-variant pairs.
5. **REQ-D3-05 (MUST)** Change detection emits three classes (identical, cosmetic, material), and embedding and claim cascades key on *material* only. *Acceptance:* embedded docs ÷ refreshes ≤ `change_fraction` + 0.05 (REQ-B2-08).
6. **REQ-D3-06 (MUST)** The near-dup index supports k = 3 at 10¹¹ fingerprints with ≤ 1,000 fingerprint checks per query (20 permuted tables or equivalent). *Acceptance:* a load test at ≥ 5.7×10⁴ queries/s at the design point.
7. **REQ-D3-07 (MUST)** Clusters are anchored on their canonical: a member joins only after verifying against the canonical, and transitive merges are not performed. *Acceptance:* a chaining fixture (A~B, B~C, A≁C) yields two clusters.
8. **REQ-D3-08 (MUST)** Cluster growth is capped per host per day, and exceeding the cap freezes merges and alarms. *Acceptance:* the FD-1 drill.
9. **REQ-D3-09 (MUST)** The canonical is elected only among eligible, unsuppressed members, deterministically, with an incumbency margin (INV-D3-a, INV-4). *Acceptance:* a property test that never elects a suppressed member; flapping fixtures bounded by the margin.
10. **REQ-D3-10 (MUST)** Same-host variants are never indexed separately; cross-domain members above the trust threshold are indexed as secondaries with the canonical's vector. *Acceptance:* the manifest checker counts secondaries ≤ the plan's `secondary_share` + 1%.
11. **REQ-D3-11 (MUST)** Serve-time collapse by `cluster_id` runs after all hard filters (INV-D3-d, INV-20). *Acceptance:* an `includeDomains` query on a syndicator returns the syndicator's URL.
12. **REQ-D3-12 (MUST)** Soft-404 verdicts combine at least the probe-similarity, sink-redirect and error-pattern signals, and eviction follows the §7.5 table with confirmations. *Acceptance:* a labelled soft-404 fixture set; a single 404 never evicts.
13. **REQ-D3-13 (MUST)** Challenge and interstitial responses are classified as fetch failures and never create a new indexed version or an eviction. *Acceptance:* the FD-5 drill.
14. **REQ-D3-14 (MUST)** A host circuit breaker pauses evictions when > 5% (PROPOSED) of a host's served docs turn soft-404/4xx within 24 h. *Acceptance:* a synthetic host wave.
15. **REQ-D3-15 (MUST)** D3 builds the host-level link graph and publishes `HostQuality` (trust, distrust, spam, mirror, yield) daily. *Acceptance:* a run completes within its slot and K2 exports the score distribution per run.
16. **REQ-D3-16 (SHOULD)** Mirror hosts are detected from cluster co-membership, and C1/C2 receive the primary/mirror relation. *Acceptance:* a mirror fixture pair is detected within one daily run.
17. **REQ-D3-17 (MUST)** Quality models are off-the-shelf (HD-9), are used as features, and are calibrated per language and page type; only scalars are fitted. *Acceptance:* the registry (CT-D3-07) lists model ids and fitted scalars only; admission composition by language stays within gates.
18. **REQ-D3-18 (MUST)** Filterable safety classes are labels in the filter view; `moderation: true` excludes labelled and `unknown` docs; `moderation` defaults to false. *Acceptance:* contract tests on `lite` and `auto`.
19. **REQ-D3-19 (MUST)** Never-serve classes are submitted as `policy` suppressions (CT-D3-06) and never handled by a D3-local filter. *Acceptance:* the deny set contains every never-serve verdict within RM1.
20. **REQ-D3-20 (MUST)** A daily `TierPlan` sets quantile cut-offs; streaming verdicts apply hysteresis, move budgets and probation; per-release tier counts and bytes stay within ± 1% (INV-D3-c, INV-17, REQ-B2-04). *Acceptance:* the manifest checker on every release; the plan diff gate.
21. **REQ-D3-21 (SHOULD)** Utility is exposure-corrected and blended with K1 counterfactual replays, and an exploration floor (PROPOSED 2%) is reserved in promotion budgets. *Acceptance:* a T2-exposure slice shows non-zero promotions per day.
22. **REQ-D3-22 (MUST)** Admission is GPU-budget-aware: θ_served rises when the embedding queue exceeds its budget. *Acceptance:* an embed-backlog drill shows no unbounded queue.
23. **REQ-D3-23 (MUST)** D3 publishes cluster membership and origin to F4, `y_d`, soft-404 rate and alias-rule evidence to C1, and tier, value and duplicate role to C2, idempotent on `(key, verdict_gen)`. *Acceptance:* feed contract tests; duplicate delivery is a no-op.
24. **REQ-D3-24 (MUST)** The per-doc path is measured at v0 and stays ≤ 2 ms CPU/doc and ≤ 10 s p50 from the D1 commit. *Acceptance:* a K2 histogram; a `bud_l1_select` check.
25. **REQ-D3-25 (MUST)** Every selection-policy change passes a counterfactual replay gate on a frozen cut and demand-seeded eval tasks, reported per slice (D14). *Acceptance:* the registry refuses activation without a passing report id.
26. **REQ-D3-26 (MUST)** The release manifest records `selection{policy_version, plan_id}`. *Acceptance:* the manifest schema lint; a pinned read reproduces the selection.

---

## Register deltas

### Sources
- S-D3-01 · Exa Search API reference (Markdown) · docs · exa · E2 · rolling · 2026-11-29T23:29:31Z · https://exa.ai/docs/reference/search.md · read
- S-D3-02 · Manku, Jain, Das Sarma, "Detecting near-duplicates for web crawling" · paper · near-dup · E4 · 2007 · 2026-11-29T23:29:55Z · https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/33026.pdf · read (partial text; refreshes S-153)
- S-D3-03 · Broder, "On the resemblance and containment of documents" · paper · near-dup · E4 · 1997 · 2026-11-29T23:29:55Z · https://www.cs.princeton.edu/courses/archive/spring13/cos598C/broder97resemblance.pdf · read
- S-D3-04 · Gyöngyi, Garcia-Molina, Pedersen, "Combating Web Spam with TrustRank" · paper · web spam · E4 · 2004 · 2026-11-29T23:29:55Z · https://www.vldb.org/conf/2004/RS15P3.PDF · read
- S-D3-05 · Penedo et al., "The FineWeb Datasets" · paper · web corpus curation · E4 · 2024-06-25 (v2 2024-10-31) · 2026-11-29T23:29:55Z · https://arxiv.org/html/2406.17557v2 · read
- S-D3-06 · FineWeb-Edu classifier model card + config · model card · quality classifier · E4 · — · 2026-11-29T23:31:34Z · https://huggingface.co/HuggingFaceFW/fineweb-edu-classifier · read
- S-D3-07 · DCLM fastText quality classifier card · model card · quality classifier · E4 · — · 2026-11-29T23:31:34Z · https://huggingface.co/mlfoundations/fasttext-oh-eli5 · read
- S-D3-08 · datatrove `pipeline/dedup/minhash.py` · OSS code · near-dup · E4 · main @ retrieval · 2026-11-29T23:31:34Z · https://github.com/huggingface/datatrove · read
- S-D3-09 · Google Search Central, "What is canonicalization" · docs · comparable engine · E4 · 2026-08-20 · 2026-11-29T23:31:34Z · https://developers.google.com/search/docs/crawling-indexing/canonicalization · read
- S-D3-10 · Google Search Central, "Consolidate duplicate URLs" · docs · comparable engine · E4 · 2026-07-10 · 2026-11-29T23:31:34Z · https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls · read (also 15_C1)
- S-D3-11 · Google Search Central, "HTTP status codes, network and DNS errors" · docs · comparable engine · E4 · 2026-02-04 · 2026-11-29T23:31:34Z · https://developers.google.com/search/docs/crawling-indexing/http-network-errors · read
- S-D3-12 · Google Search Central, "Spam policies for Google web search" · docs · comparable engine · E4 · 2026-11-23 · 2026-11-29T23:31:34Z · https://developers.google.com/search/docs/essentials/spam-policies · read
- S-D3-13 · Elasticsearch Reference, "Collapse search results" · docs · OSS engine · E4 · current · 2026-11-29T23:31:34Z · https://www.elastic.co/guide/en/elasticsearch/reference/current/collapse-search-results.html · read
- S-D3-14 · Exa job board (Ashby API): Index Intelligence (SF, Zurich), Content Understanding · role postings · exa · E3 · 2026-10-01 / 2026-10-29 · 2026-11-29T23:31:34Z · https://api.ashbyhq.com/posting-api/job-board/exa · read (refreshes A5's sources)
- S-D3-15 · "Not Here, Go There: Analyzing Redirection Patterns on the Web" (arXiv 2507.22019) · paper (abstract) · web decay · E4 · 2025-07-29 · 2026-11-29T23:32:54Z · http://export.arxiv.org/api/query?search_query=all:%22soft%20404%22 · read (abstract)
- S-D3-16 · SemDeDup (arXiv 2303.09540) · paper (abstract) · semantic dedup · E4 · 2023-03-16 · 2026-11-29T23:33:08Z · http://export.arxiv.org/api/query?id_list=2303.09540 · read (abstract)
- S-D3-17 · Henzinger, SIGIR 2006 near-duplicate evaluation · paper · near-dup · E4 · 2006 · 2026-11-29T23:30:29Z · http://ltaa.epfl.ch/monika/mpapers/nearduplicates2006.pdf · INACCESSIBLE (HTTP 000)
- S-D3-18 · research.google `pubs/archive/32726.pdf` · paper · — · — · — · 2026-11-29T23:29:55Z · wrong document (Featherstitch); not cited
- S-D3-19 · Bar-Yossef et al., WWW 2004 · paper · soft-404 · E4 · 2004 · 2026-11-29T23:29:55Z · https://www2004.org/proceedings/docs/1p328.pdf · INACCESSIBLE (HTTP 404)
- S-D3-20 · MMDS ch. 3 · book chapter · LSH · E4 · — · 2026-11-29T23:30:38Z · http://infolab.stanford.edu/~ullman/mmds/ch3n.pdf · INACCESSIBLE (HTTP 000)
- S-D3-21 · Ntoulas et al., WWW 2006 · paper · content spam · E4 · 2006 · 2026-11-29T23:30:38Z · Microsoft Research PDF · INACCESSIBLE (HTTP 403)
- S-D3-22 · research.google publication page for Henzinger 2006 · index page · — · — · 2026-11-29T23:30:29Z (fetched immediately before S-D3-17) · https://research.google/pubs/finding-near-duplicate-web-pages-a-large-scale-evaluation-of-algorithms/ · read (link only; abstract not rendered)

### Claims
- CL-D3-1 · Exa: corpus decisions "run on a mix of learned signals and thresholds someone picked"; dedup "without collapsing pages that a user would want to see separately" · E3 · corpus selection · 2026-10-01 · VERIFIED · S-D3-14
- CL-D3-2 · Exa `moderation` defaults false and is allowed on `lite` · E2 · serving / safety · rolling · VERIFIED · S-D3-01
- CL-D3-3 · 64-bit Simhash at 8B pages with k = 3 answered by permuted sorted tables · E4 · near-dup · 2007 · VERIFIED · S-D3-02 (refreshes CL-061)
- CL-D3-4 · At 10¹¹ fingerprints, 4 tables (16-bit prefixes) need ≈ 6×10⁶ checks per k = 3 query; 20 tables ≈ 470 · E5 · near-dup sizing · — · derived · this note
- CL-D3-5 · FineWeb MinHash: 5-grams, 112 hashes, 14 × 8 bands, ≥ 75% target; global dedup kept worse data; per-snapshot 36T → 20T tokens · E4 · corpus curation · 2024 · VERIFIED · S-D3-05
- CL-D3-6 · datatrove union-find keeps an order-dependent root with no source preference; post-dedup filters can lose every copy · E4 · near-dup · current · VERIFIED · S-D3-08
- CL-D3-7 · TrustRank: approximate isolation; 178 seeds; 31M sites; 20 iterations · E4 · web spam · 2004 · VERIFIED · S-D3-04
- CL-D3-8 · Google clusters by primary content, treats canonical declarations as hints (redirect > rel=canonical > sitemap) and crawls duplicates less · E4 · canonicalisation · 2026-08-20 · VERIFIED · S-D3-09, S-D3-10
- CL-D3-9 · Google: soft 404 = 2xx content that suggests an error; indexed 4xx removed; persistent 5xx dropped · E4 · index hygiene · 2026-02-04 · VERIFIED · S-D3-11
- CL-D3-10 · FineWeb-Edu classifier: frozen-encoder regression head, English, F1 82% at threshold 3; 6,000 H100-h for 15T tokens · E4 · quality classification · 2024 · VERIFIED · S-D3-05, S-D3-06
- CL-D3-11 · Steady state at the design point: admits = evictions = 5×10⁸/day (0.5%/day) · E5 · corpus selection · — · derived · this note
- CL-D3-12 · Elasticsearch collapse keeps the top sorted document per key among matches · E4 · serving · current · VERIFIED · S-D3-13

### Glossary
- **selection verdict**: the per-document-version decision (eligibility, cluster role, value, tier), versioned and published with a release.
- **cluster (near-duplicate)**: a canonical-anchored star of documents verified against the canonical; generation-scoped id.
- **canonical / secondary / member**: the served representative; an indexed, collapsed cross-domain copy; a recorded but unindexed copy.
- **change class**: identical · cosmetic · material (per URL, against its previous version).
- **filter-before-collapse**: hard filters run before cluster collapse (INV-D3-d).
- **tier plan**: the daily quantile cut-offs, quotas, hysteresis and move budgets (CT-D3-04).
- **exposure-corrected utility**: impressions per execution that searched the doc's tier.
- **soft-404**: a 2xx response whose content is an error or empty page; distinct from a **challenge page** (a fetch failure).
- **host circuit breaker**: the pause on evictions for a host with a sudden error wave.
- Alias: "served set" = "corpus selection output" = "hot set" (HD-12).

### Contracts
- CT-D3-01 `SelectionVerdict` · D3 → G5, C2, H3, K1, K2 · per doc version; keyed on inputs + policy + plan; `verdict_gen` order.
- CT-D3-02 `DupCluster` + change feed · D3 → G5, H3, F4, C2, C1, K1 · generation-scoped cluster ids; `canonical_changed` events.
- CT-D3-03 `HostQuality` · D3 → C1, C2, C3, F4, H4, K2 · daily; per host and registrable domain.
- CT-D3-04 `TierPlan` · D3 → G5, C2, K4, K1 · forward-only, fenced.
- CT-D3-05 `SafetyLabels` · D3 → G4/G5 filter view, H2 · `unknown` is a distinct state.
- CT-D3-06 Policy-suppression request · D3 → removal service (CT-B3-07), K3 · idempotent.
- CT-D3-07 Selection definition registry · D3 → control plane, K1, E2.
- **Changed:** CT-018 gains `DocUtilityAggregate` (OQ-D3-1). CT-B3-02 manifest gains `selection{policy_version, plan_id}`. CT-C1-06 feedback carries `y_d`, soft-404 rate, mirrors and alias-rule evidence from D3 (answers 15_C1 OQ 6: D3 owns the host-level graph build; E1 stores the edge column).

### Invariants
- INV-D3-a (new) last servable copy · INV-D3-b (new) reversible selection · INV-D3-c (new) quota adherence ± 1% · INV-D3-d (new) filter before collapse (refines INV-20 for collapse).
- INV-17 confirmed: one tier per verdict; moves inside one manifest. INV-4 refined: re-election never promotes a suppressed member.

### Conflicts
- CF-D3-1 · `simhash_copies` = 4 (13_B2) cannot serve k = 3 queries at 10¹¹ (≈ 6×10⁶ checks per query) · proposed: 20 tables, NVMe-resident; dup state ≈ 41 TB per copy × 2 · → B2 worksheet delta.
- CF-D3-2 · 13_B2 REQ-B2-08 treats simhash-unchanged refreshes as metadata-only; under 14_B3 D7, Search then indexes and shows text up to one material change stale · proposed: three change classes; lexical, doc→obs and highlights follow *cosmetic* · → G1/G5 (OQ-D3-4).
- CF-D3-3 · *(omitted from the public edition)*

### Open questions
- OQ-D3-1 … OQ-D3-9 as above. OQ-027 is answered in design (collapse, PROPOSED) and remains open for fidelity (probe). OQ-003 remains UNKNOWN for Exa; ours is the value plan.

### Risks
- RK-D3-1 · a self-inflicted eviction wave (challenge pages, CDN errors) · mitigated by D7.
- RK-D3-2 · quality models encode pretraining or English bias and starve slices · per-slice calibration and gates (D9).
- RK-D3-3 · without `DocUtilityAggregate`, tiering falls back to priors and becomes less accurate · OQ-D3-1.
- RK-D3-4 · canonical churn destabilises Search ids and Monitor seen-sets · incumbency margin; OQ-D3-7.
- RK-D3-5 · the secondary share is larger than 5% and consumes the quota · measure at S1; re-plan.
- RK-D3-6 · a selection-quality gap versus Exa's trained signals (Q-31) · tracked by K1.

### Design inputs
- DI-020 (four dedup decisions) · **accepted and refined**: D3 owns cross-URL exact, near-dup clusters and change classes; cluster-not-drop becomes collapse-after-filter with secondaries.
- DI-059 (dedup scope; copies are not independent witnesses) · **accepted**: CT-D3-02 → F4.
- DI-089 (fingerprint scope) · **resolved**: per-purpose fingerprints on D1 projections (D2).
- DI-051 (refresh feasibility) · **consistent**: tiers set refresh quotas through C2.
- DI-D3-1 verdicts as derived columns with plan ids · DI-D3-2 20-table Simhash index · DI-D3-3 star clusters + eligible-only election · DI-D3-4 filter-before-collapse + secondaries · DI-D3-5 soft-404 policy + breaker · DI-D3-6 host graph ownership · DI-D3-7 quantile planner with hysteresis, probation, exploration · DI-D3-8 counterfactual replay gate.
- **Worksheet rows proposed** (`assumptions.csv`, via REQ-B2-02): `simhash_tables` = 20 (replaces `simhash_copies` = 4); `minhash_sketch_bytes` = 128; `proj_hash_index_bytes` = 32; `dup_state_replicas` = 2; `bud_l1_select` = 10 s; `select_cpu_ms` = 2 (hypothetical); `select_gpu_h_day` ≈ 170; `secondary_share` = 0.05; `tier_move_frac_day` = 0.01; `host_graph_edges` = 1×10¹⁰; `exploration_frac` = 0.02; `probation_days` = 7; `unrefreshable_max_age_days` = 90; `persistent_5xx_days` = 30; `soft404_confirmations` = 2; `utility_k_anon` = 3.
