# X2 plan: contract and schema reconciliation (W4)

**Stream:** X (cross-stream convergence) · **Ledger row:** X2 · **Planned:** 2026-11-30 · **Author:** X2 planning worker (Opus 5.5, fresh context)

**Inputs read:** `docs/research-ledger.md` §Q (Q-1…Q-41) and row X2. `docs/research/registers/` `conflicts.md`, `open-questions.md`, `contracts.md` and `invariants.md`. The X2 item tables in `docs/synthesis/` Y3–Y11 §9 and Y12 §8 (Y12 is omitted from the public edition; its item ids are kept). `docs/design/58_X1_end-to-end-walkthroughs.md` (Verdict, §3). `docs/adr/_TEMPLATE.md`.

**Rulings applied:** Q-38 (HLD v1 is the frozen frame), Q-39(a)–(d), Q-41(a)–(f), Q-7 (language-neutral), Q-37 (public-readiness), Q-25 and Q-26 (G2 is non-blocking; drafting proceeds on working defaults).

**Evidence class:** E5 (our analysis over the registers and syntheses named above; no new external facts). **Retrieved:** 2026-11-30T06:11:21Z (register snapshot).

**Status:** this is a plan only. It writes no ADR, register row or note. X2's execution writes `docs/adr/ADR-NNN-<slug>.md` from the template and folds the register deltas through the coordinator.

## 0. What X2 must dispose of, and how the plan was built

**Item sources (selection rules):**

