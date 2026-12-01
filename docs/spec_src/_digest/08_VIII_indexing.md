# Digest: Part VIII — Indexing

<!-- digest of docs/spec_src/08_VIII_indexing.md (row O8; Q-43(d)). Non-normative companion: it restates no requirement and adds no fact. Regenerate when the spec is rebuilt. -->

Companion to [Part VIII](../../exa-clone-spec.md#part-viii--indexing) of the spec. Numbers are worksheet v4 · price book v2 (GCP, us-central1 list), design point, from `docs/design/capacity/capacity_output.md` ([Appendix H](../../exa-clone-spec.md#appendix-h--capacity-worksheet)).

## 1. What this Part owns

Part VIII is the web-index stack: it turns the document table's derived columns into immutable, content-addressed segments and publishes every value tier, view and component of a region as one release every Δ ≈ 60 s ([§VIII.0](../../exa-clone-spec.md#viii0-overview-the-web-index-build-and-publication-stack)). It specifies four per-shard views, all sharing one ordinal space in URL sort-key order: the lexical index ([§VIII.1](../../exa-clone-spec.md#viii1-lexical-index)), the embedding space and its representation ladder ([§VIII.2](../../exa-clone-spec.md#viii2-embeddings)), the vector index ([§VIII.3](../../exa-clone-spec.md#viii3-vector-index)), and the filter and KE-projection indexes ([§VIII.4](../../exa-clone-spec.md#viii4-filter-and-specialised-indexes)). [§VIII.5](../../exa-clone-spec.md#viii5-build-shard-tier-and-publication-with-the-entity-page-renderer) owns the build, sharding, tiering and publication machinery (manifest, registry, fenced CAS, serving directory, pins, compaction, cross-region transport) and the entity-page renderer. Value tiers T0 · T1 · T2 are mutually exclusive, and T2 postings live on NVMe (Q-38). Everything is first-principles and PROPOSED unless labelled otherwise; Part XIV makes the build-vs-buy choice. Round 2 adds the corpus builder for tenant-private corpora (C3): the same pure builders per corpus, corpus-local statistics, and one `TenantCorpusManifest` micro-release per corpus, never named by a public manifest ([§VIII.1.7.2](../../exa-clone-spec.md#viii172-statistics-independent-bytes-and-global-statistics-as-query-weights), [§VIII.5.10](../../exa-clone-spec.md#viii510-evolution); ADR-077). It also bounds P6's KE wait at activation (ADR-079).

## 2. Contracts produced

Field-level definitions live in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)).

