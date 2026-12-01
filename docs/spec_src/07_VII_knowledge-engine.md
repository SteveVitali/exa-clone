# Part VII — Knowledge Engine

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §VII.0 Overview: the Knowledge Engine stack

**Role in HLD v2.** The Knowledge Engine (KE) is a separate stack beside the web index (HD-1, HD-6; §III.1). It has two halves. **Construction** (rows F1–F4, the F5 commit service and F6) turns observations into per-source claims, resolves them to entities, decides truth and commits versioned facts. The **KE query engine** (F5) serves those facts at one KE timestamp to Search, Contents, the agentic products and the entity-page renderer. The KE produces the Q-13 verticals in their target state (Q-22): company, person and place at full depth, publication and the generic extensible schema at depth, and live-data verticals as worked examples. The public KE surface is the Agent Monitors shape at C2 (Q-38; §I.6.15); the KE query language, the KE cursor and Resolve stay internal (`Y6` §4.4).

**Terms.** In this Part, "statement" means a KE statement and "projection" means a KE projection, the qualified forms of §0.1.9 and §D.2. "Claim" means the per-source claim. A result item built from a KE statement is a **KE statement item** (ADR-027).

**Paths** (§III.3; `Y13` §4.4):
- **Write.** FC-1 (CT-068) carries every processed document, before selection, to F2 (hop E1). Vendor deliveries and live feeds enter the KE directly through CT-074 and CT-177 (hop E2; REQ-A7-01). Construction commits through the F5 commit service at one timestamp per transaction, and the KE lane chain is L8 → (L9) → L10 → L6 (→ L7) (hop E3; ADR-059; §III.5).
- **Feeds out.** FC-2 (CT-069) carries entity revisions in `rev` order to the entity-page renderer of §VIII.5 (CT-378, hop E4). FC-4 carries listings (CT-208), the dedicated-index feed (CT-207) and entity-link rows (CT-187) to serving and indexing (hop E5). Live stores serve view (b) (CT-210, hop E6). Agent Monitors read entity × field cells and the KE change feed (CT-025, CT-073; hop E7).
- **Read.** H2 calls the KE query engine at `K_R`, the KE cut recorded in the web release (hop R5; REQ-B3-08, §III.6). KE-native callers read at `t_safe(scope)`. Websets and Monitors enumerate with the KE cursor (CT-072; hop O6).
- **Removal.** Every KE operator, Resolve and every cursor page applies the deny set (CT-071) at read time by `source_key`, `support_sources` and entity id (§III.10).

**Component-register boxes** (`Y13` §4.3; §III.2):

| Box | Owner rows | Produces | Tier | Section |
|---|---|---|---|---|
| KE construction | F1, F2, F3, F4; F5 (commit); F6 | CT-166…200, CT-211…213, CT-215…217 (CT-214 merged into CT-345, §III.15.1) | C0 entity pages; C1–C2 depth | §VII.1–§VII.4, §VII.6 |
| KE query engine | F5 | CT-039, CT-040, CT-067, CT-069, CT-070, CT-072, CT-201…210, CT-321…324 | C0 entity pages and joins; C2 Agent Monitors | §VII.5 |
| Live stores | F5 | FC-3 (CT-070, CT-210) | C2 | §VII.5 |

**Seams this Part honours** (PLAN §4). Part I owns the entity payload and its fields (§I.5, §I.6.10, §I.6.15). §III.4 owns identities and clocks, §III.5 the lanes, §III.6 read sets, §III.7 KE snapshot promotion, §III.8 the feeds FC-1 … FC-4, §III.10 the removal model, §III.14 the invariants and §III.15 the contracts. §VI.3 owns the shared model-serving plane that every KE model call uses (CT-016). §VIII.5 owns the entity-page renderer (CT-378; ADR-026). §XII.1 owns gate classes: KE releases pass class K (ADR-065). Numbers cite Appendix H by `H:` line id (worksheet v2). §VII.5 owns the warm tier for `product` entities (Q-39(d); ADR-030).

**The plane-wide requirement.**

- **REQ-A5-07 (MUST)** `stage: spec` — its hook checks the spec crosswalk, not the system. The F1–F4/E2/E4 sections specify: replayable cursors; late and corrected records; schema evolution; idempotent, resumable incremental jobs over change feeds that converge under any interleaving, failure or replay; committed-version-only reads; ER (blocking, pairwise, clustering); truth discovery over reliability, recency and corroboration; per-source coverage and correctness metrics; and lineage to the failing source or stage. *Acceptance:* crosswalk rows #11–#19 each map to a REQ. *(source: Exa's public job postings, S-001, dated by `publishedAt`, retrieved 2026-11-29)*

**Where each crosswalk obligation lands.** Replayable cursors and late or corrected records: §VII.2 (REQ-F2-23, REQ-F2-27) and §VI.4. Schema evolution: §VII.1 (REQ-F1-18). Idempotent, resumable, convergent incremental jobs: §VII.2 (REQ-F2-15), §VII.3 (REQ-F3-13, REQ-F3-16), §VII.4 (REQ-F4-02) and REQ-A6-13 (§XV.6). Committed-version-only reads: §VII.5 (REQ-F5-05, REQ-F5-06). ER: §VII.3. Truth discovery: §VII.4. Per-source coverage and correctness metrics, and lineage to the failing stage: §VII.6 (REQ-F6-01, REQ-F6-22) with telemetry REQ-F2-30, REQ-F3-34 and REQ-F4-30.

## §VII.1 Knowledge representation

### §VII.1.1 Problem & product contract

- **In scope.** The record families of the KE (mention, claim, evidence, membership, statement, entity revision, derived statement), the versioned registries (types, predicates, datatypes, vocabularies, source mappings, schema views, calibrators), the four times, the storage substrate and the KE projection contract (`29_F1`).
- **Out of scope.** How claims are extracted (§VII.2), resolved (§VII.3) or decided (§VII.4), and how KE projections are served (§VII.5). Wire fields of the entity payload belong to §I.5.
- **Assumptions.** About 3×10⁹ entities at the design point (`H:entities`), off-the-shelf models only (HD-9), and the shared columnar substrate (HD-2; §VI.1).
- **Hard part.** Keeping provenance, history and reversible identity for 6×10¹¹ per-source claims while a recrawl of an unchanged fact writes nothing but a witness row.

It serves the entity payload and entity identity contract (§I.5), the vertical surfacing of §I.6.10 and Agent Monitors cells (§I.6.15).

### §VII.1.2 Requirements

**Functional (top three first).**

- **REQ-F1-01 (MUST)** `stage: S1` Claims and mentions never contain entity ids. Entity attribution is computed only as claim ⋈ membership at one KE timestamp. *Acceptance:* a schema lint finds no entity-id column in `ke_claims`/`ke_mentions`; a merge-and-unmerge test leaves claim rows byte-identical. *(source: `29_F1`; ADR-021, ADR-022)*
- **REQ-F1-02 (MUST)** `stage: S1` `claim_id` = `H128(subject mention_key, predicate@v, value_kind, value_key, object mention_key, qualifier identity, stated valid interval, source_key, extractor digest)`. Re-observation of the same source adds an evidence row only. *Acceptance:* recrawling an unchanged page yields zero new claim ids and zero statement versions. *(source: `29_F1`; ADR-021)*
  - *Amended by ADR-021 items 1 and 3:* the witness key is `(claim_id, obs_id)`; lifecycle versions change only with a newer source position (`59_X2` ke-internal §3.7).
- **REQ-F1-10 (MUST)** `stage: S1` Statements carry `truth_status`, `rank`, the support set grouped by provenance group, and `support_sources`. The current value is computed at read time from best-rank statements valid at the query's valid time. *Acceptance:* the dispute test returns both preferred values for a `single_at_valid_time` predicate. *(source: `29_F1`; ADR-029)*
  - *Amended by ADR-029 item 1:* a dispute is F4's `truth_status = disputed` (≥ 2 values with P ≥ 0.25 and none accepted); "two preferred values at one valid time" is withdrawn as a definition, and the acceptance test is restated against the F4 form.
- **REQ-F1-03 (MUST)** `stage: S1` Every claim has `value_kind` ∈ {VALUE, SOME_VALUE, NO_VALUE}. `NO_VALUE` affects truth only from a declared closed-world scope. *Acceptance:* the "no funding" test returns unknown unless a scoped source asserts absence (with REQ-A6-08). *(source: `29_F1`)*
- **REQ-F1-04 (MUST)** `stage: S1` A claim is retracted only by a scope-complete assertion set from the same source and extractor, and a retraction never creates `NO_VALUE`. *Acceptance:* a truncated vendor delivery and a failed extraction retract nothing; a lint finds no `NO_VALUE` derived from a retraction. *(source: `29_F1`; ADR-021)*
- **REQ-F1-05 (MUST)** `stage: S1` Every claim, statement and projection row names `predicate_id@version`. Predicate, type, qualifier, vocabulary and view ids are never reused. *Acceptance:* a registry uniqueness check over history; a row lint. *(source: `29_F1`)*
- **REQ-F1-06 (MUST)** `stage: S1` The predicate registry declares, per predicate: domain, range or datatype, cardinality (incl. `single_per` and `single_at_valid_time`), temporal kind, allowed qualifiers, unit and normaliser, inverse/symmetric/transitive, closed-world scopes, sensitivity, projection flags, truth policy and lifecycle. *Acceptance:* activation is refused for a predicate missing any declaration. *(source: `29_F1`)*
  - *Sensitivity values (`54_K3` D4; O5-end-to-end-3):* `sensitivity ∈ {none, personal, special}`. The schema lint rejects any `special` predicate on a shared person type (REQ-K3-12, §XII.3). Since Q-43(c), the `special` members are product policy (`66_X7` row 29): health, religion, political opinion, sexual orientation, ethnicity, trade-union membership, and biometric or genetic data. Extraction prompts for persons carry a refusal list for the same categories. The review gate confirmed both points (Q-44): the no-special-category practice stays as product policy (Q-44(b)), and sex and gender are not on the list, so they stay evaluable on shared person entities (Q-44(c); §XII.3.7.4).
- **REQ-F1-07 (MUST)** `stage: S1` Valid time is set only from stated evidence (`STATED`, `SOURCE_DATED`), and otherwise `valid_basis = UNKNOWN`. It is never computed from `t_fetch`, `t_accept` or `t_ke_commit`. *Acceptance:* a lint plus the `valid_basis` histogram alarm; the F1-F3 drill passes. *(source: `29_F1`)*
- **REQ-F1-08 (MUST)** `stage: S1` Every KE row carries `t_ke_commit`. Corrections are new transaction-time versions, and earlier transaction time is never rewritten. *Acceptance:* an as-of read at `T_tx` before a back-dated correction is unchanged after it commits. *(source: `29_F1`)*
- **REQ-F1-09 (MUST)** `stage: S1` Extraction confidence (evidence), source trust (F4) and truth probability (statement) are stored separately, and only the last is exposed as a fact's confidence. *Acceptance:* a schema review; the payload's `grounding.confidence` traces to the statement. *(source: `29_F1`)*
- **REQ-F1-11 (MUST)** `stage: S1` Derived statements carry `source_class = derived` and `(derivation artifact, input cut)`, and are excluded from F4 evidence sets. *Acceptance:* a policy audit. *(source: `29_F1`)*
- **REQ-F1-12 (MUST)** `stage: S1` Entity ids are `{entityHost}/<ns>/<opaque ≥ 64 bits>`, minted put-if-absent, with `<ns>` frozen at minting. A type correction is a revision. *Acceptance:* a type-correction test keeps the id; the id registry rejects duplicates. *(source: `29_F1`; ADR-028)*
- **REQ-F1-13 (MUST)** `stage: S1` `rev` increments exactly when the statement set or an active public render changes, and never on witness-only evidence. The payload's `version` is the schema-view version. *Acceptance:* a recrawl test (no `rev` change); a view-bump test (no `rev` change). *(source: `29_F1`; ADR-023)*
  - *Qualified form (ADR-073 (c); O4-consistency-2):* "witness-only evidence" is evidence that adds only re-observation witnesses (FC-1, ADR-031).
- **REQ-F1-14 (MUST)** `stage: S1` Public `entities[].properties` are rendered from statements by versioned schema views and validated against the pinned schema (INV-18). *Acceptance:* the CI golden-render diff. *(source: `29_F1`)*
- **REQ-F1-16 (MUST)** `stage: S1` Both directions of a relation are written from one statement version at one commit timestamp. *Acceptance:* a property test finds no hanging inverse at any `t_safe`. *(source: `29_F1`)*
- **REQ-F1-18 (MUST)** `stage: S1` A semantic predicate change mints `@v+1` with a declared mapping, executed as a backfill. Both versions coexist until an output-complete cut, then switch per bucket in one KE transaction. Registry changes pass a transitive compatibility check against registered consumers. *Acceptance:* the F1-F2 drill; the CI compatibility gate. *(source: `29_F1`)*
- **REQ-F1-19 (MUST)** `stage: S1` Source mappings are versioned, declare units, time policy and partition completeness, and quarantine non-conforming records with a per-source alert. *Acceptance:* a malformed delivery is quarantined, and the observation is retained. *(source: `29_F1`)*
- **REQ-F1-21 (SHOULD)** `stage: S1` Series predicates store one claim per (source, entity, predicate, delivery window) with a `series_chunk` value. *Acceptance:* a 24-month series from one delivery is one claim. *(source: `29_F1`)*
- **REQ-F1-22 (SHOULD)** `stage: S1` Unmapped relation phrases are kept in a quarantine `raw:` namespace, excluded from statements and typed predicates, and reported as predicate proposals. *Acceptance:* a typed filter never matches a `raw:` claim. *(source: `29_F1`)*
- **REQ-F1-23 (MUST)** `stage: S1` `sensitive` predicates are never stored. Shared person entities carry no personal contact predicates unless the operator rules otherwise (`q_candidate` 1). *Acceptance:* a registry lint; an F2 extraction filter test. *(source: `29_F1`)*
  - *Operator question ruled by ADR-053 item 5 (OQ-163), Accepted (Q-43(e); Q-45(d)); G2 took this default:* shared person entities carry no personal email or phone predicates and no `special`-sensitivity predicates; personal contact data is allowed only in tenant- or job-scoped fields and is never written back to the KE (REQ-K3-12, §XII.3).
- **REQ-F1-24 (MAY)** `stage: S1` An analyst SPARQL-style projection, rebuilt from tables, as an X3 option. *Acceptance:* none at C0. *(source: `29_F1`)*
  - *Not ticketed until Part XIV adopts the X3 option (O4-separation-15):* its `stage: S1` applies only once adopted, and its acceptance is then that a projection rebuilt from the tables answers a fixture query identically to the table plan.

**Non-functional.**

- **REQ-F1-15 (MUST)** `stage: S1` KE tables are versioned columnar tables on the shared substrate. Every query backend is a projection that applies the commit log in `ts` order idempotently, publishes an applied watermark, and is rebuildable from the tables at a cut. *Acceptance:* drop-and-rebuild of each projection reproduces query results at the same `t_safe`; rebuild time ≤ 24 h at the design point (PROPOSED K2 SLO). *(source: `29_F1`)*
- **REQ-F1-17 (MUST)** `stage: S1` MVCC storage keeps fine-grained versions ≥ the MVCC window, promoted bases for 7 days, and compacted statement, membership and revision history for 365 days. Full evidence rows are kept 30 days, then compacted to first/last per claim. *Acceptance:* as-of reads succeed across the 365-day horizon; citations beyond 180 days are URL- and observation-level. *(source: `29_F1`)*
- **REQ-F1-20 (MUST)** `stage: S1` Statements expose `support_sources` (≤ 8 plus an overflow flag) so that exact KE operators enforce the deny set at read time, and overflow forces a support-index check. *Acceptance:* the remove-then-read matrix row for KE facts (INV-4). *(source: `29_F1`)*
- **REQ-X11-12 (MUST)** `stage: S1 (partition co-location and block-storage clause at S8, simulation at S1)` — partition servers exist only at N > 1 (REQ-F5-19), so the S1 index is in-process on the one host. The KE support index is a per-bucket projection, co-located under its partition's watermark on node-attached block storage (Hyperdisk Balanced class at the design point), provisioned at ≤ 0.7 fill and rebuildable from tables. An IOPS alarm fires at 70% of provisioned IOPS. *Acceptance:* the placement report; cited KP-1 p99 ≤ 25 ms; a volume-loss drill serves exact plans without citations (disclosed) until rebuilt. *(source: `71_X11` D8; ADR-079 item 13)*
  - *Amended by O6 review (O6-decomposability-2, O6-decomposability-7):* retagged from `S1 (block storage at S8; one host at v0)`, which §XV.2's clause-split grammar cannot parse. The S1 ticket builds the per-bucket index, its rebuild from tables and the volume-loss drill in-process; co-location under a partition's watermark on node-attached block storage, the 0.7 fill and the IOPS alarm are the S8 clause, simulated at S1 (§VII.1.12 hook).

| Non-functional REQ | Deep dive | Drill (§VII.1.9) | Metric (§VII.1.11) |
|---|---|---|---|
| REQ-F1-15 (rebuild ≤ 24 h) | §VII.1.7 DD-3 | F1-F11 | KE projection rebuild time; applied watermark lag |
| REQ-F1-17 (retention horizons) | §VII.1.7 DD-2 | F1-F5 | as-of read success over 365 days |
| REQ-F1-20 (`support_sources` ≤ 8 + overflow) | §VII.1.7 DD-3 | F1-F10 | remove-then-read matrix pass rate; overflow share |
| REQ-X11-12 (support index co-located on node-attached block storage) | §VII.1.3 (support-index row) | volume-loss drill (`71_X11` D8 failure mode) | support-read latency p99 per node; IOPS use vs provisioned (alarm 70%); citing share of KE queries |

### §VII.1.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| Entities | 3.00×10⁹ (v0 10⁴) | canonical entities | E5 on E1 | ids are opaque keyed hashes; registries stay small and replicated | `H:entities` | design point |
| KE statements | 3.00×10¹¹ | entity-side facts | E5 | statements are the index unit; claims carry provenance | `H:ke_statements` | design point |
| Per-source claims | 6.00×10¹¹ | claims | E5 | a reified triple store would hold ≈ 6×10¹² triples, so tables are the system of record (DD-3) | `H:ke_claim_rows` | design point |
| Witness rows | 1.61×10¹² | evidence rows (30 days full, then first/last) | E5 | evidence compacts after `evidence_full_days`; citations past 180 days are URL-level | `H:ke_witness_rows`, `H:evidence_full_days` | design point |
| Claim emissions | 157,927 | claim rows/s before dedup | E5 | source-keyed identity turns most emissions into witness appends (DD-1) | `H:stage_claim_emissions_per_s` | design point |
| Claim-lifecycle mutations | 31,585 | claim versions/s | E5 | churn, not bytes, sizes MVCC and the commit oracle | `H:ke_claim_versions_per_s` | design point |
| KE tables | 262.8 TB | bytes, all KE tables incl. `ke_claims_by_entity` | E5 | bytes cost cents (`H:cost_other_storage`); representation is chosen on churn and correctness | `H:ke_table_bytes` | design point |
| Support index | 24.0 TB per replica · 99.7 TB all hot and warm replicas | bytes, node-attached block storage (Hyperdisk Balanced class), co-located per bucket | E5 | citations come from attached block storage, not RAM (REQ-X11-12) | `H:ke_support_index_bytes`, `H:ke_support_bytes_all` | design point |
| Support-index volumes · cost | 132,642 GiB provisioned at 0.7 fill · $10.6k | GiB · USD/month, list (committed $10.6k) | E5 on E4 prices | Hyperdisk Balanced at $0.080 per GiB-month within the free 3,000 IOPS baseline per volume; ≈ a tenth of NVMe nodes | `H:ke_support_provisioned_gib`, `H:cost_ke_support`, `H:cost_ke_support_committed`, `H:hd_balanced_usd_gib_mo` | design point |
| Entity revisions retained | 1.09×10¹⁰ | revisions over 365 days | E5 | `rev` bumps only on content or render change (REQ-F1-13) | `H:ke_revisions` | design point |

`29_F1` sized the KE tables at ≈ 190–256 TB against B2's 86.7 TB. Worksheet v4 carries 262.8 TB (unchanged since v3) after ADR-021 renamed the populations and ADR-025 §5 folded the F1 rows (`62_X5` §1.2). The support index is ruled: node-attached Hyperdisk Balanced, co-located per bucket under the partition watermark (REQ-F5-19), at `H:cost_ke_support` ≈ $10.6k/month list (`71_X11` D8; ADR-079 item 13, amending ADR-030; REQ-X11-12). The rejected placements cost ≈ $115k/month (moving the KE fleet to an NVMe shape) or ≈ $111k/month (dedicated NVMe nodes, which also break co-location). The c3-highmem RAM shape has no local-SSD variant, so attached block storage is the co-located option (`71_X11` D8). The per-IOPS price above the free baseline was not read; it matters only if the citing share passes the 60% alarm, and the worksheet adds a provisioned-IOPS line then (`73_X13` open question 5).

### §VII.1.4 Interfaces / API

**Core entities.**
- **Mention:** a source-scoped reference, `mention_key = H128(source_key, signature, sigver)`.
- **Claim:** one source's assertion about mentions, with a value kind, a stated valid interval and lifecycle versions.
- **Statement:** claims about one entity grouped by value, with truth status, rank and supports.
- **Entity revision:** the per-entity content version (`rev`) that FC-2 carries.
- **Registry entry:** a type, predicate@version, datatype, mapping, schema view or calibrator.

**Produced** (owner and fields: §III.15): CT-166 registry (F1 owns; extended by CT-182 and CT-191); CT-167 claim and evidence tables (F1 schema, F2 writes); CT-168 mention table; CT-169 membership and decision tables (F1 shape, F3 content); CT-170 statement table (F1 shape, F4 writes); CT-171 entity revision record; CT-172 KE projection spec (F1 declares, F5 builds); CT-173 source mapping (F1 format, F2 authors).

**Consumed:** CT-068 FC-1 (mention artifact keys); CT-074 observations (source keys derive from their dedup keys; §III.4); CT-016 model gateway (definition digests include model ids); CT-071 deny set (the keys it matches); CT-067 KE commit timestamp (every table is MVCC at it).

**Refined:** CT-069 FC-2 (`rev`, `changed_fields`, `render_inputs_ref`); CT-039 entity payload (`version` is the schema-view version; the namespace is frozen at minting, ADR-028 (h)); CT-040 and CT-070 view declarations.

### §VII.1.5 Data model

- **Records and keys.** Mention by `mention_key`; claim by `claim_id` (REQ-F1-02) with lifecycle versions `(claim_id, ts)`; evidence by `(claim_id, obs_id)` (ADR-021 item 3); membership `(mention_key → entity_id, tx interval, decision_id)`; statement by `statement_key = H128(entity_id, predicate@v, value_kind, value_key, separator key)` with versions `(statement_key, ts)`; revision by `(entity_id, rev)`. Every row carries `t_ke_commit` and `scope` (`public` or `tenant:<id>`).
- **Partitioning.** Claims and evidence cluster by source bucket. Statements, revisions and the derived `ke_claims_by_entity` cluster by entity bucket (`29_F1` D8).
- **Retention** (REQ-F1-17). MVCC window ≈ 1 h; promoted bases 7 days; statement, membership and revision history 365 days (the as-of horizon); full evidence 30 days, then first and last witness per claim.
- **Logical vs physical.** Logically a bitemporal claim graph (§III.12). Physically versioned columnar tables on the shared substrate are the system of record, and adjacency, attribute postings, name and alias full-text, entity vectors, series, geo and the support index (on node-attached block storage, REQ-X11-12) are KE projections that apply the commit log idempotently and rebuild from tables at a cut (CT-172; INV-75).
- **Registries** hold ≤ 10⁶ rows each, are append-only with lifecycle states, and are replicated to every KE replica and pipeline worker.

### §VII.1.6 High-level design

1. **Write.** F2 commits mentions, claims and evidence per assertion set (§VII.2). A re-observation that re-asserts a claim adds one evidence row and no claim version.
2. **Resolve.** F3 writes memberships, redirects and decisions (§VII.3). Attribution is claim ⋈ membership ⋈ redirect* at one KE timestamp (ADR-022 item 1).
3. **Decide.** F4 groups claims into statements per slot and writes statement versions and the entity revision in the same transaction (§VII.4).
4. **Publish.** KE projections apply the commit log in `ts` order and publish watermarks; FC-2 carries revisions to the renderer; schema views render public properties (§VII.5).
5. **Read.** A reader binds one `K = (ts, D)` and sees only committed rows at or below it (§III.6).

```
 SOURCE SIDE (immutable per source)        RESOLUTION (F3)          ENTITY SIDE (derived, versioned)
 observation ─▶ artifact ─▶ mention ──────▶ membership ──┐
                   evidence ◀── claim                    ├─▶ statement ─▶ entity revision ─▶ FC-2, views
                   (per witness) (per source;  redirect* ─┘    (value group,   (per entity,
                                  lifecycle)                   supports, rank)  rev)
 REGISTRIES: types · predicates@v · datatypes · mappings · schema views · calibrators
 KE PROJECTIONS (rebuildable, watermarked): adjacency · attributes · FTS · vectors · series · geo · support index
```

```mermaid
flowchart TD
  O[observation] --> A[extraction artifact]
  A --> M[mention]
  A --> C[claim]
  C --> E[evidence per witness]
  M --> MB[membership + redirect]
  C --> S[statement]
  MB --> S
  S --> R[entity revision]
  R --> FC2[FC-2 to renderer]
  REG[registries] --> C
  REG --> S
  S --> P[KE projections: adjacency, attributes, FTS, vectors, series, geo]
```

### §VII.1.7 Deep dives

**DD-1 Claims name mentions, never entities; claim identity is source-keyed** (`29_F1` D1, D4; ADR-021; ADR-022 item 1). *Discharges:* REQ-F1-01, REQ-F1-02, REQ-F1-04. *Invariants:* INV-70, INV-72, INV-16. A claim's subject and object are mentions, so a merge or split rewrites memberships and statements and never a claim. `claim_id` hashes the source key, not the observation, so the ≈ 1.58×10⁵ emissions/s collapse to ≈ 3.2×10⁴ lifecycle mutations/s (§VII.1.3). A retraction requires a scope-complete assertion set and never becomes `NO_VALUE`: absence proves something only under a declared scope. *Chose* mention-keyed, source-keyed claims; *switch when* a source carries an authoritative global id, which still becomes a blocking key and never the claim subject.

**DD-2 Four times, three confidences** (`29_F1` D5, D7). *Discharges:* REQ-F1-07, REQ-F1-08, REQ-F1-09, REQ-F1-17. *Invariants:* INV-74, INV-73, INV-7. Valid time comes only from stated evidence (`valid_basis` STATED or SOURCE_DATED, else UNKNOWN); witness time sits on evidence, observation time on observations (§III.4), and KE transaction time on every row. Corrections are new transaction-time versions, so an as-of read before a back-dated correction is unchanged. Extraction confidence (evidence), source trust (F4) and truth probability (statement) live on three records, and only the last is a fact's confidence. *Chose* stated valid time only; *switch when* never for crawl clocks: inferred bounds come from F4 as `INFERRED_TRANSITION` (§VII.4.7).

**DD-3 Tables are the truth; indexes are rebuildable KE projections** (`29_F1` D8, D10; HD-1, HD-2). *Discharges:* REQ-F1-15, REQ-F1-16, REQ-F1-20. *Invariants:* INV-75, INV-3, INV-11, INV-4. Each KE projection applies the log in `ts` order idempotently, publishes an applied watermark and rebuilds from the tables at a cut (target ≤ 24 h, PROPOSED K2 SLO). Both directions of a relation come from one statement version at one timestamp. Statements expose `support_sources` (≤ 8 plus an overflow flag) so exact operators enforce the deny set at read time. *Chose* versioned columnar tables plus KE projections; *switch when* an engine offers versioned per-source qualified rows, MVCC at 10⁴–10⁵ versions/s and rebuild at a cut, which no compared store did (§VII.1.8).

**DD-4 Schema evolution by column-id discipline** (`29_F1` D2, D3, D6, D9). *Discharges:* REQ-F1-05, REQ-F1-06, REQ-F1-12, REQ-F1-13, REQ-F1-14, REQ-F1-18. *Invariants:* INV-71, INV-18, INV-9. Ids are never reused. Additive changes are metadata-only. A semantic change mints `predicate@v+1` with a declared mapping, both versions coexist until an output-complete cut, then the switch is per bucket in one KE transaction, behind a transitive compatibility gate. Public properties are versioned schema views over statements, so `rev` (content) and payload `version` (schema) stay distinct. Entity ids are `{entityHost}/<ns>/<opaque>` with the namespace frozen at minting; a type correction is a revision (ADR-028 (h)). *Chose* registry-governed predicates with a closed core; *switch when* a type's predicates churn faster than a monthly registry release, then add a `raw:` proposal path, never open-IE predicates.

### §VII.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Versioned columnar tables + KE projections** (chosen) | per-source rows, bitemporal history, merges touch memberships only, parallel rebuild | — | ADR-021, ADR-022 |
| Labeled property-graph database as the store | one version per edge, no per-source qualifiers, reification needed anyway | never as the store; kept as the adjacency KE projection | — |
| RDF quad or triple-term store | ≈ 6×10¹² reified triples; a 16×10⁹-triple public graph reloads in 1–2 months (`29_F1` F4) | as an optional analyst projection (REQ-F1-24; X3) | — |
| One document per entity | lossy provenance, rewrite on merge | kept as the revision and render layer | ADR-026 |
| Object-and-association store | one association per pair and type; non-atomic inverses | ideas reused (inverse declarations, counts) | — |
| Claim keyed by `obs_id` (frozen `14_B3` D1) | ≈ 5× more claim churn | — | ADR-021 (CF-097) |
| Random id bits | ids not reproducible across replays | — | ADR-022 (CF-104) |

### §VII.1.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A vendor mapping stamps `valid_from = t_fetch` | per-source `valid_basis` histogram alarm | quarantine `mapping@v`; withdraw its claims by lineage; re-map as a backfill | INV-74, INV-5 | F1-F3 |
| A page stops listing a board member for layout reasons | lint: `NO_VALUE` without a declared scope | retractions never emit `NO_VALUE`; F4 treats them as weak change evidence | INV-15, INV-72 | F1-F4 |
| A redesign renames inline mentions on 10⁶ pages | per-source claim churn > 3× its 7-day median | page-subject roles carry no surface form; bump `sigver` and re-key as a backfill | INV-13, INV-72 | F1-F1 |
| A semantic change shipped as compatible | golden-set distribution diff; compatibility gate | revert the registry release; mint `@v+1`; backfill | INV-71 | F1-F2 |
| Torn merge (statements read memberships at another ts) | merge-during-build property test | one snapshot and one commit ts per build | INV-11, INV-70 | F1-F5 |
| View drift into `compat` | golden-render schema diff in CI | block the release; bump the view | INV-18 | F1-F8 |
| Source takedown | deny-set match on `support_sources` | read-time hide; withdraw; F4 recompute; purge within RM2 | INV-4 | F1-F10 |
| Corrupt KE projection build | validation at promotion; recall eval | stay on the previous base; rebuild from tables | INV-3, INV-75 | F1-F11 |

### §VII.1.10 Evolution

- **v0** (S1, one host, 10⁴ entities). One local columnar store with the design-point schemas; in-process adjacency, FTS and attribute KE projections; registries as files; company, person and publication views. Transaction and valid time are stored from day one, so as-of at C2 needs no migration.
- **Design point.** Partitioned tables on the shared substrate; KE projections as separate engines with watermarks; replicated registries; place at C1; custom types, Agent Monitors and as-of at C2; tenant scope and write-back at C3.
- **100×.** More buckets and KE projection shards, and earlier evidence compaction; the claim shape, identity rules and four times do not change.
- **Deliberately not built:** automatic ontology induction; materialised inference beyond rebuildable closure postings (transitive closure is a query-time operator or a closure KE projection, CF-113); a global SPARQL endpoint. Each adds churn or a second source of truth without serving a contract.

### §VII.1.11 Observability & evaluation

- **Metrics:** per-source claim churn against its 7-day median; `valid_basis` histogram per source; claim-version rate and evidence-append rate; registry lint failures; KE projection applied watermark lag and rebuild time; `support_sources` overflow share; golden-render diff count.
- **SLIs:** KE projection visibility is lane L6 (§VII.5.11); rebuild time ≤ 24 h is a PROPOSED K2 SLO (§XII.2).
- **Gate:** registry, mapping and schema-view releases pass K1 gate class K (ADR-065; §XII.1), with the F6 gate matrix (§VII.6) and the CI golden-render diff.

