# Part VIII — Indexing

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §VIII.0 Overview: the web-index build and publication stack

**Role in HLD v2.** Part VIII specifies the web-index stack of §III.1: the two boxes "web-index build & publication" and "web-index serving replicas" of the component register (§III.2), plus the entity-page renderer that ADR-026 adds inside the build box. The stack turns the document table's derived columns into immutable, content-addressed segments, publishes every value tier, view and component of a region as one release every Δ ≈ 60 s, and answers shard queries for §IX.2. It is first-principles throughout (Q-5): every mechanism below is PROPOSED unless it is labelled otherwise.

**Paths served** (§III.3).
- **Write W5–W6.** Document-table cut `V_n` → per-tier view builds (lexical §VIII.1, embeddings §VIII.2, vector §VIII.3, filter §VIII.4) → P1 cut → P2 build → P3 readiness → P4 manifest → P5 fenced CAS → P6 per-region activation → P7 retire (§III.7, implemented in §VIII.5).
- **Feed E4.** FC-2 (§III.8) → the entity-page renderer → a synthetic observation → the document table → a release that records `ke_cut K_n` (§VIII.5).
- **Read.** About `H:fanout_per_exec` = 38.7 shard RPCs per retrieval execution (design point, one replica), each running the lexical, dense and filter generators in one shard process at one bound release (§IX.2).
- **Removal.** Deny-set checks before any heap or top-k, deletion bitmaps at build, purge rewrites and substitutes within RM2 (§III.10).

**Boxes inside the stack** (`Y13` §4.3; drawn in HLD v2 without changing its shape, `Y7` §4.4): the per-shard lexical, vector and filter views; a term-sharded statistics lookup per region (CT-304); a segment store per region; the release coordinator and registry; a serving directory per region (CT-327); a pin pool (CT-331); the T2-only presence filter on the router tier (CT-330); and the entity-page renderer (CT-378).

**Seams.**
- Wire fields are Part I's (§I.6.1 Search, §I.6.2 Contents, §I.6.3 Find Similar, §I.6.9 Snapshot); query classes and routing policy are §II.4's; numbers are Appendix H's (§H.3).
- Identities, read sets, publication protocols, feeds, removal and regions are Part III's (§III.4, §III.6, §III.7, §III.8, §III.10, §III.13). §VIII.5 owns the release manifest content, the registry, the fenced CAS, required and optional views, cross-region transport (Q-38 C2) and the entity-page renderer (ADR-026).
- Derived columns, the model-serving plane, change propagation and migrations are Part VI's (§VI.2, §VI.3, §VI.4, §VI.5). Selection and the TierPlan are §V.3's; metadata encodings are §V.2's.
- Read-set binding, hedging and deadlines are §IX.2's; fusion is §IX.3's. KE projections in G4 formats are served by §VII.5.
- Value tiers T0·T1·T2 are mutually exclusive, with T2 postings on NVMe (HD-12, Q-38). The T2 dense index-recall floor is 0.90 (Q-39(c); REQ-X2-26, §VIII.3). Shards hold no term-statistics table (REQ-X2-25, §VIII.1). Engines are specified at contract level (HD-4); Part XIV makes the build-vs-buy choice.

**Patterns shared by all five sections** (`Y7` §4.3). One ordinal space per segment in URL sort-key order, shared by every view. Exact or declared, never silently approximate (INV-8). Integer arithmetic with `doc_key` ties, so hedged replicas agree byte for byte. Ineligible documents never set a threshold. Change gates compare against the indexed reference, not the previous observation. Residence changes latency, never recall. Immutable artifacts, one manifest, forward-only publication.

No REQ is allocated to §VIII.0.

## §VIII.1 Lexical index

### §VIII.1.1 Problem & product contract

- **In scope.** The per-segment, document-ordered inverted index (the lexical view) in every value tier; the one analyser shared by documents, queries and KE alias search; BM25F scoring and rank-safe block-max MaxScore at the shard; global statistics delivered as query term weights; the lexical change gate; T2 postings on NVMe.
- **Out of scope.** The segment lifecycle and publication (§VIII.5); filter structures (§VIII.4); query understanding (§IX.1); fusion and score completion policy (§IX.3); learned sparse retrieval before C2.
- **Assumptions** (E5, PROPOSED; `35_G1` framing): codec yield 1.2–1.5 B/posting expected, sized at 2.0; a 4 KiB page holds ≈ 2,048 postings; ≈ 20 base segments per T2 shard; the stored `lexical` column is ≈ 2 KB/doc; 30–60% of cosmetic refreshes pass the gate.
- **The hard part.** Returning the exact BM25 top-k_s per shard over 10¹¹ documents, with 90% of them on NVMe, while a daily statistics rotation never invalidates a stored byte.

The component is the literal-precision generator behind §I.6.1 Search (identifiers, names, `includeText`, phrases), §I.6.8 code context and KE name and alias search (§VII.5).

### §VIII.1.2 Requirements

**Functional** (the top three first).

- **REQ-G1-04 (MUST)** `stage: S0` The lexical top-k_s per shard is rank-safe (§6.3 [§VIII.1.7.1] rules 1–6), unless the plan sets a `cost_cap`, in which case coverage reports `exact = false`. *Acceptance:* the nightly exhaustive-vs-pruned audit per tier shows identical `doc_key` lists and scores on ≥ 10⁴ sampled queries. *(source: `35_G1`)*
  - *Amended (O5-hybrid-10; `35_G1` §6.3):* the rank-safety rules are §VIII.1.7.1's seven; rule 7 is the declared `cost_cap` exception (`exact = false`) that this REQ states.
- **REQ-G1-14 (MUST)** `stage: S0` One analyser definition (CT-G1-01) is used for the `lexical` column, query analysis and KE name/alias FTS. It includes identifier catenation and the code profile. *Acceptance:* a QC-02/QC-09 fixture (`gpt-4o-mini`, `CVE-2026-1234`, `numpy.linalg.norm`, `UA599`) matches whole and split forms in every tier. *(source: `35_G1`; ADR-039)*
- **REQ-G1-05 (MUST)** `stage: S0` Ineligible documents (filtered, masked at R, denied at E) never enter a heap or influence θ. *Acceptance:* a fixture with a top-scoring denied document and a top-scoring masked document returns neither and the same eligible top-k as exhaustive. *(source: `35_G1`)*
- **REQ-G1-01 (MUST)** `stage: S0` Every segment's lexical view is document-ordered over the segment's shared ordinals in the G4 sort-key order, with per-segment dictionaries giving the exact per-segment df. *Acceptance:* the readiness check verifies ordinal order and df against a recount on sampled terms. *(source: `35_G1`)*
- **REQ-G1-02 (MUST)** `stage: S0` No lexical byte depends on `CollectionStats` or (k1, b). Postings store tf′ and a norm byte; block, page and list metadata store Pareto (tf′, norm) sets. *Acceptance:* rotating `stats_gen` on a fixture changes no segment checksum, and the pruned results still equal exhaustive. *(source: `35_G1`)*
- **REQ-X2-25 (MUST)** `stage: S0` Shards hold no term-statistics table. Term weights and `stats_gen` travel with the query. *Acceptance:* shard RAM inventory, and a `stats_gen` mismatch returns `BAD_QUERY`. *(source: `59_X2`, was REQ-X2-DIP-11, `dataflow-index-publication`)*
- **REQ-G1-08 (MUST)** `stage: S0` H2 analyses queries with R's `analyzer_id` and ships fixed-point term weights from R's `stats_gen`. Shards refuse mismatches with `BAD_QUERY`. *Acceptance:* a mismatched fixture is refused, and the lexical-generator skip is disclosed. *(source: `35_G1`)*
- **REQ-G1-09 (MUST)** `stage: S0` The stats lookup (CT-G1-08) returns df_global and df_tier for every term in R's generation, with absent ⇒ df = 1. Its outage skips the lexical generator with a declared reason and never guesses. *Acceptance:* a chaos drill. *(source: `35_G1`)*
- **REQ-G1-12 (MUST)** `stage: S0` The lexical gate (CT-G1-07) decides the lexical view key: re-insert on an added term with df ≤ D_rare, a `nav` change, a BM25 mass change > ε, or carry age > the tier maximum; otherwise CARRY with lineage. *Acceptance:* gate fixtures for each rule; the re-insert rate is reported per tier. *(source: `35_G1`)*
- **REQ-G1-13 (MUST)** `stage: S0` K1 runs a new-literal probe slice: identifiers added by cosmetic refreshes are lexically retrievable in the next release carrying the version. *Acceptance:* ≥ 99.9% retrievable. *(source: `35_G1`)*
- **REQ-G1-15 (MUST)** `stage: S0` T1/T2 phrase matches return `phrase_verified = false`, and verification against stored content happens before any result is presented as an exact phrase or includeText match. *Acceptance:* a phrase fixture in T2. *(source: `35_G1`)*
- **REQ-G1-17 (MUST)** `stage: S0` Filter composition follows D10's [§VIII.1.7.4] lead rule and skips blocks (T0/T1) and pages (T2) outside include intervals before decode or I/O. *Acceptance:* coverage shows the skipped pages; S-QC13 shows zero filter violations. *(source: `35_G1`)*
- **REQ-G1-18 (MUST)** `stage: S0` A shard scan supports ≥ 2 heaps, with pruning against the minimum applicable θ. *Acceptance:* a two-heap fixture equals two exhaustive runs. *(source: `35_G1`)*
- **REQ-G1-19 (SHOULD, C1)** `stage: S4` `ScoreOrdinals` completion is exact in RAM tiers. In T2 it is exact within the page budget, otherwise it returns a flagged bound. *Acceptance:* H3's CC fixture. *(source: `35_G1`; ADR-013)*
- **REQ-G1-21 (MUST)** `stage: S0` Field weights v_s, the tf′ cap, the norm encoding, `analyzer_id` and the codec profile are layout constants. Changing any of them is a structural release with K1 gate evidence. *Acceptance:* the manifest checker refuses mixed layout versions within one view. *(source: `35_G1`)*
- **REQ-G1-22 (MAY, C2)** `stage: S6` A learned sparse T0 generator may be enabled per class only after a K1 slice shows gain over BM25 + dense fusion, within a per-generator CPU cap. *Acceptance:* the gate record. *(source: `35_G1`)*
- **REQ-G1-23 (SHOULD)** `stage: S0` The `nav` family exists in T0 and the anchor stream is folded at base compaction (C1), never per release. *Acceptance:* the QC-01 slice; no anchor-driven re-inserts. *(source: `35_G1`)*
- **REQ-G1-24 (MUST)** `stage: S0` Queries with more than 32 analysed scoring terms keep the 32 highest-IDF terms and declare `query_terms_truncated`. *Acceptance:* a fixture. *(source: `35_G1`)*
- **REQ-G1-07 (MUST)** `stage: S0` The P3 readiness check recomputes Pareto sets for sampled blocks and pages and refuses a segment with any non-dominating bound. *Acceptance:* a seeded too-low bound is refused. *(source: `35_G1`; ADR-013)*

**Non-functional** (each links forward to its deep dive, drills and metrics).

- **REQ-G1-06 (MUST)** `stage: S0` Scoring is fixed-point integer arithmetic with deterministic rounding. Ties break on `doc_key`. *Acceptance:* byte-identical shard responses across two ISAs and two replicas on a replay set. *(source: `35_G1`)* → §VIII.1.7.1, §VIII.1.9, §VIII.1.11
- **REQ-G1-10 (MUST)** `stage: S0` T2 postings use 4 KiB pages with RAM summaries and inline short lists. Pages read per shard-query are reported in coverage and measured. *Acceptance:* the K2 histogram exists; `lex_ssd_reads_per_shard_query` is updated from measurement. *(source: `35_G1`)* → §VIII.1.7.3, §VIII.1.9, §VIII.1.11
- **REQ-G1-11 (SHOULD)** `stage: S0` Long T2 lists (> 64 pages per segment) carry impact prefixes with residual Pareto sets, and pass-1 certification falls back to full traversal when it fails. *Acceptance:* a common-only query fixture is exact with prefix reads ≤ 600. *(source: `35_G1`)* → §VIII.1.7.3, §VIII.1.9, §VIII.1.11
- **REQ-G1-03 (MUST)** `stage: S0` Bytes per posting and dictionary overhead are measured per tier on a ≥ 10⁸-document stratified sample before the worksheet changes `bytes_per_posting` (2.0) or `lex_dict_overhead` (1.1). *Acceptance:* measurement rows in the worksheet with sample id. *(source: `35_G1`)* → §VIII.1.7.3, §VIII.1.9, §VIII.1.11
- **REQ-G1-20 (MUST)** `stage: S0` The lexical CPU and pages-read lines are measured per tier and fed back to the worksheet (`cpu_ms_shard_*` split). *Acceptance:* K2 dashboards; REQ-B2-16 rows. *(source: `35_G1`; ADR-014)* → §VIII.1.7.3, §VIII.1.9, §VIII.1.11
- **REQ-G1-16 (SHOULD)** `stage: S0` K1 measures the position offsets of QC-02/QC-03 phrase hits in T0 to decide the positions-on-leads lever. *Acceptance:* the slice report. *(source: `35_G1`)* → §VIII.1.7.3, §VIII.1.9, §VIII.1.11

### §VIII.1.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Lexical postings, one copy | 103.0 TB, all served docs | derived | ≈ 30% of serving RAM: T0/T1 in RAM, T2 on NVMe | `H:lexical_bytes_all_docs` · design point |
| Lexical bytes per doc | 2,990 (T0) · 990 (T1/T2) bytes/doc | derived | positions in T0 only; `nav` family in T0 only | `H:lex_bytes_t0`, `H:lex_bytes_t1` · design point |
| T2 NVMe reads | 250 reads per T2 shard-query (band 100–600) | derived | 4 KiB pages, RAM page summaries, impact prefixes | `H:lex_ssd_reads_per_shard_query` · design point |
| T2 NVMe IOPS use | 13.8% per node at primary peak | derived | no separate lexical fleet; lite touches T2 on under-fill only | `H:ssd_iops_util_t2` · design point |
| Lexical CPU share | 8 / 5 / 6 ms per shard-query (T0/T1/T2) of 20 / 10 / 15 | derived (unmeasured) | MaxScore for long queries; 32-term cap | `H:cpu_ms_shard_lex_t0`…`t2` · design point |
| T2 node RAM fill | 90.0% of usable RAM per node (93.9 GiB to the alarm) | derived | no per-shard statistics table; page-level (not block-level) summaries | `H:t2_node_ram_fill` · design point |
| Gate re-insert share | 0.45 of cosmetic refreshes (band 0.30–0.60) | derived (unmeasured, CL-652) | central segment volume; gate constants are versioned | `H:lex_gate_reinsert_share` · design point |
| Bytes per posting | 2.0 bytes | hypothetical | sizing until REQ-G1-03 measures it | `H:bytes_per_posting` · all scenarios |

### §VIII.1.4 Interfaces / API

**Core entities.**
- `AnalyzerDefinition`: the versioned tokenisation, normalisation and identifier rules, named by `analyzer_id`.
- The `lexical` column: one analysed token stream per `(doc_key, obs_id)`, an E2 derived column with G1 as definition owner.
- `LexicalView`: the per-segment dictionary, postings, page summaries, positions (T0) and readiness record.
- `LexicalQuery` / `LexicalCandidates`: term weights in, scored `doc_key`s and coverage out.

**Contracts produced** (field-level definitions in §III.15): CT-297 `AnalyzerDefinition`; CT-298 the `lexical` column; CT-299 `LexicalView` and its readiness; CT-300 `LexicalQuery`, carried inside the shard RPC CT-222; CT-301 `LexicalCandidates`; CT-302 `ScoreOrdinals` (C1 completion for §IX.3); CT-303 `LexicalGate`; CT-304 `TermStatsLookup`.

**Contracts consumed.** CT-066 (the manifest names `analyzer_id`, `scoring_version`, layout version and `stats_gen`); CT-329 `CollectionStats@gen`, consumed by the statistics service and the manifest, never by shards (ADR-013 item 4); CT-317 `FilterOrdinalSet`; CT-071 (deny set, probed before heap insertion); CT-065 (read-set token, validated per call); CT-109 content projections.

**Errors and declared exceptions.** A shard refuses an `analyzer_id` or `stats_gen` its release does not name with `BAD_QUERY`. Coverage reports `exact`, `early_terminated`, `pages_read` and `phrase_verified`; the request carries `generator_skipped:lexical_stats` or `query_terms_truncated` when they apply (INV-8). Versioning: `analyzer_id` and the scoring layout are manifest components, so a change is a structural release (§VIII.5).

### §VIII.1.5 Data model

- **`LexicalView` (per segment, immutable).** Families `text` (every tier) and `nav` (title, URL, host; T0 only). A front-coded dictionary with exact per-segment df, a list reference or an inline short list, the list-level Pareto set, and (T2) a page directory and impact-prefix reference.
- **Postings.** Ordinal-ascending 128-posting blocks; per block, the docid codec is the smaller of Elias–Fano and bit-packing, and tf′ is bit-packed. The block header carries first and last ordinal and ≤ 4 Pareto (tf′, norm) pairs. T2 groups ≈ 16 blocks into a 4 KiB page, and RAM keeps one ≈ 6-byte page summary per page.
- **Scoring layout.** tf′ = min(255, Σ_s v_s · tf_s) with integer stream weights (PROPOSED body 1, title 3, URL 2, code symbols 2, anchor 2 at C1); one norm byte per ordinal per family. k1, b and average lengths travel with the query.
- **The `lexical` column** (document table, ≈ 2 KB/doc): `analyzer_id`, per-field lengths, a local dictionary, the token stream, a bag digest and the rare-term list the gate reads.
- **`TermStats@gen`** (statistics service, term-sharded per region): term → (df_global, df_t0, df_t1, df_t2), with N and average lengths in the manifest component.
- **Partitioning and retention.** Document-partitioned inside each tier, co-located with the vector and filter views on the same ordinals; segment retention and garbage collection are §VIII.5's. Logically the view is a BM25F function; physically it stores only frequencies and norms, so no byte depends on statistics.

### §VIII.1.6 High-level design

1. **Write.** E2 analyses each admitted row version under `analyzer_id` into the `lexical` column (§VI.2).
2. **Write.** The lexical gate compares the new column with the *indexed* version and returns CARRY (overlay-only) or re-insert (§VIII.1.7.4).
3. **Write.** A G5 builder inverts the re-inserted rows of one tier-shard into a level-0 segment in G4's ordinal order (≈ 1 µs per posting) and writes the readiness record; P3 recomputes sampled Pareto sets.
4. **Read.** H2 analyses the query once with the bound release's `analyzer_id`, looks up df at its `stats_gen`, computes fixed-point weights and ships CT-300 inside the shard RPC.
5. **Read.** The shard validates `analyzer_id` and `stats_gen`, compiles the filter, chooses filter-led or term-led evaluation, runs block-max MaxScore across all segments of the release with one threshold per heap, probes the deny set before heap insertion, and returns CT-301 with coverage.
6. **On demand.** `ScoreOrdinals` completes scores for fusion (C1); a daily `CollectionStats` rotation is a structural release (§VIII.5).

```
 doc table ──analyse──▶ lexical column ──LexicalGate──▶ CARRY: overlay only
                                              │ re-insert
                                              ▼
                      G5 builder: invert → level-0 segment {dict, 128-blocks, Pareto(tf′,norm), T2 pages}
                                              ▼ readiness (bounds recomputed) → manifest
 query ─▶ H2: analyse(analyzer_id@R) ─▶ TermStatsLookup(stats_gen@R) ─▶ weights w_t
                                              ▼ CT-222 / CT-300
 shard: check ids ─▶ FilterOrdinalSet ─▶ lead rule ─▶ MaxScore over segments ─▶ deny ─▶ heap(s)
                                              ▼
                               LexicalCandidates + coverage ─▶ fusion (§IX.3)
```

```mermaid
flowchart TD
  DT[document table] -->|analyse| LC[lexical column]
  LC --> G{LexicalGate}
  G -->|CARRY| OV[doc-to-obs overlay]
  G -->|re-insert| B[G5 builder: level-0 segment]
  B --> RD[readiness: bounds recomputed] --> MF[manifest]
  Q[query] --> H2[H2: analyse at R] --> TS[TermStatsLookup at stats_gen] --> W[fixed-point weights]
  W --> SH[shard: ids checked]
  SH --> FO[FilterOrdinalSet] --> LR[lead rule] --> MS[block-max MaxScore] --> DN[deny before heap]
  DN --> CA[LexicalCandidates + coverage] --> FU[fusion]
```

### §VIII.1.7 Deep dives

#### §VIII.1.7.1 Rank safety

*Discharges* REQ-G1-06 and the exactness of REQ-G1-04. *Invariant:* INV-150.

A shard's lexical top-k_s equals exhaustive evaluation when seven rules hold (`35_G1` §6.3). (1) Every bound is at least the exact integer contribution of any posting it covers, computed with the same rounding. (2) The threshold θ is set only by eligible documents: those that pass hard filters, are live in the deletion overlay and are not denied; others never enter a heap. (3) Ties break on `doc_key`, which is unrelated to ordinal order, so a block is skipped only when Σ UB < θ, strictly. (4) All segments of the shard at R feed the same heaps, so the result is independent of segment order. (5) With several heaps, a block is skipped only below every applicable θ (the minimum by default). (6) Weights, average lengths, k1, b and `stats_gen` come from the request, and integer arithmetic makes replicas and ISAs agree. (7) The only exception is a plan's explicit `cost_cap`, declared as `exact = false`; wall-clock time never truncates lexical work, and lateness is §IX.2's.

**Chose** block-max MaxScore (long agent queries of 7.6–12.7 terms and k_s of 12–43). **Switch when** a K1 measurement shows block-max WAND faster for queries of ≤ 3 terms, which is a measured option, not a correctness change.

#### §VIII.1.7.2 Statistics-independent bytes and global statistics as query weights

*Discharges* REQ-G1-02, REQ-G1-08, REQ-G1-09 and REQ-X2-25. *Invariants:* INV-151, INV-152, INV-11.

