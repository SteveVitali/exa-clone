# ADR-016: Embedding-model cutover per region, tier and replica (58_X1 DC-1)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1-07 (this ADR is its one cutover ADR); REQ-X1e-01, REQ-X1e-02, REQ-X1e-03, REQ-X1e-04, REQ-X1e-05, REQ-X1e-13 (its acceptance set); REQ-E5-04; REQ-E5-08 and REQ-G5-22 (amended here); REQ-E5-09; REQ-H2-03 (amended here); REQ-E3-07 (amended here); REQ-K2-16 (reconciled here); REQ-B1-13; INV-11, INV-65, INV-66, INV-154, INV-161, INV-162, INV-164
- **Spec:** Part VIII (Indexing: G5 publication, staging and the serving directory); Part VI (Data platform: the E5 migration controller and the E2 register); Part IX (Retrieval and serving: H2 binding); Part III (invariants and contracts map)

## Context

Walk (e) carries one embedding-model migration (space A → space B) over 10¹¹ served documents, two regions and 10,439 retrieval executions/s at peak (`58_X1_walkthroughs/X1e_embedding-migration.md`). The streaming half and the fences hold. The cutover hop does not compose, and 58_X1 groups the failures into decision cluster DC-1 (`58_X1` §3.5):

- **X1-G-02 / CF-208 (blocker).** A space change replaces T0's RAM-resident int8 rescoring vectors (4,096 B/doc) as well as its codes (544 B/doc). B's T0 views are 4,640 of 7,726 B/doc, ≈ 60% of T0 node RAM (`13_B2` §4.7 as read by X1e W7). `28_E5` D3 ("codes 6.6%") and `39_G5` §6.6 ("7% … fits") count codes only. Both the in-place threshold (≈ 15%, REQ-G5-22) and the 30% headroom are exceeded.
- **X1-G-27 / OQ-407, with CF-205 / OQ-389.** `28_E5` D3 swaps T2 per replica "within the N+1 floor". With 3 primary replicas and h_min = 2 (`41_H2` DD3), the second swap leaves one replica on each space, so no space is bindable on h_min. In the second region (2 replicas) this happens at the first swap. Swapped replicas cannot serve A-bound requests, hedges or retries during the 15-minute hot window (INV-164). `36_G2` D10 meanwhile requires an atomic per-region switch.
- **X1-G-28 / OQ-408.** During the 24 h soak, home serves B and the second region serves A. `39_G5` keeps one region-independent lineage (D8, INV-162) and rejects two lineages (D11 (d)). No note says whether releases carry both views, the second region freezes, or a second lineage runs. The same question covers the shadow build that catches up B's segments from the first T0 batch.
- **X1-G-29 / CF-219.** CT-134 holds `{serving, building?}` per column, so A retires at cutover and A's dual-write outputs fail binding condition (a) during the soak and bake (`25_E2` D5; `28_E5` FD-3).
- **X1-G-30 / CF-220.** The "priority flip" at ≈ T − 1 h demotes A to `dual-write` while the second region still serves A for ≈ 25 h. The write pool is home-only (`26_E3` D1, D11), and the three notes state three class orders (`26_E3` D6, `28_E5` D5, `36_G2` §6.8 step 2).
- **X1-G-32 / CF-222.** `53_K2` D6 and REQ-K2-16 roll every change out one failure domain at a time with a halt at 6× burn. The embedding switch is atomic per region. INV-11 forbids mixing within a request, not across requests, so per-fraction binding is possible. That mechanism is OQ-161, which `28_E5` OQ 7 leaves to X2 (default: whole region).
- **X1-G-63 / OQ-430.** `28_E5` D1 justifies split regions with "a tenant sees one region (INV-10)". That held only for region-pinned tenants, and no team is pinned after Q-43(c) (ADR-074).
- **Y7-X17 and CF-090** (resolved by `28_E5`, "G5/X2 to confirm"): the T2 staging fit. X1e W7 confirms that B's T2 codes and int8 (≈ 3.7 TB per shard) fit on NVMe beside ≈ 6.5 of ≈ 30 TB used, so only the binding hole remains. **On price book v2 (ADR-075) the fit fails:** a c4-highmem-192-lssd T2 shard holds ≈ 8.7 TB and B adds ≈ 4.9 TB against 12.9 TB of Titanium SSD, so T2's B views reload from the segment store at the swap (below). **Y12-X6:** `36_G2` D10 states a per-region switch, while `28_E5` adds the per-replica swap.

