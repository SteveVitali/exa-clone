# 37_G3 — Vector index at 10⁹–10¹¹ vectors: partitioned binary codes, staged rescoring, filtered ANN, recall measurement, incremental updates

**Stream:** G
**Ledger rows covered:** G3 (T5). Also answers the G3 items handed over by `13_B2` D3/REQ-B2-04 (byte budgets as upper bounds), `36_G2` DI-2 (code, scoring and aggregation contract), `12_B4` F13/REQ-B4-18 (selectivity-driven filter strategy), `14_B3` D6/FS-01/FS-05/FS-06/FS-20 (segments, bitmaps, pairing), and DI-118, DI-123, DI-124.
**Amended:** 2026-11-30 under Q-43(b): non-normative text only; no design change.
**Researched:** 2026-11-29
**Author:** W2 row worker (Claude Opus 5.5, fresh context; common brief v3; effort xhigh)
**Depends on notes:** `36_G2` (dep: G2, read in full); `13_B2` + `docs/design/capacity/` (dep: B2; numbers); `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1 frame); `14_B3` (D6 publication, D11 removal, INV-1…18); `12_B4` (routing counts, F13, QC-12/QC-13); `01_A7` (F15, F20, F21); `03_A3` (F7, F10, F22 filter and Find Similar contracts); `11_B1` (ranking stability, Find Similar); registers (CT-016, CT-061/062, CT-064…066, CT-071; INV-20, INV-25; RK-032; DI-118, DI-123, DI-124; OQ-070).
**Confidence overall:** medium. The family choice, byte layout and filter strategy follow from B2's byte budgets and from mechanisms that three source families agree on (papers, OSS code and docs, production write-ups). The per-shard parameters (list counts, probe counts, survivor counts, budgets) are PROPOSED starting points: no recall figure for our model, representation and data has been measured, and the memory-bandwidth figure that bounds the T2 scan is an unmeasured E5 assumption.

> **How to read this note.** §1 gives the numbers, §2 the contracts, §3 the data model, §4 the research findings (F1–F11), §5 the design on one page, §6 the deep dives, §7 the decisions (D1–D11), §8 trade-offs, §9 failures and drills, §10 evolution, §11 the invariants, §12 the reference product. Every number carries a worksheet id (`` `id` ``) or says it is new here (E5, "this note"). Exa mechanisms appear only as compared alternatives (Q-5/Q-21). No paid calls were made; spend $0.

---

## Verdict

1. **One index family in every tier: an inverted-file (IVF) partition over RAM-resident binary codes, followed by staged rescoring.** At 1.06×10¹¹ vectors (`vectors_total`), B2's budget allows 136 B of RAM per vector (`code_bytes_t1`). An IVF layout spends exactly that: a 128 B code, a 4 B shard-local ordinal and a 4 B position-map entry. A graph index needs about 256 B of links per vector on top of the code (FAISS formula, `hnsw_m` = 32). That adds about 27 TB per copy and about 136 TB across five replicas, roughly $0.76M/month or +9% of the system's list cost. It also needs graph builds measured in days per 10⁹ low-dimensional points (F4). Graph, SSD-graph and SSD-list designs remain the named alternatives, and the T2 evolution path (D1, D11).
2. **Shards are document-partitioned and co-located with the tier's lexical and filter views.** The baseline lexical generator already pays the ≈ 47-shard fan-out (`fanout_per_exec`), so co-locating the vectors adds no RPCs. It also lets the filter, deletion and doc→observation views share one ordinal space per segment. Exa's suggestion to shard by cluster (F1) would cut fan-out only for vector-only plans, and would turn every re-embed into a cross-shard move (D4).
3. **One immutable codebook per (tier, embedding space, codebook generation), shared by every shard and every segment of the tier.** The coarse probe is therefore computed **once per execution per tier**, at the broker. Delta segments reuse the base's lists, so an updated vector can never "move partition" out of sight (DI-118). Merging becomes a linear per-list concatenation with no distance computation (D2, D6).
4. **Each shard scores in three stages and returns only rescored scores** (INV-25):
   - **Stage A** scans the 256-bit **prefix** block of each code in the probed lists with a register-resident lookup-table kernel.
   - **Stage B** rescores the survivors with the full 1024-bit asymmetric score.
   - **Stage C** rescores again with int8 vectors, from RAM in T0 and from NVMe in T1/T2 (≤ 50 reads, `rescore_reads_per_shard_query`).

   All three stages use integer, associative arithmetic, so a shard's answer is bit-identical across replicas, threads and instruction sets (D3, D9).
5. **The T2 scan is bound by memory bandwidth, not CPU** (E5). At its peak of ≈ 2,070 shard-queries/s per node, a 75 GB/s scan budget allows about 1.1×10⁶ prefix entries per query, or 0.035% of a 3.2×10⁹-vector shard. T0 and T1 allow about 0.13–0.14%. The prefix-blocked layout cuts scan bytes 4×. This is the quantitative reason T2 is the tier that will need a different layout first (D11).
6. **Filtered ANN is decided per segment from an exact cardinality, not from an estimate.** G4's filter postings give |F ∩ segment| exactly:
   - **exact path** when m ≤ E_max (PROPOSED 2×10⁵ vectors): every filtered code is scored, with perfect code-level recall;
   - **filtered IVF** otherwise: an *ordinal-first* scan that tests the filter bitmap before touching code bytes, widening the probe set in centroid order up to a work budget;
   - an **explicit `budget_exhausted` signal** that H2 can escalate on.

   No strategy ever returns a filter violation (D5; REQ-B4-18; INV-20).
7. **Rebuild vs incremental insert has a three-speed answer:**
   - append-only delta segments every release (Δ ≈ 60 s; ≈ 101k vectors/min per T0 shard);
   - linear compaction when a segment set is ≥ 15% dead;
   - a **codebook generation change** (a full re-assignment, ≈ 8.4k vCPU-h ≈ $374 for the whole index) when lists become imbalanced or the embedding space changes.

   No in-place graph surgery is needed (D6, D7).
8. **Recall is measured against exact search, in three instruments with distinct metrics:**
   - index recall R_idx, against exact search over the same int8 representation;
   - full recall R_full, against fp16;
   - G2's relevance retention ρ.

   These are a per-generator release gate (not a per-60 s-release gate), an online high-effort self-recall canary on non-ZDR traffic, and filtered recall per selectivity bucket. Exact ground truth for 10⁴ queries over all 1.06×10¹¹ vectors is ≈ 2.2×10¹⁸ operations, about 1.2 GPU-hours, so it is cheap. The cost is streaming the bytes (D8).
9. **Exa's disclosed 2024 design is consistent with this shape and is used only as a lens** (F1): clusters, 256-d binary Matryoshka codes, a float query through a register lookup table, filter pre-selection via inverted indexes, and an uncompressed rerank. One correction to `36_G2` F11: Exa *divided* documents into 100,000 clusters and searched "that cluster and nearby ones". It did not "probe about 100,000 clusters".

---

## Requirements framing

**Functional.**
- **First-stage dense candidates.** Return the dense top-k for one query vector over one tier's vector view at one bound release (INV-11), for every value tier (H3's dense generator; `12_B4` routing: dense 50–300 per class).
- **Passage vectors in T0.** Return per-document candidates aggregated by MaxP, with the best passage slot as a hint for H5 (`36_G2` D4).
- **Hard filters.** Honour domain include/exclude (≤ 1,200 entries each), published-date ranges, category, language and text include/exclude, with **zero violations** under any selectivity (`03_A3` F7; `12_B4` QC-13, S-QC13).
- **Document-to-document similarity (QC-12, Find Similar C1).** Use the stored doc vector of a known `doc_key` as the query (`12_B4` F14; `03_A3` F22).
- **Removal.** Honour removal at read time (CT-071) and through every rebuild, rollback and compaction (INV-4).
- **Freshness.** Absorb ≈ 3.3×10⁹ changed vectors/day without blocking the 60 s release cadence (`14_B3` D6).
- **Migrations.** Support G2's embedding-space migrations (dual views, atomic per-region switch; `36_G2` D10).

**Non-functional.**
- **RAM.** Stay within B2's byte budgets per tier (REQ-B2-04): 136 B/vector of RAM codes and 1 KiB int8 rescoring, in RAM for T0 and on NVMe for T1/T2 (`13_B2` D3).
- **CPU.** Stay inside the per-shard CPU allocations (`cpu_ms_shard_t0/t1/t2` = 20/10/15 ms, which include lexical work).
- **Latency.** Stay inside the retrieval latency allocations: auto 150 ms (`bud_auto_retrieve`) and lite 100 ms (`bud_lite_retrieve`). Shard sub-deadlines and hedging belong to H2 (`13_B2` D7).
- **Determinism.** Ranking is deterministic in R for non-generative tiers (`14_B3` D5 RM-F; B1 ranking stability).
- **Recall.** Recall is measured, gated per slice, and never assumed.
- **Off-the-shelf models only (HD-9).** Index-construction fitting is discussed in D7.

**Out of scope here.**
- The embedding model, templates and quantizer calibration belong to G2.
- The filter indexes themselves belong to G4. This note states what G3 consumes from them.
- Shard count, replicas, the release protocol and cross-region transport belong to G5.
- The fan-out DAG, hedging and deadlines belong to H2.
- Fusion and per-tier candidate allocation belong to H3.
- The KE entity-vector index belongs to F5 (it may reuse this component).

---

## 1. Numbers (design point unless stated; worksheet rows cited)

### 1.1 Populations and per-shard sizes

| Quantity | T0 | T1 | T2 | Unit · population | Kind | Source |
|---|---|---|---|---|---|---|
| Served docs | 2×10⁹ | 8×10⁹ | 9×10¹⁰ | docs | E5 split of E1 total | `served_t0…t2` |
| Vectors per doc | 4 (doc + ~3 passages) | 1 | 1 | vectors/doc | E5 | `vectors_per_doc_tN`; `36_G2` D4 |
| Shards per replica | 14 | 13 | 28 | shards (= nodes) | E5 | `nodes_tN` |
| **Vectors per shard** | **5.71×10⁸** | **6.15×10⁸** | **3.21×10⁹** | vectors | E5 (this note) | served × vpd ÷ shards |
| RAM per doc (all views) | 7,726 B | 1,222 B | 232 B | bytes/doc | E5 | `ram_per_doc_tN` |
| Peak shard-queries/s per node (primary) | 2,958 | 2,958 | 2,070 | shard-queries/s | E5 (this note) | `exec_peak` × `region_share_primary` (0.85) × `tier_touch_tN` ÷ `replicas_primary_tN` |
| Changed vectors per shard per minute | 101,190 | 17,361 | 23,562 | vectors/min | E5 (this note) | refresh × `change_fraction` + admits (`13_B2` §4.5), × vpd ÷ shards |
| Share of shard vectors changed per day | 25.5% | 4.1% | 1.06% | fraction | E5 | same |

### 1.2 The per-vector RAM budget, and what fills it

| Structure | Bytes/vector | Note |
|---|---|---|
| Binary code, 1024 bits (prefix block 32 B + tail block 96 B) | 128 | `code_bits` = 1024 (`36_G2` D5) |
| Shard-local ordinal in the list entry (u32; T0 packs `ordinal<<4 \| slot`) | 4 | ≤ 2³² vectors per segment (T2 shard 3.21×10⁹ fits; see RK-G3-3) |
| Position map `pos[ordinal]` → code slot (u32), for the exact filtered path | 4 | T0 also needs a per-doc `vec_offset` (4 B/doc ≈ 1 B/vector) |
| **Total** | **136 (T1/T2) · 137 (T0)** | B2 budgets 136 (`code_bits`/8 + `vec_overhead_bytes`). T0 is over by 4 B/doc = 8 GB per replica (0.05% of `ram_tier_t0`): a worksheet delta |
| Deletion bitmap | 1/8 | 402 MB per T2 shard |
| Codebook (fp16 centroids + centroid graph), per node | T0/T1: 0.54 GB + 67 MB; T2: 2.15 GB + 268 MB | ≤ 0.33% of node RAM, inside the 30% headroom (`node_ram_usable` = 0.7); not in B2 (delta) |

**The B2 overhead field meant something else.** B2's 8 B overhead cites FAISS's RaBitQ size "(d/8 + 8) bytes per vector" (`13_B2` F6). Those 8 B are RaBitQ's per-vector correction factors, not ids. FAISS's IVF stores "the ids corresponding to codes (8 bytes per item)" separately (F6). A FAISS-default IVF-RaBitQ layout would therefore cost 144 B. Ours fits 136 B by using u32 ordinals and sign codes without correction factors. Adopting RaBitQ costs +2 B (one fp16 factor; vectors are L2-normalised and non-residual) (§4 F7, D2).

### 1.3 Per-shard scan parameters (PROPOSED starting points; K1 tunes)

| Parameter | T0 | T1 | T2 | Why |
|---|---|---|---|---|
| Lists per tier codebook (nlist) | 2¹⁸ = 262,144 | 2¹⁸ | 2²⁰ = 1,048,576 | FAISS guidance: 2¹⁸ for 10⁷–10⁸ and 2²⁰ for 10⁸–10⁹ vectors (F6); mean list length per shard 2,180 / 2,348 / 3,065 |
| Base probe count (nprobe) | 128 | 128 | 192 | pruned per query (SPANN-style, F5) |
| Prefix entries scanned (C) | 2.79×10⁵ | 3.01×10⁵ | 5.89×10⁵ | nprobe × mean list length |
| Probe fraction of the shard | 0.049% | 0.049% | 0.018% | Exa's disclosed ratio was ~0.1% ("roughly 1000x", F1) |
| Prefix bytes per shard-query (p = 256 bits) | 8.9 MB | 9.6 MB | 18.8 MB | C × 32 B |
| Scan bandwidth at peak, per node | 26.4 GB/s | 28.4 GB/s | 39.0 GB/s | × peak shard-queries/s |
| Max entries at a 75 GB/s budget (E5 assumption) | 7.9×10⁵ (0.14%) | 7.9×10⁵ (0.13%) | **1.13×10⁶ (0.035%)** | the bound that matters for T2 (F11) |
| Stage-A survivors (M_A) | 2,000 | 2,000 | 2,000 | 96 B tail gathers each |
| int8 rescoring (k′) | 200 (RAM) | 50 (NVMe) | 50 (NVMe) | `rescore_reads_per_shard_query` = 50 |
| Exact filtered path (E_max) | 2×10⁵ vectors | 2×10⁵ | 2×10⁵ | per shard-segment ≈ 3–5 ms; s ≤ 3.5×10⁻⁴ / 3.2×10⁻⁴ / 6.2×10⁻⁵ of the shard |
| Filtered-IVF entry budget (B_f) | 4×10⁶ | 4×10⁶ | 4×10⁶ | 4 B ordinals + bitmap tests; lite 10⁶ |
| Returned per shard (k_s) for a tier target K = 300 | 40 | 43 | 24 | ⌈K/n + 4√(K/n)⌉ (D3) |

**The bandwidth assumption.** A sustained 150 GB/s per two-socket node, of which half (75 GB/s) goes to vector scans, is an **E5 assumption, not read from any source**. AWS does not publish per-instance memory bandwidth in the pages B2 read (`13_B2` F7). REQ-G3-27 makes it a measured worksheet row. Vespa's production note that local SSDs are "rarely limited by random seek but by GiB/s throughput bandwidth" makes the same point for NVMe (F5).

### 1.4 Numbers that select between options

| Comparison | Value | Kind | Decision it drives |
|---|---|---|---|
| HNSW links over the same codes (M = 32: 64 × 4 B) | +256 B/vector → +27.1 TB per copy, +136 TB over 5 replicas ≈ +$0.76M/month at $6.04/GiB-month | E5 on E4 (FAISS formula; `13_B2` F7) | no graph in RAM (D1) |
| All float32 / HNSW float32 | 434 TB / 461 TB per copy | E5 | (`vector_fp32_bytes`, `hnsw_ram_bytes`) |
| Graph build, measured | DiskANN one-shot SIFT1B (128-d uint8): "about 2 days" on a 32-vCPU VM; merged build ≈ 5 days on a 16-core workstation | E4 (F4) | graph builds per segment and per Δ are infeasible at 10¹¹ × 1024-d |
| Partition (re-)assignment, whole index | 1.6×10¹⁰ vectors (T0/T1) × 0.2 ms + 9×10¹⁰ (T2) × 0.3 ms ≈ **8.4k vCPU-h ≈ $374** at c7i list price | E5 (assignment cost assumed; `13_B2` F7 price) | a codebook change is a routine background job (D7) |
| k-means fit (30 × K sample, 10 Lloyd iterations) | T2: 3.1×10⁷ vectors × 2²⁰ centroids ≈ 6.8×10¹⁷ FLOPs ≈ 0.5 GPU-h; T0/T1 ≈ 0.03 GPU-h | E5 on E4 (FAISS sample guidance, F6) | fitting is cheap (D7) |
| Exact ground truth, 10⁴ queries × 1.06×10¹¹ vectors | 2.2×10¹⁸ FLOPs ≈ 1.2 GPU-h at 5×10¹⁴ effective; one stream of the 217 TB fp16 column (`36_G2` §1) | E5 | weekly full-corpus ground truth is affordable (D8) |
| Per-Δ build work | ≈ 3.3×10⁹ vectors/day assigned at ~0.25 ms ≈ 10 vCPU continuous | E5 | deltas cost nothing to build; their risk is RAM, not CPU |
| T0 delta RAM per day (codes + int8) | 1.46×10⁸ vectors × 1,161 B ≈ 169 GB per shard ≈ 15% of shard RAM | E5 | T0 compaction about every 12 h (D6) |

---

## 2. Interfaces (contracts produced and consumed)

**Produced (provisional ids; the coordinator assigns final ids):**

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-G3-01** | `Codebook` artifact | G3 build (index construction) → G5 manifest, shard runtime, CoarseProbe operator (H2), K1 | immutable, content-addressed: `codebook_id = H(space_id, tier, sample_id, k, algo_version, seed, assign_repr)`; holds fp16 centroids, a centroid graph and list ids; shared by every shard of the tier |
| **CT-G3-02** | `VectorSegment` artifact + `VectorViewReadiness` record (extends CT-066 readiness) | G5 build pipeline (G3 format) → serving replicas, G5 P3/P4, E5 purge verification, K1 | `{segment_id, shard, tier, space_id, quantizer_profile_id, codebook_id, build_def_digest, input_cut V_n, ordinal range, vector count, doc count, checksum}`; deterministic, so the same inputs give the same bytes (D9) |
| **CT-G3-03** | `DenseSearch` shard RPC | shard runtime → H2 / H3 | request `{read_set (CT-065), tier view, query vector (int16-quantised, with scale) and qcfg_id, probe list or none, k_s, profile overrides (nprobe, M_A, k′), filter handle (G4), deny epoch, entry budget, dedup = MaxP, exclude doc_keys}`; response `{candidates[{doc_key, score (calibrated, int8-rescored), best_slot, segment_id}], stats{strategy ∈ exact \| filtered_ivf \| ivf, lists_probed, entries_scanned, filtered_cardinality, budget_exhausted, deny_filtered}, release_id}` |
| **CT-G3-04** | `CoarseProbe` operator | G3 (definition) → H2 DAG node, once per (execution, tier) | `(codebook_id, query vector, P_max) → [(list_id, centroid score)]` sorted, with deterministic ties; `P_max` = nprobe_max (unfiltered) or up to 4,096 (filtered) |
| **CT-G3-05** | `AnnRecallReport` | K1 harness (G3 definition) → G5 release gate, K2 | per (tier, codebook_id, profile, build_def, slice, selectivity bucket): R_idx@k, R_full@k, entries scanned, strategy mix, query-set id, ground-truth job id |
| **CT-G3-06** | `GetVector(doc_key)` | owning shard → H1/H3 (QC-12 seed) | returns the doc vector (int8 from the rescoring store, dequantised; fp16 from the document table on miss) plus `space_id`; refuses a `doc_key` under suppression |

**Consumed:**
- CT-G2-01 `EmbeddingSpace`, G2's `QuantizerProfile` (thresholds, reconstruction levels, int8 scale and zero point), CT-G2-02 `DocEmbedding` / `PassageEmbedding` rows (fp16 truth), and CT-G2-05 `QueryEncoderConfig`. All are provisional ids from `36_G2`.
- CT-066 (web release manifest; `vector@…` views; readiness; deletion-bitmap versions) and CT-065 (read-set token).
- CT-071 (suppression record and deny epoch; frozen at G1, Q-38 C6).
- CT-061 (`QueryClassification`: filters with `selectivityEst`) and CT-062 (routing policy: dense top-n per class and tier).
- CT-064 (capacity worksheet ids) and CT-016 (model gateway; query encode upstream).
- **From G4 (required shape, proposed here):** a `FilterOrdinalSet` per segment. It evaluates a filter expression (domains, date range, category, language, text terms via G1 postings) into a compressed ordinal set, with an **exact cardinality** available in O(containers) before any vector work.

---

## 3. Data model

```
Codebook {                                   // CT-G3-01; one per (tier, space, generation); immutable
  codebook_id = H(space_id, tier, sample_id, k, algo_version, seed, assign_repr)
  space_id, quantizer_profile_id_for_assignment   // assignment uses int8 vectors (integer arithmetic, D9)
  k: 2^18 | 2^20;  centroids: fp16[k][1024];  centroid_graph: {M:32, entry, levels}   // for CoarseProbe
  fit: {sample_id (stratified by language, class of page, slot), iterations, seed, balance_constraint?}
  stats: {list_len_mean, list_len_p99_at_fit}
}