| CT | Interface (one line) | Anchor |
|---|---|---|
| CT-297 · CT-298 | `AnalyzerDefinition` (one analyser for documents, queries and KE aliases) · the stored `lexical` column | [§VIII.1.4](../../exa-clone-spec.md#viii14-interfaces--api) |
| CT-299 · CT-300 | `LexicalView` and its readiness · `LexicalQuery`, carried inside the shard RPC CT-222 | [§VIII.1.4](../../exa-clone-spec.md#viii14-interfaces--api) |
| CT-301 · CT-302 | `LexicalCandidates` · `ScoreOrdinals` (score completion for §IX.3) | [§VIII.1.4](../../exa-clone-spec.md#viii14-interfaces--api) |
| CT-303 · CT-304 | `LexicalGate` (the reference-based change gate) · `TermStatsLookup` (term-sharded, per region) | [§VIII.1.4](../../exa-clone-spec.md#viii14-interfaces--api) |
| CT-305 · CT-306 | `EmbeddingSpace` (identity = digest of every field that shapes the function) · `DocEmbedding` / `PassageEmbedding` | [§VIII.2.4](../../exa-clone-spec.md#viii24-interfaces--api) |
| CT-307 · CT-308 · CT-309 | Encode profile on the model gateway · `EquivalenceCertificate` (runtime × space) · `QueryEncoderConfig` | [§VIII.2.4](../../exa-clone-spec.md#viii24-interfaces--api) |
| CT-310 · CT-311 | `Codebook` per (tier, space, generation) · `VectorSegment` and readiness | [§VIII.3.4](../../exa-clone-spec.md#viii34-interfaces--api) |
| CT-312 · CT-313 | `DenseSearch` (filter handle = `FilterSpec` digest; count kind carried) · `CoarseProbe` | [§VIII.3.4](../../exa-clone-spec.md#viii34-interfaces--api) |
| CT-314 · CT-315 | `AnnRecallReport` (K1 produces it) · `GetVector(doc_key)` | [§VIII.3.4](../../exa-clone-spec.md#viii34-interfaces--api) |
| CT-317 · CT-318 | `FilterOrdinalSet` with exact or bounded counts · `FilterView`, readiness and `DeadCounts` | [§VIII.4.4](../../exa-clone-spec.md#viii44-interfaces--api) |
| CT-319 · CT-320 | `FilterStatistics` (realises CT-220) · `HostCanonPolicy` (versioned domain canonicalisation) | [§VIII.4.4](../../exa-clone-spec.md#viii44-interfaces--api) |
| CT-321 … CT-324 | KE projection formats (F5 builds them) · dedicated-index capability fields | [§VIII.4.4](../../exa-clone-spec.md#viii44-interfaces--api) |
| CT-066 · CT-075 | Web release manifest refinements (kind, gate evidence, shard map, required views, `ke_cut`, stats) · activation report | [§VIII.5.4](../../exa-clone-spec.md#viii54-interfaces--api) |
| CT-268 | Release stamps `first_visible_release` and `last_material_release`, never reset | [§VIII.5.4](../../exa-clone-spec.md#viii54-interfaces--api) |
| CT-325 · CT-326 · CT-327 | `SegmentRef` · `ShardMap@gen` · the serving directory | [§VIII.5.4](../../exa-clone-spec.md#viii54-interfaces--api) |
| CT-328 · CT-329 · CT-330 | Compaction plan · `CollectionStats@gen` · tier-routing summary | [§VIII.5.4](../../exa-clone-spec.md#viii54-interfaces--api) |
| CT-331 · CT-356 · CT-378 | Pin replay service · membership adds and deletes · `EntityPageRender` + `RenderProgress` | [§VIII.5.4](../../exa-clone-spec.md#viii54-interfaces--api) |
| CT-393 (G5 owns; specified in Part XI) | `TenantCorpusManifest`: a corpus version's segments and `stats_id`, published by fenced CAS per corpus (C3) | [§VIII.5.10](../../exa-clone-spec.md#viii510-evolution), [§XI.3.4](../../exa-clone-spec.md#xi34-interfaces--api) |

## 3. Invariants enforced

One line each; the register is [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210).

- **INV-150** Rank safety: a shard's pruned lexical top-k_s equals exhaustive evaluation; residence changes latency, never recall ([§VIII.1.7.1](../../exa-clone-spec.md#viii171-rank-safety)).
- **INV-151 · INV-152** Statistics-independent stored bytes · one analyser ([§VIII.1.7.2](../../exa-clone-spec.md#viii172-statistics-independent-bytes-and-global-statistics-as-query-weights)).
- **INV-153** No hidden new rare term behind the lexical gate ([§VIII.1.7.4](../../exa-clone-spec.md#viii174-the-lexical-gate-and-the-filter-lead-rule)).
- **INV-154** Space closure: a runtime encodes into a space only with a certificate, and publication refuses a manifest whose encoder space differs from a vector view's ([§VIII.2.7.1](../../exa-clone-spec.md#viii271-space-identity-and-numerical-equivalence)).
- **INV-155** Codebook closure ([§VIII.3.7.4](../../exa-clone-spec.md#viii374-updates-append-mask-compact-re-cluster)).
- **INV-156** Filter exactness: zero hard-filter violations at any selectivity ([§VIII.3.7.2](../../exa-clone-spec.md#viii372-filtered-ann-without-estimates), [§VIII.4.7.3](../../exa-clone-spec.md#viii473-inline-tags-and-lexical-composition)).
- **INV-157** Deterministic shard response: integer arithmetic, ties by `doc_key` ([§VIII.3.7.3](../../exa-clone-spec.md#viii373-recall-measured-determinism-kept)).
- **INV-158 · INV-159 · INV-160** Count soundness · filter determinism · three-valued exactness in the KE projections ([§VIII.4.7](../../exa-clone-spec.md#viii47-deep-dives)).
- **INV-161 · INV-164** Residency precedes activation · bounded residency window ([§VIII.5.7.3](../../exa-clone-spec.md#viii573-publication-activation-binding-and-compaction)).
- **INV-162 · INV-163** Logical release, physical materialisation: a release id never means different content in two regions · overlay closure ([§VIII.5.7.4](../../exa-clone-spec.md#viii574-regions-and-removal-through-publication), [§VIII.5.7.1](../../exa-clone-spec.md#viii571-segments-overlays-and-the-re-insert-rule)).
- **INV-207** (C3) One-way statistics: corpus df is smoothed toward the public release's df, and no public statistics artifact ever includes a corpus document ([§VIII.1.7.2](../../exa-clone-spec.md#viii172-statistics-independent-bytes-and-global-statistics-as-query-weights)).
- Frame invariants it relies on: **INV-4** removal dominates, **INV-11** one read set, **INV-12** monotone fenced publication, **INV-20** inference never relaxes a hard constraint, **INV-25** never return on a compressed score alone.

## 4. Key decisions

| Decision | Alternative rejected | Where |
|---|---|---|
| Document-ordered posting blocks in URL order with Pareto (tf′, norm) bounds | Frequency-grouped lists; stored block-max scores that die at each statistics rotation | [§VIII.1.8](../../exa-clone-spec.md#viii18-trade-offs--alternatives); ADR-013 |
| Global statistics ship with the query as term weights | A df table on every shard (50–360 GB against 93.9 GiB of T2 headroom) | [§VIII.1.8](../../exa-clone-spec.md#viii18-trade-offs--alternatives); ADR-013 |
| T2 postings on NVMe with RAM page summaries | T2 in RAM (≈ +56%; ruled out at Q-38) | [§VIII.1.8](../../exa-clone-spec.md#viii18-trade-offs--alternatives); ADR-014 |
| A 0.6B off-the-shelf bi-encoder, one space for docs, passages, entities and queries, fp16 truth kept | A 4B or 8B model (≈ 6.8× the write FLOPs); no stored floats | [§VIII.2.8](../../exa-clone-spec.md#viii28-trade-offs--alternatives); ADR-020 |
| Dual-write migration with an atomic per-region switch | Query-side adapters (training, excluded by HD-9) | [§VIII.2.8](../../exa-clone-spec.md#viii28-trade-offs--alternatives); ADR-016 |
| IVF over RAM-resident binary codes with staged integer rescoring | An in-RAM graph index (links exceed the codes) | [§VIII.3.8](../../exa-clone-spec.md#viii38-trade-offs--alternatives) |
| T2 dense index-recall floor 0.90 under per-slice gates | 0.95 (bandwidth-bound tail; an extra T2 replica set ≈ +$232k/month) | [§VIII.3.8](../../exa-clone-spec.md#viii38-trade-offs--alternatives); ADR-014 (Q-39(c)) |
| Exact or bounded counts choose the filter strategy; inline tags in vector entries | Planner estimates; random bitmap probes per candidate | [§VIII.4.8](../../exa-clone-spec.md#viii48-trade-offs--alternatives); ADR-013 |
| In-shard segments plus overlays; re-insert only when a view key changes | A separate fresh fleet; re-insert every row version (≈ +10.1 TB/day) | [§VIII.5.8](../../exa-clone-spec.md#viii58-trade-offs--alternatives); ADR-015 |
| Lexical, filter and metadata views required in every tier; the vector view is optional with hold-then-degrade (T0 holds up to 1,800 s) | Vectors optional everywhere | [§VIII.5.7.2](../../exa-clone-spec.md#viii572-required-and-optional-views-hold-then-degrade); ADR-011 |
| Bind on an in-sync set of h_min replicas; replicate segments, not rows | Per-replica newest; ship rows and rebuild in-region | [§VIII.5.8](../../exa-clone-spec.md#viii58-trade-offs--alternatives); ADR-034, ADR-015 |
| Corpus lexical statistics are corpus-local, smoothed toward the bound public df with a pseudo-count N₀ = 10⁴ (PROPOSED), published with the corpus manifest; the flow is one-way, public → tenant | corpus documents inside the public `CollectionStats` | [§VIII.1.7.2](../../exa-clone-spec.md#viii172-statistics-independent-bytes-and-global-statistics-as-query-weights); ADR-077 item 4; see REQ-X9-07 |
| EXACT filtered ANN is chosen on the shard-query's count summed over its segments (Σ m ≤ E_max = 2×10⁵), so a shard-query pays it at most once | a per-segment EXACT threshold | [§VIII.3.7.2](../../exa-clone-spec.md#viii372-filtered-ann-without-estimates); O6-ke-hybrid-3 |

## 5. Numbers worth reciting

| Quantity | Value | Line | Anchor |
|---|---|---|---|
| Release cadence | 60.0 s | `H:release_delta_s` | [§VIII.5.3](../../exa-clone-spec.md#viii53-back-of-envelope) |
| Lexical postings, one copy | 103.0 TB | `H:lexical_bytes_all_docs` | [§VIII.1.3](../../exa-clone-spec.md#viii13-back-of-envelope) |
| T2 node RAM fill | 90.0% | `H:t2_node_ram_fill` | [§VIII.1.3](../../exa-clone-spec.md#viii13-back-of-envelope) |
| Indexed vectors (T0 share) | 1.06×10¹¹ (8.00×10⁹) | `H:vectors_total`, `H:vectors_t0` | [§VIII.2.3](../../exa-clone-spec.md#viii23-back-of-envelope) |
| Binary codes · int8 rescoring, one copy | 14.4 TB · 108.5 TB | `H:vector_code_bytes`, `H:vector_rescore_bytes` | [§VIII.2.3](../../exa-clone-spec.md#viii23-back-of-envelope) |
| Write-path embedding | 4,081 GPU-h/day | `H:embed_gpu_h_day` | [§VIII.2.3](../../exa-clone-spec.md#viii23-back-of-envelope) |
| Full re-embed · lifecycle cost | 181,309 GPU-h · $1.32M | `H:backfill_gpu_h`, `H:migration_lifecycle_usd` | [§VIII.2.3](../../exa-clone-spec.md#viii23-back-of-envelope) |
| Shard RPCs per execution · P(all on time) | 38.7 · 67.8% | `H:fanout_per_exec`, `H:p_all_shards_on_time` | [§VIII.3.3](../../exa-clone-spec.md#viii33-back-of-envelope) |
| Index upserts | 32,722 docs/s | `H:stage_index_upserts_per_s` | [§VIII.5.3](../../exa-clone-spec.md#viii53-back-of-envelope) |
| One index image per replica · nodes in all | 46.4 TB RAM + 191.2 TB NVMe · 225.0 | `H:index_ram_per_replica`, `H:index_ssd_per_replica`, `H:index_nodes_all` | [§VIII.5.3](../../exa-clone-spec.md#viii53-back-of-envelope) |
| Cross-region transfer per secondary (us-east4) | 76.6 TB/day ≈ 7.09 Gbit/s | `H:repl_bytes_per_day`, `H:repl_gbps` | [§VIII.5.3](../../exa-clone-spec.md#viii53-back-of-envelope) |

The shard count is 45 per replica (T0 15, T1 9, T2 21) across 5 replicas ([§VIII.5.3](../../exa-clone-spec.md#viii53-back-of-envelope)).

## 6. Build

- **Stage.** The core is S0: work package S0-I builds the index and publication (one lexical tier in RAM, a flat exact int8 vector scan, the filter view, manifest, registry, fenced CAS, Δ, checker, self-test and directory), and S0-H builds the model plane and embeddings ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)). Later clauses: S4 and S6 in [§VIII.1.12](../../exa-clone-spec.md#viii112-acceptance-criteria-build-stage--hardening-hooks); S1 and S4 in [§VIII.4.12](../../exa-clone-spec.md#viii412-acceptance-criteria-build-stage--hardening-hooks), whose FILTERED-IVF clause lands at S8; S5 (second region) and S6 in [§VIII.5.12](../../exa-clone-spec.md#viii512-acceptance-criteria-build-stage--hardening-hooks); seven vector-index clauses at S8, simulated from S0 ([§VIII.3.12](../../exa-clone-spec.md#viii312-acceptance-criteria-build-stage--hardening-hooks)).
- **Hardening hooks** ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)). Lexical: statistics as query weights from day one; T2 paging, impact prefixes and daily statistics configured off; cashed in at S8 ([§VIII.1.12](../../exa-clone-spec.md#viii112-acceptance-criteria-build-stage--hardening-hooks)). Vector: the shard RPC, codebook closure and `AnnRecallReport` from day one; IVF, filtered IVF and compaction off; simulation includes the 0.90 floor alarm; cashed in at S8 ([§VIII.3.12](../../exa-clone-spec.md#viii312-acceptance-criteria-build-stage--hardening-hooks)). Filter: canonical `FilterSpec`, ordinals and counts from day one; inline tags off; cashed in at S8 ([§VIII.4.12](../../exa-clone-spec.md#viii412-acceptance-criteria-build-stage--hardening-hooks)). Publication: replicas, object-store segments, pins and second-region replication off at v0; simulation with three replicas, a zombie publisher and a lost CAS response; cashed in at S5, S6 and S8 ([§VIII.5.12](../../exa-clone-spec.md#viii512-acceptance-criteria-build-stage--hardening-hooks)).
- **G2 hook.** The embedding space now has its own row in [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks) (see REQ-X10-12; ADR-078): the CT-305 space digest in every `artifact_key`, the CT-308 certificate at E3 admission and at publication, and one `space_id` per manifest, closing the round-1 gap ([§VIII.2.12](../../exa-clone-spec.md#viii212-acceptance-criteria-build-stage--hardening-hooks)).
- **Round 2.** The corpus builder is `S7` with SC-031 (see REQ-X9-03, REQ-X9-04); the bounded KE wait at activation is `S1` with its read-region clause at `S5` (see REQ-X11-01). Round 3: the activation gate's `STALE_CONTENT{scope: entities}` and `PARTIAL_RESULTS` with `ke_lag` appear on Search in both `compat` and `extended` (Q-46(c); ADR-080 item 3; OQ-474 closed; [§VIII.5.6](../../exa-clone-spec.md#viii56-high-level-design)).

## 7. Where to read next

- [§VIII.0](../../exa-clone-spec.md#viii0-overview-the-web-index-build-and-publication-stack): paths, boxes, seams and the patterns all five sections share.
- [§VIII.1.7.1](../../exa-clone-spec.md#viii171-rank-safety): the seven rank-safety rules.
- [§VIII.2.7.1](../../exa-clone-spec.md#viii271-space-identity-and-numerical-equivalence): why a model name is not a space identity, and the certificate.
- [§VIII.3.7.3](../../exa-clone-spec.md#viii373-recall-measured-determinism-kept): the recall metrics, floors and determinism.
- [§VIII.5.7.3](../../exa-clone-spec.md#viii573-publication-activation-binding-and-compaction): publication, activation, binding and compaction.
- [§VIII.5.7.4](../../exa-clone-spec.md#viii574-regions-and-removal-through-publication): regions and removal through publication.
- [§VIII.5.10](../../exa-clone-spec.md#viii510-evolution): the C3 corpus builder and the KE activation-gate metrics.
