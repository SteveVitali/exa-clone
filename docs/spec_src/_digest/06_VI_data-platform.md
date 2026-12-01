# Digest: Part VI — Data platform and incremental computation

Companion digest of `docs/spec_src/06_VI_data-platform.md` (row O8, Q-43(d)). It adds no facts and defines no
requirements. Every `§` anchor resolves to a heading of the full spec (`docs/exa-clone-spec.md`); every `H:` id is a
line of `docs/design/capacity/capacity_output.md` (worksheet v4, price book v2, GCP), quoted at the design point.

## 1. What this Part owns

Part VI is the shared storage-and-computation plane under every stack (§VI.0). It owns the observation layer, the
content store and the version index (E1, §VI.1); the derived-column dataflow (E2, §VI.2); the shared model-serving
plane with batch GPU (E3, §VI.3; Q-38 C5); change propagation and the fresh path (E4, §VI.4); and backfill,
migration and removal purges (E5, §VI.5). Truth is table-centric: the commit is the only atomic act and doubles as
the outbox, messages are doorbells, and positions over version histories are the authority (§VI.0). Logical keys
cross versions while physical addresses never do, keys over immediate inputs make recomputation minimal, and every
publication is one fenced, forward-only pointer with at most two live versions (§VI.0). Tenant-private corpus
documents (C3) are not observations: they never enter the observation table, P-OBS, the version index or the shared
packs (§VI.1; ADR-077). Since round 3 their stores (segments, payload and content records, tenant KE partitions) are
CT-161 copy class 35, with per-store purge receipts under REQ-E5-24 (Q-47(5); ADR-080 item 13; §VI.5.5).

## 2. Contracts

Owners per the contracts map (§III.15.5); each is described in its section's item 4.

| Section | CT | One-line interface |
|---|---|---|
| §VI.1.4 | CT-074 · CT-021 | `ObservationCommitted` (+ head advance) · `ObservationCommitted` / `HeadAdvanced` events |
| §VI.1.4 | CT-017 | version index (table/API) for Snapshot search and contents |
| §VI.1.4 | CT-129 · CT-130 | blob read `get(ref)` · table cut record |
| §VI.1.4 | CT-131 · CT-132 | table commit operation · retention root registration |
| §VI.2.4 | CT-068 | FC-1 docs → KE change feed |
| §VI.2.4 | CT-134 · CT-135 | derived-column registry and desired-generation register · work descriptor |
| §VI.2.4 | CT-136 · CT-137 | candidate output (row-id-tagged column file) · binding and fragment summary |
| §VI.2.4 | CT-138 · CT-139 · CT-140 | derivation completion (version ranges) · impact plan · lineage query |
| §VI.3.4 | CT-016 · CT-307 | model gateway API · encode profile on CT-016 |
| §VI.3.4 | CT-141 · CT-142 · CT-143 | model registry entry · serving profile · runtime descriptor |
| §VI.3.4 | CT-144 · CT-145 · CT-146 | model set `M` · regional readiness report · batch execution contract |
| §VI.3.4 | CT-147 · CT-148 | pool pressure signal · GPU usage record |
| §VI.4.4 | CT-149 · CT-150 · CT-073 | commit announcement (doorbell) · keyed feed log · change-feed cursor |
| §VI.4.4 | CT-151 · CT-152 · CT-153 | work-queue contract · pressure register · outbox relay |
| §VI.4.4 | CT-154 · CT-155 · CT-156 | replication stream and replicated cut · broadcast table · propagation stamps |
| §VI.5.4 | CT-157 · CT-158 · CT-159 | migration record · migration events · repair order |
| §VI.5.4 | CT-160 · CT-133 · CT-162 | removal closure · purge execution and receipt · purge plan and receipt |
| §VI.5.4 | CT-161 · CT-163 | copy-class registry · PurgeLog (read by every restore and replay path) |
| §VI.5.4 | CT-164 · CT-165 | derived suppression request · schema version register |

## 3. Invariants

One-line texts are the register's (§III.14.3). Enforced in this Part:

- INV-51 physical addresses stay local (§VI.1.7.2).
- INV-53 presence ≠ validity; INV-54 alignment by identity; INV-55 keys from immediate inputs; INV-56 acyclic derivation (§VI.2.7).
- INV-57 read isolation: write work never degrades reads; INV-58 no silent model substitution; INV-60 canary-verified batch outputs (§VI.3.7).
- INV-61 notification is never the authority; INV-62 dedup horizons cover replay; INV-63 backpressure never drops accepted work; INV-64 no upstream coupling across stacks or regions (§VI.4.7).
- INV-59 bound model sets are served in region (Rule T: every bindable set servable on in-sync replicas); INV-65 serving completeness during change; INV-66 at most two live versions (§VI.5.7.1, §VI.5.7.2).
- INV-69 revoked artifacts are never bound or reused (§VI.2.7.2, §VI.5.7.3).
- INV-52 purge completeness over registered copy classes; INV-67 migrations never shrink removal coverage; INV-68 removal closure within RM2 (§VI.5.7.4).

