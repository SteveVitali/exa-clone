# ADR-075: GCP re-base (Q-43(a)): price book v2 on GCP list prices supersedes ADR-055's AWS basis; resource-based committed-use discounts, Spot VMs and DWS reserved blocks; node classes, a storage-dense NVMe class and worksheet v3

- **Status:** Accepted (review gate, Q-44, 2026-11-30; open defaults ruled)
- **Date:** 2026-11-30
- **Ticket:** X6
- **Requirement ids:** REQ-K4-01, REQ-K4-02, REQ-K4-03, REQ-K4-04, REQ-K4-13, REQ-K4-17, REQ-K4-18, REQ-B2-15, REQ-X6-01…REQ-X6-12; INV-188, INV-190, INV-191
- **Spec:** Part XII (cost model: the price book, commitments, unit costs); App. H (worksheet v3); Part XIV (§XIV.3 reference cloud, §XIV.5 crawl-state KV); Part III (regions); Part II (§II.7 cost headline)
- **Supersedes:** the AWS us-east-1 price basis of ADR-055 (price book v1). ADR-055's conventions stand.
- **Amends:** ADR-001, ADR-007, ADR-014, ADR-015, ADR-016, ADR-017, ADR-019, ADR-020, ADR-025, ADR-030, ADR-036, ADR-046, ADR-048, ADR-054, ADR-055, ADR-056, ADR-057, ADR-071, ADR-074 (in place; each carries `Amended by: ADR-075`)

## Context