VectorSegment {                              // CT-G3-02; one per (shard, tier, segment); immutable after build
  segment_id, shard_id, tier, kind: base | delta_L0 | delta_L1 | delta_L2
  space_id, quantizer_profile_id, codebook_id, build_def_digest, input_cut, ordinal_base
  list_dir: sparse map list_id -> {offset, count}     // dense array for base, sorted pairs for deltas
  lists (list-major, entries sorted by ordinal inside each list):
     prefix_block:  [32-entry fast-scan blocks of the first p bits]   // p = 256 default
     tail_block:    [same order, remaining 1024 - p bits]
     ord:           u32[]        // T1/T2: ordinal; T0: ordinal<<4 | slot (slot 0 = doc vector)
  pos: u32[ordinal or vector rank] -> code slot          // exact filtered path (gather by ordinal)
  vec_offset: u32[ordinal] (T0 only)                     // doc -> its contiguous vector ranks
  int8_store: T0 RAM, T1/T2 NVMe; ordered by (ordinal, slot); 4 vectors per 4 KiB page
  checksum (bytes are a pure function of inputs, D9)
}

DeletionBitmap { segment_id, version, bits[ordinal] }    // per release (CT-066 "deletion-bitmap version")

IndexProfile {                               // per tier; versioned; part of the manifest's vector view
  profile_id = H(tier, codebook_id, quantizer_profile_id, p_bits, nprobe_base, prune_rule, M_A, k_prime,
                 E_max, B_f, escalation_policy, k_s_rule, layout_version)
}

VectorView (inside ReleaseManifest.tiers[t].views)  // CT-066
  "vector@<space_id>" -> { segment_ids[], deletion_bitmap_version, codebook_id, index_profile_id }
  // the manifest's models.query_encoder for this view = QueryEncoderConfig with the same space_id (FS-20)
