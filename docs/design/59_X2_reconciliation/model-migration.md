# 59_X2 — Cluster `model-migration`: the model plane, model sets and embedding-model migration under live traffic

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X2, cluster 3 `model-migration` (ADR-016…ADR-020) of `docs/research/_meta/X2_plan.md` §3.3
**Researched:** 2026-11-30
**Author:** X2 cluster worker `model-migration` (Opus 5.5, fresh context)
**Depends on notes:**
- walkthroughs: `58_X1` (Verdict, §2 F8, §3.3–§3.6, §4, REQ-X1-*) and `58_X1_walkthroughs/X1e_embedding-migration.md` (whole walk);
- model plane and migration: `28_E5` D3–D5, OQ; `26_E3` D3, D6–D8, F12, REQ-E3-*; `25_E2` D5, D7; `36_G2` §6.8, D2, D10, F1, F3, F4, OQ; `39_G5` §1.1, §1.4, §6.6, D3, D6–D8, D11, REQ-G5-22; `27_E4` D5;
- evaluation, reliability, cost: `52_K1` D2, D3, D11, D15, REQ-K1-19/23/29; `53_K2` D6, REQ-K2-16; `55_K4` D2, D9, F4 table, REQ-K4-18;
- read path and KE: `41_H2` DD3, REQ-H2-03; `40_H1` DD-2, REQ-H1-05/20; `42_H3` REQ-H3-20/22; `11_B1` D9, REQ-B1-13/42; `33_F5` §7.7, D11, REQ-F5-24; `46_I1` §1.3; `43_H4` (`light_ml`);
- D-stream lines: `21_D1` E-3b, E-4e, D4, D7; `22_D2` M-6b; `23_D3` N-13;
- syntheses: `Y4` §9.3; `Y5` §4.2, §6.4, §6.6, §9.3; `Y6` §9.4; `Y7` §9.3; `Y8` §9.3;
- registers: conflicts, open questions, contracts, invariants, design inputs; ledger §Q (Q-1…Q-41).

