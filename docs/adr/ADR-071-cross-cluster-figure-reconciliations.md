# ADR-071: Cross-cluster figure reconciliations for worksheet v2 and the price book: the KV-state line, the content record, the KE blue/green replica, the migration lifecycle figure, and DI-334's T2 placement

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2 (consolidation)
- **Requirement ids:** REQ-X2-82, REQ-X2-83; REQ-B2-02, REQ-B2-16
- **Spec:** Part II and App. H (capacity worksheet v2, through ADR-054); Part X (cost conventions, through ADR-055); Part VIII (T2 node budget, ADR-014)

## Context

**Reconciles:** five pairs of cluster ADRs that each changed the same worksheet line or cost figure from the same v1 starting value, or from different bases, without seeing the other. These are ADR-007 vs ADR-012, ADR-012 vs ADR-037, ADR-017 vs ADR-030, ADR-017 vs ADR-055, and ADR-014 vs the DI-334 hand-off in ADR-038. Consolidator decision: no cluster listed it as an additional ADR. Under Q-41(c), ADR-054 is the one writer of CT-064, so this ADR fixes only *how* each pair combines. ADR-054 computes the values. All arithmetic below is E5 over the cited ADR and note values.

1. **The KV-state line (crawl state).** HLD v1 §6.2 gives "simhash 3.2 TB; all KV state 73.9 TB per copy".
   - ADR-007 D5 (CF-052) adds `url_index_bytes_per_url` = 24 B over 2×10¹² tracked URLs, +48 TB, and gets 73.9 → 121.9 TB per copy and `kv_nodes` 12 → 18 (×3).
   - ADR-012 (CF-076) replaces the 3.2 TB Simhash line with 20 permuted tables, ≈ 41 TB per copy ("× 2" in `23_D3` §7.2), and gets 73.9 − 3.2 + 41 ≈ 112 TB per copy.
   - Each started from 73.9 TB, and neither includes the other's delta.
2. **The content record.**
   - ADR-012 defines the per-document record as `text_bytes_per_doc × ir_overhead_ratio ÷ content_compression + content_extras_bytes`, plus `doc_meta_bytes`. That is ≈ 4.3 KB/doc, ≈ 430 TB per region at planning values, with a band up to ≈ 5.7 KB/doc.
   - ADR-037 item 1 says the record grows "by D1's IR overhead (× 1.16 median, × 1.57 at p75) plus units", and hands `ir_overhead_ratio`, `units_bytes_per_doc` and a `content_store_region` re-size to ADR-054.
   - Applied as two deltas, the IR overhead would be counted twice.
3. **The KE blue/green replica for a migration.**
   - ADR-017 (lifecycle sum and `ke_bluegreen_replica_h` ≈ 150) uses "KE replica ≤ $23k", which is F5's pre-Q-39(d) 12-node rate.
   - ADR-030 §5 re-sizes the fourth replica to 8 nodes (≈ $74.2k/month), quoting ≈ $9.8k for 96 h. It also adds one NVMe-tier warm node per region for the `D+1` warm replica (≈ $1.1k for 96 h).
4. **The migration lifecycle figure.**
   - ADR-055 adopts `55_K4` D9's ≈ $1.37M lifecycle as the "whole migration" figure.
   - ADR-017 re-derives ≈ $1.40–1.41M over ≈ 246 h at mixed rates. That covers the block ≈ $1.17M booked, dual-write ≈ $157k, index surge ≈ $48–64k and the KE replica ≤ $23k.
   - `28_E5` D3 gives $1.55M at list over 197 h.
   - ADR-020 sizes the annual budget as "≈ 2 × lifecycle ≈ $2.8M/year".
5. **DI-334's metadata views on T2.**
   - `42_H3` §1.5 (DI-334) adds per-segment views: `cluster_id` + role, 12 B sparse over ≤ 10¹⁰ docs (≤ 120 GB per replica); `host_id` 4 B over 10¹¹ (400 GB "if not in G4"); the host → site map, 1.2 GB; and entity-representation links, 12 B over ≈ 6×10⁹ (72 GB).
   - ADR-038 item 7 hands these rows to ADR-014 and ADR-054.
   - ADR-014 §4's T2 tally (≈ 235 B/doc, ≈ 703.7 of 717 GiB usable, 98.1%; alarm at 99% ≈ 709.8 GiB) does not list them.
   - `38_G4` already budgets `host_id` (u32) inside its 96 B forward-column line.

## Decision

