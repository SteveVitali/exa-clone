# ADR-079: KE serving review gaps (O6): a bounded KE activation gate with a held cut, the in-scope stall ladder and delta budget, ranked-cursor end and loss, pin selection, KE tail budgets and internal hedging, catch-up drains and re-extraction admission, aligned job pins, support-index placement, and the commit-oracle rating

- **Status:** Accepted (G4 ratification, Q-47(17), 2026-12-01; open defaults ruled by Q-46 and Q-47, ADR-080)
- **Date:** 2026-11-30
- **Ticket:** X11
- **Requirement ids:** REQ-X11-01 … REQ-X11-15; amends ADR-025 item 1, ADR-026 item 8, ADR-028 (b) and (c), ADR-030; touches REQ-B3-18, REQ-F5-06, REQ-F5-07, REQ-F5-25, REQ-F2-17, REQ-F2-18, REQ-H2-06, REQ-E4-22; INV-8, INV-11, INV-14, INV-64
- **Spec:** Part III (§III.7.2, §III.7.4, §III.7.5, §III.9, §III.14.2); Part VII (§VII.1.3, §VII.2.3, §VII.2.9, §VII.3.3, §VII.5.3–§VII.5.11); Part VIII (§VIII.5.6, §VIII.5.7.3, §VIII.5.9, §VIII.5.11); Part IX (REQ-H2-06, REQ-H5-23); Part VI (§VI.4.9); Part I (§I.3.9); Appendix H (via X13)

## Context

O4 and O5 left several KE and serving behaviours unstated, and Q-45(g) sent them to the O6 delta round:
- **O5-end-to-end-5:** a read region activates web release `n` only when its KE `t_safe` ≥ `K_n.ts`, with no bound;
- **O5-ke-query-3:** the in-scope stall staleness bound;
- **O5-ke-query-4:** the choice between a timestamp pin and a base pin;
- **O5-ke-query-13:** ranked cursors past 10⁴ ids and after router loss;
- **O5-ke-query-11:** per-class p99 budgets and hedging;
- **O5-ke-data-11:** the RESYNC drain and full re-extraction;
- **O5-ke-query-14:** whether a job may pin its KE cursor at `K_R`;
- **the §VII.1.3 marker:** the support index's placement and price;
- **O5-ke-data-3:** the commit oracle's capacity;
- **the deferred KE worksheet lines.**

No source states any of these for the reference: every KE internal is UNKNOWN. The decisions below are E5 design decisions, with their arithmetic in `docs/design/71_X11_review-gaps-ke-serving.md` (D1–D10).

The unbounded activation gate conflicts with INV-64 (REQ-E4-22: cross-stack consumers never back-pressure their producers). One stalled KE partition could freeze a region's web freshness. Q-44's compat-parity reading favours a degrade path that keeps `entities[]`, which is exact for company, person and publication (`11_B1` D13).

## Decision

1. **Bounded KE activation gate** (amends ADR-026 item 8). A region waits at most `ke_act_wait_s` = 60 s (2 × the L6 p99, equal to Δ and to `bud_l1_reserve`) for `t_safe(join scope)` ≥ `K_n.ts`. It then activates `n` and binds Search's entity joins to one of three cuts:
   - `K_n`;
   - or the held cut `K_held`: the region's newest bound `K` with the same `D` and `K_held.ts ≥ K_floor`;
   - or, at a `D` boundary or once the held cut would fall below `K_floor`, no cut at all: entity payloads are omitted.

   A request never mixes `K` or `D`. CT-075 activation reports carry `ke_gate{waited_s, mode, K_bound}`.
