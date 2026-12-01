# ADR-014: T2 tier budget and the dense recall floor (applies Q-39(c)): per-node RAM and CPU tally, NVMe IOPS, NVMe-resident tail postings

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-23, REQ-G3-25, REQ-G3-27, REQ-G4-17, REQ-G4-22, REQ-G1-20, REQ-G5-22, REQ-B2-02, REQ-B2-16
- **Spec:** Part VIII (G3 recall, G5 tier sizing); Part XII (K1 evaluation gates); App. H (worksheet)

## Context

Applies ledger §Q **Q-39(c)** and closes OQ-327. Reconciles Y7-X10, Y7-X11, CF-162, Y7-X7 and OQ-061. Evidence class E5, plus the §Q ruling.

- **Q-39(c), verbatim intent.** "T2 dense index-recall floor 0.90 (37_G3 default), guarded by K1's per-slice release gates on T2-served traffic; add T2 replicas or take the earlier D11 switch only if a gated slice regresses."
- **The floors and instruments.**
  - `37_G3` D8 proposes R_idx@100 ≥ 0.95 for T0/T1 and ≥ 0.90 for T2, filtered R_idx@10 ≥ 0.90 per selectivity bucket, and zero violations.
  - Its instruments are a generator gate on each codebook, profile or build change (plus nightly), and an online self-recall canary.
  - `37_G3` OQ-G3-2 prices each extra T2 replica set at ≈ +$224k/month (28 nodes × $10.98/h × 730 h). On price book v2 (ADR-075) a T2 replica set is 21 c4-highmem-192-lssd nodes, ≈ +$232k/month (21 × $15.1427/h × 730 h).
  - `37_G3` D11 defines the T2 evolution trigger: lists move to NVMe when T2 code RAM exceeds ~35% of total index RAM cost, or when T2 R_idx stays below its floor at the bandwidth cap.
- **K1's gate rules.**
  - `52_K1` D2 maps structural changes (codebook, quantiser profile, encoder, shard map) to gate class M: a full slice suite.
  - Data releases (class D) carry no K1 evidence; canaries watch them.
  - `52_K1` D7 sets paired one-sided non-inferiority per slice, with δ = 0.5 points for W-first classes and 1 point otherwise, and census hard checks.
- **Y7-X10: no single T2 RAM tally.** Each note books T2 node RAM alone (Y7 §9.3 X-10):
  - `38_G4` §2.3 finds 232 B/doc × 3.21×10⁹ docs = 695 of 717 GiB usable (RK-209);
  - `35_G1` §1.5 adds ≈ 2.6 B/doc of lexical metadata (DI-408), plus an optional 2.3 B/doc;
  - G4 adds a 1 GB filter cache;
  - `39_G5` D9 and D11 put merges (≤ 10%) and staging (≤ 15%) in the 30% headroom;
  - G3's codebook is ≈ 2.4 GB.
- **Y7-X11: no single CPU sum.** The per-shard CPU line `cpu_ms_shard_t0/t1/t2` = 20/10/15 ms is shared by lexical (`35_G1` NFR-1: 8/5/6 ms), vector and filters (`38_G4` §2.3: domain compile ≈ 3.2 ms uncached). No note sums them.
- **CF-162 / Y7-X7: NVMe reads.** HLD v1 states "NVMe IOPS 7.4% at peak" from `13_B2`'s 64 reads per shard-query. `35_G1` §1.4 models ≈ 250 reads (range 100–600), ≈ 19% utilisation (≤ 42% at 600) of 3.2×10⁶ IOPS per node (DI-407; measurement OQ-314).
- **OQ-061: tail postings on NVMe.**
  - Q-38 accepted "T2 postings on NVMe" at G1.
  - The residual question is the lite p99, which `41_H2`'s lite T2 policy (lazy or speculative T2, lite caps) and `35_G1` D6 address (OQ-061 register row).

## Decision

1. **Recall floors** (applies Q-39(c); closes OQ-327).
   - Dense R_idx@100 must be ≥ 0.95 in T0/T1 and **≥ 0.90 in T2**. Filtered R_idx@10 must be ≥ 0.90 per selectivity bucket, with zero filter violations (`37_G3` D8; `52_K1` D8).
   - K1 produces CT-314 `AnnRecallReport` (REQ-K1-23) for:
     - every codebook, index-profile, probe-depth or build change;
     - a nightly run;
     - the online non-ZDR self-recall canary (≤ 0.1% of traffic).
   - A release names its generators' report ids.