1. **One KV-state line.** ADR-054 sums both deltas once. In planning terms (E5), 73.9 + 48 + (41 − 3.2) ≈ **159.7 TB per copy**, and `kv_nodes` scales from 18 to **≈ 24** at ADR-007's per-node fill. ADR-054 also states one replication factor per sub-line. If the Simhash tables keep `23_D3`'s × 2 while the rest of the KV state is × 3, the total is ≈ 438 TB instead of ≈ 479 TB. Neither ADR-007's 121.9 TB nor ADR-012's ≈ 112 TB is quoted after v2.
2. **One content-record formula.** The record is ADR-012's formula **plus** ADR-037's `units_bytes_per_doc` term. `ir_overhead_ratio` appears once, at the median (1.16), with p75 (1.57) as the sensitivity row. `content_store_region` is derived from that formula and is not a second input.
3. **The KE blue/green replica is priced at ADR-030's rate for ADR-017's hours.** That is 8 nodes × ≈ 150 h ≈ $15.3k, plus the warm `D+1` node × 150 h ≈ $1.7k, ≈ **$17k per KE region** against ADR-017's ≤ $23k. The lifecycle sum becomes ≈ **$1.39–1.41M** (price book v1). On price book v2 (ADR-075) the replica is 9 c3-highmem-176 nodes × ≈ 150 h ≈ $15.7k plus the warm node ≈ $2.3k ≈ $18k per KE region (`ke_bluegreen_usd` ≈ $36.0k for two), and worksheet v3's lifecycle is ≈ $1.32M. ADR-030's ≈ $9.8k is the same replica at 96 h, and the 96 h figure is retired once ADR-017's schedule is adopted.
4. **One presentation rule for the migration cost** (Q-41(c) applied to cost):
   - until worksheet v2, quote ADR-055's ≈ $1.37M lifecycle (`55_K4` D9), with ADR-017's re-derived ≈ $1.39–1.41M (≈ 246 h) beside it and both bases named;
   - after v2, quote the lifecycle that v2 computes from ADR-017's schedule and the price-book version it pins;
   - ADR-020's annual budget is "2 × the quoted lifecycle" (≈ $2.7–2.8M/year on v1; ≈ $2.64M on price book v2, `migration_annual_budget_usd`), never a separately rounded constant.
   - from worksheet v3 (price book v2, ADR-075), quote `migration_lifecycle_usd` ≈ $1.32M.
5. **DI-334 enters T2 only under ADR-014's admission rule.**
   - At a uniform per-document share (E5): cluster role ≈ 1.2 B/doc and entity links ≈ 0.72 B/doc, with `host_id` already in G4's 96 B. That adds ≈ 1.9 B/doc × 3.21×10⁹ ≈ 5.7 GiB per T2 node, giving ≈ 709.4 GiB (98.9%). With the host → site map resident on every node, it is ≈ 710.6 GiB (99.1%), **at or just over the 99% alarm**.
   - ADR-054 therefore places the two sparse views on T2 only after ADR-014's first lever. That lever is `obs_id` residence on NVMe (OQ-339). Otherwise the views are NVMe-resident on T2, as DI-340's ranking-feature view already is, or they come with a T2 node-count delta.
   - The optional G1 base-segment term filters (+6.9 GiB) cannot fit without the lever either.

## Consequences

- Worksheet v2 cannot under-count the crawl-state fleet by ≈ 38 TB per copy (≈ 6 nodes), or over-count the content store by a second IR-overhead factor.
- The migration figure a reader quotes is reproducible from a named basis (INV-191), consistent with ADR-055's convention.
- The T2 RAM block keeps its alarm meaningful. A metadata view never consumes the last ≈ 1% of headroom silently (RK-209).
- Every value stays E5 until v0 measures it. The K1, K2 and K4 measurements named in each source ADR's revisit trigger still govern.

## Alternatives considered

- **Take the larger of each pair (121.9 TB; ADR-037's re-size).** Rejected: it drops a real delta each time.
- **Leave the pairs for ADR-054 to discover.** Rejected: ADR-054 is a procedure over DI rows, and both rows of each pair are dispositioned DI deltas. Without a combination rule it would apply both literally.
- **Put DI-334 on T2 RAM and accept the alarm.** Rejected: ADR-014 makes the alarm a release blocker at 100%, and the margin left (≈ 0.4 GiB) would be eaten by the first new per-document line.

## Revisit trigger

- v0 measures `text_bytes_per_doc`, `ir_overhead_ratio`, `units_bytes_per_doc` or `rendered_dom_bytes` outside ADR-012's and ADR-037's bands.
- OQ-339 rejects the `obs_id` NVMe lever, so DI-334 forces a T2 node delta.
- K4's price book changes the KE node rate or the block rate, which moves the lifecycle figure by more than 5%.