### §VII.1.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F1-01 | S1 | schema lint over `ke_claims`/`ke_mentions`; merge-and-unmerge test → no entity-id column; claim rows byte-identical | det | L0, L1 | — |
| REQ-F1-02 | S1 | recrawl of an unchanged page → zero new claim ids, zero statement versions | det | L1 | — |
| REQ-F1-03 | S1 | "no funding" test → unknown unless a scoped source asserts absence (with REQ-A6-08) | det | L1 | — |
| REQ-F1-04 | S1 | truncated vendor delivery and failed extraction → nothing retracted; lint → no `NO_VALUE` derived from a retraction | det | L0, L1 | — |
| REQ-F1-05 | S1 | registry uniqueness check over history; row lint → no reused id; every row names `@version` | det | L0 | — |
| REQ-F1-06 | S1 | activation of a predicate missing any declaration → refused | det | L1 | — |
| REQ-F1-07 | S1 | lint and `valid_basis` histogram alarm; drill F1-F3 → passes | det | L0, L7 | F1-F3 |
| REQ-F1-08 | S1 | as-of read at `T_tx` before a back-dated correction → unchanged after it commits | det | L1 | — |
| REQ-F1-09 | S1 | schema review; payload trace → `grounding.confidence` traces to the statement | agentic | L2 | — |
| REQ-F1-10 | S1 | dispute test on a `single_at_valid_time` predicate → returns both values (restated to the F4 dispute form, ADR-029 item 1) | det | L1 | — |
| REQ-F1-11 | S1 | policy audit → no derived statement in an F4 evidence set | agentic | L6 | — |
| REQ-F1-12 | S1 | type-correction test → id kept; id registry → rejects duplicates | det | L1 | — |
| REQ-F1-13 | S1 | recrawl test; view-bump test → no `rev` change in either | det | L1 | — |
| REQ-F1-14 | S1 | CI golden-render diff → no unversioned change | det | L2 | — |
| REQ-F1-15 | S1 | drop and rebuild of each KE projection → same query results at the same `t_safe`; rebuild ≤ 24 h at the design point | det | L4, L7 | — |
| REQ-F1-16 | S1 | property test → no hanging inverse at any `t_safe` | det | L1 | — |
| REQ-F1-17 | S1 | as-of reads across 365 days → succeed; citations beyond 180 days → URL- and observation-level | det | L4 | — |
| REQ-F1-18 | S1 | drill F1-F2; CI compatibility gate → both pass | det | L0, L7 | F1-F2 |
| REQ-F1-19 | S1 | malformed delivery → quarantined; observation retained | det | L1 | GC-4 |
| REQ-F1-20 | S1 | remove-then-read matrix row for KE facts (INV-4) → passes | det | L5 | — |
| REQ-X11-12 | S1 (partition co-location and block-storage clause at S8, simulation at S1) | placement report → co-located per bucket at ≤ 0.7 fill; cited KP-1 p99 ≤ 25 ms; volume-loss drill → exact plans served without citations (disclosed) until rebuilt | det | L4, L7 | — |
| REQ-F1-21 | S1 | 24-month series from one delivery → one claim | det | L1 | — |
| REQ-F1-22 | S1 | typed filter over a `raw:` claim → never matches | det | L1 | — |
| REQ-F1-23 | S1 | registry lint; F2 extraction filter test → no sensitive predicate stored | det | L0, L1 | — |
| REQ-F1-24 | S1 | none at C0 | — | — | — |

**Part XIII walk REQs that exercise this section:** REQ-X1b-01 (one entity from a vendor row and a page, §XIII.2), REQ-X1d-02 (the erratum rule over claim lifecycles, §XIII.4), REQ-X1-06 (one identity and vocabulary table, §XIII.6), REQ-X1-10 (the per-surface freshness table, §XIII.6).

**Hardening hook** (`61_X4` §5.5 row "F1–F5 KE"; §XV.3). *Day-one hook:* bitemporal tables and `K = (ts, D)` exist at S1 in final form. *Configured off at v0:* partition servers, base + delta and replication (KE projections run in-process), and the support index's co-location on block storage (REQ-X11-12's S8 clause). *Simulation proof (N ≥ 2):* two partitions with their own watermarks and `t_safe` = min over partitions (ADR-028), each with its co-located support index, plus ER and truth schedule independence (ADR-022). *Cashed in:* S8, S9.

### §VII.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-459, as of 2026-11-29): per-type entity schema versions, closed nested properties, references with ids "when available", ordered authors.
> - **INFERRED** (E3 role description, CL-458, 2026-06-14): ontology-shaped claims with provenance, timestamp and confidence; versioned append-only history with schema evolution.
> - **UNKNOWN** (CL-046, 2026-11-29): the claim store, identity rules, time model and substrate.


## §VII.2 Claim extraction and vendor ingest

### §VII.2.1 Problem & product contract

- **In scope.** Turning observations (web documents through FC-1, vendor deliveries, live-feed records that carry facts, and `agent_job` write-back at C3) into mentions, claims and evidence with their lifecycles: the extractor cascade, the router and GPU-second budget, the commit protocol, the vendor delivery contract, source mappings and licence classes (`30_F2` §0).
- **Out of scope.** Parsing, blocks and template clusters (§V.1), metadata and `sd_items` (§V.2), FC-1 transport (§VI.4), GPU pools (§VI.3), resolution (§VII.3), truth (§VII.4), and request-time schema extraction in Contents or Websets (§IX.5, §X.3).
- **Assumptions.** Model extraction is capped by G1 B8 (≤ 10% of processed documents, ≤ 1.5B parameters; Q-38) and uses off-the-shelf models only (HD-9).
- **Hard part.** Extracting the facts that matter from billions of changing pages within a GPU cap, without inventing values and without reading a skipped block as a deletion.

It feeds the entity payload (§I.5) and every KE-backed surface; it serves no public endpoint directly.

### §VII.2.2 Requirements

**Functional (top three first).**

- **REQ-F2-02 (MUST)** `stage: S1` Model extraction runs only on new-or-changed content (INV-24). Byte-identical refreshes reuse artifacts, and unchanged relevant blocks produce evidence-only rows. *Acceptance:* recrawling an unchanged page triggers zero model calls and zero claim mutations. *(source: `30_F2`; ADR-021, ADR-025, ADR-060)*
- **REQ-F2-10 (MUST)** `stage: S1` Every model- or wrapper-extracted value has a grounded span locator (CT-D1-05), and its value is a deterministic normalisation of the quoted text. Otherwise it is dropped and counted. *Acceptance:* a property test injects ungrounded values; none commit (INV-F2-a). *(source: `30_F2`)*
- **REQ-F2-16 (MUST)** `stage: S1` A retraction is emitted only with a coverage proof (D6 ii or iii [§VII.2.7]), and a `partial` set never retracts. *Acceptance:* a lint finds no retraction without a covering block or partition; the F2-F4 drill. *(source: `30_F2`; ADR-031)*
- **REQ-F2-05 (MUST)** `stage: S1` Structured data is mapped from D2's `sd_items` through a versioned source mapping. F2 never re-parses HTML or dereferences remote contexts. *Acceptance:* a lint finds no HTML parsing in F2; mapping@v on every markup claim. *(source: `30_F2`; ADR-021)*
- **REQ-F2-06 (MUST)** `stage: S1` Blocks with an identical hash on ≥ θ of a host's pages are emitted under a host-template `source_key`, with witnesses sampled to ≤ 1 per host per day. *Acceptance:* claims per (host, predicate, value) ≤ 1 for template content (INV-F2-e). *(source: `30_F2`; ADR-021)*
  - *Qualified form (ADR-073 (c); O4-consistency-2):* "witnesses sampled" means re-observation witnesses sampled.
- **REQ-F2-07 (SHOULD, C1)** `stage: S4` Wrapper profiles are synthesised rules (no learned weights) on D1 template clusters, activated per predicate only after a held-out gate (precision ≥ 0.95, recall ≥ 0.8). *Acceptance:* the gate log per `profile@v`. *(source: `30_F2`)*
- **REQ-F2-08 (MUST, C1)** `stage: S4` Active wrappers carry a ≥ 1% LLM shadow sample, and a drop in agreement or yield deactivates the predicate rule within one day. *Acceptance:* the F2-F3 drill. *(source: `30_F2`)*
- **REQ-F2-09 (MUST)** `stage: S1` LLM extraction uses versioned task templates (CT-F2-2) with JSON-schema-constrained output, a closed predicate enum, temperature 0 and persisted outputs. *Acceptance:* replay of a stored artifact reproduces the assertion set byte-for-byte without a model call. *(source: `30_F2`)*
- **REQ-F2-13 (MUST)** `stage: S1` The extractor has no tools or network access. Hidden-text blocks are excluded from inputs, and injection-flagged values are dropped and counted per host. *Acceptance:* the F2-F2 drill. *(source: `30_F2`)*
- **REQ-F2-14 (MUST)** `stage: S1` Sensitive predicates are absent from every template schema, and personal contact values on person subjects are dropped at the verifier. *Acceptance:* a privacy lint on committed claims (with REQ-F1-23). *(source: `30_F2`)*
- **REQ-F2-15 (MUST)** `stage: S1` Each extractor run commits one assertion set, idempotent on `artifact_key`, applied only if its generation exceeds the last applied one for that (`source_key`, extractor family). *Acceptance:* duplicate and out-of-order delivery tests (INV-13, INV-16). *(text as amended by ADR-021 item 5; `59_X2` ke-internal §3.7)* *(source: `30_F2`; ADR-021, ADR-031)*
- **REQ-F2-17 (MUST)** `stage: S1` An extractor version change replaces the old scope at an output-complete cut per bucket, in one KE transaction per bucket. *Acceptance:* a mid-backfill read never shows both versions' claims for the same scope as active. *(source: `30_F2`; ADR-031)*
- **REQ-X11-10 (MUST)** `stage: S1` The budget ledger admits an extractor version change only if its scope drains within 30 days under `extract_backfill_reserve` (≤ `ke_reextract_scope_max_docs`), or if it is a declared campaign that lends the long-tail share. The old version serves until each bucket's output-complete cut. *Acceptance:* F2-F9: an over-scope change without a campaign is refused; a campaign never takes the core share. *(source: `71_X11` D6; ADR-079 item 10)*
- **REQ-F2-19 (MUST)** `stage: S1` Page-subject mentions carry no surface form and are designated only on entity-primary classes, never on collection layouts. *Acceptance:* a list-page fixture yields inline subjects only. *(source: `30_F2`)*
- **REQ-F2-20 (MUST)** `stage: S1` Only claim-participating mentions are written to CT-F1-3. Identifiers become claims only from subject-designating positions. *Acceptance:* mentions per claim ≤ 0.5 at v0; the identifier-position fixture. *(source: `30_F2`)*
- **REQ-F2-21 (MUST)** `stage: S1` Every vendor source is normalised to finalised Deliveries with a CT-F2-4 manifest, accepted in one short transaction after count, checksum and schema verification. *Acceptance:* a corrupted drop is `rejected` with bytes kept; no claims are emitted. *(source: `30_F2`; ADR-031)*
- **REQ-F2-22 (MUST)** `stage: S1` Absence-based retraction happens only for partitions declared complete that pass the shrink guard. Failing partitions are held with upserts applied. *Acceptance:* the F2-F5 drill (with FS-22). *(source: `30_F2`; ADR-031)*
- **REQ-F2-23 (MUST)** `stage: S1` Vendor record order follows the source's version or position. Revocations become source- or delivery-scoped `vendor_withdrawal` suppressions. *Acceptance:* a revocation hides values on every KE read path within RM1. *(source: `30_F2`; ADR-031)*
- **REQ-F2-24 (MUST, v0)** `stage: S1` v0 measures the entity-primary shares, news-event share, wrapper coverage, grounding drop rates and `claim_change_fraction` on a stratified sample, and feeds them to B2. *Acceptance:* the measured values replace the E5 rows. *(source: `30_F2`; ADR-025)*
  - *Amended by ADR-025 item 5:* adds the cosmetic claim-projection share of refreshes to the v0 measurements.
- **REQ-F2-25 (MUST)** `stage: S1` Every vendor claim carries a `license_class` compiled from `license_ref@v`, and F5 and H5 enforce display, verbatim and attribution flags at read time. *Acceptance:* a forbidden-display fixture never renders (INV-F2-d). *(source: `30_F2`; ADR-021, ADR-023)*
  - *Amended by ADR-021 item 4:* "Every vendor claim carries a `license_class`" → "Every claim carries a non-null `license_class` (vendor-compiled; `web_public` for web; `internal_only` for unregistered terms)".
- **REQ-F2-26 (MUST)** `stage: S1` Licence term end triggers a source-scoped withdrawal and schedules the purge duty. *Acceptance:* the F2-F10 drill within RM1/RM2. *(source: `30_F2`)*
- **REQ-F2-27 (MUST)** `stage: S1` Snapshot re-deliveries are diffed by `row_hash` per `record_key` before mapping, and only changed rows are mapped. *Acceptance:* an unchanged re-delivery produces zero claim mutations. *(source: `30_F2`)*
- **REQ-F2-29 (SHOULD)** `stage: S1` New datasets are onboarded through profile → reviewed mapping → shadow scope → F6 audit (precision ≥ 0.98 per mapped predicate) → activation. LLM-drafted mappings never activate unreviewed. *Acceptance:* the activation log per `mapping@v`. *(source: `30_F2`)*
- **REQ-F2-30 (MUST)** `stage: S1` F2 emits CT-F2-7 telemetry. Every template, profile, mapping or model change passes per-predicate precision floors and a worst-slice recall gate on a frozen slice before activation. *Acceptance:* the release gate blocks a fixture regression on one predicate. *(source: `30_F2`)*

**Non-functional.**

- **REQ-F2-01 (MUST)** `stage: S1` Model extraction is capped at the G1 B8 budget (≤ 7.64×10⁸ docs/day at the design point, ≤ 1.5B parameters) and administered as a GPU-second budget with per-class quotas and a 15% backfill reserve. *Acceptance:* the budget ledger never exceeds the cap over any 24 h window; reserve usage is reported. *(source: `30_F2`; ADR-025, ADR-060)*
  - *Amended by ADR-025 item 1:* the cap becomes min(0.20 × new-or-changed, 0.10 × processed) docs/day, ≤ 1.5B (`59_X2` ke-internal §3.7). Worksheet v4 applies it, as v3 did, over the claim-projection-eligible population, and the 0.10 × processed term binds (X5-CR1, `62_X5` §2.2).
  - *Amended by ADR-079 item 9 (`71_X11` D6):* "borrowing only from idle classes" (ADR-025 item 1) gains one declared exception: a catch-up drain after a replay or `RESYNC_REQUIRED`, or a declared re-extraction campaign, may borrow the ≈ 45% long-tail share. The ≈ 40% core share is never lent, and the cap still holds over every 24 h rolling window (REQ-X11-09, REQ-X11-10). Ratified as written by Q-47(10) (ADR-080 item 18; OQ-475 closes).
- **REQ-X11-09 (MUST)** `stage: S1` After a replay or `RESYNC_REQUIRED`, F2 coalesces the backlog by `doc_key`, orders it by value (core types first), and drains it on the reserve plus the lent long-tail share, never the core share and never above the cap in any 24 h window. *Acceptance:* E4-FD-3 / F2-F11: after a 9-day outage, the core-type backlog is drained ≤ 7 days after the resync starts; fresh core-type L8 is unchanged during the drain; the ledger never exceeds the cap. *(source: `71_X11` D6; ADR-079 item 9)*
- **REQ-F2-03 (MUST)** `stage: S1` The per-type coverage targets and precision floors of D2 [§VII.2.7] hold per day, reported per type and method. *Acceptance:* the F6 dashboard shows each target, and a miss raises an alarm (INV-8). *(source: `30_F2`; ADR-024, ADR-025, ADR-060)*
  - *Amended by ADR-024 item 2:* precision floors are tested in REQ-F6-27's tier-3 form (point ≥ floor and lower bound ≥ floor − 2 points, with a minimum n).
- **REQ-F2-04 (MUST)** `stage: S1` Lane L8 crawl→KE-committed is measured per class and method, with PROPOSED targets: CPU p99 ≤ 10 min; priority LLM p50 ≤ 5 min, p99 ≤ 30 min; background ≤ 24 h. *Acceptance:* mergeable histograms per lane (14_B3 D3 rules). *(source: `30_F2`; ADR-025, ADR-059, ADR-060)*
- **REQ-F2-11 (MUST)** `stage: S1` Focus windows are assembled from D1 blocks, capped at 1,024 tokens per window, with the read block hashes recorded as input coverage. *Acceptance:* every assertion set lists its coverage. *(source: `30_F2`)*
- **REQ-F2-12 (MUST)** `stage: S1` Task prompts place the shared prefix first and the document last, and serving uses prefix caching. At C3, per-tenant cache salts are used. *Acceptance:* the cache hit rate on the prefix is reported; a tenant-isolation test. *(source: `30_F2`; ADR-025)*
- **REQ-F2-18 (SHOULD)** `stage: S1` Assertion sets are group-committed per source bucket (≤ 100 ms or ≤ 5,000 sets), using ≤ 20% of the commit-timestamp oracle at the design point. *Acceptance:* oracle utilisation telemetry. *(source: `30_F2`; ADR-031)*
  - *Amended by ADR-079 item 14 (`71_X11` D9; O5-ke-data-3):* the denominator is the oracle's rating, so the acceptance reads "≤ 20% of `H:ke_oracle_rating_ts_s`" (2×10⁵ timestamps/s). F2's design-point demand is `H:ke_oracle_demand_f2` = 2×10⁴ timestamps/s (10%); the all-plane demand and its alarm are REQ-X11-14 (§VII.5.2).
- **REQ-F2-28 (MUST)** `stage: S1` Onboarding and full re-deliveries publish through a bulk base build and promotion (14_B3 D8 step 5). Incremental deliveries use the live L2 lane with separate admission. *Acceptance:* an onboarding load at 10⁹ rows does not move live L2 p99. *(source: `30_F2`; ADR-059)*

