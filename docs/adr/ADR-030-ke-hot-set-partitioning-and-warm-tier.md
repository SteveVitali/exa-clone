# ADR-030: KE hot set, partitioning and the warm tier (applies Q-39(d))

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1-05, REQ-X1a-07, REQ-X1-11 (the Q-39(d) rows), REQ-F5-19, REQ-F5-20, REQ-F5-22, REQ-F5-24, REQ-F5-34; INV-3, INV-8, INV-10, INV-11, INV-96, INV-97, INV-98
- **Spec:** Part VII (Knowledge Engine: F5 physical layout and placement); Part II (capacity model, via ADR-054); Part IX (H5 `entities[]` join budget)

## Context

**The ruling.** Q-39(d): "`product` entities stay out of the design-point KE hot set (≈ 7.7 TB, 7–8 nodes per replica, −$185k to −$232k a month; restores headroom against X-1's ≈ 98% RAM fill); they are served from the warm tier and re-sized if their query share warrants". F5 and the B2 worksheet re-size. OQ-211 is ruled by it.

**What the ruling left open.** No note defines the "warm tier" (X1-G-42, OQ-412; merged from X1a-G-7, X1d-G-13 and X1e-G-15):
- (a) its read latency and `K_R` consistency for H5's `entities[]` join. H5 assumes 10–30 ms with a `ke_partial` soft cap (`44_H5` §1.4, D14);
- (d) its visibility lane and `t_safe` rule, without which a product correction's KE latency is unbounded on paper;
- (e) its behaviour across an encoder switch (`D`).

Searching `33_F5` and `Y6` for "warm" returns nothing (X1a-G-7).

**The sizing the ruling replaces.**
- Worksheet: `ke_hot_bytes` = 13.1 TB per replica on 12 RAM-tier nodes × 1,154 GB usable = 94.6% full; 5 replicas (3 primary + 2 secondary) = 60 nodes, $556.3k/month (`capacity_output.md`: `ke_nodes_per_replica`, `ke_nodes_all`, `cost_ke_fleet`).
- `33_F5` N7 (uniform ≈ 4.4 KB per entity): person 4.4 TB, product 5.6 TB, publication 2.2 TB, place 0.9 TB, company 0.31 TB. Products are 1.27×10⁹ entities, ≈ 42% of `entities` (C3 in `11_B1` D13; an `extended`-only type with no published schema).

**Three unfolded inputs.**
- **CF-106 (OQ-192).** The worksheet omits F3's Resolve calls (2×10³ mean, 5×10³ peak; +≈ 67% calls, ≈ +20% sub-requests) and F3's replicated blocking index and profiles (+0.48 TB per replica, +3.7%).
- **Y6-X1 (`Y6` §9.4 X-1).** With F3's rows and ≈ 12 GB of redirects, the replica is ≈ 98.1% full.
- **CF-112 and Y7-X19.** `38_G4` §2.5/§7.9 spreads company partitions over all 12 nodes (5.8×10⁶ per node). `33_F5` D3 places each type on a node group sized by RAM and scan cost (company on ≤ 2 nodes). Y7 recommends adopting D3, with G4's per-partition mechanism unchanged.

## Decision

**1. Type-group partitioning: adopt `33_F5` D3** (resolves CF-112 and Y7-X19).
- The placement rule per primary type is `g_type = max(⌈hot_bytes_type ÷ usable node RAM⌉, ⌈full-type scan ÷ per-node 10 ms budget⌉)`.
- Partitions of several types are bin-packed onto shared nodes at ≈ 300 buckets per node.
- G4's per-partition mechanisms (three-valued range indexes, geo, series; CT-321…CT-323) are unchanged. Only the arithmetic scales: company's 7×10⁷ rows on one node give ≤ 1,068 chunks of 2¹⁶ per node and a dense AND ≤ 0.3 ms (`33_F5` N12).
- `38_G4` §2.5/§7.9's "all 12 nodes" text is amended to type groups.