**Confidence overall:** medium. The mechanisms reconcile the notes' own decisions, and every item has an owner. The numbers are E5 arithmetic over worksheet-derived note values (PROPOSED until v0 measures). Three inputs belong to other clusters: `h_min` per region (ADR-034), the opt-in eval-log default (ADR-064) and the admission-verdict placement (ADR-010).
**Evidence class:** E5 (our analysis over the repository notes and registers; no new external facts). **Retrieved:** 2026-11-30T06:47:15Z (repository snapshot).
**Rulings applied:** Q-38 (HLD v1 frame; C2, C5, B13, B15), Q-39(c) and (d) (on this cluster's paths; (a) and (b) are not touched), Q-41(c) and (f) (items 5, 6 and 8 constrain the ADRs), Q-7 (roles only), Q-37 (no local paths), Q-25 and Q-26 (G2 is non-blocking).

---

## 0. Verdict

1. **All 47 items are disposed of.**
   - 42 are resolved by this cluster's ADRs (a).
   - 1 is already resolved by a §Q ruling (b: Y5-X10 by Q-38 C5).
   - None is deferred (c).
   - 4 go to the operator at G2, each with its working default recorded in an ADR (d: OQ-155, OQ-103, OQ-321, OQ-322). All four were already operator rows. 58_X1 Verdict 9 confirms that the walks left OQ-155 and OQ-322 unchanged.
   - CF-090 is ratified with an amendment, and CF-083 is closed.
2. **Blocker X1-G-02 is resolved by ADR-016.** A space switch is now:
   - a dual-view release in the one lineage;
   - a per-region model-set pointer in the serving directory;
   - activation per replica view profile;
   - an explicit transition rule (Rule T) kept true by `s(r) = max(0, 2·h_min(r) − N(r))` temporary surge groups per tier that does not fit in place;
   - a cohort ramp that serves as K2's change domain.

   **INV-11 holds for every request:** one R, one M, one encode, the KE bound to D(M), and caches keyed on (R, M) or `qcfg_id`. **INV-161 and INV-162 hold when re-read per region and per bindable view** (§3).
3. **ADR-017 turns DC-7 into one impact-plan schema.** It covers:
   - the write class by bindability, with a named pool and rate for every hour;
   - bounded screens and a 48 h M gate;
   - live-cut dual-view frames;
   - dark reads under ADR-064's policy only, plus synthetic replay on staged replicas;
   - the bake, rollback floors, the archive horizon, the KE slot and the block.

   **Dark reads never override the Q-41(f) opt-in default.**
4. **ADR-019 restates the pools once.**
   - Read: ≈ 301–302 provisioned GPUs, replacing 270 and 279.
   - Write: ≈ 540 provisioned and 457 mean at C0; ≈ 672 and ≈ 585 at C1; ≈ 718 and ≈ 627 at C2. The C1 and C2 lines mix hardware classes.
   - One class register (origin × stage) with one protection order.
5. **Numbers leave this cluster only as handoffs.** Every count goes to ADR-054 as a DI delta (§5.1), and every cost to ADR-055 (§5.2). The re-derived lifecycle is **≈ 246 h and ≈ $1.40–1.41M** at mixed rates, against 197 h and $1.55M at list (`28_E5` D3) and $1.37M (`55_K4`).

---

## 1. Disposition table

Decision codes: (a) resolved by this cluster's ADR; (b) already resolved by a note decision or §Q ruling; (c) deferred to a named spec Part; (d) needs the operator at G2, with the recommended default. The disposition vocabulary follows `X2_plan.md` §0.

| # | Item | Source · alias | Decision | Disposition | ADR or citation | What was decided |
|---|---|---|---|---|---|---|
| 1 | **X1-G-02** | X1 blocker · = CF-208 | (a) | amend REQ-G5-22, REQ-E5-08; DI delta | ADR-016 §2, §3, §6 | The headroom check counts every space-dependent byte (T0: 4,640 of 7,726 B/doc). T0 stages on s(r) surge groups. The "T0/T1 rollback in minutes" claim is re-derived per region |
| 2 | CF-208 | CF · = X1-G-02 | (a) | as #1 | ADR-016 | updated together with X1-G-02 |
| 3 | Y7-X17 | Y7 §9.3 · → CF-090 | (a) | amend REQ-G5-22 | ADR-016 §2, §7 | The headroom check names the tier. The T2 NVMe staging fit is confirmed |
| 4 | **X1-G-27** | X1 major · = OQ-407 | (a) | adopt X1e hedge; amend REQ-H2-03 | ADR-016 §3 | Rule T: every model set bindable by a request in the last hot window stays on ≥ h_min(r) in-sync replicas. R_bind is per (region, M). Surge groups keep it true. A `degraded` fallback is allowed only with approval |
| 5 | CF-205 | CF · with OQ-389 | (a) | reconcile both texts | ADR-016 §7 | The switch is atomic per request and ramped per region. The per-replica swap is physical staging under Rule T |
| 6 | OQ-389 | OQ · with CF-205 | (a) | answered | ADR-016 §3, §7 | as #5 |
| 7 | Y12-X6 | — | (a) | *(omitted from the public edition)* | ADR-016 §7 | — |
| 8 | **X1-G-28** | X1 major · = OQ-408 | (a) | adopt X1e option (i); refine INV-161 | ADR-016 §1, §2 | Dual-view releases in one lineage. The per-region model-set pointer lives in CT-327, not in the manifest. No EU freeze and no second lineage. The shadow build becomes `staged` views |
| 9 | OQ-161 | OQ | (a) | adopt for model sets | ADR-016 §3, §4 | Per-request binding of M by cohort within one release. Other structural kinds keep the whole-region default unless both alternatives are bindable at h_min |
| 10 | **X1-G-32** | X1 major · = CF-222 | (a) | reconcile REQ-K2-16 | ADR-016 §4 | For read-set-bound changes the change domain is a request cohort (1 → 10 → 50 → 100%, halt at 6× burn), then a region |
| 11 | CF-222 | CF · = X1-G-32 | (a) | as #10 | ADR-016 §4 | — |
| 12 | **X1-G-29** | X1 major · = CF-219 | (a) | amend CT-134 | ADR-016 §6 | Register `{serving, building? \| retiring?}`, with `retiring = {g_A, tier_predicate, until}` and binding by row scope. Still ≤ 2 live versions |
| 13 | CF-219 | CF · = X1-G-29 | (a) | as #12 | ADR-016 §6 | — |
| 14 | **X1-G-30** | X1 major · = CF-220 | (a) | amend `28_E5` D3 | ADR-016 §6; ADR-019 §1 | A generation is fresh-class while bindable anywhere. The flip that demotes A is withdrawn. One class order |
| 15 | CF-220 | CF · = X1-G-30 | (a) | as #14 | ADR-016 §6; ADR-019 §1 | — |
| 16 | X1-G-63 | X1 minor · = OQ-430 | (a) | adopt | ADR-016 §5 | Cohorts are tenant-sticky within a region. Unpinned tenants may see both model sets during `W_both`, disclosed by the token and announced. No forced pin. `28_E5` D1 re-cited to INV-11 and REQ-B1-13 |
| 17 | **X1-G-33** | X1 major · = OQ-409 | (a) | adopt; amend REQ-E3-10 and `26_E3` D8; DI delta | ADR-017 §1, §8 | Class by bindability. Non-bindable `dual-write` runs on block, troughs and lent GPUs at idle committed rates. A 224-GPU, 2-day reservation covers `W_both`. Every hour has a pool and a rate id |
| 18 | **X1-G-34** | X1 major · = CF-223 | (a) | amend `28_E5` D3 and DI-266 | ADR-017 §3 | G-T0 and G-T1 are ≤ 4 h screens with bounded speculation. `verifying` is the M gate with a 48 h budget |
| 19 | CF-223 | CF · = X1-G-34 | (a) | as #18 | ADR-017 §3 | label load follows ADR-065 (CF-188) and ADR-063 |
| 20 | **X1-G-35** | X1 major · = OQ-410 | (a) | adopt | ADR-017 §4 | Live-cut dual-view frame (new CT-342 mode) plus closed corpus. No ≈ 41k GPU-h re-embed |
| 21 | **X1-G-36** | X1 major · = CF-224 | (a) | amend REQ-E5-27; apply Q-41(f) item 6 | ADR-017 §5 | Eligibility = ADR-064's policy id: opt-in only, ≤ 0.1%, ZDR excluded, region-confined. Synthetic replay covers the operational checks. Staged replicas, never the pin pool. Never overrides the default |
| 22 | CF-224 | CF · = X1-G-36 | (a) | as #21 | ADR-017 §5 | — |
| 23 | OQ-155 | OQ (operator; §Q candidate) | **(d)** | record working default | ADR-017 §6 | **Default:** 72 h on T0 + T1 after the last regional cutover, T2 contracting at that cutover. K1's 24 h is the nested trigger window. G2's "≥ 30 d" is fp16 retention, not a bake. G2 ratifies |
| 24 | X1-G-58 | X1 minor · = OQ-426 | (a) | amend REQ-E3-08 | ADR-017 §6 | A rollback target keeps `servable ∧ floor_met` in every region until the bake closes. Its encoder co-resides in the Q sub-pool |
| 25 | X1-G-59 | X1 minor · = OQ-427 | (a) | amend REQ-E5-10 | ADR-017 §6 | `archive_until(M)` = max(contract + 7 d, the latest retention-root expiry naming M), capped at 180 d. Where frames mount is ADR-065's (CF-190) |
| 26 | X1-G-60 | X1 minor · = OQ-428 | (a) | adopt | ADR-017 §7 | D+1 entity vectors on the block during the T1 window. The blue/green replica is ready before `verifying` and held until contract. The warm tier is ADR-030's |
| 27 | X1-G-61 | X1 minor · = CF-229 | (a) | text alignment | ADR-017 §2 | The 2,048-GPU, 4-day block is the plan. G2's 1,080 is "the minimum fleet for a 7-day window". `Y7` §6.5 follows |
| 28 | CF-229 | CF · = X1-G-61 | (a) | as #27 | ADR-017 §2 | — |
| 29 | **X1-G-31** | X1 major · = CF-221 | (a) | amend REQ-H1-05, REQ-H1-20; retire DI-317's factor | ADR-018 §1 | One encode per execution. `40_H1` DD-2 superseded |
| 30 | CF-221 | CF · = X1-G-31 | (a) | as #29 | ADR-018 §1 | — |
| 31 | X1-G-57 | X1 minor · = OQ-425 | (a) | adopt; REQ-X1e-11 → MUST | ADR-018 §2 | M is complete only with a space-keyed `RouterRelease` and `FusionPolicy`, each P-gated and in the M-gate bundle. A fallback is allowed only if it is what was measured |
| 32 | X1-G-64 | X1 minor · = OQ-431 | (a) | amend REQ-B1-42 text | ADR-018 §3 | `score` is comparable within a model set only. M is visible in the token. The seed vector comes from the bound space |
| 33 | CF-096 | CF · with OQ-159, CF-114 | (a) | adopt `33_F5` | ADR-018 §4 | K = (ts, D(M)); blue/green by replica; `28_E5` D3's in-replica dual maintenance superseded. The (ts, D) carriage is ADR-028's (CF-114) |
| 34 | OQ-159 | OQ | (a) | answered | ADR-018 §4 | as #33 |
| 35 | Y6-X13 | Y6 §9.4 · ↔ Y5-X14 | (a) | record the match | ADR-018 §4; ADR-019 §6 | F5 blue/green and `32_F4` D11 realise E5's offers |
| 36 | Y7-X18 | Y7 §9.3 · → CF-096 | (a) | record | ADR-018 §4 | "One space per release" holds per request |
| 37 | Y5-X4 | Y5 §9.3 | (a) | adopt; amend REQ-E3-12 | ADR-019 §1 | One class register (origin × stage) and one protection order, with `dual-write` between discovery and repair and a repair minimum share |
| 38 | Y5-X2 | Y5 §9.3 · DI-248 | (a) | amend HLD v1 model-plane line; DI delta | ADR-019 §2 | Read pool ≈ 301–302 (Q 6, H 166, L ≈ 90–91, V ≈ 37, LC 0, archive 2) |
| 39 | Y8-X13 | Y8 §9.3 · ↔ Y5-X2 | (a) | as #38; K4 reprices | ADR-019 §2 | — |
| 40 | Y5-X3 | Y5 §9.3 · DI-249 | (a) | adopt DI-249; DI delta | ADR-019 §3 | `write_gpus_continuous` and `write_gpus_provisioned` as separate rows |
| 41 | Y4-N1 | Y4 §9.3 N1 · DI-217, DI-225, DI-234 | (a) | DI delta | ADR-019 §3 | D-stream lines placed by stage and scope tier; hardware classes normalised by ADR-054 |
| 42 | OQ-103 | OQ (operator; q-candidate) | **(d)** | record working default | ADR-019 §4 | **Default:** yes at C2 (≈ 42 H100-class GPUs). The publication OCR backfill (≈ 278k H100-h) is a separate impact plan with operator approval at plan time, never planned at on-demand list. G2 ratifies |
| 43 | Y5-X10 | Y5 §9.3 | **(b)** | close against §Q | Q-38 C5; ADR-019 §5 records the row | E3 owns the model-serving plane. The component register carries E3, E5 and G2 rows |
| 44 | Y5-X14 | Y5 §9.3 · CF-096 instance | (a) | reconcile offers | ADR-019 §6; ADR-018 §4 | Every E3 profile and E5 KE offer is matched against the consumer that now exists |
| 45 | CF-093 | CF | (a) | amend CT-134 lifecycle; fold REQ-E5-13; extend REQ-A6-02 (ii) | ADR-020 §1 | An id-level revocation list, checked at binding, reuse, publication, readiness and evaluation |
| 46 | OQ-321 | OQ (operator; q-candidate) | **(d)** | record working default | ADR-020 §2 | **Default:** permissive OSI licences only (Apache-2.0, MIT, BSD class), applied registry-wide. A licence loss leads to `revoked` plus a forced migration. G2 ratifies |
| 47 | OQ-322 | OQ (operator; q-candidate) | **(d)** | record working default | ADR-020 §3 | **Default:** ≤ 2 planned full re-embeds a year (≈ $2.8M/year at ADR-055's headline), a ceiling of 1 a month, forced migrations outside the budget. G2 ratifies |

**Count:** 47 = (a) 42 + (b) 1 + (c) 0 + (d) 4.

**Ratify or close (not counted):**

| Item | Outcome | Citation |
|---|---|---|
| CF-090 | **ratified with amendment** | `28_E5` D3's T2 per-replica swap is confirmed for the staging fit (B's T2 codes and int8, ≈ 3.7 TB per shard, fit on NVMe; X1e W7). "Within the N+1 floor, no blue/green" is replaced by ADR-016's Rule T and the s(r) surge (ADR-016 §7; REQ-E5-08 amended) |
| CF-083 | **closed** (b) | `26_E3` D8: 4,000 GPUs is a reference-product comparison only, and the plan uses the 2,048 reservable ceiling. Its residual, G2's 1,080-GPU text, is CF-229, closed by ADR-017 §2 |

**Register aliases updated together with their X1 items:**
- OQ rows: OQ-407 (X1-G-27), OQ-408 (-28), OQ-409 (-33), OQ-410 (-35), OQ-425 (-57), OQ-426 (-58), OQ-427 (-59), OQ-428 (-60), OQ-430 (-63), OQ-431 (-64).
- CF rows: CF-208 (-02), CF-219 (-29), CF-220 (-30), CF-221 (-31), CF-222 (-32), CF-223 (-34), CF-224 (-36), CF-229 (-61).

**Related rows cited and ruled elsewhere (no disposition here):**

| Row | Ruled by | Its effect on this cluster |
|---|---|---|
| X1-G-04 | ADR-010 | reading (a) is assumed in all migration figures; a revisit trigger covers reading (b) |
| CF-089 / Y5-X5 | ADR-011 | the T0 required view and its hold |
| CF-114 | ADR-028 | carriage of K = (ts, D) |
| X1-G-42 | ADR-030 | the warm tier across D |
| Y8-X6, OQ-346 | ADR-034 | h_min per region; binding below h_min |
| X1-G-62, CF-092 | ADR-055 | the headline cost convention |
| OQ-380, OQ-143 | ADR-057 | commitment posture |
| OQ-326 | ADR-060 | centroid fitting under HD-9 |
| label capacity | ADR-063 | label hours reserved for the M gate |
| OQ-239 | ADR-064 | the opt-in eval-log default and its consent scope |
| CF-188, OQ-359, CF-190, OQ-360 | ADR-065 | gate evidence; eval retention roots vs pins |

---

## 2. Single-owner interface table (18 contracts)

Producer-owners start from the register's producer column and owner note (`registers/contracts.md`). Each contract has exactly one owner row.

| CT | Interface | Producer (owner) | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-016 | Model gateway API: one envelope with typed profiles (`encode`, `score`, `highlight`, `classify`, `generate`); `ExecContext` (deadline → queue timeout, criticality → priority); refusal codes; no substitution | E3 model-serving plane (Q-38 C5) | E2 workers (D1–D3 and embedding columns), H1 query encode, H4 rerank, H5 highlights, I1 `verify`, I4 LLM lanes, C6 live encode | E3 | proposed; offers reconciled (ADR-019 §6); one encode per execution (ADR-018 §1) |
| CT-141 | Model registry entry: content-addressed, licence-gated, mirrored per region | E3 | G2, H4, H5, F2, D1–D3, E2, K1, K3 | E3 | proposed; `revoked` state and the licence record (ADR-020 §1, §2) |
| CT-142 | Serving profile: model + task, template, truncation, batching, engine class | E3 | callers, K4 | E3 | proposed; refined by CT-234 (`43_H4`) |
| CT-143 | Runtime descriptor (hash of everything below the weights that changes numerics) | E3 | K1 harness (certificates), E2 bindings, K1 | E3 | proposed; revocable (ADR-020 §1) |
| CT-144 | Model set `M`: content-addressed set of roles | E3 registry (role choices by G2, H1, H3, H4, H5, I1) | G5 manifest, H2 read set, K1, F5 (D(M)) | E3 | proposed; ≤ 2 bindable per release (ADR-016 §1); space-keyed `RouterRelease` and `FusionPolicy`, plus `light_ml` (ADR-018 §2) |
| CT-145 | Regional readiness report (`servable ∧ floor_met` per M per region) | E3 | G5 P3, H2, K2, E5 | E3 | proposed; rollback-target floor through the bake (ADR-017 §6); a revoked model makes M not servable (ADR-020 §1) |
| CT-146 | Batch execution contract (CT-135 → CT-136 with `runtime_cert_id` and canary rows) | E3 workers | E2 commit authority | E3 | proposed; items tagged `(origin, stage)` (ADR-019 §1) |
| CT-147 | Pool pressure (age-based signal) | E3 | E2 planner, C2 scheduler, K2 (composed into CT-152) | E3 | proposed; per (stage, origin, region) (ADR-019 §1) |
| CT-148 | GPU usage record per owner | E3 | I4 ledger, K4, K2, E5 (plan vs actual) | E3 | proposed; carries pool id, CT-372 rate id and `(origin, stage)` (ADR-017 §8; ADR-019 §1) |
| CT-157 | Migration record: fenced CAS + `op_id`, ≤ 2 live versions, modes, gates, per-region cutover, bake, contract | E5 controller | E2, G5, E3, K1, K2, K4, J | E5 | proposed; `impact_plan` v2 (ADR-017 §8); per-region cutover plan and pointer moves (ADR-016 §3, §4) |
| CT-158 | Migration events (via the CT-153 outbox; at-least-once, stable ids) | E5 | as CT-157 | E5 | proposed; new events: `surge_ready`, `cohort_step`, `pointer_moved`, `ramp_halted`, `retiring_narrowed` (ADR-016) |
| CT-159 | Repair order: defect predicate, containment, scope, materiality; KE withdrawal basis `extractor_defect` | E5 | E2 planner, F2/F4, K1, K2 | E5 | proposed; containment writes the revocation list (ADR-020 §1) |
| CT-165 | Schema version register: live versions, readers, oldest live root | E5 | producers and readers | E5 | proposed; counts `retiring` inside ≤ 2 live versions (ADR-016 §6) |
| CT-305 | `EmbeddingSpace` descriptor (immutable, content-addressed; a new space is a migration) | G2 (registered in E3's registry) | G3, G5, H1, H3, F5, K1, E3, E5 | G2 | proposed; revocable (ADR-020 §1) |
| CT-306 | `DocEmbedding` / `PassageEmbedding` derived-column rows (`artifact_key = H(space_id, input_digest)`, `carry_forward_of`) | E2 derived-column dataflow. G2 defines the schema; E3 workers write candidates through E2's commit authority | G3, F5, K1, E5 | E2 | proposed; one artifact per space; `retiring`-scope binding (ADR-016 §6) |
| CT-307 | Encode profile on CT-016 (roles query, document, passage) | E3 | write pool, H1, H3, C6 path | E3 | proposed; refuses uncertified or revoked runtimes (ADR-020 §1) |
| CT-308 | `EquivalenceCertificate` (probe-set proof per (space, runtime)) | **K1 harness** (placed by seam) | E3 admission, G5 publication check | K1 | proposed; K1 confirmed as producer (REQ-K1-23); thresholds remain OQ-325 |
| CT-309 | `QueryEncoderConfig` (`space_id`, `qcfg_id`; changeable without re-embedding) | G2 | G5 manifest `models`, H1, H3 | G2 | proposed; one per bindable model set in a dual-view release (ADR-016 §1) |

**Contract deltas this cluster's ADRs require of contracts owned by other clusters** (these go to their owners; this cluster does not own them):

| CT (owner) | Delta | From |
|---|---|---|
| CT-066 release manifest (G5) | Per migrating view family: generations with `space_id`, `codebook_id`, `index_profile_id` and state `staged \| bindable`. Adds `bindable_model_sets[]` (≤ 2), each with its CT-309 and view list. Closure is checked per set | ADR-016 §1 |
| CT-327 serving directory (G5) | Fenced `model_set_target[r] = {M_from, M_to, f, cohort_key}`; replica view profiles; `R_bind` per (region, M) | ADR-016 §1, §3 |
| CT-075 activation report (serving replicas) | activation per (replica, M) | ADR-016 §2 |
| CT-065 read-set token (gateway/serving) | carries `model_set_id` (already present) and D(M) (with ADR-028) | ADR-016 §5; ADR-018 §4 |
| Result cache (`11_B1` D9) | key adds `model_set_id`, so it becomes (R, M) | ADR-016 §3 |
| CT-134 register (E2) | `retiring` slot with tier predicate; `revoked` lifecycle state; binding clause (e); binding by row scope | ADR-016 §6; ADR-020 §1 |
| CT-139 impact plan (E2) | fills `impact_plan` v2 fields from the shadow sample | ADR-017 §8 |
| CT-151 queues, CT-152 pressure (E4) | one queue per (stage group, origin); pressure per (stage, origin, region) | ADR-019 §1 |
| CT-342 `EvalFrame` (K1) | new mode `live-cut` with both `space_id`s | ADR-017 §4 |
| CT-344, CT-345 (K1) | the bundle includes M_B's `RouterRelease` and `FusionPolicy`; records list frames with `space_id`s; screens are recorded as kind `screen` | ADR-017 §3; ADR-018 §2 |
| CT-218 `RouterRelease` (H1), CT-228 `FusionPolicy` (H3) | exemplars and calibration for one space; α keyed to `(space_id, scoring version)`; P-class gate | ADR-018 §2 |
| CT-202 `KEQuery`, CT-207 FC-4(d) (F5) | binds K = (ts, D(M)); entity-vector artifact keys per space | ADR-018 §4 |
| CT-331 pin replay (G5) | not used for dark reads; serves live-cut frames under `BATCH` | ADR-017 §4, §5 |
| CT-372 price book (K4) | rate ids for the block, idle committed, the `W_both` reservation and index-node surge | ADR-017 §1; ADR-016 |

---

## 3. Invariant table (11) and the INV-11 check

| INV | Statement (short) | Holds end to end | Evidence |
|---|---|---|---|
| INV-57 | Read isolation: write work never degrades read pools beyond the bounded reclaim of lent GPUs | **yes, with ADR** (ADR-017 §1, ADR-019 §1) | Held on walk (e) (`58_X1` §4) and X1a. ADR-017 adds only a non-bindable generation's `dual-write` on lent GPUs, with the unchanged 32,768-token cap and 1 s / 2 s reclaim. Fresh work stays off lent GPUs |
| INV-58 | No silent model substitution | **yes** | X1e W0 and W2: an uncertified runtime is refused, and canaries then quarantine. ADR-018 §2's fallbacks are declared configurations that the M gate measured, not substitutions. ADR-020 §1(d) refuses revoked models |
| INV-59 | Bound model sets are served in region before activation | **yes, with ADR** (ADR-017 §6) | At risk on walk (e) through X1-G-58 and -59. Fixed by the rollback-target floor through the bake and `archive_until` by retention roots. CT-145 gates P3 as before |
| INV-60 | Canary-verified batch outputs | **yes** | Held on walks (a) and (e) (X1e W2: a canary row per batch, quarantine after 2 failures in 10 min) |
| INV-65 | Serving completeness during change | **yes, with ADR** (ADR-016) | At risk through X1-G-02 and -27. Refined to "for every region's bound model set". Parity per tier and region (REQ-E5-06) plus Rule T keep every bindable view complete. An abort is forward |
| INV-66 | At most two live versions | **yes, with ADR** (ADR-016 §6) | Held on walk (e) (view-family lock). The new `retiring` slot is mutually exclusive with `building`, so a third space waits |
| INV-69 | Revoked artifacts are never bound, reused or published | **yes, with ADR** (ADR-020 §1) | Held on walk (e) only conditionally, on CT-134's proposed `revoked` state (CF-093). ADR-020 makes it real at five boundaries |
| INV-108 | Encoder/view agreement | **yes, with ADR** (ADR-018 §1) | Held on walk (e) (`58_X1` §4), but `40_H1`'s text planned two encodes (X1-G-31). One encode per execution, checked by the plan audit |
| INV-154 | Space closure | **yes, with ADR** (ADR-016 §1) | Held on walk (e) (checker; FS-20). With dual-view releases, closure is checked per bindable model set |
| INV-161 | Residency precedes activation | **yes, with ADR** (ADR-016 §2) | At risk through X1-G-02 and -28. **Re-read per region and per bindable view:** a replica activates n for M only when every segment of every view n makes bindable for M on its tier is resident and verified. Activation is reported per (replica, M) |
| INV-162 | Logical release, physical materialisation; a release id never means different content in different regions | **yes** | Held on walk (e). **Re-read per region:** the manifest, with both views, is identical in every region. The per-region model-set choice is directory state (CT-327), not manifest content, and the token's (R, M) identifies what was served. No amendment is needed |

**INV-11, checked for every request** (owned by another cluster, but required by this cluster's brief): **yes, with ADR.**
- ADR-016 §3: one R and one M per request, with hedges and retries only to replicas whose profile serves M.
- ADR-018: one encode per execution, and the KE bound to D(M).
- ADR-016 §3: the result cache is keyed (R, M), and the query cache on `qcfg_id`.
- Pins and cursors carry (R, M) and replay through the pin pool and the archive (ADR-017 §6).

The X1e walk's INV-11 risks (X1-G-27, -28, -31) are each closed.

**Refinements proposed for invariants owned elsewhere:**
- INV-164 (the hot window): "servable, for every model set bound by any request admitted in the window, on ≥ h_min(r) in-sync replicas holding that set's views" (ADR-016 Rule T; X1-G-27).
- INV-173: ADR-017 §5 enforces it for dark reads.

---

## 4. Rulings applied on this cluster's paths (REQ-X1-11 form)

| Ruling | Where it is enforced | Note |
|---|---|---|
| Q-38 C5 (E3 owns the model plane) | ADR-019 §5 component register | closes Y5-X10 |
| Q-38 C2 (G5 decides transport: segment replication) | ADR-016 §1 | B's staged views replicate to the EU before the EU cutover (≈ 123 TB once, ≈ $2.5k) |
| Q-38 B13 (pins ≤ 7 days) | ADR-017 §6 | the archive horizon extends only for retention roots (eval frames, frozen cuts), never for public pins |
| Q-38 B15 (scalar fitting is tuning) | ADR-018 §2, §3 | router calibration, α and the per-space score calibration |
| Q-39(a), Q-39(b) | not on this cluster's paths | — |
| Q-39(c) (T2 recall floor 0.90 under K1 slice gates) | ADR-016 §3; ADR-017 §3 | B's T2 view becomes bindable only with CT-314 R_idx@100 ≥ 0.90 and K1's per-slice gates on T2-served traffic |
| Q-39(d) (products out of the KE hot set) | ADR-017 §7; ADR-018 §4 | the D+1 replica holds the hot set only; the warm tier's D behaviour is ADR-030's |
| Q-41(c) (worksheet values lead) | §5 handoffs | E5 arithmetic on worksheet-derived note values, with K4's figures beside them |
| Q-41(f) item 5 (label capacity) | ADR-017 §3 | M-gate label hours reserved against ADR-063 |
| Q-41(f) item 6 (opt-in eval logs) | ADR-017 §5 | dark reads cite ADR-064's policy id and never widen it |
| Q-41(f) item 8 (commitment posture) | ADR-017 §1 | rates follow ADR-057; idle committed = $2.97 per `55_K4` until then |
| Q-7 | all ADRs | capacity mechanisms appear as roles ("fixed-term burst reservation", "RAM-heavy index nodes"); no technology is chosen |

---

## 5. Handoffs: counts to ADR-054, costs to ADR-055

### 5.1 DI deltas for ADR-054 (worksheet v2)

Proposed values, all E5:

| Row | Value | From |
|---|---|---|
| `t0_space_bytes_per_doc` (structural headroom check) | 4,640 (codes 544 + int8 4,096) of 7,726 | ADR-016 §2 |
| `migration_surge_groups(r, tier)` | `max(0, 2·h_min(r) − N(r))` for tiers over the in-place threshold; T0 14 nodes, T2 28 nodes per group | ADR-016 §3 |
| `migration_surge_node_days` | ≈ 175 per migration | ADR-016 |
| `migration_verify_h` | 12 → **48** (amends DI-266) | ADR-017 §3 |
| `migration_screen_h` | 4 per staged screen | ADR-017 §3 |
| `migration_lifecycle_h` | ≈ 246 | ADR-017 |
| `dual_write_gpus_mean` / `_peak` | 170 / 221, pool by bindability | ADR-017 §1 |
| `w_both_reservation` | 224 GPUs × 48 h | ADR-017 §1 |
| `migration_bake_h`, `migration_bake_tiers` | 72; T0, T1 (DI-266 kept; OQ-155 default) | ADR-017 §6 |
| `ke_bluegreen_replica_h` | ≈ 150, ADR-030's re-sized replica | ADR-017 §7 |
| `archive_until` | by retention roots, cap 180 d | ADR-017 §6 |
| DI-317 dual-encode factor | **retired** | ADR-018 §1 |
| `read_gpus_{q,h,l,v,lc,archive}_{primary,eu}` | Q 3+3, H 141+25, L ≈ 75–76 + 15, V ≈ 37 (split open), LC 0, archive 1+1 → ≈ 301–302 (supersedes DI-248's 279 and HLD v1's 270) | ADR-019 §2 |
| `light_ml_gpus_provisioned` | ≈ 6–7 | ADR-019 §2 |
| `verify_gpus` | ≈ 37 | ADR-019 §2 |
| `write_gpus_continuous` | 457 (C0), ≈ 585 (C1), ≈ 627 (C2) | ADR-019 §3 |
| `write_gpus_provisioned` | ≈ 540 (C0; 388–479 gated), ≈ 672 (C1), ≈ 718 (C2) (DI-249) | ADR-019 §3 |
| `fmt_classifier_gpus`, `select_gpus`, `template_label_gpus_a100`, `pdf_vlm_gpus` | ≈ 8, ≈ 9–10, ≈ 115 (A100-class), ≈ 46 provisioned | ADR-019 §3 |
| `repair_min_share` | 0.10 | ADR-019 §1 |
| `migrations_per_year_budget`, `_ceiling` | 2 and 12 | ADR-020 §3 |

### 5.2 Cost figures for ADR-055 (headline convention is ADR-055's)

E5 arithmetic:

| Figure | Value | From |
|---|---|---|
| Index surge and rollback groups | ≈ 175 node-days ≈ $48–64k per migration at list ($273–364 per node-day from `39_G5` §6.6) | ADR-016 |
| Dual-write | ≈ 36.7k GPU-h ≈ $157k (≈ 31.4k at $2.97 idle committed + a 10.75k GPU-h booked reservation at $5.97) vs ≈ $195k at list in `28_E5` | ADR-017 §1 |
| Block | 196,608 GPU-h booked × $5.97 ≈ $1.17M (booked vs used is X1-G-62's) | ADR-017 §2 |
| KE blue/green replica | ≤ $23k per KE region (F5's pre-Q-39(d) rate) | ADR-017 §7 |
| Lifecycle | **≈ $1.40–1.41M**, ≈ 10.3 days | ADR-017 Consequences |
| Speculation at risk per screen | ≤ 8.2k GPU-h ≈ $49k at the block rate (lost only on abort) | ADR-017 §3 |
| Annual migration budget | ≈ 2 × lifecycle ≈ $2.8M/year | ADR-020 §3 |
| Read pool | ≈ 301–302 GPUs to reprice | ADR-019 §2 |
| Write rows | both rows, plus D-stream lines by scope tier, to reprice | ADR-019 §3 |
| OQ-103 OCR backfill | ≈ 278k H100-h: ≈ $0.74M as registered, ≈ $0.83M at idle committed, ≈ $1.66M at the block rate | ADR-019 §4 |

---

## 6. Additional ADRs needed

None. Every topic in this cluster fits ADR-016…ADR-020. The following handoffs go to ADRs already numbered in other clusters:
- the result-cache key (R, M), to the result-cache owner (ADR-033's cluster);
- the INV-164 refinement, to the G5 invariant owner;
- index-node surge pricing, to ADR-055 and ADR-057.

---

## Open questions

1. **h_min per region** (ADR-034). The EU's surge count (s = 2 at h_min = 2) follows ADR-034's EU rule. *Hedge:* the formula is parametric, and ADR-016 and ADR-034 are ratified together.
2. **Availability of RAM-heavy surge nodes and of lending at the read peak.** Both are unmeasured. *Hedge:* reserve surge nodes with the block. K2 measures `lent_gpu_h_by_hour`, and ADR-017's follow-on reservation is the fallback.
3. **Does consent for opt-in eval logs cover shadow execution?** This is OQ-239, ruled by ADR-064. *Hedge:* tenant dark reads are zero if not, and synthetic replay carries the operational checks.
4. **Cohort ramp hold times and the screen budget** (≥ 30 min per step; ≤ 4 h per screen) are PROPOSED. A v0 rehearsal (REQ-X1-01 (e)) measures them.
5. **q-candidates for G2** (all existing operator rows; defaults recorded): OQ-155 (bake), OQ-103 (PDF/OCR budget), OQ-321 (licence policy), OQ-322 (migration budget and cadence). No new §Q candidate is raised, and no item contradicts a ruled HD or §Q, so no Q-25 interrupt arises.

## Spec requirements emitted

Ids are cluster-local, `REQ-X2MM-n`; the coordinator may renumber them.

1. **REQ-X2MM-01 (MUST)** A release names ≤ 2 bindable model sets, each with its `QueryEncoderConfig` and views, and closure is checked per set. The per-region model-set choice is a fenced directory pointer, not manifest content. *Acceptance:* REQ-X1-07's soak fixture, with home on M_B, the EU on M_A and releases every Δ.
2. **REQ-X2MM-02 (MUST)** Rule T: every model set bindable by a request admitted in the last hot window is servable on ≥ h_min(r) in-sync replicas of its shard groups. Plans add `s(r)` surge groups per non-fitting tier, or carry an approved, alarmed `degraded` fallback. *Acceptance:* 3-replica and 2-replica swap drills never bind below h_min without disclosure.
3. **REQ-X2MM-03 (MUST)** Model-set switches ramp by tenant-sticky cohorts (1 → 10 → 50 → 100%) per region, primary first, and halt on a 6× burn. *Acceptance:* an injected burn halts at the first step (REQ-X1e-13).
4. **REQ-X2MM-04 (MUST)** The exact-repeat result cache keys on (R, M). *Acceptance:* a cross-model-set cache-hit test finds zero hits.
5. **REQ-X2MM-05 (MUST)** CT-134 carries a `retiring` slot with a tier predicate, binding is by row scope, and the slot is mutually exclusive with `building`. *Acceptance:* REQ-X1e-04's bake fixture.
6. **REQ-X2MM-06 (MUST)** A generation is fresh-class in every tier while bindable in any region, and `dual-write` otherwise. *Acceptance:* REQ-X1e-05's backlog drill during the soak.
7. **REQ-X2MM-07 (MUST)** The impact plan v2 names a pool and rate id for every hour and every (generation, tier, class), gates with wall time and frames, the dark-read policy id, the bake, the archive and the KE slot. *Acceptance:* the schema check rejects an unowned or unexcepted on-demand interval (REQ-X1e-06).
8. **REQ-X2MM-08 (MUST)** Staged gates are screens of ≤ 4 h with bounded speculation. The M gate has 48 h on live-cut and closed-corpus frames, and gate records list frames with their `space_id`s. *Acceptance:* a rehearsal records gate wall times against the plan (REQ-X1e-07, -08).
9. **REQ-X2MM-09 (MUST)** Dark reads run only under ADR-064's policy id, on staged replicas, outside the response path. Operational checks use synthetic replay. *Acceptance:* the eligibility lint finds no dark read outside opt-in (REQ-X1e-09).
10. **REQ-X2MM-10 (MUST)** A rollback target keeps `servable ∧ floor_met` in every region through the bake, and `archive_until(M)` follows retention roots. *Acceptance:* a rollback drill at bake hour 70 activates without warm-up, and a frame replay on day 30 binds M_A.
11. **REQ-X2MM-11 (MUST)** One encode per execution. M is complete only with a space-keyed `RouterRelease` (and `FusionPolicy` where CC is enabled), each P-gated. *Acceptance:* a plan audit across a migration finds one encode per trace, and the checker refuses an incomplete M_B.
12. **REQ-X2MM-12 (MUST)** KE requests bind K = (ts, D(M)). *Acceptance:* a fixture with a generation g+1 query against D_g is refused or routed to D_{g+1}.
13. **REQ-X2MM-13 (MUST)** One class register (origin × stage) and one protection order, with `repair` ≥ 10% of non-reserved capacity. *Acceptance:* a write-pool backlog drill during a migration shows no serving generation and no repair starved.
14. **REQ-X2MM-14 (MUST)** Revocation is checked at binding, reuse, publication, readiness and evaluation. *Acceptance:* REQ-A6-02 (ii) extended.
15. **REQ-X2MM-15 (SHOULD)** The licence gate re-runs at registration and when each migration enters `proposed`. A licence loss produces a forced-migration plan with a deadline. *Acceptance:* a registry fixture with a changed licence opens a migration record.

## Register deltas

- **Sources:** none new. The inputs are repository notes and registers only.
- **Claims** (E5; model plane / indexing; 2026-11-30):
  - CL-X2MM-1: a T0/T2 space swap without dual residency needs `2·h_min − N` extra replicas per tier to keep both spaces bindable on h_min.
  - CL-X2MM-2: the re-derived lifecycle is ≈ 246 h and ≈ $1.40–1.41M at mixed rates.
  - CL-X2MM-3: the restated read pool is ≈ 301–302 provisioned GPUs.
- **Glossary:** dual-view release; bindable model set; `model_set_target`; view profile; Rule T; surge group; cohort ramp; `W_both`; `retiring` slot; screen (gate kind); live-cut frame; `archive_until`; revocation list; origin × stage class register.
- **Contracts:** §2 status updates for the 18 owned CTs, plus the cross-cluster deltas table for their owners.
- **Invariants:**
  - INV-161 refined (per region and per bindable view);
  - INV-65 refined (every region's bound model set);
  - INV-164 refinement proposed;
  - INV-57, -58, -59, -60, -66, -69, -108, -154 and -162 confirmed end to end (§3); INV-57…INV-60, INV-65, INV-66, INV-69, INV-108, INV-154, INV-161 and INV-162 move from candidate to ratified with ADR, Proposed until G2.
- **Conflicts:**
  - CF-205, CF-208, CF-219, CF-220, CF-221, CF-222, CF-223, CF-224 and CF-229 → resolved by ADR-016, ADR-017 or ADR-018 (Proposed);
  - CF-093 → ADR-020;
  - CF-096 → ADR-018;
  - CF-090 → ratified with amendment (ADR-016);
  - CF-083 → closed.
- **Open questions:**
  - OQ-161, OQ-389, OQ-407, OQ-408 and OQ-430 → ADR-016;
  - OQ-409, OQ-410, OQ-426, OQ-427 and OQ-428 → ADR-017;
  - OQ-159, OQ-425 and OQ-431 → ADR-018;
  - OQ-155, OQ-103, OQ-321 and OQ-322 → working defaults recorded (ADR-017, ADR-019, ADR-020), G2 ratifies.
- **Risks:**
  - surge-node availability at booking (owners G5, K4);
  - lending shortfall at the read peak delaying parity (owners E3, K2);
  - the EU needing 2 surge groups at h_min = 2 (owner ADR-034).
- **Design inputs:** §5.1 (to ADR-054). Retire DI-317's dual-encode factor. Amend DI-266's verify hours.