```

**Identity and ordinals.**
- Ordinals are **per segment**, u32, assigned at segment build in `doc_key` order. They are shared by every view the shard builds over that segment: lexical, filter, doc→obs and vector.
- The vector view of a segment can be built later than its required views; it is an optional view (`14_B3` D6). It still uses the segment's ordinals, so filter and deletion bitmaps apply without translation.
- Ordinals are **never** exposed outside the shard. Results carry `doc_key`, and ties break on `doc_key`, because ordinals differ across segments and regions.

---

## 4. Findings (research)

### F1 — Exa's disclosed vector database (2024): clusters, 256-d binary Matryoshka codes, a float query through register-resident tables, filter pre-selection, uncompressed rerank

**Claim:**
- Exa's requirements were to "Search billions of vectors, each of which consists of 4096 floating-point numbers", to filter on metadata, to answer "in under 100 ms" and to handle ">500 queries per second".
- Its five optimisations:
  1. truncation to "the first 256 elements" of a Matryoshka-trained model;
  2. 1-bit quantization;
  3. a float query dotted with binary documents, through a 16-entry lookup table per length-4 query subvector ("We mostly use subvectors of length 4 or 8");
  4. "loading the entire lookup table into CPU registers";
  5. clustering: "We divided our documents into 100,000 clusters … only search through that cluster and nearby ones", "a roughly 1000x improvement in throughput".
- **Recall recovery:** "we fetch extra results and rerank them with the uncompressed data".
- **Filtering:** inverted indexes from each filterable value to document ids. "If the user specifies a filter, then we only run our search algorithm over the documents that match the filter", and "Unlike graph-based methods like HNSW, our clustering compressed methods fit nicely with filters".
- **Sharding:** "We can shard our data more easily (e.g. by cluster) than HNSW (whose global graph structure can't be partitioned easily)".

**Status:** VERIFIED (re-fetched in full)
**Evidence class:** E1 (dated "Dec 17, 2024")
**Evidence:** https://exa.ai/blog/building-web-scale-vector-db
**Retrieved:** 2026-11-29T23:23:02Z
**Implication for the spec:**
- **Shape and lens only (Q-5).** The partition + binary code + asymmetric lookup-table + rerank shape is the same family this note selects from first principles (D1).
- **Our differences:**
  - 1024-bit codes, because our model is not trained for truncation (`36_G2` D5); the 256-bit width is used only as a stage-A pre-filter (D3);
  - document-partitioned shards, not cluster shards (D4);
  - an exact-cardinality strategy switch rather than "only search the filtered documents" for every selectivity (D5).
- The current design at 10¹¹ pages is **UNKNOWN**: the post predates the 100B-page index (`01_A7` F22).

**Outline delta:** CORRECTS `36_G2` F11 ("It probed about 100,000 clusters"). The text says documents are divided into 100,000 clusters, and the search visits the nearest cluster and nearby ones. CONFIRMS `01_A7` F21.

### F2 — Graph indexes in RAM: logarithmic search, incremental build, but memory overhead on top of the vectors, no native removal, and per-segment graphs in segment-based engines

**Claim:**
- **HNSW (the paper).** It builds "a multi-layer structure … for nested subsets of the stored elements" incrementally, with "logarithmic complexity scaling".
- **FAISS:** HNSW memory is "(_d_ * 4 + _M_ * 2 * 4) bytes per vector", and HNSW "does not require training and does not support removing vectors from the index".
- **Vespa (2022):** "the HNSW graph data structure needs to be in-memory, which adds 20-40% in addition to the vector data" (for 768-d float vectors). Vespa keeps "one graph per tensor field per content node", with no segmented graphs.
- **Lucene** runs filtered kNN "for each leaf" (segment), so a reader with many segments searches many graphs.

**Status:** VERIFIED
**Evidence class:** E4 (paper abstract; OSS docs and code; vendor engineering blog)
**Evidence:**
- arXiv 1603.09320 abstract (via export.arxiv.org API and ar5iv);
- https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Guidelines-to-choose-an-index.md;
- https://blog.vespa.ai/vespa-hybrid-billion-scale-vector-search/ (8 Jun 2022);
- https://docs.vespa.ai/en/querying/approximate-nn-hnsw.html ("Mutable HNSW Graph … No segmented or partitioned graph");
- https://raw.githubusercontent.com/apache/lucene/main/lucene/core/src/java/org/apache/lucene/search/AbstractKnnVectorQuery.java (class comment: "it first executes the filter for each leaf, then chooses a strategy dynamically").

**Retrieved:** 2026-11-29T23:23:02Z (FAISS, HNSW API); 2026-11-29T23:28:47Z (Vespa blog); 2026-11-29T23:29:04Z (Vespa doc); 2026-11-29T23:30:04Z (Lucene, HNSW ar5iv)
**Implication for the spec:**
- **The 20–40% figure does not transfer.** It is relative to 3 KB float vectors. Against a 128 B binary code, 64 four-byte links are **200%** of the code. The graph's overhead grows as the code shrinks, which is exactly the regime B2 chose.
- **The segment problem.** With Δ = 60 s releases and immutable segments (`14_B3` D6), a per-segment graph multiplies query cost by segment count. A single mutable graph conflicts with immutable, manifest-published segments (D1, D6).

**Outline delta:** EXTENDS `13_B2` D3 (option (a) is rejected on links, not only on float bytes).

### F3 — Graph indexes degrade under delete/re-insert cycles and need consolidation; streaming merges are costly but cheaper than rebuilds

**Claim:**
- **Static graphs degrade under churn.** FreshDiskANN reports that over cycles of deleting and re-inserting 5% of SIFT1M, "all of the algorithms show a consistently deteriorating trend in search performance (the recall drops for a fixed candidate list size)" for HNSW, Vamana and NSG.
- **Its answer** is a RAM `TempIndex`, a `DeleteList` (deleted nodes "for navigation, but filters them out from the result set") and a background `StreamingMerge`. That sustains "1800 inserts and 1800 deletes per second" with ">95% 5-recall@5" on a billion points in "less than 128GB of DRAM", and merges "a 10% change … in ∼10% of the time" of a rebuild.
- **Measured costs:** a DiskANN full build of SIFT800M took 83,140 s on 96 threads, against 15,832 s on 40 threads for StreamingMerge of 30M inserts and deletes.
- **SPFresh** notes that the industry practice of "a secondary index to accumulate updates, which are merged by the main index by global rebuilding" has "high fluctuations of search latency and accuracy". It proposes LIRE, which splits partitions and reassigns boundary vectors, "with only 1% of DRAM and less than 10% cores … at 1% of daily vector update rate".

**Status:** VERIFIED (FreshDiskANN full text via ar5iv; SPFresh abstract)
**Evidence class:** E4
**Evidence:** https://ar5iv.labs.arxiv.org/html/2105.09613 (arXiv 2021-05-20; §3.3 Fig. 1, §5, Appendix B Tables 1–2); arXiv 2410.14452 abstract (2024-10-18).
**Retrieved:** 2026-11-29T23:23:02Z
**Implication for the spec:**
- **Our churn exceeds the published systems.** T0 changes 25.5% of its vectors per day (§1.1), while SPFresh evaluates 1%/day. A graph would live in permanent consolidation.
- **A fixed partition avoids graph surgery.** Masking with deletion bitmaps and re-clustering occasionally replaces it. SPFresh's split-and-reassign is the in-place alternative, deferred (D6, D7).

**Outline delta:** none (new).

### F4 — SSD-resident graphs (DiskANN): high recall at low RAM, bounded by round-trips and build time

**Claim:**
- **Headline result.** DiskANN indexes a billion points "with just 64 GB RAM and an inexpensive solid-state drive". On SIFT1B it "serves > 5000 queries a second with < 3 ms mean latency and 95%+ 1-recall@1 on a 16 core machine", where compression-based methods "plateau at around 50% 1-recall@1".
- **Layout and search.**
  - PQ codes ("e.g., 32 bytes per data point") stay in RAM.
  - The graph and the full-precision vectors share 4 KB sectors.
  - Beam search fetches W ("say 4, 8") neighbourhoods per round trip.
  - The design target is "the number of round trip requests to disk to under ten, preferably five".
- **Build time:** a one-shot billion-point build "takes about 2 days on M64-32ms" (32 vCPUs, ≈ 1,100 GB peak memory). The merged build of overlapping k-means partitions "took about 5 days" within 64 GB.
- **Current library:** DiskANN3 advertises real-time updates "that support stable recall under long update streams" and "Hooks to allow attribute filters".

**Status:** VERIFIED (paper PDF via an author mirror; README)
**Evidence class:** E4
**Evidence:** https://suhasjs.github.io/files/diskann_neurips19.pdf (NeurIPS 2019; text extracted locally). The proceedings host was INACCESSIBLE: `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL` for proceedings.neurips.cc and papers.nips.cc. Also https://raw.githubusercontent.com/microsoft/DiskANN/main/README.md.
**Retrieved:** 2026-11-29T23:30:20Z (PDF); 2026-11-29T23:30:04Z (README)
**Implication for the spec:**
- **DiskANN is the strongest T2 alternative.** RAM would be PQ codes of 32–64 B instead of 136 B (−6 to −9 TB per replica). The IOPS fit: ~100–200 reads per shard-query is ≈ 10% of i4i's 3.2M at 2,070 shard-queries/s.
- **It loses at the design point on four counts:**
  - build time: days per 10⁹ 128-d points, against 3.2×10⁹ 1024-d per T2 shard;
  - update churn (F3);
  - filters (F8);
  - deterministic regional rebuilds (D9).
- It is kept as the T2 evolution candidate (D11).

**Outline delta:** none (new); answers the ledger's "SSD-resident designs".

### F5 — Partition-on-SSD (SPANN) and production centroid indexes: centroids in RAM, lists on SSD or object storage, balanced lists, boundary duplication, query-aware pruning

**Claim:**
- **SPANN's layout.** It "stores the centroid points of the posting lists in the memory and the large posting lists in the disk". It uses "hierarchical balanced clustering" and closure assignment of boundary vectors (≤ 8 replicas), and "query-aware" dynamic pruning.
- **Results:** "90% recall@1 and recall@10 in just around one millisecond with only 32GB memory" on billion-scale sets, 2× faster than DiskANN at equal memory.
- **Query difficulty varies widely:** "80% of queries only need to search 6 posting lists, while 99% of queries need to search 114 posting lists" (SIFT1M, top-1).
- **Vespa HNSW-IF (2022)** samples 20% of vectors at random as centroids ("Random centroid selection only requires one pass"). It reaches "90% recall@10 at just below 50 ms end-to-end" on SPACEV-1B and notes "locally attached SSD disks are rarely limited by random seek but by GiB/s throughput bandwidth".
- **turbopuffer** uses "SPFresh … a centroid-based approximate nearest neighbour index" because it "minimizes roundtrips and write-amplification, compared to graph-based indexes like HNSW or DiskANN", and it builds "exact indexes for metadata filtering".

**Status:** VERIFIED
**Evidence class:** E4 (paper); E4 (vendor engineering write-ups, production)
**Evidence:** https://ar5iv.labs.arxiv.org/html/2111.08566 (arXiv 2021-11-05; abstract, §3.2, Fig. 2, §4.2); https://blog.vespa.ai/vespa-hybrid-billion-scale-vector-search/; https://turbopuffer.com/docs/architecture.
**Retrieved:** 2026-11-29T23:23:02Z (SPANN); 2026-11-29T23:28:47Z (Vespa, turbopuffer)
**Implication for the spec:**
- We adopt the **in-RAM** variant of the partition family at the design point.
- From SPANN we adopt query-aware probe pruning, and balance monitoring as a re-cluster trigger.
- Lists on NVMe, with centroids in RAM, are the first T2 evolution step (D11).
- Vespa's random-centroid trick is our HD-9 fallback if fitted centroids are ruled "training" (D7).

**Outline delta:** EXTENDS `36_G2` §10 ("T2 codes might move to NVMe with a RAM-resident IVF coarse layer").

### F6 — IVF, PQ and fast-scan mechanics: list counts, fitting samples, id and centroid overheads, register lookup tables, refinement

**Claim:**
- **List counts by size:** K = "4*sqrt(N) to 16*sqrt(N)" below 10⁶ vectors; "IVF65536_HNSW32" for 1M–10M; "IVF262144_HNSW32" (2¹⁸) for 10M–100M; "IVF1048576_HNSW32" (2²⁰) for 100M–1B.
- **Fitting sample:** "between 30*K and 256*K vectors for training". FAISS itself calls this fitting "training".
- **Memory accounting:** "the ids corresponding to codes (8 bytes per item)" and "inverted list pointers + length (at least 16 bytes per centroid)".
- **Fast-scan:** it stores look-up tables "in registers". That needs "a look-up instruction (aka. shuffle)" and 4-bit codes ("8-bit PQ produces 256 LUT entries, so reduce it to 4-bit"), with entries "quantized to 8 bit". The kernel "handles 32 database vectors at a time".
- **Refinement:** a refine stage queries "`k` * `k_factor`" and recomputes "exact (or more accurate) distances".
- **Code families:** "the best topline precision is always obtained with a PQ as encoding" (10M–100M benchmarks).

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** FAISS wiki pages "Guidelines to choose an index", "Fast accumulation of PQ and AQ codes (FastScan)" and "Indexing 1G vectors" (raw.githubusercontent.com/wiki/facebookresearch/faiss/…). Also the Faiss library paper abstract, arXiv 2401.08281 (2024-01-16).
**Retrieved:** 2026-11-29T23:23:02Z (wiki); 2026-11-29T23:30:04Z (paper)
**Implication for the spec:**
- **Exa's kernel is a fast-scan over sign bits (E5 observation).** Its "16 possible values" per 4-d subvector is a 4-bit sub-code with a fixed (unfitted) 16-entry codebook. So binary asymmetric scoring and **PQ-4-bit fast-scan at the same 128 B share one kernel**. PQ-4bit fits its sub-codebooks and is the natural accuracy challenger (D2).
- **List counts:** we take 2¹⁸ for T0/T1 shards and 2²⁰ for T2 shards.
- **Ids:** our u32 ordinals save 4 B/vector against FAISS's 8 B ids.

**Outline delta:** CORRECTS the reading of `13_B2`'s `vec_overhead_bytes` (§1.2).

### F7 — RaBitQ: random-rotation binary codes with an unbiased estimator and an error bound

**Claim:**
- RaBitQ "quantizes D-dimensional vectors into D-bit strings" after "randomly rotating … with a random orthogonal matrix".
- It "guarantees a sharp theoretical error bound". PQ "simply treat[s] the quantized vector as the data vector … which is biased and provides no theoretical error bound", and PQ can "fail disastrously on some real-world datasets".
- FAISS sizes RaBitQ at "(d/8 + 8) bytes per vector" and notes it "requires a random rotation preprocessing step".
- LanceDB ships `IVF_RQ`.

**Status:** VERIFIED (abstract and introduction; docs)
**Evidence class:** E4
**Evidence:** https://ar5iv.labs.arxiv.org/html/2405.12497 (arXiv 2024-05-21); the FAISS guideline page; https://lancedb.com/docs/indexing/vector-index/.
**Retrieved:** 2026-11-29T23:23:02Z; 2026-11-29T23:28:47Z
**Implication for the spec:**
- **The rotation is data-independent** (random, not fitted), so it is not a "learned rotation" in `36_G2` D6's sense. RaBitQ is therefore an HD-9-safe challenger `code_kind`.
- **The error bound enables adaptive rescoring.** Rescore only candidates whose lower bound beats the current k-th score, instead of a fixed k′.
- **Cost:** +2 B per vector, and loss of the MRL prefix ordering. A prefix of rotated bits is still a valid random-projection sketch, at lower resolution (E5).

**Outline delta:** EXTENDS `36_G2` §8 (RaBitQ was listed as "G3's").

### F8 — Filtered ANN: pre-filter is exact and scales with matches, post-filter breaks under selectivity and correlation, and production engines switch on cardinality

**Claim:**
- **ACORN's analysis.**
  - Pre-filtering costs "O(sn+K)" and "always achieves perfect recall".
  - Post-filtering costs "O(log(n)+K/s)" when matches are uniform, and suffers under "predicate clustering" (query correlation).
  - Prior hybrid methods "support a severely restricted set of search predicates (e.g., only small sets of equality predicates)".
  - ACORN-γ's construction cost and size "increase proportionally to γ". It falls back to pre-filtering below a minimum selectivity: "leveraging pre-filtering in this way may degrade search efficiency, but not result quality, when errors occur in selectivity estimates".
- **Production engines switch on cardinality:**
  - **Lucene:** "If the filter cost is less than k, just execute an exact search … If the kNN search visits too many vectors without completing, stop and run an exact search".
  - **Vespa** switches to exact search below `approximate-threshold`: "default 0.05" in May 2022, now documented as "default 0.02". Post-filtering "auto-adjust[s] targetHits to targetHits/estimated-hit-ratio".
  - **Qdrant** uses a payload index "to accurately estimate the filter cardinality", full-scans below `full_scan_threshold`, adds filter-aware HNSW edges "for each payload index separately, but not for every possible combination", and offers ACORN.
  - **LanceDB** advises: "If using a selective filter you may need to increase `maximum_nprobes`".

**Status:** VERIFIED
**Evidence class:** E4 (paper; OSS code; vendor docs)
**Evidence:**
- https://ar5iv.labs.arxiv.org/html/2403.04871 (arXiv 2024-03-07; §3, §5.2);
- the Lucene source above;
- https://blog.vespa.ai/constrained-approximate-nearest-neighbor-search/ (20 May 2022);
- https://docs.vespa.ai/en/querying/nearest-neighbor-search-guide.html;
- https://qdrant.tech/documentation/concepts/indexing/;
- https://lancedb.com/docs/indexing/vector-index/.

**Retrieved:** 2026-11-29T23:23:02Z (ACORN); 2026-11-29T23:29:39Z (Vespa blog); 2026-11-29T23:29:04Z (Vespa guide); 2026-11-29T23:28:47Z (Qdrant, LanceDB); 2026-11-29T23:30:04Z (Lucene)
**Implication for the spec:**
- Every engine converges on "exact when few match; approximate with in-traversal filtering otherwise; widen when short".
- **Our shard knows the exact per-segment cardinality** from G4 postings, so ACORN's estimate-error concern disappears below the router (D5).
- Graph filter methods handle combinations badly (Qdrant: per-index edges only). Our filters are arbitrary unions of ≤ 1,200 domains AND date ranges, which favours a partition scan with bitmap masking.

**Outline delta:** EXTENDS `12_B4` F13 (the strategy is per segment and exact, not per query and estimated).

### F9 — Big-ANN NeurIPS'23 filtered track: recall against the filtered subset; winners used filter-aware data layouts

**Claim:**
- **Recall definition:** "For the filtered search, the recall is computed against the subset of P relevant to the filters".
- **Selection rule:** the highest throughput at ≥ 90% 10-recall@10.
- **Baseline:** Faiss, either "vector-first" (IVF, then remove non-matching results) or "metadata-first" (brute force over the matching subset).
- **Winners:**
  - ParlayANN built per-tag indexes: Vamana graphs plus a spatial inverted index for common tags, sequential storage for rare tags, and bit-vector intersections.
  - Puck labelled "each cluster … with the tags of the vectors in that cluster" to skip centroids.
  - "the top result is more than 11x faster than the baseline", and the gains "come mainly from a better handling of the filtering constraints, with more appropriate data structures".
- **Benchmark history:** the NeurIPS'21 challenge set hardware-constrained billion-scale tracks with FAISS and DiskANN baselines.

**Status:** VERIFIED (§4.1 of the 2023 report; the 2021 abstract)
**Evidence class:** E4
**Evidence:** https://ar5iv.labs.arxiv.org/html/2409.17424 (2024-09-25); arXiv 2205.03763 abstract (2022-05-08).
**Retrieved:** 2026-11-29T23:34:20Z; 2026-11-29T23:28:47Z
**Implication for the spec:**
- S-QC13 measures recall **against the filtered subset**, at a 90% 10-recall@10 floor (REQ-G3-19).
- Puck-style per-list summaries (zone maps and host-bucket filters per list block) are a MAY optimisation (REQ-G3-28).

**Outline delta:** EXTENDS `12_B4` S-QC13 (definition and floor).

### F10 — Recall is measured against exact search on the same data and representation

**Claim:**
- ANN-Benchmarks compares algorithms by "(approximate) quality measures" against exact k-NN ground truth, and finds that "very different approaches … yield comparable quality-performance trade-offs".
- LanceDB's documented recall check compares `bypass_vector_index()` (exact) with ANN results: `recall_at_k = len(truth & ann) / k`.
- Vespa: "The loss can be calculated by performing an exact neighbor search using approximate:false".
- Big-ANN reports k-recall@k at a throughput threshold (F9).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** arXiv 1807.05614 abstract (2018-07-15); the LanceDB and Vespa docs above.
**Retrieved:** 2026-11-29T23:28:47Z; 2026-11-29T23:29:04Z
**Implication for the spec:**
- **Three quantities that differ** (D8):
  - index recall: ANN vs exact over **the same int8 representation**;
  - full recall: vs exact fp16;
  - G2's relevance retention ρ, from judged relevance.
- A K1 release gate quotes which one it is.

**Outline delta:** EXTENDS `36_G2` D11 (ρ is not ANN recall).

### F11 — At our numbers the dense scan is memory-bandwidth-bound, and graph builds are two orders of magnitude costlier than partition assignment (our analysis)

**Claim:** At the design point (E5 arithmetic in §1.3–§1.4):
- **The T2 scan is bandwidth-bound.** A T2 node at peak must scan about 39 GB/s of prefix codes at the proposed probe depth. The ceiling under a 75 GB/s budget is 1.13×10⁶ entries (0.035% of the shard). CPU is not binding: fast-scan costs ~0.5 ns/code (E5 instruction count).
- **Builds differ by two orders of magnitude.** Re-assigning the whole index to a new codebook is ≈ 8.4k vCPU-h. A graph build extrapolated from F4 is ≈ 10⁶ vCPU-h order and ≈ 2 weeks of wall time per T2 shard on one 128-vCPU node: 1,536 vCPU-h per 10⁹ 128-d points × 3.2 × 8 (dimension factor) ÷ 128.

**Status:** UNVERIFIED (E5 derivation; the bandwidth and per-assignment costs are assumptions to measure)
**Evidence class:** E5
**Evidence:** §1 tables; F4 build times; `13_B2` §4.9 (peak executions, touch probabilities, replicas).
**Retrieved:** n/a (derived 2026-11-29)
**Implication for the spec:**
- Size probe depth by **bytes per shard-query × shard-queries per second ≤ bandwidth budget**, not by CPU alone. This makes a measured bandwidth row mandatory (REQ-G3-27).
- Layout choices that cut scanned bytes (the prefix block, D2) are first-order levers.

**Outline delta:** EXTENDS `13_B2` §4.9 (adds a bandwidth constraint to the shard model).

---

## 5. Design: the vector index on one page

```
 BUILD (home region, or every region deterministically: D9; G5 owns placement)
 DocEmbedding/PassageEmbedding fp16 rows (G2) ──▶ QuantizerProfile (G2): int8 + 1024-bit sign code (prefix | tail)
        │                                              │
        │        Codebook (per tier, per space, generation g): fitted once on a stratified sample (D7)
        ▼                                              ▼
 assign(int8 vector, codebook g) in integer arithmetic ──▶ list_id      ── per segment, per shard (doc-partitioned)
        ▼
 VectorSegment: list-major [prefix blocks | tail blocks | u32 ordinals] + pos map + int8 store (T0 RAM; T1/T2 NVMe)
        ▼      every Δ ≈ 60 s: delta_L0 segments ─▶ L1 (10 min) ─▶ L2 (hourly) ─▶ base (≈12 h T0, ≈3 d T1, ≈2 wk T2)
 readiness {segment ids, counts, checksum, codebook_id, profile} ─▶ G5 manifest: vector@space view + deletion bitmaps

 QUERY (per region; one bound release R)
 query vector (one encode, G2) ─▶ H2: CoarseProbe(codebook_g of each tier) ONCE ─▶ [list ids + centroid scores]
        ▼ fan-out with the read set (≈47 shard RPCs, shared with lexical)
 shard: for each segment of the view in R:
   filter? ─ exact |F∩seg| (G4) ─┬─ m = 0           → skip
                                 ├─ m ≤ E_max       → EXACT: gather codes by ordinal (pos) → full score
                                 └─ otherwise       → FILTERED-IVF: ordinal-first scan of probed lists (+widen ≤ B_f)
   no filter ───────────────────────────────────────→ IVF: stage A prefix fast-scan over probed lists (pruned)
   mask: deletion bitmap ∧ filter bitmap (in-scan)          → top M_A
   stage B: full 1024-bit asymmetric score                  → top k′
   stage C: int8 rescore (T0 RAM / T1,T2 ≤ 50 NVMe reads)   → MaxP per doc_key (T0) → deny-set check (CT-071)
   → top k_s with calibrated scores + stats{strategy, entries, budget_exhausted} ─▶ H3 fusion (comparable scores)