**2. The hot set at the design point: C0–C2 types only** (applies Q-39(d)).
- **Bytes.** Person + publication + place + company ≈ 7.6–7.8 TB per replica (13.1 TB × 0.58 ≈ 7.6 TB; `33_F5` N7 sums to ≈ 7.8 TB; Q-39(d)'s ≈ 7.7 TB).
- **F3's rows are folded in** (CF-106; Y6-X1): + 0.48 TB per replica for the blocking index and profiles, kept in full and conservatively (product profile rows may later move to the warm tier). The ≈ 12 GB redirect table moves to the routers (ADR-028 (d)).
- **The replica is 8 RAM-tier nodes** (v1 shape; **9 on price book v2**, below). ≈ 8.1–8.3 TB on 8 × 1,154 GB = 9.24 TB usable gives an **≈ 88–90% fill**, against 98.1% before. Seven nodes (8.08 TB usable) do not fit once F3's rows are included, so the −$232k end of the ruling's range is not reachable. **On price book v2 (ADR-075)** the RAM node is c3-highmem-176 (1,408 GiB, ≈ 1,058 GB usable): 8 nodes give ≈ 8.47 TB usable, above `ke_fill_max` 0.9 at ≈ 8.1–8.3 TB, so the replica is **9 nodes at ≈ 84% fill** (`ke_nodes_per_replica`, `ke_node_fill`).
- **Fleet.** 5 replicas × 8 = **40 nodes ≈ $370.9k/month, −$185.4k/month** against the worksheet's $556.3k (40 × $12.7008/h × 730 h). On price book v2: 5 × 9 = **45 nodes ≈ $382.5k/month** (45 × $11.643104/h × 730 h).
- **CPU.** With Resolve folded into `ke_qps` (5,000 mean / 12,500 peak calls/s) and +20% partition RPCs, peak CPU is ≈ 184 vCPU-s/s on the primary region's 3 × 1,536 vCPU ≈ 4.0% (≈ 12% for one replica alone). That is far inside the 50% target, so replica counts stay set by availability (3 + 2; HD-10).
- **Illustrative layout.** Person g = 4 (4.4 TB), publication g = 2, place g = 1 plus the geo service. Company (0.31 TB) and F3's rows are bin-packed into the remaining space. `r_company` stays 1. A second company copy (+0.31 TB → ≈ 92%) is allowed only if fill after placement stays ≤ 90% (`33_F5` D3 failure mode).

**3. The warm tier for `product` entities** (resolves X1-G-42 and OQ-412).
- **Placement.** Product partitions run on **NVMe-tier nodes** (1,024 GiB RAM, 30 TB NVMe, 128 vCPU, 3.2×10⁶ read IOPS; worksheet `ssd_node_*`). One node per warm replica holds the whole product type group; there are 2 warm replicas in the primary region and 1 in the secondary.
- **Cost.** 3 nodes ≈ **$24.1k/month** (3 × $10.9824/h × 730 h); ≈ $33.2k on price book v2 (3 × c4-highmem-192-lssd at $15.142681/h). The net change to the KE fleet line is ≈ **−$161k/month**.
- **What sits in RAM (≤ ≈ 335 GB of ≈ 770 GB usable; E5 estimates, PROPOSED):**
  - the status bitmaps and an id → offset directory (≈ 20 GB);
  - compressed entity-vector codes (≈ 64 B per product, ≈ 81 GB);
  - attribute bitmaps for `category_like` predicates (budget ≤ 200 GB);
  - the delta: fine-grained ≈ 2.4 GB/h, collapsed ≤ ≈ 29 GB at a 12 h base cadence;
  - the page cache.
- **What sits on NVMe:** forward lists, the statement and claim index, full-text postings and full-precision vectors for rescoring. That is ≈ 5.6 TB of 30 TB, ≈ 19% fill.
- **One KE, one version space.** Warm partitions are ordinary entity partitions on different hardware. They apply the same commit log, idempotently on `(key, ts)` (INV-13). Their watermarks go into the same watermark table (CT-205) and their deltas obey the same `K_floor` (ADR-028 (b)). They serve reads at any `t ∈ [K_floor, w]` (INV-98). Plan independence (INV-96) and no-silent-caps (INV-97) apply unchanged, because placement is not semantics.
- **`t_safe` rule.** `t_safe` is per plan over its declared scope (`33_F5` D5). A plan that does not include `product` never waits on warm partitions, and one that does includes them like any other partition.
- **Visibility lane.** Applies land in the RAM delta, so **L6 holds unchanged for products**: p50 ≤ 5 s, p99 ≤ 30 s (REQ-F5-22), reported per tier. A product correction's KE latency is therefore bounded, like any other entity's. Base folds run at the 12 h cadence and are loaded per partition (same-definition swap, `33_F5` D11).
- **Latency targets, server-side (PROPOSED):**

  | Plan class | Hot (`33_F5` §2.3) | Warm |
  |---|---|---|
  | KP-1 point | 5 / 25 ms | 10 / 60 ms |
  | KP-2 predicate set | 20 / 80 ms | 40 / 200 ms |
  | KP-3 predicates + similarity | 40 / 150 ms | 80 / 400 ms |
  | KP-4, KP-5, KP-6 | as §2.3 | 2 × hot |

  A warm point read costs ≈ 4–8 random NVMe reads (≈ 0.1 ms each). Even if 10% of peak KE reads were products, the load would be ≈ 10⁴ IOPS against 3.2×10⁶.
- **H5's `entities[]` join.** The join issues one branch per tier. The warm branch has an **80 ms soft cap** and runs in parallel with hydration (p50 allocation 100 ms; `44_H5` §1.4), so it adds no critical-path latency at p50. On cap, the product entity is omitted with reason `ke_partial` (INV-8). K2 reports join latency and the `ke_partial` rate per tier (REQ-X1-05's acceptance). H5 restates its join budget per tier (REQ-X1a-07).
- **Across an encoder switch `D` (X1e-G-15, warm half).** The warm tier follows `33_F5` D11: blue/green by replica. One additional NVMe-tier node per region holds the `D+1` warm replica for soak and bake (≈ $1.1k for 96 h; ≈ $1.45k on price book v2). Both generations are served until no web release binds the old one. Re-embedding products' entity cards is ≈ 42% of the KE `D+1` build's GPU-hours, a DI delta for ADR-017 and ADR-054.
- **Regional loss of the single secondary warm replica.** Product reads there return `backend_lag`. There is no cross-region fallback (INV-10), and C3 tolerates it.