**Reconciles:** Q-43(a) (G2: "GCP instead of AWS", overruling G2 item H3), OQ-435, OQ-383 and CF-080 (storage proration, GCP half), the X7 hand-offs (`66_X7` §7: the witness region, `inter_region_usd_gb`, the 99.99% scenario column, ADR-016's shipping figure). Row X6; evidence and arithmetic in `docs/design/65_X6_gcp-rebase.md`.

- **Price book v1 is AWS.** `55_K4` §1.2 priced every node class at us-east-1 on-demand list, with an aggregator's reserved and Spot multipliers and an EC2 Capacity Block rate ($5.97 per H100-hour). Worksheet v2 (`62_X5`) pinned it (INV-191).
- **Q-43(a)** makes GCP the reference cloud: GCP list prices, us-central1 as home, committed-use discounts and Spot VMs, Bigtable as the managed alternative to TiKV, and no proprietary API on the core path. ADR-074 (X7) set the topology: us-central1 home, us-east4 second region, sizing unchanged.
- **GCP prices differ in shape, not only in level.** Every rate below was read from a GCP page on 2026-11-30 (`65_X6` §2):
  - **GPUs are dearer at list.** a3-highgpu-8g is $88.49/h, $11.06 per H100-hour, against $6.88 on v1. The 3-year resource CUD is 0.439 of list ($4.86). A 1-year CUD is listed (0.694), which v1 lacked. DWS calendar mode, the reserved-block analogue, is $5.20 and DWS flex-start is $4.79.
  - **RAM is the same price.** c3-highmem-176 costs $0.008269 per GiB-hour, as r7i did ($0.008269).
  - **No GCP shape matches i4i.** i4i paired 1 TiB of RAM with 30 TB of NVMe at $10.98/h. GCP's NVMe-bearing shapes are either RAM-rich with less NVMe (C4 `-lssd`) or NVMe-dense with little RAM (Z3, Z4D, Z4M).
  - **Storage and transfer bill per GiB.** GCS Standard is $0.020/GiB-month, Coldline $0.004 (90-day minimum), and inter-region transfer within North America $0.02/GiB.
  - **Resource-based CUDs are uniform for the families chosen:** 0.63 for 1 year and 0.45 for 3 years on C3 and C4; 0.68 and 0.44 on Z4M.
  - **Spot multipliers vary by family and day:** 0.354 on C3, 0.599 on C4, 0.400 on Z4M and 0.596 on A3 (us-central1, 2026-11-30).
- **ADR-055's revisit trigger fired.** The reserved-block rate moved −13% ($5.97 → $5.20) and the 3-year GPU rate +64% ($2.97 → $4.86).

## Decision

1. **Price book v2 (CT-372) is GCP list, us-central1, read on 2026-11-30** (`65_X6` §2, sources S-X6-01…S-X6-23).
   - **Conventions.** ADR-055's conventions are unchanged. The book is versioned and forward-only. List means on-demand hourly price at 730 h per month. Committed means the ADR-057 portfolio. The book is separate from the customer rate card (INV-188), and a reservation settles under the version it was made with (INV-190).
   - **No sustained-use discount.** The chosen families (C3, C4, Z4M, A3) are not SUD-eligible.
   - **One region's prices.** Every region is priced at us-central1. The us-east4 differences read on the same pages are recorded, not modelled: C3, C4 and Z4M are identical; Z3 is +3.0%; GCS Standard is $0.023 (+15%), ≈ +$1.2k/month on the second region's content store; A3 in us-east4 is not on the page (UNVERIFIED, assumed equal).
   - **LLM rows carried over.** The class S, M and F rows of v1 carry into v2 unchanged. They are external provider list prices and do not depend on the cloud.
2. **Node classes: the nearest GCP shape per worksheet class** (`assumptions.csv` group `nodes`; v0 shapes in brackets):

   | Worksheet class | v1 (AWS) | v2 (GCP) | Why |
   |---|---|---|---|
   | RAM tier (`ram_node_*`) | r7i.48xlarge, 192 vCPU, 1,536 GiB, $12.70 | **c3-highmem-176**, 176 vCPU, 1,408 GiB, $11.643 [c3-highmem-8] | same per-GiB price; same vCPU:GiB ratio; cheapest near shape |
   | Index NVMe (`ssd_node_*`: T1, T2, KE warm) | i4i.32xlarge, 128 vCPU, 1,024 GiB, 30 TB, $10.98 | **c4-highmem-192-lssd**, 192 vCPU, 1,488 GiB, 12,000 GiB Titanium SSD, 4.8M read IOPS, $15.143 [c4-highmem-8-lssd] | T2's RAM:NVMe need (21.1 : 182.9 TB per replica) fits this ratio; T1+T2 per replica costs $454/h against v1's $450/h |
   | **Storage-dense NVMe (`dense_node_*`, new): KV, content cache** | (the i4i class) | **z4m-highmem-48**, 48 vCPU, 366 GiB, 42,000 GiB, 3.9M read IOPS, $9.861 [c4-highmem-8-lssd] | $228 per usable TB-month against $1,226 on the index class |
   | CPU (`cpu_node_*`) | c7i.48xlarge, 192 vCPU, 384 GiB, $8.568 | **c3-highcpu-176**, 176 vCPU, 352 GiB, $7.485 [c3-highcpu-8] | same per-vCPU list as C4, with Spot at 0.354 rather than 0.599 |
   | GPU (`gpu_usd_h`) | p5.48xlarge ÷ 8, $6.88 | **a3-highgpu-8g ÷ 8, $11.061** [g2-standard-4, one L4, $0.707] | H100 80 GB, as v1 |

3. **Storage, transfer and platform rows.**
   - **Renames.** The `s3_*` rows become provider-neutral `obj_*` rows billed per GiB: Standard $0.020, Coldline $0.004, the zonal class (GCS Rapid) $0.110, Class A $0.005 and Class B $0.0004 per 1,000. `inter_region_usd_gb` becomes `inter_region_usd_gib` at $0.02. `content_class_express` becomes `content_class_zonal`.
   - **Proration (ADR-055 §7).** The cold class's 90-day minimum is a row, `obj_cold_min_days`. History bytes deleted before it are billed to it. At 180-day retention with 30 hot days, the factor is 1.0. This closes OQ-383 and CF-080 for GCP.
   - **GKE fee.** The GKE Standard cluster fee is a line: $0.10 per cluster-hour × 3 clusters × 2 regions.
   - **Not modelled.** Inter-zone transfer ($0.01/GiB) and internet egress ($0.08/GiB above 10 TiB on Premium Tier) stay outside the worksheet, as v1's NAT and egress lines did (RK-035).
4. **Commitments are GCP committed-use discounts (ADR-057 as amended).**
   - **The portfolio shares are unchanged.** They are priced with resource-based CUDs: 1-year 0.63 and 3-year 0.45 (C3, C4), 0.68 and 0.44 (Z4M), 0.694 and 0.439 (A3).
   - **Spot** uses each family's multiplier read on 2026-11-30. Spot prices change up to daily, and K4's staleness alarm (REQ-K4-04) watches them.
   - **GPU 1-year.** `commit_mult` now prices a GPU 1-year share at `gpu_r1_mult`. v1 priced it at on-demand because AWS listed no 1-year term.
   - **Flexible CUDs.** Compute flexible (spend-based) CUDs, 28% / 46% off (A3 ineligible), are a scenario row, `cost_total_ex_llm_flex`. They are not the default.
5. **Reserved blocks are DWS calendar-mode reservations.**
   - **Rate.** `gpu_block_usd_h` = $5.20 per H100-hour.
   - **Limits.** 1–90 days; 1–80 GPU VMs (≤ 640 GPUs) per request, so a 2,048-GPU block is ≥ 4 requests; the start must be ≥ 87 h after the request; no CUD applies.
   - **Flex-start.** DWS flex-start ($4.79; runs up to 7 days once allocated; allocation not guaranteed) is a scenario for the write pool's Spot share, `scenario_write_gpu_flexstart`. It is not a plan of record for migrations, which need a fixed window.
6. **The re-embed triple on price book v2 (ADR-055 §3 restated; CF-092 convention):**
   - ≈ $0.88M on idle committed capacity (181,309 used GPU-h at $4.86);
   - $1.02M for the reserved block on booked hours (196,608 at $5.20), of which $0.94M is used hours;
   - ≈ $1.32M lifecycle (`migration_lifecycle_usd`, worksheet v3).

   The annual budget is 2 × lifecycle ≈ $2.64M (`migration_annual_budget_usd`). The list proxy `backfill_cost` is $2.01M, and it is never the headline.
7. **Provenance pin (INV-191).** `capacity_output.md` is **worksheet v3 · price book v2**. v2's output is frozen as `capacity_output_v2_aws.md`, and the report shows v2 (AWS) beside v3 (GCP).
   - **Model changes in v3:** the storage-dense node class; GiB billing for object storage, Bigtable storage and transfer; the GPU 1-year CUD; cold-class proration; the GKE fee line. The renamed ids are listed in `di_dispositions.csv` (item ADR-075).
   - **New scenario rows:** Bigtable crawl state (H2), flexible CUDs, flex-start write GPUs, and the 99.99% path (us-east4 sized to the home read side).
   - **Not a cloud-independent number.** No worksheet row outside the price groups and the node shapes is changed by hand. Changed counts (shards, nodes, fan-out) are derived from the new shapes.
8. **The DR storage region and removal-quorum witness site is us-west1 (Oregon).**
   - It is outside both serving regions' failure domains (ADR-048 item 6; ADR-074).
   - Its GCS and C3 prices equal us-central1's.
   - Transfer to it is $0.02/GiB (North America).
9. **Headline on worksheet v3 (design point, per month):**
   - infrastructure $11.5M list, $5.86M committed (×0.51);
   - LLM tokens $3.23M;
   - total COGS $14.7M list, $9.09M committed;
   - $1.40 per 10³ requests at list.

   GPU lines are 55% of list infrastructure, and read-path GPUs ($2.71M) replace the serving-index fleet ($2.30M) as the largest line. v2 on AWS: $9.25M / $4.65M infrastructure, $12.4M / $7.82M total.

## Consequences

- **COGS rises.** List rises +19% (+24% infrastructure) and committed +16%. Almost all of it is the A3 GPU price (+61% at list, +62–67% committed). Most other lines move between −10% and +3%. KV falls 35% on the storage-dense class, and the KE warm tier rises 38% on C4 `-lssd` nodes. Everything quoted from worksheet v2 changes. `65_X6` §6 lists every changed line, its spec anchors, and every AWS product name in `docs/spec_src/` with its GCP replacement.
- **`deep` is further under water at list.** On K4's §5.3 layers re-priced with v2 ratios, it costs ≈ $15.1 per 10³ against a $12 price (−26%, against v1's −8%). Pool-then-rerank and a ≤ 50k S-class token cap together bring it only to ≈ +4% at list. At committed rates it is ≈ +13% before either fix (`65_X6` §4).
- **Node shapes change derived counts.** Per replica: T0 15 shards (from 14), T1 9 (13), T2 21 (28), KE 9 nodes (8). Fan-out per execution falls to 38.7 (46.6), P(all shards on time) rises to 67.8% (62.6%), and T2 RAM fill falls to 90.0% (98.1%). KV nodes fall to 16 (22) and render nodes rise to 218 (200).
- **The in-place T2 staging fit (CF-090, ADR-016) no longer holds on the index NVMe class.** A T2 shard holds ≈ 8.7 TB, and B's staged views add ≈ 4.9 TB, against 12.9 TB of Titanium SSD. Under this ADR, T2's B views reload from the segment store at the per-replica swap, as T0's do. The reload time is UNVERIFIED and K2 measures it. Restoring in-place staging needs z3-highmem-176-standardlssd T2 nodes at ≈ +$0.45M/month list (an operator question, `65_X6` Open question 2).
- **H2 does not flip.** On GCP, crawl state on Bigtable (zone-redundant pair, conditional writes at 2×) costs $141k list / $110k committed, against $115k / $59k for the self-run TiKV fleet on Z4M nodes. Managed costs 1.2× at list and 1.9× committed, down from DynamoDB's ≈ 2.9×. The default stays self-run, and the switch conditions are in `65_X6` D4.
- **The self-hosted Websets lane survives D6, narrowly.** It is $0.091 / $0.273 per 10⁶ input / output on 3-year A3, against $0.056 / $0.167 on v1. That is still below class S external at job-lane utilisation, but self-hosting at list now loses.
- **Migrations get cheaper, but need longer lead time.** The block rate falls 13%, and the calendar-mode start must be ≥ 87 h out. ADR-017's "≤ 8 weeks ahead" booking is unchanged.
- **The 99.99% upgrade costs more.** Sizing us-east4 to carry the home read side is +$2.36M/month list (+$1.28M committed). The older "one more US read region" scenario is $1.59M / $0.85M.

