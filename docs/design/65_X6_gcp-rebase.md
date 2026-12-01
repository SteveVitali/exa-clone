# 65_X6 — GCP re-base (Q-43(a)): price book v2, worksheet v3, TiKV vs Bigtable, the X3 addendum and the downstream table

**Stream:** X
**Ledger rows covered:** X6
**Researched:** 2026-11-30
**Author:** X6 row worker (Claude Opus 5.5)
**Depends on notes:** `55_K4` (price book v1, §1.2, §5.3, DD1–DD3, D2, D6, D9), `60_X3` (§5.2, D7, D8, F8, N4, N8), `62_X5` (§1.3, §2.1), `66_X7` (§5, §7), `13_B2` via the worksheet (`docs/design/capacity/`); ADR-007, ADR-014, ADR-016, ADR-017, ADR-030, ADR-048, ADR-054, ADR-055, ADR-056, ADR-057, ADR-071, ADR-074; `Y13` §10 (H2, H3)
**Confidence overall:** high for the GCP rates (every one read from a GCP page today and parsed from the page's own region data) and for the worksheet arithmetic (regenerated, `--check` passes). Medium for the per-product margins, which re-price K4's v1 layers by ratio, and for the Bigtable sizing, whose conditional-write cost was not read.

## Verdict

1. **Price book v2 is GCP list, us-central1, read 2026-11-30, and worksheet v3 pins it** (ADR-075; INV-191 holds at worksheet v3 · price book v2). v2's AWS output is frozen as `capacity_output_v2_aws.md`, and the report prints v2 (AWS) beside v3 (GCP).
2. **COGS rises, almost entirely through the H100 price.** a3-highgpu-8g is $11.06 per GPU-hour on demand, against p5's $6.88 (+61%), and $4.86 on a 3-year CUD, against $2.97.

   | Design point, per month | v2 (AWS) | v3 (GCP) |
   |---|---|---|
   | Infrastructure excl. LLM, list | $9.25M | **$11.5M** (+24%) |
   | Infrastructure excl. LLM, committed | $4.65M | **$5.86M** (+26%) |
   | LLM tokens, D3 routing | $3.17M | **$3.23M** (the Websets lane's GPUs) |
   | Total COGS, list | $12.4M | **$14.7M** (+19%) |
   | Total COGS, committed | $7.82M | **$9.09M** (+16%) |

   - **RAM, CPU and storage barely move.** c3-highmem costs the same per GiB as r7i. c3-highcpu costs 4.7% less per vCPU. GCS bills per GiB, so the same nominal rates cost 7–11% less per byte.
   - **The largest line changes.** GPU lines are 55% of list infrastructure, and read-path GPUs ($2.71M) overtake the serving-index fleet ($2.30M).
3. **`deep` is further under water.** On K4's §5.3 layers re-priced with v2/v3 ratios, `deep` costs ≈ $15.1 per 10³ at list, against $12: a margin of **−26%** (K4 on AWS: −8%).
   - Pool-then-rerank plus a ≤ 50k S-class token cap reach only ≈ **+4%** at list.
   - At committed prices `deep` is ≈ +13% before either fix.
   - Every other product stays at 54–91% margin at list.
4. **H2 does not flip, but its price argument has mostly gone.**
   - **The comparison.** Self-run TiKV on storage-dense z4m-highmem-48 nodes costs **$115k list / $59k committed** per month. Bigtable as a zone-redundant pair, with conditional writes costed at 2×, costs **$141k / $110k**. Managed is 1.2× at list and 1.9× committed, against DynamoDB's ≈ 2.9× on AWS.
   - **Recommendation.** Keep TiKV, because Q-43(a) keeps the core path free of proprietary APIs and TiKV is cheaper committed. Switch conditions are in D4. OQ-434 gets a note.
5. **GCP's shapes moved two design numbers.** No GCP shape pairs i4i's 1 TiB of RAM with 30 TB of NVMe at $11/h. The worksheet therefore gains a **storage-dense NVMe class** for KV and the content cache (z4m-highmem-48). The index NVMe class becomes c4-highmem-192-lssd.
   - **Derived counts change.** T2 has 21 shards per replica (from 28), T1 9 (13), T0 15 (14), KE 9 nodes per replica (8) and KV 16 nodes (22). Fan-out per execution falls to 38.7 (46.6), P(all shards on time) rises to 67.8% (62.6%), and T2 RAM fill falls to 90% (98%).
   - **CF-090's in-place T2 staging no longer fits.** A T2 shard holds 8.7 TB, plus 4.9 TB staged, against 12.9 TB. T2 swaps reload from the segment store, as T0's do. Buying the fit back costs ≈ +$0.45M/month (D5; q-candidate).
6. **ADR-075 is written, and 19 ADRs are amended in place**, each with an `Amended by: ADR-075` line. ADR-057's commitments are now GCP committed-use discounts. Migrations use DWS calendar-mode reservations at $5.20 per H100-hour (v1: $5.97), and the re-embed triple is ≈ $0.88M / $1.02M ($0.94M used) / ≈ $1.32M.
7. **The X3 addendum (§5) names a GCP form for all 31 components.**
   - GCS behind `object_store`; Lance on GCS.
   - TiKV on GKE with Bigtable as runner-up.
   - PostgreSQL self-run with Cloud SQL or AlloyDB as runner-up.
   - PostgreSQL lease queues with Pub/Sub as runner-up.
   - GKE Standard, not Autopilot, because Autopilot adds a $1.17 per H100-hour premium.
   - us-west1 as the DR and witness region.
8. **§6 is the patch table.**
   - **Changed lines.** 128 worksheet lines change. 60 of them are quoted in `docs/spec_src/` at the anchors listed.
   - **Other numbers.** Values the spec quotes outside worksheet ids, and two global substitutions: worksheet v2 → v3, price book v1 → v2.
   - **AWS names.** Every AWS product name in the spec, with its GCP replacement.

Seven judgement calls go to the operator as q-candidates (Q-43(f)), each with the default this note and ADR-075 apply.

---

## 1. Scope, method and what was not done

- **Scope.** Ledger row X6 and Q-43(a). The topology is ADR-074's: us-central1 home, us-east4 second region, sizing unchanged. EU material is out (X7).
- **Method.**
  1. GCP's pricing pages are server-rendered with every region's tables embedded. Each page was fetched once with `curl` and parsed per region label, and the default rendering was checked against the parsed us-central1 block. a3-highgpu-8g, for example, reads $88.490000119/h in both.
  2. The worksheet was then re-based by a scripted patch of `assumptions.csv`, with CRLF line endings preserved and a round-trip proven byte-identical, and by a minimal patch of `capacity.py`. Both were re-run, and `--check` passes: "worksheet v3, price book v2", no unused assumptions.
- **Not re-derived.**
  - K4's per-product layers were not re-allocated on v3 quantities (`62_X5` §1.3 left that open). §4.2 re-prices K4's v1-basis layers by the v2→v3 ratio of each cost pool, which isolates the price change, and labels it so.
  - The LLM class prices (external providers) carry over unchanged.
- **Not edited.** The registers, the ledger, the syntheses and `docs/spec_src/` (§6 is for the patch phase).

## 2. Price book v2: the evidence

Every price is us-central1 unless marked, at 730 h per month. GCP bills storage and transfer per GiB (2³⁰ B). Prices were extracted from the page's own region blocks.

### F1 — Accelerator VMs: A3 High lists at $88.49/h (8 × H100), with DWS flex-start, DWS calendar mode, Spot and 1- and 3-year CUD columns; A2 and G2 rows recorded for reference

**Claim:** The accelerator-optimized price table has six price columns per machine type: on-demand, DWS flex-start, DWS calendar mode, current Spot, 1-year resource CUD and 3-year resource CUD. Its rows (USD per hour):

| Machine type | GPUs | On-demand | Flex-start | Calendar | Spot | CUD 1y | CUD 3y |
|---|---|---|---|---|---|---|---|
| a3-highgpu-8g (208 vCPU, 1,871 GB, 6,000 GiB SSD) | 8 × H100 | **88.490000119** | 38.32 | 41.60 | 52.700460712 | 61.383674231 | 38.864383195 |
| a3-megagpu-8g | 8 × H100 | 93.400712807 | 40.32 | 44.00 | 50.109772712 | 64.206558727 | 40.650103355 |
| a2-highgpu-1g (12 vCPU, 85 GiB) | 1 × A100 | 3.673385 | 2.00 | N/A | 2.20401 | 2.31420704 | 1.285708338 |
| a2-ultragpu-1g | 1 × A100 80 GB | 5.06879789 | 2.40 | N/A | 3.041134795 | 4.199690411 | 3.499997559 |

The G2 table adds two compute flexible CUD columns (1y, 3y) before the DWS columns:

| Machine type | GPUs | On-demand | Flex 1y | Flex 3y | Spot | CUD 1y | CUD 3y |
|---|---|---|---|---|---|---|---|
| g2-standard-4 | 1 × L4 | 0.706832276 | 0.558397485 | 0.402894397 | 0.423016 | 0.445304335 | 0.318074524 |

- **Per H100-hour on A3 High:** $11.0613 on demand, $4.79 flex-start, $5.20 calendar mode, $6.588 Spot (0.596), $7.673 on a 1-year CUD (0.694) and $4.858 on a 3-year CUD (0.439).
- **Eligibility.** The page states that these machine types are not eligible for sustained-use discounts or for flexible CUDs.
- **us-east4.** The page's region data carries no A3 or A2 block for us-east4. G2 in us-east4 is $0.704517824 on demand.

**Status:** VERIFIED (us-central1). us-east4 A3 is INACCESSIBLE on this page.
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/products/compute/pricing/accelerator-optimized` (S-X6-01). The legacy `https://cloud.google.com/compute/gpus-pricing` returns the JavaScript-only overview.
**Retrieved:** 2026-11-30T18:42:04Z
**Implication for the spec:** `gpu_usd_h` = $11.06125, `gpu_r1_mult` 0.6937 (new), `gpu_r3_mult` 0.4392, `gpu_spot_mult` 0.5956, `gpu_block_usd_h` $5.20 (calendar mode), `gpu_flexstart_usd_h` $4.79 (new). The v0 GPU is g2-standard-4. A3 us-east4 is assumed equal to us-central1 (UNVERIFIED; RK delta).
**Outline delta:** CORRECTS `55_K4` F3, F4 (the GPU rows of price book v1)

### F2 — General-purpose shapes: C3 and C4 price identically per vCPU; resource CUDs are 0.63 and 0.45 everywhere; Spot is family-specific (C3 0.354, C4 0.599)

**Claim:** On-demand and CUD prices (USD per hour). Each table carries five price columns in this order: on-demand, compute flexible CUD 1y and 3y, resource CUD 1y and 3y.

| Machine type | vCPU | GiB | On-demand | Flex 1y | Flex 3y | Res 1y | Res 3y | Spot (S-X6-06) |
|---|---|---|---|---|---|---|---|---|
| **c3-highmem-176** | 176 | 1,408 | **11.643104** | 8.38303488 | 6.28727616 | 7.335328 | 5.239344 | 4.124032 |
| **c3-highcpu-176** | 176 | 352 | **7.484576** | 5.38889472 | 4.04167104 | 4.715392 | 3.368112 | 2.651968 |
| c4-highmem-192 | 192 | 1,488 | 12.512544 | 9.00903168 | 6.75677376 | 7.883088 | 5.630592 | 7.489296 |
| c4-highcpu-192 | 192 | 384 | 8.164992 | 5.87879424 | 4.40909568 | 5.144064 | 3.674304 | 4.887168 |
| **c4-highmem-192-lssd** (12,000 GiB) | 192 | 1,488 | **15.142680986** | 10.90273031 | 8.177047733 | 9.540074301 | 6.814153644 | 9.064090521 |
| n2-highmem-128 | 128 | 864 | 7.706976 | 5.54902272 | 4.16176704 | 4.855136 | 3.468448 | 4.623168 |
| n4-highmem-80 | 80 | 640 | 4.7608 | 3.427776 | 2.570832 | 2.9992 | 2.1424 | 2.71312 |
| c3d-highmem-360 | 360 | 2,880 | 22.0446 | 15.872112 | 11.904084 | 13.88736 | 9.91836 | — |
| c3-highmem-8 / c3-highcpu-8 (v0) | 8 | 64 / 16 | 0.529232 / 0.340208 | | | 0.333424 / 0.214336 | 0.238152 / 0.153096 | 0.187456 / 0.120544 |
| c4-highmem-8-lssd (v0) | 8 | 62 | 0.603547781 | | | 0.380242822 | 0.271594301 | 0.361266329 |

- **Uniform CUDs.** The resource-based CUD ratio is 0.630 (1y) and 0.450 (3y) on every C3 and C4 row.
- **us-east4 equals us-central1** for C3, C4 and N4. N2 is 1.126× there (n2-highmem-128: $8.679584).
- **us-east4 Spot is lower for C3:** 0.2265 on c3-highcpu-176 ($1.695584).
- **Memory-optimized (S-X6-04, reference only):** m3-megamem-128 (128 vCPU, 1,952 GiB) is $14.4096 on demand, with resource CUDs $8.52544 (1y) and $4.32416 (3y, 0.300); the flexible 1-year column equals on-demand (no 1-year discount). m3-ultramem-128 (3,904 GiB) is $24.3648.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/products/compute/pricing/general-purpose` (S-X6-02); `https://cloud.google.com/products/compute/pricing/memory-optimized` (S-X6-04); `https://cloud.google.com/spot-vms/pricing` (S-X6-06): "Spot prices are variable and can change up to once every day, but provide discounts of up to 91% off of the corresponding default price".
**Retrieved:** 2026-11-30T18:42:04Z; Spot 2026-11-30T18:45:46Z
**Implication for the spec:** the RAM tier on c3-highmem-176 and the CPU fleets on c3-highcpu-176 (same per-vCPU list as C4, far cheaper Spot). Index NVMe on c4-highmem-192-lssd (F3, D2). The Spot multipliers are a dated snapshot, and REQ-K4-04's staleness alarm must cover them (REQ-X6-07).
**Outline delta:** CORRECTS `55_K4` F3 (the CPU, RAM and NVMe multipliers)

### F3 — Storage-optimized shapes and Titanium SSD: Z4M is the cheapest NVMe per TB; C4 `-lssd` pairs RAM with SSD at 1:8; IOPS read from the machine docs

**Claim:**
- **Z4M (on-demand / res 1y / res 3y / Spot, USD per hour).** z4m-highmem-48 is 48 vCPU, 366 GiB and 42,000 GiB of Titanium SSD at **$9.861329918** / 6.705689704 / 4.338977844 / Spot 3.944531967, with 3,900,000 read IOPS. z4m-highmem-32 is 28,000 GiB at $6.574219945 with 2,600,000 IOPS.
- **Z3.** z3-highmem-88-highlssd is 88 vCPU, 704 GiB and 36,000 GiB at $13.000009479 (us-east4 $13.394530027). z3-highmem-176-standardlssd is 176 vCPU, 1,408 GiB and 36,000 GiB at $22.054813479 (us-east4 $22.449334027).
- **C4 `-lssd`.** c4-highmem-192-lssd is 32 × 375 GiB = 12,000 GiB with 4,800,000 read IOPS.
- **Local SSD** is $0.000109589 per GiB-hour ($0.080 per GiB-month). Flexible CUDs are 0.72 and 0.54, resource CUDs 0.63 and 0.45. "Spot prices provide smaller discounts for Local SSD disks".
- **PD and Hyperdisk (per GiB-month):**
  - PD Standard $0.040, PD Balanced $0.100, PD SSD $0.170;
  - Hyperdisk Balanced $0.080, plus IOPS and throughput above the 3,000 IOPS / 140 MBps baseline;
  - Hyperdisk Extreme $0.125 plus $0.032 per IOPS-month;
  - Hyperdisk Throughput $0.005 plus $0.25 per MBps-month.

**Status:** VERIFIED. Hyperdisk throughput limits per disk were not read.
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/products/compute/pricing/storage-optimized` (S-X6-03); `https://docs.cloud.google.com/compute/docs/storage-optimized-machines` (S-X6-19, the Z4M IOPS table); `https://docs.cloud.google.com/compute/docs/disks/local-ssd` (S-X6-18, the Titanium SSD performance table); `https://docs.cloud.google.com/compute/docs/general-purpose-machines` (S-X6-20, the C4 `-lssd` shapes); `https://cloud.google.com/compute/disks-image-pricing` (S-X6-07).
**Retrieved:** 2026-11-30T18:42:04Z (prices); 2026-11-30T18:47:03Z (docs and disk pricing)
**Implication for the spec:** per usable TB-month at `node_ssd_usable` 0.7, Z4M is **$228** (3-year $100), c4-highmem-192-lssd $1,226, and v1's i4i $382. The dense class carries KV and the content cache (D2). PD and Hyperdisk are not in the worksheet; they are price-book rows for the patch phase.
**Outline delta:** CORRECTS `55_K4` §1.2 (the NVMe class); EXTENDS ADR-055 (a new node class)

### F4 — Cloud Storage: Standard $0.020, Coldline $0.004 (90-day minimum), Rapid zonal $0.110 per GiB-month; Class A $0.005 and Class B $0.0004 per 1,000

**Claim:**

| Item (us-central1, regional) | Rate | Notes |
|---|---|---|
| Standard / Nearline / Coldline / Archive storage | $0.000027397 / 0.000013699 / 0.000005479 / 0.000001644 per GiB-hour = **$0.020 / 0.010 / 0.004 / 0.0012** per GiB-month | us-east4: $0.023 / 0.013 / 0.006 / 0.0025; us-west1 equals us-central1 |
| Rapid storage (zonal) · Rapid Cache | $0.110 · $0.090 per GiB-month | zonal in us-central1, us-east1, us-east4, us-east5, us-west4 |
| Minimum storage duration | none / 30 / 90 / 365 days; Rapid none | early deletion is billed to the minimum |
| Class A · Class B per 1,000 (flat namespace) | Standard $0.005 · $0.0004; Nearline $0.01 · $0.001; Coldline $0.02 · $0.01; Archive $0.05 · $0.05 | Rapid Class B (hierarchical) $0.0002 |
| Retrieval per GiB | Standard and Rapid $0; Nearline $0.01; Coldline $0.02; Archive $0.05 | |
| Dual-region replication, North America | $0.02 per GiB (turbo $0.04) | dual-region Standard $0.022 per region |

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/storage/pricing` (S-X6-08), page text and per-region data blocks.
**Retrieved:** 2026-11-30T18:41:45Z
**Implication for the spec:**
- **Rows.** `obj_standard_usd_gib_mo` 0.02, `obj_cold_usd_gib_mo` 0.004 (Coldline), `obj_zonal_usd_gib_mo` 0.11 (GCS Rapid replaces S3 Express One Zone), `obj_get` 0.0004 and `obj_put` 0.005.
- **Proration.** History's cold residency is 150 days (180 − 30), so the 90-day Coldline minimum costs nothing (`obj_cold_min_days`; ADR-055 §7 implemented). This closes OQ-383 and CF-080 for GCP.
- **Archive.** Archive would bill 365 days for 150 resident, which is $0.0029 effective, plus $0.05/GiB retrieval for Snapshot reads. It is a lever (§4.3), not the default.
**Outline delta:** CORRECTS `13_B2` F8 (object-store rates); CLOSES OQ-383 (GCP)

### F5 — Network: inter-zone $0.01/GiB; inter-region within North America $0.02/GiB; internet egress to North America $0.12 → $0.08/GiB (Premium) or $0.085 → $0.045 (Standard)

**Claim:**
- **Inside GCP.** VM-to-VM traffic to a different zone in the same region is $0.01 per GiB. Between regions with both ends in North America it is $0.02 per GiB.
- **Premium Tier egress to North America:** $0.12 per GiB from 1 GiB to 1 TiB, $0.11 to 10 TiB, and $0.08 above.
- **Standard Tier:** $0.085 from 200 GiB to 10 TiB, $0.065 to 150 TiB, and $0.045 above; contact sales beyond 500 TiB.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/vpc/network-pricing` (S-X6-09).
**Retrieved:** 2026-11-30T18:41:45Z
**Implication for the spec:**
- **Transfer row.** `inter_region_usd_gib` = $0.02, which matches v1's nominal $0.02/GB and is ≈ 7% cheaper per byte.
- **Not modelled.** Inter-zone traffic (3 failure domains) and customer egress stay unmodelled, as in v1 (RK-035). The bill is ≈ $0.08/GiB on response bytes, which K4 never priced; not a q-candidate, recorded as a risk delta.
**Outline delta:** CORRECTS `13_B2` S-B2-19 (`inter_region_usd_gb`, the X7 placeholder)

### F6 — GKE: $0.10 per cluster-hour in every mode; Autopilot adds an H100 premium

**Claim:**
- **Cluster fee.** "A flat cluster management fee of $0.10 per cluster per hour … applies to all GKE clusters irrespective of the mode of operation, cluster size, or topology", with a $74.40 monthly free-tier credit per billing account.
- **Autopilot premium.** The Autopilot table lists an "H100 GPU Premium (GPU)" of $1.17 per hour.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/kubernetes-engine/pricing` (S-X6-10).
**Retrieved:** 2026-11-30T18:41:45Z
**Implication for the spec:** a new line, `cost_platform_fees` (3 clusters × 2 regions ≈ $438/month). GPU and large-node pools run on GKE Standard, never Autopilot (REQ-X6-13).
**Outline delta:** EXTENDS `60_X3` §5.2 row 29

### F7 — Bigtable: $0.65 per node-hour (CUD 0.80 / 0.60), SSD $0.170 per GiB-month per cluster copy, 5 TiB per node, 17k reads or 14k writes per second per node

**Claim:**
- **Nodes.** Enterprise nodes are $0.65 per hour, with a 1-year CUD of $0.52 and a 3-year CUD of $0.39. Enterprise Plus is $0.85 / $0.68 / $0.51.
- **Storage.** SSD storage is $0.000232877 per GiB-hour ($0.170 per GiB-month) and HDD $0.026, "and you are charged for every copy of your data". There is "no charge for replication between clusters in a single region".
- **Throughput.** A node gives "up to 17,000 rows per second" of reads or "up to 14,000 rows per second" of writes (1 KB rows).
- **Storage per node.** The limit is 5 TB (binary) per node without tiered storage, with "only 70% of these limits" as the best practice. The storage-utilisation target is 70% for throughput and 60% for latency, and the CPU target is 90% for throughput and 60% for latency.

**Status:** VERIFIED. The throughput of conditional (read-modify-write) mutations was not read.
**Evidence class:** E4
**Evidence:** `https://cloud.google.com/bigtable/pricing` (S-X6-11); `https://docs.cloud.google.com/bigtable/docs/performance` (S-X6-12); `https://docs.cloud.google.com/bigtable/quotas` (S-X6-13).
**Retrieved:** 2026-11-30T18:41:45Z (pricing); 2026-11-30T18:48:29Z (docs)
**Implication for the spec:** the H2 comparison (D4) is now a worksheet scenario. The rows are `bt_*`, `kv_lookups_per_attempt` and `kv_writes_per_attempt`, and the outputs are `kv_bt_nodes*` and `scenario_kv_bigtable_*`.
**Outline delta:** REPLACES `60_X3` F8's DynamoDB half

### F8 — Committed-use discounts: resource-based up to 55% (70% memory-optimized; GPUs 55–65%), uncancellable, regional; compute flexible 28% / 46% (A3 ineligible); SUDs only on N1, N2, N2D, C2, M1, M2

**Claim:**
- **Resource-based CUDs** cover "vCPUs, memory, GPUs, Local SSD disks". They give "up to 55% … for most machine types … up to 70%" for some, and on GPUs "up to 55% … for some GPU types … up to 65%".
- **Terms.** A commitment is linked to its region and project, activates the next day, and "you can't cancel or delete it". GPU and Local SSD commitments need attached reservations.
- **Compute flexible CUDs** are billing-account-wide across regions and families. They give 28% (1y) and 46% (3y) for C2, C3, C3D, C4, N2, N4, Z3 and others; 22% and 46% for Z4D and Z4M; 21% and 43% for G2; and on memory-optimized M-series 63% for 3 years only, with no 1-year discount. They are 28% and 46% for GKE.
- **Accelerator-optimized types are not eligible** for flexible CUDs or SUDs (F1).
- **SUDs** apply only to N1, N2, N2D, C2, M1 and M2 (up to 20% or 30%). Discounts are mutually exclusive.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://docs.cloud.google.com/compute/docs/instances/committed-use-discounts-overview` (S-X6-14); `https://docs.cloud.google.com/compute/docs/instances/signing-up-committed-use-discounts` (S-X6-15); `https://docs.cloud.google.com/compute/docs/sustained-use-discounts` (S-X6-21); `https://cloud.google.com/products/compute/pricing` (S-X6-22, the discount-ordering text); `https://docs.cloud.google.com/docs/cuds-spend-based` (S-X6-23, a general description only, no rates).
**Retrieved:** 2026-11-30T18:47:03Z; SUD 2026-11-30T18:50:52Z; S-X6-22 2026-11-30T18:41:45Z
**Implication for the spec:**
- **Commitments.** ADR-057's commitments become resource-based CUDs, with the shares unchanged. The flexible CUDs are a scenario (`cost_total_ex_llm_flex` $6.18M against $5.86M).
- **List.** List is the on-demand price, because the chosen families earn no SUD.
- **Uncancellable terms** keep INV-190's 12-month-floor rule load-bearing.
**Outline delta:** CORRECTS `55_K4` F3 (aggregator multipliers → GCP CUD columns)

### F9 — DWS calendar mode is the reserved-block analogue (1–90 days, 1–80 GPU VMs per request, ≥ 87 h lead, no CUD); flex-start runs up to 7 days once allocated, without a guarantee

**Claim:**
- **Calendar mode.**
  - **Size and term.** It reserves "between 1 and 80 VMs" per request for GPU VMs (A3 High with 8 GPUs eligible), for "between 1 and 90 days".
  - **Lead time.** The start must be at least "87 hours (three days and 15 hours)" after the request.
  - **Cancellation and discounts.** A request can be cancelled only if its start is more than 30 days away, or within 24 h of approval with the start at least 4 days away. "You can't apply committed use discounts (CUDs) or sustained use discounts (SUDs)".
- **Flex-start VMs** "keep running for a maximum of seven days" once allocated. If resources are not found within the wait window, "the VM creation request fails".

**Status:** VERIFIED. A fleet-wide ceiling on calendar-mode GPUs was not found (UNVERIFIED).
**Evidence class:** E4
**Evidence:** `https://docs.cloud.google.com/compute/docs/instances/future-reservations-calendar-mode-overview` (S-X6-16); `https://docs.cloud.google.com/compute/docs/instances/about-flex-start-vms` (S-X6-17).
**Retrieved:** 2026-11-30T18:47:03Z; 2026-11-30T18:53:44Z
**Implication for the spec:**
- **The block.** ADR-017's 2,048-GPU, 96-hour block is ≥ 4 calendar-mode requests, booked ≥ 87 h ahead, at $5.20 per GPU-hour.
- **Flex-start** fits retryable `backfill` work, not a migration's fixed window.
**Outline delta:** CORRECTS `26_E3` F12 and ADR-017's block limits (AWS Capacity Blocks)

### F10 — Not read in this row (each one hedged where it is used)

- **A3 pricing in us-east4.** INACCESSIBLE on S-X6-01 (no region block). Assumed equal.
- **The GCS create-only precondition** that replaces S3's `If-None-Match: *` (INV-1 in §XIV.11). Not read. The `object_store` crate's create mode on its GCS backend must be confirmed by the conformance suite (REQ-X6-11).
- **Hyperdisk throughput limits, L4 peak FLOPs, Bigtable conditional-write throughput and GCS read throughput per VM.** Not read. Each appears only as a lever or an UNVERIFIED factor (`bt_cas_write_factor` = 2).
- **Cloud SQL, AlloyDB, Pub/Sub, Cloud Load Balancing, Cloud NAT and Managed Prometheus.** Named in §5 as forms only. No price of theirs is used.

## 3. Decisions

### D1 — Price book v2 = GCP list at us-central1, one region's prices, forward-only; ADR-075 supersedes ADR-055's AWS basis

**Decision:** ADR-075 items 1, 3 and 7.
- **Basis.** List is the on-demand hourly price × 730 h. Committed is the ADR-057 portfolio on resource-based CUDs. Storage and transfer are billed per GiB.
- **Regions.** All regions are priced at us-central1. The us-east4 deltas read are C3, C4 and Z4M 0%, Z3 +3.0%, N2 +12.6%, and GCS Standard +15% (≈ +$1.2k/month on the second region's content store).
- **LLM class rows** carry over from v1 unchanged.
- **The pin is worksheet v3 · price book v2.** v2's output is `capacity_output_v2_aws.md`.

**Options considered:**
- (a) us-central1 list for all regions;
- (b) a per-region price column;
- (c) us-east4 list for the second region's lines only.

**Why not the others:** (b) and (c) add a model dimension for < 0.1% of COGS with the families chosen. They become worth it only if a dearer family enters the second region.
**Invariant:** INV-191 (unit costs reproducible from the worksheet and price-book versions), INV-190 (a reservation settles under its own version), INV-188 (the price book is separate from the rate card).
**Failure mode:** a Spot multiplier drifts daily (F2), and committed totals with Spot shares go stale. *Mitigation:* REQ-K4-04's staleness alarm, with a ≤ 30-day re-read for Spot rows (REQ-X6-07).
**Evidence:** F1–F9.

### D2 — Five node classes: the nearest GCP shape per worksheet class, plus a storage-dense NVMe class

**Decision:** ADR-075 item 2.

| Class | Shape | $/h | Basis of the choice (arithmetic on worksheet v3) |
|---|---|---|---|
| RAM (`ram_node_*`) | c3-highmem-176 (176 vCPU, 1,408 GiB) | 11.643104 | $0.008269 per GiB-h, equal to r7i. On the index portfolio (70% 3-year + 30% 1-year) it is $0.004168 per GiB-h, against N2's $0.004496. vCPU:GiB matches v1, so `cpu_ms_shard_*` stays valid. |
| Index NVMe (`ssd_node_*`: T1, T2, KE warm) | c4-highmem-192-lssd (1,488 GiB, 12,000 GiB, 4.8M IOPS) | 15.142681 | T2 needs RAM : NVMe ≈ 21.1 : 182.9 TB per replica (1 : 8.7). This shape is 1 : 8.1. T1 + T2 cost $454/h per replica, against v1's $450/h. Z3-88 costs $767/h. |
| Storage-dense NVMe (`dense_node_*`, new: KV, content cache) | z4m-highmem-48 (366 GiB, 42,000 GiB, 3.9M IOPS) | 9.861330 | $228 per usable TB-month. KV on the index class would need 52 nodes, ≈ +$0.46M/month. |
| CPU (`cpu_node_*`) | c3-highcpu-176 (352 GiB) | 7.484576 | per-vCPU equal to C4, and Spot 0.354 against 0.599. Render (70% Spot) costs $456k committed, against ≈ $0.66M on c4-highcpu-192. |
| GPU (`gpu_usd_h`) | a3-highgpu-8g ÷ 8 (H100 80 GB) | 11.061250 | the same GPU as v1, so `gpu_peak_flops` stays valid |

**Options considered:**
- (a) one NVMe class on Z3 or Z4D;
- (b) one NVMe class on C4 `-lssd`;
- (c) two NVMe classes (chosen);
- (d) the RAM tier on M3 memory-optimized (3-year CUD 0.30);
- (e) the RAM tier on N2 with SUD;
- (f) L4 for small read roles.

**Why not the others:**
- (a) costs ≈ +$1.1M/month on the index tiers.
- (b) costs ≈ +$0.46M/month on KV.
- (d) is −31% per committed GiB, but at an unmeasured shard CPU (−27% vCPU and +39% RAM per shard against C3); K2 measures it (§4.3).
- (e) is +8% on the committed portfolio.
- (f) needs L4 FLOPs and latency evidence not read in this row.

**Invariant:** INV-191. Every derived count (shards, nodes, fan-out) comes from the worksheet, never by hand.
**Failure mode:** the derived counts move. T2 has 21 shards (28), T1 9 (13), T0 15 (14), KE 9 nodes (8), KV 16 (22) and render 218 (200). Fan-out is 38.7 (46.6) and P(all on time) 67.8% (62.6%). Some spec text and two ADRs (ADR-016, ADR-030) assumed v1's counts. They are amended, and the spec anchors are in §6.
**Evidence:** F2, F3; `capacity_output.md` groups 6–7 and 11.

### D3 — Worksheet v3: the minimal model changes the GCP basis forces

**Decision:** `capacity.py` changes only where the model changes.
1. **The storage-dense class.** It is used by `kv_nodes`, `kv_nodes_uniform_x3`, `cost_kv_fleet`, the content-cache nodes and the standby scenario.
2. **GiB billing** for object storage, Bigtable storage and transfer (divide by 2³⁰, not 10⁹).
3. **`commit_mult` prices a GPU 1-year share** at `gpu_r1_mult` (v1 priced it at on-demand).
4. **Cold-class proration** (`_cold_proration`, ADR-055 §7).
5. **A GKE fee line**, `cost_platform_fees`.
6. **Scenario rows:**
   - `cost_total_ex_llm_flex` (flexible CUDs);
   - `scenario_write_gpu_flexstart` (the write pool's Spot share on DWS flex-start);
   - `kv_bt_nodes*` and `scenario_kv_bigtable_*` (H2);
   - `scenario_secondary_home_peak_*` (ADR-056's 99.99% path, us-east4 sized to the home read side; X7's hand-off);
   - the older `scenario_us_standby_*` is relabelled "one more US read region at second-region sizing".
7. **The sensitivity rows** for `obj_cold_usd_gib_mo` (Archive $0.0012 to Nearline $0.010) and `gpu_usd_h` (flex-start $4.79 to list $11.06).
8. **The report** prints v2 (AWS) beside v3 and computes the T9 sentence from the data.
9. **Renamed ids** are listed in `di_dispositions.csv` (item ADR-075, status `renamed (X6)`).

**Options considered:**
- (a) re-price only, keeping v1's single NVMe class;
- (b) the minimal model changes above (chosen);
- (c) a full CT-373 unit-cost layer in the worksheet.

**Why not the others:** (a) mis-sizes KV by 3.3× or the index by +$1.1M/month, depending on the shape chosen. (c) is K4's open v3 item (`62_X5` §1.3), not a price re-base. §4.2 gives the price-only answer.
**Invariant:** INV-191; the worksheet's own unused-assumption check passes.
**Failure mode:** a spec citation of a renamed id (`s3_*`, `inter_region_usd_gb`, `content_class_express`, `cost_content_storage_express`) dangles. §6.4 lists them, and the patch lint catches them (REQ-X6-12).
**Evidence:** `python3 capacity.py --check` → "capacity_output.md is current (worksheet v3, price book v2)"; "Unused non-display assumptions: none".

### D4 — H2: crawl state stays self-run TiKV on GCP; Bigtable is the named managed runner-up, and the price gap that justified self-run has shrunk from ≈ 2.9× to 1.2× (list) and 1.9× (committed)

**Decision:** keep `60_X3` D8.
- **Placement.** TiKV runs on GKE on the storage-dense class (16 × z4m-highmem-48, ×3 Raft for the core and ×2 for the near-dup state), behind `CrawlStateStore`. Bigtable is the runner-up.
- **The comparison at the reconciled size** (`kv_state_bytes` 160.2 TB per copy; `capacity_output.md` group 12):

| Option | Nodes | List $/month | Committed $/month |
|---|---|---|---|
| **Self-run TiKV** (`cost_kv_fleet`) | 16 z4m-highmem-48 | **$115.2k** | **$59.0k** |
| Bigtable, 2 clusters in us-central1 zones (`scenario_kv_bigtable_*`) | 95 per cluster: storage needs 42 at 5 TiB × 0.7; throughput needs 95 at 3.64×10⁵ lookups/s and 2.08×10⁵ writes/s × 2 (conditional) × peak 1.3 ÷ CPU 0.7 | $140.9k | $110.2k |
| Bigtable, 1 cluster (zonal availability) | 95 | ≈ $70.5k | ≈ $55.1k |
| Bigtable, 2 clusters, conditional writes at 1× | 68 | ≈ $115k | ≈ $93k |
| *v1 (AWS):* DynamoDB on demand vs TiKV (22 i4i) | — | ≈ $0.42M vs $0.144M–0.176M | — |

- **Verdict.** H2 does not flip. Self-run is cheaper committed in every Bigtable configuration that matches TiKV's zone-loss survival, and it keeps a proprietary API out of the core path (Q-43(a)). Bigtable reaches parity only as a single cluster, which accepts that a zone event stalls crawling and the L1 freshness lanes.

**Options considered:**
- (a) TiKV self-run (chosen);
- (b) Bigtable behind the same adapter;
- (c) Bigtable with its HBase-compatible client;
- (d) FoundationDB, excluded as in `60_X3` F7.

**Why not the others:** (b) and (c) cost +$26k list and +$51k committed per month, and put a proprietary data API in the core path. Their advantages are managed operations and no immature Rust client (`60_X3` F2). Those are real, but not priced: K4 excludes people.
**Switch to (b) when:**
1. the S4/S8 load test shows TiKV cannot sustain 2× N4's write rate on the priced fleet (unchanged); or
2. the `tikv-client` crate lags a needed server feature for two quarters (unchanged); or
3. the measured operations effort of the TiKV fleet costs more than the committed gap (≈ $51k/month); or
4. Bigtable's measured conditional-write factor is ≤ 1.5 and the operator accepts a single cluster for crawl state.
**Invariant:** INV-26 (exact seen-test; no silent URL loss), INV-12 (owner epochs), ADR-007 D5 ("never durable truth").
**Failure mode:** Bigtable has no multi-row transaction. A fenced batch must check-and-mutate per row, with the epoch in the row, which is why `bt_cas_write_factor` = 2 (UNVERIFIED).
**Evidence:** F3, F7; `60_X3` N4, N8, D8.

### D5 — The T2 staging rule on the GCP index shape: B's views reload from the segment store at the swap (default); in-place staging can be bought back

**Decision:** ADR-016 is amended.
- **Why the fit fails.** On c4-highmem-192-lssd a T2 shard holds ≈ 8.71 TB (182.9 TB ÷ 21) and B's staged codes and int8 add ≈ 4.93 TB (3.7 TB × 28 ÷ 21). That is 13.6 TB, against 12.9 TB of raw Titanium SSD, so CF-090's in-place fit fails.
- **The rule.** T2 follows T0's pattern: Rule T's surge group S holds A, and the swapped replicas reload B from the segment store. The surge hold time and the reload time are UNVERIFIED until K2 measures them (REQ-X6-08).

**Options considered:**
- (a) segment-store reload (chosen);
- (b) z3-highmem-176-standardlssd T2 nodes (36,000 GiB): 20 nodes per replica with 14.3 TB of 38.65 TB used during staging (37%), ≈ +$0.45M/month list;
- (c) 32 c4-highmem-192-lssd T2 nodes, sized for staging at 0.7 usable: ≈ +$0.6M/month;
- (d) staging on Hyperdisk Balanced attached for the migration window, ≈ $10k per migration in capacity, with throughput limits not read.

**Why not the others:** (b) and (c) pay every month for a ≤ 2-per-year event. (d) is the cheapest, but rests on unread throughput limits. It is the first lever if K2 measures the segment-store reload at > 30 min per replica swap.
**Invariant:** INV-164 (Rule T: every bound model set is servable on ≥ h_min in-sync replicas); REQ-E5-08 as amended by ADR-016.
**Failure mode:** a slow reload stretches each per-replica swap, so `W_both` and the surge hold lengthen. ADR-016's revisit trigger (surge > 10% of the lifecycle) watches it.
**Evidence:** worksheet v3 `nodes_t2`, `ssd_tier_t2`, `ssd_node_tb`; ADR-016 (X1e W7).

### D6 — The DR storage region and removal-quorum witness is us-west1 (Oregon)

**Decision:** us-west1.
- It is outside both serving regions' failure domains.
- It has GCS Standard and C3 prices equal to us-central1's (F2, F4), and $0.02/GiB transfer within North America.
- It closes ADR-048's and ADR-074's "X6 names it".

**Options considered:**
- (a) us-west1 (chosen);
- (b) us-east1, South Carolina (same prices; geographically nearer us-east4);
- (c) us-east5, Columbus (Z4D and Z4M available; nearer both serving regions).

**Why not the others:** (b) and (c) are nearer the serving regions. Price does not separate them.
**Invariant:** INV-180 (the combined removal-quorum invariant, ADR-048 item 7).
**Failure mode:** a West Coast witness adds latency to quorum rounds. Quorum writes are off the request path (ADR-048), so this is tolerated.
**Evidence:** F2, F4, F5.

## 4. K4 headlines on GCP (design point)

### 4.1 Totals, the largest lines and the sensitivity rows (worksheet v3)

| Line (rank on v3 list) | v2 (AWS) list | **v3 (GCP) list** | v3 committed | share of v3 list |
|---|---|---|---|---|
| 1 Read-path GPUs (`cost_read_gpu`) | $1.68M | **$2.71M** | $1.49M | 23.5% |
| 2 Serving-index fleet (`cost_index_fleet`) | $2.29M | **$2.30M** | $1.16M | 20.0% |
| 3 Write pool EMB (`cost_embed_gpu`) | $1.11M | **$1.79M** | $843k | 15.6% |
| 4 Write pool EXT (`cost_ke_gpu`) | $979k | **$1.57M** | $741k | 13.7% |
| 5 Render fleet (`cost_render_fleet`) | $1.25M | **$1.19M** | $456k | 10.4% |
| 6 KE query fleet (`cost_ke_fleet`) | $371k | $383k | $193k | 3.3% |
| 7 CPU fleets (`cost_cpu_fleets`) | $407k | $382k | $154k | 3.3% |
| 8 Crawl history (`cost_history`) | $416k | $378k | $378k | 3.3% |
| 11 Crawl-state KV (`cost_kv_fleet`) | $176k | $115k | $59k | 1.0% |
| **Infrastructure total** | **$9.25M** | **$11.5M** | **$5.86M** | |
| LLM tokens (`cost_llm_month`) | $3.17M | $3.23M | $3.23M | 22% of COGS |
| **Total COGS** | **$12.4M** | **$14.7M** | **$9.09M** | |
| Per 10³ requests, with LLM | $1.18 | $1.40 | $0.865 | |
| 1-year-only sensitivity (`cost_total_ex_llm_1yr`) | $5.62M | $6.63M | — | |

- **Commitments.** They still halve infrastructure: ×0.51 against v1's ×0.50. On committed prices, LLM tokens are the largest single line, at 35.5% of $9.09M.
- **Sensitivity** (`capacity_output.md` §Sensitivity). The top rows by swing in list COGS are:
  - `llm_m_share_deep` at 1: +72% (v2: +85%);
  - `websets_active` at 10⁴: +59%;
  - `served_docs` doubled: +42%;
  - `ext_req_per_s` doubled: +36%;
  - `lex_ram_t2` at 1: +30%;
  - `gpu_usd_h` at the flex-start rate: −25%.

  The GPU price is now the sixth-largest single lever, and the largest price lever.
- **T9** stays "partly confirmed", with a new largest line. Search is cheap per request, the largest infrastructure line is read-path GPUs, and model-class routing is still the largest lever.

### 4.2 Per-product unit costs and margins (K4 §5.3 re-priced; E5)

**Method.** K4's §5.3 layers (v1 quantities) are multiplied by the v3 ÷ v2 ratio of the cost pool each layer draws on:
- **GPU** × 1.6077 at list, or × 0.886 committed against AWS list.
- **Shard CPU (the index fleet)** × 1.0013 at list, or × 0.505 committed.
- **Corpus pool** (infrastructure − read GPUs − 0.367 × index): × 1.182 at list, or × 0.587 committed.
- **Content GETs** × 1.0.
- **LLM** unchanged.

This isolates the price change. Re-allocating on v3 quantities is K4's open item (`62_X5` §1.3).

| Product (per 10³) | Price | K4 v1 total → margin | **GCP list:** serving / LLM / corpus → **total** | margin | GCP committed total → margin |
|---|---|---|---|---|---|
| `lite` | $4 | 0.34 → 91% | 0.098 / 0 / 0.298 → **0.40** | 90% | 0.20 → 95% |
| `auto` | $7 | 0.49 → 93% | 0.299 / 0.024 / 0.298 → **0.62** | 91% | 0.33 → 95% |
| `deep-lite` | $12 | 4.35 → 64% | 1.584 / 1.810 / 1.654 → **5.05** | 58% | 3.50 → 71% |
| **`deep`** | $12 | 13.0 → **−8%** | 4.682 / 5.440 / 4.963 → **15.08** | **−26%** | 10.46 → **+13%** |
| Answer | $5 | 1.08 → 78% | 0.306 / 0.610 / 0.295 → **1.21** | 76% | 0.92 → 82% |
| Contents (per 10³ pages) | $1 | 0.29 → 71% | 0.001 / 0.013 / 0.331 → **0.34** | 66% | 0.18 → 82% |
| Monitor run (judge every run → 30% non-empty) | $2 | 0.78 → 0.59 | 0.306 / 0.280→0.085 / 0.331 → **0.92 → 0.72** | 54% → 64% | 0.61 → 0.42 |

**`deep` on GCP list with K4's corrections (DD3):**

| Correction applied | Total per 10³ | Margin |
|---|---|---|
| none | $15.08 | −26% |
| pool-then-rerank (serving-variable $4.68 → ≈ $1.98) | $12.38 | −3% |
| plus a ≤ 50k S-class token cap | $11.48 | **+4%** |
| plus per-request corpus allocation | $6.85 | +43% |
| committed, with pool-then-rerank and the cap | $8.08 | +33% |

So on GCP list, `deep` needs **both** K4 fixes to clear break-even, against one on AWS. This is q-candidate 7.

**Unit economics** (K4 Verdict 10 re-based, E5):
- **Gross margin.** At ≤ $71.5M/month list revenue, gross margin is ≈ 79% at list COGS ($14.7M) and ≈ 87% committed. On v1 they were ≈ 85% and ≈ 91%.
- **Break-even** scales with the corpus pool: ≈ 425 mean req/s at list (v1 ≈ 360) and ≈ 240 committed (v1 ≈ 200), against Exa's disclosed ≈ 770 (CL-042).

**Other K4 headline items re-based:**
- **Storage per usable TB-month:**
  - RAM $8,031 (unchanged; 3-year $3,614);
  - index NVMe $1,226;
  - dense NVMe $228 (3-year $100);
  - GCS Standard $18.6, Rapid $102, Coldline $3.7.

  RAM : dense NVMe : standard : cold ≈ 2,150 : 61 : 5 : 1.
- **Per 10⁶ pages.** Embedding and extraction scale with the GPU rate (×1.61 at list), and rendering with the render fleet (×0.95).
- **Self-hosting (K4 Verdict 7, D6).** Self-hosting 8B on 3-year A3 costs $0.091 input / $0.273 output per 10⁶, against v1's $0.056 / $0.167.
  - **The Websets lane** costs ≈ $266k self-hosted on 3-year terms, against $361k external. At list, self-hosting loses ($608k).
  - **Interactive self-hosting loses further:** ≈ $2.8M, against $1.14M external.
  - **D3 and D6 stand.** Self-host flat load on committed GPUs only.

### 4.3 Levers this re-base found and did not take (each is a K2 measurement or an operator call)

| Lever | Effect at the design point | Why it is not the default |
|---|---|---|
| Write-pool Spot share on DWS flex-start ($4.79, below Spot's $6.59) | ≈ −$0.12M/month committed (`scenario_write_gpu_flexstart`) | allocation is not guaranteed and runs stop at 7 days; a measured obtain rate decides (q-candidate 5) |
| RAM tier on m3-megamem-128 (3-year CUD 0.30) | ≈ −31% per committed GiB on the RAM-tier nodes (T0 and KE, ≈ $0.51M committed), ≈ −$0.16M/month | 27% fewer vCPU and 39% more RAM per shard than C3; `cpu_ms_shard_*` is unmeasured (q-candidate 4) |
| History cold class on Archive ($0.0012 billed for 365 days ≈ $0.0029 effective) | ≈ −$50k/month storage | $0.05/GiB retrieval plus Class A/B $0.05 on Snapshot reads (DI-235 unapplied) |
| Small read roles (light reranker, query encoder) on G2 L4 ($0.707/h) | unknown | L4 FLOPs and latency not read; the heavy rerank's 120 ms budget assumes H100 |
| Compute flexible CUDs | +$0.32M/month committed | sells region and family flexibility the 12-month-floor rule does not need |

## 5. X3 addendum: the GCP form of each component (`60_X3` §5.2; Proposed, G2 ratified the stack under Q-43(e))

The rule (Q-43(a)): the core path stays free of proprietary APIs. A GCP-managed service is admitted in the core path only behind an adapter that has ≥ 2 conformance-tested backends, or when its wire protocol is open (PostgreSQL). Prices are given only where read (§2).

| # | Component | GCP form (default) | Managed runner-up / alternative | Switch when |
|---|---|---|---|---|
| 1 | Object storage | **GCS** (regional Standard; Coldline for history; Rapid zonal as the `content_class_zonal` option) through `object_store`; local filesystem in v0 | Amazon S3 or Azure through the same crate | price or portability needs outside GCP; create-only semantics fail the conformance suite (REQ-X6-11) |
| 2 | Table format | Lance on GCS; external manifest store on etcd (CT-358) | Iceberg (unchanged) | `60_X3` D5 |
| 3 | Derivation control | self-run on GKE | — | — |
| 4 | Executors and work transport | Rust workers on GKE (C3 Spot pools); PostgreSQL lease queues; KEDA | **Pub/Sub** (managed queue, replacing "SQS-class") | queue throughput > 5×10³ messages/s per class (unchanged) |
| 5 | Relational batch (DataFusion) | self-run on GKE batch pools (C3 Spot) | Spark (unchanged); a managed Spark service is a hosting variant | `60_X3` D6 |
| 6 | Coordination | etcd, 5 voters across 3 us-central1 zones, self-run on GKE | none named | write load > 5×10³/s or data > 4 GiB (unchanged) |
| 7 | Removal quorum | a separate etcd: 2 us-central1 + 2 us-east4 + a witness in **us-west1** (D6) | — | records > 4 GiB (unchanged) |
| 8 | Transactional stores (job store, ledgers, keys, metering, queues) | PostgreSQL self-run on GKE, one cluster per role (`60_X3` D7 unchanged) | **Cloud SQL for PostgreSQL / AlloyDB** (PostgreSQL wire protocol, so no proprietary API in the core path) | a role's operations effort exceeds its managed premium once priced (not read here; q-candidate 6), or a managed limit binds |
| 9 | Crawl-state KV | TiKV ×3 on GKE, on **z4m-highmem-48**; RocksDB before S8 | **Bigtable** behind `CrawlStateStore` | D4 conditions 1–4 |
| 10–16 | Lexical, vector, filter indexes; G5 build and shard servers; request runtime; KE query engine and construction | built in Rust, self-run on GKE: RAM tier c3-highmem-176, T1/T2 c4-highmem-192-lssd | — | `60_X3` D9, D10 |
| 17 | Model-serving engine | vLLM on **GKE Standard** A3 node pools (not Autopilot: $1.17 per H100-hour premium, F6) | TEI or SGLang (unchanged) | `60_X3` D11 |
| 18 | LLM gateway data plane | built; external providers | LiteLLM or an Envoy-based gateway (unchanged) | `45_I4` §8 |
| 19 | Durable job runtime | built on PostgreSQL (row 8's hosting) | Temporal (unchanged) | `45_I4` §8 |
| 20 | Fetch cells and egress gateway | self-run on GKE (C3 Spot 50%); per-node external addresses, avoiding a NAT gateway as v1 did | — | — |
| 21 | DNS tier | Unbound per zone, self-run | — | — |
| 22 | Render fleet | Chromium through Playwright on GKE, c3-highcpu-176 (30% 3-year + 70% Spot) | CDP from Rust (unchanged) | `60_X3` D13 |
| 23–24 | HTML extraction; PDF and OCR | built / bought, on GKE CPU and A3 pools | — | — |
| 25 | API gateway, limiter, metering | axum behind **Cloud Load Balancing** (L4/L7; HTTP in the request path, so no proprietary API) | Envoy at the edge (unchanged) | edge TLS or HTTP/3 needs |
| 26 | Developer surfaces | unchanged (no hosting decision) | — | — |
| 27 | Observability | OpenTelemetry, Prometheus, Jaeger self-run on GKE | Google Cloud Managed Service for Prometheus / Cloud Monitoring (same OpenTelemetry and Prometheus interfaces) | the self-run telemetry fleet exceeds `telemetry_share_max` |
| 28 | Evaluation and quality planes | self-run on GKE | — | — |
| 29 | Infrastructure | **GCP** (us-central1, us-east4; DR us-west1); GKE Standard + KEDA; OpenTofu; resource-based CUDs; Spot; **DWS calendar mode** for migration blocks; GPU clouds as overflow | compute flexible CUDs (scenario) | ADR-075 revisit trigger |
| 30 | Code context | self-run | — | — |
| 31 | Billing provider | Stripe-class (unchanged) | — | — |

## 6. Downstream impact (for the patch phase; X6 edits nothing under `docs/spec_src/`)

Line numbers are as of 2026-11-30T19:15Z (`docs/spec_src/` at that time). The patch phase re-greps by id and value.

### 6.1 Worksheet lines whose value changes and that the spec quotes

| line id | v2 (AWS) | v3 (GCP) | spec anchors that quote it (Part file, section, line) |
|---|---|---|---|
| `backfill_cost` | $1.25M | $2.01M | 06 §VI.2.3 (l.363) |
| `cost_embed_gpu` | $1.11M | $1.79M | 02 §II.7 (l.227) |
| `cost_history` | $416.3k | $378.3k | 06 §VI.1.2 (l.85) |
| `cost_index_fleet` | $2.29M | $2.30M | 02 §II.7 (l.227); 12 §XII.4.3 (l.868) |
| `cost_ke_batch` | $48.0k | $43.0k | 07 §VII.4.3 (l.935); 07 §VII.4.3 (l.940) |
| `cost_ke_fleet` | $370.9k | $382.5k | 07 §VII.5.3 (l.1233); 07 §VII.5.13 (l.1438) |
| `cost_ke_gpu` | $979.4k | $1.57M | 02 §II.7 (l.227); 07 §VII.2.3 (l.363) |
| `cost_ke_warm` | $24.1k | $33.2k | 07 §VII.5.3 (l.1233) |
| `cost_kv_fleet` | $176.4k | $115.2k | 14 §XIV.5 (l.231) |
| `cost_kv_fleet_committed` | $91.5k | $59.0k | 14 §XIV.5 (l.231) |
| `cost_llm_month` | $3.17M | $3.23M | 02 §II.7 (l.222); 10 §X.4.3 (l.921); 12 §XII.4.3 (l.865); 12 §XII.4.13 (l.1019) |
| `cost_other_storage` | $8.80k | $7.80k | 07 §VII.1.3 (l.95) |
| `cost_per_1k_requests` | 0.88 | 1.09 | 02 §II.7 (l.224) |
| `cost_per_1k_requests_committed` | 0.744 | 0.865 | 02 §II.7 (l.224); 12 §XII.4.3 (l.867) |
| `cost_per_1k_requests_with_llm` | 1.18 | 1.40 | 02 §II.7 (l.224); 12 §XII.4.3 (l.867) |
| `cost_read_gpu` | $1.68M | $2.71M | 02 §II.7 (l.227) |
| `cost_render_fleet` | $1.25M | $1.19M | 02 §II.7 (l.227); 04 §IV.5.3 (l.1233) |
| `cost_replication` | $46.6k | $43.4k | — |
| `cost_telemetry` | $181.4k | $225.4k | 12 §XII.2.3 (l.357) |
| `cost_total_ex_llm` | $9.25M | $11.5M | 02 §II.1 (l.30); 02 §II.7 (l.221); 12 §XII.4.3 (l.864); 12 §XII.4.10 (l.976); 12 §XII.4.13 (l.1018); 15 §XV.9 (l.404) |
| `cost_total_ex_llm_committed` | $4.65M | $5.86M | 02 §II.7 (l.221); 12 §XII.4.3 (l.864) |
| `cost_total_with_llm` | $12.4M | $14.7M | 02 §II.1 (l.31); 02 §II.7 (l.223); 12 §XII.4.3 (l.866) |
| `cost_total_with_llm_committed` | $7.82M | $9.09M | 02 §II.7 (l.223); 12 §XII.4.3 (l.866) |
| `egress_gateway_nodes_provisioned` | 39.0 | 42.0 | 02 §II.5 (l.159); 04 §IV.4.3 (l.954) |
| `fanout_per_exec` | 46.6 | 38.7 | 02 §II.5 (l.170); 03 §III.1.1 (l.222); 03 §III.3.2 (l.367); 08 §VIII.0 (l.12); 08 §VIII.3.3 (l.621); 08 §VIII.3.13 (l.803); 09 §IX.1.3 (l.91); 09 §IX.2.3 (l.353); 09 §IX.2.13 (l.550) |
| `fetch_nodes` | 11.0 | 12.0 | 04 §IV.4.3 (l.952) |
| `gateway_subresource_nodes` | 23.0 | 25.0 | 04 §IV.4.3 (l.954) |
| `gpu_usd_h` | 6.88 | 11.1 | 06 §VI.3.1 (l.552); 12 §XII.4.3 (l.872); 12 §XII.4.13 (l.1021) |
| `index_nodes_all` | 275.0 | 225.0 | 02 §II.1 (l.21); 02 §II.5 (l.168); 08 §VIII.5.3 (l.1163) |
| `k1_frames_usd_month` | $1.88k | $1.75k | 12 §XII.1.3 (l.107) |
| `ke_bluegreen_usd` | $33.8k | $36.0k | 07 §VII.5.3 (l.1234) |
| `ke_node_fill` | 87.0% | 84.4% | 07 §VII.5.3 (l.1231); 07 §VII.5.13 (l.1435) |
| `ke_nodes_all` | 40.0 | 45.0 | 02 §II.5 (l.171); 07 §VII.5.3 (l.1232) |
| `ke_nodes_per_replica` | 8.00 | 9.00 | 02 §II.5 (l.171); 03 §III.1.1 (l.224); 03 §III.1.2 (l.265); 07 §VII.5.3 (l.1231) |
| `kv_nodes` | 22.0 | 16.0 | 02 §II.5 (l.161); 02 §II.8 (l.255); 04 §IV.1.3 (l.105); 14 §XIV.5 (l.229) |
| `kv_nodes_uniform_x3` | 24.0 | 18.0 | 14 §XIV.5 (l.230) |
| `llm_cost_websets` | $749.7k | $810.4k | 10 §X.3.3 (l.626) |
| `llm_share_of_total` | 25.5% | 21.9% | 12 §XII.4.3 (l.866) |
| `llm_usd_per_mtok_blended` | 0.138 | 0.14 | 12 §XII.4.3 (l.865) |
| `migration_annual_budget_usd` | $2.84M | $2.64M | 06 §VI.5.3 (l.1105) |
| `migration_index_surge_usd` | $52.5k | $51.8k | 08 §VIII.5.3 (l.1167) |
| `migration_lifecycle_usd` | $1.42M | $1.32M | 02 §II.7 (l.225); 06 §VI.5.3 (l.1101); 06 §VI.5.13 (l.1258); 08 §VIII.2.3 (l.347); 12 §XII.4.3 (l.873); 13 §XIII.5 (l.235) |
| `migration_surge_node_days` | 175.0 | 180.8 | 06 §VI.5.3 (l.1104); 08 §VIII.5.3 (l.1167) |
| `nodes_t2` | 28.0 | 21.0 | 08 §VIII.4.3 (l.884) |
| `p_all_shards_on_time` | 62.6% | 67.8% | 02 §II.5 (l.170); 02 §II.8 (l.243); 08 §VIII.3.3 (l.622); 08 §VIII.3.13 (l.804); 09 §IX.2.3 (l.354); 09 §IX.2.13 (l.551) |
| `price_book_version` | 1.00 | 2.00 | 12 §XII.4.5 (l.895) |
| `proc_nodes` | 25.0 | 27.0 | 05 §V.1.3 (l.102) |
| `reembed_cost_block_booked` | $1.17M | $1.02M | 06 §VI.5.3 (l.1101); 08 §VIII.2.3 (l.347) |
| `reembed_cost_idle_committed` | $538.9k | $880.8k | 06 §VI.5.3 (l.1101) |
| `render_nodes` | 200.0 | 218.0 | 02 §II.1 (l.28); 02 §II.5 (l.160); 04 §IV.5.3 (l.1232); 04 §IV.5.13 (l.1416); 15 §XV.11 (l.485); 15 §XV.11 (l.492) |
| `render_nodes_measured_basis` | 117.0 | 127.0 | 02 §II.5 (l.160); 04 §IV.5.3 (l.1232); 15 §XV.11 (l.485); 15 §XV.11 (l.492) |
| `scenario_us_standby_committed` | $770.9k | $845.7k | 12 §XII.2.3 (l.362) |
| `scenario_us_standby_list` | $1.42M | $1.59M | 12 §XII.2.3 (l.362); 12 §XII.2.13 (l.512) |
| `shard_rpcs_peak` | 519,634 | 431,541 | 09 §IX.1.9 (l.192); 09 §IX.2.3 (l.353) |
| `ssd_iops_util_t2` | 20.7% | 13.8% | 08 §VIII.1.3 (l.79) |
| `t2_alarm_headroom_gib` | 6.42 | 93.9 | 08 §VIII.4.3 (l.883) |
| `t2_node_ram_fill` | 98.1% | 90.0% | 02 §II.5 (l.169); 02 §II.5 (l.190); 03 §III.1.1 (l.223); 03 §III.14.1 (l.938); 08 §VIII.1.3 (l.81); 08 §VIII.1.13 (l.263); 08 §VIII.4.3 (l.883); 08 §VIII.4.13 (l.1064) |
| `t2_node_ram_gib` | 703.2 | 937.3 | 02 §II.5 (l.169); 02 §II.5 (l.190); 03 §III.1.1 (l.223); 03 §III.1.2 (l.266) |
| `t2_node_ram_usable_gib` | 716.8 | 1,042 | 02 §II.5 (l.169) |
| `worksheet_version` | 2.00 | 3.00 | 12 §XII.4.5 (l.893) |

### 6.2 Worksheet lines whose value changes and that the spec does not quote (for Appendix H's regeneration)

`content_class_express` → `content_class_zonal` 0 → 0 · `cost_content` $96.3k → $76.5k · `cost_content_committed` $80.9k → $69.5k · `cost_content_storage_express` → `cost_content_storage_zonal` $102.1k → $114.3k · `cost_content_storage_std` $64.2k → $62.1k · `cost_cpu_fleets` $406.6k → $382.5k · `cost_cpu_fleets_committed` $147.8k → $153.8k · `cost_embed_gpu_committed` $506.0k → $843.4k · `cost_history_committed` $416.3k → $378.3k · `cost_index_fleet_committed` $1.19M → $1.16M · `cost_infra_base` $9.07M → $11.3M · `cost_ke_batch_committed` $24.3k → $21.7k · `cost_ke_fleet_committed` $191.5k → $192.8k · `cost_ke_gpu_committed` $444.4k → $740.8k · `cost_ke_warm_committed` $12.5k → $16.7k · `cost_other_storage_committed` $8.80k → $7.80k · `cost_other_write_gpu` $155.7k → $250.3k · `cost_other_write_gpu_committed` $70.7k → $117.8k · `cost_read_gpu_committed` $918.0k → $1.49M · `cost_render_fleet_committed` $416.4k → $456.2k · `cost_replication_committed` $46.6k → $43.4k · `cost_total_ex_llm_1yr` $5.62M → $6.63M · `cpu_node_gib` 384.0 → 352.0 · `cpu_node_usd_h` 8.57 → 7.48 · `cpu_node_vcpu` 192.0 → 176.0 · `cpu_r1_mult` 0.662 → 0.63 · `cpu_r3_mult` 0.44 → 0.45 · `cpu_spot_mult` 0.287 → 0.354 · `gpu_block_usd_h` 5.97 → 5.20 · `gpu_r3_mult` 0.432 → 0.439 · `gpu_spot_mult` 0.541 → 0.596 · `inter_region_usd_gb` → `inter_region_usd_gib` 0.02 → 0.02 · `k1_frame_usd_month` 940.0 → 875.0 · `ke_batch_runs_usd_month` 4,890 → 4,660 · `nodes_all_t0` 70.0 → 75.0 · `nodes_all_t1` 65.0 → 45.0 · `nodes_all_t2` 140.0 → 105.0 · `nodes_t0` 14.0 → 15.0 · `nodes_t1` 13.0 → 9.00 · `ram_node_gib` 1,536 → 1,408 · `ram_node_usd_h` 12.7 → 11.6 · `ram_node_vcpu` 192.0 → 176.0 · `ram_r1_mult` 0.662 → 0.63 · `ram_r3_mult` 0.454 → 0.45 · `ram_spot_mult` 0.353 → 0.354 · `reembed_cost_block_used` $1.08M → $942.8k · `render_ctx_per_node` 480.0 → 440.0 · `s3_cold_usd_gb_mo` → `obj_cold_usd_gib_mo` 0.004 → 0.004 · `s3_express_get_usd_per_1k` → `obj_zonal_get_usd_per_1k` 3.00×10⁻⁵ → 2.00×10⁻⁴ · `s3_express_retrieval_usd_gb` → `obj_zonal_retrieval_usd_gib` 6.00×10⁻⁴ → 0 · `s3_express_usd_gb_mo` → `obj_zonal_usd_gib_mo` 0.11 → 0.11 · `s3_get_usd_per_1k` → `obj_get_usd_per_1k` 4.00×10⁻⁴ → 4.00×10⁻⁴ · `s3_put_usd_per_1k` → `obj_put_usd_per_1k` 0.005 → 0.005 · `s3_standard_usd_gb_mo` → `obj_standard_usd_gib_mo` 0.021 → 0.02 · `sh_in_usd_mtok` 0.0557 → 0.091 · `sh_out_usd_mtok` 0.167 → 0.273 · `shard_capacity_t0` 4,800 → 4,400 · `shard_capacity_t1` 6,400 → 9,600 · `shard_capacity_t2` 4,267 → 6,400 · `ssd_iops_util_t1` 4.9% → 3.3% · `ssd_node_gib` 1,024 → 1,488 · `ssd_node_iops` 3.20×10⁶ → 4.80×10⁶ · `ssd_node_tb` 30.0 → 12.9 · `ssd_node_usd_h` 11.0 → 15.1 · `ssd_node_vcpu` 128.0 → 192.0 · `ssd_r1_mult` 0.649 → 0.63 · `ssd_r3_mult` 0.463 → 0.45 · `ssd_spot_mult` 0.256 → 0.599

New lines (v3 only): `dense_node_tb`, `dense_node_usd_h`, `dense_r1_mult`, `dense_r3_mult`, `dense_spot_mult`, `gpu_r1_mult`, `gpu_flexstart_usd_h`, `flex_r1_mult`, `flex_r3_mult`, `obj_cold_min_days`, `gke_cluster_usd_h`, `gke_clusters_per_region`, `bt_*` (11 rows), `kv_lookups_per_attempt`, `kv_writes_per_attempt`, `cost_platform_fees`, `cost_total_ex_llm_flex`, `kv_lookups_per_s`, `kv_writes_per_s`, `kv_bt_nodes_storage`, `kv_bt_nodes_throughput`, `kv_bt_nodes`, `scenario_kv_bigtable_list` / `_committed`, `scenario_write_gpu_flexstart`, `scenario_secondary_home_peak_list` / `_committed`.

### 6.3 Numbers the spec quotes outside worksheet ids

| Anchor | Text now (v2, AWS) | Replacement (v3, GCP) |
|---|---|---|
| 02 §II.7 l.217; 02 §II.8 l.239; 03 §III.14.1 l.926, l.937; 03 §III.14.3 l.1171; 12 §XII.4.3 l.860 | "price book v1"; "worksheet v2 pinned to price book v1" | "price book v2 (GCP, ADR-075)"; "worksheet v3 · price book v2" |
| 02 §II.7 l.227 | "the largest lines … the serving-index fleet $2.29M (24.8%); read-path GPUs $1.68M (18.2%) …" | read-path GPUs $2.71M (23.5%); serving-index fleet $2.30M (20.0%); EMB $1.79M (15.6%); EXT $1.57M (13.7%); render $1.19M (10.4%) |
| 12 §XII.4.3 l.868 | "Largest infrastructure line \| index fleet $2.29M (24.8%) \| … RAM placement over request cost" | read-path GPUs $2.71M (23.5%): GPU price and pool sizing over RAM placement |
| 12 §XII.4.3 l.872; 12 §XII.4.13 l.1021 | "$6.88 on-demand; $5.97 block; $2.97 3-year (price book v1)"; "$2.97–6.88" | "$11.06 on-demand; $5.20 DWS calendar block; $4.86 3-year; $4.79 flex-start (price book v2)"; "$4.79–11.06" |
| 12 §XII.4.3 l.874 | "`deep` on class M → +85% total COGS" | +72% |
| 12 §XII.4.3 l.876 | K4 v1 per-type costs (`lite` ≈ $0.34 … `deep` ≈ $13.0; "`deep` is the product under water … pool-then-rerank fixes it") | §4.2: `lite` $0.40 · `auto` $0.62 · `deep-lite` $5.05 · `deep` $15.1 · Answer $1.21 (GCP list, price-only re-base); `deep` needs pool-then-rerank **and** the ≤ 50k cap to reach ≈ +4% |
| 12 §XII.4.2 l.834 (REQ-K4-18) | "Capacity Block or idle committed rates (v1: $5.97 and $2.97 per H100-hour)" | "a reserved block (DWS calendar mode) or idle committed rates (v2: $5.20 and $4.86 per H100-hour)" |
| 06 §VI.3.1 l.552 | "on-demand list price $6.88 per GPU-h (`H:gpu_usd_h`, price book v1, 2026-11-30)" | "$11.06 per GPU-h (`H:gpu_usd_h`, price book v2, 2026-11-30)" |
| 06 §VI.5.3 l.1101; 08 §VIII.2.3 l.347 | the triple "$0.54M · $1.17M ($1.08M used) · $1.42M"; "$2.84M/year" | "$0.88M · $1.02M ($0.94M used) · $1.32M (247 h)"; "$2.64M/year" |
| 06 §VI.1.2 l.86, l.101 | "then the instant-retrieval archive class"; "50.7 PB archive" | "then the cold class (GCS Coldline: 90-day minimum, millisecond access)" |
| 08 §VIII.3.8 l.714 | "≈ +$224k/month per extra T2 replica set" | ≈ +$232k/month (21 × c4-highmem-192-lssd) |
| 13 §XIII.5 l.235 | "$1.42M at price book v1" | $1.32M at price book v2 |
| 04 §IV.5.3 l.1233; 07 §VII.2.3 l.363; 07 §VII.4.3 l.935; 10 §X.3.3 l.626; 10 §X.4.3 l.921 | "(price book v1)" source labels with v2 values | v3 values (§6.1) and "price book v2" |
| 12 §XII.2.3 l.362; 12 §XII.2.13 l.512 | "US standby $1.42M list · $770.9k committed … the price of 99.99%" | the 99.99% path is `H:scenario_secondary_home_peak_*` = +$2.36M list / +$1.28M committed; "one more read region" `H:scenario_us_standby_*` = $1.59M / $0.85M |
| 14 §XIV.5 l.229–235 | KV "22 nodes … $176k list, $92k committed … +$16k"; "DynamoDB-class managed KV — runner-up \| higher cost at on-demand list on the v2 size …" | 16 z4m-highmem-48 nodes, $115k / $59k, `kv_nodes_uniform_x3` 18; "Bigtable — runner-up \| 1.2× list, 1.9× committed (zone-redundant pair; `H:scenario_kv_bigtable_*`) and a proprietary data API in the core path" |
| 02 §II.8 l.252 (REQ-X5-01) | the lint list of superseded figures ($8.25M, $8.68M, $2.54M, …) | add v2's AWS figures ($9.25M, $4.65M, $3.17M, $12.4M, $7.82M, $1.42M, $6.88) as superseded (REQ-X6-12) |
| 12 §XII.4.5 l.888–889 (CT-372 data model) | `commitment ∈ od\|r1\|r3\|spot\|block`; `usd_per_tb_month`; `usd_per_gb` | `commitment ∈ od\|r1\|r3\|flex1\|flex3\|spot\|block\|flexstart` (`block` = DWS calendar mode); storage and transfer carry a `bill_unit ∈ GiB\|GB` field (GCP bills GiB) |
| 08 §VIII (ADR-016 text, where quoted) | "T2 has 28 shards with 6.5 TB NVMe"; "T2 ≈ 41 s from NVMe"; "the T2 staging fit on NVMe is confirmed" | 21 shards with ≈ 8.7 TB; B reloads from the segment store (time UNVERIFIED); fit fails on the GCP shape (D5) |
| 07 §VII.5 (ADR-030 text, where quoted) | "8 RAM-tier nodes per replica … 40 nodes ≈ $370.9k" | 9 c3-highmem-176 nodes (84% fill), 45 nodes ≈ $382.5k |

**Global text substitutions** (normative text only; history rows keep their versions): "worksheet v2" → "worksheet v3" (41 occurrences in 15 Part files); "price book v1" → "price book v2" (≈ 14). `capacity_output_v1.md` mentions stay. Add `capacity_output_v2_aws.md` where v1's frozen output is named (02 l.239).

### 6.4 AWS product names in `docs/spec_src/` and their GCP replacements

| Anchor | AWS name now | GCP replacement |
|---|---|---|
| 14 Part XIV preface l.9; §XIV.3 l.112 (row 1), l.124 (row 13); §XIV.4 l.170; §XIV.10 l.369, l.381; §XIV.11 l.415 | "Amazon S3" (the object store; "manifests in Amazon S3"; "Lance on Amazon S3"; "Amazon S3 create-only writes (`If-None-Match: *`)") | "GCS" (Cloud Storage); create-only via the `object_store` crate's create mode on GCS, to be confirmed by the conformance suite (F10; REQ-X6-11) |
| 14 §XIV.3 l.112 (row 1, runner-up and switch) | "GCS or Azure through the same crate · residency or price outside AWS (G2 H3)" | "Amazon S3 or Azure through the same crate · price or portability needs outside GCP (Q-43(a))" |
| 14 §XIV.3 l.120 (row 9) | "managed DynamoDB-class KV" | "Bigtable" (D4) |
| 14 §XIV.3 l.140 (row 29); §XIV.9 l.351 | "AWS as the reference cloud, with GPU clouds for capacity blocks"; "AWS as the reference cloud, which is the price-book basis (§XII.4) …" | "GCP as the reference cloud (us-central1, us-east4; GKE Standard), DWS calendar-mode reservations for migration blocks, GPU clouds as overflow (Q-43(a), ADR-075)" |
| 14 §XIV.4 l.197 | "A managed queue (SQS-class)" | "Pub/Sub (managed queue)" |
| 14 §XIV.5 l.235 | "DynamoDB-class managed KV — runner-up" | "Bigtable — runner-up" |
| 14 §XIV.11 l.426 | "H3 AWS as the reference cloud" | "H3 ruled at G2: GCP (Q-43(a))" |
| 15 §XV.11 l.457, l.477, l.483 | "Lance on Amazon S3 …"; "Amazon S3"; "writes 'Amazon S3' for the object store" | "Lance on GCS …"; "GCS"; "writes 'GCS'" |
| 15 §XV.11 l.465 | "Kubernetes + KEDA on AWS with OpenTofu" | "Kubernetes (GKE Standard) + KEDA on GCP with OpenTofu" |
| 15 §XV.11 l.481 | '"S3" in `object_store`, "Lance on S3"' (homonym note) | drop the object-store homonym; the stage-tag lint exemption for "S3" as an object store is no longer needed |
| 06 §VI.3.6 l.639, §VI.3.8 l.690, §VI.3.12 l.737; 08 §VIII.2.12 l.498; 15 §XV.3 l.188; 14 §XIV.10 l.382 | "capacity block(s)" (AWS EC2 Capacity Blocks) | "a reserved GPU block (DWS calendar mode)" |
| 12 §XII.4.2 l.834 | "Capacity Block" | "calendar-mode reservation" |

`S3` elsewhere in the spec is a stage id (S0–S9), the router's third stage, I3's Stage S3 or D3's S3 band. "Regional KMS" (12 l.570, l.650) is generic. Neither is an AWS name.

### 6.5 ADRs amended in place (each carries `- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)`)

ADR-001 (digest index ≈ $41k) · ADR-007 (DR copy ≈ $150k; DOM archive ≈ $44k; DR region us-west1) · ADR-014 (T2 set ≈ $232k; 21 shards; 90% fill) · ADR-015 (transfer ≈ $25–38k at $0.02/GiB; pin pool) · ADR-016 (45-node group ≈ $15.1k/day; shipping ≈ $2.3k; T2 staging, D5) · ADR-017 (rates $11.06 / $5.20 / $4.86; calendar-mode limits; the plan's $208k; the alternatives) · ADR-019 (OCR backfill ≈ $1.35–1.45M) · ADR-020 (lifecycle ≈ $1.32M; $2.64M/year) · ADR-025 (KE lines on CPU ×0.95, GPU ×1.61) · ADR-030 (9 nodes per replica; $382.5k; warm $33.2k) · ADR-036 (−$282k) · ADR-046 (NLI ≈ $0.31M) · ADR-048 (witness us-west1) · ADR-054 (pin v3 · v2) · ADR-055 (the v2 triple; standby; the 30B lane ≈ $0.20) · ADR-056 (99.99% path +$2.36M / +$1.28M) · ADR-057 (CUDs, Spot, DWS; $5.86M; flexible-CUD and flex-start alternatives) · ADR-071 (the KE blue/green replica ≈ $18k per region; lifecycle $1.32M) · ADR-074 (the witness named). ADR-075 records the decision, and the ADR index is regenerated.

## Open questions

Each has a default that this note, ADR-075 and worksheet v3 already apply. Items 1–7 are q-candidates for the operator (Q-43(f) asks for judgement calls interactively).
1. **H2 (OQ-434): keep self-run TiKV, or adopt Bigtable now?** Default: TiKV (D4). Bigtable costs +$26k list and +$51k committed per month as a zone-redundant pair, puts a proprietary API in the core path, and saves the TiKV operations effort.
2. **T2 staging on the GCP index shape.** Default: reload B from the segment store at the swap (D5). The alternative is to buy back the in-place fit with z3-highmem-176 T2 nodes, at ≈ +$0.45M/month list.
3. **Accept the derived count changes from GCP shapes?** Default: accept. T0 15, T1 9, T2 21 shards; KE 9 nodes per replica; fan-out 38.7; P(on time) 67.8%. The alternative is to force v1's shard counts with non-nearest shapes at a higher price.
4. **The RAM tier on memory-optimized M3** (≈ −31% per committed GiB, ≈ −$0.16M/month) once K2 measures `cpu_ms_shard_*` at 128 vCPU per 1,952 GiB. Default: C3 until measured.
5. **The write pool's Spot share on DWS flex-start** (≈ −$0.12M/month). Default: Spot, with flex-start as a scenario.
6. **PostgreSQL roles: self-run on GKE (default) or Cloud SQL for PostgreSQL / AlloyDB?** Their prices were not read in this row. A priced comparison is needed before the switch.
7. **`deep` at GCP list prices is −26%,** and K4's two fixes together reach only ≈ +4%. Default: ship both fixes (pool-then-rerank is already ADR-036; the ≤ 50k S-class cap is D5's ceiling) and track the margin. Alternatives: price `deep` above $12 (it is Exa's list), or lean on the committed basis (+33%).
- **A3 in us-east4.** UNVERIFIED and assumed equal. Re-read it when a GCP page or the Billing Catalog shows it.
- **Bigtable's conditional-write factor (2).** UNVERIFIED. The `CrawlStateStore` conformance suite measures it (REQ-X6-09).
- **CT-373 per-product layers on v3 quantities.** Still K4's (`62_X5` §1.3). §4.2 is a price-only re-base.

## Spec requirements emitted

1. **REQ-X6-01 (MUST)** `stage: spec` Price book v2 (CT-372) is GCP list at us-central1, read 2026-11-30. Every price row cites its source id and retrieval stamp, and list is the on-demand hourly price at 730 h. *Acceptance:* `assumptions.csv` price rows carry an S-X6 source and a `retrieved` stamp; `capacity.py --check` passes.
2. **REQ-X6-02 (MUST)** `stage: spec` `capacity_output.md` pins worksheet v3 · price book v2 (INV-191), and v2's AWS output stays frozen as `capacity_output_v2_aws.md`. *Acceptance:* the header pin; the `--check` message "worksheet v3, price book v2".
3. **REQ-X6-03 (MUST)** `stage: S8` Five node classes per ADR-075 item 2. KV and the content cache run on the storage-dense class. T1, T2 and the KE warm tier run on the index NVMe class. *Acceptance:* the deploy manifests' node pools match `assumptions.csv` group `nodes`; `kv_nodes` is computed from `dense_node_tb`.
4. **REQ-X6-04 (MUST)** `stage: spec` Object storage, Bigtable storage and transfer are priced per GiB (2³⁰ B), as billed. *Acceptance:* every storage or transfer formula in `capacity.py` divides bytes by `GIB`.
5. **REQ-X6-05 (MUST)** `stage: S8` Migration impact plans price reserved capacity at the DWS calendar-mode rate or at idle committed capacity, never on-demand. They book ≥ 87 h ahead, in requests of ≤ 80 GPU VMs. *Acceptance:* the E5 plan record carries the rate id, the booking time and the request count; the plan validator rejects a block booked < 87 h ahead.
6. **REQ-X6-06 (MUST)** `stage: spec` Commitments are resource-based CUDs at ADR-057's shares, with compute flexible CUDs reported as a scenario (`cost_total_ex_llm_flex`). *Acceptance:* worksheet rows `*_r1_mult`, `*_r3_mult` and `flex_*`; the drivers table shows the flexible scenario.
7. **REQ-X6-07 (SHOULD)** `stage: S0` Spot multipliers in the price book are re-read at least every 30 days. REQ-K4-04's staleness alarm fires when one is older. *Acceptance:* a fixture with a 31-day-old Spot row raises the alarm.
8. **REQ-X6-08 (MUST)** `stage: S5` On the GCP index shape, a T2 per-replica swap reloads B's views from the segment store under Rule T. K2 records `t2_reload_s` per swap, and a reload over 30 min per replica raises the D5 lever. *Acceptance:* a migration drill on the reference build records `t2_reload_s`; the alarm fixture fires at 31 min.
9. **REQ-X6-09 (MUST)** `stage: S8` The `CrawlStateStore` conformance suite runs against TiKV, and against Bigtable as the named runner-up, before S8. It records the measured conditional-write cost factor that replaces `bt_cas_write_factor`. *Acceptance:* the suite's report lists both backends and the factor.
10. **REQ-X6-10 (MUST)** `stage: S9` The DR storage region and the removal-quorum witness site are us-west1 (ADR-048 item 6). *Acceptance:* the topology manifest names us-west1; the quorum-loss drill (K2-FD-11) passes with that witness.
11. **REQ-X6-11 (MUST)** `stage: S0` No proprietary cloud API is called from the core path, except through an adapter with ≥ 2 conformance-tested backends (`object_store`, `CrawlStateStore`). GCS create-only writes are proven by the adapter's create-only test. *Acceptance:* a dependency lint over core crates; the `object_store` create-only conformance test passes on GCS and the local backend.
12. **REQ-X6-12 (SHOULD)** `stage: spec` The spec patch applies §6. The REQ-X5-01 lint also flags v2's AWS headline figures ($9.25M, $4.65M, $3.17M, $12.4M, $7.82M, $1.42M, $6.88) and the AWS product names of §6.4 as stale. *Acceptance:* the lint over the assembled spec reports zero hits after the patch.
13. **REQ-X6-13 (SHOULD)** `stage: S8` GPU and large-node pools run on GKE Standard, not Autopilot (Autopilot's H100 premium is $1.17 per GPU-hour, F6). *Acceptance:* the cluster manifests declare Standard mode for those pools.

## Register deltas

### Sources (all GCP vendor pages or docs; E4; read 2026-11-30)

- S-X6-01 · Compute Engine pricing: accelerator-optimized · price list · GPU · E4 · rolling · 2026-11-30T18:42:04Z · https://cloud.google.com/products/compute/pricing/accelerator-optimized · read (region blocks parsed; us-east4 A3 absent)
- S-X6-02 · Compute Engine pricing: general-purpose · price list · compute · E4 · rolling · 2026-11-30T18:42:04Z · https://cloud.google.com/products/compute/pricing/general-purpose · read
- S-X6-03 · Compute Engine pricing: storage-optimized · price list · compute/storage · E4 · rolling · 2026-11-30T18:42:04Z · https://cloud.google.com/products/compute/pricing/storage-optimized · read
- S-X6-04 · Compute Engine pricing: memory-optimized · price list · compute · E4 · rolling · 2026-11-30T18:42:04Z · https://cloud.google.com/products/compute/pricing/memory-optimized · read
- S-X6-06 · Spot VMs pricing · price list · compute · E4 · rolling (changes up to daily) · 2026-11-30T18:45:46Z · https://cloud.google.com/spot-vms/pricing · read
- S-X6-07 · Disk and image pricing (Local SSD, PD, Hyperdisk) · price list · storage · E4 · rolling · 2026-11-30T18:47:03Z · https://cloud.google.com/compute/disks-image-pricing · read
- S-X6-08 · Cloud Storage pricing · price list · object storage · E4 · rolling · 2026-11-30T18:41:45Z · https://cloud.google.com/storage/pricing · read
- S-X6-09 · Network pricing (data transfer) · price list · network · E4 · rolling · 2026-11-30T18:41:45Z · https://cloud.google.com/vpc/network-pricing · read
- S-X6-10 · GKE pricing · price list · platform · E4 · rolling · 2026-11-30T18:41:45Z · https://cloud.google.com/kubernetes-engine/pricing · read
- S-X6-11 · Bigtable pricing · price list · KV · E4 · rolling · 2026-11-30T18:41:45Z · https://cloud.google.com/bigtable/pricing · read
- S-X6-12 · Bigtable performance · vendor docs · KV · E4 · rolling · 2026-11-30T18:48:29Z · https://docs.cloud.google.com/bigtable/docs/performance · read
- S-X6-13 · Bigtable quotas and limits · vendor docs · KV · E4 · rolling · 2026-11-30T18:48:29Z · https://docs.cloud.google.com/bigtable/quotas · read
- S-X6-14 · Committed use discounts overview · vendor docs · pricing · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/instances/committed-use-discounts-overview · read
- S-X6-15 · Resource-based commitments · vendor docs · pricing · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/instances/signing-up-committed-use-discounts · read
- S-X6-16 · Future reservations in calendar mode · vendor docs · GPU · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/instances/future-reservations-calendar-mode-overview · read
- S-X6-17 · About Flex-start VMs · vendor docs · GPU · E4 · rolling · 2026-11-30T18:53:44Z · https://docs.cloud.google.com/compute/docs/instances/about-flex-start-vms · read
- S-X6-18 · Local SSD / Titanium SSD performance · vendor docs · storage · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/disks/local-ssd · read
- S-X6-19 · Storage-optimized machine family (Z3, Z4D, Z4M) · vendor docs · compute · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/storage-optimized-machines · read
- S-X6-20 · General-purpose machine family (C4 `-lssd`) · vendor docs · compute · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/compute/docs/general-purpose-machines · read
- S-X6-21 · Sustained use discounts · vendor docs · pricing · E4 · rolling · 2026-11-30T18:50:52Z · https://docs.cloud.google.com/compute/docs/sustained-use-discounts · read
- S-X6-22 · Compute Engine pricing overview (discount types and ordering) · price list · pricing · E4 · rolling · 2026-11-30T18:41:45Z · https://cloud.google.com/products/compute/pricing (redirect from /compute/vm-instance-pricing) · read
- S-X6-23 · Spend-based committed use discounts · vendor docs · pricing · E4 · rolling · 2026-11-30T18:47:03Z · https://docs.cloud.google.com/docs/cuds-spend-based · read (no rates on the page)

### Claims

- CL-X6-1 · a3-highgpu-8g lists at $88.49/h (8 × H100) in us-central1, with DWS flex-start $38.32, calendar mode $41.60, Spot $52.70, a 1-year CUD $61.38 and a 3-year CUD $38.86 · E4 · GPU · 2026-11-30 · VERIFIED · S-X6-01
- CL-X6-2 · Resource-based CUDs are 0.63 (1y) and 0.45 (3y) of on-demand on C3 and C4, and 0.68 and 0.44 on Z4M · E4 · pricing · 2026-11-30 · VERIFIED · S-X6-02, S-X6-03
- CL-X6-3 · c3-highmem-176's per-GiB price equals r7i.48xlarge's ($0.008269 per GiB-hour) · E5 on E4 · compute · VERIFIED · S-X6-02; S-217
- CL-X6-4 · GCS Standard $0.020, Coldline $0.004 (90-day minimum), Archive $0.0012 (365-day minimum), Rapid $0.110 per GiB-month in us-central1 · E4 · storage · VERIFIED · S-X6-08
- CL-X6-5 · Inter-region transfer within North America is $0.02/GiB; inter-zone is $0.01/GiB · E4 · network · VERIFIED · S-X6-09
- CL-X6-6 · Bigtable: $0.65 per node-hour; SSD $0.17 per GiB-month per cluster copy; 5 TiB SSD per node; 17k reads or 14k writes per second per node · E4 · KV · VERIFIED · S-X6-11, S-X6-12, S-X6-13
- CL-X6-7 · DWS calendar mode: 1–90 days, 1–80 GPU VMs per request, start ≥ 87 h ahead, no CUD or SUD · E4 · GPU · VERIFIED · S-X6-16
- CL-X6-8 · Compute flexible CUDs are 28%/46%; A3 is not eligible; SUDs apply only to N1, N2, N2D, C2, M1 and M2 · E4 · pricing · VERIFIED · S-X6-14, S-X6-21, S-X6-01
- CL-X6-9 · Worksheet v3 design point: infrastructure $11.5M list / $5.86M committed; total COGS $14.7M / $9.09M; GPU lines 55% of list infrastructure · E5 · cost · derived · `capacity_output.md`
- CL-X6-10 · On GCP list prices `deep` costs ≈ $15.1 per 10³ (−26%); pool-then-rerank plus a 50k cap gives ≈ +4% · E5 · cost · derived · this note §4.2
- CL-X6-11 · Crawl state on Bigtable (zone-redundant) costs $141k list / $110k committed per month, against TiKV on Z4M at $115k / $59k · E5 · KV · derived · `capacity_output.md` group 12
- CL-737 → re-based: storage per usable TB-month on GCP: RAM $8,031; index NVMe $1,226; dense NVMe $228; standard $18.6; zonal $102; cold $3.7 (this note §4.2)
- CL-295 → superseded by CL-X6-5 (the us-east-1 → EU placeholder)

### Glossary

- **DWS calendar mode**: a future reservation of 1–80 GPU VMs for 1–90 days at DWS pricing. The GCP analogue of a reserved GPU block (`gpu_block_usd_h`).
- **DWS flex-start**: GPU VMs allocated when capacity is found within a wait window, then running ≤ 7 days, at DWS pricing (`gpu_flexstart_usd_h`).
- **Resource-based CUD**: a 1- or 3-year commitment to an amount of vCPU, memory, GPU or Local SSD in one region. Uncancellable.
- **Compute flexible CUD**: a spend-based, billing-account-wide commitment, 28% / 46% off eligible families.
- **Storage-dense NVMe class** (`dense_node_*`): the worksheet's node class for capacity-bound NVMe roles (KV, content cache), distinct from the index NVMe class.
- **Titanium SSD**: GCP's local NVMe on C4 `-lssd`, Z3, Z4D and Z4M. It replaces "instance storage" in the spec.
- **Zonal object class**: GCS Rapid storage, the analogue of v1's "single-zone express class" (`content_class_zonal`).
- **Price book v2**: CT-372 version 2 (GCP, 2026-11-30). Alias: the GCP price book.

### Contracts

- CT-372 (price book) → version 2. `compute[].commitment` gains `flex1`, `flex3` and `flexstart`, and `block` = DWS calendar mode. `storage[]` and `transfer[]` carry `bill_unit ∈ GiB|GB`. `compute[].region` lists us-central1, us-east4 and us-west1. Producer K4 → consumers unchanged.
- CT-064 (worksheet) → v3. Renamed ids per `di_dispositions.csv` item ADR-075. New scenario outputs: `scenario_kv_bigtable_*`, `scenario_secondary_home_peak_*`, `scenario_write_gpu_flexstart`, `cost_total_ex_llm_flex`.
- CT-373 (unit cost) → re-pinned to (worksheet v3, price book v2). The per-product layers are K4's (price-only re-base in this note §4.2).
- `CrawlStateStore` (X3 D8) → its conformance suite covers a Bigtable backend and records the conditional-write factor (REQ-X6-09).

### Invariants

- INV-191 → holds at (worksheet v3, price book v2) (ADR-075; `capacity.py --check`).
- INV-190 → confirmed. GCP resource-based CUDs cannot be cancelled, so the 12-month-floor rule is load-bearing.
- INV-188 → confirmed. The price book stays separate from the rate card.
- INV-164 (Rule T) → confirmed with D5's T2 segment-store reload on the GCP shape.

### Conflicts

- CF-X6-1 (new) · CF-090's in-place T2 staging fit fails on c4-highmem-192-lssd (13.6 TB needed against 12.9 TB). Resolved by D5's default; q-candidate 2.
- CF-080 → closed for GCP (minimum durations read; proration implemented; factor 1.0 at 180/30 days).
- CF-092 → the triple restated on price book v2 (≈ $0.88M / $1.02M ($0.94M used) / ≈ $1.32M).

### Open questions

- OQ-435 (reference cloud) → ruled: GCP (Q-43(a)); ADR-075.
- OQ-434 (H2) → **note:** on GCP the managed premium narrows to 1.2× list / 1.9× committed (from ≈ 2.9×). The default is unchanged (D4) and re-asked as q-candidate 1.
- OQ-383 → closed for GCP (F4).
- OQ-X6-1…7 (new) → this note's Open questions 1–7.
- OQ-X6-8 (new) → A3 us-east4 price (UNVERIFIED).

### Risks

- RK-X6-1 (new) · GPU price exposure. GPU lines are 55% of list infrastructure on A3. A GCP A3 price change moves COGS more than any architectural lever except model-class routing. Mitigation: the ADR-075 revisit trigger, and the flex-start, L4 and M3 levers (§4.3).
- RK-X6-2 (new) · Spot multipliers move up to daily. Committed totals with Spot shares (render 70%, CPU fleets 50%, write GPUs 20%) can drift. Mitigation: REQ-X6-07.
- RK-X6-3 (new) · The calendar-mode lead time (≥ 87 h) and ≤ 80-VM requests can delay a migration. ADR-017's ≤ 8-weeks-ahead booking absorbs it.
- RK-X6-4 (new) · The T2 segment-store reload time is unmeasured (D5).
- RK-035 → re-based: inter-zone transfer ($0.01/GiB) and customer egress (≈ $0.08/GiB) remain unpriced. The EU deltas are gone (X7).
- RK-175 → unchanged in mechanism. Websets' self-hosted lane is ≈ 1.6× dearer per token on 3-year A3, which widens the hard-example gap.

### Design inputs

- Every `assumptions.csv` row of groups `nodes` and `price` named in §6.2 → re-priced, value per `capacity_output.md` (ADR-075).
- New rows: `dense_node_tb`, `dense_node_usd_h`, `dense_r1_mult`, `dense_r3_mult`, `dense_spot_mult`, `gpu_r1_mult`, `gpu_flexstart_usd_h`, `flex_r1_mult`, `flex_r3_mult`, `obj_cold_min_days`, `gke_cluster_usd_h`, `gke_clusters_per_region`, `bt_node_usd_h`, `bt_node_r1_mult`, `bt_node_r3_mult`, `bt_ssd_usd_gib_mo`, `bt_node_ssd_tib`, `bt_storage_target`, `bt_cpu_target`, `bt_reads_per_node`, `bt_writes_per_node`, `bt_clusters`, `bt_cas_write_factor`, `kv_lookups_per_attempt`, `kv_writes_per_attempt` (all ADR-075).
- Renamed rows: the `s3_*` rows → `obj_*`; `inter_region_usd_gb` → `inter_region_usd_gib`; `content_class_express` → `content_class_zonal` (ADR-075).
- `worksheet_version` 2 → 3; `price_book_version` 1 → 2.
- `k1_frame_usd_month` 940 → 875; `ke_batch_runs_usd_month` 4,890 → 4,660 (re-priced E5 roll-ups).
