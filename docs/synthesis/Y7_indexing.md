# Y7 — Indexing stream synthesis (L2): the lexical index, the embedding plane, the vector index, filter and specialised indexes, and build, shard, tier and publish

**Stream:** G (indexing)
**Ledger row:** Y7 (synthesises G1–G5; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T02:36:45Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief)
**Mode:** living until stream G closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:**
- **Medium-high on the mechanisms and their composition.** Each note rests on several source families: E4 papers with measurements, OSS engine docs and code, production write-ups, model cards, E1 Exa disclosures and E5 arithmetic over worksheet rows. The five notes converge on one physical idea: immutable, content-addressed segments sharing one ordinal space per segment, scored in integer arithmetic, published as one manifest per Δ ≈ 60 s (`35_G1` header; `36_G2` header; `37_G3` header; `38_G4` header; `39_G5` header).
- **Medium-low on every byte, read, bandwidth and latency figure for our corpus.** Nothing was benchmarked. The figures most likely to move:
  - bytes per posting (`35_G1` OQ-G1-1);
  - T2 NVMe reads per shard-query (OQ-314);
  - memory bandwidth per node (OQ-329);
  - cache-miss latency for filter tests (RK-212);
  - write amplification (RK-214);
  - binary-code retention for the chosen model (RK-032).