2. **Held-cut disclosure.** Up to the L7 p99 (60 min), held payloads are disclosed by the token, as in FS-24. Past it, Search carries `STALE_CONTENT{scope: entities, ke_cut, age_s}` in both profiles, like `INDEX_FROZEN`. The safety and correctness reason Q-44 requires is INV-8, which needs one disclosure per degradation. Omission carries `PARTIAL_RESULTS{reasons ∋ ke_lag}`. *Drill:* X11-FD-1.
3. **The in-scope stall ladder** (amends ADR-028 (c)). A KE-native plan bound at `t = t_safe(scope)` is served silently while `now − t` ≤ 30 s (the L6 p99). From then until `t` reaches `K_floor` it is served with `coverage.reasons ∋ stale_bind{K_read, age_s}`. Below `K_floor` it fails with `backend_lag`. *Drill:* X11-FD-2.
4. **Repair objective.** A partition whose every replica has stalled is re-seeded (newest base plus log replay) within 30 min. If it stalls again at the same `ts`, the stall is a poison record, which is quarantined for a compensating commit.
5. **Ranked cursors.** A ranked cursor ends at its frozen list (≤ 10⁴ ids). The last page carries `exhaustive = false` and the plan's recall bound. Lists are owned by rendezvous hash of `frozen_list_id` and handed off on a graceful drain. A lost list returns `CURSOR_VERSION_EXPIRED{cursor_state_lost}` and is never recomputed, because candidate operators read their latest index. Routers are soft-state. *Drill:* X11-FD-3.
6. **Pin selection.** The caller declares `traversal_wall_s` or `pin`. A traversal of ≤ 1,800 s gets a timestamp pin; a longer one gets a base pin. When nothing is declared, the D4 class defaults apply: interactive callers and single agent steps take a timestamp pin; Websets search and enrichment, Agent Monitors backfill and exports take a base pin. Page 1 returns `pin_kind`, `base_cut` and `base_age_s`.
7. **KE tail budgets.** A class p99 ≥ fixed costs + Σ over rounds of the per-round p99 (71_X11 D5 table, PROPOSED). Spans decompose latency per round.
8. **Hedging inside the KE only.** Partition RPCs are hedged at the sliding p95, only to replicas with `w ≥ t`, within ≤ 5% per region. Hedging is off under overload, at N−1 with no eligible replica, and for base-pinned reads. One retry (same `(t, position)`) shares the budget. H2 does not hedge or retry KE router calls. With hedging, KP-4's 20 critical-path RPCs are on time 99.0% of the time; without it, 81.8%. *Drill:* X11-FD-4.
9. **Catch-up drain** (amends ADR-025 item 1, "borrowing only from idle classes"). After a replay or `RESYNC_REQUIRED`, the backlog is coalesced by `doc_key` and value-ordered with core types first. It is drained on the 15% reserve plus the lent long-tail share (≈ 45%), never the ≈ 40% core share and never above the cap in any 24 h window. The bound is ≤ 0.67 days of drain per outage day, so ≤ 7 days for outages ≤ 10.5 days. Under the reserve alone, a 9-day outage's core drain would take 24 days.
10. **Re-extraction admission.** An extractor version change is admitted only if its scope drains within 30 days under the reserve (≤ 3.44×10⁹ docs at the design point), or if it runs as a declared campaign that lends the long-tail share. A full re-extraction of ≤ 10¹⁰ docs takes ≈ 87 days under the reserve or ≈ 22 days as a campaign. The old version serves until each bucket's output-complete cut (REQ-F2-17).
11. **`K_floor` and its budget** (amends ADR-028 (b)).
    - **The age alarm** reads `now − min(oldest K_R in the hot binding window, oldest timestamp or job pin)`. The O5-ke-query-6 form is already in §III.9.2; ADR-028 (b)'s text "`now − K_floor > 45 min`" is superseded, because the MVCC term always sits about one window behind `now`.
    - **A fourth floor term:** the minimum `w` over stalled partitions, clipped at `K_ref − MVCC window − ke_stall_tolerance_h` (6 h).
    - **The budget's value:** `ke_delta_budget_bytes` = versions/s × 32 B × (base interval + MVCC window + stall tolerance) × 3,600. That is 172.8 GB per replica at v3 rates, ≈ 32% of the room under the 90% fill cap. The alarm stays at 80% of the budget.
    - **Base cuts** never pass `K_floor`.
12. **Aligned job pins.** A job may bind its KE reads at its web release's `K_R`, a timestamp pin at `K_R.ts` held through `K_floor`'s pin term, while `now − K_R.ts` ≤ the timestamp-pin cap. On expiry it re-binds both stacks together and deduplicates. A global strict mode is a non-goal. *Switch when* a product contract promises cross-stack atomic consistency; even then, aligned pins plus a joint retention budget, never a global transaction (HD-1).
13. **Support-index placement** (amends ADR-030; closes RK-X5-3). The support index is a per-bucket projection co-located under the partition watermark (REQ-F5-19). It sits on node-attached Hyperdisk Balanced (supported by C3 and C4, which read today), provisioned at 0.7 fill with the free 3,000 IOPS / 140 MiB/s baseline per volume. That is ≈ 99.7 TB on ≈ 132,642 GiB, ≈ $10.6k/month list at $0.080 per GiB-month (`65_X6` F3). The IOPS alarm is at 70%.
14. **Commit oracle.** The oracle is rated at 2×10⁵ timestamps/s (`14_B3` N6; 10× under the E4 single-machine figure). Demand is counted per plane: F2 2×10⁴, F3 1.0×10³, F4 5.4×10⁴, promotions ≈ 0, for ≈ 7.5×10⁴ (37.5%). Group commit makes it a function of bucket count, not load. An alarm fires above 50% sustained. Above 70%, the switch order is: lengthen the commit window (100 → 200 ms), then re-rate by benchmark, then an HLC variant (OQ-B3-05). An oracle per bucket range is rejected. REQ-F2-18's denominator is the rating.
15. **Worksheet lines for X13** (DI-205 and new DI-X11-1 … DI-X11-10, listed in 71_X11):
    - partition RPCs per plan class (≈ 54,600/s at peak, replacing 150,000);
    - `ke_cpu_util_peak` ≈ 2.4%;
    - `ke_cost_per_1k_queries` ≈ $0.032 list;
    - retained bases ≤ $16.7k/month worst case;
    - the delta budget;
    - the oracle rows;
    - ER rates (hypothetical);
    - the F5 tunables;
    - `cost_ke_support`;
    - drain and re-extraction lines.

    No KE node or replica count changes.