Frame invariants it upholds: INV-1 (amended), INV-2, INV-3, INV-4, INV-11, INV-12, INV-13, INV-16, INV-24.

## 4. Key decisions

| Decision | Rejected alternative | Where |
|---|---|---|
| Create-only packs of self-describing records | one object per payload (PUT bill; small objects cannot tier) | ADR-001; §VI.1.8 |
| Two-dimensional fragments, merge-on-read, stable row ids: a backfill writes only its column | copy-on-write wide files | ADR-007; §VI.1.7.2 |
| The commit point is a table version, not a message | a post-commit feed writer (crash window) | ADR-011, ADR-031; §VI.1.7.1 |
| A thin control layer over the table (registry, in-table bindings, planner) | orchestrator-held state; a stream processor with two-phase-commit sinks | ADR-011; §VI.2.8 |
| Readiness from version ranges and explicit states, never a watermark or column presence | column presence as completeness | ADR-011; §VI.2.7.3 |
| One model plane, two pool families, whole-GPU ownership with lending | shared GPUs with priority only (a backfill raises query p99) | ADR-019, ADR-017; §VI.3.7.1 |
| Reserved GPU block (calendar mode) + Spot + lending for migrations | a standing 4,000-GPU fleet | ADR-017; §VI.3.7.4 |
| Doorbells over version logs; hold-then-degrade at H = 90 s | a broker as system of record; blocking buffers between planes | ADR-010, ADR-011; §VI.4.7.1, §VI.4.7.3 |
| Dual-write, ordered backfill, staged gates and a per-request atomic switch; tiered 72 h bake | two-space rank fusion; in-place reindex | ADR-016, ADR-017, ADR-018; §VI.5.7.2 |
| Purges ride compaction with a forced deadline (D_force = day 20); PurgeLog replay before serving | rewriting every touched segment each cycle (67.9 TB/day per copy); clear-text escrow | ADR-049, ADR-048, ADR-053, ADR-078 item 11; §VI.5.7.4 |
| Explicit lifecycle of crawl history to the cold class (Coldline), with a K4 read-fee alarm per Snapshot QPS band | a warmer class (Nearline) below the Snapshot-QPS crossover; access-driven auto-tiering (random Snapshot reads reset it) | ADR-007 as amended by ADR-078 item 12; see REQ-X10-15; §VI.1.8 |
| A tenant corpus or team delete is crypto-shredding (per-corpus DEK destroyed ≤ 24 h, invisible within RM1 under CT-071 `tenant_corpus`); a tenant document delete runs on the corpus tombstone log, not the purge cycle, and the corpus compaction purges its bytes ≤ 24 h after `t_tenant_del`; corpora join the cutover gating set, so Rule T extends to corpus segment sets | per-document CT-071 records for tenant deletes | ADR-077; see REQ-X9-21; §VI.5.2, §VI.5.5 |
| Tenant corpus stores are copy class 35 with byte-absence audit records and REQ-E5-24 receipts; stored job-output quotes of a deleted tenant document (class 21) are rewritten ≤ 24 h; no hold defers a tenant's own delete, exports included, and a copy under a legal preservation obligation moves to the sealed legal-records store instead (Q-50); only `policy`, `legal_takedown` and `court_order` reach tenant uploads (counsel confirmation open, OQ-478) | keeping corpus stores outside the registry; holds deferring a tenant delete (the W6 default) | Q-46(e), (g); Q-47(5); Q-50; ADR-080 items 5, 7 and 13; ADR-081 item 1; §VI.5.5 |

## 5. Numbers

