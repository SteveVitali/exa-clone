# 73_X13 — Worksheet v4: the O6 regeneration (review-deferred capacity lines and the X9–X11 hand-offs)

**Stream:** X (O6 delta round, wave W6)
**Ledger rows covered:** X13
**Researched:** 2026-11-30
**Author:** X13 row worker (Claude Opus 5.5)
**Depends on notes:** `69_X9`, `70_X10`, `71_X11`, `72_X12`, `65_X6`, `49_I5`, `28_E5`; ADR-054, ADR-055 as amended by ADR-075, ADR-077, ADR-078, ADR-079; Appendix E rows O5-crawl-17, O5-end-to-end-9, O5-hybrid-4, O5-hybrid-21, O5-ke-data-3, O5-ke-data-14, O5-ke-query-5, -8, -9, -10, -12
**Confidence overall:** high for the arithmetic (every figure is a worksheet line that `capacity.py --check` reproduces); medium for the inputs, most of which are E5 hypotheticals carried over from X9–X11 and labelled as such.

## Verdict

- **Worksheet v4 · price book v2 is generated** as one whole-worksheet step (ADR-054 item 1). The provenance pin reads "Worksheet **v4** · price book **v2**" (INV-191).
  - `capacity_output_v3.md` is the frozen copy of v3, made byte-identical before any edit.
  - The report now shows the v3 design value beside v4, not v2 (AWS).
  - `capacity.py --check` passes, and the usage check reports **no unused non-display assumption**.
- **Size of the change.**
  - 135 new assumption rows (24 `param` and 6 `slo` display rows among them) and 130 new derived lines. The worksheet now has 683 assumptions and 562 derived lines.
  - 2 assumptions retired (`ke_backends_touched`, `ke_shards_touched`) and 1 derived line retired (`ke_subrequests_peak` → `ke_partition_rpcs_peak`).
  - 11 DI rows move from unapplied to applied, applied (part) or registered. 41 new disposition rows are added (DI-X9-1…17 and targets, DI-X10-1…8, DI-X11-1…10, DI-395, DI-130, and three X13 bookkeeping rows).
- **Coverage.** Every capacity line the review deferred now exists:
  - O5-crawl-17, O5-end-to-end-9, O5-hybrid-4, O5-hybrid-21, O5-ke-data-3, O5-ke-data-14, O5-ke-query-5, -8, -9, -10, -12, and the §VII.1.3 support-index marker;
  - plus X9's, X10's and X11's capacity inputs.
  - X12 handed over no capacity input. Its `compat` syndicated-copy expansion (≤ 5 members per key) needs no line: expanded members count inside `numResults`, so hydrations per request stay bounded as before, and the rerank window is unchanged (D1 below).
- **No new GCP price was read.** Every new price row comes from price book v2's own sources, already read in `65_X6` (S-X6-07, S-X6-08). These are Hyperdisk Balanced capacity, Coldline Class B and retrieval, and Nearline storage, Class B and retrieval. The Hyperdisk price above the free IOPS baseline is still not read.
- **Design point.** Node, GPU and replica counts at the design point are unchanged. Money moves only by the new lines:
  - **Infrastructure:** $11.5M → **$11.6M/month list** (+$88k, +0.77%) and $5.86M → **$5.95M committed** (+1.5%). The three new cost items carry no commitment.
  - **Total COGS:** $14.7M → **$14.8M list**, and $9.09M → **$9.18M committed**.
  - **Per 10³ requests:** $1.40 → **$1.41** at list.
  - **The three items:** the KE support index on Hyperdisk Balanced ($10.6k), retained KE bases at worst case ($16.7k), and Snapshot cold-class read fees ($59.0k). The read fees sit inside `cost_history`, as REQ-E1-14 requires.
- **Budgets.** `bud_lite_sum` rises 188 → 197 ms and `bud_lite_slack` falls 12 → 3 ms (ADR-078 item 10).
- **Prior scenario.** The A6 prior scenario's KE fleet falls from 24 + 5 to 14 + 3 replicas. This is forced by replacing the 12-units-per-query product with per-plan-class RPCs (ADR-079 item 15).
- **Tenant-private corpora** are a **scenario column outside the base**. The design point's 1,000 hypothetical corpora cost **$254k/month list** ($128k committed), 2.2% of infrastructure. ADR-077 cites ≈ $0.2M; the difference is the 1 GiB-per-replica floor, whole nodes per region and the opt-in KE line (D2).
- **Hand-off figures corrected** (D5). Each correction is small:
  - near-dup lookups 43,816/s, not 43,866;
  - the KE delta headroom 538 GB per replica, not 542 GB;
  - corpus embedding 1,714 tokens per doc, not 1,709;
  - a 30.42-day worksheet month in the removal lines, not 30.44.
- **`gen_appendices.py` accepts v4 without a code change.** Its check is `worksheet ≥ 2` and `price book ≥ 2`; it does not hard-code v3.
  - A dry render reports `H_version = worksheet v4 · price book v2`, 562 derived lines and 683 assumption rows, ≈ 106 KB. That is inside X12's new 60–130 KB target.
  - Two prose strings in the generator and its `H_LABEL` table go stale (Open questions 2–3).
- **No ADR-080 is written.** The brief limits this row to the worksheet files and this note, and forbids ADR edits. Each new line is disposed of by ADR-077, ADR-078 or ADR-079, or, for DI-level bookkeeping, by this note (ADR-054 item 1 allows the owning file to dispose of DI-only items).
  - The one stale ADR sentence is ADR-054 item 8 as amended by ADR-075: "the next regeneration (the measured mix) is v4". It is returned to the coordinator (Open question 1).

## 1. Scope, inputs and method

**Inputs read** (files only; no web fetch in this row; read 2026-11-30 between 21:55Z and 22:20Z):