- **Low on every Exa internal.** Exa discloses a BM25 engine (2025), a vector database (2024), filter pre-selection (2024), two value tiers, few-minute ingestion and a real-time EU replica (2026). It does not disclose its current engine at 10¹¹, a delta index, a release protocol or a transport mechanism (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`35_G1` D5, `37_G3` F11), a worksheet id quoted by a note (`` `ram_per_doc_t2` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`). The G-stream register deltas are folded (`docs/research/README.md`), so this file uses **final register ids** and gives the note's provisional id on first use where it helps (CT-297 = `CT-G1-01`). Where this synthesis adds or compares numbers from several notes, the line says "synthesis arithmetic". Exa facts are as of 2026-11-29/30 (Q-20). Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1, dated) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:**
- **G1:** lexical index;
- **G2:** embeddings (the representation and the embedding space, not the ANN structure);
- **G3:** vector index;
- **G4:** metadata, filter and specialised indexes, including the KE attribute, geo and series projections;
- **G5:** index build, sharding, value tiers, replication and release publication.

**Notes read in full:**

| Note | Path | Findings · decisions · REQs | Folded register ids |
|---|---|---|---|
| 35_G1 | `docs/design/35_G1_lexical-index.md` | F1–F12 · D1–D13 · REQ-G1-01…24 | CT-297…304 (CT-G1-01…08); CT-066, CT-222, CT-329, CT-330 refined; INV-150…153 (INV-G1-a…d) + INV-2, 3, 4, 11, 20, 24, 46 confirmed; CL-644…652; CF-159…164 (CF-G1-1…6), CF-077 resolved, CF-171 sided; OQ-313…319 (OQ-G1-1…7), with OQ-122, OQ-137, OQ-246, OQ-335 and OQ-343 resolved; RK-197…200 (+ RK-036 mitigated in part); DI-407…419 (+ DI-439, DI-451) |
| 36_G2 | `docs/research/36_G2_embeddings.md` | F1–F12 · D1–D12 · REQ-G2-01…21 | CT-305…309 (CT-G2-01…05); CT-016, CT-066 refined; INV-154 (INV-G2-a) + INV-2, 4, 11 refined; CL-653…661 (CL-202 aligned); CF-165…167, with CF-096 and CF-133 raised by other rows; OQ-320…325; RK-201, RK-202 (+ RK-004, RK-032 refined); DI-420…426 (+ DI-271) |
| 37_G3 | `docs/design/37_G3_vector-index.md` | F1–F11 · D1–D11 · REQ-G3-01…30 | CT-310…315 (CT-G3-01…06); CT-066 refined; INV-155…157 (INV-G3-a…c) + INV-2, 4, 11, 20, 25; CL-662…671 (CL-556 cited); CF-168…170, plus CF-171, 172, 174, 175 raised against it; OQ-326…333 (OQ-070 input); RK-203…207 (+ RK-032); DI-427…435 |
| 38_G4 | `docs/design/38_G4_filter-and-specialised-indexes.md` | F1–F11 · D1–D12 · REQ-G4-01…22 | CT-316…324 (CT-G4-01…09); CT-040, CT-066, CT-172, CT-220, CT-312 refined or realised; INV-158…160 (INV-G4-a…c) + INV-4, 15, 20, 44, 156; CL-672…680 (CL-208 promoted); CF-171…174 (CF-G4-1…4), CF-112 raised by F5; OQ-334…342 (OQ-235, OQ-330 resolved); RK-208…212; DI-436…445 |
| 39_G5 | `docs/design/39_G5_build-shard-tier-publish.md` | F1–F13 · D1–D12 · REQ-G5-01…28 | CT-325…331 (CT-G5-01…07); CT-066, CT-075, CT-222 refined or implemented; INV-161…164 (INV-G5-a…d) + INV-2, 3, 4, 11, 17; CL-681…688; CF-175…178 (CF-G5-1…4), CF-090, CF-091 raised by E5, CF-159, CF-160, CF-164 raised by G1; OQ-343…347, with OQ-066 (cost), OQ-070, OQ-331 and OQ-333 resolved; RK-213…216 (+ RK-039, RK-043 mitigated); DI-446…457 |

**Register rows read:**
- **Contracts:** CT-016, CT-040, CT-066, CT-075, CT-172, CT-220, CT-222, CT-297…331.
- **Invariants:** INV-3, INV-4, INV-8, INV-11, INV-12, INV-17, INV-20, INV-21, INV-24, INV-25, INV-44, INV-46, INV-108, INV-150…164.
- **Conflicts:** CF-077, CF-090, CF-091, CF-096, CF-112, CF-133, CF-159…178.
- **Open questions:** OQ-061, OQ-066, OQ-070, OQ-122, OQ-137, OQ-235, OQ-246, OQ-313…347.
- **Risks:** RK-004, RK-032, RK-036, RK-039, RK-043, RK-197…216.
- **Claims:** CL-202, CL-208, CL-556, CL-644…688.
- **Design inputs:** DI-407…457.

**Frame:** `Y2` §4.1–§4.2 (shape and component register), §6.1–§6.3 (populations, per-plane numbers, latency targets), §7 (read set, retention classes), §9.3 (R2 cross-region transport), §10 (G1 list: B9 T2 postings on NVMe, B13 two retention classes, B15 scalar fitting = tuning, C2 "G5 decides" transport, C5 E3 owns the model plane, C6 CT-071/INV-4 frozen).

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger rows G1–G5 still read `open` (`docs/research-ledger.md`, §G table), while the research index lists all five as "done (folded)".
- CF-171 records the ordinal-order conflict as G3 vs G4 only. `39_G5` §3 and §6.1 also assign ordinals "in `doc_key` order", so the conflict has three parties (§9.3 X-1).
- CF-175 is marked resolved by G5, but REQ-G3-14 still says "a carry-forward copies the code into the new segment … in the same release". The REQ text needs aligning (§9.3 X-2).
- OQ-070's register row records a `40_H1` routing input under "resolved". The view-requirement decision that closed it is `39_G5` D3, and the row should point there.
- The notes were written in a dependency order that left gaps:
  - `38_G4` and `39_G5` were written without `35_G1` and stated its interface as assumptions (`38_G4` OQ-G4-2; `39_G5` A-G1-1…5).
  - `35_G1`, written last, answered both (OQ-335 and OQ-343 resolved, with residual conflicts CF-160, CF-163 and CF-164).
  - `37_G3` was written before `38_G4` and assumed its `FilterOrdinalSet` shape (OQ-330, resolved with CF-172).
  - `39_G5` read `37_G3` but not `38_G4`.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem

A web-scale index for a search API owes every request one consistent snapshot of four co-indexed views (lexical postings, dense vectors, filter metadata and the document→observation map) over 10¹¹ served documents. That snapshot is refreshed about once a minute, partitioned into value tiers and replicated across regions. At the same time:
- every shard's answer has to be fast enough for a fan-out of about 47 shards per execution (`` `fanout_per_exec` ``);
- every shard's answer has to be exact or declared non-exact, and identical across hedged replicas;
- hard filters have to hold at any selectivity.

The canonical tensions are three:
- **bytes per item versus random access.** RAM is the binding resource (`39_G5` §1.4), and every per-candidate lookup is a cache miss at 3.2×10⁹ documents per tail shard (`38_G4` Verdict 1).
- **freshness versus immutability.** Readers need a repeatable read set, writers produce about 20,668 changed documents/s (`39_G5` §1.2).
- **compression versus exactness.** Codes, quantised vectors and pruning bounds must never silently lose a result (`35_G1` §6.3; `37_G3` §6.5).

### 2.2 Lexical retrieval

| Family | Mechanism | Canonical numbers | Characteristic weakness | Source |
|---|---|---|---|---|
| Document-ordered blocked postings (Lucene, PISA) | 128-integer packed blocks; skip data per block; `advance(target)` | 128-entry blocks; per-block competitive (freq, norm) impacts | per-segment dictionaries multiply vocabulary overhead | `35_G1` F2 |
| Compression codecs | VByte · Elias–Fano (PEF) · BIC · Opt-PFor · SIMD-BP128 · Roaring | URL-ordered ClueWeb09: VByte 9.20 bits/docid vs PEF 4.99 at ≈ 1.1 ns/int; BIC 4.43 but ≈ 6× slower; SIMD-BP128 postings 1.45–1.72 B per (docid, tf) | codec choice trades RAM for decode CPU | `35_G1` F3; CL-645, CL-646 |
| Doc-id reordering | URL order (cheap) · graph bisection (better compression) | bisection took 10.5 h of a 20.4 h PISA build | the costliest indexing step; bisection destroys URL locality | `35_G1` F9; `38_G4` F4 |
| Dynamic pruning | WAND · MaxScore · their block-max forms (BMW, BMM) · variable blocks (VBMW) | all rank-safe with valid bounds; MaxScore wins for large k and long queries, VBMW for small k; exhaustive OR ≈ 157 ms/query on 5×10⁷ docs | approximation comes only from inflated thresholds or early termination | `35_G1` F4; CL-647, CL-648 |
| BM25 / BM25F | non-negative IDF `log(1 + …)`; streams combined before saturation | defaults (1.2, 0.75) Lucene, (0.9, 0.4) PISA | stream-specific b needs per-stream lengths at query time | `35_G1` F5, F6 |
| Statistics scope | local per shard (`query_then_fetch`) vs global (`dfs_query_then_fetch`) | an explicit accuracy-for-latency trade | local IDF is incomparable across shards and tiers | `35_G1` F7 |
| Partitioning | document-partitioned random subsets with replicated pools | near-linear speedup | term partitioning is the exception | `35_G1` F8 |
| Learned sparse (SPLADE) | learned expansions in an inverted index | SPLADEv2 vs BM25: RR@10 0.369 vs 0.187, 220 ms vs 8.3 ms, 4.3 GB vs 0.74 GB | "wacky weights" defeat DAAT pruning | `35_G1` F10; CL-649 |
| Segmentation | UAX #29 · dictionary segmentation · CJK bigrams · delimiter catenation | — | Thai, Lao, Chinese and Japanese need dictionaries | `35_G1` F11 |

### 2.3 Embeddings and representations

| Family | Mechanism | Canonical numbers | Weakness | Source |
|---|---|---|---|---|
| Open bi-encoders | causal LLM, EOS pooling (Qwen3) · bidirectional, CLS pooling (Arctic, BGE-M3) | Qwen3-0.6B: 1024-d, MRL 32–1024, 32k context, instructions +1–5%; 4B = 6.79× FLOPs | vendor-reported benchmarks; truncation quality unpublished | `36_G2` F1, F2, F12; CL-653…655 |
| Matryoshka truncation | coarse-to-fine information in prefixes, if trained for it | up to 14× smaller "at the same level of accuracy"; STS 98.37% vs 96.46% at 8.3% size | untrained models degrade faster; re-normalise after truncating | `36_G2` F5 |
| Quantisation | int8 · binary · asymmetric float-query scoring · rescoring | binary retention 74.77–96.45% across models; int8 90.79–100% | model-specific; calibration-sample-dependent | `36_G2` F6; CL-657 |
| Late interaction | token-level MaxSim (ColBERTv2, PLAID) | 20–36 B per token vector | PB scale at web size | `36_G2` F7; CL-658 |
| Granularity | document · passage · proposition · late chunking | finer units retrieve better | late chunking is defined over mean pooling | `36_G2` F8 |
| Single-vector limits | — | dense retrievers underperform sparse on rare entities; top-k sets bounded by dimension | rare literals and enumeration need other generators | `36_G2` F9 |
| Inversion | Vec2Text | 92% of 32-token inputs recovered exactly | vectors are content | `36_G2` F10; CL-659 |

### 2.4 Approximate nearest neighbour

| Family | Mechanism | Canonical numbers | Weakness | Source |
|---|---|---|---|---|
| Graph in RAM (HNSW) | multi-layer navigable graph, log-hops | (d·4 + M·2·4) B/vector; +20–40% over 768-d floats | no native removal; degrades under churn; per-segment graphs in segment engines | `37_G3` F2, F3; CL-663, CL-664 |
| Graph on SSD (DiskANN, FreshDiskANN) | Vamana graph on SSD, PQ in RAM | 10⁹ points in 64 GB RAM, > 5,000 QPS, < 3 ms, 95%+ 1-recall@1; build ≈ 2 days | builds take days; filtered combinations weak | `37_G3` F4; CL-665 |
| Partition on SSD (SPANN, SPFresh) | centroids in RAM, balanced lists on SSD, boundary duplication, query-aware pruning | 90% recall@10 in ~1 ms with 32 GB at 10⁹; 80% of queries need 6 lists, 99% need 114 | SSD throughput bound | `37_G3` F5; CL-666 |
| IVF + fast-scan | coarse lists; 4-bit LUT in registers, 32 codes per shuffle; refine k·k_factor | 2¹⁸ lists for 10⁷–10⁸ vectors, 2²⁰ for 10⁸–10⁹; fit on 30–256 × K | boundary vectors; uneven query difficulty | `37_G3` F6 |
| RaBitQ | random rotation → D-bit codes with an unbiased estimator and an error bound | (d/8 + 8) B/vector in FAISS | loses MRL prefix order | `37_G3` F7 |
| Filtered ANN | pre-filter · post-filter · filter-aware graphs · cardinality switch | engines converge on "exact when few match, approximate with in-traversal filtering otherwise" | post-filter breaks under selectivity and correlation | `37_G3` F8; CL-667, CL-668 |
| Measurement | recall against exact search on the same data and representation; filtered recall against the filtered subset | Big-ANN'23 floor 90% 10-recall@10 | conflating index recall with representation loss | `37_G3` F9, F10; CL-669 |

### 2.5 Filters and specialised indexes

| Family | Mechanism | Canonical numbers | Weakness | Source |
|---|---|---|---|---|
| Compressed bitmaps (Roaring) | 2¹⁶-value chunks; arrays ≤ 4,096; bitmaps; runs | per-container cardinality counters | an AND over many chunk pairs is not O(1) | `38_G4` F2; CL-674 |
| Bit-sliced range indexes | range-encoded slices | cost linear in rows × slices | no better than a scan at 3.2×10⁹ rows | `38_G4` F3; CL-675 |
| Lead vs verify | the cheaper iterator leads; filters do not score; filter caching | Lucene `IndexOrDocValuesQuery`, `FILTER` | cost estimates can be wrong | `38_G4` F5 |
| Planner statistics | MCVs, histograms, independence by default, multivariate stats | — | independence fails on correlated columns | `38_G4` F6 |
| Zone maps / skip indexes | per-block min/max, Bloom | — | useless without correlation to the sort order | `38_G4` F7 |
| Time series | Δ-of-Δ timestamps, XOR values, 2-hour blocks | 1.37 B/point (Gorilla), 1–2 B (Prometheus) | low-frequency business series XOR badly | `38_G4` F8; CL-677 |
| Hierarchical cells (S2, H3) | Hilbert-ordered 64-bit ids; contiguous descendant ranges; coverings | `max_cells` default 8 | hexagons do not nest exactly | `38_G4` F9; CL-678 |
| Sketches (count-min) | over-estimate only, εN at 1−δ | — | probabilistic, costs memory | `38_G4` F10 |

### 2.6 Build, shard, tier and publish

| Family | Mechanism | Canonical numbers | Weakness | Source |
|---|---|---|---|---|
| Per-server segments (Earlybird) | one writable segment, background conversion | ~10 s to searchable | separate real-time fleet | `39_G5` F1; CL-681 |
| Tiered merging | merge similar sizes; cap merged size; reclaim deletes | segmentsPerTier 10, 5 GB cap, deletes 20% | write amplification vs dead bytes | `39_G5` F2 |
| NRT refresh | per-index refresh every second | — | no cut across indexes (no repeatable read set) | `39_G5` F3 |
| Segment vs document replication | copy finished segments vs re-index per copy | replica p50 CPU −87% | network and replica lag | `39_G5` F4; CL-682 |
| Bucketed placement (Vespa) | hash → buckets → weighted random election | removes only a failed node's buckets; ≈ 1/n on add | — | `39_G5` F5; CL-683 |
| In-sync copy sets | master-tracked set of up-to-date copies in consensus state | — | — | `39_G5` F6 |
| Object-store-first serving | searchable snapshots; local cache | DRAM ≈ 100 ns, NVMe ≈ 100 µs, S3 ≈ 100 ms | cold reads are slow | `39_G5` F7; CL-685 |
| Offline base + live buffer (Galene) | weekly immutable base, shipped snapshots, replica groups | — | three-layer, multi-fleet | `39_G5` F8 |
| Continuous incremental (Caffeine) | small-portion continuous updates | "50 percent fresher" | — | `39_G5` F9 |
| Selective search | topical shards + resource selection | matches exhaustive P@10 searching < 2% of docs | measured on early precision, not recall | `39_G5` F10; CL-684 |
| Tiering | high-value documents in a priority tier | membership drives efficiency | — | `39_G5` F11 |

### 2.7 Classic failure modes (domain)

- **Unsafe pruning.** A block bound below a covered score, or a threshold raised by an ineligible document, silently drops results (`35_G1` §6.3).
- **Stale bounds.** Precomputed block-max *scores* become invalid when collection statistics or parameters change (`35_G1` §6.2).
- **Incomparable local statistics.** Per-shard IDF biases fusion by tier (`35_G1` F7; `39_G5` D10).
- **Encoder/view mismatch.** A query vector from a different model, pooling or padding than the index produces plausible nonsense (`36_G2` §6.7, FM-1, FM-2).
- **Assumed quantisation retention.** "~96%" holds for one model only (`36_G2` F6).
- **Graph decay under churn.** Recall drops over delete/re-insert cycles (`37_G3` F3).
- **Post-filter under-fill.** It fails under low selectivity and query-filter correlation (`37_G3` F8).
- **Random access disguised as a cheap test.** A bitmap test over a 402 MB bitmap is a cache miss (`38_G4` §2.3).
- **Moved partition.** An updated vector reassigned to a different list in a delta becomes unreachable (`37_G3` §6.4; DI-118).
- **Cross-fleet shadowing.** A separate fresh index must mask the base copy across fleets (`39_G5` D1).
- **Resurrection.** A rollback, merge or replay brings back removed content (`39_G5` D9, §6.8).
- **Straggler hostage.** A two-phase activation makes the slowest node the region's clock (`39_G5` D6).

---

## 3. Exa's position (evidence-labelled, dated)

| Topic | What Exa says | Label · date | Note / register |
|---|---|---|---|
| BM25 engine | In-memory inverted lists. Rare-term (highest-IDF) candidates, pruning "inspired by the WAND top-k retrieval algorithm", "1000s of top results" at "sub-500ms". Postings grouped by tf 1–15 with variable-length doc-id deltas ("from 4 bytes to 1.3 bytes"); zstd on very large lists; one flattened buffer; "always accesses the postings list, never parts of it". Memory "over 1.8TB per 1 billion indexed documents" before a > 50% cut | DISCLOSED 2025-05-05 | `35_G1` F1; CL-644 |
| Vector database | Requirements: billions of 4096-float vectors, metadata filters, < 100 ms, > 500 QPS. Matryoshka-trained 4096-d vectors cut to 256 and binarised; the float query scored through a 16-entry LUT per 4-d subvector held in registers; "divided our documents into 100,000 clusters", searching "that cluster and nearby ones"; uncompressed rerank of extra results; "we can shard our data more easily (e.g. by cluster)" | DISCLOSED 2024-12-17 | `37_G3` F1; `36_G2` F11; CL-662, CL-661, CL-202 |
| Filters (index side) | "For each filterable value … we create inverted indexes", "hashmaps from the filterable value to a list of document IDs"; "only run our search algorithm over the documents that match the filter" | DISCLOSED 2024-12-17 | `38_G4` F11; CL-673 (promotes CL-208) |
| Filters (contract) | Domain entries are a hostname, a hostname + path prefix or a `*.` wildcard subdomain, ≤ 1,200 per list. `company`/`people` reject date filters, and `people` rejects `excludeDomains` | DOCUMENTED as of 2026-11-29 | `38_G4` F1; CL-672 |
| Embedding models and migration | In-house trained and fine-tuned embedding models (2.0, a "larger" 3.0, code-specific); dual-write embedding backfills "over our whole index" on up to 4,000 GPUs; a per-page Simhash decides whether to re-embed | DISCLOSED 2025-03 to 2026-11 (Skeleton talk, event 2026-11-05) | `36_G2` F11 (via `04_A4` F2, F4, F8, F16; `01_A7` F15) |
| Value tiers and stores | Two "mutually exclusive indices that have a different value" with "a different serving stack"; a content cache read from S3; a crawl history | DISCLOSED 2026-11-05 | `39_G5` F13 (CL-007 via `01_A7` F20) |
| Publication and regions | "Few-minute latency ingestion into all our different indices" while backfills run; crawl → retrievable ≈ 3 min p50; the main index replicated into the EU, "Petabytes of data, maintained in real time"; "faster cold starts" listed as a BM25 benefit | DISCLOSED 2025-05-05 · 2026-11-05 · 2026-11-13 | `39_G5` F13 (CL-006, CL-012, CL-013, CL-041; `04_A4` F5, F18) |
| Not disclosed | Current lexical and vector engines at 10¹¹; current code width after the 3.0 model; whether passages are embedded at serve scale; statistics scope; field weighting; a delta or fresh index; the release protocol; the tier criterion; whether every query hits both tiers; regional transport; filter engine at 10¹¹; bare-host and wildcard-apex semantics | UNKNOWN | `35_G1` §8; `36_G2` reference product; `37_G3` reference product; `38_G4` F1, reference product; `39_G5` F13 (OQ-003, OQ-004) |

**Reading the disclosures (INFERRED, as the notes state):**
- Exa's 2024 shape (partition, binary code, asymmetric LUT, uncompressed rerank) is the same family G3 chose from first principles (`37_G3` F1, D1).
- Its LUT over sign bits is a fast-scan with a fixed 16-entry codebook, so binary asymmetric scoring and PQ-4-bit fast-scan share one kernel (`37_G3` F6).
- Exa's 256-bit width depends on a model trained for truncation, which HD-9 rules out for us (`36_G2` F11, D5).
- Frequency-grouped whole-list postings suit streaming in RAM. They do not support `advance`, block skipping, filter-led evaluation or NVMe paging (`35_G1` F1).
- Exa's ≈ 0.9 KB/doc after its cut is the same order as our 990 B/doc for T1/T2: a cross-check, not a target (`35_G1` F1).
- `36_G2` F11 said Exa "probed about 100,000 clusters". `37_G3` F1 corrects this from the source text: it *divided* documents into 100k clusters (CF-168, resolved).

**Fidelity stance (Q-5/Q-21).** The *shape* is adopted: an ingest-time GPU embedding plane, a derived embedding column with dual-write migration, a change-gated re-embed, a float query against compressed codes, uncompressed rescoring, value-tiered indexes with different serving stacks, few-minute publication into every index, and a full EU replica (`36_G2` F11; `39_G5` F13). Every internal mechanism is first-principles (§4.5).

---

## 4. Our position

### 4.1 The index on one page

```
 WRITE PATH (home region)
 document table (E1/E2) ── per-view completion ranges (V_{n-1}, V_n] ── D3 verdicts · deny set @E_b · ke_cut K_n
   │  derived columns, each keyed by its definition:
   │   lexical   = CT-298: analysed token stream under AnalyzerDefinition CT-297 (≈ 2 KB/doc)       [G1 D7, D8]
   │   embedding = CT-306: fp16 1024-d in EmbeddingSpace CT-305; key H(space_id, input_digest)       [G2 D3, D5, D9]
   │   metadata  = D2 columns + D3 safety                                                            [G4 D3]
   │  change gates compare against the INDEXED / EMBEDDED reference:
   │   LexicalGate CT-303 (rare term ≤ D_rare, nav change, > 2% BM25 mass, carry age)               [G1 D8]
   │   Simhash carry-forward with lineage, max age 90 d                                              [G2 D9]
   ▼
 RELEASE COORDINATOR (leased, fenced) P1: cut → Δₙ per (tier, shard); re-insert iff a segment-view key changed,
   else overlay-only (deletions · doc→obs · scalars)                                                 [G5 D1, D2]
   ▼ 55 stateless pure builders, one per tier-shard (≤ 12 s)
 L0 SEGMENT per shard: ordinals in URL sort-key order (rev_host ‖ path ‖ doc_key), shared by all views  [G4 D1]
   lexical: 128-blocks, tf′ + norm byte, Pareto (tf′, norm) bounds; T2: 4 KiB pages + RAM summaries     [G1 D1–D6]
   vector:  list-major under the tier's codebook g; 256-bit prefix | 768-bit tail | u32 ord | 4 B tag    [G3 D2; G4 D5]
   filter:  forward columns · per-value bitmaps · count table · host directory                         [G4 D3]
   + readiness {checksum, codebook_id, profile, analyzer_id, sort_key_policy, …}                       [CT-299, CT-311, CT-318]
   ▼ put-if-absent by segment_id → SEGMENT STORE (object storage, per region) → P4 manifest + checker → P5 CAS
 compaction L0 → L1 (10 min) → L2 (1 h) → tiered base (≤ 5% shard RAM, ≤ 2²⁸ ordinals), staged in every region
   before a manifest references it                                                                   [G5 D8, D9]
   ▼ P6 in each region: stage → verify checksum → self-test (own rare term, own vector; masked absent) → flip
 SERVING DIRECTORY: in-sync set, R_bind = newest release on ≥ h_min = 2 replicas per shard group       [G5 D6]

 READ PATH (per region, one bound release R)
 H2: analyse once with R.analyzer_id; term weights w_t from TermStatsLookup@R.stats_gen (CT-304)         [G1 D9]
     ONE query encode (CT-307) under R's QueryEncoderConfig (CT-309)                                    [G2 D2, D7]
     CoarseProbe once per tier over the tier's codebook (CT-313)                                         [G3 D3]
     FilterSpec CT-316 (request fields only, HostCanonPolicy@v)                                          [G4 D2]
   ▼ ≈ 47 shard RPCs (CT-222), lexical + dense + filters in one shard process                            [G1 D13; G3 D4]
 SHARD, per segment at R: FilterOrdinalSet CT-317 (exact count or a sound upper bound)                   [G4 D4]
   lexical: filter-led if m ≤ L, else block-max MaxScore; θ from eligible docs only; skip iff Σ UB < θ   [G1 D5, D10]
   dense:   m = 0 skip · m ≤ 2×10⁵ EXACT · else FILTERED-IVF (tag + interval tests, budget B_f)        [G3 D5; G4 D5]
            stage A prefix → stage B full code → stage C int8 → MaxP per doc_key (T0)                     [G3 D3]
   deny set (CT-071) before heap insertion / before top-k_s; ties on doc_key; integer scores           [G1 D5; G3 D9, D10]
   ▼ LexicalCandidates CT-301 (release-global scores) · DenseSearch CT-312 (calibrated stage-C scores)
     + coverage {exact, pages_read, strategy, budget_exhausted} ─▶ H3 fusion
```

### 4.2 Decisions

The notes carry no ADR ids yet. Decisions are cited by note decision id. O1/X2 assign ADRs.

**G1 — lexical index (`35_G1`).**

| Id | Decision | Key reason | Rejected |
|---|---|---|---|
| D1 | Per-segment document-ordered index in G4's URL sort-key order; `text` family in every tier, `nav` (title + URL + host) in T0; positions in T0 only; T0/T1 in RAM, T2 on NVMe | `advance`, block skipping, filter-led mode and NVMe paging need document order | Exa-style tf-grouped whole lists; graph bisection (≈ 50% of build time, breaks domain intervals); impact-ordered postings (stats-dependent); a shard-wide dictionary |
| D2 | Per-block Elias–Fano or bit-packed docids, bit-packed tf′; sized at 2.0 B/posting until a 10⁸-doc sample is measured (expected 1.2–1.5 B) | RAM-bound fleet with spare CPU | VByte + zstd (9.2 bits); SIMD-BP128 everywhere (+2–3 bits); BIC (≈ 6× slower decode) |
| D3 | BM25 with the non-negative IDF; simple BM25F folded at index time (integer v_s: body 1, title 3, URL 2, code 2, anchor 2 at C1); fixed-point integer scoring; start at (0.9, 0.4) `text`, (1.2, 0.75) `nav`, tuned per slice | one list per term; replica agreement | per-field lists; stream-specific b; floating point |
| D4 | Block, page and list metadata store ≤ 4 Pareto (tf′, norm) pairs; bounds computed per query | valid under every stats generation and (k1, b) | precomputed max scores; separate max-tf/min-length (loose) |
| D5 | DAAT block-max MaxScore, rank-safe by seven rules (§6.3); multi-heap; a deterministic cost cap only when the plan sets it | long agent queries (7.6–12.7 terms), k_s 12–43 | rare-term-first (exact only with bounds, then it is MaxScore); BMW; score-at-a-time; wall-clock termination |
| D6 | T2: 4 KiB pages (≈ 2,048 postings) with RAM page summaries; short lists inlined in dictionary blocks; certified impact prefixes for long lists; sized at 250 reads per shard-query (100–600) | the NVMe cost unit is the page; ≈ 2.6 B/doc of RAM fits | T2 in RAM (+56% cost, ruled out by Q-38 B9); 128-block metadata in RAM (≈ 28 B/doc); pages without prefixes (3,000–30,000 reads); a separate fleet |
| D7 | One versioned analyser: NFKC case folding, UAX #29, CJK bigrams, identifiers whole and split, a code profile; no stemming; stopwords kept | lexical is the literal-precision generator | per-language stemming; a subword vocabulary coupled to a model |
| D8 | The `lexical` column is stored (closes OQ-137). A reference-based lexical gate decides carry vs re-insert on cosmetic refreshes (closes OQ-122, CF-077) | determinism audit and gate reference; no hidden new identifier | analyse at build; material-only (stale); every cosmetic refresh (+10.1 TB/day) |
| D9 | Global statistics delivered as fixed-point term weights by H2 from a term-sharded stats lookup; shards validate `stats_gen` and `analyzer_id`; unseen ⇒ df = 1; on a lookup outage the lexical generator is skipped loudly | a 50–360 GB table cannot fit T2's ≈ 24 GB slack | per-shard local stats; a table on every shard; a dfs round trip |
| D10 | Filter lead rule: filter-led iff m ≤ L (L = min df of `must` terms; with none, ¼ × rarest df; T2 cap 5×10⁴); block- and page-level interval skipping before decode or I/O | cost-based lead from exact counts | post-filter; always filter-led |
| D11 | Phrases positional in T0; conjunctive + `phrase_verified = false` + verification in T1/T2; identifiers are single tokens; passage-window mode in T0 | positions everywhere ≈ 196 TB per replica | shingle lists; no positions anywhere |
| D12 | No learned sparse at C0/C1; a C2 T0-only, inference-free, slice-gated option | ≈ 6× index, ≥ 25× DAAT CPU; English-only | replace BM25; add everywhere |
| D13 | Document-partitioned within tiers, co-located with vector and filter views; no term partitioning | co-located filters, deletions, completion | term-partitioned; a separate lexical fleet |

**G2 — embeddings (`36_G2`).**

| Id | Decision | Key reason | Rejected |
|---|---|---|---|
| D1 | Qwen3-Embedding-0.6B at the design point; Arctic-embed-l-v2.0 as registered challenger; a licence gate (permissive OSI) first; the bake-off decides | 4B is 6.8× FLOPs ≈ $5.8M/month of write GPU | 4B/8B; BGE-M3 (no MRL); nomic (512 tokens); jina (CC BY-NC); EmbeddingGemma (gated, unread); a commercial API (Q-30) |
| D2 | One `EmbeddingSpace` per release serves web docs, T0 passages, KE entities and queries; one query encode per execution | REQ-B4-05; comparable cross-tier scores | separate entity model; per-tier models |
| D3 | Document template `title ⏎ site/host ⏎ description ⏎ main_text`, head-truncated at 2,048 tokens (K1-tuned); no document instruction | the page as a whole; truncation only lowers cost | 32k context; LLM summaries |
| D4 | Passage vectors only in T0: ≤ 8 windows of 448 + 48 header tokens (mean ≈ 3), a separate pass, MaxP per `doc_key`; QC-12 uses doc vectors only | QC-03 lookups concentrate in the head | passages everywhere (+43 TB per replica); late chunking (unmeasured for single-token pooling); propositions |
| D5 | Ladder: fp16 truth on object storage (217 TB ≈ $4.6k/month); int8 rescoring (RAM T0, NVMe T1/T2); 1024-bit binary codes in RAM (k_dims = 1024 by default); float query × code, then int8 | a quantiser change becomes ≈ 29 CPU-h, not a 181k GPU-h re-embed | no fp16 truth; Exa-style 256 bits by default; fp16 in RAM |
| D6 | Per-dimension thresholds and int8 scale/zero fitted on ≈ 10⁶ stratified vectors (scalar fitting = tuning, Q-38 B15); no learned rotations at v0 | zero-centred bits | fixed thresholds; PCA/ITQ/OPQ (OQ-320) |
| D7 | One generic query instruction at v0; per-class instructions only for classes decided before encoding and gated; query cache keyed by `(qcfg_id, normalised text)`, region-bound, TTL ≤ 24 h | one encode within 10–15 ms | two encodes in lite/auto |
| D8 | Space identity is a full digest; every runtime needs an `EquivalenceCertificate` (p01 cosine ≥ 0.999, top-100 overlap ≥ 0.99, PROPOSED); the gateway refuses uncertified runtimes; publication checks `QueryEncoderConfig.space_id` against every vector view; weights mirrored by digest | padding/pooling drift is a silent garbage generator | name + version; weights digest only |
| D9 | `artifact_key = H(space_id, input_digest)`; a Simhash carry-forward writes a row with `carry_forward_of` and is compared against the *embedded* source; max carry age 90 days (PROPOSED) | INV-5 lineage; drift accumulates against a fixed reference | re-embed every refresh; silent reuse |
| D10 | Migrations: re-derive on CPU, or re-embed by dual-write + resumable backfill (≈ 1,080 GPUs for ≤ 7 days) + an atomic per-region switch across all tiers + ≥ 30-day rollback | availability; HD-9 (no adapters) | stop-the-world; tier-staged switch; query-side adapters |
| D11 | Bake-off and per-release gates in the deployed representation; ρ ≥ 0.97 on every gated slice; the cheapest candidate within tolerance wins | public suites are the wrong population | leaderboard choice; fp16-only slices |
| D12 | Vectors are content: suppression before top-k, purge every rung and the carry-forward graph; query vectors region-bound, never persisted under ZDR | Vec2Text | vectors as non-sensitive derived data |

**G3 — vector index (`37_G3`).**

| Id | Decision | Key reason | Rejected |
|---|---|---|---|
| D1 | IVF over RAM-resident 1024-bit codes with staged rescoring, in every tier | 136 B/vector budget; HNSW links +256 B/vector ≈ +27 TB per copy, ≈ +$0.76M/month | HNSW; DiskANN (builds take days, the T2 evolution candidate); SPANN-on-SSD now (≈ 39 GB/s vs ≈ 13 GB/s NVMe); flat scan |
| D2 | One codebook per (tier, space, generation): nlist 2¹⁸ (T0/T1), 2²⁰ (T2); list-major segments; 256-bit prefix block + 768-bit tail; u32 ordinals; a position map; non-residual codes; sign code default, with PQ-4bit-fs and RaBitQ as challengers | stage A scans 4× fewer bytes; re-clusters move entries without re-encoding | FAISS default (8 B ids); residual codes; codes by ordinal |
| D3 | CoarseProbe once per (execution, tier) at the broker; stage A → M_A = 2,000 → stage B → k′ (200 T0, 50 T1/T2) → stage C int8 → MaxP → deny → k_s = ⌈K/n + 4√(K/n)⌉; only stage-C scores leave the shard | INV-25; comparability; binomial capture > 0.9999 | per-shard probes; two stages; code scores to H3 |
| D4 | Document-partitioned and co-located with lexical and filter views; no cluster sharding | lexical already pays the fan-out | Exa's cluster sharding (hot topics, re-embeds become cross-shard moves) |
| D5 | Filtered ANN from an exact per-segment cardinality: m = 0 skip, m ≤ E_max = 2×10⁵ EXACT, else FILTERED-IVF with an ordinal-first scan and a budget B_f = 4×10⁶; `budget_exhausted` escalates (lite never, auto ≤ 2×10⁶, deep ≤ 10⁷); every candidate re-checked | no estimate errors below the router | post-filter; pre-filter always (≈ 0.5 s at s = 10⁻² on T2); filter-aware graphs; per-attribute indexes |
| D6 | Immutable deltas under the current codebook, deletion bitmaps, linear compaction at ≥ 15% dead or deltas ≥ 10% of base; carry-forward copies codes (superseded by `39_G5` D2, CF-175) | no moved-partition window; no graph surgery | full rebuilds; a mutable index; per-delta codebooks |
| D7 | Deterministic seeded k-means fitting as index construction; generations re-assigned in the background (≈ 8.4k vCPU-h ≈ $374 for everything); triggers p99/mean list > 4, self-recall drop > 0.02, a space or profile change; random centroids as the HD-9 fallback | — | a fixed codebook forever; SPFresh in-place splits |
| D8 | Three metrics (R_idx, R_full, ρ); three instruments (generator gate + nightly, ≤ 0.1% non-ZDR canary, strategy telemetry); floors R_idx@100 ≥ 0.95 T0/T1, ≥ 0.90 T2, filtered R_idx@10 ≥ 0.90 per bucket, zero violations | exact ground truth over 10¹¹ costs ≈ 1.2 GPU-h | per-release gates (1,440/day); relevance-only |
| D9 | Pure builds, integer associative scoring, `doc_key` ties, checksums; work bounded in units, never wall-clock | hedges, pins, regional rebuild audits | float kernels; time-bounded termination |
| D10 | Deny check before shard top-k with over-fetch δ ≥ max(5, 10% of k_s); bitmaps at build; targeted purge compaction; rollback carries current bitmaps | RM1 independent of compaction cadence | rely on rebuilds |
| D11 | Codes in RAM in every tier, int8 in RAM for T0 only; T2 lists move to NVMe (SPANN-style) when T2 code RAM > ~35% of index RAM cost or T2 R_idx fails at the bandwidth cap; DiskANN evaluated then | today 12.2 of 46.1 TB ≈ 26% | everything in RAM; T2 on NVMe now |

**G4 — filters and specialised indexes (`38_G4`).**

| Id | Decision | Key reason | Rejected |
|---|---|---|---|
| D1 | Segment ordinals in `rev_host ‖ 0x01 ‖ path ‖ 0x00 ‖ doc_key` order; hash-random shard placement unchanged | each domain entry becomes one or two ordinal intervals; ≤ 2,400 intervals fit in ≤ 19 KB | `doc_key` order (CF-171); host-affine sharding (breaks the k_s rule, hot shards); bisection |
| D2 | `HostCanonPolicy@v` shared by H1 and the build; defaults: bare host = host + `www.`; `*.d` = subdomains + apex; path = byte prefix; a probe settles it (OQ-334) | the same string means the same set | strict equality; registrable-domain matching |
| D3 | Forward columns, per-value bitmaps, a sparse count table over (language × public category × moderation × day), and dead-count tables | exact broad-conjunction counts in O(1) | columns only (6.4 GB per date count on T2); bitmaps only (15–30 ms ANDs); bit-sliced dates |
| D4 | `FilterOrdinalSet`: exact count with no domain filter, with Σ\|include\| ≤ S_scan = 10⁷, or with Σ\|exclude\| ≤ S_scan; a sound upper bound otherwise; materialise only when count ≤ E_cap | exact where cheap, bounded elsewhere | estimates only; exact by bitmap AND always |
| D5 | Inline 4-byte tags `{pub_day, lang_class, flags}` in vector list entries (424 GB per replica, ≈ $11.9k/month); ask G3 to move the deletion test after stage A | random tests on T2 cost 4.7–32 ms | random bitmap probes; per-value IVFs; zone maps only |
| D6 | Lexical composition: filter-led when m ≤ df_min, otherwise term-led block-max pruning with interval block skipping and residual checks before heap entry (G1 D10 refines the lead rule, CF-163) | WAND stays exact: only members enter the heap | post-filter; always filter-led |
| D7 | `FilterStatistics` per release and tier: exact top 10⁷ hosts + registrable-domain aggregates, a deterministic tail bound, the global count table; no sketch | statistics steer class, tier and deadline; never strategy | count-min (CF-173); all hosts in H1 |
| D8 | Per-segment filter cache keyed `(segment_id, deletion_bitmap_version, spec_digest)`; deny effects never cached | agents reuse allow-lists | no cache; result-cache only |
| D9 | Attribute semantics: unknown dates never match; `und`/`zxx` pass language; `moderation` excludes `unknown` safety; `userLocation` is never a filter; dedicated indexes declare capability fields and reject with a 400 before dispatch | INV-15, INV-20 | pass unknown safety; `userLocation` as a geo filter |
| D10 | KE attribute projection: equality bitmaps; three-valued range indexes over `[lo, hi]` + presence; unit and FX normaliser versions in the definition | yes / no / unknown, as Websets speaks | B/KD-trees; sorted pairs |
| D11 | KE geo: sorted level-30 cell ids, coverings of ≤ 8–16 cells + exact tests, Hilbert-range partitions balanced by point count | a city query touches 1–2 partitions | hash partitions; hexagons; R-trees |
| D12 | KE series: Δ-of-Δ/XOR chunks per delivery window, month/year roll-ups, period-sliced three-valued range indexes over the latest 24 periods | one watermark protocol | claims per point; an external TSDB |

**G5 — build, shard, tier, publish (`39_G5`).**

| Id | Decision | Key reason | Rejected |
|---|---|---|---|
| D1 | In-shard immutable segment sets (size-capped base + L0/L1/L2) plus versioned sparse overlays (deletions, doc→obs, scalars); the fresh lane is the newest L0s; no separate fresh fleet (settles DI-114) | per-document agreement stays shard-local | Galene/Earlybird-style fresh fleet; 1 s refresh; periodic rebuilds |
| D2 | One leased, fenced coordinator; stateless pure builders; re-insert iff a segment-resident view key changed; data releases auto-publish behind a manifest checker; structural releases carry K1 evidence | ≈ 6.8 TB/day of new segment bytes vs +10.1 TB/day | builders on replicas; re-insert every row version; one release class |
| D3 | Required views: lexical, filter and overlays everywhere; T0 vector required for updates up to 30 min, optional for inserts; optional in T1/T2 (closes OQ-070) | under a GPU backlog the head stays one version stale instead of vanishing | optional everywhere; required everywhere |
| D4 | 2¹⁶ hash buckets per tier, weighted rendezvous placement, exhaustive within a tier; no topical shards | RAM-bound fleet; recall-hungry classes | modulo; range; selective search |
| D5 | Tier-level selection, flat fan-out (≈ 47 RPCs), a tier-routing summary with a T2-only presence filter for lite | lite has 12 ms of slack | always all tiers; sequential only; broker tree |
| D6 | Read-only replica groups per failure domain; staged activation with self-test; a serving directory with an in-sync set and `R_bind` (h_min = 2); lagging after 3Δ | no straggler hostage | per-replica newest; two-phase activation |
| D7 | Hot window of 15 releases via shared segments + overlays (≈ 20 MB per shard); 7-day pins via a pin pool over the segment store (≈ $4–6k/month per region) | answers OQ-066's cost part, RK-039, RK-043 | per-release copies; pins hot; rebuild per pin |
| D8 | Cross-region: replicate content-addressed segments; region-independent manifests; compaction outputs staged in every region before reference; rebuild-from-rows as audit and fallback (Q-38 C2; CF-176) | identical bytes for hedges and pins; no EU builder | ship rows + rebuild (B2 D8); local compaction (bandwidth variant); region-parameterised manifests |
| D9 | Levels L0 (Δ) → L1 (10 min) → L2 (1 h) → tiered base; caps 5% of shard RAM and 2²⁸ ordinals; dead fraction ≥ 15% or delta ≥ 10%; ≤ 2 large merges per node, transient ≤ 10% of node RAM; delete catch-up before reference (closes OQ-333) | bounded transient and transfer | monolithic base (7.2 TB T2 rewrite); pure levelled |
| D10 | One global `CollectionStats` generation per day as a manifest component, with a golden-set rank-correlation check; df = 1 for unseen terms; early rotation on a surge | comparability and pin reproducibility | local stats; per-release stats |
| D11 | Structural changes by shadow build + staging: in place if changed views ≤ ~15% of node RAM, otherwise a temporary replica group; rollback is a forward whole-release, or component-level only when dual-maintained | — | always in place; always blue/green; two lineages |
| D12 | Storage temperatures (hot serving index, warm content and segment stores, cold history); removal masked at build, enforced at read, purged via targeted compaction plus purge substitutes for retained segments | RM2 within 7-day pins | purge live only; delete retained segments |

### 4.3 The patterns the five notes converged on

1. **Store the definition-independent truth and derive cheaply.**
   - Postings store tf′ and a norm byte, and bounds are Pareto pairs, so a stats rotation or (k1, b) tuning rebuilds nothing (`35_G1` D4; INV-151).
   - fp16 vectors are stored, so a quantiser or width change is a CPU re-derivation (`36_G2` D5).
   - Codes are non-residual, so a re-cluster moves entries without re-encoding (`37_G3` D2).
   - The analysed `lexical` column is stored, so builders never re-tokenise (`35_G1` D8).
2. **One ordinal space per segment, shared by every view, in URL sort-key order.**
   - Filter, deletion, doc→obs, lexical and vector views agree per document without translation (`37_G3` §3; `38_G4` D1).
   - Domain filters become ordinal intervals (`38_G4` §7.1).
   - Postings compress well on URL order (`35_G1` F3, F9; `38_G4` F4).
   - The order itself is contested (§9.3 X-1).
3. **Exact or declared, never silently approximate.**
   - Lexical top-k is rank-safe (INV-150), and the cost cap is the only declared exception.
   - Dense filtering never violates (INV-156), and `budget_exhausted` is declared.
   - Filter counts are exact or a sound upper bound (INV-158).
   - Phrase matches in T1/T2 carry `phrase_verified = false` (`35_G1` D11).
   - A stats-lookup outage skips the lexical generator loudly (`35_G1` D9).
   - Every exception is coverage or a notice (INV-8).
4. **Determinism as a hedging and reproducibility precondition.**
   - Integer, associative scoring with `doc_key` ties applies in lexical (`35_G1` D3, D5) and dense (`37_G3` D9; INV-157), filter evaluation is a pure function (INV-159), and builds are pure functions (`39_G5` D2).
   - Shard work is bounded in work units, never wall-clock time. Lateness is H2's business (`35_G1` §6.3 rule 7; `37_G3` D9).
5. **Ineligible documents never set a threshold.**
   - In lexical: overlay → residual → deny → heap (`35_G1` D5).
   - In the filter-aware heap: `38_G4` §7.5.
   - In dense: deny before top-k_s with back-fill (`37_G3` D10).
   - Removal dominates every rung (INV-4).
6. **Gates compare against the indexed reference, not the previous observation.**
   - The lexical gate compares with the indexed version (`35_G1` D8).
   - The embedding gate compares with the embedded source (`36_G2` D9).
   - So drift cannot accumulate across many small steps, and both record `CARRIED` / `carry_forward_of` lineage, which needs the INV-11 refinement (CF-165).
7. **Residence changes latency, never recall.**
   - T2 postings on NVMe are exact like T0's (`35_G1` §6.4).
   - T1/T2 int8 lives on NVMe (`36_G2` D5), the T2 lists' future move to NVMe changes depth and latency only (`37_G3` D11), and placement and hints never drop a required tier (`39_G5` §6.4).
   - `13_B2` D4's sentence is proposed for numbering with INV-150.
8. **Immutable artifacts, one manifest, forward-only publication.**
   - Segments are content-addressed and never mutated after activation (`39_G5` D1; REQ-G3-13).
   - Every definition (`analyzer_id`, `space_id`, `codebook_id`, `index_profile_id`, `sort_key_policy_version`, `stats_gen`, `HostCanonPolicy@v`) is named in the manifest and checked at publication (DI-413, DI-422, DI-429, DI-437).
   - Structural changes are new segments, never in-place edits (`35_G1` §3; `38_G4` D1; `39_G5` D11).
9. **Make the hot-loop test sequential or cache-resident.** This is the G4 thesis, and G1 and G3 apply it too:
   - page summaries in RAM and inline short lists (`35_G1` D6);
   - the prefix block (`37_G3` §6.2);
   - inline tags and interval arrays (`38_G4` D5).

### 4.4 System-shape consistency check (Q-21)

| HLD v1 element (`Y2` §4.1–§4.2) | Stream G realisation | Consistent? |
|---|---|---|
| Web-index build & publication [D3 G1–G5]: one manifest every Δ ≈ 60 s over every tier, view, component; per-document agreement; `ke_cut`; fenced forward-only registry | `39_G5` D1, D2, D6; CT-066 refined; INV-161…164 | yes |
| Web-index serving: value tiers T0·T1·T2, mutually exclusive (HD-12); lexical · vector · filter views; view (d) components; entity pages | `39_G5` D4, D5, REQ-G5-06 (tier exclusivity checker); `35_G1` D13; `37_G3` D4; `38_G4` D9, CT-324 | yes |
| Shared model-serving plane (owner E3 per Q-38 C5): write pool for doc embedding, read pool for query encode | `36_G2` CT-307 (encode profile), CT-308 (certificates at E3 admission), D10 (write-pool priority) | yes |
| Content store (warm) and crawl history (cold) | `39_G5` §5 temperature table | yes |
| KE query engine: entity vectors, FTS, time-series, geo | `36_G2` D2 (shared space); `35_G1` DI-417 (analyser for alias FTS); `38_G4` D10–D12 (projections F5 serves) | yes; CF-096 and CF-112 open with F5 |
| Control: release registry (G5), model registry (CT-016) | `39_G5` D2; `36_G2` D8 (weights mirrored by digest) | yes |
| **Additions not drawn in HLD v1** | a term-sharded **stats lookup** service per region (CT-304, `35_G1` D9); a **segment store** per region (`39_G5` D8, D12); a **serving directory** per region (CT-327); a **pin pool** (CT-331); a T2-only **presence filter** on the router tier (CT-330) | additions inside existing boxes; to be drawn in HLD v2 (§9.3 X-12) |
| HLD v1 §6.2 "Regions: ship rows, rebuild segments in-region (D8; but see §9.3 R2)" | `39_G5` D8 ships segments (CF-176) | superseded by the G1-authorised decision (Q-38 C2); HLD v2 updates the row (§9.3 X-8) |

No stack is added or removed, and no connection changes direction. Stream G stays inside the HLD v1 frame.

### 4.5 First-principles internals (Q-5) and where Exa's mechanism was declined

| Concern | Ours | Exa's disclosed mechanism | Why it differs |
|---|---|---|---|
| Posting layout | document-ordered 128-blocks, Pareto bounds | tf-grouped whole lists, varint (2025) | `advance`, filter-led evaluation, NVMe paging (`35_G1` F1, D1) |
| Candidate selection | block-max MaxScore, rank-safe | rare-term-first + WAND-inspired pruning | equivalent only with valid bounds; then it is MaxScore (`35_G1` D5) |
| Code width | 1024 bits by default, 256-bit stage-A prefix | 256-bit binary from a 4096-d trained MRL model (2024) | HD-9: our model was not trained for truncation (`36_G2` D5) |
| Embedding models | off-the-shelf Qwen3-0.6B / Arctic | in-house trained 2.0/3.0 and code models | HD-9 (`36_G2` D1) |
| Vector sharding | by document, co-located | "shard … by cluster" suggested | lexical pays the fan-out; hot topics; re-embed moves (`37_G3` D4) |
| Filtered ANN | exact count → EXACT or FILTERED-IVF with tags | pre-select matching docs always | O(s·n) at broad selectivity; default language filter (`37_G3` D5; `38_G4` §0) |
| Regional transport | segment replication | UNKNOWN ("real-time" EU replica) | identical bytes (`39_G5` D8) |

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`)