| Quantity | Value (design point) | Line |
|---|---|---|
| Static payload ingest | 268.4 TB/day | `H:payload_ingest_per_day` |
| Observation-table row commits | 127,927 rows/s | `H:stage_observation_commits_per_s` |
| Crawl history: total · standard · cold class | 60.8 PB · 10.1 PB · 50.7 PB | `H:history_bytes`, `H:history_hot_bytes`, `H:history_cold_bytes` |
| Content store per region · GETs behind the cache | 447.0 TB · 43,254 GET/s (cache 22.4 TB) | `H:content_store_region`, `H:content_gets_per_s`, `H:content_cache_region` |
| Version index | 43.9 TB | `H:snapshot_index_bytes_total` |
| GPUs provisioned: write (C0) · read | 448.0 · 335.0 (read busy 77.3) | `H:write_gpus_provisioned`, `H:read_gpus_provisioned`, `H:read_gpus_avg` |
| L1i crawl → retrievable: p50 · p99 · fresh p50 | 300.0 s · 1,800 s · 120.0 s | `H:slo_l1_p50_s`, `H:slo_l1_p99_s`, `H:slo_l1_fresh_p50_s` |
| Hold window · fresh class cap | 90.0 s · 0.1 | `H:hold_window_s`, `H:fresh_stage_cap` |
| Replication per secondary | 76.6 TB/day ≈ 7.09 Gbit/s | `H:repl_bytes_per_day`, `H:repl_gbps` |
| Full re-embed: GPU-h used · block booked · lifecycle | 181,309 · $1.02M · $1.32M over 247.0 h | `H:backfill_gpu_h`, `H:reembed_cost_block_booked`, `H:migration_lifecycle_usd`, `H:migration_lifecycle_h` |
| Annual migration budget | $2.64M | `H:migration_annual_budget_usd` |
| Crawl-history cost · Snapshot cold-class read fees · cold-class crossover | $437.4k/month · $59.0k/month · 275.4 QPS | `H:cost_history`, `H:cost_snapshot_cold_reads`, `H:snapshot_cold_crossover_qps` |
| Removal volume (hypothetical) · D_force | 1.00×10⁶ URLs/month · 20.0 days | `H:removal_urls_per_month`, `H:purge_force_deadline_days` |
| Effective T2 base compaction interval, mean · worst | 15.2 · 13.5 days | `H:purge_compaction_interval_days_mean`, `H:purge_compaction_interval_days_min` |
| Deadline-advanced rewrite, worst · forcing every touched segment (rejected) | 2.33 TB/day · 67.9 TB/day per copy | `H:purge_extra_rewrite_bytes_max`, `H:purge_forced_all_bytes_per_day` |
| KE feed drain after an F2 outage | 0.667 days per outage day | `H:ke_drain_days_per_outage_day` |

Sources: §VI.1.3, §VI.2.3, §VI.3.3, §VI.4.3, §VI.5.3 (the removal and purge figures are worksheet v4's DI-272…276 lines).

## 6. Build

- **S0-D Observation layer** (§VI.1): P-OBS, content heads, table cuts, retention roots, the version index and the
  bootstrap importer. **S0-E Dataflow** (§VI.2, §VI.4, §VI.5): the registry and in-process planner, doorbells as a
  version-log poll, the local FC-1 feed, the migration skeleton, the copy-class registry, synchronous purge and the
  canary purge in CI. **S0-H** (§VI.3 with §VIII.2): one GPU co-hosting encode, rerank, highlights and embedding,
  with the registry, model sets and the class register. Most of the Part's REQs carry `stage: S0`; seven are S5
  (the second region) and a few are S6 or S8. Round 2 adds the Snapshot read-fee alarm at S6 (see REQ-X10-15) and the
  purge-deadline compaction report at `S8 (simulation at S0)` (see REQ-X10-09).
- **Hardening hooks** (§XV.3):
  - E1: day-one P-OBS order, the fenced commit API, retention roots; proof is S = 2 shards with a fenced zombie writer (INV-12); cashed in S8 (§VI.1.12).
  - E2: day-one `artifact_key`, the binding condition, CT-134…140; proof is replay with duplicates, reordering and worker loss reaching one state (REQ-A6-13); S8 (§VI.2.12).
  - E3: day-one CT-016 envelope, model sets, certificates, the class register; proof is two pools with lending and `repair` protected (REQ-X2-42); S8, S9 (§VI.3.12).
  - E4: day-one doorbells, the keyed feed, apply-if-newer, `RESYNC_REQUIRED`; proof is doorbell loss and a restart beyond retention (INV-61, INV-62); S8, S5 (§VI.4.12).
  - E5: day-one migration record states, the copy-class registry, the PurgeLog; proof is a crash at each migration state and Rule T at 2 and 3 replicas (REQ-X2-31); S3, S5, S8 (§VI.5.12).

## 7. Where to read next

- §VI.0 — the five recurring patterns, the paths served and the seams.
- §VI.1.7.1 — the commit point is a table version, not a message.
- §VI.2.7.2 — commit ≠ activation, and the binding condition.
- §VI.3.7.1 — read isolation by whole-GPU ownership and lending.
- §VI.4.7.2 — exactly-once in preference order.
- §VI.5.7.2 — the re-embed runbook: Rule T, ramps and a tiered bake.
- §VI.5.3 — removal volume, D_force and the deadline-advanced rewrite.