**4. Q-39(d) enforcement points on the paths the walks exercised** (REQ-X1-11):

| Path (walk) | Enforcement point | Rule applied |
|---|---|---|
| Search/Answer `entities[]` join on a product `primary_subject` (a) | KE router routes product partitions to the warm tier at `K_R` | warm soft cap 80 ms, then `ke_partial` |
| Company fact in an entity answer (b) | hot set | unchanged: company stays hot |
| Websets / Agent Monitors over products (c) | KE router at `t_safe(B_exact)` including warm partitions | KP-5 page at 2 × hot latency |
| Product correction (d) | warm partitions apply the log into the RAM delta | L6 p50 ≤ 5 s, p99 ≤ 30 s; per-plan `t_safe` |
| Encoder migration (e) | blue/green by replica, including the warm replica | both `D` served until the release no longer binds the old one |
| Contents by a product entity id | `K_now = t_safe` over the product scope | warm KP-1 |

**5. DI deltas handed to ADR-054** (the worksheet is not edited here):
- `ke_hot_bytes`: 13.1 TB → ≈ 7.7 TB (C0–C2) + `er_hot_bytes` 0.48 TB;
- `ke_nodes_per_replica` 12 → 8; `ke_nodes_all` 60 → 40; `cost_ke_fleet` $556.3k → $370.9k;
- new rows: `ke_warm_entities` 1.27×10⁹, `ke_warm_nodes_per_replica` 1 (NVMe-tier), `ke_warm_replicas` 2 + 1, `cost_ke_warm` ≈ $24.1k;
- `ke_qps` gains the Resolve calls (+2,000 mean / +5,000 peak); the sub-request relabel from ADR-028 (c);
- `ke_router_redirect_bytes` ≈ 12 GB per router;
- the KE blue/green fourth replica becomes 8 nodes: ≈ $74.2k/month, ≈ $9.8k for 96 h, against $111k and ≈ $15k (`33_F5` §7.7; X1-G-60's slot is ADR-017's). On price book v2 it is 9 nodes: ≈ $76.5k/month, ≈ $10.1k for 96 h.

