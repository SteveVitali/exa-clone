# 38_G4 — Metadata, filter and specialised indexes: host-ordered segments, exact filter sets for lexical and dense generators, filter statistics, and the KE attribute, geo and series projections

**Stream:** G
**Ledger rows covered:** G4. It also answers the G4 items handed over by `37_G3` (OQ-G3-6, G3-DI-2: the `FilterOrdinalSet` shape and cost), `40_H1` (OQ-H1-2, DI-H1-4: filter statistics for selectivity), `22_D2` (D12, REQ-D2-25, DI-D2-3/5/7: filter-column encodings and per-document agreement), `23_D3` (CT-D3-05: the safety-label filter posting), `29_F1` (D8: "G4 aligns encodings for geo and range postings"), `12_B4` (F13, REQ-B4-18, QC-13), `11_B1` (§4.1 category capability matrix, REQ-B1-36) and DI-124, DI-129.
**Researched:** 2026-11-29
**Author:** W2 row worker (Claude Opus 5.5, fresh context; common brief v3; effort xhigh)
**Depends on notes:** `37_G3` (dep: G3, read in full where it touches filters: §1–§3, §6.3, D2, D4, D5, OQ/register deltas); **`35_G1` (dep: G1) did not exist at writing**, so the lexical-side interface is stated as an assumption and flagged (Open questions 1); `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1 frame, §4–§8); `22_D2` (D4, D5, D6, D12; §7.3, §7.4); `23_D3` (CT-D3-05); `40_H1` (D5, D6; §3 interfaces); `29_F1` (D3 predicate registry, D8 projections); `14_B3` (D6 manifest and views, D8 KE `t_safe`, D11 removal); `13_B2` + `docs/design/capacity/` (worksheet rows); `12_B4` (F13, QC-05/06/10/13); `11_B1` (§4.1, §4.10); `03_A3` (F7, F8, F10, F22); `04_A4` (F4, F5); `01_A7` (F9); registers (CT-040, CT-061, CT-062, CT-065, CT-066, CT-067, CT-071; INV-3, INV-4, INV-11, INV-15, INV-17, INV-20; DI-004, DI-124, DI-129).
**Confidence overall:** medium. The structures (ordinal intervals, compressed bitmaps, count tables, cell-id ranges, chunked series) rest on mechanisms that several source families agree on (papers, OSS docs, Exa's own 2024 post). Every byte and millisecond figure is E5 arithmetic over worksheet rows and stated assumptions; nothing was benchmarked. Two contract semantics (bare-hostname matching of subdomains; path-prefix boundaries) are **unknown** at Exa and are defaulted here.

> **How to read this note.** §0 is the verdict, §1 the requirements, §2 the numbers, §3 the interfaces, §4 the data model, §5 the research findings (F1–F11), §6 the design on one page, §7 the deep dives, §8 the decisions (D1–D12), §9 trade-offs, §10 failures and drills, §11 evolution, §12 invariants, §13 the reference product. Labels follow meta-plan §5.1: DOCUMENTED (E2), DISCLOSED (E1), INFERRED, PROPOSED (ours), UNKNOWN. No paid calls were made (this row's brief grants no API key); spend $0. Facts about Exa are as of 2026-11-29 (Q-20).

---

## 0. Verdict

1. **The filter problem at our scale is a latency problem disguised as a storage problem.** All filter data fits easily: ≈ 50 B of B2's 96 B per document (`metadata_ram_bytes`) holds every filter column, posting and directory designed here (§2.2). What does not fit is *random access*. A T2 shard holds 3.21×10⁹ documents; a materialised dense bitmap over it is 402 MB, and testing 4×10⁶ IVF entries against it costs ≈ 32 ms even with ten misses in flight (§2.3). The design therefore makes every per-candidate filter test either **sequential** or **cache-resident**.
2. **Segment ordinals follow the URL sort key: reversed host, then path** (D1). Inside every segment, a hostname, a `*.` wildcard and a host+path prefix each become **one contiguous ordinal interval**. `includeDomains`/`excludeDomains` (≤ 1,200 entries each, `03_A3` F7) compile to a sorted union of ≤ 2,400 intervals: exact cardinality is the sum of their lengths, membership is a merge walk over a ≤ 19 KB array that stays in L1/L2 cache, and the complement of an interval union is again an interval union. The doc→shard map stays hash-random (G5), so G3's per-shard k_s rule keeps its independence assumption. This changes one sentence of `37_G3` ("ordinals … in `doc_key` order"); every property G3 relies on (sorted lists, linear compaction, determinism) survives (§7.1). URL ordering also improves lexical compression on web collections (F4), a G1 benefit.
3. **Per segment, every non-domain filter attribute has three representations, each used for one access pattern** (D3): D2's forward columns (`pub_day` u16, `pub_flags` u8, `lang` u16, `cat_mask` u32) plus safety and entity-link bytes, for monotone verification; per-value compressed bitmaps (day, language, public category, safety), for enumerating a *selective* predicate; and a sparse **count table** over (language × public-category state × moderation × day), for **exact counts of conjunctions of broad attributes in O(1)**. Exact counts subtract a per-release dead-count table, so deletion bitmaps never make a count stale.
4. **`FilterOrdinalSet` is delivered with an exact count in every case that matters to G3's switch, and with a sound upper bound otherwise** (D4). Exact: no domain filter (count table), or domain intervals covering ≤ S_scan = 10⁷ ordinals (one sequential scan of ≈ 50 MB, ≈ 2.5 ms), or an exclude list whose intervals cover ≤ S_scan. Otherwise the count is an upper bound `hi > E_max`, which correctly routes to FILTERED-IVF, and an escalation can still materialise the set. This refines OQ-G3-6, whose "exact cardinality in O(containers)" for arbitrary conjunctions would cost ≈ 15 ms per dense pair on a T2 shard (§7.3).
5. **Inline filter tags travel inside the vector index's list entries: 4 B per vector** (day, language class, top category and safety bits; D5). FILTERED-IVF then tests date, language and category on bytes it is already streaming, and tests domains against the cache-resident interval array, so no per-entry random access remains except G3's deletion bitmap. The cost is 424 GB per replica, 2.1 TB over five replicas, ≈ $11.9k/month at B2's RAM price (≈ 0.14% of list cost), charged inside the 96 B line. The query-language filter is on by default (`03_A3` F7), so this is the common case, not the corner case.
6. **The lexical generator composes filters the way mature engines do: the cheaper side leads** (D6; F5 Lucene). When the filter set is smaller than the rarest query term's postings, the filter leads and term postings `advance()` to it; otherwise block-max WAND leads, skips whole posting blocks outside the domain intervals, and checks the remaining attributes on forward columns in ordinal order. WAND stays exact under a filter because filtered-out documents never enter the heap that sets the threshold.
7. **Filter statistics for H1 are published per release and per tier, with exact counts and no sketch** (D7). An exact heavy-host table (10⁷ hosts and registrable-domain aggregates, ≈ 240 MB) plus the guarantee that any host *not* in it has fewer documents than the table's smallest entry gives a sound upper bound for the tail. A count-min sketch would also only over-estimate (F10), at extra memory, and buys nothing here. The global count table (sum of segment tables) gives exact date × language × category marginals. Statistics steer class, tier order and deadlines; they never choose a shard strategy (`37_G3` §6.3).
8. **Filter results are cached per immutable segment** (D8): `(segment_id, deletion-bitmap version, FilterSpec digest)` → count and set. Segments never change after activation, so a cache entry can be stale only through deletion bitmaps, which are part of its key. Agents re-send the same domain allow-lists, so the expensive compile (≈ 3 ms for 1,200 entries over 10 segments) is paid once per segment.
9. **The KE's specialised indexes are rebuildable projections with their own partitioning** (D10–D12), built and served by F5 under F1's tables:
   - **attribute postings**: equality as compressed bitmaps over entity ordinals; ranges as **three-valued** range indexes over the value interval `[lo, hi]`, so "employees > 100" returns *yes*, *no* and *unknown* sets (INV-15) — the yes/no/unclear shape Websets already speaks;
   - **geo**: level-30 S2-style cell ids in a sorted array, coverings of ≤ 8–16 cells per query region, then an exact distance or containment test; the projection is range-partitioned along the Hilbert curve by point count, so a city query touches one or two partitions instead of all twelve;
   - **series**: chunked, delta-of-delta timestamps and XOR-coded values (F8), monthly and yearly roll-ups, and a *period-sliced* range index over the latest 24 periods, so "monthly visits > 10⁶ in Oct 2026" is an exact filter rather than a scan.
10. **Filters never relax and never leak** (INV-20, INV-G3-b, INV-4). Every generator receives the same canonical `FilterSpec`; every shard re-checks returned candidates; H5 post-checks the hydrated observation's metadata at day boundaries and on Snapshot reads; and the dedicated people and company indexes reject unsupported filters with the 400 the capability matrix declares (`11_B1` §4.1; `03_A3` F10).

---

## 1. Requirements

### 1.1 Functional

| # | Requirement | Source |
|---|---|---|
| FR-1 | `includeDomains` / `excludeDomains`: ≤ 1,200 entries each; an entry is a hostname, a hostname + path prefix, or a `*.` wildcard subdomain; hard filters | `03_A3` F7; Exa `reference/search.md` (F1 here) |
| FR-2 | `startPublishedDate` / `endPublishedDate` on the publication clock: "Only links with a published date after this"; unknown dates never match | F1; `22_D2` D4; INV-7 |
| FR-3 | `category`: `news`, `personal site`, `financial report` are web slices; `publication` is a dedicated index fused with the web; `company`, `people` are dedicated entity indexes with a narrower capability matrix (`company`, `people`: no date filters; `people`: no `excludeDomains`); unsupported filters are 400 | `03_A3` F10; `11_B1` §4.1; REQ-B1-36 |
| FR-4 | Query-language filtering (default since 2025-11-05; applied by H1 only when confident); documents with `und` primary language or the query language in their language set match | `03_A3` F7; `22_D2` D5; `40_H1` D5 |
| FR-5 | `moderation` (C1) removes unsafe results; `unknown` safety is a distinct state | `11_B1` §4.1; CT-D3-05 |
| FR-6 | Deprecated `includeText`/`excludeText` (≤ 50 strings, word-level) are hard where accepted | `03_A3` F7; `40_H1` D5 (resolves OQ-047) |
| FR-7 | Entity pages are documents filterable by domain path (`includeDomains: ["{entityHost}/person"]`), returned without `entities[]` | `11_B1` §4.10; REQ-B1-51 |
| FR-8 | Every generator (lexical, dense, fresh-lane deltas, dedicated indexes, entity and geo generators, version index) honours the same hard filters; zero violations under any selectivity | `12_B4` QC-13, S-QC13; INV-20; INV-G3-b |
| FR-9 | Filter strategy is selectivity-driven: exact counts per segment choose the shard strategy (G3); estimates choose class, tier and deadline (H1) | `12_B4` F13; REQ-B4-18; `37_G3` D5 |
| FR-10 | KE typed predicates: equality, numeric and date ranges, geo (radius, area, nearest) and time-series predicates, evaluated by indexes, never by text matching | `12_B4` D8, REQ-B4-09; `29_F1` D3, D8; CL-003 |
| FR-11 | Places listing: up to ten places for the query area, deterministic in member ids | `01_A7` F9; `11_B1` §4.10 view (c) |

### 1.2 Non-functional

| # | Requirement | Source |
|---|---|---|
| NFR-1 | Filter data fits inside `metadata_ram_bytes` = 96 B/doc together with ids and ranking features | `13_B2`; worksheet |
| NFR-2 | Filter compile + test fits inside the per-shard CPU allocations (`cpu_ms_shard_t0/t1/t2` = 20/10/15 ms, shared with lexical and dense work) and the retrieval budgets (`bud_auto_retrieve` 150 ms, lite 100 ms) | worksheet; `37_G3` §1 |
| NFR-3 | Per-document agreement: the metadata a filter tests equals the metadata the result shows (same observation) | INV-11; INV-D2-a; `22_D2` D12 |
| NFR-4 | Determinism: a filter's evaluation is a pure function of the segment, its deletion-bitmap version, the canonical filter and the policy versions | INV-G3-c; INV-2 |
| NFR-5 | Removal dominates every filter path, including cached filter results | INV-4; CT-071 |
| NFR-6 | KE indexes are rebuildable projections that publish watermarks; plans that use them as exact filters read at `t_safe` | `14_B3` D8; `29_F1` D8 |
| NFR-7 | Filter views publish with each Δ ≈ 60 s release as a **required** view | `14_B3` D6 |

### 1.3 Out of scope (owned elsewhere)

Metadata values and encodings (D2); safety labels (D3); the doc→shard map, segment cadence and compaction (G5); the vector index itself (G3); lexical postings, BM25 and pruning internals (G1); routing, selectivity *use* and the query-language decision (H1); the request DAG, escalation and deadlines (H2); fusion (H3); hydration (H5); the KE planner, engines and statement truth (F4, F5); the deny set (K3).

---

## 2. Numbers

Design point (Q-23) unless stated. Worksheet ids in backticks; "this note" marks new E5 arithmetic.

### 2.1 Populations per shard

| Quantity | T0 | T1 | T2 | Unit · population | Kind | Source |
|---|---|---|---|---|---|---|
| Served docs | 2×10⁹ | 8×10⁹ | 9×10¹⁰ | docs | E1 total, E5 split | `served_t0…t2` |
| Shards per replica | 14 | 13 | 28 | shards | E5 | `nodes_tN` |
| Docs per shard | 1.43×10⁸ | 6.15×10⁸ | **3.21×10⁹** | docs | E5 (this note) | served ÷ shards |
| Vectors per shard | 5.71×10⁸ | 6.15×10⁸ | 3.21×10⁹ | vectors | E5 | `37_G3` §1.1 |
| Roaring-style 2¹⁶ chunks per shard ordinal space | 2,180 | 9,380 | 49,046 | chunks | E5 (this note) | docs ÷ 65,536 |
| Dense bitmap over a shard | 18 MB | 77 MB | **402 MB** | bytes | E5 | docs ÷ 8 |
| `pub_day` forward column per shard | 0.29 GB | 1.23 GB | 6.4 GB | bytes | E5 | docs × 2 B |
| Host rows (global) | — | — | 3×10⁸ | hosts | E5 on E4 | `host_rows` |
| Distinct hosts per T2 shard (assumed) | — | — | ≈ 1.5×10⁸ | hosts | **E5 assumption** (hash-random placement; most hosts have few pages) | this note |

### 2.2 The 96-byte line, allocated (per served document)

| Item | Bytes/doc | Notes |
|---|---|---|
| `doc_key` (128-bit) | 16 | result identity and tie-breaks (`37_G3` §3); B3 D1 key width |
| `obs_id` (doc→obs map, required view) | 8 | hydration reads the indexed observation (INV-11). Could move to NVMe for T2 (−0.72 TB per replica): a G5 lever |
| `host_id` (u32) | 4 | statistics, host diversity, `excludeSourceDomain` on Find Similar (hostname-exact, a design choice; Q-51; ADR-081) |
| D2 filter columns: `pub_day` 2 · `pub_flags` 1 · `lang` 2 · `cat_mask` 4 | 9 | `22_D2` D12 encodings, unchanged |
| `safety` (D3 bits + `unknown`) 1 · `elink_types` (entity-link type mask) 1 · `country_hint` 1 | 3 | country is a soft localisation feature only (§7.8) |
| Per-value bitmaps: day ≈ 2.2 · language ≈ 1.1 · public category ≈ 1.0 · safety + secondary language ≈ 0.4 | ≈ 4.7 | E5: one day posting per dated doc (sparse arrays, 2 B/entry); English dense (1 bit/ordinal), other languages sparse |
| Host directory + sparse URL-key samples | ≈ 1.5 | ≈ 16 B per distinct host per segment (front-coded reversed host + first ordinal) ≈ 0.75 B/doc on T2; every 64th sort key ≈ 0.6 B/doc |
| Count table + dead-count table | ≈ 0.1 | sparse; ≤ 160 MB dense upper bound per base segment (§2.4) |
| **Inline list tags** (D5), per vector | 4 × `vectors_per_doc` | T1/T2: 4; T0: 16 |
| **Total for G4** | **50.3 (T1, T2) · 62.3 (T0)** | leaves ≈ 34–46 B for static ranking features (H3/H4/D3) |

Totals: **5.05 TB per replica, 25.3 TB over five replicas**, all inside the existing worksheet line (no new RAM). Full front-coded URL sort keys for exact path-prefix boundaries are **≈ 25 B/doc on NVMe** for T1/T2 (≈ 2.5 TB per replica, +1.3% of `index_ssd_per_replica`'s 189.5 TB) and in RAM for T0 (≈ 50 GB per replica, +0.3% of T0 RAM). These are new worksheet rows (G4-DI-1).

### 2.3 Numbers that select between options

| Comparison | Value | Kind | Decision it drives |
|---|---|---|---|
| Random filter tests per FILTERED-IVF query on T2: unfiltered probe set 5.9×10⁵ entries; budget B_f 4×10⁶ | ≈ 80 ns per cache miss → 47 ms / 320 ms single-threaded; 4.7 / 32 ms with 10 misses in flight | E5 (latency assumed, not measured) | tests must not be random: inline tags (D5) and interval arrays (D1) |
| Domain interval array, worst case (1,200 includes + 1,200 excludes) | ≤ 2,400 × 8 B = 19 KB | E5 | fits L1/L2; merge walk with monotone list entries |
| Exact count by scanning forward columns over domain intervals (5 B/doc: day 2, lang 2, top-cat 1) | S_scan = 10⁷ ordinals → 50 MB → ≈ 2.5 ms at 20 GB/s per core | E5 | exact up to 10⁷ domain-matched ordinals; upper bound beyond (D4) |
| Exact AND-count of two dense bitmaps on a T2 shard | 49,046 chunk pairs × ≈ 0.3 µs ≈ 15 ms | E5 on F2 mechanism | rejected as the default path for broad conjunctions (D4) |
| Count-table lookup for (language, category, moderation, day range) | O(1): two prefix-sum reads | E5 | exact broad-conjunction counts without bitmaps |
| Domain compile: 1,200 entries × 10 segments × ≈ 27 string compares × ≈ 10 ns | ≈ 3.2 ms CPU per shard-query | E5 | the per-segment filter cache (D8) |
| Inline tags, all vectors | 1.06×10¹¹ × 4 B = 424 GB per replica; 2.12 TB over 5 replicas ≈ $11.9k/month at $6.04/GiB-month | E5 on E4 price (`13_B2` F7) | adopt (D5): ≈ 0.14% of the $8.25M/month list cost |
| T2 node RAM headroom | 232 B/doc × 3.21×10⁹ = 695 GiB of 717 GiB usable | E5 (`ram_per_doc_t2`, `node_ram_usable`) | G4 adds **nothing** beyond the 96 B line; any growth in ranking features is a T2 node-count change (RK-G4-2) |

### 2.4 Filter statistics and count tables

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Heavy-host table per tier (top 10⁷ hosts + registrable-domain aggregates; host key hash 8 B + id 4 B + count per tier 12 B) | ≈ 240 MB | E5 | matches `40_H1` D5's request |
| All hosts, all tiers, exact | 3×10⁸ × 16 B ≈ 4.8 GB | E5 | kept at the publisher, not in H1 (D7) |
| Dense count-table upper bound per base segment: 255 language classes × 6 category states × 2 moderation states × 13,000 day bins (daily since 1990) × 4 B | ≈ 159 MB (≈ 0.02% of a T2 node's usable RAM); sparse in practice | E5 | this note |
| Global count table (sum over segments, per tier) | same shape, one per tier | E5 | H1 date × language × category marginals |

### 2.5 Knowledge Engine indexes

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Entities / KE query rate | 3×10⁹ / 3,000 mean, 7,500 peak queries/s | E5 on E1/E3 | `entities`, `ke_qps` |
| KE nodes per replica / hot set | 12 / 13.1 TB | E5 | `ke_hot_bytes` |
| Places | 2.11×10⁸ ("211 million places", 2026-10-05) | E1 | `01_A7` F9 |
| Geo points indexed (places + organisation sites + event venues; assumed) | ≈ 5×10⁸ × 20 B (cell id 8 + ordinal 4 + fixed-point lat/lng 8) ≈ 10 GB per replica | E5 assumption | this note |
| Company rows per KE node (≈ 7×10⁷ companies ÷ 12) | 5.8×10⁶; a 32-slice range index over one numeric predicate ≈ 23 MB, scanned in ≈ 1–2 ms worst case | E5 on F3 mechanism | D10 |
| Series points (assumed: 10⁸ entities × 10 series × 120 monthly points) | 1.2×10¹¹ points → 240–960 GB at 2–8 B/point | E5 assumption; F8's 1.37 B/point is for 60 s monitoring data, not monthly business series | D12 |

---

## 3. Interfaces

### 3.1 Produced (provisional ids; the coordinator assigns final ids)

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-G4-01** | `FilterSpec` (canonical filter expression) | H1/H2 (built from request fields only) → every shard generator (G1, G3, dedicated indexes), H5 post-check, result-cache key (H2), K1 slices | `{domains{include[], exclude[]} (canonical entries, D2), pub_range{from_day, to_day, from_ts?, to_ts?}, category{public_category, mapping_version}, language{q, rule_version} \| none, moderation: bool, text{include[], exclude[]} (deprecated), scope{tenant?, corpus}, policy_versions{host_canon, psl, taxonomy}}`; `digest = H(canonical bytes)`; no field is ever inferred (INV-H1-c, INV-20) |
| **CT-G4-02** | `FilterOrdinalSet` (per segment) | shard filter compiler → G3 `DenseSearch`, G1 lexical, dedicated indexes | `{segment_id, deletion_bitmap_version, spec_digest, count{kind: exact \| upper_bound, value}, intervals[] (domain), set? (compressed bitmap, materialised only when count ≤ E_cap), residual{tags predicate for inline tags; column predicate for forward columns}, lead_hint ∈ {filter, terms}, cost{entries_examined, scan_bytes, cache_hit}}`; refines `37_G3`'s requested shape (OQ-G3-6) |
| **CT-G4-03** | `FilterView` segment artifact + readiness (the manifest's `filter/metadata` view) | G5 build (G4 format) → replicas, G5 P3/P4, K1, E5 purge verification | `{segment_id, sort_key_policy_version, ordinal range, forward columns, per-value bitmaps, host directory, URL-key samples (+ NVMe keys), count table, checksum}`; plus a per-release `DeadCounts{segment_id, deletion_bitmap_version, dead count table, dead-rank index}`; required view (`14_B3` D6) |
| **CT-G4-04** | `FilterStatistics` (per release, per tier) | G5 publisher (G4 definition) → H1 (selectivity), K2, K1 | `{release_id, tier, heavy_hosts[{host_key, host_id, count}] (top 10⁷), tail_bound (smallest heavy count), domain_aggregates (registrable domain → Σ subdomains), count_table (global), unknown_date_count, built_at}`; exact, never sampled; resolves OQ-H1-2 |
| **CT-G4-05** | `HostCanonPolicy` (release component) | G4 definition → H1/H2 canonicaliser, G5 build, C1 URL normalisation (consistency check) | versioned rules for case, IDNA/punycode, trailing dot, default ports, `www.` aliasing, path normalisation, public-suffix list version; the sort-key definition |
| **CT-G4-06** | `AttributeIndex` projection (KE) | F5 build (G4 format) → F5 planner and exact operators | per (type, predicate@version, KE shard): equality bitmaps; three-valued range index over `[lo, hi]`; presence bitmap; per-value counts; applied watermark (CT-067) |
| **CT-G4-07** | `GeoIndex` projection (KE) | F5 build (G4 format) → F5 planner, view (c) listing renderer, QC-10 | sorted `(cell_id_l30, entity_ordinal)`, fixed-point coordinates, shape coverings for `geo_shape`; Hilbert-range partition map; watermark |
| **CT-G4-08** | `SeriesStore` projection (KE) | F5 build (G4 format) → F5, Agent Monitors (CT-025), entity pages via FC-2 | chunks per `(entity, predicate, source)`, roll-ups, period-sliced range index; watermark |
| **CT-G4-09** | Capability-matrix fields for dedicated indexes | vertical producers → router (refines CT-040 / CT-B1-14) | per index: `{supports{domains_include, domains_exclude, pub_range, language, moderation, text}, domain_field (e.g. external profile URL host), reject_message}`; the router rejects before dispatch (REQ-B1-36) |

### 3.2 Consumed

- CT-D2-02 `DocMetadata` and CT-D2-06 category taxonomy + public mapping (`22_D2`); CT-D3-05 `SafetyLabels` (`23_D3`).
- CT-061 `QueryClassification` (filters with `selectivityEst`) and CT-062 routing policy (H1); CT-065 read-set token; CT-066 web release manifest (views, deletion-bitmap versions); CT-071 suppression record and deny epoch.
- CT-G3-03 `DenseSearch` (filter handle, `filtered_cardinality`, `budget_exhausted`) and the segment ordinal space (`37_G3` D2).
- G1 lexical postings and block metadata (**assumed**: DAAT over per-segment ordinals, block-max metadata per 128-entry block, `advance(target)`; Open questions 1).
- CT-067 KE commit timestamp, watermarks, `t_safe`; CT-F1-7 projection flags and the predicate registry (`29_F1` D3).

---

## 4. Data model

```
FilterView (one per (shard, tier, segment); immutable after build; CT-G4-03)
  segment_id, tier, sort_key_policy_version, ordinal_base, n
  // ordinals: 0..n-1 in URL sort-key order (D1)
  sort_key(doc) = rev_host(doc.served_url) ++ 0x01 ++ norm_path_query(doc.served_url) ++ 0x00 ++ doc_key
      rev_host("blog.Example.com.") = "com.example.blog"     // lower-cased, IDNA A-labels, no trailing dot, no port
  host_dir:     front-coded [ (rev_host, first_ordinal) ]  sorted by rev_host        // binary-searchable
  key_samples:  every 64th sort key (front-coded)          RAM
  key_blocks:   all sort keys, front-coded, 4 KiB blocks   T0 RAM; T1/T2 NVMe
  columns (forward, by ordinal):
     host_id u32 · pub_day u16 (0 = unknown) · pub_flags u8 · lang u16 (0 und, 1 zxx) · lang2 u8 (secondary class, 0 none)
     cat_mask u32 (D2 labels) · pubcat u8 (public-category bits: news, personal site, financial report, publication-web)
     safety u8 (D3 bits; bit 7 = unknown) · elink_types u8 · country_hint u8
  bitmaps (compressed, per value, over ordinals):
     day[d] for every day with docs · lang[l] · lang2[l] · pubcat[c] · safety_unsafe · safety_unknown
  count_table: sparse prefix sums C[lang_class][pubcat_state][mod_state][day_bin]   // day_bin daily ≥ 1990-01-01, monthly before
  checksum