The topology is in `39_G5` §1.1. Per replica, T0 has 14 shards of 1.10 TB RAM and no NVMe, T1 has 13 shards and T2 has 28 shards with 6.5 TB NVMe (v1 shapes). On price book v2's shapes (ADR-075) T0 has 15 shards of ≈ 1.03 TB, T1 9 and T2 21 shards with ≈ 8.7 TB NVMe: a 45-node replica group. There are 3 replicas in the primary region and 2 in the second region (us-east4; ADR-074). T1's codes are ≈ 10.5–11% of node RAM, so T1 fits in place (`28_E5` D3; X1e W7). Rolling operations already go one replica group at a time (`39_G5` D6). An extra full replica group (55 nodes) costs ≈ $15–20k per day at list (`39_G5` §6.6), which is ≈ $273–364 per node-day. On price book v2 the 45-node group is ≈ $15.1k per day, ≈ $279–363 per node-day (c3-highmem-176 and c4-highmem-192-lssd).

X1e's hedge (Open question 1) is the starting point: releases carry both generations' vector views with M chosen per region, T0 stages on a temporary T0-only group, T2 swaps under an explicit transition rule, and INV-161 is read per region and per bindable view. ADR-034 (`serving-runtime`) sets `h_min` per region, and this ADR is ratified together with it (X2 plan §4 item 4).

## Decision

**1. Dual-view releases in the one lineage (X1-G-28; INV-162 kept).**
- From the first B segment until contract, every release n of the single global lineage carries both generations of each migrating vector view, each with its `space_id`, `codebook_id` and `index_profile_id`. The manifest (CT-066) names up to two **bindable model sets**, M_A and M_B (CT-144). Each one lists its `QueryEncoderConfig` (CT-309) and the views it binds.
- A view generation is `staged` (built, replicated, never bindable) or `bindable`. B's views are `staged` from the first T0 batch. This replaces the separate shadow lineage of `28_E5` D3 W7 and `39_G5` §6.6, so `39_G5` D11 (d) still holds: there is no second lineage.
- The manifest is identical in every region. **Which model set a region binds is not manifest content.** It is a fenced per-region pointer in the serving directory (CT-327), `model_set_target[r] = {M_from, M_to, f, cohort_key}`, which the E5 controller moves by CAS with an `op_id` (INV-12). A release id therefore never means different logical content in different regions (INV-162), and the read-set token's (R, M) identifies what a request saw (INV-5).
- The manifest checker runs space and codebook closure (INV-154, INV-155) **per bindable model set**: each M's `QueryEncoderConfig.space_id` equals the `space_id` of every view that M binds.
- Data releases continue every Δ in both regions throughout. The second region never freezes, and its L1i holds.

**2. Residency and activation per replica view profile (INV-161 refined; REQ-G5-22 amended).**
- Each replica of each tier holds a **view profile**: the vector-view generations resident on it (A, B, or both). It activates release n for model set M only when every segment of every view that n makes bindable for M on that tier is resident and checksum-verified. CT-075 reports activation per (replica, M).
- The headroom check of REQ-G5-22 counts **every space-dependent byte** of a vector view per tier: codes, rescoring vectors and passage vectors (REQ-X1e-01). At the design point:
  - T0: 4,640 of 7,726 B/doc, ≈ 60%, does not fit in place;
  - T1: ≈ 11%, fits in place, so every T1 replica holds both views from staging until the bake closes;
  - T2: ≈ 55% of RAM for codes, does not fit in place, but B stages on NVMe (v1 shape). On price book v2's c4-highmem-192-lssd, B stages in the segment store and reloads at the swap (ADR-075).