- `docs/research/_meta/briefs/X13.md`, `_COMMON.md` (v3), `docs/research/CONVENTIONS.md`, and ledger row X13 with rulings Q-5, Q-33, Q-37, Q-38, Q-43, Q-44 and Q-45 in `docs/research-ledger.md`.
- `69_X9` §1.3 (back-of-envelope), Open questions, and Register deltas "Design inputs (for X13)". X9 has no section titled `## Capacity inputs for X13`; these are its equivalent.
- `70_X10` §Capacity inputs for X13, D5, D8, D13, D14, D15, and its spec allocation.
- `71_X11` §Capacity inputs for X13, D5, D6, D8, D9, D10, and its spec allocation.
- `72_X12` Verdict, D1 and D8. It has no capacity section.
- `65_X6` F3 and F4 (price book v2's Hyperdisk, Titanium SSD IOPS and Cloud Storage rows) and its source list (S-X6-03, -07, -08, -18, -19).
- `49_I5` §1.1–§1.3, `28_E5` D11 and REQ-E5-21 (grep only), ADR-054, ADR-075, ADR-077 (header and consequences), ADR-078 items 1–12, and ADR-079 items 1–15.
- Appendix E rows 92, 103, 116, 133, 140, 151, 158, 161, 162, 163 and 165 (`94_appendix-E_review-dispositions.md`).
- `docs/spec_src/tools/gen_appendices.py` (the H generator and `H_LABEL`), and the spec anchors listed in §5 (grep plus a short window per hit).

**Method.**
1. Copy `capacity_output.md` to `capacity_output_v3.md` (byte-identical; `cmp` clean).
2. Edit `assumptions.csv`: new rows carry value per scenario, unit, E-class, source, rationale and disposing DI/ADR, marked `(new v4)`; changed rows carry `v3: …`. Edit `capacity.py` (new lines in the group where each belongs, two new groups 14–15, validation checks, and the report's previous-version column) and `di_dispositions.csv`.
3. Run `capacity.py`, then `capacity.py --check`.
4. Compare every derived line of v3 and v4 in all three scenarios with a scratch script that loads both versions' sources.
5. Dry-run `gen_appendices.py --only H --check` and an in-memory render of Appendix H. Nothing under `docs/spec_src/` was written.

## 2. Decisions

### D1 — The version, the pin and the comparison column

**Decision:** `worksheet_version` = 4 and `price_book_version` = 2. The pinned price book is unchanged: no new GCP price is read, and the six new price rows are price book v2 rows already read in `65_X6` (F3: Hyperdisk Balanced $0.080 per GiB-month, S-X6-07; F4: Coldline Class B $0.01 per 1,000 and retrieval $0.02/GiB, Nearline $0.010 per GiB-month, Class B $0.001 per 1,000 and retrieval $0.01/GiB, S-X6-08). Each carries its source id and the `65_X6` retrieval stamp, as ADR-075 records rows.
- `capacity_output_v3.md` is frozen.
- `capacity.py` reads the previous version's design column through `prev_output(wv)`. That is `capacity_output_v2_aws.md` when wv ≤ 3, and `capacity_output_v{wv−1}.md` otherwise. So v4 shows v3 beside it, and v5 will show v4 without another code change.
- The headline keeps four columns (quantity, previous, current, unit), which is the shape `gen_appendices.py` reads.

**Why the X12 items need no line.** `72_X12` D1 (ADR-076 item 1) expands syndicated members after the rerank cut and before the `numResults` cut, and each member counts in `numResults`. Hydrations per request therefore stay ≤ `numResults`, as before, and the rerank window still holds only representatives. `/context` (`72_X12` Verdict; ADR-076 item 8) is a façade over the code-context recipe, so its load sits inside `qc09_share`.
**Invariant:** INV-191 (one pin per output).
**Failure mode:** a later regeneration forgets to freeze the previous output. `prev_output` then reads a missing file and the comparison column shows "(new)" everywhere, a visible symptom. *Mitigation:* the regeneration rule's first step is the copy (brief task 1).
**Options considered:** (a) keep v2 (AWS) as the comparison column; (b) show both v2 and v3; (c) show v3 only (chosen).
**Why not the others:** (a) hides what O6 changed. (b) widens an eight-column table for no reader: v3's own output keeps the v2 column.

### D2 — Tenant-private corpora: a scenario column, sized with the pool floor and per-region bin-packing

**Decision:** X9's populations (DI-X9-1…17, all hypothetical) enter as group 15, **"scenario column outside the base"**, as `69_X9` Open question 5 asks. Nothing in the group feeds `cost_total_ex_llm`. The cost-driver table gains a scenario row.
- **Sizing rules.**
  - A class uses the T0 layout below `corpus_profile_threshold_docs` (10⁷) and the T1 layout at or above it (REQ-X9-03).
  - Each corpus replica takes max(bytes, `corpus_min_alloc_gib` × GiB). That is the floor, DI-X9-13.
  - Pool nodes per region are ⌈allocated RAM × replicas per region ÷ node usable RAM⌉, at least the replica count. Replicas are bin-packed across a region's nodes with anti-affinity, so one copy need not own whole nodes.
- **Design-point result:**

| Quantity | X9's figure | v4 line | Why it differs |
|---|---|---|---|
| Corpus docs | 1.87×10⁹ | `corpus_docs_total` 1.87×10⁹ | — |
| Index RAM per copy (bytes) | 4.69 TB | `corpus_ram_bytes_per_copy` 4.69 TB | — |
| Pool nodes | ≈ 11 RAM + ≈ 7 NVMe (fractional, 4 copies) | `corpus_pool_nodes_ram` 7 + `corpus_pool_nodes_nvme` 4 per region; 22 in all | The floor adds 0.64 TB per copy (600 small corpora at 1 GiB); whole nodes per region |
| Index cost, list | ≈ $164k (bytes × per-GiB price) | `scenario_corpus_index_list` $207.4k | Floor and whole nodes |
| Storage | ≈ $3.8k | `scenario_corpus_storage_list` $3.79k | — |
| Embedding churn | 85 GPU-h/day, ≈ $28k | `corpus_embed_gpu_h_day` 85.4 | 1,714 tokens per doc (D5) |
| Opt-in KE | not costed | `corpus_ke_gpu_h_day` 41.5 GPU-h/day | DI-X9-12 needs a reading line |
| Total, list | ≈ $0.2M (ADR-077) | `scenario_corpus_list` **$253.9k** (2.2% of infrastructure); `scenario_corpus_committed` $128.4k | The rows above |
| COGS per 10⁶ doc-months | $249 (T0) / $48 (T1) | `corpus_cogs_ram_per_mdoc_month` $248.8 / `corpus_cogs_nvme_per_mdoc_month` $48.4 | — |

**Options considered:** (a) fold corpora into the base at the hypothetical populations; (b) a scenario column with X9's bytes-only per-GiB pricing; (c) a scenario column with the floor and whole nodes (chosen).
**Why not the others:** (a) commits the base to a market no signal supports (X9 Open question 5; ADR-077 "hypotheticals until X13 and K1 replace them"). (b) understates a pooled tier at small scale. The floor is a stated rule (REQ-X9-03), and nodes are bought whole.
**Invariant:** the base total excludes every `scenario_*` line (as for the standby, 99.99% and Bigtable scenarios).
**Failure mode:** a tenant mix dominated by small corpora makes the floor dominate the pool. *Detect:* `corpus_ram_alloc_ram_profile` ÷ `corpus_ram_bytes_per_copy` rising. That is ADR-077's revisit trigger ("the pool floor dominates pool cost").
**Embedding at list.** Embedding and KE GPU-hours are priced at list. X9 runs them in write-pool troughs (`H:write_troughs_gpus` 74), so their marginal cost may be ≈ 0, and the scenario is an upper bound on that term.

### D3 — The new base lines, and the folds they force

**Decision:**
- **The new lines.**
  - `cost_ke_support` (ADR-079 item 13) and `cost_ke_bases` (DI-205, worst case: 14 bases per region with no early collection) are new INFRA lines with no commitment multiplier.
  - The Snapshot read fees (`cost_snapshot_cold_reads`, $59.0k) are a derived line *inside* `cost_history`. REQ-E1-14 says "`cost_history` includes read fees", and its acceptance is "`capacity.py --check` shows the read-fee line". X10 had proposed a separate INFRA line.
- **The folds these force.**
  - `object_storage_bytes` adds `ke_base_bytes_retained` (bases are object-store bytes; +1.4%).
  - `cost_total_ex_llm_1yr` adds the two KE lines at list.
  - The scenario columns carry the KE support volumes of the replicas they add. The US-standby column also carries one region's bases.
- **The input value.** `snapshot_qps` is 50 at the design point (hypothetical, DI-235) and 0 in v0 and the A6 prior scenario, which has no Snapshot surface.

**Why:** a new placement (Hyperdisk per KE node) and a new stored population (bases) apply wherever KE replicas or object-store totals are counted. Leaving them out of the scenarios would understate exactly the region they size.
**Options considered:** (a) the new costs as an "outside the base" table; (b) in the base at their worst case (chosen); (c) bases at an "expected" figure.
**Why not the others:** (a) breaks REQ-E1-14 and X11's "net cost delta". (c) has no measured collection rate; `71_X11` D10 says only "lower".
**Invariant:** INV-191; REQ-E1-14.
**Failure mode:** `snapshot_qps` passes `snapshot_cold_crossover_qps` (≈ 275 QPS) and Coldline stops being the cheaper cold class. ADR-007's revisit trigger now reads that line (ADR-078 item 12).

### D4 — KE partition RPCs replace the sub-request product; replica sizing reads KE CPU

**Decision:**
- **The RPC line.** `ke_partition_rpcs_peak` = `ke_qps_peak` × `ke_rpcs_per_ke_query` = **54,625/s**, unhedged. ADR-079 item 15 reads "≈ 54,600/s at peak, replacing 150,000". `71_X11`'s capacity table wrote the hedge factor into the same id, so the hedged figure gets its own line, `ke_partition_rpcs_peak_hedged` = 57,356/s.
- **CPU and replicas.** `ke_cpu_vcpu_peak` = (hedged RPCs × `ke_cpu_ms` 2 + `ke_qps_peak` × (1 + 0.4) ms) ÷ 1000 = 132.2 vCPU. Replica sizing reads that line instead of `sub-requests × ke_cpu_ms`.
- **Result.** At the design point, replicas stay at `min_replicas_*` (3 + 2), and `ke_cpu_util_peak` is 2.4% (7.1% on one replica, 4.2% with us-east4 taking all). In the A6 prior scenario (20,000 KE QPS, peak factor 5), primary replicas fall 24 → 14 and secondary 5 → 3, which takes $102k/month off that scenario's KE fleet.
- **Retired.** `ke_cpu_ms` keeps its value with the new unit (per partition RPC). `ke_backends_touched` and `ke_shards_touched` retire.
- **The hot set.** `ke_hot_bytes` keeps its v3 formula. Its four terms are printed as their own lines for O5-ke-query-9: entity vectors 1.77 TB, FTS 0.52 TB, adjacency 1.11 TB, statement index 4.15 TB, plus `er_hot_bytes` 0.48 TB = 8.03 TB.

**Invariant:** none changed. A design-point replica count that moved would have been a forced change to report. None moved.
**Failure mode:** the hypothetical plan mix (DI-X11-5) is wrong by a lot. The replica line stays at its floor until KE CPU passes ≈ 50% of three replicas' vCPU, ≈ 21× today. *Metric:* `ke_cpu_util_peak` against measured spans.

### D5 — Reconciliations of hand-off arithmetic

| Line | Handed over | v4 | Cause |
|---|---|---|---|
| `near_dup_lookups_per_s` / `_peak` | 43,866 / 57,025 (`70_X10` D5) | **43,816 / 56,961** | 3.786×10⁹ ÷ 86,400 = 43,816. Probes (1.14×10⁶) and the IOPS share (29%) are unchanged at their printed precision |
| `removal_urls_per_cycle`, `removal_urls_per_week` | 1.15×10⁵ (÷ 30.44 days) | 115,068; 230,137 | The worksheet month is `hours_per_month` ÷ 24 = 30.42 days |
| `removals_per_t2_segment_week` | ≈ 363 | 363.0 | Written as removals per week × docs per segment ÷ `served_docs`. This equals X10's form under uniform removal and needs no segment count (v0 has fewer docs than one segment) |
| `ke_delta_headroom_bytes` | 542 GB (`71_X11`) | **538.0 GB** (budget fill 32.1%) | X11 subtracted a rounded hot set (8.03 TB, not 8.034 TB) |
| `ke_partition_rpcs_peak` | 54,625 or 57,356 (two readings) | 54,625 unhedged; 57,356 in `_hedged` | D4 |
| `corpus_embed_tokens_per_doc` | 1,709 | **1,714** | `embed_tokens_per_day` ÷ `docs_embedded_per_day` = 3.061×10¹² ÷ 1.786×10⁹ |
| `snapshot_cold_read_share` | ⅚ (an assumption) | derived: 1 − `history_hot_days` ÷ `history_retention_days` = 0.833 | It follows retention instead of restating it |
| `purge_force_deadline_days` | `pin_horizon_days` 7 (new id) | reads the existing `pin_retention_days` (7) | Same concept, `28_E5` D11's "pin horizon (7 d)". One id avoids drift; its rationale now says arithmetic reads it |
| `extract_backfill_reserve` | cited by X11 as existing | **added** (0.15; ADR-025 item 1) | v3 had no such row |
| Snapshot read fees | a separate INFRA line (X10) | inside `cost_history` | D3, REQ-E1-14 |

### D6 — Sizing the CPU-extractor drain (X11's hand-off "which X13 sizes")

**Decision:** `ke_drain_cpu_vcpu_h_per_outage_day` = `ke_eligible_per_day` × (`proc_vcpu` ÷ `stage_parse_per_s`) ÷ 3,600 = **52,543 vCPU-h per outage day**, and `ke_drain_cpu_usd_per_outage_day` = **$792** on C3 Spot (`cpu_spot_mult` 0.354).
- **Why an upper bound.** No worksheet line carries the KE CPU extractors' own cost per document. The D-stage's whole parse + extract + classify CPU per payload-bearing doc (31 ms) bounds it, because the CPU extractors are a subset of that work over the same claim projection.
- **What it means.** A 9-day outage drain is ≤ ≈ $7k of Spot CPU, so the Spot surge `71_X11` D6 relies on is not a capacity question.
**Options considered:** (a) leave it unsized; (b) an upper bound from an existing line (chosen); (c) invent a CPU-extractor cost per doc.
**Why not the others:** (a) drops a named hand-off. (c) would be an unsourced number.
**Failure mode:** CPU extractors turn out dearer than the D-stage per doc (for example wrapper-heavy pages). *Switch when* F2 reports a measured extractor CPU per doc. That becomes an `assumptions.csv` row (REQ-B2-16).

### D7 — Labels, and what the Appendix H generator needs

**Decision:**
- **Labels.** `capacity.py` takes the three labels that `gen_appendices.py`'s `H_LABEL` carries "until the next regeneration": `history_cold_bytes` (O4-consistency-17, O4-coverage-11), `fetch_nodes_provisioned` (O5-crawl-10, with X10's "a CPU floor, not the crawl-cell count") and `sweep_days` (O5-crawl-12). It also relabels `ke_support_index_bytes`, whose placement is now ruled.
- **The generator.** The version check needs no edit (`MIN_WORKSHEET = 2`, `MIN_PRICE_BOOK = 2`).
**What this row does not change:** `gen_appendices.py`. The brief allows only a version-check edit, and none is needed. The stale prose and the now-redundant `H_LABEL` entries go to the appendix step (Open questions 2–3).

## 3. New-line table

Every new line, grouped by family, with its design-point value as printed in `capacity_output.md`. 135 assumption rows (`assumptions.csv`, marked `(new v4)`, each with value per scenario, unit, E-class, source, rationale and disposing DI/ADR) and 130 derived lines. v0 and prior values are in the output. Population-like inputs scale for v0 and prior: `removal_urls_per_month` by `served_docs`, ER rates by `entities`, and bucket and job counts at reference-build values. `snapshot_qps` is 0 outside the design point.

| Family | New assumptions (design point) | New derived lines (design point) | Source → disposing DI / ADR | Review item closed |
|---|---|---|---|---|
| Crawl cells and the gateway | `crawl_vbuckets` 4,096 vbuckets; `handover_quiet_s` 33.0 s; `cell_spool_s` 600.0 s; `user_conn_reserve_factor` 2.00; `user_class_ceiling` 0.1; `gateway_bg_stop_cpu` 0.85; `gateway_bg_resume_cpu` 0.75; `gateway_user_wait_p99_alarm_ms` 100.0 ms | `crawl_cells_provisioned` 42.0 cells; `crawl_cells_active` 39.0 cells; `vbuckets_per_cell` 105.0 vbuckets; `cell_gateway_cpu_util_peak` 55.6%; `cell_loss_deferred_attempts` 97,305 attempts; `cell_spool_bytes` 162.8 GB; `user_conn_reserve_per_cell` 280.0 slots | 70_X10 D1, D2 → DI-X10-1, DI-X10-2; ADR-078 items 1–2 | §IV.4.7.4 open-topology GAP (O5-crawl-3); O5-crawl-6 |
| Template prediction | `host_templates` 1.00×10⁶ templates; `template_shapes_per_host` 3.00 shapes; `template_shape_row_bytes` 48.0 bytes; `template_pred_support_min` 20.0 URLs; `template_pred_purity_min` 0.95; `template_pred_miss_max` 0.05 | `template_shape_rows` 3.00×10⁶ rows; `template_shape_bytes` 144.0 MB | 70_X10 D3 → DI-X10-3; ADR-078 item 3 | O5-crawl-5 |
| 429 signals beyond one host | `domain_429_hosts_min` 3.00 hosts; `cdn_429_domains_min` 20.0 domains; `cdn_429_baseline_mult` 3.00; `cdn_raise_freeze_h` 1.00 h | — | 70_X10 D4 → DI-X10-4; ADR-078 item 4 | O5-crawl-9 (parameters only) |
| Near-duplicate lookups | `dense_node_iops` 3.90×10⁶ IOPS | `near_dup_lookups_per_s` 43,816 lookups/s; `near_dup_lookups_peak` 56,961 lookups/s; `near_dup_probes_peak` 1.14×10⁶ probes/s; `near_dup_iops_share` 29.2%; `near_dup_table_inserts_per_s` 413,360 entries/s | 70_X10 D5 → DI-X10-5; ADR-078 item 11 | O5-crawl-17; §V.3.3 coordinator item |
| Removal volume and purge rewrite | `removal_urls_per_month` 1.00×10⁶ URLs/month; `purge_cycle_days` 3.50 days; `rm2_days` 30.0 days; `purge_gc_delay_h` 48.0 h; `purge_verify_days` 1.00 days; `purge_pack_rewrite_days` 3.00 days; `t2_base_segment_ram_gb` 37.0 GB; `t2_dead_growth_per_day` 0.0094 fraction/day; `t2_dead_threshold` 0.15; `docs_fragment_dead_threshold` 0.3; `docs_fragment_churn_per_day` 0.018 fraction/day; `purge_obs_per_removed_url` 10.0 records; `content_ttl_max_days` 28.0 days; `inactive_candidate_ttl_days` 7.00 days; `canary_purge_period_days` 7.00 days | `removal_urls_per_cycle` 115,068 URLs; `removal_urls_per_week` 230,137 URLs; `t2_segment_docs` 1.58×10⁸ docs; `removals_per_t2_segment_week` 363.0 URLs; `purge_force_deadline_days` 20.0 days; `t2_natural_compaction_days` 16.0 days; `docs_fragment_compaction_days` 16.7 days; `purge_delete_lag_days_mean` 4.75 days; `purge_delete_lag_days_max` 6.50 days; `purge_compaction_interval_days_mean` 15.2 days; `purge_compaction_interval_days_min` 13.5 days; `purge_extra_rewrite_bytes_mean` 593.0 GB/day; `purge_extra_rewrite_bytes_max` 2.33 TB/day; `purge_extra_rewrite_share_max` 4.1%; `purge_forced_all_bytes_per_day` 67.9 TB/day; `purge_pack_rewrite_bytes_month` 671.1 TB | 70_X10 D8 → DI-272…276, DI-X10-6; ADR-078 item 11 | O5-end-to-end-9; §VI.5.3 GAP |
| lite content stage | `bud_lite_fuse` 1.00 ms; `bud_lite_content` 8.00 ms; `lite_content_cap_ms` 15.0 ms | `lite_content_reads_per_s` 20,900 reads/s; `content_cache_t0_pin_bytes` 8.94 TB; `content_cache_t0_pin_fill` 40.0% | 70_X10 D13 → DI-330, DI-X10-8; ADR-078 item 10 | O5-hybrid-4; GAP-II-2 |
| QC-09 and code storage | `code_doc_share` 0.02; `examples_per_code_doc` 5.00 examples; `qc09_share` 0.15; `packages_max` 1.00×10⁷ packages; `releases_max` 1.00×10⁸ releases; `releases_per_day` 100,000 releases/day; `code_facet_bytes` 64.0 bytes; `code_example_bytes` 96.0 bytes; `package_row_bytes` 64.0 bytes; `release_row_bytes` 24.0 bytes; `code_index_packages` 100,000 packages; `code_index_pages_per_package` 300.0 pages; `code_example_index_overhead_bytes` 8.00 bytes; `qc09_rerank_pairs` 20.0 pairs | `qc09_exec_per_s` 669.1 exec/s; `qc09_exec_peak` 1,673 exec/s; `qc09_heavy_rerank_gpu_ms` 19.5 ms; `qc09_heavy_rerank_gpus_busy_peak` 32.5 GPUs; `qc09_heavy_rerank_gpus_provisioned` 57.0 GPUs; `code_docs` 2.00×10⁹ docs; `code_examples` 1.00×10¹⁰ examples; `code_facets_bytes` 128.0 GB; `code_examples_bytes` 960.0 GB; `code_catalogue_bytes_node` 3.04 GB; `code_example_index_ram` 20.4 GB | 49_I5 §1.1–§1.3 via 70_X10 D14 → DI-394, DI-395; ADR-078 item 11 | O5-hybrid-21; §X.5.3 GAP |
| Snapshot cold-class reads | `snapshot_qps` 50.0 queries/s; `snapshot_reads_per_query` 50.0 reads; `snapshot_read_bytes` 42,000 bytes; `obj_cold_classb_usd_per_1k` 0.01 USD/1k requests; `obj_cold_retrieval_usd_gib` 0.02 USD/GiB; `obj_nearline_usd_gib_mo` 0.01 USD/GiB-month; `obj_nearline_classb_usd_per_1k` 0.001 USD/1k requests; `obj_nearline_retrieval_usd_gib` 0.01 USD/GiB | `snapshot_cold_read_share` 83.3%; `snapshot_cold_reads_per_month` 5.48×10⁹ reads/month; `snapshot_nearline_reads_usd_month` $7.62k; `snapshot_cold_crossover_qps` 275.4 queries/s; `cost_snapshot_cold_reads` $59.0k | 70_X10 D15 (24_E1 D8; 65_X6 F4) → DI-235, DI-236; ADR-078 items 11–12 | §VI.1.2 GAP; O4-coverage-11 (g2 share) |
| KE partition RPCs, CPU and cost | `ke_plan_mix_kp1` 0.5; `ke_plan_mix_kp2` 0.2; `ke_plan_mix_kp3` 0.15; `ke_plan_mix_kp4` 0.05; `ke_plan_mix_kp5` 0.05; `ke_plan_mix_kp6` 0.05; `ke_rpcs_kp1` 1.00 RPCs; `ke_rpcs_kp2` 9.00 RPCs; `ke_rpcs_kp3` 12.0 RPCs; `ke_rpcs_kp4` 20.0 RPCs; `ke_rpcs_kp5` 8.00 RPCs; `ke_rpcs_kp6` 9.00 RPCs; `ke_rpcs_resolve` 2.00 RPCs; `ke_hedge_frac` 0.05; `ke_plan_cpu_ms` 1.00 ms; `ke_validate_cpu_ms` 0.4 ms; `ke_shadow_fraction` 0.001; `ke_sample_budget_auto` 1,000 lookups; `ke_sample_budget_deep` 10,000 lookups | `ke_rpcs_per_plan_mean` 5.95 RPCs/plan; `ke_rpcs_per_ke_query` 4.37 RPCs/query; `ke_partition_rpcs_peak` 54,625 RPCs/s; `ke_partition_rpcs_peak_hedged` 57,356 RPCs/s; `ke_cpu_vcpu_peak` 132.2 vCPU; `ke_cpu_util_peak` 2.4%; `ke_cpu_util_one_replica` 7.1%; `ke_cpu_util_secondary_all` 4.2%; `ke_shadow_plans_peak` 12.5 plans/s; `ke_cost_per_1k_queries` 0.0324 USD/1k queries; `ke_cost_per_1k_queries_hot` 0.0291 USD/1k queries | 71_X11 D5, D10 → DI-X11-5…8, DI-321; ADR-079 items 7–8, 15 | O5-ke-query-8, -9, -10, -12 |
| KE hot-set terms printed | — | `ke_hot_entity_vector_bytes` 1.77 TB; `ke_hot_entity_fts_bytes` 519.3 GB; `ke_hot_adjacency_bytes` 1.11 TB; `ke_hot_stmt_index_bytes` 4.15 TB | 71_X11 D10 (O5-ke-query-9's breakdown) | O5-ke-query-9 |
| KE support index | `hd_balanced_usd_gib_mo` 0.08 USD/GiB-month | `ke_support_bytes_all` 99.7 TB; `ke_support_provisioned_gib` 132,642 GiB; `cost_ke_support` $10.6k; `cost_ke_support_committed` $10.6k | 71_X11 D8 (65_X6 F3) → DI-X11-9, KE support index; ADR-079 item 13 | §VII.1.3 marker; RK-X5-3 |
| KE bases, delta budget and activation | `ke_mvcc_window_h` 1.00 h; `ke_base_interval_h` 12.0 h; `ke_base_retention_days` 7.00 days; `ke_delta_per_claim_version` 2.50; `ke_delta_version_bytes` 32.0 bytes; `ke_stall_tolerance_h` 6.00 h; `ke_act_wait_s` 60.0 s | `ke_delta_versions_per_s` 78,963 versions/s; `ke_bases_retained` 14.0 bases; `ke_base_bytes_retained` 897.0 TB; `ke_delta_fine_bytes_per_h` 9.10 GB; `ke_delta_budget_bytes` 172.8 GB; `ke_delta_headroom_bytes` 538.0 GB; `ke_delta_budget_fill` 32.1%; `cost_ke_bases` $16.7k; `cost_ke_bases_committed` $16.7k | 71_X11 D1, D2, D10 → DI-205, DI-X11-1, DI-X11-2; ADR-079 items 1, 11, 15 | O5-ke-query-5; GAP-III-1 |
| Commit oracle | `ke_oracle_rating_ts_s` 200,000 timestamps/s; `ke_buckets_per_node` 300.0 buckets; `ke_f2_source_buckets` 2,000 buckets; `ke_group_commit_hz` 10.0 commits/s; `ke_f2_ts_per_commit` 1.00 timestamps; `ke_f3_attach_tx_s` 1,000 tx/s; `ke_ts_per_structural` 2.00 timestamps; `ke_f4_ts_per_commit` 2.00 timestamps | `ke_entity_buckets` 2,700 buckets; `ke_oracle_demand_f2` 20,000 timestamps/s; `ke_oracle_demand_f3` 1,005 timestamps/s; `ke_oracle_demand_f4` 54,000 timestamps/s; `ke_oracle_demand_ts_s` 75,005 timestamps/s; `ke_oracle_util` 37.5% | 71_X11 D9 → DI-205, DI-X11-3; ADR-079 item 14 | O5-ke-data-3 |
| ER structural rates | `er_merges_per_day` 200,000 merges/day; `er_splits_per_day` 20,000 splits/day; `er_unmerges_per_day` 2,000 unmerges/day; `er_stmt_versions_per_structural` 200.0 versions | `er_structural_per_s` 2.57 decisions/s; `er_stmt_versions_per_s` 513.9 versions/s; `er_stmt_version_share` 1.6% | 71_X11 D10 → DI-X11-4; ADR-079 item 15 | O5-ke-data-14 |
| KE catch-up drain and re-extraction | `extract_core_share` 0.4; `extract_longtail_share` 0.45; `extract_backfill_reserve` 0.15; `ke_reextract_drain_max_days` 30.0 days | `ke_drain_days_per_outage_day` 0.667 days/day; `ke_drain_days_per_outage_day_reserve` 2.67 days/day; `ke_model_extracted_docs` 1.00×10¹⁰ docs; `ke_full_reextract_days_reserve` 87.2 days; `ke_full_reextract_days_campaign` 21.8 days; `ke_full_reextract_days_cap` 13.1 days; `ke_reextract_scope_max_docs` 3.44×10⁹ docs; `ke_drain_cpu_vcpu_h_per_outage_day` 52,543 vCPU-h; `ke_drain_cpu_usd_per_outage_day` $791.7 | 71_X11 D6 → DI-X11-10; ADR-079 items 9–10; CPU bound 73_X13 D6 | O5-ke-data-11 (sizing hand-off) |
| KE cursors | `ke_cursor_frozen_max` 10,000 ids; `ke_cursors_per_job_max` 4.00 cursors; `agent_active_runs_default` 50.0 runs; `ke_cursor_jobs_design` 10,000 jobs | `ke_cursors_per_tenant_default` 200.0 cursors; `ke_cursor_tenant_share` 0.5% | 70_X10 D9, 71_X11 D3 → DI-X10-7, DI-130; ADR-078 item 9, ADR-079 item 5 | O5-ke-query-16 (load share) |
| Tenant-private corpora (scenario) | `corpora_active` 1,000 corpora; `corpus_share_small` 0.6; `corpus_share_median` 0.35; `corpus_share_large` 0.05; `corpus_docs_small` 30,000 docs; `corpus_docs_median` 1.00×10⁶ docs; `corpus_docs_large` 3.00×10⁷ docs; `corpus_docs_max` 1.00×10⁸ docs; `corpus_change_fraction_day` 0.02 fraction/day; `corpus_payload_bytes_per_doc` 50,000 bytes; `corpus_profile_threshold_docs` 1.00×10⁷ docs; `corpus_replicas_per_region` 2.00 replicas; `corpus_query_share` 0.05; `corpus_shards_per_query` 1.10 RPCs; `corpus_ingest_cap_docs_s_team` 2,000 docs/s; `corpus_ke_optin_share` 0.2; `corpus_min_alloc_gib` 1.00 GiB; `corpus_dedicated_threshold_gib` 256.0 GiB; `corpus_shard_target_gib` 64.0 GiB; `corpus_backup_retention_days` 30.0 days; `corpus_delete_fraction_day` 0.005 fraction/day; `slo_lt1_p50_s` 10.0 s; `slo_lt1_p99_s` 60.0 s; `slo_lt1_p99_second_s` 120.0 s; `slo_lt2_p99_s` 30.0 s; `slo_lt3_h` 24.0 h; `corpus_added_p99_ms` 50.0 ms; `d_max_corpus_s` 300.0 s; `cmek_recheck_s` 300.0 s | `corpus_docs_total` 1.87×10⁹ docs; `corpus_docs_ram_profile` 3.68×10⁸ docs; `corpus_docs_nvme_profile` 1.50×10⁹ docs; `corpus_ram_bytes_per_copy` 4.69 TB; `corpus_ssd_bytes_per_copy` 1.56 TB; `corpus_copies` 4.00 copies; `corpus_ram_bytes_all` 18.7 TB; `corpus_ram_alloc_ram_profile` 3.35 TB; `corpus_ram_alloc_nvme_profile` 1.84 TB; `corpus_pool_nodes_ram` 7.00 nodes; `corpus_pool_nodes_nvme` 4.00 nodes; `corpus_pool_nodes_all` 22.0 nodes; `corpus_max_gib_per_copy` 114.0 GiB; `corpus_max_shards` 2.00 shards; `corpus_query_peak` 500.0 req/s; `corpus_shard_rpcs_peak` 550.0 RPCs/s; `corpus_churn_docs_per_day` 3.74×10⁷ docs/day; `corpus_deletes_per_day` 9.34×10⁶ docs/day; `corpus_embed_tokens_per_doc` 1,714 tokens; `corpus_embed_gpu_h_day` 85.4 GPU-h/day; `corpus_ke_gpu_h_day` 41.5 GPU-h/day; `corpus_onboard_max_h` 13.9 h; `corpus_onboard_max_gpu_h` 228.5 GPU-h; `ram_class_usd_per_usable_gib_mo` 8.62 USD/GiB-month; `ssd_class_usd_per_usable_ram_gib_mo` 10.6 USD/GiB-month; `corpus_cogs_ram_per_mdoc_month` $248.8; `corpus_cogs_nvme_per_mdoc_month` $48.4; `scenario_corpus_index_list` $207.4k; `scenario_corpus_storage_list` $3.79k; `scenario_corpus_gpu_list` $42.7k; `scenario_corpus_list` $253.9k; `scenario_corpus_committed` $128.4k; `scenario_corpus_share_of_infra` 2.2% | 69_X9 §1.3 and Design inputs → DI-X9-1…17, targets; ADR-077; 73_X13 D2 | Q-45(f) (X9's capacity inputs) |

## 4. Changed-line table (every v3 line that v4 changes)

Values are design point unless marked. Every change is forced by a new input named in the last column. No v3 assumption *value* changed except `worksheet_version`.

| Line | Kind | v3 | v4 | Forcing input |
|---|---|---|---|---|
| `worksheet_version` | assumption value | 3 | 4 | this regeneration (D1) |
| `ke_cpu_ms` | assumption meaning | 2 ms per sub-request | 2 ms per partition RPC | DI-X11-6; ADR-079 item 15 |
| `support_index_bytes` | rationale | "placement not ruled" | Hyperdisk Balanced, co-located | ADR-079 item 13 |
| `pin_retention_days` | rationale | "no worksheet arithmetic reads it" | read by `purge_force_deadline_days` | ADR-078 item 11 (D5) |
| `ke_backends_touched`, `ke_shards_touched` | assumptions retired | 3; 4 | — | ADR-079 item 15 |
| `ke_subrequests_peak` | derived, retired | 150,000/s | → `ke_partition_rpcs_peak` 54,625/s | ADR-079 item 15 (D4) |
| `ke_replicas_primary`, `ke_replicas_secondary` | formula | 3; 2 (prior 24; 5) | 3; 2 (prior **14; 3**) | D4 |
| `ke_nodes_all`, `cost_ke_fleet` (prior only) | value | prior 29 nodes, $246.5k | prior 17 nodes, $144.5k | D4 |
| `cost_history` (and `_committed`) | formula and value | $378.3k | **$437.4k** | REQ-E1-14; DI-235 (D3) |
| `object_storage_bytes` | formula and value | 62.1 PB (prior 682.2 TB) | 63.0 PB (prior 771.9 TB) | DI-205 bases (D3) |
| `storage_total_bytes` | value | 63.8 PB | 64.6 PB | as above |
| `cost_infra_base` | value | $11.3M | $11.4M | the new cost lines |
| `cost_telemetry` | value | $225.4k | $227.2k | 2% of the base |
| `cost_total_ex_llm` | value | $11.5M (prior $3.60M) | **$11.6M** (prior $3.50M) | D3; D4 for prior |
| `cost_total_ex_llm_committed` | value | $5.86M | **$5.95M** | D3 |
| `cost_total_ex_llm_1yr` | formula and value | $6.63M | $6.72M | D3 |
| `cost_total_ex_llm_flex` | value | $6.18M | $6.27M | D3 |
| `cost_total_with_llm` | value | $14.7M | **$14.8M** | D3 |
| `cost_total_with_llm_committed` | value | $9.09M | **$9.18M** | D3 |
| `llm_share_of_total` | value | 21.9% | 21.8% | D3 |
| `cost_per_1k_requests` / `_with_llm` / `_committed` | value | 1.09 / 1.40 / 0.865 | 1.10 / **1.41** / 0.873 | D3 |
| `scenario_us_standby_list` / `_committed` | formula and value | $1.59M / $845.7k | $1.60M / $858.1k | D3 (support volumes + one region's bases) |
| `scenario_secondary_home_peak_list` / `_committed` | formula and value | $2.36M / $1.28M | $2.37M / $1.28M | D3 (support volumes) |
| `bud_lite_sum` | value | 188 ms | **197 ms** | DI-330, DI-X10-8 (ADR-078 item 10) |
| `bud_lite_slack` | value | 12 ms | **3 ms** | as above |
| `history_cold_bytes`, `fetch_nodes_provisioned`, `sweep_days`, `ke_support_index_bytes` | label only | — | labels per D7 | Appendix E; ADR-078 item 1; ADR-079 item 13 |
| v0 scenario | value | `cost_total_ex_llm` $4,779 | $4,779 (+0.0009%) | KE support and bases at v0 scale |

The cost-driver ranking moves too: `cost_history` rises from rank 8 to rank 6 ($437.4k), above the KE fleet and the CPU fleets ($382.5k each).

## 5. Downstream impact

Anchors are from `grep` over `docs/spec_src/` Parts and digests. Generated Appendices E and H, and `_review/`, are excluded because the appendix step regenerates them. "Closes" names the review finding or GAP that the new line discharges. The X10 and X11 spec allocations already name the replacement text, and this table gives the line and its v4 value.

| Line id | v3 → v4 | Spec anchors citing it (or that should) | Closes |
|---|---|---|---|
| `cost_total_ex_llm` | $11.5M → $11.6M (prior $3.60M → $3.50M) | §II.1 headline table (all three columns); §II.7; §XII.4.3; §XII.4.10; §XII.4.13; §XV.9; digests XII, XV | — |
| `cost_total_ex_llm_committed` | $5.86M → $5.95M | §II.7; §XII.4.3; §XII.4.13; digest XII | — |
| `cost_total_with_llm`, `_committed` | $14.7M → $14.8M; $9.09M → $9.18M | §II.1; §II.7; §XII.4.3; §XII.4.13; digests II, XII | — |
| `cost_per_1k_requests*` | $1.09 / $1.40 / $0.865 → $1.10 / $1.41 / $0.873 | §II.7; §XII.4.3; §XII.4.13; digests II, XII | — |
| `llm_share_of_total`, `cost_total_ex_llm_flex` | 21.9% → 21.8%; $6.18M → $6.27M | §II.7; §XII.4.2; §XII.4.3 | — |
| `cost_history` | $378.3k → $437.4k | §VI.1.2 (REQ-E1-14) | REQ-E1-14's acceptance |
| `scenario_us_standby_*` | $1.59M / $846k → $1.60M / $858k | §II.7; §XII.2.3 | — |
| `scenario_secondary_home_peak_*` | $2.36M / $1.28M → $2.37M / $1.28M | §II.7; §III.13; §XII.2.3; §XII.2.8; §XII.2.13; digest XII | — |
| `bud_lite_sum`, `bud_lite_slack` (+ new `bud_lite_content`, `bud_lite_fuse`, `lite_content_reads_per_s`, `content_cache_t0_pin_*`) | 188 → 197 ms; 12 → 3 ms | §II.6 (GAP-II-2); §IX.1.3; §IX.1.8; §IX.1.13; §IX.2.3 and the §IX.2 lite stage table (REQ-X10-14); REQ-A4-03 (§IX.4.2); §XII.1.11; digest IX | O5-hybrid-4; GAP-II-2 |
| `ke_subrequests_peak` (retired) → `ke_partition_rpcs_peak`, `_hedged`, `ke_rpcs_*` | 150,000/s → 54,625/s (57,356/s hedged) | §VII.5.3 (partition-RPC row and closing paragraph) | O5-ke-query-8 |
| `ke_cpu_vcpu_peak`, `ke_cpu_util_*` | (new) 2.4% / 7.1% / 4.2% | §VII.5.3 closing paragraph ("≈ 4.0% … not re-derived") | O5-ke-query-9 |
| `ke_hot_*_bytes` | (new) terms of 8.03 TB | §VII.5.3 (hot-set row) | O5-ke-query-9 (breakdown) |
| `ke_cost_per_1k_queries`, `_hot` | (new) $0.0324 / $0.0291 | REQ-A5-06 (§VII.5.2); §VII.5.12 REQ-A5-06 row; §VII.5.7 | O5-ke-query-10 |
| `ke_shadow_fraction`, `ke_shadow_plans_peak`, `ke_sample_budget_*` | (new) 0.001, 12.5/s, 10³ / 10⁴ | REQ-F5-12 and REQ-F5-28 (§VII.5.2) | O5-ke-query-12 |
| `ke_support_index_bytes` (label), `ke_support_bytes_all`, `ke_support_provisioned_gib`, `cost_ke_support`, `hd_balanced_usd_gib_mo` | (new) 99.7 TB, 132,642 GiB, $10.6k | §VII.1.3 (support-index row and GAP); §II.8 ("no ruled placement or price"); §VII.1.5; §VII.1.6 | §VII.1.3 marker |
| `ke_mvcc_window_h`, `ke_base_*`, `ke_bases_retained`, `cost_ke_bases`, `ke_delta_*` | (new) 14 bases, 897 TB, $16.7k; delta 172.8 GB of 538 GB | REQ-B3-18 and the §III.7 GAP-III-1 bullet; §III.7.4 item 6; §III.9.2 `K_floor`; §VII.5.5 Retention; digest III | O5-ke-query-5; GAP-III-1 |
| `ke_oracle_*`, `ke_entity_buckets` | (new) 75,005 of 2×10⁵ ts/s (37.5%) | REQ-F2-18 and its acceptance (§VII.2.2); §VII.2.7 DD-3; §VII.5.3 (new oracle row) | O5-ke-data-3 |
| `er_*` | (new) 2.57 structural/s; 514 versions/s | §VII.3.3 (hypothetical ER-rate rows) | O5-ke-data-14 |
| `extract_*`, `ke_drain_*`, `ke_full_reextract_*`, `ke_reextract_scope_max_docs` | (new) 0.667 d/d; 87.2 / 21.8 / 13.1 d; 3.44×10⁹ docs; ≤ $792 CPU per outage day | §VII.2.3 (new drain row); §VII.2.9 F2-F9, F2-F11; §VI.4.9 E4-FD-3 GAP | O5-ke-data-11 (sizing) |
| `ke_cursor*`, `agent_active_runs_default` | (new) 200 per tenant; 0.5% | §XI.1.7 DD1 "Open KE cursors" GAP | O5-ke-query-16 |
| `near_dup_*`, `dense_node_iops` | (new) 43,816/s; 56,961/s peak; 1.14×10⁶ probes/s; 29%; 4.13×10⁵ inserts/s | §V.3.3 ("has no worksheet line"); REQ-D3-06 (§V.3.2); §V.3.5; §V.3.6 | O5-crawl-17 |
| `removal_*`, `purge_*`, `t2_*`, `docs_fragment_*` | (new) 363 per segment-week; D_force 20 d; interval 13.5–15.25 d; +0.59–2.33 TB/day; rejected 67.9 TB/day; packs ≤ 671 TB/month | §VI.5.3 (removal sentence, GAP, "≈ 370", "33.7 TB/day"); §VI.5.7; §VI.5.8 (trade-off row); §VI.5.13 (two lines) | O5-end-to-end-9; CF-X10-1 (33.7 → 67.9 TB/day) |
| `qc09_*`, `code_*` | (new) 669 / 1,673 exec/s; 128 GB + 0.96 TB; 3.04 GB per node; 20.4 GB; rejected 57 GPUs provisioned | §X.5.3 (lead paragraph and rows; "note-derived (v2 basis)" labels); §X.5.2 | O5-hybrid-21 |
| `snapshot_*`, `cost_snapshot_cold_reads`, `obj_cold_classb_*`, `obj_cold_retrieval_*`, `obj_nearline_*` | (new) $59.0k at 50 QPS; crossover 275.4 QPS | §VI.1.2 (REQ-E1-14 and the DI-235/236 GAP); §VI.1.7.3 and §VI.1.8 ("≈ 320 QPS on price book v1") | §VI.1.2 GAP; O4-coverage-11 (g2 share); OQ-452 |
| `crawl_cells_*`, `vbuckets_per_cell`, `cell_*`, `user_conn_reserve_per_cell` | (new) 42 / 39 cells; 105 vbuckets; 55.6%; 280 slots | §IV.4.3 ("15 cells across 3 zones"); §IV.4.7.4 GAP; §IV.4.10; §IV.0; §IV.4.1; §XIV.5 | O5-crawl-3; O5-crawl-6 |
| `fetch_nodes_provisioned` (label) | 15 → 15 | §II.5; §IV.4.3 | O5-crawl-10 |
| `template_shape_*` | (new) 3×10⁶ rows; 144 MB | §IV.5.2; §IV.5.4; §IV.5.5 (the ≈ 10⁶ host-template count `70_X10` D3 cites); CT-X10-1 `TemplateShapeIndex` | O5-crawl-5 |
| `history_cold_bytes`, `sweep_days` (labels) | unchanged values | §VI.1.3; §VI.1.7.3; §II.8; §IV.2.3 | O4-consistency-17; O5-crawl-12 |
| `object_storage_bytes`, `storage_total_bytes` | 62.1 → 63.0 PB; 63.8 → 64.6 PB | Appendix H only | — |
| `corpus_*`, `scenario_corpus_*` | (new) $253.9k list / $128.4k committed; 22 pool nodes | §XI.3 (new SC-031 section, X9 patch; §1.3 numbers); §II.7 scenario rows; §XII.4 (corpus price class and COGS basis) | Q-45(f) capacity inputs |
| §II.8 text | "Worksheet v3 … the v3 report shows the v2 design value" | → "Worksheet v4 (`73_X13`) … v3 frozen as `capacity_output_v3.md`; the report shows the v3 design value" | — |

## Spec allocation

| REQ id | home anchor (§) | Part file |
|---|---|---|
| REQ-X13-01 | §II.8, after REQ-X2-82 | `02_II_requirements-capacity.md` |
| REQ-X13-02 | §II.7 (the scenario rows) | `02_II_requirements-capacity.md` |
| REQ-X13-03 | §II.8, after REQ-X13-01 | `02_II_requirements-capacity.md` |

## Open questions

**For the coordinator (no operator ruling needed):**

1. **ADR-054 item 8 (as amended by ADR-075)** says "the next regeneration (the measured mix, item 3) is v4". This row made the O6 regeneration v4, so the measured mix becomes v5.
   - ADR-075 item 7's "capacity_output.md is worksheet v3 · price book v2" is superseded too.
   - This row may not edit ADRs. The coordinator (or the O6 ADR patch) should append an `Amended by` line, or record it under ADR-080 if one is opened.
2. **`gen_appendices.py` prose** goes stale at v4 (not edited here; the brief allows only a version-check edit, and none is needed):
   - §H.1 "v1 and v2 (AWS) are frozen history (`capacity_output_v1.md`, `capacity_output_v2_aws.md`)" should add `capacity_output_v3.md`;
   - §H.3 "the frozen v2 (AWS) column" should read "the previous version's (v3) column".
3. **`H_LABEL`** carries three labels "until the next regeneration relabels them in `capacity.py`". v4 has taken them (D7), so the appendix step may drop the table, or keep its † markers for traceability.
4. **Spec text.** Every anchor in §5 is a patch for the O6 Part patchers. §II.8's paragraph needs the v4 sentence.
5. **Unpriced, recorded.**
   - The Hyperdisk Balanced IOPS price above the free baseline (`71_X11` D8 adds a line once the citing share passes 60%).
   - The purge pack rewrites (≤ 671 TB/month server-side copies). On the cold class they also incur Coldline retrieval and early-deletion fees, which this row did not price; it is an upper-bound volume only.
   - The code storage lines (`code_facets_bytes`, `code_examples_bytes`) are not added to `object_storage_bytes`, because `49_I5` §1.2 does not state their store.
   - Candidate lines for v5.
6. **The A6 prior scenario** now carries a KE fleet 41% smaller (D4). §II.1's prior column changes with it.

**q-candidates for the operator:**

1. **Tenant-private corpora in the base?** Default: a scenario column outside the base ($254k list, 2.2%) until K1 or a market signal replaces DI-X9-1…17. Alternative: fold them into the base at the hypothetical populations.

**How the spec should hedge.** Every new population (removal volume, Snapshot QPS, ER rates, the KE plan mix, the code shares, the corpora) is E5 hypothetical and labelled so in `assumptions.csv`. The spec cites the `H:` line and its label, never a bare value.

## Spec requirements emitted

1. **REQ-X13-01 (MUST)** `stage: spec` Appendix H and every spec anchor in `73_X13` §5 cite worksheet v4 lines (`H:<id>`) at their v4 values. No spec text names worksheet v3 as current or cites a retired id (`ke_subrequests_peak`, `ke_backends_touched`, `ke_shards_touched`). *Acceptance:* `gen_appendices.py` reports `H_version = worksheet v4 · price book v2`; `capacity.py --check` passes; a grep of `docs/spec_src/` Parts finds the retired ids only in history rows (Appendix E).
2. **REQ-X13-02 (MUST)** `stage: spec` Tenant-private corpus capacity and cost (DI-X9-1…17) appear only as the scenario column `H:scenario_corpus_*` and its group-15 lines, outside `H:cost_total_ex_llm`, until K1 or a market signal replaces the hypothetical populations through an `assumptions.csv` change. *Acceptance:* the worksheet's base-total formula excludes every `scenario_*` line; §II.7 and the SC-031 back-of-envelope cite the scenario row.
3. **REQ-X13-03 (SHOULD)** `stage: S0` The worksheet refuses a regeneration in which the KE delta budget exceeds the RAM headroom under `ke_fill_max`, or the KE plan mix, the extraction-cap shares or the corpus size shares do not sum to 1. *Acceptance:* `capacity.py` exits with "assumptions.csv is inconsistent" when `ke_stall_tolerance_h` is raised until `ke_delta_budget_fill` > 1 (a fixture run), and passes on the committed rows.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

No external source was fetched in this row. Program files read as inputs (all `read`, 2026-11-30T22:20:06Z):

- `69_X9` tenant-private corpora · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/69_X9_tenant-private-corpora.md` · read (§1.3, Open questions, Design inputs)
- `70_X10` review gaps, crawl and platform · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/70_X10_review-gaps-crawl-platform.md` · read (Capacity inputs, D5, D8, D13–D15, allocation)
- `71_X11` review gaps, KE and serving · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/71_X11_review-gaps-ke-serving.md` · read (Capacity inputs, D5, D6, D8–D10, allocation)
- `72_X12` review-gate amendments · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/72_X12_review-gate-amendments.md` · read (Verdict, D1, D8)
- `65_X6` GCP re-base · program note · cost · E4/E5 · — · 2026-11-30T22:20:06Z · `docs/design/65_X6_gcp-rebase.md` · read (F3, F4, sources)
- `49_I5` code context · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/49_I5_code-context.md` · read (§1.1–§1.3)
- `28_E5` backfill, migration, removal · program note · design · E5 · — · 2026-11-30T22:20:06Z · `docs/design/28_E5_backfill-migration-removal.md` · read (grep: D11, REQ-E5-21)
- ADR-054, ADR-075, ADR-077, ADR-078, ADR-079 · decision records · `docs/adr/` · read
- Appendix E rows (11) · `docs/spec_src/94_appendix-E_review-dispositions.md` · read (grep)
- `gen_appendices.py` H generator · tooling · `docs/spec_src/tools/gen_appendices.py` · read

### Claims (load-bearing; all E5 on worksheet v4, `docs/design/capacity/capacity_output.md`, VERIFIED by `capacity.py --check`)

- CL-X13-1 · Design-point infrastructure is $11.6M/month list, $5.95M committed; total COGS $14.8M / $9.18M; $1.41 per 10³ requests (worksheet v4 · price book v2).
- CL-X13-2 · KE partition RPCs are 54,625/s at peak (57,356/s hedged); KE CPU is 2.4% of the primary fleet; replicas stay 3 + 2.
- CL-X13-3 · The Snapshot cold-class crossover is 275.4 QPS (Coldline → Nearline); read fees are $59.0k/month at the hypothetical 50 QPS.
- CL-X13-4 · Removal purges advance T2 base compaction to 13.5–15.25 days and add 0.59–2.33 TB/day of rewrite per copy.
- CL-X13-5 · The lite p50 allocation is 197 of 200 ms after the content (8 ms) and fusion (1 ms) stages.
- CL-X13-6 · The tenant-corpora scenario is $253.9k/month list (22 pool nodes), outside the base.
- CL-X13-7 · The KE CPU-extractor catch-up costs ≤ 52,543 vCPU-h (≤ $792 on Spot) per outage day (upper bound).

### Glossary

- Alias: `ke_subrequests_peak` (retired) → `ke_partition_rpcs_peak` (CT-064 rename rule).
- **Scenario column** (existing usage, now also for corpora): a worksheet line priced at the pinned book and shown beside the base total, never inside it.

### Contracts

- **CT-064 (worksheet) changed.**
  - The provenance pin is worksheet v4 · price book v2.
  - `capacity_output_v3.md` is added to the frozen outputs.
  - The report's comparison column is the previous version's design point (`prev_output`).
  - Groups 14 (removal and purge) and 15 (tenant corpora, scenario) are new.
  - `v1_design` gains the markers `(new v4)` and `v3: …`.
  - Consumers: Appendix H (`gen_appendices.py`), Parts II and IV–XV.
- **CT-372 (price book)** is unchanged at v2. Six rows of the existing book enter the worksheet.

### Invariants

- INV-191 confirmed: one pin per output (v4 · v2).
- No new invariant. REQ-X13-03 makes four sum and fit checks part of `capacity.py`'s validation.

### Conflicts

- CF-X13-1 · `70_X10` D5's 43,866 near-dup lookups/s vs the worksheet's 43,816/s. Resolved: the worksheet (D5).
- CF-X13-2 · `71_X11`'s 542 GB KE delta headroom vs 538.0 GB. Resolved: the worksheet.
- CF-X13-3 · `71_X11`'s capacity table defines `ke_partition_rpcs_peak` with hedges (57,356/s); ADR-079 item 15 says ≈ 54,600/s. Resolved: the unhedged line keeps the id, and `_hedged` is separate (D4).
- CF-X13-4 · ADR-077's "≈ $0.2M/month" (X9's bytes-only $164k index) vs the worksheet scenario's $253.9k (floor, whole nodes, opt-in KE). Resolved: the worksheet. ADR-077's figure is superseded as a citation (D2).
- CF-X13-5 · `70_X10` D15's separate Snapshot read-fee cost line vs REQ-E1-14 ("`cost_history` includes read fees"). Resolved: inside `cost_history` (D3).
- CF-X13-6 · ADR-054 item 8's "the next regeneration (the measured mix) is v4" vs this row's v4. Open: coordinator (Open question 1).

### Open questions

- OQ-X13-1 · ADR-054 item 8 / ADR-075 item 7 version text (Open question 1).
- OQ-X13-2 · Appendix H generator prose and `H_LABEL` (Open questions 2–3).
- OQ-X13-3 · Unpriced lines for v5: Hyperdisk IOPS above baseline, cold-class fees on purge pack rewrites, the code-storage placement (Open question 5).
- q-candidate · corpora in the base or as a scenario (operator).

### Risks

- RK-X13-1 · Hypothetical inputs now in the base: `snapshot_qps` 50 ($59k/month) and worst-case KE bases ($16.7k/month). A measured Snapshot rate near the 275 QPS crossover changes the cold class, not only the fee.
- RK-X13-2 · The KE plan-class mix and RPC counts (DI-X11-5) are hypothetical. Replica sizing is insensitive below ≈ 21× today's CPU, but the per-class p99 budgets (ADR-079 item 7) assume the RPC counts.

### Design inputs (dispositions now applied; mirrored in `docs/design/capacity/di_dispositions.csv`)

- **Applied.** DI-205 (applied, part: Δ and the deny-set size are not re-derived), DI-235, DI-236 (re-mapped to GCP), DI-272, DI-273, DI-276, DI-330, DI-394 and DI-395 (ADR-078 items 10–12; ADR-079 items 11, 14, 15).
- **Registered as parameters.** DI-274, DI-275, DI-130.
- **DI-321.** Applied (part): the KE hedge budget only.
- **KE support index** (`62_X5` §1.3 hand-off). Applied (ADR-079 item 13).
- **From X10 and X11.** DI-X10-1…8 and DI-X11-1…10 are applied (DI-X10-4 and DI-X11-2 registered as parameters; ADR-078, ADR-079).
- **From X9.** DI-X9-1…17 and the X9 targets are applied as a scenario (ADR-077; this note D2).
- **Bookkeeping rows.** "Retired ids (X13)", "X13 relabels" and "X13 base and scenario folds" (this note D3, D7).
- **Still unapplied.** 30 DI rows, unchanged from v3 apart from the eleven above. They are listed in `capacity_output.md` §"DI deltas".