Postings store tf′ and a norm byte, and block, page and list metadata store Pareto (tf′, norm) pairs, never scores. Bounds are computed per query under the query's own parameters, so rotating statistics or tuning (k1, b) rebuilds nothing. A vocabulary-wide df table (50–360 GB) would take half or more of a T2 node's 93.9 GiB headroom to the RAM alarm (90.0% fill, `H:t2_alarm_headroom_gib`) and at its upper end exceed it, while a shard needs only the 8–12 query terms' weights. G5 therefore publishes one global `CollectionStats` generation a day to a term-sharded statistics service; H2 looks terms up, ships fixed-point weights, and shards check `stats_gen`. Unseen terms take df = 1. A lookup outage skips the lexical generator with a declared reason and never guesses. **Chose** weights-with-the-query. **Switch when** never for correctness; the service's placement (one replicated service per region) may change without touching the build.

**Tenant-private corpora (C3; SC-031, §XI.3; REQ-X9-07; ADR-077 item 4; `69_X9` D4 and §1.7 DD2).** A corpus is built by the same pure builders and analyser as a public shard, but its lexical statistics are **corpus-local**. They are computed at each corpus version and published with the corpus manifest (`stats_id`, CT-X9-2), never in `CollectionStats` or the statistics service. Corpus df is smoothed toward the bound public release's df with a pseudo-count of N₀ = 10⁴ documents (PROPOSED), so a 10³-document corpus scores sanely and a 10⁷-document corpus is barely affected. The flow is one-way, public → tenant only: public `CollectionStats`, `TermStatsLookup` (CT-304) and `FilterStatistics` (CT-319) never include a corpus document, and corpus statistics are readable only by the owning team (INV-X9-c; `69_X9` §1.7 DD1 channel 3). A corpus's lexical list therefore carries `scores_comparable = corpus_local` and enters fusion as its own RRF input (§IX.3), never by raw score against a public list. *Switch when* multi-corpus requests exceed 20% and K1 shows RRF dilution across one tenant's corpora: a DFS pre-phase across that tenant's own selected corpora, never across the privacy boundary.

#### §VIII.1.7.3 T2 postings on NVMe, bytes per posting and positions

*Discharges* REQ-G1-10, REQ-G1-11, REQ-G1-03, REQ-G1-20 and REQ-G1-16. *Invariant:* INV-150 (residence changes latency, never recall).

The NVMe cost unit is the 4 KiB page, so RAM keeps one summary per page (first and last ordinal plus Pareto pairs, ≈ 2.6 B/doc in T2), not per block. Lists of at most one page are inlined in their dictionary block, so a rare term costs one read per base segment. Lists longer than 64 pages per segment carry an impact prefix plus a residual Pareto set; pass 1 over the prefixes certifies the top-k when θ ≥ Σ residual bounds, and otherwise the shard falls back to full traversal, still exact. The read model gives 20–80 reads for a rare literal and 100–600 for common-only queries; sizing uses 250. Bytes per posting are sized at 2.0 and measured on a ≥ 10⁸-document sample before the worksheet changes. Positions exist in T0 only (in every tier they would cost ≈ 196 TB per replica); T1/T2 phrase matches are conjunctive and flagged `phrase_verified = false`, and K1 measures phrase-hit offsets to decide the positions-on-leads lever. **Chose** page summaries and prefixes. **Switch when** prefix certification fails often enough to breach the T2 IOPS line: promote prefixes to RAM or cache, as `35_G1` §9 #5 states.

#### §VIII.1.7.4 The lexical gate and the filter lead rule

*Discharges* REQ-G1-12, REQ-G1-13 and REQ-G1-17. *Invariants:* INV-153, INV-20.

Vectors follow material changes only (INV-24). If lexical did the same, Search would match old words until a material change arrived; if it followed every cosmetic change, ≈ 10.1 TB/day of extra segment bytes would follow. The gate compares the new column with the **indexed** version and re-inserts only on an added term with df ≤ D_rare, a `nav` change, a BM25-weighted change mass above ε = 2%, or a carry older than the tier maximum; otherwise it carries with `CARRIED` lineage, and hydration still reads the new observation. A new rare term can therefore never hide behind a carry. Filters compose by a cost-based lead: filter-led iff the exact filter count m ≤ L (L = the minimum df of required terms; ¼ of the rarest df with none; capped at 5×10⁴ in T2), otherwise term-led pruning that skips blocks (T0/T1) or pages (T2) outside the include intervals before decode or I/O. **Chose** a reference-based gate. **Switch when** the new-literal slice falls below 99.9%: lower D_rare by a gate-version bump.

### §VIII.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Document-ordered blocks in URL order (chosen) vs frequency-grouped whole lists | `advance`, block skipping, filter-led evaluation and NVMe paging need document order | never at this scale | ADR-013 |
| Pareto (tf′, norm) bounds (chosen) vs precomputed block max scores | stored scores die at every statistics rotation | — | ADR-013 |
| Query-shipped weights (chosen) vs a df table on every shard | 50–360 GB per shard against 93.9 GiB of T2 headroom to the RAM alarm | — | ADR-013 |
| T2 on NVMe with page summaries (chosen) vs T2 in RAM | RAM T2 costs ≈ +56% and was ruled out (Q-38) | prefix certification failures breach IOPS | ADR-014 |
| Reference-based gate (chosen) vs re-insert on every cosmetic refresh | +10.1 TB/day of segment bytes | the new-literal slice fails | ADR-015 |
| No learned sparse at C0/C1 (chosen) vs a learned sparse generator | ≈ 6× index and ≥ 25× DAAT CPU; English-only | a C2 slice shows gain within a CPU cap | — |
| Document partitioning (chosen) vs term partitioning | co-located filters, deletions and completion | never | — |

### §VIII.1.9 Failure modes & drills

Drill ids qualify `35_G1` §9's rows with the row id (`G1-FD-n` is `35_G1` §9 #n).

