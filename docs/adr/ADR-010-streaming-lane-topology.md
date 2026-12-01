# ADR-010: Streaming-lane topology: D3's admission verdict on the lane, the unowned E4 edges, the L1i budget allocation and commit units

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1a-02, REQ-X1a-03, REQ-X1a-06, REQ-X1-03, REQ-G5-04 (restated), REQ-E4-07, REQ-E4-08, REQ-E4-17, REQ-E4-21, REQ-E4-22, REQ-D3-01, REQ-E2-02
- **Spec:** Part VI (E2 DAG, E4 hop budget and edge register); Part III (lanes L1c/L1i); Part IV (C1 intake); App. H (worksheet)

## Context

Reconciles:
- X1-G-04 (= CF-209);
- X1-G-05 (alias OQ-394);
- OQ-077;
- Y4-N8;
- CF-085;
- X1-G-37 (= CF-225);
- CF-086.

Evidence class E5.

- **Where the admission verdict sits (X1-G-04).** Three notes place D3's verdict on the L1i path in incompatible ways (58_X1 X1a-G-2):
  - `23_D3` §6 makes it a per-document streaming step (≤ 10 s p50) that **precedes** embedding: "B2 embeds only admitted and changed docs".
  - `25_E2` §3 models `selection` as a per-cut aggregate in the KV narrow group, gates `doc_vec` on "candidate admitted to the served set", and maps no stage for it.
  - `27_E4` D6's hop table goes from G-CPU straight to G-EMB.
- **What each reading costs.**
  - Reading (a), embedding after admission, adds about 10 s to L1i.
  - Reading (b), embedding before admission, runs about 70,579 docs/s instead of 20,668/s, ≈ 3.4× the ≈ 170-GPU line. The dual-write sizing of X1-G-33 depends on which reading holds (58_X1 F8).
- **The outlinks edge (X1-G-05).** The `docs.outlinks → C1` intake edge carries ≈ 3.46×10⁶ link occurrences/s (`15_C1` N2). It has no transport, consumer class, effect key, retention or pressure rule:
  - CT-109 omits C1;
  - `27_E4` §2's edge register lacks the edge;
  - `15_C1` §5 assumes "the change feed hands C1 a pointer".
- **Link-graph ownership (OQ-077).** 23_D3 answered it in the CT-082 annotation: "D3 owns the host-level graph build, E1 stores the edge column". The register still shows it open.
- **The L1i budget.**
  - `13_B2`'s `bud_l1_*` lines (queue 20, parse 30, embed 60, commit 30, publish 60 = 200 of 300 s) have no selection row (Y4-N8; `23_D3` NFR-2 proposes `bud_l1_select` = 10 s).
  - `bud_l1_commit` is spent twice: by `24_E1` D3 (the observation commit) and by `25_E2` D9 (the G-EMB commit) (CF-085).
  - G5 and E4 allocate the publish segment differently (X1-G-37):
    - `39_G5` §1.3 books the cut wait 30 s + P1 ≤ 3 + build ≤ 12 + manifest/CAS ≤ 2 + activation ≤ 10 ≈ 57 s inside `bud_l1_publish`;
    - `27_E4` D6 books the cut wait in `bud_l1_commit` and activation at 20 s p50 in a new `bud_l1_activate` = 30 s (DI-258).
- **Commit units (CF-086).** `24_E1` D3's "≈ 9.1×10⁴ rows per commit" is the aggregate rate across 64 shard committers. Per shard-commit it is ≈ 1,418 rows (`27_E4` §0). HLD v1 §6.2 repeats the slip as "~10⁵ observation commits/s".

## Decision

1. **Selection is a streaming step before embedding (reading (a)).**
   - **The node.** In the E2 DAG (CT-134), `selection` becomes a *streaming aggregate* node:
     - a per-row verdict computed incrementally on every payload-bearing version;
     - its row-local inputs are the `fingerprints` and `quality` columns;
     - its versioned side inputs, recorded as dynamic dependencies (`25_E2` D2), are the near-dup index state, the `DupCluster` generation, `HostQuality` (CT-124) at a cut and `TierPlan` (CT-125);
     - it is published as a per-row diff into the KV narrow group (`25_E2` D10) under CT-122's key and `verdict_gen` order (REQ-D3-01; INV-13).
   - **The edge `selection@verdict_gen → doc_vec`.**
     - `doc_vec`'s predicate becomes "`eligible ∧ tier_target ≠ none` at the current `verdict_gen`".
     - `passage_vecs` keeps "`tier_target = T0`".
     - G-EMB batches only rows that satisfy the predicate, and the change gate of ADR-009 then decides between re-embedding and carrying.
   - **Post-embedding refinement** is a separate node, `selection_refine`. Its inputs are `selection` and `doc_vec`, and it emits `verdict_gen + 1` (`23_D3` §6). The two nodes keep the DAG acyclic (INV-56; REQ-E2-02).
   - **Batch aggregates are unchanged.** The weekly deterministic re-cluster, the host graph, the `DocUtility` roll-up and the `TierPlan` stay per-cut aggregates (`25_E2` D10).
   - **If the near-dup index is unavailable,** selection fails open with `cluster = provisional` under the admission budget (`23_D3` §7.2).
   - **INV-24 rider:** "embedding follows admission".
