# Digest: Part VII — Knowledge Engine

<!-- digest of docs/spec_src/07_VII_knowledge-engine.md (row O8; Q-43(d)). Non-normative companion: it restates no requirement and adds no fact. Regenerate when the spec is rebuilt. -->

Companion to [Part VII](../../exa-clone-spec.md#part-vii--knowledge-engine) of the spec. Numbers are worksheet v4 · price book v2 (GCP, us-central1 list), design point, from `docs/design/capacity/capacity_output.md` ([Appendix H](../../exa-clone-spec.md#appendix-h--capacity-worksheet)).

## 1. What this Part owns

The Knowledge Engine (KE) is a separate stack beside the web index ([§VII.0](../../exa-clone-spec.md#vii0-overview-the-knowledge-engine-stack)). **Construction** turns observations into per-source claims ([§VII.2](../../exa-clone-spec.md#vii2-claim-extraction-and-vendor-ingest)), resolves their mentions to entities ([§VII.3](../../exa-clone-spec.md#vii3-entity-resolution)), decides truth ([§VII.4](../../exa-clone-spec.md#vii4-truth-discovery)) and commits versioned statements at one KE timestamp per transaction, over the record families and registries of [§VII.1](../../exa-clone-spec.md#vii1-knowledge-representation). The **KE query engine** ([§VII.5](../../exa-clone-spec.md#vii5-ke-serving-and-query-planning)) serves those statements at one KE cut to Search, Contents, the agentic products and the entity-page renderer, and [§VII.6](../../exa-clone-spec.md#vii6-knowledge-quality-evaluation) measures their quality and gates every KE release. Its public surface is the Agent Monitors shape at C2 (Q-38); the KE query language, the KE cursor and Resolve stay internal. The Part does not own the entity payload's wire fields (Part I), the feeds and clocks (Part III), the model-serving plane ([§VI.3](../../exa-clone-spec.md#vi3-batch-gpu-and-the-shared-model-serving-plane)) or the entity-page renderer ([§VIII.5](../../exa-clone-spec.md#viii5-build-shard-tier-and-publication-with-the-entity-page-renderer)). Round 2 (ADR-079) settles the KE serving behaviours no source stated: bounded staleness under a stalled partition, ranked cursors, hedging and per-class tail budgets, catch-up drains, re-extraction admission and the support-index placement; and adds tenant KE partitions for corpora with `keExtraction: on` (C3; ADR-077; [§VII.5.5](../../exa-clone-spec.md#vii55-data-model)).

## 2. Contracts produced

Field-level definitions live in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)); each row links to the section that specifies the interface.

| CT | Interface (one line) | Anchor |
|---|---|---|
| CT-166 | Versioned registry: types, predicates@version, datatypes, vocabularies, schema views, calibrators | [§VII.1.4](../../exa-clone-spec.md#vii14-interfaces--api) |
| CT-167 · CT-168 | Claim and evidence tables · source-scoped mention table (F1 schema, F2 writes) | [§VII.1.4](../../exa-clone-spec.md#vii14-interfaces--api) |
| CT-169 · CT-170 · CT-171 | Membership and decision tables · statement table · entity revision record (`rev`) | [§VII.1.4](../../exa-clone-spec.md#vii14-interfaces--api) |
| CT-172 · CT-173 | KE projection spec (F1 declares, F5 builds) · source mapping format | [§VII.1.4](../../exa-clone-spec.md#vii14-interfaces--api) |
| CT-174 | `AssertionSet`: one extractor run's claims, evidence, retractions and completeness, idempotent on `artifact_key` | [§VII.2.4](../../exa-clone-spec.md#vii24-interfaces--api) |
| CT-175 · CT-176 | Task-template registry · wrapper profile (extends CT-114) | [§VII.2.4](../../exa-clone-spec.md#vii24-interfaces--api) |
| CT-177 · CT-178 | Vendor delivery manifest and acceptance · licence policy record compiled to a per-claim `license_class` | [§VII.2.4](../../exa-clone-spec.md#vii24-interfaces--api) |
| CT-179 · CT-180 | Extraction work item and GPU-second budget ledger · extraction telemetry | [§VII.2.4](../../exa-clone-spec.md#vii24-interfaces--api) |
| CT-181 · CT-182 | ER policy registry `policy@v` · identifier-scheme semantics | [§VII.3.4](../../exa-clone-spec.md#vii34-interfaces--api) |
| CT-183 · CT-184 | Identity tables (membership, redirect, decision, lock, strong-key index) · identity change events on the KE change feed | [§VII.3.4](../../exa-clone-spec.md#vii34-interfaces--api) |
| CT-185 · CT-186 · CT-187 | Resolve API (internal, read-only) · alias dictionary (= CT-119) · entity-link rows | [§VII.3.4](../../exa-clone-spec.md#vii34-interfaces--api) |
| CT-188 · CT-189 · CT-190 | Review queue and locks · ER telemetry · resolution work item | [§VII.3.4](../../exa-clone-spec.md#vii34-interfaces--api) |
| CT-191 · CT-192 | Truth-policy registry · source registry and trust table `trust@v` | [§VII.4.4](../../exa-clone-spec.md#vii44-interfaces--api) |
| CT-193 · CT-194 | Structural copy groups `groups@g` (also F3's breadth unit) · statistical dependence `dep@v` | [§VII.4.4](../../exa-clone-spec.md#vii44-interfaces--api) |
| CT-195 · CT-196 | Statement build API `evaluate(slots, at snapshot)`, idempotent on the input digest · explanation record and `Explain` | [§VII.4.4](../../exa-clone-spec.md#vii44-interfaces--api) |
| CT-197 … CT-200 | Freshness sidecar · truth telemetry · `SplitHint`/`MappingHint` · truth work item | [§VII.4.4](../../exa-clone-spec.md#vii44-interfaces--api) |
| CT-201 · CT-202 | KQ plan IR · `KEQuery` RPC (carries `K_read`, yes and unknown rows, counts, `exhaustive`, coverage) | [§VII.5.4](../../exa-clone-spec.md#vii54-interfaces--api) |
| CT-203 · CT-204 · CT-205 | Plan explain record · statistics catalogue · watermark table and safe-time service (refines CT-067) | [§VII.5.4](../../exa-clone-spec.md#vii54-interfaces--api) |
| CT-206 · CT-207 · CT-208 | Promotion and activation records · FC-4(d) entity-document feed · listing plan and render contract | [§VII.5.4](../../exa-clone-spec.md#vii54-interfaces--api) |
| CT-209 · CT-210 | `GroundedCriteria` · live-store contract | [§VII.5.4](../../exa-clone-spec.md#vii54-interfaces--api) |
| CT-039 · CT-040 · CT-067 · CT-069 · CT-070 · CT-072 | Owned and implemented by F5: entity payload, view declarations, KE commit timestamp, FC-2, FC-3, KE cursor | [§VII.5.4](../../exa-clone-spec.md#vii54-interfaces--api) |
| CT-321 … CT-324 | KE projections and dedicated-index capability fields, built by F5 in §VIII.4's format | [§VIII.4.4](../../exa-clone-spec.md#viii44-interfaces--api) |
| CT-211 · CT-212 · CT-213 | Label record and store · audit task feed · gate-definition registry | [§VII.6.4](../../exa-clone-spec.md#vii64-interfaces--api) |
| CT-215 · CT-216 · CT-217 | Quality estimates feed · KE golden query suite · quality hints (advisory) | [§VII.6.4](../../exa-clone-spec.md#vii64-interfaces--api) |

## 3. Invariants enforced

One line each; the register is [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210). The S1 gate checks INV-70 … INV-106 ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)).

- **INV-70** No entity ids in claims or mentions; a merge or split never rewrites a claim ([§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives)).
- **INV-72** Retraction ≠ negation: absence proves something only under a declared scope ([§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives)).
- **INV-74** Valid time never comes from an observation clock ([§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives)).
- **INV-75** Every KE projection is rebuildable from the tables at a cut ([§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives)).
- **INV-76** Grounding and derivability: a model value without a locatable verbatim quote is dropped ([§VII.2.7](../../exa-clone-spec.md#vii27-deep-dives)).
- **INV-77** Retraction requires a coverage proof; a `partial` assertion set never retracts ([§VII.2.7](../../exa-clone-spec.md#vii27-deep-dives)).
- **INV-78** Absence-based vendor retraction only for partitions declared complete that pass the shrink guard ([§VII.2.7](../../exa-clone-spec.md#vii27-deep-dives)).
- **INV-81** The merge rule: no transitive trust; a lone bridge stays pending ([§VII.3.7](../../exa-clone-spec.md#vii37-deep-dives)).
- **INV-83 · INV-84 · INV-86 · INV-87** Locks dominate every automatic path · read paths never mint or write identity · redirects are one hop and acyclic · corporate actions never merge identities ([§VII.3.7](../../exa-clone-spec.md#vii37-deep-dives)).
- **INV-88 · INV-89 · INV-93** Copies are one source-level witness · truth is a pure function of declared inputs · uncontested claims never update trust ([§VII.4.7](../../exa-clone-spec.md#vii47-deep-dives)).
- **INV-96 · INV-98 · INV-100** Plan independence · read at t over `[K_floor, w]` · removal → unknown, never no ([§VII.5.7](../../exa-clone-spec.md#vii57-deep-dives)).
- **INV-205 · INV-206** (C3) Tenant claims, statements and ids stay in tenant KE partitions · a tenant document delete withdraws the KE statements it alone supports, checked per page and per plan at every pin, including each re-pin of a traversal longer than the timestamp-pin cap ([§VII.5.5](../../exa-clone-spec.md#vii55-data-model), [§VII.5.2](../../exa-clone-spec.md#vii52-requirements)).
- **INV-101 · INV-103 · INV-104** Probability samples with stored π · fit/eval separation · frozen-cut comparison where a no-op gives an empty diff ([§VII.6.7](../../exa-clone-spec.md#vii67-deep-dives)).
- Frame invariants it relies on: **INV-3** explicit publication, **INV-9** stable entity identity, **INV-11** one read set per request, **INV-15** open-world reads, **INV-16** exactly-once effects ([§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives), [§VII.3.7](../../exa-clone-spec.md#vii37-deep-dives)).

## 4. Key decisions

| Decision | Alternative rejected | Where |
|---|---|---|
| Versioned columnar tables are the system of record; graph, text and vector indexes are rebuildable KE projections | A property-graph or RDF store (≈ 6×10¹² reified triples; one version per edge) | [§VII.1.8](../../exa-clone-spec.md#vii18-trade-offs--alternatives); ADR-021, ADR-022 |
| Claims name mentions and are keyed by source, not by observation | Claims keyed by `obs_id` (≈ 5× the claim churn) | [§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives); ADR-021 |
| Extraction is a cost-ordered cascade (identifiers and markup → wrappers → grounded model last) under a GPU-second budget within the G1 B8 cap (≤ 10% of processed docs, ≤ 1.5B parameters) | A model on every eligible document (≈ 10× the GPU line) | [§VII.2.8](../../exa-clone-spec.md#vii28-trade-offs--alternatives); ADR-025, ADR-060 |
| Entity-centric assignment with a merge rule and local re-clustering; merges are one-hop redirects, unmerge revives the old id | Transitive closure (one edge joins two clusters, irreversibly) | [§VII.3.8](../../exa-clone-spec.md#vii38-trade-offs--alternatives); ADR-022, ADR-023 |
| Truth evaluated online per slot on versioned trust, with weekly batch EM and staged bases for policy changes | Majority vote (inflated by copies) or per-event online EM (order-dependent) | [§VII.4.8](../../exa-clone-spec.md#vii48-trade-offs--alternatives); ADR-023 |
| `compat` omits a disputed single-valued field unless it leans | Rendering the preferred value of a dispute as a fact | [§VII.4.7](../../exa-clone-spec.md#vii47-deep-dives); ADR-029 |
| A typed internal IR with three-valued (yes / unknown / no) semantics | GQL, SPARQL or SQL/PGQ on the wire | [§VII.5.8](../../exa-clone-spec.md#vii58-trade-offs--alternatives); ADR-028 |
| Co-located partitions per bucket with one watermark each; `t_safe(scope)` is the read time | One engine per backend (cross-service intersections, several watermarks) | [§VII.5.7](../../exa-clone-spec.md#vii57-deep-dives); ADR-028, ADR-030 |
| `product` entities on an NVMe warm tier, outside the hot set | Products in the RAM hot set | [§VII.5.8](../../exa-clone-spec.md#vii58-trade-offs--alternatives); ADR-030 (Q-39(d)) |
| Entity-clustered samples, judges as strata and paired-diff gates on a frozen cut | Simple random triples, judges as labellers, online A/B for KE releases | [§VII.6.8](../../exa-clone-spec.md#vii68-trade-offs--alternatives); ADR-024, ADR-065 |
| A stalled partition ages only the plans that declare its type: `stale_bind` past the L6 p99, refusal below `K_floor`; `K_floor` gains a stalled-partition term clipped at `ke_stall_tolerance_h`, paid for by one delta budget; a dead partition is re-seeded within 30 min | an unbounded wait, or reading unbound past the floor | [§VII.5.2](../../exa-clone-spec.md#vii52-requirements); ADR-079 items 2–3, 11; see REQ-X11-03, REQ-X11-04, REQ-X11-15 |
| Ranked KE cursors end at a frozen list with `exhaustive = false` and the recall bound; frozen lists are owned by rendezvous hash over the region's routers | ranked cursors that page past the frozen list | [§VII.5.2](../../exa-clone-spec.md#vii52-requirements); ADR-079; see REQ-X11-05 |
| Hedge partition RPCs at the sliding p95 only to replicas with `w ≥ t`, within 5% per region; per-class p99 budgets by round; H2 neither hedges nor retries KE calls | hedging to any replica, or binding an older `t` under N−1 | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope); ADR-079 items 7–8; see REQ-X11-07, REQ-X11-08 |
| Catch-up after a resync drains core types first on the reserve plus the lent long-tail share, never the core share (ratified as written by Q-47(10), ADR-080 item 18, closing OQ-475); an extractor version change is admitted only if its scope drains in 30 days or it is a declared campaign | draining on the reserve alone (2.67 days per outage day) | [§VII.2.3](../../exa-clone-spec.md#vii23-back-of-envelope); ADR-079 item 9; see REQ-X11-09, REQ-X11-10 |
| The KE support index is a per-bucket projection on node-attached block storage (Hyperdisk Balanced), co-located under its partition's watermark | moving the KE fleet to an NVMe shape (≈ $115k/month) or dedicated NVMe nodes (≈ $111k/month, and they break co-location) | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope); ADR-079 item 13; see REQ-X11-12 |
| Until F5 specifies a base reader (OQ-496), every traversal binds a timestamp pin: a declared `traversal_wall_s` above 1,800 s, `pin: base` or a base-pin class default is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id`, disclosed by `pin_kind = timestamp`; INV-14's no-mixing holds per pin segment (RK-313). A `scope.tenant` read is timestamp-only, and tenant KE partitions keep no retained bases and are copy class 35 | designing base-pinned reads now; retained tenant bases (and their LT3 shredding) | Q-47(2)–(3); ADR-080 items 10, 11 and 13; [§VII.5.7](../../exa-clone-spec.md#vii57-deep-dives), [§VII.5.2](../../exa-clone-spec.md#vii52-requirements) |
| No `special`-sensitivity predicate on a shared person type (product policy since Q-43(c)); sex and gender are not on the list and stay evaluable | adding sex and gender to the special list | [§VII.1.2](../../exa-clone-spec.md#vii12-requirements); Q-44(b), Q-44(c) |

## 5. Numbers worth reciting

| Quantity | Value | Line | Anchor |
|---|---|---|---|
| Entities | 3.00×10⁹ | `H:entities` | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope) |
| KE statements · per-source claims | 3.00×10¹¹ · 6.00×10¹¹ | `H:ke_statements`, `H:ke_claim_rows` | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope) |
| Claim emissions → lifecycle mutations | 157,927 → 31,585 claims/s | `H:stage_claim_emissions_per_s`, `H:ke_claim_versions_per_s` | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope) |
| KE tables | 262.8 TB | `H:ke_table_bytes` | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope) |
| Docs reaching a model (the cap) | 7.64×10⁸ docs/day | `H:ke_docs_per_day` | [§VII.2.3](../../exa-clone-spec.md#vii23-back-of-envelope) |
| Extraction GPU · its cost | 4,242 GPU-h/day · $1.57M/month | `H:ke_gpu_h_day`, `H:cost_ke_gpu` | [§VII.2.3](../../exa-clone-spec.md#vii23-back-of-envelope) |
| Mentions · ER work items | 1.20×10¹¹ · 14,000 items/s | `H:ke_mentions`, `H:er_items_per_s` | [§VII.3.3](../../exa-clone-spec.md#vii33-back-of-envelope) |
| KE queries incl. Resolve (mean · peak) | 5,000 · 12,500 queries/s | `H:ke_qps_total`, `H:ke_qps_peak` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| Hot set per replica · nodes per replica · fill | 8.03 TB · 9.00 · 84.4% | `H:ke_hot_bytes`, `H:ke_nodes_per_replica`, `H:ke_node_fill` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| KE query fleet · warm tier | $382.5k · $33.2k per month | `H:cost_ke_fleet`, `H:cost_ke_warm` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| Label capacity | 80.0 annotator-hours/day | `H:f6_label_hours_per_day` | [§VII.6.3](../../exa-clone-spec.md#vii63-back-of-envelope) |
| Support index per replica · its cost | 24.0 TB · $10.6k per month | `H:ke_support_index_bytes`, `H:cost_ke_support` | [§VII.1.3](../../exa-clone-spec.md#vii13-back-of-envelope) |
| Catch-up drain (core types) · on the reserve alone | 0.667 · 2.67 days per outage day | `H:ke_drain_days_per_outage_day`, `H:ke_drain_days_per_outage_day_reserve` | [§VII.2.3](../../exa-clone-spec.md#vii23-back-of-envelope) |
| Largest re-extraction scope without a campaign | 3.44×10⁹ docs | `H:ke_reextract_scope_max_docs` | [§VII.2.3](../../exa-clone-spec.md#vii23-back-of-envelope) |
| Merges · splits · unmerges (hypothetical) | 200,000 · 20,000 · 2,000 per day | `H:er_merges_per_day`, `H:er_splits_per_day`, `H:er_unmerges_per_day` | [§VII.3.3](../../exa-clone-spec.md#vii33-back-of-envelope) |
| Partition RPCs at peak · with hedges | 54,625 · 57,356 RPCs/s | `H:ke_partition_rpcs_peak`, `H:ke_partition_rpcs_peak_hedged` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| Commit oracle demand · utilisation | 75,005 timestamps/s · 37.5% | `H:ke_oracle_demand_ts_s`, `H:ke_oracle_util` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| KE delta budget per replica · share of RAM headroom | 172.8 GB · 32.1% | `H:ke_delta_budget_bytes`, `H:ke_delta_budget_fill` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |
| Cost per 1,000 KE queries | $0.0324 | `H:ke_cost_per_1k_queries` | [§VII.5.3](../../exa-clone-spec.md#vii53-back-of-envelope) |

## 6. Build

- **Stage.** Almost every KE requirement is tagged S1 (Entities), built as work packages S1-A representation and registries, S1-B claims and vendor ingest, S1-C identity, S1-D truth, S1-E KE serving and S1-F entity surfacing ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)). A few clauses land later: S4 (C1) in [§VII.2.12](../../exa-clone-spec.md#vii212-acceptance-criteria-build-stage--hardening-hooks) and [§VII.4.12](../../exa-clone-spec.md#vii412-acceptance-criteria-build-stage--hardening-hooks); S6, S8 and S9 in [§VII.5.12](../../exa-clone-spec.md#vii512-acceptance-criteria-build-stage--hardening-hooks).
- **Hardening hook** (row "F1–F5 KE", [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)). Day one: bitemporal tables, assertion sets, `K = (ts, D)`, decisions as data and the keyset cursor. Configured off at v0: partition servers, base + delta, sharded blocking and replication. Simulation proof (N ≥ 2): two partitions with their own watermarks and `t_safe` = min over partitions, plus ER and truth schedule independence. Cashed in at S8 and S9; the warm tier at S7 ([§VII.1.12](../../exa-clone-spec.md#vii112-acceptance-criteria-build-stage--hardening-hooks), [§VII.5.12](../../exa-clone-spec.md#vii512-acceptance-criteria-build-stage--hardening-hooks)).
- **Round 2.** The ADR-079 clauses are `S1` with their N > 1 parts as `S8 (simulation at S1)` (re-seed, hedging, router hand-off, the stalled-partition floor term, support-index co-location) and their design-point targets at `S9` (per-class p99, oracle demand); see REQ-X11-03 … REQ-X11-15. Tenant KE partitions are `S7` with SC-031.
- **F6 hook.** F6 now has its own row in [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks) (see REQ-X10-12; ADR-078), closing the round-1 gap where its gate definitions rode the K1 row ([§VII.6.12](../../exa-clone-spec.md#vii612-acceptance-criteria-build-stage--hardening-hooks)).

## 7. Where to read next

- [§VII.0](../../exa-clone-spec.md#vii0-overview-the-knowledge-engine-stack): the write, feed, read and removal paths and the component boxes.
- [§VII.1.7](../../exa-clone-spec.md#vii17-deep-dives): the four deep dives that fix the data model (mentions, four times, tables as truth, schema evolution).
- [§VII.3.7](../../exa-clone-spec.md#vii37-deep-dives): the merge rule, redirects and incremental ER.
- [§VII.4.7](../../exa-clone-spec.md#vii47-deep-dives): slots, trust, temporal truth and what readers see.
- [§VII.5.7](../../exa-clone-spec.md#vii57-deep-dives): the IR, safe time over partitions, hub handling and stable enumeration.
- [§VII.6.7](../../exa-clone-spec.md#vii67-deep-dives): estimands, labels, and the four-tier release gates.