| Non-functional REQ | Deep dive | Drill (§VII.2.9) | Metric (§VII.2.11) |
|---|---|---|---|
| REQ-F2-01 (GPU cap and quotas) | §VII.2.7 DD-1 | F2-F8, F2-F9 | GPU-seconds by class vs quota; reserve use |
| REQ-X11-09 (catch-up drain ≤ 0.67 d per outage day) | §VII.2.7 DD-1 | F2-F11 | `ke_drain_backlog_docs{core, other}`; `ke_drain_eta_days`; `extract_reserve_use`; `ke_coverage_debt_docs` |
| REQ-F2-03 (coverage and floors) | §VII.2.7 DD-1 | F2-F3 | per-type coverage; per-method precision (F6) |
| REQ-F2-04 (lane L8) | §VII.2.7 DD-1 | F2-F8 | L8 histograms per class and method |
| REQ-F2-11 (focus windows ≤ 1,024 tokens) | §VII.2.7 DD-2 | F2-F4 | input-coverage share; window-token histogram |
| REQ-F2-12 (prefix caching) | §VII.2.7 DD-2 | F2-F9 | prefix-cache hit rate |
| REQ-F2-18 (group commit ≤ 20% of the oracle's rating) | §VII.2.7 DD-3 | F2-F11 | commit batch size and latency; `ke_oracle_ts_per_s{plane=F2}` against `H:ke_oracle_rating_ts_s` |
| REQ-F2-28 (bulk vs live lanes) | §VII.2.7 DD-4 | F2-F13 | vendor live L2 p99; bulk time to promotion |

### §VII.2.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| FC-1 upserts | 70,602 | records/s, payload-bearing processed docs | E5 | the consumer is per-`doc_key` ordered and gated before any model work | `H:fc1_upserts_per_s` | design point |
| FC-1 re-observations | 17,857 | records/s, byte-identical refreshes | E5 | these supply witnesses only (REQ-F2-02) | `H:fc1_reobserve_per_s` | design point |
| Cosmetic records through the block gate | 26,786 | records/s | E5 | the block-level change gate runs on CPU before the router | `H:cosmetic_records_per_s` | design point |
| Extraction-eligible docs | 6.10×10⁹ | docs/day, new + claim-projection-changed | E5 | the eligible population of the cap (X5-CR1) | `H:ke_eligible_per_day` | design point |
| Model-extracted docs (cap) | 7.64×10⁸ (8,846/s) | docs/day reaching a model | ruling G1 B8 on E5 | the cap binds; routing chooses which docs | `H:ke_docs_per_day`, `H:stage_ke_extract_per_s` | design point |
| Tokens per extracted doc | 988 | tokens (768 focus + uncached prefix + output) | E5 | focus windows and prefix caching set GPU cost | `H:ke_tokens_per_extract` | design point |
| Extraction GPU | 4,242 GPU-h/day ≈ 176.7 mean GPUs | write pool EXT | E5 | the largest KE cost line; cascades put the model last | `H:ke_gpu_h_day`, `H:write_ext_mean` | design point |
| Extraction GPU cost | $1.57M/month | provisioned EXT, list (price book v2, GCP) | E5 | ≈ 13.6% of infrastructure (worksheet v4) | `H:cost_ke_gpu` | design point |
| Claim emissions | 157,927 | claim rows/s before dedup | E5 | group commit per source bucket | `H:stage_claim_emissions_per_s` | design point |
| Vendor rows | 2.00×10⁸ | rows/day | E5 | diff-first re-delivery; two lanes | `H:vendor_rows_per_day` | design point |
| Cap shares | core 0.40 · long tail 0.45 · reserve 0.15 | fractions of the model-extraction cap | E5 | the core share is never lent; the long tail absorbs catch-up (ADR-079 item 9) | `H:extract_core_share`, `H:extract_longtail_share`, `H:extract_backfill_reserve` | design point |
| Catch-up drain (core types) | 0.667 (reserve alone 2.67, rejected) | days of drain per day of F2 outage | E5 | ≤ 7 days for outages ≤ 10.5 days; a 9-day outage drains in ≈ 6 days (REQ-X11-09) | `H:ke_drain_days_per_outage_day`, `H:ke_drain_days_per_outage_day_reserve` | design point |
| Drain CPU, upper bound | 52,543 vCPU-h · $791.7 | per outage day, CPU extractors on Spot | E5 | CPU extractors are outside the GPU cap; the drain costs ≤ ≈ $7k of Spot CPU for 9 days (`73_X13` D6) | `H:ke_drain_cpu_vcpu_h_per_outage_day`, `H:ke_drain_cpu_usd_per_outage_day` | design point |
| Full re-extraction of P | 87.2 reserve · 21.8 campaign · 13.1 whole cap | days, P ≤ 1.00×10¹⁰ model-extracted docs (upper bound; F2 measures P) | E5 | a version change is admitted by scope (REQ-X11-10) | `H:ke_model_extracted_docs`, `H:ke_full_reextract_days_reserve`, `H:ke_full_reextract_days_campaign`, `H:ke_full_reextract_days_cap` | design point |
| Largest scope without a campaign | 3.44×10⁹ | docs, drained in ≤ 30 days on the reserve | E5 | the budget ledger's admission check (F2-F9) | `H:ke_reextract_scope_max_docs`, `H:ke_reextract_drain_max_days` | design point |
| Oracle demand from F2 | 20,000 of a 200,000 rating | timestamps/s (≈ 2,000 source buckets × 10 group commits/s) | E5 on E4 | REQ-F2-18's 20% bound has a denominator (ADR-079 item 14) | `H:ke_oracle_demand_f2`, `H:ke_oracle_rating_ts_s` | design point |

`30_F2` N5 sized extraction at 6,583 GPU-h/day (≈ 274 GPUs) before focus windows; worksheet v4 carries 4,242 (`H:ke_gpu_h_day`, unchanged since v3) after ADR-025 §5. Claim emissions rose from B2's 1.00×10⁵/s to 1.58×10⁵/s once markup and wrapper claims were counted (CF-102; ADR-021; ADR-025 §5). Core types use ≈ 40% of the cap, with a 15% backfill reserve (`30_F2` D2, PROPOSED). The drain and re-extraction rows are worksheet v4 lines (`71_X11` D6; `73_X13` §3, family "KE catch-up drain and re-extraction"; O5-ke-data-11). The arithmetic is worst case with no coalescing: a core backlog of D × 0.40 × `H:ke_docs_per_day` drains at 0.60 × `H:ke_docs_per_day` per day, so 0.67 D days. The rest of the backlog becomes coverage debt, the least valuable work by D2's own ordering.

### §VII.2.4 Interfaces / API

**Core entities.**
- **Assertion set:** one extractor run's claims, evidence, mentions, retractions and completeness, idempotent on `artifact_key`.
- **Extraction work item:** `item_key = H(doc_key, generation, template@v)` with class, priority, deadline and GPU estimate.
- **Delivery:** a finalised vendor delivery with a manifest of partitions, counts, checksums, positions and licence.
- **Licence policy:** `license_ref@v` compiled to a per-claim `license_class`.

**Produced** (§III.15): CT-174 `AssertionSet` (→ KE commit, F4, F6); CT-175 task-template registry; CT-176 wrapper profile (extends CT-114); CT-177 delivery manifest and acceptance; CT-178 licence policy record (→ F5, H5, K3, E5); CT-179 work item and budget ledger (→ E3 scheduler, I4 ledger); CT-180 extraction telemetry (→ F6, K1, K2). F2 writes CT-167 and CT-168 and authors CT-173.

**Consumed:** CT-068 FC-1 (F2 owns the consumer: generation order, in-band `withdraw`, `RESYNC_REQUIRED`; ADR-031); CT-074 observations (vendor, partner feeds, `agent_job`); D1 blocks, span locators and template clusters (CT-114); D2 `sd_items` and identifier mentions; CT-016 reservations charged to `ke_construction/<class>` (INV-6); CT-071 deny set; CT-166 registry, validated at write.

### §VII.2.5 Data model

- **Assertion set** (CT-174): `artifact_key = H(definition digest, ordered input ids)`; `source_key` (web `url_key`, host-template `(host_key, block class)`, vendor `(vendor, dataset, record_key)`, feed, or job); `generation`; `scope` with **input coverage** (the block hashes or partitions read in full); `completeness ∈ {complete, partial(reason)}`; mentions, claims, evidence, retractions with their covering block, and drop counts.
- **Work item** (CT-179): idempotent on `item_key`; a newer generation supersedes an unstarted older one.
- **Delivery** (CT-177): kind ∈ {snapshot, incremental, correction, retraction, revocation}; `position` (a sequence, never a time); partitions with `declared_complete`, counts and checksums; records keyed by `record_key` with `record_version` and `row_hash`.
- **Partitioning and retention.** Assertion sets commit by source bucket; rejected deliveries keep their bytes; vendor raw bytes follow `H:vendor_raw_bytes`. Logical rows are CT-167/CT-168; the physical home is the KE tables of §VII.1.5.

### §VII.2.6 High-level design

1. **Order and gate.** Apply an FC-1 record only if its generation exceeds the last applied one; `withdraw` withdraws claims by `source_key`.
2. **Usage gate.** Read the observation's `UsagePreference` (CT-337) through the K3 mapping `usage_pref_mapping` (ADR-050 item 3). An observation that reserves AI use (`ai-use=n`, `Content-Signal ai-input=no`, an express TDM reservation) produces no claims, and the first such observation retracts that lineage's claims. The gate runs before the change gate, because a preference can change while the bytes do not.
3. **Change gate.** Byte-identical: reuse artifacts. Relevant blocks unchanged: evidence-only rows. Otherwise continue.
4. **Free extractors.** Identifier rules, structured-data mapping (host-template scope), citation metadata and active wrappers run on CPU for eligible classes.
5. **Route.** A CPU residual-value score decides whether a work item enters the budgeted queue.
6. **Model extraction.** A task template, a focus window, a prefix-cached prompt, constrained JSON at temperature 0, outputs persisted.
7. **Verify.** Grounding, derivability, type and registry, sensitivity, subject rule and injection checks; calibrated extraction confidence.
8. **Commit.** Build the assertion set with coverage-proof retractions and group-commit it into the KE at one `ts_c`.
9. **Vendor path.** Accept the delivery in one transaction, diff by `row_hash`, map through `mapping@v`, then the live lane (L2) or a bulk base build.

```
 FC-1 record ─▶ [order/idempotency] ─▶ [usage gate] ─▶ [change gate] ─▶ [CPU extractors] ─▶ [router] ─▶ [LLM via CT-016]
                                        │ no claims    │ unchanged: evidence only                       │
                                                        ▼                                                ▼
 vendor Delivery ─▶ [accept: verify, 1 txn] ─▶ [diff row_hash] ─▶ [mapping@v] ─▶ [verifier] ─▶ [AssertionSet]
                                                    │ bulk: base build                         │
                                                    ▼                                          ▼
                                              promotion (§III.7)                 group commit ─▶ F3 · F4 · F6
```

```mermaid
flowchart TD
  FC1[FC-1 record] --> UG[order, then usage gate on CT-337]
  UG -->|AI use reserved| NC[no claims; lineage retracted]
  UG --> G[change gate]
  G -->|unchanged| EV[evidence-only rows]
  G --> CPU[identifier, markup, wrapper extractors]
  CPU --> RT[residual-value router]
  RT --> LLM[grounded LLM via CT-016]
  LLM --> V[CPU verifier]
  CPU --> V
  VD[vendor delivery] --> ACC[acceptance in one transaction]
  ACC --> DIFF[diff by row_hash]
  DIFF --> MAP[mapping at version]
  MAP --> V
  V --> AS[assertion set]
  AS --> GC[group commit at one ts]
  GC --> F3[F3 resolution]
  GC --> F4[F4 truth]
```

### §VII.2.7 Deep dives

**DD-1 A cost-ordered cascade under a GPU-second budget** (`30_F2` D1, D2; ADR-025; ADR-060). *Discharges:* REQ-F2-01, REQ-F2-03, REQ-F2-04. *Invariants:* INV-24, INV-6, INV-7. Identifiers, citation metadata and markup cost almost nothing; active wrappers follow (synthesised rules, class C-rules, ADR-060 item 2); the model runs last, only on documents whose residual value per GPU-second clears the class threshold (`score = Σ w_type · demand · P(fact present) · (1 − covered)`, < 0.5 ms per record, with a 2% exploration quota). The B8 cap is administered as a GPU-second budget with per-class quotas and a 15% backfill reserve, and D2 sets per-type coverage targets with precision floors (markup and identifier 0.98, wrapper 0.95, LLM 0.90, tested in REQ-F6-27's form, ADR-024 item 2). Lane L8 runs from `t_fetch` (vendor `t_accept`) to the first KE commit of the claim (ADR-059). *Chose* the cascade; *switch when* measured wrapper coverage (REQ-F2-24) falls far below the 0.5 placeholder, which moves budget toward the model path at the stated cost.

**DD-2 Grounded, constrained extraction** (`30_F2` D5, D11). *Discharges:* REQ-F2-09, REQ-F2-10, REQ-F2-11, REQ-F2-12, REQ-F2-13, REQ-F2-14. *Invariants:* INV-76, INV-2, INV-131, INV-193. Templates pin a closed predicate enum and a JSON schema; focus windows (≤ 1,024 tokens, mean 768) record input coverage; prompts put the shared prefix first for caching; outputs are persisted, so replays read them instead of re-generating. A CPU verifier drops any value without a verbatim quote it can locate or a deterministic normalisation from it. The extractor has no tools, network or memory, and hidden text is excluded. No page whose usage preference reserves AI use reaches an extractor: the usage gate runs first (ADR-050 item 3; REQ-X2-63, §XII.3.2; INV-193), and F2 loses coverage on reserving sites, which K1 measures. *Chose* grounding plus persistence; *switch when* never for grounding; inferential facts become derived predicates rather than ungrounded values (RK-112).

**DD-3 Assertion sets and coverage-proof retraction** (`30_F2` D6; ADR-031). *Discharges:* REQ-F2-15, REQ-F2-16, REQ-F2-17, REQ-F2-18. *Invariants:* INV-77, INV-13, INV-15, INV-16. An assertion set is the unit of commit, idempotent on `artifact_key` and ordered by generation per (`source_key`, extractor family). D6 allows a retraction only with a proof: (ii) the covering block is gone and its region was covered, or (iii) the block was read in full and the claim was not re-asserted. A `partial` set never retracts. Group commit per source bucket (≤ 100 ms or ≤ 5,000 sets) keeps oracle use ≈ 10% at the design point (`30_F2` D6): `H:ke_oracle_demand_f2` = 2×10⁴ of `H:ke_oracle_rating_ts_s` = 2×10⁵ timestamps/s. The 2×10⁵ figure is the oracle's *rating* (10× under the E4 single-machine figure in `14_B3` N6), not a capacity measured for it; demand is counted per plane in §VII.5.3 (`71_X11` D9; ADR-079 item 14). *Chose* proof-carrying retraction; *switch when* never: absence without coverage is unknown (INV-15).

**DD-4 Vendor deliveries, licences and two lanes** (`30_F2` D8, D9, D10; ADR-031). *Discharges:* REQ-F2-21, REQ-F2-22, REQ-F2-23, REQ-F2-25, REQ-F2-26, REQ-F2-27, REQ-F2-28, REQ-F2-29. *Invariants:* INV-78, INV-79, INV-1, INV-3. Every connector normalises to finalised deliveries accepted in one short transaction after count, checksum and schema checks. Absence retracts only for partitions declared complete that pass the shrink guard (σ = 5%). Licence policies compile to a 2-byte `license_class` on every claim, enforced at read time by F5 and H5; term end becomes a `vendor_withdrawal` with a purge duty. Onboarding goes profile → reviewed mapping → shadow → F6 audit → bulk base and promotion; incremental deliveries use the live lane L2 (p99 ≤ 15 min from `t_accept`, PROPOSED), and a bulk load never moves L8(vendor) p99 (ADR-059). *Chose* manifest-based acceptance; *switch when* a source offers explicit delete operations (table share with change data), which then map one-to-one.

### §VII.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Cascade: rules → wrappers → grounded LLM** (chosen) | most confident facts come from markup and templates; the model is last | measured shares move the budget split | ADR-025, ADR-060 |
| LLM on every eligible doc | ≈ 10× the GPU line | never under the B8 cap | ADR-025 item 3 |
| Fixed 10% sample | wastes budget on low-value docs | — | — |
| Trained DOM classifier | training is out of scope | never (HD-9) | ADR-060 |
| LLM-synthesised extractors | merged into wrapper induction (synthesised rules) | — | — |
| Zero-shot NER + rules | no qualified relations | a `news_event` option | — |
| Delivery modes: file drop, table share, API cursor, stream, marketplace revision | all normalise to one Delivery contract | — | ADR-031 |
| Extraction base = processed docs (B2 v1) | runs models on unchanged content | — | ADR-025 item 1 (CF-100) |

### §VII.2.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Model emits a few-shot example's value | verifier `ungrounded` drop rate per template | drop; above 2%, re-pin the template and rotate examples | INV-76 | F2-F1 |
| Prompt-injected page | injection-flag counter per host | hidden blocks excluded; nothing commits | INV-76 | F2-F2 |
| Template drift | wrapper shadow agreement below threshold | deactivate the predicate rule; LLM fallback; re-induce; withdraw by `profile@v` | INV-5, INV-2 | F2-F3 |
| Focus window skips the team block | lint: retraction without a covering block | coverage-proof rule; a partial set never retracts | INV-77, INV-15 | F2-F4 |
| Snapshot with 40% of rows declared complete | shrink guard (−60%) | hold `pending_confirmation`; apply upserts only; alert | INV-78 | F2-F5 |
| Write pool down 2 h | queue depth; L8 alarms per class | CPU extractors continue; deadline-ordered drain | INV-6, INV-8 | F2-F8 |
| Model upgrade storm | budget ledger forecast; admission check against `H:ke_reextract_scope_max_docs` | dual-run a slice; staged backfill under the reserve; per-bucket switch. A change whose scope exceeds 3.44×10⁹ docs without a declared campaign is refused by the budget ledger; a campaign lends the long-tail share, never the core share (REQ-X11-10; ADR-079 item 10) | INV-3, INV-2, INV-6 | F2-F9 |
| Licence term ends | registry event or `expires_at` | source-scoped `vendor_withdrawal`; re-render; purge duty | INV-4, INV-79 | F2-F10 |
| FC-1 consumer down past retention | cursor older than retention; `ke_drain_eta_days` | `RESYNC_REQUIRED`: rebuild from a snapshot that already excludes removals; then the value-ordered drain on the reserve plus the lent long-tail share. Bound: core types current ≤ 0.67 days per outage day, so ≤ 7 days after the resync starts for a 9-day outage (REQ-X11-09; ADR-079 item 9) | INV-4, INV-16, INV-6, INV-24 | F2-F11 |
| Bulk/live divergence | promotion validation diff | catch-up over `(c, now]` in record-version order | INV-13, INV-3 | F2-F13 |

### §VII.2.10 Evolution

- **v0** (S1, one host). In-process FC-1 consumer; identifier rules, structured-data mapping and citation metadata; vendor file drops with manifests and the shrink guard (GC-4 synthetic deliveries); grounded small-model extraction through CT-016 on company pages; assertion sets and coverage-proof retraction from day one; the basis gate: no person claims from `bootstrap:*` (REQ-K3-14, §XII.3). v0 measures the shares of REQ-F2-24.
- **Design point.** Router and per-class quotas; company, person and news-event templates; licence classes enforced; L8 measured. C1 adds wrapper induction with drift shadowing and marketplace connectors; C2 tenant custom templates; C3 opt-in tenant-scope extraction over tenant-private corpora (`keExtraction: on`): F2 runs its templates on tenant documents, claims carry scope `tenant:<team_id>`, and the assertion sets commit into tenant KE partitions, never shared ones (SC-031, §XI.3; REQ-X9-17; ADR-077 item 6). There are no credential-holding tenant connectors at C3 (ADR-077 item 1). `agent_job` write-back uses the same assertion-set protocol, and an `agent_job` claim whose evidence includes a private document never enters shared KE (`69_X9` §1.7 DD1 channel 9).
- **100×.** More buckets and a longer group-commit window; the cascade order, grounding and coverage-proof rules do not change.
- **Deliberately not built:** trained extractors (HD-9); an LLM on every page (cost); query-time extraction inside the KE (a read-path product, §IX.5).

### §VII.2.11 Observability & evaluation

- **Metrics** (CT-180, per extractor@v × predicate × source class × cluster × day): yield, grounding rate, drop reasons, claim churn, retraction rate, input coverage, GPU-seconds by class against quota, prefix-cache hit rate, shrink-guard holds, quarantined mappings, commit batch latency; catch-up `ke_drain_backlog_docs{core, other}`, `ke_drain_eta_days`, `extract_reserve_use` and `ke_coverage_debt_docs` (`71_X11` D6).
- **SLIs:** lane L8 (web and vendor) and vendor live L2 (§III.5; ADR-059), reported per class and method; a bulk load is reported to promotion with no SLO.
- **Gate:** template, profile, mapping and model changes pass K1 gate class K (ADR-065) with REQ-F2-30's per-predicate floors and worst-slice recall on a frozen slice owned by F6 (§VII.6).

### §VII.2.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F2-01 | S1 | budget ledger over any 24 h window → never exceeds the cap; reserve usage reported | det | L1, L7 | — |
| REQ-X11-09 | S1 | E4-FD-3 / F2-F11 after a 9-day outage → core-type backlog drained ≤ 7 days after the resync starts; fresh core-type L8 unchanged; the ledger never exceeds the cap | det | L4, L7 | F2-F11 |
| REQ-F2-02 | S1 | recrawl of an unchanged page → zero model calls, zero claim mutations | det | L1 | — |
| REQ-F2-03 | S1 | F6 dashboard → shows each target; a miss raises an alarm (INV-8) | agentic | L6 | — |
| REQ-F2-04 | S1 | lane L8 → mergeable histograms per lane (`14_B3` D3 rules) | det | L5, L7 | — |
| REQ-F2-05 | S1 | lint → no HTML parsing in F2; `mapping@v` on every markup claim | det | L0 | — |
| REQ-F2-06 | S1 | template content → ≤ 1 claim per (host, predicate, value) (INV-80) | det | L1 | — |
| REQ-F2-07 | S4 | gate log per `profile@v` → every activation follows a passed held-out gate | agentic | L6 | — |
| REQ-F2-08 | S4 | drill F2-F3 → passes | det | L3, L7 | F2-F3 |
| REQ-F2-09 | S1 | replay of a stored artifact → the same assertion set byte-for-byte, no model call | det | L1 | — |
| REQ-F2-10 | S1 | property test injecting ungrounded values → none commit (INV-76) | det | L1 | — |
| REQ-F2-11 | S1 | every assertion set → lists its input coverage | det | L1 | — |
| REQ-F2-12 | S1 | prefix cache-hit rate → reported; tenant-isolation test → passes | det | L4 | — |
| REQ-F2-13 | S1 | drill F2-F2 → passes | det | L1, L7 | F2-F2 |
| REQ-F2-14 | S1 | privacy lint on committed claims (with REQ-F1-23) → clean | det | L0 | — |
| REQ-F2-15 | S1 | duplicate and out-of-order delivery tests (INV-13, INV-16) → one applied set per generation | det | L3 | — |
| REQ-F2-16 | S1 | lint → no retraction without a covering block or partition; drill F2-F4 → passes | det | L0, L7 | F2-F4 |
| REQ-F2-17 | S1 | mid-backfill read → never both versions' claims active for one scope | det | L3 | — |
| REQ-X11-10 | S1 | F2-F9 → an over-scope change without a campaign is refused; a campaign never takes the core share | det | L1, L7 | F2-F9 |
| REQ-F2-18 | S1 | oracle utilisation telemetry → F2 ≤ 20% of `H:ke_oracle_rating_ts_s` | det | L7 | — |
| REQ-F2-19 | S1 | list-page fixture → inline subjects only | det | L1 | — |
| REQ-F2-20 | S1 | v0 mentions per claim → ≤ 0.5; identifier-position fixture → passes | det | L1 | — |
| REQ-F2-21 | S1 | corrupted drop → `rejected`, bytes kept, no claims emitted | det | L1 | GC-4 |
| REQ-F2-22 | S1 | drill F2-F5 (with FS-22) → passes | det | L1, L7 | GC-4, F2-F5 |
| REQ-F2-23 | S1 | revocation → values hidden on every KE read path within RM1 | det | L5 | GC-4 |
| REQ-F2-24 | S1 | v0 measurements → replace the E5 rows | agentic | L6 | — |
| REQ-F2-25 | S1 | forbidden-display fixture → never renders (INV-79) | det | L5 | — |
| REQ-F2-26 | S1 | drill F2-F10 → passes within RM1/RM2 | det | L4, L7 | F2-F10 |
| REQ-F2-27 | S1 | unchanged re-delivery → zero claim mutations | det | L1 | GC-4 |
| REQ-F2-28 | S1 | 10⁹-row onboarding load → live L2 p99 unmoved | det | L7 | — |
| REQ-F2-29 | S1 | activation log per `mapping@v` → each activation follows its audit | agentic | L6 | — |
| REQ-F2-30 | S1 | fixture regression on one predicate → release gate blocks it | det | L6 | — |

**Cross-Part REQ enforced in this section:** REQ-X2-63 (§XII.3.2), at its F2 enforcement point, from S1: an observation carrying `ai-use=n` yields zero claims and retracts its lineage's earlier claims; a byte-identical re-fetch that newly carries the reservation does the same (ADR-050 item 3; the REQ-K3-16 matrix row for F2).

**Part XIII walk REQs that exercise this section:** REQ-X1b-01 and REQ-X1b-08 (vendor row, page and withdrawal, §XIII.2), REQ-X1b-09 (L8, L9, L10 measured, §XIII.2), REQ-X1d-01 (the block-level change gate on every changed FC-1 upsert, §XIII.4), REQ-X1d-11 (walks as golden tests, §XIII.4).

**Hardening hook** (`61_X4` §5.5 row "F1–F5 KE"; §XV.3). *Day-one hook:* bitemporal tables, assertion sets and the KE commit at one timestamp. *Configured off at v0:* partition servers and replication. *Simulation proof (N ≥ 2):* two partitions with their own watermarks; schedule independence of construction effects (ADR-022). *Cashed in:* S8, S9.

### §VII.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **INFERRED** (E3 role description, CL-458, 2026-06-14): claims "with provenance, timestamp and confidence" from the crawl, vendors and APIs.
> - **INFERRED** (E3 role description, CL-477, 2025-11-05): partner data handed to engineering for "ingestion, schema mapping, QA, and ongoing freshness/quality SLAs".
> - **DOCUMENTED** (CL-476, as of 2026-11-29): request-time schema extraction in Contents and Websets enrichment formats.
> - **UNKNOWN** (CL-046, 2026-11-29): the ingest-time extractor mix, selection policy and delivery protocols.


## §VII.3 Entity resolution

### §VII.3.1 Problem & product contract

- **In scope.** Subject linkage (record linkage over identity profiles) and reference linking (entity linking with NIL) for every mention; identifier semantics; blocking; the scoring cascade; clustering, merges and splits; keyed minting; locks and review; the read-only Resolve API, the alias dictionary and entity-link rows (`31_F3`).
- **Out of scope.** Truth over the attributed claims (§VII.4); storage of memberships (§VII.1); query-time entity joins (§IX.5); identifier extraction from pages (§V.2).
- **Assumptions.** ≈ 1.2×10¹¹ mentions at the design point (`H:ke_mentions`); off-the-shelf models and fitted scalars only (HD-9; Q-38 "scalar fitting = tuning"); human review is a parameter, not a critical path.
- **Hard part.** Merging billions of records into one id per real thing without ever trusting a transitive bridge, while keeping every merge reversible and every id stable across replays.

It serves entity identity in the payload (§I.5), `canonicalEntityId` for Agent Monitors (§I.6.15), Websets dedup and imports (§I.6.6), and entity links on Search results (§I.6.10).

### §VII.3.2 Requirements

**Functional (top three first).**

- **REQ-F3-11 (MUST)** `stage: S1` Two established entities merge only under D5's rule [§VII.3.7] (no cannot-link and no contrary lock; τ_merge average linkage; ≥ 2 distinct CT-193 structural groups or one hard link; size guard; cooldown). A single-bridge nomination stays pending. *Acceptance:* the bridge fixture does not merge; the hard-link fixture does. *(text as amended by ADR-023 item 1; `59_X2` ke-internal §3.7)* *(source: `31_F3`; ADR-023)*
  - *Amended by ADR-023 item 1, profile rule (O4-fidelity-4):* an alias or domain enters an entity's matching features only with ≥ 2 distinct CT-193 structural groups or a strong key. Added acceptance: a single-group alias or domain fixture does not attach a later mention.
  - *Parameters (`31_F3` D5; O5-ke-data-4):* an entity is **established** when it has ≥ 1 subject mention; τ_merge sits one band above the type's attach threshold τ_T; the **size guard** sends a merge to review when the union would exceed the type's alarm size (persons 10⁴ mention signatures, PROPOSED) or either entity is in the top 10⁷ by exposure; the anti-flap **cooldown** is 30 days after an unmerge (PROPOSED) unless a new provenance group appears. CT-181 (`policy@v`) holds τ_merge, δ, the cooldown and the size guards per type.
- **REQ-F3-14 (MUST)** `stage: S1` Merges are one-hop redirect rows, and effective entity = `redirect*(membership)` at T. Chains are path-compressed and cycles refused inside the transaction. *Acceptance:* A→B then B→C leaves A→C; the concurrent-cycle test refuses one side. *(source: `31_F3`; ADR-022)*
- **REQ-F3-17 (MUST)** `stage: S1` Ids are minted put-if-absent with bits keyed on the mint key, and a replay or a rebuilt base mints the same ids. *Acceptance:* two builds of the same base give identical ids; the collision path is tested. *(source: `31_F3`; ADR-022)*
  - *Amended by ADR-022 item 2:* adds the `mod 62¹¹` encoding, the never-delete registry, replay as a no-op and the counter path.
- **REQ-F3-01 (MUST)** `stage: S1` Every mention is resolved by the subject-linkage or the reference-linking policy, selected by `role`, with outcomes `attach | mint | nil | pending`. Pending and NIL mentions contribute no claims to any statement, and neither counts as "different". *Acceptance:* a state-machine test; a lint finds no statement support from NIL mentions. *(source: `31_F3`)*
- **REQ-F3-02 (MUST)** `stage: S1` The registry declares for each identifier scheme `uniqueness`, `reuse`, `per_entity`, `authority` and the shared-host list, and match effects (hard link, cannot-link, strong or weak evidence) follow D2's table [§VII.3.7]. A scheme without them cannot be activated. *Acceptance:* a registry lint; the reused-domain fixture (F3-F3). *(source: `31_F3`)*
- **REQ-F3-03 (MUST)** `stage: S1` A transactional strong-key uniqueness index exists, and every mint and attach is conditional on it. *Acceptance:* two concurrent mints sharing an ORCID yield one entity. *(source: `31_F3`)*
- **REQ-F3-06 (MUST)** `stage: S1` Batch ER partitions comparisons, not blocks, driven by a block-size histogram. *Acceptance:* on the skew fixture, the maximum worker load is ≤ 2× the mean. *(source: `31_F3`)*
- **REQ-F3-07 (MUST)** `stage: S1` Scoring runs in the order rules → FS weights with TF → verifier → review, with three outcomes. Bands come from measured precision and the per-type cost ratios declared in `policy@v`. *Acceptance:* a policy lint; a band-precision report per type. *(source: `31_F3`; ADR-024)*
  - *Amended by ADR-024 item 3:* "Bands come from measured precision" → "Band thresholds come from fit-partition precision; activation gates read eval-partition precision".
  - *Decision rule (`31_F3` D4; O5-ke-data-13):* the attach threshold is τ_T = r/(1+r) for the type's cost ratio r = c(false merge)/c(false split) (persons 10 → 0.91; organisations 5 → 0.83; publications and places 3 → 0.75; PROPOSED).
- **REQ-F3-08 (MUST)** `stage: S1` No trained or fine-tuned matcher is used. FS parameters, TF tables and calibration maps are versioned scalar sets in `policy@v` (pending q_candidate 1). *Acceptance:* the model registry lists only off-the-shelf models for ER. *(source: `31_F3`)*
  - *Operator question ruled by ADR-060 item 2 (OQ-184), Accepted (Q-43(e); Q-45(d)); G2 took this default:* Fellegi–Sunter m/u scalars and TF tables are class C-stats configuration, not training; calibration maps are class C-policy.
- **REQ-F3-09 (MUST)** `stage: S1` Verifier inputs are typed profiles plus quoted spans, never raw HTML. The output is a constrained enum, decoded at temperature 0. Judgments are persisted, keyed by (profile digests, `prompt@v`, `model@v`), and budget is reserved before the call. *Acceptance:* a replay reproduces every decision without a model call. *(source: `31_F3`)*
- **REQ-F3-12 (MUST)** `stage: S1` Splits come from local re-clustering with hysteresis (τ_split < τ_merge, margin δ). More than 3 structural operations per entity per day raises an alarm and a review item. *Acceptance:* the flap fixture converges with at most one merge and one unmerge. *(source: `31_F3`)*
  - *Parameters (`31_F3` D5 item 4; O5-ke-data-4):* δ is the minimum improvement of the local correlation-clustering penalty that a split needs; it is a per-type `policy@v` value (CT-181), and the note states no default.
- **REQ-F3-13 (MUST)** `stage: S1` Every identity change is a decision row with a deterministic `decision_id`, and no-op re-evaluations write nothing. *Acceptance:* a duplicated work item produces one decision; an unchanged re-evaluation produces none. *(source: `31_F3`)*
- **REQ-F3-15 (MUST)** `stage: S1` A structural decision commits identity rows, F4's rebuilt statements and the revisions in one KE transaction at one `ts_c`, across buckets if needed. *Acceptance:* the FS-11 torn-merge property test at every `t_safe`. *(source: `31_F3`)*
- **REQ-F3-16 (MUST)** `stage: S1` Attaches are conditional only on the target's status version. Structural operations are conditional on the structure versions of every entity they read. *Acceptance:* 10³ concurrent attaches to one entity have zero conflicts; the concurrent-merge write-skew test is refused. *(source: `31_F3`)*
- **REQ-F3-18 (MUST)** `stage: S1` The survivor is the oldest-minted id unless a lock names another. Losers redirect and are never reused, and an unmerge makes the loser live again. *Acceptance:* the merge/unmerge round trip; the INV-9 reuse check. *(source: `31_F3`; ADR-022)*
- **REQ-F3-19 (MUST)** `stage: S1` A split keeps the original id with the sub-cluster holding the larger anchor weight, mints keyed ids for the others, emits `EntitySplit`, and creates no dual redirect. *Acceptance:* the split fixture. *(source: `31_F3`; ADR-022)*
- **REQ-F3-20 (MUST)** `stage: S1` Batch re-runs assign ids by plurality anchor weight with oldest-wins and report id moves. A promotion fails above the id-churn floor. *Acceptance:* a re-run with an unchanged policy gives zero id changes. *(source: `31_F3`)*
- **REQ-F3-21 (MUST)** `stage: S1` Policy changes and onboardings run as batch base → shadow → F6 gates → promotion. Catch-up re-resolves the mentions touched after the cut under the new policy. *Acceptance:* after the CAS, no mention carries a decision from the old policy made after the cut. *(source: `31_F3`)*
- **REQ-F3-22 (MUST)** `stage: S1` Withdrawal of identity evidence triggers a cohesion recompute and, if needed, re-clustering within L9's structural target. *Acceptance:* withdrawing the bridging source splits the fixture entity. *(source: `31_F3`)*
- **REQ-F3-24 (MUST)** `stage: S1` Acquisitions, renames, spin-offs and relocations are relations or statements, never identity merges, and identity predicates are absent from LLM task templates. *Acceptance:* in the acquisition fixture both ids stay live and a relation exists. *(source: `31_F3`)*
- **REQ-F3-25 (MUST)** `stage: S1` Human decisions are locks that every automatic path honours, batch included. A conflict opens a re-review and never overrides the lock. *Acceptance:* the lock fixture survives a full re-run. *(source: `31_F3`)*
- **REQ-F3-26 (MUST)** `stage: S1` The review queue is ordered by expected loss, and pending items past their TTL become NIL. The queue never blocks L9's automatic bands. *Acceptance:* a queue-saturation test leaves L9 automatic latencies unchanged. *(source: `31_F3`)*
- **REQ-F3-27 (MUST)** `stage: S1` Resolve is read-only at a bound K. It never mints or writes; it returns survivor ids, score, `match ∈ {yes, no, unclear}` and features; it applies the deny set and the tenant overlay; and it meets p99 ≤ 100 ms (PROPOSED). *Acceptance:* contract tests; a lint finds no write path. *(source: `31_F3`)*
- **REQ-F3-29 (MUST)** `stage: S1` Entity-link rows are emitted per `doc_key` at `K_n` with role and confidence, following D12.3 [§VII.3.4]. *Acceptance:* the release-view agreement test (14_B3 D9). *(source: `31_F3`)*
- **REQ-F3-30 (MUST)** `stage: S1` Identity change events (`EntityMinted`, `EntityMerged`, `EntityUnmerged`, `EntitySplit`, `EntityTypeCorrected`) are emitted on the KE change feed in `ts` order, keyed by `decision_id`. *Acceptance:* the I3 item-reconciliation test (DI-145). *(source: `31_F3`)*
- **REQ-F3-31 (MUST)** `stage: S1` An erased entity's do-not-resurrect keys block re-minting (pending q_candidate 4). *Acceptance:* a re-crawl of an erased person's profile creates no new id and serves nothing. *(source: `31_F3`; ADR-022)*
  - *Operator question ruled by ADR-053 item 4 (OQ-187), Accepted (Q-43(e); Q-45(d)); G2 took this default:* the keys are salted hashes under a per-region salt, used only to block a re-mint (INV-85), kept while the suppression is active and dropped on an administrative lift (REQ-K3-13, §XII.3).
- **REQ-F3-32 (MUST)** `stage: S1` Tenant-scope, `agent_job` and self-asserted evidence never alter shared memberships and never satisfy merge breadth for established entities on their own. *Acceptance:* the write-back abuse fixture and the `sameAs`-spam fixture. *(source: `31_F3`; ADR-023)*
- **REQ-F3-33 (MUST)** `stage: S1` Person resolution uses no contact-data features, applies the cost ratio 10, and never merges on name alone. *Acceptance:* the namesake fixture. *(source: `31_F3`)*
- **REQ-F3-34 (MUST)** `stage: S1` CT-F3-9 telemetry is emitted, and every policy change passes the per-slice frozen-cut gates of D14 [§VII.3.11]. *Acceptance:* a fixture regression in one type slice blocks promotion. *(source: `31_F3`)*
- **REQ-F3-35 (MUST, v0)** `stage: S1` v0 measures the NIL share, the uncertain-band share, the subject/reference split, mint, merge and split rates, and band precision on a stratified sample, and feeds them to B2. *Acceptance:* the measured values replace the E5 rows. *(source: `31_F3`; ADR-025)*

**Non-functional.**

- **REQ-F3-04 (MUST)** `stage: S1` Each core type has ≥ 3 unioned blocking routes, a per-key cap `B_max`, a per-mention cap `c_max`, and a stop-key list maintained from frequency statistics. *Acceptance:* no probe returns more than `B_max` postings; the skew fixture stays bounded. *(source: `31_F3`)*
- **REQ-F3-05 (MUST)** `stage: S1` Blocking pair completeness is reported per route and for the union, on audited labels and on leave-one-route-out silver positives, with the bias stated. *Acceptance:* the CT-F3-9 dashboard; an F6 gate. *(source: `31_F3`)*
- **REQ-F3-10 (MUST)** `stage: S1` Verifier volume stays ≤ 5% of work items and escalation ≤ 0.5% (PROPOSED), both reported per type. *Acceptance:* the budget ledger. *(source: `31_F3`)*
- **REQ-F3-23 (MUST)** `stage: S1` Lane L9 (mention committed → resolution committed) is measured per band, with PROPOSED targets: automatic p50 ≤ 30 s and p99 ≤ 5 min; verifier p99 ≤ 30 min; structural p99 ≤ 60 min. *Acceptance:* mergeable histograms per 14_B3 D3. *(source: `31_F3`; ADR-022, ADR-059)*
- **REQ-F3-28 (MUST)** `stage: S1` The alias dictionary (CT-D2-05) is published per KE cut with priors and ambiguity, from survivors only, with a hot tier of ≤ 10⁷ aliases per worker. *Acceptance:* the D2 dictionary-bump test; no merged id appears. *(source: `31_F3`; ADR-022)*
  - *Amended by ADR-022 item 5:* adds the shape, hot-tier admission, hourly additive deltas and the `dict_version` obligation.

| Non-functional REQ | Deep dive | Drill (§VII.3.9) | Metric (§VII.3.11) |
|---|---|---|---|
| REQ-F3-04 (≥ 3 routes, `B_max`, `c_max`) | §VII.3.7 DD-1 | F3-F2 | block-size histogram; candidates per mention |
| REQ-F3-05 (pair completeness) | §VII.3.7 DD-1 | F3-F2 | pair completeness per route and union |
| REQ-F3-10 (verifier ≤ 5%, escalation ≤ 0.5%) | §VII.3.7 DD-1 | F3-F12 | verifier share; escalation share |
| REQ-F3-23 (lane L9) | §VII.3.7 DD-3 | F3-F14 | L9 per band |
| REQ-F3-28 (alias hot tier ≤ 10⁷ per worker) | §VII.3.7 DD-4 | F3-F9 | dictionary size per tier; `dict_version` lag |

### §VII.3.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| Mentions | 1.20×10¹¹ | source-scoped mentions | E5 | entity-centric scoring; never all pairs | `H:ke_mentions` | design point |
| ER work items | 14,000 | items/s, mean | E5 | commutative attaches; group commit per mention bucket | `H:er_items_per_s` | design point |
| ER verifier | 14.0 | mean write-pool GPUs (stage `resolve`) | E5 | the model sees only the uncertain band | `H:write_resolve_mean` | design point |
| ER online CPU | 3 | CPU nodes (≥ one per failure domain) | E5 | ER is cheap; correctness is the risk | `H:er_cpu_nodes` | design point |
| Resolve calls | 2,000 | calls/s, mean, inside `ke_qps_total` | E5 | Resolve shares the KE fleet (ADR-030) | `H:ke_resolve_qps`, `H:ke_qps_total` | design point |
| All pairs avoided | 7.2×10²¹ · 4.5×10¹⁸ | mention pairs · entity pairs | E5 | blocking is mandatory | `31_F3` N15 | design point |
| Verifier on every pair | ≈ 3,400 | GPUs | E5 | rejected on cost | `31_F3` §1 | design point |
| Full re-run | ≈ 2×10⁴ vCPU-h (≈ 10 h on 2,000 vCPU) | per full ER base | E5 | policy changes are full re-runs, never patches | `31_F3` D9 | design point |
| Human review | ≈ 10⁴/day ≈ 1.2×10⁻⁵ of changed decisions | reviews | hypothetical | humans set locks, never sit on the path | `31_F3` D11 | design point |
| Merges · splits · unmerges | 200,000 · 20,000 · 2,000 | decisions/day | E5 (hypothetical until REQ-F3-35 measures) | splits at 10% of merges are routine work, not an exception path | `H:er_merges_per_day`, `H:er_splits_per_day`, `H:er_unmerges_per_day` | design point |
| Structural decisions | 2.57 | decisions/s (merges + splits + unmerges) | E5 (hypothetical) | each is a 2–3-participant 2PC at one ts; ≈ 0.5% of the commit oracle with F3's attaches (§VII.5.3) | `H:er_structural_per_s` | design point |
| Statement versions rebuilt by ER | 513.9 (1.6% of claim-lifecycle mutations) | versions/s (≈ 200 per structural decision) | E5 (hypothetical) | ER rebuilds are a small share of MVCC churn and the KE delta | `H:er_stmt_versions_per_s`, `H:er_stmt_version_share`, `H:er_stmt_versions_per_structural` | design point |

`31_F3` §1 assumed Resolve outside `ke_qps`; v2 folds it into `ke_qps_total` and the ER blocking index and profiles (+0.48 TB per replica) into `ke_hot_bytes` (CF-106; ADR-030 item 2). The ER-rate rows are worksheet v4 lines (`71_X11` D10; ADR-079 item 15; O5-ke-data-14). Merges and splits are placeholder rates and unmerges ≈ 1% of merges, so all three are labelled hypothetical; REQ-F3-35's v0 measurement (mint, merge and split rates) is the instrument that replaces them through an `assumptions.csv` change (REQ-B2-16).

### §VII.3.4 Interfaces / API

**Core entities.**
- **Identity profile:** per entity per version; names, identifiers with validity, domains with roles, geo, affiliations, each weighted by independent provenance groups. An alias or domain enters the profile's matching features only with ≥ 2 distinct CT-193 structural groups or a strong key (the profile rule, ADR-023 item 1); a single group's assertion is evidence, not a matching feature.
- **Decision:** `decision_id = H(kind, sorted inputs with read versions, policy@v, evidence digest)` for mint, attach, nil, pend, merge, unmerge, split, move, type correction, lock, unlock.
- **Redirect:** `(entity_id, status ∈ {live, merged_into(survivor), suppressed}, tx interval, decision_id)`, one hop and acyclic.
- **Lock:** a must-link or cannot-link set by a reviewer.

**Produced** (§III.15): CT-181 policy registry `policy@v`; CT-182 identifier-scheme semantics; CT-183 identity tables (membership, mention state, redirect, decision, lock, strong-key index); CT-184 identity change events on the KE change feed (→ I3, Agent Monitors, H5, the renderer, the alias builder, G5); CT-185 Resolve API (internal, read-only; an F5 plan shape); CT-186 alias dictionary (= CT-119; → D2, H1); CT-187 entity-link rows (→ G5 release view, H5); CT-188 review queue and locks; CT-189 ER telemetry; CT-190 resolution work item.

**Consumed:** CT-168 mentions and CT-167 claims; CT-193 structural copy groups from F4 (breadth unit, ADR-023 item 1); CT-199 `SplitHint`; CT-016 for the verifier role; CT-071 deny set and do-not-resurrect keys.

**Resolve** (CT-185) binds `K = t_safe(B_exact)` or a pinned K, never mints, and returns survivor ids with score, `match ∈ {yes, no, unclear}`, features and the policy version. Entity-link rows (D12.3) carry `(doc_key, entity_id, role, confidence, ke_cut)` per `K_n`, with the role vocabulary `represents | primary_subject | mentions` (ADR-027 item 1).

### §VII.3.5 Data model

- **Profiles** (`er_profile`): derived and rebuildable, ≈ 600 B each, on NVMe with a RAM cache.
- **Blocking index:** `block_key = H64(route, normalised key) → postings`, with per-key frequency for stop keys; entity postings in RAM, pending and NIL mention postings on NVMe; sharded by key and replicated to KE replicas (counted in `H:ke_hot_bytes`).
- **Membership and mention state:** F1's membership row plus `er_mention_state ∈ {attached, pending(reason, ttl), nil}`.
- **Redirects:** ≈ 12 GB over five years, held on the KE routers (ADR-028 (d)).
- **Decisions:** structural decisions keep full rows forever; attach, mint and nil keep full rows 30 days, then compact. No-op re-evaluations write nothing.
- **Strong-key index, locks, match edges and tombstones:** the strong-key index is transactional; do-not-resurrect keys are hashed and K3-governed.
- **Effective entity** of a mention at T is `redirect*(membership(mention).entity_id)` at T.

### §VII.3.6 High-level design

1. **Trigger.** A new mention, a changed identity digest, a withdrawn evidence row, a lock or a type fix creates a work item keyed `H(mention_key, identity digest, policy@v)`.
2. **Route by role.** Subject mentions go to record linkage; reference mentions to entity linking with NIL.
3. **Block.** A union of typed routes returns ≤ 50 candidates.
4. **Score.** Rules → Fellegi–Sunter with TF → the verifier role on the uncertain band → review or pending.
5. **Decide.** Attach, nil or pend commit commutatively; mints are conditional on the strong-key index; merges, splits and moves re-cluster the component and commit identity rows, F4's rebuild and the revisions in one KE transaction.
6. **Publish.** CT-184 events, the alias dictionary per KE cut, entity-link rows per `K_n`; side lanes maintain profiles, reconcile touched components, and run the weekly batch base through F6 gates and promotion.

```
 CT-174 commits ─▶ triggers ─▶ route (subject | reference) ─▶ blocking (≤ 50 candidates)
                                                                  │
            rules ─▶ Fellegi–Sunter + TF ─▶ verifier role (uncertain band) ─▶ review | pending ─▶ NIL
                                                                  │
   attach/nil/pend (commutative) │ mint (strong-key CAS) │ merge/split/move ─▶ ONE KE tx (identity + F4 rebuild + revisions)
                                                                  │
          CT-184 events · alias dictionary per KE cut · entity-link rows per K_n · weekly base ─▶ F6 gate ─▶ promotion
```

```mermaid
flowchart TD
  T[triggers from assertion sets] --> R{role}
  R -->|subject| B[blocking routes]
  R -->|reference| B
  B --> S0[rules and locks]
  S0 --> S1[Fellegi-Sunter with TF]
  S1 --> S2[verifier role on uncertain band]
  S2 --> S3[review or pending]
  S1 --> D[decision]
  S2 --> D
  S3 --> D
  D -->|attach, nil, pend| C[commutative commit]
  D -->|mint| M[strong-key CAS and keyed id]
  D -->|merge, split| X[one KE transaction with F4 rebuild]
  X --> E[identity events and alias dictionary]
  C --> E
```

### §VII.3.7 Deep dives

**DD-1 Identifier semantics, blocking and a cost-ordered scoring cascade** (`31_F3` D2, D3, D4; ADR-024 item 3). *Discharges:* REQ-F3-02, REQ-F3-04, REQ-F3-05, REQ-F3-07, REQ-F3-10. *Invariants:* INV-81, INV-82, INV-103. D2's table in the registry declares per scheme whether a shared value is a hard link, a cannot-link, strong or weak evidence (domains, phones and tickers are reusable; platforms are shared hosts). Blocking is a union of ≥ 3 typed routes per type with stop keys (`B_max` 1,000 online, 10⁴ batch) and ≤ 50 candidates per mention, and its recall is measured on its own. Scoring is rules, then Fellegi–Sunter with TF (≈ 300 EM-fitted scalars per type), then an off-the-shelf verifier role on the uncertain 5% of subject mentions, then review. Band thresholds come from fit-partition precision and a per-type cost ratio r = c(false merge)/c(false split), with the expected-cost boundary τ_T = r/(1+r): attach when P(match) ≥ τ_T (`31_F3` D4; person r = 10 → τ ≈ 0.91; organisation 5 → 0.83; publication and place 3 → 0.75); gates read eval-partition precision. FS m/u scalars and TF tables are class C-stats configuration, not training (ADR-060 item 2), and G1 B8 binds only bulk extraction, so the escalation band (≤ 0.5% of items) may use a larger off-the-shelf model through the gateway (ADR-060 item 6). *Chose* the cascade; *switch when* G2 overrules ADR-060, then hand-set rule weights at the cost `31_F3` states.

**DD-2 No transitive trust, and merges as one-hop redirects** (`31_F3` D5, D6, D7; ADR-022 items 1–2; ADR-023 item 1). *Discharges:* REQ-F3-11, REQ-F3-12, REQ-F3-13, REQ-F3-14, REQ-F3-15, REQ-F3-17, REQ-F3-18, REQ-F3-19. *Invariants:* INV-81, INV-86, INV-9, INV-11, INV-82. D5's rule merges two established entities only with no cannot-link or contrary lock, average linkage ≥ τ_merge, ≥ 2 distinct CT-193 structural groups or one hard link, the size guard and a cooldown; a lone bridge stays pending. The same breadth unit gates the profile: an alias or domain becomes a matching feature only with ≥ 2 distinct CT-193 groups or a strong key (ADR-023 item 1), so one aggregator page cannot make a wrong domain attach later mentions. A merge writes one redirect row plus the survivor's rebuilt statements and two revisions in one KE transaction at one `ts_c` (two-phase across buckets); an unmerge closes the redirect and the old id lives again. Ids are keyed (base62 of a hash of the namespace, sorted anchor mention keys and epoch), so replays and rebuilt bases mint the same ids; the oldest-minted id survives. *Chose* entity-centric assignment with an explicit merge rule; *switch when* never to connected components: one edge would join two clusters.

**DD-3 Incremental ER with scoped schedule independence** (`31_F3` D8, D9; ADR-022 items 3–4; ADR-059). *Discharges:* REQ-F3-16, REQ-F3-20, REQ-F3-21, REQ-F3-22, REQ-F3-23. *Invariants:* INV-13, INV-16, INV-3, INV-12. Attaches are conditional only on the target's status version, so 10³ concurrent attaches to a hub never conflict; structural operations are conditional on every structure version they read. Divergence from batch is bounded: touched components are reconciled, any component that accumulates k = 5 decisions is re-clustered, a full base runs weekly, and F6 gates the incremental-vs-batch disagreement at ≤ 0.5% of mentions (PROPOSED; ADR-022 item 3 (iii)). Schedule independence therefore holds for effects and at base promotion, not between promotions (CF-105). Lane L9 runs from the trigger's `t_ke_commit` to the resolving decision (`attach`, `mint`, `nil`; `pending` is not an end). *Chose* incremental with a weekly base; *switch when* 10× mentions stretch the re-run, then a fortnightly per-type base.

**DD-4 Read-side identity, real-world change and safety** (`31_F3` D10, D11, D12, D13; ADR-022 item 5). *Discharges:* REQ-F3-24, REQ-F3-25, REQ-F3-27, REQ-F3-28, REQ-F3-31, REQ-F3-32, REQ-F3-33. *Invariants:* INV-84, INV-83, INV-85, INV-87, INV-147. Acquisitions, renames, spin-offs and relocations are relations with valid time, never merges. Locks dominate every automatic path, batch included. Resolve and the alias dictionary are read-only and built from survivors at a KE cut, so a read path never mints. Tenant, `agent_job` and self-asserted evidence never satisfy merge breadth on their own; persons never merge on name alone and use no contact features; erased entities leave hashed do-not-resurrect keys. *Chose* a read-only Resolve; *switch when* never to mint on read: it would let a request create identity.

### §VII.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Entity-centric assignment + merge rule + local greedy re-clustering** (chosen) | resists bridges; incremental; reversible through decisions | — | ADR-022, ADR-023 |
| Transitive closure (connected components) | one edge joins two clusters; irreversible | never | — |
| Correlation clustering (global) | NP-hard globally | used only as the local re-clustering objective | — |
| Markov clustering | batch only | an option for the batch lane (X3) | — |
| Fine-tuned matchers | training is out of scope | never (HD-9) | ADR-060 |
| Zero-shot LLM on every pair | ≈ 3,400 GPUs | never at this scale | — |
| Batch-only ER | hours to days of freshness | — | — |
| Single owner per component | re-partitions on every merge | if commutative attaches stop sufficing | — |
| Random id bits | ids not reproducible across replays | — | ADR-022 (CF-104) |

### §VII.3.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| An aggregator page links two people | cluster-size jump; birth-year conflict; bridge count | unmerge in one KE transaction; cannot-link lock after review; `EntityUnmerged` | INV-9, INV-81 | F3-F1 |
| Skewed block (common name, 10⁷) | block-size histogram; stragglers | stop key; composite key; split comparisons | bounded cost | F3-F2 |
| Expired domain re-registered | name and simhash shift on a shared domain | close the old validity; unmerge | INV-7, INV-81 | F3-F3 |
| "Acquired by" emitted as `same_as` | template lint; merge-rate spike | unmerge; relation with valid time | INV-87 | F3-F5 |
| Torn merge across KE projections | property test at every `t_safe` | one `ts_c`; validation at t | INV-11, INV-3 | F3-F7 |
| Id churn on a re-run | id-move count in the diff | the gate rejects the base | INV-9 | F3-F9 |
| Erased person re-crawled | tombstone match count | attach to the suppressed entity | INV-4, INV-85 | F3-F10 |
| Identity hijack via `sameAs` | low-trust-only merge nominations | breadth rule refuses; host flagged | INV-81 | F3-F11 |
| Verifier injection or drift | verifier vs FS disagreement | structural operations need FS; pin and roll back `model@v` | INV-82 | F3-F12 |
| Vendor parent column mapped as identity | diff merge count over the gate | reject the base; quarantine the mapping | INV-3 | F3-F13 |
| Hot-entity contention | OCC conflict rate | commutative attach on the status version | liveness | F3-F14 |
| Redirect cycle | acyclicity check | conditional commit retries one; cycle refused | INV-86 | F3-F15 |

### §VII.3.10 Evolution

- **v0** (S1, one host, 10⁴ entities). Same tables and decision log; an in-process blocking map; rules plus FS with EM over the v0 corpus; the verifier role optional and off; inline component re-clustering; a nightly base; review as a CLI over the queue, with prominent-person review from C0 (ADR-063 §5); Resolve serves Websets dedup. v0 measures REQ-F3-35's rates.
- **Design point.** Sharded blocking and profile KE projections; online, verifier, structural and bulk lanes; weekly bases with promotion; L9 measured; Resolve replicated to read regions; locks and the review queue.
- **100×.** More index shards, a stricter `c_max`, a shrinking verifier band as FS bands are refined, and a fortnightly per-type base. The decision model, redirect indirection, keyed ids, the merge rule and locks do not change.
- **C3 tenant scope** (SC-031, §XI.3; REQ-X9-17; ADR-077 item 6; `69_X9` §1.7 DD3). With `keExtraction: on`, F3 resolves a tenant corpus's mentions in tenant scope. A tenant mention attaches to a public entity only as a tenant overlay link, or mints a tenant-scoped id (`ent_t…`). It never changes a shared membership, never mints a shared id and never counts toward merge breadth (`31_F3` tenancy rule). Overlay links and tenant ids live in tenant KE partitions (§VII.5.5), and another team's tenant-scoped id answers as an unknown id. Resolve applies the overlay as REQ-F3-27 states.
- **Deliberately not built:** trained matchers (HD-9); global correlation clustering (cost); humans on the automatic path (≈ 10⁻⁵ capacity); minting on read (INV-84).

### §VII.3.11 Observability & evaluation

- **Metrics** (CT-189, per type × policy × route × band × source class): pair completeness per route and union, candidates per mention, band shares, NIL and pending rates with age, mint, merge and split rates, flaps, id churn, incremental-vs-batch disagreement, verifier and escalation shares, OCC conflicts, Resolve p99 (≤ 100 ms, PROPOSED).
- **SLIs:** lane L9 per band (§III.5; ADR-059).
- **Gate:** every ER policy activation passes K1 gate class K (ADR-065) with D14's per-slice frozen-cut gates, including NIL rate, pair completeness and id churn so NIL cannot buy precision, and REQ-F6-18's paired diffs (§VII.6).

### §VII.3.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F3-01 | S1 | state-machine test → passes; lint → no statement support from NIL mentions | det | L1, L0 | — |
| REQ-F3-02 | S1 | registry lint; reused-domain fixture (F3-F3) → pass | det | L0, L1 | F3-F3 |
| REQ-F3-03 | S1 | two concurrent mints sharing an ORCID → one entity | det | L3 | — |
| REQ-F3-04 | S1 | probes → never more than `B_max` postings; skew fixture → bounded | det | L1 | F3-F2 |
| REQ-F3-05 | S1 | CT-189 dashboard; F6 gate → pair completeness reported and gated | agentic | L6 | — |
| REQ-F3-06 | S1 | skew fixture → maximum worker load ≤ 2× the mean | det | L4 | F3-F2 |
| REQ-F3-07 | S1 | policy lint; band-precision report per type → pass | det + agentic | L0, L6 | — |
| REQ-F3-08 | S1 | model registry → only off-the-shelf models for ER | det | L0 | — |
| REQ-F3-09 | S1 | replay → every decision reproduced without a model call | det | L3 | — |
| REQ-F3-10 | S1 | budget ledger → verifier and escalation shares within bounds | det | L7 | — |
| REQ-F3-11 | S1 | bridge fixture → no merge; hard-link fixture → merge | det | L1 | — |
| REQ-F3-12 | S1 | flap fixture → converges with at most one merge and one unmerge | det | L1 | F3-F6 |
| REQ-F3-13 | S1 | duplicated work item → one decision; unchanged re-evaluation → none | det | L3 | — |
| REQ-F3-14 | S1 | A→B then B→C → A→C; concurrent-cycle test → one side refused | det | L1, L3 | F3-F15 |
| REQ-F3-15 | S1 | FS-11 torn-merge property test at every `t_safe` → passes | det | L3 | F3-F7 |
| REQ-F3-16 | S1 | 10³ concurrent attaches to one entity → zero conflicts; concurrent-merge write-skew → refused | det | L3 | F3-F14 |
| REQ-F3-17 | S1 | two builds of one base → identical ids; collision path → tested | det | L3 | — |
| REQ-F3-18 | S1 | merge/unmerge round trip; INV-9 reuse check → pass | det | L1 | — |
| REQ-F3-19 | S1 | split fixture → passes | det | L1 | — |
| REQ-F3-20 | S1 | re-run with an unchanged policy → zero id changes | det | L4 | F3-F9 |
| REQ-F3-21 | S1 | after the CAS → no mention carries an old-policy decision made after the cut | det | L3 | — |
| REQ-F3-22 | S1 | withdrawing the bridging source → the fixture entity splits | det | L3 | — |
| REQ-F3-23 | S1 | lane L9 → mergeable histograms per `14_B3` D3 | det | L5, L7 | — |
| REQ-F3-24 | S1 | acquisition fixture → both ids live; a relation exists | det | L1 | F3-F5 |
| REQ-F3-25 | S1 | lock fixture → survives a full re-run | det | L3 | — |
| REQ-F3-26 | S1 | queue-saturation test → L9 automatic latencies unchanged | det | L7 | — |
| REQ-F3-27 | S1 | contract tests → pass; lint → no write path | det | L2, L0 | — |
| REQ-F3-28 | S1 | D2 dictionary-bump test → no merged id appears | det | L2 | — |
| REQ-F3-29 | S1 | release-view agreement test (`14_B3` D9) → passes | det | L5 | — |
| REQ-F3-30 | S1 | I3 item-reconciliation test (DI-145) → passes | det | L2 | — |
| REQ-F3-31 | S1 | re-crawl of an erased person's profile → no new id; nothing served | det | L1 | F3-F10 |
| REQ-F3-32 | S1 | write-back abuse fixture; `sameAs`-spam fixture → no shared-identity change | det | L1 | F3-F11 |
| REQ-F3-33 | S1 | namesake fixture → no merge | det | L1 | — |
| REQ-F3-34 | S1 | fixture regression in one type slice → promotion blocked | det | L6 | — |
| REQ-F3-35 | S1 | v0 measurements → replace the E5 rows | agentic | L6 | — |

**Part XIII walk REQs that exercise this section:** REQ-X1b-01 (one entity from two sources, §XIII.2), REQ-X1b-07 (one entity-link role vocabulary, §XIII.2), REQ-X1b-09 (L9 measured, §XIII.2), REQ-X1-06 (identity vocabulary, §XIII.6).

**Hardening hook** (`61_X4` §5.5 row "F1–F5 KE"; §XV.3). *Day-one hook:* decisions as data, keyed ids and one-ts structural commits. *Configured off at v0:* partition servers, sharded blocking and replication. *Simulation proof (N ≥ 2):* ER schedule independence for effects and at promotion (ADR-022 item 3) across two partitions. *Cashed in:* S8, S9.

### §VII.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **INFERRED** (E3 role description, CL-479, 2026-06-14): ER "across billions of records (blocking, pairwise scoring, clustering)" into canonical people, companies, places and publications.
> - **DISCLOSED** (CL-481, E1 post 2026-01-22): "an ingestion pipeline optimized for entity matching" for company search.
> - **DOCUMENTED** (CL-480, as of 2026-11-29): Websets imports resolve URLs to entity data, and duplicates between imports and discovery are handled automatically.
> - **UNKNOWN** (CL-046, 2026-11-29): blocking keys, matcher, clustering, id policy and review process.


## §VII.4 Truth discovery

### §VII.4.1 Problem & product contract

- **In scope.** Deciding, per slot `(entity, predicate@v, separator key)`, which values are accepted, disputed or unknown over independent witnesses: copy groups, source trust, typed fusion policies, temporal truth, status thresholds, explanations, the freshness sidecar, re-runs and the erratum rule (`32_F4`; ADR-051 §2).
- **Out of scope.** Extraction confidence (§VII.2), identity (§VII.3), query-time three-valued evaluation (§VII.5), and payload rendering, which follows ADR-029 at the surfaces (§I.5, §VIII.5, §IX.5).
- **Assumptions.** ≈ 2×10¹¹ slots behind 3×10¹¹ statements (`32_F4` N2; `H:ke_statements`); contested and disputed shares are E5 placeholders (10% and 1% of slots) until v0 measures them (REQ-F4-31).
- **Hard part.** Separating copies from independent agreement and staleness from change, so that five hundred syndicated pages count once and a stale directory never outvotes a move.

It serves the truth status, confidence and dispute rendering of the entity payload (§I.5) and Answer's handling of conflicting sources (§I.6.4).

### §VII.4.2 Requirements

**Functional (top three first).**

- **REQ-F4-01 (MUST)** `stage: S1` Truth is computed per slot `(effective entity, predicate@v, separator key)` over provenance groups. A group contributes at most one vote per value. *Acceptance:* a fixture with 500 copies of one page yields one group in the explanation. *(source: `32_F4`; ADR-023)*
- **REQ-F4-02 (MUST)** `stage: S1` Every statement version is a pure function of its slot inputs at one snapshot plus `policy@v`, `trust@v`, `dep@v`, `groups@g` and `calibrator@v`. A re-evaluation with an unchanged input digest writes nothing. *Acceptance:* a replay of a day's work items produces byte-identical statements and zero new versions. *(source: `32_F4`)*
- **REQ-F4-17 (MUST)** `stage: S1` `accepted` requires ≥ 1 active, displayable, unsuppressed support. *Acceptance:* a licence-limited-only statement is not accepted. *(source: `32_F4`; ADR-023)*
- **REQ-F4-03 (MUST)** `stage: S1` Structural copy groups cover the same `source_key`, host-template keys, D3 near-duplicate clusters (keyed by origin), host family and declared lineage. They are computed without reading truth outputs. *Acceptance:* a dependency lint shows CT-F4-3 builds read no CT-F1-5 or CT-F4-2 data. *(source: `32_F4`; ADR-023)*
- **REQ-F4-04 (SHOULD, C1)** `stage: S4` A statistical dependence layer runs on publisher pairs with ≥ 50 shared contestable slots, counting only exact, non-trivial shared values, and is applied as a bounded discount (I ≥ 0.2). It uses the previous cycle's truth and trust. *Acceptance:* the numeric-similarity fixture raises no dependence; the shared-rare-false fixture does. *(source: `32_F4`)*
- **REQ-F4-05 (MUST)** `stage: S1` The combined contribution of unestablished groups to one value is capped at κ × the median established-group contribution for the predicate family. *Acceptance:* 1,000 fresh-host claims never exceed one median group's weight. *(source: `32_F4`)*
  - *Values (`32_F4` D2 layer (iii); O5-ke-data-5):* κ = 1 (PROPOSED), so unestablished groups together weigh at most one median established group. A group is **established** when its trust key has ≥ 50 contestable claims and is ≥ 30 days old. This breadth cap κ is unrelated to the inter-annotator agreement κ of §VII.6.
- **REQ-F4-06 (MUST)** `stage: S1` Source trust uses hierarchical keys with back-off at < 5 contestable claims. Fusion uses the 10% lower bound of a Beta posterior. *Acceptance:* a source with 2 correct claims carries less weight than one with 2,000 claims at 95% accuracy. *(source: `32_F4`)*
- **REQ-F4-07 (MUST)** `stage: S1` Only claims in contestable slots (≥ 2 independent groups, or an authority or audit label) update trust statistics. *Acceptance:* a source that is the only voice on 10⁶ slots keeps its prior. *(source: `32_F4`)*
- **REQ-F4-08 (MUST)** `stage: S1` Extraction confidence and source accuracy are separate factors combined as `A* = e·a_lcb + (1−e)·q`. Extraction failures do not lower source trust. *Acceptance:* a schema review; a fixture where an extractor bug lowers e but leaves `a_lcb` unchanged. *(source: `32_F4`)*
- **REQ-F4-09 (MUST)** `stage: S1` Trust versions are produced by a weekly anchored batch EM (≤ 5 rounds) plus gated daily deltas, and activate by fenced CAS. *Acceptance:* an activation without F6 gate approval is refused. *(source: `32_F4`)*
- **REQ-F4-10 (MUST)** `stage: S1` Each predicate family binds one policy kind from CT-F4-1 (`accu_vote`, `multi_truth`, `temporal_state`, `numeric`, `authority_first`, `per_source`, `series_facet`, `derived`). *Acceptance:* registry activation refuses a predicate without a policy; a rating predicate is never disputed across sources. *(source: `32_F4`)*
  - *Binding notes (`32_F4` D4, §7; O5-ke-data-2):* `authority_first` applies only to registry-issued scopes (legal name, registry id, incorporation date, officers in a registry, DOI metadata). An entity's own site is an ordinary first-party provenance group whose weight comes from its trust row, not an authority. Opening hours are a `single_at_valid_time` slot under `temporal_state` (the worked decision in §VII.4.7).
- **REQ-F4-11 (MUST)** `stage: S1` `multi_truth` counts an omission as evidence only from a source that is scope-complete for the predicate on that entity. *Acceptance:* the "no funding" fixture stays unknown (with REQ-F1-03). *(source: `32_F4`)*
- **REQ-F4-12 (MUST)** `stage: S1` `series_facet` never splices two sources into one series and keeps the alternative facets queryable. *Acceptance:* a two-vendor series fixture returns one preferred facet plus alternatives. *(source: `32_F4`)*
- **REQ-F4-13 (MUST)** `stage: S1` Temporal decisions use effective witness times (witness minus the source's lag p50), require an established group or an authority for a new value, and close old intervals only with before/after bounds and `bound_basis`. *Acceptance:* the relocation fixture closes the interval with `INFERRED_TRANSITION` and no exact date. *(source: `32_F4`; ADR-023)*
- **REQ-F4-14 (MUST)** `stage: S1` `t_pub` is a witness time only at D2 confidence ≥ medium and only if ≤ `t_fetch`. *Acceptance:* the future-date fixture clamps to `t_fetch`. *(source: `32_F4`)*
- **REQ-F4-15 (MUST)** `stage: S1` Currency is computed at read as `P × exp(−λ_p · (now − held_through))` from a daily freshness sidecar. Re-witnesses and elapsed time write no statement versions and bump no `rev`. *Acceptance:* a 30-day re-crawl series of an unchanged page yields zero statement versions; F5 returns `unknown(stale)` once `P_now < τ_p`. *(source: `32_F4`; ADR-023)*
  - *Amended by ADR-023 item 2:* a read at `K` uses the newest sidecar base ≤ `K.ts`; bases are retained ≥ KE base retention; re-observations that trigger no claim extraction are source-level witnesses.
  - *Qualified form (ADR-073 (c); O4-consistency-2):* "Re-witnesses" means new re-observation witnesses of an unchanged value.
- **REQ-F4-18 (MUST)** `stage: S1` Precision back-off accepts the common coarsening when finer values conflict. *Acceptance:* two disagreeing days in the same year yield an accepted year and a disputed day. *(source: `32_F4`)*
- **REQ-F4-19 (MUST)** `stage: S1` Statements carry `fragile`. At read time a fragile statement with any suppressed support reads `unknown(support_removed)`. *Acceptance:* the remove-then-read matrix row for a single-source fact. *(source: `32_F4`)*
- **REQ-F4-20 (MUST)** `stage: S1` Rank semantics: preferred is accepted and current; normal is historical or alternative; deprecated means judged erroneous (P ≤ 0.05 with authority or ≥ 2 established contradictions), retained and never returned by default. *Acceptance:* a historical CEO is normal with a closed interval, not deprecated. *(source: `32_F4`; ADR-029)*
- **REQ-F4-21 (MUST)** `stage: S1` `truth_probability` is exposed only for calibrated slices (≥ 500 labels, ECE ≤ 0.05) and is null otherwise. *Acceptance:* the reliability-diagram gate; an uncalibrated slice returns null. *(source: `32_F4`; ADR-024)*
  - *Amended by ADR-024 item 1:* "(≥ 500 labels, ECE ≤ 0.05)" → REQ-F6-20's form (5 equal-mass bins or slope/intercept, ≥ 500 eval labels).
- **REQ-F4-22 (SHOULD)** `stage: S1` In `compat`, a disputed single-valued property renders only if it leans (P ≥ 0.6, margin ≥ 0.2). `extended` carries `disputes[]` (pending `q_candidate` 2). *Acceptance:* the 0.5/0.45 fixture is omitted in `compat` and listed in `extended`. *(source: `32_F4`)*
  - *Operator question ruled by ADR-029 items 2–3 (OQ-199), Accepted (Q-43(e); Q-45(d)); G2 took this default:* the leaning rule is adopted as the working default for every surface; the entity page shows a non-leaning dispute as a "reported values differ" block.
- **REQ-F4-23 (MUST)** `stage: S1` Every statement version records `explanation_ref` naming all input versions. Contested slots materialise the explanation; others are re-derivable through `Explain`. *Acceptance:* a CI property test that materialised equals re-derived; the INV-5 lineage audit ≥ 99.9%. *(source: `32_F4`)*
- **REQ-F4-24 (MUST)** `stage: S1` Citations list at most one representative per independent group (the D3 origin for clusters), only licence-displayable supports, and a collapsed-member count. *Acceptance:* a copy is never cited where its origin is citable. *(source: `32_F4`; ADR-023, ADR-027, ADR-029)*
- **REQ-F4-26 (MUST)** `stage: S1` F3 structural transactions call the in-transaction rebuild (a slot-state union deduplicated by group). *Acceptance:* the FS-11 torn-merge test at every `t_safe`; a merge of two entities sharing one host counts that host once. *(source: `32_F4`)*
- **REQ-F4-29 (MUST)** `stage: S1` `agent_job` claims join the groups of the pages they cite and add no vote. Without resolvable citations they cannot exceed unknown. Derived statements are excluded. *Acceptance:* the write-back echo fixture leaves probability unchanged. *(source: `32_F4`)*
- **REQ-F4-31 (MUST)** `stage: S1` v0 measures the contested, disputed and flip rates, the lag distributions per source class, and calibration per predicate family on a stratified sample, and folds them into B2 rows. *Acceptance:* the v0 report lists each proposed `truth_*` assumption with a measured value and an interval. *(source: `32_F4`; ADR-025)*
- **REQ-X2-64 (MUST)** `stage: S1` — built with truth discovery (S1-D, `61_X4` §5.2). F4's erratum rule applies only under triggers (i)–(iii). An in-place change on a time-varying predicate with no signal stays a transition. *Acceptance:* the REQ-X1d-02 fixture, plus an officer-change fixture. *(source: `59_X2`, was REQ-X2-RC-06, `removal-compliance`)*

**Non-functional.**

- **REQ-F4-16 (MUST)** `stage: S1` Status thresholds are `τ_p = r_p/(1+r_p)` with a margin ≥ 0.15, hysteresis of 0.05 and ≤ 3 flips per slot per day. *Acceptance:* the alternating-source fixture holds status after 3 flips and enqueues review. *(source: `32_F4`)*
- **REQ-F4-25 (MUST)** `stage: S1` Online evaluation commits statements, slot state and explanation in one KE transaction, conditional on the slot's input versions. Lane L10 targets p50 ≤ 5 s and p99 ≤ 60 s (PROPOSED). *Acceptance:* the torn-read property test; L10 histograms in K2. *(source: `32_F4`; ADR-023, ADR-059)*
- **REQ-F4-27 (MUST)** `stage: S1` Activation of a new trust, dependence or groups version re-evaluates only slots whose stored margin is below the maximal score shift, in a rate-limited backfill lane. *Acceptance:* a large-vendor trust drop re-evaluates ≤ 5% of touched slots in the fixture, and the online L10 p99 holds. *(source: `32_F4`)*
  - *Qualified form (ADR-073 (b); O4-consistency-2):* the "rate-limited backfill lane" is a rate-limited re-evaluation backfill path, not a registered freshness lane.
- **REQ-F4-28 (MUST)** `stage: S1` Policy changes run as staged full bases with a reconcile set and a diff gate (> 0.1% of accepted statements changed → review). FC-2 re-renders are paced at ≤ 1× the normal revision rate. *Acceptance:* the tolerance-bug fixture is rejected at the gate; the activation is atomic at `ts_b`. *(source: `32_F4`)*
- **REQ-F4-30 (SHOULD)** `stage: S1` F4 emits `SplitHint`, `MappingHint` and `RecrawlRequest{ke_source_staleness | ke_conflict}` (≤ 10⁷/day). *Acceptance:* the two-people-merged fixture produces a `SplitHint`; the request cap holds. *(source: `32_F4`)*

| Non-functional REQ | Deep dive | Drill (§VII.4.9) | Metric (§VII.4.11) |
|---|---|---|---|
| REQ-F4-16 (thresholds, hysteresis, ≤ 3 flips/day) | §VII.4.7 DD-3 | F4-F12 | flip rate per slot; status shares |
| REQ-F4-25 (lane L10) | §VII.4.7 DD-4 | F4-F7 | L10 histograms |
| REQ-F4-27 (rate-limited margin backfill) | §VII.4.7 DD-4 | F4-F7 | backfill queue depth; slots re-evaluated |
| REQ-F4-28 (diff gate > 0.1%; paced re-renders) | §VII.4.7 DD-4 | F4-F8 | per-family diff share; FC-2 re-render rate |
| REQ-F4-30 (hints; ≤ 10⁷ recrawls/day) | §VII.4.7 DD-2 | F4-F5 | hint and `RecrawlRequest` rates |

### §VII.4.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| KE statements | 3.00×10¹¹ | entity-side facts | E5 | statements are versioned outputs of slot evaluation | `H:ke_statements` | design point |
| Slots | ≈ 2×10¹¹ | slots (1.5 statements each) | E5 | the slot is the unit of work and of idempotency | `32_F4` N2 | design point |
| Slot evaluations | ≈ 7×10⁴/s mean, ≈ 2.1×10⁵/s peak | slot work items | E5 | online evaluation fits three CPU nodes | `32_F4` §1 | design point |
| Truth CPU nodes | 3 | nodes | E5 | truth is cheap; downstream churn is the cost | `H:truth_cpu_nodes` | design point |
| ER + truth + evaluation compute | $43.0k/month | list (price book v2, GCP) | E5 | KE batch lines are ≈ 0.4% of infrastructure | `H:cost_ke_batch` | design point |
| Full re-evaluation | ≈ 5.6×10³ vCPU-h (≈ 2.8 h on 2,000 vCPU) | per full base | E5 | policy changes are staged bases, not live patches | `32_F4` §1 | design point |
| Re-render amplification | ρ = 0.5% → ≈ 5×10⁸ entities ≈ 17 days of revision flow | entities | E5 | diff gates and paced re-renders | `32_F4` D9 | design point |
| Re-verification demand | ≤ 10⁷/day (≈ 116/s) | `RecrawlRequest`s | E5 | ≈ 0.1% of fetch attempts; C2 admits by value | `32_F4` D12 | design point |

Worksheet v4 imports the truth lines only as `H:truth_cpu_nodes` inside `H:cost_ke_batch`; the slot and trust detail rows of `32_F4` §1 were not imported (`62_X5` §1.3; ADR-025 §5).

### §VII.4.4 Interfaces / API

**Core entities.**
- **Slot state:** per slot, group summaries (≤ 256 groups, tail summarised), margin and input versions.
- **Copy group:** a structural group id resolved by lineage, D3 cluster origin, host template, host family or `source_key`.
- **Trust row:** a hierarchical key with a Beta posterior, its 10% lower bound, lag and `established`.
- **Explanation:** every input version, the decision and the candidates.

**Produced** (§III.15): CT-191 truth-policy registry; CT-192 source registry and trust table `trust@v`; CT-193 structural copy groups `groups@g` (also consumed by F3); CT-194 statistical dependence `dep@v` (F4 only); CT-195 statement build API (`evaluate(slots, at snapshot)`, idempotent on the input digest; called by the F2 commit path, F3 structural transactions and the F5 base builder); CT-196 explanation record and `Explain`; CT-197 freshness sidecar; CT-198 truth telemetry; CT-199 `SplitHint` and `MappingHint`; CT-200 truth work item. F4 writes CT-170 statements and CT-171 revisions.

**Consumed:** CT-167 claims and CT-183 identity tables (attribution through redirects); D3 cluster feed (CT-D3-02/03); CT-178 licence flags; CT-071 deny set; CT-211 labels (fit partition only) for anchors and calibrators; CT-086 `RecrawlRequest` (produced with reasons `ke_source_staleness` and `ke_conflict`).

### §VII.4.5 Data model

- **Slot state** (`ke_slot_state`): derived, rebuildable, clustered with statements by entity bucket; ≈ 40 B per slot on average (`32_F4` §4.1).
- **Statement fields F4 adds** to CT-170: `fragile`, `margin`, `bound_basis ∈ {STATED, SOURCE_DATED, INFERRED_TRANSITION, UNKNOWN}` (ADR-023 item 3), `truth_probability` quantised or null, `decision_rule`.
- **Trust and dependence tables:** keyed by `(level, source class, publisher or dataset, predicate family, predicate)` and by publisher pair; versioned `trust@v`, `dep@v`.
- **Explanations:** materialised for contested slots (≈ 10%), re-derived otherwise; the two are equal.
- **Freshness sidecar** (CT-197): `(statement_key, held_through_day, witness_groups_last_30d)`, rebuilt daily as part of KE base promotion, outside statement MVCC (ADR-023 item 2).
- **Retention:** statement versions follow §VII.1.5; sidecar bases are retained at least as long as KE bases.

### §VII.4.6 High-level design

1. **Trigger.** Assertion-set commits, F3 attaches and structural transactions, D3 cluster changes, suppression withdrawals and trust or policy activations create slot work items keyed `H(slot_key, input version vector)`.
2. **Attribute.** Claims ⋈ memberships ⋈ redirect* at snapshot `ts_r`.
3. **Group.** Resolve structural copy groups and build group summaries.
4. **Fuse.** Apply the predicate family's policy with lower-bound trust, extraction confidence, dependence discounts and the breadth cap.
5. **Decide.** Calibrate, then set status, rank and probability with thresholds, margin, hysteresis, precision back-off and the fragile bit.
6. **Write if changed.** Statement versions, slot state and contested explanations in one KE transaction, conditional on the slot's input versions; no-ops write nothing.
7. **Batch lanes.** Weekly trust EM and dependence detection, each gated and activated by CAS; margin-filtered backfills; full re-evaluation bases with a reconcile set; the daily sidecar.

```
 triggers (F2 commits · F3 attaches/structural tx · D3 clusters · withdrawals · activations)
      │
 [attribute: claim ⋈ membership ⋈ redirect* at ts_r] ─▶ [group: CT-193] ─▶ [policy(predicate)]
      │                                                     trust@v · dep@v · breadth cap · calibrator@v
      ▼
 [status · rank · probability · fragile] ─▶ write-if-changed in ONE KE tx ─▶ KE projections (L6) ─▶ FC-2 (L7)
      │
 side outputs: telemetry · SplitHint→F3 · MappingHint→F2 · RecrawlRequest→C2
 batch: weekly trust EM ─▶ F6 gate ─▶ CAS · dependence ─▶ gate · staged base + reconcile set ─▶ diff gate ─▶ promotion
```

```mermaid
flowchart TD
  TR[slot work items] --> AT[attribute through memberships and redirects]
  AT --> GR[structural copy groups]
  GR --> PO[typed fusion policy]
  TRU[trust at version] --> PO
  DEP[dependence discount] --> PO
  PO --> ST[status, rank, probability, fragile]
  ST --> WR[write if changed in one KE transaction]
  WR --> PR[KE projections]
  WR --> FC2[FC-2 revisions]
  ST --> HI[hints and recrawl requests]
  EM[weekly trust EM] --> GT[F6 gate]
  GT --> TRU
```

### §VII.4.7 Deep dives

**DD-1 Slots over independent witnesses, as a pure function** (`32_F4` D1, D2; ADR-023 item 1). *Discharges:* REQ-F4-01, REQ-F4-02, REQ-F4-03, REQ-F4-04, REQ-F4-05, REQ-F4-29. *Invariants:* INV-88, INV-89, INV-94, INV-2. Every statement version is a pure function of slot inputs at one cut plus `policy@v`, `trust@v`, `dep@v`, `groups@g` and `calibrator@v`. Copies are found in three layers: (i) truth-independent structural groups, which F3 also uses as its breadth unit; (ii) a weekly shared-rare-false-value dependence test on publisher pairs with ≥ 50 shared contestable slots, applied as a bounded discount; (iii) a breadth cap on unestablished sources. `agent_job` write-back joins the groups of the pages it cites and adds no vote. *Chose* structural groups first; *switch when* never to all-pairs copy detection, which is open at billions of sources.

**DD-2 Bounded, hierarchical trust and typed policies** (`32_F4` D3, D4, D12). *Discharges:* REQ-F4-06, REQ-F4-07, REQ-F4-08, REQ-F4-09, REQ-F4-10, REQ-F4-11, REQ-F4-12, REQ-F4-30. *Invariants:* INV-93, INV-73, INV-12. Trust keys back off from publisher × predicate to family, publisher and source class when a key has < 5 contestable claims, and fusion uses the 10% lower bound of a Beta posterior, so a source with three claims never dominates. Only contestable slots update trust, and extraction failures never lower source trust (`A = e·a_lcb + (1−e)·q`). Policies are typed per predicate family: `accu_vote`, `multi_truth`, `temporal_state`, `numeric`, `authority_first`, `per_source`, `series_facet`. F4 also emits `SplitHint`, `MappingHint` and re-verification demand. Per-source accuracy posteriors are class C-stats configuration, not training (ADR-060 item 2). *Chose* anchored weekly batch EM plus gated daily deltas; *switch when* G2 overrules ADR-060, then anchored counting.

**DD-3 Temporal truth, status and what readers see** (`32_F4` D5, D6, D7; ADR-023 items 2–3; ADR-029; ADR-051 §2). *Discharges:* REQ-F4-13, REQ-F4-14, REQ-F4-15, REQ-F4-16, REQ-F4-17, REQ-F4-18, REQ-F4-19, REQ-F4-20, REQ-F4-21, REQ-F4-22, REQ-F4-23, REQ-F4-24, REQ-X2-64. *Invariants:* INV-91, INV-92, INV-95, INV-90, INV-79. Witness times are shifted by each source's capture lag; a credible later value from an established group closes the old interval with an `INFERRED_TRANSITION` bound between witnesses, never a precise date. Currency is computed at read time, `P_now = P × exp(−λ_p · (now − held_through))`, from the daily sidecar, so re-witnessing writes no statement versions. Thresholds are `τ_p = r_p/(1+r_p)` (r = 4 default, 9 for person predicates) with margin ≥ 0.15, hysteresis 0.05 and ≤ 3 flips per day. `accepted` needs a displayable, unsuppressed support; a fragile statement with any suppressed support reads unknown. `compat` omits a disputed single-valued field unless it leans (P ≥ 0.6, margin ≥ 0.2; ADR-029). The erratum rule applies only under (i) an explicit correction signal, (ii) a time-invariant predicate or (iii) typo distance ≤ 2 characters; otherwise an in-place change stays a transition (ADR-051 §2). *Chose* omission over a coin flip in `compat`; *switch when* F6 measures field coverage losses that users reject (RK-131) and the operator rules otherwise.

**DD-4 Incremental by default, staged for policy** (`32_F4` D8, D9; ADR-059). *Discharges:* REQ-F4-25, REQ-F4-26, REQ-F4-27, REQ-F4-28. *Invariants:* INV-89, INV-11, INV-13, INV-3. Online evaluation commits statements, slot state and explanations in one KE transaction conditional on the slot's input versions. F3 structural transactions call an in-transaction rebuild that unions slot summaries deduplicated by group. A trust, dependence or groups activation re-evaluates only slots whose stored margin is below the maximal score shift; a policy change runs as a staged full base with a reconcile set, a diff gate (> 0.1% of accepted statements → review) and paced FC-2 re-renders. Lane L10 runs from the input's `t_ke_commit` to the statement's (p50 ≤ 5 s, p99 ≤ 60 s, PROPOSED). *Chose* online evaluation on versioned trust; *switch when* never to per-event online EM: it cannot name a trust version.

**Worked slot decision: a café's opening hours** (`32_F4` §7, fictional; O5-ke-data-2). *Inputs:* the café's own site (first-party wrapper, e = 0.97, lag p50 3 d), three directories that copy one listing vendor, the vendor's own delivery (declared lineage: the same vendor) and a food blog (LLM claim, e = 0.9, unestablished). *Groups:* six claims become three groups: G1 first-party, G2 the vendor plus its copies, G3 the blog. *Change:* the site states new hours from 2026-10-01 (`bound_basis = STATED`); G2 still shows the old hours (lag p90 ≈ 60 d); G3 shows the new ones. *Decision (`temporal_state`):* G1 is established, so the old interval closes at 2026-10-01 and G2's later witnesses are lag-explained; G3's vote is capped as unestablished. Calibrated P(new) = 0.91 against τ = 0.8: **accepted**, margin 0.6, `fragile = true` because G1 alone decides. *Removal:* if the café's site is suppressed, the fragile statement reads `unknown(support_removed)` and recomputes to unknown (only G2 stale and G3 unestablished remain). *Late vendor correction:* when the vendor delivers the new hours with `valid_from = 2026-10-01`, G2 and G3 agree, P = 0.82, accepted and no longer fragile; as-of reads before that delivery are unchanged.

### §VII.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Online evaluation on versioned trust + weekly batch EM + staged bases** (chosen) | seconds of freshness; pure function per version; explainable | — | ADR-023 |
| Majority vote | inflated by copies | v0 baseline only | — |
| Hub-authority iteration (Sums, TruthFinder) | whole graph, fixed rounds, weak explanations | comparison arm in F6 | — |
| Bayesian accuracy vote (ACCU) | base of `accu_vote` | — | — |
| Dependence discount (ACCUCOPY) | false positives on numeric values | bounded layer (ii) only | — |
| Two-sided Bayesian (LTM) | base of `multi_truth` | — | — |
| Per-event online EM | order-dependent; no trust version | never | — |
| Render the preferred value of a dispute in `compat` | a coin flip read as a fact | — | ADR-029 |
| A statement version per witness | the churn REQ-F1-13 forbids | — | ADR-023 item 2 |

### §VII.4.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| One wire story on 500 hosts | D3 cluster → one group; "+499 copies" in the explanation | none needed; layer (ii) and the breadth cap bound a missed paraphrase | INV-88 | F4-F1 |
| 1,000 fresh hosts assert an acquisition | F2 burst alarm; breadth-cap hits | quarantine as one unestablished group; review | INV-94 | F4-F2 |
| Copy detector false positives | layer-(ii) A/B accuracy slice | I ≥ 0.2 floor; the gate deactivates `dep@v` | INV-89 | F4-F3 |
| Directories lag a move by months | transition with stale witnesses; fact-age alarm | lag-adjusted effective times; `INFERRED_TRANSITION` | INV-91 | F4-F5 |
| Trust activation storm | backfill queue depth; L10 p99 | margin filter; rate-limited, staged by family | INV-89 | F4-F7 |
| Policy release mass-flips a family | per-family diff share at the gate | reject the base; the current base stays | INV-3 | F4-F8 |
| Fragile fact's site taken down | deny-set match ∩ fragile | read `unknown(support_removed)` at once; recompute within L10 | INV-4, INV-92 | F4-F11 |
| Flapping slot | flip counter > 3/day | hold status; review | INV-95 | F4-F12 |
| Calibration drift | reliability diagram on audits | null probability for the slice; refit | INV-8 | F4-F13 |
| Write-back echo | write-back claim in a cited group | no vote added | INV-88 | F4-F16 |

### §VII.4.10 Evolution

- **v0** (S1, one host). `authority_first`, `accu_vote` with fixed class priors (no EM), `per_source`, and the transition rule; structural groups limited to `source_key`, host template, exact D3 clusters and registrable domain; every explanation materialised; an OSS-style batch library as a comparison arm in F6. v0 measures REQ-F4-31's rates.
- **Design point (C0).** Anchored weekly EM with back-off; the breadth cap; `numeric` and `multi_truth`; calibrated probabilities where slices qualify; the in-transaction rebuild; staged bases; hints and re-verification demand. C1 adds the dependence layer (REQ-F4-04); C2–C3 add as-of explanations, Agent Monitors confidence, `series_facet` and tenant overlays.
- **100×.** Trust keys grow linearly and stay GB-scale; the dependence candidate cap binds, so more pairs fall back to the breadth cap; EM shuffles grow. The pure-function evaluation, slots and groups, three confidences and inferred bounds do not change.
- **Deliberately not built:** a learned trust model (HD-9); online EM (no trust version); all-pairs copy detection (open problem at this scale); LLM adjudication of disputes at C0 (disputes are surfaced, not guessed).

### §VII.4.11 Observability & evaluation

- **Metrics** (CT-198): contested, disputed and unknown shares; flip rate; calibration bins per predicate family; trust drift with and without audit support; breadth-cap hits; dependence activations; explanation equality checks; fact age; hint and recrawl rates; FC-2 re-render rate after activations.
- **SLIs:** lane L10 (§III.5; ADR-059); the fact chain L8 → (L9) → L10 → L6 (→ L7) is reported per lane, never summed as one quantile (ADR-059 §4).
- **Gate:** trust, dependence, groups and policy activations pass K1 gate class K (ADR-065) with F6's truth audits, the accept-rate rule and calibration exposure (REQ-F6-19, REQ-F6-20, REQ-F6-03; §VII.6).

### §VII.4.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F4-01 | S1 | 500 copies of one page → one group in the explanation | det | L1 | F4-F1 |
| REQ-F4-02 | S1 | replay of a day's work items → byte-identical statements, zero new versions | det | L3 | — |
| REQ-F4-03 | S1 | dependency lint → CT-193 builds read no CT-170 or CT-192 data | det | L0 | — |
| REQ-F4-04 | S4 | numeric-similarity fixture → no dependence; shared-rare-false fixture → dependence | det | L1 | F4-F3 |
| REQ-F4-05 | S1 | 1,000 fresh-host claims → never exceed one median group's weight | det | L1 | F4-F2 |
| REQ-F4-06 | S1 | 2 correct claims vs 2,000 at 95% → the small source weighs less | det | L1 | — |
| REQ-F4-07 | S1 | sole voice on 10⁶ slots → keeps its prior | det | L1 | — |
| REQ-F4-08 | S1 | schema review; extractor-bug fixture → e lowered, `a_lcb` unchanged | det | L1 | — |
| REQ-F4-09 | S1 | activation without F6 gate approval → refused | det | L3 | — |
| REQ-F4-10 | S1 | predicate without a policy → activation refused; rating predicate → never disputed across sources | det | L1 | — |
| REQ-F4-11 | S1 | "no funding" fixture (with REQ-F1-03) → stays unknown | det | L1 | — |
| REQ-F4-12 | S1 | two-vendor series fixture → one preferred facet plus alternatives | det | L1 | — |
| REQ-F4-13 | S1 | relocation fixture → interval closed with `INFERRED_TRANSITION`, no exact date | det | L1 | F4-F5 |
| REQ-F4-14 | S1 | future-date fixture → clamped to `t_fetch` | det | L1 | F4-F15 |
| REQ-F4-15 | S1 | 30-day re-crawl series of an unchanged page → zero statement versions; F5 → `unknown(stale)` once `P_now < τ_p` | det | L3 | — |
| REQ-F4-16 | S1 | alternating-source fixture → status held after 3 flips; review enqueued | det | L1 | F4-F12 |
| REQ-F4-17 | S1 | licence-limited-only statement → not accepted | det | L1 | — |
| REQ-F4-18 | S1 | two disagreeing days in one year → accepted year, disputed day | det | L1 | — |
| REQ-F4-19 | S1 | remove-then-read matrix row for a single-source fact → passes | det | L5 | F4-F11 |
| REQ-F4-20 | S1 | historical CEO → normal with a closed interval, not deprecated | det | L1 | — |
| REQ-F4-21 | S1 | reliability-diagram gate (REQ-F6-20 form) → passes; uncalibrated slice → null | det + agentic | L1, L6 | — |
| REQ-F4-22 | S1 | 0.5/0.45 fixture → omitted in `compat`, listed in `extended` | det | L2 | — |
| REQ-F4-23 | S1 | CI property test → materialised equals re-derived; INV-5 lineage audit ≥ 99.9% | det | L1, L6 | — |
| REQ-F4-24 | S1 | citation audit → a copy never cited where its origin is citable | det | L2 | — |
| REQ-F4-25 | S1 | torn-read property test → passes; L10 → histograms in K2 | det | L3, L7 | — |
| REQ-F4-26 | S1 | FS-11 torn-merge test at every `t_safe` → passes; merge of two entities sharing one host → host counted once | det | L3 | — |
| REQ-F4-27 | S1 | large-vendor trust drop → ≤ 5% of touched slots re-evaluated; online L10 p99 holds | det | L3 | F4-F7 |
| REQ-F4-28 | S1 | tolerance-bug fixture → rejected at the gate; activation atomic at `ts_b` | det | L6 | F4-F8 |
| REQ-F4-29 | S1 | write-back echo fixture → probability unchanged | det | L1 | F4-F16 |
| REQ-F4-30 | S1 | two-people-merged fixture → a `SplitHint`; request cap → holds | det | L4 | — |
| REQ-F4-31 | S1 | v0 report → each proposed `truth_*` assumption with a measured value and interval | agentic | L6 | — |
| REQ-X2-64 | S1 | REQ-X1d-02 fixture; officer-change fixture → erratum only under (i)–(iii) | det | L5 | — |

**Part XIII walk REQs that exercise this section:** REQ-X1b-06 (KE statement items honour REQ-F4-24, §XIII.2), REQ-X1b-09 (L10 measured, §XIII.2), REQ-X1d-02 (the erratum rule, §XIII.4), REQ-X1d-08 (value-correction intake → an F4 review item, §XIII.4).

**Hardening hook** (`61_X4` §5.5 row "F1–F5 KE"; §XV.3). *Day-one hook:* statement versions as a pure function of versioned inputs, committed at one timestamp. *Configured off at v0:* partition servers and replication. *Simulation proof (N ≥ 2):* truth schedule independence across two partitions (ADR-022 item 3, which covers truth tables per `32_F4` D8). *Cashed in:* S8, S9.

### §VII.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **INFERRED** (E3 role description, CL-491, 2026-06-14): truth discovery that "weighs source reliability, recency and corroboration"; a graph "eventually consistent by design".
> - **DOCUMENTED** (CL-492 and CL-591, as of 2026-11-30): the Agent may return `null` when evidence does not support a field; `cannot_verify` is kept distinct from `absent`.
> - **UNKNOWN** (CL-046, 2026-11-29): the fusion algorithm, copy handling, trust store and dispute exposure.


## §VII.5 KE serving and query planning

### §VII.5.1 Problem & product contract

- **In scope.** The KE query engine: the KQ plan IR and the registry-bound grounder, three-valued semantics, co-located entity partitions, alias and geo servers, the commit service and watermarks, read-at-t from base plus delta, the read binding `K = (ts, D)`, measure-first planning, the graph layout, bulk loads and promotion, the KE cursor, view shapes per Q-13 type, live stores, and the warm tier for `product` (`33_F5`; ADR-028; ADR-030).
- **Out of scope.** The entity-page renderer (§VIII.5, CT-378), the `entities[]` join and hydration in serving (§IX.5), query classification and routing (§II.4, §IX.1), and every wire field (§I.5, §I.6).
- **Assumptions.** 3,000 KE queries/s plus 2,000 Resolve calls/s mean at the design point (`H:ke_qps_total`); RAM-tier nodes as priced in Appendix H; the public KE surface is the Agent Monitors shape at C2 (Q-38).
- **Hard part.** Answering typed multi-hop questions exactly at one consistent timestamp, in milliseconds, while live updates and billion-row loads stream in and hubs have millions of edges.

It serves `entities[]` and entity joins on Search (§I.6.1), Contents by entity id (§I.6.2), vertical and Library surfacing (§I.6.10), Websets enumeration (§I.6.6) and Agent Monitors (§I.6.15).

### §VII.5.2 Requirements

**Functional (top three first).**

- **REQ-F5-05 (MUST)** `stage: S1` Every plan binds exactly one KE version `K = (ts, D)`: `K_R` for Search-family callers, `t_safe` over the plan's exact scope for KE-native callers, or the cursor's pin. Every exact operator reads at that ts. *Acceptance:* the trace audit shows one K per plan; a mixed-K plan fails the type check. *(source: `33_F5`; ADR-028)*
- **REQ-F5-02 (MUST)** `stage: S1` Every KQ expression evaluates under Kleene three-valued semantics. Disputes, straddling uncertain ranges, missing evidence and fully suppressed supports are unknown. Exact counts never count unknown as yes. *Acceptance:* the "no funding" and dispute fixtures return unknown; a property test over `Not`/`And`/`Or` matches the Kleene tables. *(source: `33_F5`; ADR-028, ADR-029)*
- **REQ-F5-15 (MUST)** `stage: S1` Plan independence: for exact plans, every admissible physical plan returns the same yes-set, unknown-set and counts at the same K (INV-F5-a). *Acceptance:* the differential checker over golden and sampled queries reports zero diffs per planner release. *(source: `33_F5`)*
- **REQ-F5-01 (MUST)** `stage: S1` KE queries are expressed in the versioned KQ IR (CT-F5-1) and type-checked against the registry (CT-F1-1). An unknown predicate, a datatype mismatch or a unit mismatch is rejected before execution. *Acceptance:* a fuzzed IR corpus yields zero executions of an ill-typed plan. *(source: `33_F5`)*
- **REQ-F5-03 (MUST)** `stage: S1` Predicates inferred by H1 or the grounder restrict only the KE generator's own output and never filter other generators or relax explicit filters. *Acceptance:* a routing trace shows baseline generators unaffected by inferred KE predicates (INV-21). *(source: `33_F5`)*
- **REQ-F5-04 (MUST)** `stage: S1` Natural-language criteria become typed predicates only through the registry-bound grounder (CT-F5-9). Ungrounded criteria are returned as residuals. *Acceptance:* a criteria fixture with an unmapped phrase yields a residual and no text-match predicate. *(source: `33_F5`)*
- **REQ-F5-06 (MUST)** `stage: S1` `t_safe` for a plan is `min over its exact-scope partitions of (max over replicas of w)`. Each partition read goes to a replica with `w ≥ t`, and a failed exact RPC is retried elsewhere with the same `(t, position)`. *Acceptance:* the stalled-replica drill (F5-F3) returns identical results. *(source: `33_F5`; ADR-028)*
  - *Amended by ADR-079 item 8 (`71_X11` D5):* the retry shares a ≤ 5% per-region hedge budget with p95 hedges to replicas with `w ≥ t`, as REQ-X11-08 states; H2 neither hedges nor retries KE router calls.
- **REQ-X11-03 (MUST)** `stage: S1` A KE-native plan whose bound `t = t_safe(scope)` is older than the L6 p99 (30 s) carries `coverage.reasons ∋ stale_bind{K_read, age_s}`. A plan whose `t` would fall below `K_floor` fails with `backend_lag` and never reads unbound. *Acceptance:* X11-FD-2: `stale_bind` from 30 s, a refusal past `ke_mvcc_window_h + ke_stall_tolerance_h`, and zero mixed reads. *(source: `71_X11` D2; ADR-079 item 3)*
- **REQ-X11-04 (SHOULD)** `stage: S8 (simulation at S1)` A partition whose every replica has stopped applying is re-seeded (newest base plus log replay) within 30 min of detection. If the re-seeded replica stalls at the same `ts`, the transaction is quarantined for a compensating commit and F5 is paged. *Acceptance:* X11-FD-2 (i) re-seed ≤ 30 min; (ii) the poison record is quarantined with no read past it. *(source: `71_X11` D2; ADR-079 item 4)*
- **REQ-F5-08 (MUST)** `stage: S1` Candidate operators (`Similar`, fuzzy `Resolve`, `TextSearch`, `Near` candidates) never return rows unvalidated at t. Past a lag of L6 p99, the operator switches to an exact access path or the response carries `recall_bound` and `exhaustive = false`. *Acceptance:* a stale-candidate injection returns no stale positive. *(source: `33_F5`)*
- **REQ-F5-09 (MUST)** `stage: S1` `Similar` requires the query vector's `encoder_gen` to match the projection definition in D. It uses EXACT scoring when the measured filter set ≤ E_max, otherwise FILTERED-IVF. *Acceptance:* the encoder-mismatch drill (F5-F11); the S-QC10 slice by selectivity bucket. *(source: `33_F5`)*
- **REQ-F5-11 (MUST)** `stage: S1` Hop fan-out is computed from stored per-(entity, predicate, direction) degree counts, and from the heavy-hitter table for hubs, before expansion. *Acceptance:* the frontier estimate equals the actual pre-dedup frontier on a golden set. *(source: `33_F5`)*
- **REQ-F5-12 (SHOULD)** `stage: S1` Post-hop selectivity is estimated by index-based sampling under per-tier budgets (`ke_sample_budget_*`), falling back to histograms. *Acceptance:* the q-error p90 on hop operators ≤ 10 on the K1 slice. *(source: `33_F5`)*
  - *Values (`33_F5` §2.4, PROPOSED; O5-ke-query-12):* `ke_sample_budget_auto` = 10³ and `ke_sample_budget_deep` = 10⁴ index lookups per plan (≈ 0.1 ms and ≈ 1 ms, `33_F5` N13). They are worksheet v4 lines, `H:ke_sample_budget_auto` and `H:ke_sample_budget_deep` (`71_X11` D10; ADR-079 item 15).
- **REQ-F5-14 (SHOULD)** `stage: S1` When a materialised hop frontier's q-error exceeds 10, the remainder of the plan is re-planned, at most twice per query. *Acceptance:* the F5-F2 drill shows a re-plan and an unchanged result. *(source: `33_F5`)*
- **REQ-F5-16 (MUST)** `stage: S1` Reverse adjacency is stored as `(pred⁻¹, object)` posting terms in the subject's partition, and forward lists with the subject. Both are written from one statement version at one ts. *Acceptance:* a property test finds no hanging inverse (with REQ-F1-16); a hub's in-edges are spread across its sources' partitions. *(source: `33_F5`)*
- **REQ-F5-18 (SHOULD)** `stage: S1` Registry predicates flagged `category_like` are served as attribute equality bitmaps. Bounded-depth transitive predicates get rebuildable closure postings. Shortcut edges exist only as derived statements. *Acceptance:* "companies in the US" executes as a bitmap; a closure rebuild diff is zero. *(source: `33_F5`; ADR-028)*
- **REQ-F5-23 (MUST)** `stage: S1` Bulk loads above a size threshold are staged and become visible through one activation commit at `ts_b`, conditional on readiness of every affected partition and replica. *Acceptance:* the F5-F7 drill; reads at `ts_b − 1` and `ts_b` differ by exactly the load. *(source: `33_F5`)*
- **REQ-F5-25 (MUST)** `stage: S1` The KE enumeration cursor implements CT-072 per D10 [§VII.5.7]: keyset over `(sort key, entity_id)` for exact plans; a frozen list of ≤ 10⁴ ids for ranked plans; timestamp pins ≤ the MVCC window or base pins ≤ 7 days; a deny re-check on every page; explicit `CURSOR_VERSION_EXPIRED`. *Acceptance:* traversal under concurrent inserts, deletes, removals and promotion shows no duplicate, skip or mix (INV-14). *(source: `33_F5`)*
  - *Amended by ADR-080 item 11 (Q-47(3); O6-ke-hybrid-2):* until F5 specifies the base reader (OQ-496), every traversal binds a timestamp pin. A request for a base pin (a declared `traversal_wall_s` above 1,800 s, `pin: base`, or a base-pin class default) is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id` (REQ-I3-06), and page 1 returns `pin_kind = timestamp` (INV-8). Across re-pins the acceptance's "no mix" holds per pin segment (RK-313). A `scope.tenant` cursor never takes a base pin (ADR-080 item 10).
- **REQ-X11-05 (MUST)** `stage: S1 (router hand-off clause at S8, simulation at S1)` — a region has more than one router only at N > 1. A ranked KE cursor ends at its frozen list (≤ `ke_cursor_frozen_max`), and the last page carries `exhaustive = false` and the plan's recall bound. Frozen lists are owned by rendezvous hash of `frozen_list_id` over the region's routers and are handed off on a graceful drain. A lost list yields `CURSOR_VERSION_EXPIRED{cursor_state_lost}` and is never recomputed. *Acceptance:* X11-FD-3: a drained router loses no cursor; a killed router's cursors expire with the reason; an I3 re-pin delivers no duplicate `entity_id`. *(source: `71_X11` D3; ADR-079 item 5)*
  - *Amended by O6 review (O6-decomposability-2):* the S1 clause is the frozen-list end (`exhaustive = false`, the recall bound), `cursor_state_lost` on a lost list and the I3 re-pin without duplicates, on one router. Rendezvous ownership, forwarding and the drain hand-off are the S8 clause; X11-FD-3 runs as a two-router simulation at S1.
- **REQ-F5-26 (MUST)** `stage: S1` Exact operators drop suppressed entities and statements whose supports are all suppressed before any top-k cut and on every page. Returned citations are re-checked. Aggregate counts apply entity-scoped suppression. *Acceptance:* the remove-then-read matrix rows for KE queries, cursors and change feeds (INV-4). *(source: `33_F5`; ADR-028)*
  - *Amended by ADR-028 (e):* the acceptance gains the fragile case: a fragile statement with any suppressed support reads unknown (INV-92, INV-100 unchanged).
- **REQ-F5-27 (MUST)** `stage: S1` Every `KEQuery` response carries `K_read`, `counts`, `exhaustive`, `coverage` (with reasons ⊆ {`ke_partial`, `frontier_cap`, `sample_budget`, `backend_lag`}) and an explain reference. *Acceptance:* a schema test; H2's `PARTIAL_RESULTS` mapping of `ke_partial`. *(source: `33_F5`; ADR-028)*
- **REQ-F5-28 (MUST)** `stage: S1` Every operator records estimated and actual rows. A shadow slice (`ke_shadow_fraction`) executes the best rejected alternative at the same K. Planner, statistics and cost-constant releases pass F6/K1 gates on zero result diffs and latency regret. *Acceptance:* the gate record per release. *(source: `33_F5`)*
  - *Value (`33_F5` §2.4, PROPOSED; O5-ke-query-12):* `ke_shadow_fraction` = 0.001 of KE queries, the worksheet v4 line `H:ke_shadow_fraction`; at peak that is `H:ke_shadow_plans_peak` = 12.5 shadow plans/s (`71_X11` D10; ADR-079 item 15).
- **REQ-F5-29 (MUST)** `stage: S1` Each Q-13 type publishes a view-shape declaration (view shape, lane, read mode, version source, re-fetch determinism, removal check point, capability matrix) per D13 [§VII.5.6]. *Acceptance:* the declaration lint; the router rejects undeclared filters before dispatch. *(source: `33_F5`)*
- **REQ-F5-30 (MUST)** `stage: S1` FC-2 `EntityRevisionCommitted` is emitted from the revision transaction's outbox in per-entity `rev` order. Listings (CT-F5-8) are deterministic in member ids, ordered by `(rank, entity_id)`, ≤ 10 members. *Acceptance:* the FC-2 reorder test; the listing re-fetch test drops only removed members. *(source: `33_F5`; ADR-026)*
- **REQ-F5-31 (SHOULD)** `stage: S1` View (d) dedicated indexes are built by G5 from the CT-F5-7 feed at `ke_cut K_n`, with vector artifact keys so the web stack does not re-embed. *Acceptance:* a manifest shows view (d) components at `K_n`; zero duplicate embedding jobs. *(source: `33_F5`; ADR-026)*
- **REQ-F5-32 (MUST, C2)** `stage: S6` Live stores apply feed events in per-key `seq` order, publish `store_version` and a watermark, and render deterministically from `(store_version, template_version)`. Gaps are flagged `stale_since`. *Acceptance:* the S-QC08 slice; the live-feed gap drill F5-F14. *(source: `33_F5`)*
- **REQ-F5-33 (MUST)** `stage: S1` Values whose `license_class` forbids display are never projected into responses, and they are used in filters only with the `filter_use` flag of CT-178. *Acceptance:* a forbidden-display fixture never renders (with REQ-F2-25). *(text as amended by ADR-023 item 5; `59_X2` ke-internal §3.7)* *(source: `33_F5`; ADR-023, ADR-024)*
- **REQ-F5-35 (MUST)** `stage: S1` On interactive tiers a predicate without an index is rejected at plan time with `UNSUPPORTED_PREDICATE`; jobs may scan under a cost cap. *Acceptance:* a strict-mode test. *(source: `33_F5`)*
- **REQ-F5-36 (MUST)** `stage: S1` Public text derived from KE counts names the population as known entities at K, never a world count (INV-22). *Acceptance:* an I1/I2 output lint. *(source: `33_F5`)*
- **REQ-X2-41 (MUST)** `stage: S1` — built with KE serving (S1-E, `61_X4` §5.2). KE requests bind K = (ts, D(M)). *Acceptance:* a fixture with a generation g+1 query against D_g is refused or routed to D_{g+1}. *(source: `59_X2`, was `X2MM-12`, `model-migration`)*
- **REQ-A7-02 (MUST)** `stage: spec` — its hook checks that each vertical's mode is specified (§VII.5.6). Vertical results reach Search/Contents as pre-materialized pages or as render-on-request pages (canonical or ephemeral), each with typed entity payloads. *Acceptance:* each vertical's mode and re-fetch semantics are specified (F7–F9, F11). *(source: `01_A7`)*
- **REQ-A8-11 (SHOULD)** `stage: spec` — its hook checks the design-note mapping (§VII.5.4). The F-stream design exposes an external entity-fact read contract shaped as an entity × field table:
  - entities resolved from `(name, domain, description?)` to a canonical id;
  - typed cells with citations and `updatedAt`;
  - a per-collection change feed with a monotonic `version`, commit time, `cursor` and `since`;
  - a backtest mode over a publication-time window.

  *Acceptance:* the F-stream design note maps each field to a KE object. *(source: `09_A8`)*
- **REQ-A5-06 (MUST)** `stage: spec` — its hook checks the spec crosswalk, not the system. The F5/B3/G5 sections specify: cost-based planning from cardinality estimates over graph, vector, FTS, geo and time-series; a logical plan representation; snapshot promotion; ordered live-update application; version-stable pagination; and p50/p99 plus cost per query at 10³–10⁴ QPS. *Acceptance:* each phrase in crosswalk rows #20–#29 maps to a REQ in those sections. *(source: Exa's public job postings, S-001, dated by `publishedAt`, retrieved 2026-11-29)*
  - *Cost-per-query mapping (`71_X11` D10; ADR-079 item 15; O5-ke-query-10):* the "cost per query" phrase maps to the worksheet v4 line `H:ke_cost_per_1k_queries` = $0.0324 per 10³ KE queries, list (hot fleet + warm tier + support index over `H:ke_qps_total`), and `H:ke_cost_per_1k_queries_hot` = $0.0291 for the hot fleet alone (§VII.5.3).

**Non-functional.**

- **REQ-F5-07 (MUST)** `stage: S1` Every projection used exactly serves the state at any `t ∈ [K_floor, w]` (base + timestamped delta). `K_floor` = min(now − MVCC window, oldest `K_R` in the hot binding window, oldest timestamp pin). *Acceptance:* reads at random t in the window match the reference evaluator on the tables; an alarm fires at `now − K_R > 45 min`. *(source: `33_F5`; ADR-028)*
  - *Amended by ADR-079 item 11 (`71_X11` D2):* `K_floor` gains a fourth term, stated by REQ-X11-15.
- **REQ-X11-15 (MUST)** `stage: S8 (simulation at S1)` — base + delta and replication are configured off at v0 (§VII.5.12 hook). `K_floor` gains a fourth term, the minimum `w` over stalled partitions, clipped at `K_ref − ke_mvcc_window_h − ke_stall_tolerance_h`. Delta bytes per replica stay within `ke_delta_budget_bytes`, with alarms at 80% of the budget and at the corrected age test. A base cut never passes `K_floor`. *Acceptance:* a held-floor test at 6 h keeps every replica's delta ≤ budget and fill ≤ `ke_fill_max`; the alarms name the holding term. *(source: `71_X11` D2; ADR-079 item 11)*
  - *Amended by O6 review (O6-decomposability-2):* retagged from `S1`. The S1 off-path ticket computes the four-term `K_floor` and the alarms in-process; the held-floor test runs as a simulation at S1 and on the real base + delta at S8.
- **REQ-F5-10 (SHOULD)** `stage: S1` The planner measures leaf cardinalities and single-type conjunction counts exactly when the cost fits the tier's planning budget (≤ 1 ms on `auto`). *Acceptance:* the explain records show exact counts for ≥ 95% of KP-2/KP-3 leaves. *(source: `33_F5`)*
- **REQ-F5-13 (SHOULD)** `stage: S1` Plans over ≤ 8 relations are enumerated exhaustively within ≤ 1 ms. Joins are index-nested-loop, bitmap intersection or run-time-sized hash joins; non-index nested-loop joins are never used. *Acceptance:* the planner micro-benchmark; an operator-catalogue lint. *(source: `33_F5`)*
- **REQ-F5-17 (MUST)** `stage: S1` Every traversal has a per-tier frontier cap (10⁴ `auto`, 10⁵ deep; jobs via cursors). At the cap the planner reverses direction or switches to a semi-join, or returns `ke_partial` with the true frontier size. A truncated set is never returned as complete (INV-F5-b). *Acceptance:* the F5-F1 drill. *(source: `33_F5`)*
- **REQ-F5-19 (MUST)** `stage: S8 (simulation at S1)` — partition servers with per-replica watermarks exist only at N > 1 (`61_X4` §5.5, configured off at v0). Projections are co-located per entity bucket (S, A, G, T, V, support index) with one watermark per partition-replica. The alias index is partitioned by normalised key, and geo by Hilbert range. *Acceptance:* a deployment manifest check; a point lookup costs one partition RPC. *(source: `33_F5`; ADR-030)*
- **REQ-F5-20 (SHOULD)** `stage: S8 (simulation at S1)` — type groups place types across several nodes, an N > 1 mechanism (`61_X4` §5.3). Types are placed on type groups sized by the D3 rule [§VII.5.7]. Small, hot types MAY be replicated inside a replica when RAM headroom allows. *Acceptance:* the placement report; C0–C2 type-scan plans touch ≤ 4 partition servers at the design point. *(source: `33_F5`; ADR-030)*
- **REQ-F5-21 (MUST)** `stage: S1` The commit service assigns one timestamp per KE transaction from a batched monotone oracle. It group-commits per bucket and commits multi-partition transactions atomically at one ts. Partitions apply the log in ts order idempotently on `(key, ts)` and heartbeat watermarks every ≤ 200 ms. *Acceptance:* the out-of-order and duplicate-delivery tests (INV-13, INV-16); the merge drill F5-F8. *(source: `33_F5`)*
- **REQ-X11-14 (MUST)** `stage: S9 (demand telemetry and alarms from S1)` — the acceptance is at the design-point load test, and v0 has a single-writer commit counter (§VII.5.10). The commit oracle publishes demand per plane against `ke_oracle_rating_ts_s`. An alarm fires above 50% sustained, and the D9 switch order (commit window, re-rating, HLC) is followed above 70%. *Acceptance:* oracle telemetry per plane at the design-point load test shows ≤ 50% use and F2 ≤ 20%. *(source: `71_X11` D9; ADR-079 item 14)*
  - *Amended by O6 review (O6-decomposability-2):* retagged from `S1`. Demand per plane, the 50% alarm and the switch order are published from S1; the ≤ 50% and F2 ≤ 20% shares are proved at S9.
- **REQ-F5-22 (MUST)** `stage: S1` L6 (`t_ke_commit` → `t_ke_vis`) is measured per region as mergeable histograms against p50 ≤ 5 s and p99 ≤ 30 s. *Acceptance:* the K2 lane dashboard. *(source: `33_F5`; ADR-030)*
- **REQ-F5-24 (MUST)** `stage: S1` Same-definition rebuilds swap per partition after catch-up and validation. Definition changes create a new D and switch per region by fenced CAS after blue/green replica readiness. Bases are retained 7 days. *Acceptance:* the bad-base drill F5-F6; a promotion record with `op_id` and epoch. *(source: `33_F5`; ADR-017, ADR-018, ADR-030)*
- **REQ-F5-34 (SHOULD)** `stage: S9 (per-class latency reported from S1)` — the target is stated at the design-point load (§XV.1). Server-side latency per plan class meets §2.3 [§VII.5.3] (PROPOSED) at the design-point load, and inside Search the KE generator fits `bud_auto_retrieve`. *Acceptance:* the KE latency dashboard per class; the auto p99 trace budget. *(source: `33_F5`; ADR-030)*
- **REQ-X11-07 (SHOULD)** `stage: S9 (per-round spans from S1)` — the target is stated at the design-point load, as REQ-F5-34's is. Each KE plan class carries the D5 per-round p99 budget, and per-class spans decompose latency by round. *Acceptance:* at the design-point load test, each class's server-side p99 meets §VII.5.3, and no round's p99 exceeds its budget for 7 days. *(source: `71_X11` D5; ADR-079 item 7)*
  - *Amended by O6 review (O6-decomposability-2):* retagged from `S1`. Per-class spans decomposed by round exist from S1; the 7-day design-point test is S9's.
- **REQ-X11-08 (MUST)** `stage: S8 (simulation at S1)` — hedging needs N > 1 replicas. KE partition RPCs are hedged at the sliding p95 of (partition group, op class), only to replicas with `w ≥ t`, within ≤ `ke_hedge_frac` (5%) per region. Hedging is off under overload, under N−1 with no eligible replica, and for base-pinned reads. Retries (one, same `(t, position)`) share the budget. H2 neither hedges nor retries KE router calls. *Acceptance:* X11-FD-4: KP-4 p99 ≤ 400 ms with one replica +50 ms; hedge ratio ≤ 5%; no hedge to a replica with `w < t`; a trace shows no H2-level hedge on KE spans. *(source: `71_X11` D5; ADR-079 item 8)*
- **REQ-X11-13 (SHOULD)** `stage: spec` §VII.1.3, §VII.2.3, §VII.3.3, §VII.5.3 and §VII.5.5 cite the worksheet v4 lines of this note's capacity table (partition RPCs per plan class, CPU utilisation, cost per 10³, oracle rating and demand, delta budget, retained bases, ER rates, support index, drain and re-extraction). *Acceptance:* `check_spec.py` finds every named `H:` id in Appendix H v4; no "deferred to the worksheet" note remains for O5-ke-query-5/-8/-9/-10/-12 or O5-ke-data-3/-14. *(source: `71_X11` D10; ADR-079 item 15)*
  - *Discharged in this Part (O6):* §VII.1.3 (support index), §VII.2.3 (drain, re-extraction, F2 oracle demand), §VII.3.3 (ER rates), §VII.5.3 (partition RPCs, CPU, hot-set terms, cost per 10³, oracle, delta, bases, tail budgets) and §VII.5.5 (retention) cite worksheet v4 lines. Appendix H is regenerated from worksheet v4 by the appendix step (`73_X13` D7); until then `docs/design/capacity/capacity_output.md` is the source for these ids.
- **REQ-O6-202 (MUST, C3)** `stage: S7` Tenant document deletes reach every KE read with `scope.tenant`, at any pin (timestamp, `stale_bind` or base), per page and per plan: each returned tenant-sourced statement's `source_key` is checked against the corpus's current tombstone watermark (CT-X9-3 [CT-394]), whatever `K` is bound, as REQ-X9-13 checks the index path whatever `TC` is bound. A statement whose only support is a deleted document is treated as absent, and a row whose match depended on it is dropped as a removal is, without shifting keyset positions (INV-4; INV-14). *Acceptance:* delete-then-page on a timestamp-pinned and a `stale_bind` tenant cursor, including the first page after a checkpointed re-pin (REQ-I3-06): the deleted document's statements are absent from the next page within LT2's p99 (30 s). *(source: INV-4's tenant reach; REQ-X9-13; §III.9.2; O6-ke-hybrid-1)*
  - *Amended by ADR-080 item 10 (Q-47(2); O6-ke-hybrid-1):* a `scope.tenant` read binds a timestamp pin only and tenant partitions keep no retained bases, so the base-pin case does not arise for tenant data; the check runs at every pin, including each re-pin of a traversal longer than the timestamp-pin cap. The base-pinned acceptance clause ("if G4 keeps tenant bases") is dropped.

| Non-functional REQ | Deep dive | Drill (§VII.5.9) | Metric (§VII.5.11) |
|---|---|---|---|
| REQ-F5-07 (read window `[K_floor, w]`) | §VII.5.7 DD-2 | F5-F12 | `now − K_R`; delta bytes per replica |
| REQ-X11-15 (fourth `K_floor` term; delta budget) | §VII.5.7 DD-2 | X11-FD-2, F5-F12 | `ke_delta_bytes` vs `ke_delta_budget_bytes` (alarm 80%); the holding term of `K_floor` |
| REQ-F5-10 (exact counts ≤ 1 ms on `auto`) | §VII.5.7 DD-3 | F5-F2 | planning time; q-error |
| REQ-F5-13 (≤ 8 relations in ≤ 1 ms) | §VII.5.7 DD-3 | F5-F2 | planning time per class |
| REQ-F5-17 (frontier caps) | §VII.5.7 DD-3 | F5-F1 | `ke_partial` and `frontier_cap` rates |
| REQ-F5-19 (co-location, one watermark per partition-replica) | §VII.5.7 DD-2 | F5-F3 | watermark lag per partition-replica |
| REQ-F5-20 (type groups) | §VII.5.7 DD-2 | F5-F13 | node fill; partitions per type-scan plan |
| REQ-F5-21 (one ts per transaction; heartbeat ≤ 200 ms) | §VII.5.7 DD-2 | F5-F8 | heartbeat age; oracle batch latency |
| REQ-X11-14 (oracle demand per plane ≤ 50% of the rating) | §VII.5.7 DD-2 | F5-F8 | `ke_oracle_ts_per_s{plane}`; utilisation vs `H:ke_oracle_rating_ts_s` (alarm 50%, switch 70%) |
| REQ-F5-22 (lane L6) | §VII.5.7 DD-2 | F5-F3, F5-F4 | L6 histograms per region and tier |
| REQ-F5-24 (swaps, blue/green, 7-day bases) | §VII.5.7 DD-4 | F5-F6, F5-F11 | promotion records; base count |
| REQ-F5-34 (latency per plan class) | §VII.5.7 DD-3 | F5-F13 | server-side p50/p99 per plan class and tier |
| REQ-X11-07 (per-round p99 budgets) | §VII.5.7 DD-3 | X11-FD-4 | per-class p99 decomposed by round (span attributes) |
| REQ-X11-08 (hedging inside the KE only, ≤ 5%) | §VII.5.7 DD-4 | X11-FD-4 | hedge and win rate per partition group; hedge ratio per region |
| REQ-X11-13 (worksheet v4 lines cited) | — | — | `check_spec.py`; Appendix H version |

### §VII.5.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| KE queries incl. Resolve | 5,000 mean · 12,500 peak | queries/s | E3-anchored E5 | CPU is spent on exactness, not saved | `H:ke_qps_total`, `H:ke_qps_peak` | design point |
| Partition RPCs at peak | 54,625 (57,356 with ≤ 5% hedges) | RPCs/s; 4.37 per KE query (5.95 per non-Resolve plan, 2 per Resolve) | E5 (plan mix hypothetical) | a round is one RPC per partition reached (co-location, DD-2); fan-out bounded by type groups | `H:ke_partition_rpcs_peak`, `H:ke_partition_rpcs_peak_hedged`, `H:ke_rpcs_per_ke_query`, `H:ke_rpcs_per_plan_mean`, `H:ke_hedge_frac` | design point |
| KE CPU at peak | 132.2 vCPU · 2.4% (one primary replica left 7.1%; us-east4 taking all 4.2%) | vCPU, all regions · utilisation of the primary region | E5 | CPU never binds; replicas are set by availability (`min_replicas_*`) | `H:ke_cpu_vcpu_peak`, `H:ke_cpu_util_peak`, `H:ke_cpu_util_one_replica`, `H:ke_cpu_util_secondary_all` | design point |
| Hot entities · warm entities | 1.73×10⁹ · 1.27×10⁹ | entities (product is warm, Q-39(d)) | E5 | `product` on the NVMe warm tier | `H:ke_hot_entities`, `H:ke_warm_entities` | design point |
| Hot set | 8.03 TB = entity vectors 1.77 + name and alias FTS 0.52 + adjacency 1.11 + statement index 4.15 + ER rows 0.48 | TB per replica, C0–C2 types + ER rows | E5 | the fleet is RAM-bound; the statement index is the largest term | `H:ke_hot_bytes`, `H:ke_hot_entity_vector_bytes`, `H:ke_hot_entity_fts_bytes`, `H:ke_hot_adjacency_bytes`, `H:ke_hot_stmt_index_bytes`, `H:er_hot_bytes` | design point |
| Nodes per replica · fill | 9 · 84.4% (cap 90%) | RAM-tier nodes (c3-highmem-176, 1,408 GiB) | E5 | headroom for per-partition swaps | `H:ke_nodes_per_replica`, `H:ke_node_fill`, `H:ke_fill_max` | design point |
| KE nodes · warm nodes | 45 · 3 | nodes, all regions (3 + 2 replicas) | E5 | replica count is set by availability, not CPU | `H:ke_nodes_all`, `H:ke_warm_nodes_all` | design point |
| KE fleet · warm tier | $382.5k · $33.2k | USD/month, list (price book v2, GCP) | E5 | ≈ 3.6% of infrastructure (worksheet v4) | `H:cost_ke_fleet`, `H:cost_ke_warm` | design point |
| Cost per 10³ KE queries | $0.0324 (hot fleet alone $0.0291) | USD per 10³ KE queries, list (hot fleet + warm tier + support index) | E5 | REQ-A5-06's cost phrase; RAM is the bill | `H:ke_cost_per_1k_queries`, `H:ke_cost_per_1k_queries_hot` | design point |
| Commit oracle | 75,005 of a 200,000 rating (37.5%): F2 20,000 · F3 1,005 · F4 54,000 · promotions ≈ 0 | timestamps/s; demand follows bucket count × group-commit rate, so peak ≈ mean | E5 on E4 | one batched oracle holds; alarm at 50%, switch order at 70% (REQ-X11-14) | `H:ke_oracle_demand_ts_s`, `H:ke_oracle_demand_f2`, `H:ke_oracle_demand_f3`, `H:ke_oracle_demand_f4`, `H:ke_oracle_util`, `H:ke_oracle_rating_ts_s`, `H:ke_entity_buckets` | design point |
| Blue/green D+1 per migration | $36.0k | USD, all KE regions | E5 | definition changes go blue/green by replica | `H:ke_bluegreen_usd` | design point |
| Entity-vector rebuild | 1,723 | GPU-h per D+1 | E5 | inside the migration block | `H:ke_entity_embed_gpu_h` | design point |
| Delta in RAM | 9.10 GB/h fine-grained (78,963 versions/s × 32 B) · budget 172.8 GB = 32.1% of the 538.0 GB under the 90% fill cap | bytes per replica | E5 | read@t from base + delta; one budget pays for the held floor (12 h base interval + 1 h MVCC window + 6 h stall tolerance; REQ-X11-15) | `H:ke_delta_fine_bytes_per_h`, `H:ke_delta_versions_per_s`, `H:ke_delta_budget_bytes`, `H:ke_delta_headroom_bytes`, `H:ke_delta_budget_fill` | design point |
| Retained bases | 14 per region · 897.0 TB all regions · $16.7k | bases, worst case (no early collection, no file sharing) · bytes on the object store's standard class · USD/month | E5 | bases live on the colder path; the expected figure is lower (a base neither pinned nor in the rollback pair is collected early). As sized, each base is the hot set plus the support index per read region, `H:ke_hot_bytes` 8.03 TB + `H:ke_support_index_bytes` 24.0 TB ≈ 32.0 TB, × 14 × 2 regions (`71_X11` D10); warm-tier types (`product`) are outside `H:ke_hot_bytes`, so no base is sized for them | `H:ke_bases_retained`, `H:ke_base_bytes_retained`, `H:cost_ke_bases`, `H:ke_base_interval_h`, `H:ke_base_retention_days`, `H:ke_mvcc_window_h` | design point |
| Shadow plans | 12.5 | plans/s at peak (`ke_shadow_fraction` 0.001) | E5 (PROPOSED) | REQ-F5-28's regret sample costs ≈ 0.1% of KE work | `H:ke_shadow_plans_peak`, `H:ke_shadow_fraction` | design point |
| Plan-class latency, hot (warm) | KP-1 5/25 (10/60) · KP-2 20/80 (40/200) · KP-3 40/150 (80/400) · KP-4 80/400 · KP-5 150/1,000 · KP-6 50/300; warm KP-4…6 = 2 × hot | ms p50/p99, server-side | PROPOSED | the §2.3 targets of REQ-F5-34; per-round budgets below (REQ-X11-07) | `33_F5` §2.3; ADR-030 item 3 | design point |

**Tail budget per plan class** (PROPOSED; server-side, router ingress to response; `71_X11` D5; ADR-079 items 7–8; O5-ke-query-11). A class p99 ≥ fixed costs + Σ over rounds of the per-round p99. Rounds include a measurement round where measure-first applies (DD-3); *m* is the number of partition RPCs on the critical path.

| Class | p99 target | Rounds | m | Fixed costs (plan, sample, validate, merge, serialise) | Per-round p99 budget | P(all m within their own p99): unhedged → hedged |
|---|---|---|---|---|---|---|
| KP-1 point (`Ids`; exact `Resolve` = alias + partition) | 25 ms | 1–2 | 2 | ≤ 3 ms | ≤ 11 ms | 98.0% → 99.9% |
| KP-2 predicate set | 80 ms | 3 (measure, resolve, scan) | 9 | ≤ 5 ms | ≤ 25 ms | 91.4% → 99.55% |
| KP-3 predicates + `Similar` | 150 ms | 3 | 12 | ≤ 5 ms | ≤ 48 ms | 88.6% → 99.4% |
| KP-4 multi-hop | 400 ms | ≤ 5 (measure + ≤ 4) | 20 | ≤ 10 ms (plan ≤ 1, ≤ 2 re-plans, sample ≤ 1, validate) | ≤ 78 ms | 81.8% → 99.0% |
| KP-5 enumeration page | 1,000 ms | ≤ 2 | 8 | ≤ 50 ms (merge and deny re-check of 1,000 items) | ≤ 475 ms | 92.3% → 99.6% |
| KP-6 aggregate | 300 ms | 1 | 9 | ≤ 10 ms | ≤ 290 ms | 91.4% → 99.55% |

Only with hedging does every class's critical path stay ≥ 99% on time. Without it, 18% of KP-4 plans see at least one RPC past its own p99, and the 400 ms target would need each RPC's p99.95. The hedges are counted in `H:ke_partition_rpcs_peak_hedged` (DI-321).

`33_F5` sized the replica at 13.1 TB on 12 nodes (94.6% fill) and $556.3k/month (price book v1, superseded by price book v2 under Q-43(a)) with C3 products hot; worksheet v2 moved products to the warm tier (Q-39(d); ADR-030 items 2–3; `62_X5` §1.2), and worksheet v3 re-priced the fleet on GCP, which worksheet v4 keeps: 9 nodes per replica at 84.4% fill, 45 nodes ≈ $382.5k/month (ADR-030 as amended by ADR-075; `65_X6` §6.3). The worked plan of `33_F5` §6 takes 4 rounds ≈ 25 ms p50 (illustrative). Worksheet v4 re-derives the partition-RPC line per plan class (`71_X11` D10; `73_X13` D4; ADR-079 item 15; O5-ke-query-8). Co-location (DD-2) makes a round one RPC per partition reached, so the non-Resolve mix (KP-1 0.50, KP-2 0.20, KP-3 0.15, KP-4, KP-5 and KP-6 0.05 each, at 1, 9, 12, 20, 8 and 9 RPCs; hypothetical, `H:ke_plan_mix_kp1` … `H:ke_plan_mix_kp6`) gives 5.95 RPCs per plan. With Resolve at 2, that is 4.37 per KE query and 54,625/s at peak. The retired v3 line (150,000/s) multiplied `ke_backends_touched` 3 by `ke_shards_touched` 4, a one-engine-per-backend model. `ke_cpu_ms` (2 ms) is now per partition RPC: hedged RPCs plus 1 ms planning and 0.4 ms validation per query give 132.2 vCPU at peak, 2.4% of the primary region's three replicas (O5-ke-query-9). This supersedes ADR-030 item 2's ≈ 4.0%, which was computed on that ADR's earlier fleet. Replicas stay at `min_replicas_*` (3 + 2), and CPU would need ≈ 21× before it binds (`73_X13` D4). The plan mix, the citing share and the ER rates are labelled hypothetical until v0 measures them (`71_X11` open question 3).

### §VII.5.4 Interfaces / API

**Core entities.**
- **KQ plan:** a typed IR program with `scope`, `bind`, `valid`, `root`, `output` and `limits`. CT-201 v1 is `33_F5` §4.1's schema (O5-ke-query-2):
  - `scope {types[], tenant?, region}` (the tenant overlay is public ∪ the tenant's own scope, C3). With `scope.tenant` the plan's exact scope includes the tenant's KE partitions (§VII.5.5), and `t_safe(scope)` is the minimum over public and tenant partitions, so a stalled tenant partition ages only that tenant's plans. Tenant-sourced and public statements are returned side by side, each with its scope and citation, and a conflict between them is disclosed, never fused (SC-031, §XI.3; REQ-X9-17; ADR-077 item 6; `69_X9` §1.7 DD3). Another team's tenant-scoped entity id answers as an unknown id; `bind: at(K) | fast | cursor(token) | asof(T_tx, T_v)`; `valid: now | instant | interval`, the valid time T_v applied to every predicate (default `now`); `root: Expr`; `output {project, citations 0..k, order, limit, page? {size, cursor?}, counts, aggregate?}`; `limits {deadline_ms, max_frontier, max_hops, sample_budget, cost_units, exhaustive_required}`. A cursor-opening plan's `output.page` also takes `pin?` and `traversal_wall_s?` (REQ-X11-06, §III.9.1; `71_X11` D4).
  - `Expr`, each a three-valued set over entity ids. **Exact:** `Scan(type)`; `Ids([entity_id])` (merged ids resolve to the survivor at K); `Match(pred@v, op, value, qual?, rank, truth)` with `op ∈ eq | in | range | exists | geo_within | series`; `Traverse(Expr, pred@v, out | in, hops, edge_where?)`; `Resolve` for identifiers and exact aliases. **Candidate** (validated before return, DD-1): fuzzy `Resolve`; `Similar(vector | text, type, k)`; `TextSearch(fields, text, k)`; `Near(point, k, cap_km)` (then an exact distance test). **Connectives:** `And | Or | Not` (Kleene); `Exists(path pattern)`; `Join(Expr, Expr, on path)`.
  - `Agg := count | count_by(pred) | top_k_by(pred, k) | sum | mean` (series roll-ups).
  - Valid time across a hop is an `edge_where` predicate on the traversed statement. Debug text form (tests and explain only): `MATCH (c:company)<-[:employer {title: CTO, valid ∋ now}]-(p:person) WHERE c.employee_count > 100 RETURN c`.
- **Plan classes** (`33_F5` §2.3; latency targets in §VII.5.3; O5-ke-query-1): **KP-1 point**, `Ids` or exact `Resolve` then project, 1 round (Contents by id, H5 joins, QC-05); **KP-2 predicate set**, attribute ∧ geo ∧ series on one type, 1 round plus resolve (QC-03 typed fact, QC-10, listings); **KP-3 predicates + similarity**, KP-2 ∧ `Similar`, 2 rounds (QC-10 on `auto`); **KP-4 multi-hop**, ≤ 3 hops with filters in ≤ 4 rounds (QC-11 on deep tiers, Agent); **KP-5 enumeration page**, 1,000 items by keyset in 1–2 rounds (Websets, Agent list-building); **KP-6 aggregate**, count, group-by or top-k over a type in 1 round (Agent, Answer, Agent Monitors). On `lite` no KE RPC is issued by default (H1 uses its alias snapshot, REQ-H1-15); on `auto` KP-1–KP-3 run in parallel with the web scatter; KP-4 belongs to deep tiers and KP-5 to jobs; as-of reads (C2) run against the history tables and target seconds. REQ-F5-34's per-class dashboard classifies plans by this table.
- **Read binding:** `K = (ts, D)`, where D names the active KE projection definitions (encoder generation, alias normaliser, closure rules).
- **Entity partition:** `(primary type, H(entity_id) mod N_type)` holding statements, attribute postings, both adjacency forms, series, vectors and degree counts. A **tenant partition** (C3) is keyed `(tenant scope, primary type, H(entity_id) mod n)` and holds only that tenant's claims, statements and overlay links (§VII.5.5).
- **Watermark row:** per (service, partition, replica) `{w, base_id, base_cut, D, heartbeat_at}`.

**Produced** (§III.15): CT-201 KQ plan IR; CT-202 `KEQuery` RPC (response carries `K_read`, yes and unknown rows, counts, `exhaustive`, coverage reasons, explain ref; → H2, H5, Contents, I3/I4, Agent Monitors); CT-203 plan explain record; CT-204 statistics catalogue; CT-205 watermark table and safe-time service (refines CT-067); CT-206 promotion and activation records; CT-207 FC-4(d) entity-document feed (→ G5); CT-208 listing plan and render contract (view c); CT-209 `GroundedCriteria` (→ I3, I2, H4 deep loop); CT-210 live-store contract. F5 owns and implements CT-039, CT-040, CT-067, CT-069, CT-070, CT-072 and CT-321…324 (`Y13` §4.3).

**Consumed:** CT-166 registry and CT-167…173 tables; CT-174 assertion-set commits and CT-178 licence flags; the H2 execution context and candidate list contracts; CT-071 deny set; CT-016 for entity-vector embedding at build and the grounder's model call.

**The external entity-fact read contract** (REQ-A8-11 mapping): entities resolved from `(name, domain, description?)` → Resolve (CT-185) at a bound K; typed cells with citations and `updatedAt` → statements with displayable supports and `t_ke_commit` (CT-170); a per-collection change feed with monotonic `version`, commit time, `cursor` and `since` → entity revisions on the KE change feed (CT-069, CT-073); backtest over a publication-time window → as-of reads at `T_tx` (§III.12, C2). Field definitions stay in §I.6.15.

### §VII.5.5 Data model

- **Entity partition server:** statement store (latest version plus delta) and status bitmap; attribute postings and bitmaps; forward lists with the subject; reverse `(pred⁻¹, object)` terms in the subject's partition; series; entity-vector lists; degree counts; one watermark per partition-replica.
- **Alias server:** partitioned by normalised alias or identifier. **Geo server:** Hilbert-range partitions balanced by point count. **Routers:** soft-state per region, holding statistics, the watermark table, frozen ranked-cursor lists in a cursor store with a 15-minute idle TTL (`33_F5` §7.8), the plan cache and the ≈ 12 GB redirect table (ADR-028 (d)). Each frozen list is owned by rendezvous hash of `frozen_list_id` (carried in the cursor token) over the region's live routers; a page request that lands elsewhere is forwarded to the owner, and a graceful drain hands each list to its next-ranked router. A crash loses the router's lists, which expire with `CURSOR_VERSION_EXPIRED{cursor_state_lost}` and are never recomputed (REQ-X11-05; `71_X11` D3; ADR-079 item 5).
- **Base + delta:** each KE projection is `base@c + delta(c, w]`; the base has ordinals in `H(entity_id)` order so bitmap order equals keyset order; the delta is collapsed over `(c, K_floor]` and fine-grained over `(K_floor, w]`.
- **Retention:** MVCC window `H:ke_mvcc_window_h` = 1 h; bases 7 days (`H:ke_base_retention_days`; the KE's own repair and `K_floor`, and base pins once the base reader exists, OQ-496; ADR-080 item 11), cut every `H:ke_base_interval_h` = 12 h (range 6–24 h) and retained in object storage on the colder path: `H:ke_bases_retained` = 14 per region worst case, `H:ke_base_bytes_retained` = 897.0 TB over both regions, `H:cost_ke_bases` ≈ $16.7k/month list (`33_F5` §7.8, N16; `71_X11` D10; DI-205; O5-ke-query-5). `K_floor` = min(now − MVCC window, oldest `K_R` among releases bindable in the hot window, oldest timestamp or job pin, max(min over stalled partitions of `w`, `K_ref` − MVCC window − `ke_stall_tolerance_h`)); the fourth term (REQ-X11-15; ADR-079 item 11) keeps a stalled type readable for `ke_stall_tolerance_h` = 6 h past the MVCC window. The delta it holds is budgeted at `H:ke_delta_budget_bytes` = 172.8 GB per replica, 32.1% of the RAM headroom under `ke_fill_max` (`H:ke_delta_budget_fill`). While the floor is held, promotion cuts at min(planned cut, `K_floor`), so a held floor delays the base cadence rather than breaking reads at `t`. **Base composition** (O6-ke-hybrid-6): as sized, a base is the hot set plus the support index, ≈ 32.0 TB, three-quarters of it support index (`71_X11` D10, worst case with no file sharing). `71_X11` D10 states no reason each base keeps its own support index; since the index is rebuildable from tables (REQ-X11-12), dropping it from bases and rebuilding citations on read is a cost option, not a correctness one. Warm-tier types are outside the sizing, so a base-pinned `product` enumeration has no base; both points go to the base reader's design (OQ-496, owner F5; §VII.5.7 DD-4).
- **Tenant partitions** (C3; SC-031, §XI.3; REQ-X9-17; ADR-077 item 6). With a corpus's `keExtraction: on`, tenant claims, statements, overlay links and tenant-scoped ids (`ent_t…`) live in tenant KE partitions keyed `(tenant scope, primary type, H(entity_id) mod n)`, never in shared partitions, bases or backups. Shredding and `t_safe` therefore stay per tenant, a tenant document delete withdraws the claims whose `source_key` names it (`69_X9` §1.7 DD4), and entity pages (view a) never render tenant facts. Withdrawal by commit does not reach a read bound at an older `K`, so every `scope.tenant` read also checks returned statements against the corpus's current tombstone watermark, per page and at any pin (REQ-O6-202). Tenant partitions keep no retained bases (Q-47(2); ADR-080 item 10; O6-ke-hybrid-1): a `scope.tenant` read binds a timestamp pin only, whatever `traversal_wall_s` it declares (REQ-X11-06), so base pins never cover tenant data and LT3 shreds no tenant base. A `scope.tenant` traversal longer than the timestamp-pin cap checkpoints and re-pins (REQ-I3-06), and the per-page tombstone check, which stays the visibility guarantee, runs at every pin. Tenant KE partitions are tenant corpus stores, CT-161 copy class 35 (Q-47(5); ADR-080 item 13): a document delete's bytes are purged ≤ 24 h after `t_tenant_del` with a byte-absence audit record and REQ-E5-24 receipts, a corpus or team delete crypto-shreds the DEK ≤ 24 h, and no hold defers either path; a copy under a legal preservation obligation moves to the sealed legal-records store first (Q-50; ADR-081 item 1).
- **Placement:** type groups sized by `g_type = max(⌈hot_bytes_type ÷ usable node RAM⌉, ⌈full-type scan ÷ 10 ms⌉)`, bin-packed at ≈ 300 buckets per node; `product` on one NVMe-tier node per warm replica, 2 + 1 replicas (ADR-030 items 1, 3).

### §VII.5.6 High-level design

1. **Write.** The commit service assigns one timestamp per KE transaction, group-commits per bucket and commits multi-partition transactions (merges) atomically; partitions apply the log in `ts` order and heartbeat watermarks; FC-2 is emitted from the revision outbox in `rev` order.
2. **Bind.** A plan binds one `K`: `K_R` for Search-family callers, `t_safe` over the exact scope for KE-native callers, or a cursor pin.
3. **Plan.** Type-check KQ against the registry; measure leaf and conjunction counts exactly, fan-out from degree counts, and sample post-hop selectivity; enumerate plans; choose direction.
4. **Execute.** Run index-driven joins at t; validate candidate rows at t; apply the deny set and the licence flags; re-plan at hop boundaries on large q-error.
5. **Respond.** Return yes and unknown rows, counts, `exhaustive` and coverage reasons, and record the explain record.
6. **On demand.** Bulk loads stage and activate at one `ts_b`; same-definition rebuilds swap per partition; definition changes go blue/green by replica.

**View shapes per Q-13 type** (D13; REQ-F5-29; REQ-A7-02; CT-070):

| Type | View shape | Lane | Re-fetch |
|---|---|---|---|
| company, person, publication | (a) entity pages through FC-2 and the renderer (§VIII.5) + (d) dedicated indexes from CT-207 | L6 → L7 | the page at its release; deterministic |
| place | (c) listings of ≤ 10 members (CT-208) + pages fetchable by id at `K_now` | L6 | same ids re-rendered at `K_now`; removed members dropped |
| flight-like (worked example) | (b) live stores (CT-210), render on request | live-store `seq` | deterministic from `(store_version, template)` |
| product (C3) | partitions on the warm tier (ADR-030 item 3); `entities[]` joins at `K_R` and Contents by id at `K_now` | L6, per tier | as the hot tier, at warm latency |
| custom (C2) | KE-only through Agent Monitors | L6 | at the cursor's pin |

```
 commit service (oracle, group commit, 2PC) ─▶ KE log per bucket (ts order) ─▶ FC-2 outbox (rev order) ─▶ §VIII.5
        │
        ▼ apply idempotently on (key, ts)
 ┌ entity partition servers (type groups) ┐  alias servers  geo servers   warm tier (product, NVMe)
 │ S statements · A attributes · G graph  │       │              │              │
 │ T series · V vectors · degree counts   │       │              │              │
 └──────────── watermark per partition-replica ─────────────────────────────────┘
        ▲                                       ▲
 router/planner: KQ ─▶ type-check ─▶ measure ─▶ plan ─▶ bind ONE K = (ts, D) ─▶ validate at t ─▶ explain
        ▲
 H2 (K_R) · Contents (K_now) · I3/I4 cursors · Agent Monitors · listing renderer
```

```mermaid
flowchart TD
  CS[commit service] --> LOG[KE log per bucket]
  LOG --> PS[entity partition servers]
  LOG --> AL[alias servers]
  LOG --> GEO[geo servers]
  LOG --> WARM[warm tier for product]
  LOG --> OUT[FC-2 outbox]
  OUT --> RND[entity-page renderer in VIII.5]
  PS --> WM[watermark table]
  WARM --> WM
  CALL[H2, Contents, jobs, Agent Monitors] --> RT[router and planner]
  RT --> WM
  RT --> PS
  RT --> AL
  RT --> GEO
  RT --> WARM
  RT --> EX[explain record]
```

### §VII.5.7 Deep dives

**DD-1 A typed IR with three-valued semantics** (`33_F5` D1, D2, D8; ADR-028 (e); ADR-023 item 5). *Discharges:* REQ-F5-01, REQ-F5-02, REQ-F5-03, REQ-F5-04, REQ-F5-08, REQ-F5-26, REQ-F5-27, REQ-F5-33, REQ-F5-35, REQ-F5-36. *Invariants:* INV-20, INV-21, INV-99, INV-15, INV-100, INV-97. Programs build KQ; natural language enters only through a registry-bound grounder whose ungroundable criteria become residuals for verification. Every expression denotes yes, unknown and no sets with Kleene connectives: a dispute, a straddling range, missing evidence or fully suppressed supports are unknown, and `no` comes only from contrary evidence or a scoped `NO_VALUE`. Counts never count unknown as yes, and "exhaustive" means over the known entities at K (INV-22). Candidate operators never return unvalidated rows. *Chose* an internal typed IR, with a GQL-style text form for debugging only; *switch when* never for a public KE query language (G1 B5).

**DD-2 One read timestamp per plan over co-located, watermarked partitions** (`33_F5` D3, D4, D5, D12; ADR-028; ADR-030). *Discharges:* REQ-F5-05, REQ-F5-06, REQ-F5-07, REQ-F5-19, REQ-F5-20, REQ-F5-21, REQ-F5-22, REQ-F5-32, REQ-X2-41. *Invariants:* INV-11, INV-98, INV-13, INV-8. D3 co-locates every KE projection of a bucket on one partition server with one watermark per partition-replica, so a leaf intersection never crosses services. `t_safe(scope)` = min over the plan's exact-scope partitions of the max over replicas of `w`. The exact scope is declared at admission by the plan's `scope.types` (CT-201) and does not grow at run time; a partition reached outside it is waited on ≤ 50 ms, then the branch fails with `backend_lag` (`33_F5` D5); a plan never mixes D values. A requested `bind: at(K)` above `t_safe(scope)` waits ≤ 50 ms, then fails with `backend_lag{K_read = t_safe}` and never binds lower, so a caller that asked for monotonic reads never receives `stale_bind`; it may retry with `fast` (§III.6.5 RM-KF; O6-ke-hybrid-7). The cost of per-plan scope is plain: one stalled partition of a common type holds back `t_safe` for every plan that declares that type, and those plans read older but consistent state; per-plan scope only keeps the stall away from plans that do not declare the type. Reads at any t in `[K_floor, w]` combine the base with delta entries `ts ≤ t`. The warm tier is placement, not semantics: same log, same watermark table, same `K_floor`, and L6 holds per tier. **The in-scope stall ladder** (`71_X11` D2; ADR-079 items 3–4, 11; O5-ke-query-3). A KE-native plan bound at `t = t_safe(scope)` is served silently while `now − t` ≤ the L6 p99 (30 s), with `coverage.reasons ∋ stale_bind{K_read, age_s}` until `t` reaches `K_floor` (≤ `ke_mvcc_window_h` + `ke_stall_tolerance_h` = 7 h), and refused with `backend_lag` below it (REQ-X11-03). `K_floor`'s fourth term, the stalled partitions' `w` clipped at 6 h past the MVCC window, buys that 7 h from the same delta budget that pays for Search's held cut (REQ-X11-15; §VIII.5.6). F5 re-seeds a partition whose every replica has stalled within 30 min (newest base plus log replay of a ≈ 3 GB partition), and a stall that recurs at the same `ts` is a poison record, quarantined for a compensating commit (REQ-X11-04). A 7 h-old view misses ≈ 0.3% of revisions at `H:entity_change_fraction_day` = 0.01. *Switch when* in-scope `stale_bind` responses exceed 0.1% of KE plans in a week: then an opt-in `limits.prefer_fresh_partial` for non-exhaustive plans. **The commit oracle** (`71_X11` D9; ADR-079 item 14; O5-ke-data-3) is rated at `H:ke_oracle_rating_ts_s` = 2×10⁵ timestamps/s, and demand is counted per plane (§VII.5.3: 37.5%). Group commit makes demand a function of bucket count, not load. Above 50% sustained an alarm fires; above 70% the switch order is to lengthen the group-commit time window (100 → 200 ms), then re-rate by benchmark, then an HLC variant (OQ-B3-05) (REQ-X11-14). An oracle per bucket range is rejected, because it loses the single commit order `t_safe` needs. *Chose* per-plan `t_safe` with replica max; *switch when* never to a global cut: one lagging partition would age every plan.

**DD-3 Measure first; spread hubs like postings** (`33_F5` D6, D7, D9, D14; ADR-024 item 4). *Discharges:* REQ-F5-10, REQ-F5-11, REQ-F5-12, REQ-F5-13, REQ-F5-14, REQ-F5-15, REQ-F5-16, REQ-F5-17, REQ-F5-18, REQ-F5-28, REQ-F5-34, REQ-A5-06. *Invariants:* INV-96, INV-97. Leaf predicates and single-type conjunctions are counted exactly from bitmaps (≤ 0.3 ms per dense AND on a company node), hop fan-out exactly from stored degree counts, and only post-hop selectivity is sampled under a per-tier budget. Plans over ≤ 8 relations are enumerated within ≤ 1 ms with index-driven joins; a hop whose q-error exceeds 10 re-plans the remainder (≤ 2 times). Reverse adjacency is a `(pred⁻¹, object)` posting term in the subject's partition, so "people who work at X" is a leaf set operation spread across partitions; `category_like` predicates are bitmaps and bounded-depth containment uses closure postings (CF-113). Frontier caps are 10⁴ on `auto` and 10⁵ on deep tiers, and a capped exact operator returns `exhaustive = false` with the true frontier size. Plan independence is the correctness invariant; shadow regret is a lower bound (ADR-024 item 4). Each class meets its p99 by the per-round budget of §VII.5.3, and per-class spans decompose latency by round (REQ-X11-07). At the design point a KE query costs `H:ke_cost_per_1k_queries` ≈ $0.0324 per 10³ list; RAM is the bill and CPU at peak is 2.4% (§VII.5.3). *Chose* measurement over estimation; *switch when* a type's per-node conjunction exceeds the tier's slack, then histograms plus sampling for that type.

**DD-4 Bulk loads, definition changes and stable enumeration** (`33_F5` D10, D11, D13; ADR-017; ADR-018; ADR-026). *Discharges:* REQ-F5-23, REQ-F5-24, REQ-F5-25, REQ-F5-29, REQ-F5-30, REQ-F5-31, REQ-A7-02. *Invariants:* INV-3, INV-12, INV-98, INV-14, INV-4. A billion-row load is built offline as staged rows and becomes visible with one activation commit at `ts_b`, conditional on every partition's readiness. Same-definition rebuilds swap per partition; a definition change (a new encoder generation) creates a new D and switches per region by fenced CAS after blue/green replica readiness, and the D+1 replica is ready before the migration's `verifying` state opens (ADR-017). D10's cursor pages by keyset over `(sort key, entity_id)` against a timestamp pin (≤ the MVCC window) or a base pin (≤ 7 days), freezes ranked lists at ≤ 10⁴ ids, re-checks the deny set per page and fails with `CURSOR_VERSION_EXPIRED` rather than restarting silently. Pages hold ≤ 1,000 items and are KP-5 plans (150/1,000 ms p50/p99 per page, PROPOSED); a cursor's idle TTL is 15 min (`33_F5` D10). A base pin reads the base only at its `base_cut`, from the colder path with no latency guarantee, so its pages carry state as old as that cut (`33_F5` §7.8); a timestamp pin reads base + delta at the pinned `ts` with the plan class's latency. No component is yet specified that executes a KQ plan against a retained base on the object store: no owner, page target, compute or request-cost line, or admission rule (REQ-X10-10 counts only router-held cursors). Q-47(3) rules the interim (ADR-080 item 11; O6-ke-hybrid-2): until F5 specifies that base reader with its page target, cost line and admission rule (OQ-496), every traversal binds a timestamp pin, and each base-pin case below is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id` (REQ-I3-06). **End of a ranked list** (`71_X11` D3; ADR-079 item 5; O5-ke-query-13). A ranked enumeration ends at its frozen list (≤ `ke_cursor_frozen_max` = 10⁴ ids): the last page carries `hasMore = false`, `exhaustive = false`, the plan's `recall_bound`, and `truncated_at = 10⁴` when candidates remained. Lists longer than 10⁴ belong in an exact keyset enumeration, which has no cap. A lost list is never recomputed, because candidate operators read their latest index and a recomputation could skip or repeat items (INV-14); the job re-pins and deduplicates by `entity_id` (REQ-X11-05). **Pin choice** (`71_X11` D4; ADR-079 item 6; O5-ke-query-4). The caller declares `traversal_wall_s` or `pin` at cursor open, because only the caller knows its pace: ≤ 1,800 s (half the MVCC window) takes a timestamp pin, longer a base pin. Undeclared, interactive callers and single agent steps take a timestamp pin, and Websets search and enrichment, Agent Monitors backfill and exports take a base pin. Page 1 returns `pin_kind` and, for a base pin, `base_cut` and `base_age_s` (REQ-X11-06, §III.9.1). An under-declared timestamp pin expires explicitly and is re-opened as a base pin. *Until OQ-496* (ADR-080 item 11, amending ADR-079 item 6): a declared `traversal_wall_s` above 1,800 s, `pin: base`, a base-pin class default and an under-declared pin's re-open all take a timestamp pin; on `CURSOR_VERSION_EXPIRED` the job resumes after its checkpointed keyset position at a fresh pin, and page 1 returns `pin_kind = timestamp`, which discloses the substitution (INV-8). INV-14's no-mixing then holds per pin segment: dedup on `entity_id` prevents duplicates, but an entity that changes between pins may appear in its later state (RK-313). A `scope.tenant` cursor takes a timestamp pin whatever it declares, and keeps doing so once the base reader exists, because tenant partitions keep no bases (ADR-080 item 10). **Hedging** (`71_X11` D5; ADR-079 item 8; O5-ke-query-11). KE partition RPCs are hedged at the sliding p95 of (partition group, op class), only to a replica with `w ≥ t`, within ≤ `H:ke_hedge_frac` = 5% per region; hedging is off under overload, when no second eligible replica exists, and for base-pinned reads, and one retry at the same `(t, position)` shares the budget. H2 neither hedges nor retries its call to the KE router: only the router knows which replicas satisfy `w ≥ t` (REQ-X11-08). *Switch when* KE RPCs exceed ≈ 10× today's (≈ 5.7×10⁵/s): tied requests inside the partition service. *Chose* staged activation; *switch when* never to loading through the live log: it would stall `t_safe` for hours.

### §VII.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Typed IR + grounder** (chosen) | no parser on the hot path; registry-typed; three-valued; modes explicit | — | — |
| GQL, SPARQL or SQL/PGQ on the wire | text parsing; two-valued; no partiality | debug text form only | — |
| **Co-located partitions per bucket + alias + geo** (chosen) | leaf intersections local; one watermark per partition | — | ADR-030 |
| One engine per backend | cross-service intersections; several watermarks | — | ADR-028 (c) |
| Company over all nodes | fan-out to every node | — | ADR-030 item 1 (CF-112) |
| **Measure + degree counts + sampling** (chosen) | estimates are wrong by orders of magnitude on correlated hops | type too large for exact counts | — |
| Learned cardinality or cost models | training is out of scope | never (HD-9) | — |
| **Base + timestamped delta** (chosen) | ≈ 9.1 GB/h of fine-grained history per replica (`H:ke_delta_fine_bytes_per_h`; `33_F5` N9 said 5.8 at v1) vs full copies | — | ADR-028 (b) |
| `K` = timestamp only | an encoder change alters candidates silently | — | ADR-028 (a), ADR-018 |
| Dual-maintain two entity-vector spaces | doubles RAM | — | ADR-018 |
| **`product` on a warm NVMe tier** | −$185k/month and fill 87% vs 98% when ruled (price book v1, superseded; Q-39(d)); hot-set fill 84.4% on 9 nodes at worksheet v4 | product query share warrants hot | ADR-030 (Q-39(d); amended by ADR-075) |
| Worst-case optimal joins | acyclic classes dominate | cyclic patterns become common (X3) | — |

### §VII.5.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Reverse hop from a 10⁶-employee company on `auto` | degree sum exceeds the hop cap before expansion | flip direction or semi-join; else `ke_partial` with the true frontier | INV-97 | F5-F1 |
| Estimate off 1000× | hop-boundary q-error > 10 | re-plan the remainder (≤ 2); regret recorded; results unchanged | INV-96 | F5-F2 |
| One replica stops applying | flat `w`; missing heartbeat; L6 alarm | route to the max-`w` replica; fence the stalled one | INV-11, INV-3 | F5-F3 |
| All replicas of a partition stall | regional `t_safe` flat for it | plans whose declared scope includes it bind at the stalled `t_safe` (older but consistent) under the ladder: silent ≤ 30 s, `stale_bind{K_read, age_s}` up to `K_floor` (≤ 7 h), refused with `backend_lag` below it (REQ-X11-03); re-seed ≤ 30 min (REQ-X11-04); a plan reaching it outside its declared scope waits ≤ 50 ms, then `backend_lag`; never a mixed read | INV-8, INV-11, INV-22 | F5-F4, X11-FD-2 |
| Promotion mid-pagination | cursor `base_id` ≠ current | serve the pinned base until TTL, then `CURSOR_VERSION_EXPIRED` | INV-14 | F5-F5 |
| Bad base | checksum or golden-query diff at validation | activation never fires; rebuild from tables | INV-3, INV-75 | F5-F6 |
| Crash between replica loads | readiness record incomplete | conditional activation; nothing visible early | INV-98 | F5-F7 |
| Merge across two partitions | property test at `ts_c ± 1` | primary-record 2PC; visible only at `w ≥ ts_c` | INV-11, INV-9 | F5-F8 |
| Grounder invents a relation | type checker rejects it | residual criterion → verification | INV-99, INV-20 | F5-F9 |
| Encoder mismatch | type check on `Similar` | route to the blue/green replica, or `generator_skipped` | INV-11 | F5-F11 |
| An L7 stall ages `K_R` | `now − K_R > 45 min` alarm | `K_floor` extends; beyond the delta budget, KE joins fail loud | INV-8, INV-11 | F5-F12 |
| Live-feed gap | missing `seq` | `stale_since` in the render; alarm | INV-13, INV-8 | F5-F14 |
| Every replica of one `company` partition stalls: (i) a stopped applier; (ii) a poison record | `ke_partition_stall_s`; `ke_stale_bind_rate` per type; the 80%-of-budget alarm | (i) re-seed from the newest base plus log replay ≤ 30 min; (ii) quarantine the record's transaction for a compensating commit and page F5; plans carry `stale_bind` from 30 s and are refused past 7 h if quarantine is withheld (`71_X11` D2) | INV-8, INV-11, INV-22 | X11-FD-2 |
| Owner router of a frozen ranked list killed at page 3; a second router drained | `ke_cursor_expired{reason}` | drained router: lists handed to the next-ranked router, cursors continue with no duplicate; killed router: `CURSOR_VERSION_EXPIRED{cursor_state_lost}`, the I3 re-pin deduplicates by `entity_id` (`71_X11` D3) | INV-14, INV-8 | X11-FD-3 |
| One replica of each KP-4 type group +50 ms | per-class p99 by round; hedge ratio per partition group | p95 hedges to replicas with `w ≥ t` within ≤ 5%; KP-4 p99 ≤ 400 ms; no hedge to a replica with `w < t`; under N−1 with no eligible replica the class p99 degrades and is disclosed by the per-class SLI, never by binding an older `t` (`71_X11` D5) | INV-11 | X11-FD-4 |

### §VII.5.10 Evolution

- **v0** (S1, one host, 10⁴ entities). One process holds S, A, G, T and V; an in-process geo array; a single-writer commit counter; the planner measures every leaf exactly; templates only, no grounder. KQ IR v1, three-valued semantics, `K = (ts, D)` and the keyset cursor exist from day one, so no contract changes later.
- **Design point.** Entity partition servers per type group, alias and geo services, the watermark table, base + delta, FC-2 and view (d) feeds, Search at `K_R`, KP-1…3 on `auto`; the warm tier for `product` (S7: product entities are C3, SC-036; F5 may stub the warm-tier mechanism from S1, REQ-X1-05). C1–C2 add places listings, the grounder, KP-4/KP-5, Agent Monitors, the change feed, as-of reads and live stores.
- **100×.** More buckets per type and larger type groups; RAM grows linearly; KE CPU, `H:ke_cpu_util_peak` = 2.4% of the primary region's three replicas at the design point, starts to set the replica count only at ≈ 21× today's load (`73_X13` D4; O5-ke-query-9), so at 100× replicas are sized by CPU as well as by availability; sampling budgets stay per plan; hubs grow faster than averages, so heavy-hitter tables and caps matter more. The IR, the semantics, read-at-t and plan independence do not change.
- **Deliberately not built:** a public KE query language (G1 B5); worst-case optimal joins (an X3 option); learned optimisers (HD-9); materialised inference beyond rebuildable closure postings.

### §VII.5.11 Observability & evaluation

- **Metrics:** per-operator estimated vs actual rows (q-error); planning time; re-plan count; shadow regret (a lower bound); `ke_partial`, `frontier_cap`, `sample_budget` and `backend_lag` rates; watermark lag and heartbeat age per partition-replica; `t_safe` per region; `now − K_R`; delta bytes; node fill; server-side p50/p99 per plan class and tier; warm-branch latency and `ke_partial` rate in the `entities[]` join (REQ-X1-05); cursor expiries as `ke_cursor_expired{reason ∈ ttl, promotion, cursor_state_lost, cap}`, `ke_ranked_truncated_rate` and `ke_cursor_pin_kind` (alarm when a caller class's timestamp-pin expiries exceed 1%); `ke_stale_bind_rate` per type, `ke_partition_stall_s` and `ke_reseed_duration_s`; per-round spans per plan class; hedge and win rates per partition group; `ke_oracle_ts_per_s{plane}` against `H:ke_oracle_rating_ts_s`; `ke_delta_bytes` against `ke_delta_budget_bytes` (alarm 80%); `ke_aligned_pin_age_s` (`71_X11` D1–D5, D7, D9).
- **SLIs:** lane L6 per region and tier (p50 ≤ 5 s, p99 ≤ 30 s), L7 for entity pages (§III.5; §XII.2).
- **Gate:** planner, statistics and cost-constant releases and every base promotion pass K1 gate class K (ADR-065) with REQ-F6-30's oracles and regret gate, and CT-354 verdicts at promotion.

### §VII.5.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F5-01 | S1 | fuzzed IR corpus → zero executions of an ill-typed plan | det | L1 | — |
| REQ-F5-02 | S1 | "no funding" and dispute fixtures → unknown; property test over `Not`/`And`/`Or` → Kleene tables | det | L1 | — |
| REQ-F5-03 | S1 | routing trace → baseline generators unaffected by inferred KE predicates (INV-21) | det | L1 | — |
| REQ-F5-04 | S1 | criteria fixture with an unmapped phrase → a residual, no text-match predicate | det | L1 | F5-F9 |
| REQ-F5-05 | S1 | trace audit → one K per plan; mixed-K plan → fails the type check | det | L1, L5 | — |
| REQ-F5-06 | S1 | stalled-replica drill F5-F3 → identical results | det | L3 | F5-F3 |
| REQ-X11-03 | S1 | X11-FD-2 → `stale_bind` from 30 s; refusal past `ke_mvcc_window_h + ke_stall_tolerance_h`; zero mixed reads | det | L3, L7 | X11-FD-2 |
| REQ-X11-04 | S8 (simulation at S1) | X11-FD-2 → (i) re-seed ≤ 30 min; (ii) poison record quarantined, no read past it | det | L4, L7 | X11-FD-2 |
| REQ-F5-07 | S1 | reads at random t in the window → match the reference evaluator; `now − K_R > 45 min` → alarm | det | L3 | F5-F12 |
| REQ-X11-15 | S8 (simulation at S1) | held-floor test at 6 h → every replica's delta ≤ budget and fill ≤ `ke_fill_max`; alarms name the holding term | det | L4, L7 | X11-FD-2 |
| REQ-F5-08 | S1 | stale-candidate injection → no stale positive | det | L3 | — |
| REQ-F5-09 | S1 | encoder-mismatch drill F5-F11; S-QC10 slice by selectivity bucket → pass | det + agentic | L3, L6 | F5-F11 |
| REQ-F5-10 | S1 | explain records → exact counts for ≥ 95% of KP-2/KP-3 leaves | det | L6 | — |
| REQ-F5-11 | S1 | golden set → frontier estimate equals the actual pre-dedup frontier | det | L1 | — |
| REQ-F5-12 | S1 | K1 slice → hop-operator q-error p90 ≤ 10 | agentic | L6 | — |
| REQ-F5-13 | S1 | planner micro-benchmark; operator-catalogue lint → pass | det | L1, L0 | — |
| REQ-F5-14 | S1 | drill F5-F2 → a re-plan and an unchanged result | det | L1 | F5-F2 |
| REQ-F5-15 | S1 | differential checker over golden and sampled queries → zero diffs per planner release | det | L6 | — |
| REQ-F5-16 | S1 | property test → no hanging inverse (with REQ-F1-16); hub in-edges → spread across sources' partitions | det | L1 | — |
| REQ-F5-17 | S1 | drill F5-F1 → passes | det | L1, L7 | F5-F1 |
| REQ-F5-18 | S1 | "companies in the US" → executes as a bitmap; closure rebuild diff → zero | det | L1 | — |
| REQ-F5-19 | S8 | deployment manifest check → co-located; point lookup → one partition RPC | det | L3 | — |
| REQ-F5-20 | S8 | placement report → C0–C2 type-scan plans touch ≤ 4 partition servers at the design point | det | L7 | — |
| REQ-F5-21 | S1 | out-of-order and duplicate-delivery tests (INV-13, INV-16); merge drill F5-F8 → pass | det | L3 | F5-F8 |
| REQ-X11-14 | S9 (demand telemetry and alarms from S1) | oracle telemetry per plane at the design-point load test → ≤ 50% use; F2 ≤ 20% | det | L7 | — |
| REQ-F5-22 | S1 | K2 lane dashboard → L6 per region within targets | det | L5, L7 | — |
| REQ-F5-23 | S1 | drill F5-F7 → passes; reads at `ts_b − 1` and `ts_b` → differ by exactly the load | det | L3 | F5-F7 |
| REQ-F5-24 | S1 | bad-base drill F5-F6 → passes; promotion record → carries `op_id` and epoch | det | L3 | F5-F6 |
| REQ-F5-25 | S1 | traversal under concurrent inserts, deletes, removals and promotion → no duplicate, skip or mix (INV-14) | det | L3 | F5-F5 |
| REQ-X11-05 | S1 (router hand-off clause at S8, simulation at S1) | X11-FD-3 → a drained router loses no cursor; a killed router's cursors expire with `cursor_state_lost`; the I3 re-pin delivers no duplicate `entity_id` | det | L3, L7 | X11-FD-3 |
| REQ-F5-26 | S1 | remove-then-read matrix rows for KE queries, cursors and change feeds (INV-4; plus the fragile case, ADR-028 (e)) → pass | det | L5 | F5-F10 |
| REQ-F5-27 | S1 | schema test → passes; H2 `PARTIAL_RESULTS` → maps `ke_partial` | det | L2 | — |
| REQ-F5-28 | S1 | gate record per release → present | det | L6 | — |
| REQ-F5-29 | S1 | declaration lint → passes; undeclared filter → rejected by the router before dispatch | det | L0, L1 | — |
| REQ-F5-30 | S1 | FC-2 reorder test → `rev` order kept; listing re-fetch → drops only removed members | det | L2 | — |
| REQ-F5-31 | S1 | manifest → view (d) components at `K_n`; zero duplicate embedding jobs | det | L4 | — |
| REQ-F5-32 | S6 | S-QC08 slice; drill F5-F14 → pass | det + agentic | L3, L6 | F5-F14 |
| REQ-F5-33 | S1 | forbidden-display fixture (with REQ-F2-25) → never renders | det | L5 | — |
| REQ-F5-34 | S9 | KE latency dashboard per class; auto p99 trace budget → within targets | det | L7 | — |
| REQ-X11-07 | S9 (per-round spans from S1) | design-point load test → each class's server-side p99 meets §VII.5.3; no round's p99 over its budget for 7 days | det | L7 | — |
| REQ-O6-202 | S7 | delete-then-page on timestamp-pinned and `stale_bind` tenant cursors, including the first page after a re-pin (no tenant bases: ADR-080 item 10) → the deleted document's statements absent from the next page within 30 s | det | L3, L4 | — |
| REQ-X11-08 | S8 (simulation at S1) | X11-FD-4 → KP-4 p99 ≤ 400 ms with one replica +50 ms; hedge ratio ≤ 5%; no hedge to `w < t`; no H2-level hedge on KE spans | det | L4, L7 | X11-FD-4 |
| REQ-F5-35 | S1 | strict-mode test → unindexed predicate rejected on interactive tiers | det | L1 | — |
| REQ-F5-36 | S1 | I1/I2 output lint → "known entities at K" wording | det | L0 | — |
| REQ-X2-41 | S1 | generation g+1 query against `D_g` → refused or routed to `D_{g+1}` | det | L3 | — |
| REQ-A7-02 | spec | spec review → each vertical's mode and re-fetch semantics specified (the view-shape table of §VII.5.6) | agentic | — | — |
| REQ-A8-11 | spec | spec review → each field mapped to a KE object (§VII.5.4) | agentic | — | — |
| REQ-A5-06 | spec | crosswalk rows #20–#29 → each phrase maps to a REQ (REQ-F5-01, REQ-F5-10…14, REQ-F5-21, REQ-F5-23…25, REQ-F5-34); cost per query → `H:ke_cost_per_1k_queries` | agentic | — | — |
| REQ-X11-13 | spec | every named `H:` id found in Appendix H v4; no "deferred to the worksheet" note left for O5-ke-query-5/-8/-9/-10/-12 or O5-ke-data-3/-14 | det | L0 | — |

**Part XIII walk REQs that exercise this section:** REQ-X1a-07 (the warm tier in the `entities[]` join budget, §XIII.1), REQ-X1b-02, -03, -04, -05 and -10 (renderer, `ke_cut` advance, attribute lexicon, band-0 items, naming; §XIII.2), REQ-X1c-10 (cursor release on cancel, §XIII.3), REQ-X1d-03 (KE-rendered documents beyond RM1, §XIII.4), REQ-X1e-10 (one encode per execution, §XIII.5), REQ-X1-05 and REQ-X1-09 (the warm tier and the `K_floor` budget, §XIII.6).

**Hardening hook** (`61_X4` §5.5 row "F1–F5 KE"; §XV.3). *Day-one hook:* KQ IR v1, three-valued semantics, `K = (ts, D)` and the keyset cursor. *Configured off at v0:* partition servers, alias and geo services, base + delta, replication, and the router hand-off (REQ-X11-05's S8 clause). *Simulation proof (N ≥ 2):* two partitions with their own watermarks and `t_safe` = min over partitions (ADR-028); a 6 h held floor over base + delta (REQ-X11-15); a two-router drain and kill (X11-FD-3). *Cashed in:* S8, S9 (REQ-X11-07 and REQ-X11-14 at the design-point load); the warm tier at S7.

### §VII.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **INFERRED** (E3 role description, CL-054, 2026-10-22): cost-based planning from cardinality estimates across graph, vector, full-text, time-series and geo backends in one plan, with the query language and planner decided greenfield.
> - **DOCUMENTED** (CL-009, as of 2026-11-29): library entity pages live in the same index as the open web.
> - **UNKNOWN** (CL-046, 2026-11-29): the planner, storage layout and consistency mechanism.


## §VII.6 Knowledge quality evaluation

### §VII.6.1 Problem & product contract

- **In scope.** The KE's measurement system: the metric ladder, the gate-slice registry, probability samples clustered by entity, the label store with its fit/eval split, judges as strata, ER, truth, coverage and currency evaluation, the four-tier regression gates on a frozen cut, planner oracles and regret, and label-hour allocation (`34_F6`).
- **Out of scope.** The shared gate runner, frozen cuts, replay harness and end-to-end retrieval slices (§XII.1); alarms and dashboards (§XII.2); annotation tooling and staffing (non-goals; X3 compares tools).
- **Assumptions.** ≈ 80 annotator-hours a day (hypothetical; Q-F); off-the-shelf judges independent of the extractor family (HD-9); a deterministic re-run on a frozen cut gives identical outputs (INV-2).
- **Hard part.** Certifying the quality of 10¹¹ facts and every release of five KE subsystems with a few thousand human labels a day, without letting a model or a fitted scalar grade its own homework.

It owes no public surface (publishing estimates is internal at C0; ADR-024 item 6). It gates every F1–F5 activation behind the surfaces of §I.5 and §I.6.

### §VII.6.2 Requirements

**Functional (top three first).**

- **REQ-F6-28 (MUST)** `stage: S1` Every F1–F5 activation CAS carries a CT-F6-4 gate record id, and activation without PASS or an unexpired waiver is refused. Waivers have an owner, a scope and an expiry of ≤ 14 days. *Acceptance:* a forced activation without a record fails. *(source: `34_F6`; ADR-024)*
- **REQ-F6-11 (MUST)** `stage: S1` Each sampled unit is assigned once to `fit` or `eval` by hash. Gates read only `eval`, and exports for fitting contain only `fit` (INV-F6-c). *Acceptance:* the partition checker on every gate record and export. *(source: `34_F6`; ADR-024)*
- **REQ-F6-06 (MUST)** `stage: S1` Every estimate is computed at a named KE frame cut (RM-KA) from probability-sampled units with stored inclusion probabilities (INV-F6-a). *Acceptance:* the estimator refuses a unit without π. *(source: `34_F6`)*
- **REQ-F6-01 (MUST)** `stage: S1` Quality is reported per rung (D1 table [§VII.6.7]) with rung-specific units. No gate uses a cross-rung aggregate. *Acceptance:* the CT-F6-5 schema has a required `rung`, and gate definitions reject aggregate metrics. *(source: `34_F6`)*
- **REQ-F6-03 (MUST)** `stage: S1` Statement precision is always reported and gated together with the accept rate. *Acceptance:* a truth gate record without an accept-rate result is invalid. *(source: `34_F6`)*
- **REQ-F6-04 (MUST)** `stage: S1` Gate slices are declared in a versioned registry (CT-F6-3), and every touched gate slice must pass (worst slice; G1 B16). *Acceptance:* a release failing one slice is refused even if the aggregate improves. *(source: `34_F6`)*
- **REQ-F6-05 (SHOULD)** `stage: S1` A monitor slice that alarms twice in 30 days is proposed for promotion to a gate slice. *Acceptance:* a registry change log entry. *(source: `34_F6`)*
- **REQ-F6-08 (SHOULD)** `stage: S1` Sampling is sequential in batches with a declared stop rule (target margin, max n). *Acceptance:* estimate records carry the stop reason. *(source: `34_F6`)*
- **REQ-F6-10 (MUST)** `stage: S1` Labels are immutable and keyed by `(unit, item_digest, rubric@v)`. Adjudication appends. *Acceptance:* an update API does not exist; adjudication creates a new label id. *(source: `34_F6`)*
- **REQ-F6-13 (MUST)** `stage: S1` Labels hold pointers and digests, not copied content. Removal hides evidence, and data-subject erasure deletes the labels and removes the unit from frames. *Acceptance:* an erasure test shows zero labels referencing the erased entity within RM2. *(source: `34_F6`)*
- **REQ-F6-14 (MUST)** `stage: S1` Judge verdicts never enter an estimate except through judge-defined strata or a declared PPI rectifier, and never become fit labels. *Acceptance:* the estimator accepts judge input only as a stratum key or with a rectifier sample id. *(source: `34_F6`)*
- **REQ-F6-15 (MUST)** `stage: S1` `judge_model@v` and `prompt@v` are pinned per gate definition and measured on gold anchors and 500 eval labels before use. *Acceptance:* the gate runner refuses an unmeasured judge version. *(source: `34_F6`)*
- **REQ-F6-16 (MUST)** `stage: S1` ER precision and recall are estimated from sampled entities (∝ size) and sampled mentions with design-aware ratio estimators. Naive benchmark metrics are never reported as estimates. *Acceptance:* the estimator unit tests reproduce the F3 bias example. *(source: `34_F6`)*
- **REQ-F6-18 (MUST)** `stage: S1` ER policy gates include paired-diff membership precision, false-merge rate on the diff, NIL-rate change, id churn and incremental-vs-batch disagreement (D6.8 [§VII.6.7]). *Acceptance:* the F3 policy activation carries all five results. *(source: `34_F6`; ADR-022)*
  - *Threshold (ADR-022 item 3 (iii); O4-fidelity-6):* the incremental-vs-batch disagreement gate passes at ≤ 0.5% of mentions (PROPOSED); the ADR's review trigger is a breach on two consecutive weekly bases.
- **REQ-F6-19 (MUST)** `stage: S1` Truth audits stratify by status and authority overlap and oversample contested and single-group accepted slots. *Acceptance:* the design record shows the strata. *(source: `34_F6`)*
- **REQ-F6-20 (MUST)** `stage: S1` Calibration exposure uses equal-mass 5-bin ECE ≤ 0.05, or intercept ±0.03 and slope [0.8, 1.2], on ≥ 500 eval labels per slice (CF-F6-1). *Acceptance:* a perfectly calibrated simulated slice passes ≥ 95% of the time. *(source: `34_F6`; ADR-024)*
- **REQ-F6-21 (MUST)** `stage: S1` Adversarial canaries run only in shadow scope on frozen-cut replays, and planted-value acceptance must not rise across `trust@v`. *Acceptance:* no canary claim appears in any shared-scope read; the gate record shows the rate. *(source: `34_F6`)*
- **REQ-F6-22 (MUST)** `stage: S1` Entity coverage is reported per type against named anchor populations and mention samples. Capture–recapture is reported only with an independence statement. *Acceptance:* coverage records carry `reference_population`. *(source: `34_F6`)*
- **REQ-F6-23 (SHOULD)** `stage: S1` Extractor recall gates use relative recall over a human-confirmed pool of old ∪ new ∪ judge-proposed claims. *Acceptance:* the pool id in the gate record. *(source: `34_F6`)*
- **REQ-F6-25 (SHOULD)** `stage: S1` Event panels measure `t_accept − t_event` (p50, p90) per type, and `P_now` is calibrated against re-verification outcomes. *Acceptance:* the panel report; CT-F6-7 hints to F4 when a bucket is off by > 5 points. *(source: `34_F6`)*
- **REQ-F6-26 (MUST)** `stage: S1` Release gates evaluate old and new versions on the same frozen cut. Untouched slices pass with no labels, and a weekly no-op re-run must produce an empty diff. *Acceptance:* the determinism canary. *(source: `34_F6`; ADR-024)*
- **REQ-F6-29 (MUST)** `stage: S1` v0 measures and reports the inputs B2 lacks: annotation costs c₁ and c₂, deff, judge agreement, contested and disputed shares, NIL share, merge rates and entity-primary shares. Label hours are budgeted by loop (D12 [§VII.6.3]). *Acceptance:* the v0 measurement report folds into `assumptions.csv`. *(source: `34_F6`; ADR-025)*

**Non-functional.**

- **REQ-F6-02 (MUST)** `stage: S1` Precision excludes `unverifiable` from the denominator and reports the unverifiable rate, which is gated (≤ 5% per gate slice, PROPOSED). *Acceptance:* a slice with 10% unverifiable fails its gate. *(source: `34_F6`)*
- **REQ-F6-07 (MUST)** `stage: S1` Statement and claim audits use entity-clustered two-stage sampling with m ≤ 5 per entity (PROPOSED), with stratification by slice, judge verdict and recency. *Acceptance:* sample-design records show stage-1 weights and m. *(source: `34_F6`)*
- **REQ-F6-09 (MUST)** `stage: S1` Labels are reused across frames while the item digest is unchanged, and baseline reservoirs keep ≥ min_n eval labels younger than 90 days per gate slice. *Acceptance:* the reservoir-age alarm at 120 days. *(source: `34_F6`)*
- **REQ-F6-12 (MUST)** `stage: S1` 10% double-labelling, 2% hidden gold anchors and a 20% blind fraction for ER membership. A rung with κ < 0.6 suspends its gates. *Acceptance:* the agreement report per rung per week. *(source: `34_F6`)*
- **REQ-F6-17 (MUST)** `stage: S1` Daily op-stream audits sample ≥ 200 merges and ≥ 50 splits, stratified by type, component size, bridge count and verifier involvement. *Acceptance:* the weekly false-merge estimate with its interval. *(source: `34_F6`)*
- **REQ-F6-24 (MUST)** `stage: S1` Monthly re-verification audits of accepted current statements, stratified by type × fact age, via CT-C2-03 `audit`. Blocked sources are reported as a bound. *Acceptance:* the currency report per bucket with `source_blocked` share. *(source: `34_F6`; ADR-024)*
- **REQ-F6-27 (MUST)** `stage: S1` Tier-2 paired-diff gates (ρ ≤ 10%) require the one-sided 95% lower bound of Δprecision ≥ −0.5 point and of Δrecall ≥ −2 points. Tier-3 floors require point ≥ floor and lower bound ≥ floor − 2 points with the minimum n of §1 [§VII.6.3]. One sequential top-up is allowed. *Acceptance:* gate records show tier, n, bounds and the top-up. *(source: `34_F6`; ADR-024)*
- **REQ-F6-30 (MUST)** `stage: S1` Planner, statistics and cost-constant releases pass the D11 [§VII.6.7] oracles (plan independence, reference evaluator, Kleene partition, removal) at zero diffs, p95 `regret_lower_bound` ≤ 1.5 per class slice and not > 10% worse than baseline, candidate recall ≥ baseline − 0.5 point, and grounding accuracy ≥ baseline − 1 point with zero typed-filter relaxations. Misses are attributed to knowledge, truth, plan or grounding gaps. *Acceptance:* the planner gate record. *(text as amended by ADR-024 item 4; `59_X2` ke-internal §3.7)* *(source: `34_F6`; ADR-024)*

| Non-functional REQ | Deep dive | Drill (§VII.6.9) | Metric (§VII.6.11) |
|---|---|---|---|
| REQ-F6-02 (unverifiable ≤ 5%) | §VII.6.7 DD-1 | F6-F1 | unverifiable rate per gate slice |
| REQ-F6-07 (m ≤ 5 per entity) | §VII.6.7 DD-1 | F6-F3 | design effect; margin achieved |
| REQ-F6-09 (reservoirs < 90 days) | §VII.6.7 DD-1 | F6-F10 | reservoir label age per slice |
| REQ-F6-12 (double labels, anchors, blind share) | §VII.6.7 DD-2 | F6-F5 | κ per rung; blind-vs-assisted gap |
| REQ-F6-17 (≥ 200 merges, ≥ 50 splits daily) | §VII.6.7 DD-3 | F6-F5 | op-stream audit counts and false-merge rate |
| REQ-F6-24 (monthly re-verification) | §VII.6.7 DD-3 | F6-F7 | currency by fact age; `source_blocked` share |
| REQ-F6-27 (tier-2 and tier-3 bounds) | §VII.6.7 DD-4 | F6-F6, F6-F10 | gate verdicts with bounds and n |
| REQ-F6-30 (planner oracles and regret) | §VII.6.7 DD-4 | F6-F8 | oracle diffs; `regret_lower_bound` p95 |

### §VII.6.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source | Scenario |
|---|---|---|---|---|---|---|
| Label capacity | 80 | annotator-hours/day | hypothetical | labels are the constrained resource; allocate by loop (D12) | `H:f6_label_hours_per_day` | design point |
| Clustered statement labels | ≈ 8,470/day (≈ 4,110 by simple random sampling) | labels | E5 hypothetical | entity-clustered sampling roughly halves cost | `34_F6` N7 | design point |
| Floor certification | ≈ 190 / 450 / 850 | eval labels per slice at floors 0.98 / 0.95 / 0.90 | E5 | the minimum n of §1 behind REQ-F6-27's tier 3 | `34_F6` §1 | design point |
| Paired-diff gate | ≈ 9 at ρ = 1%; 220 at 5%; 880 at 10% | labels per slice | E5 | label cost scales with ρ², so gate the diff | `34_F6` §1 | design point |
| Calibration noise floor | ≈ 0.034 (p = 0.9) | expected per-bin gap, 500 labels in 10 bins | E5 | 5 equal-mass bins or slope/intercept (CF-117) | `34_F6` §1 | design point |
| Expected staleness | 2.4% at 30 days, 14% at 180, 26% at a year | accepted values | E5 | currency is measured by re-verification | `34_F6` §1 | design point |
| Re-verification | ≈ 170/day, ≤ 5,000/month | `audit` fetches | E5 | an additive CT-086 reason | `34_F6` D9; ADR-024 item 5 | design point |
| Evaluation compute | $5,600 | USD/month | E5 | compute is negligible; labels dominate | `H:ke_eval_compute_usd_month` | design point |

The thirteen `f6_*` rows of `34_F6` §1 were not imported into the worksheet (v2, carried into v3 and v4, where DI-310 stays "applied (part)"); only label hours and evaluation compute were (`62_X5` §1.3; DI-310).

### §VII.6.4 Interfaces / API

**Core entities.**
- **Slice:** `(rung, key, kind ∈ {gate, monitor}, min_n, floor, tolerance)`.
- **Frame:** a population definition at a named KE cut.
- **Sample unit:** a draw with stored inclusion probabilities and a fixed `fit` or `eval` partition.
- **Label:** immutable, keyed `(unit, item_digest, rubric@v)`.
- **Gate record:** a verdict per slice with bounds, n and any waiver, written to K1's gate records (CT-345; CT-214 is merged into it, §III.15.1) and read by every F1–F5 activation CAS and K2.

**Produced** (§III.15): CT-211 label record and store (→ F2, F3, F4, K1, K2); CT-212 audit task feed (→ the review UI shared with F3); CT-213 gate-definition registry (→ the K1 runner and F1–F5 release tooling); CT-215 quality estimates feed; CT-216 KE golden query suite and reference answers (→ F5, K1); CT-217 quality hints (advisory, rate-limited).

**Consumed:** CT-180, CT-189, CT-198 telemetry and CT-203 plan explain records (guards and slice keys); CT-196 explanations (shown to annotators); KE as-of reads at a frozen cut (§III.12); CT-086 `RecrawlRequest` with reason `audit`; CT-016 or the LLM gateway for judges, charged to `ke_quality` (INV-6); the deny set (CT-071).

### §VII.6.5 Data model

- **Records:** `slice`, `frame`, `sample_design`, `sample_unit`, `label`, `judge_verdict` (never a label), `estimate`, `gate_definition`, `gate_record` (`34_F6` §4).
- **Keys:** labels by `(unit, item_digest, rubric@v)`; a label is valid for every frame whose item has the same digest, which makes reuse safe.
- **Partition:** each unit hashed once to `fit` or `eval` at first draw and never reassigned.
- **Retention and erasure:** labels hold pointers and digests, not content; removal hides evidence; data-subject erasure deletes labels and removes units from frames (REQ-F6-13); no tenant data in frames (INV-106).
- **Logical vs physical:** a small relational store beside the KE tables; frames are as-of reads, not copies.

### §VII.6.6 High-level design

1. **Standing measurement.** Weekly per-slice estimates from reservoirs refreshed within 90 days.
2. **Release gating.** For each F1–F5 release: replay old and new on one frozen cut; untouched slices pass label-free; label the diff (tier 2) or certify floors (tier 3); write the gate record that the activation CAS requires.
3. **Structural streams.** Daily merge, split and mint audits; flagged slots.
4. **Re-verification.** Monthly fact-currency audits through `audit` fetches, event panels and `P_now` calibration.
5. **Planner oracles.** Plan independence, a separately implemented reference evaluator, Kleene partition, removal and monotonicity, label-free from day one.

```
 telemetry (CT-180, CT-189, CT-198, CT-203) ─▶ tier-1 guards and slice keys
 frames at KE cut ─▶ judge pass (strata) ─▶ sampler (entity-clustered / mention / pair-IS)
        ─▶ audit tasks (CT-212) ─▶ labels (CT-211; fit | eval) ─▶ estimators with intervals ─▶ CT-215
 re-verification: CT-086 `audit` fetch ─▶ currency labels ─▶ P_now calibration (F4)
 planner oracles: plan independence · reference evaluator · Kleene partition · removal
        └──────────────▶ K1 gate runner (frozen cuts, replay) ─▶ gate record ─▶ activation CAS (F1–F5)
```

```mermaid
flowchart TD
  TEL[F2-F5 telemetry] --> GU[tier-1 guards]
  FR[frames at a KE cut] --> JD[judge strata]
  JD --> SM[probability sampler]
  SM --> TK[audit tasks]
  TK --> LB[labels, fit or eval]
  LB --> ES[estimates with intervals]
  LB --> FIT[fit exports to F2, F3, F4]
  RV[audit recrawls] --> LB
  OR[planner oracles] --> GR[K1 gate runner]
  ES --> GR
  GU --> GR
  GR --> REC[gate record]
  REC --> CAS[F1-F5 activation CAS]
```

### §VII.6.7 Deep dives

**DD-1 A ladder of estimands measured by probability samples** (`34_F6` D1, D2, D3). *Discharges:* REQ-F6-01, REQ-F6-02, REQ-F6-03, REQ-F6-04, REQ-F6-05, REQ-F6-06, REQ-F6-07, REQ-F6-08, REQ-F6-09. *Invariants:* INV-101, INV-102. The D1 table has nine rungs, each with its own unit and estimator: extraction fidelity, claim truth, linkage, clusters, statements (with accept rate), coverage, currency, explanations and plans; no gate uses a cross-rung aggregate, and `unverifiable` leaves the precision denominator and is gated itself. Gate slices live in a versioned registry and the worst touched slice decides (G1 B16). Audits are two-stage samples clustered by entity (m ≤ 5), stratified by slice, judge verdict and recency, sequential with a stop rule, and stored with inclusion probabilities. *Chose* entity-clustered samples; *switch when* the measured intra-entity correlation exceeds 0.3, then a smaller m.

**DD-2 Labels as a versioned asset; judges as strata** (`34_F6` D4, D5, D13; ADR-024 item 3). *Discharges:* REQ-F6-10, REQ-F6-11, REQ-F6-12, REQ-F6-13, REQ-F6-14, REQ-F6-15. *Invariants:* INV-103, INV-101, INV-106, INV-4. Each unit is hashed once to `fit` or `eval`; gates read only `eval`, and exports for fitting F2 calibrators, F3 bands and F4 anchors contain only `fit`. Adjudication appends; double labels, hidden gold anchors and a blind fraction keep agreement measured, and a rung with κ < 0.6 suspends its gates. LLM judges split the frame into strata that humans label by Neyman allocation, so estimates stay unbiased whatever the judge's quality (≈ 2.7× effective sample in the worked case); judge verdicts never become labels. *Chose* judges as strata; *switch when* judge agreement on anchors exceeds 99% per rung, then a declared PPI rectifier on continuous metrics.

**DD-3 ER, truth, coverage and currency need their own estimators** (`34_F6` D6, D7, D8, D9; ADR-022; ADR-024 items 1, 5). *Discharges:* REQ-F6-16, REQ-F6-17, REQ-F6-18, REQ-F6-19, REQ-F6-20, REQ-F6-21, REQ-F6-22, REQ-F6-23, REQ-F6-24, REQ-F6-25. *Invariants:* INV-101, INV-105, INV-103, INV-7. ER precision comes from sampled entities and recall from sampled mentions with design-aware estimators, plus daily op-stream audits of merges and splits; D6.8's ER policy gates add NIL-rate change, id churn and incremental-vs-batch disagreement. Truth audits oversample contested and single-group accepted slots, always report accept rate beside precision, and expose probability only after the calibration test of REQ-F6-20. Coverage is against named anchor populations, never fill rate. Currency is measured by monthly re-verification fetches stratified by fact age and by event panels. Adversarial canaries run only in shadow replays. *Chose* three coverage estimators side by side; *switch when* an independent census of a type appears, then census recall.

**DD-4 Four-tier gates on a frozen cut, and planner oracles** (`34_F6` D10, D11, D12; ADR-024 items 2, 4; ADR-065). *Discharges:* REQ-F6-26, REQ-F6-27, REQ-F6-28, REQ-F6-29, REQ-F6-30. *Invariants:* INV-104, INV-3, INV-12, INV-96. Old and new versions run on one frozen cut; untouched slices pass with no labels, and a weekly no-op re-run must give an empty diff (the determinism canary). Tier 1 is label-free guards; tier 2 labels the paired diff when ρ ≤ 10%; tier 3 certifies absolute floors with the minimum n of §1 for new or large changes; tier 4 is calibration and special gates; one sequential top-up is allowed and waivers expire within 14 days. The D11 oracles gate planner releases at zero diffs, with shadow regret treated as a lower bound and misses attributed to knowledge, truth, plan or grounding gaps. The activation CAS refuses without a PASS or an unexpired waiver. Label hours are budgeted by loop (D12). *Chose* paired diffs; *switch when* ρ exceeds 10% of a slice, then floors.

### §VII.6.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Entity-clustered two-stage samples with strata** (chosen) | ≈ 2× cheaper per label at equal margin; unbiased | intra-entity correlation > 0.3 → smaller m | — |
| Simple random samples of triples | identifying the entity dominates cost | — | — |
| **Judges as strata** (chosen) | unbiased whatever the judge; 2–3× efficiency | anchor agreement > 99% → PPI | ADR-024 |
| Judges as labellers | biased per item | never for gates | — |
| **Paired diff + floors + guards** (chosen) | label cost ∝ ρ² on small changes | ρ > 10% → floors | ADR-024 item 2 |
| Fresh re-audit per release | thousands of labels per release | — | — |
| Online A/B for KE releases | no click signal for facts; users absorb regressions | never | — |
| 10-bin ECE at 500 labels | noise floor ≈ 0.034 | ≥ 2,000 labels per slice → 10-bin ECE | ADR-024 item 1 (CF-117) |
| Naive ER benchmark metrics | badly biased (52% true vs > 80% naive) | never | — |
| Fill rate as coverage | no reference population | never (monitor only) | — |
| Shadow regret as a certificate | it is a lower bound | — | ADR-024 item 4 (CF-120) |

### §VII.6.9 Failure modes & drills

| Fault | Detection (metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Rubric change without a bridge study | estimate step change at the rubric boundary | revert to the old rubric for gates; run the bridge | INV-102 | F6-F1 |
| Fit labels leak into a gate | gate record shows fit-partition ids; partition checker fails | void the gate; re-run on eval; roll back the activation | INV-103 | F6-F2 |
| Judge silently upgraded | anchor agreement drops | pin `judge@v`; re-measure; designs stay unbiased | INV-101 | F6-F3 |
| Non-deterministic extractor (ρ = 30% on a no-op) | weekly determinism canary shows ρ > 0 | block gates for that kind; fix seeding or caching | INV-104, INV-2 | F6-F4 |
| Anchored reviewers pass a hub false merge | blind-vs-assisted gap > 3 points | targeted audit; F3 split; report as bounds | INV-9 | F6-F5 |
| Precision up, accept rate down 8 points | paired accept-rate rule fails | waiver with an owner, or revise the policy | INV-8 | F6-F6 |
| Re-verification sources blocked in a country | `source_blocked` share spikes | publish currency as a bound; no retry storm | INV-6 | F6-F7 |
| Planner maps unknown rows to yes | Kleene-partition oracle overlap ≠ ∅ | the activation CAS refuses the release | INV-15, INV-96 | F6-F8 |
| Erasure of a labelled person | K3 erasure event | labels deleted; frames recomputed | INV-4 | F6-F9 |
| Release storm needs ≈ 5k labels in a week | label queue age over target | priority order; reservoir refresh paused and alarmed; no gate bypass | INV-3 | F6-F10 |

### §VII.6.10 Evolution

- **v0** (S1, 10⁴ entities). Gate slices small enough to label nearly exhaustively; one rubric per rung, simple random samples, Wilson intervals, guards plus floors; planner oracles from day one (they need no labels); the label store and partitions exist from the first label so v0 labels stay usable. v0 measures what B2 lacks (REQ-F6-29).
- **Design point (C0).** ≈ 350 gate slices, 80 h/day, entity-clustered samples with judge strata, paired-diff gates, re-verification.
- **100×.** Slices grow roughly linearly; monitor slices use shrinkage across siblings for estimation while gates keep per-slice tests; judges take more triage; label hours grow sub-linearly because paired diffs dominate release cost.
- **Deliberately not built:** a trained quality model (HD-9); a public per-entity quality score (ADR-024 item 6, internal at C0); online A/B for KE releases.

### §VII.6.11 Observability & evaluation

- **Metrics:** estimates with intervals per rung and slice (CT-215); unverifiable rate; κ and anchor accuracy; blind-vs-assisted gap; reservoir label age; label queue age and hours by loop; gate verdicts, waivers and their expiry; determinism-canary ρ; op-stream false-merge rate; currency by fact-age bucket; oracle diffs and `regret_lower_bound`.
- **SLIs:** gate-health alarms and label-queue age are K2's (§XII.2); F6 reads lanes L8–L10 and L6 as tier-1 guards.
- **Gate:** F6 defines the class K gate matrix that K1 runs for every F1–F5 artifact (ADR-065; §XII.1). F6's own gate definitions and rubrics change only through a bridge study (drill F6-F1).

### §VII.6.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome | Kind | Test layer (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-F6-01 | S1 | CT-215 schema → `rung` required; gate definitions → reject aggregate metrics | det | L0 | — |
| REQ-F6-02 | S1 | slice with 10% unverifiable → fails its gate | det | L6 | — |
| REQ-F6-03 | S1 | truth gate record without an accept-rate result → invalid | det | L6 | F6-F6 |
| REQ-F6-04 | S1 | release failing one slice → refused even if the aggregate improves | det | L6 | — |
| REQ-F6-05 | S1 | two alarms in 30 days → a registry change-log entry | det | L4 | — |
| REQ-F6-06 | S1 | unit without π → refused by the estimator | det | L1 | — |
| REQ-F6-07 | S1 | sample-design records → stage-1 weights and m present | det | L1 | — |
| REQ-F6-08 | S1 | estimate records → carry the stop reason | det | L1 | — |
| REQ-F6-09 | S1 | reservoir age → alarm at 120 days | det | L6 | — |
| REQ-F6-10 | S1 | label store → no update API; adjudication → a new label id | det | L1 | — |
| REQ-F6-11 | S1 | partition checker on every gate record and export → passes | det | L1 | F6-F2 |
| REQ-F6-12 | S1 | agreement report per rung per week → produced | agentic | L6 | — |
| REQ-F6-13 | S1 | erasure test → zero labels referencing the erased entity within RM2 | det | L4 | F6-F9 |
| REQ-F6-14 | S1 | estimator → judge input only as a stratum key or with a rectifier sample id | det | L1 | — |
| REQ-F6-15 | S1 | unmeasured judge version → refused by the gate runner | det | L1 | F6-F3 |
| REQ-F6-16 | S1 | estimator unit tests → reproduce the F3 bias example | det | L1 | — |
| REQ-F6-17 | S1 | weekly false-merge estimate → published with its interval | agentic | L6 | — |
| REQ-F6-18 | S1 | F3 policy activation → carries all five results | det | L6 | — |
| REQ-F6-19 | S1 | truth audit design record → shows the strata | det | L6 | — |
| REQ-F6-20 | S1 | perfectly calibrated simulated slice → passes ≥ 95% of the time | det | L1 | — |
| REQ-F6-21 | S1 | canary claims → absent from every shared-scope read; gate record → shows the rate | det | L6 | — |
| REQ-F6-22 | S1 | coverage records → carry `reference_population` | det | L1 | — |
| REQ-F6-23 | S1 | gate record → carries the pool id | det | L6 | — |
| REQ-F6-24 | S1 | currency report per bucket → with `source_blocked` share | agentic | L6 | F6-F7 |
| REQ-F6-25 | S1 | panel report → produced; bucket off by > 5 points → CT-217 hint to F4 | agentic | L6 | — |
| REQ-F6-26 | S1 | determinism canary → empty diff on the weekly no-op | det | L6 | F6-F4 |
| REQ-F6-27 | S1 | gate records → tier, n, bounds and the top-up shown | det | L6 | — |
| REQ-F6-28 | S1 | forced activation without a record → fails | det | L3 | — |
| REQ-F6-29 | S1 | v0 measurement report → folds into `assumptions.csv` | agentic | L6 | — |
| REQ-F6-30 | S1 | planner gate record → present with oracle, regret, recall and grounding results | det | L6 | F6-F8 |

**Part XIII walk REQs that exercise this section:** REQ-X1d-11 (the walks run as golden tests in the evaluation harness, §XIII.4) and REQ-X1-09 (the `K_floor` alarm F6 reads before joins fail loud, §XIII.6).

**Hardening hook** (§XV.3). See §XV.3, row F6 (`70_X10` D11; REQ-X10-12; closes O4-separation-7's F6 share). Day-one hook, contract unchanged: the CT-213 gate-definition registry (CT-F6-3), CT-211 immutable labels keyed `(unit, item_digest, rubric@v)` with the hash `fit`/`eval` partition (REQ-F6-10, -11), stored inclusion probabilities (REQ-F6-06), a gate-record id on every F1–F5 activation CAS (REQ-F6-28) and frozen-cut replay (REQ-F6-26). Configured off at v0: judge-stratified estimates and PPI rectifiers as estimate inputs, which wait for the LLM gateway (S2; `70_X10` D11). REQ-F6-14 and -15 are S1 guards on those inputs (the estimator and the gate runner refuse them unless stratified, rectified and measured) and hold from S1, so they are not off paths; REQ-F6-24's monthly `audit` fetches run from S1 at v0 scale through CT-086 (REQ-C2-19, S0) and are not an off path either (O6-decomposability-9; the §XV.3 F6 row is Part XV's share). Simulation proof (N ≥ 2): two release candidates (an F3 policy and an F4 `trust@v`) gated concurrently on one GC-4 frozen cut with planted defect rates; each activation CAS succeeds only with PASS or an unexpired waiver, the planted regression is refused, a no-op re-run gives an empty diff, and no `eval` unit appears in a `fit` export. Cashed in at S1 (gates at v0 scale), S2 (judge strata), S8 and S9. The K1 row (§XII.1) still carries the gate records and the activation CAS that F6's definitions ride.

### §VII.6.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **INFERRED** (E3 role description, CL-512, 2026-06-14): "labeled evals for extraction and resolution, per-source coverage and correctness metrics, and lineage that pinpoints which source or stage broke".
> - **INFERRED** (E3 role description, CL-513, 2026-10-22): evals that "show when a plan returns wrong results or misses ones it should have found"; a planner that "proves it chose well".
> - **UNKNOWN** (CL-046, 2026-11-29): sampling, labelling, thresholds and gate mechanics.
