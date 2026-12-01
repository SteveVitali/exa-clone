# 71_X11 — Review gaps in the Knowledge Engine and serving (O6)

**Stream:** X
**Ledger rows covered:** X11 (wave W6, round 2 / O6; rulings Q-44 and Q-45(g))
**Researched:** 2026-11-30
**Author:** X11 row worker (Claude Opus 5.5, fresh context)
**Depends on notes:** `33_F5`, `30_F2`, `31_F3`, `32_F4`, `29_F1`, `27_E4`, `14_B3`, `11_B1`, `62_X5`, `65_X6`; ADR-025, ADR-026, ADR-028, ADR-030; spec Parts I, III, VI, VII, VIII, IX, XIII and Appendices E and H (anchors only, read by grep); review group files `docs/spec_src/_review/g1.md`, `g2.md`, `g3.md`, `g6.md`, `appendices.md`; worksheet v3 (`docs/design/capacity/`)
**Confidence overall:** medium. No source states any of these behaviours for the reference: every Knowledge Engine internal is UNKNOWN, so each answer below is an E5 design decision with rejected alternatives, a bound and a drill or metric. The arithmetic is checked against worksheet v3 lines. The GCP block-storage facts in D8 were read today (E4). Two inputs are labelled hypothetical: the plan-class mix (D10) and the unmerge rate (D9). v0 measurement replaces both.

## Verdict