2. **E4 hop table: a new hop H3b `select`.**
   - Clocks: `t_derive_cpu` → `t_select`.
   - Mechanism: D3's per-document path (features → soft-404 → batched near-dup lookup → eligibility → value → tier target).
   - Timing: p50 ≤ 10 s (`bud_l1_select`, DI-234 / DI-486). The steady-state p99 is PROPOSED at 30 s and measured by K2.
   - The `fresh` class keeps strict priority here (REQ-E4-19).
   - The pressure register (CT-152) gains stage `select` with budget b = 10 s.
   - CT-156 gains the stamp `t_select`.
   - L1c is unchanged, because the content head advances at the G-CPU append (`25_E2` D9).
3. **One L1i allocation, each hop in exactly one line** (closes CF-085, X1-G-37 / CF-225 and Y4-N8; DI-258, DI-486):

| Line | Hops (E4 D6 + H3b) | Allocation (p50 basis) |
|---|---|---|
| `bud_l1_queue` | H1 fetch → accepted (includes the observation commit, `24_E1` D3) + H2 dispatch | 20 s |
| `bud_l1_parse` | H3 G-CPU + append (≤ 2 s group commit) | 30 s |
| `bud_l1_select` (new) | H3b selection verdict | 10 s |
| `bud_l1_embed` | H4 G-EMB (hold window H = 90 s, ADR-011) | 60 s |
| `bud_l1_commit` | H5 G-EMB commit + completion range + cut wait (Δ/2) + P1 pickup | 30 s |
| `bud_l1_publish` | H6 P1 Δₙ partitioning + P2–P3 build + P4 manifest + P5 CAS (G5 p50 ≈ 17 s) | 60 s |
| `bud_l1_activate` (new) | H7 per-replica stage → verify → self-test → flip (≤ 10 s p50 per replica, `39_G5` §1.3) + activation reports + serving-directory advance; **one hop p50 = 20 s** | 30 s |
| `bud_l1_reserve` | disturbance and slack | 60 s (was 70) |
| **Total** | | **300 s** |

   - **Totals.** L1i p50 ≈ 115 s (`27_E4` D6) + the select hop. At the allocation that is ≈ 125 s. L1i[fresh] p50 stays ≤ 120 s (≈ 103 s + ≤ 10 s; DI-264).
   - **REQ-G5-04 restated:** "The release cadence Δ is a configuration value (PROPOSED 60 s). P1 + build + manifest + CAS p50 ≤ `bud_l1_publish`. P6 activation p50 ≤ `bud_l1_activate`. The cut wait is booked in `bud_l1_commit`."
   - `39_G5` §1.3's table is relabelled to these lines.
4. **Commit units** (closes CF-086):
   - **Observations.** ≈ 90,774 observation rows/s land on 64 obs shard committers, each group-committing about once a second. That is ≈ 64 commits/s per table and ≈ 1,418 rows per obs shard-commit.
   - **Docs.** ≈ 70,602/64 ≈ 1,103 payload rows per docs shard per second, so G-CPU work descriptors hold ≈ 1,100 rows.
   - **Amended text.**
     - `24_E1` D3: "≈ 9.1×10⁴ rows/s across ≈ 64 shard-commits/s, ≈ 1,418 rows each".
     - HLD v2 §6.2: "~9.1×10⁴ observation rows/s (≈ 64 shard-commits/s per table)".
     - The worksheet names `stage_observation_commits_per_s` as a row rate, with a separate `obs_shard_commits_per_s` (DI delta).