| CT | Provisional | Contract | Producer → consumers | Note |
|---|---|---|---|---|
| CT-297 | CT-G1-01 | `AnalyzerDefinition` | G1 → E2, H1/H2, F5, K1 | `35_G1` §2 |
| CT-298 | CT-G1-02 | `lexical` derived column | E2 (G1 definition) → G5 builders, gate, K1 | " |
| CT-299 | CT-G1-03 | `LexicalView` segment + readiness | G5 build (G1 format) → replicas, P3/P4, E5 | " |
| CT-300 | CT-G1-04 | `LexicalQuery` (inside CT-222) | H2 → shards | " |
| CT-301 | CT-G1-05 | `LexicalCandidates` | shard → H2/H3 (CT-227) | " |
| CT-302 | CT-G1-06 | `ScoreOrdinals` (C1 completion) | shard → H3 D3 | " |
| CT-303 | CT-G1-07 | `LexicalGate` | G1 → E2, G5, K2 | " |
| CT-304 | CT-G1-08 | `TermStatsLookup` | stats service → H1/H2 | " |
| CT-305 | CT-G2-01 | `EmbeddingSpace` | G2 / model registry → G3, G5, H1, H3, F5, K1, E3, E5 | `36_G2` §2 |
| CT-306 | CT-G2-02 | `DocEmbedding` / `PassageEmbedding` | data platform → G3, F5, K1, E5 | " |
| CT-307 | CT-G2-03 | encode profile on CT-016 | E3 → write pool, H1/H3, C6 | " |
| CT-308 | CT-G2-04 | `EquivalenceCertificate` | K1 → E3 admission, G5 publication check | " |
| CT-309 | CT-G2-05 | `QueryEncoderConfig` | G2 → G5 manifest, H1, H3 | " |
| CT-310 | CT-G3-01 | `Codebook` | G3 build → G5, shard runtime, H2, K1 | `37_G3` §2 |
| CT-311 | CT-G3-02 | `VectorSegment` + readiness | G5 build (G3 format) → replicas, P3/P4, E5, K1 | " |
| CT-312 | CT-G3-03 | `DenseSearch` shard RPC | shard → H2/H3 | " (refined by `38_G4`: the filter handle is a `FilterSpec` digest; `filtered_cardinality` carries `count.kind`) |
| CT-313 | CT-G3-04 | `CoarseProbe` | G3 → H2 DAG | " |
| CT-314 | CT-G3-05 | `AnnRecallReport` | K1 → G5 gate, K2 | " |
| CT-315 | CT-G3-06 | `GetVector(doc_key)` | owning shard → H1/H3 (QC-12) | " |
| CT-316 | CT-G4-01 | `FilterSpec` | H1/H2 → all generators, H5, H2 cache, K1 | `38_G4` §3 |
| CT-317 | CT-G4-02 | `FilterOrdinalSet` | shard compiler → G3, G1, dedicated indexes | " |
| CT-318 | CT-G4-03 | `FilterView` + readiness + `DeadCounts` | G5 build (G4 format) → replicas, P3/P4, K1, E5 | " |
| CT-319 | CT-G4-04 | `FilterStatistics` | G5 publisher → H1, K1, K2 | " (realises CT-220) |
| CT-320 | CT-G4-05 | `HostCanonPolicy` | G4 → H1, G5, C1 | " |
| CT-321…323 | CT-G4-06…08 | `AttributeIndex`, `GeoIndex`, `SeriesStore` | F5 build (G4 format) → F5 | " (implement CT-172) |
| CT-324 | CT-G4-09 | dedicated-index capability fields | vertical producers → router | " (refines CT-040) |
| CT-325 | CT-G5-01 | `SegmentRef` | G5 builders → segment store, replicas, E5, K1 | `39_G5` §2 (generalises CT-311) |
| CT-326 | CT-G5-02 | `ShardMap@gen` | G5 → builders, replicas, H2, D3 | " |
| CT-327 | CT-G5-03 | serving directory | G5 → H2, K2 | " |
| CT-328 | CT-G5-04 | compaction plan | G5 → builders, replicas, K2 | " |
| CT-329 | CT-G5-05 | `CollectionStats@gen` | G5 (+ G1) → stats service, H1, H2, K1 | " (consumers changed by `35_G1` D9: CF-160) |
| CT-330 | CT-G5-06 | tier-routing summary | G5 → H1, H2 | " (sourced from CT-304) |
| CT-331 | CT-G5-07 | pin replay service | G5 → H2 | " |