| Fault | Detection (item-11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A builder writes a too-low block bound | exhaustive-vs-pruned audit; P3 recompute | refuse at P3; forward release without it; rebuild | INV-150 | G1-FD-1 |
| Broker and shard disagree on `stats_gen` | `BAD_QUERY` counter | H2 re-resolves from R; rotation switches per release | INV-11 | G1-FD-2 |
| Query analysed with another `analyzer_id` | `BAD_QUERY` counter | H2 uses R's analyser; an upgrade is structural | INV-152 | G1-FD-3 |
| A T2 device slows 5× | `pages_read`, device queue time, shard p95 | hedge at p95; lite skips T2; promote prefixes | INV-150 (latency only) | G1-FD-4 |
| A viral common-only query hits T2 | IOPS > 50%; prefix certification failures | prefixes; result cache; declared cost cap only where planned | INV-8 | G1-FD-5 |
| A denied document scores first | deny-probe ordering test; RM1 drill | deny before heap insertion; hydration re-check | INV-4 | G1-FD-6 |
| The gate carries a new identifier | new-literal slice | lower D_rare; backfill re-insert | INV-153 | G1-FD-7 |
| A breaking term is absent from the statistics (df = 1) | per-release df delta monitor | early rotation; QC-07 slice | INV-11 | G1-FD-8 |
| A T0 replica cold-starts | load time | serve from in-sync peers | INV-161 | G1-FD-9 |
| A 60-term agent query | analysed-term count | keep the 32 highest-IDF terms; declare | INV-8 | G1-FD-10 |
| The statistics lookup is down | lookup error rate | skip the lexical generator loudly | INV-8 | the REQ-G1-09 chaos drill |

### §VIII.1.10 Evolution

- **v0** (one host, 5×10⁶ docs): one tier in RAM, positions everywhere, the same analyser, codec, stats-as-weights and gate; the statistics lookup is an in-process map. The contracts CT-297…304 are already the design-point ones.
- **Design point:** T2 paging and prefixes, daily statistics, the gate, `nav` in T0. At C0, Thai, Lao, Khmer and Myanmar use UAX #29 default word boundaries, with recall flagged per script in a K1 slice, and v0 measures those scripts' corpus share (ADR-013 item 9; Q-43(e)). C1 adds the anchor stream at base compaction and dictionary segmentation for scripts that need it, as an analyser upgrade (`analyzer_id` change → column backfill → structural release); C2 may add a gated learned sparse T0 generator.
- **100×:** more shards per tier through G5's buckets; reads per shard-query stay roughly constant because prefixes and inline lists bound them; the statistics service shards further as the vocabulary grows sublinearly.
- **Deliberately not built:** a separate lexical fleet, term partitioning, stemming, and a per-shard statistics table. Each breaks co-location, exactness or the T2 RAM line. Nor is an exhaustive "every page containing this token" mode: lexical retrieval is a rank-safe top-k_s per shard (§VIII.1.7.1), and an enumeration request on synchronous Search carries `RESULTS_NOT_EXHAUSTIVE` (REQ-H1-12, §IX).

### §VIII.1.11 Observability & evaluation

- **Correctness:** the nightly exhaustive-vs-pruned audit per tier; P3 bound recompute refusals; `BAD_QUERY` count by cause.
- **Cost:** lexical CPU per shard-query per tier (the split line of `H:cpu_ms_shard_lex_t0`…`t2`); `pages_read` histogram, device queue time, T2 IOPS utilisation and prefix certification failure rate.
- **Freshness and gate:** re-insert rate per tier; the new-literal probe slice (≥ 99.9%); per-release df delta for surging terms. The lexical view never waits on GPUs, so it carries lane L1i alone during a write-GPU incident (§III.5).
- **K1 gate classes** (ADR-065 item 4; §XII.1): data releases pass class D; an analyser, scoring layout or statistics-generation change is class M; gate constants (D_rare, ε) are class P.

### §VIII.1.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (run → observable result) | Kind | Layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-G1-04 | S0 | nightly exhaustive-vs-pruned audit, ≥ 10⁴ sampled queries per tier → identical `doc_key` lists and scores | deterministic | L6 | — |
| REQ-G1-14 | S0 | QC-02/QC-09 identifier fixture → whole and split forms match in every tier | deterministic | L1 | — |
| REQ-G1-05 | S0 | top-scoring denied and masked documents → neither returned; eligible top-k equals exhaustive | deterministic | L1 | — |
| REQ-G1-01 | S0 | sampled-term recount at readiness → ordinal order and per-segment df match | deterministic | L1 | — |
| REQ-G1-02 | S0 | `stats_gen` rotation on a fixture → no segment checksum changes; pruned = exhaustive | deterministic | L1 | — |
| REQ-X2-25 | S0 | shard RAM inventory → no term-statistics table; `stats_gen` mismatch → `BAD_QUERY` | deterministic | L2 | — |
| REQ-G1-08 | S0 | mismatched `analyzer_id` or `stats_gen` → `BAD_QUERY`; the lexical-generator skip is disclosed | deterministic | L2 | — |
| REQ-G1-09 | S0 | stats-lookup chaos drill → lexical generator skipped with a declared reason, no guessed df | deterministic | L7 | — |
| REQ-G1-12 | S0 | one gate fixture per rule → re-insert or CARRY as specified; re-insert rate reported per tier | deterministic | L1 | — |
| REQ-G1-13 | S0 | K1 new-literal probe slice → ≥ 99.9% retrievable | agentic | L6 | — |
| REQ-G1-15 | S0 | T2 phrase fixture → `phrase_verified = false` and verification before presentation | deterministic | L4 | — |
| REQ-G1-17 | S0 | filtered run → coverage shows skipped pages; zero filter violations | deterministic | L6 | S-QC13 |
| REQ-G1-18 | S0 | two-heap fixture → equals two exhaustive runs | deterministic | L1 | — |
| REQ-G1-19 | S4 | H3 convex-combination fixture → exact in RAM tiers; flagged bound past the T2 page budget | deterministic | L2 | — |
| REQ-G1-21 | S0 | two layout versions in one view → manifest checker refuses | deterministic | L1 | — |
| REQ-G1-22 | S6 | gate record → K1 slice gain within the per-generator CPU cap before enablement | agentic | L6 | — |
| REQ-G1-23 | S0 | QC-01 slice → gain recorded; zero anchor-driven re-inserts | agentic | L6 | — |
| REQ-G1-24 | S0 | 33-term query → 32 highest-IDF terms kept; `query_terms_truncated` declared | deterministic | L1 | — |
| REQ-G1-07 | S0 | seeded too-low bound → segment refused at P3 | deterministic | L1 | — |
| REQ-G1-06 | S0 | replay set on two ISAs × two replicas → byte-identical shard responses | deterministic | L4 | — |
| REQ-G1-10 | S0 | K2 pages-read histogram exists; `lex_ssd_reads_per_shard_query` updated from measurement | deterministic | L7 | — |
| REQ-G1-11 | S0 | common-only T2 query → exact, ≤ 600 prefix reads | deterministic | L4 | — |
| REQ-G1-03 | S0 | ≥ 10⁸-document stratified sample → measured rows with a sample id before `bytes_per_posting` or `lex_dict_overhead` changes | deterministic | L7 | — |
| REQ-G1-20 | S0 | K2 dashboards per tier → REQ-B2-16 rows fed | deterministic | L7 | — |
| REQ-G1-16 | S0 | K1 slice report on T0 phrase-hit offsets exists | agentic | L6 | — |

**Part XIII walk REQs exercising this section:** REQ-X1a-08 (the continuous canary URL test, §XIII.1) and REQ-X1a-06 (the publish allocation the lexical level-0 build sits in, §XIII.1).

**Production-hardening hook** (`61_X4` §5.5; §XV.3). Day-one hook: statistics as weights travelling with the query (REQ-X2-25). Configured off at v0: T2 paging, impact prefixes and daily statistics. Simulation proof (N ≥ 2): two shards with a `stats_gen` mismatch return `BAD_QUERY`. Cashed in: S8.

### §VIII.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-644, 2025-05-05): in-memory lists, rare-term candidates with WAND-inspired pruning, postings grouped by frequency with variable-length gaps, more than 1.8 TB per 10⁹ documents before a > 50% cut.
> - **UNKNOWN** (OQ-004, as of 2026-11-29): the current lexical engine at 10¹¹, the statistics scope, field weighting and whether a delta index exists.

## §VIII.2 Embeddings

### §VIII.2.1 Problem & product contract

- **In scope.** The embedding space as an immutable, content-addressed identity; the document and passage templates; the representation ladder (fp16 truth, int8 rescoring, binary codes); runtime equivalence certificates; the change gate with carry-forward lineage; query encoding once per execution; model selection, evaluation gates and migrations; vectors treated as content for removal.
- **Out of scope.** The ANN structure, filtered ANN and recall measurement (§VIII.3); the serving pools, the gateway and capacity (§VI.3, which owns the shared model-serving plane, Q-38 C5); fusion and reranking (§IX.3, §IX.4); release mechanics (§VIII.5). Off-the-shelf models only: no training and no fine-tuning (HD-9); calibration of scalars is tuning (Q-38 B15; ADR-060).
- **Assumptions.** The design-point default is an off-the-shelf 0.6B-parameter multilingual bi-encoder with 1,024 native dimensions and a permissively licensed registered challenger (`36_G2` D1; ADR-020); four vectors per T0 document and one per T1/T2 document.
- **The hard part.** Keeping one embedding function bit-for-bit stable across documents, queries, runtimes, regions and years, so that a silent padding or kernel change can never produce plausible but wrong vectors, while a model change over 10¹¹ pages stays a scheduled migration.

The plane serves dense retrieval for §I.6.1 Search, document-to-document similarity for §I.6.3 Find Similar, passage hits for factual lookups, and entity vectors for the KE (§VII.5).

### §VIII.2.2 Requirements

**Functional** (the top three first).

- **REQ-G2-01 (MUST)** `stage: S0` Exactly one `EmbeddingSpace` is active per release and region for all dense views (web doc, T0 passage, KE entity) and the query encoder. *Acceptance:* the manifest checker finds one `space_id` across every vector view plus `QueryEncoderConfig` per release. *(source: `36_G2`)*
- **REQ-G2-02 (MUST)** `stage: S0` Lite and auto executions perform exactly one query-encode call, reused by classifier stage 3 and every dense generator. *Acceptance:* the trace shows ≤ 1 encode span per execution (REQ-B4-05). *(source: `36_G2`)*
- **REQ-G2-07 (MUST)** `stage: S0` fp16 document and passage vectors are stored as the source of truth in the document table. int8 and code artifacts are derived from them per `QuantizerProfile`. *Acceptance:* deleting the code segments and re-deriving them from fp16 reproduces them bit-exactly for the same profile. *(source: `36_G2`)*
- **REQ-G2-03 (MUST)** `stage: S0` `EmbeddingSpace` is immutable and content-addressed over weights digest, tokenizer digest, pooling, padding side, normalisation order, templates, truncation, native dims and inference dtype. *Acceptance:* changing any field yields a new `space_id` (unit test over the descriptor). *(source: `36_G2`)*
- **REQ-G2-04 (MUST)** `stage: S0` Model weights are served only from the registry's digest-mirrored copy, never resolved by name or "latest". *Acceptance:* a registry audit finds no runtime pulling from an external hub. *(source: `36_G2`)*
- **REQ-G2-05 (MUST)** `stage: S0` A runtime encodes into a space only with a passing `EquivalenceCertificate`, and the gateway refuses uncertified `(space, runtime)` pairs. *Acceptance:* an uncertified runtime's encode call fails closed in an integration test. A right-padding injection fails certification. *(source: `36_G2`)*
- **REQ-G2-06 (MUST)** `stage: S0` The publication check rejects a manifest whose `QueryEncoderConfig.space_id` differs from any vector view's `space_id`. *Acceptance:* the FS-20 test (`14_B3`). *(source: `36_G2`)*
- **REQ-G2-11 (MUST)** `stage: S0` The document input is rendered from a versioned template (title, site name, description, main text), head-truncated at `doc_max_tokens` (PROPOSED 2,048), with no document-side instruction. *Acceptance:* the golden-render test per template version. *(source: `36_G2`)*
- **REQ-G2-12 (MUST)** `stage: S0` T0 documents carry passage vectors per the passage template (≤ 8 windows of 448 text tokens + ≤ 48 header tokens). Passage hits are aggregated per `doc_key` before fusion, and doc-to-doc similarity searches doc vectors only. *Acceptance:* no `doc_key` appears twice in a fused list; the vectors-per-T0-doc mean is within 4 ± 0.5. *(source: `36_G2`)*
- **REQ-G2-13 (MUST)** `stage: S0` The embedding `artifact_key` = `H(space_id, input_digest)`. A Simhash-gated reuse writes a carry-forward row with its source key, reason and gate version, and is compared against the embedded source observation. *Acceptance:* the lineage audit resolves every vector to its source text; the drift test triggers a re-embed after cumulative change. *(source: `36_G2`)*
- **REQ-X2-18 (MUST)** `stage: S0` G-EMB embeds only rows admitted at the current `verdict_gen` (as REQ-X1a-02). *Acceptance:* embedded docs/s = admitted ∧ material ± 1% in a replay. *(source: `59_X2`, was REQ-X2-DIP-04, `dataflow-index-publication`)*
- **REQ-G2-17 (MUST)** `stage: S0` Query instructions belong to a versioned `QueryEncoderConfig`. A per-class instruction is admitted only for classes decided before encoding, and only with a passing slice gate where no other slice regresses. *Acceptance:* gate log per instruction set version. *(source: `36_G2`)*
- **REQ-G2-18 (MUST)** `stage: S0 (cross-region clause at S5)` — a second region is S5 (§0.1.4); keying, TTL and the ZDR rule are tested at S0 on one region. Query-embedding cache entries are keyed by `(qcfg_id, normalised text)`, are region-bound, expire by TTL (PROPOSED ≤ 24 h), and are never written for ZDR requests beyond the request. *Acceptance:* cross-region and ZDR cache tests. *(source: `36_G2`)*
- **REQ-G2-19 (MUST)** `stage: S0` Purge removes every representation rung of the affected documents (fp16, int8, codes, passages) and walks `carry_forward_of` edges. Suppression applies to vector candidates before top-k. *Acceptance:* the remove-then-read matrix extended with vector-only retrieval (dense-only query hits the removed doc pre-removal and not post-removal); purge verification. *(source: `36_G2`)*
- **REQ-G2-21 (MUST)** `stage: S0` Embedding models admitted to the registry carry a permissive OSI licence (Apache-2.0, MIT, BSD), pending an operator ruling on others. *Acceptance:* a licence field check at registration. *(source: `36_G2`; ADR-020)*
- **REQ-G2-16 (MUST)** `stage: S0` A model change follows D10 [§VIII.2.7.2]: dual-write, resumable backfill keyed by `artifact_key`, write-pool priority (fresh ≥ dual-write > backfill), an atomic per-region switch across all tiers, ≥ 30-day retention of the prior space for forward rollback, and inactive late old-generation writes. *Acceptance:* migration rehearsal at prior scale; the FS-05 test; a rollback drill. *(source: `36_G2`; ADR-016)*
  - *Amended by ADR-016 item 7 (O5-ke-data-10):* "an atomic per-region switch across all tiers" reads as a switch atomic per request and ramped per region by cohort (REQ-X2-32); the per-region, per-tier and per-replica cutover under Rule T is ADR-016's (§VI.5.7.2, §XIII.5).
- **REQ-G2-10 (MUST)** `stage: S0` No candidate is returned on its code score alone. Each is rescored with int8 or reranked. *Acceptance:* trace audit (INV-B2-c). *(source: `36_G2`)*

**Non-functional** (each links forward to its deep dive, drills and metrics).

- **REQ-G2-08 (MUST)** `stage: S0` A `QuantizerProfile` with `k_dims` < native or a coarser code enters a release only with a passing D11 [§VIII.2.7.3] gate. Truncation re-normalises before quantization. *Acceptance:* the gate log is attached to the release record; unit test on the normalisation order. *(source: `36_G2`)* → §VIII.2.7.2, §VIII.2.9, §VIII.2.11
- **REQ-G2-09 (MUST)** `stage: S0` K1 reports the retention ratio ρ (recall@k code + int8 rescore ÷ recall@k fp16, at the production over-fetch) for every gated slice, including language, code, long-doc, rare-entity and enumeration-like slices. A release requires ρ ≥ 0.97 (PROPOSED) on each. *Acceptance:* the gate log. *(source: `36_G2`)* → §VIII.2.7.3, §VIII.2.9, §VIII.2.11
- **REQ-G2-14 (MUST)** `stage: S0` Model selection and every model change run the D11 [§VIII.2.7.3] bake-off. That covers tokens/doc and docs/s/GPU measured per candidate, slice metrics in the deployed representation, and the licence gate first. *Acceptance:* the bake-off report is attached to the `EmbeddingSpace` registration. *(source: `36_G2`; ADR-020, ADR-065)* → §VIII.2.7.3, §VIII.2.9, §VIII.2.11
  - *Amended by ADR-065 item 1:* the D11 gate protocol cites ADR-065's rule: a class M gate needs ≥ 50 human diff labels per gated slice, with one sequential top-up to 100, and a judge-only pass is not sufficient.
- **REQ-G2-15 (SHOULD)** `stage: S0` The bake-off is re-run at least yearly or when a shortlisted challenger appears, and the registry records the benchmark snapshot date that motivated each shortlist. *Acceptance:* the registry fields are present. *(source: `36_G2`)* → §VIII.2.7.3, §VIII.2.9, §VIII.2.11
- **REQ-G2-20 (SHOULD)** `stage: S0` Online drift monitors track the fresh-embedding norm and centroid-similarity distributions per runtime and alarm on shift. *Acceptance:* an injected runtime fault raises the alarm within one hour of traffic. *(source: `36_G2`)* → §VIII.2.7.1, §VIII.2.9, §VIII.2.11

### §VIII.2.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Indexed vectors | 1.06×10¹¹ vectors (T0 holds 8.0×10⁹ of them) | derived | vectors ≠ documents; passages only in T0 | `H:vectors_total`, `H:vectors_t0` · design point |
| Binary codes, one copy | 14.4 TB | derived | codes in RAM in every tier | `H:vector_code_bytes` · design point |
| int8 rescoring, one copy | 108.5 TB | derived | int8 in RAM for T0, NVMe for T1/T2 | `H:vector_rescore_bytes` · design point |
| Same vectors at float32 | 434.2 TB | derived (comparison) | float vectors never served | `H:vector_fp32_bytes` · design point |
| Write-path embedding | 4,081 GPU-h/day · 3.06×10¹² tokens/day | derived | the 0.6B default (a 4B model is ≈ 6.8× the FLOPs) | `H:embed_gpu_h_day`, `H:embed_tokens_per_day` · design point |
| Documents embedded | 20,668 docs/s | derived | the change gate and carry-forward | `H:stage_embed_docs_per_s` · design point |
| Full re-embed | 181,309 GPU-h; $1.02M block booked (DWS calendar mode; $0.94M of it used); $1.32M over a 247 h lifecycle | derived (price book v2, GCP, 2026-11-30) | fp16 truth kept so a quantiser change is CPU-only | `H:backfill_gpu_h`, `H:reembed_cost_block_booked`, `H:migration_lifecycle_usd` · design point |
| Query encode budget | 15 ms auto · 10 ms lite, p50 allocation at the read pool | role target | one encode per execution; one generic instruction at v0 | `H:bud_auto_qembed`, `H:bud_lite_qembed` · design point |

The stored fp16 truth (≈ 217 TB on object storage, `36_G2` §1; ≈ $4.0k/month at GCS Standard, `H:obj_standard_usd_gib_mo`) is not a worksheet line; it is the input that makes a quantiser or width change a CPU re-derivation rather than a GPU re-embed. The compute is ≈ 1.06×10¹¹ vectors × ≈ 1 µs ≈ 29 CPU-hours (`36_G2` §1, D5); the change also reads the ≈ 217 TB of fp16 from object storage and rebuilds and stages every vector segment through a release (§VIII.5), so the claim is "no GPU", not "nearly free".

### §VIII.2.4 Interfaces / API

**Core entities.**
- `EmbeddingSpace`: the digest of everything that defines the document-side function (weights, tokenizer, pooling, padding side, normalisation order, templates, truncation, dimensions, inference dtype).
- `DocEmbedding` / `PassageEmbedding`: one fp16 vector per (observation, space), keyed by `artifact_key = H(space_id, input_digest)`.
- `QuantizerProfile`: the CPU derivation from fp16 to int8 and codes.
- `QueryEncoderConfig`: the query-side instruction and template version paired with one space.
- `EquivalenceCertificate`: proof that a runtime reproduces the space on a probe set.

**Contracts produced** (§III.15): CT-305 `EmbeddingSpace`; CT-306 `DocEmbedding` / `PassageEmbedding`; CT-307 the encode profile on the model gateway (E3 serves it); CT-308 `EquivalenceCertificate` (issued by K1, checked at E3 admission and at publication); CT-309 `QueryEncoderConfig`.

**Contracts consumed.** CT-016 (the model gateway: a space digest is part of the artifact key, and a certificate gates encoding); CT-066 (the manifest names one `space_id` and the paired `QueryEncoderConfig`); D3's selection verdicts at `verdict_gen` (§V.3); CT-071 (deny set, applied to vector candidates before top-k); CT-030 (Find Similar).

**Errors and idempotency.** An uncertified `(space, runtime)` pair fails closed at the gateway. A manifest whose encoder space differs from any vector view's is refused at publication (FS-20). Embedding writes are idempotent by `artifact_key`; a resumable backfill keys on it.

### §VIII.2.5 Data model

- **`EmbeddingSpace`** (immutable): model digests, pooling, padding side, normalisation, `dims_native` = 1,024, inference dtype, the document template (title, site name, description, main text; head-truncated at 2,048 tokens) and the passage template (≤ 8 windows of 448 text tokens plus ≤ 48 header tokens). `space_id` is the digest of all of it.
- **`DocEmbedding`** (document table row, E2 derived column): `artifact_key`, `doc_key`, `obs_id`, `space_id`, `input_digest`, `vec_fp16[1024]`, optional `carry_forward_of` and `carry_reason`, `runtime_cert_id`, `op_id`. `obs_id` is recorded but is not part of the key, so byte-identical inputs share one artifact. **`PassageEmbedding`** adds `passage_ord` and `token_span` (T0 only).
- **`QuantizerProfile`**: `profile_id = H(space_id, k_dims, code_kind, calibration sample id, thresholds, int8 scale and zero)`. Codes and int8 vectors are not document-table rows; they are per-profile artifacts that §VIII.3 materialises into segments.
- **Retention.** fp16 rows live with the document table; the prior space is kept ≥ 30 days after a switch for forward rollback; query vectors are region-bound and never persisted under ZDR.

### §VIII.2.6 High-level design

1. **Write.** D3 admits a row at the current `verdict_gen` and tier target (REQ-X2-18).
2. **Write.** The E3 write pool renders the versioned document template and encodes it under a certified runtime; the change gate either writes a new fp16 row or a carry-forward row naming its source.
3. **Write.** CPU derivation produces int8 and codes per `QuantizerProfile`; §VIII.3 writes them into the tier's vector segments; T0 also gets passage vectors in a separate pass.
4. **Read.** H1/H2 encode the query once under the release's `QueryEncoderConfig` (cache keyed by `(qcfg_id, normalised text)`), and the classifier and every dense generator reuse the vector.
5. **On demand.** A profile change re-derives codes on CPU; a model change runs dual-write, a resumable backfill and an atomic per-region switch (§VIII.2.7.2; ADR-016).

```
 admitted row (verdict_gen) ─▶ template render ─▶ E3 write pool (certified runtime)
                                   │ Simhash change gate vs EMBEDDED source
                     carry-forward row ◀──┴──▶ new fp16 row  key = H(space_id, input_digest)
                                             ▼ CPU: QuantizerProfile
                                   int8 rescoring + binary codes ─▶ vector segments (§VIII.3)
 query ─▶ E3 read pool: ONE encode under QueryEncoderConfig(space_id) ─▶ classifier + dense generators
 publication check: QueryEncoderConfig.space_id == every vector view's space_id
```

```mermaid
flowchart TD
  R[admitted row at verdict_gen] --> T[template render]
  T --> E[write pool: certified runtime]
  E --> G{change gate vs embedded source}
  G -->|carry| CF[carry-forward row]
  G -->|embed| F[fp16 row, key H space_id input_digest]
  F --> Q[CPU QuantizerProfile] --> S[int8 + codes into vector segments]
  QY[query] --> RP[read pool: one encode] --> U[classifier and dense generators]
  P[publication check] -.-> S
  P -.-> RP
```

### §VIII.2.7 Deep dives

#### §VIII.2.7.1 Space identity and numerical equivalence

*Discharges* REQ-G2-20 and the identity rules REQ-G2-03, REQ-G2-05, REQ-G2-06. *Invariant:* INV-154 (space closure).

A space named by model and version is not an identity: a runtime that right-pads a last-token-pooled model, or a kernel upgrade that shifts cosines by 0.3%, yields vectors that look plausible and are wrong. The space id is therefore the digest of every field that shapes the function. A runtime encodes into a space only with a certificate on a probe set (PROPOSED: p01 cosine ≥ 0.999 and top-100 overlap ≥ 0.99), the gateway refuses uncertified pairs, weights come only from the digest-mirrored registry copy, and publication refuses a manifest whose encoder space differs from a vector view's. Online norm and centroid-similarity monitors per runtime catch what a probe set missed. **Chose** a full-digest identity with certificates. **Switch when** a certified runtime still drifts in production: tighten the probe set and quarantine artifacts by `runtime_cert_id`.

#### §VIII.2.7.2 The representation ladder and migration

*Discharges* REQ-G2-08 and the ladder rules REQ-G2-07, REQ-G2-16. *Invariants:* INV-2, INV-11, INV-12.

fp16 is the stored truth; int8 rescoring and 1,024-bit codes are derived from it on CPU per profile, and a candidate is never returned on its code score alone (REQ-B2-05, §II.5). Truncating dimensions or coarsening codes is allowed only behind the retention gate, with re-normalisation before quantisation, because an off-the-shelf model was not trained for truncation (HD-9). A model change is a migration, never an in-place rewrite: dual-write first, then a resumable backfill keyed by `artifact_key` with write-pool priority fresh ≥ dual-write > backfill, then a switch that is atomic per request (one model set per request, INV-11) and ramped per region by tenant-sticky cohorts (REQ-X2-32), with the per-replica swap under Rule T as its physical staging (ADR-016 item 7); the prior space's serving residency follows the tiered bake (T0 and T1 only, T2 contracting at the last cutover, §VI.5.7.2), its data is retained ≥ 30 days for forward rollback, and late old-generation writes stay inactive. The per-region, per-tier and per-replica cutover sequence and its binding rule are ADR-016's (§VI.5, §XIII.5). **Chose** fp16 truth plus a CPU-derived ladder. **Switch when** the code line in RAM grows past the bandwidth or RAM budget at 10×: measure `k_dims` = 512 behind the gate.

#### §VIII.2.7.3 Evaluation in the deployed representation

*Discharges* REQ-G2-09, REQ-G2-14 and REQ-G2-15. *Invariants:* INV-154, INV-25.

Public leaderboards measure the wrong population and the wrong representation. The bake-off therefore runs the licence gate first, then measures tokens per document and documents per second per GPU per candidate, then slice metrics in the deployed representation (codes plus int8 rescoring at the production over-fetch). Every gated slice, including language, code, long-document, rare-entity and enumeration slices, reports the retention ratio ρ, and a release needs ρ ≥ 0.97 (PROPOSED) on each. The cheapest candidate within tolerance wins, and the bake-off re-runs at least yearly. A model or space change is a class M gate, which needs human diff labels (ADR-065 item 1). **Chose** slice gates in the deployed representation. **Switch when** a shortlisted challenger appears or a slice regresses.

### §VIII.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| 0.6B default (chosen) vs a 4B or 8B model | ≈ 6.8× the write FLOPs for the 4B sibling | a bake-off shows a gated slice gain worth the GPU line | ADR-020 |
| One space for docs, passages, entities and queries (chosen) vs separate models | one query encode (REQ-B4-05); comparable scores | — | — |
| fp16 truth (chosen) vs no stored floats | a quantiser change would become a full re-embed | — | — |
| 1,024-bit codes by default (chosen) vs 256-bit codes | our model was not trained for truncation | ρ holds at 512 or 256 bits on every slice | ADR-060 |
| Passages in T0 only (chosen) vs everywhere | everywhere adds ≈ 43 TB per replica | QC-03 lookups shift to the tail | — |
| Dual-write migration with atomic per-region switch (chosen) vs query-side adapters | adapters are training (HD-9) | — | ADR-016 |
| Permissive licences only (chosen) vs non-commercial licences | self-hosting without restrictions | an operator ruling (OQ-321) | ADR-020 |

### §VIII.2.9 Failure modes & drills

Drill ids qualify `36_G2` §9's rows (`G2-FD-n` is `36_G2` FM-n).

| Fault | Detection (item-11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Encoder upgraded before the vector view | publication check on `space_id` | publication refused | INV-11, INV-154 | G2-FD-1 (FS-20) |
| A runtime right-pads with last-token pooling | certificate fails; norm and centroid drift alarm | refuse the runtime; quarantine by `runtime_cert_id`; re-embed | INV-2, INV-154 | G2-FD-2 |
| Binary retention collapses on one language | ρ per slice; dense–lexical overlap drop | revert the profile (CPU re-derivation, hours) | INV-25 | G2-FD-3 |
| Write-GPU backlog from a news spike | embedding lag over its 60 s allocation | shed backfill, then T2 fresh, never T0 fresh; optional views dip | INV-11 | G2-FD-4 |
| A late old-generation embedding after a switch | activation fence | stored, never activated | INV-12 | G2-FD-5 (FS-05) |
| A removed URL embedded after removal | deny check at build and read | bitmap; filtered before top-k | INV-4 | G2-FD-6 |
| The backfill stalls | per-fragment progress | resume by `artifact_key`; quarantine the fragment | INV-3 | G2-FD-7 |
| Cache survives an instruction change | key includes `qcfg_id` | by construction | INV-11 | G2-FD-8 |
| Upstream weights withdrawn or relicensed | registry audit | digest mirror; legal review | — | G2-FD-9 |
| Carry-forward drift over many small edits | carry age histogram | compare against the embedded source; maximum age | INV-5 | G2-FD-10 |

### §VIII.2.10 Evolution

- **v0** (5×10⁶ docs): fp16 and int8, codes optional, flat search is fine; certificates and the bake-off harness exist from day one.
- **prior (10⁹):** binary codes, int8 on NVMe outside T0; the first dual-write migration is rehearsed.
- **Design point (10¹¹):** the full ladder, `k_dims` lowered only on evidence; migrations sized to finish within ≈ 7 days.
- **100×:** the RAM code line grows linearly, so 512-bit codes become worth measuring, and tail codes may leave RAM (§VIII.3.10). The space, certificate and carry-forward contracts deliberately do not change.
- **Deliberately not built:** fine-tuning, adapters or a separate entity model (HD-9; one space), and a commercial embedding API on the write path (Q-30).

### §VIII.2.11 Observability & evaluation

- **Correctness:** certificate pass/fail per `(space, runtime)`; online norm and centroid-similarity drift per runtime; manifest pairing check failures; lineage audit of carries.
- **Quality:** ρ per gated slice at every profile or space change; dense–lexical candidate overlap.
- **Cost and freshness:** encode spans per execution (≤ 1); embedding lag against the 60 s `H:bud_l1_embed` allocation, which is part of lane L1i (§III.5); write-pool GPU-hours; carry-forward age histogram.
- **K1 gate classes** (§XII.1): a space or quantiser change is class M; a runtime, kernel or hardware class change is class N (the CT-308 certificate); data releases are class D.

### §VIII.2.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (run → observable result) | Kind | Layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-G2-01 | S0 | manifest checker per release → one `space_id` across vector views and `QueryEncoderConfig` | deterministic | L1 | — |
| REQ-G2-02 | S0 | execution trace → ≤ 1 encode span per lite or auto execution | deterministic | L5 | — |
| REQ-G2-07 | S0 | delete code segments and re-derive from fp16 → bit-exact for the same profile | deterministic | L1 | — |
| REQ-G2-03 | S0 | descriptor unit test → any field change yields a new `space_id` | deterministic | L1 | — |
| REQ-G2-04 | S0 | registry audit → no runtime pulls from an external hub | deterministic | L0 | — |
| REQ-G2-05 | S0 | uncertified runtime → encode fails closed; right-padding injection fails certification | deterministic | L4 | — |
| REQ-G2-06 | S0 | manifest with mismatched `space_id` → publication rejected | deterministic | L3 | FS-20 |
| REQ-G2-11 | S0 | golden render per template version → byte-identical input text | deterministic | L1 | — |
| REQ-G2-12 | S0 | fused list → no `doc_key` twice; vectors per T0 doc 4 ± 0.5 | deterministic | L4 | — |
| REQ-G2-13 | S0 | lineage audit → every vector resolves to its source text; drift test forces a re-embed | deterministic | L4 | — |
| REQ-X2-18 | S0 | replay → embedded docs/s = admitted ∧ material ± 1% | deterministic | L3 | — |
| REQ-G2-17 | S0 | gate log per instruction-set version | agentic | L6 | — |
| REQ-G2-18 | S0 (cross-region clause at S5) | cross-region and ZDR cache tests → no cross-region hit, no ZDR entry beyond the request | deterministic | L4 | — |
| REQ-G2-19 | S0 | dense-only remove-then-read matrix → hit before removal, absent after; purge verification | deterministic | L5 | — |
| REQ-G2-21 | S0 | registration with a non-permissive licence → refused | deterministic | L1 | — |
| REQ-G2-16 | S0 | migration rehearsal at prior scale; late old-generation write stays inactive; rollback drill | deterministic | L7 | FS-05 |
| REQ-G2-10 | S0 | trace audit → every returned candidate rescored or reranked | deterministic | L5 | — |
| REQ-G2-08 | S0 | release record → D11 gate log attached; normalisation-order unit test passes | agentic | L6 | — |
| REQ-G2-09 | S0 | K1 gate log → ρ ≥ 0.97 on every gated slice | agentic | L6 | — |
| REQ-G2-14 | S0 | bake-off report attached to the `EmbeddingSpace` registration | agentic | L6 | — |
| REQ-G2-15 | S0 | registry → re-run date and benchmark snapshot date fields present | deterministic | L0 | — |
| REQ-G2-20 | S0 | injected runtime fault → drift alarm within one hour of traffic | deterministic | L7 | — |

**Part XIII walk REQs exercising this section:** REQ-X1a-02 (§XIII.1); REQ-X1e-05, REQ-X1e-08 and REQ-X1e-10 (§XIII.5); REQ-X1-07 (§XIII.6).

**Production-hardening hook** (§XV.3). See §XV.3, row G2 (`70_X10` D11; REQ-X10-12; closes O4-separation-7's G2 share). Day-one hook, contract unchanged: the CT-305 `EmbeddingSpace` digest in every `artifact_key`, the CT-308 `EquivalenceCertificate` checked at E3 admission and at publication, CT-309 `QueryEncoderConfig` paired with one space, and one `space_id` per manifest (FS-20 refusal). Configured off at v0: the quantizer ladder beyond fp16/int8 (binary codes, NVMe int8 rescoring), a second certified runtime per space and the dual-write migration path. Simulation proof (N ≥ 2): two spaces and two runtimes on synthetic vectors; an uncertified `(space, runtime)` pair fails closed, a manifest pairing space B's query encoder with space A's vectors is refused at publication, and a backfill killed and resumed writes each `artifact_key` once. Cashed in at S3 (e1 rehearsal), S5 (e2) and S8. E3's row (CT-016 envelope, model sets and certificates) still covers the serving side of this plane.

### §VIII.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-661, 2024-12-17): 4,096-d Matryoshka-trained embeddings cut to 256 dimensions and binarised, a float query, uncompressed rerank.
> - **DISCLOSED** (CL-039, event 2026-11-05): ingest-time GPU embedding with dual-write backfills on up to 4,000 GPUs.
> - **UNKNOWN** (OQ-004, as of 2026-11-29): code width after the newer models; whether passages are embedded at serving scale.

## §VIII.3 Vector index

### §VIII.3.1 Problem & product contract

- **In scope.** The per-tier vector view: an IVF partition over RAM-resident binary codes with staged integer rescoring; one codebook per (tier, space, generation); the shard's dense search with filter strategies chosen from exact counts; T0 passage aggregation; append-only deltas, masking, compaction and re-clustering; recall measurement; `GetVector` for similarity seeds; removal before shard top-k.
- **Out of scope.** The embedding model, templates and quantiser calibration (§VIII.2); the filter structures (§VIII.4); shard count, replicas and publication (§VIII.5); the fan-out DAG, hedging and deadlines (§IX.2); fusion and per-tier candidate allocation (§IX.3); the KE entity-vector index (§VII.5, which may reuse this component).
- **Assumptions.** ≈ 3.3×10⁹ changed vectors per day; a memory-bandwidth budget of 75 GB/s per node, assumed and unmeasured (OQ-329); k-means centroids are index construction, not training (ADR-060, class C-index).
- **The hard part.** Scanning about 10¹¹ vectors at 136 bytes each within a 100–150 ms retrieval allocation, under arbitrary hard filters with zero violations, while the tail tier is bound by memory bandwidth rather than CPU.

The component serves dense candidates to §IX.3 for §I.6.1 Search and the similarity path of §I.6.3 Find Similar.

### §VIII.3.2 Requirements

**Functional** (the top three first).

- **REQ-G3-04 (MUST)** `stage: S0` A shard's dense search runs stage A (prefix), stage B (full code) and stage C (int8), and returns only stage-C (or exact) calibrated scores. *Acceptance:* a trace audit shows a stage-C span for every returned candidate (INV-25). *(source: `37_G3`)*
- **REQ-G3-11 (MUST)** `stage: S0` A shard never returns a candidate outside the request's filter set, and re-checks every returned candidate. *Acceptance:* S-QC13 violation count = 0 over 10⁻²…10⁻⁶ buckets, including anti-correlated filters. *(source: `37_G3`)*
- **REQ-G3-22 (MUST)** `stage: S0` Shards check post-stage-C candidates against the current deny set (CT-071) before truncating to k_s, with over-fetch δ ≥ max(5, 10% of k_s). Suppressed `doc_key`s get deletion bitmaps in the next release. A purge rewrites every segment holding purged vectors within RM2, and verification covers segment artifacts retained for pins and rollbacks. *Acceptance:* the dense-only remove-then-read matrix (REQ-G2-19); the purge verification report. *(source: `37_G3`)*
- **REQ-G3-01 (MUST)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). Every value tier's vector view is an IVF partition over RAM-resident binary codes with staged rescoring. Per-vector RAM is ≤ 136 B (T1/T2) and ≤ 137 B (T0), plus the per-node codebook. *Acceptance:* a segment-size audit against worksheet ids `code_bytes_tN` and the T0 delta. *(source: `37_G3`)*
- **REQ-O4-301 (MUST)** `stage: S0` At S0 every value tier's vector view is served by a flat exact int8 scan behind the design-point shard RPC (CT-312), with the deny-set check and calibrated stage-C scores of §VIII.3.6, so `AnnRecallReport` (CT-314) reports R_idx = 1.0. IVF over binary codes (REQ-G3-01) replaces it at S8 behind the same RPC and result contract. *Acceptance:* the S0 recall report on the S0 corpus shows R_idx = 1.0; a contract test shows the same CT-312 request and response shape before and after the IVF flag is enabled in simulation. *(source: O4 fold-back O4-decomposability-3; `61_X4` §5.5 G3 hook row and the S0-I work package)*
- **REQ-G3-02 (MUST)** `stage: S0` Exactly one immutable `Codebook` (CT-G3-01) per (tier, space, generation) is referenced by every segment of a tier's vector view in a release. The manifest names `codebook_id` and `index_profile_id` per vector view, and publication refuses mixed codebooks. *Acceptance:* the manifest checker; the FM-1 test. *(source: `37_G3`)*
- **REQ-G3-03 (MUST)** `stage: S0` The vector view is co-partitioned with the tier's lexical and filter views (the same doc→shard map) and uses the segment's shared ordinal space. *Acceptance:* a per-shard doc-set equality check per release. *(source: `37_G3`)*
- **REQ-G3-08 (MUST)** `stage: S0` CoarseProbe (CT-G3-04) runs once per (execution, tier). Shards accept the probe list, and a shard-local computation produces an identical list. *Acceptance:* an equality test; the trace shows one CoarseProbe span per tier. *(source: `37_G3`)*
- **REQ-G3-09 (MUST)** `stage: S0` T0 passage hits are aggregated per `doc_key` (MaxP) at the shard before top-k_s, and the best slot is returned. *Acceptance:* no `doc_key` repeats in a shard response (with REQ-G2-12). *(source: `37_G3`)*
- **REQ-G3-10 (MUST)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). The filter strategy per segment comes from the exact cardinality of G4's ordinal set: skip at m = 0, EXACT at m ≤ E_max (PROPOSED 2×10⁵), FILTERED-IVF otherwise. The strategy is reported in stats. *Acceptance:* unit tests at the boundaries; the S-QC13 strategy mix. *(source: `37_G3`)*
  - *Amended by O6 review (O6-ke-hybrid-3; `37_G3` §6.3, which states the EXACT threshold as a share of the shard):* m is the shard-query's exact count summed over its segments (Σ m_seg, each from G4). Every segment with m_seg > 0 takes the strategy that total selects, and a segment with m_seg = 0 is skipped. E_max, REQ-G3-12's escalation caps (auto 2×10⁶, deep 10⁷) and REQ-G4-07's E_cap are all per shard-query counts, so EXACT costs at most ≈ 3–5 ms per shard-query and the default path never outspends the escalation it falls back to. At the design point T2's crossover is s ≈ 4.7×10⁻⁵ (§VIII.3.3).
- **REQ-G3-12 (MUST)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). FILTERED-IVF widens in centroid order up to an entry budget B_f per IndexProfile (PROPOSED 4×10⁶; lite 10⁶). On exhaustion it returns `budget_exhausted` with m, and H2 applies the tier's escalation policy (lite none; auto EXACT up to 2×10⁶; deep up to 10⁷). *Acceptance:* the anti-correlated filter test; K2 metric present. *(source: `37_G3`)*
- **REQ-G3-13 (MUST)** `stage: S0` Index changes are append-only immutable delta segments under the active codebook. Superseded and removed versions are masked by deletion bitmaps in the same manifest, and no activated segment is mutated. *Acceptance:* FS-01/FS-05 tests; segment checksums are stable after activation. *(source: `37_G3`)*
- **REQ-G3-14 (MUST)** `stage: S0` A carry-forward copies the code into the new segment without GPU work in the same release. A re-embed whose vector lags drops the old vector in the same release (`14_B3` D6 optional view). *Acceptance:* the view-lag test shows no document with two versions across views. *(source: `37_G3`; ADR-011, ADR-015)*
  - *Amended by ADR-015 item 1:* a carry-forward does not copy the code into a new segment. Codes are copied only when the document re-inserts because another view's key changed, and they are never re-embedded.
  - *Amended by ADR-011 item 3:* "a re-embed whose vector lags drops the old vector at degrade time (H, or the T0 update cap)".