| Source | Rule | Ids |
|---|---|---|
| Conflicts register | every `CF-` row whose status does not begin with `resolved` (open, proposed, partly resolved, and open rows annotated by later notes) | 149 |
| Open-questions register | every `OQ-` row whose resolver column names X2, the coordinator or the operator and whose status is still open or partly answered | 149 |
| Stream syntheses | every row of the "becomes an X2 item" tables: Y3 §9.3 B (`Y3-X1…X14`), Y4 §9.3 new items (`Y4-N1…N10`), Y5, Y7, Y8 and Y10 §9.3, Y6 and Y9 §9.4, Y11 §9.3 (`Y<n>-X<k>` for that synthesis's X-k), and Y12 §8.2 (`Y12-X<k>` for item k) | 139 |
| X1 gap log | `58_X1` §3.2–§3.4, `X1-G-01…X1-G-65` | 65 |
| §Q rulings X2 applies | Q-39(a)–(d); Q-41(a)–(e); Q-41(f) items 1–9 in the ruling's order (`Q-41f-1` removal across regions, `-2` region-loss posture, `-3` judges above the write-pool cap, `-4` comparison adapter, `-5` label capacity, `-6` opt-in eval logs, `-7` erasure scope, `-8` commitment posture, `-9` premium SKUs) | 18 |
| **Total item ids** | each appears in exactly one cluster (checked mechanically) | **520** |

**Aliases.** Some issues are registered under two ids: an X1 gap and the CF row that 58_X1 registered for it, a facet note (X1-G-39 on CF-150, X1-G-50 on CF-146), a synthesis pointer to a CF row, or a Q-41(f) item and its OQ row. Both ids stay in the same cluster, and both are counted. There are 75 alias pairs, so the 520 ids are **445 distinct issues**. X1 gaps whose OQ rows are routed to plane rows (OQ-393…OQ-432, except OQ-398, OQ-399 and OQ-401) are not separate items. Each cluster lists them, and its CF aliases, under "register aliases" so that X2 updates them together with the gap.

**Not counted, but X2 ratifies or closes them.** Rows already marked resolved, answered or ruled whose text asks X2 to ratify, confirm, close or apply. Each cluster lists its share. Every Q-39 sub-ruling closes its rows through the cluster that applies it: CF-187, CF-198 and OQ-348 for (a); CF-158 and OQ-310 for (b); OQ-327 for (c); OQ-211 for (d).

**Excluded.** OQ rows that a synthesis §9.2 list files under "for plane rows and X2" but that the register routes only to a plane row. They are plane-row work, and X2 meets them only through an ADR that cites them.

**Partition rules.**
- **Items** are clustered by the cross-plane seam that the deciding ADR changes. Plane clusters decide their own capacity values and hand them to ADR-054 as DI deltas, and only `frame-capacity-cost` regenerates the worksheet (Q-41(c); one writer for CT-064).
- **Contracts** (CT-001…CT-377) are partitioned by producer plane. A seam contract goes with the cluster that rules its seam (§3, "placed by seam"). For every CT it owns, the cluster names one producer-owner in the contracts map, using the register's producer column and owner note as the starting point.
- **Invariants** (INV-1…INV-191) are partitioned by the plane that enforces them. The cluster confirms each one end to end against 58_X1 §4, the per-walk invariant table, and records held, at risk (with item ids) or amended (with the ADR).

**ADR numbering.** ADR-001…ADR-068, globally sequential in cluster order. There are no gaps and no reuse, and `docs/adr/` holds only `_TEMPLATE.md` at planning time. **The next free id is ADR-069.** Each ADR follows the template. Its revisit trigger is mandatory, and an ADR that records a Q-41(f) working default is `Proposed` until G2 ratifies it.

**Disposition vocabulary** (one per item, recorded in its ADR):
- *adopt* the note's recommended resolution;
- *amend* frozen text (HLD v1 → v2, a B-stream decision, a REQ or an INV);
- *DI delta* to the worksheet;
- *record working default* (G2 ratifies);
- *close against §Q*;
- *fidelity probe* (needs a Q-12 key grant);
- *defer to X3* (technology only, Q-7).

## 1. Cluster summary

| # | Key | Title | Items | CF | OQ | X1 | Y | Q | ADRs | CTs | INVs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `acquisition-storage` | Acquisition ↔ observation layer and corpus storage | 54 | 18 | 16 | 2 | 17 | 1 | ADR-001…ADR-007 (7) | 48 | 22 |
| 2 | `dataflow-index-publication` | Processing, derivation dataflow and web-index publication | 67 | 28 | 7 | 4 | 27 | 1 | ADR-008…ADR-015 (8) | 65 | 36 |
| 3 | `model-migration` | Model plane: GPU pools, model sets and embedding-model migration under live traffic | 47 | 11 | 7 | 18 | 11 | 0 | ADR-016…ADR-020 (5) | 18 | 11 |
| 4 | `ke-internal` | Knowledge Engine construction: claims, identity resolution, truth and KE quality | 30 | 16 | 10 | 0 | 4 | 0 | ADR-021…ADR-025 (5) | 41 | 31 |
| 5 | `ke-boundary` | KE boundary: inbound feeds, KE query serving and the KE → web seam | 38 | 15 | 7 | 8 | 7 | 1 | ADR-026…ADR-031 (6) | 26 | 10 |
| 6 | `serving-runtime` | Search and Contents request runtime: routing, caching, fusion, ranking and hydration | 60 | 15 | 25 | 0 | 20 | 0 | ADR-032…ADR-039 (8) | 51 | 26 |
| 7 | `agentic-shell` | Agentic runtime ↔ API shell: jobs, Websets, Answer and Agent, keys, metering and tenancy | 76 | 15 | 24 | 16 | 20 | 1 | ADR-040…ADR-047 (8) | 76 | 24 |
| 8 | `removal-compliance` | Removal, corrections, data handling and security across planes | 41 | 7 | 14 | 12 | 6 | 2 | ADR-048…ADR-053 (6) | 24 | 14 |
| 9 | `frame-capacity-cost` | Spec frame: capacity worksheet, cost, lane and clock registry, evaluation policy, glossary and program text | 107 | 24 | 39 | 5 | 27 | 12 | ADR-054…ADR-068 (15) | 28 | 17 |
| | | **Total** | **520** | 149 | 149 | 65 | 139 | 18 | ADR-001…ADR-068 (68) | 377 | 191 |

`frame-capacity-cost` is the largest cluster by count. 30 of its 107 ids are record-only closures (ADR-067, ADR-068), and 21 sit in the seven short Q-41(f) record ADRs (ADR-056…ADR-058, ADR-061…ADR-064).

## 2. Where each §Q ruling is applied

| Ruling | What X2 applies | Cluster | ADR | Rows it closes or updates |
|---|---|---|---|---|
| Q-39(a) | Robots precedence = 54_K3 D5: the own-token group if present, otherwise `*`, plus any stricter major-engine restriction. Never more permissive than `*` (INV-187). A registered one-line deviation from Exa's documented chain; K3 owns `major_engine_tokens`. Extended to job-originated live fetches | `acquisition-storage` | ADR-003 | CF-187, CF-198, OQ-348 → ruled; X1-G-22 / OQ-404 |
| Q-39(b) | Leaked keys = 54_K3 D9: data-plane keys enter `exposed`, spend is clamped at once to min(plan floor, $5/day), and the key is revoked at 1 h. Service keys and spend spikes revoke immediately. CT-052 states `active → exposed → revoked → deleted`. The clamp reaches running jobs' leased envelopes | `agentic-shell` | ADR-040 | CF-158, OQ-310 → ruled; X1-G-21 / OQ-403; CF-156 |
| Q-39(c) | T2 dense index-recall floor 0.90 (37_G3 default), guarded by K1's per-slice release gates on T2-served traffic. Add T2 replicas, or take the earlier D11 switch, only if a gated slice regresses | `dataflow-index-publication` | ADR-014 | OQ-327 → ruled (applied on all five walks, no gap) |
| Q-39(d) | `product` entities stay out of the design-point KE hot set (≈ 7.7 TB, 7–8 nodes per replica, −$185k to −$232k a month), served from the warm tier and re-sized if their query share warrants. F5 and the worksheet re-size | `ke-boundary` | ADR-030 | OQ-211 → ruled; X1-G-42 / OQ-412; Y6-X1 |
| Q-41(a) | *(omitted from the public edition)* | `frame-capacity-cost` | ADR-067 | Y12-X3 |
| Q-41(b) | *(omitted from the public edition)* | `frame-capacity-cost` | ADR-067 | — |
| Q-41(c) | Regenerate the B2 worksheet; until then worksheet values lead, with K4's reconciled values beside them | `frame-capacity-cost` | ADR-054 | OQ-390 |
| Q-41(d) | *(omitted from the public edition)* | `frame-capacity-cost` | ADR-067 | OQ-040 (L4 part), CF-206 |
| Q-41(e) | Q-37 remnants neutralized in the working tree (record only; history follows Q-40(a)) | `frame-capacity-cost` | ADR-068 | CF-203 |
| Q-41(f) 1 | Removal across regions | `removal-compliance` | ADR-048 | OQ-369, CF-191, Y11-X1…X3 |
| Q-41(f) 2 | Region-loss posture and availability target | `frame-capacity-cost` | ADR-056 | OQ-368, CF-193, Y11-X7 |
| Q-41(f) 3 | Judges above the write-pool cap | `frame-capacity-cost` | ADR-061 | OQ-356 |
| Q-41(f) 4 | Comparison adapter | `frame-capacity-cost` | ADR-062 | OQ-357 |
| Q-41(f) 5 | Label capacity | `frame-capacity-cost` | ADR-063 | OQ-358 (with OQ-186, OQ-222) |
| Q-41(f) 6 | Opt-in eval logs | `frame-capacity-cost` | ADR-064 | OQ-239; OQ-071 (K1 row, alias); constrains ADR-017 (X1-G-36) |
| Q-41(f) 7 | Erasure scope | `removal-compliance` | ADR-052 | OQ-375 |
| Q-41(f) 8 | Commitment posture | `frame-capacity-cost` | ADR-057 | OQ-380, OQ-143 |
| Q-41(f) 9 | Premium SKUs | `frame-capacity-cost` | ADR-058 | OQ-381 |

Operator questions raised in W2 that Q-39 did not name (for example OQ-256, OQ-262, OQ-302) are recorded as ADRs on the working default the notes used. They are flagged as G2 candidates rather than ruled, and Q-26 lets drafting proceed on them.

## 3. Clusters

### 3.1 `acquisition-storage`: Acquisition ↔ observation layer and corpus storage

**Brief.** Owns the C1–C6 acquisition plane, the observation layer (CT-017, CT-021, CT-074) and E1 corpus storage. First rule the content-head and digest text that HLD v1 froze (ADR-001), then the write-back predicate that C6, J2 and HLD hop O2 state three ways (ADR-002). Apply Q-39(a) as ADR-003. The rule is the own-token group if present, otherwise `*` plus any stricter major-engine restriction, never more permissive than `*` (INV-187). Extend it to job-originated live fetches (X1-G-22). Render subresources must fit both the per-host bound (INV-165) and the fleet cap (INV-28), and C2 needs a rule for never-fetched URLs. Worksheet rows go to ADR-054 as DI deltas. Stay language-neutral: CF-002 is settled as a role (a low-latency KV), and the product choice is left to X3.

**Items:** 54 (CF 18, OQ 16, X1 2, synthesis 17, §Q 1).

| ADR | Topic | Items |
|---|---|---|
| ADR-001 | Observation payload identity: the content head per representation (amends HLD v1 rule W1), the decoded-body digest, P-OBS as create-only pack plus head-digest equality, and payload caps | CF-061, Y3-X1, CF-057, Y5-X8, Y5-X7, CF-059 |
| ADR-002 | Live-fetch write-back admission predicate (amends HLD v1 hop O2 and 14_B3 D14) for ZDR, region-pinned and standard tenants | CF-050, OQ-072, CF-069, OQ-307, Y3-X2, Y10-X1 |
| ADR-003 | Politeness and robots policy: ratify the C3 interface (CT-332, CT-334; CF-179…186) and apply Q-39(a), including job-originated live fetches, the header allow-list and outcome classes | Q-39a, X1-G-22, Y3-X6, CF-062, CF-183, OQ-350 |
| ADR-004 | Render and subresource accounting: the host render-view budget, the fleet attempt cap (INV-28), gateway sizing and the live-escalation inputs | CF-060, Y3-X3, Y3-X10, CF-064, Y3-X9, OQ-108 |
| ADR-005 | Live-fetch (C6) semantics: `maxAgeHours: 0` reuse, 304 handling, the user-rate default, the EU partition floor, the user-fetch dedup text and region-local host admission | CF-023, OQ-098, Y3-X12, OQ-099, Y3-X8, CF-031 |
| ADR-006 | Frontier and crawl-class plan: never-fetched URLs, robots as a fetch class, one counted-reason enum, CT-074 field placement, demand signals (CT-018/CT-088 vs DocUtilityAggregate) and owner push | X1-G-03, Y3-X14, Y3-X13, OQ-083, OQ-073, OQ-119, OQ-308, Y4-N3, OQ-074 |
| ADR-007 | Crawl history, Snapshot topology and the crawl-state store role: retention, Snapshot regions and pins, the DR copy, history populations | OQ-015, OQ-058, OQ-133, OQ-134, OQ-347, Y5-X1, Y5-X12, CF-002 |
| — (DI rows to ADR-054) | Worksheet deltas (DI rows handed to ADR-054; no ADR of their own) | CF-052, CF-055, CF-056, CF-058, CF-063, CF-207, Y3-X5 |

**Contracts owned (48):** CT-017, CT-018, CT-021, CT-038, CT-074, CT-077…CT-108, CT-129…CT-132, CT-332…CT-336, CT-338, CT-339.
Placed by seam: CT-018 (gateway/serving producer; C2 consumer), CT-038 (serving plus the version index), CT-108 (J1/J2 key directory → C6).

**Invariants checked end to end (22):** INV-1, INV-26…INV-40, INV-51, INV-165…INV-168, INV-187.

**Ratify or close (not counted):** CF-049 (INV-1 text), CF-066, CF-179…CF-186 (C3 deltas), OQ-079, OQ-082; Q-39(a) closures CF-187, CF-198, OQ-348.

**Register aliases of the X1 items (update together):** X1-G-03 = OQ-393; X1-G-22 = OQ-404.

### 3.2 `dataflow-index-publication`: Processing, derivation dataflow and web-index publication

**Brief.** Owns D1–D3, the E2 derivation registry, E4 propagation and G1/G3/G4/G5 web-index publication. Ratify one `doc_key` first (ADR-008). Walk d's fan-out depends on X1a's reading (58_X1 §2 F4), and every downstream CT keys on it. Then fix the materiality vocabulary (ADR-009), which ADR-031 and ADR-051 consume. Put D3's admission verdict on the streaming lane, and add the unowned edges to E4's register (ADR-010). Settle the G-stream parallel-written format conflicts in one pass (ADR-013). Apply Q-39(c) as ADR-014: a T2 dense index-recall floor of 0.90, guarded by K1 per-slice release gates on T2-served traffic. Add T2 replicas, or take the earlier D11 switch, only if a gated slice regresses.

**Items:** 67 (CF 28, OQ 7, X1 4, synthesis 27, §Q 1).

| ADR | Topic | Items |
|---|---|---|
| ADR-008 | One `doc_key` (per member document; a cluster is named by its canonical's key), the `norm_url` rename, and the public `id` semantics and stability | X1-G-07, CF-210, CF-051, CF-074 |
| ADR-009 | Materiality vocabulary (identical / cosmetic / material) with one consumer map; cosmetic refreshes and docs row versions; per-document work after byte-identical reuse | Y4-N2, Y5-X6, Y4-N7, CF-081 |
| ADR-010 | Streaming-lane topology: where D3's admission verdict sits, the unowned E4 edges (outlinks → C1, the link graph), the L1i budget allocation and commit units | X1-G-04, CF-209, X1-G-05, OQ-077, Y4-N8, CF-085, CF-225, X1-G-37, CF-086 |
| ADR-011 | Derivation and propagation control: one binding-state vocabulary, the backpressure law, optional vs required views (hold-then-degrade), cursor-root retention, the substrate DAG and engine count | CF-082, CF-088, CF-089, Y5-X5, Y7-X9, Y5-X13, Y5-X9, CF-032 |
| ADR-012 | Document-processing interfaces: one owner per host-record field, the D2 ↔ D3 interface (hreflang), content-store and CPU sizing, Simhash tables | Y4-N4, Y4-N9, OQ-126, Y4-N5, CF-071, CF-075, CF-076 |
| ADR-013 | Shard view formats and query statistics: ordinal order, the lexical lead rule, T2 page summaries, `CollectionStats` consumers, score completion, filter counts, selectivity statistics, domain semantics, segmentation | CF-171, Y7-X1, CF-163, Y7-X5, CF-164, Y7-X4, CF-160, Y7-X3, CF-161, Y7-X20, CF-172, CF-174, Y7-X6, OQ-336, CF-173, Y7-X22, OQ-334, OQ-317 |
| ADR-014 | T2 tier budget and the dense recall floor (applies Q-39(c)): per-node RAM and CPU tally, NVMe IOPS, NVMe-resident tail postings | Q-39c, Y7-X10, Y7-X11, CF-162, Y7-X7, OQ-061 |
| ADR-015 | Release lineage: the carry-forward and re-insert rule, INV-11 for carried entries, compaction shape, the release-stamp producer (CT-268), pin hot cost, HLD v2 G components and segment transport | CF-159, Y7-X2, CF-165, Y7-X15, Y7-X14, CF-141, Y9-X13, OQ-277, CF-047, Y7-X12, Y7-X8 |

**Contracts owned (65):** CT-023, CT-066, CT-073, CT-075, CT-109…CT-118, CT-120…CT-126, CT-128, CT-134…CT-140, CT-149…CT-156, CT-220, CT-268, CT-297…CT-304, CT-310…CT-315, CT-317…CT-320, CT-325…CT-331, CT-356.
Placed by seam: CT-220 (assumed by H1; G4's statistics), CT-268 (registered by I3; producer G4/G5), CT-356 (G5 producer for K2's dossier).

**Invariants checked end to end (36):** INV-2, INV-3, INV-12, INV-13, INV-16, INV-17, INV-24, INV-25, INV-41…INV-49, INV-53…INV-56, INV-61…INV-64, INV-150…INV-153, INV-155…INV-159, INV-163, INV-164.

**Ratify or close (not counted):** CF-072 (INV-2 text), CF-077, CF-175, CF-176, OQ-235, OQ-246, OQ-331, OQ-335, OQ-343; Q-39(c) closure OQ-327.

**Register aliases of the X1 items (update together):** X1-G-04 = CF-209; X1-G-05 = OQ-394; X1-G-07 = CF-210; X1-G-37 = CF-225.

### 3.3 `model-migration`: Model plane: GPU pools, model sets and embedding-model migration under live traffic

**Brief.** Owns E3 (the shared model-serving plane per Q-38 C5), the E5 migration and repair controller, and G2 embedding spaces. Blocker X1-G-02 and the cutover family make up one ADR (ADR-016). Start from X1e's hedge in 58_X1 §3.5 DC-1. INV-161 and INV-162 must be re-read per region and per bindable view, and INV-11 must still hold for every request. ADR-017 turns DC-7 into one impact-plan schema. Pool, gate time, frame and dark-read eligibility go together. X1-G-36 depends on ADR-064, the Q-41(f) opt-in eval-log default, so dark reads must be reconciled against that default and must not override it. ADR-019 restates the read and write GPU pools once. Every count goes to ADR-054 as a DI delta, and cost figures go to ADR-055.

**Items:** 47 (CF 11, OQ 7, X1 18, synthesis 11, §Q 0).

| ADR | Topic | Items |
|---|---|---|
| ADR-016 | Embedding-model cutover per region, tier and replica (58_X1 DC-1): dual-view releases, a T0 staging group, the T2 transition binding rule, the per-region lineage, register slots and priority until the last cutover | X1-G-02, CF-208, Y7-X17, X1-G-27, CF-205, OQ-389, Y12-X6, X1-G-28, OQ-161, X1-G-32, CF-222, X1-G-29, CF-219, X1-G-30, CF-220, X1-G-63 |
| ADR-017 | Migration capacity, gate time and eval frames (58_X1 DC-7): the dual-write pool, gate wall time, the A-vs-B frame, dark-read eligibility, bake tiers, rollback floors, archive horizon, the KE D+1 slot, block size | X1-G-33, X1-G-34, CF-223, X1-G-35, X1-G-36, CF-224, OQ-155, X1-G-58, X1-G-59, X1-G-60, X1-G-61, CF-229 |
| ADR-018 | Read-set model-set consistency across a switch: encoder/view agreement, space-keyed RouterRelease and FusionPolicy, Find Similar score comparability, KE entity vectors | X1-G-31, CF-221, X1-G-57, X1-G-64, CF-096, OQ-159, Y6-X13, Y7-X18 |
| ADR-019 | Model-plane pools and priority classes: one class register (origin × resource stage) with dual-write placed, the read pool restated, write GPUs provisioned vs continuous, D-stream GPU lines, the component register, E3/E5 offers reconciled | Y5-X4, Y5-X2, Y8-X13, Y5-X3, Y4-N1, OQ-103, Y5-X10, Y5-X14 |
| ADR-020 | Model lifecycle policy: the rollback `revoked` state, the embedding-model licence policy, migration budget and cadence | CF-093, OQ-321, OQ-322 |

**Contracts owned (18):** CT-016, CT-141…CT-148, CT-157…CT-159, CT-165, CT-305…CT-309.
Placed by seam: CT-308 (K1 harness issues the certificate).

**Invariants checked end to end (11):** INV-57…INV-60, INV-65, INV-66, INV-69, INV-108, INV-154, INV-161, INV-162.

**Ratify or close (not counted):** CF-090 (G5/X2 to confirm; T2 fit confirmed by X1e), CF-083.

**Register aliases of the X1 items (update together):** X1-G-02 = CF-208; X1-G-27 = OQ-407; X1-G-28 = OQ-408; X1-G-29 = CF-219; X1-G-30 = CF-220; X1-G-31 = CF-221; X1-G-32 = CF-222; X1-G-33 = OQ-409; X1-G-34 = CF-223; X1-G-35 = OQ-410; X1-G-36 = CF-224; X1-G-57 = OQ-425; X1-G-58 = OQ-426; X1-G-59 = OQ-427; X1-G-60 = OQ-428; X1-G-61 = CF-229; X1-G-63 = OQ-430; X1-G-64 = OQ-431.

### 3.4 `ke-internal`: Knowledge Engine construction: claims, identity resolution, truth and KE quality

**Brief.** Owns F1–F4 and F6. These are all-adopt refinements of frozen B-stream decisions that the coordinator adoption table already recommends (Y6 §9.2). Record them as ADRs and amend 14_B3 D1/D4/D10 and 11_B1 D13 text in one pass. Keep the Q-38 extraction envelope (≤ 10%, ≤ 1.5B) and HD-9 (off-the-shelf models only). The HD-9 boundary questions for fitted scalars are ruled once in ADR-060, not here. Lane additions L8, L9 and L10 are registered by ADR-059. CF-001 closes against HD-1 (the shared substrate) as a dated fidelity note. Worksheet rows go to ADR-054.

**Items:** 30 (CF 16, OQ 10, X1 0, synthesis 4, §Q 0).

| ADR | Topic | Items |
|---|---|---|
| ADR-021 | Claim and evidence identity (source-keyed `claim_id`, host-template source key, licence column) and one KE population vocabulary (statements vs per-source claims) | CF-097, OQ-164, CF-101, CF-098, Y12-X2, CF-001 |
| ADR-022 | Identity-resolution refinements: attribution through one-hop redirects, keyed minting, the scope of ER schedule independence, the alias dictionary contract | CF-103, CF-104, CF-105, OQ-188, OQ-114 |
| ADR-023 | Truth-discovery inputs: structural copy groups as the breadth unit (merge and profile rules), the freshness sidecar, licence-limited vendor facts (Y6 Q-C) | CF-109, Y6-X5, OQ-200, CF-108, OQ-172, OQ-221, Y6-X9 |
| ADR-024 | KE quality-gate semantics: the calibration test form, floor tests, fit vs eval band setting, shadow regret as a lower bound, publishing quality estimates | CF-117, CF-118, CF-119, CF-120, OQ-225, OQ-224 |
| ADR-025 | The KE extraction base (new-or-changed documents) and the KE worksheet folds (markup and wrapper claims, truth rows, ER/truth/eval cost lines) | CF-100, OQ-174, OQ-059, CF-102, CF-111, Y6-X11 |

**Contracts owned (41):** CT-119, CT-166…CT-186, CT-188…CT-200, CT-211…CT-213, CT-215…CT-217.
Placed by seam: CT-119 (registered by D2; F3/F5 own the dictionary).

**Invariants checked end to end (31):** INV-70…INV-78, INV-80…INV-95, INV-101…INV-106.

**Ratify or close (not counted):** —.

**Register aliases of the X1 items (update together):** —.

### 3.5 `ke-boundary`: KE boundary: inbound feeds, KE query serving and the KE → web seam

**Brief.** Owns FC-1…FC-4, F5's query plane and every KE ↔ web contract. Blocker X1-G-01 comes first. Name the renderer's owner (58_X1 proposes G5, with F5, D3 and B2) and give it one CT. Every Search and Answer KE read binds `K_R = ke_cut`. The renderer contract must carry per-field `support_sources`. ADR-049 needs them for the field-level removal filter (58_X1 D-R1), and the ContextPack needs them for attribution (INV-5, INV-79). Apply Q-39(d) as ADR-030. `product` entities leave the design-point KE hot set (≈ 7.7 TB, 7–8 nodes per replica, −$185k to −$232k a month) and are served from a warm tier. Specify that tier (X1-G-42) and hand F5's re-size to ADR-054.

**Items:** 38 (CF 15, OQ 7, X1 8, synthesis 7, §Q 1).

| ADR | Topic | Items |
|---|---|---|
| ADR-026 | Entity-page renderer: owner, an `EntityPageRender` contract (template and `render_version`, licence at render, synthetic observation, D1/D2 inputs, passages, embedding, tier, population), `ke_cut` progress rows and paced re-render backfills (58_X1 DC-3) | X1-G-01, OQ-392, X1-G-09, CF-212, OQ-214 |
| ADR-027 | KE items in web results: the link-role vocabulary, the band-0 representative observation, a KE item kind in the ContextPack (CT-242), an attribute detector on `lite`/`auto` | X1-G-08, CF-211, X1-G-11, CF-213, X1-G-12, X1-G-10 |
| ADR-028 | KE read semantics for consumers: `K = (ts, D)` and the `K_floor` horizon, HLD KE box wording and sub-requests, redirect closure in F5, suppressed supports, closure postings, home-loss behaviour, the entity namespace, I3's use of F4/F5 | CF-114, CF-115, OQ-210, Y6-X6, CF-116, Y6-X4, CF-110, CF-113, CF-192, CF-099, OQ-170, Y9-X18 |
| ADR-029 | Dispute rendering in `compat` (Y6 Q-E): omit unless it leans | CF-107, OQ-199, Y6-X3 |
| ADR-030 | KE hot set, partitioning and the warm tier (applies Q-39(d)): `product` out of the design-point hot set, warm-tier latency and `K_R` contract, the re-sized replica, F3's replicated rows, type-group partitioning | Q-39d, X1-G-42, Y6-X1, CF-106, CF-112, Y7-X19 |
| ADR-031 | FC-1 inbound contract: the emission predicate (including cosmetic corrections), re-observation witnesses, D1 side inputs, vendor acceptance and cursor retention | CF-087, Y6-X12, X1-G-17, CF-216, OQ-176, OQ-180 |

**Contracts owned (26):** CT-004, CT-022, CT-024, CT-039, CT-040, CT-057, CT-067…CT-070, CT-072, CT-187, CT-201…CT-210, CT-321…CT-324.
Placed by seam: CT-068 (docs pipeline over E4 transport → KE), CT-187 (F3 producer; H3/H5 consumers), CT-321…CT-324 (F5 build in G4 format).

**Invariants checked end to end (10):** INV-5, INV-9, INV-15, INV-79, INV-96…INV-100, INV-160.

**Ratify or close (not counted):** Q-39(d) closure OQ-211.

**Register aliases of the X1 items (update together):** X1-G-01 = OQ-392; X1-G-08 = CF-211; X1-G-09 = CF-212; X1-G-10 = OQ-396; X1-G-11 = CF-213; X1-G-12 = OQ-397; X1-G-17 = CF-216; X1-G-42 = OQ-412.

### 3.6 `serving-runtime`: Search and Contents request runtime: routing, caching, fusion, ranking and hydration

**Brief.** Owns H1–H5, B1's Search/Contents/Find Similar surfaces, B4 routing artifacts and I5's Search-side code context. Most items are conflicts between parallel-written notes that each recommend an adoption. Rule them and redraw HLD v1 §4.3 R1–R3 and §8 for HLD v2. Under INV-8, a tier is never escalated silently. ADR-033 also settles the Q-38/Y2 C4 rule that the deny epoch is never part of a cache key. ADR-038 writes Y4-N6's unknown-value rule into INV-20 and, with ke-boundary's agreement, into the INV-15 text. ADR-034 must agree with ADR-016's T2 transition binding rule before either is ratified. GPU-line deltas go to ADR-019 and ADR-054.

**Items:** 60 (CF 15, OQ 25, X1 0, synthesis 20, §Q 0).

| ADR | Topic | Items |
|---|---|---|
| ADR-032 | Request pipeline and routing (HLD v1 §8 → v2): hop order S0 → cache → bind → classify → plan, an advisory `recommendedTier`, deep-loop placement, additive tier hints, one definition of the fresh generator, recency as a prior, Answer alias stage sets, the router-release handle | Y8-X2, Y8-X1, Y9-X8, Y7-X13, Y8-X9, Y8-X10, CF-136, Y9-X10, OQ-238 |
| ADR-033 | Result and generative caching: one cache key, tenant scope, a release-bound TTL, bounded staleness, the semantic-cache deferral, prompt-keyed gateway caches | CF-124, CF-125, CF-126, CF-127, OQ-240, Y8-X8, CF-135, Y9-X9 |
| ADR-034 | Read-set binding text (14_B3 D4) and `h_min` per region, including EU behaviour under N−1 | CF-178, Y7-X21, OQ-346, Y8-X6 |
| ADR-035 | Candidate pipeline order: filter and deny inside `Fuse`, collapse before rank assignment, one owner of band-1 containment and its notice, duplicate and same-site behaviour | CF-128, CF-129, CF-130, Y8-X4, OQ-121, OQ-247, OQ-248, OQ-124 |
| ADR-036 | Rerank ↔ highlight geometry and scorer roles: pair and window geometry, one K1 language gate for `light_ml` in both roles, the deep sub-search profile, window over-fetch | Y8-X3, Y8-X5, OQ-362, CF-131, OQ-251, OQ-255, Y8-X12 |
| ADR-037 | Hydration and excerpt policy: content record shape (IR vs rendering), lexical-highlight fallback and the partiality SLO, snippet policy, Dynamic Highlights, highlight ordering, pack ordering, Contents verbosity and selectors, `t_verified` | CF-132, Y8-X11, OQ-256, OQ-257, OQ-258, CF-138, OQ-105, OQ-107, OQ-345 |
| ADR-038 | Filter semantics and wire disclosures: unknown never satisfies an explicit filter, while an inferred default never excludes unknown; language and date filters; `compat` coverage and score; `INDEX_FROZEN`; parallel-written interfaces | Y4-N6, CF-073, OQ-111, CF-122, OQ-234, OQ-110, OQ-243, Y8-X7, OQ-371, Y8-X14 |
| ADR-039 | Code-context surface (I5): the Search version policy, licence posture, example-index tier, the cluster-splitting key, I5's requirements on G1, D3, H4 and H5 | OQ-294, OQ-295, OQ-300, OQ-301, Y9-X20 |

**Contracts owned (51):** CT-001…CT-003, CT-005, CT-027…CT-030, CT-048, CT-059, CT-061…CT-063, CT-065, CT-218, CT-219, CT-221…CT-245, CT-278…CT-286, CT-316.
Placed by seam: CT-278…CT-286 (I5 definitions executed by E2/G5/H1), CT-316 (H1/H2 producer, shard compiler consumer).

**Invariants checked end to end (26):** INV-8, INV-11, INV-20, INV-21, INV-50, INV-107, INV-109…INV-126, INV-143, INV-144.

**Ratify or close (not counted):** CF-123 (cache key excludes the deny epoch).

**Register aliases of the X1 items (update together):** —.

### 3.7 `agentic-shell`: Agentic runtime ↔ API shell: jobs, Websets, Answer and Agent, keys, metering and tenancy

**Brief.** Owns I1–I4 (the durable runtime and LLM gateway), J1/J2 (gateway, keys, admission, metering, tenancy, MCP) and B1's API conventions. Apply Q-39(b) as ADR-040. Data-plane keys enter `exposed`, with spend clamped at once to min(plan floor, $5/day) and revocation at 1 h. Service keys and spend spikes revoke immediately. Extend the clamp to envelopes already leased by running jobs (X1-G-21). Websets money (ADR-043) and cancellation (ADR-044) are one ledger story and one state machine (INV-138, INV-6). The four J1/J2 parameter conflicts (Y10 X-2, X-3, X-4, X-7) must be reconciled before any REQ ships. Fidelity probes (X1-G-23, X1-G-55, OQ-263, OQ-264) need a Q-12 key grant. Price placeholders go to ADR-055.

**Items:** 76 (CF 15, OQ 24, X1 16, synthesis 20, §Q 1).

| ADR | Topic | Items |
|---|---|---|
| ADR-040 | API-key lifecycle and secrets (applies Q-39(b)): `active → exposed → revoked → deleted` on CT-052, the clamp reaching running jobs, revocation bounds (10 s fast path vs 60 s epoch), key format and entropy, secret storage and `compat` read-back | Q-39b, X1-G-21, Y10-X3, CF-156, Y10-X2, CF-157, Y10-X7, CF-152, OQ-302, Y10-X4 |
| ADR-041 | Gateway context and the J1/J2 boundary: one context object (CT-290 ⊂ CT-287), the edge stage order around S0, error-registry tags, one usage store with a residency rule, platform cardinalities, shed layers, unowned shell seams | OQ-306, Y10-X5, Y10-X8, Y10-X9, Y10-X6, Y10-X10, Y10-X11 |
| ADR-042 | API conventions and developer-surface fidelity: documented vs observed behaviour, prior interface shapes, envelopes, SDK retry and validation, MCP tiers and revisions, scope closures by §Q (Q-33) | OQ-011, CF-030, CF-042, OQ-039, OQ-042, CF-034, OQ-312, Y10-X12, OQ-014 |
| ADR-043 | Websets money (58_X1 DC-5): envelope = min(ceiling, key budget, team available) leased in rolling chunks, one billed unit, one stop-cause table on the wire, the cancel admission class, spend leases under home loss | X1-G-20, X1-G-24, CF-217, X1-G-23, X1-G-48, CF-195, OQ-370 |
| ADR-044 | Cancellation across the job runtime: container fan-out, the fence condition, `cancelling` visibility, cancel vs delete, a cancelled `override`, model-call abort, propagation to KE cursors and C6, orphan verdicts, DR restore, event payloads, disconnect per lane, gateway failover wording | X1-G-25, CF-218, X1-G-26, X1-G-49, X1-G-50, CF-146, X1-G-51, X1-G-52, X1-G-53, X1-G-54, X1-G-55, X1-G-56, Y9-X12, CF-145, Y9-X16 |
| ADR-045 | Job-runtime limits, identities and sizing: per-kind in-flight caps, one step metering id, LLM-gateway owner, fallback visibility, event retention, ZDR intermediate state, Agent, Answer and Monitor sizing rows | Y9-X1, X1-G-41, CF-227, OQ-293, OQ-291, OQ-289, OQ-286, CF-139, Y9-X4, Y9-X19, CF-137, Y9-X11 |
| ADR-046 | Shared collection engine and verdict vocabularies: one owner (route union, frontier, cascade, estimators), the criterion ↔ finding verdict map, the `confidence` enum, INV-127 scope, self-consistency use, the Websets façade question | Y9-X5, Y9-X7, Y9-X6, CF-140, OQ-037 |
| ADR-047 | Agentic product defaults: Answer billing and unsupported statements, Answer fidelity probes, agent tools and enrichment sources, Websets under ZDR, HD-8 write-back, the effort set, Agent Monitors scope (Q-38) | OQ-262, OQ-265, OQ-263, OQ-264, OQ-266, OQ-270, OQ-271, OQ-284, OQ-285, OQ-038, OQ-036 |

**Contracts owned (76):** CT-006…CT-015, CT-025, CT-026, CT-031…CT-037, CT-041…CT-047, CT-049…CT-052, CT-054…CT-056, CT-058, CT-060, CT-076, CT-246…CT-267, CT-269…CT-277, CT-287…CT-291, CT-293…CT-296.
Placed by seam: CT-025 (agentic plane over the KE), CT-269 (I3 write-back into the KE).

**Invariants checked end to end (24):** INV-6, INV-14, INV-18, INV-19, INV-22, INV-127…INV-142, INV-146, INV-147, INV-149.

**Ratify or close (not counted):** Q-39(b) closures CF-158, OQ-310; CF-196, CF-197 (ZDR hold 10 min, proposed); CF-153, CF-154, CF-155 (resolved, proposed).

**Register aliases of the X1 items (update together):** X1-G-20 = OQ-402; X1-G-21 = OQ-403; X1-G-23 = OQ-405; X1-G-24 = CF-217; X1-G-25 = CF-218; X1-G-26 = OQ-406; X1-G-41 = CF-227; X1-G-48 = OQ-417; X1-G-49 = OQ-418; X1-G-50 facet of CF-146; X1-G-51 = OQ-419; X1-G-52 = OQ-420; X1-G-53 = OQ-421; X1-G-54 = OQ-422; X1-G-55 = OQ-423; X1-G-56 = OQ-424.

### 3.8 `removal-compliance`: Removal, corrections, data handling and security across planes

**Brief.** Owns K3, E5's removal closure and purge contracts, data-handling and residency profiles, and the security registers. INV-4 is the invariant most at risk (58_X1 Verdict 3). It fails through copies the deny set never sees, never through the deny set itself. ADR-049 adopts 58_X1 D-R1. The field-level hydration filter is the authority wherever the renderer records per-field `support_sources` (ADR-026 must require them). Whole-page suppression is the fallback. Record the Q-41(f) working defaults for removal across regions (ADR-048) and erasure scope (ADR-052) as ADRs for G2 to ratify. CT-071 stays frozen except for additive enum values (Q-38 C6). Q-37 applies: no personal data in examples.

**Items:** 41 (CF 7, OQ 14, X1 12, synthesis 6, §Q 2).

| ADR | Topic | Items |
|---|---|---|
| ADR-048 | Removal authority across regions (Q-41(f) working default, item 1): K2's quorum holds the suppression set and heartbeat, with K3's add/lift asymmetry as the quorum semantics; one combined INV-180/INV-182; witness jurisdiction; amends 14_B3 D14 and D11(4) | Q-41f-1, CF-191, OQ-369, Y11-X1, Y11-X2, Y11-X3 |
| ADR-049 | Removal reach into derived and rendered copies (58_X1 DC-2, D-R1): a field-level hydration filter on `support_sources` with whole-page fallback, registered copy classes (novelty memory, citation index CT-376), meta `noindex` emission, the FC-1 `withdraw` emitter, a suppressed seed, redaction scope in job outputs, purge substitutes | X1-G-13, CF-214, X1-G-06, X1-G-38, X1-G-44, X1-G-45, X1-G-16, OQ-399, X1-G-15, OQ-398, CF-091, Y7-X16 |
| ADR-050 | Suppression lifecycle at acquisition (a `suppressed(noindex)` sub-state, a lift then re-fetch path through C1/C2) and per-surface usage preferences (`ai-use=n`, `search=n`) | CF-054, CF-215, X1-G-14, Y3-X11, OQ-349 |
| ADR-051 | Corrections contract (58_X1 DC-6): value-correction intake (CT-377), erratum vs change, copy-group voting after a correction, material-update re-delivery, propagation into tenant outputs | X1-G-18, X1-G-19, OQ-401, X1-G-46, X1-G-47, OQ-158 |
| ADR-052 | Erasure scope (Q-41(f) working default, item 7): global erasure | Q-41f-7, OQ-375 |
| ADR-053 | Legal-obligation and privacy defaults: put-back hold, Art. 19 notice, clear-text escrow, do-not-resurrect keys, personal contact data, TDM, data-broker status, a transparency report, backups vs legal holds | CF-094, CF-095, OQ-156, OQ-157, OQ-187, OQ-163, OQ-376, OQ-377, OQ-379, Y11-X9 |

**Contracts owned (24):** CT-053, CT-071, CT-127, CT-133, CT-160…CT-164, CT-292, CT-337, CT-361…CT-371, CT-376, CT-377.
Placed by seam: CT-053 (gateway), CT-127 (D3), CT-292 (J2), CT-337 (C3), CT-376 (I4 citation index).

**Invariants checked end to end (14):** INV-4, INV-10, INV-52, INV-67, INV-68, INV-145, INV-148, INV-180…INV-186.

**Ratify or close (not counted):** CT-071 enum additions (54_K3 D2), the CT-155 region-originated stream, E5 copy class 31 (54_K3 OQ 12).

**Register aliases of the X1 items (update together):** X1-G-06 = OQ-395; X1-G-13 = CF-214; X1-G-14 = CF-215; X1-G-15 = OQ-398; X1-G-16 = OQ-399; X1-G-18 = OQ-400; X1-G-19 = OQ-401; X1-G-38 = OQ-411; X1-G-44 = OQ-413; X1-G-45 = OQ-414; X1-G-46 = OQ-415; X1-G-47 = OQ-416.

### 3.9 `frame-capacity-cost`: Spec frame: capacity worksheet, cost, lane and clock registry, evaluation policy, glossary and program text

**Brief.** Owns the spec-wide registries that need a single writer: the B2 worksheet (CT-064), K4's price book, the B3 lane and clock registry, K1 gate policy, K2's SLO and drill catalogues and the glossary. Under Q-41(c), regenerate the worksheet once, after the other clusters hand in their DI deltas. Until then worksheet values lead, with K4's reconciled values beside them (OQ-390). Q-41(f) items 2–6, 8 and 9 each become one ADR here (items 1 and 7 sit in removal-compliance), for G2 to ratify. ADR-060 rules the HD-9 boundary once for every plane. Q-41(a), (b) and (d) concern material omitted from the public edition. Q-41(e) needs a record only. Q-37's public-readiness rules apply: no private material and no local absolute paths.

**Items:** 107 (CF 24, OQ 39, X1 5, synthesis 27, §Q 12).

| ADR | Topic | Items |
|---|---|---|
| ADR-054 | Capacity worksheet v2 and HLD v2 §6.2 (applies Q-41(c)): one regeneration from the DI deltas every cluster hands in, named populations, the design-point mix, the LLM token line and self-hosted lane, the superseded cost row | Q-41c, OQ-390, CF-005, CF-015, OQ-057, Y11-X11, CF-202, Y11-X5, CF-144, Y9-X3, Y11-X8, OQ-287 |
| ADR-055 | Cost conventions and the price book: booked vs used GPU-hours, lifecycle migration cost, ACU and price placeholders, storage proration | X1-G-62, CF-092, Y12-X1, Y9-X14, OQ-268, CF-201, Y9-X15, CF-080 |
| ADR-056 | Region-loss posture and availability target (Q-41(f) working default, item 2): EU spillover at 99.9% for C0, with K4's replica lever tied to it | Q-41f-2, CF-193, OQ-368, Y11-X7 |
| ADR-057 | Commitment posture (Q-41(f) working default, item 8): the 55_K4 D2 portfolio and Capacity Block pricing | Q-41f-8, OQ-380, OQ-143, Y5-X11 |
| ADR-058 | Premium synthesis SKUs (Q-41(f) working default, item 9): class S within Exa-like prices | Q-41f-9, OQ-381 |
| ADR-059 | Lane and clock registry v2 (INV-7): acquisition lanes and clocks, the KE lane chain L8 → (L9) → L10 → L6 (→ L7), vendor L2, `t_mod`, per-lane SLIs and drills, drill-id prefixes | Y3-X4, Y6-X2, CF-228, X1-G-43, OQ-117, X1-G-65, Y3-X7 |
| ADR-060 | HD-9 boundary across planes: configuration vs training for fitted scalars, calibrators, wrappers, centroids and rotations, and the scope of G1 B8's ≤ 1.5B cap | OQ-053, OQ-102, OQ-120, OQ-173, OQ-184, OQ-198, OQ-223, OQ-250, OQ-320, OQ-326, Y6-X7, OQ-185, Y6-X8 |
| ADR-061 | Judges above the write-pool cap (Q-41(f) working default, item 3), behind the Q-30 gateway | Q-41f-3, OQ-356 |
| ADR-062 | The comparison adapter (Q-41(f) working default, item 4): designed, run only under an explicit grant | Q-41f-4, OQ-357 |
| ADR-063 | Label capacity and human effort as parameters (Q-41(f) working default, item 5), with F3 review and F6 audit hours consolidated | Q-41f-5, OQ-358, OQ-186, OQ-222, Y6-X10 |
| ADR-064 | Opt-in evaluation logs (Q-41(f) working default, item 6): C2, region-confined, never default; consent scope for randomised plans | Q-41f-6, OQ-239 |
| ADR-065 | Evaluation gate evidence: judge-only gates, the freshness census, eval retention roots vs pins, one activation precondition list per artifact kind, gate-health alarms | CF-188, OQ-359, CF-189, CF-190, Y11-X6, Y11-X4 |
| ADR-066 | One glossary with a lint: homonyms (projection, window, statement, KE claim, attempt, held, verify) and shared worksheet names | CF-121, CF-134, CF-150, X1-G-39, CF-151, CF-226, X1-G-40, Y9-X17, Y9-X2, CF-149 |
| ADR-067 | *(omitted from the public edition)* | Q-41a, Y12-X3, Q-41b, Q-41d, OQ-040, CF-206, Y12-X5, Y12-X4, Y12-X7, Y12-X8, Y12-X9, CF-078, OQ-391, OQ-024, OQ-022 |
| ADR-068 | Register and program-text closures (records Q-41(e) and the §Q answers still marked open in the registers) | Q-41e, CF-203, CF-204, CF-027, CF-007, OQ-007, OQ-008, OQ-009, OQ-019, OQ-021, OQ-028, OQ-029, OQ-276, Y4-N10, Y11-X10 |

**Contracts owned (28):** CT-019, CT-020, CT-064, CT-214, CT-340…CT-355, CT-357…CT-360, CT-372…CT-375.
Placed by seam: CT-214 (F6 gate record adopted by K1 as CT-345).

**Invariants checked end to end (17):** INV-7, INV-23, INV-169…INV-179, INV-188…INV-191.

**Ratify or close (not counted):** —.

**Register aliases of the X1 items (update together):** X1-G-39 facet of CF-150; X1-G-40 = CF-226; X1-G-43 = CF-228; X1-G-62 = OQ-429; X1-G-65 = OQ-432.

## 4. Cross-cluster dependencies and order

1. **Blockers first.** ADR-026 handles X1-G-01, the entity-page renderer, and ADR-016 handles X1-G-02, the T0 in-place switch (58_X1 Verdict 2 and 8).
2. **Identity and vocabulary before consumers.** Two dataflow ADRs come first:
   - ADR-008 (`doc_key`) precedes ADR-049's enforcement table and ADR-015's carry-forward keys.
   - ADR-009 (materiality) precedes ADR-031 (the FC-1 emission predicate) and ADR-051 (corrections).
3. **Renderer provenance feeds removal and attribution.** ADR-026 must require per-field `support_sources` before ADR-049 adopts 58_X1 D-R1 and before ADR-027 gives the ContextPack a KE item kind.
4. **Binding rules agree.** ADR-016 (the T2 transition binding rule) and ADR-034 (`h_min` per region) are ratified together.
5. **Defaults constrain mechanisms.** ADR-064 (opt-in eval logs) constrains ADR-017's dark reads (X1-G-36). ADR-048 (removal authority) fixes the CT-071 enum and the CT-155 regional stream before ADR-049 cites them.
6. **Numbers last.** Every cluster's DI deltas, and ADR-019's pool restatement, precede ADR-054 (worksheet v2) and ADR-055 (cost conventions). ADR-066 (glossary lint) runs after the naming ADRs (ADR-008, ADR-027, ADR-040, ADR-045) have fixed their terms.
7. **Operator exposure stays small.** The low-stakes q-candidates (X1-G-15, X1-G-19, X1-G-22) and the Q-12 fidelity probes (X1-G-23, X1-G-55, OQ-263, OQ-264, OQ-334, OQ-247) are batched into one G2 list. No item contradicts a ruled HD or §Q, so no Q-25 interrupt arises (58_X1 Verdict 1).

## 5. Verification

- **Items.** All 520 ids, from five sources (149 + 149 + 139 + 65 + 18), each appear in exactly one cluster. All 75 alias pairs are co-located, which leaves 445 distinct issues.
- **Contracts.** CT-001…CT-377 are partitioned with none missing and none duplicated.
- **Invariants.** INV-1…INV-191 are partitioned the same way.
- **ADRs.** ADR-001…ADR-068 are contiguous, and the next free id is ADR-069.
- **Q-7.** Technologies appear only as roles (for example "low-latency KV" for CF-002), and the product choice is deferred to X3.
- **Q-37.** The plan meets the public-readiness rules: no private material and no local absolute paths.