### 5.2 Contracts refined or consumed

- **CT-066 (web release manifest)** is refined by four notes:
  - `analyzer_id`, `scoring_version`, layout version and `stats_gen` (`35_G1`; DI-413);
  - `QueryEncoderConfig` paired per vector view (`36_G2` D8);
  - `codebook_id` + `index_profile_id` per vector view (`37_G3` REQ-G3-02);
  - `sort_key_policy_version`, `DeadCounts` per deletion-bitmap version, `HostCanonPolicy@v` and `FilterStatistics` (`38_G4` §3);
  - `kind: data | structural`, gate evidence, `shard_map@gen`, `selection{…}`, required views, overlays, parent + diff encoding (`39_G5` §2).
- **CT-075 (activation report):** adds staged segments, the self-test and the resident window (`39_G5`).
- **CT-222 (shard query RPC, `41_H2` CT-H2-2):** implemented by G5 (statuses, coverage). Its query representation now contains CT-300 (`35_G1` D9).
- **CT-016 (model gateway):** "a model version is part of artifact identity" becomes "a space digest is part of the artifact key, and a runtime certificate gates encoding" (`36_G2` register deltas).
- **CT-220 (H1's assumed filter statistics):** realised by CT-319 (OQ-235 resolved). **CT-040 / CT-172:** refined or implemented by CT-324 and CT-321…323.
- **Consumed:**
  - CT-065 read-set token (validated per shard call);
  - CT-071 deny set and epoch (frozen at G1, Q-38 C6);
  - CT-061 / CT-062 classification and routing policy;
  - CT-064 worksheet;
  - CT-018 demand aggregates (eval query sets);
  - CT-227 `CandidateList` (H3);
  - CT-030 Find Similar;
  - CT-067 KE watermarks;
  - E2's bindings and completion ranges, D3's verdicts and TierPlan, E1's cut record, retention roots and purge execution (`39_G5` §2).

### 5.3 Invariants

**New (candidates; X2 ratifies):**

| INV | Provisional | Statement (short) | Mechanism |
|---|---|---|---|
| INV-150 | INV-G1-a | **Rank safety:** lexical top-k_s per shard = exhaustive over eligible docs of R, unless coverage says `exact = false` | Pareto bounds, eligible-only θ, strict skip, `doc_key` ties (`35_G1` §6.3) |
| INV-151 | INV-G1-b | **Stats-independent bytes:** no lexical byte depends on `stats_gen` or (k1, b) | `35_G1` D4 |
| INV-152 | INV-G1-c | **One analyser** for documents and queries, named by R; a mismatch is refused | CT-297; `BAD_QUERY` |
| INV-153 | INV-G1-d | **No hidden new rare term:** df ≤ D_rare additions are indexed in the next release carrying the version | the lexical gate CT-303 |
| INV-154 | INV-G2-a | **Space closure:** every dense score pairs a query vector and codes of one `EmbeddingSpace` and `QuantizerProfile` from certified runtimes | CT-305, CT-308 |
| INV-155 | INV-G3-a | **Codebook closure:** every segment of a tier's vector view and the CoarseProbe share one `codebook_id` | manifest checker; `CODEBOOK_MISMATCH` |
| INV-156 | INV-G3-b | **Filter exactness:** no candidate outside the filter set, under any strategy or budget (extended to every generator by `38_G4`) | shard re-check |
| INV-157 | INV-G3-c | **Deterministic shard response** across replicas, threads and ISAs | integer kernels; `doc_key` ties |
| INV-158 | INV-G4-a | **Count soundness:** `exact` counts are exact; `upper_bound` is never below | CT-317 |
| INV-159 | INV-G4-b | **Filter determinism:** a pure function of (segment, bitmap version, canonical spec, policy versions) | CT-316, CT-320 |
| INV-160 | INV-G4-c | **Three-valued exactness in the KE:** an exact KE filter never returns unknown or straddling values as matches | CT-321 |
| INV-161 | INV-G5-a | **Residency precedes activation** | self-test; CT-075 |
| INV-162 | INV-G5-b | **Logical release, physical materialisation:** any checksum-matching copy is valid; a release id never means different content per region | `39_G5` D8 |
| INV-163 | INV-G5-c | **Overlay closure** | `VersionedOverlay` checker |
| INV-164 | INV-G5-d | **Bounded residency window:** every release newer than (newest − 15 min) servable on every in-sync replica | `39_G5` D7 |

**Existing invariants confirmed, refined or mechanised:**
- **INV-2:** keyed by definition + inputs throughout. This covers the `lexical` column and gate, `artifact_key = H(space_id, input_digest)`, codebooks, segments and readiness (`35_G1` §11; `36_G2` §11; `37_G3` §11; `39_G5` §11).
- **INV-3:** readable only through the manifest. Cold starts serve verified segments only.
- **INV-4:** removal dominates. Its reach now names:
  - every vector rung and the carry-forward graph (`36_G2` D12);
  - segment artifacts retained for pins and rollback, with rollbacks carrying current bitmaps (`37_G3` D10);
  - filter caches, which never cache deny effects (`38_G4` D8);
  - purge substitutes (`39_G5` D12).
- **INV-8:** declared exceptions: `exact`, `early_terminated`, `phrase_verified`, `generator_skipped:lexical_stats`, `query_terms_truncated`, `budget_exhausted`, `CODEBOOK_MISMATCH`, normalisation warnings, `moderation` unknown counts, `409 RELEASE_NOT_RETAINED`.
- **INV-11:** one release, one stats generation, one space, profile and codebook per view, one ordinal space per segment, and per-document agreement by artifact equality plus the re-insert rule (`39_G5` §11). A **refinement is proposed** for carry-forward (CF-165): per-result agreement admits "a recorded carry-forward whose source observation passed the change gate" (`36_G2` D9). The lexical gate's `CARRIED` entries rely on the same refinement (`35_G1` §6.6).
- **INV-12 / INV-13:** forward-only generations and late segments inactive (`37_G3` §6.4); versions applied in generation order per `doc_key` (`39_G5` §6.1).
- **INV-15:** three-valued KE ranges (`38_G4` D10).
- **INV-17:** the manifest checker, with tier moves as add + delete in one manifest (`39_G5` D4).
- **INV-20 / INV-21:** filters exact and never inferred; statistics never choose strategies; hints never remove a tier (`38_G4` D7; `39_G5` D5).
- **INV-24 / INV-46:** the lexical gate triggers no model work, and codes are copied on re-insert (`35_G1` §11).
- **INV-25:** only stage-C scores leave a shard (`37_G3` D3).
- **INV-44:** metadata agreement extended to served URLs and Snapshot (`38_G4` §12).
- **INV-108** (H1 encoder/view agreement) is the serving-side twin of INV-154.

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations and topology

| Quantity | T0 | T1 | T2 | Unit · population | Source |
|---|---|---|---|---|---|
| Served docs | 2×10⁹ | 8×10⁹ | 9×10¹⁰ | docs (served, not tracked) | `` `served_t0…t2` `` |
| Shards (= nodes) per replica | 14 | 13 | 28 | shards | `` `nodes_t0…t2` `` |
| Docs per shard | 1.43×10⁸ | 6.15×10⁸ | 3.21×10⁹ | docs | `39_G5` §1.1 |
| Vectors per doc · per shard | 4 · 5.71×10⁸ | 1 · 6.15×10⁸ | 1 · 3.21×10⁹ | vectors | `37_G3` §1.1 |
| Postings per shard (450/doc) | 6.4×10¹⁰ | 2.8×10¹¹ | 1.45×10¹² | postings | `35_G1` §1.1 |
| RAM per doc (all views) | 7,726 B | 1,222 B | 232 B | bytes/doc | `` `ram_per_doc_tN` `` |
| RAM / NVMe per shard | 1.10 TB / 0 | 0.75 / 0.63 TB | 0.75 / 6.5 TB | bytes (index structures) | `39_G5` §1.1 |
| Peak shard-queries/s per node | 2,958 | 2,958 | 2,070 (≈ 2,080 in `35_G1`) | shard-queries/s | `37_G3` §1.1; `35_G1` §1.3 |
| Replicas | 3 primary + 2 EU per tier → 275 nodes | | | replicas | `39_G5` §1.1 |
| One index image | 46.1 TB RAM + 189.5 TB NVMe = 235.6 TB | | | bytes per replica | `` `index_ram_per_replica` ``, `` `index_ssd_per_replica` `` |
| Fan-out | ≈ 46.6 shard RPCs per execution (14 + 13 + 0.7 × 28) | | | RPCs | `` `fanout_per_exec` ``; `` `tier_touch_t2` `` |

**Units:** vectors ≠ documents (T0 has 4 per doc); postings ≠ documents ≠ terms (4.5×10¹³ postings over 10¹¹ docs with 4×10⁹–3×10¹⁰ distinct terms); shard-queries ≠ requests ≠ executions (`35_G1`; `37_G3`).

### 6.2 Bytes: what fills the index (per replica unless stated)

| Item | Value | Kind | Source |
|---|---|---|---|
| All postings, one copy | 103.0 TB (T0 6.0, T1 7.9, T2 89.1) at 2.0 B/posting × 1.1 | E5 | `` `lexical_bytes_all_docs` ``; `35_G1` §1.1 |
| RAM-resident lexical | 13.9 TB of 46.1 TB (30%) | E5 | `35_G1` §1.1 |
| T0 positions | 4.0 TB per replica; ≈ 1.9% of list cost | E5 | `` `positions_t0` ``; `35_G1` §1.1 |
| Bytes per posting | 2.0 sized; 1.45–1.72 measured on web; 1.2–1.5 expected (would return 2.5–3.5 TB RAM per replica) | E4 / E5 | `35_G1` F3, §1.2 |
| T2 lexical metadata RAM | ≈ 2.6 B/doc (+ optional 2.3 term filters) of 7.4 B/doc slack | E5 | `35_G1` §1.5 (CF-164) |
| fp16 truth | 217 TB on object storage ≈ $4.6k/month | E5 | `36_G2` §1 |
| int8 rescoring | 108.5 TB (T0 RAM 8.2 TB; T1/T2 NVMe) | E5 | `36_G2` §1 |
| Binary codes 1024 + 8 B | 14.4 TB (all tiers, RAM); T2 code RAM 12.2 TB ≈ 26% of index RAM | E5 | `36_G2` §1; `37_G3` D11 |
| Per-vector RAM | 128 B code + 4 B ordinal + 4 B pos = 136 (T1/T2), 137 (T0; +4 B/doc, 8 GB per replica) | E5 | `37_G3` §1.2 |
| Codebook per node | T0/T1 0.54 GB + 67 MB; T2 2.15 GB + 268 MB (≤ 0.33% of node RAM) | E5 | `37_G3` §1.2 |
| G4 filter structures | ≈ 50.3 B/doc (T1/T2), 62.3 (T0) of the 96 B `` `metadata_ram_bytes` `` line; 5.05 TB per replica | E5 | `38_G4` §2.2; CL-680 |
| Inline tags | 1.06×10¹¹ × 4 B = 424 GB per replica; 2.12 TB over 5 ≈ $11.9k/month | E5 | `38_G4` §2.3 |
| NVMe URL sort keys | ≈ 25 B/doc for T1/T2 (≈ 2.5 TB per replica, +1.3% NVMe); T0 in RAM ≈ 50 GB | E5 | `38_G4` §2.2 |
| T2 node RAM | 695 of 717 GiB usable already allocated | E5 | `38_G4` §2.3; RK-209 |
| Stored `lexical` column | ≈ 2 KB/doc → ≈ 200 TB per 10¹¹ rows ≈ $4.6k/month | E5 | `35_G1` §1.6 |
| Global stats generation | 50–360 GB (df ≥ 2 only) | E5 | `35_G1` §1.6 |
| Rejected alternatives | HNSW links +27.1 TB per copy (+$0.76M/month over 5); fp32 434 TB; late interaction 2.7–4.8 PB; positions in all tiers ≈ 196 TB; passages in all tiers +43 TB | E5 | `37_G3` §1.4; `36_G2` §1; `35_G1` D11 |

### 6.3 Query-side work per shard-query

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Per-shard CPU allocation (shared lexical + dense + filters) | 20 / 10 / 15 ms (T0/T1/T2) | E5 | `` `cpu_ms_shard_t0/t1/t2` `` |
| PROPOSED lexical share | 8 / 5 / 6 ms | E5 | `35_G1` NFR-1 |
| Lexical items per shard | 12–43 | E5 | `42_H3` §1 via `35_G1` §1.3 |
| T2 lexical NVMe reads | ≈ 250 (100–600) per shard-query; rare literal 20–80; common-only 100–600 with prefixes, 3,000–30,000 without; IOPS ≈ 19% (≤ 42%), vs B2's 64 reads / 7.4% | E5 | `35_G1` §1.4; CL-651; CF-162 |
| T2 lexical I/O wait | 3–6 dependent rounds ≈ 0.3–1.2 ms | E5 | `35_G1` §1.4 |
| Dense scan parameters | nlist 2¹⁸ / 2¹⁸ / 2²⁰; nprobe 128 / 128 / 192; entries 2.79×10⁵ / 3.01×10⁵ / 5.89×10⁵; prefix bytes 8.9 / 9.6 / 18.8 MB | E5 PROPOSED | `37_G3` §1.3 |
| Dense scan bandwidth at peak | 26.4 / 28.4 / 39.0 GB/s per node, against an **assumed** 75 GB/s budget (ceiling 1.13×10⁶ entries = 0.035% of a T2 shard) | E5 (unmeasured) | `37_G3` §1.3, F11; CL-670 |
| Dense survivors and returns | M_A 2,000; k′ 200 / 50 / 50 (≤ 50 NVMe reads for T1/T2); k_s for K = 300: 40 / 43 / 24 | E5 | `37_G3` §1.3 |
| Filtered paths | EXACT up to E_max = 2×10⁵ (≈ 3–5 ms); FILTERED-IVF budget B_f = 4×10⁶ entries (lite 10⁶) | E5 | `37_G3` §1.3 |
| Filter tests if random | 4.7–32 ms per filtered T2 shard-query (10 misses in flight; 80 ns assumed) | E5 (unmeasured) | `38_G4` §2.3; CL-679 |
| Exact count by scan | S_scan = 10⁷ ordinals → 50 MB → ≈ 2.5 ms | E5 | `38_G4` §2.3 |
| Exact bitmap AND on a T2 shard | ≈ 15 ms (49,046 chunk pairs) | E5 | `38_G4` §2.3 |
| Domain compile | ≈ 3.2 ms per shard-query for 1,200 entries over 10 segments (cached per segment) | E5 | `38_G4` §2.3 |
| Query encode | 4,176 exec/s × ≈ 52 tokens ≈ 0.77 GPU busy (MFU 0.25); budgets 15 ms auto, 10 ms lite | E5 | `36_G2` §1 |

### 6.4 Write path, build and publication

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Index upserts | 1.24×10⁶ per release (20,668/s); per shard T0 25.3k (101k vectors), T1 17.4k, T2 23.6k | E5 | `` `stage_index_upserts_per_s` ``; `39_G5` §1.2 |
| Overlay-only traffic | cosmetic ≤ 1.61×10⁶ per release (26,771/s); metadata touches 2.68×10⁶ (44,643/s) | E5 | `39_G5` §1.2 |
| Lexical gate pass on cosmetic refreshes | 30–60% → +8,000–16,100 re-inserts/s; +3.0–6.1 TB/day | E5 (unmeasured) | `35_G1` §1.6; CL-652; CF-159 |
| New segment bytes | ≈ 6.8 TB/day under the re-insert rule; +10.1 TB/day (≈ 16.9 total) if every cosmetic refresh re-inserted; ≈ 10–13 TB/day central with G1's gate | E5 | `39_G5` §1.2; CL-686; `35_G1` Verdict 8 |
| Bytes per upsert (T0-weighted) | 3.8 KB vs B2's 2,356 B average | E5 | `39_G5` §1.2; CF-177 |
| Publish p50 critical path | ≈ 57 s of `` `bud_l1_publish` `` = 60 s (cut wait 30, cut ≤ 3, build ≤ 12, manifest + CAS ≤ 2, activation ≤ 10) | E5 | `39_G5` §1.3 |
| Lexical L0 per shard per release | T0 ≈ 76 MB, T1 ≈ 17 MB, T2 ≈ 23 MB; inversion ≈ 1 µs/posting (≤ 1 s on 16 vCPU) | E5 | `35_G1` §1.6 |
| Embedding write load | 1.79×10⁹ docs/day; 3.06×10¹² tokens/day; 4,081 GPU-h/day ≈ 170 H100 ≈ $854k/month (MFU 0.25); ≈ 156 docs/s/GPU | E5 | `36_G2` §1 |
| Changed vectors | ≈ 3.3×10⁹/day; per shard per minute 101,190 / 17,361 / 23,562; T0 changes 25.5% of its vectors per day | E5 | `37_G3` §1.1, §1.4 |
| T0 delta RAM per day | ≈ 169 GB per shard ≈ 15% of shard RAM → T0 compaction ≈ every 12 h | E5 | `37_G3` §1.4 |
| Write amplification | W = 4–6 (assumed) → 27–41 TB/day written per copy | E5 | `39_G5` §1.4 |
| Builder fleet | ≈ 880 vCPU (55 × 16), ≈ 15% utilised, ≈ $29k/month | E5 | `39_G5` §1.4 |
| Manifests | ≈ 42 KB diff per release; ≈ 90 MB/day/region | E5 | `39_G5` §1.4 |

### 6.5 Migrations, structural changes, regions, retention

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Full re-embed | 1.36×10¹⁴ tokens; 181,309 GPU-h; 45 h on 4,000 GPUs; ≈ 1,080 GPUs for ≤ 7 days; $1.25M; plus 4,081 GPU-h/day dual-write | E5 | `36_G2` §1, §6.8 |
| Quantiser re-derivation | ≈ 29 CPU-h + a G3 rebuild | E5 | `36_G2` §6.3 |
| Codebook re-assignment, whole index | ≈ 8.4k vCPU-h ≈ $374; k-means fit ≈ 0.5 GPU-h (T2) | E5 | `37_G3` §1.4; CL-671 |
| Full lexical rebuild | 4.5×10¹³ postings ≈ 1.25×10⁴ vCPU-h ≈ $560 | E5 | `35_G1` §1.6; `39_G5` §1.4 |
| Exact ANN ground truth | 10⁴ queries × 1.06×10¹¹ vectors ≈ 2.2×10¹⁸ FLOPs ≈ 1.2 GPU-h + one stream of 217 TB | E5 | `37_G3` §1.4 |
| Cross-region segment transfer | 27–41 TB/day per secondary ≈ 2.5–3.8 Gbit/s ≈ $16–25k/month; +$12–21k/month (≈ 0.15–0.25%) over B2's row transport (11.5 TB/day ≈ $7.0k/month) | E5 | `39_G5` §1.4, D8; CL-687 |
| Segment store per region | live 235.6 TB + 190–290 TB superseded (7 days) ≈ $9–11k/month; pins alone ≈ $4–6k/month | E5 | `39_G5` §1.4; CL-688 |
| Blue/green replica group | 55 nodes ≈ $15–20k per day of overlap | E5 | `39_G5` §6.6 |
| Seeding a read region | 598.7 TB ≈ 13.3 h at 100 Gbit/s | E5 | `` `region_seed_bytes` `` |
| Cold start | T0 shard ≈ 2 min from NVMe, ≈ 6 min from object storage; T2 6.5 TB ≈ 36 min from object storage; T2 dense RAM (746 GB) ≈ 75 s from NVMe | E5 | `39_G5` §1.4; `37_G3` D11 |
| G5 total added infrastructure | ≈ $65–80k/month ≈ 0.8–1% of the $8.25M list cost | E5 | `39_G5` §1.4 |

### 6.6 Worksheet and interface deltas the stream proposes

- **Lexical (G1):**
  - `lex_ssd_reads_per_shard_query` 64 → 250 (DI-407; CF-162);
  - new `lex_ram_meta_t2` ≈ 2.6 B/doc, so `ram_per_doc_t2` 232 → ≈ 235 (DI-408);
  - `unique_terms_per_doc` 450 → 475 (T0) / 460 (T1/T2) (DI-409);
  - codec rows (DI-410);
  - `lexical_col_bytes`, `lex_analyze_us` (DI-411);
  - `lex_gate_pass_cosmetic` (DI-412).
- **Embeddings (G2):** the fp16 truth column, T0 passage headers (+2.4% embedding tokens), query tokens 32 → ≈ 52, and a dual-write GPU line (DI-420).
- **Vectors (G3, DI-427):**
  - a measured memory-bandwidth budget;
  - `cpu_ms_shard_tN` split into lexical and vector lines;
  - T0 +4 B/doc;
  - codebook bytes per node;
  - compaction headroom;
  - nlist, nprobe, p_bits, M_A and k′ per tier;
  - re-cluster and ground-truth batch lines.
- **Filters (G4, DI-436):** the 96 B allocation, tag bytes, NVMe URL keys, count-table bounds, the filter cache (1 GB per shard), S_scan and E_cap.
- **Publication (G5, DI-446…448):**
  - new rows: `release_delta_s` = 60, `hot_window_s` = 900, `pin_retention_days` = 7, `seg_write_amp` = 5, `inversion_us_per_posting` = 1, `objstore_node_gbps`, `local_nvme_gbps`, `seg_max_frac_shard_ram` = 0.05, `seg_max_ordinals` = 2²⁸, `merge_ram_frac` = 0.10, `t_lag_releases` = 3, `h_min` = 2, `builder_vcpu` = 880, `t0_update_vector_cap_s` = 1,800;
  - derived segment-transport and store rows;
  - `repl_amplification` replaced (CF-176, CF-177).

---

## 7. Failure modes & drills

| # | Inject | Wrong outcome if unguarded | Detect | Recover | Invariant | Note |
|---|---|---|---|---|---|---|
| 1 | A builder writes a too-low block bound | silent recall loss | nightly exhaustive-vs-pruned audit per tier (identical top-k); P3 recompute of sampled Pareto sets | refuse the segment; rebuild from the stored column | INV-150 | `35_G1` §9 #1, D4 |
| 2 | Broker and shard disagree on `stats_gen` or `analyzer_id` | incomparable scores; silent zero recall | shard validation, `BAD_QUERY` counter | H2 re-resolves from R; changes are manifest components | INV-11, INV-152 | `35_G1` §9 #2, #3 |
| 3 | The stats lookup is down | guessed IDF | miss with the service down | skip the lexical generator loudly; dense + notice | INV-8 | `35_G1` D9 |
| 4 | A T2 NVMe device slows 5×, or a viral common-only query hits T2 | auto p99 rises; IOPS saturate | `pages_read`, device queue time, IOPS > 50%, prefix-certification failure rate | hedge at p95; lite skips T2; promote prefixes to RAM; cache | INV-150 (latency only) | `35_G1` §9 #4, #5 |
| 5 | The lexical gate is too lax: a new identifier is carried | identifier unsearchable up to the carry maximum | new-literal probe slice (≥ 99.9%) | lower D_rare (gate version); backfill re-insert | INV-153 | `35_G1` §9 #7 |
| 6 | A new runtime right-pads with last-token pooling, or a kernel upgrade drifts vectors (cos p01 0.996) | plausible but wrong vectors | the certificate fails; norm and centroid drift alarms | refuse the runtime; quarantine by `runtime_cert_id`; re-embed, or declare a new space | INV-154, INV-2 | `36_G2` FM-2, drill |
| 7 | The query encoder moves to a new space before the vector view (FS-20) | nonsense neighbours | publication check on `space_id`, profile and codebook | refuse publication | INV-11, INV-154, INV-155 | `36_G2` FM-1; `37_G3` FM-1, FM-2 |
| 8 | Binary retention collapses on a language after a profile change | dense recall loss on a slice | ρ gate per slice; dense–lexical overlap drops | revert the `QuantizerProfile` (re-derive, hours) | INV-25 | `36_G2` FM-3 |
| 9 | Write-GPU backlog (news spike or 1 h outage) | the head vanishes from dense, or versions split | vector-lag lane by tier | shed backfill, then T2 fresh, never T0 fresh; T0 updates held ≤ 30 min then dipped; T1/T2 dip; lexical intact | INV-11 | `36_G2` FM-4; `39_G5` D3, FD-8 |
| 10 | A breaking topic lands in lists the codebook never saw, during a GPU backlog | silent dense recall drop for news | canary self-recall −0.04; list skew; centroid-distance drift; view lag | keep publishing (lagging docs lexical-only); fit and re-assign g+1; switch per region | INV-155, INV-11 | `37_G3` drill |
| 11 | An anti-correlated large allow-list (1,200 US news hosts ∧ `ja` ∧ 30 days) | silent recall loss or an escalation storm | `budget_exhausted` by bucket; escalations per digest | escalate to EXACT within the deadline; materialise and cache per segment; per-tenant caps | INV-156, INV-8 | `37_G3` FM-4; `38_G4` Drill B |
| 12 | Canonicalisation drift between H1 and the build (IDNA library on one side) | silent mis-filtering | policy-version mismatch at admission; S-QC13 violations; zero-result spikes | reject mismatched specs; roll the policy on both sides; no rebuild | INV-20, INV-159 | `38_G4` FM-G4-1, Drill C |
| 13 | The count table undercounts after a build bug | EXACT chosen for a huge set; latency blow-up | readiness Σ = n − dead; sampled recount; EXACT scoring ≫ E_max | reject at P3; rebuild | INV-158 | `38_G4` FM-G4-2 |
| 14 | A denied document scores first in a shard | it raises θ or is returned | deny-probe ordering test; RM1 drill | deny before heap insert; hydration re-check | INV-4 | `35_G1` §9 #6; `37_G3` FM-8 |
| 15 | Hedged replicas disagree | non-reproducible rankings | trace compare on hedge pairs; checksum mismatch at P6 | quarantine the replica; rebuild from artifacts | INV-157 | `37_G3` FM-6 |
| 16 | The builder fleet stops for 20 min | L1i breach | no new manifests; cut lag | restart pure builders; the next Δₙ is larger | INV-3 | `39_G5` FD-1 |
| 17 | A builder bug writes a wrong but checksum-consistent segment | bad results published | per-delta self-test (own rare term, own vector) | the checker refuses; else forward rollback within the window | INV-161, INV-12 | `39_G5` FD-3 |
| 18 | A zombie coordinator after a GC pause; a lost P5 response | double publish | stale-epoch CAS rejected; duplicate `op_id` | none; never re-publish | INV-12, INV-16 | `39_G5` FD-4, FD-5 |
| 19 | One replica's activation stalls | the region held hostage | directory `lagging`; activation-lag p99 | exclude from binding; replace | INV-11, INV-164 | `39_G5` FD-6 |
| 20 | A planner bug moves 10% of T0 to T2 in one release | quota and tier violation | the checker (move budget, quota ± 1%) | refuse; D3 pins its previous policy | INV-17 | `39_G5` FD-7 |
| 21 | A merge output is referenced before delete catch-up | resurrection | the checker (catch-up release ≠ referencing release) | refuse; replay catch-up | INV-4, INV-163 | `39_G5` FD-9 |
| 22 | The EU link at 10% for 6 h | EU freshness stalls | segment-count and staging-backlog alarms | L0s flow; compactions queue; switch to local compaction past a threshold | INV-162 | `39_G5` FD-10 |
| 23 | Purge during an active 7-day pin | bytes kept past RM2, or a broken pin | purge receipt pending on retained segments | purge substitute; the pin replays without the document | INV-4 | `39_G5` FD-12 (CF-091) |
| 24 | RAM pressure: hot window + merges + query spike | evicted window releases | node RAM > 90% of headroom | pause merge admission; coarsen L1; never evict the window | INV-164 | `39_G5` FD-13 (RK-213) |
| 25 | A stats rotation shifts rankings sharply | unexplained ranking change | golden-set rank correlation below threshold | refuse the rotation; keep gen g | INV-11 | `39_G5` FD-14 |
| 26 | A pathological 60-term agent query | lexical CPU blow-up | analysed-term count | keep the 32 highest-IDF terms; `query_terms_truncated` | INV-8 | `35_G1` §9 #10 |

**Cross-note advanced drill (synthesis composition of rows 9, 10 and 17; no new facts).** A news spike doubles changed documents while a write-GPU outage runs for an hour:
- **Publication keeps going.** It never waits on GPUs: the lexical and filter views are required, and the vector view is optional with T0's 30-min update cap (`39_G5` D3).
- **T0 versions stay whole.** T0 updates stay one version stale in every view for up to 30 min, then publish without the vector. No document has two versions across views (INV-11).
- **Fresh documents stay findable.** They are reachable through BM25 within the minute because the lexical gate never waits on GPUs (`35_G1` §6.6).
- **The vector index catches up as embeddings land.** Deltas enter under codebook g (`37_G3` §6.4). If the new topic skews lists, a g+1 generation is fitted and switched per region (`37_G3` D7).
- **Detection signals:** the vector-lag lane, dip counts per tier, canary self-recall on the news slice and list-length skew (REQ-G3-25; REQ-G5-28).

---

## 8. Summary and misreadings

### 8.1 In brief (the index, end to end)

> A hundred billion served pages in three value tiers is about 46 TB of RAM and 190 TB of NVMe per replica, across 55 shards. RAM is the binding resource, so every structure is sized in bytes per document, and every hot-loop test has to be sequential or stay in cache.
>
> Each shard holds immutable segments: big base segments plus a small delta per minute. Inside a segment, documents are numbered by reversed host, then path. Lexical postings, vector lists, filter columns and the deletion bitmap all share those numbers, so a domain filter becomes an ordinal range.
>
> The lexical index is document-ordered blocked postings. It stores frequencies and a length byte, never scores. Block maxima are (frequency, length) pairs, so the daily global-statistics rotation never invalidates a byte, and every query carries its own term weights. Block-max MaxScore is exact, because a block is skipped only when its bound is strictly below a threshold set by eligible, undenied documents. The tail's postings live on NVMe in 4 KB pages that RAM summaries let us skip, at about 250 reads per query.
>
> Embeddings come from one off-the-shelf 0.6B model, encoded once per query. fp16 is the stored truth, int8 rescores, and 1024-bit codes sit in RAM. The space is an identity: every runtime must reproduce a probe set before it may encode into it.
>
> Vectors use an inverted file, because graph links would cost more than the codes. One codebook per tier is probed once per query. Each shard scans a 256-bit prefix, then rescores with the full code and then int8, and returns only rescored scores. Filters come with an exact count per segment: few matches are scored exactly, many are scanned with a 4-byte inline tag under a work budget.
>
> A fenced coordinator cuts the table each minute and pure builders make content-addressed segments. One manifest compare-and-swap publishes every view. Replicas stage, checksum, self-test and flip, and the EU gets the same bytes.
>
> The trade-off we chose: exact, reproducible answers over the last few milliseconds. All arithmetic is integer, ties break on document key, and budgets count work, never wall-clock time.

Sources: `35_G1`; `36_G2`; `37_G3`; `38_G4`; `39_G5`.

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

- "WAND is approximate" → WAND, BMW and MaxScore are rank-safe with valid bounds. Approximation comes from inflated thresholds or early termination (`35_G1`).
- "BM25 stores scores in the postings" → store frequencies and norms, because scores depend on statistics that change (`35_G1` §6.2).
- "1.8 TB per billion docs" → Exa's pre-optimisation figure (2025-05-05), not a target (`35_G1`).
- "Global IDF is free" → name the stats generation and its delivery. Per-shard statistics are incomparable across head and tail (`39_G5`; `35_G1` D9).
- "Binary quantization keeps 96%" → that holds for one model. The range is 75–96% (CL-657).
- "Exa uses 256-d binary, so we can too" → Exa's model was trained for truncation (`36_G2`).
- "Exa probes 100k clusters" → Exa divided its documents into 100k clusters and searched the nearest few (CF-168).
- "A bitmap test is cheap" → it is a cache miss over a 402 MB bitmap (`38_G4`).
- "The planner's selectivity estimate picks the strategy" → estimates pick class and deadline. The shard's exact count picks the strategy (`38_G4`; REQ-G4-14).
- "Replicas replicate writes" → here replicas never write. The only consensus write is one pointer CAS a minute (`39_G5`).
- "Value tier = hot tier = lite tier" → these are three axes (`39_G5` §5).
- "Exa has a delta index" or "Exa rebuilds the EU from rows" → both are UNKNOWN (`39_G5`).
- Units: vectors ≠ documents; postings ≠ documents ≠ terms; shard-queries ≠ requests; hosts ≠ documents (all five notes).
- Product names ("use Lucene", "a vector database's filtered mode", "Elasticsearch replication") instead of mechanisms → the mechanisms are: blocked postings with impacts and block-max MaxScore; an exact count choosing exact scoring or an ordinal-first scan; segment versus document replication (all five notes).

### 8.4 *(omitted from the public edition)*

### 8.5 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (q-candidates)

| OQ | Question | Default in the notes | Stakes | Source |
|---|---|---|---|---|
| OQ-326 (+ OQ-320) | HD-9 boundary for index construction: are fitted IVF centroids, PQ sub-codebooks and per-dimension reconstruction levels "training"? Are unsupervised rotations (PCA/ITQ/OPQ)? | centroids = index construction (allowed); rotations not used at v0; random centroids as fallback | medium: a "training" ruling forces random centroids (RK-207) and removes PQ-4bit | `37_G3` OQ-G3-1; `36_G2` G2-OQ-1 |
| OQ-327 | Accept a T2 dense index-recall floor of 0.90 (vs 0.95) because the tail scan is bandwidth-bound? | accept 0.90, gate per slice; alternative ≈ +$224k/month per extra T2 replica set or an earlier D11 switch | medium | `37_G3` OQ-G3-2 |
| OQ-321 | Embedding-model licence policy beyond permissive OSI (e.g. Gemma terms) | permissive only | low | `36_G2` G2-OQ-2 |
| OQ-322 | Embedding migration budget and cadence | ≤ 2 per year, ≤ 7-day window, ≈ $1.25M each | medium | `36_G2` G2-OQ-3 |
| OQ-334 | Domain semantics: does a bare host match `www.`/subdomains, does `*.d` match the apex, is a path prefix byte-wise? Resolving it needs a brief granting the API key (≤ $0.03) | host + `www.`; subdomains + apex; byte prefix (policy-versioned, no rebuild) | medium (RK-208) | `38_G4` OQ-G4-1 |
| OQ-317 | Thai, Lao, Khmer and Myanmar dictionary segmentation at C0 if their corpus share is material | C1 | low–medium | `35_G1` OQ-G1-5 |
| OQ-345 | Should Search's `maxAgeHours` test use `t_verified` for byte-identical refreshes? | open (low stakes) | low | `39_G5` OQ-G5-3 |
| OQ-066 | Pin retention class sizes (the cost part is answered: ≈ $4–6k/month per region) | two classes: 15 min hot, 7-day pin | low | `39_G5` D7 |

### 9.2 Non-operator open questions (for plane rows and X2)

- **Measure (K1/K2/K4):**
  - OQ-313 bytes per posting;
  - OQ-314 T2 reads per shard-query;
  - OQ-315 gate pass rate and D_rare/ε;
  - OQ-316 positions on leads;
  - OQ-318 query-term cap;
  - OQ-324 late chunking;
  - OQ-325 certificate thresholds;
  - OQ-329 memory bandwidth;
  - OQ-342 filter-cache hit rate and domain-filter share;
  - OQ-344 cosmetic share with unchanged keys.
- **Placement or ownership:** OQ-319 stats-lookup placement; OQ-339 T2 `obs_id` residence; OQ-340 FX/unit normaliser ownership; OQ-332 KE entity vectors on G3's component vs an exact scan; OQ-323 entity-card rendering.
- **Contract:** OQ-328 a `FILTERED_RECALL_LIMITED` notice; OQ-337 `moderation` on unknown safety; OQ-338 text filters on the dense generator; OQ-341 a future country filter; OQ-347 EU pins with home-only Snapshot.
- **Runtime:** OQ-346 binding below h_min; OQ-336 G3's acceptance of G4 D1/D4/D5 and the post-stage-A deletion test.
- **Exa (lens only, nothing depends on them):** OQ-003, OQ-004.

### 9.3 Contradictions and gaps (each becomes an X2 item)

| # | Item | Between | What disagrees | Synthesis recommendation |
|---|---|---|---|---|
| X-1 | **Segment ordinal order** | `37_G3` §3 and `39_G5` §3, §6.1 (`doc_key` order) vs `38_G4` D1 (URL sort key); `35_G1` D1 sides with G4 | Three notes assume one order, two another. CF-171 names G3 only | Adopt `38_G4` D1. G4 §7.1 shows every G3 property survives, and G1's compression figures assume URL order. Amend G3 §3 and G5 §3/§6.1 (k-way merge compaction, DI-437), and add G5 to CF-171 |
| X-2 | **Carry-forward and the re-insert rule** | `37_G3` §6.4, D6, REQ-G3-14 (copy code into a new segment) vs `39_G5` D2 (overlay-only; CF-175 resolved) vs `35_G1` D8 (30–60% of cosmetic refreshes re-insert; CF-159) vs `36_G2` D9 (a carry-forward writes a new `DocEmbedding` row with `carry_forward_of`) | G5's rule compares "segment-resident view artifact keys". The notes do not state which key the vector view presents under a G2 carry-forward: the new row's key, which would force a re-insert, or the carried source key, which would allow the overlay-only path | X2 defines the vector view key under carry-forward as the source artifact key, aligns REQ-G3-14 with G5 D2, and adopts G1's gate as the lexical view key. G5's central volume then follows OQ-315/OQ-344 |
| X-3 | **Who consumes `CollectionStats`** | `39_G5` D10 / CT-329 ("shards (score overlay)") vs `35_G1` D9 (broker term weights; shards hold no table) | CF-160 | Adopt `35_G1` D9, which removes a 50–360 GB table per T2 node. Then update CT-329's consumers and CT-222 |
| X-4 | **T2 lexical metadata granularity** | `13_B2` D4, `39_G5` A-G1-2, `38_G4` (block-level in RAM) vs `35_G1` D6 (page-level summaries) | CF-164 | Adopt `35_G1` D6. G4's interval skipping works per page in T2 (DI-416) |
| X-5 | **Lexical lead rule and pruning family** | `38_G4` D6 (filter-led iff m ≤ df_min of the rarest *required or scoring* term; "block-max WAND") vs `35_G1` D10 (L over `must` terms only; ¼ × rarest df with none; T2 cap 5×10⁴; MaxScore) | CF-163 | Adopt `35_G1` D10 as G4 OQ-G4-2 asked (G1 owns the definition), and harmonise the wording to block-max MaxScore |
| X-6 | **Filter-count contract and the filtered-scan test** | `37_G3` §2/§6.3 (exact cardinality in O(containers); "a 4 B read and a bitmap test" per entry) vs `38_G4` D4, D5 (exact or upper bound; inline tags; deletion test after stage A) | CF-172, CF-174; OQ-336 | Adopt G4 D4/D5. G3 confirms that its switch already uses `value`, moves the deletion test after stage A with M_A over-provisioned by the dead fraction (REQ-G4-10), and replaces REQ-G3-28's host-bucket summaries with interval-range checks (DI-438) |
| X-7 | **T2 NVMe IOPS** | HLD v1 §6.2 ("NVMe IOPS 7.4% at peak"; `13_B2` 64 reads) vs `35_G1` §1.4 (≈ 250 reads; ≈ 19%, ≤ 42%) | CF-162 | a worksheet delta (DI-407) and the HLD v2 number. No fleet change |
| X-8 | **Cross-region transport** | HLD v1 §6.2 Regions row ("ship rows, rebuild segments in-region") vs `39_G5` D8 (segment replication) | Settled under Q-38 C2 (CF-176). The HLD text and B2 D8 / REQ-B2-13 still describe rows | HLD v2 adopts D8, with transfer at 27–41 TB/day per secondary instead of 11.5 TB/day |
| X-9 | **Required vs optional vector view** | `37_G3` OQ-G3-5 (optional in all tiers) and `36_G2` FM-4 vs `39_G5` D3 (T0 updates required up to 30 min) | OQ-070 is marked resolved, but the register row cites a `40_H1` routing input | Adopt `39_G5` D3. G3's REQ-G3-14 ("drops the old vector in the same release") becomes tier-dependent. Correct OQ-070's resolution pointer |
| X-10 | **T2 RAM: who fits in 7.4 B/doc** | `35_G1` §1.5 / DI-408 ("fits", `ram_per_doc_t2` 232 → ≈ 235, "still 28 shards") vs `38_G4` §2.3 / RK-209 (695 of 717 GiB used; "any growth … adds T2 nodes") vs `39_G5` D9/D11 and RK-213 (merges ≤ 10%, staging ≤ 15% of node RAM in the 30% headroom) vs CF-090 (T2 codes ≈ 55% of T2 node RAM, so an encoder switch goes per-replica rolling) | Each note books T2 RAM alone. Synthesis arithmetic on a T2 shard of 3.21×10⁹ docs: G1's lexical metadata 2.6 B/doc ≈ 8.3 GB, optional term filters 2.3 B/doc ≈ 7.4 GB and G4's filter cache 1 GB come to ≈ 16.7 GB of the ≈ 22–24 GB of slack. That is before ranking features (RK-209). G3's codebook (≈ 2.4 GB) and G5's merge and window transients are charged to the 30% headroom instead | X2/K4 tallies T2 per-node RAM across G1, G3, G4 and G5 in one worksheet block (REQ-G3-27, REQ-G4-22, DI-446). The optional G1 term filters stay off until measured |
| X-11 | **Per-shard CPU is shared, but no note sums it** | `35_G1` NFR-1 (lexical 8/5/6 ms) · `37_G3` REQ-G3-27 (split line) · `38_G4` §2.3 (domain compile ≈ 3.2 ms uncached; an exact AND ≈ 15 ms) against `` `cpu_ms_shard_t0/t1/t2` `` = 20/10/15 ms | A gap, not a contradiction | K2 measures the lexical, vector and filter lines per tier (REQ-G1-20, REQ-G3-25, REQ-G4-17), and G5 sizes replicas on the binding line |
| X-12 | **HLD v1 omits new G components** | HLD v1 §4.1 vs CT-304 (stats lookup), CT-327 (serving directory), CT-331 (pin pool), the segment store (`39_G5` D8, D12) and CT-330 (presence filter on the router tier) | additions inside existing boxes | HLD v2 draws them. No shape change (§4.4) |
| X-13 | **Tier-routing hint semantics** | `35_G1` §6.7 ("sends lite straight to T2") vs `39_G5` §6.5 ("to all three tiers **in parallel**") | minor wording | Adopt G5's: a hint adds a tier and never removes one (INV-21) |
| X-14 | **Compaction shape** | `37_G3` D6 (monolithic base step; T2 base ≈ every 2 weeks) vs `39_G5` D9 (tiered capped base; ≤ 2²⁸ ordinals) | settled by G5 (DI-452; OQ-333) | Amend REQ-G3-15 and G3 §6.4's cadence wording |
| X-15 | **INV-11 and carried entries** | `36_G2` D9 and `35_G1` §6.6 both rely on recorded carries | CF-165 | Ratify one refinement covering both `carry_forward_of` (vectors) and `CARRIED` (lexical) |
| X-16 | **Purge substitutes** | `39_G5` D12 (substitutes for every retained segment) vs `28_E5` D11 (needed only for expedited purges) | CF-091 | Align REQ-G5-24 to E5 |
| X-17 | **Encoder switch on T2** | `39_G5` §6.6 headroom rule vs `28_E5` (T2 codes ≈ 55% of T2 node RAM) | CF-090 resolved by E5 (per-replica rolling swap) | G5 confirms. REQ-G5-22's headroom check names the tier |
| X-18 | **Entity vectors switch with the web release** | `36_G2` D2 vs the F stream | CF-096 | X2 checks `33_F5`'s dual-space proposal |
| X-19 | **KE projection partitioning** | `38_G4` §2.5/§7.9 vs `33_F5` D3 | CF-112 | Adopt F5 D3. G4's mechanism is unchanged |
| X-20 | **Score completion in T2** | `42_H3` D3 vs `35_G1` CT-302 | CF-161 | H3 counts T2 completion reads, or runs CC on T0+T1 only |
| X-21 | **Binding text** | `14_B3` D4 vs `41_H2` DD3 / `39_G5` D6 | CF-178 | Clarify B3's text at X2 |
| X-22 | **Selectivity statistics** | `40_H1` D5 (count-min + independence) vs `38_G4` D7 | CF-173 | Adopt G4 D7 |

### 9.4 Risks

| RK | Risk | L / I | Mitigation | Owner |
|---|---|---|---|---|
| RK-213 | RAM headroom contention among merges, the hot window and structural staging | medium / high | merge admission, the headroom rule, FD-13 alarms; X-10 tally | G5, K2 |
| RK-209 | T2 nodes at 695 of 717 GiB usable; any per-doc growth adds T2 nodes | medium / medium | worksheet rows (REQ-G4-22); `obs_id` to NVMe (OQ-339) | G4, B2 |
| RK-203 | T2 dense scan memory-bandwidth-bound at peak | medium / medium | bandwidth metric, probe cap, hedging, the D11 trigger | G3, K2 |
| RK-032 | Off-the-shelf binary codes lose recall on some slices | medium / medium | ρ gate per slice; profile revert as re-derivation; 2-bit fallback | G2, G3, K1 |
| RK-201 | Silent runtime numerics or pooling drift corrupts vectors | medium / high | certificates, drift monitors, quarantine | G2, E3, K1 |
| RK-197 | Measured bytes per posting ≥ 2.0 with identifier compounds puts T1 over its 17.7 GB slack | medium / +5 nodes ≈ $40k/month | REQ-G1-03 measurement | G1, B2 |
| RK-198 | T2 common-only queries fail impact-prefix certification, saturating IOPS | medium | prefixes to RAM; cache; routing | G1, H2 |
| RK-199 | Lexical CPU on long agent queries exceeds the T0 share | medium | term cap 32, BMW for short queries, codec profile | G1, H2 |
| RK-036 | NVMe T2 postings push the lite p99 past 600 ms | medium / medium | lite T0+T1 first, presence hint, D6 paging, `41_H2` lite caps | G1, H2 |
| RK-206 / RK-210 | Anti-correlated filters drive silent recall loss or escalation storms | medium / medium · low / medium | S-QC13 bucket alarms, escalation, per-segment cache, per-tenant caps | G3, G4, H2 |
| RK-204 | T0 churn (25%/day) outpaces compaction | medium / medium | compaction priority; high-water alarm | G3, G5 |
| RK-208 | Domain semantics differ from Exa's | medium / medium | the contract probe before C0 | G4, B1 |
| RK-211 | Host canonicalisation drift between H1 and the build | low / high | shared versioned CT-320; admission check; golden tests | G4, H1 |
| RK-212 | Filter latency figures (80 ns, 20 GB/s) unmeasured | medium / medium | microbenchmarks with G3's bandwidth benchmark | G4, K4 |
| RK-200 | The lexical gate hides a new identifier | low | new-literal slice | G1, K1 |
| RK-202 | Upstream model licence change or withdrawal | low / medium | digest mirror; challenger ready | G2 |
| RK-205 | T2 ordinal space nears u32 | low / high | segment caps of 2²⁸ ordinals (`39_G5` D9) | G3, G5 |
| RK-207 | An HD-9 ruling forces random centroids | low / medium | fallback measured in the D8 gate | G3 |
| RK-214 | Write amplification above 6× | medium / low | measure; tune thresholds | G5, K4 |
| RK-215 | Compaction backlog in a link-constrained region | low / medium | local-compaction variant | G5 |
| RK-216 | Stats-generation bias for surging terms (≤ 1 day) | medium / low | early rotation; QC-07 slice | G5, K1 |
| RK-004 | Model-fidelity gap under HD-9 | — | per-slice measurement (D11) | G2, K1 |
| RK-039 / RK-043 | Pin retention cost; 1,440 manifests/day | mitigated | `39_G5` D7 (pins on object storage; ≈ 90 MB/day/region) | B3, G5 |

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream G emitted **125 REQs**: REQ-G1-01…24, REQ-G2-01…21, REQ-G3-01…30, REQ-G4-01…22 and REQ-G5-01…28 (synthesis arithmetic: 24 + 21 + 30 + 22 + 28). Y7 emits none (no new facts). Part targets are this synthesis's mapping onto meta-plan §7. **Part VIII (indexing) is primary for every row.** The other Parts listed are where the REQ is enforced or consumed. O1 ratifies the targets.

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-G1-01, 02 | document-ordered per-segment views in the G4 order; stats-independent bytes | VIII |
| REQ-G1-03 | measure bytes per posting before changing the worksheet | VIII, II |
| REQ-G1-04, 05, 06, 07 | rank safety; ineligible docs never set θ; fixed-point scoring and `doc_key` ties; P3 Pareto recompute | VIII, III |
| REQ-G1-08, 09 | query analysis and term weights from R; the stats lookup and its loud outage | VIII, IX |
| REQ-G1-10, 11 | T2 pages, summaries and inline lists; impact prefixes with certification | VIII |
| REQ-G1-12, 13 | the lexical gate; the new-literal slice | VIII, VI, XII |
| REQ-G1-14 | one analyser, including code profile and KE alias FTS | VIII, VII |
| REQ-G1-15, 16 | phrase verification in T1/T2; positions-on-leads measurement | VIII, IX, XII |
| REQ-G1-17, 18, 19 | filter composition and interval skipping; multi-heap scans; C1 `ScoreOrdinals` | VIII, IX |
| REQ-G1-20 | lexical CPU and pages-read lines fed back to the worksheet | II, XII |
| REQ-G1-21 | layout constants are structural releases | VIII |
| REQ-G1-22, 23 | C2 learned sparse behind a gate; `nav` family and anchor at compaction | VIII, XII |
| REQ-G1-24 | 32-term cap with `query_terms_truncated` | VIII, IX |
| REQ-G2-01, 02 | one space per release and region; one query encode per lite/auto execution | VIII, IX |
| REQ-G2-03, 04, 05, 06 | immutable space digest; digest-mirrored weights; certificate-gated runtimes; publication pairing | VIII, VI, XII |
| REQ-G2-07, 08, 09, 10 | fp16 truth and bit-exact re-derivation; gated truncation with re-normalisation; ρ per slice; no code-only results | VIII, XII |
| REQ-G2-11, 12, 13 | document template; T0 passages with MaxP; input-digest keys and carry-forward lineage | VIII, VI |
| REQ-G2-14, 15 | the bake-off; yearly re-runs and benchmark dates | XII, VIII |
| REQ-G2-16 | dual-write migration protocol | VI, VIII |
| REQ-G2-17, 18 | versioned query instructions; region-bound, ZDR-safe query cache | VIII, IX, XI |
| REQ-G2-19 | purge of every rung and the carry-forward graph | XII, VI |
| REQ-G2-20, 21 | drift monitors; permissive licences | XII, XIV |
| REQ-G3-01, 02, 03 | IVF over binary codes within byte budgets; one codebook per tier view; co-partitioning | VIII, II |
| REQ-G3-04, 05, 06, 07, 08, 09 | three-stage scoring; integer determinism; work-unit bounds; the k_s rule; CoarseProbe once per tier; MaxP at the shard | VIII, IX |
| REQ-G3-10, 11, 12 | cardinality-switched filtering; zero violations; the FILTERED-IVF budget and escalation | VIII, IX, XII |
| REQ-G3-13, 14, 15 | immutable deltas and bitmaps; carry-forward and lagging re-embeds (see X-2, X-9); compaction | VIII |
| REQ-G3-16, 17, 18 | reproducible fitting; generation switch and rollback; re-cluster triggers | VIII |
| REQ-G3-19, 20, 21 | generator recall gates; exact ground truth; the non-ZDR canary | XII, VIII |
| REQ-G3-22 | deny before top-k, bitmaps, purge | XII, VIII |
| REQ-G3-23, 24 | readiness pairing (FS-20); `GetVector` for QC-12 | VIII, IX |
| REQ-G3-25, 26 | K2 metrics; cold-start verification | XII |
| REQ-G3-27 | worksheet rows (bandwidth, CPU split, codebook bytes) | II |
| REQ-G3-28, 29, 30 | zone maps (MAY); the lite profile; the code-kind bake-off | VIII, IX, XII |
| REQ-G4-01, 02, 03 | sort-key ordinals; `HostCanonPolicy`; the domain-semantics probe | VIII, I |
| REQ-G4-04, 05, 06, 07, 08 | filter view columns, bitmaps and count tables; dead counts; count kinds; materialisation; language and unknown-date rules | VIII |
| REQ-G4-09, 10 | inline tags; the post-stage-A deletion test | VIII |
| REQ-G4-11, 12 | lexical composition; one `FilterSpec` across generators with H5 post-checks | VIII, IX |
| REQ-G4-13, 14 | `FilterStatistics`; statistics never choose strategies | VIII, IX |
| REQ-G4-15 | dedicated-index capability matrix (400 before dispatch) | IX, I |
| REQ-G4-16, 17 | per-segment filter cache; K2 metrics | VIII, XII |
| REQ-G4-18 | `moderation` excludes unknown safety (C1) | IX, I |
| REQ-G4-19, 20, 21 | KE attribute, geo and series projections | VII, VIII |
| REQ-G4-22 | worksheet rows | II |
| REQ-G5-01, 02, 03, 04 | immutable segments; versioned overlays; the re-insert rule; Δ as configuration | VIII, VI |
| REQ-G5-05, 06 | the fenced coordinator and pure builders; the manifest checker | VIII, III |
| REQ-G5-07 | required views per tier (T0 update cap) | VIII, III |
| REQ-G5-08, 09, 10 | verified activation with self-test; the serving directory; the hot window and CT-222 statuses | VIII, IX |
| REQ-G5-11, 12 | pins via the pin pool; GC roots | VIII, III |
| REQ-G5-13, 14, 15 | buckets and rendezvous; atomic moves; all shards of a touched tier | VIII |
| REQ-G5-16, 17 | `CollectionStats` and the tier-routing summary; scoring by the manifest's stats | VIII, IX |
| REQ-G5-18 | compaction caps and delete catch-up | VIII |
| REQ-G5-19, 20, 21 | region-independent manifests and segment replication; staged before referenced; the rebuild audit | VIII, III, XII |
| REQ-G5-22, 23 | structural releases (headroom rule); forward rollback | VIII, VI |
| REQ-G5-24 | removal at build and purge (see X-16) | XII, VIII |
| REQ-G5-25, 26 | lineage fields in every manifest; parent + diff | VIII, III |
| REQ-G5-27, 28 | replica groups per failure domain; K2 metrics | XII, VIII |