2. **The guard: per-slice gates on T2-served traffic.**
   - Every **M-class** release that touches a T2-served view runs the slice suite with a **T2-served stratum**. Such releases include a codebook, index profile, probe depth, encoder, shard map or the D11 switch.
   - The stratum is the set of queries whose plan includes T2, broken out by query class: `auto` and `deep`, plus `lite` when a rare literal routes it to T2. K1 defines it once, from H1's routing record.
   - Each stratum slice uses `52_K1` D7's paired non-inferiority with δ_s by failure order, and the census hard checks.
   - D-class data releases are watched by the T2 canary, which is a monitor and never a gate (`52_K1` D11).
3. **Remedy ladder: no pre-emptive spend.** A **regression** is either of:
   - a failed T2-served slice whose component report attributes the loss to T2 dense recall (R_idx T2 < 0.90, or a stage-recall drop);
   - a canary R_idx T2 < 0.90 sustained over the nightly anchor.

   On a regression, the order of remedies is:
   - (i) **Re-tune T2 probe depth within the memory-bandwidth cap.** This is scalar tuning, permitted under HD-9 / Q-38.
   - (ii) If the cap binds, **either** add a T2 replica set (≈ +$232k/month each on price book v2; $224k on v1) **or** take the D11 switch early (T2 lists to NVMe, SPANN-style, with probe depth re-set and accepted only through the D8 gate). Choose whichever restores the floor at lower monthly cost in K4's model. Record the choice as a new ADR.
   - Neither replicas nor the switch is bought ahead of a regression.
4. **One T2 per-node RAM tally** (closes Y7-X10). This is one worksheet block; ADR-054 is its only writer.
   - **Basis.** One T2 shard per node: 3.21×10⁹ docs, `node_ram_usable` = 717 GiB, and a further 30% headroom outside "usable".