5. **New rows in E4's edge register** (`27_E4` §2; REQ-E4-07). The two rows below are the unowned edges this cluster owns. X1-G-06 (the parse-time robots directive) and X1-G-38 are ADR-049's.
   - **Admission verdict → G-EMB.** This is not an E4 transport.
     - It is an E2 input dependency read from the KV narrow group.
     - The verdict commit's doorbell (CT-149) wakes the planner.
     - Class P (planner), with slot dedup `(work_id, generation)` and `verdict_gen` inside the input identity. There is no separate position.
   - **`docs.outlinks → C1` intake** (X1-G-05 / OQ-394):
     - **Transport:** a CT-150 keyed feed written in the G-CPU commit (an in-commit outbox, like FC-1).
     - **Records:** one per payload-bearing document version: `{doc_key, obs_id, doc_gen, outlinks artifact key, column pointer}`. That is ≈ 70,602 records/s carrying ≈ 3.46×10⁶ link occurrences/s.
     - **Partitioning:** by the source docs shard (64 partitions). C1's stateless intake resolves each pointer, normalises under `p`, and shuffles batches to the target vbucket owners; 88% stay local by registrable domain (`15_C1` §5 steps 1–3, N3).
     - **Consumer class and effect key:** V at the vbucket owner. The registry merge is commutative and idempotent on the target `url_key` with `source_ref = obs_id`, and the effect key is `(target url_key, source doc_key, doc_gen)`.
     - **Position:** `(partition, seq)`, committed with the registry merge (REQ-E4-08).
     - **Retention:** feed fragments are kept 7 days. C1 holds a cursor root on the pointed-to `outlinks` column up to the cap of ADR-011. Past the cap, C1 resyncs from the current cut and loses only the links of superseded versions; K2 counts them.
     - **Under pressure:** a deferrable consumer. It may lag, and it never back-pressures G-CPU (REQ-E4-22). RED sheds discovery *fetch admission* (`27_E4` D7), never intake. Accepted candidates are never dropped (INV-63; REQ-E4-21).
     - **Region:** home only. Read-region live-fetch links enter through the demand rule (`15_C1` §5, user-requested URLs).
     - **Contracts:** CT-109 adds consumer C1. CT-077 names E4 as the transport for the `link` and `link_rendered` source classes.
   - **The link graph** (closes OQ-077, ratifying 23_D3's CT-082 answer):
     - E1 stores the per-version `outlinks` edge column.
     - **D3 owns the link graph** as a derived artifact: the host-level graph build, trust and distrust propagation, and the `link_features` aggregate (with C2 as a co-input owner in the `25_E2` §3 DAG).
     - C1 consumes edges for discovery only and keeps no graph of its own.
6. **Edge-completeness lint** (58_X1 F3; REQ-X1-03).
   - Every E2 emission node, and every cross-plane contract with both a producer and a consumer, maps to exactly one edge-register row.
   - Each row names transport, consumer class, effect key, position, retention, pressure rule and region.
   - This ADR's rows close the two gaps in this cluster.

## Consequences

- **Good.**
  - The embedding line stays at 20,668 docs/s (≈ 170 GPUs) rather than ≈ 580, and ADR-017's dual-write figure inherits it (58_X1 F8).
  - Every L1i hop is in exactly one budget line, and the restated REQ-G5-04 can be tested against K2's component metrics.
  - The largest acquisition event edge now has an owner, an effect key and a pressure rule.
- **Costs.**
  - About +10 s on L1i p50, and the reserve drops from 70 s to 60 s.
  - D3's near-dup lookup against ≈ 41 TB of NVMe state per copy (ADR-012) is on the L1i critical path. K2 alarms on the select stage's age.
  - A wrongly admitted document costs one embedding before `selection_refine` demotes it (`23_D3` §6).
  - Amended text: `25_E2` §3 (node kind, the new nodes and the edge), D9 (budget mapping), `27_E4` D6 (hop table), §2 (edge register), `23_D3` §6 (verdict generations), `24_E1` D3, `39_G5` §1.3, REQ-G5-04 and the HLD v2 numbers.

## Alternatives considered

- **(b) Embed before admission.** About 70,579 docs/s embedded, ≈ 3.4× the GPU line. It breaks B2's sizing and INV-24's intent, and it inflates the dual-write pool by the same factor (58_X1 F8).
- **(c) Selection only per cut** (`25_E2` §3 as written). Every document waits for a cut before embedding, which adds up to Δ again and couples the GPU stage to the cut cadence.
- **(d) Gate at G5 P1 instead of at G-EMB.** Embedding still runs before admission, so it costs the same as (b) and only hides the waste.
- **For the outlinks edge:**
  - (i) Per-link records partitioned by target vbucket. That is ≈ 3.46×10⁶ records/s, about 50× the feed volume, and it duplicates the `outlinks` column.
  - (ii) C1 as a positional consumer of the docs version log. It has no independent 7-day retention and no partition heartbeat, so a lagging C1 would lean on table-version retention (24 h).
- **For the publish segment:** G5's single-line split hides activation in `bud_l1_publish` and double-books the cut wait (X1-G-37).

## Revisit trigger

Reopen this decision if any of the following happens:
- K2 measures the select hop above 30 s p99, or above 15% of L1i p50, for a week;
- `selection_refine` demotes or evicts more than 1% of newly embedded documents per day, which would mean embedding before refinement wastes GPU;
- C1 intake lag exceeds 24 h, or resyncs past the cursor-root cap happen more than monthly;
- Δ changes enough that the cut wait no longer dominates L1i.