Every gap that O4 and O5 deferred to O6 in Parts VII–X (outside X10's list) has an answer here. The load-bearing decisions go into ADR-079 (Proposed).

1. **The web activation gate on the KE is bounded (O5-end-to-end-5).** A region waits at most `ke_act_wait_s` = 60 s for its KE `t_safe` to reach `K_n.ts`. After that it activates release `n` anyway, and it binds Search's entity joins to a **held cut**: the newest `K` the region can serve with the same `D`. Entity payloads stay present and grow older. They are disclosed past the L7 p99 (60 min) and omitted with a notice once the shared delta budget runs out (a 6 h stall tolerance). Web L1i never waits on the KE for longer than the L1i reserve, which restores INV-64 at activation.
2. **The in-scope stall ladder (O5-ke-query-3).** A KE-native plan whose bound `t` is up to 30 s old (the L6 p99) is served silently. Up to the floor's hold limit (MVCC window + 6 h = 7 h) it is served with `stale_bind{K_read, age_s}`. Past that it is refused with `backend_lag`. A fully stalled partition is re-seeded within 30 min, or its poison record is quarantined.
3. **Ranked cursors (O5-ke-query-13).** A ranked cursor ends at 10⁴ ids with `exhaustive: false` and its recall bound. The owning router hands its frozen lists off on a graceful drain. A crash returns `CURSOR_VERSION_EXPIRED{cursor_state_lost}`. A lost list is never recomputed, because candidate operators read their latest index.
4. **Pin selection (O5-ke-query-4).** The caller declares the expected wall time of the traversal. If it is ≤ 30 min the cursor gets a timestamp pin, and if it is longer it gets a base pin. Each caller class has a default, and page 1 discloses the pin kind and `base_cut`.
5. **The KE tail (O5-ke-query-11).** Each plan class has a p99 budget per round, built from fixed costs plus rounds × the per-round p99. KE sub-RPCs are hedged inside the KE at the sliding p95, only to replicas with `w ≥ t`, within a ≤ 5% budget. Without hedging, KP-4's critical path of 20 RPCs is on time 81.8% of the time; with hedging it is 99.0%. H2 does not hedge its call to the KE router, so exactly one layer hedges.
6. **KE catch-up (O5-ke-data-11).** Under the 15% reserve alone, the core-type backlog of a 9-day outage takes 24 days to drain (the full backlog takes 60). The drain therefore also borrows the long-tail share, never the core-type share. That gives ≤ 0.67 days of drain per day of outage, so an outage of ≤ 10 days drains in ≤ 7 days. A full re-extraction of ≤ 10¹⁰ docs would take 87 days under the reserve alone, or 22 days as a declared campaign. A version change is therefore admitted only for a scope that drains in ≤ 30 days under the reserve (≤ 3.4×10⁹ docs).
7. **Jobs may pin their KE reads at `K_R` (O5-ke-query-14).** The pin is an aligned timestamp pin, subject to the timestamp-pin cap. On expiry, both stacks are re-pinned together. A global strict mode is a non-goal, with a "switch when".
8. **Support index (marker §VII.1.3).** The support index is co-located per bucket (REQ-F5-19) on node-attached Hyperdisk Balanced, at ≈ $10.6k/month list. The alternatives cost ≈ $115k/month (moving the KE fleet to an NVMe shape) or ≈ $111k/month (dedicated NVMe nodes).
9. **Commit oracle (O5-ke-data-3).** The oracle is rated at 2×10⁵ timestamps/s. Demand is ≈ 7.5×10⁴/s (37.5%), split into F2 10%, F3 0.5% and F4 27%. Group commit makes demand depend on the bucket count, not on load. There is an alarm at 50% of the rating, and the "switch when" is a longer commit window, then a re-rating, and only then an HLC design.
10. **Capacity lines for X13 (O5-ke-data-3, -14; O5-ke-query-5, -8, -9, -10, -12; DI-205).** The partition-RPC line drops from 150,000/s to ≈ 54,600/s at peak (57,400/s with hedges). KE CPU at peak is ≈ 2.4% of the primary vCPUs. A KE query costs ≈ $0.032 per 10³ (list). Retained bases cost ≤ $16.7k/month worst case, and the delta budget is 172.8 GB per replica. Neither the KE node count nor the replica count changes.

The brief's table pairs O5-ke-query-4 with ranked cursors and O5-ke-query-13 with pin selection. Appendix E pairs them the other way round. This note uses the Appendix E ids and answers both questions.

## 0. Inputs and method

- **The gaps were read at their anchors.** For each gap this row read the Appendix E row and the full disposition text in `docs/spec_src/_review/` (the group files hold it; the appendix cuts it). It also read the spec anchors by `grep`/`sed`: §III.5 (lanes), §III.6.5, §III.7–§III.7.5, §III.9, §III.13, §III.14.2, §VI.4.9, §VII.1.3, §VII.2.3, §VII.2.9, §VII.5.2–§VII.5.11, §VIII.5.6–§VIII.5.11, §IX.2 (hedging) and the H5 `entities[]` rows, §I.3.9 (notices), §XIII.8 and §E.4.
- **The sweep (Q-45(g)).** Appendix E has two other `defer` shares in Parts VII–X: O4-separation-7 (hooks, X10), and O5-hybrid-20 and O5-hybrid-21 (X10). It also has the X6/X8 allocation family, which Q-45(a) closed, and O4-separation-6, which Q-44(a) and X12 settle. This row takes two adjacent items that no row owns:
  - GAP-III-1 (DI-205 unapplied), through D10;
  - the ADR-028 (b) alarm wording that O5-ke-query-6's g1 disposition left to the coordinator ("ADR-028 (b) carries the same contradiction and needs an ADR amendment"), through ADR-079 item 11.
- **Compat parity (Q-44).** The only reference-facing contract these decisions touch is `results[].entities[]`. It is exact for company, person and publication (`11_B1` D13; `03_A3` F11). Under Q-44's parity reading, a degrade path that keeps the payload is preferred to one that drops it (D1).
- **Numbers.** Worksheet v3 · price book v2 by line id (`H:`). The new lines are handed to X13 (§Capacity inputs) and are not written to the worksheet here.

## 1. Decisions

### D1 — The KE activation gate: a 60 s wait, then a held cut, then omission; web freshness never freezes (O5-end-to-end-5; GAP-III-5)

**Claim:** A read region waits for its KE at most `ke_act_wait_s` = 60 s per release. It then activates `n` with Search's entity joins bound to a held cut `K_held`, or, when that is impossible, with entity payloads omitted and disclosed. It never holds a release indefinitely, and a request never mixes `K` or `D`.
**Status:** decided (E5; ADR-079 items 1–2)
**Evidence class:** E5 (design), on E5 spec text
**Evidence:**
- §III.7.2 P6 and GAP-III-5: "a region activates `n` only when its KE `t_safe` ≥ `K_n.ts`".
- ADR-026 item 8: "Otherwise every join would start in `backend_lag`". This is the only stated reason for the precondition.
- REQ-E4-22 / INV-64 (§VI.4): "Cross-stack and cross-region consumers never back-pressure their producers … with the FC-1 consumer stopped for 3 days, web L1i is unchanged". The unbounded gate is exactly such back-pressure, from the KE onto web freshness.
- Lanes (§III.5): L6 p99 ≤ 30 s, L7 p99 ≤ 60 min, L1i p99 ≤ 1,800 s. The L1i p50 allocation sums to 300 s, with `H:bud_l1_reserve` = 60 s as the explicit slack (`capacity_output.md`, `bud_l1_sum`, `bud_l1_slack` 0).
- `K_floor` and its single budget: ADR-028 (b), §III.9.2.
- FROZEN mode already serves "its last activated release and KE watermark" (§III.13; ADR-028 (g)).

**Mechanism.**
1. **Why 60 s is enough for normal jitter.** `K_n.ts` is the renderer's `live_complete_through` (§III.7.5), so normally it trails KE commits by the render path's lag (minutes). The region's `t_safe` trails commits by L6 (p99 30 s). The gate therefore bites only when the region's KE is more than about a render lag behind, which is an anomaly, not jitter. `ke_act_wait_s` = 60 s is 2 × the L6 p99 and equal to Δ. It also equals `H:bud_l1_reserve`, so a held activation never consumes more than the L1i slack.
2. **After the wait: the held cut.** The region binds `K_R(region, n)` as follows:
   - `K_n`, if `t_safe(join scope) ≥ K_n.ts`;
   - otherwise `K_held`, the newest `K` already bound in this region (that of `n−1`, carried forward). Two conditions apply: `D(K_held) = D(K_n)`, and `K_held.ts ≥ K_floor`.

   The **join scope** is the partitions of the types H5 joins (the `entities[]` union of the registry, plus the warm tier when it is enabled), as in ADR-026 item 8. Every request binds exactly one `K` (INV-11). CT-065 already carries `K_R` apart from `R`, so the token names the held cut. `K_floor` holds at `K_held` through its "oldest `K_R` in the hot binding window" term, which needs no new mechanism.
3. **Disclosure.** While `now − K_held.ts` ≤ the L7 p99 (3,600 s), the staleness is inside what the lane already promises (FS-24: "Search shows an older entity value than `/contents`", disclosed by the token). Past that, Search carries one `STALE_CONTENT` notice with `details{scope: "entities", ke_cut, age_s}`. It is emitted in both profiles, like `INDEX_FROZEN` (§I.3.9; INV-8). The compat emission is a q-candidate (Open question 1).
4. **Omission.** The region omits entity payloads when one of two things happens:
   - the held cut would fall below `K_floor` (the delta budget of D2 is exhausted: a 6 h stall tolerance past the MVCC window);
   - `D(K_n) ≠ D(K_held)` (a definition change is in flight).

   It then activates `n` with **entity payloads omitted**: no `entities[]` on results, and `PARTIAL_RESULTS` with `details.reasons ∋ ke_lag` in both profiles. This is the "fail loud" of F5-F12. Mixing `D` within a request is never allowed (ADR-028 (a)), so a `D` boundary goes straight to omission.
5. **Recovery.** At the next release whose `K_m.ts ≤ t_safe(join scope)`, the region snaps `K_R` forward. Releases are forward-only, so a region never binds backwards.
6. **The L1i population needs no exclusion reason.** Activation never waits on the KE for longer than 60 s. The hold is attributed, not excluded: CT-075 activation reports gain `ke_gate{waited_s, mode ∈ normal|held|omitted, K_bound}`.

**Options considered:**
- (a) the unbounded wait (status quo);
- (b) a bounded wait, then a held cut (chosen);
- (c) a bounded wait, then partition-scoped omission: bind `K_n`, and joins into a lagging partition wait ≤ 50 ms, then `backend_lag`;
- (d) a bounded wait, then omitting every payload;
- (e) no gate at all: bind `K_n` and let every join fail.

**Why not the others:**
- (a) freezes L1i (and L1i[fresh]) for as long as one KE partition stalls, which breaks INV-64's intent and HD-1's "no global transaction".
- (c) keeps healthy partitions fresh, but every Search touching the stalled partition pays a 50 ms wait, which is 25% of `lite`'s p50 (`H:slo_lite_p50` 200 ms). Results also flicker between with and without `entities[]`, which is a compat divergence (Q-44).
- (d) drops a contract field that the reference returns, for every result, even when a held cut could serve it.
- (e) is (d) with a latency cost added.

**Invariant:** INV-11 (one read set, one `K`, one `D` per request); INV-8 (disclosure past L7 p99; loud omission); INV-64 (no unbounded cross-stack back-pressure); INV-12 (forward-only binding).
**Failure mode:** a long join-scope stall ages every entity payload in the region, not only the stalled partition's. The ageing is bounded by the delta budget (7 h), disclosed past 60 min and alarmed at 45 min (the corrected `K_floor` age alarm, §III.9.2).
*Switch when* join-scope holds longer than 60 min occur more than once a quarter: then add (c) as a per-partition degrade for regions with ≥ 2 KE replicas healthy elsewhere.
**Drill:** **X11-FD-1**, run in us-east4 in three variants:
- (i) stall every replica of one `person` partition for 2 h;
- (ii) throttle the KE log-shipping stream to 10% for 8 h;
- (iii) stall at a `D` boundary during a blue/green migration.

*Pass:*
- L1i p99 is unchanged in the region, and each release's `ke_gate.waited_s` ≤ 60;
- every response binds one `K` and one `D`;
- in (i) and (ii) payloads are present at `K_held`, with the `STALE_CONTENT` notice after 60 min, and in (ii) they are omitted with `PARTIAL_RESULTS{ke_lag}` once the budget is spent;
- in (iii) payloads are omitted with no mixing;
- the 45-min and 80%-budget alarms fire and name the term that holds the floor;
- `K_R` snaps forward at the first eligible release.

**Metric:** `ke_gate_mode` per region and release; `ke_join_cut_age_s` = `now − K_R.ts` per region; `ke_gate_waited_s` histogram.
**Implication for the spec:**
- §III.7.2: the P6 cell and the GAP-III-5 bullet are replaced (REQ-X11-01).
- §III.7.5 gains the held-cut and omission rule (REQ-X11-02).
- §VIII.5.6 item 6 and §VIII.5.7 ("`ke_cut` gates activation on the KE's `t_safe`, so entity joins never start in lag") are reworded.
- §VIII.5.9 gains the X11-FD-1 row, and §VIII.5.11 the metrics.
- §I.3.9's `STALE_CONTENT` row gains `scope: entities`.
- §III.14.2 gains a new FS row.

**Outline delta:** CORRECTS ADR-026 item 8 (the precondition gets a bound and a degrade path); EXTENDS INV-64 to the activation hop.

### D2 — The in-scope stall bound: silent up to 30 s, disclosed up to 7 h, refused beyond; re-seed within 30 min (O5-ke-query-3; GAP-III-6)

**Claim:** A KE-native plan (RM-KF, Contents by entity id, jobs at `t_safe(B_exact)`) whose declared scope contains a stalled partition is treated by the age `a = now − t` of its bound `t = t_safe(scope)`:
- for `a` ≤ the L6 p99 (30 s), it is served normally;
- for 30 s < `a` ≤ `ke_mvcc_window_h + ke_stall_tolerance_h` (1 h + 6 h), it is served with `coverage.reasons ∋ stale_bind{K_read, age_s}`;
- beyond that, it is refused with `backend_lag`. `t` is then below `K_floor`, and the plan never reads unbound.

F5 re-seeds a partition whose every replica has stalled within 30 min of detection, unless the stall is a deterministic apply failure (a poison record), which is quarantined instead.
**Status:** decided (E5; ADR-079 items 3–4)
**Evidence class:** E5
**Evidence:**
- §III.7.4 item 4: "One stalled partition of a type therefore ages every plan that declares that type … no staleness bound is stated after which an in-scope stall must be disclosed or refused (INV-8)".
- §VII.5.9 F5-F4.
- §VII.5.7 DD-2 (the scope is fixed at admission).
- `33_F5` §7.4 ("A replica that falls behind is routed around and fenced"; Spanner's rule) and N9 (the delta rate).
- ADR-028 (b): one `K_floor` budget, with "a second alarm … at 80% of the delta budget".
- §VII.5.11: L6 per region, p99 ≤ 30 s.
- `H:entity_change_fraction_day` = 0.01/day, which bounds what a stale read can miss.

**Mechanism.**
1. **The delta budget gets a value.** ADR-028 (b) names one budget but gives it no number. Define `ke_delta_budget_bytes` per replica = `ke_delta_versions_per_s` × 32 B × (`ke_base_interval_h` + `ke_mvcc_window_h` + `ke_stall_tolerance_h`) × 3,600. At v3 rates the inputs are:
   - **The version rate.** `33_F5` N9's 5×10⁴/s is scaled by `H:ke_claim_versions_per_s` 31,585 ÷ `29_F1`'s 2.0×10⁴ = ×1.58, giving ≈ 7.9×10⁴ versions/s.
   - **The worst case.** Every version is a distinct key, and the window is 12 + 1 + 6 h.

   That gives **172.8 GB per replica ≈ 19.2 GB per node**, which is 32% of the 542 GB that sits under the 90% fill cap (9 × 1,408 GiB × 0.7 × 0.9 − 8.03 TB). The fine-grained delta alone is 9.1 GB per replica-hour (N9 said 5.8 at v1).
2. **`K_floor` gains a stalled-partition term, clipped.** `K_floor = min(K_ref − window, oldest K_R in the hot binding window, oldest timestamp or job pin, max(min over stalled partitions of w, K_ref − window − ke_stall_tolerance_h))`.
   - The new fourth term keeps a stalled type readable for KE-native plans for as long as the budget allows. That is the same 7 h that D1 gives Search's held cut, so one budget pays for both (ADR-028 (b)).
   - **Base cuts.** A base cut never passes `K_floor`: while the floor is held, promotion cuts at `min(planned cut, K_floor)`. A held floor therefore delays the base cadence rather than breaking reads at `t`.
3. **Disclosure.** The `stale_bind` reason is additive to CT-202's `coverage.reasons` (an internal contract). Agent and Websets steps record it in their step log (INV-5), and Contents by entity id maps it to `STALE_CONTENT` (D1, item 3).
4. **Repair objective.** A partition is small: 8.03 TB ÷ (9 nodes × ≈ 300 buckets) ≈ 3 GB. Re-seeding a replica from the newest base plus log replay is therefore minutes of work, and the 30-min objective leaves a 6.5 h margin to the refusal point. If the re-seeded replica stalls at the same `ts`, the stall is a poison record. F5 then quarantines that record's transaction for a compensating commit (logical rollback, §III.7.4 item 7) and pages, so the plan refuses rather than reading past it.

**Options considered:**
- (a) serve older-but-consistent with no bound (status quo);
- (b) the ladder (chosen);
- (c) refuse at the MVCC window (1 h);
- (d) a fresh-but-partial plan: drop the stalled partitions from the scope at admission and return `exhaustive = false`;
- (e) per-hop sub-scopes.

**Why not the others:**
- (a) breaks INV-8: staleness goes undisclosed.
- (c) turns a 1 h stall of one partition into an outage for every plan that declares a common type. The harm of a stale read is small: about 1% of entities change per day, so a 7 h-old view misses ≈ 0.3% of revisions.
- (d) silently changes the population of exact counts and lists, which callers rely on (INV-22).
- (e) adds scope negotiation to the IR for an event the repair objective should keep rare.

*Switch when* in-scope `stale_bind` responses exceed 0.1% of KE plans in a week: then add (d) as an opt-in `limits.prefer_fresh_partial` for non-exhaustive plans.
**Invariant:** INV-8, INV-11, INV-22 (exhaustive means over the known entities at `K`); INV-3.
**Failure mode:** a poison record on a hot type refuses every plan declaring that type after 7 h. That is loud by design, and the quarantine path ends it.
**Drill:** **X11-FD-2.** Stall every replica of one `company` partition, by (i) a stopped applier (re-seed pass ≤ 30 min) and (ii) a poison record (quarantine pass). *Pass:* `stale_bind` from 30 s onward, the refusal past 7 h in (ii) if quarantine is withheld, and never a mixed read.
**Metric:** `ke_stale_bind_rate` per type; `ke_partition_stall_s`; `ke_reseed_duration_s`; `ke_delta_bytes` against `ke_delta_budget_bytes`.
**Implication for the spec:**
- §III.7.4 item 4: GAP-III-6 is replaced (REQ-X11-03).
- REQ-F5-07 gains a sub-bullet with the fourth `K_floor` term (REQ-X11-15).
- §III.9.2's `K_floor` formula, §VII.5.5 and `33_F5` §7.4 gain the fourth term.
- The §VII.5.9 F5-F4 row gains the ladder, with X11-FD-2 added.
- §III.14.2 FS-25 becomes "bound: D2 ladder" (REQ-X11-04 adds the repair objective).

**Outline delta:** EXTENDS ADR-028 (b) (a value for the budget, a fourth floor term) and ADR-028 (c) (the in-scope bound).

### D3 — Ranked cursors past 10⁴ ids and after router loss (O5-ke-query-13)

**Claim:** A ranked enumeration ends at its frozen list (≤ `ke_cursor_frozen_max` = 10⁴ validated ids):
- **The last page.** It carries `hasMore = false`, `exhaustive = false` and the plan's `recall_bound`, plus `truncated_at = 10⁴` when candidates remained.
- **Routing.** The frozen list lives on one owner router, chosen by rendezvous hashing of `frozen_list_id` over the region's live routers. The id is carried in the cursor token, and a page request that lands elsewhere is forwarded to the owner.
- **Router loss.** On a graceful drain the owner hands its lists to their next-ranked router. On a crash the page returns `CURSOR_VERSION_EXPIRED{reason: cursor_state_lost}`.
- **No recompute.** A lost list is never silently recomputed.
- **Naming.** Routers are called soft-state.

**Status:** decided (E5; ADR-079 item 5)
**Evidence class:** E5
**Evidence:**
- `33_F5` §7.8: "Ranked candidate enumerations freeze the first ≤ 10⁴ validated ids in the router's cursor store at page 1 (DI-130), with an idle TTL of 15 min".
- `33_F5` N17: 160 KB per cursor, ≈ 6.4 GB per region.
- §III.7.4 item 4: "candidate-recall operators read their latest index and every candidate is validated at `t`".
- §III.9.1 CT-072: "recall-bounded plans disclose the bound"; "an explicit `continueAtLatest` re-issues at the current version, flagged".
- `33_F5` §7.8: "I3 re-pins and deduplicates on entity id".

**Why recomputation is not deterministic.** O5 proposed recomputing the list "deterministically at the pinned K". Exact operators read MVCC state at `t`, but candidate operators (`Similar`, `TextSearch`) read their *latest* index and only validate at `t`. A recomputation after the index has moved can therefore return a different top-10⁴. Resuming at the old position would then skip or repeat items, which breaks INV-14. That rules recomputation out.
**Options considered:**
- (a) end at 10⁴ and expire on a crash (chosen);
- (b) recompute on loss;
- (c) two in-memory copies (owner plus successor) at page 1;
- (d) spill the frozen list to a regional durable store;
- (e) no cap: freeze the whole candidate set.

**Why not the others:**
- (b) breaks INV-14 (above).
- (c) and (d) add a write path and a replica protocol for a rare event. Callers already need re-pin and deduplication for the TTL and for promotion (§VII.5.9 F5-F5), so a crash adds no new recovery path.
- (e) breaks N17's memory bound (10⁵ candidates would be 1.6 MB per cursor).

Lists longer than 10⁴ belong in an exact keyset enumeration, which has no cap (DD-4). *Switch when* crash-caused expiries exceed 0.1% of ranked cursors in a week: then adopt (c). Its cost is ≈ +6.4 GB of router RAM per region.
**Invariant:** INV-14 (no duplicates; for ranked plans, a disclosed recall bound); INV-8.
**Failure mode:** a router crash forces a re-pin for the jobs it held. Each job deduplicates by `entity_id` and may show a recall gap that the recall bound discloses.
**Drill:** **X11-FD-3.** Kill the owner router at page 3 of a 10⁴-id ranked cursor, and drain a second router gracefully. *Pass:* the drained router's cursors continue with no duplicate. The killed router's cursors return `CURSOR_VERSION_EXPIRED{cursor_state_lost}`, and the I3 re-pin delivers no duplicate `entity_id`.
**Metric:** `ke_cursor_expired{reason ∈ ttl, promotion, cursor_state_lost, cap}`; `ke_ranked_truncated_rate`.
**Implication for the spec:** REQ-F5-25 gains a sub-bullet (REQ-X11-05). §VII.5.5 Routers: "soft-state … ownership by rendezvous hash; hand-off on drain". The CT-072 "past validity" cell gains the reason enum.
**Outline delta:** EXTENDS `33_F5` D10.

### D4 — Timestamp pin or base pin: the caller declares the expected wall time; ≤ 30 min takes a timestamp pin (O5-ke-query-4; GAP-III-7)

**Claim:** At cursor open the caller declares `traversal_wall_s` (expected wall time, including its own per-page work), or an explicit `pin ∈ {timestamp, base}`. The KE router chooses a timestamp pin when `traversal_wall_s` ≤ 1,800 s (half the MVCC window), and a base pin otherwise. It records the choice, and page 1 returns `pin_kind` and, for a base pin, `base_cut` and `base_age_s`.
**Status:** decided (E5; ADR-079 item 6)
**Evidence class:** E5
**Evidence:**
- §III.9.1 CT-072: "pages of ≤ 1,000 items at the KP-5 target, p50 ≤ 150 ms and p99 ≤ 1,000 ms; idle TTL 15 min; hard cap ≤ the MVCC window for timestamp pins, ≤ base retention for base pins".
- `33_F5` §7.8: a base pin reads `base_cut` "from the colder path … with no latency guarantee".
- §III.6.5 RM-KP.
- §VII.5.7 DD-4.

**Why the caller decides and the threshold is 30 min.** Only the caller knows its own pace. A pure fetch of 10⁶ items takes ≈ 1,000 pages × 1 s (KP-5 p99) ≈ 17 min serial, which fits a timestamp pin. A Websets job that verifies each item with an LLM, at the same size, runs for hours. The threshold is half the 1 h hard cap, which leaves one 15-min idle TTL plus margin before expiry.
**Defaults by caller class (when nothing is declared):**

| Caller | Default | Why |
|---|---|---|
| Search listings, Answer, Contents listing re-fetch | timestamp | one request |
| Agent list-building inside one run step | timestamp | a step is minutes |
| Websets search and enrichment (I3), Agent Monitors backfill | base | hours-long and paced by enrichment; staleness up to one base interval (6–24 h) is disclosed |
| Exports and other long-running jobs | base | — |

**Options considered:**
- (a) the KE guesses from `N_est`;
- (b) the caller declares, with class defaults (chosen);
- (c) always timestamp, then base on expiry;
- (d) always base.

**Why not the others:**
- (a) cannot see the consumer's pace.
- (c) changes the snapshot mid-traversal. Items new since `base_cut` that sort after the cursor would be missed, so it is not a clean no-skip fallback.
- (d) gives every short traversal state up to 24 h old, and no latency tier.

**Invariant:** INV-14, INV-8 (pin age disclosed).
**Failure mode:** a caller under-declares and its timestamp pin expires. It then gets `CURSOR_VERSION_EXPIRED` (never a silent re-bind) and re-opens with a base pin, deduplicating by `entity_id`.
**Metric:** `ke_cursor_pin_kind` mix; expiries of timestamp pins by caller class (alarm if > 1% for a class, which means its default is wrong).
**Implication for the spec:**
- The CT-072 validity cell's GAP-III-7 is replaced (REQ-X11-06).
- The CT-201 `output.page` gains `pin?` and `traversal_wall_s?`.
- The §III.6.5 RM-KP row already discloses the base pin's staleness and missing latency tier (g1 applied); it gains `base_age_s`.

**Outline delta:** EXTENDS `33_F5` D10.

### D5 — KE tail budget per plan class, and hedging inside the KE only (O5-ke-query-11)

**Claim:** Each KE plan class meets its p99 by a conservative per-round budget: class p99 ≥ fixed costs + Σ over rounds of the per-round p99. KE partition RPCs are hedged at the sliding p95 of (partition group, op class), only to a replica with `w ≥ t`, within a ≤ 5% token budget per region. Hedging switches off under overload or when no second eligible replica exists, and base-pinned (colder path) reads are never hedged. A failed RPC is retried once on another replica with the same `(t, position)` (REQ-F5-06), drawing from the same budget. H2 does not hedge or retry its call to the KE router.
**Status:** decided (E5; ADR-079 items 7–8)
**Evidence class:** E5, on the H2 tail model (CL-536)
**Evidence:**
- `33_F5` §2.3 (class targets and rounds) and N11 (0.99ⁿ).
- REQ-F5-20 (≤ 4 partition servers per type scan).
- N12–N14 (leaf operations ≤ 0.3–3 ms; 10⁴ sampling lookups ≈ 1 ms; validation ≈ 0.4 ms CPU).
- §IX.2.7 DD-1's model: a hedged RPC misses only if the original is late (q = 0.01) **and** the hedge is, with r = 0.05 at a p95 hedge.
- REQ-H2-07 (≤ `hedge_extra_frac`, off under overload).
- §IX.2.8: "Mesh-level hedging and retries … never; one retrying layer".

**Budget table** (PROPOSED; server-side, router ingress to response). Rounds include a measurement round where measure-first applies (DD-3). *m* is the number of partition RPCs on the critical path.

| Class | p99 target | rounds | m | fixed costs (plan, sample, validate, merge, serialise) | per-round p99 budget | P(all m within their own p99): unhedged → hedged |
|---|---|---|---|---|---|---|
| KP-1 point (`Ids`; exact `Resolve` = alias + partition) | 25 ms | 1–2 | 2 | ≤ 3 ms | ≤ 11 ms | 98.0% → 99.9% |
| KP-2 predicate set | 80 ms | 3 (measure, resolve, scan) | 9 | ≤ 5 ms | ≤ 25 ms | 91.4% → 99.55% |
| KP-3 predicates + `Similar` | 150 ms | 3 | 12 | ≤ 5 ms | ≤ 48 ms | 88.6% → 99.4% |
| KP-4 multi-hop | 400 ms | ≤ 5 (measure + ≤ 4) | 20 | ≤ 10 ms (plan ≤ 1, ≤ 2 re-plans, sample ≤ 1, validate) | ≤ 78 ms | 81.8% → 99.0% |
| KP-5 enumeration page | 1,000 ms | ≤ 2 | 8 | ≤ 50 ms (merge and deny re-check of 1,000 items) | ≤ 475 ms | 92.3% → 99.6% |
| KP-6 aggregate | 300 ms | 1 | 9 | ≤ 10 ms | ≤ 290 ms | 91.4% → 99.55% |

Read the last column as follows: only with hedging does every class's critical path stay ≥ 99% on time. Without it, KP-4 sees 18% of plans with at least one RPC past its own p99, and the 400 ms target would need each RPC's p99.95 instead of its p99.

**Why one hedging layer, and that layer the KE.** Only the KE router knows which replicas satisfy `w ≥ t`; H2 sees one router endpoint. Hedging at both layers multiplies load, and §IX.2.8 rejects that. The cost is ≤ 5% of KE RPCs, already counted in the D10 RPC line (DI-321).
**Options considered:**
- (a) retry only (status quo);
- (b) budgeted p95 hedging inside the KE (chosen);
- (c) H2 hedges the router call;
- (d) tied requests to two replicas.

**Why not the others:**
- (a) leaves KP-4 at 81.8%.
- (c) cannot target a `w ≥ t` replica, and it doubles the planning work.
- (d) doubles RPCs.

*Switch when* KE RPCs exceed ≈ 10× today's (≈ 5.7×10⁵/s): then tied requests inside the partition service, as §IX.2.7 DD-1 plans for the web tier.
**Invariant:** INV-11 (a hedge reads the same `(t, position)`); INV-110 and INV-113 analogues (bounded amplification: ≤ 1 hedge plus ≤ 1 retry per RPC).
**Failure mode:** under N−1 in us-east4 (2 replicas, so 1 left), no hedge target exists. The class p99 then degrades and is disclosed through the per-class SLI, never by binding an older `t`.
**Drill:** **X11-FD-4.** Add +50 ms to one replica of each KP-4 type group. *Pass:* KP-4 p99 ≤ 400 ms, a hedge ratio ≤ 5%, and no hedge to a replica with `w < t`.
**Metric:** per-class p99 decomposed by round (span attributes); hedge and win rate per partition group.
**Implication for the spec:**
- §VII.5.3's plan-class row gains the budget table (REQ-X11-07).
- REQ-F5-06 gains the hedging sub-bullet (REQ-X11-08).
- REQ-H2-06 gains a scope sub-bullet: "KE router calls are not hedged by H2".

**Outline delta:** EXTENDS `33_F5` §2.3 and REQ-F5-06.

### D6 — KE catch-up: the drain after `RESYNC_REQUIRED` and full re-extraction (O5-ke-data-11; E4-FD-3 GAP)

**Claim:** After a replay or a `RESYNC_REQUIRED` resync, F2 coalesces the backlog by `doc_key` (newest generation only) and orders it by value: core types first, then stale slots by value × staleness. Model extraction of the backlog draws on the 15% reserve plus the 45% demand-driven/long-tail share, which is lent for the drain. The ≈ 40% core-type share for fresh content is never lent, and the cap holds over every 24 h window (REQ-F2-01).
- **The bound.** The core-type backlog drains in ≤ 0.67 days per day of outage, so ≤ 7 days for any outage ≤ 10.5 days. A 9-day outage (E4-FD-3) drains in ≈ 6 days. The rest of the backlog becomes coverage debt.
- **Under the reserve alone,** the same core drain would take 2.7 days per outage day (24 days for 9), and the full backlog 6.7 days per outage day (60 days).
- **Full re-extraction** (every `claim_id` changes, because it hashes the extractor digest) of the model-extracted population P ≤ 10¹⁰ docs takes ≈ 87 days under the reserve, ≈ 22 days as a declared campaign that lends the long-tail share, and ≈ 13 days on the whole cap. So an extractor version change is admitted only for a scope that drains within 30 days under the reserve (≤ 3.4×10⁹ docs at the design point), or as a declared campaign. The old version serves until each bucket's output-complete cut (REQ-F2-17), so a long rollout costs freshness of the new model's gains, never correctness.

**Status:** decided (E5; ADR-079 items 9–10)
**Evidence class:** E5 on worksheet v3
**Evidence:**
- `H:ke_docs_per_day` 7.64×10⁸ (the cap) and `H:ke_eligible_per_day` 6.10×10⁹ (§VII.2.3).
- `30_F2` D2 and ADR-025 item 1: core ≈ 40%, reserve 15%, ≈ 45% demand-driven and long tail; "borrowing only from idle classes".
- REQ-E4-04: FC-1 retained 7 days.
- `27_E4` D8: "An FC-1 resync reads ≈ 1.75×10¹¹ rows … ≈ 23 min of I/O … F2's apply cost dominates, not transport".
- INV-24: no model work on unchanged content.
- REQ-F2-17.
- G1's cap is ≤ 10% of docs (Q-38), so P ≤ `H:served_docs` 10¹¹ × 0.10 = 10¹⁰. This is an upper bound; F2 reports the measured P.

**Arithmetic.** Let D be the outage in days, and take the worst case with no coalescing.
- **Backlogs.** The core backlog is D × 0.40 × 7.64×10⁸ = D × 3.06×10⁸ docs. The full backlog is D × 7.64×10⁸.
- **Drain rates.** The reserve alone gives 1.15×10⁸/day. Reserve plus the lent long-tail share gives 0.60 × 7.64×10⁸ = 4.58×10⁸/day.
- **Core drain days.** D × 0.40/0.60 = 0.67 D, or 0.40/0.15 = 2.67 D under the reserve alone.
- **Re-extraction.** 10¹⁰ ÷ 1.15×10⁸ = 87.3 days; ÷ 4.58×10⁸ = 21.8 days; ÷ 7.64×10⁸ = 13.1 days.
- **Scope bound.** 1.15×10⁸ × 30 = 3.44×10⁹ docs.
- **CPU.** CPU extractors (identifiers, markup, wrappers) are not under the GPU cap. They run over the coalesced changed set on the CPU fleet's Spot surge, which X13 sizes (DI-X11-10).

**Options considered:**
- (a) drain everything under the reserve;
- (b) a value-ordered drain on the reserve plus the lent long-tail share, with the rest becoming coverage debt (chosen);
- (c) suspend fresh extraction until the drain ends;
- (d) a temporary cap lift.

**Why not the others:**
- (a) takes 60 days for a 9-day outage.
- (c) breaks L8 for new content: CPU p99 ≤ 10 min, priority LLM p99 ≤ 30 min.
- (d) breaks G1's ruled cap (Q-38).

Lending the long-tail share defers coverage debt that is, by definition, the least valuable work (`30_F2` D2: "the long tail absorbs the squeeze first").
**Invariant:** INV-6 (every model call is reserved against an owner); INV-24; INV-4 and INV-16 (the resync snapshot already excludes removals); INV-3 (the version switch at an output-complete cut).
**Failure mode:** two outages close together. The second drain queues behind the first under the same value order, and the coverage-debt metric shows the deficit.
**Drill:** E4-FD-3 and F2-F11 gain a bound: after a 9-day F2 outage, core types are current ≤ 7 days after the resync starts. F2-F9 gains the admission check: a version change whose scope exceeds 3.4×10⁹ docs without a declared campaign is refused by the budget ledger.
**Metric:** `ke_drain_backlog_docs{core, other}`; `ke_drain_eta_days`; `extract_reserve_use`; `ke_coverage_debt_docs`.
**Implication for the spec:**
- §VII.2.3 gains a drain row (REQ-X11-09).
- REQ-F2-17 gains the admission sub-bullet (REQ-X11-10).
- The F2-F9 and F2-F11 rows (§VII.2.9) gain their bounds.
- The §VI.4.9 E4-FD-3 GAP is replaced by "drain ≤ 7 days for outages ≤ 10 days (§VII.2.3)".

**Outline delta:** CORRECTS ADR-025 item 1 ("borrowing only from idle classes" gains a declared catch-up exception for the long-tail share); EXTENDS `30_F2` D2.

### D7 — A job may pin its KE reads at its release's `K_R`; a global strict mode is a non-goal (O5-ke-query-14)

**Claim:** A job that needs one cross-stack view may bind its KE reads with `bind: at(K_R)` of the web release `R` it bound. This is an **aligned pin**: a timestamp pin at `K_R.ts` with `D = K_R.D`.
- **Conditions.** It is allowed only while `now − K_R.ts` ≤ the timestamp-pin hard cap (the MVCC window), and the KE cursor is held through `K_floor`'s pin term.
- **Expiry.** On `CURSOR_VERSION_EXPIRED` the job re-binds both stacks together: a new `R` and that release's `K_R`. It deduplicates by `doc_key` and `entity_id`, and never re-pins one stack alone.
- **Default.** Jobs keep `t_safe(B_exact)` at admission (D5 of `33_F5`), because most do not need agreement with web `entities[]`.
- **Non-goal.** A global strict mode (one transaction or cut across the web index and the KE) is a non-goal.

**Status:** decided (E5; ADR-079 item 12)
**Evidence class:** E5
**Evidence:**
- §III.7.5: each release records `ke_cut`.
- ADR-028 (b): "oldest live timestamp-pinned cursor or job pin" is already a `K_floor` term.
- §III.7 lead: "cross-stack linkage is a versioned feed (§III.8), never a global transaction" (HD-1).
- §III.6.5 RM-J: "snapshot consistency across a Webset in processing" is not guaranteed.
- A6 open question 1, as cited by O5-ke-query-14.

**The cost.** `K_R` already trails `now` by the render lag (L7 p50 ≤ 10 min, p99 ≤ 60 min). An aligned pin therefore starts part-aged, and at the p50 it leaves ≈ 50 min of traversal. Jobs that need longer use repeated aligned re-binds, not base pins: a base pin's `base_cut` is not any release's `K_R`.
**Options considered:**
- (a) forbid cross-stack pins;
- (b) aligned pins (chosen);
- (c) a global strict mode;
- (d) a base pin chosen near `K_R`.

**Why not the others:**
- (a) leaves Websets unable to make its KE criteria agree with the `entities[]` it shows.
- (c) is the global transaction HD-1 rejects.
- (d) does not align, because bases are cut every 6–24 h.

*Switch when* a product contract promises cross-stack atomic consistency (for example a paid consistent-snapshot SKU): even then, build it as aligned pins plus a joint retention budget, never a cross-stack transaction.
**Invariant:** INV-11 (one `K` per plan); INV-14; HD-1.
**Failure mode:** aligned pins held near the cap push `K_floor` down. The pin term is already budgeted (ADR-028 (b)), and the 45-min alarm names "job pin" as the holding term.
**Metric:** `ke_aligned_pin_age_s`; expiries of aligned pins.
**Implication for the spec:** §III.7.5 gains one paragraph (REQ-X11-11).
**Outline delta:** EXTENDS ADR-028 (b) (aligned pins as a named job-pin use).

### D8 — The support index lives on node-attached Hyperdisk Balanced, co-located per bucket, at ≈ $10.6k/month list (marker §VII.1.3; `62_X5` §1.3)

**Claim:** The NVMe support index (statement → top cited supports; 40 B per cited support; `H:ke_support_index_bytes` = 24.0 TB per replica) is stored on a Hyperdisk Balanced volume attached to each KE node. It is co-located with the node's buckets under their partition watermarks (REQ-F5-19), and provisioned at `node_ssd_usable` 0.7 fill.
- **Volume per node.** A hot node holds 24 TB × (1 − `H:ke_warm_share` 0.423) ÷ 9 ≈ 1.54 TB of index, on a ≈ 2,047 GiB volume. A warm (product) node holds 24 TB × 0.423 ≈ 10.2 TB, on a ≈ 13,507 GiB volume.
- **Total and price.** 99.7 TB of index on 132,642 GiB provisioned × $0.080 per GiB-month ≈ **$10.6k/month list**.
- **IOPS.** IOPS are provisioned at the free 3,000 baseline per volume, with an alarm at 70% use.

**Status:** decided (E5 placement on E4 facts; ADR-079 item 13)
**Evidence class:** E4 (GCP storage facts), E5 (placement)
**Evidence:**
- `29_F1` §0 and D-sizes (statement → top cited supports, ≈ 24 TB per replica; "citations come from the NVMe support index and the warm tables").
- `62_X5` §1.3 ("no ruled placement and no price"; "≈ 2 NVMe nodes per replica if placed on its own nodes").
- REQ-F5-19 (projections co-located per entity bucket, including the support index).
- `65_X6` F3 (VERIFIED, S-X6-07): "Hyperdisk Balanced $0.080 [per GiB-month], plus IOPS and throughput above the 3,000 IOPS / 140 MBps baseline".
- Fetched today: `https://docs.cloud.google.com/compute/docs/general-purpose-machines`:
  - C3: "C3 VMs support only the NVMe disk interface and can use the following block storage types", which include Hyperdisk Balanced;
  - every c3-highmem shape lists Local SSD as "Not supported" ("`c3-highmem-176` | 176 | 1408 | Not supported"), so no `-lssd` variant exists for the KE's RAM node;
  - C4: Hyperdisk Balanced supported, and "C4 doesn't support Persistent Disk".
- Fetched today: `https://docs.cloud.google.com/compute/docs/disks/hd-types/hyperdisk-balanced`:
  - "The first 3,000 IOPS and 140 MiB/s of throughput that you provision for a volume are free";
  - "up to 160,000 IOPS and 2,400 MiB/s … for a single Hyperdisk Balanced volume";
  - `c3-*-176` per-VM limits of 160,000 IOPS and 10,000 MiB/s (a wildcard row, read as covering c3-highmem-176);
  - "Hyperdisk Balanced is designed for sub-millisecond latencies".
- `https://cloud.google.com/compute/disks-image-pricing` was **INACCESSIBLE** today: a JavaScript shell with 78 characters of text. The capacity price therefore rests on `65_X6` F3, and the per-IOPS price above baseline was not read.

**Retrieved:** 2026-11-30T21:31:19Z (general-purpose machines, both passes); 2026-11-30T21:31:38Z (Hyperdisk Balanced); 2026-11-30T21:30:37Z (disk pricing, INACCESSIBLE)
**IOPS check.** At peak, 12,500 KE queries/s with 85% in the primary region over 27 nodes:
- if 20% of queries cite ≤ 10 statements, that is ≈ 790 reads/s per node;
- if every query does, ≈ 3,935/s.

The free baseline therefore covers a citing share up to ≈ 76%. Past 60% (the alarm), X13 reads the per-IOPS price and adds a provisioned-IOPS line. A cited KP-1 adds one sub-millisecond read batch inside its partition RPC (D5 budget ≤ 11 ms).
**Options considered (list, all regions):**
- (a) move the KE fleet to c4-highmem-192-lssd: +$115.0k/month (45 × ($15.14 − $11.64) × 730), with fill falling to 79.8%;
- (b) dedicated NVMe nodes, 2 per replica × 5: $110.5k/month;
- (c) Hyperdisk Balanced per node (chosen): ≈ $10.6k/month;
- (d) object storage with a node cache: ≈ $2k/month;
- (e) store the support index in RAM.

**Why not the others:**
- (a) and (b) cost ≈ 10× more. (b) also breaks co-location: a separate service with its own watermark adds a hop and a `t_safe` term.
- (d) puts tens-of-ms object reads on KP-1's 25 ms p99.
- (e) triples the hot set (24 TB vs 8.03 TB).

*Switch when* the measured citing share × statements per cited query needs more than ≈ 3× the free baseline per node, or Hyperdisk latency p99 exceeds 2 ms on KP-1 spans: then re-price (a) against provisioned IOPS.
**Invariant:** REQ-F5-19 co-location (one watermark per partition-replica covers the support projection); INV-4 (returned citations are re-checked, REQ-F5-26); the projection is rebuildable from tables.
**Failure mode:**
- A volume or zone failure loses one replica's support projection. That replica serves exact plans without citations and is disclosed (`ke_partial` on the citation field), while it rebuilds from tables or a replacement node in the zone takes the volume. Re-attachment was not verified in this row.
- Citing plans route to other replicas meanwhile.

**Metric:** support-read latency p99 per node; IOPS use against provisioned; citing share of KE queries.
**Implication for the spec:**
- The §VII.1.3 GAP marker is replaced (REQ-X11-12).
- The §VII.1.3 row reads "node-attached block storage (Hyperdisk Balanced class), co-located".
- Appendix H gains `cost_ke_support` (X13).

**Outline delta:** EXTENDS ADR-030 (a placement and price for the support projection).

### D9 — The commit oracle: a rating, demand per plane, headroom and a "switch when" (O5-ke-data-3)

**Claim:** The batched commit-timestamp oracle is rated at `ke_oracle_rating_ts_s` = 2×10⁵ timestamps/s. Design-point demand is ≈ 7.5×10⁴/s (37.5%):
- **F2** ≈ 2×10⁴ (10%). Assertion-set group commits are blind writes, one timestamp each, at ≈ 2,000 source buckets × 10 per second.
- **F3** ≈ 1.0×10³ (0.5%). Attaches are group-committed per mention bucket. Structural decisions add ≈ 2.5/s × 2 timestamps (2PC).
- **F4** ≈ 5.4×10⁴ (27%). Write-if-changed group commits run per entity bucket (≈ 2,700 per replica: ≈ 300 per node × 9) × 10 per second × 2 timestamps (OCC on the slot inputs).
- **Promotions** ≈ 0. A bulk load is one activation commit.

Because group commit is time-bounded (≤ 100 ms), demand is bucket count × 10/s and does not follow load peaks. Peak ≈ mean.
- **Alarm.** Sustained demand above 50% of the rating.
- **Switch when** demand stays above 70%: first lengthen the group-commit window from 100 to 200 ms, which halves demand. The L6 p50 path is ≈ 1.9 s against a 5 s target (`33_F5` §2.2), so there is room. Next, re-rate the oracle by benchmark, since Percolator's E4 single-machine figure is 10× our rating. Only after that, an HLC variant (OQ-B3-05).

An oracle per bucket range is rejected: it breaks the single commit order that `t_safe` and atomic multi-partition transactions need.
**Status:** decided (E5; ADR-079 item 14)
**Evidence class:** E5; E4 via `14_B3` N6 (Percolator ≈ 2×10⁶ ts/s from one machine)
**Evidence:**
- `14_B3` N6: "An oracle at 2 timestamps per transaction needs ≈ 2×10⁵ ts/s. Percolator served ≈ 2×10⁶ ts/s from one machine".
- `30_F2` D6 step 6: "≈ 5×10⁴ sets/s and ≈ 2,000 buckets, that is ≈ 2×10⁴ timestamps/s, 10% of the oracle".
- `31_F3`: "Attaches ≈ 7×10³/s, group-committed per mention bucket (≤ 100 ms), give ≤ 10³ transactions/s, i.e. ≤ 0.5% of the oracle"; "Structural decisions ≈ 2.5/s, each a 2–3-participant 2PC".
- `32_F4` [W]: "write if changed … in ONE KE tx at ts_c (group commit per bucket ≤ 100 ms; OCC on slot input versions)"; §1 numbers: ≈ 2.7×10⁴ support-set statement versions/s plus ≈ 3×10³/s F4-only.
- §VII.5.5: "bin-packed at ≈ 300 buckets per node".

**A conflict, recorded.** `30_F2` N13 and `33_F5` N10 call 2×10⁵ the oracle's *capacity*. `14_B3` N6 derived it as the *needed* rate at 10⁵ transactions/s. This note adopts 2×10⁵ as the **rating**, which is conservative (10× under the E4 ceiling), and counts demand bottom-up per plane. REQ-F2-18's "≤ 20% of the oracle" then has a denominator, and F2 sits at 10%.
**Options considered:**
- (a) one batched oracle in the home region (chosen);
- (b) an oracle per bucket range;
- (c) HLC now;
- (d) TrueTime-style bounded clocks.

**Why not the others:**
- (b) loses the total order.
- (c) and (d) are complexity for a 2.7× headroom we do not need. One write region holds (HD-10).

**Invariant:** INV-11, INV-13 (one order; apply in `ts` order).
**Failure mode:** losing the oracle is a home-region event, covered by FROZEN mode (ADR-028 (g)). Its high-water mark lives in the 5-voter etcd cluster (§VII.5).
**Metric:** `ke_oracle_ts_per_s{plane}`; utilisation against the rating; batch latency (REQ-F2-18's acceptance).
**Implication for the spec:**
- §VII.5.3 gains an oracle row (REQ-X11-14).
- REQ-F2-18's acceptance reads "≤ 20% of `H:ke_oracle_rating_ts_s`".
- DD-3's "≈ 10%" is kept.

**Outline delta:** CORRECTS `30_F2` N13 and `33_F5` N10 (rating vs demand); EXTENDS `14_B3` N6 (per-plane accounting).

### D10 — The KE capacity lines (O5-ke-data-14; O5-ke-query-5, -8, -9, -10, -12; DI-205; GAP-III-1)

**Claim:** These figures go to X13 as worksheet lines (§Capacity inputs). They change no node or replica count: `H:ke_replicas_primary` stays at `min_replicas_primary` 3.
- **Partition RPCs** (replacing the `ke_subrequests_peak` product, O5-ke-query-8). The non-Resolve mix (hypothetical, E5) is KP-1 0.50, KP-2 0.20, KP-3 0.15, KP-4 0.05, KP-5 0.05, KP-6 0.05, with RPCs per query of 1, 9, 12, 20, 8 and 9 (D5). That is 5.95 RPCs per query; Resolve is 2. Over `H:ke_qps_total`, the mean is (3,000 × 5.95 + 2,000 × 2) ÷ 5,000 = **4.37 RPCs per KE query**, so **54,625/s at peak** (57,356/s with ≤ 5% hedges), against 150,000. `ke_backends_touched` and `ke_shards_touched` retire.
- **KE CPU** (O5-ke-query-9). Peak load is 57,356 × 2 ms (`ke_cpu_ms`, re-populated as *per partition RPC*) + 12,500 × 1 ms planning + 12,500 × 0.4 ms validation = 132 vCPU-s/s. The primary region's 85% is 112 vCPU-s/s over 27 nodes × 176 vCPU, i.e. **2.4%**. With one primary replica left it is 7.1%, and with us-east4 taking all traffic 4.2%. §VII.5.3's "≈ 4.0%" (ADR-030, older fleet) is superseded.
  The hot-set breakdown O5-ke-query-9 asked for is not derivable from v3: `ke_hot_bytes` is one formula. It stays with X13 as "formula terms printed".
- **Cost per 10³ KE queries** (O5-ke-query-10). `H:cost_ke_fleet` + `H:cost_ke_warm` + `cost_ke_support` = $426.3k/month list, over 5,000 × 3,600 × 730 = 1.314×10¹⁰ queries/month. That is **$0.0324 per 10³ list** ($0.0291 for the hot fleet alone; ≈ $0.016 committed for hot plus warm). REQ-A5-06's cost phrase maps to this line.
- **Tunables** (O5-ke-query-12). `ke_shadow_fraction` 0.001 (12.5 shadow plans/s at peak); `ke_sample_budget_auto` 10³ and `_deep` 10⁴ index lookups per plan (≈ 0.1 ms and 1 ms, N13) (`33_F5` §2.4).
- **ER rates** (O5-ke-data-14; hypothetical until REQ-F3-35 measures).
  - Merges 2×10⁵/day and splits 2×10⁴/day (placeholders from Y6 §6.3). Together that is ≈ 2.5 structural decisions/s, matching `31_F3`'s figure.
  - Unmerges 2×10³/day (≈ 1% of merges; hypothetical).
  - ≈ 200 statement versions rebuilt per structural decision, so ≈ 500 versions/s.
  - Splits at 10% of merges are routine work, not an exception path.
- **Retained bases and the delta** (O5-ke-query-5; DI-205; GAP-III-1).
  - Settings: `ke_mvcc_window_h` 1, `ke_base_interval_h` 12 (range 6–24), `ke_base_retention_days` 7.
  - Retained bases: 14, worst case.
  - Bytes: 14 × (`ke_hot_bytes` 8.03 TB + `ke_support_index_bytes` 24.0 TB) × `regions_read` 2 = **896.8 TB worst case** (no file sharing; bases live on the colder object-store path, one copy per region). At `H:obj_standard_usd_gib_mo` that is **≈ $16.7k/month**. O5's figure was $2.1k for one region and the hot set only. The expected figure is lower: a base not pinned and outside the rollback pair (2) can be collected early.
  - Delta: 7.9×10⁴ versions/s → 9.1 GB per replica-hour fine-grained; the budget is 172.8 GB per replica (D2).

**Status:** decided as hand-off lines (E5; ADR-079 item 15)
**Evidence class:** E5 on worksheet v3
**Evidence:** worksheet v3 lines as cited (`capacity_output.md`). Also:
- `33_F5` N9, N13, N14, N16, N17 and §2.4;
- `31_F3` (structural decisions ≈ 2.5/s; ≈ 200 statement versions each);
- Y6 §6.3 (the placeholder rates);
- `appendices.md` (the O5-ke-query-5/-8/-9/-12 defers to "the next worksheet regeneration").

**Implication for the spec:** the §VII.5.3 rows (partition RPCs, CPU, cost per 10³, oracle, delta), §VII.3.3 (ER rates as hypothetical rows) and §VII.5.5 Retention cite the new `H:` ids once X13 lands them (REQ-X11-13). GAP-III-1 then closes.
**Outline delta:** CORRECTS `H:ke_subrequests_peak` (re-derived per plan class) and ADR-030 item 2's "≈ 4.0%"; EXTENDS DI-205.

## Capacity inputs for X13

All are design-point values. "New" DI ids are provisional (the coordinator assigns final ids).

| proposed line id | quantity | derivation | DI id |
|---|---|---|---|
| `ke_mvcc_window_h` | 1 h | REQ-B3-18 (PROPOSED ≈ 1 h) | DI-205 |
| `ke_base_interval_h` | 12 h | `33_F5` §2.4 `ke_base_cadence_h` (6–24 h) | DI-205 |
| `ke_base_retention_days` | 7 days | REQ-B3-18 | DI-205 |
| `ke_bases_retained` | 14 | ⌈24 ÷ `ke_base_interval_h` × `ke_base_retention_days`⌉ | DI-205 |
| `ke_base_bytes_retained` | 896.8 TB | `ke_bases_retained` × (`ke_hot_bytes` + `ke_support_index_bytes`) × `regions_read`; worst case, no file sharing | DI-205 |
| `cost_ke_bases` | ≈ $16.7k/month | `ke_base_bytes_retained` ÷ GiB × `obj_standard_usd_gib_mo` | DI-205 |
| `ke_delta_versions_per_s` | 7.90×10⁴ versions/s | `33_F5` N9's 5×10⁴ × (`ke_claim_versions_per_s` 31,585 ÷ 2.0×10⁴, `29_F1` D4 basis) | DI-205 |
| `ke_delta_version_bytes` | 32 B | `33_F5` §2.4 | DI-205 |
| `ke_delta_fine_bytes_per_h` | 9.10 GB per replica-hour | `ke_delta_versions_per_s` × `ke_delta_version_bytes` × 3,600 | DI-205 |
| `ke_stall_tolerance_h` | 6 h | D1, D2 (the `K_floor` hold limit beyond the window) | new (DI-X11-1) |
| `ke_delta_budget_bytes` | 172.8 GB per replica (19.2 GB per node) | `ke_delta_versions_per_s` × `ke_delta_version_bytes` × (`ke_base_interval_h` + `ke_mvcc_window_h` + `ke_stall_tolerance_h`) × 3,600; check ≤ 9 × `ram_node_gib` × GiB × `node_ram_usable` × `ke_fill_max` − `ke_hot_bytes` (542 GB) | new (DI-X11-1) |
| `ke_act_wait_s` | 60 s | 2 × L6 p99 (30 s) = Δ = `bud_l1_reserve` (D1) | new (DI-X11-2) |
| `ke_oracle_rating_ts_s` | 2.0×10⁵ ts/s | `14_B3` N6 (rating; 10× under the E4 single-machine figure) | DI-205 |
| `ke_entity_buckets` | 2,700 per replica | ≈ 300 buckets per node (§VII.5.5) × `ke_nodes_per_replica` | new (DI-X11-3) |
| `ke_oracle_demand_ts_s` | 7.5×10⁴ ts/s (F2 2.0×10⁴; F3 1.0×10³; F4 5.4×10⁴; promotions ≈ 0) | F2: 2,000 source buckets × 10/s × 1; F3: ≤ 10³ attach tx + 2.5 × 2; F4: `ke_entity_buckets` × 10/s × 2 | DI-205 |
| `ke_oracle_util` | 37.5% (alarm 50%) | demand ÷ rating | DI-205 |
| `er_merges_per_day` · `er_splits_per_day` · `er_unmerges_per_day` | 2×10⁵ · 2×10⁴ · 2×10³ | Y6 §6.3 placeholders; `31_F3` ≈ 2.5 structural/s; unmerges hypothetical at 1% of merges (REQ-F3-35 replaces them) | new (DI-X11-4) |
| `er_stmt_versions_per_structural` | 200 | `31_F3` KE write load | new (DI-X11-4) |
| `ke_plan_mix_kp1` … `_kp6` | 0.50 · 0.20 · 0.15 · 0.05 · 0.05 · 0.05 (share of `ke_qps`) | hypothetical (E5); a v0 measurement replaces it | new (DI-X11-5) |
| `ke_rpcs_kp1` … `_kp6` · `ke_rpcs_resolve` | 1 · 9 · 12 · 20 · 8 · 9 · 2 | D5 (rounds incl. measurement × ≤ 4 servers per type scan, REQ-F5-20; KP-6 ≤ 9 nodes) | new (DI-X11-5) |
| `ke_partition_rpcs_peak` (replaces `ke_subrequests_peak`; retire `ke_backends_touched`, `ke_shards_touched`) | 54,625/s (57,356/s with hedges) | `ke_qps_peak` × [(`ke_qps` × Σ mix × rpcs + `ke_resolve_qps` × `ke_rpcs_resolve`) ÷ `ke_qps_total`] × (1 + `ke_hedge_frac`) | new (DI-X11-5); DI-321 |
| `ke_hedge_frac` | 0.05 | D5; REQ-H2-07 basis | DI-321 |
| `ke_cpu_ms` (re-populated) · `ke_plan_cpu_ms` · `ke_validate_cpu_ms` | 2 ms per partition RPC · 1 ms per query · 0.4 ms per query | `33_F5` D7, N14 | new (DI-X11-6) |
| `ke_cpu_util_peak` | 2.4% primary (7.1% on one replica; 4.2% with us-east4 taking all) | (`ke_partition_rpcs_peak` × `ke_cpu_ms` + `ke_qps_peak` × (plan + validate)) × `region_share_primary` ÷ (`ke_replicas_primary` × `ke_nodes_per_replica` × `ram_node_vcpu`) | new (DI-X11-6) |
| `ke_cost_per_1k_queries` | $0.0324 list ($0.0291 hot fleet only) | (`cost_ke_fleet` + `cost_ke_warm` + `cost_ke_support`) ÷ (`ke_qps_total` × 3,600 × `hours_per_month`) × 10³ | new (DI-X11-7) |
| `ke_shadow_fraction` · `ke_sample_budget_auto` · `ke_sample_budget_deep` | 0.001 · 10³ · 10⁴ lookups per plan | `33_F5` §2.4 | new (DI-X11-8) |
| `ke_cursor_frozen_max` | 10⁴ ids | `33_F5` §2.4; frozen lists ≈ 6.4 GB per region (N17) | DI-130 |
| `hd_balanced_usd_gib_mo` | $0.080 per GiB-month | `65_X6` F3 (S-X6-07); the IOPS price above baseline is not read | new (DI-X11-9) |
| `ke_support_bytes_all` | 99.7 TB | `ke_support_index_bytes` × [(1 − `ke_warm_share`) × hot replicas all (5) + `ke_warm_share` × `ke_warm_nodes_all` (3)] | new (DI-X11-9) |
| `cost_ke_support` | ≈ $10.6k/month list (132,642 GiB) | `ke_support_bytes_all` ÷ `node_ssd_usable` ÷ GiB × `hd_balanced_usd_gib_mo` | new (DI-X11-9) |
| `extract_core_share` · `extract_longtail_share` | 0.40 · 0.45 | `30_F2` D2; ADR-025 item 1 | new (DI-X11-10) |
| `ke_drain_days_per_outage_day` | 0.667 (2.67 under the reserve alone) | `extract_core_share` ÷ (`extract_backfill_reserve` + `extract_longtail_share`) | new (DI-X11-10) |
| `ke_model_extracted_docs` | ≤ 1.0×10¹⁰ (upper bound; F2 measures) | `served_docs` × `ke_extract_fraction` | new (DI-X11-10) |
| `ke_full_reextract_days` | 87.3 (reserve) · 21.8 (campaign) · 13.1 (whole cap) | `ke_model_extracted_docs` ÷ the corresponding share × `ke_docs_per_day` | new (DI-X11-10) |
| `ke_reextract_scope_max_docs` | 3.44×10⁹ | `extract_backfill_reserve` × `ke_docs_per_day` × 30 | new (DI-X11-10) |

**Net cost delta for X13:** + `cost_ke_support` ≈ $10.6k and + `cost_ke_bases` ≈ $16.7k (worst case) per month list. No node or GPU line changes.

## Spec allocation

| REQ id | home anchor (§) | Part file |
|---|---|---|
| REQ-X11-01 | §III.7 Requirements (after REQ-B3-10) | `03_III_architecture.md` |
| REQ-X11-02 | §III.7 Requirements (after REQ-B3-17) | `03_III_architecture.md` |
| REQ-X11-03 | §VII.5.2 (after REQ-F5-06) | `07_VII_knowledge-engine.md` |
| REQ-X11-04 | §VII.5.2 (after REQ-X11-03) | `07_VII_knowledge-engine.md` |
| REQ-X11-05 | §VII.5.2 (after REQ-F5-25) | `07_VII_knowledge-engine.md` |
| REQ-X11-06 | §III.9 Requirements (after REQ-B3-23) | `03_III_architecture.md` |
| REQ-X11-07 | §VII.5.2 (after REQ-F5-34) | `07_VII_knowledge-engine.md` |
| REQ-X11-08 | §VII.5.2 (after REQ-X11-07) | `07_VII_knowledge-engine.md` |
| REQ-X11-09 | §VII.2.2 (after REQ-F2-01) | `07_VII_knowledge-engine.md` |
| REQ-X11-10 | §VII.2.2 (after REQ-F2-17) | `07_VII_knowledge-engine.md` |
| REQ-X11-11 | §III.9 Requirements (after REQ-X11-06) | `03_III_architecture.md` |
| REQ-X11-12 | §VII.1.2 | `07_VII_knowledge-engine.md` |
| REQ-X11-13 | §VII.5.2 (end) | `07_VII_knowledge-engine.md` |
| REQ-X11-14 | §VII.5.2 (after REQ-F5-21) | `07_VII_knowledge-engine.md` |
| REQ-X11-15 | §VII.5.2 (after REQ-F5-07) | `07_VII_knowledge-engine.md` |

**Spec impact** (what replaces each GAP marker and what each patcher changes):

| Part file | anchor | change |
|---|---|---|
| `03_III_architecture.md` | §III.7.2 P6 row; GAP-III-5 bullet | P6: "… waits ≤ `ke_act_wait_s` (60 s) for KE `t_safe` ≥ `K_n.ts`, then activates with a held cut or omitted entity payloads (REQ-X11-01, -02)". GAP-III-5 is replaced by a rule bullet citing D1 and X11-FD-1 |
| `03_III_architecture.md` | §III.7.4 item 4 (GAP-III-6); item 6 and the REQ-B3-18 GAP-III-1 bullet | GAP-III-6 → the D2 ladder (30 s / 7 h). GAP-III-1 → "rows in worksheet v4 (DI-205 applied; X13)", or is removed once X13 lands |
| `03_III_architecture.md` | §III.7.5 | new paragraphs: the held cut (D1) and aligned job pins with the strict-mode non-goal (D7) |
| `03_III_architecture.md` | §III.9.1 CT-072 row (GAP-III-7); "Past validity" cell | GAP-III-7 → the D4 rule. Past validity gains `reason ∈ {ttl, promotion, cursor_state_lost, cap}` |
| `03_III_architecture.md` | §III.9.2 `K_floor` | add the fourth term (stalled partitions, clipped at window + `ke_stall_tolerance_h`) and the budget value |
| `03_III_architecture.md` | §III.6.5 RM-KP row | "does not guarantee" gains `base_age_s` disclosure |
| `03_III_architecture.md` | §III.14.2 FS-25; new FS row | FS-25: "bound open, GAP-III-6" → "the D2 ladder". New row: "a read region's KE `t_safe` trails `K_n.ts` at activation → held cut, then omission; L1i unaffected; INV-11, INV-8, INV-64" |
| `07_VII_knowledge-engine.md` | §VII.1.3 support-index row and GAP | GAP → "node-attached Hyperdisk Balanced, co-located per bucket; `H:cost_ke_support`" (REQ-X11-12) |
| `07_VII_knowledge-engine.md` | §VII.2.3 | new row: the catch-up drain (core ≤ 0.67 d per outage day; reserve-only 2.67) and the re-extraction durations |
| `07_VII_knowledge-engine.md` | §VII.2.9 F2-F9, F2-F11 | add the admission check (F2-F9) and the drain bound (F2-F11) |
| `07_VII_knowledge-engine.md` | §VII.3.3 | hypothetical ER-rate rows (D10) with REQ-F3-35 as the instrument |
| `07_VII_knowledge-engine.md` | §VII.5.3 | replace the partition-RPC row and the "≈ 4.0%" and O5 notes; add the oracle, delta budget, cost per 10³ and tail-budget rows |
| `07_VII_knowledge-engine.md` | §VII.5.5 Routers; Retention | routers: soft-state with rendezvous ownership and hand-off. Retention: the `H:` ids for bases, and the delta budget |
| `07_VII_knowledge-engine.md` | §VII.5.7 DD-2, DD-4 | DD-2: the ladder and the fourth floor term. DD-4: the end-of-list rule, the pin rule and hedging |
| `07_VII_knowledge-engine.md` | §VII.5.9 | F5-F4 recovery → the D2 ladder; new rows X11-FD-2 (partition stall), X11-FD-3 (router loss), X11-FD-4 (slow replica, hedging) |
| `07_VII_knowledge-engine.md` | §VII.5.11 | metrics: `ke_stale_bind_rate`, `ke_cursor_expired{reason}`, per-round spans, hedge rates, `ke_oracle_ts_per_s{plane}`, `ke_delta_bytes` vs budget |
| `07_VII_knowledge-engine.md` | REQ-F2-18 acceptance | "≤ 20% of `H:ke_oracle_rating_ts_s`" |
| `06_VI_data-platform.md` | §VI.4.9 E4-FD-3 GAP | → "core-type drain ≤ 7 days for outages ≤ 10 days (§VII.2.3; REQ-X11-09)" |
| `08_VIII_indexing.md` | §VIII.5.6 item 6; §VIII.5.7.3 closing sentence | the precondition gains its bound and degrade path (D1) |
| `08_VIII_indexing.md` | §VIII.5.9; §VIII.5.11 | new row X11-FD-1; metrics `ke_gate_mode`, `ke_join_cut_age_s`, `ke_gate_waited_s` |
| `09_IX_retrieval-serving.md` | REQ-H2-06 (sub-bullet); REQ-H5-23 (sub-bullet) | "H2 does not hedge or retry KE router calls; the KE hedges internally (REQ-X11-08)". `entities[]` at `K_R` may be a held cut, disclosed per REQ-X11-02 |
| `01_I_charter.md` | §I.3.9 `STALE_CONTENT` row | `details.scope = "entities"` with `ke_cut`, `age_s`; emitted in both profiles on Search when entity payloads are held past the L7 p99 (pending Open question 1) |
| `12_XII_cross-cutting.md` | §XII.2 drill catalogue | register X11-FD-1 … X11-FD-4 (global ids per REQ-X2-71) and the alarms (45 min, 80% budget, oracle 50%, IOPS 70%) |
| `97_appendix-H_capacity-worksheet.md`; `94_appendix-E_review-dispositions.md` | §H rows; §E.4 markers | regenerated by X13 and by `gen_appendices.py`. §E.4: §VII.1.3 → resolved by 71_X11 D8 |

## Open questions

1. **q-candidate (operator; Q-44 parity reading).** Should the stale-entity notice (`STALE_CONTENT{scope: entities}`, emitted when Search's entity payloads come from a held cut older than the L7 p99) appear in the `compat` profile? *Default:* yes, in both profiles, as `INDEX_FROZEN` does. ADR-079 states INV-8 as the correctness reason Q-44 asks for. *Alternative:* emit it in `extended` only, and keep compat's disclosure to the read-set token. The reference documents no such notice, and its entity freshness is UNKNOWN.
2. **q-candidate (coordinator).** Lending the long-tail extraction share to catch-up drains and declared re-extraction campaigns (D6, amending ADR-025 item 1). *Default:* lend it, but never the core share. *Alternative:* reserve-only drains: 24 days for the core backlog of a 9-day outage, and 87 days for a full re-extraction.
3. **Measured inputs that replace hypothetical ones.** The plan-class mix (D10), the citing share of KE queries (D8), the model-extracted population P (D6) and the unmerge rate (D10). Each has a metric in this note. v0 (S1) measures them, and X13 should label them hypothetical.
4. **The Hyperdisk IOPS price above baseline was not read** (the pricing page is a JavaScript shell). It matters only if the citing share passes the 60% alarm (D8).
5. **The base-retention GC rule** ("pinned or in the rollback pair") lowers `cost_ke_bases` from its worst case. It is a mechanism for F5's implementation; the worksheet keeps the worst case.

## Spec requirements emitted

1. **REQ-X11-01 (MUST)** `stage: S1 (read-region clause at S5)` A region's activation of web release `n` waits at most `ke_act_wait_s` (60 s) for its KE `t_safe` over the join scope to reach `K_n.ts`. It then activates `n` with Search's entity joins bound to `K_n`, to the held cut `K_held` (the region's newest bound `K` with `D(K_held) = D(K_n)` and `K_held.ts ≥ K_floor`), or with entity payloads omitted. A request never mixes `K` or `D`. Each activation report carries `ke_gate{waited_s, mode, K_bound}`. *Acceptance:* X11-FD-1 (i)–(iii): `ke_gate.waited_s` ≤ 60 on every release, L1i p99 unchanged in the region, one `K` and one `D` per response, and `K_R` snaps forward at the first eligible release.
2. **REQ-X11-02 (MUST)** `stage: S1` While Search binds a held cut, entity payloads older than the L7 p99 (3,600 s) carry one `STALE_CONTENT{scope: entities, ke_cut, age_s}` notice. When the held cut would fall below `K_floor` or cross a `D` boundary, payloads are omitted and the response carries `PARTIAL_RESULTS` with `reasons ∋ ke_lag`. *Acceptance:* X11-FD-1 shows the notice from 60 min onward, the omission once the budget is spent, and no payload served below `K_floor`.
3. **REQ-X11-03 (MUST)** `stage: S1` A KE-native plan whose bound `t = t_safe(scope)` is older than the L6 p99 (30 s) carries `coverage.reasons ∋ stale_bind{K_read, age_s}`. A plan whose `t` would fall below `K_floor` fails with `backend_lag` and never reads unbound. *Acceptance:* X11-FD-2: `stale_bind` from 30 s, a refusal past `ke_mvcc_window_h + ke_stall_tolerance_h`, and zero mixed reads.
4. **REQ-X11-04 (SHOULD)** `stage: S8 (simulation at S1)` A partition whose every replica has stopped applying is re-seeded (newest base plus log replay) within 30 min of detection. If the re-seeded replica stalls at the same `ts`, the transaction is quarantined for a compensating commit and F5 is paged. *Acceptance:* X11-FD-2 (i) re-seed ≤ 30 min; (ii) the poison record is quarantined with no read past it.
5. **REQ-X11-05 (MUST)** `stage: S1` A ranked KE cursor ends at its frozen list (≤ `ke_cursor_frozen_max`), and the last page carries `exhaustive = false` and the plan's recall bound. Frozen lists are owned by rendezvous hash of `frozen_list_id` over the region's routers and are handed off on a graceful drain. A lost list yields `CURSOR_VERSION_EXPIRED{cursor_state_lost}` and is never recomputed. *Acceptance:* X11-FD-3: a drained router loses no cursor; a killed router's cursors expire with the reason; an I3 re-pin delivers no duplicate `entity_id`.
6. **REQ-X11-06 (MUST)** `stage: S1 (job defaults at S3)` At cursor open the caller declares `traversal_wall_s` or `pin`. The router gives a timestamp pin when `traversal_wall_s` ≤ 1,800 s and a base pin otherwise, with the D4 class defaults when nothing is declared. Page 1 returns `pin_kind` and, for base pins, `base_cut` and `base_age_s`. *Acceptance:* a conformance table per caller class; a base-pinned page shows `base_age_s`; an under-declared timestamp pin expires explicitly at the hard cap.
7. **REQ-X11-07 (SHOULD)** `stage: S1` Each KE plan class carries the D5 per-round p99 budget, and per-class spans decompose latency by round. *Acceptance:* at the design-point load test, each class's server-side p99 meets §VII.5.3, and no round's p99 exceeds its budget for 7 days.
8. **REQ-X11-08 (MUST)** `stage: S8 (simulation at S1)` — hedging needs N > 1 replicas. KE partition RPCs are hedged at the sliding p95 of (partition group, op class), only to replicas with `w ≥ t`, within ≤ `ke_hedge_frac` (5%) per region. Hedging is off under overload, under N−1 with no eligible replica, and for base-pinned reads. Retries (one, same `(t, position)`) share the budget. H2 neither hedges nor retries KE router calls. *Acceptance:* X11-FD-4: KP-4 p99 ≤ 400 ms with one replica +50 ms; hedge ratio ≤ 5%; no hedge to a replica with `w < t`; a trace shows no H2-level hedge on KE spans.
9. **REQ-X11-09 (MUST)** `stage: S1` After a replay or `RESYNC_REQUIRED`, F2 coalesces the backlog by `doc_key`, orders it by value (core types first), and drains it on the reserve plus the lent long-tail share, never the core share and never above the cap in any 24 h window. *Acceptance:* E4-FD-3 / F2-F11: after a 9-day outage, the core-type backlog is drained ≤ 7 days after the resync starts; fresh core-type L8 is unchanged during the drain; the ledger never exceeds the cap.
10. **REQ-X11-10 (MUST)** `stage: S1` The budget ledger admits an extractor version change only if its scope drains within 30 days under `extract_backfill_reserve` (≤ `ke_reextract_scope_max_docs`), or if it is a declared campaign that lends the long-tail share. The old version serves until each bucket's output-complete cut. *Acceptance:* F2-F9: an over-scope change without a campaign is refused; a campaign never takes the core share.
11. **REQ-X11-11 (MAY)** `stage: S3` A job may bind its KE reads at its web release's `K_R` (an aligned timestamp pin) while `now − K_R.ts` ≤ the timestamp-pin hard cap. On expiry it re-binds both stacks together and deduplicates. A global strict mode is a non-goal. *Acceptance:* a Websets fixture whose `entities[]` and KE criteria agree at one `K_R`; an expiry test shows a joint re-bind and no single-stack re-pin.
12. **REQ-X11-12 (MUST)** `stage: S1 (block storage at S8; one host at v0)` The KE support index is a per-bucket projection, co-located under its partition's watermark on node-attached block storage (Hyperdisk Balanced class at the design point), provisioned at ≤ 0.7 fill and rebuildable from tables. An IOPS alarm fires at 70% of provisioned IOPS. *Acceptance:* the placement report; cited KP-1 p99 ≤ 25 ms; a volume-loss drill serves exact plans without citations (disclosed) until rebuilt.
13. **REQ-X11-13 (SHOULD)** `stage: spec` §VII.1.3, §VII.2.3, §VII.3.3, §VII.5.3 and §VII.5.5 cite the worksheet v4 lines of this note's capacity table (partition RPCs per plan class, CPU utilisation, cost per 10³, oracle rating and demand, delta budget, retained bases, ER rates, support index, drain and re-extraction). *Acceptance:* `check_spec.py` finds every named `H:` id in Appendix H v4; no "deferred to the worksheet" note remains for O5-ke-query-5/-8/-9/-10/-12 or O5-ke-data-3/-14.
14. **REQ-X11-14 (MUST)** `stage: S1` The commit oracle publishes demand per plane against `ke_oracle_rating_ts_s`. An alarm fires above 50% sustained, and the D9 switch order (commit window, re-rating, HLC) is followed above 70%. *Acceptance:* oracle telemetry per plane at the design-point load test shows ≤ 50% use and F2 ≤ 20%.
15. **REQ-X11-15 (MUST)** `stage: S1` `K_floor` gains a fourth term, the minimum `w` over stalled partitions, clipped at `K_ref − ke_mvcc_window_h − ke_stall_tolerance_h`. Delta bytes per replica stay within `ke_delta_budget_bytes`, with alarms at 80% of the budget and at the corrected age test. A base cut never passes `K_floor`. *Acceptance:* a held-floor test at 6 h keeps every replica's delta ≤ budget and fill ≤ `ke_fill_max`; the alarms name the holding term.

## Register deltas

**Sources** (new):
- x11-s1 · "General-purpose machine family for Compute Engine" (C3 and C4 storage support; C3 highmem shape table) · vendor docs · compute/storage · E4 · rolling · 2026-11-30T21:31:19Z · `https://docs.cloud.google.com/compute/docs/general-purpose-machines` · read (two passes, characters 0–100,000 and 100,000–end)
- x11-s2 · "Hyperdisk Balanced" (baseline, limits, billing, latency) · vendor docs · storage · E4 · rolling · 2026-11-30T21:31:38Z · `https://docs.cloud.google.com/compute/docs/disks/hd-types/hyperdisk-balanced` · read
- x11-s3 · "Disk and image pricing" · price list · storage · E4 · rolling · 2026-11-30T21:30:37Z · `https://cloud.google.com/compute/disks-image-pricing` · INACCESSIBLE (JavaScript shell, 78 characters of text; X6's read of the same page is S-X6-07)

**Claims** (new):
- x11-c1 · C3 VMs support Hyperdisk Balanced (NVMe interface only), and no c3-highmem shape offers Local SSD · E4 · compute · 2026-11-30 · VERIFIED · x11-s1
- x11-c2 · C4 VMs support Hyperdisk Balanced and do not support Persistent Disk · E4 · compute · 2026-11-30 · VERIFIED · x11-s1
- x11-c3 · Hyperdisk Balanced: the first 3,000 IOPS and 140 MiB/s per volume are free; ≤ 160,000 IOPS and 2,400 MiB/s per volume; `c3-*-176` per-VM limit 160,000 IOPS and 10,000 MiB/s; designed for sub-millisecond latency · E4 · storage · 2026-11-30 · VERIFIED · x11-s2
- x11-c4 · The KE support index on node-attached Hyperdisk Balanced costs ≈ $10.6k/month list for 99.7 TB at 0.7 fill (vs ≈ $115k/month for an NVMe KE shape, ≈ $111k/month for dedicated NVMe nodes) · E5 · KE · 2026-11-30 · decided (ADR-079) · 71_X11 D8; `65_X6` F3
- x11-c5 · With p95 hedging, KP-4's 20 critical-path RPCs are all within their own p99 in 99.0% of plans (81.8% unhedged) · E5 · KE serving · 2026-11-30 · derived · 71_X11 D5
- x11-c6 · Under the 15% reserve alone, a 9-day F2 outage's core-type backlog takes 24 days to drain; with the long-tail share lent, ≈ 6 days · E5 · KE construction · 2026-11-30 · derived · 71_X11 D6
- x11-c7 · KE commit-oracle demand at the design point is ≈ 7.5×10⁴ ts/s (37.5% of a 2×10⁵ rating), set by bucket count × commit frequency, not by load · E5 · KE · 2026-11-30 · derived · 71_X11 D9
- x11-c8 · Re-derived KE partition RPCs at peak are ≈ 54,600/s (not 150,000), and KE CPU at peak is ≈ 2.4% of primary vCPUs · E5 · KE · 2026-11-30 · derived (hypothetical plan mix) · 71_X11 D10

**Glossary** (new, proposed):
- `KE activation gate` · the per-region check that a web release's `K_n` is readable before activation; bounded by `ke_act_wait_s` · — · publication · 71_X11 D1
- `held cut (K_held)` · the KE version a region keeps binding for Search's entity joins when its `t_safe` trails `K_n.ts` past the gate wait · — · publication / KE · 71_X11 D1
- `stall tolerance` · how far `K_floor` may be held below the MVCC window (6 h) before KE reads fail loud · — · KE · 71_X11 D2
- `delta budget` · the bytes per replica `K_floor`'s terms may hold in the delta (`ke_delta_budget_bytes`) · — · KE · 71_X11 D2 (values ADR-028 (b))
- `stale_bind` · coverage reason: a KE plan bound a `t` older than the L6 p99 · — · KE · 71_X11 D2
- `aligned pin` · a job's KE timestamp pin at its web release's `K_R` · cross-stack pin · KE / jobs · 71_X11 D7
- `catch-up drain` · F2's value-ordered extraction of a replay or resync backlog on the reserve plus the lent long-tail share · — · KE construction · 71_X11 D6
- `oracle rating` · the engineered timestamp rate of the KE commit oracle (2×10⁵ ts/s), distinct from demand · — · KE · 71_X11 D9

**Contracts:**
- CT-075 (activation report): gains `ke_gate{waited_s, mode ∈ normal|held|omitted, K_bound}` · G5 → K2, H2.
- CT-065 (read-set token): `K_R` may be a held cut; no shape change (it already carries `K_R` apart from `R`).
- CT-072 (KE cursor): `traversal_wall_s?`, `pin?` at open; `pin_kind`, `base_cut`, `base_age_s` on page 1; last-page `exhaustive = false` plus recall bound for ranked lists; `CURSOR_VERSION_EXPIRED.reason ∈ {ttl, promotion, cursor_state_lost, cap}` · F5 → I3, I4, H2.
- CT-201 (KQ IR): `output.page.{pin?, traversal_wall_s?}`; `bind: at(K_R)` named as an aligned pin.
- CT-202 (KQ response): `coverage.reasons` gains `stale_bind{K_read, age_s}` (additive).
- CT-048 (notices): `STALE_CONTENT.details.scope = "entities"` with `ke_cut`, `age_s` (Search, both profiles; Open question 1).

**Invariants:**
- INV-64 refined: "no cross-stack gate holds a producer's freshness longer than a stated bound" (activation waits ≤ `ke_act_wait_s` on the KE).
- INV-8 confirmed: disclosure thresholds L6 p99 (KE-native) and L7 p99 (held joins).
- INV-11 confirmed: one `K` and one `D` per request under the held cut and hedging.
- INV-14 confirmed: ranked cursors are never recomputed.

**Conflicts:**
- cf-x11-1 · `30_F2` N13 and `33_F5` N10 call 2×10⁵ ts/s the oracle's capacity; `14_B3` N6 derived it as the needed rate · resolved: it is the rating, and demand is counted per plane (D9).
- cf-x11-2 · O5-ke-query-13's proposed fix ("recompute the list deterministically at the pinned K") vs §III.7.4 item 4 (candidate operators read their latest index) · resolved: no recompute; expire (D3).
- cf-x11-3 · The X11 brief's table pairs O5-ke-query-4 with ranked cursors and -13 with pin selection; Appendix E pairs them the other way round · resolved: the Appendix E ids are used.
- cf-x11-4 · ADR-026 item 8's unbounded activation gate vs INV-64 (REQ-E4-22) · resolved by ADR-079 item 1.

**Open questions:** OQ-x11-1 (compat emission of the stale-entity notice; operator); OQ-x11-2 (lending the long-tail share; coordinator); OQ-x11-3 (the Hyperdisk IOPS price above baseline, read only if needed).

**Risks:**
- RK-x11-1 · A join-scope stall ages every entity payload in a region for up to 7 h (disclosed after 60 min).
- RK-x11-2 · The hypothetical plan-class mix may under-state partition RPCs. Peak CPU is ≈ 2.4% against the 50% `shard_cpu_util` target (≈ 20× headroom), so the risk is to the latency budgets, not capacity.
- RK-x11-3 · Repeated catch-up drains starve long-tail coverage (metric `ke_coverage_debt_docs`).
- RK-x11-4 · Losing a zonal Hyperdisk volume drops citations on one replica until it is rebuilt.
- RK-X5-3 (support index unplaced and unpriced) → closed by D8.

**Design inputs:**
- DI-205 → applied in part by X13: `ke_mvcc_window_h`, `ke_base_interval_h`, `ke_base_retention_days`, `ke_bases_retained`, `ke_base_bytes_retained`, `cost_ke_bases`, `ke_delta_*`, `ke_oracle_rating_ts_s`, `ke_oracle_demand_ts_s`, `ke_oracle_util`.
- DI-130 → `ke_cursor_frozen_max` as a worksheet line.
- DI-321 → `ke_hedge_frac` for the KE.
- New DI-X11-1 … DI-X11-10 as in §Capacity inputs (stall tolerance and delta budget; gate wait; entity buckets; ER rates; plan mix and partition RPCs; CPU population and utilisation; cost per 10³; F5 tunables; Hyperdisk price and support placement; drain and re-extraction).