| Line (inside usable) | B/doc | GiB | Source |
|---|---|---|---|
| base `ram_per_doc_t2` (codes, ordinals, positions, G4's 96 B metadata line) | 232 | 695.0 | `38_G4` §2.3 |
| G1 T2 lexical metadata (page summaries, dictionary samples, delta term filters) | 2.6 | ≈ 7.8 | `35_G1` §1.5; DI-408 |
| G4 per-segment filter cache | fixed 1 GB | ≈ 0.9 | `38_G4` §7.7 (REQ-G4-17 tunes it) |
| **Total** | ≈ 235 | **≈ 703.7 (98.1%)** | E5 arithmetic |
| *Off until measured:* G1 base-segment term filters | +2.3 | +6.9 | `35_G1` D6 (enable when absent-term reads > 10%) |


| Line (in the 30% headroom) | Bound | Source |
|---|---|---|
| G3 codebook and centroid graph | ≈ 2.4 GB | Y7 §9.3 X-10 |
| G5 merges (≤ 2 large merges per node) | ≤ 10% of node RAM | `39_G5` D9 |
| Structural staging in place | ≤ 15% of node RAM, otherwise a temporary replica group | REQ-G5-22; per-replica rolling for T2 code swaps (CF-090) |
| Hot-window overlays | ≈ 20 MB per shard | `39_G5` D7 |

   - **Admission rule.**
     - The usable-RAM sum alarms at ≥ 99% (≈ 710 GiB) and blocks a release at 100%.
     - **Any new per-document line comes with its worksheet row and a T2 node-count delta.** Ranking features (H4) and filter tags are examples. Nothing is fitted into the remaining ≈ 13 GiB silently (RK-209).
     - `obs_id` residence (OQ-339) is the first lever: moving it to NVMe frees its per-document bytes.
     - The optional G1 term filters fit only after that lever, or with a node delta.
5. **Per-shard CPU, split by line** (closes Y7-X11).
   - `cpu_ms_shard_t0/t1/t2` = 20/10/15 ms is split into three lines:
     - **lexical:** 8/5/6 ms (`35_G1` NFR-1);
     - **filter:** compile plus tag tests. A cache hit skips the compile; only specs whose compile exceeds 0.5 ms are cached (`38_G4` D8). An uncached long domain list costs ≈ 3.2 ms;
     - **vector:** the remainder, as a planning split by subtraction (E5), until K2 measures each line per tier (REQ-G1-20, REQ-G3-25, REQ-G4-17).
   - **G5 sizes replicas per tier on the binding line,** which is the maximum of:
     - the CPU line;
     - the memory-bandwidth line (REQ-G3-27: 75 GB/s of a 150 GB/s node budget, unmeasured, OQ-G3-4);
     - the NVMe IOPS line.
   - For T2 the binding line is expected to be bandwidth (RK-203).
6. **NVMe IOPS** (closes CF-162 and Y7-X7).
   - `lex_ssd_reads_per_shard_query` goes from 64 to **250** (range 100–600; DI-407).
   - `ssd_iops_util_t2` becomes ≈ 19% at peak (≤ 42% at 600) of 3.2×10⁶ IOPS per node. No fleet change follows.
   - HLD v2 replaces "NVMe IOPS 7.4% at peak" with these figures. OQ-314 measures the real value.
   - T2 score completion adds no reads at C1 (ADR-013 item 5).
7. **NVMe-resident tail postings** (OQ-061). This is closed against Q-38 (T2 postings on NVMe). The lite p99 is guarded by:
   - `41_H2`'s lite T2 policy (lazy or speculative T2, lite caps);
   - H2 hedging at p95 to a replica holding R;
   - `35_G1` D6's failure path: if the lite p99 slice fails, long-list impact prefixes are promoted to RAM. That promotion is a new RAM line under item 4's admission rule.

## Consequences

- **Good.**
  - Q-39(c) becomes an enforceable rule with a named stratum, a named gate class and an ordered remedy. No money is spent until a slice regresses.
  - Every T2 RAM byte has one owner and one worksheet row. The ≈ 98% fill is visible, not discovered.
  - Replica sizing uses whichever resource actually binds.
- **Costs.**
  - T2 dense recall is 5 points below T0/T1 by design. Queries whose answers live only in T2 carry that gap, measured by the stratum.
  - The ≈ 13 GiB of T2 slack (1.9%) leaves almost no room, so the next per-document RAM line costs T2 nodes. At the margin, each +1 B/doc is ≈ 0.43% of a T2 node's usable RAM: ≈ +0.12 nodes per 28-node replica set, ≈ $1k/month per replica set at `37_G3`'s node rate (E5 arithmetic; nodes are added in whole units).
  - **On price book v2's node shape (ADR-075).** c4-highmem-192-lssd has 1,488 GiB (≈ 1,042 GiB usable), so T2 has 21 shards per replica (`nodes_t2`), ≈ 4.28×10⁹ docs per shard, and the same ≈ 235 B/doc sum fills ≈ 937 GiB = 90.0% (`t2_node_ram_fill`), leaving ≈ 94 GiB to the 99% alarm (`t2_alarm_headroom_gib`). At the margin each +1 B/doc is ≈ 0.4% of usable RAM, ≈ +0.08 nodes per 21-node set, ≈ $0.9k/month. The table above is the v1 shape's tally; the worksheet carries both by id.
  - The vector CPU line is a planning remainder until measured.

## Alternatives considered

- **(a) A T2 floor of 0.95.** It needs either more T2 replicas (≈ +$232k/month per set on price book v2) or the early D11 switch, before any slice shows a loss. Q-39(c) rejects this.
- **(b) A per-release recall gate.** That is 1,440 gates a day per region, and data releases do not change definitions (`37_G3` D8; `52_K1` D2).
- **(c) Per-note RAM booking (the status quo).** Each note "fits" alone while the sum is at 98% (Y7 §9.3 X-10).
- **(d) Sizing replicas on CPU alone.** T2's dense scan is bandwidth-bound (RK-203), so CPU-only sizing under-provisions.
- **(e) T2 postings in RAM** (`13_B2` D4(a), +56% total cost). Q-38 rules it out.

## Revisit trigger

Reopen this decision if any of the following happens:
- a gated T2-served slice regresses as defined in item 3. The remedy itself is then a new ADR;
- T2 code RAM exceeds ~35% of total index RAM cost at a scale step (`37_G3` D11 (i));
- the T2 usable-RAM sum reaches 99%;
- measured T2 reads per shard-query stay above 400 for a week;
- the measured memory bandwidth per node is below the 75 GB/s budget (OQ-G3-4).