## Consequences

- Web freshness (L1i) no longer depends on KE liveness beyond 60 s per release, which restores INV-64's intent. The price is that a join-scope stall ages every entity payload in the region, for up to 7 h, disclosed after 60 min.
- One delta budget now has a number, and it pays for all of these: held join cuts, in-scope stalls, aligned job pins and timestamp pins.
- Ranked cursors gain a defined end and loss behaviour. Callers rely on the re-pin and deduplication path they already need for the TTL and for promotion.
- Long traversals read retained bases, which are older (up to one base interval) and have no latency tier. Short ones keep the freshness of base + delta.
- KE RPC load rises by ≤ 5% (hedges), and the KE tail becomes budgetable per class.
- Catch-up drains defer long-tail coverage to protect core-type freshness. Full re-extractions become planned campaigns, not routine.
- The worksheet gains ≈ $27k/month list (the support index plus worst-case bases) and loses a mis-derived 150,000/s RPC line.
- New contract fields are all additive: CT-075 `ke_gate`; CT-072 pin and end-of-list fields and the expiry reason; CT-201 page hints; CT-202 `stale_bind`; CT-048 `STALE_CONTENT` scope.

## Alternatives considered

- **Activation:**
  - the unbounded wait (status quo) freezes L1i on one partition stall;
  - partition-scoped omission adds a 50 ms wait to every touching request and makes `entities[]` flicker (a compat divergence);
  - omitting every payload drops a contract field even when a held cut could serve it;
  - having no gate at all fails every join.
- **In-scope stalls:**
  - no bound breaks INV-8;
  - refusing at the MVCC window turns a 1 h stall into an outage for every plan declaring a common type;
  - fresh-but-partial changes exact populations (INV-22), and is kept as a switch-when opt-in.
- **Ranked cursors:**
  - recompute is not deterministic (candidate operators read their latest index);
  - in-memory replication and a durable spill add mechanism for a rare event, with replication kept as a switch-when;
  - no cap breaks the router memory bound.
- **Pins:** the KE guessing cannot see consumer pace; timestamp-then-base changes the snapshot mid-traversal; base-always ages every short traversal by up to 24 h.
- **Hedging:**
  - retry only leaves KP-4 at 81.8%;
  - H2-level hedging cannot target `w ≥ t` and multiplies load;
  - tied requests double RPCs.
- **Drains:** reserve-only takes 24–60 days for a 9-day outage; suspending fresh extraction breaks L8; lifting the cap breaks G1's ruling.
- **Support index** (list, all regions):
  - an NVMe KE shape costs +$115.0k/month;
  - dedicated NVMe nodes cost $110.5k/month and break co-location;
  - object storage misses KP-1's 25 ms p99;
  - RAM triples the hot set.
- **Oracle:** an oracle per bucket range loses the single commit order; HLC or TrueTime now adds complexity at 37.5% use.
- **Cross-stack view:** a global strict mode is the transaction HD-1 rejects; a base pin cannot align to `K_R`.

## Revisit trigger

- Join-scope holds longer than 60 min occur more than once a quarter. Then add partition-scoped degradation.
- `stale_bind` exceeds 0.1% of KE plans in a week. Then add an opt-in fresh-but-partial mode.
- Crash-caused ranked-cursor expiries exceed 0.1% per week. Then replicate frozen lists.
- Timestamp-pin expiries exceed 1% for any caller class. Then revise that class's default.
- Any class's per-round p99 exceeds its budget for 7 days, or KE RPCs exceed ≈ 5.7×10⁵/s. Then move to tied requests in the partition service.
- A core-type drain exceeds 7 days, or long-tail coverage debt grows for 3 consecutive months.
- The citing share needs more than ≈ 3× the free Hyperdisk IOPS baseline per node, or support reads exceed 2 ms p99 on KP-1 spans.
- Oracle use exceeds 50% sustained.
- The operator rules the compat emission of the stale-entity notice differently (71_X11 Open question 1).

- **Amended by:** ADR-080 (items 11 and 18; Q-47(3), (10)): item 6: until a base reader exists (OQ-496), traversals that would take a base pin are served by a timestamp pin with checkpoint, re-pin and dedup (REQ-I3-06), disclosed by `pin_kind`; item 9's catch-up drain on the lent long-tail share is ratified as written.
