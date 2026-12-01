# 42_H3 — Hybrid candidate generation and fusion: the generator contract, candidate budgets, two-level fusion, collapse before rank, and Find Similar as a path

**Stream:** H (retrieval, ranking and serving)
**Ledger rows covered:** H3 (HD-3). Also discharges the H3 items handed over by `12_B4` F5/D3/D6 (per-class fusion policy, OQ-055), `23_D3` D6 (collapse by `cluster_id` after filters, INV-D3-d), `37_G3` G3-DI-5 (calibrated, comparable dense scores; per-tier K drives k_s), `41_H2` (the `Fuse` and `Dedup/Collapse` operators, the 5 ms fuse allocation), `40_H1` (`PlanTemplate.fusion`, `softPriors`, `dedupKeys`), OQ-030 (Canon's RRF k = 60, re-read here), DI-125, DI-126 and DI-127.
**Amended:** 2026-11-30 under Q-43(b): non-normative text only; no design change.
**Researched:** 2026-11-29 (sources fetched 2026-11-29T23:51:19Z–23:58:18Z; written from 2026-11-29T23:59:39Z)
**Author:** W2 row worker (Claude Opus 5.5, fresh context; common brief v3; ROW brief)
**Depends on notes:** `37_G3` (dep G3, read in full on the H3-facing parts: §1, §2, §3, §5, §6.2, §6.6, §6.7, D3, D4, D5); `41_H2` (dep H2: §0–§5, operator catalogue, budgets); **G1 (dep) has no note yet**, so every lexical-side interface below is an assumption flagged for X2; also read: `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen at G1 by Q-38: §4, §5.3, §6, §8, §9.3, §10), `40_H1` (§4.1, §4.2, §5), `12_B4` (F4, F5, D3–D10, routing table), `23_D3` (§7.3, §7.4, D6, INV-D3-a…d), `11_B1` (§4.1 Search, §4.3 Find Similar, D9, REQ-B1-13), `13_B2` + `docs/design/capacity/assumptions.csv`, `14_B3` via the invariants register (INV-4, INV-5, INV-11), `36_G2` (D4 MaxP, REQ-G2-12), `01_A7` F10, F20, `03_A3` F10, F11, F22, `04_A4` F3, registers (contracts, invariants, design inputs, open questions).
**Confidence overall:** medium-high on the mechanisms and their order (each rests on ≥ 2 source families: E4 papers, E4 engine docs, E1 Exa disclosure and our E5 arithmetic, and they agree); medium on every count and weight (PROPOSED E5 starting points; no fusion quality has been measured on our corpus, model or class mix, and the class mix itself is unknown, OQ-052).

> **How to read this note.** The verdict comes first. §0 frames requirements, §1 holds the numbers, §2 the interfaces, §3 the data model, §4 the findings (F1–F11), §5 the design on one page, §6 the deep dives, §7 the decisions (D1–D13), §8 trade-offs, §9 failures and drills, §10 evolution and §11 the invariants. A non-normative reference-product note and the four required closing sections follow. Labels: DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids (`CT-H3-*`, `INV-H3-*`, `REQ-H3-*`, `OQ-H3-*`, `RK-H3-*`, `DI-H3-*`, `S-H3-*`, `CL-H3-*`) await the coordinator's fold. No paid calls were made (spend $0); the Exa API key was not used (this brief grants none).

---

## Verdict

1. **H3 owns one contract that every candidate source implements, the `CandidateList`, and one operator that turns several of them into the reranker's input, `Fuse`.** Lexical, dense, fresh-window, entity alias, entity vector, KE predicate, geo listing, live render, dedicated vertical indexes, host lookup and stored-vector kNN all return the same shape: a ranked list of keyed items from the one bound read set, each marked with whether its scores are comparable across shards and tiers. Classes add generators (INV-21) and never remove a hard filter (INV-20); H3 only consumes what the plan template names.
2. **Fusion is two-level.** *Within* a generator, the shard lists of every touched tier are merged **by score**, because the scores are comparable there: G3's stage-C dense scores are calibrated to one scale per space, and the lexical score is comparable only if G1 scores with release-global statistics (a requirement placed on G1 here). Asking every tier for the generator's full budget makes the per-generator top-N exact across tiers at almost no cost: the shard returns 24–43 items instead of perhaps 12, out of a scan that dominates its cost anyway. *Across* generators, lists are fused **by rank**, because the scores are not comparable there (BM25 is unbounded, entity and geo sources have no common scale, pinned sources have none).
3. **The default cross-generator function is weighted RRF in fixed-point integer arithmetic**, `Σ_g w_g · ⌊2³²/(k + r_g)⌋`. Ranks are 1-based and counted among *eligible, collapsed* items, k = 60 by default, and the weights and k come from the routing policy, per class. That matches Exa's disclosed Canon example (RRF, k = 60, dense 50 + sparse 30; DISCLOSED 2026-04-17; resolves OQ-030) and the default of four of five engines read. Bruch et al. show a tuned convex combination of normalised scores beats RRF with two generators. That upgrade is planned as C1, for the lexical + dense pair only, behind per-slice gates, using **shard-side score completion**: the co-located views let a shard compute each candidate's missing score in the same RPC (D3).
4. **The fused order matters mainly as a window, not as a ranking.** It decides which W items (light-rerank depth plus over-fetch: 55 on `auto`, 22 on `lite`) reach the cross-encoder. With k = 60 and two lists, any document ranked ≤ 61 in both outranks the best item of either list alone, so a rare-literal hit that only lexical finds can fall out of a 50-slot window behind the "agreement" items. The window therefore reserves the top q_g items of each baseline generator (PROPOSED lexical 10, dense 15 on `auto`) before filling by fused score (D4). That makes recall into the reranker robust to the choice of k, and it is the cheap answer to "when does RRF lose?".
5. **Collapse happens before ranks are assigned, after eligibility.** Order inside `Fuse`: merge each generator's shard lists → hard-filter re-check and deny filter (correctness, before any cut; INV-20, INV-4) → map every item to its **collapse key** (entity id for an entity representation, `cluster_id` for a member of an indexed near-duplicate cluster, else `doc_key`) → keep the best rank per key inside each list and renumber → RRF over keys → elect one representative per key → bands → window → site cap. Collapsing first is what stops a 21-copy syndicated story from taking 21 dense ranks. D3's trusted secondaries **share the canonical's dense vector**, so they tie exactly in the dense list. Filtering first keeps INV-D3-d (collapse never hides the only member a hard filter allows).
6. **Same-site crowding is a window cap, not a drop.** At most ⌈W/4⌉ items per site (eTLD+1 under the Public Suffix List, private section included) enter the rerank window; the overflow stays as backfill. The cap is off for navigational queries, for entity-backed categories (every `people` result can be on one site) and for requests narrowed to ≤ 3 sites. A final display rule ("≤ m per site in the top k") is deliberately **not** in the `compat` default: Exa's behaviour is UNKNOWN (OQ-027), and Google's two-per-site rule is applied at display, not in ranking (F9).
7. **Bands carry what fusion must not reorder.** Band 0 holds the pinned deterministic items: a live-state render (QC-08) and a provenance-bearing KE claim (QC-03). Band 1 holds the items that satisfy a containment rule (QC-02 exact identifiers, soft quoted literals). Band 2 holds the rest. H4 reranks only within a band. Enumeration (QC-06) uses **union mode**: a set, ordered only for verification priority, never presented as complete (INV-22).
8. **Find Similar (QC-12, `/findSimilar`, C1) is the degenerate path:** one dense generator seeded by the stored doc vector (`GetVector`, CT-G3-06), doc vectors only, every tier, hard filters pushed down, the source's `doc_key` and its near-duplicate cluster excluded, hostname-level `excludeSourceDomain` (exact Exa semantics), no fusion and no rerank at C1. The returned `score` is G3's calibrated cosine, which is meaningful here, whereas an RRF score is never exposed (INV-H3-c).
9. **Fusion is cheap; budgets are not.** About 2,600 items arrive per `auto` execution (≈ 84 KB). The merge, collapse and RRF take ≈ 0.1–0.3 ms of CPU (E5), inside the 5 ms `bud_auto_fuse`. The real costs that H3's budgets set are elsewhere: content reads and cross-encoder pairs for the W window (H4), and NVMe reads for completion scores (D3). `lite` has no fusion line in the worksheet, so a 1 ms `bud_lite_fuse` comes out of its 12 ms slack (worksheet delta).

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What H3 owes.** Given one plan instance bound to one read set `{R, K_R, E_min, M}` (INV-11), H3 turns the plan's candidate sources into one ordered, deduplicated, eligibility-checked candidate list. That list has three uses: the input to H4's cascade (light 50 → heavy 15 on `auto`, light 20 on `lite`; `cands_light_*`, `cands_heavy_auto`), the fallback order when the reranker degrades (`rerank_fallback:fused`, H2 D6), and the lineage of every item (which generator found it, at what rank; INV-5).

- **In scope:** the generator output contract; per-generator, per-tier and per-shard candidate budgets; cross-shard, cross-tier and cross-generator fusion functions; collapse by identity, entity representation, near-duplicate cluster and site; bands and pinning; union mode; the Find Similar path; fusion determinism and explainability.
- **Out of scope (owners):** classification and the choice of generators (H1); the scatter, deadlines, hedging and partial results (H2); lexical index internals (G1); vector index internals (G3); filter postings (G4); release and segment mechanics (G5); cluster formation and canonical election (D3); rerank models and the deep loop (H4); hydration, highlights and the `entities[]` payload (H5); the KE engine (F5).
- **The hard part:** the generators do not share a score scale, an identity space or a list length, and the window into the reranker is small (20–100). Fusion must keep each source's best evidence inside that window under any class, filter selectivity, duplicate density or partial arrival, deterministically, and without ever trading a correctness rule (filters, removal, one read set) for recall.

### 0.2 Functional requirements (prioritised)

1. **FR1.** Fuse the plan's generator lists into one candidate list per execution, bound to the request's read set, with one entry per result key, inside the fuse allocation (auto p50 5 ms, cap 50 ms with filters and deny; H2 §5.4).
2. **FR2.** Apply eligibility before every cut: hard filters (pushed down into each generator, re-checked at the broker) and the deny set, before rank assignment (INV-20, INV-4).
3. **FR3.** Collapse duplicates: the same `doc_key` from several generators, tiers or passages; a document and the entity it represents; members of a near-duplicate cluster (INV-D3-d), and crowding by one site inside the rerank window.
4. **FR4.** Hold class-specific semantics: pinned items, containment bands, union (set) mode, weighted lists, reserved generator slots.
5. **FR5.** Serve QC-12 / `/findSimilar` from stored document vectors with scores.
6. **FR6.** Make every fused position explainable from the per-item provenance (Canon's "why did x not return z", `41_H2` F1; DI-140; REQ-H2-23).

### 0.3 Non-functional requirements

| NFR | Target (PROPOSED unless cited) | Where it is argued |
|---|---|---|
| Fuse latency | ≤ 1 ms p50 on `auto` and `lite` for the fusion arithmetic itself; the 5 ms `bud_auto_fuse` and its 50 ms cap also cover the H2 filter and deny nodes | §1.3, `bud_auto_fuse` |
| Determinism | identical ordered keys for identical inputs (same arrived lists, same policy, same R); bit-identical across replicas and hedges | D12; REQ-B1-13 |
| Window recall | recall@W of the fused list against the union's eventual top-10 (after rerank) ≥ 0.98 per class slice (K1 measures) | D4; DI-123 ("a reranker cannot recover a first-stage miss") |
| Duplicate ratio | ≤ 1 member per near-duplicate cluster and ≤ 1 result per entity in any response | D5, D6 |
| Eligibility | 0 filter violations and 0 suppressed items in fused output (S-QC13, REQ-B4-12; INV-4) | D2, D13 |
| Find Similar | p50 ≤ 150 ms, p99 ≤ 400 ms with a stored source (`11_B1` §4.3) | D10 |

---

## 1. Numbers (design point; worksheet ids in backticks; new derivations E5)

### 1.1 Inputs taken from the worksheet and upstream notes

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Shards per replica (T0 / T1 / T2) | 14 / 13 / 28 | shards | E5 | `nodes_tN`; `37_G3` §1.1 |
| Tier touch probability (T0 / T1 / T2) | 1 / 1 / 0.7 | per execution | E5 | `tier_touch_tN` |
| Light-rerank depth | `auto` 50 · `lite` 20 | candidates per execution | E1-anchored E5 | `cands_light_auto`, `cands_light_lite`; Exa "50 candidates … which 10" (04_A4 F3) |
| Heavy-rerank depth | 15 | candidates | E5 | `cands_heavy_auto` |
| Fuse allocation | auto 5 ms p50, cap 50 ms (with filters + deny); lite: **none** | ms | E5 | `bud_auto_fuse`; `41_H2` §5.4; `bud_lite_*` |
| Gateway + fusion + serialisation CPU | 5 ms | ms per execution | E5 | `gateway_cpu_ms` |
| Executions at peak | 10,439 | executions/s | E5 | `exec_peak` |
| Per-class generator budgets | e.g. QC-04 dense 300 + lexical 100; QC-09 200 + 200; QC-05 entity alias 50 + entity vector 50 + base 100 + 100 | items, global per generator | E5 | `12_B4` routing table (DI-179) |
| Per-shard return rule | k_s = ⌈K/n + 4√(K/n)⌉ | items per shard-query | E5 | `37_G3` D3 (REQ-G3-07) |
| Cross-domain secondaries | 5% of served docs (5×10⁹), indexed at T2 cost, **dense vector = the canonical's** | docs | E5 | `23_D3` N-16, §7.4 |

### 1.2 Items arriving at the broker per execution (this note)

Per tier, H3 asks every touched tier for the generator's full global budget K (D4). k_s follows G3's rule.

| Plan | Generator | K | k_s (T0 / T1 / T2) | Items (T0 + T1 + T2) |
|---|---|---|---|---|
| `auto` QC-04 | dense | 300 | 40 / 43 / 24 | 560 + 559 + 672 = 1,791 (1,589 at T2 touch 0.7) |
| `auto` QC-04 | lexical | 100 | 18 / 19 / 12 | 252 + 247 + 336 = 835 (734) |
| **`auto` total** | | | | **2,626 (≈ 2,320 expected)** |
| `lite` | dense, T0 + T1 | 100 | 18 / 19 / — | 499 |
| `lite` | lexical, T0 + T1 | 50 | 12 / 12 / — | 324 |
| **`lite` total** | | | | **823** |

- **Bytes.** About 32 B per item (`doc_key` 8, `obs_id` 8, score 4, `segment` and flags 4, `cluster_id` 4 when clustered, `site_id` 4) gives ≈ 84 KB per `auto` execution. At `exec_peak` that is ≈ 0.88 GB/s into the serving frontends across all regions. This is small, and it is spread over every frontend.
- **Union after per-generator truncation.** At most 400 keys on QC-04 (300 + 100, minus overlap). It is smaller after collapse.

### 1.3 Fusion CPU (E5, this note)

| Step | Work | Estimate |
|---|---|---|
| Per-generator k-way merge across ≤ 55 shard lists | ≈ 2,626 × log₂ 55 ≈ 15k comparisons | ≈ 20–50 µs |
| Eligibility re-check (bitmaps already applied at the shard; broker checks metadata flags and the deny set) | ≤ 400 hash probes | ≈ 10–40 µs |
| Collapse-key mapping and per-list renumbering | ≤ 2,626 hash operations | ≈ 20–50 µs |
| RRF in fixed point over ≤ 400 keys, then sort | ≈ 3.5k comparisons | ≈ 10–20 µs |
| Representative election, bands, window, site cap | linear | ≈ 10 µs |
| **Total** | | **≈ 0.1–0.3 ms per execution**; ≈ 1–3 cores per region at peak |

**Implication.** Fusion is never the latency or cost problem. Its budgets are about what it **admits**: every window slot on `auto` costs one content read (`content_reads_per_s`) and one light cross-encoder pair, and the heavy stage costs 14.6 GPU-ms per execution (`heavy_rerank_gpu_ms`). Raising W from 50 to 100 doubles the light stage's GPU and content reads. That is why W is fixed by H4's depth plus a small over-fetch, not by fusion.

### 1.4 The RRF consensus threshold (E5, this note)

With equal weights and constant k, a document ranked *a* in two lists scores 2/(k + a). The best document of a single list scores 1/(k + 1). The two-list document wins when a < k + 2.

| k | Two-list rank that beats a single-list rank 1 | Score ratio rank 1 : rank 50 in one list |
|---|---|---|
| 60 (default; Exa demo; ES, OpenSearch, Vespa, Azure) | a ≤ 61 | 0.01639 : 0.00909 = 1.8 |
| 20 | a ≤ 21 | 0.0476 : 0.0143 = 3.3 |
| 2 (Qdrant's default, 0-based ranks) | a ≤ 3 | — |

**What it means.** With k = 60, "found by both" dominates "found first by one". That is right for descriptive queries, where agreement is evidence (F3). It is wrong for a rare identifier that only lexical matches (`12_B4` F4: dense "lag behind … rare entities"): such a hit lands behind every document both lists placed in their top 61. A lexical-only item at rank r has, roughly, the r − 1 lexical-only items, the dense-only items above rank r and every overlap item above it. On a 50-slot window it survives only for r ≲ 20, when overlap is small. Two fixes are used together: containment bands for the classes where a literal is the point (D8), and reserved generator slots for everything else (D4).

### 1.5 Memory implied at the shard (deltas for G4/G5; E5)

| Metadata view per segment | Population | Bytes | Per replica | Share of 46.1 TB index RAM |
|---|---|---|---|---|
| `cluster_id` + role, sparse (only docs in clusters with ≥ 2 indexed members) | ≤ 10¹⁰ docs (5×10⁹ secondaries + ≤ 5×10⁹ canonicals) | 12 B | ≤ 120 GB | ≤ 0.26% |
| `host_id` forward column (also needed by G4 for `excludeSourceDomain`, domain filters and crowding) | 10¹¹ docs | 4 B | 400 GB | 0.87% (if G4 has not already budgeted it) |
| host → site map (eTLD+1 via the PSL) | ≈ 3×10⁸ hosts | 4 B | 1.2 GB | — |
| entity-representation link (`doc_key` → entity id, link type `represents`) | ≈ 6×10⁹ docs (entity pages + primary profiles and homepages) | 12 B | 72 GB | 0.16% |

---

## 2. Interfaces

**Produced (provisional ids):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-H3-01** | **`CandidateList`**: the generator output contract | every generator adapter (G1 lexical, G3 dense, F5 entity, view (b)/(c)/(d) producers, host lookup) → H3 `Fuse` | `{gen_id, kind, view@R, identity_space ∈ doc \| entity \| listing \| render, scores_comparable ∈ {none, within_shard, within_tier, release_global}, filters_applied: set, items[{key, doc_key?, entity_id?, obs_id?, score?, rank (1-based), tier, segment_id, cluster{id, role}?, site_id, best_slot?}], coverage{shards_ok, shards_total, reasons}, truncated_at: n}`. Every item comes from R (INV-11) |
| **CT-H3-02** | **`FusionPolicy`** (refines `PlanTemplate.fusion` in CT-062) | H1 (author, inside `RouterRelease`) → H3; K1 gate | `{fn ∈ wrrf \| cc_then_wrrf \| union \| identity, k, weights{gen → w (1/256 units)}, cc{pair:[lex, dense], alpha, norm: tmm}?, reserved{gen → q}, window W, out_len, bands[{band, rule}], collapse{entity: bool, cluster: bool, site_cap_window: c \| off}, tie_rule_version}` |
| **CT-H3-03** | **`FusedCandidateList`** | H3 → H4 (rerank input and fallback order), H5 (representative, `best_slot`, entity id), H2 (spans, explain) | `{read_set, items[{result_key, rep_doc_key, obs_id, band, fused_fx (u64, internal only), per_gen[{gen, rank, score?}], cluster{id, members_seen}, entity_id?, site_id, tier, best_slot?, reserved_by?}], window_end: W, stats{union_keys, dropped_by{hard_filter, deny, identity_merge, entity_collapse, cluster_collapse, site_cap_overflow}, generators{gen → ok \| partial \| skipped}, underfill: bool}}` |
| **CT-H3-04** | **`SimilarPlan`** (QC-12 and `/findSimilar`) | H3 (definition) → H2 template, H1 policy | seed by `GetVector(doc_key)` (CT-G3-06) or a live-fetched embedding; dense generator over doc vectors in every tier; exclusions `{source doc_key, source cluster, excludeSourceDomain → source host_id}`; `score` = calibrated cosine |
| **CT-H3-05** | **Fusion explain record** | H3 → H2 explain-by-replay (REQ-H2-23), K1 | per dropped or demoted key: `{node: hard_filter \| deny \| collapse(type, survivor) \| window_cut(fused_rank) \| site_cap}`; suppression reasons are never disclosed outside the tenant-safe trace (INV-4 per-item non-disclosure) |

**Consumed:** CT-061 `QueryClassification` (class, margin, literals, soft constraints); CT-062 routing policy (`PlanTemplate.generators`, `fusion`, `softPriors`, `rerank`); CT-065 read-set token; CT-066 release manifest (tier views, metadata views, `ke_cut`, models); CT-071 suppression record and deny epoch; CT-070 view-shape fields; CT-D3-02 `DupCluster` (through the release's metadata view, never live); CT-G3-03 `DenseSearch` and CT-G3-06 `GetVector`; CT-H2-2 shard query (multi-list responses, below); CT-H2-4 `PARTIAL_RESULTS` reasons; CT-067 KE `t_safe` (entity generators at `K_R`).

**Requirements this places on owners without a note yet (flagged for X2):**
- **G1 (lexical).** Score with **release-global** term statistics (document frequencies and average field lengths) shared by every tier and shard of R. Return exact top-k per shard, or declare any pruning approximation. Support several result heaps per scan (for filter variants, §6.5). At C1, score a given list of ordinals ("completion"). If G1 instead keeps per-tier statistics, H3 treats each tier's lexical list as a separate RRF input (fallback in D1).
- **G4/G5.** Expose, per segment and bound to R, the metadata views of §1.5 (`cluster_id`/role, `host_id`, entity-representation links), so shards can collapse ties locally and the broker never reads mutable state.
- **G3.** Collapse exact dense ties by `cluster_id` inside the shard heap before the k_s cut (secondaries share the canonical's vector), with over-fetch δ. This is a delta to G3 D3.
- **H2.** Inside the composite `Fuse` node, the `HardFilter` re-check and `DenyFilter` run on each merged generator list **before** rank assignment and collapse (§5). That refines H2's linear order `Fuse → HardFilter → DenyFilter → Dedup/Collapse` without moving any correctness node after a cut.

---

## 3. Data model (all in memory, per execution; nothing in H3 is durable)

```
CandidateList (CT-H3-01)          -- one per (generator, execution), after the cross-shard merge
  gen_id, kind, view@R, identity_space, scores_comparable, filters_applied, coverage
  items: [Item]  sorted by (score desc, doc_key asc) within the generator; rank = position (1-based)

Item
  key                  -- doc_key | entity_id | listing_key | render_key
  doc_key?, entity_id?, obs_id?   -- obs_id = the observation R indexed (hydration agreement, INV-11)
  score?               -- comparable only within the generator and only at the declared level
  tier, segment_id, best_slot?    -- best_slot: T0 MaxP passage hint (36_G2 D4)
  cluster?{id, role ∈ canonical|secondary}, site_id, host_id

CollapseKey(item)      -- PROPOSED rule, evaluated on R's metadata views (D5, D6)
  = entity_id   if item represents an entity (link type `represents`) and collapse.entity
  = cluster_id  if item ∈ an indexed cluster and collapse.cluster
  = item.key    otherwise

FusedEntry (CT-H3-03)
  result_key = CollapseKey;  rep = elected member (D6)
  band ∈ {0 pinned, 1 containment, 2 rest}
  fused_fx: u64 = Σ_g w_g · floor(2^32 / (k + r_g(key)))   -- r_g over collapsed, eligible keys
  per_gen: [(gen, r_g, score_g?)]; members_seen; reserved_by?
  sort key: (band asc, fused_fx desc, min_g r_g asc, rep.doc_key asc)
```

**Identity spaces and how they meet.**
- **Web documents** carry a `doc_key`, the canonical URL as the public Search `id` (`23_D3` §7.3).
- **KE entities** carry an `entity_id`, which is the canonical entity-page URL (INV-9). They resolve at `K_R` (merges map to the survivor) and become an entity-page `doc_key` in R through FC-2. Entity pages for revisions ≤ `ke_cut` are in R by construction (`14_B3` D9).
- **An entity-backed result has two identities**: an external `url` (a profile or homepage) and `id` = the entity URL (`11_B1` D13; `03_A3` F11). They are one result key.
- **Mentions are not representations.** In the clone's contract, ordinary documents also carry entity links (for example a publication entity on a PDF; `11_B1` D13), but those are **mentions** and never collapse. Only a `represents` link collapses (D5). G5's entity-link view must therefore carry the link type.

---

## 4. Findings (research)

### F1 — Exa's disclosed Canon example fuses a 50-item dense list and a 30-item sparse list by RRF with k = 60; content is fetched from the fused node

**Claim:** The "fused retrieval" pipeline in Canon's post has four nodes: `dense` (a `retrieve` on the `web` index, `numResults` 50), `sparse` (a `retrieve` on the `inverted` index, 30), `fuse` (`method` `rrf` over both, `k` 60) and `fetch` (`fetch_content` from `fuse`), with root `numResults: 10`. The post says the engine runs retrieval and ranking across multiple indexes concurrently. Its animated trace races several indexes; the web index wins and the runtime cancels the other in-flight nodes. A reranker pulls the retrieval node's results, runs once and caches them, and a `safety_filter` node runs in post-processing.
**Status:** VERIFIED (resolves OQ-030: k = 60 is in the published example; CL-196's detail is re-checked)
**Evidence class:** E1 (a demo configuration, not a statement of production parameters)
**Evidence:** `https://exa.ai/blog/composing-a-search-engine` (`datePublished` 2026-04-17), read in full as HTML.
**Retrieved:** 2026-11-29T23:51:19Z
**Implication for the spec:**
- The shape is: rank fusion across complementary generators with **asymmetric budgets** (50 vs 30), and content fetched only for the fused top. That is HD-3's shape.
- *Racing* (first acceptable answer wins, losers cancelled) is for equivalent alternatives. *Fusion* is for complementary generators. H2 already draws this line (`41_H2` F1); H3 never races two complementary generators.
- The k = 60 and the 50/30 split are a demo's numbers, so they are a lens, not targets (Q-5/Q-21).

**Outline delta:** CONFIRMS HD-3 and `04_A4` F3; closes OQ-030; EXTENDS DI-125 (asymmetric per-source budgets are disclosed practice).

### F2 — Exa documents Find Similar as deprecated with no direct Search equivalent, and text filters as deprecated in favour of client-side checks

**Claim:** Exa's deprecations page lists `POST /findSimilar` as "Deprecated", with "Use Search with a query describing the source page". It says "Search has no direct URL-similarity equivalent". It lists `includeText` / `excludeText` as "Deprecated" with "Find exact mentions by checking the returned text". *(A live-API observation once cited here is omitted from the public edition; Q-51; ADR-081.)*
**Status:** VERIFIED (docs re-read today)
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/deprecations.md` (current table and the `POST /findSimilar` section); `03_A3` F22.
**Retrieved:** 2026-11-29T23:54:27Z
**Implication for the spec:**
- Find Similar stays a thin C1 path over the stored vector (D10). Its `score` is a cosine, unlike Search `auto`, which has no score (`11_B1` §4.1).
- Whether the reference returns near-copies of the input is undocumented, and result composition is not a contract. The clone excludes the source's cluster (D10; q_candidate 2), a design choice.
- B1 keeps `includeText` / `excludeText` as compatible, word-level hard filters (`11_B1` §5.1). H3 receives them inside the filter handle, never as a post-fusion check that could under-fill (D13).

**Outline delta:** CONFIRMS `11_B1` §4.3 and `03_A3` F22; EXTENDS `11_B1` (the deprecation of text filters is current as of 2026-11-29).

### F3 — RRF was introduced to fuse many full rankings; k = 60 was "near-optimal, but … not critical" in that setting

**Claim:** Cormack, Clarke and Büttcher define RRFscore(d) = Σ_r 1/(k + r(d)) over rankings that are each "a permutation on 1..|D|". "k = 60 was fixed during a pilot investigation and not altered during subsequent validation". "The constant k mitigates the impact of high rankings by outlier systems". The pilot fused 30 Wumpus configurations, and MAP varied from .2072 (k = 0) to .2147 (k = 80). RRF beat Condorcet Fuse, CombMNZ and the best individual run by 4–5% on average across the TREC runs.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf` (SIGIR'09), read in full.
**Retrieved:** 2026-11-29T23:51:35Z
**Implication for the spec:**
- RRF's robustness was shown fusing **many full-length** runs. Hybrid serving fuses **two to six truncated** lists of unequal length. Truncation turns "absent" into an implicit rank of ∞, which is the regime F4 finds sensitive.
- k sets how much agreement is worth (§1.4). That is a per-class knob and a scalar, which is allowed under HD-9 (Q-38 B15).

**Outline delta:** EXTENDS DI-125 (why k = 60 is a practice value, not a law).

### F4 — With two generators, a tuned convex combination of theoretically min-max-normalised scores beats RRF, is sample-efficient, and needs each candidate's missing score

**Claim:** Bruch, Gai and Ingber find "RRF to be sensitive to its parameters", "CC outperforms RRF in in-domain and out-of-domain settings", and CC is "sample efficient". Their mechanism points:
- The fusion is applied to the **union** of retrieved sets, and "when a document d in the union set is not present in one of the top-k sets … we compute its missing score".
- Normalisations that differ by a linear transform are rank-equivalent under a re-fitted α. TM2C2 uses the theoretical minimum (0 for BM25, −1 for cosine) and the per-query maximum, and "appears to be more robust".
- RRF "has as many parameters as there are retrieval functions to fuse". Tuned per-system k values "do not generalize well" out of domain. RRF "ignores the raw scores and discards information about their distribution".
- α converges with "less than 5% of the training data". "α ∈ [0.6, 0.8]" "consistently" improved results in their setting.
- Desiderata: monotonicity, homogeneity, boundedness, Lipschitz continuity.
- Their own caveat: findings for "three or more" retrievers are untested.

**Status:** VERIFIED (full text, v2 of 2023-05-04)
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/2210.11934` (Bruch et al., first posted 2022-10-21), read through §7.
**Retrieved:** 2026-11-29T23:51:35Z
**Implication for the spec:**
- **C0 uses RRF.** We fuse 2–6 heterogeneous generators. Some have no score (pinned, predicate scans) and some have no common scale (entity, geo). CC is untested for N > 2 and requires complete scores. RRF needs neither.
- **C1 upgrades the lexical + dense pair to CC** where a slice shows gain. Its preconditions are cheap only because our lexical and vector views are co-located with a shared ordinal space (`37_G3` D4), which makes missing-score completion a shard-local step (D3).
- Fitting α or k per class is scalar configuration tuning (Q-38 B15), not training (HD-9).

**Outline delta:** CONFIRMS `12_B4` F5; EXTENDS H3 (completion is the enabling mechanism for CC).

### F5 — Hybrid gains are largest out of domain, which is where off-the-shelf models sit on the open web

**Claim:** Chen et al. report that a deep retriever "is significantly deteriorated when the target domain is very different", that lexical models "are more robust across domains", and that a simple hybrid gains "an average of 20.4% relative" over the deep model and "9.54%" over the lexical model on three out-of-domain datasets. Kuzi et al. propose a hybrid for the recall stage and analyse "the complementary nature" of semantic and lexical retrieval (term overlap between their retrieved documents is "very low").
**Status:** VERIFIED (Chen: abstract; Kuzi: abstract and full text)
**Evidence class:** E4
**Evidence:** arXiv API `id_list=2201.10582,2010.01195`; `https://ar5iv.labs.arxiv.org/html/2010.01195`.
**Retrieved:** 2026-11-29T23:54:02Z; 2026-11-29T23:54:10Z
**Implication for the spec:** Our models are off-the-shelf (HD-9) and evaluated on web traffic they were not tuned for (Q-31). That is the out-of-domain regime, so the lexical generator stays in every baseline plan (INV-21), and the reserved lexical slots (D4) are a quality decision, not just a safety net.
**Outline delta:** CONFIRMS HD-3, `12_B4` D6.

### F6 — Engines converge on RRF with k = 60 and per-list weights; the RRF score scale depends on how many lists were fused

**Claim:**
- **Elasticsearch:** `rank_constant` "Defaults to 60", `rank_window_size` "Defaults to the size parameter". Ranks start "from 1", and "each child retriever carries an equal weight". Paginated RRF is consistent only "iff rank_window_size remains the same".
- **OpenSearch's `score-ranker-processor`:** `rank_constant` "Default is 60", with optional per-clause `weights` that sum to 1.0.
- **Vespa:** `reciprocal_rank(x, k)` with "default value 60.0", where "even the best input only gets 1.0 / 61". RRF runs in the global phase over the hits it reranks.
- **Azure AI Search** uses RRF "anytime there's more than one query execution". Its score's "upper limit is bounded by the number of queries being fused", and its semantic ranker runs "after RRF merging". Text recall defaults to `maxTextRecallSize` 1,000.
- **Qdrant** uses zero-based ranks with k "set to 2 by default" and weighted ranks.

**Status:** VERIFIED
**Evidence class:** E4 (engine docs)
**Evidence:** `https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion`; `https://docs.opensearch.org/latest/search-plugins/search-pipelines/score-ranker-processor/`; `https://docs.vespa.ai/en/ranking/phased-ranking.html`; `https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking`; `https://qdrant.tech/documentation/search/hybrid-queries/`.
**Retrieved:** 2026-11-29T23:52:25Z
**Implication for the spec:**
- k = 60 with 1-based ranks is the portable default. Qdrant's k = 2 with 0-based ranks is a different function, which shows that "RRF" alone under-specifies a contract. CT-H3-02 names k, the rank base and the weights.
- The fused score's scale changes with the number of lists. It is therefore never thresholded across plans, never compared across requests and never exposed (INV-H3-c).
- ES's pagination caveat is moot (Search has no pagination, `11_B1` D11), but the underlying point stands: the fused order is a function of the window sizes, so the window sizes are part of the versioned policy.

**Outline delta:** CONFIRMS DI-125; EXTENDS `12_B4` F5.

### F7 — Engines normalise scores per query over the returned set, and every scheme has a documented failure on short or skewed lists

**Claim:**
- **OpenSearch:** the normalisation processor runs "between the query and fetch phases" on the coordinating node with `min_max` (default), `l2` or `z_score`. With `arithmetic_mean`, "a document matching only one of the two clauses has its normalized score halved". `z_score` should be avoided "when a clause returns few results or contains an outlier", because documents below the mean collapse to 0.001. The three techniques "produce three different rankings from identical input".
- **Qdrant's DBSF** normalises each list by its mean ± 3σ, and "computes its normalization limits from each query's returned points". A "single dominant outlier in that top-k can skew normalization".
- **Weaviate's default `relativeScoreFusion`** min-max scales each list ("the highest value becomes 1, the lowest value becomes 0").
- **Vespa** computes the inputs "from each hit that global-phase will rerank" and only then applies `normalize_linear`. Every hit carries every rank feature because features are evaluated per hit on the content nodes.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://docs.opensearch.org/latest/search-plugins/search-pipelines/normalization-processor/`; Qdrant (as F6); `https://docs.weaviate.io/weaviate/concepts/search/hybrid-search`; Vespa (as F6).
**Retrieved:** 2026-11-29T23:52:25Z
**Implication for the spec:**
- Score fusion over **truncated lists with missing scores** penalises single-list items (OpenSearch's "halved"), and it is unstable on short lists. The completion requirement (D3) removes the missing scores. TM2C2's fixed lower bound removes the dependence on the list's minimum.
- Vespa's "every hit has every feature" is the engine form of score completion. We adopt it for the lexical + dense pair at C1 because our views are co-located.

**Outline delta:** EXTENDS `12_B4` F5 (why CC needs completion); CONFIRMS DI-125 ("never sum raw BM25 and cosine").

### F8 — Collapse keeps the top document per key; rescoring after collapse is reliable only when a key's documents are co-located; per-group caps exist in the phases

**Claim:**
- **Elasticsearch collapse** selects "only the top sorted document per collapse key". "The total number of distinct group is unknown". The field must be "single valued". For rescoring after collapse, "it is recommended to cluster documents sharing the same collapse field value on one shard", using the collapse value as the routing key.
- **Vespa `diversity`** guarantees "at least min-groups unique values" per phase, and caps candidates per group at "max-hits of the phase divided by min-groups", per node.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.elastic.co/docs/reference/elasticsearch/rest-apis/collapse-search-results`; `https://docs.vespa.ai/en/reference/schemas/schemas.html` (`diversity`).
**Retrieved:** 2026-11-29T23:52:25Z; 2026-11-29T23:53:37Z
**Implication for the spec:**
- Our shards are document-partitioned by `doc_key`, and a cluster's members can sit in different tiers (`23_D3` §7.4: secondaries at T2 cost whatever the canonical's tier). Collapse-key routing is therefore impossible, and the **broker** is the only place where collapse is complete. Shard-local tie collapse (by `cluster_id`) is an optimisation that saves k_s slots, not the mechanism (D6).
- Vespa's per-group cap is the shape of our site cap in the rerank window (D7).

**Outline delta:** CONFIRMS `23_D3` D6 (collapse at fusion); EXTENDS it (collapse-before-rank; why the broker owns it).

### F9 — Google's site-diversity rule is a display roll-up of "no more than two" per site, with subdomains rolled into the root except where relevant; the Public Suffix List draws the registrable boundary

**Claim:** Google announced on 2019-06-06 that "you usually won't see more than two listings from the same site in our top results", with exceptions where its systems judge more especially relevant (branded queries). Site diversity generally treats subdomains as part of the root domain, but treats them as separate sites when deemed relevant. A Google representative added that this does not involve ranking; it is a roll-up applied at display time. The Public Suffix List lists suffixes "under which Internet users can … directly register names". Its `PRIVATE DOMAINS` section includes hosting platforms such as `github.io` and `blogspot.com`.
**Status:** VERIFIED as reported (E6 secondary reports quoting first-party posts; the original posts were not fetched). The PSL was fetched directly.
**Evidence class:** E6 (site diversity) · E4 (PSL)
**Evidence:**
- `https://www.seroundtable.com/google-search-domain-diversity-update-27696.html`; `https://9to5google.com/2019/06/06/google-search-site-diversity/`.
- `https://searchengineland.com/google-search-update-aims-to-show-more-diverse-results-from-different-domain-names-317934` is **INACCESSIBLE** (HTTP 403 at 2026-11-29T23:54:52Z).
- `https://publicsuffix.org/` and `https://publicsuffix.org/list/public_suffix_list.dat` (lines 11247 and 16888 bound the private section).

**Retrieved:** 2026-11-29T23:54:58Z; 2026-11-29T23:58:18Z
**Implication for the spec:**
- A per-site cap belongs at the **display** cut (post-rerank), not in ranking. In fusion we only protect the **reranker's window** from one site (D7).
- `site_id` = eTLD+1 under the full PSL including the private section, so `alice.github.io` and `bob.github.io` are different sites. This key is distinct from `host_id`, which drives `excludeSourceDomain` (hostname, exact) and the domain filters.

**Outline delta:** EXTENDS the outline (same-site flooding has a different mechanism from duplicate flooding).

### F10 — Our analysis: in a cascade, fusion's job is admission into the reranker's window

**Claim:** Final order is H4's. What fusion decides irreversibly is which W keys the light reranker sees, because "a reranker cannot recover a first-stage miss" (DI-123). Fusion quality should therefore be measured as **window recall** (recall@W of fused keys against the system's post-rerank top-10 on labelled data, and against the union's relevant set). NDCG of the fused order matters only for the degraded paths: `rerank_fallback:fused` and `lite`'s 20-item light stage.
**Status:** n/a (design reasoning)
**Evidence class:** E5 (from DI-123, `41_H2` D6, `13_B2` D5, F1's "fetch_content from fuse")
**Evidence:** this note §1.3, §1.4.
**Retrieved:** n/a
**Implication for the spec:** the fusion slice metric is window recall per class (REQ-H3-21). Reserved generator slots (D4) directly maximise the window recall of each generator's top items.
**Outline delta:** EXTENDS `12_B4` eval slices (a fusion-specific metric).

### F11 — Our analysis: syndicated secondaries tie exactly in the dense list, so collapse must precede rank assignment

**Claim:** `23_D3` §7.4 indexes trusted cross-domain copies as secondaries whose "dense vector is the canonical's". G3 scores in integer arithmetic and breaks ties on `doc_key` (`37_G3` D9). An n-member cluster therefore occupies n consecutive dense ranks with identical scores. If ranks are assigned before collapse, every document below the cluster in the dense list loses n − 1 positions of RRF credit, and the cluster's survivor carries the credit of its best member only. Collapsing to `cluster_id` before rank assignment removes both effects. Applying the hard filters first keeps INV-D3-d: a domain-restricted query still finds the one secondary it allows.
**Status:** n/a (design reasoning)
**Evidence class:** E5 (from `23_D3` §7.4 and N-16; `37_G3` D3, D9)
**Evidence:** this note §6.3.
**Retrieved:** n/a
**Implication for the spec:** D6's order is required. Shards also collapse exact cluster ties locally to save k_s slots (a G3 delta), with over-fetch δ.
**Outline delta:** EXTENDS `23_D3` D6 ("collapse by `cluster_id` after hard filters" → "after filters and **before ranking**").

---

## 5. Design: hybrid fusion on one page

```
 H1 PlanTemplate (CT-062): generators[{gen, view, tiers, topN}], fusion (CT-H3-02), softPriors, hardFilters (verbatim)
        │
 H2 scatter (one RPC per shard, ≈47, shared by lexical + vector + filter-variant heaps; CT-H2-2 / CT-G3-03)
        │   shard: filters in-scan (G4 handle) · deny check before shard top-k (CT-071) · exact cluster ties collapsed
        │          → per (generator, tier): top k_s by (score, doc_key)        [+ class generators: KE @K_R, geo, live, view d]
        ▼
 ┌──────────────────────────── H3 Fuse (composite node, ≈ 0.1–0.3 ms) ───────────────────────────────┐
 │ 1 MERGE    per generator: k-way merge of shard lists across touched tiers by comparable score    │
 │            → exact per-generator top-N (DI-126 conditions)        [non-comparable: per-tier lists] │
 │ 2 ELIGIBLE HardFilter re-check (metadata of R) · DenyFilter (E ≥ E_min) — before any rank or cut │
 │ 3 KEY      item → CollapseKey: entity_id (represents) | cluster_id | doc_key; dedup per list,     │
 │            keep best rank, RENUMBER ranks 1..n                                                    │
 │ 4 FUSE     wrrf: fused_fx = Σ w_g·⌊2³²/(k+r_g)⌋  (C1: cc(lex,dense) on completed scores → 1 list) │
 │            union mode (QC-06): set, ordered by best rank for verification priority                │
 │ 5 ELECT    representative per key: best member fused score → canonical → doc_key                 │
 │ 6 BANDS    0 pinned (live render, KE claim) · 1 containment (exact literal) · 2 rest              │
 │ 7 WINDOW   reserved q_g per baseline generator, then fill to W by (band, fused_fx, best rank,     │
 │            doc_key) · site cap ⌈W/4⌉ inside the window (overflow → backfill)                      │
 │ 8 EMIT     FusedCandidateList: W window + backfill to out_len · per_gen provenance · stats        │
 └────────────────────────────────────────────────────────────────────────────────────────────────────┘
        ▼
 H2: content reads × W by obs_id ▶ H4 light W → heavy 15 (within bands) ▶ H5 hydrate ▶ deny re-check
                                       └─ fallback order = fused order (rerank_fallback:fused)
 Find Similar (QC-12): GetVector(seed) ─▶ dense-only scatter (doc vectors, all tiers) ─▶ steps 1–3, 5 ─▶ score = cosine
```

```mermaid
flowchart LR
  P[PlanTemplate] --> S[scatter: lexical + dense + variants]
  P --> G[class generators: KE, geo, live, view d]
  S --> M[1 merge per generator]
  G --> M
  M --> E[2 hard filter + deny]
  E --> K[3 collapse keys + renumber]
  K --> F[4 wRRF or CC→wRRF or union]
  F --> R[5 elect representative]
  R --> B[6 bands]
  B --> W[7 window: reserved slots, fill, site cap]
  W --> O[8 FusedCandidateList]
  O --> H4[H4 rerank within bands]
```

**Per-class fusion policies (PROPOSED starting values; H1 authors them in CT-062, K1 gates them; counts from `12_B4` unless marked).**

| Class | Generators (global n_g) | fn · k · weights | Reserved q_g in W | W (light depth + δ) | Bands · collapse · site cap |
|---|---|---|---|---|---|
| `lite` (any class) | lexical 50 + dense 100, T0+T1 (T2 on UNDERFILL) | wrrf · 60 · 1 / 1 | lex 5, dense 5 | 20 + 2 | entity, cluster · cap on |
| QC-01 navigational | lexical (title/URL/anchor) 100, dense 100, host lookup 5 | wrrf · 60 · lex 1, dense 0.5, host 1 | host 1, lex 5 | 30 + 3 | cluster · **cap off** |
| QC-02 exact identifier | lexical phrase 200, dense 50, fresh | wrrf · 60 · lex 1, dense 0.5 | — | 50 + 5 | **band 1** = verified containment · cluster · cap on |
| QC-03 factual | passage lexical 200, passage dense 200, KE claim | wrrf · 60 · 1 / 1 | lex 10, dense 10 | 50 + 5 | **band 0** = KE claim · cluster · cap on |
| QC-04 long-tail descriptive | dense 300, lexical 100 | wrrf · 60 · dense 1, lex 0.6 (C1: cc, α fitted) | lex 10, dense 15 | 100 + 10 | cluster · cap on |
| QC-05 entity lookup | entity alias 50, entity vector 50, base 100 + 100 | wrrf · 60 · alias 1, ent-vec 1, base 0.7 | alias 5 | 50 + 5 | **entity** + cluster · **cap off** |
| QC-06 enumeration | KE predicate (all), entity vector 1,000, base 300 per sub-query | **union** | — | n/a (verification queue) | entity · no rank fusion |
| QC-07 recency | base 100 + 100, **fresh window 200** (D9) | wrrf · 60 · base 1, fresh 1 | fresh 10 | 50 + 5 | cluster (news-heavy) · cap on |
| QC-08 live state | live render, base 50 | wrrf · 60 | — | 20 + 2 | **band 0** = render · cap on |
| QC-09 code / docs | code lexical 200, dense 200 | wrrf · 60 · 1 / 1 (C1: cc) | lex 15, dense 15 | 100 + 10 | cluster · cap off when `site:` or ≤ 3 sites |
| QC-10 entity discovery | entity vector 300, KE predicates (as filters), base 200 | wrrf · 60 · ent-vec 1, base 0.7 | ent-vec 10 | 50 + 5 | entity + cluster · cap off |
| QC-12 similarity | stored-vector kNN 200 | identity (no fusion) | — | — | cluster; source exclusions (D10) |
| QC-13 filter-heavy | base 200 + 200 under G3/G4 filter strategies | wrrf · 60 · 1 / 1 | lex 10, dense 10 | 50 + 5 | cluster · cap per request |
| QC-14 historical | the decorated class | as decorated | as decorated | as decorated | collapse on R's clusters, then version lookup ≤ t |

**Union under small classification margin** (`12_B4` D3): the plan takes both classes' generators within `fanOutCap`. Fusion weights are the element-wise **max** of the two policies, reserved slots the **union**, and bands are applied only if both classes declare them (a containment band forced by a misclassified QC-02 would hide good results).

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 Why two levels: score where comparable, rank where not

**Mechanism.** DI-126 gives the conditions for an exact distributed top-k:
- disjoint, complete shards;
- exact local top-k;
- one globally comparable score with common statistics;
- a deterministic tie-breaker;
- eligibility applied before the local cap.

Within one generator, our shards meet them:
- shards are document-partitioned and tiers are mutually exclusive (INV-17);
- G3 returns calibrated stage-C scores on one scale per space (`37_G3` D3), and G1 does the same if it uses release-global statistics;
- ties break on `doc_key`;
- filters and deny run before the shard cut (`37_G3` D5, D10).

Merging by score is therefore exact relative to each shard's own answer. ANN is approximate inside the shard, but that approximation is G3's recall, measured separately (`37_G3` D8). Across generators, the scores are on different scales: BM25 is unbounded with infimum 0, cosine lies in [−1, 1], entity-alias scores belong to F5, and listings and live renders have no score. Rank fusion needs nothing from them except an order.

**Why ask every tier for the full K.** Value tiers are mutually exclusive, so the global dense top-300 could in principle come entirely from T2. Exactness across tiers needs K = 300 per tier, which costs k_s = 24 per T2 shard instead of ≈ 12. Each shard already over-fetches k′ ≥ 50 in stage C (`37_G3` §1.3), so the marginal cost is serialisation only. A tier prior ("ask T2 for fewer") would make the answer depend on a guess. Tier value is a feature for H4, not a fusion weight.

**Invariant.** INV-11 (every list from R), INV-17 (one tier per document, so no cross-tier duplicate `doc_key`), INV-H3-a (determinism).

**Decision.** D1.

### 6.2 RRF, k and the window: why reserved slots

**Mechanism.** §1.4 shows that k = 60 makes agreement dominate. That is desirable when both lists are informative (descriptive queries, F5). It is harmful when one list holds the only exact evidence (rare literals, `12_B4` F4). Two knobs exist:
- **k and the weights.** These are scalar and fittable per class (B15), but Bruch shows tuned per-system k generalises poorly across domains (F4), and our classes are coarse.
- **Window composition.** Guarantee the top q_g of each baseline generator a place in the W window, then fill the rest by fused score.

The second knob does not depend on score scales or on k. It directly bounds the worst case: a generator's top q items always reach the cross-encoder, which reads the content and decides (F10).

**Cost.** Reserved slots displace the lowest fused items, which are by definition the least supported. At W = 55 with q = 10 + 15, at most 25 slots are reserved, and in practice most of them are already in the window (the generators' top items usually rank high in fusion), so the displacement is small. K1 reports how many reserved items the final top-10 actually contains, per class. If a generator's reserved items never reach the top-10 on a slice, its q is lowered.

**Invariant.** INV-21: the baseline generators are present *and* represented in the window. INV-20 is untouched (no constraint relaxed).

**Decision.** D2, D4.

### 6.3 Collapse before rank: identity, entity, cluster

**Mechanism.** Three duplicate sources reach fusion:
1. **The same `doc_key` from several generators or passages.** T0 passage hits are already MaxP-aggregated per `doc_key` at the shard (`36_G2` D4, REQ-G2-12). The lexical and dense lists then name the same `doc_key`, and RRF over keys simply accumulates both ranks. That is the point of fusion, not a duplicate.
2. **A document and the entity it represents.** The QC-05 entity generators return entity ids. The base generators return the profile URL and the entity page. All three are one result (`11_B1` D13). Collapsing on `represents` links merges their credit. Mentions are not merged, because they are different results about the entity.
3. **Near-duplicate clusters.** A syndicated story with n indexed trusted copies produces n equal dense scores (F11) and n nearly equal BM25 scores. Without collapse-before-rank:
   - the cluster takes n window slots;
   - every document below it in the dense list is pushed down n − 1 ranks.

   With it, the cluster is one key at its best rank in each list, and the ranks below are renumbered.

**The representative.** The representative is the member with the highest member-level fused score (its own ranks), then the canonical, then the lowest `doc_key`. Two consequences:
- Under a domain filter that excludes the canonical, the eligible secondary is the only member left, so it wins.
- Without filters, the canonical usually wins, because ties break toward it. That keeps the canonical URL as the stable public `id` (`23_D3` §7.3).

`members_seen` is reported, and the `extended` profile may expose alternates (OQ-D3-6).

**Placement.** Collapse is complete only at the broker, because members sit on different shards and tiers (F8). Shards collapse exact cluster ties locally before the k_s cut to save slots, a G3 delta. The over-fetch δ already in G3 for suppression (≥ 5) covers it.

**Invariant.**
- INV-D3-d: filters run before collapse, so collapse never hides the only eligible member and never returns an ineligible one.
- INV-H3-b: one result key per returned item.
- INV-11: `cluster_id` and links come from R's metadata view, not from the live D3 table, so a re-cluster during the request cannot tear it.

**Decision.** D5, D6.

### 6.4 Same-site crowding in the window

**Mechanism.** Same-site flooding is not duplication. Ten pages of one documentation site can all be relevant. The harm is that one site can crowd the reranker's 50 slots and starve other sites' evidence. The Vespa-style remedy caps per-group candidates per phase (F8). Google applies its "≤ 2 per site" at display, explicitly "not … ranking" (F9).

**Our split:**
- **H3 caps the window.** At most c = ⌈W/4⌉ keys per `site_id` (13 at W = 50). The overflow is not dropped. It moves to the backfill after the window, still in fused order, and is available to H4 for backfill and to the fallback order.
- **A display cap is a separate post-rerank policy.** It is `SiteCrowd(m)`, executed by H4 after the heavy stage. It defaults to **off** in `compat`, because Exa's behaviour is unknown (OQ-027-like; q_candidate 1).

**When the cap is off.**
- QC-01, where the site *is* the answer.
- Entity-backed categories, where all `people` results may be on one host.
- Requests whose `includeDomains` resolve to ≤ 3 sites.
- A `site:` soft literal.
- QC-09 when the query names a documentation site.

**Keys.** `site_id` is eTLD+1 under the PSL with its private section (F9). It is distinct from `host_id`, which drives `excludeSourceDomain` (hostname-exact, `11_B1` §4.3) and domain filters (G4).

**Invariant.** INV-20: the cap is never applied to a site the request explicitly restricted to. INV-H3-b holds unchanged, since the cap demotes and never deletes.

**Decision.** D7.

### 6.5 Soft priors become extra lists, not multipliers

**Mechanism.** H1 turns inferred constraints into soft priors or added generators, never filters (`40_H1` D5). A multiplicative boost on an RRF score has no meaning, because the scale depends on the number of lists (F6). A boost on raw scores re-creates the calibration problem RRF was chosen to avoid.

**The rule.** A soft prior is expressed as an **extra ranked list** over the same views, restricted to the prior. Examples:
- QC-07's "fresh window": documents first observed within W_t, on the observation or publication clock as H1's facet names (INV-7);
- an inferred source type;
- an inferred region.

The list is fused with a weight.

**Cost: one shard pass, several heaps.** The shard's scan maintains one heap per (view, filter-variant) (CT-H2-2 "top-n per view"). The fresh-window heap tests a per-ordinal timestamp column already present for date filters (G4). It costs no extra RPC and no extra scan. One cost is real: WAND/block-max pruning must use the **minimum** of the heaps' thresholds, so pruning is weaker while a small variant heap fills. This is a G1 requirement (§2) and a measured line (`cpu_ms_shard_*` lexical share).

**Invariant.** INV-20 (an inferred constraint never removes a candidate), INV-7 (the prior names its clock).

**Decision.** D9.

### 6.6 Score completion and CC (the C1 upgrade)

**Mechanism.** CC requires both scores for every union item (F4, F7). Our lexical and vector views share a shard and an ordinal space (`37_G3` D4). After the shard computes its local lexical top-k_s and dense top-k_s, it completes the missing score for its local union (≈ 18 + 40 items on a T0 shard for QC-04):
- **BM25 for a dense-only hit:** seek each query term's posting iterator to the ordinal. That is about 8 terms × 40 docs ≈ 320 skip-list seeks, or tens of microseconds.
- **Dense score for a lexical-only hit:** gather the code through G3's position map. T0 rescores with int8 from RAM. T1/T2 would need one NVMe read each (12–19 per shard-query against a budget of 50, i.e. +24–38%), so T1/T2 complete with the full 1024-bit code score from RAM instead. That is a declared, slightly coarser feature, which never decides a returned candidate alone (INV-25 holds because the reranker scores every returned item).

The broker then computes TM2C2: φ_lex = s/M_lex with infimum 0, φ_dense = (s + 1)/(M_dense + 1) with infimum −1, where M is the union's maximum. The fused score is α·φ_dense + (1 − α)·φ_lex, with α fitted per class (B15) and starting at 0.7 inside Bruch's 0.6–0.8 range. CC produces **one** list, which then enters weighted RRF with the class's other generators. That keeps the N > 2 case on RRF, as F4's caveat requires.

**Preconditions:**
1. G1 provides release-global statistics. Otherwise φ_lex is not comparable across tiers.
2. α is tied to `(space_id, lexical scoring version)`. Any model or analyser change invalidates it and sends the class back to RRF until re-fitted (FS-20 discipline).

**Invariant.** INV-H3-a; INV-25; INV-11 (completion reads the same segment's views).

**Decision.** D3.

### 6.7 Determinism and partial arrival

**Mechanism.** H2 hedges shard RPCs, and G3 guarantees bit-identical answers across replicas (`37_G3` D9). Fusion must not reintroduce non-determinism. Floating-point sums depend on addition order, and lists arrive in any order. Fixed-point terms ⌊2³²/(k + r)⌋ times u16 weights, summed in u64, are exact and order-independent. The sort key ends in `doc_key` (REQ-B1-13).

**Partial arrival.** A late shard's items are simply absent. Ranks are computed over what arrived, so the result is deterministic given the arrived set. The arrived set is recorded (coverage per generator, CT-H3-01), and H2 discloses it (`shard_timeout`). A replay with the same set reproduces the order exactly (REQ-H2-23).

**Invariant.** INV-H3-a, INV-8 (partiality disclosed), INV-5 (per-item provenance).

**Decision.** D12.

---

## 7. Decisions

### D1 — Two-level fusion: by score inside a generator (exact across shards and tiers), by rank across generators

**Decision:**
- Each generator's shard lists are k-way merged by score across every touched tier into an exact top-N.
- Each touched tier is asked for the generator's full global budget K, with k_s from G3's binomial rule.
- Lists whose scores are not comparable across tiers are fused as **separate** RRF inputs per tier. Today that means G1 without global statistics, or any generator declaring `scores_comparable < release_global`.

**Evidence class:** E5 on E4 (DI-126; F6, F7; `37_G3` D3)
**Options considered:**
- (a) rank-fuse every shard list directly;
- (b) score-merge inside a generator, rank-fuse across (chosen);
- (c) score-merge everything after normalisation;
- (d) a tier prior that asks lower tiers for fewer items.

**Why not the others:**
- (a) treats 55 shard lists as 55 "systems" and inflates the weight of generators with more shards.
- (c) has no common scale across generators (F7).
- (d) makes recall depend on a guess, for little saving (§6.1).

**Invariant:** INV-11, INV-17, INV-H3-a.
**Failure mode:** G1 ships per-tier statistics silently, so T2 BM25 scores are inflated by smaller document frequencies and T2 floods the lexical list. *Mitigation:* `scores_comparable` is declared per generator and checked against the manifest's statistics id. A per-tier score-distribution monitor alarms on drift (K2).

### D2 — Weighted RRF in fixed point is the C0 cross-generator function

**Decision:**
- fused_fx = Σ_g w_g · ⌊2³²/(k + r_g)⌋, with w_g in 1/256 units and the sum in u64;
- r_g is the 1-based rank among eligible, collapsed keys of list g; a key absent from g contributes 0;
- k = 60 by default; k and w_g are per class in CT-H3-02 and fitted as scalars under K1 gates (Q-38 B15);
- the fused score is internal only.

**Evidence class:** E4 (F3, F6), E1 lens (F1), E5
**Options considered:**
- (a) RRF, equal weights, k = 60;
- (b) weighted RRF per class (chosen);
- (c) CC everywhere;
- (d) DBSF or z-score normalised sums;
- (e) a learned merger (a gradient-boosted model over generator features);
- (f) no fusion: send the whole union to the reranker.

**Why not the others:**
- (a) cannot express QC-04's dense weighting or QC-01's lexical weighting.
- (c) is untested beyond two generators and needs complete scores (F4), so it becomes the C1 pair upgrade (D3).
- (d) is unstable on short lists and outliers, by the engines' own documentation (F7).
- (e) is training, which HD-9 excludes.
- (f) costs ≈ 400 content reads and cross-encoder pairs per execution instead of 55: 7× the light stage's GPU and content reads.

**Invariant:** INV-H3-a, INV-H3-c.
**Failure mode:** a class's weights over-fit the eval mix. *Mitigation:* per-slice and worst-slice gating (REQ-B4-12; Q-38 B16), plus reserved slots (D4) that bound the damage of any weight.

### D3 — CC on shard-completed scores for the lexical + dense pair, at C1, per class behind a slice gate

**Decision:**
- Shards complete missing scores for their local union (§6.6).
- The broker computes TM2C2 with α per class, tied to `(space_id, lexical scoring version)`.
- The CC list replaces the lexical and dense lists as **one** RRF input.
- It is enabled per class only when its K1 slice shows a window-recall or post-rerank gain at a gated confidence. Expected first: QC-04 and QC-09, per F4's in-domain and out-of-domain results.

**Evidence class:** E4 (F4, F7), E5
**Options considered:**
- (a) never (RRF only);
- (b) CC with missing scores set to 0 or the list minimum;
- (c) CC with completion (chosen);
- (d) CC with completion from NVMe int8 in every tier.

**Why not the others:**
- (a) forgoes a measured gain.
- (b) penalises single-list items (OpenSearch's "halved", F7).
- (d) adds 24–38% NVMe reads in T1/T2 for a feature that is reranked anyway.

**Invariant:** INV-25, INV-11, INV-H3-a.
**Failure mode:** an encoder or analyser change shifts the score scales and α silently mis-weights. *Mitigation:* α is keyed to the space and scoring version, and on mismatch the plan falls back to D2 with a logged reason.

### D4 — Candidate budgets: per-class generator budgets, a window of light depth + δ, reserved generator slots, a backfill tail, an underfill trigger

**Decision:**
- **Budgets.** Generator budgets n_g per class (§5 table) are a contract between H1 and H3. Per-tier K = n_g (D1).
- **Window.** W = light-rerank depth × 1.1 (at least depth + 2): 55 on `auto`, 22 on `lite`, 110 on QC-04 and QC-09.
- **Composition.** First take each baseline generator's top q_g keys, in fused order, deduplicated. Then fill to W by the sort key. Then apply the site cap.
- **Backfill.** `out_len` = 2W provides backfill for H4 (content unavailable, a deny hit at hydration) and the fallback order.
- **Underfill.** UNDERFILL is raised when fewer than depth distinct keys survive eligibility and collapse. It triggers H1's contingency: T2 on `lite`, widened filter budget on QC-13.

**Evidence class:** E5 (§1.2–§1.4; DI-123; `13_B2` D5)
**Options considered:**
- (a) a fixed union cap;
- (b) a window by fused score only;
- (c) a window with reserved slots (chosen);
- (d) an interleaved round-robin across generators.

**Why not the others:**
- (a) ignores the reranker's real depth.
- (b) can exclude a generator's best evidence under any k (§1.4).
- (d) ignores agreement, which is RRF's strength on descriptive queries (F3, F5).

**Invariant:** INV-21 (the baseline represented), INV-20.
**Failure mode:** reserved slots fill the window with one generator's noise on a class where that generator is weak. *Mitigation:* K1 measures the reserved items' share of the final top-10 per class and lowers q_g accordingly. The q_g are policy, versioned and gated.

### D5 — Result keys: `doc_key`; an entity representation collapses to `entity_id`; mentions never collapse

**Decision:**
- An item's collapse key is the entity id when R's entity-link view marks the document as `represents` that entity: the entity page, or the primary profile or homepage that the vertical pipeline linked.
- The representative is chosen by class. On entity-backed plans (`category` company/people, QC-05, QC-10), the entity-backed result shape wins: `url` = the external profile, `id` = the entity URL (`11_B1` D13; `03_A3` F11). Otherwise the web document wins, with `entities[]` attached by H5.
- Merges resolve at `K_R` to the survivor (INV-9).

**Evidence class:** E2 (`03_A3` F11; `11_B1` D13), E5
**Options considered:**
- (a) `doc_key` only;
- (b) collapse on any entity link;
- (c) collapse on `represents` only (chosen).

**Why not the others:**
- (a) returns a person's profile and their entity page as two results.
- (b) collapses every article mentioning a company into the company.

**Invariant:** INV-H3-b, INV-9, INV-11.
**Failure mode:** a wrong `represents` link (for example a fan page linked as primary) merges two results. *Mitigation:* link type and confidence come from the vertical pipeline (F3) with lineage (INV-5), and K1's entity slice counts merges per query.

### D6 — Near-duplicate collapse: after eligibility, before rank assignment, at the broker; shards collapse exact ties

**Decision:**
- Order inside `Fuse`: merge → hard filter + deny → collapse keys with per-list dedup and renumbering → fuse → elect a representative (best member fused score → canonical → `doc_key`).
- `cluster_id` comes from R's metadata view.
- Shards collapse exact dense ties by `cluster_id` before the k_s cut, with δ over-fetch.

**Evidence class:** E4 (F8), E5 (F11; `23_D3` §7.4)
**Options considered:**
- (a) collapse after fusion (`23_D3` D6 as written);
- (b) collapse before fusion (chosen);
- (c) collapse-key routing so that clusters co-locate (ES's advice, F8);
- (d) no vectors for secondaries.

**Why not the others:**
- (a) lets an n-copy cluster consume n − 1 dense ranks of every document below it (F11).
- (c) is impossible when members span tiers, and it fights document partitioning for every other view.
- (d) breaks domain-restricted dense recall for syndicators (INV-D3-d).

**Invariant:** INV-D3-d, INV-H3-b, INV-11.
**Failure mode:** a giant cluster from an extractor regression (`23_D3` FD-1) collapses unrelated pages into one key, and results vanish. *Mitigation:* clusters are canonical-anchored stars with growth caps (D3's side). H3 also refuses to collapse a key whose `members_seen` exceeds 100 in one execution, emits a `cluster_suspect` span and alarms K2.

### D7 — Same-site: a soft cap inside the rerank window in H3; display crowding is an optional H4 post-stage, off in `compat`

**Decision:**
- Window cap c = ⌈W/4⌉ per `site_id` (eTLD+1 under the PSL, private section included); the overflow goes to the backfill.
- The cap is off for QC-01, for entity-backed categories, for ≤ 3-site `includeDomains`, for a `site:` literal and for docs-site QC-09.
- `SiteCrowd(m)` is defined here and executed by H4 after the heavy rerank, default off.

**Evidence class:** E6 (F9), E4 (F8, PSL), E5
**Options considered:**
- (a) no site handling;
- (b) a hard display cap of 2 (Google-like);
- (c) a soft window cap plus an optional display policy (chosen).

**Why not the others:**
- (a) lets one site starve the reranker.
- (b) changes what agents receive on fidelity-unknown behaviour, and it is wrong for docs-site queries.

**Invariant:** INV-20 (never capped against an explicit restriction), INV-H3-b.
**Failure mode:** the cap demotes the only relevant site on a vague query. *Mitigation:* demotion, never deletion. The backfill reaches H4 when the window under-fills. K1's per-class slice reports cap-overflow items that later win.

### D8 — Bands: pinned (0), containment (1), the rest (2); H4 reorders only within a band

**Decision:**
- **Band 0** holds deterministic sources: a QC-08 live render and a QC-03 KE claim with provenance. They are pinned and bypass rerank.
- **Band 1** holds keys whose stored text verifiably contains the request's exact literal: QC-02 identifiers, and quoted soft literals when H1 marks them. Containment is checked on the hydrated observation by H5 before the response, and a failure demotes the key to band 2.
- **Band 2** holds the rest.
- When band 1 is empty on a class that declared it, the response carries `RESTRICTIONS_RELAXED` (CT-063).

**Evidence class:** E5 (`12_B4` routing table QC-02/03/08; D9 failure ordering)
**Options considered:**
- (a) express pins as huge weights;
- (b) bands (chosen);
- (c) post-rerank injection.

**Why not the others:**
- (a) depends on the score scale and breaks under RRF's bounded scores.
- (c) hides pins from the rerank window's accounting and from the fallback order.

**Invariant:** INV-8 (relaxation disclosed), `12_B4` D9 (for wrong-first classes, a known violation is never returned without a notice).
**Failure mode:** a misclassified QC-02 puts a spurious literal into band 1. *Mitigation:* bands apply under a small classification margin only if both classes declare them (§5), and band 1 needs verified containment, not a lexical match alone.

### D9 — Soft priors are extra ranked lists from the same shard pass, never multiplicative boosts

**Decision:** A soft prior (time window, source type, region, language preference) becomes a filter-variant heap in the same shard RPC and an extra weighted RRF input. The time window names its clock (INV-7). G1 supports several heaps per scan (§2).
**Evidence class:** E5 (F6: the scale is not comparable; `40_H1` D5)
**Options considered:**
- (a) multiply scores;
- (b) add a feature for H4 only;
- (c) an extra list (chosen) and the feature for H4 too.

**Why not the others:**
- (a) is meaningless on RRF and recalibration-prone on raw scores.
- (b) alone cannot bring a fresh item into the window if the base lists missed it.

**Invariant:** INV-20, INV-7.
**Failure mode:** weaker pruning from the minimum WAND threshold raises lexical CPU. *Mitigation:* at most 2 variant heaps per plan (policy lint), and the lexical CPU line split out (REQ-G3-27's pattern).

### D10 — Find Similar is a dense-only plan over stored doc vectors with source exclusions and cosine scores

**Decision:**
- **Seed.** `GetVector(doc_key)` on the owning shard (CT-G3-06). When the source is not stored, or not servable, the request takes B1's live-fetch → embed path through C6, without disclosing why (per-item non-disclosure).
- **Search.** Doc vectors only (T0 slot 0; REQ-G2-12) in every tier, K = `numResults` × 2 + 10. Filters are pushed down.
- **Exclusions.** The source `doc_key`, members of the source's cluster (PROPOSED), and with `excludeSourceDomain` every result whose `host_id` equals the source's (hostname-exact, a design choice; Q-51; ADR-081).
- **Collapse.** Collapse keys as in D5 and D6.
- **No reranker at C1.** `score` = calibrated stage-C cosine.
- The same plan serves QC-12 inside Search and Websets "more like these" (multi-seed: one list per seed, then RRF).

**Evidence class:** E2 (F2; `11_B1` §4.3), E5
**Options considered:**
- (a) Exa's migration (describe the page, then QC-04);
- (b) stored-vector kNN (chosen);
- (c) kNN plus a light rerank on the source's title.

**Why not the others:**
- (a) costs an LLM or summary call and loses the vector's similarity semantics.
- (c) adds ≈ 40 ms for unmeasured gain, with no query text to rerank against. K1 may enable it later.

**Invariant:** INV-4 (suppressed sources are never revealed; suppressed results are never returned), INV-H3-c (score = cosine, never RRF), INV-11.
**Failure mode:** the source's own copies (for example a mobile copy) fill the results. *Mitigation:* cluster exclusion. This is a fidelity divergence (q_candidate 2).

### D11 — Union mode for enumeration: a set with verification priority, never a ranking claim

**Decision:** On QC-06, the generator lists are unioned under entity collapse with no fused score. Items are ordered by (best generator rank, then `entity_id`) only to prioritise I3's per-candidate verification budget. The output carries `exhaustive: false` unless the KE predicate scan declared completeness over a declared scope (INV-15). Synchronous Search returns `RESULTS_NOT_EXHAUSTIVE` (INV-22).
**Evidence class:** E4 via `12_B4` F4, F7 (LIMIT: no single vector expresses a set), E5
**Options considered:** (a) RRF the enumeration; (b) union (chosen).
**Why not the others:** (a) silently truncates a set to a window.
**Invariant:** INV-22, INV-15.
**Failure mode:** a caller reads the top-k as "all". *Mitigation:* the notice and documented semantics (`12_B4` D5).

### D12 — Determinism and explainability: fixed point, a total sort key, recorded arrival, an explain record

**Decision:**
- Integer arithmetic throughout (D2).
- Sort key `(band, fused_fx desc, min rank asc, rep doc_key asc)`.
- Each generator records the shards that arrived.
- Every drop or demotion writes a CT-H3-05 record into the request's span. These records are kept under H2's tail-sampling and replay rules, and suppressed items are never named outside the tenant-safe trace.

**Evidence class:** E5 (REQ-B1-13; `41_H2` D12; F6's window-size caveat)
**Options considered:** (a) floats with a canonical order; (b) fixed point (chosen).
**Why not the others:** (a) is fragile across languages and instruction sets, and fixed point costs nothing.
**Invariant:** INV-H3-a, INV-5, INV-8.
**Failure mode:** policy versions drift between replicas during a router release. *Mitigation:* the policy is part of `RouterRelease` in M, bound per request (`40_H1` D1).

### D13 — Hard filters are pushed into every generator; a generator that cannot evaluate one is post-filtered before ranking or refused

**Decision:**
- Every generator receives the verbatim hard-filter set. Domains, dates, `includeText`/`excludeText` (word-level, via G1 postings), language and `moderation` (C1) are all evaluated in-scan through G4's handle.
- A generator that cannot evaluate a filter (for example a geo listing with a published-date filter) has its list post-filtered at the broker on R's metadata **before** rank assignment, with over-fetch.
- When the category matrix forbids the combination, B1's 400 is returned upstream (REQ-B1-36).
- H2's `HardFilter` re-check runs on every merged list.

**Evidence class:** E2 (`11_B1` §4.1; F2), E5
**Options considered:** (a) filter after fusion; (b) push down plus a pre-rank re-check (chosen).
**Why not the others:** (a) under-fills windows and makes ranks depend on ineligible items.
**Invariant:** INV-20 (zero violations, S-QC13), INV-D3-d.
**Failure mode:** an in-scan text filter is approximate (word-level by contract) and the agent expected phrase-exact. *Mitigation:* Exa's own documented semantics ("check the returned text", F2). The `extended` profile may report the filter mode.

---

## 8. Trade-offs and alternatives (compared by mechanism)

| Concern | Our choice | Alternatives (mechanism) | Exa's approach (labelled) |
|---|---|---|---|
| Cross-generator fusion | weighted RRF, fixed point, k = 60 default | CC/TM2C2 (needs complete, comparable scores; best with two lists, F4); DBSF (3σ per list; outlier-sensitive, F7); min-max relative-score fusion (Weaviate default; list-minimum-dependent); learned merger (training, excluded by HD-9) | **DISCLOSED** (Canon demo, 2026-04-17): RRF k = 60 over dense 50 + sparse 30 (F1) |
| Where normalisation happens | none for RRF; at C1 CC over shard-completed scores | per-query normalisation over the returned set at the coordinator (OpenSearch, F7); per-hit features plus a global phase (Vespa, F7) | UNKNOWN |
| Missing scores | completed at the shard (C1) | treat as 0 (OpenSearch halving); list minimum | UNKNOWN |
| Collapse | collapse-before-rank at the broker; shard tie-collapse | top doc per key after ranking (ES collapse, F8); routing by collapse key (ES advice); per-phase group caps (Vespa diversity, F8) | UNKNOWN (OQ-027) |
| Same-site | window cap; display cap optional, off | Google display roll-up ≤ 2 per site (E6, F9); no handling | UNKNOWN |
| Generator budgets | per class, exact across tiers; reserved window slots | equal fixed k per retriever (Azure 50 text / k vector, F6); `rank_window_size` = size (ES default) | DISCLOSED: asymmetric 50/30 in the demo; ~50 → 10 rerank (04_A4 F3) |
| Physical separation | co-located lexical + vector (shared fan-out, completion possible) | separate fleets (more RPCs, no completion; `37_G3` D4) | DISCLOSED: separate dedicated indexes fused at query time for verticals (01_A7 F10) — we match that for view (d) |
| Find Similar | stored-vector kNN + cluster exclusion | Exa's migration advice (describe the page, then search, F2) | DOCUMENTED: deprecated, scores, hostname exclusion (F2) |

**Build vs buy (Q-7, for X3).**
- Every compared engine implements RRF and a collapse primitive. None documents collapse-before-rank across tiers with filter-first ordering, or reserved generator slots.
- Engines that compute all features per hit (Vespa) make D3 natural. Engines that fuse separately-executed sub-queries at a coordinator (ES retrievers, OpenSearch hybrid, Qdrant prefetch, Azure) need an explicit completion pass.
- The fusion operator is ≈ 300 lines of pure code over CT-H3-01 lists, so it is built whatever engine X3 picks for the indexes.

---

## 9. Failure modes and drills

| # | Drill (inject) | Naive system shows | Detect | Design response | Invariant |
|---|---|---|---|---|---|
| 1 | Rare identifier only lexical finds, at lexical rank 3; 70 docs appear in both lists' top 60 | identifier at fused rank ≈ 70, outside a 55-slot window | window-recall slice QC-02/QC-05; reserved-slot hit rate | band 1 (verified containment) on QC-02; reserved lexical slots on others (D4, D8) | INV-21 |
| 2 | A wire story syndicated to 20 trusted hosts | 21 identical dense scores take 21 window slots; others pushed down 20 ranks | duplicate ratio in top-10; `members_seen` | collapse before rank; canonical representative; alternates count (D6) | INV-D3-d, INV-H3-b |
| 3 | `includeDomains: [syndicator.com]` on the same story | collapse returns the canonical (excluded) or drops the only eligible copy | S-QC13 violations; drill fixture | filter first; the secondary is the only member, so it is elected (D6, D13) | INV-D3-d, INV-20 |
| 4 | A person's profile and entity page both rank | the same person twice | duplicate-entity counter | `represents` collapse (D5) | INV-H3-b |
| 5 | The dense generator times out (encoder down) | an empty list makes RRF lexical-only, silently | `generator_skipped:dense` reason | H2 fallback lexical-only plus disclosure; H3 renumbers; reserved dense slots released to the fill | INV-8 |
| 6 | G1 ships per-tier IDF in a release | T2 lexical scores inflated; the tail floods the window | per-tier score distribution vs the manifest statistics id | `scores_comparable` mismatch → per-tier RRF inputs (D1) and an alarm | INV-11 |
| 7 | An encoder change without an α re-fit (C1 CC) | dense terms mis-weighted | α key ≠ (space_id, scoring version) | fall back to RRF for the class; re-fit gate (D3) | INV-H3-a |
| 8 | A docs site with 40 relevant pages for a vague query | the window is all one site; other sources starve | window site histogram | window cap ⌈W/4⌉, overflow to backfill (D7) | INV-H3-b |
| 9 | `category: people`, every result on one host | a cap would hide valid results | entity slice | cap off for entity-backed plans (D7) | INV-20 |
| 10 | A suppression lands mid-request at E_min + 1 | a removed item fills a window slot, then disappears at hydration and leaves a hole | deny hits at hydration > 0 | deny before rank (step 2); backfill tail `out_len` = 2W | INV-4 |
| 11 | An extractor regression yields a 10⁴-member cluster | unrelated results collapse into one | `members_seen` > 100 | refuse the collapse, `cluster_suspect` span, K2 alarm (D6) | INV-D3-a |
| 12 | A hedged duplicate shard response arrives twice | items double-counted | duplicate (gen, shard, attempt) | merge dedups by (gen, shard); identical bytes by G3 D9 | INV-H3-a |
| 13 | Two replicas compute fused order with different float order | rank flips on ties | REQ-B1-13 replay mismatch | fixed point plus a total sort key (D12) | INV-H3-a |
| 14 | Find Similar on a page whose mobile copy is indexed | the copy is result 1 | similarity slice | source-cluster exclusion (D10) | — |
| 15 | QC-06 on synchronous Search | the top-10 is presented as "all" | — | union mode, `RESULTS_NOT_EXHAUSTIVE` (D11) | INV-22 |

---

## 10. Evolution (v0 → design point → 10×)

| Stage | What H3 is | What changes, and what deliberately does not |
|---|---|---|
| **v0** (one host, 5×10⁶ docs; `13_B2` §6) | the same operator over two local lists (lexical and dense) plus entity pages; RRF k = 60; collapse by `doc_key` and `cluster_id` | no per-tier exactness problem (one tier); the contract (CT-H3-01/02/03) is already the design-point one, so later stages only add generators |
| **C0 design point** | §5 in full: weighted RRF, reserved slots, collapse before rank, bands, union mode, window site cap | no CC, no display crowding, no Find Similar |
| **C1** | Find Similar (D10); CC with completion for gated classes (D3); `moderation` as a filter; `alternates[]` in `extended` | the RRF fallback stays for every class |
| **C2** | Snapshot (QC-14) decoration over R's clusters; Agent Monitors consume union mode | collapse still uses the current R, never the historical one |
| **10× QPS or corpus** | unchanged per execution; cost scales with executions (≈ 3 cores per region per 10k exec/s) | budgets per class do not grow with the corpus; recall pressure moves to G3/G1, not to wider fusion windows |

---

## 11. Invariants upheld, and how

- **INV-4 removal dominates.** The deny filter runs on every merged list before rank assignment and any cut (step 2), after G3's shard-level check. H5 re-checks at hydration. Find Similar never reveals a suppressed source (D10). The explain record does not leak suppression reasons (CT-H3-05).
- **INV-5 attribution.** `per_gen` (generator, rank, score) is attached to every fused entry, and the read-set token resolves the rest.
- **INV-8 fail loud.** A skipped or partial generator is reported in `stats.generators`, which H2 turns into `PARTIAL_RESULTS` reasons. Containment relaxation is disclosed (D8). Union mode never implies completeness (D11).
- **INV-11 one read set.** Every list, metadata view (`cluster_id`, links, `site_id`) and KE entity resolution comes from R / `K_R`. Completion reads the same segment's views (D3).
- **INV-17 tier exclusivity.** Cross-tier merges never see the same `doc_key` twice (D1).
- **INV-20 hard constraints.** Filters are pushed down and re-checked before ranking (D13). Soft priors only add lists (D9). The site cap never applies against an explicit restriction (D7).
- **INV-21 additive routing.** The baseline generators are present in every non-QC-12/QC-08 plan **and** guaranteed window slots (D4).
- **INV-22 completeness claims.** Union mode (D11).
- **INV-25 rescoring.** Dense items carry stage-C scores, and every returned item passes the reranker, or is a band-0 deterministic source, or is the declared `rerank_fallback:fused` path (H2).
- **INV-D3-d filter before collapse.** Enforced by the order of steps 2 → 3 (D6).

**Proposed here:**
- **INV-H3-a (deterministic fusion).** The fused list is a pure function of (arrived lists, FusionPolicy version, R). It is bit-identical across replicas, hedges and replays.
- **INV-H3-b (one result per key).** No response contains two items with the same `doc_key`, the same `cluster_id` or the same represented entity.
- **INV-H3-c (fused scores are internal).** An RRF or CC score is never returned to a client, thresholded across plans or compared across requests. A client-visible `score` is only a calibrated similarity (Find Similar).

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`exa.ai/blog/composing-a-search-engine`, 2026-04-17): a demo pipeline fuses a dense list of 50 and a sparse list of 30 by RRF with k = 60, then fetches content.
> - **DISCLOSED** (Skeleton talk, 2026-11; `04_A4` F3): rerankers choose 10 of about 50 candidates, reading content.
> - **DOCUMENTED** (deprecations page, read 2026-11-29): Find Similar is deprecated and returns scores.
> - **UNKNOWN:** whether Search collapses syndicated duplicates or caps results per site.

---

## Open questions

1. **G1 statistics scope (assumption; flagged for X2).** H3 assumes G1 scores with release-global statistics across tiers. If G1 chooses per-tier statistics, D1's fallback (per-tier lexical RRF inputs) applies, and D3's CC cannot span tiers. *Hedge:* `scores_comparable` is declared per generator. *§Q candidate:* q_candidate 3.
2. **Same-site display crowding and syndicated-duplicate behaviour at Exa (OQ-027).** UNKNOWN. Both decide whether `compat` should collapse or crowd at display. *Hedge:* window cap only; display cap off; collapse on (it changes no wire field). A two-query probe needs the API key, which this brief does not grant. *§Q candidate:* q_candidate 1.
3. **Find Similar source-cluster exclusion.** It may diverge from the reference, whose behaviour on the source's copies is undocumented (F2). *Hedge:* PROPOSED, compatible (ranking is not contract). *§Q candidate:* q_candidate 2.
4. **Reserved-slot and weight values.** All are PROPOSED. K1 fits them per class (B15). The per-class hybrid gain (OQ-055) is still a hypothesis.
5. **Completion in T1/T2 with code scores (D3).** The accuracy loss of using 1024-bit code scores instead of int8 as the completion feature is unmeasured. K1 compares at C1.
6. **H2 operator order.** `Fuse` embeds `HardFilter` and `DenyFilter` before ranking (§2). This is a refinement of H2 §5.2 that X2 should confirm. No correctness node moves after a cut.
7. **Who owns `SiteCrowd` at display.** It is defined here and executed in H4. H4 may prefer to own the definition.

## Spec requirements emitted

1. **REQ-H3-01 (MUST)** Every candidate source implements CT-H3-01 and declares `identity_space`, `scores_comparable`, `filters_applied` and coverage. *Acceptance:* a contract test per generator adapter rejects a list missing any declaration.
2. **REQ-H3-02 (MUST)** Every list consumed by one `Fuse` comes from the request's bound R and `K_R` (INV-11). *Acceptance:* the trace audit shows one release id across all generator spans.
3. **REQ-H3-03 (MUST)** Within a generator whose `scores_comparable = release_global`, shard lists are merged by (score desc, `doc_key` asc) across tiers, and every touched tier is asked for the generator's full K. *Acceptance:* on a fixture, the merged top-N equals the exact top-N over the union of per-shard top-k_s.
4. **REQ-H3-04 (MUST)** Lists with weaker comparability are fused as separate RRF inputs per tier. *Acceptance:* a fixture with per-tier statistics yields per-tier inputs in the explain record.
5. **REQ-H3-05 (MUST)** Hard filters and the deny filter are applied to every merged list before rank assignment, collapse or any cut. *Acceptance:* the remove-then-read and S-QC13 fixtures show zero violations and no fused rank consumed by an ineligible item.
6. **REQ-H3-06 (MUST)** Collapse keys are computed from R's metadata views: entity id for `represents` links, `cluster_id` for indexed clusters, else `doc_key`. Each list is deduplicated by key with ranks renumbered before fusion. *Acceptance:* a 21-copy cluster fixture gives the next document dense rank 2, not 22.
7. **REQ-H3-07 (MUST)** The representative of a collapsed key is the member with the highest member-level fused score, then the canonical, then the lowest `doc_key`. A filter-excluded canonical is never elected. *Acceptance:* the syndicator-filter fixture returns the syndicator's copy.
8. **REQ-H3-08 (MUST)** No response contains two items with the same `doc_key`, `cluster_id` or represented entity (INV-H3-b). *Acceptance:* an invariant check on 10⁵ replayed responses.
9. **REQ-H3-09 (MUST)** The C0 cross-generator function is weighted RRF computed as Σ w_g · ⌊2³²/(k + r_g)⌋ in u64, with 1-based ranks among eligible collapsed keys, absent keys contributing 0, k and weights from CT-H3-02. *Acceptance:* a golden-vector test across two language implementations gives identical bits.
10. **REQ-H3-10 (MUST)** The fused order sorts by (band asc, fused_fx desc, min rank asc, representative `doc_key` asc) and is bit-identical across replicas, hedges and replays given the same arrived lists (INV-H3-a). *Acceptance:* REQ-B1-13's 1,000-query replay with injected hedges shows 100% identical orders.
11. **REQ-H3-11 (MUST)** Fused scores are never serialised to clients, never thresholded across plans and never compared across requests (INV-H3-c). *Acceptance:* a schema lint; a code search shows no consumer outside H3/H4.
12. **REQ-H3-12 (MUST)** The rerank window admits each baseline generator's top q_g keys before filling to W by the sort key. W = light depth × 1.1 (at least depth + 2), and `out_len` = 2W. *Acceptance:* a fixture where a lexical-only identifier at rank 3 reaches the window under k = 60.
13. **REQ-H3-13 (MUST)** UNDERFILL is signalled when fewer distinct keys than the light depth survive eligibility and collapse, and it triggers the plan's contingency. *Acceptance:* the lite T0+T1 under-fill fixture touches T2.
14. **REQ-H3-14 (MUST)** Bands: band 0 (pinned deterministic sources) bypasses rerank; band 1 requires verified containment on the hydrated observation; H4 reorders only within bands; an empty declared band 1 raises `RESTRICTIONS_RELAXED`. *Acceptance:* QC-02 and QC-08 fixtures.
15. **REQ-H3-15 (MUST)** Union mode (QC-06) emits a set ordered by (best rank, `entity_id`) with `exhaustive: false` unless a declared-scope predicate scan proves completeness; synchronous Search adds `RESULTS_NOT_EXHAUSTIVE`. *Acceptance:* an enumeration fixture.
16. **REQ-H3-16 (SHOULD)** Same-site window cap ⌈W/4⌉ per `site_id` (eTLD+1, full PSL including the private section); overflow to backfill; disabled for QC-01, entity-backed plans, ≤ 3-site `includeDomains`, `site:` literals and docs-site QC-09. *Acceptance:* a docs-site fixture shows overflow in the backfill, none dropped; a `github.io` fixture treats two users as two sites.
17. **REQ-H3-17 (MAY)** `SiteCrowd(m)` at display, executed after the heavy rerank, default off in `compat`. *Acceptance:* feature-flag test.
18. **REQ-H3-18 (MUST)** Soft priors enter fusion only as extra weighted lists from filter-variant heaps in the same shard RPC, never as score multipliers; at most 2 variant heaps per plan. *Acceptance:* a policy lint; a QC-07 fixture where a fresh item outside the base lists reaches the window.
19. **REQ-H3-19 (MUST)** A generator that cannot evaluate a request's hard filter is post-filtered at the broker before ranking with over-fetch, or the combination is refused per the category matrix. *Acceptance:* the geo listing plus date-filter fixture.
20. **REQ-H3-20 (MUST, C1)** Find Similar per D10: `GetVector` seed or the live-fetch path, doc vectors only, every tier, exclusions (source `doc_key`, source cluster, hostname-exact `excludeSourceDomain`), no fused score, `score` = calibrated cosine, p50 ≤ 150 ms with a stored source. *Acceptance:* a shape test against the documented `FindSimilarResponse` (`03_A3` F22; Q-51; ADR-081) plus a latency test.
21. **REQ-H3-21 (MUST)** K1 reports per class slice: window recall (recall@W against the post-rerank top-10 and the labelled relevant set), the reserved-slot share of the final top-10, the duplicate ratio, cap overflow that later wins, and the lexical-only/dense-only/hybrid ablation (REQ-B4-10). *Acceptance:* the fields are present in every release record.
22. **REQ-H3-22 (SHOULD, C1)** CC on shard-completed scores (TM2C2) for the lexical + dense pair is enabled per class only behind a slice gate, with α keyed to `(space_id, lexical scoring version)`; a key mismatch falls back to RRF with a logged reason. *Acceptance:* a model-swap fixture falls back.
23. **REQ-H3-23 (MUST)** Every drop or demotion writes a CT-H3-05 explain record usable by REQ-H2-23, and suppression reasons never appear outside the tenant-safe trace. *Acceptance:* the hard-filter-drop explain fixture; a ZDR trace lint.
24. **REQ-H3-24 (MUST)** A collapse key with `members_seen` > 100 in one execution is not collapsed; the event is logged and alarmed. *Acceptance:* the giant-cluster fixture.
25. **REQ-H3-25 (MUST)** Fusion CPU ≤ 1 ms p50 per execution on `auto` and `lite` at the design-point budgets. *Acceptance:* a microbenchmark on the §1.2 item counts; span self-time in production.
26. **REQ-H3-26 (SHOULD)** G1 scores with release-global statistics and supports multi-heap scans and (C1) ordinal completion; G4/G5 expose `cluster_id`/role, `host_id` and typed entity links as R-bound metadata views; G3 collapses exact cluster ties before the k_s cut. *Acceptance:* X2 interface check against those notes.

## Register deltas

### Sources
- S-H3-01 · Composing a Search Engine (Canon) · blog · Exa · E1 · 2026-04-17 · 2026-11-29T23:51:19Z · https://exa.ai/blog/composing-a-search-engine · read (full)
- S-H3-02 · API Deprecations · docs · Exa · E2 · current (undated) · 2026-11-29T23:54:27Z · https://exa.ai/docs/reference/deprecations.md · read
- S-H3-03 · Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods (Cormack, Clarke, Büttcher) · paper · IR · E4 · 2009-07 (SIGIR'09) · 2026-11-29T23:51:35Z · https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf · read (full)
- S-H3-04 · An Analysis of Fusion Functions for Hybrid Retrieval (Bruch, Gai, Ingber), v2 · paper · IR · E4 · 2022-10-21 (v2 2023-05-04) · 2026-11-29T23:51:35Z · https://arxiv.org/pdf/2210.11934 · read (full; supersedes the abstract-only S-B4-23 read)
- S-H3-05 · Out-of-Domain Semantics to the Rescue! Zero-Shot Hybrid Retrieval Models (Chen et al.) · paper · IR · E4 · 2022-01-25 · 2026-11-29T23:54:02Z · https://export.arxiv.org/api/query?id_list=2201.10582 · read (abstract)
- S-H3-06 · Leveraging Semantic and Lexical Matching to Improve the Recall of Document Retrieval Systems: A Hybrid Approach (Kuzi et al.) · paper · IR · E4 · 2020-10-02 · 2026-11-29T23:54:10Z · https://ar5iv.labs.arxiv.org/html/2010.01195 · read (full text)
- S-H3-07 · Reciprocal rank fusion · docs · Elasticsearch · E4 · current · 2026-11-29T23:52:25Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/reciprocal-rank-fusion · read
- S-H3-08 · Normalization processor · docs · OpenSearch · E4 · current · 2026-11-29T23:52:25Z · https://docs.opensearch.org/latest/search-plugins/search-pipelines/normalization-processor/ · read
- S-H3-09 · Score ranker processor · docs · OpenSearch · E4 · current · 2026-11-29T23:52:25Z · https://docs.opensearch.org/latest/search-plugins/search-pipelines/score-ranker-processor/ · read
- S-H3-10 · Phased ranking · docs · Vespa · E4 · current · 2026-11-29T23:52:25Z · https://docs.vespa.ai/en/ranking/phased-ranking.html · read
- S-H3-11 · Hybrid queries · docs · Qdrant · E4 · current · 2026-11-29T23:52:25Z · https://qdrant.tech/documentation/search/hybrid-queries/ · read
- S-H3-12 · Hybrid search (concepts) · docs · Weaviate · E4 · current · 2026-11-29T23:52:25Z · https://docs.weaviate.io/weaviate/concepts/search/hybrid-search · read
- S-H3-13 · Relevance scoring in hybrid search using RRF · docs · Azure AI Search · E4 · current · 2026-11-29T23:52:25Z · https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking · read
- S-H3-14 · Collapse search results · docs · Elasticsearch · E4 · current · 2026-11-29T23:52:25Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/collapse-search-results · read
- S-H3-15 · Schema reference (`diversity`) · docs · Vespa · E4 · current · 2026-11-29T23:53:37Z · https://docs.vespa.ai/en/reference/schemas/schemas.html · read (section)
- S-H3-16 · Google search domain diversity update · news · search · E6 (quoting first-party posts of 2019-06-06/07) · 2019-06 · 2026-11-29T23:54:58Z · https://www.seroundtable.com/google-search-domain-diversity-update-27696.html · read
- S-H3-17 · Google Search site diversity · news · search · E6 · 2019-06-06 · 2026-11-29T23:54:58Z · https://9to5google.com/2019/06/06/google-search-site-diversity/ · read
- S-H3-18 · Public Suffix List (home page and `public_suffix_list.dat`) · standard/data · web · E4 · current · 2026-11-29T23:58:18Z · https://publicsuffix.org/ · read
- S-H3-19 · Google search update aims to show more diverse results … · news · search · E6 · 2019-06 · 2026-11-29T23:54:52Z · https://searchengineland.com/google-search-update-aims-to-show-more-diverse-results-from-different-domain-names-317934 · **INACCESSIBLE** (HTTP 403)

### Claims
- CL-H3-1 · Canon's published example fuses dense (web, 50) and sparse (inverted, 30) by RRF with k = 60 and fetches content from the fused node · E1 · serving: fusion · 2026-04-17 · VERIFIED · S-H3-01 (closes OQ-030; re-verifies CL-196's k = 60 detail)
- CL-H3-2 · `/findSimilar` is deprecated with "no direct URL-similarity equivalent"; `includeText`/`excludeText` are deprecated in favour of checking returned text · E2 · API · as of 2026-11-29 · VERIFIED · S-H3-02
- CL-H3-3 · RRF's k = 60 was fixed in a pilot and found near-optimal but not critical when fusing ~30 full rankings · E4 · fusion · 2009 · VERIFIED · S-H3-03
- CL-H3-4 · With two retrievers, TM2C2 convex combination beats RRF in and out of domain; RRF is sensitive to per-system k; α tunes with < 5% of training queries; N > 2 untested · E4 · fusion · 2022/2023 · VERIFIED · S-H3-04
- CL-H3-5 · Zero-shot hybrid gains +20.4% over the deep retriever and +9.54% over lexical on three out-of-domain datasets · E4 · retrieval · 2022 · VERIFIED (abstract) · S-H3-05
- CL-H3-6 · ES, OpenSearch, Vespa and Azure default RRF k = 60 with 1-based ranks; Qdrant uses k = 2 with 0-based ranks; Azure's RRF score bound grows with the number of fused queries · E4 · engines · current · VERIFIED · S-H3-07, -09, -10, -11, -13
- CL-H3-7 · Per-query normalisations over returned sets penalise single-list documents (OpenSearch "halved") and are unstable on short or outlier lists (z-score, DBSF) · E4 · engines · current · VERIFIED · S-H3-08, -11
- CL-H3-8 · Collapse keeps the top document per key; reliable rescoring after collapse needs same-key co-location · E4 · engines · current · VERIFIED · S-H3-14
- CL-H3-9 · Google's 2019 site-diversity change shows usually ≤ 2 results per site, subdomains rolled into the root, applied at display not ranking · E6 · web search · 2019-06-06 · VERIFIED as reported · S-H3-16, -17
- CL-H3-10 · With k = 60, a document ranked ≤ 61 in two lists outranks a single list's rank 1 · E5 · fusion · — · derived · this note §1.4
- CL-H3-11 · Trusted syndicated secondaries share the canonical's dense vector and tie exactly in dense lists · E5 · serving · — · derived · `23_D3` §7.4 + `37_G3` D9

### Glossary
- **Generator:** a candidate source that returns a `CandidateList` (lexical, dense, fresh window, entity alias, entity vector, KE predicate, geo listing, live render, dedicated index, host lookup, stored-vector kNN).
- **Collapse key:** the identity fusion ranks on: entity id (for `represents` links), `cluster_id` (indexed near-duplicate cluster) or `doc_key`.
- **Representative:** the member returned for a collapsed key.
- **Window (W):** the fused prefix admitted to the light reranker (depth + over-fetch).
- **Reserved slots (q_g):** the per-generator guaranteed admissions into the window.
- **Band:** a fusion stratum (0 pinned, 1 containment, 2 rest) that reranking never crosses.
- **Union mode:** set-valued fusion for enumeration, without a rank claim.
- **Score completion:** computing a candidate's missing per-generator score at the shard.
- **TM2C2:** convex combination of theoretical-min-max normalised scores (Bruch et al.).
- **`site_id`:** eTLD+1 under the full Public Suffix List; distinct from `host_id`.
- **Alias:** "hybrid" = lexical ∪ dense (∪ class generators) + fusion; "RRF k" = rank constant, η in Bruch et al.

### Contracts
- CT-H3-01 `CandidateList` · every generator adapter → H3 · ranked keyed items from R with declared identity space, score comparability, filters and coverage (new)
- CT-H3-02 `FusionPolicy` · H1 (RouterRelease) → H3; K1 gate · refines CT-062's `fusion` field: fn, k, weights, CC pair, reserved slots, W, bands, collapse, tie rule (refines CT-062)
- CT-H3-03 `FusedCandidateList` · H3 → H4, H5, H2 · result keys, representatives, bands, per-generator provenance, internal fused score, stats (new)
- CT-H3-04 `SimilarPlan` · H3 → H2/H1 · QC-12 and `/findSimilar` semantics (refines CT-030)
- CT-H3-05 Fusion explain record · H3 → H2 replay, K1 (new; feeds DI-140)
- Changes requested: CT-H2-2 shard query to carry multi-heap (view × filter-variant) top-n and, at C1, completion; G3 CT-G3-03 shard-local `cluster_id` tie collapse; G5 CT-066 metadata views (`cluster_id`/role, `host_id`, typed entity links) bound to R

### Invariants
- INV-H3-a (new) · deterministic fusion: a pure function of (arrived lists, policy version, R), bit-identical across replicas, hedges, replays
- INV-H3-b (new) · one result per key: no two returned items share `doc_key`, `cluster_id` or a represented entity
- INV-H3-c (new) · fused scores are internal: never exposed, thresholded across plans or compared across requests
- INV-D3-d (refined) · filter before collapse, **and collapse before rank assignment**
- INV-21 (refined) · baseline generators are present and hold reserved window slots

### Conflicts
- CF-H3-1 · `23_D3` D6 places collapse *after* fusion ("keeps the highest fused score"); this note places it before rank assignment (F11). Recommended: adopt H3's order; D3's rule on the representative (canonical on ties) is kept.
- CF-H3-2 · `41_H2` §5.2 orders `Fuse → HardFilter → DenyFilter → Dedup/Collapse`; this note runs the filter and deny nodes inside `Fuse`, before ranking. No correctness node moves after a cut; X2 to confirm.

### Open questions
- OQ-H3-1 · G1 statistics scope (release-global vs per-tier) · resolver G1/X2 · blocking for C1 CC only
- OQ-H3-2 · Exa same-site and syndicated-duplicate behaviour (extends OQ-027) · resolver coordinator (probe needs a key grant) · not blocking
- OQ-H3-3 · Find Similar source-cluster exclusion vs the reference's undocumented behaviour · resolver operator/coordinator · not blocking
- OQ-H3-4 · Accuracy of code-score completion in T1/T2 · resolver K1 at C1 · not blocking
- OQ-030 · **closed** by CL-H3-1

### Risks
- RK-H3-1 · reserved slots or weights mis-tuned per class, admitting noise or starving evidence · mitigated by per-slice window-recall gates (REQ-H3-21)
- RK-H3-2 · `represents` links wrong, merging distinct results · mitigated by link lineage and the entity slice
- RK-H3-3 · weaker WAND pruning with variant heaps raises lexical CPU · mitigated by the 2-heap lint and the split CPU line
- RK-H3-4 · fidelity divergence if Exa does not collapse duplicates or crowd sites · mitigated by display crowding off; collapse changes no wire field

### Design inputs (proposed `assumptions.csv` changes and new rows; REQ-B2-02)
- DI-H3-1 · new `bud_lite_fuse` = 1 ms (from `bud_lite_slack`, 12 → 11 ms)
- DI-H3-2 · new `fuse_cpu_ms` = 0.3 (inside `gateway_cpu_ms` = 5)
- DI-H3-3 · new `rrf_k` = 60; `fuse_window_factor` = 1.1; `fuse_out_factor` = 2; `reserved_lex_auto` = 10, `reserved_dense_auto` = 15, `reserved_lite` = 5 + 5
- DI-H3-4 · new `cand_items_per_exec_auto` ≈ 2,626 and `cand_items_per_exec_lite` ≈ 823 (§1.2)
- DI-H3-5 · new metadata-view RAM rows: `cluster_map_bytes` ≤ 120 GB per replica, `host_id_col_bytes` 400 GB per replica (if not in G4), `entity_link_bytes` 72 GB per replica (§1.5)
- DI-H3-6 · to G1: release-global statistics, multi-heap scans, C1 completion; to G3: shard tie-collapse by `cluster_id`; to G5: R-bound metadata views; to H4: rerank within bands, `SiteCrowd` post-stage, backfill from `out_len`
- DI-H3-7 · *(omitted from the public edition)*