DeadCounts (one per (segment, deletion_bitmap_version); built at P2 with the bitmap)
  dead_table: same shape as count_table, over deleted ordinals only
  dead_rank: cumulative cardinality per 2^16 chunk of the deletion bitmap      // dead ordinals in [a, b) in O(log chunks)

VectorListEntry (inside G3's list blocks; D5 adds the tag lane)
  ord u32 · tag u32 = pub_day u16 | lang_class u8 | (pubcat 4 bits | safety_unsafe 1 | safety_unknown 1 | has_lang2 1 | spare 1)

FilterSpec (CT-G4-01) → compiled per segment into FilterOrdinalSet (CT-G4-02)
  include_iv[]:  sorted, coalesced [a, b) ordinal intervals   (empty include list = all)
  exclude_iv[]:  sorted, coalesced intervals, subtracted
  residual:      day ∈ [d0, d1] ∧ lang matches q ∧ pubcat ∋ c ∧ (¬moderation ∨ safe) ∧ ¬dead
  count:         exact | upper_bound
  set?:          materialised ordinals when count ≤ E_cap

FilterCacheEntry  key = (segment_id, deletion_bitmap_version, spec_digest) → {count, kind, set? | intervals}

FilterStatistics (per release × tier; CT-G4-04)    HostCanonPolicy (release component; CT-G4-05)

KE projections (per KE partition; F5 serves; CT-G4-06…08)
  AttributeIndex[type, predicate@v]:
     eq[value] → bitmap(entity ordinals)                                 // enum, entity_ref, identifier, boolean
     range: lo_slices[], hi_slices[] (range-encoded bit slices), present bitmap, point bitmap (lo = hi)
     value domain: normalised unit (quantity), currency-normalised at fx_table@v (money), days (time)
  GeoIndex[partition = Hilbert range of cells]:
     points: sorted (cell_id_l30 u64, ordinal u32), coords (lat, lng as i32 fixed point, 1e-7 deg)
     shapes: (covering cells at mixed levels → ordinal), exact geometry ref
  SeriesStore[(entity, predicate, source)]:
     chunks: { t_start, Δ-of-Δ timestamps, XOR-coded values, n, min, max, last }  // one chunk per delivery window (F1 D3)
     rollups: month, year (sum | mean | last per predicate's aggregation kind)
     period_index[predicate, period ∈ last 24 periods] → range index over that period's value
```

**Rules.**
- Ordinals are per segment, u32, assigned in `sort_key` order; the trailing `doc_key` makes the order total and deterministic (INV-G3-c). They are shared by every view of the segment (lexical, filter, doc→obs, vector), exactly as `37_G3` §3 requires, and never leave the shard.
- `sort_key` uses the **served URL** of the document version the release indexes (D3's canonical selection), so a filter on a domain matches the URL the result displays (INV-D2-a extended to URLs).
- `unknown` is a value: `pub_day = 0` never satisfies a date filter (`22_D2` D4); `lang = und` satisfies every language filter (`22_D2` D5); `safety.unknown` is excluded by `moderation: true` (PROPOSED, D9).

---

## 5. Findings (research)

### F1 — Exa's filter contract: hostnames, path prefixes and `*.` wildcards; published-date bounds; per-category limits; the subdomain semantics are not stated

**Claim:** Exa documents three forms of domain entry: a hostname (`example.com`), a hostname with a path prefix (`example.com/docs`) or a wildcard subdomain (`*.example.com`), ≤ 1,200 entries per list, to be used "instead of adding a `site:` operator". Date filters keep links published after or before the given date. The `company` and `people` categories do not support the published-date filters, and `people` also does not support `excludeDomains`. The docs do **not** say whether a bare hostname also matches its subdomains (or `www.`), whether `*.example.com` matches the apex, or whether a path prefix is a string prefix or a path-segment prefix.
**Status:** VERIFIED (for the quoted text); the three semantics are UNKNOWN.
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/search.md` (OpenAPI `SearchRequest.includeDomains`, `excludeDomains`, `startPublishedDate`, `endPublishedDate`, `category`, `userLocation`, `SearchResult.publishedDate`); consistent with `03_A3` F7, F10 (probe p10 error text).
**Retrieved:** 2026-11-29T23:51:12Z
**Implication for the spec:** The matcher must support all plausible semantics cheaply and choose one per `HostCanonPolicy` version (D2). The existence of an explicit `*.` form suggests that a bare hostname does *not* include arbitrary subdomains (INFERRED). A one-call contract probe (≤ $0.01) is the resolution (OQ-G4-1, q-candidate).
**Outline delta:** EXTENDS `11_B1` §4.1 (domain semantics need a policy and a probe); CONFIRMS FR-2/FR-3.

### F2 — Compressed bitmaps: 2¹⁶-value chunks, arrays up to 4,096 values, bitmaps above, runs for sorted data; per-container counts

**Claim:** Roaring partitions integers into chunks that "share the same 16 most-significant bits"; array containers hold at most 4,096 values (so they never exceed an 8 kB bitmap container); run containers store `(start, length)` pairs; array and bitmap containers keep a cardinality counter, while run cardinality is summed from run lengths. Array∩bitmap intersection probes each array value in the bitmap; array∩array uses a merge or galloping. The 2016 format adds runs because sorted data has "long compressible runs"; it is "several times faster (up to two orders of magnitude)" than RLE formats (WAH, Concise, EWAH) while compressing better, and is used by Lucene, Spark, Kylin and Druid. The 2014 paper reports compression often ≈ 2× better and intersections up to 900× faster than WAH/Concise.
**Status:** VERIFIED
**Evidence class:** E4 (papers; project site)
**Evidence:** `https://arxiv.org/abs/1603.06549` (abstract); `https://ar5iv.labs.arxiv.org/html/1603.06549` (§ containers, cardinality counters, intersections; first 100k characters read); `https://arxiv.org/abs/1402.6407` (abstract); `https://roaringbitmap.org/about/` ("chunks of 65536 integers"; bitmap, list, or runs).
**Retrieved:** 2026-11-29T23:52:10Z–23:53:40Z
**Implication for the spec:** Host-sorted ordinals turn domain sets into runs, the representation Roaring compresses best; cardinality of a materialised set is a sum of container counters. But an AND over 49,046 chunk pairs is not O(1): exact counts of *broad* conjunctions need a different structure (D4's count table).
**Outline delta:** CONFIRMS `37_G3` OQ-G3-6's "roaring-like" assumption; REFINES it (exact counts for broad conjunctions are not O(containers) cheap).

### F3 — Range indexes over unsorted rows: bit-sliced, range-encoded bitmaps cost rows × slices; sorted data is fastest

**Claim:** Pinot's `RangeBitmap` maps values to unsigned integers (minimum subtracted), stores one bitset per bit position, uses range encoding (complemented bits), and evaluates `<=`, `>` and `between` by OR/AND over slices. "The complexity is linear in the product of the number of rows and the number of slices"; horizontal (chunk-wise) evaluation "usually outperforms a vertical implementation using `RoaringBitmap` by more than 2x". Sorting the data gives the fastest lookups. Reported upgrades were "upwards of 5x" over Pinot's previous range index.
**Status:** VERIFIED (engineering write-up by the implementer; not a peer-reviewed benchmark)
**Evidence class:** E4
**Evidence:** `https://richardstartin.github.io/posts/range-bitmap-index`
**Retrieved:** 2026-11-29T23:52:10Z
**Implication for the spec:** For the web index's date filter, a 16-slice index over 3.21×10⁹ rows touches up to 6.4 GB per evaluation, no better than scanning `pub_day`; per-day bitmaps plus count tables are cheaper for both counting and enumerating (D3). For the KE, rows per partition are 10⁶–10⁷ and predicates are numeric with wide domains, so range-encoded slices are the right structure (D10).
**Outline delta:** EXTENDS `29_F1` D8 ("attribute postings: eq, range and geo encodings") with a concrete range encoding.

### F4 — Assigning document ids in URL order improves inverted-index compression on web data

**Claim:** Ding, Attenberg and Suel (WWW 2010) treat "sorting by URL" as a "simple and fast" heuristic baseline for docID assignment that "achieve[s] good compression", against which their TSP methods achieve "significantly better compression"; they report that on Wikipedia "sorting only gives a minor improvement over random ordering", and they expect "less benefit from reordering by URL sorting" on non-web collections. The URL-sorting method is Silvestri (ECIR 2007), whose full text was not readable.
**Status:** PARTIALLY VERIFIED (Ding et al. read via a local text extraction; Silvestri INACCESSIBLE: Springer redirects to a login, the webis anthology URL returned 404)
**Evidence class:** E4
**Evidence:** `https://archive.cse.lehigh.edu/ding-scalable.pdf` (abstract, §2, §6.2); `https://arxiv.org/abs/1602.08820` (graph-bisection reordering abstract: "significant improvement of the compression rate of graph and indexes over existing heuristics"); `https://link.springer.com/chapter/10.1007/978-3-540-71496-5_12` → HTTP 303 to `idp.springer.com` (not followed).
**Retrieved:** 2026-11-29T23:54:27Z; 2026-11-29T23:53:58Z
**Implication for the spec:** D1's ordinal order is free or positive for G1's postings size. It is not a reason by itself (bisection-style reordering compresses better), but it means D1 does not trade lexical size for filter speed.
**Outline delta:** NEW input to G1 (no G1 note existed).

### F5 — Mature engines separate "lead" from "verify" for filters, and filters do not score

**Claim:** Lucene's `IndexOrDocValuesQuery` runs either the index structure (points or terms) or doc values, "depending which one is more efficient": points when the filter must lead iteration and will be mostly consumed, doc values when another clause already leads and the filter only verifies candidates. Lucene's `FILTER` clause is "Like MUST except that these clauses do not participate in scoring". Elasticsearch filter context decides matches by a yes/no test without scoring and caches frequently used filters. Lucene indexes points with KD-tree-like structures for range, distance, nearest-neighbour and point-in-polygon queries, with a cheap `estimatePointCount`.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/IndexOrDocValuesQuery.html`; `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/BooleanClause.Occur.html`; `https://www.elastic.co/docs/explore-analyze/query-filter/languages/querydsl`; `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/index/PointValues.html`.
**Retrieved:** 2026-11-29T23:52:10Z–23:53:40Z
**Implication for the spec:** The lexical composition rule (D6) and the filter cache (D8) are the established pattern. Our difference: the cost of the filter side is an **exact** count from the compile step, not an estimate.
**Outline delta:** CONFIRMS `12_B4` F13 for the lexical side; EXTENDS G1 (no note yet).

### F6 — Planner statistics: per-column MCVs and histograms, independence by default, multivariate statistics for correlated columns

**Claim:** PostgreSQL stores `most_common_vals` and `histogram_bounds` per column (default limit 100 entries), "normally assumes that multiple conditions are independent", which "does not hold when column values are correlated", and offers multivariate `dependencies`, `ndistinct` and `mcv` statistics, advising them "only on combinations of columns that are actually used in conditions together".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.postgresql.org/docs/current/planner-stats.html`
**Retrieved:** 2026-11-29T23:53:05Z
**Implication for the spec:** Our filter attributes have exactly that shape: language, category and date are used together on almost every query (the language filter is default-on), so a joint count table on that combination is the multivariate statistic worth keeping; domain remains a separate, exactly counted dimension (D3, D7).
**Outline delta:** EXTENDS `40_H1` D5 (H1's independence assumption is replaced by joint counts for the common combination).

### F7 — Block-level min/max and set skip indexes help only when correlated with the sort order

**Claim:** ClickHouse's minmax skip index stores each block's minimum and maximum and is "ideal for columns that tend to be loosely sorted by value". A useful skip index needs a strong correlation between the primary key and the targeted column; without it few blocks are skipped, because a value that occurs even once in a block forces the whole block to be read. Bloom-filter skip indexes trade false positives for skipped blocks.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://clickhouse.com/docs/optimize/skipping-indexes`
**Retrieved:** 2026-11-29T23:53:05Z
**Implication for the spec:** In host-sorted segments, domain predicates are perfectly correlated with the order (intervals), while publication dates are not, so per-block date zone maps in lexical blocks or IVF list blocks (`37_G3` REQ-G3-28) will skip little except for host-clustered archives. They stay a MAY, measured (D5).
**Outline delta:** QUALIFIES `37_G3` REQ-G3-28.

### F8 — Time-series compression: delta-of-delta timestamps, XOR values, 2-hour blocks, 1–2 bytes per sample

**Claim:** Gorilla (VLDB 2015) compresses each point "from 16 bytes to an average of 1.37 bytes, a 12x reduction", using two-hour-aligned blocks, delta-of-delta timestamps (about 96% compress to a single bit) and XOR'd floating-point values; it kept 26 hours in memory, ingesting about 700 million points per minute and serving over 40,000 queries per second at peak. Prometheus groups samples into two-hour blocks, keeps the head block in memory behind a WAL, compacts into longer blocks, stores "an average of only 1-2 bytes per sample", and keeps an index from labels to series per block.
**Status:** VERIFIED
**Evidence class:** E4 (paper; OSS docs)
**Evidence:** `https://www.vldb.org/pvldb/vol8/p1816-teller.pdf` (WebFetch could not parse it; text extracted locally from the downloaded PDF, §2, §4.1); `https://prometheus.io/docs/prometheus/latest/storage/`.
**Retrieved:** 2026-11-29T23:52:55Z (Prometheus); 2026-11-29T23:54:27Z (Gorilla extraction)
**Implication for the spec:** The chunk codec for KE series is settled prior art. Our series are monthly or daily business metrics delivered in vendor windows (F1 `series_chunk`), so the 1.37 B figure does **not** transfer (irregular, low-frequency values XOR badly); 2–8 B/point is our planning range (§2.5).
**Outline delta:** EXTENDS `29_F1` D3/D8 (series projection codec).

### F9 — Hierarchical cell ids make spatial containment a set of integer ranges

**Claim:** S2 cells span levels 0–30 (leaf cells "about 1cm across"), are ordered along a Hilbert curve, and have 64-bit ids whose descendants "occupy a contiguous range" (`range_min()`/`range_max()`); an `S2CellUnion` of mixed-level cells approximates a region, and `S2RegionCoverer`'s `max_cells` (default 8) trades accuracy for cell count. Level 13 cells average 1.27 km² (≈ 0.85–1.2 km edges), level 16 ≈ 0.02 km² (≈ 106–153 m). H3 offers hexagons: resolution 9 averages 0.105 km² (4.8×10⁹ cells), resolution 7 5.16 km².
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://s2geometry.io/devguide/s2cell_hierarchy`; `https://s2geometry.io/resources/s2cell_statistics`; `https://h3geo.org/docs/core-library/restable`.
**Retrieved:** 2026-11-29T23:52:30Z–23:53:40Z
**Implication for the spec:** A radius or area query becomes ≤ 8–16 binary-searched ranges over one sorted `u64` array plus an exact distance test; the same Hilbert order gives a natural range partitioning of the projection (D11). Hexagons give uniform neighbours, useful for aggregation, but no contiguous-descendant property; they are the alternative.
**Outline delta:** EXTENDS DI-129 ("geo as a two-stage candidate + exact test") and `29_F1` D8.

### F10 — Count-min sketches only over-estimate, with error ε·N at probability 1−δ

**Claim:** A count-min sketch with width ⌈e/ε⌉ and depth ⌈ln 1/δ⌉ "may overestimate, but never underestimate the true count in a point query", by at most εN with probability 1−δ (Cormode and Muthukrishnan, 2003/2005).
**Status:** PARTIALLY VERIFIED (encyclopedia summary read; the primary paper at `dimacs.rutgers.edu` failed twice with "Socket is closed", and a Princeton mirror returned 404: **INACCESSIBLE**)
**Evidence class:** E4 (secondary)
**Evidence:** `https://en.wikipedia.org/wiki/Count%E2%80%93min_sketch`; failed: `http://dimacs.rutgers.edu/~graham/pubs/papers/cm-full.pdf`, `https://dimacs.rutgers.edu/~graham/pubs/papers/cm-full.pdf`, `https://www.cs.princeton.edu/courses/archive/spring04/cos598B/bib/CormodeM-CountMin.pdf`.
**Retrieved:** 2026-11-29T23:55:10Z
**Implication for the spec:** H1's tail estimate only needs an upper bound. Because we know every host's exact count at publication, "smaller than the smallest heavy hitter" is an exact, deterministic upper bound at zero memory, so the sketch is unnecessary (D7).
**Outline delta:** REFINES `40_H1` D5 (no count-min).

### F11 — Exa (2024) built filters as inverted indexes from value to document ids and searched only the matching documents

**Claim:** Exa's 2024 vector database post lists efficient metadata filtering (for example by date range or by domain) as a requirement. It builds an inverted index per filterable value, "hashmaps from the filterable value to a list of document IDs", and when a filter is given runs the search only over the matching documents; it says its clustered, compressed methods "fit nicely with filters", unlike HNSW. The public Search API's domain filters accept path prefixes since 2025-08-04 (`03_A3` F7 changelog).
**Status:** VERIFIED (DISCLOSED, 2024-12-17; re-fetched)
**Evidence class:** E1
**Evidence:** `https://exa.ai/blog/building-web-scale-vector-db`; `04_A4` F4 (same post); `03_A3` F7.
**Retrieved:** 2026-11-29T23:53:05Z
**Implication for the spec:** Lens material only (Q-5/Q-21). Our structures agree with "value → doc ids" for selective predicates, and add (a) host-ordered intervals for domains, (b) count tables for broad conjunctions, and (c) inline tags so broad filters are tested in the scan rather than pre-selected. Exa's current mechanism at 10¹¹ documents is UNKNOWN.
**Outline delta:** CONFIRMS `04_A4` F4 for filters; lens.

---

## 6. Design on one page

```
 request fields ──▶ H1: FilterSpec (CT-G4-01; canonical, HostCanonPolicy@v, digest) ──▶ H2 scatter (≈ 47 shards)
                        │ selectivityEst ← FilterStatistics (CT-G4-04; exact heavy hosts + tail bound + count table)
                        ▼
 per shard, per segment: FILTER COMPILER  (cache: (segment, dbv, digest) → result, D8)
   domains → binary search host_dir / key_samples (+1 NVMe block per path bound) → include_iv ∖ exclude_iv
   attrs   → residual predicate on {day, lang, pubcat, safety}
   count   → no domains:                count_table − dead_table                            EXACT  O(1)
             Σ|include_iv| ≤ S_scan:     scan forward columns over intervals (sequential)    EXACT
             Σ|exclude_iv| ≤ S_scan:     table count − matches inside excluded intervals    EXACT
             otherwise:                  min(Σ|iv|, table count) − dead                      UPPER BOUND
   set     → materialised only if count ≤ E_cap (lead predicate: intervals or day/lang bitmaps; verify the rest)
                        │
        ┌───────────────┼─────────────────────────────┬───────────────────────────────┐
        ▼               ▼                             ▼                               ▼
   G1 lexical       G3 dense (D5 of 37_G3)        dedicated index (view d)        deny set (CT-071)
   m ≤ df_min:      m = 0 skip · m ≤ E_max EXACT   capability matrix (CT-G4-09):    before shard top-k
   filter leads     else FILTERED-IVF:            400 before dispatch              (G3 D10, G1)
   else BMW leads,  list entry = ord + 4 B tag ──▶ tag test (sequential) ∧ interval merge-walk ∧ dead
   skips blocks     budget B_f → budget_exhausted → H2 escalation → compiler materialises set → EXACT
   outside iv
        └──────────────▶ shard re-check of every returned candidate (INV-G3-b) ──▶ H3 fusion ──▶ H5 post-check
                          (boundary days, Snapshot version metadata, INV-D2-a)

 KE (F5 serves; G4 formats; per-partition projections with watermarks, CT-067):
   AttributeIndex: eq bitmaps · three-valued range over [lo, hi] · presence  → yes / no / unknown sets
   GeoIndex: sorted l30 cell ids, Hilbert-range partitions · covering ≤ 8–16 cells → exact distance/containment
   SeriesStore: Δ-of-Δ + XOR chunks · month/year roll-ups · period-sliced range index (last 24 periods)
```

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Why the ordinal order is the most important filter decision

**Mechanism.** A domain filter is a predicate on the URL. Under `doc_key` (hash) order, the documents of `example.com` are scattered across the segment, so the include set is an arbitrary bitmap: its count needs a per-host posting, its intersection with an IVF list is a random probe per entry, and a 1,200-entry list is the OR of 1,200 postings. Under **reversed-host, then path** order:

- `example.com` (exact host) = keys in `[com.example\x01, com.example\x02)`: one interval;
- `*.example.com` (proper subdomains) = `[com.example., com.example/)` (`'/'` is `'.'` + 1): one interval, covering every subdomain at any depth, including `*.blogspot.com`-style suffixes with millions of hosts;
- apex + subdomains = `[com.example\x01, com.example/)`: still one interval, because the two are adjacent;
- `example.com/docs` = `[com.example\x01/docs, com.example\x01/docs\xff…)`: one interval (string-prefix semantics; a path-segment semantics is the union of `= /docs` and `/docs/…`, two adjacent intervals).

So every entry is one or two intervals, found by binary search: the host part in the front-coded `host_dir`, the path part in the RAM key samples plus one 4 KiB key block per bound (NVMe for T1/T2). A list of n entries is a sorted, coalesced union of ≤ 2n intervals; `excludeDomains` subtracts another union; the result is an interval union whose exact size is Σ(b−a). Complement is free.

**What G3 relied on, and why it survives.** `37_G3` assigns ordinals "in `doc_key` order" (§3) and uses four properties:
1. lists sorted by ordinal: any total order works;
2. linear compaction (D6): each input segment is sorted by `sort_key`, so the output order is a k-way merge, and each list's entries remap monotonically per input, so per-list merging stays linear with no distance computation;
3. determinism (D9): `sort_key` is a pure function of the served URL and `doc_key`;
4. ties broken on `doc_key`, never ordinal: unchanged.

T0's `ordinal<<4 | slot` packing is unaffected. The only change is one sentence and one input to G5's build (CF-G4-1).

**Why not host-affine sharding.** Placing all of a host's documents on one shard would let H2 skip shards for small include lists. It breaks two things: G3's k_s rule ⌈K/n + 4√(K/n)⌉ assumes documents of a query's top-K are spread uniformly over shards (topically correlated hosts would concentrate them), and hot hosts (encyclopedias, forums, video sites) would create hot shards. The doc→shard map stays hash-random (G5); host order lives *inside* the segment. **Switch when** domain-restricted queries dominate the mix *and* a per-host k_s correction is measured safe; that is a C3 private-corpus question, where tenant affinity is natural (§11).

**Invariant.** INV-G4-b (filter determinism); INV-11 (one ordinal space per segment for every view, so the filter, lexical and vector views agree per document).
**Decision.** D1.

### 7.2 Canonicalisation: the same string must mean the same set at request time and build time

**Mechanism.** H1 canonicalises request entries and G5 canonicalises served URLs with the **same** `HostCanonPolicy@v`, named in the manifest. Rules: lower-case the host; IDNA A-labels; strip a trailing dot and default ports; reject entries with schemes or queries only if the contract does (Exa's docs show bare `example.com`; a pasted `https://example.com/` is accepted and normalised, with an `extended` warning); `*.` only as a leading label. Path normalisation follows C1's URL policy so `sort_key` paths and entry paths compare as bytes.

**Semantics defaults (PROPOSED, compat-safe, pending OQ-G4-1).**
- A bare hostname matches that host **and its `www.` variant** (`www.example.com` ⇄ `example.com`). Two intervals.
- `*.example.com` matches proper subdomains **and the apex**. One interval. This is the reading least likely to drop results an agent expects; it errs towards inclusion for `includeDomains` and towards exclusion for `excludeDomains`, which are both the user's stated intent.
- A path prefix is a **byte prefix** of the normalised path, as the word "prefix" says.
Each choice is one interval rule, so changing it after the probe is a policy version bump, not a rebuild (sort keys do not change).

**Registrable domains.** Statistics aggregate subdomains under their registrable domain using a pinned public-suffix list version, because "there was and remains no algorithmic method" to find that boundary (`https://publicsuffix.org/learn/`, retrieved 2026-11-29T23:53:40Z). The filter itself never uses the PSL: `*.co.uk` is a legal, broad entry, and the interval rule handles it.

**Invariant.** INV-20 (the request string is the constraint; nothing widens or narrows it silently); INV-8 (normalisation that changes meaning is warned in `extended`).
**Decision.** D2.

### 7.3 Exact counts: what is cheap, what is not, and the contract G3 can rely on

**Mechanism.** G3 needs m = |F ∩ live ordinals| per segment to choose skip / EXACT / FILTERED-IVF (`37_G3` D5), and H2 needs m to decide an escalation. Three cases cover nearly all traffic:

1. **No domain filter** (most queries: language by default, sometimes date, category, moderation). The count table gives `C(lang, pubcat, mod, [d0, d1])` from two prefix sums; subtract the same cell of `dead_table`. Exact, O(1). Language matching includes `und`, `zxx` and the secondary-language set: three table lookups, summed (the classes are disjoint by construction: primary = q; primary ∈ {und, zxx}; primary ∉ {q, und, zxx} ∧ lang2 = q).
2. **Small include list** (Σ|include_iv| ≤ S_scan = 10⁷). Scan the forward columns `pub_day`, `lang`/`lang2`, `pubcat`, `safety` over the intervals, sequentially, and subtract dead ordinals (dead-rank gives the dead count per interval; a dead ordinal inside a matching run is tested against the bitmap word already in cache). ≈ 5 B/ordinal → ≤ 50 MB → ≤ ≈ 2.5 ms. Exact, and it produces the set at the same time.
3. **Small exclude list, no include list** (Σ|exclude_iv| ≤ S_scan): case 1's count minus case 2's scan over the excluded intervals. Exact.

The remaining case is a **large include list** (a 1,200-host news allow-list covering 5% of a T2 shard is 1.6×10⁸ ordinals) combined with attribute filters. Then the compiler reports `upper_bound = min(Σ|iv|, table count) − dead`. If that bound is ≤ E_max, G3 takes EXACT anyway (the set is materialised by scanning, case 2 with a larger scan). If it is > E_max, G3 takes FILTERED-IVF, which is right unless the attributes are strongly anti-correlated with the hosts (Japanese pages inside US news hosts). That case surfaces as `budget_exhausted`; H2's escalation then asks the compiler to materialise the set, bounded by `E_esc` and the scan cost, and the result is cached for the segment (D8).

**Why not "exact always".** Exact AND-cardinality of two dense compressed bitmaps on a T2 shard is ≈ 49k chunk pairs × ≈ 0.3 µs ≈ 15 ms, and a three-way conjunction doubles it (§2.3). The language filter is broad and default-on, so "exact by bitmap AND" would put ≈ 15–30 ms of CPU on most T2 shard-queries, against a 15 ms per-shard CPU allocation (`cpu_ms_shard_t2`). The count table makes the common broad case exact at O(1); intervals make the domain case exact by sequential scan; only the rare large-list × anti-correlated case pays an escalation.

**The contract (refines OQ-G3-6).** `count.kind = exact` in cases 1–3; otherwise `upper_bound` with `value ≥ m` always (INV-G4-a). G3's switch uses `value` in both cases: an upper bound ≤ E_max is safe for EXACT, and an upper bound > E_max is FILTERED-IVF with escalation. The count excludes deletion bitmaps but not the read-time deny delta (≤ `D_max` behind), so it may exceed m by the handful of documents suppressed since the last release; the shard's deny check before top-k removes them (G3 D10).

**Day boundaries.** Filters are day-granular in the index (`pub_day`); a bound with a time (`2026-11-29T15:00Z`) includes the whole boundary day as candidates and H5's post-check on the hydrated `t_pub` decides (`22_D2` D12). Counts are therefore upper bounds by at most two days' documents when a bound carries a time component; the compiler marks them `upper_bound`. Day bins before 1990 are monthly, so a pre-1990 boundary is likewise an upper bound (rare).

**Invariant.** INV-G4-a (count soundness), INV-G3-b (filter exactness is independent of the count's kind).
**Decision.** D4.

### 7.4 Making FILTERED-IVF tests sequential: inline tags

**Mechanism.** FILTERED-IVF reads list blocks in centroid order, 32 entries per block, ordinals sorted within each list (`37_G3` §6.3). G3 assumed a "bitmap test" per entry. Over 3.21×10⁹ ordinals, any per-entry lookup into a per-ordinal structure (bitmap, forward column) is a cache miss: list entries are sparse across the ordinal space (≈ 3,065 entries per list over 3.2×10⁹ ordinals), so consecutive entries almost never share a cache line. At 5.9×10⁵–4×10⁶ entries per shard-query that is 4.7–32 ms with ten misses in flight, more than the whole per-shard CPU allocation at the budget end.

D5 stores a 4-byte tag beside each list entry's ordinal: `pub_day` (u16), a language class (u8: the 254 commonest languages plus "other", with `has_lang2`), public-category bits, and two safety bits. The tag lane is read in the same pass as the ordinal lane, so the date, language, category and moderation tests are SIMD compares on bytes already streaming. Domain tests use the interval array: list entries are ordinal-sorted, so a pointer walks the ≤ 2,400 intervals monotonically (≤ 19 KB, cache-resident). What stays random is G3's deletion-bitmap test; we recommend applying it after stage A to the M_A survivors (2,000 per shard) with M_A over-provisioned by the dead fraction (≤ 15% before compaction), which removes the last per-entry random access (G4-DI-3 to G3).

Rare cases fall back to exact checks after stage A: a language outside the 254 classes ("other") or a `lang2` match, and a category outside the four tag bits, are confirmed on the forward columns for survivors only. The language filter passes `und`, so `und` has its own class value.

**Cost.** 424 GB per replica (≈ 4% of a vector's 136 B/vector RAM), 2.12 TB over five replicas, ≈ $11.9k/month. It is charged inside the 96 B metadata line (§2.2). Tags are immutable per segment, like codes: a document whose metadata changes gets a new version in a delta segment (D2's materiality gate decides when), so per-document agreement holds (INV-11).

**Zone maps.** Per-block min/max of `pub_day` inside list blocks (`37_G3` REQ-G3-28) skip little because dates are not correlated with centroid lists (F7), and the tag test is already cheaper than a skip decision. They stay a MAY, gated by measured entries-skipped on S-QC13 date buckets. Host-bucket summaries per list block become exact interval-range checks under D1 (min/max ordinal per block against the interval array), which is cheap and useful for include lists: a block whose ordinal range misses every interval is skipped without reading its tags.

**Invariant.** INV-G3-b (no candidate outside F: the tag is a pre-test, every survivor is re-checked against the forward columns before return), INV-11.
**Decision.** D5.

### 7.5 Lexical composition: who leads, and why WAND stays exact

**Mechanism (assumes G1's DAAT, block-max postings over the segment ordinals).**
- **Filter leads** when the compiled set is small: `m ≤ df_min`, where `df_min` is the document frequency in this segment of the query's rarest required or scoring term (both known exactly). The set's iterator (interval walk or materialised bitmap) drives; each term's postings `advance(target)` to the next filter ordinal; BM25 is computed only for filter members. Cost O(m × terms × log block). This is the Lucene "good lead iterator" case (F5), with an exact cost on the filter side.
- **Terms lead** otherwise: block-max WAND (or MaxScore) runs as usual, with two filter hooks. (1) Before decoding a posting block, intersect its `[first_ord, last_ord]` with the include intervals; skip blocks outside them (domain filters skip whole blocks because they are ordinal-contiguous). (2) A candidate that passes the score threshold is checked against the residual predicate on forward columns before it enters the top-k heap; access is monotone in ordinal order, so these reads stream.
- **Exactness.** Dynamic pruning is exact if every skipped document cannot beat the current k-th score. With a filter, the heap contains only filter members, so the threshold θ is the k-th best *filtered* score, and skipping documents whose upper bound is ≤ θ remains safe. Filtering never raises θ wrongly; it can only make θ rise more slowly, which costs time, not correctness. That slowness is exactly why selective filters switch to filter-led evaluation.
- **Fresh-lane deltas** are small segments; they always run filter-led or as a plain scan.
- **`includeText` / `excludeText`** (deprecated) stay H1's design: lexical must / must-not terms on the lexical generator plus a post-check on the content the reranker reads (`40_H1` D5). The dense generator does not receive them as ordinal sets; the post-check enforces them before return. A future non-deprecated text filter would compile to a term-posting set and join the FilterOrdinalSet (OQ-G4-5).

**Invariant.** INV-20; INV-G3-b (the lexical generator obeys the same exactness rule).
**Decision.** D6.

### 7.6 Statistics for routing: exact, small, release-aligned

**Mechanism.** H1 needs selectivity to pick the class (QC-13 when s < 10⁻⁴), tier order (lite reads T0+T1 first) and deadline (`40_H1` D5). Publication already knows every host's exact count per tier (a by-product of the build). G5 publishes `FilterStatistics` per release and tier:
- the top 10⁷ hosts exactly, plus registrable-domain aggregates (Σ over subdomains, PSL-pinned) so `*.example.com` and bare-host-plus-`www` are exact for every heavy domain;
- `tail_bound`: the smallest count in the table. A host absent from the table has fewer documents than this, exactly. For a list of n tail hosts, the upper bound is n × tail_bound;
- path prefixes: upper-bounded by their host's count;
- the global count table (Σ of segment tables minus dead tables), so date × language × category × moderation selectivity is exact, not an independence product (F6);
- domain × attribute joint selectivity: the minimum of the two marginals (an upper bound), as H1 proposed; no correlation estimate is attempted, because the shard computes the exact value anyway.

**Why no sketch.** Count-min also only over-estimates (F10), costs width × depth counters, and its error is probabilistic. The tail bound is deterministic, zero-memory and exact as a bound. **Switch when** H1 needs *point* estimates for tail hosts (for example to price a query); then a sketch or a second table tier earns its memory.

**Release alignment.** Statistics are keyed by `release_id` and bound through the read set like any manifest component, so a plan's estimate and its execution see the same release (INV-11). A missing or stale table makes H1 assume "broad" (post-filter + over-fetch), which costs recall, never a violation (`40_H1` D5 failure mode).

**Decision.** D7.

### 7.7 Caching filter results per segment

**Mechanism.** Agents reuse filter sets: a research agent configured with a news allow-list sends the same 200–1,200 hosts on every call; monitors send the same `includeDomains` on every run (`11_B1` §4.7 Monitors carry `includeDomains`/`excludeDomains`). The compile cost for a long list is ≈ 3 ms per shard-query across 10 segments (§2.3), plus up to 2 × entries NVMe key-block reads for path bounds. The shard keeps an LRU cache keyed by `(segment_id, deletion_bitmap_version, spec_digest)` → `{count, kind, intervals or set}`.
- Segments are immutable after activation (INV-3; `37_G3` REQ-G3-13), so an entry is valid for the segment's lifetime; a new deletion-bitmap version is a new key.
- The domain part (intervals) is keyed without the deletion-bitmap version, so it survives releases; counts are recomputed cheaply from it.
- Removal is not cached: the deny set is applied per request before top-k (CT-071), so a cached set can never leak a suppressed document (INV-4).
- Size: PROPOSED 1 GB per T2 shard (0.14% of usable RAM), a K2-tuned parameter. Hit rate is unknown (E5); K2 measures it (REQ-G4-17).

**Decision.** D8.

### 7.8 Semantics of each attribute (one table)

| Attribute | Index-side test | Exactness at the index | Post-check | Source |
|---|---|---|---|---|
| Domain (host, `*.`, path) | interval union | exact | none needed; H5 rechecks the served URL under the same policy (cheap) | D1, D2 |
| `publishedDate` range | `pub_day ∈ [d0, d1]`, `pub_day ≠ 0` | exact at day; boundary days inclusive when a bound has a time | H5 on hydrated `t_pub` (boundary days); Snapshot: on the returned version's `t_pub` | `22_D2` D4, D12 |
| Language | primary = q ∨ primary ∈ {und, zxx} ∨ lang2 = q | exact | none | `22_D2` D5; `40_H1` D5 |
| Category (web slices) | `pubcat` bit from the public mapping at `mapping_version` | exact for the mapping version in the manifest | none | `22_D2` D6; CT-D2-06 |
| `moderation` (C1) | `safety` unsafe bits = 0 and unknown = 0 | exact | none | CT-D3-05; D9 |
| Entity type (web side) | `includeDomains: ["{entityHost}/person"]` (path interval), or `elink_types` for documents with entity links (publication fusion) | exact | none | `11_B1` §4.10 |
| `userLocation` | **not a filter**: country localises ranking (`country_hint` feature); coordinates route near-me intent to the KE geo generator (Places) | n/a | n/a | F1 (`userLocation` text); `11_B1` §4.1 |
| Text include/exclude (deprecated) | lexical must / must-not; dense: none | word-level, as documented | post-check on reranker content | `40_H1` D5 |
| Tenant scope (C3) | segment- or corpus-level (private corpora are separate segments) | exact | none | Q-33 |

**Snapshot (C2).** Candidates come from the current release R, filtered on R's metadata, while content and metadata come from the newest observation with `t_fetch ≤ t` (`14_B3` RM-S). A historical version may carry a different `publishedDate` or URL. H5 re-applies the date and domain predicates to the returned version and drops disagreements with `SNAPSHOT_FILTERED` (REQ-B1-50's existing code), so a Snapshot result never violates the filter it was asked for (INV-D2-a under RM-S).

### 7.9 KE attribute indexes: three-valued ranges

**Mechanism.** F1's predicate registry declares projection flags (eq / range / geo) per predicate (`29_F1` D3). The attribute projection indexes the **truth-selected statement** per (entity, predicate) at the projection's applied timestamp; MVCC and as-of reads go to the tables (`14_B3` D8). Per KE partition (F1: `(primary type, H(entity_id) mod N)`):
- **Equality** (`enum`, `entity_ref`, `identifier`, `boolean`): value → compressed bitmap of entity ordinals, with per-value counts for the planner.
- **Range** (`quantity`, `money`, `time`, `interval`): values carry uncertainty (`quantity(decimal, unit, lower, upper)`, `time(instant, precision, before, after)`). Index `lo` and `hi` separately with range-encoded bit slices (F3), plus a presence bitmap. For "employees > 100": **yes** = `lo > 100`; **no** = `hi ≤ 100`; **unknown** = present ∧ ¬yes ∧ ¬no, ∪ ¬present. A bare point value has lo = hi. This is INV-15 made physical: missing or straddling evidence is unknown, never false, and it is exactly the `yes | no | unclear` triple Websets criteria need (`11_B1` §4.6), so verification work is spent only on `unknown` (DI-149's selective-verification arithmetic).
- **Units and currency** normalise at build: quantities to the predicate's unit dimension (`29_F1` D3 normaliser@v); money to a reference currency at a versioned FX table (`fx_table@v`, PROPOSED; a filter in another currency converts at the same table version). The versions are part of the projection definition (INV-2).
- **Cost.** A company partition holds ≈ 5.8×10⁶ rows; a 32-slice index is ≈ 23 MB and evaluates in ≈ 1–2 ms worst case (rows × slices, F3); sparse predicates cost less. Counts for the planner come from the result's container counters (F2) or, for single-predicate estimates, from per-predicate histograms published with the projection (F6's MCV + histogram shape).
- **Exact vs candidate.** Used as an exact filter, the attribute index joins `B_exact`, so the plan reads at `t_safe` including its watermark; used as a candidate generator, it does not hold `t_safe` back and candidates are validated against the tables at `t` (`14_B3` D8). The F5 planner chooses; G4 provides both modes.

**Invariant.** INV-15, INV-3, INV-13, INV-G4-c (proposed: an exact KE filter never returns `unknown` as a match).
**Decision.** D10.

### 7.10 KE geo: coverings, exact checks, partitions along the curve

**Mechanism.** Points (place locations, organisation sites, venues) are stored as level-30 cell ids (≈ 1 cm, F9) in one sorted `u64` array per partition, with fixed-point coordinates for the exact test. Shapes (`geo_shape`: districts, cities, service areas) are stored as mixed-level coverings pointing to the shape.
- **Radius** ("within 2 km"): cover the spherical cap with ≤ 8–16 cells (S2's default `max_cells` is 8; F9), binary-search each cell's descendant range, then test exact great-circle distance. Candidates per query are small (a 2 km cap in a dense city holds thousands of places at most).
- **Area** ("in <a named neighbourhood>", Places listings): resolve the area to a shape (KE entity, `located_in` hierarchy, or vendor polygon), take its covering, then point-in-polygon on candidates. Interior cells of the covering skip the exact test (they are wholly inside).
- **Nearest k** ("coffee near me", `userLocation` coordinates): expanding rings of coverings until k exact results are closer than the ring's inner radius, with a radius cap (PROPOSED 50 km) and an explicit "none within cap" outcome.
- **Composition**: geo yields an ordinal set; it composes with attribute bitmaps (category = cafe, status = open) by intersection, with the smaller side leading, exactly as on the web side.
- **Partitioning.** F1 partitions KE tables by entity hash, which would make every geo query fan out to all 12 nodes. The geo projection is rebuildable and may choose its own layout (`29_F1` D8): **range partitions of the Hilbert-ordered cell space, balanced by point count**, so a city-scale query touches one or two partitions. Dense cities get narrow ranges; oceans get wide ones. Each partition publishes its own watermark; the partition map is part of the projection version.
- **Listings (view c).** The renderer takes ≤ 10 members from the geo + attribute plan at `K_R` (Search) or `K_now` (Contents), orders them deterministically (rank, then entity id) and emits the id-encoded URL (`11_B1` §4.10; `01_A7` F9).

**Why S2-style squares over hexagons.** Contiguous descendant ranges turn containment into integer range scans over one sorted array; hexagons do not nest exactly, so a hexagon covering needs a cell-id set rather than ranges (F9). H3 remains the choice for aggregation grids (heat maps, density priors) if a product needs them.

**Decision.** D11.

### 7.11 KE time series

**Mechanism.** F1 stores one claim per `(source, entity, predicate, delivery window)` whose value is a `series_chunk` (`29_F1` D3). The series projection explodes chunks into a columnar series store:
- **Chunks** use delta-of-delta timestamps and XOR-coded values (F8), one chunk per delivery window, so per-source provenance stays at chunk granularity.
- **Roll-ups** per month and year, with the aggregation kind declared by the predicate (sum for counts, mean for rates, last for levels).
- **Period-sliced range index.** For each series predicate and each of the latest 24 periods, a three-valued range index (§7.9) over the truth-selected value for that period. "Monthly visits > 10⁶ in Oct 2026" or "revenue grew > 20% YoY" (a derived value, if F4 publishes it as a derived statement) is then an exact filter that composes with other attributes; older periods are a scan over the selected entities' roll-ups.
- **Reads**: "the series of entity e" is a chunk fetch by key; "entities whose latest value …" uses the period index; "aggregate over a filtered population" filters first, then reads roll-ups.
- **Live data** (flight-like feeds, view b) is **not** here: live stores serve render-on-request with per-key sequence order (`14_B3` D9).

**Decision.** D12.

### 7.12 Dedicated indexes and the capability matrix

**Mechanism.** The people and company indexes (view d) are entity-backed dense indexes. Exa documents narrower filter sets for them (`03_A3` F10), and their matrix is exact in our contract (`11_B1` §4.1; Q-51; ADR-081). G4's contribution is mechanical:
- each dedicated index declares `CT-G4-09` fields, and the router rejects unsupported filters **before** dispatch with the declared message (REQ-B1-36);
- supported domain filters on `people` (`includeDomains` only) and `company` apply to the indexed **external URL** (the profile or company site), using the same canonicalisation and ordinal-interval machinery (each dedicated index orders its ordinals by its external URL's sort key);
- the publication index (C0) supports every filter, using the same filter view as the web segments.

**Decision.** D9 (folded with semantics).

---

## 8. Decisions

### D1 — Segment ordinals in URL sort-key order (reversed host, path, `doc_key`); hash-random shard placement unchanged

**Decision:** Every segment of every tier (base and delta, web and dedicated) assigns u32 ordinals in `sort_key = rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key` order. All views share the ordinals. The doc→shard map stays hash-random (G5).
**Options considered:** (a) `doc_key` order (`37_G3` §3); (b) **URL sort-key order (chosen)**; (c) host-affine sharding plus (b); (d) graph-bisection reordering (F4).
**Why not the others:** (a) makes domain filters arbitrary bitmaps: per-host postings (≈ 2 B/doc), random probes during FILTERED-IVF, and OR of up to 1,200 postings. (c) breaks G3's uniform-spread k_s rule and creates hot shards (§7.1). (d) compresses postings better but destroys the interval property for domains and is costly at 10¹¹; it can be revisited for lexical-only layouts if G1 measures a large gain.
**Invariant:** INV-11 (one ordinal space per segment); INV-G4-b; INV-G3-c.
**Failure mode:** A sort-key policy change (canonicalisation bug) changes ordinals, so filter and vector views built under different policies disagree. *Mitigation:* `sort_key_policy_version` is in every segment's readiness record and the manifest refuses mixed versions within a segment; a policy change ships as new segments (compaction), never in place.

### D2 — Domain matcher semantics and canonicalisation are a versioned release component

**Decision:** As §7.2: `HostCanonPolicy@v` (CT-G4-05) shared by H1 and the build; defaults: bare host ⇒ host + `www.` alias; `*.d` ⇒ proper subdomains + apex; path ⇒ byte prefix of the normalised path; IDNA, case, trailing dot, ports normalised; a probe fixes the semantics (OQ-G4-1).
**Options considered:** (a) strict string equality; (b) registrable-domain matching via PSL; (c) **policy-versioned interval rules (chosen)**.
**Why not the others:** (a) would make `example.com` miss `www.example.com`, the most common surprise. (b) widens `blog.example.com` to all of `example.com`, which contradicts the documented existence of hostname-level entries and of `*.`.
**Invariant:** INV-20; INV-8 (a normalisation that changes meaning is warned in `extended`); INV-18 (`compat` accepts the documented forms).
**Failure mode:** Our default differs from Exa's actual semantics, so a migrating agent sees more or fewer results. *Mitigation:* the documentation check (REQ-G4-03; a probe only with the reference provider's written permission, Q-51; ADR-081) before C0 sign-off; policy changes are a version bump with no rebuild.

### D3 — Per-segment attribute representation: forward columns, per-value bitmaps, count tables, dead counts

**Decision:** As §4: D2's columns plus safety, entity-link and country bytes; per-value compressed bitmaps for day, language (primary and secondary), public category and safety; a sparse prefix-sum count table over (language class × public-category state × moderation × day bin); a per-release dead-count table and dead-rank index built with each deletion bitmap.
**Options considered:** (a) forward columns only (scan); (b) bitmaps only (Exa-2024-style value → doc ids, F11); (c) bit-sliced range index for dates (F3); (d) multi-level date bins (day/month/year bitmaps); (e) **columns + per-value bitmaps + count tables (chosen)**.
**Why not the others:** (a) costs 6.4 GB per T2 shard to count a date range. (b) makes broad conjunction counts ≈ 15–30 ms (§7.3). (c) touches as many bytes as a scan at 3.2×10⁹ rows (F3: linear in rows × slices). (d) costs ≈ 2× the day bitmaps' bytes and only speeds up materialising wide windows, which are broad and never materialised.
**Invariant:** INV-G4-a; INV-D2-a (columns from the indexed observation's `DocMetadata`).
**Failure mode:** The count table and the columns disagree after a build bug, so G3 picks EXACT for a large set and blows the shard's latency. *Mitigation:* readiness verifies Σ(count table) = n − dead and a sampled recount; K2 alarms on EXACT strategies whose scored entries exceed 2 × E_max.

### D4 — `FilterOrdinalSet`: exact counts in the three common cases, sound upper bounds otherwise, lazy materialisation

**Decision:** As §7.3. Compile per segment: domain intervals; residual predicate; count (`exact` | `upper_bound`, never below m); materialise a set only when count ≤ E_cap = max(E_max, the tier's E_esc) (PROPOSED: lite 2×10⁵, auto 2×10⁶, deep 10⁷); S_scan = 10⁷ ordinals.
**Options considered:** (a) estimates only (sampling, histograms); (b) exact by bitmap AND always; (c) **exact by construction where cheap, bounded otherwise (chosen)**.
**Why not the others:** (a) reintroduces the estimate errors that ACORN-style systems guard against (`37_G3` F8). (b) costs more CPU than the per-shard allocation on default-filtered queries.
**Invariant:** INV-G4-a; INV-G3-b; INV-G3-c (counts in work units, never wall-clock).
**Failure mode:** A large allow-list anti-correlated with the attribute filters produces repeated `budget_exhausted` escalations on many shards, a latency spike. *Mitigation:* the escalation materialises and caches the set per segment (D8), so the second query is cheap; K2 tracks escalations per spec digest; S-QC13 carries an anti-correlated large-list bucket.

### D5 — Inline 4-byte filter tags in vector list entries

**Decision:** As §7.4. Each list entry carries `{pub_day u16, lang_class u8, flags u8}`; FILTERED-IVF tests tags and domain intervals in the scan; survivors are re-checked on forward columns; G3 is asked to move the deletion-bitmap test after stage A.
**Options considered:** (a) random bitmap probe per entry (`37_G3` §6.3 as written); (b) per-attribute partitioned indexes (one IVF per hot filter value; `37_G3` D5 option d); (c) **inline tags (chosen)**; (d) block zone maps only.
**Why not the others:** (a) is latency-bound (§2.3). (b) multiplies vector storage per value. (d) skips little for uncorrelated attributes (F7).
**Invariant:** INV-G3-b; INV-11.
**Failure mode:** A new hot filter attribute (for example a future `country` filter) does not fit the tag. *Mitigation:* one spare bit, a tag-format version in the IndexProfile, and the fallback (exact check after stage A) that keeps correctness while the format grows.

### D6 — Lexical composition: filter-led when m ≤ df_min, otherwise term-led block-max WAND with interval block skipping and residual checks

**Decision:** As §7.5.
**Options considered:** (a) always post-filter the lexical top-k; (b) always filter-led; (c) **cost-based lead from exact counts (chosen)**.
**Why not the others:** (a) under-fills under selective filters (the H-F3 failure). (b) scores every member of a broad filter (the language filter matches half the corpus).
**Invariant:** INV-20; INV-G3-b (lexical candidates obey filter exactness).
**Failure mode:** `df_min` is computed on a non-required term, so the plan leads with a broad filter and runs slowly. *Mitigation:* the lead rule uses only terms the plan treats as required, otherwise the term-led path; G1 owns the definition (Open questions 1).

### D7 — Filter statistics: exact heavy hosts, a deterministic tail bound, exact global count tables; no sketch

**Decision:** As §7.6 (CT-G4-04).
**Options considered:** (a) count-min for the tail (`40_H1` D5); (b) all hosts exact in H1 (4.8 GB); (c) **heavy hosts + tail bound + count tables (chosen)**.
**Why not the others:** (a) gives a probabilistic over-estimate where a deterministic one is free (F10). (b) is 20× the memory for estimates that drive only class and deadline.
**Invariant:** INV-11 (statistics are release-bound); INV-20 (statistics never choose a shard strategy or drop a filter).
**Failure mode:** H1 under-estimates a domain list's selectivity because many tail hosts each sit just under the tail bound. *Mitigation:* the bound is an upper bound, so H1 can only over-estimate a tail list's size (treat it as broader than it is); the shard's exact counts correct the strategy.

### D8 — Per-segment filter-result cache

**Decision:** As §7.7.
**Options considered:** (a) no cache; (b) a request-level result cache only (H2); (c) **per-segment filter cache (chosen)**.
**Why not the others:** (a) repays a ≈ 3 ms compile on every call with a long list. (b) caches whole results, which miss on any query-text change, while the filter set repeats across different queries.
**Invariant:** INV-4 (the deny set is never cached); INV-G4-b.
**Failure mode:** Cache thrash under many distinct long lists. *Mitigation:* admission only for specs whose compile cost exceeds 0.5 ms; LRU by cost saved.

### D9 — Attribute semantics and the dedicated-index capability matrix

**Decision:** The table in §7.8 and §7.12: unknown dates never match; `und`/`zxx` pass the language filter; category via the manifest's mapping version; `moderation` excludes `unknown` safety (PROPOSED); `userLocation` is never a filter; boundary-day and Snapshot post-checks in H5; dedicated indexes declare CT-G4-09 and reject before dispatch.
**Options considered:** for `moderation` and unknown safety: (a) pass unknown; (b) **exclude unknown (chosen)**. For `userLocation`: (i) a geo filter; (ii) **a ranking feature and a Places router hint (chosen)**.
**Why not the others:** (a) lets unlabelled content through a filter whose purpose is safety, the failure users notice. (i) contradicts Exa's text: coordinates are used only for queries "that name no place but depend on where the user is" (F1).
**Invariant:** INV-15, INV-20, INV-8 (an `extended` notice reports how many results were excluded as `unknown` safety, as a count, never per item).
**Failure mode:** A labelling backlog marks many new documents `unknown`, so `moderation: true` hides fresh news. *Mitigation:* D3's labeller is on the L1i path; K2 alarms on the `unknown` share by tier; the count is in the notice.

### D10 — KE attribute projection: equality bitmaps, three-valued range indexes over `[lo, hi]`, presence

**Decision:** As §7.9 (CT-G4-06).
**Options considered:** (a) B-tree / KD-tree per predicate (F5: Lucene points); (b) sorted `(value, ordinal)` arrays; (c) **range-encoded bit slices on lo and hi + presence (chosen)**.
**Why not the others:** (a) and (b) return ordinals in value order, which must then be sorted to intersect with other bitmaps; slices return ordinal-ordered bitmaps that compose directly (F3). None of them is three-valued without the lo/hi split.
**Invariant:** INV-15; INV-G4-c; INV-3 (projection readable only via watermarks and promotions).
**Failure mode:** An FX or unit normaliser change silently shifts which entities match a money filter. *Mitigation:* the normaliser and FX versions are part of the projection definition; a change is a new projection base, promoted through F5's validation and K1's slice gate.

### D11 — KE geo projection: sorted level-30 cell ids, coverings plus exact tests, Hilbert-range partitions

**Decision:** As §7.10 (CT-G4-07).
**Options considered:** (a) per-entity-hash partitions (F1's table layout); (b) **Hilbert-range partitions balanced by point count (chosen)**; (c) hexagonal grid ids (H3); (d) a KD/R-tree per partition.
**Why not the others:** (a) fans every geo query out to all partitions. (c) loses contiguous descendant ranges (F9). (d) is a fine in-partition alternative, but a sorted `u64` array is simpler to build deterministically and to merge.
**Invariant:** INV-3, INV-13 (ordered application per partition), INV-11 (one `t` per plan across partitions).
**Failure mode:** A metro area's partition becomes hot (event traffic). *Mitigation:* split by count *and* by query load at the next base promotion; replicas per hot partition.

### D12 — KE series projection: chunked Δ-of-Δ/XOR storage, roll-ups, period-sliced range index

**Decision:** As §7.11 (CT-G4-08).
**Options considered:** (a) series as plain claims (one per point); (b) an external time-series database as a separate stack; (c) **a series projection under the KE's watermark protocol (chosen)**.
**Why not the others:** (a) explodes the claim count that F1 bounds with chunks. (b) adds a store outside `t_safe`, so a plan joining series to attributes could read two versions (`14_B3` D8 forbids mixing).
**Invariant:** INV-3, INV-11, INV-15 (a missing period is unknown, never zero).
**Failure mode:** A vendor restates a historical window, so period indexes disagree with chunks. *Mitigation:* a restatement is a new claim for that window; the projection rebuilds the affected period slices idempotently on `(key, ts)`.

---

## 9. Trade-offs and alternatives (by mechanism)

| Concern | Options compared | Mechanism difference | Our choice |
|---|---|---|---|
| Domain filter representation | per-host postings · Bloom per block · **ordinal intervals from host order** · host-affine shards | O(entries) bitmaps vs false-positive skips vs exact contiguous ranges vs shard pruning | intervals (D1); shard pruning rejected for k_s and hot-shard reasons |
| Date filter | forward scan · bit-sliced range (F3) · multi-level bins · **day bitmaps + count table** | bytes touched per count; cost of enumerating a narrow window | day bitmaps + table (D3) |
| Broad-conjunction counts | independence product (F6) · bitmap AND · sampling · **joint count table** | estimate vs 15 ms exact vs probabilistic vs O(1) exact | joint table |
| Filter test inside ANN scan | random bitmap probe · per-value indexes · zone maps (F7) · **inline tags** | cache misses vs storage × values vs correlation-dependent skips vs streamed bytes | inline tags (D5) |
| Lexical composition | post-filter · always filter-led · **cost-based lead (F5)** | under-fill vs scoring broad sets vs exact-cost switch | cost-based (D6) |
| Statistics | count-min (F10) · all-exact · **heavy hitters + tail bound** | probabilistic vs memory vs deterministic bound | D7 |
| KE ranges | B/KD-tree (F5) · sorted pairs · **lo/hi bit slices** | value-ordered output vs ordinal-ordered bitmaps; two-valued vs three-valued | D10 |
| KE geo | hash partitions · **Hilbert ranges** · hexagons (F9) · R-tree | fan-out vs locality; ranges vs id sets | D11 |
| KE series | claims per point · external TSDB · **projection with Δ-of-Δ/XOR chunks (F8)** | claim explosion vs a second consistency domain vs one watermark protocol | D12 |
| **Exa's disclosed approach (E1, 2024-12-17; lens)** | "inverted indexes" per filterable value, "hashmaps from the filterable value to a list of document IDs"; search only matching documents (F11) | pre-selection always | agrees for selective predicates; we add intervals, count tables and inline tags for broad and default filters. Exa's design at 10¹¹ is UNKNOWN |

---

## 10. Failure modes and drills

| id | Fault | Detection | Recovery | Invariant |
|---|---|---|---|---|
| FM-G4-1 | Canonicalisation drift between H1 and the build (e.g. an IDNA library upgrade on one side) | S-QC13 domain bucket violations or zero-result spikes; policy-version mismatch check at admission | admission refuses a spec whose policy version ≠ the manifest's; roll the policy forward on both sides | INV-20, INV-G4-b |
| FM-G4-2 | Count table wrong after a build bug (counts below m) | readiness check Σ = n − dead; sampled recount; EXACT strategies scoring ≫ E_max | reject the segment at P3; rebuild | INV-G4-a |
| FM-G4-3 | Dead-count table missing for a new deletion-bitmap version | readiness refuses activation | the release waits; the previous release keeps serving | INV-3 |
| FM-G4-4 | Large allow-list anti-correlated with attributes causes escalation storms | escalations per spec digest; `budget_exhausted` by bucket | materialise + cache (D8); per-tenant escalation cap with `PARTIAL_RESULTS` | INV-8 |
| FM-G4-5 | Inline tags stale relative to forward columns (tag build from another observation) | per-segment tag/column agreement checksum at readiness | reject segment | INV-11 |
| FM-G4-6 | Statistics table missing or late | H1 falls back to "broad" | recall cost only; alarm on statistics age | INV-20 |
| FM-G4-7 | Boundary-day post-check disabled by a hydration regression | S-QC13 time-bound tests at 00:00Z and with sub-day bounds | release gate fails | INV-D2-a |
| FM-G4-8 | `unknown` safety share spikes | K2 by tier | labeller backlog drain; notice counts | INV-8 |
| FM-G4-9 | KE geo partition hot or watermark stalled | per-partition p99, L6 stall alarm | split at next base; plans using geo as exact read older `t` | INV-3, INV-11 |
| FM-G4-10 | Path-prefix key block read fails (NVMe error) | read error counter | fail the shard-query for that request (never treat the prefix as matching all or none); hedge to another replica | INV-20 |

**Drill A — the 0.001% filter.** *Inject:* `includeDomains: ["rare-host.example"]` (300 docs per T2 shard) ∧ a one-week date window. *Expect:* count exact (case 2), EXACT path in G3, filter-led lexical, ≤ 5 ms filter work per shard, all results inside the window and host.
**Drill B — the anti-correlated allow-list.** *Inject:* 1,200 US news hosts ∧ `language = ja` ∧ last 30 days. *Expect:* upper bound > E_max on most shards, FILTERED-IVF exhausts B_f, H2 escalates, the compiler materialises (scan of ≈ 1.6×10⁸ ordinals, ≈ 40 ms once per segment), the second identical request hits the cache. *Metric:* escalation rate and cache hit per digest.
**Drill C — canonicalisation split.** *Inject:* deploy a policy v+1 to H1 only. *Expect:* admission rejects with a 503-class internal error and no wrong results; alarm.

---

## 11. Evolution (v0 → design point → 10×)

| Stage | Scale | Filter view | KE indexes |
|---|---|---|---|
| v0 (reference build) | 5×10⁶ docs, one host | the same segment layout (host-ordered ordinals, columns, bitmaps, count table) on one machine; forward-scan counts are fine at this size but the code path is the design-point path | eq bitmaps and a sorted cell array in one process; series as chunks |
| prior (10⁹) | 1 shard per tier | inline tags introduced with FILTERED-IVF; statistics table | range slices; geo single partition |
| design point (10¹¹) | 55 shards × 5 replicas | everything in this note | Hilbert-range geo partitions; period indexes |
| 10× (10¹²) | T2 lists on SSD (`37_G3` D11) | tags move with the lists (they are part of the entry); count tables unchanged; host directory per segment grows sub-linearly; consider a per-host-bucket summary per list block | geo and attribute projections scale by partition count |
| C3 private corpora | tenant segments | tenant scope as a segment-level filter; host-affine or tenant-affine placement becomes reasonable because tenant corpora are small | tenant-scoped projections |

What deliberately stays the same at every stage: the canonical `FilterSpec`, the host-ordered ordinal space, exact-or-bounded counts, the lead/verify rule, and post-checks at hydration.

---

## 12. Invariants upheld

| INV | How this design upholds it |
|---|---|
| INV-3 | filter views, dead counts and KE projections are readable only through the manifest or watermarks; readiness refuses inconsistent artifacts |
| INV-4 | the deny set is applied per request before top-k and never cached; host- and prefix-scoped suppressions can be applied as ordinal intervals with the same machinery (an optimisation; the deny set stays authoritative) |
| INV-7 | date filters use the publication clock only; boundary handling names `t_pub`; Snapshot uses the observation clock for versions and re-checks `t_pub` |
| INV-8 | normalisation warnings, `moderation` unknown counts and escalation outcomes are disclosed; suppression is not |
| INV-11 | one ordinal space per segment for every view; columns and tags from the indexed observation; statistics bound to the release |
| INV-15 | unknown dates never match; three-valued KE ranges; missing series periods are unknown |
| INV-17 | filter views are per tier; a tier move is a delete in one tier's dead table and an add in another's segment, in one manifest |
| INV-20 | `FilterSpec` holds only request fields; statistics never relax or choose strategies; capability-matrix rejections are loud |
| INV-G3-b | every generator re-checks against forward columns before returning; tags and intervals are pre-tests |
| INV-D2-a | hydration and filters read the same `DocMetadata` row; Snapshot post-check |
| **INV-G4-a (proposed)** | **Count soundness:** a `FilterOrdinalSet` count marked `exact` equals the number of live ordinals matching the spec; one marked `upper_bound` is never below it |
| **INV-G4-b (proposed)** | **Filter determinism:** a `FilterOrdinalSet` is a pure function of (segment, deletion-bitmap version, canonical spec, policy versions) |
| **INV-G4-c (proposed)** | **Three-valued exactness in the KE:** an exact KE filter never returns an entity whose value is unknown or straddles the bound as a match |

---

## 13. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Exa blog, 2024-12-17; F11): inverted indexes from each filterable value to document ids, and the vector search runs only over matching documents; filters were a stated requirement ("between 2022 and 2023, or from reddit.com and youtube.com").
> - **DOCUMENTED** (API reference, as of 2026-11-29; F1): hostnames, path prefixes and `*.` wildcards, ≤ 1,200 each; people and company reject date filters.
> - **UNKNOWN**: whether a bare hostname matches subdomains; the current filter engine at 10¹¹.

---

## Open questions

1. **OQ-G4-1 · Domain semantics** (operator q-candidate; B1, documentation or a permitted probe). Does a bare hostname match `www.` and other subdomains? Does `*.example.com` match the apex? Is a path prefix a byte prefix or a path-segment prefix? *Default (D2):* host + `www.`; subdomains + apex; byte prefix. *Resolution:* three `includeDomains` probes on a known multi-subdomain site (≤ $0.03 at lite prices; needs a brief that grants the API key).
2. **OQ-G4-2 · G1 interface** (G1, X2). `35_G1` did not exist at writing. D6 assumes DAAT over per-segment ordinals, block-max metadata per block with `[first_ord, last_ord]`, `advance(target)`, and exact per-segment `df`. G1 confirms, and confirms that host-ordered ordinals (D1) are acceptable for its compression and pruning (F4 suggests positive).
3. **OQ-G4-3 · G3 deltas** (G3, X2). D1 changes `37_G3` §3's ordinal order; D4 refines OQ-G3-6 (exact or upper-bound counts); D5 adds the tag lane and asks that the deletion test move after stage A. G3 and X2 accept or redirect (CF-G4-1, CF-G4-2).
4. **OQ-G4-4 · `moderation` and unknown safety** (B1, D3). Exclude `unknown` (D9 default) or pass it? Exa's behaviour is unknown.
5. **OQ-G4-5 · Text filters on the dense generator** (H1, B1). Deprecated `includeText`/`excludeText` are post-checked only. If they ever become first-class, they compile to a term-posting set in `FilterOrdinalSet`.
6. **OQ-G4-6 · `obs_id` residence** (G5, B2). RAM vs NVMe for T2's doc→obs map (8 B/doc, 0.72 TB per replica).
7. **OQ-G4-7 · FX and unit normalisation ownership** (F1, F4). D10 assumes a versioned FX table for money filters; F1 or F4 owns its source.
8. **OQ-G4-8 · Country filter** (B1). Exa has no country filter; `userLocation` country localises ranking. If a future contract adds one, it needs a tag bit (D5 spare) and a D2 country field.
9. **OQ-G4-9 · Hit rate of the filter cache and the share of requests with domain filters** (K2). Unknown; both size D8 and the S_scan constant.
10. **Unread for this row:** Silvestri (ECIR 2007; Springer login redirect, anthology 404) and the Cormode–Muthukrishnan paper (DIMACS socket closed twice, Princeton mirror 404). Neither is cited beyond the secondary statements in F4 and F10.

---

## Spec requirements emitted

1. **REQ-G4-01 (MUST, C0)** Every segment assigns ordinals in `sort_key = rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key` order under a named `sort_key_policy_version`, shared by all of the segment's views. *Acceptance:* a per-segment order check at readiness; mixed policy versions within a segment are refused.
2. **REQ-G4-02 (MUST, C0)** Domain entries compile to ordinal intervals under `HostCanonPolicy@v` (CT-G4-05), identical in H1 and the build; the manifest names the version and admission refuses a mismatched spec. *Acceptance:* a golden table of entries (IDN, ports, trailing dots, `*.`, paths) → intervals; a mismatch test.
3. **REQ-G4-03 (MUST, before C0 sign-off)** The bare-host, wildcard-apex and path-prefix semantics are checked against the reference's documentation (S-016; S-051), or by contract probes only with the reference provider's written permission (Q-51; ADR-081 item 2), and recorded as the default policy version. *Acceptance:* a dated documentation check, or a dated probe log made under that permission; policy version updated.
4. **REQ-G4-04 (MUST, C0)** The filter view stores D2's columns with D12's encodings, the safety, entity-link and country bytes, per-value bitmaps (day, language, secondary language, public category, safety) and a count table, all derived from the `DocMetadata` of the indexed observation. *Acceptance:* the per-document agreement checker (REQ-D2-25) extended to every column, bitmap and tag.
5. **REQ-G4-05 (MUST, C0)** Each deletion-bitmap version ships with a dead-count table and dead-rank index; readiness verifies Σ(count table − dead table) = live ordinals. *Acceptance:* readiness check; corruption injection test (FM-G4-2/3).
6. **REQ-G4-06 (MUST, C0)** `FilterOrdinalSet` (CT-G4-02) reports `count.kind = exact` when no domain filter is present, when Σ|include intervals| ≤ S_scan, or when Σ|exclude intervals| ≤ S_scan (no include); otherwise `upper_bound` with value ≥ the true count. *Acceptance:* property tests over random specs and segments comparing to brute force (INV-G4-a).
7. **REQ-G4-07 (MUST, C0)** The compiler materialises a set only when its count ≤ E_cap (PROPOSED lite 2×10⁵, auto 2×10⁶, deep 10⁷) and, on an H2 escalation, materialises by sequential scan over the domain intervals. *Acceptance:* Drill B; memory per shard-query bounded.
8. **REQ-G4-08 (MUST, C0)** Language matching counts and tests `primary = q ∨ primary ∈ {und, zxx} ∨ lang2 = q`; date filters never match `pub_day = 0`. *Acceptance:* unit tests; S-QC13 language and unknown-date buckets.
9. **REQ-G4-09 (MUST, C0)** Vector list entries carry a 4-byte tag `{pub_day, lang_class, flags}` with a tag-format version in the IndexProfile; FILTERED-IVF tests tags and intervals in the scan, and every survivor is re-checked on forward columns before return. *Acceptance:* tag/column agreement checksum; S-QC13 violations = 0 across selectivity buckets 10⁻²…10⁻⁶ including anti-correlated filters.
10. **REQ-G4-10 (SHOULD, C0)** The vector scan applies the deletion-bitmap test to stage-A survivors with M_A over-provisioned by the segment's dead fraction (request to G3). *Acceptance:* equal R_idx at lower per-query cache misses, measured.
11. **REQ-G4-11 (MUST, C0)** The lexical generator leads with the filter when its exact count ≤ the segment `df` of the rarest required term, and otherwise runs block-max pruning that skips posting blocks outside the include intervals and checks residual predicates before heap insertion. *Acceptance:* exactness test against exhaustive filtered BM25; latency on S-QC13 buckets.
12. **REQ-G4-12 (MUST, C0)** Every generator (lexical, dense, fresh-lane deltas, dedicated indexes, entity and geo generators, version-index lookups) receives the same `FilterSpec` digest, and H5 post-checks boundary days (when a bound has a sub-day time) and Snapshot versions, dropping disagreements (`SNAPSHOT_FILTERED` on Snapshot). *Acceptance:* S-QC13/S-QC14 hard gates; a sub-day bound test at 00:00Z ± 1 s.
13. **REQ-G4-13 (MUST, C0)** G5 publishes `FilterStatistics` (CT-G4-04) per release and tier: the top 10⁷ hosts exactly, registrable-domain aggregates under a pinned PSL version, the tail bound and the global count table. *Acceptance:* H1 consumes it; a statistics-age alarm; brute-force check on a sample.
14. **REQ-G4-14 (MUST, C0)** Filter statistics and estimates never choose a shard strategy and never remove or widen a hard filter. *Acceptance:* code-path review; a test with deliberately wrong statistics shows only latency changes.
15. **REQ-G4-15 (MUST, C0)** Dedicated indexes declare CT-G4-09 capability fields and the router rejects unsupported filters with a 400 naming the index limit before dispatch; supported domain filters apply to the index's external URL. *Acceptance:* matrix tests mirroring probe p10 (REQ-B1-36).
16. **REQ-G4-16 (SHOULD, C0)** Shards keep a per-segment filter cache keyed by `(segment_id, deletion_bitmap_version, spec_digest)` (domain intervals keyed without the bitmap version), never caching deny-set effects. *Acceptance:* a remove-then-read test with a warm cache (INV-4); hit-rate metric.
17. **REQ-G4-17 (SHOULD, C0)** K2 exports per shard: compile time, count kind mix, S_scan hits, escalations per spec digest, cache hit rate, tag-test pass rates and `unknown` safety share by tier. *Acceptance:* dashboard and alarms before C0 sign-off.
18. **REQ-G4-18 (MUST, C1)** `moderation: true` excludes documents whose safety is unsafe or `unknown` and reports the `unknown` exclusion count as an `extended` notice. *Acceptance:* label-backlog drill (FM-G4-8).
19. **REQ-G4-19 (MUST, C0)** The KE attribute projection (CT-G4-06) provides equality bitmaps and three-valued range indexes over `[lo, hi]` with presence, with unit and FX normaliser versions in its definition; exact KE filters never return `unknown` as a match. *Acceptance:* INV-G4-c property tests; S-QC10/S-QC06 predicate-accuracy controls (REQ-B4-09).
20. **REQ-G4-20 (MUST, C1)** The KE geo projection (CT-G4-07) stores level-30 cell ids sorted per Hilbert-range partition balanced by point count, answers radius, area and nearest-k queries by covering plus exact test, and publishes per-partition watermarks. *Acceptance:* brute-force distance comparison on a sample; Places listing determinism test (REQ-B1-51).
21. **REQ-G4-21 (SHOULD, C1)** The KE series projection (CT-G4-08) stores Δ-of-Δ/XOR chunks per `(entity, predicate, source)` window, month and year roll-ups, and period-sliced three-valued range indexes over the latest 24 periods. *Acceptance:* round-trip codec tests; a restatement test.
22. **REQ-G4-22 (MUST, C0)** The worksheet gains rows for G4's per-doc allocation (§2.2), inline tag bytes per vector, NVMe URL key bytes, count-table bounds, the filter cache size, and S_scan and E_cap. *Acceptance:* `assumptions.csv` diff; `capacity.py` reproduces §2.2–§2.3.

---

## Register deltas

### Sources

- Exa API reference: Search (Markdown/OpenAPI) · vendor docs · exa.ai · E2 · as of 2026-11-29 · 2026-11-29T23:51:12Z · https://exa.ai/docs/reference/search.md · read (filter parameters, category limits, userLocation, publishedDate)
- Exa blog: Building a web-scale vector database · first-party blog · exa.ai · E1 · 2024-12-17 · 2026-11-29T23:53:05Z · https://exa.ai/blog/building-web-scale-vector-db · read (filter sentences, requirements)
- Lemire et al., Consistently faster and smaller compressed bitmaps with Roaring · paper · arxiv.org · E4 · 2016 · 2026-11-29T23:52:10Z · https://arxiv.org/abs/1603.06549 · read (abstract)
- Same, HTML full text · paper · ar5iv.labs.arxiv.org · E4 · 2016 · 2026-11-29T23:53:40Z · https://ar5iv.labs.arxiv.org/html/1603.06549 · read (first 100k of 107k characters: containers, counters, intersections)
- Chambi et al., Better bitmap performance with Roaring bitmaps · paper · arxiv.org · E4 · 2014 · 2026-11-29T23:52:30Z · https://arxiv.org/abs/1402.6407 · read (abstract)
- Roaring bitmaps: About · project site · roaringbitmap.org · E4 · — · 2026-11-29T23:53:40Z · https://roaringbitmap.org/about/ · read
- Startin, RangeBitmap — How range indexes work in Apache Pinot · engineering write-up · richardstartin.github.io · E4 · — · 2026-11-29T23:52:10Z · https://richardstartin.github.io/posts/range-bitmap-index · read
- Lucene IndexOrDocValuesQuery (9.11) · OSS docs · lucene.apache.org · E4 · — · 2026-11-29T23:52:10Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/IndexOrDocValuesQuery.html · read
- Lucene PointValues (9.11) · OSS docs · lucene.apache.org · E4 · — · 2026-11-29T23:52:10Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/index/PointValues.html · read
- Lucene BooleanClause.Occur (9.11) · OSS docs · lucene.apache.org · E4 · — · 2026-11-29T23:53:40Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/BooleanClause.Occur.html · read
- Elasticsearch Query DSL: query and filter context · vendor docs · elastic.co · E4 · — · 2026-11-29T23:53:40Z · https://www.elastic.co/docs/explore-analyze/query-filter/languages/querydsl · read
- PostgreSQL: Statistics used by the planner · OSS docs · postgresql.org · E4 · — · 2026-11-29T23:53:05Z · https://www.postgresql.org/docs/current/planner-stats.html · read
- ClickHouse: Data skipping indexes · vendor docs · clickhouse.com · E4 · — · 2026-11-29T23:53:05Z · https://clickhouse.com/docs/optimize/skipping-indexes · read
- Pelkonen et al., Gorilla: a fast, scalable, in-memory time series database (VLDB 2015) · paper · vldb.org · E4 · 2015 · 2026-11-29T23:54:27Z · https://www.vldb.org/pvldb/vol8/p1816-teller.pdf · read via local text extraction (§2, §4.1); WebFetch could not parse it
- Prometheus: Storage · OSS docs · prometheus.io · E4 · — · 2026-11-29T23:52:55Z · https://prometheus.io/docs/prometheus/latest/storage/ · read
- S2 Geometry: S2 cell hierarchy · OSS docs · s2geometry.io · E4 · — · 2026-11-29T23:52:30Z · https://s2geometry.io/devguide/s2cell_hierarchy · read
- S2 Geometry: cell statistics · OSS docs · s2geometry.io · E4 · — · 2026-11-29T23:53:40Z · https://s2geometry.io/resources/s2cell_statistics · read (levels 8–30 rows)
- H3: Tables of cell statistics across resolutions · OSS docs · h3geo.org · E4 · — · 2026-11-29T23:52:30Z · https://h3geo.org/docs/core-library/restable · read
- Ding, Attenberg & Suel, Scalable techniques for document identifier assignment in inverted indexes (WWW 2010) · paper · archive.cse.lehigh.edu · E4 · 2010 · 2026-11-29T23:54:27Z · https://archive.cse.lehigh.edu/ding-scalable.pdf · read via local text extraction (abstract, §2, §6.2)
- Dhulipala et al., Compressing graphs and indexes with recursive graph bisection · paper · arxiv.org · E4 · 2016 · 2026-11-29T23:53:58Z · https://arxiv.org/abs/1602.08820 · read (abstract)
- Silvestri, Sorting out the document identifier assignment problem (ECIR 2007) · paper · link.springer.com · E4 · 2007 · 2026-11-29T23:53:58Z · https://link.springer.com/chapter/10.1007/978-3-540-71496-5_12 · **INACCESSIBLE** (HTTP 303 to a Springer login; ir.webis.de anthology URL 404)
- Public Suffix List: Learn more · project site · publicsuffix.org · E4 · — · 2026-11-29T23:53:40Z · https://publicsuffix.org/learn/ · read
- Count–min sketch · encyclopedia · en.wikipedia.org · E4 (secondary) · — · 2026-11-29T23:55:10Z · https://en.wikipedia.org/wiki/Count%E2%80%93min_sketch · read
- Cormode & Muthukrishnan, An improved data stream summary: the count-min sketch · paper · dimacs.rutgers.edu · E4 · 2005 · 2026-11-29T23:54:00Z · http://dimacs.rutgers.edu/~graham/pubs/papers/cm-full.pdf · **INACCESSIBLE** ("Socket is closed", http and https; Princeton mirror 404)

### Claims

- G4-CL-1 · Exa domain entries are a hostname, hostname + path prefix, or `*.` wildcard subdomain, ≤ 1,200 per list; subdomain/apex/path-boundary semantics undocumented · E2 · serving filters · 2026-11-29 · VERIFIED (text) / UNKNOWN (semantics) · Exa search reference
- G4-CL-2 · Exa's 2024 vector database built inverted indexes from each filterable value to document ids and searched only matching documents · E1 · indexing: filters · 2024-12-17 · VERIFIED (re-fetch; promotes CL-208) · Exa blog
- G4-CL-3 · Roaring keeps per-container cardinality for array and bitmap containers; arrays ≤ 4,096 values; run containers for sorted data · E4 · indexing · 2016 · VERIFIED · arXiv 1603.06549
- G4-CL-4 · Bit-sliced range-encoded bitmap evaluation is linear in rows × slices · E4 · indexing · — · VERIFIED · Startin
- G4-CL-5 · URL-sorted docID assignment is a fast heuristic that achieves good compression on web collections and less elsewhere · E4 · lexical compression · 2010 · PARTIALLY VERIFIED · Ding et al.
- G4-CL-6 · Gorilla averages 1.37 B per (timestamp, value) point with Δ-of-Δ and XOR coding in 2-hour-aligned blocks; Prometheus 1–2 B per sample · E4 · time series · 2015 / current · VERIFIED · VLDB; prometheus.io
- G4-CL-7 · S2 cell descendants occupy a contiguous id range; coverings approximate regions with `max_cells` (default 8) · E4 · geo · — · VERIFIED · s2geometry.io
- G4-CL-8 · At 3.21×10⁹ docs per T2 shard, per-entry random filter tests cost 4.7–32 ms per filtered shard-query (10 misses in flight) · E5 · G3/G4 · 2026-11-29 · PROPOSED (unmeasured) · this note
- G4-CL-9 · All G4 filter structures fit in ≈ 50 of B2's 96 B per document (5.05 TB per replica) · E5 · capacity · 2026-11-29 · PROPOSED · this note

### Glossary

- **Sort key (URL sort key):** `rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key`; defines segment ordinal order (D1).
- **Domain interval:** the contiguous ordinal range a domain entry denotes under the sort key.
- **Count table:** per-segment sparse prefix sums over (language × public category × moderation × day) giving exact conjunction counts.
- **Dead-count table / dead-rank index:** per deletion-bitmap version, the count table of deleted ordinals and cumulative per-chunk deleted counts.
- **Inline filter tag:** 4 bytes beside each vector list entry carrying day, language class and flag bits (D5).
- **S_scan, E_cap:** the exact-count scan bound (10⁷ ordinals) and the materialisation cap per tier.
- **Tail bound:** the smallest count in the heavy-host table; an exact upper bound for any absent host.
- **Three-valued range index:** range slices over `lo` and `hi` plus presence, yielding yes / no / unknown.
- **Period-sliced range index:** a three-valued range index per series predicate per recent period.
- **Hilbert-range partition:** a geo projection partition owning a contiguous range of cell ids, balanced by point count.

### Contracts

- CT-G4-01 `FilterSpec` · H1/H2 → all generators, H5, H2 cache, K1 · canonical, request-only, digest (new)
- CT-G4-02 `FilterOrdinalSet` · shard filter compiler → G3, G1, dedicated indexes · exact | upper-bound count; intervals; lazy set; residual (new; refines the G3-requested shape, OQ-G3-6)
- CT-G4-03 `FilterView` + readiness + `DeadCounts` · G5 build (G4 format) → replicas, G5 P3/P4, K1, E5 (new; the manifest's `filter/metadata` required view, CT-066)
- CT-G4-04 `FilterStatistics` · G5 publisher → H1, K1, K2 · per release × tier, exact (new; resolves OQ-H1-2 / the "G4 filter statistics (assumed, no CT yet)" row of `40_H1`)
- CT-G4-05 `HostCanonPolicy` · G4 definition → H1, G5, C1 consistency check · release component (new)
- CT-G4-06 `AttributeIndex` · F5 build (G4 format) → F5 · three-valued ranges (new; implements part of CT-F1-7)
- CT-G4-07 `GeoIndex` · F5 build (G4 format) → F5, view (c) renderer · Hilbert-range partitions (new; implements part of CT-F1-7)
- CT-G4-08 `SeriesStore` · F5 build (G4 format) → F5, Agent Monitors · (new; implements part of CT-F1-7)
- CT-G4-09 dedicated-index capability fields · vertical producers → router (refines CT-040 / CT-B1-14)
- CT-G3-03 · refined: the filter handle is a `FilterSpec` digest; `filtered_cardinality` carries `count.kind`
- CT-066 · refined: the `filter/metadata` view names `sort_key_policy_version`; each deletion-bitmap version carries `DeadCounts`; manifests name `HostCanonPolicy@v` and `FilterStatistics`

### Invariants

- INV-G4-a (new, proposed) · Count soundness.
- INV-G4-b (new, proposed) · Filter determinism.
- INV-G4-c (new, proposed) · Three-valued exactness in the KE (refines INV-15).
- INV-20 · confirmed: statistics and estimates never choose strategies or relax filters; FilterSpec holds request fields only.
- INV-G3-b · confirmed for every generator (lexical, dedicated indexes), not only dense.
- INV-D2-a · extended to served URLs (domain filters) and to Snapshot (post-check on the returned version).
- INV-4 · confirmed: filter caches never cache deny-set effects.

### Conflicts

- CF-G4-1 · `37_G3` §3 "ordinals … assigned at segment build in `doc_key` order" vs D1 URL sort-key order · resolution proposed: D1 (G3's properties preserved, §7.1); X2 ratifies.
- CF-G4-2 · `37_G3` §2/OQ-G3-6 "exact cardinality available in O(containers)" for arbitrary filters vs D4 exact-or-upper-bound · resolution proposed: D4 (exact in the common cases; upper bound otherwise; G3's switch is unchanged in behaviour); G3 accepts.
- CF-G4-3 · `40_H1` D5 count-min sketch for tail hosts and an independence assumption vs D7 tail bound and joint count tables · resolution proposed: D7.
- CF-G4-4 · `37_G3` §6.3 "a 4 B read and a bitmap test" per entry assumed cheap vs §2.3's cache-miss arithmetic · resolution proposed: D5 inline tags and the post-stage-A deletion test.

### Open questions

- OQ-G4-1 · domain matching semantics (bare host vs subdomains, wildcard apex, path boundary) · operator q-candidate; documentation check or a permitted probe.
- OQ-G4-2 · G1 interface assumptions (DAAT, block ordinal ranges, `advance`, exact df) and acceptance of D1 · G1, X2.
- OQ-G4-3 · G3 acceptance of D1, D4, D5 and the post-stage-A deletion test · G3, X2.
- OQ-G4-4 · `moderation` treatment of unknown safety · B1, D3.
- OQ-G4-5 · text filters on the dense generator · H1, B1.
- OQ-G4-6 · T2 `obs_id` residence · G5, B2.
- OQ-G4-7 · FX/unit normaliser ownership for KE money and quantity filters · F1, F4.
- OQ-G4-8 · a future country filter · B1, D2.
- OQ-G4-9 · filter-cache hit rate and domain-filter share · K2.

### Risks

- RK-G4-1 (new) · domain semantics differ from Exa's, so migrating agents get more or fewer results · medium / medium · documentation check before C0 (REQ-G4-03).
- RK-G4-2 (new) · T2 nodes are at 695 of 717 GiB usable; any growth in per-doc RAM (ranking features, tags) adds T2 nodes · medium / medium · worksheet rows (REQ-G4-22), `obs_id` to NVMe lever.
- RK-G4-3 (new) · anti-correlated large allow-lists cause escalation storms · low / medium · per-segment cache, per-tenant escalation caps.
- RK-G4-4 (new) · canonicalisation drift between H1 and the build silently mis-filters · low / high · shared versioned policy, admission check, golden tests.
- RK-G4-5 (new) · the latency figures (80 ns misses, 20 GB/s scans) are unmeasured · medium / medium · microbenchmarks with G3's bandwidth benchmark (REQ-G3-27).

### Design inputs

- G4-DI-1 · B2/K4 worksheet: the §2.2 allocation inside `metadata_ram_bytes`; tag bytes per vector; NVMe URL keys ≈ 25 B/doc (T1/T2); T0 URL keys in RAM; count-table bound; filter cache 1 GB per shard; S_scan, E_cap.
- G4-DI-2 · G5: sort-key-ordered segment builds and k-way compaction; `DeadCounts` with every deletion bitmap; `FilterStatistics` publication; `HostCanonPolicy` as a manifest component; readiness checks (order, counts, tag/column agreement).
- G4-DI-3 · G3: D1 ordinal order; D4 count kinds; D5 tag lane and post-stage-A deletion test; interval-range block skipping replaces host-bucket summaries in REQ-G3-28.
- G4-DI-4 · G1: filter-led vs term-led rule; block skipping by include intervals; residual checks before heap insertion; URL-order compression benefit to measure.
- G4-DI-5 · H1: consume CT-G4-04; build CT-G4-01 under the shared policy; no count-min.
- G4-DI-6 · H2: escalation asks the compiler to materialise; per-tenant escalation caps; filter digest in the result-cache key (DI-133).
- G4-DI-7 · H5: boundary-day and Snapshot post-checks; served-URL recheck under the same policy.
- G4-DI-8 · F5: three-valued attribute operators; geo Hilbert-range partitions; series period indexes; exact-vs-candidate modes per projection.
- G4-DI-9 · K1: S-QC13 buckets for anti-correlated large allow-lists, language `und`, unknown dates, sub-day bounds, IDN hosts; S-QC10 geo and range predicate accuracy.
- G4-DI-10 · *(omitted from the public edition)*