- **REQ-G3-16 (MUST)** `stage: S0` Codebook fitting is seeded and records its stratified sample id. Assignment uses integer arithmetic over the profile's int8 vectors. Re-fitting and re-assigning from the same inputs reproduces identical bytes. *Acceptance:* a reproducibility test. *(source: `37_G3`; ADR-060)*
- **REQ-G3-17 (MUST)** `stage: S0` A codebook generation change re-assigns the whole tier view in the background and switches it in one release per region. The previous generation stays retained ≥ 7 days for forward rollback. *Acceptance:* a switch and rollback drill. *(source: `37_G3`)*
- **REQ-G3-23 (MUST)** `stage: S0` Segment readiness (CT-G3-02) carries `space_id`, `quantizer_profile_id`, `codebook_id`, `build_def_digest`, input cut and checksum. G5's publication check verifies that they pair with the manifest's `QueryEncoderConfig`. *Acceptance:* an FS-20 test extended to profile and codebook mismatches. *(source: `37_G3`)*
- **REQ-G3-24 (MUST)** `stage: S0` QC-12 similarity seeds come from `GetVector(doc_key)` on the owning shard (CT-G3-06). The query runs through the standard path with the source `doc_key` excluded, and the call refuses suppressed `doc_key`s. *Acceptance:* a Find Similar integration test (CT-030). *(source: `37_G3`)*
- **REQ-G3-26 (MUST)** `stage: S0` A restarting replica loads RAM structures from local NVMe segment files or object storage, and takes traffic only after checksum verification and warm-up. *Acceptance:* the restart drill (p99 time-to-ready recorded). *(source: `37_G3`)*
- **REQ-G3-28 (MAY)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). FILTERED-IVF skips list blocks by publishedDate zone maps (min/max per block) and per-list host-bucket summaries. *Acceptance:* entries-scanned reduction on S-QC13 date and domain buckets, at equal recall. *(source: `37_G3`; ADR-013)*
  - *Amended by ADR-013 item 6:* the per-list host-bucket summaries are replaced by interval-range block checks (DI-438).

**Non-functional** (each links forward to its deep dive, drills and metrics).

- **REQ-G3-05 (MUST)** `stage: S0` All scoring arithmetic is integer and associative, and ties break by (score desc, `doc_key` asc). Identical inputs give a byte-identical response across replicas, thread counts and ISAs. *Acceptance:* a replay test across two ISAs and two thread counts. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-06 (MUST)** `stage: S0` Shard work is bounded by work units (lists, entries, candidates), never by wall-clock time. Deadline overruns are handled by H2 hedging or `PARTIAL_RESULTS`. *Acceptance:* a throttled replica returns the same bytes, late. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-07 (MUST)** `stage: S0` Each shard returns k_s ≥ ⌈K/n + 4√(K/n)⌉, where K is the tier's dense target from CT-062 and n is the tier's shard count. *Acceptance:* a simulation over the release's shard map shows ≥ 99.9% capture of the global top-K. *(source: `37_G3`)* → §VIII.3.7.1, §VIII.3.9, §VIII.3.11
- **REQ-G3-29 (MUST)** `stage: S0` The lite IndexProfile queries T0+T1 first and fits `bud_lite_retrieve` (100 ms p50 allocation). T2 is touched only when T0+T1 under-fill. *Acceptance:* the lite p99 slice (RK-B2-6). *(source: `37_G3`)* → §VIII.3.7.1, §VIII.3.9, §VIII.3.11
- **REQ-G3-19 (MUST)** `stage: S0` A generator gate (codebook, IndexProfile, QuantizerProfile or build-definition change, plus nightly) requires:
    - R_idx@100 ≥ 0.95 (T0/T1) and ≥ 0.90 (T2) per gated slice, against exact search over the same int8 representation;
    - filtered R_idx@10 ≥ 0.90 per selectivity bucket, against the filtered subset.

    It publishes `AnnRecallReport` (CT-G3-05), and all thresholds are PROPOSED. *Acceptance:* the gate log attached to the profile or codebook registration. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-X2-26 (MUST)** `stage: S8 (simulation at S0)` — the floor binds once IVF plus codes serve T2 (S8); its alarm path is simulated at S0 (§VIII.3.12 hook). T2 dense R_idx@100 ≥ 0.90. Every M-class release touching a T2-served view passes the T2-served stratum. Replicas or the D11 [§VIII.3.10] switch only follow a recorded regression. *Acceptance:* the gate record names the stratum, and the remedy ADR cites the failing report. *(source: `59_X2`, was REQ-X2-DIP-12, `dataflow-index-publication`; ADR-014; Q-39(c))* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-20 (MUST)** `stage: S0` Exact ground truth is computed by a batch job over the deployed int8 vectors and fp16 truth: at least one shard per tier per gate run, and every shard weekly. *Acceptance:* job records referenced from reports. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-21 (SHOULD)** `stage: S0` An online self-recall canary runs on ≤ 0.1% of non-ZDR executions, off the critical path. Only aggregates are persisted, and query vectors never leave region memory. *Acceptance:* the ZDR exclusion test; the canary dashboard. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-30 (SHOULD)** `stage: S0` The code-kind bake-off (sign vs PQ-4bit fast-scan vs RaBitQ, at ≤ 138 B/vector) runs in K1 under D8 [§VIII.3.7.3] before C0 freeze. PQ-4bit is admitted only after OQ-G3-1 is ruled. *Acceptance:* the bake-off report attached to the QuantizerProfile registration. *(source: `37_G3`)* → §VIII.3.7.3, §VIII.3.9, §VIII.3.11
- **REQ-G3-15 (SHOULD)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). Compaction triggers at ≥ 15% dead entries or deltas ≥ 10% of the base. It is a linear per-list merge without distance computation, and its transient RAM is ≤ 5% of the shard. *Acceptance:* the compaction RAM high-water mark and duration metrics. *(source: `37_G3`; ADR-015)* → §VIII.3.7.4, §VIII.3.9, §VIII.3.11
  - *Amended by ADR-015 item 3:* the "≤ 5% of the shard" transient becomes G5's admission rule (REQ-G5-18), and the base is tiered and capped at ≤ 5% of shard RAM and ≤ 2²⁸ ordinals per segment.
- **REQ-G3-18 (SHOULD)** `stage: S8 (simulation at S0)` — configured off at v0; the S0 vector path is the flat exact int8 scan (REQ-O4-301; §VIII.3.12 hook). Re-clustering triggers on p99/mean list length > 4, a canary self-recall drop > 0.02, or any space or QuantizerProfile change. *Acceptance:* the FM-3 drift drill. *(source: `37_G3`)* → §VIII.3.7.4, §VIII.3.9, §VIII.3.11
- **REQ-G3-25 (SHOULD)** `stage: S0` K2 exports per shard: lists probed, entries scanned, scan GB/s per node, strategy mix, `budget_exhausted` rate by selectivity bucket, list-length skew, dead fraction, delta bytes, vector-view lag and canary recall. *Acceptance:* dashboard and alarms exist before C0 sign-off. *(source: `37_G3`; ADR-014)* → §VIII.3.7.1, §VIII.3.9, §VIII.3.11
- **REQ-G3-27 (MUST)** `stage: S0` The capacity worksheet gains G3 rows through `assumptions.csv` (REQ-B2-02):
    - the memory-bandwidth budget per node class (measured);
    - `cpu_ms_shard_tN` split into lexical and vector components;
    - T0 +4 B/doc;
    - per-node codebook bytes;
    - compaction headroom;
    - nlist, nprobe, p_bits, M_A and k′ per tier.

    *Acceptance:* `capacity.py --check` passes with the rows cited. *(source: `37_G3`; ADR-013, ADR-014)* → §VIII.3.7.1, §VIII.3.9, §VIII.3.11