## Alternatives considered

- **Keep AWS as the reference cloud.** Overruled by the operator at G2 (Q-43(a)).
- **Price at us-east4, or blend regions.** The home region carries ≈ 85% of the fleet. The families chosen are priced identically in us-east4 except Z3 (+3%) and GCS (+15% on second-region content only), so a blend moves totals by < 0.1%.
- **One NVMe class.**
  - **On Z3.** z3-highmem-88-highlssd for everything costs ≈ +$1.1M/month for the index tiers: 19 T1 and 40 T2 nodes per replica, at $767/h against $454/h.
  - **On C4.** c4-highmem-192-lssd for KV too costs 52 KV nodes, +$0.46M/month. Two classes win.
- **N2 with sustained-use discounts for the RAM tier.** It is 14% cheaper per GiB at list, after the 20% SUD. It is ≈ 8% dearer on the committed portfolio, which is the decision basis, and it has 864 GiB nodes.
- **Memory-optimized M3 (3-year CUD 70% off) for the RAM tier.** It is ≈ 31% cheaper per committed GiB. m3-megamem-128 has 27% fewer vCPU and 39% more RAM per shard than c3-highmem-176. `cpu_ms_shard_*` is unmeasured at that shape, so it is a lever for K2 (`65_X6` §4.3), not the default.
- **Compute flexible CUDs as the default.** +5.5% on committed infrastructure ($6.18M), in return for region and family flexibility, and A3 is ineligible. Kept as a scenario row.
- **G2 (L4) for small-model read roles.** The L4 is $0.707/h, 16× cheaper per GPU than the A3. Its peak FLOPs were not read in this row, and the heavy reranker's latency budget assumes H100. It is a K2 measurement, not a price-book decision.

## Revisit trigger

- A GCP list or CUD price for A3, C3, C4 or Z4M moves > 10%, or a Spot multiplier moves > 0.1 (this fires REQ-K4-04's staleness alarm).
- A3 us-east4 pricing is read and differs from us-central1.
- K2 measures `cpu_ms_shard_*` at the GCP shapes and the replica counts move.
- K2 measures T2's segment-store reload over 30 min per replica swap, or the operator buys back in-place staging.
- Bigtable conditional-write throughput is measured and `bt_cas_write_factor` falls below 1.5 with one cluster acceptable, which puts H2 at parity.
- The operator rules on any `65_X6` open question, or overrules the shapes.

- **Amended by:** ADR-080 (item 34): item 7's `capacity_output.md` is worksheet v4 · price book v2 (`73_X13`); v3's output is frozen as `capacity_output_v3.md`.