## Consequences

- **Good.**
  - The design-point replica returns to ≈ 89% fill from ≈ 98%. Per-partition swaps (≈ 0.3% of a node) and the collapsed delta (≤ 0.4%) then fit with room to spare, which restores the promotion headroom Q-39(d) was after.
  - The fleet line falls by ≈ $185k/month (≈ $161k net of the warm tier).
  - Products remain fully queryable under the same consistency contract: the same `K`, `K_floor`, L6, removal and plan semantics.
  - X1-G-42's three facets each have a stated rule.
- **Bad.**
  - A second hardware class enters the KE fleet.
  - Product reads are ≈ 2× slower, and product `entities[]` attachments can drop under load (`ke_partial`).
  - The secondary region has a single warm replica.
  - The −$232k end of the ruling's range is given up so that F3's rows fit.
  - Product query share is unmeasured, so the warm sizing is a hypothesis with a trigger.

## Alternatives considered

- **Keep products in the hot set (12 nodes).** Rejected by Q-39(d): ≈ 98% fill with F3's rows and no promotion headroom.
- **7 nodes per replica (−$232k).** Rejected: 8.1–8.3 TB does not fit in 8.08 TB usable once F3's rows are counted (CF-106, Y6-X1).
- **9 nodes per replica (≈ 80% fill, ≈ −$139k).** Not needed at the design point on the v1 shape. It is the first lever if fill passes 92%. On price book v2's c3-highmem-176 it is the design point (≈ 84% fill).
- **Serve products from the history tables (as-of path, seconds).** Rejected: it gives no `K_R` reads for Search joins and no L6 bound.
- **A separate product store outside the KE version space.** Rejected: it would need its own `t_safe`, `K_floor` and removal path, and it would break INV-11 for joins that span types.
- **Spread every type over all nodes (`38_G4` §2.5 as written).** Rejected by `33_F5` D3: 12-way fan-out leaves 88.6% of executions straggler-free against 96.1% at 4 (N11), for no RAM benefit.

## Revisit trigger

- Product reads exceed 10% of KE reads, or the warm tier's KP-1 p99 exceeds 60 ms for 7 days, or the product `entities[]` `ke_partial` rate exceeds 1%. Then re-size: more warm nodes, or promote products into the hot set at ≈ +4 RAM-tier nodes per replica.
- Products move into C0–C2 scope (a B1 tier change).
- Hot-replica fill exceeds 92% after any placement change. Add a ninth node per replica (≈ +$46k/month on v1); on price book v2, a tenth (≈ +$42.5k/month).
- A measured `entities` mix or bytes per entity departs from N7's uniform 4.4 KB by more than 25% for any type.

*Amended by ADR-079 (row X11, O6, 2026-11-30): the support index is placed on node-attached Hyperdisk Balanced, co-located per bucket, and priced (item 13); the "about 4.0% of primary vCPUs" figure is re-derived at about 2.4% (item 15).*