```

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 Why a partition and not a graph at 10¹¹

**Mechanism.**
- A graph index answers in about log N hops because each node stores M long and short links (F2). Its cost is the links, plus an expensive insert: a search per insert. Deletes degrade it (F3).
- A partition index answers by scanning the few lists whose centroids are nearest. Its cost is the scanned bytes. Insert means finding the nearest centroid and appending. Delete means flipping a bitmap bit.
- At 1024-bit codes the links (≥ 256 B) cost more than the code itself (128 B). At Δ = 60 s with immutable segments, the graph must either be rebuilt per segment, so queries search many graphs (Lucene), or be mutable, which conflicts with manifest-published immutable artifacts (`14_B3` D6).
- The partition's weakness is boundary vectors and uneven query difficulty (F5). Probe pruning and probe budgets handle it, and so does over-fetch into stages B and C.

**Invariant.** RAM per vector ≤ the B2 budget per tier (REQ-B2-04). Recall is a measured property of (codebook, profile, data), and is never assumed (INV-25; D8).

**Decision.** D1, IVF over binary codes in every tier, plus D11 (when T2 changes family).

### 6.2 Staged scoring and the bandwidth budget

**Mechanism.**
- **Stage A** reads only the 32 B prefix block of each entry in the probed lists. The lookup-table kernel processes 32 codes per shuffle per 4-bit group, which is the FAISS fast-scan layout (F6). The query-side table is Σ over each group of q_i·(hi_i − lo_i)·b_i, with the reconstruction levels hi_i and lo_i taken from G2's per-dimension calibration. That generalises Exa's ±1 table (F1) to calibrated, non-centred dimensions (`36_G2` D6).
- **Stage B** gathers the 96 B tails of the M_A survivors only (≈ 192 KB), and scores the full 1024 bits.
- **Stage C** rescores k′ candidates with int8 (`36_G2` D5): a 1 KiB vector each, in RAM for T0 and on NVMe for T1/T2.
- **All arithmetic is integer:**
  - table entries are 8-bit, summed in 16-bit;
  - the full-code score is 16-bit;
  - int8 rescoring uses an int16-quantised query against int8 vectors, accumulated in int32.

  Sums are therefore exact and associative, which matters for D9.
- **Calibration to one scale.** The returned score is a per-query affine map of the stage-C integer. It approximates the cosine in the release's space, so scores from different shards and tiers are **comparable** for H3 (`36_G2` D2).

**Why the prefix.**
- Bandwidth binds (F11). Scanning 32 B instead of 128 B per entry lets T2 probe 4× more lists for the same bytes.
- Stage B repairs the prefix's coarseness. Stage A only has to keep the true top-k′ inside its top-M_A (0.34% of the scanned entries), a forgiving criterion.
- The prefix is an MRL prefix for G2's default model (MRL 32–1024) and a random-projection subset for RaBitQ.
- If K1 shows stage-A loss on a slice, p rises to 512 bits, at the cost of fewer probes inside the same bandwidth budget.

**Per-shard return count.**
- Shards are random document partitions, so the number of a tier's global top-K that falls in one shard is Binomial(K, 1/n).
- Returning k_s = ⌈K/n + 4√(K/n)⌉ captures each shard's share with probability > 0.9999 per shard. For K = 300 that is 24 per shard across T2's 28 shards, and 40 per shard across T0's 14 (REQ-G3-07).
- H3 sets K per tier and class (CT-062).

**T0 multi-vector.**
- MaxP per `doc_key` is applied after stage C. The slot is decoded from `ordinal<<4 | slot`, and the best slot is returned as a hint for H5 (`36_G2` D4).
- Stage A over-fetches at the vector level. k′ = 200 for T0 covers about 50 docs at 4 vectors each.

**Invariant.** INV-25: a returned candidate always carries a stage-C score. INV-11: one release, one space, one codebook per tier view.

**Decision.** D2 (layout), D3 (pipeline).

### 6.3 Filtered ANN without estimates

**Mechanism.** All hard filters reduce to ordinal sets per segment:
- domain include/exclude via host postings;
- date ranges via G4's range index;
- category and language;
- text include/exclude via G1 term postings, which Exa calls "approximate (word-level)" (`03_A3` F7).

G4 returns a compressed set F with its exact cardinality m before any vector work. For a segment with n vectors, the shard picks one of three strategies.

**EXACT** (m ≤ E_max = 2×10⁵).
- For each ordinal in F: `pos[ordinal]` → code slot → full-code score.
- For T0, all of the doc's vector ranks via `vec_offset`.
- Then stages B and C as usual.
- Cost ≈ m × (two cache-line gathers + scoring) ≈ 3–5 ms at E_max (E5).
- Recall at the code level is 100%, which is ACORN's "perfect recall" pre-filter (F8).

**FILTERED-IVF** (m > E_max).
- Probe the coarse list in centroid order. For each 32-entry block, read the 128 B of ordinals and test them against F (roaring containers, walked monotonically because each list is sorted by ordinal). Skip the block's code bytes entirely when no entry passes.
- Continue until both hold: (a) at least nprobe_base lists are probed, so filtered recall matches unfiltered recall for uncorrelated filters; (b) at least M_A·(filter factor) matches are collected. Stop early if the entry budget B_f is exhausted.
- **Cost per probed entry** is a 4 B read and a bitmap test, about 30× fewer bytes than scanning codes. With B_f = 4×10⁶ the scan reaches k′ = 50 matches down to s ≈ 10⁻⁵ for uncorrelated filters (expected matches = s × 4×10⁶). That overlaps the EXACT regime: T2's E_max threshold is s ≈ 6.2×10⁻⁵, so the two strategies cover the whole selectivity range with no gap.
- **Correlated filters** (arXiv pages for a physics query) fill early.
- **Anti-correlated filters** (excluding the dominant domains for a topic) need widening. That is the budgeted case.

**Unfiltered IVF** is filtered-IVF with only the deletion bitmap as mask.

**Budget exhaustion.**
- The shard returns what it found, with `budget_exhausted = true` and m.
- H2's per-tier policy may re-issue that shard as EXACT if m ≤ E_esc fits the remaining deadline. PROPOSED: lite never; auto up to 2×10⁶ (≈ 30 ms); deep up to 10⁷.
- Otherwise the trace and K2 record it. Whether it becomes a public notice is an open question (OQ-G3-3).

**Correctness is independent of strategy.**
- Every returned candidate is re-checked against F at the shard (REQ-G3-11), and H3/H5 re-check it again (`12_B4`).
- Exclusion filters can make F's complement tiny. The same arithmetic applies to F's actual size.

**Router interface.** H1's `selectivityEst` (CT-061) still matters for class (QC-13 when s < 10⁻⁴, `12_B4` D1), tier order and deadline planning. It is never used to choose a shard's strategy.

**Invariant.**
- INV-20 holds: inference never relaxes a hard constraint.
- *Filter exactness* (INV-G3-b, proposed): a shard never returns a candidate outside F, under any strategy or budget.
- Determinism (INV-G3-c): the budget is counted in entries, not milliseconds.

**Decision.** D5.

### 6.4 Updates: append, mask, compact, re-cluster

**Mechanism.**
- **Δ deltas.** Each release Δ (≈ 60 s) builds, per shard, a delta_L0 segment of the new or changed vectors. Each vector is assigned to the tier's **current** codebook, and its code is copied from G2's derived rows.
- **Masking.** The old version's ordinal is masked by the release's deletion bitmap in the same manifest. Per-document agreement holds (`14_B3` D6), and no "moved partition" window exists, because base and deltas are probed with the same list ids (DI-118).
- **Carry-forward** (`36_G2` D9): an unchanged-text refresh still gets a new ordinal in the new segment, but its code is copied with no GPU work. The vector view lags only for documents that were truly re-embedded. For those, B3's optional-view rule applies: the old vector is dropped until the new one is ready (a bounded dense-only dip of about the embed-plus-build latency; the lexical view still has the document).
- **Compaction.**
  - Levels: L0 → L1 every 10 min, L1 → L2 hourly, L2 → base when the segment set is ≥ 15% dead or the deltas are ≥ 10% of the base.
  - Expected cadence: T0 ≈ 12 h, T1 ≈ 3 days, T2 ≈ 2 weeks (§1.1).
  - Compaction concatenates lists in ordinal order, drops masked entries and renumbers ordinals. It does a linear pass with no distance computation.
  - Rewrites proceed one list range at a time (1/16 of the lists), so transient RAM stays ≤ ~5% of the shard. The result is a new immutable segment published by the next manifest; the old segment is collected at P7 (`14_B3` D6).
- **Query cost** is proportional to the probed fraction of **all live-plus-dead entries** across segments, independent of segment count to first order: per segment, a list-directory lookup per probe (≤ ~40 segments × 192 probes).
- **The re-cluster trigger.**
  - What drifts: list-length skew grows as new topics arrive, and new vectors' distance to their nearest centroid drifts upward.
  - When to act (D7): p99/mean list length > 4, a self-recall drop > 0.02, or any space or profile change.
  - What happens: a new codebook generation is fitted, every vector of the tier is re-assigned in the background (≈ $374 for the whole index), and the tier switches in one release per region.
- **SPFresh's in-place split-and-reassign** (F3) is the alternative if switches become too frequent.

**Invariant.**
- INV-12: codebook generations move forward with the manifest. A late segment built under an old generation is stored but never activated (FS-05 analogue).
- INV-13: per-key versions are visible in order.
- INV-3: a delta is visible only through the manifest.

**Decision.** D6, D7.

### 6.5 Recall: what is measured, against what, and when

**Three metrics.**
- **R_idx@k** = |ANN top-k ∩ exact top-k under the same int8 scores| ÷ k. It isolates partitioning, the prefix stage and the budgets.
- **R_full@k** compares against exact fp16 top-k. It adds int8 quantization loss.
- **ρ** is G2's judged-relevance retention, which includes the binary representation.

Gates quote which one they use (F10).

**Three instruments.**
1. **Generator gate (K1, per change of codebook, IndexProfile, QuantizerProfile or build definition; and nightly).**
   - Stream a shard's int8 vectors (T2: 3.3 TB at NVMe speed, minutes) and fp16 rows through a batch GPU job against a fixed query set. That set has ≥ 10⁴ queries per class slice, from CT-018 aggregates plus synthetic description-style queries; no raw ZDR queries.
   - Report R_idx@10/100 and R_full@100 per slice: class, language, length bucket, tier, segment age.
   - Report filtered R_idx@10 per selectivity bucket (10⁻²…10⁻⁶), **measured against the filtered subset** (F9).
   - Coverage: one shard per tier per gate run, and every shard weekly. The whole corpus is ≈ 1.2 GPU-h of compute plus streaming bytes (§1.4).
   - A 60 s release is never gated individually. It is produced by a gated generator, and the canary watches it.
2. **Online self-recall canary.**
   - Rate: ≤ 0.1% of **non-ZDR** executions per shard, re-run off the critical path at 4× nprobe and 4× M_A.
   - Measure: overlap of the production top-k_s with the high-effort top-k_s.
   - Retention: only aggregates are persisted. Query vectors live in region memory and are discarded after the shadow run (`36_G2` D12; INV-10).
   - Purpose: catch drift from deltas, imbalance or deletion fraction between gates.
3. **Strategy telemetry.** Strategy mix, entries per query, `budget_exhausted` rate by selectivity bucket, and bandwidth per node (K2).

**Floors (PROPOSED).**
- R_idx@100 ≥ 0.95 for T0/T1 and ≥ 0.90 for T2 (bandwidth-bound, F11).
- Filtered R_idx@10 ≥ 0.90 in every bucket (the Big-ANN floor, F9).
- Zero filter violations (S-QC13).

**Invariant.** INV-B4-c spirit: no recall claim without a measurement. A release carries the generator's report id (CT-G3-05).

**Decision.** D8.

### 6.6 Determinism, hedging and regional materialisation

**Mechanism.**
- **Hedging must be invisible.** H2 hedges shard RPCs to another replica after p95 (`13_B2` D7). That is safe only if both replicas return the same bytes.
- **Segment builds are pure functions** of (input cut, codebook, profile, build definition):
  - integer assignment over int8 vectors;
  - stable ordinal assignment in `doc_key` order;
  - stable list order;
  - deterministic compaction schedules keyed by release ids.
- **Query scoring is integer** (§6.2), and ties break on `doc_key`.
- **So replicas agree, and so do rebuilt regions.** Replicas of one region return identical candidate lists. A read region that **rebuilds** segments (B2 D8) can produce byte-identical segments, and checksums in the readiness record verify it.

This lets G5 settle Y2 §9.3 R2 either way: ship segments, or ship rows and rebuild, with the manifest naming logical content plus expected checksums.

**Invariant.** INV-11 (per-document agreement across regions' views of one release), INV-G3-c (determinism: identical inputs give an identical shard response).

**Decision.** D9.

### 6.7 Removal through the vector index

**Mechanism.**
- **Read time.** The shard probes the current deny set (CT-071) on its post-stage-C candidates before truncating to k_s. It over-fetches δ candidates (PROPOSED δ = 10% of k_s, minimum 5) so suppressed items are back-filled. This is the "serving, before top-k" enforcement point (`14_B3` D11).
- **Index hygiene.** The next release carries deletion bitmaps for newly suppressed `doc_key`s.
- **Late artifacts.** A vector computed after a removal (FS-06) may be built into a segment, but it is masked from the first release that contains it.
- **Purge (RM2 ≤ 30 days).** E5 schedules a targeted compaction of every segment holding the purged ordinals: codes, tails, int8 store and pos entries. Old segment artifacts in object storage are deleted. Verification scans for the `doc_key` in every live segment and retained artifact.
- **Rollback.** A rollback to an older segment set carries **current** bitmaps (`14_B3` D6), so compaction or rollback never resurrects removed content.

**Invariant.** INV-4.

**Decision.** D10.

---

## 7. Decisions

### D1 — Index family: IVF over RAM-resident binary codes with staged rescoring, in every tier

**Decision:** Every tier's vector view is an inverted-file partition (a shared codebook per tier) over 1024-bit binary codes held in RAM. Stage-B and stage-C rescoring follow, using int8 vectors resident in RAM (T0) or on NVMe (T1/T2). One code path serves all tiers. Only the parameters differ (IndexProfile).
**Evidence class:** E5 on E4 (F2–F6, F11), with E1 as a lens (F1)
**Options considered:**
- (a) HNSW in RAM (float, int8 or binary vectors);
- (b) an SSD graph (DiskANN/Vamana) with PQ in RAM;
- (c) a SPANN-style partition with lists on NVMe and centroids in RAM;
- (d) IVF over binary codes in RAM (chosen);
- (e) a flat exhaustive scan of the codes;
- (f) Exa-style cluster-partitioned shards over a partition index.

**Why not the others:**
- (a) Links cost ≥ 256 B/vector, which is +27 TB per copy and ≈ +$0.76M/month (§1.4). Graphs degrade under our 25%/day T0 churn (F3). Per-segment graphs multiply query cost under 60 s releases (F2).
- (b) Builds take days per 10⁹ 128-d points (F4). Mixed filters are weak (F8). Builds are not naturally deterministic, which hurts hedging and regional rebuilds (D9). It is the strongest T2 alternative at 10× (D11).
- (c) T2 at the proposed probe depth would read about 19 MB per shard-query from NVMe, ≈ 39 GB/s per node, well above i4i's ≈ 13 GB/s of 4 KiB IOPS (3.2M × 4 KiB; `ssd_node_iops`). It fits only at a shallower probe depth. It is the first evolution step (D11).
- (e) A T2 shard is 3.2×10⁹ × 32 B = 103 GB per query of prefix alone.
- (f) See D4.

**Invariant:** RAM per vector ≤ the B2 tier budget (REQ-B2-04). INV-25.
**Failure mode:** R_idx at the bandwidth-bounded probe depth misses the T2 floor on some slices. *Mitigation, in order:* query-aware pruning retuned per slice; stage-A p = 512 with fewer probes; T2 replicas ×(4/3); the D11 switch.

### D2 — Physical layout: shared per-tier codebook, list-major segments, prefix-blocked codes, u32 ordinals, a position map

**Decision:**
- **Codebook:** one per (tier, space, generation), with nlist = 2¹⁸ for T0/T1 and 2²⁰ for T2.
- **Segments:** list-major. Entries within a list are sorted by ordinal and stored as 32-entry fast-scan blocks, split into a **prefix block** (p = 256 bits) and a **tail block** (768 bits), plus u32 ordinals.
- **Position map:** `pos[ordinal]` → code slot, for the exact path. T0 also keeps `vec_offset[ordinal]`.
- **Codes are not residual:** they encode the raw vector, not the vector minus its centroid. A re-cluster then moves entries between lists without re-encoding them.
- **Code kinds:** `code_kind` defaults to G2's calibrated sign code. Registered challengers are PQ-4bit-fs (128 B, same kernel; F6) and RaBitQ (+2 B; F7), both measured in the K1 bake-off.

**Evidence class:** E5 on E4 (F6, F7; `13_B2` §4.7; `36_G2` D5)
**Options considered:**
- (a) the FAISS-default IVF layout (8 B ids; codes interleaved);
- (b) our layout;
- (c) residual codes (IVF-PQ "fsr");
- (d) codes stored by ordinal, with lists holding ordinals only.

**Why not the others:**
- (a) costs 140–144 B and scans 4× the bytes in stage A.
- (c) couples codes to the codebook generation, so every re-cluster becomes a re-derivation.
- (d) turns stage A into random gathers instead of sequential block scans.

**Invariant:** Every code in a tier view of one release is assigned under one `codebook_id` and encoded under one `quantizer_profile_id` (INV-G3-a, codebook closure; refines INV-G2-a).
**Failure mode:** A T2 segment exceeds 2³² ordinals as T2 grows. *Mitigation:* G5 adds shards (preferred), or u40 ordinals (+1 B/vector) (RK-G3-3).

### D3 — The shard pipeline: CoarseProbe once per tier, three integer scoring stages, calibrated scores, k_s from a binomial rule

**Decision:**
- **CoarseProbe** runs once per (execution, tier) in H2's DAG over the tier's codebook graph (~1 ms) and ships ≤ 4,096 (list, score) pairs to every shard of the tier. Shards prune with a query-aware rule: skip list ℓ when score(c₁) − score(c_ℓ) > τ, with τ per profile.
- **Scoring:** stage A (prefix, fast-scan) → top M_A → stage B (full code) → top k′ → stage C (int8) → MaxP per `doc_key` (T0) → deny-set check → top k_s, with k_s = ⌈K/n + 4√(K/n)⌉.
- **Only stage-C scores leave the shard**, calibrated to one scale per space.
- **Lite profile:** T0+T1 first (B2), nprobe ½, M_A 1,000, k′ 20.

**Evidence class:** E5 on E4 (F5 pruning; F6 refinement; `13_B2` §4.9)
**Options considered:**
- (a) per-shard coarse probes;
- (b) a broker-side probe (chosen; per-shard computation is the identical-output fallback);
- (c) two stages (full code → int8);
- (d) three stages (chosen);
- (e) returning code scores for H3 to fuse.

**Why not the others:**
- (a) repeats ~1 ms of CPU on 28 T2 shards per execution.
- (c) scans 4× the bytes.
- (e) violates INV-25, and code scores are not comparable across tiers.

**Invariant:** INV-25; INV-11 (one space, profile and codebook); scores comparable across shards and tiers of one release.
**Failure mode:** The broker probe and a shard's segments name different codebooks (a mixed-generation release). *Mitigation:* the manifest pins `codebook_id` per view, and a shard refuses a probe list whose `codebook_id` differs (`CODEBOOK_MISMATCH`, an internal error, fail loud).

### D4 — Sharding: document-partitioned and co-located with lexical and filter views; no cluster sharding

**Decision:**
- The vector view uses the tier's doc→shard map, with the same shard processes as lexical and filters (`13_B2` §4.9's shard-query includes "lexical WAND + ANN probe + filters").
- Each shard holds its slice of every list of the shared codebook.

**Evidence class:** E5 (with F1 as the compared alternative)
**Options considered:**
- (a) document-partitioned, co-located;
- (b) cluster-partitioned vector shards, separate from lexical (Exa's suggestion);
- (c) a separate vector fleet, document-partitioned.

**Why not the others:**
- (b) Fewer RPCs only for dense-only plans, but every plan includes the lexical baseline (`12_B4` D3, INV-21), so the fan-out is already paid.
  - Topic popularity is skewed, which creates hot shards.
  - A re-embed that changes cluster becomes a cross-shard move inside a release.
  - Filters and deletion bitmaps need a second ordinal space.
- (c) Doubles node count and RPCs for no isolation benefit at our scale.

**Invariant:** INV-11 (per-document agreement inside one shard's segment), INV-17 (a vector entry belongs to the same tier as its document).
**Failure mode:** Dense CPU or bandwidth starves lexical on a node at peak. *Mitigation:* per-query scan budgets, per-node bandwidth metrics, and the split of `cpu_ms_shard` into lexical and vector lines (REQ-G3-27) so G5 sizes replicas on the binding line.

### D5 — Filtered ANN: an exact per-segment cardinality selects EXACT or FILTERED-IVF; widening is budgeted; violations are impossible

**Decision:**
- **Strategy from exact counts.** Per segment: m = |F ∩ seg| from G4. Skip when m = 0, use EXACT when m ≤ E_max (2×10⁵), and FILTERED-IVF otherwise.
- **FILTERED-IVF** uses an ordinal-first block scan and widens in centroid order until nprobe_base lists are probed **and** enough matches are collected, or until B_f (4×10⁶ entries) is spent.
- **Exhaustion** returns `budget_exhausted` with m. H2 may escalate to EXACT up to E_esc, which is tier-dependent.
- **Re-check.** Every returned candidate is re-checked against F.
- **Optional skipping (MAY):** zone maps per list block (publishedDate min/max) and Bloom host summaries per list.

**Evidence class:** E4 (F8, F9) + E5 (§6.3 arithmetic)
**Options considered:**
- (a) post-filter with over-fetch (k/s);
- (b) pre-filter only (Exa's 2024 description, F1);
- (c) a filter-aware graph (ACORN, Qdrant extra edges);
- (d) per-attribute partitioned indexes (ParlayANN-style);
- (e) the cardinality-switched hybrid (chosen).

**Why not the others:**
- (a) fails under query correlation and low s (F8).
- (b) costs O(s·n). At s = 10⁻², a T2 shard has 3.2×10⁷ gathers ≈ 0.5 s.
- (c) carries graph costs (D1), and its edges cover single predicates, not our unions of ≤ 1,200 domains AND date ranges (F8).
- (d) multiplies storage per attribute value. It is a candidate only for a few hot categorical filters that K2 identifies.

**Invariant:** INV-20; INV-G3-b (filter exactness); INV-G3-c (budgets in work units).
**Failure mode:** An anti-correlated mid-selectivity filter exhausts B_f on many shards, so recall drops silently. *Mitigation:* the `budget_exhausted` rate per selectivity bucket is a K2 alarm and an S-QC13 slice, escalation runs within the deadline, and disclosure follows OQ-G3-3.

### D6 — Updates: immutable delta segments under the current codebook, deletion bitmaps, tiered linear compaction

**Decision:** As §6.4. The levels are L0 → L1 (10 min) → L2 (hourly) → base, at ≥ 15% dead or deltas ≥ 10% of base. A carry-forward copies codes without GPU work. A lagging re-embed drops the old vector in the same manifest (B3 optional view). Nothing is mutated in place after activation.
**Evidence class:** E4 (F3) + E5 (§1.1 churn)
**Options considered:**
- (a) periodic full rebuild with no deltas;
- (b) a mutable in-memory index (Vespa/Fresh-style);
- (c) immutable deltas sharing the codebook (chosen);
- (d) deltas with their own codebooks or flat scans.

**Why not the others:**
- (a) cannot meet L1i ≤ 5 min p50 (`14_B3` D3).
- (b) conflicts with manifest-published immutable artifacts and fenced activation (INV-3, INV-12), and with byte-identical replicas (D9).
- (d) flat-scanning 1M recent T0 vectors per query triples stage-A bytes. Per-delta codebooks break the single CoarseProbe.

**Invariant:** INV-3, INV-11 (per-document agreement), INV-12, INV-13.
**Failure mode:** Compaction falls behind during a T0 churn spike, so dead entries inflate the bytes scanned per query and RAM. *Mitigation:* compaction priority above re-cluster; a delta-bytes high-water alarm at 15% of shard RAM; shed T2 backfill first (`36_G2` FM-4).

### D7 — Codebook lifecycle: deterministic fitting as index construction, generations, triggers, a random-centroid fallback

**Decision:**
- **Fitting.** Centroids come from k-means on a stratified sample of ≥ 30 × K vectors (F6), using a recorded seed and sample id. Assignment uses integer arithmetic on int8 vectors.
- **Generations.** A generation is content-addressed (CT-G3-01). Re-clustering builds generation g+1 in the background (re-assignment ≈ 8.4k vCPU-h for the whole index) and switches each tier in one release per region. Generation g stays retained for ≥ 7 days for rollback (a forward release, INV-12).
- **Triggers:** p99/mean list length > 4; a canary self-recall drop > 0.02; an embedding-space or QuantizerProfile change (`36_G2` D10, where the new space's views are built under a new codebook).
- **HD-9 stance.** Fitting centroids (and PQ sub-codebooks, if adopted) is **index construction**, like building a B-tree over keys. The embedding function does not change. *If the operator rules otherwise,* the fallback is **random data points as centroids** (Vespa HNSW-IF, F5), which needs no iterative fitting, at some list-balance cost.

**Evidence class:** E4 (F5, F6) + E5
**Options considered:**
- (a) a fixed codebook forever;
- (b) periodic generations (chosen);
- (c) SPFresh LIRE in-place splits (F3);
- (d) random centroids by default.

**Why not the others:**
- (a) skew grows with topic drift.
- (c) mutates a shared structure per shard and breaks one-codebook-per-tier. It is reconsidered if switches exceed about one per week.
- (d) gives worse balance and is unmeasured, so it is held as the HD-9 fallback.

**Invariant:** INV-G3-a (codebook closure), INV-2 (the codebook is a keyed artifact), INV-12.
**Failure mode:** A new generation fits a skewed sample (for example English-heavy), and CJK lists bloat. *Mitigation:* stratified sampling; the per-language R_idx gate before the switch; generation g stays available.

### D8 — Recall measurement: three metrics, three instruments, gates on generators not releases

**Decision:** As §6.5: R_idx, R_full and ρ are kept distinct. The instruments are a generator gate on each codebook, profile or build change plus nightly, an online non-ZDR self-recall canary ≤ 0.1%, and strategy telemetry. The PROPOSED floors are R_idx@100 ≥ 0.95 (T0/T1) and ≥ 0.90 (T2), filtered R_idx@10 ≥ 0.90 per bucket, and zero violations.
**Evidence class:** E4 (F9, F10) + E5 (§1.4 costs)
**Options considered:**
- (a) offline benchmark sets only;
- (b) a per-release gate;
- (c) generator gates plus a canary (chosen);
- (d) relevance judgments only (ρ).

**Why not the others:**
- (a) is the wrong population (`36_G2` F12).
- (b) is 1,440 gates a day per region.
- (d) cannot separate an index regression from a model regression.

**Invariant:** No unmeasured recall claim. A release carries its generators' `AnnRecallReport` ids.
**Failure mode:** The canary's high-effort reference shares a bias with production (the same codebook). *Mitigation:* the weekly exact ground truth is the anchor, and the canary only detects drift.

### D9 — Determinism: pure builds, integer scoring, `doc_key` tie-breaks, checksum-verifiable regional materialisation

**Decision:** As §6.6. A shard's response is a pure function of (release, query vector, profile, probe list, filter set, deny epoch). Wall-clock time never truncates work. A late shard is H2's business (hedge or `PARTIAL_RESULTS`).
**Evidence class:** E5 (`14_B3` D5 RM-F; `13_B2` D7 hedging)
**Options considered:**
- (a) float kernels with ISA-specific reductions;
- (b) integer kernels (chosen);
- (c) time-bounded early termination.

**Why not the others:**
- (a) makes hedged replicas on different hardware disagree on near-ties.
- (c) makes results depend on load.

**Invariant:** INV-G3-c (proposed): identical inputs give a byte-identical shard response, in any replica, thread schedule or ISA.
**Failure mode:** A kernel upgrade changes integer table quantisation. *Mitigation:* the kernel version is part of the IndexProfile digest, so a change is a new profile through the D8 gate (mirrors `36_G2` D8 certificates).

### D10 — Removal: deny-set check before shard top-k, bitmaps at build, targeted purge compaction

**Decision:** As §6.7.
**Evidence class:** E5 on `14_B3` D11 (frozen CT-071, INV-4)
**Options considered:**
- (a) rely on index rebuilds;
- (b) read-time deny check plus bitmaps plus purge (chosen).

**Why not the others:** (a) ties RM1 to compaction cadence, which is up to two weeks for T2.
**Invariant:** INV-4 on every vector rung and segment artifact (refines `36_G2` D12).
**Failure mode:** A purge misses a pre-compaction segment retained for a pin or rollback. *Mitigation:* purge verification enumerates segment artifacts by `doc_key` across all retained releases and pins (`14_B3` D11 §9), and rollback manifests always carry current bitmaps.

### D11 — Memory hierarchy by tier, and the T2 evolution trigger

**Decision (design point):**

| Structure | T0 | T1 | T2 |
|---|---|---|---|
| Codebook + centroid graph | RAM | RAM | RAM |
| Codes (prefix + tail), ordinals, pos | RAM | RAM | RAM |
| int8 rescoring | RAM | NVMe | NVMe |
| Segment files (restart, rollback) | NVMe + object store | NVMe + object store | NVMe + object store |
| fp16 truth (G2) | object store | object store | object store |

- **Cold start** reloads RAM structures from local NVMe segment files (a 746 GB T2 shard at ~10 GB/s ≈ 75 s, E5) or from object storage, gated on checksums and warm-up (`13_B2` D7).
- **Evolution trigger.** T2 moves its lists to NVMe, SPANN-style, with centroids, ordinals and pos in RAM, when **either** condition holds:
  - (i) T2 code RAM exceeds ~35% of total index RAM cost at a scale step (today 12.2 of 46.1 TB ≈ 26%);
  - (ii) T2 R_idx stays below its floor at the bandwidth cap.

  The prefix scan is then bounded by NVMe throughput, so T2's probe depth is re-set (≈ 10⁵ entries per shard-query at 3.2 MB, ≈ 6.6 GB/s per node) and accepted only through the D8 gate. DiskANN (F4) is the alternative evaluated at that point.

**Evidence class:** E5 on E4 (F4, F5, F11)
**Options considered:**
- (a) everything in RAM;
- (b) the tiered residence above (chosen);
- (c) T2 on NVMe now.

**Why not the others:**
- (a) costs +108.5 TB of int8 in RAM per copy.
- (c) forgoes RAM-speed probes while RAM fits the B2 budget and the scale gain is 26%.

**Invariant:** Residence changes latency and depth, never correctness or filter exactness (mirrors `13_B2` D4).
**Failure mode:** An NVMe-resident T2 pushes the lite p99 (RK-B2-6). *Mitigation:* lite already routes T0+T1 first.

---

## 8. Trade-offs and alternatives (by mechanism)

| Axis | Options | Mechanism difference | Our pick, and when we'd switch |
|---|---|---|---|
| Structure | HNSW · Vamana/DiskANN · IVF (RAM) · SPANN (SSD lists) · flat | links + greedy hops vs scanning nearest lists vs scanning everything | IVF in RAM. **Switch** T2 to SSD lists or DiskANN at the D11 trigger |
| Code | calibrated sign (1 bit/dim) · PQ-4bit fast-scan · RaBitQ · int8 · 2-bit | fixed vs fitted sub-codebooks vs randomised with error bound; same 128 B kernel for the first two | sign (G2). **Switch** to PQ-4bit or RaBitQ if the bake-off shows R_idx gain at equal bytes (HD-9 ruling for PQ) |
| Scan bytes | full code · prefix block + tail · residual | bandwidth vs stage-A accuracy | prefix 256. **Switch** to 512 if stage-A loss shows on a slice |
| Filters | post · pre · filter-aware graph · per-attribute index · cardinality switch | O(K/s) vs O(s·n) vs γ× structure | cardinality switch with exact counts. Per-attribute indexes only for K2-identified hot filters |
| Sharding | by document · by cluster | co-location and agreement vs fewer dense RPCs | by document (lexical pays the fan-out) |
| Updates | rebuild · mutable index · immutable deltas + compaction · in-place splits (SPFresh) | freshness vs immutability vs complexity | immutable deltas. **Switch** to LIRE-style splits if codebook switches exceed about one per week |
| Coarse probe | per shard · once per tier | CPU vs a DAG dependency | once per tier (identical fallback) |
| **Exa's disclosed approach (E1, 2024-12-17; lens)** | 100k clusters; 256-d binary MRL; float-query register tables; filter pre-selection; uncompressed rerank; "shard … by cluster" | depends on a model trained for truncation; a cluster-shard suggestion | the shape is shared. Width: 1024 bits with a 256-bit stage A. Sharding: by document. Filters: cardinality switch rather than pre-filter always |
| Technologies as compared options (Q-7; X3 rules) | FAISS IVF/fast-scan, DiskANN3, Vespa HNSW/HNSW-IF, Lucene HNSW, Qdrant, LanceDB IVF_PQ/IVF_RQ, turbopuffer SPFresh | per §4 | contract-level spec; HD-4. LanceDB is notable because Exa standardised its data platform on Lance (`01_A7` F15), but Exa's current vector serving engine is UNKNOWN |

---

## 9. Failure modes and drills

| # | Fault | Detect | Recover | Invariant |
|---|---|---|---|---|
| FM-1 | A release mixes codebook generations across a tier's segments | manifest checker; shard `CODEBOOK_MISMATCH` | refuse publication; the broker probe pins `codebook_id` | INV-G3-a, INV-3 |
| FM-2 | The query encoder moves to a new space before the vector view (FS-20) | G5 pairing check (space_id, profile, codebook) | refuse publication | INV-11 |
| FM-3 | List imbalance after a topic shift (one list 40× the mean) | p99/mean list length; canary self-recall | build generation g+1; switch per region | INV-G3-a |
| FM-4 | An anti-correlated filter exhausts B_f | `budget_exhausted` rate by bucket | escalate to EXACT within the deadline; alarm; notice per OQ-G3-3 | INV-G3-b, INV-8 |
| FM-5 | T0 compaction falls behind during churn | delta-bytes ÷ shard RAM > 15% | compaction priority; shed T2 backfill | INV-3 (no partial loads) |
| FM-6 | Hedged replicas disagree | trace compare on hedge pairs; checksum mismatch at P6 | quarantine the replica; rebuild from artifacts | INV-G3-c, INV-11 |
| FM-7 | A late old-generation segment arrives after a codebook switch | activation fence | stored, never activated | INV-12 |
| FM-8 | Removed doc returned by dense-only retrieval | remove-then-read dense test (REQ-G2-19) | deny check before k_s; bitmap next release; purge | INV-4 |
| FM-9 | A cold start serves before segments are verified | warm-up gate; checksum | not ready until verified | INV-3 |
| FM-10 | A kernel upgrade changes table quantisation | IndexProfile digest changes; D8 gate | treat as a new profile | INV-G3-c |
| FM-11 | T2 bandwidth saturation at peak, so shard p99 is late | per-node scan GB/s; late-shard rate | H2 hedging and `PARTIAL_RESULTS`; probe-depth cap; replica add | `13_B2` D7 |

**Drill: "the vector build is two hours behind and a topic is breaking."**
- *Inject:* the GPU backlog delays re-embeds of 2×10⁶ T0 news docs, while a new topic sends queries to lists absent from the codebook's fit.
- *Detect:*
  - the vector-view lag lane rises;
  - the canary self-recall for news-class queries drops by 0.04;
  - new-vector distance to the nearest centroid shifts upward.
- *Recover:*
  - releases keep publishing; lagging docs drop their old vectors and stay lexically retrievable (`14_B3` D6);
  - fresh docs that have been embedded enter the deltas under codebook g;
  - generation g+1 is fitted on a sample including the backlog, re-assigned in about 2 h per T2 shard (the T0 shards are faster), and switched per region.
- *Invariant kept:* INV-11 (no document split across versions), INV-G3-a.

---

## 10. Evolution (v0 → design point → 10×)

| Stage | Vectors | Index | What changes |
|---|---|---|---|
| v0 (5×10⁶ docs) | ~2×10⁷ (`vectors_total` v0 = 5.3×10⁶ in B2; passages everywhere is affordable per `36_G2` §10) | **flat exact int8 scan**, one shard | the D8 harness and the shard contract (CT-G3-03) exist from day one; exact search is its own ground truth |
| prior (10⁹) | 1.06×10⁹ | IVF + codes, 1 shard per tier; first codebook generation switch rehearsed | filtered-IVF and EXACT switch; canary |
| design (10¹¹) | 1.06×10¹¹ | §1.3 parameters; broker CoarseProbe; compaction levels | bandwidth becomes the binding resource in T2 |
| 10× (10¹²) | ~10¹² | T2 lists to NVMe (D11) or DiskANN; prefix 128 bits; PQ-4bit/RaBitQ if gated | codes per copy ≈ 144 TB. RAM forces T2 off RAM |

What deliberately stays the same at every stage: the shard RPC, the codebook-closure rule, determinism, exact-cardinality filter switching, the three recall metrics and removal enforcement.

---

## 11. Invariants upheld

| Invariant | How this design upholds it |
|---|---|
| INV-2 | Codebooks, segments and readiness are keyed artifacts (build-definition digest plus inputs); builds are deterministic (D9) |
| INV-3 | A segment is visible only through the manifest after readiness. Cold-started replicas serve only verified segments (FM-9) |
| INV-4 | Deny check before shard top-k with back-fill; bitmaps at build; purge compaction; rollback carries current bitmaps (D10) |
| INV-5 | Every candidate resolves through segment → ordinal → `doc_key` → `DocEmbedding.artifact_key` → observation (G2 lineage) |
| INV-8 | `budget_exhausted`, strategy and stats in every response; `CODEBOOK_MISMATCH` fails loud |
| INV-10 | Codebooks and segments are per region (or verified copies); canary query vectors never leave region memory and exclude ZDR traffic |
| INV-11 | One release, one space, one profile and one codebook per tier view; per-document agreement via shared segment ordinals |
| INV-12 / INV-13 | Codebook generations and segments activate forward only; late segments stay inactive |
| INV-17 | Vector entries live in the same tier segments as their documents; a tier move masks in one tier and adds in the other in one manifest |
| INV-20 | Filters are exact at the shard and never inferred (D5) |
| INV-25 | Only stage-C scores leave a shard (D3) |
| INV-G2-a | Space closure, refined by INV-G3-a (codebook closure) |
| **INV-G3-a (proposed)** | **Codebook closure:** every segment of a tier's vector view in a release is assigned under the `codebook_id` that the view and the CoarseProbe name |
| **INV-G3-b (proposed)** | **Filter exactness:** no shard returns a dense candidate outside the request's filter set, whatever the strategy or budget |
| **INV-G3-c (proposed)** | **Deterministic shard response:** identical (release, query vector, profile, probe list, filter set, deny epoch) gives a byte-identical response on every replica, thread schedule and ISA |

---

## 12. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (blog, 2024-12-17; F1): Matryoshka-trained 4096-d vectors cut to 256 and binarised, a float query through register lookup tables, 100k clusters, filter pre-selection from inverted indexes, an uncompressed rerank, billions of vectors under 100 ms at > 500 QPS.
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; `01_A7` F15, F20): Lance tables are the interface to the index system.
> - **UNKNOWN:** the current vector engine, code width, shard layout and filter strategy at 10¹¹.

---

## Open questions

1. **OQ-G3-1 · HD-9 boundary for index construction** (operator q-candidate; sibling of G2-OQ-1). Do fitted index structures count as "training"? That covers IVF k-means centroids, PQ sub-codebooks and per-dimension reconstruction levels. A data-independent random rotation (RaBitQ) does not appear to be fitted at all. *Default here:* they are index construction, allowed. *Fallback if ruled otherwise:* random-sample centroids (F5), sign codes only.
2. **OQ-G3-2 · T2 recall vs cost** (operator q-candidate). Accept a lower dense index-recall floor in T2 (0.90 vs 0.95) because the tail scan is bandwidth-bound? The alternative is ≈ +$224k/month per extra T2 replica set (28 i4i nodes × $10.98/h × 730 h), or an earlier D11 switch. *Default:* accept 0.90 for T2 and gate per slice.
3. **OQ-G3-3 · Disclosing filtered-recall limits** (B1, H2). When shards report `budget_exhausted` and the response has fewer results than `numResults`, should the extended profile carry a notice (proposed `FILTERED_RECALL_LIMITED`)? *Default:* internal trace and K2 only; `compat` is unchanged.
4. **OQ-G3-4 · The memory-bandwidth figure** (B2, K4). The 150 GB/s sustained / 75 GB/s budget per node is unmeasured. It sets T2's probe ceiling. A microbenchmark on the chosen node class replaces it (REQ-G3-27).
5. **OQ-G3-5 · Required vs optional vector view per tier** (OQ-070; G5, H1). This note recommends optional in all tiers, with a vector-view lag lane (p99 ≤ 5 min PROPOSED). T0's dense-heavy classes (QC-03/04) see a dense-only dip for re-embedded docs. If K1's T0 slices show harm, declare T0 vectors required.
6. **OQ-G3-6 · G4 interface.** G3 assumes per-segment ordinal sets with exact cardinality in O(containers), including date ranges and ≤ 1,200-domain unions. G4 confirms its cost and representation (a roaring-like structure is assumed, not chosen).
7. **OQ-G3-7 · Cross-region transport** (Y2 §9.3 R2; G5). Determinism (D9) makes both "ship segments" and "ship rows and rebuild" checksum-verifiable. G5 chooses.
8. **OQ-G3-8 · KE entity vectors** (F5). 3×10⁹ entity vectors could reuse this component (its own codebook; QC-10's 300 and QC-06's 1,000 candidates), or use an exact int8 scan per KE shard. F5 decides.
9. **OQ-G3-9 · Ordinal width.** The T2 shard is at 75% of u32. G5 should cap a T2 segment at ~3.5×10⁹ vectors, or budget u40.
10. **Unread for this row:** the Filtered-DiskANN paper (fetched, text extraction failed; not cited) and the PQ paper (inria HAL returned a bot-check page; not cited, PQ mechanics taken from FAISS docs).

---

## Spec requirements emitted

1. **REQ-G3-01 (MUST)** Every value tier's vector view is an IVF partition over RAM-resident binary codes with staged rescoring. Per-vector RAM is ≤ 136 B (T1/T2) and ≤ 137 B (T0), plus the per-node codebook. *Acceptance:* a segment-size audit against worksheet ids `code_bytes_tN` and the T0 delta.
2. **REQ-G3-02 (MUST)** Exactly one immutable `Codebook` (CT-G3-01) per (tier, space, generation) is referenced by every segment of a tier's vector view in a release. The manifest names `codebook_id` and `index_profile_id` per vector view, and publication refuses mixed codebooks. *Acceptance:* the manifest checker; the FM-1 test.
3. **REQ-G3-03 (MUST)** The vector view is co-partitioned with the tier's lexical and filter views (the same doc→shard map) and uses the segment's shared ordinal space. *Acceptance:* a per-shard doc-set equality check per release.
4. **REQ-G3-04 (MUST)** A shard's dense search runs stage A (prefix), stage B (full code) and stage C (int8), and returns only stage-C (or exact) calibrated scores. *Acceptance:* a trace audit shows a stage-C span for every returned candidate (INV-25).
5. **REQ-G3-05 (MUST)** All scoring arithmetic is integer and associative, and ties break by (score desc, `doc_key` asc). Identical inputs give a byte-identical response across replicas, thread counts and ISAs. *Acceptance:* a replay test across two ISAs and two thread counts.
6. **REQ-G3-06 (MUST)** Shard work is bounded by work units (lists, entries, candidates), never by wall-clock time. Deadline overruns are handled by H2 hedging or `PARTIAL_RESULTS`. *Acceptance:* a throttled replica returns the same bytes, late.
7. **REQ-G3-07 (MUST)** Each shard returns k_s ≥ ⌈K/n + 4√(K/n)⌉, where K is the tier's dense target from CT-062 and n is the tier's shard count. *Acceptance:* a simulation over the release's shard map shows ≥ 99.9% capture of the global top-K.
8. **REQ-G3-08 (MUST)** CoarseProbe (CT-G3-04) runs once per (execution, tier). Shards accept the probe list, and a shard-local computation produces an identical list. *Acceptance:* an equality test; the trace shows one CoarseProbe span per tier.
9. **REQ-G3-09 (MUST)** T0 passage hits are aggregated per `doc_key` (MaxP) at the shard before top-k_s, and the best slot is returned. *Acceptance:* no `doc_key` repeats in a shard response (with REQ-G2-12).
10. **REQ-G3-10 (MUST)** The filter strategy per segment comes from the exact cardinality of G4's ordinal set: skip at m = 0, EXACT at m ≤ E_max (PROPOSED 2×10⁵), FILTERED-IVF otherwise. The strategy is reported in stats. *Acceptance:* unit tests at the boundaries; the S-QC13 strategy mix.
11. **REQ-G3-11 (MUST)** A shard never returns a candidate outside the request's filter set, and re-checks every returned candidate. *Acceptance:* S-QC13 violation count = 0 over 10⁻²…10⁻⁶ buckets, including anti-correlated filters.
12. **REQ-G3-12 (MUST)** FILTERED-IVF widens in centroid order up to an entry budget B_f per IndexProfile (PROPOSED 4×10⁶; lite 10⁶). On exhaustion it returns `budget_exhausted` with m, and H2 applies the tier's escalation policy (lite none; auto EXACT up to 2×10⁶; deep up to 10⁷). *Acceptance:* the anti-correlated filter test; K2 metric present.
13. **REQ-G3-13 (MUST)** Index changes are append-only immutable delta segments under the active codebook. Superseded and removed versions are masked by deletion bitmaps in the same manifest, and no activated segment is mutated. *Acceptance:* FS-01/FS-05 tests; segment checksums are stable after activation.
14. **REQ-G3-14 (MUST)** A carry-forward copies the code into the new segment without GPU work in the same release. A re-embed whose vector lags drops the old vector in the same release (`14_B3` D6 optional view). *Acceptance:* the view-lag test shows no document with two versions across views.
15. **REQ-G3-15 (SHOULD)** Compaction triggers at ≥ 15% dead entries or deltas ≥ 10% of the base. It is a linear per-list merge without distance computation, and its transient RAM is ≤ 5% of the shard. *Acceptance:* the compaction RAM high-water mark and duration metrics.
16. **REQ-G3-16 (MUST)** Codebook fitting is seeded and records its stratified sample id. Assignment uses integer arithmetic over the profile's int8 vectors. Re-fitting and re-assigning from the same inputs reproduces identical bytes. *Acceptance:* a reproducibility test.
17. **REQ-G3-17 (MUST)** A codebook generation change re-assigns the whole tier view in the background and switches it in one release per region. The previous generation stays retained ≥ 7 days for forward rollback. *Acceptance:* a switch and rollback drill.
18. **REQ-G3-18 (SHOULD)** Re-clustering triggers on p99/mean list length > 4, a canary self-recall drop > 0.02, or any space or QuantizerProfile change. *Acceptance:* the FM-3 drift drill.
19. **REQ-G3-19 (MUST)** A generator gate (codebook, IndexProfile, QuantizerProfile or build-definition change, plus nightly) requires:
    - R_idx@100 ≥ 0.95 (T0/T1) and ≥ 0.90 (T2) per gated slice, against exact search over the same int8 representation;
    - filtered R_idx@10 ≥ 0.90 per selectivity bucket, against the filtered subset.

    It publishes `AnnRecallReport` (CT-G3-05), and all thresholds are PROPOSED. *Acceptance:* the gate log attached to the profile or codebook registration.
20. **REQ-G3-20 (MUST)** Exact ground truth is computed by a batch job over the deployed int8 vectors and fp16 truth: at least one shard per tier per gate run, and every shard weekly. *Acceptance:* job records referenced from reports.
21. **REQ-G3-21 (SHOULD)** An online self-recall canary runs on ≤ 0.1% of non-ZDR executions, off the critical path. Only aggregates are persisted, and query vectors never leave region memory. *Acceptance:* the ZDR exclusion test; the canary dashboard.
22. **REQ-G3-22 (MUST)** Shards check post-stage-C candidates against the current deny set (CT-071) before truncating to k_s, with over-fetch δ ≥ max(5, 10% of k_s). Suppressed `doc_key`s get deletion bitmaps in the next release. A purge rewrites every segment holding purged vectors within RM2, and verification covers segment artifacts retained for pins and rollbacks. *Acceptance:* the dense-only remove-then-read matrix (REQ-G2-19); the purge verification report.
23. **REQ-G3-23 (MUST)** Segment readiness (CT-G3-02) carries `space_id`, `quantizer_profile_id`, `codebook_id`, `build_def_digest`, input cut and checksum. G5's publication check verifies that they pair with the manifest's `QueryEncoderConfig`. *Acceptance:* an FS-20 test extended to profile and codebook mismatches.
24. **REQ-G3-24 (MUST)** QC-12 similarity seeds come from `GetVector(doc_key)` on the owning shard (CT-G3-06). The query runs through the standard path with the source `doc_key` excluded, and the call refuses suppressed `doc_key`s. *Acceptance:* a Find Similar integration test (CT-030).
25. **REQ-G3-25 (SHOULD)** K2 exports per shard: lists probed, entries scanned, scan GB/s per node, strategy mix, `budget_exhausted` rate by selectivity bucket, list-length skew, dead fraction, delta bytes, vector-view lag and canary recall. *Acceptance:* dashboard and alarms exist before C0 sign-off.
26. **REQ-G3-26 (MUST)** A restarting replica loads RAM structures from local NVMe segment files or object storage, and takes traffic only after checksum verification and warm-up. *Acceptance:* the restart drill (p99 time-to-ready recorded).
27. **REQ-G3-27 (MUST)** The capacity worksheet gains G3 rows through `assumptions.csv` (REQ-B2-02):
    - the memory-bandwidth budget per node class (measured);
    - `cpu_ms_shard_tN` split into lexical and vector components;
    - T0 +4 B/doc;
    - per-node codebook bytes;
    - compaction headroom;
    - nlist, nprobe, p_bits, M_A and k′ per tier.

    *Acceptance:* `capacity.py --check` passes with the rows cited.
28. **REQ-G3-28 (MAY)** FILTERED-IVF skips list blocks by publishedDate zone maps (min/max per block) and per-list host-bucket summaries. *Acceptance:* entries-scanned reduction on S-QC13 date and domain buckets, at equal recall.
29. **REQ-G3-29 (MUST)** The lite IndexProfile queries T0+T1 first and fits `bud_lite_retrieve` (100 ms p50 allocation). T2 is touched only when T0+T1 under-fill. *Acceptance:* the lite p99 slice (RK-B2-6).
30. **REQ-G3-30 (SHOULD)** The code-kind bake-off (sign vs PQ-4bit fast-scan vs RaBitQ, at ≤ 138 B/vector) runs in K1 under D8 before C0 freeze. PQ-4bit is admitted only after OQ-G3-1 is ruled. *Acceptance:* the bake-off report attached to the QuantizerProfile registration.

---

## Register deltas

### Sources
- How we built a web-scale vector database · first-party blog · exa.ai · E1 · 2024-12-17 · 2026-11-29T23:23:02Z · https://exa.ai/blog/building-web-scale-vector-db · read (re-fetch; corrects 36_G2 F11 wording)
- FAISS wiki: Guidelines to choose an index · OSS docs · github.com/facebookresearch/faiss · E4 · — (living wiki) · 2026-11-29T23:23:02Z · https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Guidelines-to-choose-an-index.md · read
- FAISS wiki: Fast accumulation of PQ and AQ codes (FastScan) · OSS docs · github.com · E4 · — · 2026-11-29T23:23:02Z · https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Fast-accumulation-of-PQ-and-AQ-codes-(FastScan).md · read
- FAISS wiki: Indexing 1G vectors · OSS docs · github.com · E4 · — · 2026-11-29T23:23:02Z · https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Indexing-1G-vectors.md · read
- The Faiss library (abstract) · paper · arxiv.org · E4 · 2024-01-16 · 2026-11-29T23:30:04Z · arXiv 2401.08281 · read (abstract)
- HNSW: Efficient and robust ANN search using Hierarchical Navigable Small World graphs · paper · arxiv.org · E4 · 2016-03-30 · 2026-11-29T23:23:02Z (API), 2026-11-29T23:30:04Z (ar5iv) · arXiv 1603.09320 · read (abstract)
- DiskANN: Fast Accurate Billion-point Nearest Neighbor Search on a Single Node · paper (author mirror) · suhasjs.github.io · E4 · 2019 (NeurIPS) · 2026-11-29T23:30:20Z · https://suhasjs.github.io/files/diskann_neurips19.pdf · read (text extracted locally); proceedings.neurips.cc and papers.nips.cc **INACCESSIBLE** (`curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL`)
- DiskANN3 README · OSS repo · github.com/microsoft/DiskANN · E4 · — · 2026-11-29T23:30:04Z · https://raw.githubusercontent.com/microsoft/DiskANN/main/README.md · read
- FreshDiskANN · paper · ar5iv.labs.arxiv.org · E4 · 2021-05-20 · 2026-11-29T23:23:02Z · https://ar5iv.labs.arxiv.org/html/2105.09613 · read (§1, §3.3, §5, Appendix B)
- SPANN · paper · ar5iv.labs.arxiv.org · E4 · 2021-11-05 · 2026-11-29T23:23:02Z · https://ar5iv.labs.arxiv.org/html/2111.08566 · read (abstract, §3, §4.2)
- SPFresh (abstract) · paper · arxiv.org · E4 · 2024-10-18 · 2026-11-29T23:23:02Z · arXiv 2410.14452 · read (abstract)
- ACORN · paper · ar5iv.labs.arxiv.org · E4 · 2024-03-07 · 2026-11-29T23:23:02Z · https://ar5iv.labs.arxiv.org/html/2403.04871 · read (abstract, §1, §3, §5) (re-fetch of 12_B4 source, full text)
- RaBitQ · paper · ar5iv.labs.arxiv.org · E4 · 2024-05-21 · 2026-11-29T23:23:02Z · https://ar5iv.labs.arxiv.org/html/2405.12497 · read (abstract, §1)
- ScaNN: Accelerating Large-Scale Inference with Anisotropic Vector Quantization (abstract) · paper · arxiv.org · E4 · 2019-08-27 · 2026-11-29T23:30:04Z · arXiv 1908.10396 · read (abstract)
- Results of the NeurIPS'21 Challenge on Billion-Scale ANN Search (abstract) · paper · arxiv.org · E4 · 2022-05-08 · 2026-11-29T23:28:47Z · arXiv 2205.03763 · read (abstract)
- Results of the Big ANN: NeurIPS'23 competition · paper · ar5iv.labs.arxiv.org · E4 · 2024-09-25 · 2026-11-29T23:34:20Z · https://ar5iv.labs.arxiv.org/html/2409.17424 · read (§3 metrics, §4.1 filtered track)
- ANN-Benchmarks (abstract) · paper · arxiv.org · E4 · 2018-07-15 · 2026-11-29T23:28:47Z · arXiv 1807.05614 · read (abstract)
- Billion-scale vector search using hybrid HNSW-IF · engineering blog · blog.vespa.ai · E4 · 2022-06-08 (updated 2026-02-20) · 2026-11-29T23:28:47Z · https://blog.vespa.ai/vespa-hybrid-billion-scale-vector-search/ · read
- Query Time Constrained Approximate Nearest Neighbor Search · engineering blog · blog.vespa.ai · E4 · 2022-05-20 · 2026-11-29T23:29:39Z · https://blog.vespa.ai/constrained-approximate-nearest-neighbor-search/ · read
- Vespa: Approximate nearest neighbor search using HNSW · OSS docs · docs.vespa.ai · E4 · — · 2026-11-29T23:29:04Z · https://docs.vespa.ai/en/querying/approximate-nn-hnsw.html · read
- Vespa: Nearest neighbor search guide · OSS docs · docs.vespa.ai · E4 · — · 2026-11-29T23:29:04Z · https://docs.vespa.ai/en/querying/nearest-neighbor-search-guide.html · read (filter-threshold section; defaults now 0.02)
- Lucene AbstractKnnVectorQuery.java (main) · OSS code · github.com/apache/lucene · E4 · — · 2026-11-29T23:30:04Z · https://raw.githubusercontent.com/apache/lucene/main/lucene/core/src/java/org/apache/lucene/search/AbstractKnnVectorQuery.java · read
- Qdrant: Indexing · vendor docs · qdrant.tech · E4 · — · 2026-11-29T23:28:47Z · https://qdrant.tech/documentation/concepts/indexing/ · read
- LanceDB: Vector Indexing · vendor docs · lancedb.com · E4 · — (v1.14.0) · 2026-11-29T23:28:47Z · https://lancedb.com/docs/indexing/vector-index/ · read
- turbopuffer: Architecture · vendor docs · turbopuffer.com · E4 · — · 2026-11-29T23:28:47Z · https://turbopuffer.com/docs/architecture · read
- Elasticsearch: kNN search · vendor docs · elastic.co · E4 · — · 2026-11-29T23:28:47Z · https://www.elastic.co/docs/solutions/search/vector/knn · fetched (one sentence read: exact kNN "is best for small datasets, pre-filtered subsets"); not cited beyond F8 context
- Filtered-DiskANN (WWW'23) PDF · paper · harsha-simhadri.org · E4 · 2023 · 2026-11-29T23:29:05Z · https://harsha-simhadri.org/pubs/Filtered-DiskANN23.pdf · fetched, **text extraction failed (timeout); not cited**. The arXiv title search returned 0 results
- Product quantization for nearest neighbor search (Jégou et al.) · paper · inria.hal.science · E4 · 2011 · 2026-11-29T23:30:04Z · https://inria.hal.science/inria-00514462/document · **INACCESSIBLE** (served a "Making sure you're not a bot!" challenge page)

### Claims
- G3-CL-1 · Exa (2024-12-17) divided documents into 100,000 clusters and searched the nearest cluster and nearby ones ("roughly 1000x" throughput), using 256-d binary MRL codes, a float-query lookup table in registers, filter pre-selection via inverted indexes and an uncompressed rerank; requirements billions of vectors, < 100 ms, > 500 QPS · E1 · vector DB · 2024-12-17 · VERIFIED · Exa blog (corrects 36_G2 F11 "probed about 100,000 clusters")
- G3-CL-2 · HNSW memory = (d·4 + M·2·4) B/vector; HNSW supports no removal (FAISS); the graph adds 20–40% over 768-d float vectors (Vespa) · E4 · ANN · VERIFIED
- G3-CL-3 · Static graph indexes lose recall over delete/re-insert cycles (HNSW, Vamana, NSG); FreshDiskANN sustains 1,800 inserts + 1,800 deletes/s at > 95% 5-recall@5 on 10⁹ points · E4 · 2021-05 · VERIFIED
- G3-CL-4 · DiskANN: 10⁹ points, 64 GB RAM + SSD, > 5,000 QPS, < 3 ms mean, 95%+ 1-recall@1 (16 cores); one-shot build ≈ 2 days on 32 vCPUs; merged build ≈ 5 days · E4 · 2019 · VERIFIED
- G3-CL-5 · SPANN: centroids in memory, lists on SSD; 90% recall@1/@10 in ~1 ms with 32 GB at 10⁹; 80% vs 99% of queries need 6 vs 114 lists (SIFT1M top-1) · E4 · 2021-11 · VERIFIED
- G3-CL-6 · Lucene filtered kNN: exact when filter cost ≤ k; exact fallback when the visit limit is reached; per leaf · E4 · current main · VERIFIED
- G3-CL-7 · Vespa approximate-threshold default 0.05 (2022 blog), documented as 0.02 now; post-filter-threshold default 1.0 · E4 · VERIFIED (default changed over time)
- G3-CL-8 · Big-ANN'23 filtered track: recall against the filtered subset at ≥ 90% 10-recall@10; the winner is > 11× the Faiss baseline through filter-aware data structures · E4 · 2024-09 · VERIFIED
- G3-CL-9 · At the design point, T2's dense scan is memory-bandwidth-bound (~39 GB/s per node at peak at the proposed depth; ceiling ≈ 1.1×10⁶ prefix entries per shard-query at a 75 GB/s budget) · E5 · serving · 2026-11-29 · UNVERIFIED (bandwidth assumed)
- G3-CL-10 · Re-assigning the whole 1.06×10¹¹-vector index to a new codebook ≈ 8.4k vCPU-h ≈ $374 at list price, vs ≈ 10⁶ vCPU-h order for a graph build extrapolated from DiskANN · E5 · build · UNVERIFIED (assignment cost assumed)

### Glossary
- **Codebook (IVF coarse quantizer):** the per-tier set of list centroids (plus their search graph) shared by every shard and segment of a tier's vector view in a release; versioned by generation.
- **Prefix block / tail block:** the split storage of each 1024-bit code. Stage A scans only the first p bits (default 256); stage B reads the remaining bits for survivors.
- **Stage A / B / C:** prefix scan → full-code asymmetric score → int8 rescore, inside one shard.
- **CoarseProbe:** the once-per-tier, per-execution search over centroids that yields the probe list.
- **EXACT / FILTERED-IVF:** the two filtered strategies, chosen per segment from an exact filter cardinality.
- **Ordinal-first scan:** reading a list block's ordinals and testing the filter bitmap before touching code bytes.
- **R_idx@k / R_full@k:** ANN recall against exact search over the same int8 representation / against fp16. Distinct from G2's ρ.
- **Self-recall canary:** overlap of production results with a high-effort re-run on sampled non-ZDR traffic.
- **Codebook closure:** the rule that all segments and the probe of a tier view share one `codebook_id`.
- **IndexProfile:** the versioned per-tier parameter set (codebook, quantizer profile, p, nprobe, pruning, M_A, k′, E_max, B_f, escalation, k_s rule, layout, kernel version).

### Contracts
- CT-G3-01 `Codebook` · G3 build → G5 manifest, shard runtime, H2 CoarseProbe, K1 · immutable, content-addressed (new)
- CT-G3-02 `VectorSegment` + `VectorViewReadiness` · G5 build (G3 format) → replicas, G5 P3/P4, E5, K1 · deterministic bytes; carries space/profile/codebook/build digest/checksum (new; extends CT-066 readiness)
- CT-G3-03 `DenseSearch` shard RPC · shard → H2/H3 · read-set bound; returns only stage-C scores + stats (new)
- CT-G3-04 `CoarseProbe` operator · G3 definition → H2 DAG · once per (execution, tier) (new)
- CT-G3-05 `AnnRecallReport` · K1 harness → G5 gate, K2 (new)
- CT-G3-06 `GetVector(doc_key)` · owning shard → H1/H3 QC-12 (new; supports CT-030)
- CT-066 · refined: each `vector@space` view names `codebook_id` and `index_profile_id`, and the publication check pairs them with `QueryEncoderConfig` (extends FS-20)
- G4 (requested): `FilterOrdinalSet` per segment with exact cardinality in O(containers) (new requirement on G4)

### Invariants
- INV-G3-a (new, proposed) · **Codebook closure** (refines INV-G2-a and INV-11).
- INV-G3-b (new, proposed) · **Filter exactness:** no dense candidate outside the filter set under any strategy (refines INV-20).
- INV-G3-c (new, proposed) · **Deterministic shard response** (supports B1 ranking stability, `14_B3` RM-F and hedging).
- INV-25 · confirmed and mechanised (stage C on every returned candidate).
- INV-4 · refined reach: segment artifacts retained for pins and rollback are purge-verified; rollback carries current bitmaps at the vector view.
- INV-11 · confirmed: the shared segment ordinal space gives per-document agreement across lexical, filter and vector views.

### Conflicts
- G3-CF-1 · 36_G2 F11 "probed about 100,000 clusters" vs Exa's text "divided our documents into 100,000 clusters … only search through that cluster and nearby ones" · resolution: the source text governs (F1).
- G3-CF-2 · 13_B2 `vec_overhead_bytes` "(per-vector id and routing overhead)" cites FAISS RaBitQ's +8 B, which are correction factors, not ids; FAISS IVF ids are 8 B separately · resolution: our layout fits 136 B with u32 ordinal + u32 pos and no factors; RaBitQ adds +2 B (§1.2).
- G3-CF-3 · Vespa's approximate-threshold default: 0.05 (2022 blog) vs 0.02 (current guide) · resolution: dated; neither is our threshold (ours is an absolute per-segment count, D5).

### Open questions
- OQ-G3-1 · HD-9 status of fitted index structures (k-means centroids, PQ sub-codebooks); random rotation · operator q-candidate.
- OQ-G3-2 · T2 index-recall floor (0.90) vs added T2 replicas or an earlier D11 switch · operator q-candidate.
- OQ-G3-3 · public notice for filtered-recall limits (`FILTERED_RECALL_LIMITED`, extended profile) · B1, H2.
- OQ-G3-4 · measured memory bandwidth per node class · B2, K4.
- OQ-G3-5 · required vs optional vector view per tier (OQ-070) · G5, H1, K1.
- OQ-G3-6 · G4 ordinal-set representation and cost · G4.
- OQ-G3-7 · cross-region transport, made checksum-verifiable by D9 (Y2 §9.3 R2) · G5, X2.
- OQ-G3-8 · KE entity vectors on this component vs exact scan · F5.
- OQ-G3-9 · T2 segment ordinal ceiling (u32 at 75%) · G5.

### Risks
- RK-032 · refined: index recall (R_idx) is now separated from representation retention; the T2 bandwidth cap adds an index-side contributor · G3, K1.
- G3-RK-1 (new) · the T2 scan is memory-bandwidth-bound at peak; recall or latency degrade under load spikes · likelihood medium, impact medium · bandwidth metric, probe-depth cap, hedging, D11 trigger.
- G3-RK-2 (new) · T0 churn (25%/day) outpaces compaction, inflating RAM and scan bytes · medium / medium · compaction priority, a high-water alarm.
- G3-RK-3 (new) · the T2 shard ordinal space nears u32 · low / high (overflow breaks builds) · shard cap or u40.
- G3-RK-4 (new) · an anti-correlated filter workload drives a high `budget_exhausted` rate, a silent recall loss · medium / medium · S-QC13 bucket alarms, escalation, OQ-G3-3.
- G3-RK-5 (new) · an HD-9 ruling against fitted centroids forces random centroids with worse balance · low / medium · fallback measured in the D8 gate.

### Design inputs
- G3-DI-1 · B2/K4 worksheet: rows for the memory-bandwidth budget; `cpu_ms_shard_tN` split into lexical and vector; T0 `code_bytes` +4 B/doc; codebook bytes per node (≤ 2.4 GB T2); compaction headroom against `node_ram_usable`; nlist, nprobe, p_bits, M_A, k′ per tier; re-cluster and ground-truth batch lines (≈ 8.4k vCPU-h per generation; ≈ 1.2 GPU-h + 217 TB stream per weekly full ground truth).
- G3-DI-2 · G4: per-segment `FilterOrdinalSet` with exact cardinality; shared segment ordinals; optional zone maps per list block.
- G3-DI-3 · G5: the manifest's vector view names `codebook_id` + `index_profile_id`; codebook-closure check; segment determinism and checksums (supports the R2 choice); compaction levels and cadence per tier; T2 ordinal cap; the D11 trigger.
- G3-DI-4 · H2: a CoarseProbe node once per tier; tier-dependent EXACT escalation on `budget_exhausted`; hedging relies on deterministic shard responses.
- G3-DI-5 · H3: dense scores are calibrated and comparable across tiers and shards; per-tier K allocation drives k_s.
- G3-DI-6 · K1: the D8 instruments and floors; filtered recall against the filtered subset; the code-kind bake-off (sign / PQ-4bit / RaBitQ).
- G3-DI-7 · K2: the REQ-G3-25 metrics; the vector-view lag lane.
- G3-DI-8 · F5: the reusable component for entity vectors (OQ-G3-8).
- G3-DI-9 · *(omitted from the public edition)*