**3. The transition binding rule (X1-G-27; CF-205; OQ-389; OQ-161 adopted for model sets; REQ-H2-03 amended).**
- H2 binds, at admission, one R and one M. M is taken from `model_set_target[r]`: M_to for requests whose cohort hash falls below f, M_from otherwise. R is the newest release activated, **for that M**, on ≥ h_min(r) in-sync replicas of every shard group the plan may touch. Hedges and retries go only to replicas whose profile serves the bound M. One request never sees two spaces (INV-11; REQ-E5-04).
- **Rule T.** At every instant of a transition, every model set that a request admitted in region r during the last hot window (900 s) may be bound to is servable on ≥ h_min(r) in-sync replicas of every shard group it covers (INV-164 per bound M). A replica drops M_from's views only after the region's last M_from binding is older than the hot window. Pinned tokens beyond the hot window are served by the pin pool and the archive deployment.
- **Surge replicas make Rule T hold.** For each tier whose changed views fail the in-place threshold (T0 and T2 at the design point), region r adds `s(r) = max(0, 2·h_min(r) − N(r))` temporary replica groups of that tier. They hold M_from and cold-start from the segment store. At h_min = 2 this gives s = 1 in the primary region (N = 3) and s = 2 in the second region (N = 2). If ADR-034 sets a different h_min(r), the same formula applies.
- **Reference sequence (primary, T0 or T2):**
  1. Provision the surge group S holding A, so A is on 4 replicas.
  2. Swap o1, then o2, to B: drain, reload the vector views (T2 ≈ 41 s from NVMe on the v1 shape, from the segment store on price book v2's shape, time UNVERIFIED until K2 measures it; T0 ≈ 2–6 min from the segment store, `39_G5` §1.4), self-test, rejoin. A is then on {o3, S} and B on {o1, o2}, both at h_min.
  3. Ramp f (point 4).
  4. At f = 100%, wait one hot window after the last A binding, then swap o3.
  5. S then holds A: for T0 it is the rollback group through the bake (point 6); for T2 it is released.

  The second region runs the same sequence with S1 and S2. Steps 1–2 put A on N − 1 replicas, the design case for losing one failure domain (`53_K2` D6), so the transition is scheduled in a read trough. Synthetic and dark reads (ADR-017) target o1 and o2 while B is staged there.
- **Fallback.** A declared `degraded` transition binds at h = 1 with no hedge target for at most one hot window per swap. It is used only when surge capacity cannot be obtained or during an emergency rollback, and only with an approval recorded on the migration record (CT-157). It raises a K2 alarm and is disclosed through the read-set token (INV-8; REQ-X1e-02). It is never the plan of record.
- **Q-39(c) applies unchanged:** B's T2 view becomes bindable only with a CT-314 report at R_idx@100 ≥ 0.90 (≥ 0.95 for T0 and T1), guarded by K1's per-slice release gates on T2-served traffic.
- **The result cache is keyed by (R, M).** `11_B1` D9 keys it on the release id, which no longer separates spaces once one release serves two model sets. The query-embedding cache already keys on `qcfg_id` (`36_G2` D7). This is a delta for the result-cache owner.

**4. The rollout domain is a request cohort, then a region (X1-G-32; CF-222; REQ-K2-16 reconciled).**
- Within a region the pointer ramps f = 1% → 10% → 50% → 100%. Each step holds for ≥ 30 min (PROPOSED) or until K2's burn evaluation window closes, and a 6× burn halts the ramp and sets f = 0 by CAS. While both model sets are bindable, a halt is a pointer move, not a reload.
- The cohort key is `H(team_id, migration_id) mod 10⁴`, so a tenant sees one model set within a region during the ramp.
- For read-set-bound changes, a failure domain is a request cohort. The replica groups of one AZ cannot be a change domain, because one request fans out across AZs. This is recorded as the REQ-K2-16 reading for model-set switches. The primary region ramps first, then the second region after a soak of 24 h at f = 100% (REQ-E5-08 kept), so the region is the second domain.
- Other structural kinds may use the same cohort pointer when both alternatives are bindable at h_min. Otherwise they keep the whole-region switch, which is OQ-161's default.

**5. Unpinned tenants (X1-G-63; OQ-430).** During the window in which both model sets are bindable somewhere (`W_both`: home ramp → second-region cutover), a tenant served by both regions (by affinity routing or failover; no team is pinned, ADR-074) can see both model sets on successive requests. Each request is valid (INV-11), and REQ-B1-13 already scopes determinism to "one release and model set". The response discloses M through the read-set token (CT-065), and the migration window is announced (B1 owns the wording). Tenants are not force-pinned for the soak. `28_E5` D1's justification is re-cited to INV-11 and REQ-B1-13 instead of INV-10.

**6. The old generation after cutover: register slot, priority and rollback (X1-G-29, X1-G-30).**
- **Register.** CT-134 gains a third, mutually exclusive slot: `{serving, building? | retiring?}`. `retiring = {g_A, tier_predicate, until}` is set by fenced CAS at the first regional cutover. It starts as all tiers until the last regional cutover, then narrows to the bake tiers (T0, T1) until the bake closes, then clears when A moves to `retired`. Binding condition (a) reads "generation ∈ the desired set **for the row's scope**". `building` and `retiring` are never set together, so at most two generations are live (INV-66), and a third space waits on the view-family lock (`28_E5` D5).
- **Priority.** A generation is written at the fresh class, in every tier, while it is bindable in any region. It is written at `dual-write` while it is staged or only a rollback target. ADR-017 point 1 names the pool for each hour, including the second fresh generation during `W_both`. B joins the fresh class at T − 1 h before its first regional cutover (`28_E5` D3). A leaves the fresh class only at its last regional cutover. The pre-cutover flip that demotes A is withdrawn (REQ-X1e-05). ADR-019 places these classes in the one class register.
- **Rollback inside the bake** is a forward move (INV-12):
  - T1 (dual-resident): a pointer move, ≤ 60 s;
  - second-region T0 (A on S1 and S2 at h_min): a pointer move;
  - primary T0: swap one B replica back to A (≈ 2–6 min), then move the pointer;
  - T2: a reverse per-replica swap from the NVMe rollback set under the declared `degraded` fallback, with E5 D4's dip and repair catch-up.

  This re-derives `28_E5` D4's "T0/T1 in minutes" claim (X1-G-02).

**7. Text reconciliations.**
- `36_G2` D10's "atomic switch per region" and `28_E5` D3's per-replica swap are both kept. The switch is atomic per request (one M) and ramped per region by cohort, and the per-replica swap is the physical staging under Rule T (CF-205, OQ-389, Y12-X6).
- CF-090 is **ratified with an amendment**: the T2 staging fit on NVMe is confirmed on the v1 shape (on price book v2's shape T2 stages in the segment store, ADR-075), and "within the N+1 floor, no blue/green" is replaced by Rule T with s(r) surge groups (REQ-E5-08 amended).
- Y7-X17: REQ-G5-22's headroom check names the tier and counts every space-dependent byte.
- REQ-E3-07 ("release manifests name one `model_set_id`") becomes "release manifests name one or two bindable model sets, and a request binds exactly one".

## Consequences

- **INV-11 holds for every request.** One R and one M are bound at admission, hedges stay on replicas holding M, the KE binds the matching D (ADR-018), and caches key on (R, M) or `qcfg_id`. INV-161 holds per region and per bindable view, and INV-162 holds because the per-region choice lives in the directory, not the manifest. INV-65 holds "for every region's bound model set" (58_X1's proposed refinement).
- **Cost rises, and it is bounded.** The figures are E5 arithmetic at $273–364 per node-day, list (v1; worksheet v3 carries the price book v2 figure, `migration_index_surge_usd` ≈ $51.8k over ≈ 181 node-days):

  | Group | Nodes | Hours held | Node-days |
  |---|---|---|---|
  | Primary T0 surge (s = 1), kept as the bake rollback group | 14 | ≈ 104 (≈ 142 h → contract at ≈ 246 h) | ≈ 61 |
  | Primary T2 surge | 28 | ≈ 6 | ≈ 7 |
  | Second-region T0 surge (s = 2), kept for the bake | 28 | ≈ 80 (≈ 166 h → ≈ 246 h) | ≈ 93 |
  | Second-region T2 surge | 56 | ≈ 6 | ≈ 14 |
  | **Total** | | | **≈ 175 ≈ $48–64k per migration** |

  The hours follow ADR-017's timeline.

  The cost goes to ADR-055, and the node counts go to ADR-054 as DI deltas.
- **More segment bytes during the migration.** B's vector views are built every Δ while staged. The extra build is ≈ 10 vCPU of assignment at steady state (`39_G5` §1.4). B's full vector segments are ≈ 123 TB per replica image (E5 arithmetic: T0 4,640 B × 2×10⁹ + T1 and T2 1,160 B × 9.8×10¹⁰), shipped once to the second region at ≈ $2.3k ($0.02/GiB within North America, price book v2, ADR-075; ≈ $2.5k on v1). The manifest grows by one view family.
- **Contract deltas owned elsewhere:** CT-066 (bindable model sets, staged views), CT-327 (`model_set_target`, R_bind per (region, M)), CT-075 (activation per (replica, M)), CT-134 (`retiring` slot), CT-065 (M in the token, already present) and the result-cache key. They are listed in the cluster file for their owners.
- **The second region is load-bearing during a transition.** At h_min = 2 with 2 replicas, it needs two surge groups per tier. ADR-034's second-region rule decides whether that stays the case.
- **Risk.** RAM-heavy surge nodes may be scarce at the booking time. They are reserved with the GPU block (≤ 8 weeks ahead; `26_E3` D8). If they cannot be obtained, the migration waits or takes the approved `degraded` fallback.

## Alternatives considered

- **(a) `28_E5` D3 as written:** T0 swaps in place, and T2 swaps per replica within N+1. T0 does not fit (≈ 60% vs 15%), and the T2 swap breaks h_min and INV-164 (X1-G-02, -27).
- **(b) Whole-region blue/green** (`28_E5` option (e)): a full extra replica group per region for the migration, 55 nodes at ≈ $15–20k per day each (45 nodes, ≈ $15.1k per day on price book v2). Across the ≈ 4 days of soak and bake in two regions this costs several times the per-tier surge, and it still needs Rule T at the flip.
- **(c) Second-region freeze on n − 1 during the soak:** breaks its L1i for 24 h (X1-G-28 option (ii)).
- **(d) A second lineage per region or space:** rejected by `39_G5` D11 (d), and it makes INV-162 and the pins harder.
- **(e) Declared `degraded` window as the plan of record:** costs nothing, but removes hedge targets for up to 15 min per swap per tier in both regions. It is kept only as the approved fallback.
- **(f) Both regions at once (no soak):** shortens `W_both` but gives up the region as a blast-radius stage, against REQ-K2-16.
- **(g) Tier-staged switch with two encodes:** needs two encodes per execution and gives incomparable scores (`36_G2` D10 (c); REQ-E5-04). See ADR-018.
- **(h) Binding a fraction to n and the rest to n − 1** (OQ-161's literal form): it cannot express "home binds B, the second region binds A" inside one lineage, and it still needs both spaces resident at h_min.

## Revisit trigger

Reopen this decision if any of the following happens:
- ADR-034 sets h_min(r) to a value for which s(r) = 0 in every region, or adds a third region.
- A representation change brings T0's space-dependent bytes to ≤ 15% of node RAM, for example rescoring vectors moved to NVMe. In-place staging then returns.
- The surge costs more than 10% of the migration lifecycle at ADR-055's convention, or it cannot be obtained in two consecutive bookings.
- A reduced-scale rehearsal (REQ-X1-01 (e), REQ-X1-07) shows a request bound below h_min without disclosure, or a replica activating a release whose bindable views are not resident.
- A cohort ramp fails to halt an injected 6× burn at the first step.

- **Amended by:** ADR-077 (X9, tenant-private corpora): Rule T also covers corpus segment sets; a region may not retire `M_from` while an active tenant corpus lacks new-`M` vectors.