### §VIII.3.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Code bytes per doc | 544 (T0, four vectors) · 136 (T1/T2) bytes/doc | derived | IVF over codes; no graph links | `H:code_bytes_t0`, `H:code_bytes_t2` · design point |
| Same vectors in a float graph index | 461.3 TB per copy | derived (comparison) | graph indexes rejected at 10¹¹ | `H:hnsw_ram_bytes` · design point |
| T0 space-dependent bytes | 4,640 bytes/doc (codes + int8 rescoring) | derived | a T0 codebook or space switch stages on surge replica groups, not in place | `H:t0_space_bytes_per_doc` · design point |
| Vector + filter CPU share | 12 / 5 / 9 ms per shard-query (T0/T1/T2) | derived (by subtraction) | integer kernels; budgets counted in work units | `H:cpu_ms_shard_vec_t0`…`t2` · design point |
| Shard RPCs per execution | 38.7 | derived | k_s from a binomial capture bound; one CoarseProbe per tier | `H:fanout_per_exec` · design point |
| P(all touched shards within their p99) | 67.8% | derived | hedging and `PARTIAL_RESULTS` are §IX.2's; shards never time-truncate | `H:p_all_shards_on_time` · design point |
| Lite retrieval allocation | 100 ms p50 | role target | lite profile queries T0+T1 first | `H:bud_lite_retrieve` · design point |
| EXACT filtered path | ≈ 3–5 ms per shard-query at Σ m = E_max = 2×10⁵ (m × two cache-line gathers plus scoring on RAM codes, then int8 rescoring of k′); E_max bounds the shard-query's count summed over its ≈ 20 T2 base segments, so a shard-query pays it at most once (REQ-G3-10 as amended; O6-ke-hybrid-3) | hypothetical (E5, `37_G3` §6.3) | the EXACT/FILTERED-IVF crossover by selectivity | not a worksheet line |
| T2 EXACT/FILTERED-IVF crossover | s ≈ 4.7×10⁻⁵: E_max ÷ ≈ 4.29×10⁹ docs per T2 shard (`37_G3` §6.3 gives s ≈ 6.2×10⁻⁵ at its 3.2×10⁹-vector shard) | derived (E5) | below it a filtered T2 shard-query is EXACT (≤ 5 ms); above it FILTERED-IVF under B_f | `H:served_t2` ÷ `H:nodes_t2` · design point |
| T2 scan bandwidth at peak | ≈ 52 GB/s of an assumed 75 GB/s per node (`37_G3`'s ≈ 39 GB/s at 28 T2 shards, scaled by 28/21 to `H:nodes_t2` = 21, worksheet v4) | derived (unmeasured; `37_G3` §1.3) | the T2 dense floor is 0.90, not 0.95 (Q-39(c)) | not a worksheet line (REQ-G3-27 adds it) |

### §VIII.3.4 Interfaces / API

**Core entities.**
- `Codebook`: the fitted centroids of one (tier, space, generation), immutable, named by `codebook_id`.
- `VectorSegment`: list-major entries (a 256-bit prefix block, a 768-bit tail, a u32 ordinal, a 4-byte filter tag) plus int8 rescoring vectors and a readiness record.
- `IndexProfile`: nlist, nprobe, prefix bits, M_A, k′ and the entry budget B_f per tier and execution profile.
- `DenseSearch` / `CoarseProbe`: the shard RPC and the once-per-tier probe list.

**Contracts produced** (§III.15): CT-310 `Codebook`; CT-311 `VectorSegment` and readiness; CT-312 `DenseSearch` (the filter handle is a `FilterSpec` digest, and `filtered_cardinality` carries `count.kind`); CT-313 `CoarseProbe`; CT-314 `AnnRecallReport` (K1 produces it); CT-315 `GetVector(doc_key)`.

**Contracts consumed.** CT-305 and CT-309 (the space and encoder pairing); CT-317 `FilterOrdinalSet` (exact count or sound upper bound); CT-066 (the manifest names `codebook_id` and `index_profile_id` per vector view); CT-062 (the tier's dense target K); CT-071 (deny set); CT-222 (statuses and coverage); CT-030 (Find Similar).

**Errors and declared exceptions.** `CODEBOOK_MISMATCH` refuses a probe list for another generation; `budget_exhausted` with the count m declares a filtered scan that ran out of entries; coverage reports the strategy (skip, EXACT, FILTERED-IVF). Only stage-C (or exact) calibrated scores leave a shard (INV-25).

### §VIII.3.5 Data model

- **Per tier and generation:** one codebook, nlist 2¹⁸ (T0/T1) or 2²⁰ (T2) (PROPOSED), with a deterministic fit record (seed, stratified sample id).
- **Per segment:** lists in centroid order; each entry is a non-residual 1,024-bit sign code split into a 256-bit prefix block (stage A) and a 768-bit tail (stage B), a u32 ordinal in the segment's shared ordinal space, and the 4-byte tag `{pub_day, lang_class, flags}`. A position map gives each ordinal's entry. int8 rescoring vectors are in RAM for T0 and on NVMe for T1/T2.
- **Per-vector RAM:** 128 B code + 4 B ordinal + 4 B position = 136 B (T1/T2), 137 B (T0).
- **Partitioning and retention.** Document-partitioned and co-located with the lexical and filter views (the same doc → shard map); no cluster sharding. Superseded and removed versions are masked by deletion bitmaps in the same manifest; a previous codebook generation is retained ≥ 7 days for forward rollback.

### §VIII.3.6 High-level design

1. **Write.** For each release, the builder appends a delta segment under the active codebook: codes assigned to their nearest centroid in integer arithmetic, entries list-major, tags from the filter view, ordinals from G4's order.
2. **Write.** Superseded versions are masked in the same manifest; compaction merges lists linearly without distance computation.
3. **Read.** H2 runs CoarseProbe once per (execution, tier) and sends the probe list with the query vector to every shard of the tier.
4. **Read.** Each shard reads the exact filter count per segment and chooses skip, EXACT or FILTERED-IVF; stage A scans prefixes to M_A = 2,000 survivors, stage B rescores full codes to k′, stage C rescores int8; T0 passage hits fold to one per `doc_key` (MaxP); the deny set is checked with over-fetch; the shard returns k_s = ⌈K/n + 4√(K/n)⌉ calibrated stage-C scores.
5. **On demand.** `GetVector(doc_key)` seeds QC-12 similarity; a codebook generation is re-fitted, re-assigned in the background and switched in one release per region.

```
 query vector ─▶ CoarseProbe(codebook g, tier) once ─▶ probe list ─▶ every shard of the tier
 shard, per segment:  FilterOrdinalSet m ─┬─ m = 0: skip
                                          ├─ m ≤ E_max: EXACT over the set (RAM codes)
                                          └─ else FILTERED-IVF: lists in centroid order, tag + interval test, budget B_f
   stage A 256-bit prefix ─▶ M_A ─▶ stage B full code ─▶ k′ ─▶ stage C int8 ─▶ MaxP (T0) ─▶ deny (+δ) ─▶ top-k_s
 build: delta segment under codebook g ─▶ bitmaps mask old versions ─▶ linear list merge ─▶ re-cluster g+1
```

```mermaid
flowchart TD
  QV[query vector] --> CP[CoarseProbe once per tier]
  CP --> SH[every shard of the tier]
  SH --> FC{exact filter count m}
  FC -->|m = 0| SK[skip segment]
  FC -->|m <= E_max| EX[EXACT over the set]
  FC -->|else| FI[FILTERED-IVF with tags, budget B_f]
  FI --> SA[stage A prefix] --> SB[stage B full code] --> SC[stage C int8]
  EX --> SB
  SC --> MP[MaxP per doc_key] --> DN[deny check with over-fetch] --> K[top k_s calibrated]
  B[builder: delta under codebook g] --> M[bitmaps mask old versions] --> C[linear compaction]
```

### §VIII.3.7 Deep dives

#### §VIII.3.7.1 A partition, not a graph; staged scoring and the bandwidth line

*Discharges* REQ-G3-07, REQ-G3-29, REQ-G3-25 and REQ-G3-27. *Invariant:* INV-25.

Graph links (+256 B per vector) cost more than the 128-byte codes they would index, decay under churn, and need per-segment graphs; an inverted file over codes keeps re-clustering a move of entries without re-encoding. Stage A scans only the 256-bit prefixes, four times fewer bytes, which is what the tail's memory bandwidth can afford. The prefix is a candidate filter, not a representation: it only chooses the M_A = 2,000 survivors that stage B rescores on the full 1,024-bit code, so the model's lack of truncation training (§VIII.2.8) costs only stage-A recall, which the R_idx gate measures per slice (§VIII.3.7.3); a random-rotation code is already a bake-off challenger (REQ-G3-30) (`37_G3` F1, D3); stages B and C restore precision, and only calibrated stage-C scores leave the shard. k_s per shard follows a binomial capture bound with > 99.9% capture of the global top-K. The lite profile queries T0+T1 first and touches T2 only on under-fill. The worksheet gains the measured bandwidth line, the per-tier lexical and vector CPU split and the scan parameters, so the binding resource is visible. **Chose** IVF over RAM codes in every tier. **Switch when** T2 code RAM exceeds about 35% of index RAM cost or T2 recall fails at the bandwidth cap: move T2 lists to NVMe and evaluate an SSD graph then (`37_G3` D11).

#### §VIII.3.7.2 Filtered ANN without estimates

*Discharges* the exactness of REQ-G3-10, REQ-G3-11 and REQ-G3-12. *Invariant:* INV-156.

Post-filtering breaks under selectivity and correlation; pre-filtering always costs O(s·n) at broad selectivity (about 0.5 s at s = 10⁻² on a T2 shard). The shard therefore reads the exact per-segment count from §VIII.4: skip at m = 0, EXACT scoring at m ≤ E_max = 2×10⁵ (summed over the shard-query's segments: each matching ordinal's RAM-resident full code is gathered and scored, then the top k′ are int8-rescored as in stages B and C, never int8 over the whole set; ≈ 3–5 ms per shard-query at E_max, `37_G3` §6.3, E5; REQ-G3-10 as amended), otherwise FILTERED-IVF that widens in centroid order, tests tags and intervals inside the scan, and stops at the budget B_f with a declared `budget_exhausted`. An upper-bound count can only steer toward FILTERED-IVF and never loses a candidate. Every returned candidate is re-checked on forward columns, so no strategy or budget can produce a violation. **Chose** exact counts at the shard. **Switch when** anti-correlated buckets exhaust budgets often: escalate per §IX.2's policy and cache materialised sets (§VIII.4.7.2).

#### §VIII.3.7.3 Recall measured, determinism kept

*Discharges* REQ-G3-05, REQ-G3-06, REQ-G3-19, REQ-X2-26, REQ-G3-20, REQ-G3-21 and REQ-G3-30. *Invariant:* INV-157.

Three metrics are kept apart: R_idx (the index against exact search over the same int8 representation), R_full (against fp16) and ρ (§VIII.2.7.3). Three instruments feed them: a generator gate on every codebook, profile, quantiser or build-definition change plus nightly; exact ground truth from a batch job (≈ 1.2 GPU-h per gate run for one shard per tier, every shard weekly); and an online self-recall canary on ≤ 0.1% of non-ZDR executions. Floors are R_idx@100 ≥ 0.95 in T0/T1 and ≥ 0.90 in T2, and filtered R_idx@10 ≥ 0.90 per selectivity bucket (PROPOSED; the T2 floor is Q-39(c)). Determinism makes hedging and pins honest: integer associative arithmetic, ties by (score desc, `doc_key` asc), pure builds and work bounded in units, never wall-clock time. **Chose** gates on generators, not on each of 1,440 daily releases. **Switch when** a T2-served slice regresses: add T2 replicas or take the D11 switch earlier, as REQ-X2-26 requires.

#### §VIII.3.7.4 Updates: append, mask, compact, re-cluster

*Discharges* REQ-G3-15 and REQ-G3-18, with REQ-G3-13, REQ-G3-14, REQ-G3-16, REQ-G3-17. *Invariant:* INV-155.

A vector's partition cannot change on update: deltas share the active codebook, and the old version is masked in the same manifest, so there is no moved-partition window. Under ADR-015 a carry moves only the doc→obs overlay and copies no code; codes move only when another view's key forces a re-insert. Compaction is a linear per-list merge; its shape (tiered base, ≤ 5% of shard RAM, ≤ 2²⁸ ordinals) and RAM admission are §VIII.5's (REQ-G5-18). T0 churn (about 25% of its vectors a day) makes T0 compaction run about every 12 hours. Re-clustering is triggered by list skew (p99/mean > 4), a canary self-recall drop > 0.02, or a space or profile change; fitting is seeded and reproducible, re-assignment runs in the background (≈ 8.4k vCPU-h for the whole index), and the switch is one release per region. **Chose** immutable deltas and generations. **Switch when** never to in-place list splits; a random-centroid codebook is the fallback if a ruling ever classed fitting as training (ADR-060).

### §VIII.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| IVF over RAM codes (chosen) vs an in-RAM graph | links exceed the codes; +27 TB per copy | never at 10¹¹ | — |
| Lists in RAM (chosen) vs SPANN-style lists on SSD now | SSD bandwidth ≈ 19.7 GB/s (4.8M × 4 KiB, `H:ssd_node_iops`) vs ≈ 52 GB/s needed | T2 code RAM > ~35% of index RAM cost | ADR-014 |
| Document partitioning (chosen) vs cluster sharding | lexical already pays the fan-out; hot topics; re-embeds become cross-shard moves | — | — |
| Exact counts choose the strategy (chosen) vs planner estimates | no estimate errors below the router | — | ADR-013 |
| Sign codes by default (chosen) vs PQ-4bit fast-scan or random-rotation codes | the bake-off decides at ≤ 138 B/vector | a challenger wins the K1 bake-off | ADR-060 |
| Generator gates plus nightly (chosen) vs per-release recall gates | 1,440 releases a day | — | ADR-065 |
| T2 floor 0.90 (chosen) vs 0.95 | the tail scan is bandwidth-bound; ≈ +$232k/month per extra T2 replica set (21 × c4-highmem-192-lssd, price book v2) | a gated T2-served slice regresses | ADR-014 |

### §VIII.3.9 Failure modes & drills

Drill ids qualify `37_G3` §9's rows (`G3-FD-n` is `37_G3` FM-n).

| Fault | Detection (item-11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A release mixes codebook generations | manifest checker; `CODEBOOK_MISMATCH` count | refuse publication; the probe pins `codebook_id` | INV-155 | G3-FD-1 |
| Encoder moves to a new space before the view | pairing check on space, profile, codebook | refuse publication | INV-11 | G3-FD-2 (FS-20) |
| List imbalance after a topic shift | list-length skew; canary self-recall | fit g+1; switch per region | INV-155 | G3-FD-3 |
| An anti-correlated filter exhausts B_f | `budget_exhausted` by bucket | escalate to EXACT within the deadline; alarm | INV-156, INV-8 | G3-FD-4 |
| T0 compaction falls behind | delta bytes ÷ shard RAM > 15% | compaction priority; shed T2 backfill | INV-3 | G3-FD-5 |
| Hedged replicas disagree | hedge-pair trace compare; P6 checksum | quarantine; rebuild from artifacts | INV-157 | G3-FD-6 |
| A late old-generation segment after a switch | activation fence | stored, never activated | INV-12 | G3-FD-7 |
| A removed document returned dense-only | dense remove-then-read test | deny before k_s; bitmap; purge | INV-4 | G3-FD-8 |
| A cold start serves before verification | warm-up gate; checksum | not ready until verified | INV-3 | G3-FD-9 |
| A kernel change alters table quantisation | IndexProfile digest change | treat as a new profile behind the gate | INV-157 | G3-FD-10 |
| T2 bandwidth saturates at peak | scan GB/s per node; late-shard rate | hedging, `PARTIAL_RESULTS`, probe-depth cap, replicas | INV-8 | G3-FD-11 |

### §VIII.3.10 Evolution

- **v0** (5×10⁶ docs): a flat exact int8 scan on one shard; the shard contract, the recall harness and codebook closure exist from day one, and exact search is its own ground truth.
- **prior (10⁹):** IVF plus codes, one shard per tier; the first codebook generation switch is rehearsed.
- **Design point (10¹¹):** the parameters above, broker CoarseProbe, compaction levels; bandwidth binds in T2.
- **100× (10¹²–10¹³ vectors):** T2 lists move to NVMe (SPANN-style) or an SSD graph is evaluated (this is the D11 switch REQ-X2-26 names); 128-bit prefixes; a PQ or random-rotation code if it wins the bake-off.
- **Deliberately unchanged at every stage:** the shard RPC, codebook closure, determinism, exact-count filter switching, the three recall metrics and removal before top-k.

### §VIII.3.11 Observability & evaluation

- **Per shard** (the REQ-G3-25 export): lists probed, entries scanned, scan GB/s per node, strategy mix, `budget_exhausted` rate by selectivity bucket, list-length skew, dead fraction, delta bytes, vector-view lag and canary recall.
- **Recall:** `AnnRecallReport` per generator gate and nightly; filtered recall per bucket; the T2-served stratum on every class M release touching T2.
- **Lanes and SLIs:** vector-view lag is part of lane L1i and is reported per tier with dip counts (§VIII.5.11; §XII.2).
- **K1 gate classes:** a codebook, IndexProfile or QuantizerProfile change is class M; data releases are class D.

### §VIII.3.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (run → observable result) | Kind | Layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-G3-04 | S0 | trace audit → a stage-C span for every returned candidate | deterministic | L5 | — |
| REQ-G3-11 | S0 | 10⁻²…10⁻⁶ selectivity buckets incl. anti-correlated → 0 violations | deterministic | L6 | S-QC13 |
| REQ-G3-22 | S0 | dense-only remove-then-read matrix; purge verification report | deterministic | L5 | — |
| REQ-G3-01 | S8 (simulation at S0) | segment-size audit → within `code_bytes_tN` and the T0 delta | deterministic | L0 | — |
| REQ-O4-301 | S0 | S0 recall report → R_idx = 1.0; CT-312 shape unchanged when the IVF flag is enabled in simulation | deterministic | L1 | — |
| REQ-G3-02 | S0 | mixed codebooks in one view → publication refused | deterministic | L1 | G3-FD-1 |
| REQ-G3-03 | S0 | per-release check → equal doc sets per shard across views | deterministic | L1 | — |
| REQ-G3-08 | S0 | probe list vs shard-local computation → identical; one CoarseProbe span per tier | deterministic | L1 | — |
| REQ-G3-09 | S0 | shard response → no repeated `doc_key` | deterministic | L1 | — |
| REQ-G3-10 | S8 (simulation at S0) | boundary unit tests at Σ m = 0 and E_max per shard-query over a multi-segment shard; strategy mix reported | deterministic | L1 | S-QC13 |
| REQ-G3-12 | S8 (simulation at S0) | anti-correlated filter → `budget_exhausted` with m; escalation per profile; K2 metric | deterministic | L4 | — |
| REQ-G3-13 | S0 | append and mask fixtures → checksums stable after activation | deterministic | L3 | FS-01, FS-05 |
| REQ-G3-14 | S0 | view-lag test → no document with two versions across views | deterministic | L3 | — |
| REQ-G3-16 | S0 | re-fit and re-assign from the same inputs → identical bytes | deterministic | L1 | — |
| REQ-G3-17 | S0 | switch and rollback drill → one release per region; prior generation retained ≥ 7 days | deterministic | L7 | — |
| REQ-G3-23 | S0 | profile or codebook mismatch → publication refused | deterministic | L3 | FS-20 |
| REQ-G3-24 | S0 | Find Similar integration → source excluded; suppressed seed refused | deterministic | L4 | — |
| REQ-G3-26 | S0 | restart drill → traffic only after checksum and warm-up; p99 time-to-ready recorded | deterministic | L7 | — |
| REQ-G3-28 | S8 (simulation at S0) | date and domain buckets → fewer entries scanned at equal recall | deterministic | L6 | S-QC13 |
| REQ-G3-05 | S0 | replay on two ISAs × two thread counts → byte-identical | deterministic | L4 | — |
| REQ-G3-06 | S0 | throttled replica → the same bytes, late | deterministic | L3 | — |
| REQ-G3-07 | S0 | simulation over the release's shard map → ≥ 99.9% capture of the global top-K | deterministic | L3 | — |
| REQ-G3-29 | S0 | lite p99 slice → within the allocation | agentic | L6 | — |
| REQ-G3-19 | S0 | gate log attached to the profile or codebook registration → floors met | agentic | L6 | — |
| REQ-X2-26 | S8 (simulation at S0) | M-class release touching T2 → gate record names the T2-served stratum | agentic | L6 | — |
| REQ-G3-20 | S0 | gate report → references ground-truth job records | deterministic | L6 | — |
| REQ-G3-21 | S0 | ZDR exclusion test; canary dashboard exists | deterministic | L4 | — |
| REQ-G3-30 | S0 | bake-off report attached to the QuantizerProfile registration | agentic | L6 | — |
| REQ-G3-15 | S8 (simulation at S0) | compaction → RAM high-water and duration metrics within bounds | deterministic | L7 | — |
| REQ-G3-18 | S8 (simulation at S0) | list-skew drift drill → re-clustering triggers | deterministic | L7 | G3-FD-3 |
| REQ-G3-25 | S0 | K2 dashboard and alarms exist before C0 sign-off | deterministic | L7 | — |
| REQ-G3-27 | S0 | `capacity.py --check` → passes with the G3 rows cited | deterministic | L0 | — |

**Part XIII walk REQs exercising this section:** REQ-X1e-01, REQ-X1e-02, REQ-X1e-03 and REQ-X1e-12 (§XIII.5); REQ-X1a-08 (§XIII.1).

**Production-hardening hook** (`61_X4` §5.5; §XV.3). Day-one hook: the shard RPC CT-312, codebook closure, and `AnnRecallReport` (R_idx = 1.0 at an exact scan). Configured off at v0: IVF plus codes, filtered IVF, compaction. Simulation proof (N ≥ 2): IVF on synthetic vectors at two shards, and the 0.90 floor alarm path (Q-39(c)). Cashed in: S8.

### §VIII.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-662, 2024-12-17): documents divided into 100,000 clusters, searching the nearest cluster and nearby ones, with 256-bit binary codes and an uncompressed rerank.
> - **INFERRED** (CL-661, 2024-12-17): the same family we chose (partition, binary code, float query, rerank), reached independently.
> - **UNKNOWN** (OQ-004, as of 2026-11-29): the current vector engine at 10¹¹.

## §VIII.4 Filter and specialised indexes

### §VIII.4.1 Problem & product contract

- **In scope.** The per-segment filter view (forward columns, per-value bitmaps, count tables, dead counts, the host directory); the host-ordered ordinal space every view shares; domain canonicalisation as a versioned policy; `FilterOrdinalSet` with exact or bounded counts; inline filter tags in vector entries; lexical filter composition; release-aligned filter statistics; the per-segment filter cache; the dedicated-index capability matrix; and the formats of the KE attribute, geo and series projections.
- **Out of scope.** Metadata values and encodings (§V.2); safety labels (§V.3); the doc → shard map and compaction (§VIII.5); the vector and lexical scans themselves (§VIII.3, §VIII.1); routing and the query-language decision (§IX.1); escalation and deadlines (§IX.2); the KE planner, engines and statement truth (§VII.4, §VII.5); the deny set (§XII.3).
- **Assumptions.** The 96-byte per-document metadata line holds filters, ids and ranking features together; random memory tests cost ≈ 80 ns each (unmeasured, RK-212).
- **The hard part.** Making every generator honour the same hard filters with zero violations at any selectivity, including 1,200-host allow-lists anti-correlated with language and date, without a random cache miss per candidate.

The component implements the filter fields of §I.6.1 Search (`includeDomains`, `excludeDomains`, published-date bounds, `category`, language, `moderation`), the entity-page path filters of §I.5, and the typed KE predicates that §VII.5 plans.

### §VIII.4.2 Requirements

**Functional** (the top three first).

- **REQ-G4-12 (MUST, C0)** `stage: S0` Every generator (lexical, dense, fresh-lane deltas, dedicated indexes, entity and geo generators, version-index lookups) receives the same `FilterSpec` digest, and H5 post-checks boundary days (when a bound has a sub-day time) and Snapshot versions, dropping disagreements (`SNAPSHOT_FILTERED` on Snapshot). *Acceptance:* S-QC13/S-QC14 hard gates; a sub-day bound test at 00:00Z ± 1 s. *(source: `38_G4`)*
- **REQ-G4-02 (MUST, C0)** `stage: S0` Domain entries compile to ordinal intervals under `HostCanonPolicy@v` (CT-G4-05), identical in H1 and the build; the manifest names the version and admission refuses a mismatched spec. *Acceptance:* a golden table of entries (IDN, ports, trailing dots, `*.`, paths) → intervals; a mismatch test. *(source: `38_G4`)*
- **REQ-G4-06 (MUST, C0)** `stage: S0` `FilterOrdinalSet` (CT-G4-02) reports `count.kind = exact` when no domain filter is present, when Σ|include intervals| ≤ S_scan, or when Σ|exclude intervals| ≤ S_scan (no include); otherwise `upper_bound` with value ≥ the true count. *Acceptance:* property tests over random specs and segments comparing to brute force (INV-G4-a). *(source: `38_G4`)*
- **REQ-G4-01 (MUST, C0)** `stage: S0` Every segment assigns ordinals in `sort_key = rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key` order under a named `sort_key_policy_version`, shared by all of the segment's views. *Acceptance:* a per-segment order check at readiness; mixed policy versions within a segment are refused. *(source: `38_G4`)*
- **REQ-D2-25 (MUST, C0)** `stage: S0` G4 filter columns use the D12 [§V.2] encodings, and hydration returns the `DocMetadata` of the indexed observation (INV-D2-a). *Acceptance:* a per-document agreement checker over a release; a boundary-day post-check test. *(source: `22_D2`)*
- **REQ-G4-04 (MUST, C0)** `stage: S0` The filter view stores D2's columns with D12's [§V.2] encodings, the safety, entity-link and country bytes, per-value bitmaps (day, language, secondary language, public category, safety) and a count table, all derived from the `DocMetadata` of the indexed observation. *Acceptance:* the per-document agreement checker (REQ-D2-25) extended to every column, bitmap and tag. *(source: `38_G4`)*
- **REQ-G4-05 (MUST, C0)** `stage: S0` Each deletion-bitmap version ships with a dead-count table and dead-rank index; readiness verifies Σ(count table − dead table) = live ordinals. *Acceptance:* readiness check; corruption injection test (FM-G4-2/3). *(source: `38_G4`)*
- **REQ-G4-07 (MUST, C0)** `stage: S0` The compiler materialises a set only when its count ≤ E_cap (PROPOSED lite 2×10⁵, auto 2×10⁶, deep 10⁷) and, on an H2 escalation, materialises by sequential scan over the domain intervals. *Acceptance:* Drill B [§VIII.4.9]; memory per shard-query bounded. *(source: `38_G4`)*
  - *Amended by O6 review (O6-ke-hybrid-3):* E_cap is a count per shard-query, summed over its segments, in the same unit as E_max (REQ-G3-10 as amended).
- **REQ-G4-08 (MUST, C0)** `stage: S0` Language matching counts and tests `primary = q ∨ primary ∈ {und, zxx} ∨ lang2 = q`; date filters never match `pub_day = 0`. *Acceptance:* unit tests; S-QC13 language and unknown-date buckets. *(source: `38_G4`)*
- **REQ-G4-09 (MUST, C0)** `stage: S0 (FILTERED-IVF clause at S8, simulation at S0)` — tags and the forward-column re-check exist at S0; FILTERED-IVF is configured off at v0 (§VIII.3.12 hook). Vector list entries carry a 4-byte tag `{pub_day, lang_class, flags}` with a tag-format version in the IndexProfile; FILTERED-IVF tests tags and intervals in the scan, and every survivor is re-checked on forward columns before return. *Acceptance:* tag/column agreement checksum; S-QC13 violations = 0 across selectivity buckets 10⁻²…10⁻⁶ including anti-correlated filters. *(source: `38_G4`)*
- **REQ-G4-11 (MUST, C0)** `stage: S0` The lexical generator leads with the filter when its exact count ≤ the segment `df` of the rarest required term, and otherwise runs block-max pruning that skips posting blocks outside the include intervals and checks residual predicates before heap insertion. *Acceptance:* exactness test against exhaustive filtered BM25; latency on S-QC13 buckets. *(source: `38_G4`)*
- **REQ-G4-13 (MUST, C0)** `stage: S0` G5 publishes `FilterStatistics` (CT-G4-04) per release and tier: the top 10⁷ hosts exactly, registrable-domain aggregates under a pinned PSL version, the tail bound and the global count table. *Acceptance:* H1 consumes it; a statistics-age alarm; brute-force check on a sample. *(source: `38_G4`)*
- **REQ-G4-14 (MUST, C0)** `stage: S0` Filter statistics and estimates never choose a shard strategy and never remove or widen a hard filter. *Acceptance:* code-path review; a test with deliberately wrong statistics shows only latency changes. *(source: `38_G4`)*
- **REQ-G4-15 (MUST, C0)** `stage: S0` Dedicated indexes declare CT-G4-09 capability fields and the router rejects unsupported filters with a 400 naming the index limit before dispatch; supported domain filters apply to the index's external URL. *Acceptance:* matrix tests of each dedicated index's documented filter limits (REQ-B1-36). *(source: `38_G4`)*
- **REQ-G4-18 (MUST, C1)** `stage: S4` `moderation: true` excludes documents whose safety is unsafe or `unknown` and reports the `unknown` exclusion count as an `extended` notice. *Acceptance:* label-backlog drill (FM-G4-8). *(source: `38_G4`)*
  - *Amended by ADR-080 item 3 (Q-46(c); Q-49):* the notice is the CT-048 code `SAFETY_UNKNOWN_EXCLUDED`, `details{count}` (§I.3.9). "`extended`" names its fidelity, a clone-added code; it is emitted on Search in both profiles, because no ADR keeps it `extended`-only (§I.2). *Acceptance (added):* the label-backlog drill checks the notice in both profiles.
- **REQ-G4-19 (MUST, C0)** `stage: S1` — its input is KE statements, which exist from S1 (the F-row default, §0.1.4). The KE attribute projection (CT-G4-06) provides equality bitmaps and three-valued range indexes over `[lo, hi]` with presence, with unit and FX normaliser versions in its definition; exact KE filters never return `unknown` as a match. *Acceptance:* INV-G4-c property tests; S-QC10/S-QC06 predicate-accuracy controls (REQ-B4-09). *(source: `38_G4`)*
- **REQ-G4-20 (MUST, C1)** `stage: S4` The KE geo projection (CT-G4-07) stores level-30 cell ids sorted per Hilbert-range partition balanced by point count, answers radius, area and nearest-k queries by covering plus exact test, and publishes per-partition watermarks. *Acceptance:* brute-force distance comparison on a sample; Places listing determinism test (REQ-B1-51). *(source: `38_G4`)*
- **REQ-G4-21 (SHOULD, C1)** `stage: S4` The KE series projection (CT-G4-08) stores Δ-of-Δ/XOR chunks per `(entity, predicate, source)` window, month and year roll-ups, and period-sliced three-valued range indexes over the latest 24 periods. *Acceptance:* round-trip codec tests; a restatement test. *(source: `38_G4`)*
- **REQ-G4-03 (MUST, before C0 sign-off)** `stage: S0` The bare-host, wildcard-apex and path-prefix semantics are confirmed against Exa's documentation, or by contract checks against its live API made with the reference provider's written permission (ADR-081 item 2), and recorded as the default policy version. *Acceptance:* a dated check log; policy version updated. *(source: `38_G4`; ADR-013; ADR-081 item 2)*
  - *Discharged by ADR-076 item 6 (Q-43(e)), replacing ADR-013 item 8's defaults; a design choice under the parity rule, read from the documented entry forms (CL-672):* the default becomes `HostCanonPolicy@v2`: a bare host matches the host and all its subdomains; `*.d` matches proper subdomains of `d` only, never the apex; `host/p` matches a URL whose host equals `host` and whose path equals `/p` or starts with `/p/` (segment boundaries, not byte prefixes). Whether a bare host in a path entry also covers subdomains is undocumented; the default is the exact host (OQ-456). IDNA, case, trailing-dot and port normalisation are unchanged. The change is a policy-version bump with no rebuild.

**Non-functional** (each links forward to its deep dive, drills and metrics).

- **REQ-G4-10 (SHOULD, C0)** `stage: S0` The vector scan applies the deletion-bitmap test to stage-A survivors with M_A over-provisioned by the segment's dead fraction (request to G3). *Acceptance:* equal R_idx at lower per-query cache misses, measured. *(source: `38_G4`; ADR-013)* → §VIII.4.7.3, §VIII.4.9, §VIII.4.11
- **REQ-G4-16 (SHOULD, C0)** `stage: S0` Shards keep a per-segment filter cache keyed by `(segment_id, deletion_bitmap_version, spec_digest)` (domain intervals keyed without the bitmap version), never caching deny-set effects. *Acceptance:* a remove-then-read test with a warm cache (INV-4); hit-rate metric. *(source: `38_G4`)* → §VIII.4.7.2, §VIII.4.9, §VIII.4.11
- **REQ-G4-17 (SHOULD, C0)** `stage: S0` K2 exports per shard: compile time, count kind mix, S_scan hits, escalations per spec digest, cache hit rate, tag-test pass rates and `unknown` safety share by tier. *Acceptance:* dashboard and alarms before C0 sign-off. *(source: `38_G4`; ADR-013, ADR-014)* → §VIII.4.7.3, §VIII.4.9, §VIII.4.11
- **REQ-G4-22 (MUST, C0)** `stage: S0` The worksheet gains rows for G4's per-doc allocation (§2.2 [§VIII.4.3]), inline tag bytes per vector, NVMe URL key bytes, count-table bounds, the filter cache size, and S_scan and E_cap. *Acceptance:* `assumptions.csv` diff; `capacity.py` reproduces §2.2–§2.3 [§VIII.4.3]. *(source: `38_G4`; ADR-013, ADR-014)* → §VIII.4.7.3, §VIII.4.9, §VIII.4.11

### §VIII.4.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Metadata line | 96 bytes/doc, served docs; G4 uses ≈ 50.3 (T1/T2) and ≈ 62.3 (T0) of it (`38_G4` §2.2) | derived | columns + per-value bitmaps + a sparse count table, no bit-sliced dates | `H:metadata_ram_bytes` · design point |
| T2 node RAM fill | 90.0% of usable RAM; 93.9 GiB to the 99% alarm | derived | per-doc growth beyond ≈ 23 bytes adds T2 nodes; filter cache fixed at 1 GB per node | `H:t2_node_ram_fill`, `H:t2_alarm_headroom_gib`, `H:t2_filter_cache_gb_per_node` · design point |
| Docs per T2 shard | 9.0×10¹⁰ ÷ 21 ≈ 4.3×10⁹ docs | derived | a 536 MB bitmap per value; random tests are cache misses | `H:served_t2`, `H:nodes_t2` · design point |
| Exact count by scan | S_scan = 10⁷ ordinals ≈ 2.5 ms | derived (`38_G4` §2.3) | exact counts in the three common cases; bounds otherwise | not a worksheet line (REQ-G4-22 adds it) |
| Exact bitmap AND on a T2 shard | ≈ 15 ms at `38_G4`'s 3.2×10⁹-doc shard; ≈ 20 ms scaled to 4.3×10⁹ | derived (`38_G4` §2.3) | count tables give O(1) broad-conjunction counts instead | not a worksheet line |
| Random filter tests | 4.7–32 ms per filtered T2 shard-query at `38_G4`'s 28-shard sizing (more at `H:nodes_t2` = 21, worksheet v4) | derived (unmeasured) | inline 4-byte tags in vector entries (≈ 424 GB per replica) | not a worksheet line (REQ-G4-22 adds tag bytes) |
| Domain entries | ≤ 1,200 per list → ≤ 2,400 ordinal intervals in ≤ 19 KB | role target (DOCUMENTED contract) | host-ordered ordinals | §I.6.1 |
| Entity pages | 1.5×10⁹ pages | derived | entity pages filterable by domain path like any document | `H:entity_pages` · design point |

### §VIII.4.4 Interfaces / API

**Core entities.**
- `FilterSpec`: the canonical request filter (request fields only, `HostCanonPolicy@v`), identified by its digest.
- `FilterOrdinalSet`: per segment, include and exclude ordinal intervals, residual predicates, a count `{value, kind ∈ exact | upper_bound}` and an optional materialised set.
- `FilterView`: forward columns, per-value bitmaps, the count table, dead counts and the host directory, with readiness.
- `FilterStatistics`: per release and tier, exact heavy hosts, a deterministic tail bound and global count tables.
- KE projections: `AttributeIndex`, `GeoIndex`, `SeriesStore`.

**Contracts produced** (§III.15): CT-317 `FilterOrdinalSet`; CT-318 `FilterView`, readiness and `DeadCounts`; CT-319 `FilterStatistics` (published by G5 under this definition; it realises CT-220); CT-320 `HostCanonPolicy`; CT-321…323 the KE projections (built by F5 in this format; they implement CT-172); CT-324 the dedicated-index capability fields (refining CT-040).

**Contracts consumed.** CT-316 `FilterSpec` (H1 produces it in this section's canonical form); `DocMetadata` of the indexed observation and its encodings (§V.2); D3 safety labels (§V.3); CT-066 (the manifest names `sort_key_policy_version`, `HostCanonPolicy@v` and `FilterStatistics`); CT-071 (deny set, never cached here).

**Errors.** A spec whose policy version differs from the manifest's is refused at admission. An unsupported filter on a dedicated index is a 400 naming the index limit, before dispatch (REQ-B1-36, §I.6.1). `moderation: true` reports its `unknown` exclusion count as the notice `SAFETY_UNKNOWN_EXCLUDED` (§I.3.9), in both profiles (Q-46(c); Q-49; REQ-G4-18 as amended). Snapshot post-checks drop disagreements with `SNAPSHOT_FILTERED`.

### §VIII.4.5 Data model

- **Ordinals.** Per segment, in `sort_key = rev_host ‖ 0x01 ‖ path ‖ 0x00 ‖ doc_key` order under `sort_key_policy_version`, shared by the lexical, vector, filter, deletion and doc→obs views (REQ-X2-24, §VIII.5). Shard placement stays hash-random by `doc_key`.
- **Forward columns** (fixed-width, ordinal-indexed): `pub_day`, primary and secondary language, public category, safety, entity-link and country bytes, the release stamps CT-268 (u32, written by §VIII.5).
- **Per-value bitmaps** for day, language, secondary language, public category and safety; a **sparse count table** over language × public category × moderation × day; a **dead-count table and dead-rank index** per deletion-bitmap version.
- **Host directory:** reversed-host → ordinal range per segment; URL sort keys are in RAM for T0 and on NVMe for T1/T2 (≈ 25 B/doc).
- **Vector entry tag:** 4 bytes `{pub_day u16, lang_class u8, flags u8}` with a tag-format version in the IndexProfile.
- **Filter cache** per shard: `(segment_id, deletion_bitmap_version, spec_digest)` → materialised set; domain intervals keyed without the bitmap version.
- **KE projections:** equality bitmaps and three-valued range indexes over `[lo, hi]` with presence (attributes); sorted level-30 cell ids in Hilbert-range partitions balanced by point count (geo); Δ-of-Δ/XOR chunks with month and year roll-ups and period-sliced range indexes over the latest 24 periods (series). Each publishes a watermark.

### §VIII.4.6 High-level design

1. **Write.** The builder derives every column, bitmap, count and tag from the `DocMetadata` of the indexed observation, in ordinal order; readiness checks Σ(count − dead) = live ordinals and the tag/column agreement checksum.
2. **Write.** G5 publishes `FilterStatistics` per release and tier for §IX.1.
3. **Read.** H1 canonicalises the request into a `FilterSpec` under `HostCanonPolicy@v`; statistics set class, tier and deadline only.
4. **Read.** Every generator receives the same spec digest. Per segment the shard compiles domain entries into ordinal intervals, computes the count, and hands `FilterOrdinalSet` to the lexical lead rule (§VIII.1.7.4) and the dense strategy switch (§VIII.3.7.2); survivors are re-checked on forward columns.
5. **Read.** H5 post-checks sub-day date bounds and Snapshot versions at hydration and drops disagreements (§IX.5).
6. **On demand.** On an escalation, the compiler materialises a set by sequential scan over the domain intervals and caches it per segment.

```
 request ─▶ H1: FilterSpec(HostCanonPolicy@v) ─digest─▶ every generator (lexical · dense · fresh · dedicated · entity · geo · version)
 shard, per segment (ordinals in rev_host ‖ path ‖ doc_key order):
   domain entries ─▶ ordinal intervals ─▶ count {exact | upper_bound} ─▶ FilterOrdinalSet
        ├─▶ lexical: filter-led iff m ≤ L, else block/page skip outside intervals
        └─▶ dense: skip | EXACT | FILTERED-IVF with inline 4-byte tags
   every survivor re-checked on forward columns ─▶ H5 boundary-day and Snapshot post-check
 build: DocMetadata(indexed obs) ─▶ columns · bitmaps · count table · dead counts · tags  (readiness Σ check)
```

```mermaid
flowchart TD
  RQ[request] --> FS[H1: FilterSpec under HostCanonPolicy]
  FS --> GEN[every generator gets one spec digest]
  GEN --> IV[domain entries to ordinal intervals]
  IV --> CT[count: exact or upper bound]
  CT --> LX[lexical lead rule]
  CT --> DV[dense strategy switch with inline tags]
  LX --> RC[re-check on forward columns]
  DV --> RC
  RC --> PC[H5 boundary-day and Snapshot post-check]
  MD[DocMetadata of the indexed observation] --> FV[columns, bitmaps, count table, dead counts, tags]
```

### §VIII.4.7 Deep dives

#### §VIII.4.7.1 Host-ordered ordinals and canonicalisation

*Discharges* the determinism of REQ-G4-01, REQ-G4-02 and REQ-G4-03. *Invariant:* INV-159.

The most important filter decision is the ordinal order. Numbering documents by reversed host, then path, then `doc_key` turns each domain entry into one or two ordinal intervals: 1,200 entries become at most 2,400 intervals in about 19 KB, and every view skips whole blocks or pages outside them. Placement across shards stays hash-random, so k_s and load balance are unchanged. The same string must mean the same set at request time and build time, so canonicalisation (IDN, ports, trailing dots, `*.`, paths) is one versioned policy shared by H1 and the build and named in the manifest. Defaults (`HostCanonPolicy@v2`, set by ADR-076 item 6 in place of ADR-013 item 8's v1 defaults): a bare host matches the host and all its subdomains; `*.d` matches proper subdomains only, never the apex; `host/p` matches the path `/p` or anything under `/p/`, at segment boundaries, never as a byte prefix (a path entry's host is matched exactly until OQ-456 is settled). Under reversed-host ordinals a bare host is still one interval (the reversed host and its `.`-suffixed descendants) and `*.d` is that interval minus the apex's own run, so the 2,400-interval bound holds. The move from v1 is a policy-version bump with no rebuild. **Chose** host-ordered ordinals. **Switch when** never to `doc_key` order or host-affine sharding; tenant-affine placement becomes reasonable only for small private corpora at C3.

#### §VIII.4.7.2 Exact or bounded counts, lazy materialisation and the cache

*Discharges* REQ-G4-16 and the counting rules REQ-G4-06, REQ-G4-07. *Invariant:* INV-158.

Counts are exact where they are cheap: with no domain filter (the count table answers in O(1)), when the include intervals cover ≤ S_scan = 10⁷ ordinals, or when only excludes are present and they cover ≤ S_scan. Otherwise the count is an upper bound that is never below the true count, so it can only steer the dense switch toward FILTERED-IVF. A set is materialised only below E_cap (PROPOSED lite 2×10⁵, auto 2×10⁶, deep 10⁷) or on an escalation, by a sequential scan over the domain intervals. Agents reuse allow-lists, so a per-segment cache keyed by segment, deletion-bitmap version and spec digest keeps the second request cheap; it never caches deny-set effects, which are applied fresh on every read (INV-4). **Chose** exact-or-bounded counts. **Switch when** never to sketches; the bounds tighten as the count table grows.

#### §VIII.4.7.3 Inline tags and lexical composition

*Discharges* REQ-G4-10, REQ-G4-17 and REQ-G4-22, with REQ-G4-09 and REQ-G4-11. *Invariants:* INV-156, INV-20.

A filtered scan that tests a 536 MB bitmap per candidate (a 4.3×10⁹-doc T2 shard) pays a cache miss each time: 4.7–32 ms per filtered T2 shard-query at `38_G4`'s 28-shard sizing, and more on worksheet v4's larger shards (`H:nodes_t2` = 21). Four-byte tags stored inside each vector entry make the date and language tests sequential and almost free in the scan; domain intervals are tested on the ordinal in the same pass, and the deletion-bitmap test moves after stage A with M_A over-provisioned by the segment's dead fraction (ADR-013 item 6). Every survivor is re-checked on forward columns before return. On the lexical side the filter leads when its exact count is at most the rarest required term's df; otherwise term-led pruning skips blocks outside the intervals and checks residual predicates before heap entry, so only members ever enter the heap and pruning stays exact. Filter statistics and estimates never choose a shard strategy and never remove or widen a hard filter. **Chose** inline tags. **Switch when** the tag format needs a new field: bump the tag-format version in the IndexProfile (a structural release).

#### §VIII.4.7.4 KE projections: three-valued ranges and geo coverings

*Discharges* the exactness of REQ-G4-19, REQ-G4-20 and REQ-G4-21. *Invariant:* INV-160.

KE values carry uncertainty, so a range predicate such as "employees > 100" has three answers. The attribute projection indexes `[lo, hi]` with presence: an exact filter returns only values wholly inside the range, never `unknown` or straddling values, and the candidate operator returns straddlers separately. Unit and FX normaliser versions are part of the projection's definition. Geo stores sorted level-30 cell ids per Hilbert-range partition, answers radius, area and nearest-k by a covering of 8–16 cells plus an exact distance test, and a city query touches one or two partitions. Series store compressed chunks per (entity, predicate, source) delivery window with roll-ups. Each projection publishes a per-partition watermark, and plans that use one as an exact filter read at `t_safe` (§VII.5). **Chose** three-valued ranges. **Switch when** a predicate needs a fourth state; never to text matching for typed predicates.

### §VIII.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| URL sort-key ordinals (chosen) vs `doc_key` order | domain entries become intervals; postings compress better | — | ADR-013 |
| Hash placement (chosen) vs host-affine sharding | host-affine breaks the k_s rule and creates hot shards | tenant corpora at C3 | — |
| Columns + bitmaps + count table (chosen) vs columns only or bitmaps only | columns only cost ≈ 8.6 GB per date count on a T2 shard (6.4 GB at `38_G4`'s 28 shards); bitmap ANDs cost ≈ 15–20 ms | — | — |
| Exact-or-bounded counts (chosen) vs estimates | estimates misroute below the router | — | ADR-013 |
| Inline tags (chosen) vs random bitmap probes or per-value indexes | random tests cost 4.7–32 ms per shard-query | — | ADR-013, ADR-014 |
| Exact heavy hosts + tail bound (chosen) vs count-min sketches | sketches only over-estimate and need independence | — | ADR-013 |
| Three-valued KE ranges (chosen) vs sorted pairs or trees | yes / no / unknown is the KE's language | — | — |

### §VIII.4.9 Failure modes & drills

Drill ids qualify `38_G4` §10's rows (`G4-FD-n` is `38_G4` FM-G4-n); Drills A–C are `38_G4` §10's named drills.

| Fault | Detection (item-11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Canonicalisation drift between H1 and the build | policy-version mismatch at admission; S-QC13 violations; zero-result spikes | refuse mismatched specs; roll the policy on both sides | INV-20, INV-159 | G4-FD-1, Drill C |
| Count table below m after a build bug | readiness Σ; sampled recount | reject at P3; rebuild | INV-158 | G4-FD-2 |
| Dead-count table missing | readiness refusal | release waits; previous release serves | INV-3 | G4-FD-3 |
| Anti-correlated allow-list escalation storm | escalations per spec digest; `budget_exhausted` by bucket | materialise and cache; per-tenant escalation cap | INV-8 | G4-FD-4, Drill B |
| Tags stale against forward columns | tag/column checksum at readiness | reject the segment | INV-11 | G4-FD-5 |
| Filter statistics missing or late | statistics-age alarm | H1 assumes the broad class (latency and deadline only; shard strategies unchanged, REQ-G4-14) | INV-20 | G4-FD-6 |
| Boundary-day post-check disabled | S-QC13 time-bound tests | release gate fails | INV-44 | G4-FD-7 |
| `unknown` safety share spikes | `unknown` share by tier | drain the label backlog; notice counts | INV-8 | G4-FD-8 |
| KE geo partition hot or watermark stalled | per-partition p99; watermark stall alarm | split at next base; exact plans read older `t` | INV-3, INV-11 | G4-FD-9 |
| Path-prefix key block read fails | read error counter | fail that shard-query and hedge; never treat as match-all | INV-20 | G4-FD-10 |

### §VIII.4.10 Evolution

- **v0** (5×10⁶ docs, one host): the same segment layout, columns, bitmaps and count table; forward-scan counts suffice, but the code path is the design-point path.
- **prior (10⁹):** inline tags arrive with FILTERED-IVF; the statistics table appears.
- **Design point:** everything above; Hilbert-range geo partitions; period indexes.
- **100×:** tags travel with the lists if they move to SSD (they are part of the entry); count tables are unchanged; the host directory grows sublinearly; a per-host-bucket summary per list block may return.
- **Deliberately unchanged:** the canonical `FilterSpec`, host-ordered ordinals, exact-or-bounded counts, the lead/verify rule and the hydration post-checks. `userLocation` is never a filter.

### §VIII.4.11 Observability & evaluation

- **Per shard** (the REQ-G4-17 export): compile time, count-kind mix, S_scan hits, escalations per spec digest, filter-cache hit rate, tag-test pass rates and the `unknown` safety share by tier.
- **Correctness:** S-QC13 and S-QC14 violation counts (hard gates, zero allowed); the per-document agreement checker (REQ-D2-25); admission policy-version mismatches; statistics age.
- **KE:** projection watermarks and per-partition p99 (lane L6 for the KE side, §III.5).
- **K1 gate classes:** data releases are class D; a `sort_key_policy_version` or tag-format change is structural (class M); a `HostCanonPolicy` default change rides a policy-version bump checked at admission.

### §VIII.4.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (run → observable result) | Kind | Layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-G4-12 | S0 | hard gates; sub-day bound at 00:00Z ± 1 s → disagreements dropped | deterministic | L6 | S-QC13, S-QC14 |
| REQ-G4-02 | S0 | golden table of entries → intervals; mismatched spec refused at admission | deterministic | L1 | — |
| REQ-G4-06 | S0 | random specs and segments vs brute force → `exact` exact, `upper_bound` never below | deterministic | L1 | — |
| REQ-G4-01 | S0 | readiness order check → mixed policy versions in a segment refused | deterministic | L1 | — |
| REQ-D2-25 | S0 | per-document agreement checker over a release; boundary-day post-check | deterministic | L4 | — |
| REQ-G4-04 | S0 | agreement checker over every column, bitmap and tag → zero disagreements | deterministic | L4 | — |
| REQ-G4-05 | S0 | readiness Σ check; corruption injection → refused | deterministic | L1 | G4-FD-2, G4-FD-3 |
| REQ-G4-07 | S0 | anti-correlated allow-list → escalation materialises by scan; memory per shard-query bounded | deterministic | L7 | Drill B |
| REQ-G4-08 | S0 | language and unknown-date buckets → rule holds | deterministic | L1 | S-QC13 |
| REQ-G4-09 | S0 (FILTERED-IVF clause at S8) | tag/column checksum; 0 violations across 10⁻²…10⁻⁶ buckets | deterministic | L6 | S-QC13 |
| REQ-G4-11 | S0 | filtered BM25 vs exhaustive → identical; latency per bucket recorded | deterministic | L4 | S-QC13 |
| REQ-G4-13 | S0 | statistics published per release → consumed by H1; age alarm; sampled brute-force check | deterministic | L4 | — |
| REQ-G4-14 | S0 | deliberately wrong statistics → only latency changes | deterministic | L4 | — |
| REQ-G4-15 | S0 | capability matrix → 400 before dispatch for unsupported filters | deterministic | L2 | — |
| REQ-G4-18 | S4 | label-backlog drill → `unknown` excluded and counted | deterministic | L7 | G4-FD-8 |
| REQ-G4-19 | S1 | three-valued property tests; predicate-accuracy controls | deterministic | L1 | S-QC10, S-QC06 |
| REQ-G4-20 | S4 | brute-force distance comparison; Places listing determinism | deterministic | L4 | — |
| REQ-G4-21 | S4 | codec round-trip; restatement test | deterministic | L1 | — |
| REQ-G4-03 | S0 | dated check log (documentation, or live checks under the reference provider's written permission) → default policy version updated (discharged: ADR-076 item 6, `HostCanonPolicy@v2`) | agentic | — | — |
| REQ-G4-10 | S0 | measured run → equal R_idx at fewer cache misses per query | deterministic | L7 | — |
| REQ-G4-16 | S0 | remove-then-read with a warm cache → removed document absent | deterministic | L4 | — |
| REQ-G4-17 | S0 | dashboard and alarms exist before C0 sign-off | deterministic | L7 | — |
| REQ-G4-22 | S0 | `assumptions.csv` diff → `capacity.py` reproduces the G4 rows | deterministic | L0 | — |

**Part XIII walk REQs exercising this section:** REQ-X1a-04 (one `doc_key`, the tie-breaker of the sort key) and REQ-X1a-08 (§XIII.1).

**Production-hardening hook** (`61_X4` §5.5; §XV.3). Day-one hook: the canonical `FilterSpec`, host-ordered ordinals and exact or bounded counts. Configured off at v0: inline tags with filtered IVF. Simulation proof (N ≥ 2): property tests for count soundness (INV-158). Cashed in: S8.

### §VIII.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-673, 2024-12-17): inverted indexes from each filterable value to document ids, searching only matching documents.
> - **DOCUMENTED** (CL-672, as of 2026-11-29): a domain entry is a hostname, a hostname plus path prefix, or a `*.` wildcard, ≤ 1,200 per list.
> - **UNKNOWN** (as of 2026-11-30): the documentation names the three entry forms but not whether a bare host covers its subdomains, whether `*.d` includes the apex, or whether a path entry covers its host's subdomains (OQ-456).

## §VIII.5 Build, shard, tier and publication (with the entity-page renderer)

### §VIII.5.1 Problem & product contract

- **In scope.** In-shard immutable segment sets plus versioned sparse overlays; the leased, fenced release coordinator and stateless pure builders; the re-insert rule; the manifest checker; required and optional views per tier; sharding by hash buckets and value tiers; staged activation, the serving directory and the hot window; pins; compaction; global statistics generations; structural releases and rollback; cross-region transport by segment replication (Q-38 C2); removal through publication; and the entity-page renderer with `ke_cut` (ADR-026).
- **Out of scope.** The publication protocol P1–P7 and the release manifest's place in the consistency model (§III.7, which this section implements); read-set binding at admission (§IX.2); the TierPlan and selection (§V.3); derived-column bindings and completion ranges (§VI.2); purge execution and copy classes (§VI.5); region-loss posture (§XII.2).
- **Assumptions** (E5, PROPOSED): Δ = 60 s; a 15-minute hot window; merge write amplification W = 4–6; object-store reads ≈ 3 GB/s and local NVMe ≈ 10 GB/s per serving node.
- **The hard part.** Publishing every tier, view and component of a region as one consistent release every minute, with per-document version agreement, while GPUs lag, replicas straggle, regions diverge in time and removals must never resurrect.

The component serves every read surface through the bound release (§III.6), Snapshot reads (§I.6.9) and the entity pages that Search and Answer return (§I.5).

### §VIII.5.2 Requirements

**Functional** (the top three first).

- **REQ-G5-06 (MUST)** `stage: S0` Before P5, a manifest checker verifies: tier membership = 1 per `doc_key`; tier docs and bytes within quota ± 1%; readiness and checksum for every segment; codebook closure; required views for new versions; move and eviction counts within the TierPlan budget; merge-output catch-up equal to the referencing release. *Acceptance:* each check has a negative test that blocks publication. *(source: `39_G5`)*
- **REQ-G5-08 (MUST)** `stage: S0` Replicas activate a release only after every referenced segment is resident and checksum-verified, and only after a per-delta self-test passes (sampled self-retrieval by rare term and own vector; masked documents absent). *Acceptance:* corrupt-object and wrong-segment injection tests (FD-2, FD-3). *(source: `39_G5`)*
- **REQ-G5-03 (MUST)** `stage: S0` A document version is re-inserted into a segment iff a segment-resident view's artifact key differs from the indexed one. Otherwise only overlays change. *Acceptance:* a replay of a cosmetic-refresh fixture yields no segment bytes and a moved doc→obs entry. *(source: `39_G5`)*
- **REQ-G5-01 (MUST)** `stage: S0` Each (tier, shard, view group) is a set of immutable segments (base + L0/L1/L2). No activated segment is mutated. *Acceptance:* segment checksums are stable after activation; FS-01/FS-05 tests. *(source: `39_G5`)*
  - *Qualified form (O4-consistency-4; ADR-066 practice):* "L0/L1/L2" here are LSM segment levels (level-0, level-1 and level-2 segments), not freshness lanes and not test levels.
- **REQ-G5-02 (MUST)** `stage: S0` Mutable per-document state (deletions, doc→obs, doc scalars) is held only in versioned sparse overlays, readable at any release in the hot window. *Acceptance:* the overlay-closure checker (INV-G5-c) at every release; a read at r returns base ⊕ deltas ≤ r. *(source: `39_G5`)*
- **REQ-X2-28 (MUST)** `stage: S0` A carried view presents its source key. INV-11 admits recorded carries only. *Acceptance:* the per-document agreement checker passes on a replay with carries, and lineage resolves every carry to its source. *(source: `59_X2`, was REQ-X2-DIP-14, `dataflow-index-publication`; ADR-015)*
- **REQ-G5-05 (MUST)** `stage: S0` One leased, fenced coordinator per home region performs P1, P4 and P5. Builders are stateless, and a re-run with identical inputs produces the same `segment_id` and checksum. *Acceptance:* a double-run test; the zombie-coordinator test (FS-03). *(source: `39_G5`)*
- **REQ-G5-07 (MUST)** `stage: S0` Required views per tier follow D3's table [§VIII.5.7.2], including T0's update rule with a 30-min cap (PROPOSED) after which the vector view becomes optional for that update. *Acceptance:* the view-lag test; no document with two versions across views; dip counts reported. *(source: `39_G5`)*
- **REQ-X2-21 (MUST)** `stage: S0` Required views follow ADR-011 §3 per tier: the T0-update vector is required up to 1,800 s, and fresh degrades at H. *Acceptance:* in a GPU-outage drill, T0 non-fresh updates stay one version stale for ≤ 30 min with no dense dip, and L1i[fresh] p99 ≤ 300 s. *(source: `59_X2`, was REQ-X2-DIP-07, `dataflow-index-publication`; ADR-011)*
- **REQ-E4-18 (MUST, G5 implements)** `stage: S0` Hold-then-degrade: a version whose required views are complete waits ≤ H (PROPOSED 90 s) for its optional views, then enters without them, and the optional view drops its old entry. *Acceptance:* in a GPU-outage drill, L1i p50 rises by ≤ H and no document is split across versions. *(source: `27_E4`; ADR-011)*
  - *Amended by ADR-011 item 3:* adds the T0-update exception: the T0 doc-slot vector on updates is required up to `t0_update_vector_cap_s` = 1,800 s and optional after it, while versions with `lane_hint = fresh` degrade at H.
- **REQ-X2-24 (MUST)** `stage: S0` All views of a segment share URL sort-key ordinals under one `sort_key_policy_version`. *Acceptance:* the manifest checker refuses mixed versions. *(source: `59_X2`, was REQ-X2-DIP-10, `dataflow-index-publication`; ADR-013)*
- **REQ-X2-29 (MUST)** `stage: S0` CT-268 stamps are produced by G5 and never reset. *Acceptance:* a space-switch drill and a tier-move drill create no new `first_visible_release` values. *(source: `59_X2`, was REQ-X2-DIP-15, `dataflow-index-publication`; ADR-015)*
- **REQ-G5-10 (MUST)** `stage: S0` Every release newer than (newest − hot window, PROPOSED 15 min) stays servable on every in-sync replica, and the shard service implements CT-H2-2's statuses. *Acceptance:* a rollover-during-deep-request test; zero `RELEASE_NOT_LOADED` on in-sync replicas for in-window releases. *(source: `39_G5`)*
- **REQ-G5-11 (MUST)** `stage: S6` — pins are a C2 read mode (§III.6)` Pins up to 7 days are served by a regional pin pool from the segment store. Past retention they return `409 RELEASE_NOT_RETAINED`. Pins apply the current deny set. *Acceptance:* a pin replay equals the original modulo removals; a purge-during-pin test. *(source: `39_G5`)*
- **REQ-G5-12 (MUST)** `stage: S0` Segments are garbage-collected only when unreachable from the hot window, registered pins (CT-E1-4), the rollback set and in-flight compaction plans. A purge overrides retention via purge substitutes. *Acceptance:* the GC root audit; a purge verification scan. *(source: `39_G5`)*
- **REQ-G5-13 (MUST)** `stage: S8 (simulation at S0)` — bucket movement exists only with N > 1 shards; the 2¹⁶-bucket map itself exists at S0. Per tier, `doc_key` maps to 2¹⁶ buckets, placed on shards by weighted rendezvous. A shard-map generation change moves only reassigned buckets, each bucket in exactly one shard per release. *Acceptance:* a movement-fraction test for n → n+1 shards (≈ 1/(n+1)); INV-17 checker. *(source: `39_G5`)*
- **REQ-G5-14 (MUST)** `stage: S0` Tier moves and bucket moves are a delete plus an insert in one manifest, within per-release budgets. *Acceptance:* the FD-7 drill. *(source: `39_G5`)*
- **REQ-G5-15 (MUST)** `stage: S0` Every query that touches a tier queries all its shards. Selection happens across tiers only, at the design point. *Acceptance:* a plan audit; S-QC06/S-QC13 slices unaffected by routing hints. *(source: `39_G5`)*
- **REQ-G5-16 (SHOULD)** `stage: S0` G5 publishes `CollectionStats@gen` (daily) with per-tier df, and a tier-routing summary including a T2-only presence filter, for H1's lite routing. *Acceptance:* the lite p99 slice on QC-02 T2-only fixtures; filter FPR ≤ 1%. *(source: `39_G5`)*
- **REQ-G5-17 (MUST)** `stage: S0` Lexical scoring uses the manifest's stats generation, never per-segment statistics. A stats rotation is a structural release with a golden-set rank-correlation check. *Acceptance:* identical scores across replicas and regions; the rotation-refusal test (FD-14). *(source: `39_G5`)*
- **REQ-G5-19 (MUST)** `stage: S5` — a read region is S5 (§0.1.4). Manifests are region-independent and content-addressed, naming segments by `segment_id` with checksums. Read regions receive segments by replication and activate independently. *Acceptance:* a byte-equality audit across regions; a foreign-token refusal (INV-10). *(source: `39_G5`)*
- **REQ-G5-20 (MUST)** `stage: S5` — a read region is S5 (§0.1.4). A compaction output is referenced by a manifest only after every serving region reports it staged. *Acceptance:* the FD-10 drill; no activation stall attributable to a base transfer. *(source: `39_G5`)*
- **REQ-G5-22 (MUST)** `stage: S0` Structural releases carry K1 gate evidence ids and are staged before the switch: in place when the changed views are ≤ ~15% of node RAM per shard, otherwise on a temporary replica group. *Acceptance:* a headroom check in the release plan; the migration runbook test. *(source: `39_G5`; ADR-011, ADR-015, ADR-016)*
  - *Amended by ADR-016 item 2:* the headroom check names the tier and counts every space-dependent byte of a vector view (codes, rescoring vectors and passage vectors; REQ-X1e-01).
  - *Amended by ADR-075 (`65_X6` D5, ADR-016 as amended):* on the GCP index shape a T2 shard (≈ 8.71 TB) plus the new generation's staged codes and int8 (≈ 4.93 TB) exceeds the node's 12.9 TB of local SSD, so the in-place T2 fit fails. T2 follows T0's pattern: the surge replica group holds the old generation and each swapped replica reloads the new views from the segment store (REQ-X6-08). The reload and surge-hold times are UNVERIFIED until K2 measures them.
- **REQ-X6-08 (MUST)** `stage: S8 (simulation at S0)` — a per-replica swap needs ≥ 2 replicas per shard group, as REQ-X2-31's Rule T does; the note's `S5` tag is replaced at fold (O4-decomposability-1). On the GCP index shape, a T2 per-replica swap reloads B's views from the segment store under Rule T. K2 records `t2_reload_s` per swap, and a reload over 30 min per replica raises the D5 lever. *Acceptance:* a migration drill on the reference build records `t2_reload_s`; the alarm fixture fires at 31 min. *(source: `65_X6` D5; ADR-075)*
- **REQ-G5-23 (MUST)** `stage: S0` Rollback is a forward release re-pointing to earlier segment sets with the current deletion overlay. Component-level rollback is permitted only for dual-maintained generations. *Acceptance:* a rollback-after-takedown test (removed content stays hidden); a version-split refusal test. *(source: `39_G5`)*
- **REQ-G5-24 (MUST)** `stage: S0` Builds mask every `doc_key` suppressed at the build's deny epoch. Live segments are rewritten by `D_force`. Retained segments age out within the pin horizon, and substitutes are written for them only on the expedited path. All of this is verified across regions and caches. *Acceptance:* the resurrection test across rollback, merge, pin and restore. *(text as amended by ADR-049 item 9)* *(source: `39_G5`; ADR-049)*
- **REQ-G5-25 (MUST)** `stage: S0` Every manifest records `ke_cut` K_n, `selection{policy_version, plan_id, verdict_gen range}`, `stats@gen`, `shard_map@gen` and builder digests (INV-5). *Acceptance:* lineage explain from a read-set token down to segment inputs. *(source: `39_G5`; ADR-026)*
- **REQ-D3-26 (MUST)** `stage: S0` The release manifest records `selection{policy_version, plan_id}`. *Acceptance:* the manifest schema lint; a pinned read reproduces the selection. *(source: `23_D3`)*
- **REQ-A4-04 (MUST)** `stage: S6` — Snapshot and the version index are C2 (REQ-B1-50, §I.6.9; §VI.1)` Historical (Snapshot) reads resolve candidates from current retrieval to the newest stored version ≤ T via a version index over observations. Removal policy applies to historical reads, and live-fetch options are rejected. *Acceptance:* a version-index contract plus a test that a removed URL is absent from a snapshot read (F15; INV-4). *(source: `04_A4`)*

**Non-functional** (each links forward to its deep dive, drills and metrics).

- **REQ-G5-04 (MUST)** `stage: S0` The release cadence Δ is a configuration value (PROPOSED 60 s). P1 + build + manifest + CAS p50 ≤ `bud_l1_publish`. P6 activation p50 ≤ `bud_l1_activate`. The cut wait is booked in `bud_l1_commit`. *Acceptance:* K2 component metrics of L1i. *(text as amended by ADR-010 item 3)* *(source: `39_G5`; ADR-010)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-09 (MUST)** `stage: S8 (simulation at S0)` — an in-sync set and a `lagging` replica exist only with N > 1 replicas` Each region runs a serving directory (CT-G5-03) with an in-sync set and `R_bind` per shard group. A replica that misses T_lag (PROPOSED 3Δ) is marked `lagging` and receives no traffic. *Acceptance:* the stalled-replica drill (FD-6). *(source: `39_G5`)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-18 (MUST)** `stage: S0` Compaction follows D9 [§VIII.5.7.3]: no segment above 5% of shard RAM or 2²⁸ ordinals; ≤ 2 concurrent large merges per node; merge transient ≤ 10% of node RAM; delete catch-up before reference. *Acceptance:* a segment-size audit; a delete-during-merge test. *(source: `39_G5`)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-26 (SHOULD)** `stage: S0` Manifests are stored as parent + diff with a full checkpoint every 60 releases. *Acceptance:* a manifest-bytes-per-day metric ≤ 200 MB per region. *(source: `39_G5`)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-27 (MUST)** `stage: S8 (simulation at S0)` — replica groups per failure domain need N > 1 groups` Replica groups are placed one per failure domain, with rolling operations one group at a time and serving gated on warm-up. *Acceptance:* an AZ-loss drill keeps ≥ h_min replicas per shard group in the primary region. *(source: `39_G5`; ADR-034)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-28 (MUST)** `stage: S0` K2 metrics: per-shard segment count, overlay bytes, merge backlog, staging backlog per region, activation lag, vector lag and dip counts per tier, self-test failures, and directory in-sync size. *Acceptance:* the dashboards exist, with alarms at the thresholds named here. *(source: `39_G5`)* → §VIII.5.7.3, §VIII.5.9, §VIII.5.11
- **REQ-G5-21 (SHOULD)** `stage: S0` A periodic audit rebuilds a sample of segments from rows and compares checksums. Any mismatch is a K2 integrity alarm. *Acceptance:* the audit runs daily, and an injected nondeterminism is caught. *(source: `39_G5`)* → §VIII.5.7.4, §VIII.5.9, §VIII.5.11

### §VIII.5.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Release cadence | 60 s | hypothetical (PROPOSED) | the fresh path (lane L1i[fresh]) is the newest level-0 segments; no separate fresh fleet | `H:release_delta_s` · all scenarios |
| Publish and activation budgets | 60 s (P1 + build + manifest + CAS) · 30 s (P6), p50 | role target | ≤ 12 s builds; per-replica stage → check → self-test → flip | `H:bud_l1_publish`, `H:bud_l1_activate` · design point |
| Index upserts | 32,722 docs/s (new + changed + lexical re-inserts) | derived | overlay-only path for everything else | `H:stage_index_upserts_per_s` · design point |
| New segment bytes | 11.4 TB/day per copy; 56.8 TB/day written after merges (W = 5) | derived | the re-insert rule; a tiered, capped base | `H:seg_new_bytes_per_day`, `H:seg_written_bytes_per_day` · design point |
| Cross-region transfer | 76.6 TB/day per secondary region (us-east4; segments 56.8) ≈ 7.09 Gbit/s | derived | ship segments, not rows; stage before reference | `H:repl_bytes_per_day`, `H:repl_gbps` · design point |
| One index image | 46.4 TB RAM + 191.2 TB NVMe per replica; 225 nodes in all | derived | 45 shards (T0 15, T1 9, T2 21) × 5 replicas; tier-level selection | `H:index_ram_per_replica`, `H:index_ssd_per_replica`, `H:index_nodes_all` · design point |
| Binding floor | h_min = 2 replicas per shard group, each region | role target | the serving directory binds on in-sync replicas | `H:h_min_primary`, `H:h_min_secondary` · design point |
| Pin retention | 7 days | role target | a pin pool over the segment store, not hot copies | `H:pin_retention_days` · design point |
| T0 update vector cap | 1,800 s | hypothetical (PROPOSED) | hold-then-degrade per tier | `H:t0_update_vector_cap_s` · design point |
| Migration surge | 180.8 node-days; $51.8k per migration | derived (price book v2, GCP, 2026-11-30) | T0 and T2 stage on surge replica groups; T2's swapped replicas reload the new views from the segment store (ADR-016 as amended by ADR-075; `65_X6` D5) | `H:migration_surge_node_days`, `H:migration_index_surge_usd` · design point |
| Entity pages | 1.5×10⁹ pages | derived | entity pages are ordinary documents in one tier | `H:entity_pages` · design point |

### §VIII.5.4 Interfaces / API

**Core entities.**
- `SegmentRef`: a content-addressed segment (`segment_id`, checksum, views, build-definition digest, input cut).
- The release manifest: every segment set, overlay version and component of one release, with parent + diff encoding.
- `ShardMap@gen`: 2¹⁶ buckets per tier placed on shards by weighted rendezvous.
- The serving directory: per shard group, the in-sync replica set and `R_bind`.
- `EntityPageRender` / `RenderProgress`: the renderer's record and its per-partition progress rows.

**Contracts produced** (§III.15): CT-066 refinements (the web release manifest: `kind: data | structural`, gate evidence ids, `shard_map@gen`, `selection{policy_version, plan_id, verdict_gen range}`, required views, overlays, `ke_cut` as `(ts, D)`, `stats@gen`, builder digests, and the definition ids each view section contributes); CT-075 (activation report: staged segments, self-test, resident window, per model set); CT-268 (release stamps `first_visible_release` and `last_material_release`, produced here and never reset, ADR-015 item 4); CT-325 `SegmentRef`; CT-326 `ShardMap@gen`; CT-327 the serving directory; CT-328 the compaction plan; CT-329 `CollectionStats@gen`; CT-330 the tier-routing summary; CT-331 the pin replay service; CT-356 (membership adds and deletes); CT-378 `EntityPageRender` + `RenderProgress` (ADR-026).

**Contracts consumed.** CT-122…128 (D3 verdicts and the TierPlan, §V.3); E2 bindings and per-view completion ranges (§VI.2); E1's cut record and retention roots (§VI.1); CT-071 (deny set and epoch); CT-069 (FC-2 with `RenderInputs`, §III.8); CT-345 and CT-354 (gate records and data-quality verdicts, §XII.1); CT-222 (the shard RPC statuses this section implements).

**Errors, idempotency and versioning.** P5 is a fenced CAS with an `op_id`: a stale epoch is rejected and a duplicate `op_id` returns the original result, never a second publication (INV-12, INV-16). A pin past retention returns `409 RELEASE_NOT_RETAINED` (§I.3.1). A replica that misses T_lag is `lagging` and receives no traffic. Manifests are forward-only; a rollback is a new release.

### §VIII.5.5 Data model

- **Per (tier, shard, view group):** a set of immutable segments, base plus level-0 (every Δ), level-1 (10 min) and level-2 (1 h) segments, with the base tiered into about 10 similar-size segments; caps of 5% of shard RAM and 2²⁸ ordinals per segment.
- **Versioned sparse overlays** per shard: deletions (bitmaps with dead counts), doc→obs, and document scalars; readable at any release in the hot window as base ⊕ deltas ≤ r.
- **Manifest** per release and region-independent: segment ids with checksums per (tier, shard, view), overlay versions, components, definition ids, `ke_cut`, selection, stats and shard-map generations, gate evidence; stored as parent + diff with a full checkpoint every 60 releases.
- **Shard map:** `doc_key` → one of 2¹⁶ buckets per tier → a shard by weighted rendezvous; each bucket in exactly one shard per release.
- **Storage temperatures** (`39_G5` D12): the hot serving index on replicas; warm content and segment stores per region on object storage; cold crawl history. A value tier, a storage temperature and a latency tier are three different axes.
- **Retention:** every release in the hot window stays loaded; pins up to 7 days through the pin pool; segments are garbage-collected only when unreachable from the hot window, registered pins, the rollback set and in-flight compaction plans.
- **Entity-page render record:** `obs_id = H(entity_id, rev, render_version)` committed as a synthetic observation with `source_class = ke`; per-field supports with URL-derived probe keys and the render deny epoch (ADR-026 item 3).

### §VIII.5.6 High-level design

1. **Write (P1).** The coordinator, leased and fenced per home region, cuts the document table at `V_n` over the per-view completion ranges, applies D3's verdicts and the deny set at the build's epoch, and splits Δₙ per (tier, shard): re-insert where a segment-resident view key changed, overlay-only otherwise.
2. **Write (P2–P3).** About 45 stateless pure builders, one per tier-shard, write level-0 segments put-if-absent by `segment_id` into the segment store and record readiness.
3. **Write (P4–P5).** The manifest checker runs every check of REQ-G5-06; the coordinator publishes by fenced CAS.
4. **Activate (P6), per region.** Replicas stage, verify checksums, self-test (own rare term, own vector, masked documents absent) and flip; the serving directory advances `R_bind` once h_min in-sync replicas of every shard group have activated.
5. **Retire (P7).** Releases leave the hot window; compaction outputs are referenced only after delete catch-up and after every serving region has staged them.
6. **Feed E4.** The entity-page renderer turns FC-2 revisions into synthetic observations through the ordinary observation commit; G5 computes `ke_cut K_n = min live_complete_through` over the live render path's progress rows and records `(ts, D)`; a region waits at most `ke_act_wait_s` (60 s; `H:ke_act_wait_s`) for its KE `t_safe` over the join scope to reach `K_n.ts`, then activates release n with Search's entity joins bound to `K_n`, to the held cut `K_held` (the region's newest bound `K` with `D(K_held) = D(K_n)` and `K_held.ts ≥ K_floor`), or with entity payloads omitted; a request never mixes `K` or `D` (REQ-X11-01, -02; `71_X11` D1; ADR-079 items 1–2, amending ADR-026 item 8). Held payloads older than the L7 p99 (3,600 s) carry `STALE_CONTENT{scope: entities, ke_cut, age_s}`, and omission carries `PARTIAL_RESULTS` with `reasons ∋ ke_lag`; both appear on Search in `compat` and `extended` (Q-46(c); ADR-080 item 3; OQ-474 closes). The region snaps `K_R` forward at the first release whose `K_m.ts ≤ t_safe(join scope)`. Backfill renders lag by ≤ 7 days and are disclosed (ADR-026 items 8–9).
7. **Read.** Every query that touches a tier queries all its shards at the bound release; hints may add a tier but never remove one.

```
 doc table cut V_n + D3 verdicts + deny@E_b + ke_cut K_n ◀── renderer ◀── FC-2 (KE)
        ▼ P1 coordinator (lease + fence): Δₙ per (tier, shard); re-insert iff a view key changed, else overlays
        ▼ P2 ~45 pure builders ─▶ level-0 segments ─put-if-absent─▶ segment store (per region)
        ▼ P3 readiness ─▶ P4 manifest + checker ─▶ P5 fenced CAS (op_id)
        ▼ P6 per region: stage → checksum → self-test → flip ─▶ serving directory: in-sync set, R_bind (h_min)
 compaction level 0 → 1 → 2 → tiered base (≤ 5% shard RAM, ≤ 2²⁸ ords), staged in every region before reference
 read regions: replicate segments + manifests (identical bytes) ─▶ activate independently
```

```mermaid
flowchart TD
  FC2[FC-2 from KE] --> RN[entity-page renderer] --> DT[document table]
  DT --> P1[P1 coordinator: cut, re-insert rule, overlays]
  P1 --> P2[P2 pure builders: level-0 segments]
  P2 --> SS[segment store per region]
  P2 --> P3[P3 readiness] --> P4[P4 manifest + checker] --> P5[P5 fenced CAS]
  P5 --> P6[P6 stage, checksum, self-test, flip]
  P6 --> SD[serving directory: in-sync set, R_bind]
  SS --> RR[read regions: replicated segments]
  RR --> P6R[regional activation]
  CMP[compaction: level 0 to tiered base] --> SS
```

### §VIII.5.7 Deep dives

#### §VIII.5.7.1 Segments, overlays and the re-insert rule

*Discharges* the volume behind REQ-G5-01, REQ-G5-02, REQ-G5-03 and REQ-X2-28. *Invariants:* INV-163, INV-11.

Mutable per-document state (deletions, doc→obs, scalars) lives only in versioned sparse overlays, so a cosmetic refresh that changes no segment-resident view key moves one doc→obs entry and writes no segment bytes. A new row version re-inserts iff some view's key differs from the indexed one; under a carry the view key is the carried source key, so carries stay overlay-only and INV-11 admits recorded carries (ADR-015 items 1–2). This keeps new segment bytes at about 11.4 TB/day per copy, where re-inserting every cosmetic refresh would add ≈ 10.1 TB/day (`39_G5` §1.2). The fresh path (lane L1i[fresh]) is simply the newest level-0 segments; no separate fresh fleet exists. **Chose** in-shard segments plus overlays. **Switch when** never to a separate real-time index; Δ stays the same at 10×.

#### §VIII.5.7.2 Required and optional views: hold, then degrade

*Discharges* REQ-G5-07, REQ-X2-21 and REQ-E4-18. *Invariant:* INV-11.

Lexical, filter and metadata views, doc→obs and the overlays are required in every tier, so publication never waits on GPUs. The vector view is optional with hold-then-degrade: a version whose required views are complete waits up to H = 90 s (PROPOSED) for optional views, then enters without them, and the optional view drops its old entry through the deletion bitmap, so no document is ever split across versions. The exception is T0 updates: the doc-slot vector is required for up to 1,800 s, so the head stays one version stale rather than dropping out of dense retrieval, while fresh-lane versions degrade at H to keep L1i[fresh] p99 ≤ 300 s (ADR-011 item 3). **Chose** per-tier required views. **Switch when** GPU incidents routinely exceed 30 min: the cap is a worksheet line, and the remedy is write-pool capacity, not a looser rule.

#### §VIII.5.7.3 Publication, activation, binding and compaction

*Discharges* REQ-G5-04, REQ-G5-09, REQ-G5-18, REQ-G5-26, REQ-G5-27 and REQ-G5-28. *Invariants:* INV-161, INV-164, INV-12, INV-16.

The only consensus write is one fenced pointer CAS per release; replicas never write. Builders are pure, so a re-run reproduces the same `segment_id` and checksum, and a zombie coordinator is rejected by epoch. Each replica activates a release only after every referenced segment is resident, checksum-verified and self-tested; the serving directory binds `R_bind` on h_min = 2 in-sync replicas per shard group, so one straggler never holds a region hostage, and a replica past T_lag = 3Δ is `lagging`. Every release newer than the 15-minute hot window stays servable on every in-sync replica, so a hedge always finds R. Compaction is levelled into a tiered, capped base with ≤ 2 concurrent large merges per node, a merge transient ≤ 10% of node RAM and delete catch-up before an output's first reference. Manifests are parent + diff (≈ 42 KB per release). `ke_cut` gates activation on the KE's `t_safe` for at most `ke_act_wait_s` = 60 s, which is 2 × the L6 p99, equal to Δ and to `H:bud_l1_reserve`, so a held activation never consumes more than the L1i slack. Past the wait the region activates with a held cut, or omits entity payloads once the held cut would fall below `K_floor` or cross a `D` boundary (§VIII.5.6 item 6; REQ-X11-01, -02; `71_X11` D1). Web freshness therefore never waits on a stalled KE partition (INV-64 extended to the activation hop), and every request still binds one `K` and one `D` (INV-11). The ageing is bounded by the delta budget (7 h; REQ-X11-15, §VII.5.5), disclosed past 60 min and alarmed at 45 min. *Switch when* join-scope holds longer than 60 min occur more than once a quarter: add partition-scoped omission (bind `K_n`; joins into a lagging partition wait ≤ 50 ms, then `backend_lag`) for regions with ≥ 2 KE replicas healthy elsewhere. **Chose** staged activation with an in-sync set. **Switch when** the shard count grows tenfold (≈ 450 shards): add per-tier broker aggregation rather than change the protocol.

#### §VIII.5.7.4 Regions and removal through publication

*Discharges* REQ-G5-21, with REQ-G5-19, REQ-G5-20, REQ-G5-23 and REQ-G5-24. *Invariants:* INV-162, INV-4, INV-10.

Manifests are region-independent and name segments by content, so a read region receives identical bytes by replication and activates independently; a release id never means different content in two regions, which keeps hedges and pins reproducible and needs no regional builder (Q-38 C2; `39_G5` D8). A compaction output is referenced only after every serving region has staged it, so a base transfer never stalls activation; a link-constrained region may switch to local compaction past a threshold. A daily audit rebuilds sampled segments from rows and compares checksums. Removal is masked at build (every `doc_key` suppressed at the build's deny epoch), enforced at read before any heap or top-k, and purged by rewriting live segments by `D_force`; retained segments age out within the 7-day pin horizon, and purge substitutes are written only on the expedited path (ADR-049 item 9). A rollback is a forward release that re-points to earlier segment sets with the current deletion overlay, so removed content stays hidden. **Chose** segment replication. **Switch when** cross-region bandwidth rather than storage becomes the binding cost: the local-compaction variant.

### §VIII.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| In-shard segments + overlays (chosen) vs a separate fresh fleet | per-document agreement stays shard-local | never at Δ = 60 s | ADR-015 |
| Re-insert iff a view key changed (chosen) vs re-insert every row version | ≈ +10.1 TB/day of segment bytes | — | ADR-015 |
| Per-tier required views (chosen) vs vectors optional everywhere | the head would vanish from dense retrieval under a GPU backlog | — | ADR-011 |
| Hash buckets, exhaustive within a tier (chosen) vs topical shards | RAM-bound fleet; recall-hungry classes | 10× shards: topical shards for T2 only, with an exhaustive fallback | — |
| In-sync set with h_min binding (chosen) vs per-replica newest | no straggler hostage | — | ADR-034 |
| Segment replication (chosen) vs ship rows and rebuild in-region | identical bytes for hedges and pins; no regional builder | link capacity binds | ADR-015 |
| Tiered capped base (chosen) vs a monolithic base | a 7.2 TB T2 rewrite per merge at `39_G5`'s sizing, more on `H:nodes_t2` = 21 T2 shards (worksheet v4) | — | ADR-015 |
| Shadow build + staging (chosen) vs always in place or always blue/green | in place only when the changed views fit ≈ 15% of node RAM | — | ADR-016 |
| G5 owns the entity-page renderer (chosen) vs the KE writing web tables | the KE never writes the web stack's tables (HD-1) | — | ADR-026 |

### §VIII.5.9 Failure modes & drills

Drill ids qualify `39_G5` §9's rows (`G5-FD-n` is `39_G5` FD-n).

| Fault | Detection (item-11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| The builder fleet stops for 20 min | no new manifests; cut lag; L1i alarm | restart pure builders; the next Δₙ is larger | INV-3, INV-16 | G5-FD-1 |
| A corrupt level-0 segment object | P6 checksum mismatch | refetch or rebuild the same `segment_id` | INV-161 | G5-FD-2 |
| A wrong but checksum-consistent segment | per-delta self-test failures | checker refuses; else forward rollback | INV-161, INV-12 | G5-FD-3 |
| A zombie coordinator after a pause | stale-epoch CAS rejections | none; orphans garbage-collected | INV-12 | G5-FD-4 |
| A lost P5 response | duplicate `op_id` | look up success; never re-publish | INV-16 | G5-FD-5 |
| One replica's activation stalls | directory in-sync size; activation-lag p99 | exclude from binding; replace | INV-11, INV-164 | G5-FD-6 |
| A planner bug moves 10% of T0 to T2 | checker: move budget, quota ± 1% | refuse; D3 pins its previous policy | INV-17 | G5-FD-7 |
| The write GPUs are down for 1 h | vector lag and dip counts by tier | T0 updates held ≤ 30 min, then dipped; lexical intact | INV-11 | G5-FD-8 |
| A merge output without delete catch-up | checker | refuse; replay the catch-up | INV-4, INV-163 | G5-FD-9 |
| The inter-region link to the second region (us-east4) at 10% for 6 h | segment-count and staging-backlog alarms | level-0 segments flow; compactions queue; local compaction | INV-162 | G5-FD-10 |
| The home region is lost | registry unreachable | read regions serve their last release; deny set and `D_max` apply | INV-4, INV-12 | G5-FD-11 |
| A purge during an active pin | purge receipt pending | purge substitute; the pin replays without the document | INV-4 | G5-FD-12 |
| RAM pressure: window + merges + spike | node RAM > 90% of headroom | pause merge admission; coarsen level 1; never evict the window | INV-164 | G5-FD-13 |
| A statistics rotation shifts rankings | golden-set rank correlation | refuse the rotation; keep generation g | INV-11 | G5-FD-14 |
| A read region's KE trails `K_n.ts` at activation: (i) every replica of one `person` partition stalled 2 h; (ii) the KE log-shipping stream at 10% for 8 h; (iii) a stall at a `D` boundary during a blue/green migration (run in us-east4) | `ke_gate_mode`; `ke_join_cut_age_s`; `ke_gate_waited_s`; the 45-min and 80%-of-budget alarms | activate after ≤ 60 s with entity joins at `K_held`; `STALE_CONTENT{scope: entities}` from 60 min; omission with `PARTIAL_RESULTS{ke_lag}` once the budget is spent (ii) or at a `D` boundary (iii); `K_R` snaps forward at the first eligible release. Pass: L1i p99 unchanged, every release's `ke_gate.waited_s` ≤ 60, one `K` and one `D` per response (`71_X11` D1) | INV-11, INV-8, INV-64, INV-12 | X11-FD-1 |

### §VIII.5.10 Evolution

- **v0** (one host, 5×10⁶ docs): the same manifest, registry, Δ, segment levels, overlays, checker, self-test and directory, with one replica and one shard per tier and a local disk as the segment store. Regions, the pin pool, blue/green staging and the presence filter are configured off.
- **Scale-out (S8):** multiple shards and replicas per tier; an object-store segment store; builders split from serving.
- **Design point:** 45 shards × 5 replicas (3 in the home region us-central1, 2 in us-east4); the second region by segment replication; pins at C2.
- **100×:** ≈ 450 shards per replica make P(all shards on time) collapse, so per-tier broker aggregation and in-tier hedging arrive, and topical shards are reconsidered for T2 only with an exhaustive fallback; the publication protocol does not change.
- **C3 tenant-private corpora** (S7; SC-031, §XI.3; REQ-X9-03, REQ-X9-04; ADR-077 items 2–3; `69_X9` D2, D3). The corpus builder is G5's pure builders run per corpus: it writes a corpus's segments and corpus-local statistics (§VIII.1.7.2), proves readiness at an IntakeLog cut, and publishes a `TenantCorpusManifest` (CT-X9-2) by a fenced, forward-only CAS with `op_id` and epoch, one micro-release per corpus every ≤ 10 s while there is work (PROPOSED). Segments are content-addressed within the corpus namespace, load onto the corpus serving pool, and are never named by a public release manifest (CT-066), public statistics artifact or public process; a manifest-checker lint asserts it. Corpora are in the embedding-cutover gating set: a corpus manifest records its model sets, and no region retires `M_from` while an active corpus lacks new-`M` vectors (REQ-X9-21; ADR-016 Rule T as amended). A crash between segment write and CAS leaves orphans that the registry's reachability sweep collects, as for public segments (stage before reference).
- **Deliberately not built:** a separate fresh fleet, a broker tree at the design point, region-parameterised manifests, and replicas that write.

### §VIII.5.11 Observability & evaluation

- **Per shard and region** (the REQ-G5-28 export): segment count, overlay bytes, merge backlog, staging backlog per region, activation lag, vector lag and dip counts per tier, self-test failures and directory in-sync size.
- **Publication:** publish and activation p50 against their budget lines (lane L1i, §III.5); manifest bytes per day; checker refusals by check; stale-epoch rejections.
- **Renderer:** lane L7 on the live render path (p50 ≤ 10 min, p99 ≤ 60 min) and `l7_backfill_age`, which alarms at half of the 7-day bound (ADR-026 item 10).
- **KE activation gate** (`71_X11` D1): `ke_gate_mode ∈ {normal, held, omitted}` per region and release, `ke_join_cut_age_s` = `now − K_R.ts` per region, and the `ke_gate_waited_s` histogram; each CT-075 activation report carries `ke_gate{waited_s, mode, K_bound}`.
- **Integrity:** the daily rebuild audit; the GC root audit; purge verification across regions and caches.
- **K1 gate classes** (ADR-065 item 4): every data release passes class D (CT-354 verdicts and the manifest checker); a structural release (shard map, selection policy, space, codebook, quantiser) carries class M evidence; a renderer template or render profile change is class X.

### §VIII.5.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance (run → observable result) | Kind | Layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-G5-06 | S0 | one negative test per check → publication blocked | deterministic | L1 | — |
| REQ-G5-08 | S0 | corrupt-object and wrong-segment injection → no activation | deterministic | L3 | G5-FD-2, G5-FD-3 |
| REQ-G5-03 | S0 | cosmetic-refresh replay → no segment bytes; doc→obs moved | deterministic | L3 | — |
| REQ-G5-01 | S0 | activated segments → checksums stable | deterministic | L3 | FS-01, FS-05 |
| REQ-G5-02 | S0 | overlay-closure checker at every release; read at r = base ⊕ deltas ≤ r | deterministic | L3 | — |
| REQ-X2-28 | S0 | replay with carries → agreement checker passes; every carry resolves to its source | deterministic | L3 | — |
| REQ-G5-05 | S0 | double run → same `segment_id` and checksum; zombie coordinator refused | deterministic | L3 | FS-03 |
| REQ-G5-07 | S0 | view-lag test → no document with two versions; dip counts reported | deterministic | L3 | — |
| REQ-X2-21 | S0 | GPU-outage drill → T0 non-fresh updates ≤ 30 min stale, no dense dip; L1i[fresh] p99 ≤ 300 s | deterministic | L7 | — |
| REQ-E4-18 | S0 | GPU-outage drill → L1i p50 rises ≤ H; no document split across versions | deterministic | L7 | — |
| REQ-X2-24 | S0 | mixed sort-key policy versions → manifest checker refuses | deterministic | L1 | — |
| REQ-X2-29 | S0 | space switch and tier move drills → no new `first_visible_release` | deterministic | L3 | — |
| REQ-G5-10 | S0 | rollover during a deep request → zero `RELEASE_NOT_LOADED` on in-sync replicas | deterministic | L3 | — |
| REQ-G5-11 | S6 | pin replay → equals the original modulo removals; purge during a pin | deterministic | L4 | G5-FD-12 |
| REQ-G5-12 | S0 | GC root audit; purge verification scan | deterministic | L4 | — |
| REQ-G5-13 | S8 (simulation at S0) | n → n+1 shards → ≈ 1/(n+1) of buckets move; INV-17 checker passes | deterministic | L3 | — |
| REQ-G5-14 | S0 | oversized tier move → refused | deterministic | L3 | G5-FD-7 |
| REQ-G5-15 | S0 | plan audit → every touched tier fully queried; routing hints change no hard-filter slice | deterministic | L6 | S-QC06, S-QC13 |
| REQ-G5-16 | S0 | QC-02 T2-only fixtures → lite p99 met; presence-filter FPR ≤ 1% | agentic | L6 | — |
| REQ-G5-17 | S0 | replicas and regions → identical scores; sharp-shift rotation refused | deterministic | L4 | G5-FD-14 |
| REQ-G5-19 | S5 | byte-equality audit across regions; foreign token refused | deterministic | L3 | — |
| REQ-G5-20 | S5 | inter-region link at 10% → no activation stall from a base transfer | deterministic | L7 | G5-FD-10 |
| REQ-G5-22 | S0 | release plan → headroom check present; migration runbook test | deterministic | L5 | — |
| REQ-X6-08 | S8 (simulation at S0) | T2 migration drill → `t2_reload_s` recorded per swap; alarm fixture fires at 31 min | deterministic | L7 | — |
| REQ-G5-23 | S0 | rollback after a takedown → removed content stays hidden; version split refused | deterministic | L3 | — |
| REQ-G5-24 | S0 | rollback, merge, pin and restore → no resurrection | deterministic | L3 | — |
| REQ-G5-25 | S0 | lineage explain from a read-set token → segment inputs | deterministic | L5 | — |
| REQ-D3-26 | S0 | manifest schema lint; pinned read reproduces the selection | deterministic | L0 | — |
| REQ-A4-04 | S6 | version-index contract test; removed URL absent from a snapshot read | deterministic | L4 | — |
| REQ-G5-04 | S0 | K2 component metrics → publish and activation p50 within their budget lines | deterministic | L7 | — |
| REQ-G5-09 | S8 (simulation at S0) | stalled replica → `lagging`, no traffic | deterministic | L3 | G5-FD-6 |
| REQ-G5-18 | S0 | segment-size audit; delete during merge → no resurrection | deterministic | L3 | — |
| REQ-G5-26 | S0 | manifest bytes per day per region → ≤ 200 MB | deterministic | L7 | — |
| REQ-G5-27 | S8 (simulation at S0) | AZ-loss drill → ≥ h_min replicas per shard group in the primary region | deterministic | L7 | — |
| REQ-G5-28 | S0 | dashboards and threshold alarms exist | deterministic | L7 | — |
| REQ-G5-21 | S0 | daily rebuild audit → injected nondeterminism caught | deterministic | L7 | — |

**Part XIII walk REQs exercising this section:** REQ-X1a-06 and REQ-X1a-08 (§XIII.1); REQ-X1b-03 and REQ-X1b-07 (§XIII.2); REQ-X1e-01, REQ-X1e-02, REQ-X1e-03 and REQ-X1e-12 (§XIII.5); REQ-X1-07 and REQ-X1-09 (§XIII.6). The renderer's ownership requirement is REQ-X1b-02 (§XIII.2).

**Production-hardening hook** (`61_X4` §5.5; §XV.3). Day-one hook: the manifest, registry, fenced CAS, Δ, the checker, the self-test and the directory. Configured off at v0: multiple replicas, object-store segments, pins and second-region replication. Simulation proof (N ≥ 2): three replicas with h_min binding, a zombie publisher, and a lost CAS response. Cashed in: S5, S6 and S8.

### §VIII.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-007, 2026-11-05): two mutually exclusive indices with different value and different serving stacks.
> - **DISCLOSED** (CL-012, 2025-05-05): crawl to retrievable in about 3 minutes at p50.
> - **UNKNOWN** (OQ-003, OQ-004, as of 2026-11-29): the tier criterion, a delta index, the release protocol and regional transport.
