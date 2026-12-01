# 35_G1 — Lexical index: document-ordered postings in URL order, stats-independent block maxima, rank-safe block-max MaxScore, paged tail postings on NVMe, and a gated lexical view

**Stream:** G (indexing)
**Ledger rows covered:** G1. It also answers the G1 items other notes handed over: G5's assumptions A-G1-1…5 (`39_G5` §2), OQ-G4-2 (`38_G4`: the lexical interface and the filter lead rule), OQ-H3-1 / DI-H3-6 (`42_H3`: statistics scope, multi-heap scans, completion), CF-077 / OQ-122 (lexical on *cosmetic* refreshes, from `23_D3`), OQ-137 / OQ-E2-3 (stored analysis column vs build time, from `25_E2`), OQ-061 and RK-036 (NVMe tail postings vs the lite p99, in part), DI-120 (lexical correctness), the code-aware analyser asked for by `12_B4` F10 / QC-09 and `49_I5` D5, and the shared analyser behind RK-028.
**Amended:** 2026-11-30 under Q-43(b): non-normative text only; no design change.
**Researched:** 2026-11-30 (fetches 2026-11-30T01:51:21Z–01:59:10Z; written from 2026-11-30T01:59:42Z)
**Author:** W2 row worker (claude-opus-5-5, fresh context; common brief v3; ROW brief; effort high per Q-24)
**Depends on notes:** dep rows `13_B2` (+ `docs/design/capacity/`) and `12_B4`, read where they touch lexical retrieval. The frame is `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38: §4, §6, §7). The downstream notes written without this one were read for what they assume: `39_G5` (verdict, §1–§3, §6.1–§6.4, D9, D10), `38_G4` (verdict, §3–§4, F4, F5, §7.1, §7.5, D1, D6, open questions, register deltas) and `42_H3` (verdict, §1, §2, §6.5, §6.6, D1, D3, failure table). Also read: `37_G3` (§2, §3, D4, D9, D10), `41_H2` (CT-H2-2, §5.4 budgets), `25_E2` (column catalogue, gated reuse), `23_D3` (change classes, CF-D3-2), `49_I5` (D5), `01_A7` (F19–F22), `04_A4` (F5) and the registers (INV-1…69, DI-114, DI-120, OQ-061, OQ-122, OQ-137, RK-028, RK-036, CF-077).
**Confidence overall:** medium. The mechanisms (document-ordered blocked postings, block-max dynamic pruning, BM25/BM25F, segment-local dictionaries) are agreed across four source families: papers with measurements, OSS engine docs, a production design write-up and Exa's own disclosure. Every byte, read and CPU figure for *our* corpus is E5 arithmetic over worksheet rows; nothing was benchmarked. The two numbers most likely to move are bytes per posting (measured on English web collections at 1.45–1.72 B; ours is multilingual and unstemmed) and NVMe reads per tail shard-query (modelled, not measured).

> **How to read this note.** Verdict; requirements; §1 numbers; §2 interfaces; §3 data model; §4 findings (F1–F12); §5 the design on one page; §6 deep dives; §7 decisions (D1–D13), with the conflict deltas against downstream notes collected in §7.14; §8 trade-offs; §9 failure drills; §10 evolution; §11 invariants; §12 reference product; then the closing sections. Worksheet ids appear as `` `id` ``. Exa's mechanisms appear only as compared alternatives (Q-5/Q-21). No paid calls were made (the ROW brief grants no API key), so spend is $0.

---

## Verdict

1. **One physical layout family serves all three value tiers.** Each segment holds a document-ordered inverted index over the segment's u32 ordinals, in G4's URL sort-key order (`38_G4` D1). It uses a per-segment term dictionary and 128-posting blocks. It shares the ordinal space with the filter, vector and doc→obs views (G3/G4/G5). Two posting families exist:
   - **`text`**: simple BM25F folded at index time, one list per term over body + title + URL tokens + code symbols (+ anchor at C1). It is present in every tier.
   - **`nav`**: title + URL + host tokens. It is present in T0 only, for QC-01 field-restricted scoring.
   - **Positions** are indexed in T0 only, in conformance with the worksheet (`positions_t0..t2`). T0 and T1 postings live in RAM and T2 postings on NVMe (Q-38 "T2 postings on NVMe"; `13_B2` D4).
2. **The index stores nothing that depends on collection statistics.** Postings hold folded term frequencies `tf′`, and per-document norms are one byte. Block metadata holds the **Pareto set of (tf′, norm) pairs** per block, not a precomputed max score (the "competitive impacts" pattern, F2). IDF, average lengths, k1 and b arrive with each query. The daily `CollectionStats` rotation (`39_G5` D10) therefore never rebuilds a byte, and upper bounds stay valid under every stats generation (INV-G1-b).
3. **Top-k is rank-safe by default.** Evaluation is DAAT **block-max MaxScore**, the right family for our long agent queries (7.6–12.7 terms) and per-shard k of 12–43 (F4). It runs in fixed-point integer arithmetic and keeps one threshold across all of a shard's segments. A block is skipped only on a strict `UB < θ` against a θ taken from **eligible** documents only: filtered, live in R's deletion overlay, not denied. Ties break on `doc_key`. A shard's lexical answer is therefore a pure function of (R, query, stats_gen, filters, deny epoch) and is exact. The only exception is an explicit, deterministic cost cap, which is declared in coverage (INV-G1-a; G5's A-G1-3 confirmed).
4. **T2 tail postings are paged, not streamed.** Lists are cut into 4 KiB pages, about 2,048 postings each at the worksheet's 2.0 B/posting. RAM holds **page summaries**: first and last ordinal, plus the page's (tf′, norm) maxima, about 1.3 B/doc. The 128-block metadata travels inside the page. Short lists (≤ one page per segment) are **inlined in dictionary blocks**, so a rare term costs one read per base segment and that read returns the whole list. Long lists keep a small **impact prefix**, a certified top slice by partial impact, so common-term-only queries stay exact without reading whole lists (§6.4).
   - **Reads:** our model gives ≈ 250 4-KiB reads per T2 shard-query (range 100–600), not B2's 64. NVMe IOPS at peak rise from 7.4% to ≈ 19% (≤ 42% at the top of the range). That is a worksheet delta, not a fleet change (CF-G1-4).
   - **RAM:** the T2 lexical RAM footprint is ≈ 2.6 B/doc, inside the 7.4 B/doc of slack per T2 shard (CF-G1-6).
5. **Compression:** each 128-posting block picks the smaller of Elias–Fano and bit-packing for its ordinal gaps, and frequencies are bit-packed.
   - **Evidence:** on URL-ordered web data, Elias–Fano-family codes take ≈ 5 bits per docid against ≈ 9.2 for byte-aligned varint, at the same sequential decode speed (≈ 1.1 ns per integer, F3).
   - **Sizing:** the worksheet keeps B2's conservative 2.0 B/posting until a 10⁸-document sample is measured (REQ-G1-03). The expected 1.2–1.5 B would return 2.5–3.5 TB of RAM per replica.
   - **Why it pays:** our fleet is RAM-bound with spare CPU (`39_G5` D4), so spending decode cycles to save bytes is the right trade.
6. **Global statistics travel with the query** (refining `39_G5` D10 / CT-G5-05).
   - **Daily stats:** G5's generation of N, average field lengths, df_global and df_tier stays a manifest component. It is served by a term-sharded stats lookup.
   - **Who analyses:** H2 analyses the query once with the analyser version named in R's manifest. It resolves fixed-point term weights from that generation and ships them in CT-H2-2.
   - **What shards hold:** no vocabulary-wide table. They validate `stats_gen` and `analyser_version` and refuse a mismatch with `BAD_QUERY`.
   - **Effect:** scores are identical and comparable across 55 shards and 3 tiers, which is the precondition `42_H3` D1/D3 placed on G1 (closes OQ-H3-1). It removes a 50–360 GB stats table from every T2 node, which has no RAM to spare (CF-G1-2).
7. **Analysis is one versioned definition, stored as a column (closes OQ-137).**
   - **Pipeline:** NFKC case folding; UAX #29 word boundaries; CJK bigrams; identifier-preserving compound tokens (`gpt-4o-mini` is kept whole *and* split); a code-aware profile on code-bearing documents (`49_I5` D5). No stemming, and stopwords are kept.
   - **Stored output:** the analysed token stream is E2's `lexical` derived column, ≈ 2 KB/doc compressed. Builders never re-tokenise (A-G5-5 confirmed). H2 runs the same definition on queries, and a version mismatch is a hard error (INV-G1-c).
8. **The lexical view follows *lexically significant* cosmetic changes, not all of them (closes CF-077 / OQ-122).**
   - **The gate:** a reference-based gate in E2's gated-reuse form carries the indexed lexical entry forward unless (a) a term with global df ≤ D_rare was added, (b) a `nav` field changed, (c) the BM25 mass moved by more than ε, or (d) the carry is older than the tier's maximum.
   - **Volume:** about 8,000–16,000 extra re-inserts/s (30–60% of the 26,771 cosmetic refreshes/s), +3.0–6.1 TB/day of segment bytes. That is inside the +10.1 TB/day worst case that G5 already sized for, but it moves G5's central estimate from 6.8 to ≈ 10–13 TB/day (CF-G1-1).
   - **Safety:** a carried entry can produce stale *false positives*, which the reranker and verification reading current content correct. It never produces a missed new identifier (INV-G1-d).
9. **Filters compose as G4 assumed, with G1 supplying the cost definitions** (answers OQ-G4-2).
   - **Interface:** DAAT over per-segment ordinals; `advance(target)`; per-128-block `[first_ord, last_ord]` in T0/T1, per-page in T2; exact per-segment df in the dictionary.
   - **Lead rule:** filter-led iff m ≤ L, where L is the df of the rarest *required* term. With no required terms, L = ¼ × the df of the rarest term. In T2, L is also capped at 5×10⁴ random probes.
   - **T2 skipping:** domain intervals skip whole NVMe pages before any I/O (CF-G1-5).
10. **Not built at C0: learned sparse retrieval.** Off-the-shelf learned sparse models are allowed by HD-9, but they multiply posting volume and defeat block skipping: SPLADEv2 is ≈ 25× slower than BM25 under DAAT on the same engine (F10). The candidates are mostly English-only (Q-31), and dense retrieval already covers vocabulary mismatch in the hybrid. It stays a C2 option for T0 only, behind a K1 slice gate (D12).

**Invariants upheld:** INV-2, INV-3, INV-4, INV-5, INV-7, INV-8, INV-10, INV-11, INV-13, INV-17, INV-20, INV-21, INV-24, INV-46, plus B2 D4's "residence changes latency, never recall". **Proposed:** INV-G1-a (rank safety), INV-G1-b (stats-independent bytes), INV-G1-c (one analyser), INV-G1-d (no hidden new rare term) (§11).

---

## Requirements framing

**Functional.**
- **FR-1.** Return the exact BM25(F) top-k_s per shard for every lexical generator the plan names. The generators are doc-level `text` (all tiers), `nav` (T0), phrase/identifier (T0 positional; T1/T2 conjunctive plus verification) and passage-window (T0). The shard returns 12–43 items, every result comes from release R and every hard filter is applied (`42_H3` §1–§2; INV-11, INV-20).
- **FR-2.** Make scores comparable across all shards and tiers of R (`42_H3` D1; `39_G5` D10).
- **FR-3.** Support several result heaps in one scan (filter variants, soft priors; `42_H3` §6.5), `ScoreOrdinals` completion at C1 (`42_H3` D3), and a filter-led mode (`38_G4` D6).
- **FR-4.** Take new and changed documents every release Δ ≈ 60 s as L0 segments, with deletions by overlay. This means no in-place mutation, per-document version agreement, and residence that changes latency but never recall (`39_G5` D1, D2; `13_B2` D4).
- **FR-5.** Index identifiers, code symbols, version strings, CJK text and every script the corpus holds, under one analyser that queries also use (`12_B4` F10/QC-09; `49_I5` D5).
- **FR-6.** Removal: never return a denied or masked document, and never let one raise a threshold (INV-4; `37_G3` D10 pattern).

**Non-functional.**
- **NFR-1.** Lexical CPU fits inside `cpu_ms_shard_t0/t1/t2` = 20/10/15 ms, which it shares with ANN and filters. PROPOSED lexical shares: T0 8 ms, T1 5 ms, T2 6 ms (REQ-G3-27's split line).
- **NFR-2.** Bytes fit B2's per-tier budgets: `lex_bytes_t0` = 2,990 B and `lex_bytes_t1/t2` = 990 B per doc, within each node's 0.7 usable share (`node_ram_usable`, `node_ssd_usable`).
- **NFR-3.** T2 NVMe reads stay within an IOPS budget that leaves the lite and auto deadlines intact. T2 is outside lite's normal path (`41_H2` §5.4), and auto's retrieve stage has 150 ms p50 and a 700 ms cap.
- **NFR-4.** The L0 build for one shard fits G5's 12 s P2–P3 allocation (`39_G5` §1.3).
- **NFR-5.** Determinism: identical inputs give a byte-identical shard response on any replica, region or ISA (INV-G3-c's lexical analogue).

**Assumptions added here (E5, PROPOSED; each becomes a worksheet row in Register deltas):**
- the expected codec yield is 1.2–1.5 B/posting;
- ≈ 25 extra postings/doc in T0 (`nav` + identifier compounds) and ≈ 10 in T1/T2;
- a 4 KiB page holds ≈ 2,048 postings;
- 20 base segments per T2 shard (`39_G5` D9);
- analysis costs ≈ 30 µs per document;
- the stored `lexical` column is ≈ 2 KB/doc;
- 30–60% of cosmetic refreshes pass the lexical gate;
- the vocabulary is 4×10⁹–3×10¹⁰ distinct terms at 10¹¹ documents.

---

## 1. Numbers (design point unless stated; worksheet ids cited)

### 1.1 Sizes per shard and per replica

| Quantity | T0 | T1 | T2 | Unit · population | Kind | Source |
|---|---|---|---|---|---|---|
| Served docs / shards | 2×10⁹ / 14 | 8×10⁹ / 13 | 9×10¹⁰ / 28 | docs (served) / shards per replica | E1 total, E5 split | `served_t0…t2`, `nodes_t0…t2` |
| Docs per shard | 1.43×10⁸ | 6.15×10⁸ | 3.21×10⁹ | docs | E5 | served ÷ shards |
| Postings per shard (450/doc) | 6.4×10¹⁰ | 2.8×10¹¹ | 1.45×10¹² | postings | E5 | `unique_terms_per_doc` |
| Lexical bytes per doc | 2,990 (990 postings + 2,000 positions) | 990 | 990 | bytes | E5 | `lex_bytes_t0…t2` |
| Lexical bytes per shard | 427 GB RAM | 609 GB RAM | 3.18 TB NVMe | bytes | E5 | × docs per shard |
| Lexical bytes per replica | 6.0 TB | 7.9 TB | 89.1 TB | bytes (total 103.0 TB = `lexical_bytes_all_docs`) | E5 | worksheet |
| RAM-resident lexical share of index RAM | — | — | — | 13.9 TB of 46.1 TB per replica (30%) | E5 | `index_ram_per_replica` |
| T0 positions alone | 4.0 TB per replica, 20 TB over 5 replicas ≈ 17 RAM nodes ≈ 1.9% of list cost | | | bytes | E5 | `positions_t0`, `position_bytes_per_token`, `tokens_per_doc` = 1,333 |
| Node RAM slack after index structures | T0 51 GB (RAM node, 1,154 GB usable) | 17.7 GB (NVMe node, 770 GB usable) | 23.9 GB = **7.4 B/doc** | bytes per shard | E5 | `ram_per_doc_tN` × docs vs `node_ram_usable` |

### 1.2 What the literature says a posting costs (E4) and what we assume

| Collection (order, codec) | Docs · terms · postings | Bits per docid + bits per tf | Bytes per posting | Source |
|---|---|---|---|---|
| ClueWeb09-B (graph-bisection order, SIMD-BP128) | 5.02×10⁷ · 8.79×10⁷ · 1.50×10¹⁰ | 7.96 + 3.63 | **1.45** | PISA, F3 |
| ClueWeb12-B (crawl order, SIMD-BP128) | 5.23×10⁷ · 1.33×10⁸ · 1.42×10¹⁰ | 9.22 + 4.52 | **1.72** | PISA, F3 |
| ClueWeb09-B (URL order, lists > 4,096; docids only) | — | VByte 9.20 · PEF 4.99 · BIC 4.43 · Opt-PFor 5.46 · Roaring 9.78 | — | Pibiri–Venturini, F3 |
| **Ours (sizing)** | 10¹¹ · 4×10⁹–3×10¹⁰ (E5) · 4.5×10¹³ | — | **2.0** (`bytes_per_posting`) × 1.1 (`lex_dict_overhead`) | B2 |
| **Ours (expected, D2)** | as above | ≈ 5–6 + ≈ 3–4 | **1.2–1.5** | E5 on F3 |

**So what.**
- The 2.0 B figure is conservative relative to every measured web point, so the worksheet is kept until our own measurement (REQ-G1-03).
- At 1.3–1.5 B, the T0 + T1 postings shrink by 250–350 B/doc: 2.5–3.5 TB of RAM per replica, 12–17 TB over five replicas. That is ≈ $100–140k/month of RAM-tier nodes (≈ 1.2–1.7% of the $8.25M list cost) as upside.

### 1.3 Query-side numbers

| Quantity | Value | Kind | Decision it drives | Source |
|---|---|---|---|---|
| Lexical items per shard (full generator budget per tier) | 12–43 (e.g. auto QC-04: T0 18, T1 19, T2 12; asked at full budget, 24–43) | E5 | small k, so threshold-based skipping is effective | `42_H3` §1 |
| Query length | agent queries 7.6–12.7 terms | E4 (via B4) | long queries → MaxScore family (F4) | `query_tokens` note; `12_B4` F2 |
| Exhaustive disjunction (no pruning), 5×10⁷-doc web collection | ≈ 157 ms per query (VByte), 208 ms (PEF), all query lengths averaged | E4 | a T0 shard is 2.85× larger: ≈ 450 ms exhaustive vs a 20 ms shard CPU allocation, so pruning must cut work ≥ ~50× | Pibiri–Venturini Table 13, F4 |
| Lexical CPU share per shard-query (PROPOSED) | T0 8 ms · T1 5 ms · T2 6 ms | E5 | the measured line that sizes replicas if lexical binds | REQ-G3-27 pattern |
| Shard-queries/s per T2 node at peak | ≈ 2,080 | E5 | IOPS budget | from `ssd_iops_util_t2` 7.4% ÷ 114 reads × 3.2×10⁶ IOPS |

### 1.4 T2 on NVMe: reads per shard-query (E5 model, §6.4)

| Query shape (after analysis) | Reads (4 KiB) per T2 shard-query | What dominates |
|---|---|---|
| ≥ 1 rare term (per-segment df < 2,048) | 20–80 | one dictionary block per (rare term, base segment), with the list inlined; a few probe pages for the other terms |
| rare + mid-frequency mix | 100–400 | essential-list pages surviving page-max skipping; probe pages for non-essential terms |
| common-only (every term df/N > 10⁻³) | 100–600 with impact prefixes (certified); 3,000–30,000 without | impact-prefix pages; fallback to full traversal only when certification fails |
| **Proposed sizing value** | **250** (B2: 64; `lex_ssd_reads_per_shard_query`) | — |
| IOPS utilisation per T2 node at peak | ≈ 19% at 250 reads (≤ 42% at 600); B2 had 7.4% | `ssd_iops_util_t2` recomputed; 3.2×10⁶ IOPS per node (`ssd_node_iops`) |
| Latency | 3–6 dependent rounds × 0.1–0.2 ms ≈ 0.3–1.2 ms of I/O wait per shard-query | inside auto's 150 ms retrieve p50 |

### 1.5 RAM for T2 lexical metadata (new; E5)

| Item | B/doc | Basis |
|---|---|---|
| Page summaries (first/last ordinal delta, (tf′, norm) maxima, ≈ 6 B per 2,048 postings) | 1.3 | 450 ÷ 2,048 × 6 |
| Sparse index over each base segment's dictionary (every 64th key) | 0.5 | ≈ 3×10⁸ terms per segment × 20 segments ÷ 64 × 16 B ÷ 3.21×10⁹ docs |
| Resident dictionary for long lists (> 1 page) | 0.6 | ≈ 3×10⁶ such terms per segment × 32 B × 20 |
| Term filters for delta segments (L0–L2) | 0.2 | small vocabularies |
| **Total new** | **≈ 2.6** (+ optional 2.3 for base-segment term filters) | vs 7.4 B/doc slack: fits (CF-G1-6) |
| Per-document norm (1 B per family) | 1.0 | inside `metadata_ram_bytes` (96 B), which G4 fills to ≈ 50 B (`38_G4` §2.2) |

### 1.6 Write path and storage

| Quantity | Value | Kind | Source |
|---|---|---|---|
| L0 lexical per shard per release | T0 25.3k docs → 1.1×10⁷ postings + 3.4×10⁷ positions ≈ 76 MB; T1 17.4k → 7.8×10⁶ ≈ 17 MB; T2 23.6k → 1.1×10⁷ ≈ 23 MB | E5 | `39_G5` §1.2 per-shard upserts |
| Inversion (from the stored column) | ≈ 1 µs per posting → T0 task ≈ 11 core-s → ≤ 1 s on 16 vCPU | E5 (G5's assumption) | `39_G5` §1.3 |
| Analysis | ≈ 30 µs/doc × 88,459 processed docs/s ≈ 2.7 cores | E5 | `success_per_day` |
| Stored `lexical` column | ≈ 2 KB/doc compressed → ≈ 200 TB per 10¹¹ served rows ≈ $4.6k/month on standard object storage (≈ 0.06% of list) | E5 | `s3_standard_usd_gb_mo` |
| Gate pass on cosmetic refreshes | 30–60% of 26,771/s → +8,000–16,100 re-inserts/s; +3.0–6.1 TB/day of segment bytes (G5's 100% case: +10.1) | E5 | `23_D3` N-3; `39_G5` §1.2 |
| Full lexical rebuild (structural release) | 4.5×10¹³ postings ≈ 1.25×10⁴ vCPU-h ≈ $560 | E5 | `39_G5` §1.4 |
| Stats generation (daily) | 4×10⁹–3×10¹⁰ terms; storing df ≥ 2 only, ≈ 24 B/entry → 50–360 GB | E5 (Heaps-law extrapolation from F3's ClueWeb vocabularies) | D9 |

**What the numbers say.**
- The lexical index is ≈ 30% of serving RAM, and T0 positions alone are ≈ 1.9% of list cost. RAM per posting is the cost lever, and decode CPU is the cheaper resource.
- The tail tier's constraint is reads per query, not bytes: page layout and impact prefixes matter more there than the codec.
- Building is cheap. The build constraint is latency (an L0 within the 60 s publish budget), and the lexical part takes about a second.

---

## 2. Interfaces (contracts produced and consumed)

**Produced (provisional ids; the coordinator assigns final ids):**

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-G1-01** | `AnalyzerDefinition` | G1 → E2 (`lexical` column), H1/H2 (query analysis), F5 (entity name/alias FTS, RK-028), K1 | `analyzer_id = H(normaliser version, segmentation rules + dictionaries, CJK bigram rule, identifier rule, code profile, field map, Unicode version)`; per-script profiles; deterministic (byte-identical tokens on every host); named in every release manifest |
| **CT-G1-02** | `lexical` column schema (E2 derived column, owner G1) | E2 G-CPU node → G5 builders, the lexical gate, K1 audits | per `(doc_key, obs_id)`: `{analyzer_id, fields[{field, length}], local_dict[term], tokens[(field, local_term_id)] (order = positions), bag_digest, rare_terms (df_global ≤ D_rare at the current stats gen; for the gate)}`; deterministic; blocking for the lexical view |
| **CT-G1-03** | `LexicalView` segment artifact + readiness (extends CT-G5-01 / CT-066 readiness) | G5 build (G1 format) → replicas, G5 P3/P4, E5 purge verification | per segment: `{segment_id, analyzer_id, scoring_layout_version (field weights v_s, tf′ cap, norm encoding), families {text, nav?}, dictionary (+ sparse index), postings (128-blocks; T2: 4 KiB pages + page summaries), positions? (T0), norms ref, impact prefixes? (T2 long lists), per-term exact df, checksum}`; no byte depends on `CollectionStats` |
| **CT-G1-04** | `LexicalQuery` (the lexical part of CT-H2-2's "query representation") | H2 (built with CT-G1-01 and CT-G1-08) → shard service | `{analyzer_id, stats_gen, scoring_version (k1, b), terms[{term, family ∈ text\|nav, role ∈ should\|must\|must_not, phrase_group?, w (u16 fixed point = IDF × query weight)}], avg_len per family (fixed point), mode ∈ doc \| passage_window(T0), heaps[{k, filter handle (CT-G4-02), variant id}], cost_cap{postings, pages} \| none}`; the shard refuses an `analyzer_id` or `stats_gen` that R's manifest does not name (`BAD_QUERY`) |
| **CT-G1-05** | `LexicalCandidates` (fills H3's `CandidateList`, CT-H3-01) | shard → H2/H3 | items `{doc_key, score (u32 fixed point), segment_id, best_window? (passage mode), phrase_verified: bool}`; `scores_comparable = release_global` for doc mode and `within_tier` for passage mode; coverage `{exact: bool, early_terminated, postings_decoded, pages_read, segments}` |
| **CT-G1-06** | `ScoreOrdinals` (completion, C1) | shard (internal, same RPC) → H3 D3 | BM25 for a given local candidate set; RAM tiers exact; T2 exact within the shard's page budget, otherwise `{score_bound}` from page summaries, flagged (CF-G1-3) |
| **CT-G1-07** | `LexicalGate` definition (E2 gated reuse) | G1 → E2 (binding `CARRIED`), G5 (re-insert rule input), K2 | `{gate_version, D_rare, ε, nav_change_rule, carry_age_max{T0 24 h, T1 7 d, T2 = the tier's refresh ceiling}, reference = the indexed version}`; decides whether a new row version's lexical view key equals the indexed one |
| **CT-G1-08** | `TermStatsLookup` (serving form of CT-G5-05) | G5 stats build → stats service (term-sharded KV) → H1/H2 | per `stats_gen`: `term → {df_global, df_t0, df_t1, df_t2}`; absent ⇒ df = 1 (G5 D10); `N`, `avg_len` per family in the manifest component; brokers cache hot terms |

**Consumed:**
- CT-066 / CT-G5-01 (manifest, segment refs, overlays: deletions and doc→obs at R); CT-G5-02 (shard map); **CT-G5-05** (`CollectionStats@gen`, consumed by the stats service and the manifest rather than by every shard: CF-G1-2); CT-G5-06 (the tier-routing summary uses `df_tier` from CT-G1-08).
- CT-G4-02 `FilterOrdinalSet` (intervals, materialised set, residual, `lead_hint`); G4's sort-key ordinals (D1).
- CT-071 deny set at E (probed before heap insertion); CT-065 read-set token (validated per shard call).
- CT-H2-2 (shard query RPC: statuses, coverage, cost cap, dequeue drops); CT-H2-1 ExecContext.
- CT-109 `ContentDocument` text projections (`21_D1`), CT-I5-02 code symbols (`49_I5`), D2 metadata (language and script, for the analyser profile).
- E2's binding and gated-reuse machinery (`25_E2` D3 bindings and "gated reuse", `CARRIED` with `carried_from`), and D3's change classes (`23_D3` D2).

---

## 3. Data model

```
LexicalView (per segment; immutable; CT-G1-03)
  segment_id, analyzer_id, scoring_layout_version, ordinal range [0, n), sort_key_policy_version (G4)
  families:
    text: dictionary_text, postings_text
    nav:  dictionary_nav, postings_nav                   -- T0 only
  dictionary (per family): front-coded, sorted by term bytes
     entry: term → {df (exact, this segment), list_ref | inline_list (df small), max_pair_set (whole list),
                    page_dir_ref (T2), impact_prefix_ref? (T2, long lists)}
     T0/T1: fully resident; T2: sparse index (every 64th key) + long-list entries resident; blocks on NVMe
  postings (per term, ordinal-ascending; DAAT):
     128-posting blocks: ordinal gaps → min(Elias–Fano, bit-packed) chosen per block; tf′ → bit-packed (patched)
     block header: first_ord, last_ord, Pareto{(tf′, norm)} ≤ 4 pairs, byte length
     T0/T1: block headers in a resident skip array; T2: 4 KiB pages of ~16 blocks; page summary in RAM:
            {first_ord, last_ord, Pareto{(tf′, norm)}, page_no}
  positions (T0 only): per posting, word positions (gap-coded per doc), in blocks aligned to the postings blocks
  impact_prefix (T2 lists > 64 pages per segment): the top M postings by partial impact w(tf′, norm) (ordinal-sorted)
                 + residual Pareto{(tf′, norm)} over the remainder (the certificate input)
  norms: one byte per ordinal per family (log-scale length code), in the segment's per-doc columns

Folded term frequency (simple BM25F, F6):   tf′(d, t) = min(255, Σ_s v_s · tf_s(d, t))   (v_s integer weights)
Folded length:                               len′(d)   = Σ_s v_s · len_s(d)   → norm byte = code(len′)
Score (per query, integer fixed point):      s(d) = Σ_t w_t · ⌊ tf′(k1+1) · 2^16 / (tf′ + k1(1 − b + b · len′/avg_len′)) ⌋ >> 16
Block upper bound:                           UB_t(B) = w_t · max_{(tf′, norm) ∈ Pareto(B)} f(tf′, len(norm))   (rounded up)

lexical column (CT-G1-02; per row version)
  analyzer_id, fields[{field, length}], local_dict, tokens[(field, local_id)], bag_digest, rare_terms[]

LexicalQuery / LexicalCandidates: as CT-G1-04 / CT-G1-05
TermStats@gen (CT-G1-08): term → (df_global, df_t0, df_t1, df_t2); N, avg_len′ per family
```

**Identity and determinism rules.**
- Ordinals are G4's (`sort_key = rev_host ‖ path ‖ doc_key`), per segment, shared by every view. Results carry `doc_key`, and ties break on `doc_key`, never on an ordinal (`37_G3` §3; `38_G4` D1).
- `segment_id` covers `analyzer_id` and `scoring_layout_version` (via G5's `build_def` digest), so a change to either is a new segment, never an in-place edit.
- Nothing in a `LexicalView` depends on `stats_gen` (INV-G1-b). k1, b and the avg lengths live in the query. The field weights `v_s` and the tf′ cap are layout constants, so changing them is a structural release.

---

## 4. Findings (research)

### F1 — Exa's disclosed BM25 engine (2025): rare-term-first candidates, WAND-inspired pruning, frequency-grouped varint postings, whole-list access

**Claim:** Exa's BM25 index is an in-memory inverted list. It selects candidates from the rarest (highest-IDF) query terms, prunes "inspired by the WAND top-k retrieval algorithm", and returns "1000s of top results" at "sub-500ms".
- **Layout:** postings are grouped by term frequency (1–15) and doc-id deltas are variable-length (average "from 4 bytes to 1.3 bytes"). zstd is applied to "very large postings list", all lists are flattened into one buffer with (offset, len) pointers, and singleton tokens are special-cased.
- **Access:** "Our query algorithm always accesses the postings list, never parts of it".
- **Size:** memory was "over 1.8TB per 1 billion indexed documents" before a cut of more than 50%, and mean latency fell 10%.

**Status:** VERIFIED (re-fetch; confirms `04_A4` F5)
**Evidence class:** E1 (published 2025-05-05, `datePublished` in page metadata)
**Evidence:** `https://exa.ai/blog/bm25-optimization` (HTTP 200, 116,156 bytes).
**Retrieved:** 2026-11-30T01:51:21Z
**Implication for the spec:** Exa's ≈ 0.9 KB/doc after the cut is the same order as our 990 B/doc for T1/T2. That is a cross-check, not a target. Frequency grouping breaks the doc-id order *across* groups, so it suits whole-list streaming in RAM. It does not support `advance(target)`, block skipping, filter-led evaluation or NVMe page reads, all of which our design needs (G4 D6; T2 on NVMe, Q-38). Lens only (Q-5).
**Outline delta:** CONFIRMS `01_A7` F21 and `04_A4` F5. Rare-term-first is exact only with valid upper bounds (DI-120).

### F2 — Lucene's postings format: 128-integer packed blocks, per-block skip data carrying "competitive" (freq, norm) impacts, singleton doc ids in the dictionary

**Claim:** Lucene 9.9's format encodes postings "in packed integer blocks", with the block size "fixed (currently 128)", the remainder as VInt blocks, and 128 also "the skip interval used to accelerate DocIdSetIterator.advance(int)". Each skip datum carries `CompetitiveFreqDelta, CompetitiveNormDelta` pairs "used to safely skip score calculation for uncompetitive documents". "SingletonDocID is an optimization when a term only appears in one document … the single document ID is written to the term dictionary." `Impact(int freq, long norm)` is the pair type.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/codecs/lucene99/Lucene99PostingsFormat.html`; `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/index/Impact.html`. Lucene 9.3's changelog adds "LUCENE-10480: Implement Block-Max-Maxscore scorer for 2 clauses disjunction" (`https://lucene.apache.org/core/9_11_0/changes/Changes.html`).
**Retrieved:** 2026-11-30T01:51:21Z; changes 2026-11-30T01:54:16Z
**Implication for the spec:** Storing (freq, norm) pairs instead of a max *score* is the production pattern that keeps block maxima valid when similarity parameters or statistics change. D4 adopts it, because our statistics rotate daily (G5 D10). 128-entry blocks match G4's assumed block granularity. Singleton inlining generalises to D6's "inline short lists in dictionary blocks".
**Outline delta:** EXTENDS DI-120 (safe bounds); CONFIRMS `38_G4` OQ-G4-2's assumed block shape.

### F3 — Measured compression on web collections: Elias–Fano-family docids at ≈ 5 bits vs ≈ 9 for varint, at equal sequential decode speed; 1.45–1.72 B per (docid, tf) posting with SIMD packing

**Claim:** On ClueWeb09 (URL-ordered docids, lists > 4,096 postings, 94% of postings), the measurements are:

| Codec | Bits per docid | ns per decoded integer |
|---|---|---|
| VByte | 9.20 | 1.09 |
| PEF | 4.99 | 1.10 |
| BIC | 4.43 | 6.31 |
| Opt-PFor | 5.46 | 1.79 |
| Roaring | 9.78 | — |

- **AND queries** average 12.5 ms (VByte) and 13.5 ms (PEF). The survey finds BIC "the most effective" and PEF "close second", both "very close to the entropy of gaps".
- **PISA's reference indexes (SIMD-BP128):**
  - ClueWeb09-B, graph-bisection order: 7.96 bits per docid + 3.63 bits per frequency (50,220,110 docs, 87,896,391 terms, 14,996,638,171 postings).
  - ClueWeb12-B, crawl order: 9.22 + 4.52 bits (52,343,021 docs, 133,248,235 terms).
- SIMD-BP128 "saves up to 2 bits per integer" over earlier vectorised schemes and is "nearly twice as fast".

**Status:** VERIFIED (survey and PISA full text read; Lemire–Boytsov abstract read)
**Evidence class:** E4 (papers with measurements)
**Evidence:** Pibiri & Venturini, "Techniques for Inverted Index Compression" (ACM CSUR 2020): `https://arxiv.org/abs/1908.10598`, full text `https://ar5iv.labs.arxiv.org/html/1908.10598` (Tables 10, 11, 12, 13). Mallia, Siedlaczek, Mackenzie, Suel, "PISA" (OSIRRC 2019): `https://ceur-ws.org/Vol-2409/docker08.pdf` (Tables 2, 4, 5). Lemire & Boytsov: `https://arxiv.org/abs/1209.2137`.
**Retrieved:** 2026-11-30T01:51:22Z (abstracts); 2026-11-30T01:51:57Z (survey full text); 2026-11-30T01:51:59Z (PISA)
**Implication for the spec:** B2's 2.0 B/posting (with tf) is above every measured web point, so it is a safe sizing value. An Elias–Fano-style docid encoding roughly halves docid bits against varint at the same sequential decode cost, which suits a RAM-bound fleet. Per-block choice (D2) keeps the SIMD-friendly packed path where gaps are uniform. Our vocabulary is multilingual and unstemmed, larger than ClueWeb's 8.8×10⁷ terms per 5×10⁷ docs, so dictionary overhead must be measured, not assumed.
**Outline delta:** CONFIRMS `13_B2` `bytes_per_posting` as conservative; EXTENDS it with an expected range (REQ-G1-03).

### F4 — Dynamic pruning: rank-safe families, MaxScore for large k and long queries, VBMW for small k, and the cost of not pruning

**Claim:**
- **Supported algorithms:** PISA supports "MaxScore and WAND, and their Block-Max counterparts, Block-Max MaxScore (BMM) and Block-Max WAND (BMW)", plus variable-block variants (VBMW). Upper-bound metadata is stored "per postings list (for … WAND and MaxScore), or for each fixed-sized block (for the Block-Max variants)".
- **Rank safety:** its runs are "rank-safe, disjunctive, top-k … all of the disjunctive index traversal algorithms result in the same top-k set".
- **Which is fastest:** "MaxScore has been shown to outperform other algorithms for large values of k". Mackenzie, Trotman and Lin add that VBMW is generally regarded as the state of the art, but "MaxScore is a better choice for larger values of k" and for long queries; on learned weights MaxScore clearly beats the WAND-based methods because it avoids expensive sorting.
- **Without pruning:** the survey's exhaustive OR over ClueWeb09 averages ≈ 157 ms per query (VByte) and ≈ 208 ms (PEF).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** PISA (F3 URL, §3); `https://ar5iv.labs.arxiv.org/html/2110.11540` (§3.2, §4.1); Pibiri–Venturini Table 13. `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/WANDScorer.html` returned **HTTP 404** (INACCESSIBLE; not relied on).
**Retrieved:** 2026-11-30T01:51:59Z; 2026-11-30T01:51:58Z; 2026-11-30T01:51:57Z; WANDScorer 2026-11-30T01:52:01Z
**Implication for the spec:**
- Our long agent queries and k_s of 12–43 favour the MaxScore family. Block-max variants are needed because whole-list maxima are loose on web lists.
- Rank safety is a property of the bounds and the threshold rule, not of the algorithm name. D5 states the exact conditions.
- Exhaustive evaluation at our shard sizes would be ~20× over the CPU budget.

**Outline delta:** CONFIRMS DI-120; EXTENDS `39_G5` A-G1-3 (exactness conditions).

### F5 — BM25: the non-negative IDF form, and two published default parameter pairs

**Claim:**
- **Lucene:** `BM25Similarity` defaults to k1 = 1.2, b = 0.75. Its IDF is "Implemented as log(1 + (docCount − docFreq + 0.5)/(docFreq + 0.5))", and its average field length is "sumTotalTermFreq / docCount".
- **PISA:** uses IDF = log((N − f_t + 0.5)/(f_t + 0.5)) with k1 = 0.9, b = 0.4 "as described by Trotman et al.".
- **Mackenzie et al.:** tune k1 = 0.82, b = 0.68 on MS MARCO.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/similarities/BM25Similarity.html`; PISA (§3.1, eq. 1–3); `https://ar5iv.labs.arxiv.org/html/2110.11540` §3.1.
**Retrieved:** 2026-11-30T01:51:21Z; 2026-11-30T01:51:59Z; 2026-11-30T01:51:58Z
**Implication for the spec:** Use the log(1 + …) form, which is never negative, so every term contributes ≥ 0 and upper bounds compose by addition. k1 and b are per-slice tuned scalars, and fitting them is tuning under Q-38 (HD-9). The starting bracket is (0.9, 0.4)–(1.2, 0.75).
**Outline delta:** NEW (scoring version).

### F6 — BM25F: combine streams before saturation; the simple form is a weighted tf with a weighted length, and needs additive norms

**Claim:**
- **Order of combination:** for multiple streams, Robertson and Zaragoza argue for combining evidence "first streams, then terms", applying the saturation function to each term's total evidence across streams.
- **Simple form:** "the simplest extension … is to calculate a weighted variant of the total term frequency" with "a similarly weighted variant of the total document length" (eq. 3.16–3.18).
- **Stream-specific b:** the version with per-stream b divides each stream's tf by B_s, which depends on avsl_s (eq. 3.19–3.21).
- **Lucene:** `CombinedFieldQuery` "pretends there is a synthetic combined field". It requires "the norm of the combined field is the sum of norms for each individual field" and implements "BM25F's simple formula".

**Status:** VERIFIED
**Evidence class:** E4 (review; OSS docs)
**Evidence:** `https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf` (FnTIR 3(4) 2009, §3.6); `https://lucene.apache.org/core/9_11_0/sandbox/org/apache/lucene/sandbox/search/CombinedFieldQuery.html`.
**Retrieved:** 2026-11-30T01:53:41Z; 2026-11-30T01:51:21Z
**Implication for the spec:** The simple form can be **folded at index time** into one tf′ and one length per term per document, so BM25F costs one posting list per term, like plain BM25, and block-max works unchanged (D3). The stream-specific-b form needs per-stream lengths and average lengths at query time, which means per-stream postings; we decline it at C0. Field weights become layout constants (a structural release to change).
**Outline delta:** NEW (resolves H3's "title/URL/anchor boosted" for QC-01 without per-field lists in every tier).

### F7 — Engines expose the local-vs-global statistics choice explicitly

**Claim:** Elasticsearch's `search_type` is either `query_then_fetch` ("scored using local term and document frequencies for the shard … usually faster but less accurate") or `dfs_query_then_fetch` ("scored using global term and document frequencies across all shards … usually slower but more accurate").
**Status:** VERIFIED. An earlier URL (`…/rest-apis/search-api`) returned 404 and is not relied on.
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-search`.
**Retrieved:** 2026-11-30T01:52:01Z
**Implication for the spec:** Global statistics per query (a stats round trip) are a known accuracy-for-latency trade. Our variant precomputes them daily and ships term weights in the request, so it costs no extra round trip and is the same for every shard (D9, conforming with G5 D10).
**Outline delta:** CONFIRMS `39_G5` D10's motivation.

### F8 — Document-partitioned shards with random document subsets, replicated pools, near-linear speedup

**Claim:** Google (2003) divided the index "into pieces (index shards)", each holding a random subset of documents and served by its own pool of machines. Because shards do not communicate, the speedup is "nearly linear", and adding shards absorbs index growth.
**Status:** VERIFIED
**Evidence class:** E4 (engineering paper; IEEE Micro, March–April 2003)
**Evidence:** `https://static.googleusercontent.com/media/research.google.com/en//archive/googlecluster-ieee.pdf`.
**Retrieved:** 2026-11-30T01:52:01Z
**Implication for the spec:** This is the pattern G5 D4 already adopted: hash-random placement, replicas per shard, no inter-shard communication. For G1 the point is that term-partitioned designs are the exception. Our co-located vector and filter views and per-shard filter exactness need document partitioning (D13).
**Outline delta:** CONFIRMS `39_G5` D4, `37_G3` D4.

### F9 — Doc-id reordering helps compression but is the costliest indexing step

**Claim:**
- **Gain:** recursive graph bisection gives "a significant improvement of the compression rate of graph and indexes over existing heuristics" (Dhulipala et al.).
- **Cost:** in PISA, reordering ClueWeb09-B took 10:28:30 of a 20:22:12 build ("usually the most expensive step"), and ClueWeb12 reordering was skipped because "memory consumption … was high".
- **URL order:** the survey's codec table uses docids assigned "according to the lexicographic order of their URLs".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/abs/1602.08820` (abstract); PISA (Table 4, §3.3); Pibiri–Venturini §6.
**Retrieved:** 2026-11-30T01:51:58Z; 2026-11-30T01:51:59Z; 2026-11-30T01:51:57Z
**Implication for the spec:** G4's URL sort-key order (D1) is the standard cheap reordering and the basis of the measured codec numbers in F3. Bisection would compress further, but it destroys G4's domain intervals and costs about half of build time per base segment. We decline it (D1), and `38_G4` F4 reached the same conclusion.
**Outline delta:** CONFIRMS `38_G4` D1 and F4.

### F10 — Learned sparse retrieval: effective, but it breaks DAAT pruning; inference-free variants exist off the shelf

**Claim:**
- **SPLADE** learns sparse expansions "competitive … with respect to state-of-the-art dense and sparse methods" (Formal et al., SIGIR 2021).
- **Speed (Mackenzie, Trotman, Lin), MS MARCO passages, k = 1,000, PISA MaxScore:**

| Model | RR@10 | Latency | Index size |
|---|---|---|---|
| BM25 | 0.187 | 8.3 ms | 739 MB |
| SPLADEv2 | 0.369 | 220.3 ms | 4,326 MB |

  - On Lucene the slowdown is "∼50×". WAND and BMW on SPLADEv2 were slower than exhaustive (619/681 ms vs 553 ms).
  - Approximate score-at-a-time brings SPLADEv2 to 15.3 ms at RR@10 0.324.
- **BMP** (Mallia et al. 2024) is a block-filtering pruning strategy built for learned sparse indexes.
- **Inference-free models:** an OpenSearch model card describes one that "encodes the documents to 30522 dimensional sparse vectors. For queries, it just use a tokenizer and a weight look-up table". The card lists English.

**Status:** VERIFIED (abstracts and full text as cited)
**Evidence class:** E4
**Evidence:** `https://arxiv.org/abs/2107.05720`; `https://arxiv.org/abs/2110.11540` + `https://ar5iv.labs.arxiv.org/html/2110.11540` (Table 1, §4.1); `https://arxiv.org/abs/2405.01117`; `https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill`; `https://docs.opensearch.org/latest/vector-search/ai-search/neural-sparse-search/`.
**Retrieved:** 2026-11-30T01:51:22Z; 2026-11-30T01:51:58Z; 2026-11-30T01:53:41Z; 2026-11-30T01:53:40Z; 2026-11-30T01:52:00Z
**Implication for the spec:** Learned sparse retrieval is a quality option with a 6× index size and a ≥ 25× CPU cost under exact DAAT at these measurements. The inference-free variant removes query-side GPU cost but keeps the index growth and is English-only (Q-31). Our hybrid already has dense retrieval for vocabulary mismatch. Hence C2, T0-only, gated (D12).
**Outline delta:** NEW (ledger "learned sparse retrieval as an option").

### F11 — Text segmentation: UAX #29 is the default, dictionary segmentation is needed for some scripts; CJK bigrams and delimiter catenation are standard tools

**Claim:**
- **UAX #29 (Revision 49)** defines default word boundaries and states that "reliable detection of word boundaries in languages such as Thai, Lao, Chinese, or Japanese requires the use of dictionary lookup or other mechanisms".
- **CJK bigrams:** Lucene's `CJKBigramFilter` "Forms bigrams of CJK terms".
- **Delimiter handling:** `WordDelimiterGraphFilter` splits on delimiters, case and letter–number transitions ("SD500" → "SD", "500"). Its CATENATE options produce whole forms at the same position ("PowerShot" → "Power", "Shot", "PowerShot") and keep "a correct token graph so that e.g. PhraseQuery can work".

**Status:** VERIFIED
**Evidence class:** E4 (standard; OSS docs)
**Evidence:** `https://www.unicode.org/reports/tr29/`; `https://lucene.apache.org/core/9_11_0/analysis/common/org/apache/lucene/analysis/cjk/CJKBigramFilter.html`; `https://lucene.apache.org/core/9_11_0/analysis/common/org/apache/lucene/analysis/miscellaneous/WordDelimiterGraphFilter.html`.
**Retrieved:** 2026-11-30T01:51:22Z; 2026-11-30T01:52:01Z; 2026-11-30T01:52:02Z
**Implication for the spec:** One analyser can serve every script: UAX #29, CJK bigrams at C0, and dictionary segmentation for Thai, Lao and similar scripts at C1. Exact identifiers become single tokens through catenation, so identifier search works without positions in T1/T2 (D7, D11).
**Outline delta:** CONFIRMS `12_B4` F10 / `49_I5` D5 (code-aware splitting plus whole identifiers).

### F12 — Sources attempted and not available

**Claim:** Three sources were attempted and could not be read:
- the Stanford IR book pages on champion lists and tiered indexes (`https://nlp.stanford.edu/IR-book/html/htmledition/champion-lists-1.html`, `…/tiered-indexes-1.html`): `curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL`, and WebFetch "Socket is closed";
- Lucene `WANDScorer` javadoc: HTTP 404;
- the first Elasticsearch search-API URL: HTTP 404.

**Status:** INACCESSIBLE
**Evidence class:** —
**Evidence:** as above.
**Retrieved:** 2026-11-30T01:59:01Z–01:59:10Z (IR book); 2026-11-30T01:52:01Z (Lucene); 2026-11-30T01:51:22Z (ES)
**Implication for the spec:** The impact-prefix certification in D6 is labelled **E5 (our analysis)**. It is not presented as a cited technique, though its shape is the classic champion-list idea.
**Outline delta:** none.

---

## 5. Design: the lexical index on one page

```
                         H2 (once per execution)
  query text ─▶ analyse with CT-G1-01 @ R.analyzer_id ─▶ TermStatsLookup @ R.stats_gen (CT-G1-08, cached)
            ─▶ LexicalQuery {terms, roles, w_t = IDF·qw (u16), k1, b, avg_len′, heaps, filter handle, mode}
                                     │ scatter (CT-H2-2), one RPC per shard, shared with vector/filter views
   ┌─────────────────────────────────┼──────────────────────────────────────────────────────────────┐
   │ T0 shard (RAM)                   │ T1 shard (RAM)                │ T2 shard (postings on NVMe)     │
   │ text + nav families, positions   │ text family, no positions     │ text family, 4 KiB pages,       │
   │ 128-blocks + skip array in RAM   │ 128-blocks + skip array       │ page summaries in RAM, short    │
   │ phrase, passage-window modes     │ phrase = conjunctive + verify │ lists inline in dictionary      │
   │                                  │                               │ blocks, impact prefixes         │
   └──────────────┬──────────────────┴───────────────┬───────────────┴──────────────┬─────────────────┘
                  ▼ per segment set at R (base + L2/L1/L0), one shared θ per heap, ordinals in URL order
      FilterOrdinalSet (G4) ─▶ lead = filter (m ≤ L) | terms (block-max MaxScore)
      candidate ─▶ deletion overlay@R ─▶ residual filter (forward columns) ─▶ deny set (CT-071) ─▶ heap(s)
      skip block/page iff Σ UB < θ (strict); UB from Pareto (tf′, norm) under this query's k1, b, avg_len′
                  ▼
      LexicalCandidates {doc_key, score u32, best_window?, coverage{exact, pages_read}} ─▶ H3 merge-by-score

  write path:  content_doc ─▶ E2 G-CPU: lexical column (CT-G1-02) ─▶ LexicalGate (CT-G1-07): carry | re-insert
               G5 builder (per release, per shard): invert tokens → L0 LexicalView (CT-G1-03) → merges (G5 D9)
```

**In one paragraph.** The lexical index is a document-ordered inverted index per segment, laid out in URL order, with BM25F folded into one list per term. It stores frequencies and length codes, never scores. Each query carries its own term weights, computed from one daily global statistics generation. Block-max MaxScore with stats-independent bounds keeps every shard's top-k exact and identical across replicas. Head and torso tiers keep postings in RAM; the head adds positions for phrases. The tail keeps postings on NVMe in pages that RAM summaries let us skip. Short lists come back in one read, and common terms use certified impact prefixes. Filters either lead the iteration or prune blocks by ordinal interval. Documents enter as per-release L0 segments built from a stored analysis column, and a gate decides when a refreshed page's terms have changed enough to re-index.

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 Why BM25 still earns its place, and what that implies for the analyser

**Mechanism.**
- In this hybrid, the lexical generator is the **literal-precision** generator. It finds rare identifiers, names, error strings, exact titles and phrases that dense retrieval under-ranks (`12_B4` F4, QC-02/05/09; `42_H3` F-family: lexical is robust out of domain).
- Vocabulary mismatch and paraphrase are dense retrieval's job.
- That division sets the analyser:
  - **no stemming:** stemming buys recall that dense already provides, and costs exactness on identifiers;
  - **stopwords kept**, so exact titles ("The Who") and phrases work; block-max makes their long lists cheap to skip (low IDF, tight bounds);
  - **identifiers kept whole and split**, so `gpt-4o-mini`, `CVE-2026-1234` and `UA599` each match as one token (F11);
  - **a code profile** that splits camelCase, snake_case and dotted paths while keeping the whole, keeps version strings whole, and adds a `code_symbols` stream from CT-I5-02 (`49_I5` D5).

**Invariant.** INV-G1-c: one analyser definition (CT-G1-01) for documents and queries, named in the manifest. The `lexical` column and the query analysis must match `analyzer_id`, or the shard returns `BAD_QUERY`.
**Decision.** D7.

### 6.2 Storing frequencies, not scores: why the index is statistics-independent

**Mechanism.**
- G5 rotates the global statistics daily (`39_G5` D10), and k1, b are tuned per slice (F5).
- If postings or block maxima stored scores, every rotation or tuning step would invalidate them. A rotation would then mean a rebuild, and a stale maximum would be **unsafe**: it would skip documents that now score higher.
- We store tf′ (folded BM25F frequency, capped at 255) per posting, one length byte per document per family, and per block the **Pareto set** of (tf′, norm) pairs. BM25's per-term contribution is monotone increasing in tf′ and decreasing in length, so a block's maximum under any (k1, b, avg_len′) is attained at one of its Pareto pairs (F2's competitive impacts).
- The query computes UB_t(B) = w_t · max over those pairs, rounded up in the same fixed-point arithmetic as the exact score. The bound is valid by construction for every stats generation and scoring version.

**Invariant.** INV-G1-b: no lexical byte depends on a `stats_gen` or on (k1, b). Rotation and tuning never rebuild, and the bounds stay safe.
**Decision.** D3, D4.

### 6.3 Rank safety: the exact conditions (DI-120)

**Mechanism.** A shard's lexical top-k_s is exact, equal to exhaustive evaluation, when all of the following hold:
1. **Valid bounds.** Every UB is ≥ the exact integer contribution of any posting it covers, computed with the same rounding (§6.2). Whole-list bounds come from the dictionary's list-level Pareto set; block and page bounds come from headers and summaries; the impact-prefix residual bound covers postings outside the prefix (§6.4).
2. **An eligible-only threshold.** θ is the k-th best score among documents that pass the hard filters (G4), are live in R's deletion overlay, and are not in the deny set at E. A document failing any of those never enters a heap, so it cannot raise θ and hide an eligible document. The deny probe runs only when a candidate's score reaches θ, a few hundred times per shard-query.
3. **A strict skip with doc_key ties.** Ties break on `doc_key` (G3 D9), which is unrelated to ordinal order. A candidate whose bound *equals* θ can still win a tie, so we skip only when `Σ UB < θ`.
4. **One θ per heap across the shard's segments.** All segments of the shard at R (base, L2, L1, L0) feed the same heaps. The final heap content is independent of segment order under rule 3, so the response is deterministic.
5. **Multiple heaps** (H3 §6.5). A block may be skipped only if `Σ UB < θ_h` for every heap h whose filter can admit an ordinal in the block. The default is the minimum θ over all heaps, as H3 asked. A refinement checks heap h's domain intervals against the block's `[first_ord, last_ord]`.
6. **Identical inputs everywhere.** The term weights, avg lengths, k1, b and `stats_gen` come from the request (D9). Integer arithmetic makes replicas and ISAs agree bit for bit.
7. **Declared exceptions only.** A plan's explicit `cost_cap` (CT-H2-2) stops after a deterministic number of postings or pages. Coverage then reports `exact = false, early_terminated`, and the result is still deterministic. Wall-clock time never truncates lexical work; lateness is handled by H2's hedge or partial results (`37_G3` D9).

**Algorithm.** Block-max MaxScore partitions the terms into *essential* and *non-essential* sets by cumulative list-level UB against θ:
- it iterates the essential lists in ordinal order;
- for each candidate it adds non-essential contributions in descending UB order, probing with `advance` only while the partial score plus the remaining block bounds can still reach θ;
- whole runs of blocks where the essential bounds cannot reach θ are skipped.

For queries of ≤ 3 terms, BMW is a measured alternative (F4: VBMW wins at small k and short queries).

**Invariant.** INV-G1-a: the lexical generator's top-k_s per shard is exactly the exhaustive top-k_s over eligible documents of R under the query's weights, unless coverage declares `exact = false`.
**Decision.** D5.

### 6.4 The tail tier: postings on NVMe without losing exactness or the deadline

**Mechanism.**
- **Pages.** Each T2 list per segment is stored as 4 KiB pages of ≈ 16 blocks (≈ 2,048 postings at 2.0 B). RAM keeps one **page summary** per page: first and last ordinal plus the page's (tf′, norm) Pareto pairs, ≈ 6 B. The I/O unit is the page, so finer metadata in RAM would not save reads. It would only save decode, which the in-page block headers already provide.
- **Short lists inline.** A list of ≤ one page in a segment is stored inside its dictionary block. A RAM sparse index (every 64th key) locates the block, and one read returns the term's entry *and* its postings. A rare term therefore costs one read per base segment (≈ 20).
- **Long lists.** Their dictionary entries and page directories are resident (≈ 0.6 B/doc). Essential-list traversal reads pages whose summary bounds can reach θ. Probes for non-essential terms read a page only when the candidate's partial score plus that page's bound reaches θ. Probes are batched per candidate wave, so the device sees high queue depth.
- **Impact prefixes (E5; F12 for the unread textbook).** For lists longer than 64 pages per segment, the builder stores a prefix: the top M postings by partial impact w(tf′, len) under the layout's reference (k1, b, avg_len′). M = max(2,048, 1% of the list), kept ordinal-sorted. The remainder gets a residual Pareto set.
  - **Pass 1** runs MaxScore over the prefixes only. For any document, each term's unseen contribution is bounded by the residual bound, the maximum over the residual Pareto pairs under the *query's* parameters.
  - **Certification:** if θ after pass 1 is ≥ Σ_t (residual bound of t), no document outside all prefixes can enter the top-k. Documents seen in some prefixes but not others are completed by `advance` probes into the full lists, a few pages each.
  - **Fallback:** if certification fails, the shard continues with full traversal, still exact.
  - **Correctness:** it rests only on the bounds being valid under the query's parameters, and they are, because the residual set stores (tf′, norm) pairs. The choice of prefix affects efficiency, never correctness.
- **Budget.** The §1.4 model gives 20–80 reads for queries with a rare literal, 100–400 for mixed queries, and 100–600 for common-only queries with prefixes. Sizing uses 250 reads. A T2 node at the design peak (≈ 2,080 shard-queries/s) then uses ≈ 19% of its 3.2×10⁶ IOPS, and ≤ 42% at 600 reads.
- **Routing keeps T2 off the critical path where it adds little.**
  - Lite queries T2 only on under-fill or a rare literal (`41_H2` §5.4, using `df_tier` from CT-G1-08).
  - Auto touches T2 on 70% of executions (`tier_touch_t2`).

**Invariant.** B2 D4's "residence changes latency, never recall": T2 answers are exact like T0's (INV-G1-a). The cost cap is the only declared exception.
**Decision.** D6. (CF-G1-4: reads 64 → 250; CF-G1-6: "block-max data in RAM" becomes page-level summaries in RAM.)

### 6.5 BM25F folded at index time, and the two families

**Mechanism.**
- **`text`:** for each document and term, tf′ = Σ_s v_s · tf_s over the streams body (main projection), title, URL tokens, code symbols (code docs) and anchor text (C1), and len′ = Σ_s v_s · len_s (F6's simple form). This yields one list per term, the same cost as plain BM25.
- **Weights:** v_s are small integers (PROPOSED body 1, title 3, URL 2, code symbols 2, anchor 2 at C1). They are layout constants, tuned only through a structural release and K1 gates.
- **`nav`:** title + URL + host tokens, in T0 only (≈ 15 extra postings/doc). It gives QC-01 a field-restricted score ("is this the site?") without competing with body text. Navigational targets are head documents by value (D3 tiering), so restricting `nav` to T0 saves T1 RAM, where the shard has only 17.7 GB of slack (§1.1).
- **Anchor text is C1.** It is an aggregate over *other* documents' links (D3 `link_features`), so it changes without the document changing. It is refreshed at base compaction (G5 D9), not per release, so it cannot cause re-insert storms. Its gain is measured on QC-01 first.

**Invariant.** INV-11: every stream of a document comes from the same `(doc_key, obs_id)` row (or the carried one, §6.6).
**Decision.** D3.

### 6.6 The lexical gate: following cosmetic changes that matter (CF-077 / OQ-122)

**Mechanism.**
- **Change classes:** D3 classifies each refresh as identical, cosmetic (Simhash Hamming ≤ 3) or material, against the URL's previous version (`23_D3` D2).
- **Vectors:** they follow *material* changes only (INV-24).
- **The problem:** if lexical also followed material changes only, Search would match old words until a material change arrives, and drift could accumulate across many cosmetic steps (CF-D3-2).
- **The opposite cost:** following every cosmetic change re-inserts ≈ 26,771 docs/s with all their views (vector codes copied), +10.1 TB/day (`39_G5` §1.2).
- **The gate** (CT-G1-07) compares the new `lexical` column with the **indexed** version, the reference rather than the previous observation, as G2's embedding gate does. It CARRIES the indexed lexical entry unless:
  - (a) any **added** term has df_global ≤ D_rare (PROPOSED 10⁻⁶ N): a new identifier, price, version or name;
  - (b) any `nav` stream (title, URL) changed;
  - (c) the BM25-weighted change mass, Σ over changed terms of w_t·|Δf|, exceeds ε = 2% of the document's total;
  - (d) the carry is older than the tier's maximum (T0 24 h, T1 7 days, T2 the tier's refresh ceiling).
- **Under a carry:** G5's re-insert rule sees an unchanged lexical view key and moves only the doc→obs overlay. Hydration, highlights, the reranker and band-1 verification then all read the new observation, and lineage records `CARRIED` with `carried_from` (E2 gated reuse; INV-5).
- **What can go wrong:** stale lexical *false positives* (a removed term still matches), corrected by the reranker reading current content. A *false negative on a new rare term* cannot happen, by rule (a).
- **Cost:** 30–60% of cosmetic refreshes pass the gate (E5, to measure) → +8,000–16,100 re-inserts/s, +3.0–6.1 TB/day.

**Invariant.** INV-G1-d: a new rare term (df ≤ D_rare) in a served document's current admitted version is indexed in the next release that carries that version. INV-24 holds, because nothing expensive runs: analysis is CPU, and vectors are copied, not re-embedded.
**Decision.** D8 (CF-G1-1 for G5's central estimate).

### 6.7 Global statistics without a per-shard table

**Mechanism.**
- **The constraint:** T2 nodes have 7.4 B/doc of RAM slack (§1.1). A vocabulary-wide df table of 50–360 GB per shard cannot fit.
- **What the shard needs:** only the weights of the 8–12 query terms.
- **The flow:**
  - G5's daily `CollectionStats@gen` (D10, kept) is published to a term-sharded stats service (CT-G1-08) and named in the manifest;
  - H2 analyses the query once and looks up its terms (a hot-term cache absorbs Zipfian repeats);
  - H2 computes w_t in fixed point and ships it in CT-H2-2;
  - shards check `stats_gen` against R.
- **Unseen terms** take df = 1 (G5 D10), which is deterministic and the same everywhere.
- **The same lookup serves routing:** `df_t0, df_t1, df_t2` per term is the tier-routing summary's data (CT-G5-06). A term with df_t0 + df_t1 = 0 and df_t2 > 0 sends lite straight to T2.

**Invariant.** INV-11 (one stats generation per release), INV-5 (the token names it), and NFR-5 determinism.
**Decision.** D9 (CF-G1-2).

### 6.8 Filters: who leads, at block and page granularity

**Mechanism.** G4's composition rule (`38_G4` D6) is adopted, and G1 supplies the definitions it left open:
- **Required terms:**
  - `must` terms (includeText words, phrase members, QC-02's identifier constraint);
  - `must_not` terms are filters, never scored;
  - `should` terms score.
- **Lead rule:**
  - filter-led iff m ≤ L, with L = min df over required terms in this segment;
  - with no required terms, L = ¼ × the df of the rarest term (PROPOSED; a disjunction's candidate space is at least the rarest term's list, and term-led MaxScore visits roughly that much);
  - **T2 adds a cap:** filter-led only if m ≤ 5×10⁴, because each filter member costs random page probes there.
- **Term-led skipping:**
  - blocks (T0/T1) and **pages (T2)** whose `[first_ord, last_ord]` misses every include interval are skipped **before decode or I/O**;
  - candidates passing θ are checked against the residual predicate on forward columns before heap entry, in ordinal order, so reads stream.
- **The deletion overlay** at R is consulted in ordinal order during the same pass, which is also streaming.

**Invariant.** INV-20 (filters exact under any selectivity); INV-G1-a, rule 2 (filtered-out documents never set θ).
**Decision.** D10 (CF-G1-5 refines G4 D6's df_min).

### 6.9 Phrases, identifiers and passage windows

**Mechanism.**
- **T0 phrases:** T0 indexes word positions, so a phrase is a conjunctive DAAT over its terms plus a position check, scored by its member terms.
- **T1/T2 phrases:** these tiers have no positions (worksheet), so a phrase becomes a conjunctive `must` over its terms, and candidates are returned with `phrase_verified = false`. H3's band 1 and H1's includeText post-check verify containment against stored content before return (`42_H3` D8; `40_H1` D5).
- **Identifiers** (F11 catenation) are single tokens in every tier, so QC-02's main case needs no positions at all.
- **Passage-window mode (QC-03, T0 only):**
  - doc-level `text` evaluation over-fetches 2 × k_s;
  - for each candidate, positions give the best 192-word window's BM25 (window length ≈ 256 model tokens, `passage_tokens`);
  - the item carries `best_window`, and H3 aggregates by `doc_key`;
  - scores are `within_tier`. That matches passage dense, which is T0-only too (`vectors_per_doc_t0`), and T1/T2 contribute doc-level candidates.
- **The positions lever:** T0 positions cost ≈ 1.9% of list cost (§1.1). Indexing positions only for the first 512 tokens would save ≈ 60% of that if K1 shows QC-02/QC-03 phrase hits concentrate in leads (REQ-G1-16 measures it).

**Invariant.** INV-8 (unverified phrase matches are declared, never silently presented as exact).
**Decision.** D11.

---

## 7. Decisions

### D1 — Per-segment, document-ordered inverted index in G4's URL sort-key order; two families; positions in T0 only

**Decision:**
- **Families:** each segment's lexical view has a per-segment dictionary and DAAT postings over the segment's shared ordinals, in `38_G4` D1's sort-key order. `text` is in every tier and `nav` in T0 only.
- **Positions:** T0 only.
- **Residence:** T0/T1 postings in RAM; T2 on NVMe (D6).
- **Exclusions:** no frequency-grouped layout and no doc-id bisection.

**Evidence class:** E4 (F2, F3, F9), E5
**Options considered:**
- (a) Exa-style frequency-grouped, whole-list varint buffers (F1);
- (b) document-ordered blocked postings in URL order (chosen);
- (c) the same with graph-bisection order;
- (d) impact-ordered postings with score-at-a-time evaluation;
- (e) one shard-wide dictionary across segments.

**Why not the others:**
- (a) No `advance`, no block skipping, no filter-led mode, no NVMe paging.
- (c) Breaks G4's domain intervals and costs ≈ 50% of build time (F9).
- (d) Impact order needs precomputed impacts, which are stats-dependent and break INV-G1-b. It loses ordinal intersection with filters and the vector view, and its advantage is predictability for learned weights (F10), not BM25.
- (e) A shard-wide dictionary mutates with every L0, which contradicts immutable segments (G5 D1).

**Invariant:** INV-11 (one ordinal space per segment); INV-G1-b.
**Failure mode:** **Per-segment dictionaries multiply vocabulary overhead.** About 50 segments per shard each carry the long tail of terms. *Mitigation:* G5 D9 caps segment counts. T2 keeps only a sparse index resident (§1.5). `lex_dict_overhead` (1.1) is measured per tier (REQ-G1-03).
**Outline delta:** CONFIRMS `39_G5` A-G1-1, `38_G4` D1/F4; REFINES `13_B2` D4.

### D2 — Compression: per-block adaptive docid codec (Elias–Fano or bit-packed), bit-packed tf′; size at 2.0 B until measured

**Decision:**
- **Docids:** each 128-posting block encodes its ordinal gaps with whichever of Elias–Fano or bit-packing (frame of reference with patching) is smaller.
- **Frequencies:** tf′ is bit-packed per block.
- **Positions:** gap-coded per document, block-aligned.
- **Shared format:** one decoder library for all tiers.
- **Sizing:** `bytes_per_posting` stays 2.0 until a 10⁸-document stratified sample is measured (REQ-G1-03). The expected range is 1.2–1.5 B.

**Evidence class:** E4 (F3), E5
**Options considered:**
- (a) VByte/varint with zstd on large lists (Exa-like, F1);
- (b) SIMD-BP128 everywhere;
- (c) per-block EF / bit-packed (chosen);
- (d) BIC (interpolative);
- (e) Roaring for all lists.

**Why not the others:**
- (a) ≈ 9.2 bits per docid; zstd forces whole-list decompression.
- (b) Fastest decode, but ≈ 2–3 bits per docid more than EF on web lists (F3), and RAM is our binding resource.
- (d) Smallest, but ≈ 6× slower to decode (F3).
- (e) 9.78 bits on ClueWeb09; it is good for dense sets, which G4 uses for filters, not for postings.

**Invariant:** NFR-5 (decode is deterministic); INV-G1-b.
**Failure mode:** **Decode CPU pushes T0 over 20 ms** on long queries. *Mitigation:* the per-block choice keeps uniform-gap blocks bit-packed (SIMD), the lexical CPU line is measured separately, and a per-tier codec profile (bit-packed only) is a structural release if CPU binds.
**Outline delta:** CONFIRMS `13_B2` `bytes_per_posting` as conservative.

### D3 — Scoring: BM25 with the non-negative IDF, simple BM25F folded at index time, fixed-point integer arithmetic, k1/b per scoring version

**Decision:**
- **Score:** s(d) = Σ_t w_t · f(tf′, len′), with w_t = log(1 + (N − df + 0.5)/(df + 0.5)) × query weight in u16 fixed point.
- **Saturation:** f is BM25 saturation with k1 and b from the scoring version, computed in integer arithmetic with a fixed rounding mode.
- **Streams:** folded with integer v_s (§6.5).
- **Parameters:** start at k1 = 0.9, b = 0.4 for `text` and k1 = 1.2, b = 0.75 for `nav`, then tune per slice (Q-38 scalar fitting).

**Evidence class:** E4 (F5, F6), E5
**Options considered:**
- (a) plain BM25 per field with per-field lists;
- (b) simple BM25F folded at index time (chosen);
- (c) BM25F with stream-specific b;
- (d) floating-point scoring.

**Why not the others:**
- (a) Multiplies lists per term and prunes poorly across fields.
- (c) Needs per-stream lists, lengths and avg lengths at query time (F6 eq. 3.19).
- (d) Hedged replicas could disagree on near-ties (`37_G3` D9).

**Invariant:** INV-G1-b, NFR-5; INV-5 (scoring version in the manifest).
**Failure mode:** **The tf′ cap (255) saturates a spammy page with a keyword stuffed into a weighted stream.** *Mitigation:* saturation already bounds the gain, D3's quality signals and the reranker own spam, and the cap is a layout constant that K1 checks.
**Outline delta:** NEW; satisfies `12_B4`'s QC-01 "title/URL/anchor boosted" through v_s and `nav`.

### D4 — Stats-independent block metadata: Pareto (tf′, norm) pairs per block, page and list; bounds computed per query

**Decision:**
- **What is stored:** block headers (T0/T1), page summaries (T2), list-level entries and impact-prefix residuals all store ≤ 4 Pareto-maximal (tf′, norm) pairs.
- **How bounds are made:** each query computes bounds under its own w_t, k1, b and avg_len′, rounded up.

**Evidence class:** E4 (F2), E5
**Options considered:**
- (a) a precomputed max score per block;
- (b) the max tf and min length separately;
- (c) Pareto pairs (chosen).

**Why not the others:**
- (a) It is invalid after a stats rotation or a k1/b change, which makes it unsafe or forces a rebuild.
- (b) Combining a max tf with a min length from different documents gives a valid but loose bound, and prunes less.

**Invariant:** INV-G1-b; INV-G1-a, rule 1.
**Failure mode:** **A builder bug writes a non-dominating pair.** The bound is then too low, pruning becomes unsafe and recall silently drops. *Mitigation:* the readiness check (P3) recomputes the Pareto set for sampled blocks. K1 runs a nightly exhaustive-vs-pruned audit on sampled queries per tier and requires identical top-k (REQ-G1-07).
**Outline delta:** NEW; enables `39_G5` D10's daily rotation without rebuilds.

### D5 — Query processing: DAAT block-max MaxScore, rank-safe by the §6.3 conditions; multi-heap; deterministic cost cap

**Decision:**
- **Algorithm:** block-max MaxScore is the default for `text` and `nav`; BMW is a measured alternative for ≤ 3 terms.
- **Exactness:** rank-safe conditions 1–7 (§6.3); one θ per heap across a shard's segments.
- **Cost cap:** `cost_cap` is honoured only when the plan sets it, and is declared in coverage.

**Evidence class:** E4 (F4), E5
**Options considered:**
- (a) Exa-style rare-term-first candidate sets plus WAND-inspired pruning;
- (b) BMW;
- (c) block-max MaxScore (chosen);
- (d) score-at-a-time with an anytime budget;
- (e) wall-clock early termination.

**Why not the others:**
- (a) Exact only if the unseen contributions are bounded (DI-120). Once they are, it is MaxScore.
- (b) Slower for long queries and large k (F4).
- (d) Approximate and impact-ordered (D1(d)).
- (e) Makes results depend on load and replica (`37_G3` D9).

**Invariant:** INV-G1-a; INV-4 (denied documents never enter heaps); INV-8 (declared non-exactness).
**Failure mode:** **A threshold is raised by an ineligible document** (a deleted, denied or filtered document scored before its check), so an eligible document is pruned. *Mitigation:* checks run in the order overlay → residual → deny → heap insert, and the audit fixture inserts a high-scoring denied document.
**Outline delta:** CONFIRMS `39_G5` A-G1-3 and `42_H3` §2 (exact top-k, multi-heap with the minimum θ).

### D6 — T2: 4 KiB pages with RAM summaries, inline short lists, certified impact prefixes; size reads at 250

**Decision:** As §6.4.
- **RAM:** ≈ 2.6 B/doc of lexical metadata (§1.5).
- **Reads:** sized at 250 per shard-query, range 100–600 (CF-G1-4).
- **Base-segment term filters** are an optional +2.3 B/doc, enabled only if absent-term reads exceed 10% of reads.

**Evidence class:** E4 (F2 inlining; F4), E5 (impact-prefix certification; F12)
**Options considered:**
- (a) T2 postings in RAM (B2 D4(a); +56% total cost);
- (b) T2 on NVMe with 128-block metadata in RAM (≈ 28 B/doc: it does not fit the 7.4 B/doc slack and would add ≈ 4 T2 nodes per replica);
- (c) pages + summaries + inline + prefixes (chosen);
- (d) pages without prefixes (common-only queries cost 3,000–30,000 reads);
- (e) a separate T2 lexical fleet.

**Why not the others:**
- (a) Ruled out by Q-38.
- (b) Pays RAM for decode savings, while the cost unit on NVMe is the page.
- (d) Its tail reads would saturate IOPS whenever common-only queries hit T2.
- (e) Adds RPCs and breaks co-location with the filter and vector views (`37_G3` D4).

**Invariant:** B2 D4 (recall independent of residence); INV-G1-a.
**Failure mode:** **NVMe latency degrades** (device or noisy neighbour), so T2 shard p99 rises. *Mitigation:* H2 hedges at p95 to a replica holding R. Lite skips T2 unless a rare literal routes it there. K2 alarms on `pages_read` per query and on device queue time. If the lite p99 slice fails, T2 long-list prefixes are promoted to RAM (`13_B2` D4 failure path).
**Outline delta:** REFINES `13_B2` D4 and `39_G5` A-G1-2 (page-level summaries in RAM, not block-level).

### D7 — One versioned analyser: NFKC case fold, UAX #29, CJK bigrams, identifier catenation, a code profile; no stemming; stopwords kept

**Decision:**
- **Base pipeline:** CT-G1-01 as §6.1.
- **Scripts:** Thai, Lao, Khmer and Myanmar get dictionary segmentation at C1 (until then UAX #29 default boundaries, with recall on those scripts flagged). Japanese and Chinese use bigrams at C0.
- **Language-specific stemming is not used.**

**Evidence class:** E4 (F11), E5
**Options considered:**
- (a) per-language analysers with stemming;
- (b) one language-neutral analyser (chosen);
- (c) a subword (wordpiece) vocabulary shared with a model.

**Why not the others:**
- (a) Needs reliable language ID per document *and* per query (a short query's language is ambiguous), multiplies lists per term, and stemming costs identifier exactness that dense does not recover.
- (c) Couples lexical to a model generation (an HD-9 swap would force a lexical rebuild), and subword lists are long (F10, BMP).

**Invariant:** INV-G1-c.
**Failure mode:** **An analyser upgrade** (Unicode version, a new identifier rule) changes tokens, so old segments and new queries disagree. *Mitigation:* `analyzer_id` is in every segment and the manifest. An upgrade is a column backfill plus a structural release that switches a whole region atomically (`39_G5` D11; `28_E5`), and H2 always uses R's analyser.
**Outline delta:** CONFIRMS `12_B4` F10, `49_I5` D5.

### D8 — The `lexical` column is stored (closes OQ-137); the lexical gate (closes CF-077 / OQ-122)

**Decision:**
- **Column:** E2's `lexical` column holds the analysed token stream per row version (CT-G1-02, ≈ 2 KB/doc).
- **Builders** invert it and never re-tokenise.
- **Gate:** CT-G1-07 decides CARRY vs re-insert as in §6.6.

**Evidence class:** E5
**Options considered:**
- (a) analyse at build from text;
- (b) store only a bag of (term, tf) and re-derive positions at build;
- (c) store the token stream (chosen).
- For the gate:
  - (g1) material only (B2);
  - (g2) every cosmetic refresh (D3's recommendation);
  - (g3) the reference-based lexical gate (chosen).

**Why not the others:**
- (a) Is almost as cheap (≈ 833 vCPU-h per full rebuild), but it loses the gate reference and E2's determinism audit, and every T1→T0 promotion has to re-read text.
- (b) Creates two analysis paths that must agree.
- (g1) Leaves Search one material change stale and lets drift accumulate.
- (g2) Costs +10.1 TB/day of segment bytes for changes most of which do not alter matching.

**Invariant:** INV-G1-d; INV-24; INV-5 (`CARRIED` lineage); INV-46.
**Failure mode:** **D_rare is set too high** (too few rare terms qualify), so a new identifier on a refreshed page is not searchable for up to the carry maximum. *Mitigation:* K1 runs a new-literal probe slice, sampling identifiers added by cosmetic refreshes and checking lexical retrievability at the next release. D_rare is a gate-version parameter.
**Outline delta:** RESOLVES OQ-122 / CF-077 and OQ-137; amends `39_G5` §1.2's central estimate (CF-G1-1).

### D9 — Global statistics delivered as query term weights; a term-sharded stats lookup; df = 1 for unseen terms

**Decision:** As §6.7. G5's daily generation and its early-rotation trigger are kept. H2 resolves and ships w_t, and shards validate `stats_gen`.
**Evidence class:** E4 (F7), E5
**Options considered:**
- (a) per-shard local statistics;
- (b) a global stats table resident on every shard;
- (c) broker-side term weights from a shared lookup (chosen);
- (d) a per-query dfs-style aggregation round.

**Why not the others:**
- (a) Incomparable across tiers (`39_G5` D10; `42_H3` failure 6).
- (b) 50–360 GB per shard against 24 GB of T2 slack.
- (d) Adds a round trip (≈ 47 RPCs) per execution (F7).

**Invariant:** INV-11; NFR-5; INV-G1-a, rule 6.
**Failure mode:** **The stats lookup is unavailable.** *Mitigation:* brokers cache the current generation's hot terms (Zipfian). On a miss with the service down, the execution does not guess: it **fails loud for the lexical generator** (`generator_skipped:lexical_stats`) rather than guessing df (INV-8). H2's plan falls back to dense plus a notice. The service is replicated per region like the KE lookups.
**Outline delta:** REFINES `39_G5` D10 / CT-G5-05 consumers (CF-G1-2); closes `42_H3` OQ-H3-1 (release-global statistics: yes).

### D10 — Filter composition (answers OQ-G4-2)

**Decision:** Adopt `38_G4` D6, with:
- `required` defined as `must` terms;
- L as in §6.8, including the T2 cap of 5×10⁴;
- block-level (T0/T1) and page-level (T2) interval skipping before decode or I/O;
- the residual check before heap entry.

**Evidence class:** E4 (via `38_G4` F5), E5
**Options considered:** as G4 D6: (a) post-filter, (b) always filter-led, (c) cost-based lead (chosen).
**Why not the others:**
- (a) Breaks INV-20 under selectivity.
- (b) Costs O(m × terms) random probes when the filter is broad, which is ruinous on T2.

**Invariant:** INV-20; INV-G1-a, rule 2.
**Failure mode:** **A disjunctive query with a medium filter** picks the wrong lead, and runs slowly but correctly. *Mitigation:* coverage reports postings decoded and pages read per lead choice, and K2 fits L's ¼ factor (scalar tuning).
**Outline delta:** CONFIRMS `38_G4` D6 and OQ-G4-2's assumptions; REFINES its df_min (CF-G1-5).

### D11 — Phrases: positional in T0; conjunctive plus verification in T1/T2; identifiers need no positions; passage-window mode in T0

**Decision:** As §6.9.
**Evidence class:** E4 (F11), E5
**Options considered:**
- (a) positions in every tier (+2,000 B/doc on 9.8×10¹⁰ docs ≈ 196 TB per replica);
- (b) T0 only, plus verification (chosen);
- (c) no positions anywhere, with verification only;
- (d) word-bigram shingle lists.

**Why not the others:**
- (a) Unaffordable.
- (c) Common-word phrases ("to be or not to be") would produce huge conjunctive candidate sets in the head, where phrase queries concentrate (`12_B4` routing).
- (d) ≈ 2× the postings of positions for two-word phrases only.

**Invariant:** INV-8 (`phrase_verified` declared); INV-20 (includeText remains a hard check through verification).
**Failure mode:** **A T1/T2 phrase query has a large conjunctive candidate set,** and verification reads more content. *Mitigation:* the band-1 verification budget is H3's. The lexical side returns at most k_s candidates per shard, ordered by BM25.
**Outline delta:** CONFIRMS worksheet `positions_t0..t2`; defines `12_B4`'s "phrase/position 200" and "passage-level 200".

### D12 — Learned sparse retrieval: not at C0; a C2 option on T0 only, behind a slice gate

**Decision:** No learned sparse generator at C0 or C1. At C2, K1 may evaluate an off-the-shelf **inference-free** document-side model (query side = tokenizer + weight table) as an extra T0 generator. It would have its own posting family (wordpiece vocabulary, u8 impacts, MaxScore or BMP) and stay off by default. It is enabled per class only if the slice shows a gain over BM25 + dense fusion, and never for non-English slices until a multilingual model passes (Q-31).
**Evidence class:** E4 (F10), E5
**Options considered:**
- (a) replace BM25 with SPLADE-class retrieval;
- (b) add it as a generator everywhere;
- (c) a T0-only C2 option (chosen);
- (d) never.

**Why not the others:**
- (a) and (b) ≈ 6× index size and ≥ 25× exact-DAAT CPU at the F10 measurements, a document encode over 10¹¹ docs, English-only models, and a lexical index coupled to a model generation (an HD-9 swap would mean a rebuild).
- (d) Discards a measured quality option for head documents and English-heavy classes.

**Invariant:** INV-21 (an added generator never removes the BM25 baseline); INV-G1-b does not apply to the learned family (its impacts are model outputs keyed by model generation, not by stats).
**Failure mode:** **"Wacky weights"** make its pruning collapse and blow T0 CPU. *Mitigation:* a per-generator CPU cap and a budget in the routing policy; off by default.
**Outline delta:** NEW (the ledger's "learned sparse as an option").

### D13 — Document-partitioned sharding within tiers (conform), no term partitioning; the lexical view co-located with the vector and filter views

**Decision:** Lexical uses G5's tier-local bucket → shard map (`39_G5` D4) and the same shard processes as G3 and G4.
**Evidence class:** E4 (F8), E5
**Options considered:**
- (a) document-partitioned and co-located (chosen);
- (b) term-partitioned (each shard owns some terms' full lists);
- (c) a separate lexical fleet.

**Why not the others:**
- (b) Puts entire 10¹⁰-posting lists for common terms on one shard. It makes filter and deletion checks cross-shard, loses co-located completion (`42_H3` D3), and turns a query into a pipeline across term owners.
- (c) Doubles RPCs and ordinal spaces (`37_G3` D4).

**Invariant:** INV-11, INV-17.
**Failure mode:** **A shard's lexical CPU spikes on a query surge** and the hedges amplify it. *Mitigation:* H2's adaptive replica selection, the OVERLOADED statuses and the split CPU line.
**Outline delta:** CONFIRMS `39_G5` D4, `37_G3` D4.

### 7.14 Conflict deltas against downstream notes (each names the affected decision; their notes are not edited)

| id | Downstream assumption | G1 position | Affected decision | Proposed resolution |
|---|---|---|---|---|
| **CF-G1-1** | `39_G5` §1.2 / D2 / Verdict 2: cosmetic refreshes are overlay-only (≈ 6.8 TB/day of new segment bytes; "cosmetic share with unchanged keys unmeasured", OQ-G5-2) | The lexical view key follows the lexical gate (D8). 30–60% of cosmetic refreshes re-insert: +8,000–16,100 upserts/s, +3.0–6.1 TB/day, so ≈ 10–13 TB/day central | G5 D2 (re-insert rule unchanged; central volume changes), G5 §1.4 transfer/merge numbers, B2 `stage_index_upserts_per_s` | Keep G5's rule. Adopt the gate as the definition of the lexical view key. G5's worst-case sizing already covers it; G5/B2 update the central estimate after measurement (REQ-G1-12) |
| **CF-G1-2** | `39_G5` D10 / CT-G5-05: consumers are "shards (score overlay)" | Shards hold no stats table. H2 resolves term weights from CT-G1-08 and ships them in CT-H2-2; shards validate `stats_gen` | G5 D10 consumers, CT-G5-05, CT-H2-2's query representation (`41_H2`) | G5's daily generation and checks unchanged; the consumer list changes; X2 ratifies |
| **CF-G1-3** | `42_H3` §6.6 / D3: BM25 completion for a dense-only hit costs "tens of microseconds" via skip-list seeks | True in T0/T1 (RAM). In T2 each (term, doc) seek outside an already-read page is an NVMe read: up to 8 × 40 = 320 reads per shard-query. The shard completes within its page budget, otherwise returns a declared `score_bound` | H3 D3 (C1 CC), `lex_ssd_reads_per_shard_query` when CC is on | H3 counts T2 completion reads in the CC gate, or runs CC on T0+T1 only; G1 provides CT-G1-06 with bound flags |
| **CF-G1-4** | `13_B2` worksheet `lex_ssd_reads_per_shard_query` = 64 (IOPS 7.4%) | Model: 250 (100–600), giving IOPS ≈ 19% (≤ 42%) | B2 D4 wording; `ssd_iops_util_t2` | Worksheet delta (no node change); measure (REQ-G1-10) |
| **CF-G1-5** | `38_G4` D6: filter leads when m ≤ df_min, "G1 owns the definition" | Required = `must` terms; with none, L = ¼ × df of the rarest term; T2 cap 5×10⁴ | G4 D6 | Refinement; G4's mechanism kept |
| **CF-G1-6** | `39_G5` A-G1-2 / `13_B2` D4: "T2 postings on NVMe with block-max metadata in RAM"; `38_G4` assumes 128-entry block metadata with `[first_ord, last_ord]` | T2 keeps **page-level** (4 KiB, ≈ 2,048 postings) summaries in RAM (≈ 1.3 B/doc), with 128-block headers inside pages on NVMe. Total T2 lexical RAM ≈ 2.6 B/doc of the 7.4 B/doc slack | G5 A-G1-2, B2 D4, G4's T2 block-skipping granularity | Adopt; G4's interval skipping works at page granularity in T2 |

Conformed without delta: G5 A-G1-1 (per-segment views in the shared ordinal space), A-G1-3 (exact pruning), A-G1-4 (release statistics, never per-segment), A-G1-5 (builder input = stored column); G5 D10 (daily global generation, df = 1 for unseen terms); G4 D1 (URL sort-key ordinals; this also sides with G4 in CF-G4-1 against `37_G3` §3's `doc_key` order); H3's release-global scores, exact top-k per shard, multi-heap scans with the minimum θ, and C1 completion in RAM tiers.

---

## 8. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Chosen | Compared (mechanism) | Exa's disclosed approach |
|---|---|---|---|
| Posting order | document (URL sort key), DAAT | impact-ordered with SaaT (predictable tail, approximate, stats-dependent impacts, F10); frequency-grouped whole lists (F1) | **DISCLOSED** (2025-05-05): grouped by tf 1–15, whole-list access, rare-term candidates + WAND-inspired pruning (F1) |
| Docid coding | per-block EF / bit-packed | varint + zstd (≈ 9.2 bits, streaming only); SIMD-BP128 (fast, +2–3 bits); BIC (smallest, ≈ 6× slower); Roaring (dense sets) (F3) | **DISCLOSED**: delta + varint, 1.3 B average per doc id; zstd on large lists |
| Pruning | block-max MaxScore, rank-safe | BMW/VBMW (better for short queries, small k); rare-term-first (exact only with bounds); SaaT anytime (approximate) (F4) | WAND-inspired threshold pruning (F1) |
| Statistics | daily global, shipped as term weights | per-shard local (query_then_fetch, incomparable); per-query dfs round (F7) | UNKNOWN |
| Fields | simple BM25F folded at index + `nav` in T0 | per-field lists; stream-specific b (F6) | UNKNOWN |
| Tail residence | NVMe pages + RAM summaries + prefixes | all RAM (+56% cost); separate fleet | **DISCLOSED**: BM25 in memory (F1); value-tiered indices with "different serving stack" (`01_A7` F20) |
| Updates | immutable L0 per release + overlays + gate (with G5) | in-place mutable postings (no snapshot isolation); per-second refresh of a writable segment (G5 F3) | UNKNOWN (no fresh index disclosed, `01_A7` F19) |
| Learned sparse | C2 option, T0 only | replace BM25; add everywhere (F10) | UNKNOWN |

---

## 9. Failure modes and drills

| # | Inject | Wrong outcome if unguarded | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| 1 | A builder writes a too-low block bound | silent recall loss (unsafe skip) | nightly exhaustive-vs-pruned audit per tier (identical top-k required, REQ-G1-07); readiness recompute of sampled Pareto sets | refuse the segment at P3; forward release without it; rebuild | INV-G1-a |
| 2 | Broker and shard disagree on `stats_gen` (mid-rotation) | scores incomparable across shards | shard checks `stats_gen` ∈ R's manifest; `BAD_QUERY` counter | H2 re-resolves weights from R's generation; rotation is a manifest component, so it switches atomically per release | INV-11 |
| 3 | A query is analysed with a different `analyzer_id` | term mismatch, silent zero recall | shard validation, `BAD_QUERY` | H2 uses R's analyser; an upgrade is a structural release | INV-G1-c |
| 4 | T2 NVMe device slows (p99 × 5) | T2 shard misses deadlines; auto p99 rises | `pages_read` and device queue-time histograms; shard p95 | hedge at p95; lite skips T2; promote prefixes to RAM if a slice gate fails | B2 D4 (latency only) |
| 5 | A common-term-only burst (a viral query) hits T2 | IOPS saturation | IOPS utilisation > 50%; prefix certification failure rate | prefixes certify in the common case; result cache (10%); if certification fails, full traversal stays exact but slow, and H2's cost cap (declared) applies only to plans that set it | INV-8 |
| 6 | A denied document scores first in a shard | denied doc raises θ or is returned | deny-probe ordering test; RM1 drill | deny before heap insert; hydration re-check (H5) | INV-4 |
| 7 | Gate too lax: new identifier carried | identifier unsearchable up to the carry maximum | new-literal probe slice (REQ-G1-13) | lower D_rare (gate version); backfill re-insert | INV-G1-d |
| 8 | A breaking-news term is absent from the stats generation (df = 1) | IDF overstated for a day | per-release df delta monitor (`39_G5` D10) | early stats rotation; K1 QC-07 slice | INV-11 |
| 9 | Replica cold start of a T0 shard (427 GB lexical of 1.1 TB) | long recovery | load time vs `39_G5` §1.4 (≈ 2 min from NVMe) | serve from in-sync peers (directory) | INV-G5-a |
| 10 | Pathological long query (60 terms from an agent) | CPU blow-up | analysed-term count | H1/H2 cap scoring terms at 32 by IDF (lowest-IDF terms dropped with a `query_terms_truncated` reason) | INV-8 |

---

## 10. Evolution (v0 → design point → 10×)

| Stage | Shape | What changes |
|---|---|---|
| **v0** (one host, 5×10⁶ docs; `13_B2` §6) | one tier in RAM, positions everywhere, a handful of segments, the same analyser, codec, stats-as-weights and gate | ≈ 15 GB of lexical; the stats lookup is an in-process map; pruning is still rank-safe; the contract (CT-G1-01…08) is already the design-point one |
| **C0 design point** | §5 | T2 paging and prefixes; daily stats; gate; `nav` in T0 |
| **C1** | anchor stream at compaction; Thai/Lao dictionary segmentation; CC completion (RAM tiers); BMW for short queries if measured | layout constants change → structural releases |
| **C2** | learned sparse option on T0 behind a gate; positions-on-leads lever | model-keyed family |
| **10× corpus** | more shards per tier (G5 buckets); T2 grows on NVMe; reads per shard-query stay roughly constant (per-segment lists grow, but prefixes and inline lists keep reads bounded) | the vocabulary grows sublinearly, so the stats service shards further; RAM per doc is unchanged |
| **10× QPS** | replicas by the CPU line once lexical CPU binds (CPU binds at ≈ 1.6× design QPS, `13_B2` §4.9); T2 IOPS ≈ 2× headroom at 250 reads | the codec profile may switch to bit-packed in T0 for decode speed (D2 failure path) |

---

## 11. Invariants upheld (and how)

| INV | How G1 upholds it |
|---|---|
| INV-2 | The `lexical` column and segments are keyed by definition (analyser, layout) + inputs; the gate is a versioned gated reuse |
| INV-3 | Lexical views are readable only through R's manifest (G5) |
| INV-4 | Deny before heap insertion; masked ordinals never scored; purge through G5 compaction |
| INV-5 | `analyzer_id`, `scoring_version`, `stats_gen`, gate version and `CARRIED` lineage resolve through the token |
| INV-8 | `exact`, `early_terminated`, `phrase_verified`, `generator_skipped:lexical_stats`, `query_terms_truncated` are declared |
| INV-11 | One release, one stats generation, one ordinal space per segment; carried entries agree by E2's rule |
| INV-17 | Postings live only in the document's tier (G5) |
| INV-20 | Filters lead or prune exactly; never post-hoc only |
| INV-24 / INV-46 | The gate never triggers model work; vectors copied on re-insert |
| B2 D4 | Recall is the same in RAM and NVMe tiers (rank-safe T2) |
| **INV-G1-a (new)** | **Rank safety:** a shard's lexical top-k_s equals exhaustive evaluation over eligible documents of R under the query's weights, unless coverage says `exact = false` |
| **INV-G1-b (new)** | **Stats-independent bytes:** no lexical byte depends on a statistics generation or on (k1, b); bounds are computed per query |
| **INV-G1-c (new)** | **One analyser:** documents and queries are analysed by the `analyzer_id` R names; a mismatch is refused |
| **INV-G1-d (new)** | **No hidden new rare term:** a term with df ≤ D_rare added in a served document's admitted version is indexed in the next release carrying that version |

---

## 12. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`exa.ai/blog/bm25-optimization`, 2025-05-05): in-memory BM25, rare-term candidates, WAND-inspired pruning, frequency-grouped varint postings (≈ 1.3 B per doc id), a 50%+ memory cut from > 1.8 TB per 10⁹ docs.
> - **DISCLOSED** (`01_A7` F20): value-tiered, mutually exclusive indices with different serving stacks.
> - **UNKNOWN:** statistics scope, field weighting and update path.

---

## Open questions

1. **OQ-G1-1 · Bytes per posting and dictionary overhead on our corpus** (G1, K4). Measure the D2 codec on a 10⁸-document stratified sample (multilingual, unstemmed, URL-ordered). Sizing keeps 2.0 B × 1.1. A result ≤ 1.5 B releases 2.5–3.5 TB of RAM per replica. *Hedge:* conservative sizing.
2. **OQ-G1-2 · T2 reads per shard-query** (G1, H2, K2). The §1.4 model is unmeasured. Replay a query log against a T2-scale segment set (3.2×10⁹ docs) on NVMe, including the impact-prefix certification rate. *Hedge:* 250 reads sizing, IOPS ≤ 42% at 600. Partly answers OQ-061 and RK-036.
3. **OQ-G1-3 · Gate pass rate and D_rare/ε** (E2, K2, D3). The share of cosmetic refreshes that add a rare term or move > 2% of BM25 mass is unmeasured. It sets CF-G1-1's volume. *Hedge:* G5's worst case is already sized.
4. **OQ-G1-4 · Positions-on-leads lever** (K1). Do QC-02 and QC-03 phrase matches concentrate in the first 512 tokens? If ≥ 95% do, positions shrink by ≈ 60% (≈ 1.1% of list cost).
5. **OQ-G1-5 · Thai, Lao, Khmer and Myanmar recall at C0** (D2, K1). UAX #29's default boundaries are unreliable for these scripts (F11). Is their corpus share material enough to pull dictionary segmentation into C0? *§Q candidate* if the share is high.
6. **OQ-G1-6 · Query-term cap** (H1). Is 32 scoring terms the right cap for agent queries? It is a declared truncation (failure 10).
7. **OQ-G1-7 · Stats lookup placement** (G5, H2, X2). Per-region term-sharded KV vs embedding the hot vocabulary in brokers. Depends on measured vocabulary (4×10⁹–3×10¹⁰ terms).
8. **OQ-G1-8 · Assumptions flagged by downstream notes, now resolved here** (X2): G5 A-G1-1…5; G4 OQ-G4-2; H3 OQ-H3-1. X2 ratifies CF-G1-1…6.

---

## Spec requirements emitted

1. **REQ-G1-01 (MUST)** Every segment's lexical view is document-ordered over the segment's shared ordinals in the G4 sort-key order, with per-segment dictionaries giving the exact per-segment df. *Acceptance:* the readiness check verifies ordinal order and df against a recount on sampled terms.
2. **REQ-G1-02 (MUST)** No lexical byte depends on `CollectionStats` or (k1, b). Postings store tf′ and a norm byte; block, page and list metadata store Pareto (tf′, norm) sets. *Acceptance:* rotating `stats_gen` on a fixture changes no segment checksum, and the pruned results still equal exhaustive.
3. **REQ-G1-03 (MUST)** Bytes per posting and dictionary overhead are measured per tier on a ≥ 10⁸-document stratified sample before the worksheet changes `bytes_per_posting` (2.0) or `lex_dict_overhead` (1.1). *Acceptance:* measurement rows in the worksheet with sample id.
4. **REQ-G1-04 (MUST)** The lexical top-k_s per shard is rank-safe (§6.3 rules 1–6), unless the plan sets a `cost_cap`, in which case coverage reports `exact = false`. *Acceptance:* the nightly exhaustive-vs-pruned audit per tier shows identical `doc_key` lists and scores on ≥ 10⁴ sampled queries.
5. **REQ-G1-05 (MUST)** Ineligible documents (filtered, masked at R, denied at E) never enter a heap or influence θ. *Acceptance:* a fixture with a top-scoring denied document and a top-scoring masked document returns neither and the same eligible top-k as exhaustive.
6. **REQ-G1-06 (MUST)** Scoring is fixed-point integer arithmetic with deterministic rounding. Ties break on `doc_key`. *Acceptance:* byte-identical shard responses across two ISAs and two replicas on a replay set.
7. **REQ-G1-07 (MUST)** The P3 readiness check recomputes Pareto sets for sampled blocks and pages and refuses a segment with any non-dominating bound. *Acceptance:* a seeded too-low bound is refused.
8. **REQ-G1-08 (MUST)** H2 analyses queries with R's `analyzer_id` and ships fixed-point term weights from R's `stats_gen`. Shards refuse mismatches with `BAD_QUERY`. *Acceptance:* a mismatched fixture is refused, and the lexical-generator skip is disclosed.
9. **REQ-G1-09 (MUST)** The stats lookup (CT-G1-08) returns df_global and df_tier for every term in R's generation, with absent ⇒ df = 1. Its outage skips the lexical generator with a declared reason and never guesses. *Acceptance:* a chaos drill.
10. **REQ-G1-10 (MUST)** T2 postings use 4 KiB pages with RAM summaries and inline short lists. Pages read per shard-query are reported in coverage and measured. *Acceptance:* the K2 histogram exists; `lex_ssd_reads_per_shard_query` is updated from measurement.
11. **REQ-G1-11 (SHOULD)** Long T2 lists (> 64 pages per segment) carry impact prefixes with residual Pareto sets, and pass-1 certification falls back to full traversal when it fails. *Acceptance:* a common-only query fixture is exact with prefix reads ≤ 600.
12. **REQ-G1-12 (MUST)** The lexical gate (CT-G1-07) decides the lexical view key: re-insert on an added term with df ≤ D_rare, a `nav` change, a BM25 mass change > ε, or carry age > the tier maximum; otherwise CARRY with lineage. *Acceptance:* gate fixtures for each rule; the re-insert rate is reported per tier.
13. **REQ-G1-13 (MUST)** K1 runs a new-literal probe slice: identifiers added by cosmetic refreshes are lexically retrievable in the next release carrying the version. *Acceptance:* ≥ 99.9% retrievable.
14. **REQ-G1-14 (MUST)** One analyser definition (CT-G1-01) is used for the `lexical` column, query analysis and KE name/alias FTS. It includes identifier catenation and the code profile. *Acceptance:* a QC-02/QC-09 fixture (`gpt-4o-mini`, `CVE-2026-1234`, `numpy.linalg.norm`, `UA599`) matches whole and split forms in every tier.
15. **REQ-G1-15 (MUST)** T1/T2 phrase matches return `phrase_verified = false`, and verification against stored content happens before any result is presented as an exact phrase or includeText match. *Acceptance:* a phrase fixture in T2.
16. **REQ-G1-16 (SHOULD)** K1 measures the position offsets of QC-02/QC-03 phrase hits in T0 to decide the positions-on-leads lever. *Acceptance:* the slice report.
17. **REQ-G1-17 (MUST)** Filter composition follows D10's lead rule and skips blocks (T0/T1) and pages (T2) outside include intervals before decode or I/O. *Acceptance:* coverage shows the skipped pages; S-QC13 shows zero filter violations.
18. **REQ-G1-18 (MUST)** A shard scan supports ≥ 2 heaps, with pruning against the minimum applicable θ. *Acceptance:* a two-heap fixture equals two exhaustive runs.
19. **REQ-G1-19 (SHOULD, C1)** `ScoreOrdinals` completion is exact in RAM tiers. In T2 it is exact within the page budget, otherwise it returns a flagged bound. *Acceptance:* H3's CC fixture.
20. **REQ-G1-20 (MUST)** The lexical CPU and pages-read lines are measured per tier and fed back to the worksheet (`cpu_ms_shard_*` split). *Acceptance:* K2 dashboards; REQ-B2-16 rows.
21. **REQ-G1-21 (MUST)** Field weights v_s, the tf′ cap, the norm encoding, `analyzer_id` and the codec profile are layout constants. Changing any of them is a structural release with K1 gate evidence. *Acceptance:* the manifest checker refuses mixed layout versions within one view.
22. **REQ-G1-22 (MAY, C2)** A learned sparse T0 generator may be enabled per class only after a K1 slice shows gain over BM25 + dense fusion, within a per-generator CPU cap. *Acceptance:* the gate record.
23. **REQ-G1-23 (SHOULD)** The `nav` family exists in T0 and the anchor stream is folded at base compaction (C1), never per release. *Acceptance:* the QC-01 slice; no anchor-driven re-inserts.
24. **REQ-G1-24 (MUST)** Queries with more than 32 analysed scoring terms keep the 32 highest-IDF terms and declare `query_terms_truncated`. *Acceptance:* a fixture.

---

## Register deltas

### Sources

- S-G1-01 · Optimizing BM25 … 50% memory reduction (Exa blog) · disclosure · Exa · E1 · 2025-05-05 · 2026-11-30T01:51:21Z · https://exa.ai/blog/bm25-optimization · read (full)
- S-G1-02 · Lucene99PostingsFormat (Lucene 9.11 javadoc) · OSS docs · IR engines · E4 · 2024 · 2026-11-30T01:51:21Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/codecs/lucene99/Lucene99PostingsFormat.html · read
- S-G1-03 · Impact (Lucene 9.11 javadoc) · OSS docs · E4 · 2024 · 2026-11-30T01:51:21Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/index/Impact.html · read
- S-G1-04 · BM25Similarity (Lucene 9.11 javadoc) · OSS docs · E4 · 2024 · 2026-11-30T01:51:21Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/similarities/BM25Similarity.html · read
- S-G1-05 · CombinedFieldQuery (Lucene 9.11 sandbox javadoc) · OSS docs · E4 · 2024 · 2026-11-30T01:51:21Z · https://lucene.apache.org/core/9_11_0/sandbox/org/apache/lucene/sandbox/search/CombinedFieldQuery.html · read
- S-G1-06 · Lucene 9.11 CHANGES (LUCENE-10480 block-max MaxScore) · OSS docs · E4 · 2024 · 2026-11-30T01:54:16Z · https://lucene.apache.org/core/9_11_0/changes/Changes.html · read (grep)
- S-G1-07 · Pibiri & Venturini, Techniques for Inverted Index Compression (CSUR 2020) · paper · IR · E4 · 2019-08-28 (v2 2020-08-03) · 2026-11-30T01:51:22Z / 01:51:57Z · https://arxiv.org/abs/1908.10598 ; https://ar5iv.labs.arxiv.org/html/1908.10598 · read (abstract; Tables 9–13)
- S-G1-08 · Lemire & Boytsov, Decoding billions of integers per second through vectorization · paper · E4 · 2012-09-10 · 2026-11-30T01:51:22Z · https://arxiv.org/abs/1209.2137 · read (abstract)
- S-G1-09 · Mallia, Siedlaczek, Mackenzie, Suel, PISA (OSIRRC 2019) · paper · E4 · 2019-07-25 · 2026-11-30T01:51:59Z · https://ceur-ws.org/Vol-2409/docker08.pdf · read (full)
- S-G1-10 · Mackenzie, Trotman, Lin, Wacky Weights in Learned Sparse Representations … · paper · E4 · 2021-10-22 · 2026-11-30T01:51:22Z / 01:51:58Z · https://arxiv.org/abs/2110.11540 ; https://ar5iv.labs.arxiv.org/html/2110.11540 · read (full)
- S-G1-11 · Formal, Piwowarski, Clinchant, SPLADE (SIGIR 2021) · paper · E4 · 2021-07-12 · 2026-11-30T01:51:22Z · https://arxiv.org/abs/2107.05720 · read (abstract)
- S-G1-12 · Mallia et al., Faster Learned Sparse Retrieval with Block-Max Pruning · paper · E4 · 2024 · 2026-11-30T01:53:41Z · https://arxiv.org/abs/2405.01117 · read (abstract)
- S-G1-13 · opensearch-neural-sparse-encoding-doc-v3-distill model card · model docs · E4 · — · 2026-11-30T01:53:40Z · https://huggingface.co/opensearch-project/opensearch-neural-sparse-encoding-doc-v3-distill · read
- S-G1-14 · OpenSearch neural sparse search docs · OSS docs · E4 · — · 2026-11-30T01:52:00Z · https://docs.opensearch.org/latest/vector-search/ai-search/neural-sparse-search/ · read
- S-G1-15 · Robertson & Zaragoza, The Probabilistic Relevance Framework: BM25 and Beyond (FnTIR 2009) · review · E4 · 2009 · 2026-11-30T01:53:41Z · https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf · read (§3.6)
- S-G1-16 · Elasticsearch search API (search_type) · OSS docs · E4 · — · 2026-11-30T01:52:01Z · https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-search · read
- S-G1-17 · Barroso, Dean, Hölzle, Web Search for a Planet (IEEE Micro 2003) · engineering paper · E4 · 2003-03 · 2026-11-30T01:52:01Z · https://static.googleusercontent.com/media/research.google.com/en//archive/googlecluster-ieee.pdf · read
- S-G1-18 · Dhulipala et al., Compressing Graphs and Indexes with Recursive Graph Bisection · paper · E4 · 2016 · 2026-11-30T01:51:58Z · https://arxiv.org/abs/1602.08820 · read (abstract)
- S-G1-19 · UAX #29 Unicode Text Segmentation (Revision 49) · standard · E4 · — · 2026-11-30T01:51:22Z · https://www.unicode.org/reports/tr29/ · read
- S-G1-20 · CJKBigramFilter (Lucene 9.11) · OSS docs · E4 · 2024 · 2026-11-30T01:52:01Z · https://lucene.apache.org/core/9_11_0/analysis/common/org/apache/lucene/analysis/cjk/CJKBigramFilter.html · read
- S-G1-21 · WordDelimiterGraphFilter (Lucene 9.11) · OSS docs · E4 · 2024 · 2026-11-30T01:52:02Z · https://lucene.apache.org/core/9_11_0/analysis/common/org/apache/lucene/analysis/miscellaneous/WordDelimiterGraphFilter.html · read
- S-G1-22 · Stanford IR book, champion lists / tiered indexes · textbook · E4 · — · 2026-11-30T01:59:01Z–01:59:10Z · https://nlp.stanford.edu/IR-book/html/htmledition/champion-lists-1.html · INACCESSIBLE (TLS SSL_ERROR_SYSCALL; WebFetch "Socket is closed")
- S-G1-23 · Lucene WANDScorer javadoc · OSS docs · E4 · — · 2026-11-30T01:52:01Z · https://lucene.apache.org/core/9_11_0/core/org/apache/lucene/search/WANDScorer.html · INACCESSIBLE (HTTP 404)
- S-G1-24 · OpenSearch pretrained models page · OSS docs · E4 · — · 2026-11-30T01:53:38Z · https://docs.opensearch.org/latest/ml-commons-plugin/pretrained-models/ · fetched; no relied-on content

### Claims

- CL-G1-1 · Exa's BM25: rare-term candidates, WAND-inspired pruning, tf-grouped varint postings (≈ 1.3 B per doc id), whole-list access, > 1.8 TB per 10⁹ docs before a > 50% cut · E1 · lexical · 2025-05-05 · VERIFIED · S-G1-01 (re-verifies 04_A4 F5)
- CL-G1-2 · URL-ordered ClueWeb09: PEF 4.99 bits/docid vs VByte 9.20 at ≈ 1.1 ns/int each · E4 · compression · 2020 · VERIFIED · S-G1-07
- CL-G1-3 · SIMD-BP128 postings on ClueWeb09-B (BP order) 7.96 + 3.63 bits; ClueWeb12-B (crawl order) 9.22 + 4.52 bits · E4 · compression · 2019 · VERIFIED · S-G1-09
- CL-G1-4 · Exhaustive OR over ClueWeb09 ≈ 157 ms per query (VByte) · E4 · query processing · 2020 · VERIFIED · S-G1-07
- CL-G1-5 · MaxScore beats WAND-family for large k and long queries; VBMW is state of the art otherwise · E4 · pruning · 2019/2021 · VERIFIED · S-G1-09, S-G1-10
- CL-G1-6 · SPLADEv2 under PISA MaxScore: 220.3 ms vs BM25 8.3 ms; 4,326 vs 739 MB index (MS MARCO, k = 1,000) · E4 · learned sparse · 2021 · VERIFIED · S-G1-10
- CL-G1-7 · Lucene skip data carries competitive (freq, norm) pairs to skip uncompetitive docs safely · E4 · lexical · 2024 · VERIFIED · S-G1-02
- CL-G1-8 · Our model: T2 reads ≈ 250 (100–600) per shard-query; IOPS ≈ 19% (≤ 42%) · E5 · lexical/T2 · 2026-11-30 · UNVERIFIED (to measure)
- CL-G1-9 · The lexical gate passes 30–60% of cosmetic refreshes (+8,000–16,100 re-inserts/s; +3.0–6.1 TB/day) · E5 · lexical/write path · 2026-11-30 · UNVERIFIED

### Glossary

- **tf′ / len′**: folded (simple BM25F) term frequency and length: weighted sums over streams, computed at index time.
- **Pareto (tf′, norm) set**: the non-dominated (frequency, length-code) pairs of a block, page or list; the stats-independent source of upper bounds (alias: Lucene "competitive impacts").
- **Rank-safe**: pruned top-k equals exhaustive top-k.
- **Essential / non-essential terms**: MaxScore's partition by cumulative upper bound against θ.
- **Page summary**: per 4 KiB T2 page, the RAM-resident first/last ordinal and Pareto set.
- **Impact prefix**: per long T2 list, the top-M postings by partial impact plus a residual bound; certified pass 1.
- **Lexical gate**: the reference-based rule deciding whether a refreshed version's lexical view is CARRIED or re-inserted.
- **`text` / `nav` families**: BM25F-folded main list; title/URL/host list (T0).
- **Alias:** "block-max MaxScore" = BMM; "BMW" = block-max WAND; "SaaT" = score-at-a-time; "DAAT" = document-at-a-time.

### Contracts

- CT-G1-01 `AnalyzerDefinition` · G1 → E2, H1/H2, F5, K1 · versioned, deterministic, in every manifest
- CT-G1-02 `lexical` column · E2 (G1 definition) → G5 builders, gate, K1 · token stream + bag digest + rare terms
- CT-G1-03 `LexicalView` segment + readiness · G5 build (G1 format) → replicas, P3/P4, E5 · stats-independent; T2 pages + summaries + prefixes
- CT-G1-04 `LexicalQuery` · H2 → shards (inside CT-H2-2) · term weights, scoring version, stats_gen, heaps, mode, cost cap
- CT-G1-05 `LexicalCandidates` · shard → H2/H3 (CT-H3-01) · u32 scores, `scores_comparable`, coverage `{exact, early_terminated, pages_read}`
- CT-G1-06 `ScoreOrdinals` (C1) · shard → H3 D3 · exact in RAM tiers; flagged bound in T2
- CT-G1-07 `LexicalGate` · G1 → E2, G5, K2 · D_rare, ε, nav rule, carry ages
- CT-G1-08 `TermStatsLookup` · G5 stats build → stats service → H1/H2 · df_global, df_tier per term; absent ⇒ df = 1
- Changed: CT-G5-05 consumers (CF-G1-2); CT-H2-2 query representation includes CT-G1-04; CT-G5-06 sourced from CT-G1-08

### Invariants

- INV-G1-a (new) rank safety · INV-G1-b (new) stats-independent bytes · INV-G1-c (new) one analyser · INV-G1-d (new) no hidden new rare term
- Confirmed: INV-4 (deny before heap insertion), INV-11, INV-20, INV-24, INV-46; B2 D4's "residence changes latency, never recall" proposed for numbering with INV-G1-a

### Conflicts

- CF-G1-1 · `39_G5` D2/§1.2 central volume vs D8 lexical gate · proposed: gate defines the lexical key; G5 updates central estimate after measurement
- CF-G1-2 · `39_G5` D10/CT-G5-05 "shards (score overlay)" vs D9 broker term weights · proposed: D9
- CF-G1-3 · `42_H3` D3/§6.6 completion "tens of µs" vs T2 NVMe reads · proposed: count T2 reads or CC on T0+T1
- CF-G1-4 · `13_B2` `lex_ssd_reads_per_shard_query` 64 vs 250 · proposed: worksheet delta, measure
- CF-G1-5 · `38_G4` D6 df_min vs D10 lead-rule definition · proposed: D10 (refinement)
- CF-G1-6 · `39_G5` A-G1-2 / `13_B2` D4 / `38_G4` block metadata vs page-level summaries in T2 · proposed: D6
- Resolved here: CF-077 (D8); sides with `38_G4` in CF-G4-1

### Open questions

- OQ-G1-1 bytes per posting on our corpus · OQ-G1-2 T2 reads per shard-query (partly OQ-061) · OQ-G1-3 gate pass rate and D_rare/ε (sets OQ-122's volume) · OQ-G1-4 positions-on-leads · OQ-G1-5 SE-Asian script segmentation at C0 (§Q candidate) · OQ-G1-6 query-term cap · OQ-G1-7 stats lookup placement
- Closed: OQ-122 (D8), OQ-137 (D8), OQ-G4-2 (D10), OQ-H3-1 (D9); G5 A-G1-1…5 answered

### Risks

- RK-G1-1 · Measured bytes per posting ≥ 2.0 with the +10 postings/doc (identifier compounds) → T1 over its 17.7 GB slack · medium · +1 T1 shard per replica (≈ +5 nodes ≈ $40k/month) · REQ-G1-03
- RK-G1-2 · T2 common-only queries fail prefix certification often → IOPS saturation · medium · prefixes to RAM; cache; routing · REQ-G1-10/11
- RK-G1-3 · Lexical CPU on long agent queries exceeds the T0 share (8 of 20 ms) · medium · term cap, BMW for short, codec profile · REQ-G1-20, REQ-G1-24
- RK-G1-4 · The gate hides a new identifier (D_rare too high) · low · new-literal slice · REQ-G1-13
- RK-036 (existing) · mitigated in part by D6 (tier routing via df_tier, prefixes)

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)

- DI-G1-1 · B2: `lex_ssd_reads_per_shard_query` 64 → 250 (range 100–600); recompute `ssd_iops_util_t2`
- DI-G1-2 · B2: new `lex_ram_meta_t2` ≈ 2.6 B/doc (optional +2.3 filters); `ram_per_doc_t2` 232 → ≈ 235; still 28 shards
- DI-G1-3 · B2: `unique_terms_per_doc` 450 → 475 (T0: `nav` + identifiers), 460 (T1/T2: identifiers)
- DI-G1-4 · B2: `bytes_per_posting` expected 1.2–1.5 (keep 2.0 until REQ-G1-03); new rows `lex_codec_bits_docid`, `lex_codec_bits_tf`
- DI-G1-5 · B2/E1: stored `lexical` column ≈ 2 KB/doc (`lexical_col_bytes`); analysis 30 µs/doc (`lex_analyze_us`)
- DI-G1-6 · G5/B2: gate pass rate 0.3–0.6 of cosmetic refreshes (`lex_gate_pass_cosmetic`) → `stage_index_upserts_per_s` + 8.0k–16.1k
- DI-G1-7 · G5: CT-G5-05 consumed by the stats service; manifest names `analyzer_id`, `scoring_version`, layout version; P3 Pareto recompute
- DI-G1-8 · H2: build CT-G1-04 (analysis + weights) in the classify stage; validate stats_gen; term cap 32
- DI-G1-9 · H3: `scores_comparable = release_global` (doc mode), `within_tier` (passage mode); count T2 completion reads
- DI-G1-10 · G4: T2 interval skipping at page granularity; lead-rule L as D10
- DI-G1-11 · F5: reuse CT-G1-01 for entity name/alias FTS (RK-028)
- DI-G1-12 · K1: exhaustive-vs-pruned audit per tier; new-literal slice; positions-on-leads measurement; QC-01 `nav`/anchor slice
- DI-G1-13 · *(omitted from the public edition)*
