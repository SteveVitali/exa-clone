# ADR-017: Migration capacity, gate time and eval frames as one impact-plan schema (58_X1 DC-7)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30; the bake window records the OQ-155 working default; ratified at G2)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1e-06, REQ-X1e-07, REQ-X1e-08, REQ-X1e-09, REQ-X1e-12; REQ-E3-22, REQ-E3-08 and REQ-E3-10 (amended here); REQ-K4-18; REQ-E5-06, REQ-E5-07, REQ-E5-09; REQ-E5-10 and REQ-E5-27 (amended here); REQ-K1-19, REQ-K1-29; REQ-F5-24; REQ-X1-05 (the KE slot only); INV-6, INV-57, INV-59, INV-173
- **Spec:** Part VI (Data platform: the E5 controller and the E3 batch plane); Part XII (Cross-cutting: K1 evaluation, K4 cost); Part VII (Knowledge Engine: the KE slot)

## Context

Walk (e) found that the migration's money, gates and evidence are not budgeted as one plan. 58_X1 groups them as DC-7: "pool, gate time, frame and dark-read eligibility are one impact-plan schema" (`58_X1` §3.5).

- **X1-G-33 / OQ-409.** No pool runs dual-write, which needs ≈ 170 GPUs mean and ≈ 221 at the 1.3 peak factor, then ≈ 99 for T0 + T1 in the bake:
  - fresh classes hold reserved shares (`26_E3` D6);
  - lent GPUs never run `dual-write` (`26_E3` D7; REQ-E3-10);
  - troughs (≈ 83 GPUs) already serve the deferrable queue;
  - the 2,048-GPU block is consumed by the backfill and ends at 96 h of a 197 h lifecycle.

  Pricing dual-write at on-demand list breaks REQ-K4-18. The figure assumes reading (a) of X1-G-04, embedding after admission (`58_X1` F8).
- **X1-G-34 / CF-223.** `28_E5` D3 gives the staged gates G-T0 and G-T1 0 h and `verifying` 12 h. K1's M class needs the full suite with human-labelled diffs, typically ≤ 48 h (`52_K1` D2, D15). Either the block idles (≈ $12.2k/h) or the backfill runs speculatively.
- **X1-G-35 / OQ-410.** No frame exists for a paired A-vs-B replay. K1's open frames are month-old releases in space A (`52_K1` D3). Re-embedding their document versions would cost ≈ 41k GPU-h.
- **X1-G-36 / CF-224.** `28_E5` D3 and REQ-E5-27 run dark reads on ≤ 1% of non-ZDR executions through the pin pool. K1 allows shadow execution on opted-in traffic only, at 0.1% (`52_K1` D11, REQ-K1-29). Q-41(f) item 6 keeps opt-in eval logs as the working default: per tenant, at C2, region-confined, never on by default (OQ-071; ADR-064). The pin pool serves registered pins, and a staged release is not a pin (`39_G5` D7).
- **OQ-155.** The bake is stated three ways: ≥ 30 days in `36_G2` §6.8 step 6 and `39_G5` §6.6, 72 h on T0 + T1 in `28_E5` D4, and a 24 h post-activation bake in `52_K1` D11 (5).
- **X1-G-58 / OQ-426.** E3 lets a model set leave rotation 30 min after the hot window (`26_E3` D3; REQ-E3-08). A minutes-scale rollback during the bake needs M_A at `floor_met` in every region.
- **X1-G-59 / OQ-427.** INV-59's archive covers 7-day pins only. K1 frames (30–60 d) and frozen cuts rooted before cutover need M_A's encoder, codebooks and segments for longer.
- **X1-G-60 / OQ-428.** The KE's D+1 build (≈ 2.1k GPU-h) and its blue/green replica have no slot in the timeline (`33_F5` §7.7, D11).
- **X1-G-61 / CF-229.** `36_G2` §6.8 sizes the backfill at ≈ 1,080 GPUs for ≤ 7 days, echoed in `Y7` §6.5. `26_E3` D8 and `28_E5` D3 plan a 2,048-GPU, 4-day block.

Rates on price book v2 (ADR-075; GCP us-central1): on-demand $11.06, reserved block (DWS calendar mode) $5.20 and 3-year committed $4.86 per H100-hour. Price book v1 (`55_K4` F4 table, D2, D9) was $6.88, $5.97 and $2.97. Migration capacity is planned against block or idle-committed rates (REQ-K4-18). A full re-embed always needs operator approval, because the threshold is $150k. On v1, blocks could not exceed 2,048 GPUs across all blocks, lasted 1–14 days or multiples of 7, and terminated 30 min before the end (`26_E3` F12). On GCP, a calendar-mode request reserves 1–80 GPU VMs (≤ 640 H100s) for 1–90 days, starts ≥ 87 h after the request and takes no CUD, so the 2,048-GPU block is ≥ 4 requests; a whole-GPU-total ceiling was not read (UNVERIFIED). ADR-016 fixes the cutover mechanics that this ADR budgets.

## Decision

**1. Write class and pool by bindability (X1-G-33; REQ-E3-10 and `26_E3` D8 amended).**
- A generation's streaming writes are fresh-class in every tier while it is bindable in any region (ADR-016 point 6). They are `dual-write` while it is staged or only a rollback target.
- `dual-write` work for a generation that is not bindable anywhere may run on block, trough **and lent** GPUs, scheduled above `repair`. Lag only delays parity or rollback, never serving. Read isolation is unchanged: batches of 32,768 tokens and reclaim within 1 s soft / 2 s hard (INV-57).
- Fresh-class work stays off lent GPUs and spot. For `W_both` only, a second fresh generation may run on a fixed-end reservation booked to end ≥ 12 h after the planned last regional cutover. At end − 2 h the controller either completes the last cutover or reverts the region (ADR-016 point 6).
- **Plan of record at the design point** (E5 arithmetic; reading (a) of X1-G-04):

  | Interval (h) | Generation that needs writes | Class | Pool | Rate | GPU-h |
  |---|---|---|---|---|---|
  | 0 → ≈ 96 (block) | B, staged | `dual-write` | troughs + lending; block slack absorbs peaks | idle committed $4.86 (v1 $2.97) | ≈ 16.3k |
  | ≈ 96 → ≈ 143 (verifying) | B, staged | `dual-write` | troughs + lending (fallback: a follow-on reservation) | $4.86 (v1 $2.97) | ≈ 8.0k |
  | ≈ 143 → ≈ 174 (`W_both`) | the second bindable generation | fresh | follow-on reservation, 28 instances (≈ 224 GPUs) × 2 days | block $5.20 (v1 $5.97), 10.75k booked | ≈ 5.3k used |
  | ≈ 174 → ≈ 246 (bake) | A, rollback target, T0 + T1 (≈ 99 mean) | `dual-write` | troughs + lending | $4.86 (v1 $2.97) | ≈ 7.1k |

  In total that is ≈ 36.7k GPU-h ≈ $208k on price book v2 (≈ $157k on v1), against ≈ $195k at v1 list in `28_E5` D3. The cutover is scheduled after an off-peak catch-up, so that parity holds (REQ-E5-06).

**2. The block (X1-G-61; CF-229).**
- The plan of record stays **2,048 GPUs for 4 days** (`26_E3` D8; DI-252). The block is the smallest whole-day booking whose usable GPU-h (booked minus the 30-min drain) cover the backfill, the KE entity vectors and the codebook samples, within the 2,048-GPU ceiling:
  - booked: 196,608 GPU-h, ≈ 195.6k usable;
  - needed: 181.3k + ≈ 2.1k + ≈ 0.5k;
  - slack: ≈ 11.7k GPU-h, which absorbs dual-write peaks and spill from the screens.
- `36_G2` §6.8 step 3's ≈ 1,080 GPUs is recorded as **the minimum fleet for a 7-day backfill window** (181,309 ÷ 168 h), not as the plan. `Y7` §6.5 follows this text.

**3. Gate time (X1-G-34; CF-223; REQ-X1e-07).**
- **G-T0 and G-T1 are screens, not activation gates.** Nothing activates at them, and INV-K1-a binds activations only.
  - Each screen runs ≤ 4 h of wall time (PROPOSED) on a closed-corpus frame plus a tier-restricted live-cut frame (point 4), with judge labels and the PPI rectifier (`52_K1` D6).
  - The backfill continues speculatively during a screen. The amount at risk is bounded by the screen's wall time: ≤ 4 h × 2,048 ≈ 8.2k GPU-h ≈ $49k at the block rate.
  - A failed screen aborts. B stays inactive, and the rest of the reservation is redirected (REQ-E5-07).
- **`verifying` is the M-class activation gate** (`52_K1` D2): the full slice suite on live-cut and closed-corpus frames, component reports, the hybrid ablation and human-labelled diffs on every gated slice.
  - Its budget is K1's M-class SLA, **48 h**, which replaces the 12 h of `28_E5` D3 and DI-266.
  - Labelling of T0- and T1-dependent slices may start after G-T1. The controller cuts over as soon as the gate record closes.
  - The candidate bundle (CT-344) includes M_B's `RouterRelease` and `FusionPolicy` (ADR-018).
  - Label hours are reserved in the plan against K1's budget (`52_K1` D15) and the Q-41(f) label-capacity default (ADR-063).
  - This ADR follows K1 D2/D6 (human-labelled diffs for M class) until ADR-065 rules CF-188 / OQ-359.

**4. The A-vs-B frame (X1-G-35; OQ-410; REQ-X1e-08).**
- Space-change gates use a **live-cut frame**: the newest dual-view release (ADR-016 point 1) at the moment the gate opens.
  - It is frozen by a retention root (CT-132) and registered as an `EvalFrame` (CT-342) of mode `live-cut`, carrying both `space_id`s.
  - It mounts on the pin pool under J1 class `BATCH` (`52_K1` D3; `39_G5` D7).
- Dual-write and the parity criterion keep A and B current for the same document versions, so the paired replay compares like with like at no extra embedding cost. Re-embedding a month-old frame would cost ≈ 41k GPU-h.
- Labelling is diff-first (`52_K1` D10), and closed-corpus frames give exact ANN ground truth (CT-314).
- Month-old open frames stay in use for later single-space gates. Each gate record (CT-345) lists its frames with their `space_id`s.

**5. Dark reads (X1-G-36; CF-224; REQ-X1e-09; REQ-E5-27 amended).**
- **Eligibility is ADR-064's policy, cited by id, never restated or widened.** Dark reads run only on requests from tenants whose opt-in covers shadow execution: region-confined, ZDR always excluded, at ≤ K1's shadow rate (0.1%, PROPOSED), aggregates only (INV-173; REQ-K1-19, REQ-K1-29). E5's "≤ 1% of non-ZDR executions" is withdrawn. If ADR-064's consent scope excludes shadow execution (OQ-239), there are no tenant dark reads.
- **The operational checks move to synthetic replay.** Latency, refusals, cache behaviour and capacity of the staged release are measured by replaying K1 query sets at the production class mix (`52_K1` D13). The class mix comes from k-gated, text-free aggregates (`52_K1` D11 item 4).
- **The serving path is the staged replicas** (o1 and o2 in ADR-016's sequence, which are out of tenant rotation), never the pin pool (CT-331). All dark and synthetic reads run outside the response path (REQ-X1e-10).

**6. Bake, rollback floors and archive horizon (OQ-155; X1-G-58; X1-G-59).**
- **The bake (working default; G2 ratifies OQ-155):** 72 h on T0 + T1 after the last regional cutover. T2 contracts at that cutover (`28_E5` D4). The three texts align as follows:
  - `52_K1` D11's 24 h is the online rollback-trigger window after each activation, nested inside the bake, and its triggers stay armed for the whole bake;
  - the "≥ 30 days" of `36_G2` and `39_G5` is A's fp16 retention as content. It is the source for a forward-migration rollback after contract (3.8k–67.7k GPU-h at 1–30 days, `28_E5` D4), not a bake.
- **Rollback floors (REQ-X1e-12; REQ-E3-08 amended).** A model set named as a rollback target on an open migration record keeps `servable ∧ floor_met` in every region until the bake closes. M_A and M_B differ only in the encoder role and the space-keyed artifacts (ADR-018). So the floor is M_A's query encoder warm on ≥ 1 GPU per failure domain in the Q sub-pool, co-resident with M_B's encoder and passing canary probes. This is PROPOSED, and v0 measures it. No new GPU line is expected (≈ 1.2 GPUs busy at peak for one encoder, `40_H1` §2 as cited in X1e W8). If co-residence fails its certificate or latency SLO, the floor costs +1 GPU per failure domain per region for the bake.
- **Archive horizon (REQ-E5-10 amended).** `archive_until(M) = max(contract + 7 d, the latest expires_at of any retention root (CT-132, CT-342) whose release names M)`, capped by K1's 180-day frame ceiling.
  - The archive deployment (one shared GPU per region, no latency SLO, `26_E3` D3) serves M_A's encoder for `BATCH` replays.
  - A's codebooks and segments live as long as those roots, inside purge reach: replays apply the current deny set (`52_K1` D3 item 4; `28_E5` D4).
  - Where frames mount is ADR-065's ruling (CF-190).

**7. The KE slot (X1-G-60; OQ-428; Q-39(d) applied).**
- The D+1 entity vectors (≈ 2.1k GPU-h) are computed on the block during the T1 window.
- The KE's blue/green replica with D+1 (`33_F5` §7.7, D11; REQ-F5-24) must be ready before `verifying` opens, so that the M gate covers the entity-vector slices (QC-10; `36_G2` D2).
- The replica stays until contract, because a rollback to M_A needs D_A.
- It holds the hot set only. `product` entities stay in the warm tier (Q-39(d)), and that tier's dual-generation behaviour is ADR-030's (X1-G-42; REQ-X1-05).
- Its size is ADR-030's re-sized replica. Cost: ≤ $23k per KE region for ≈ 150 h at F5's pre-Q-39(d) rate of +12 nodes ≈ $111k/month.

**8. The impact-plan schema.** CT-157 carries `impact_plan` v2. E2's CT-139 shadow sample fills it, and the plan is rejected unless every field is present:
- `capacity[]`: per interval and per (generation, tier, class), the pool id (block, follow-on reservation, committed reserved share, troughs, lending, or an `on_demand_exception` with its approval), the mean and peak GPUs, the CT-372 rate id and the owner. An interval with no pool, or an on-demand interval without a recorded exception, fails the schema check (REQ-X1e-06; REQ-K4-18).
- `block`: GPUs, days, start date, rate id, residue policy.
- `gates[]`: gate id, class (screen or M, plus the P-class gates of ADR-018), frame ids with `space_id`s, human and judge label hours, wall-time budget, speculation policy and bound, and abort value.
- `dark_reads`: the ADR-064 policy id, rate, the serving path (staged replicas) and the synthetic-replay profile.
- `cutover[]` (from ADR-016): per region, the surge groups per tier, the cohort steps and the `W_both` interval.
- `bake`: tiers, `W_bake`, rollback targets and the floor per region.
- `archive`: `archive_until` per model set.
- `ke_slot`: the D+1 build interval, the readiness deadline and the release time.
- `di_refs` and `cost_refs`: the ADR-054 and ADR-055 rows that the plan instantiates.

## Consequences

- **Timeline v2** (E5 arithmetic): C0 at 0; T0 0.5–4.0; G-T0 screen 4–8; T1 4.0–10.9; G-T1 screen 10.9–14.9; T2 10.9 → ≈ 89 (≤ 96 with spill); `verifying` ≈ 96 → ≤ 144; home transition and ramp ≈ 143–150; second-region transition at ≈ 168–174; bake ≈ 174–246; **contract at ≈ 246 h ≈ 10.3 days**. `28_E5` D3 had 197 h.
- **Cost for ADR-055** (mixed rates, E5 arithmetic): block ≈ $1.17M booked + dual-write ≈ $157k + index surge ≈ $48–64k (ADR-016) + KE replica ≤ $23k ≈ **$1.40–1.41M**. For comparison, `28_E5` gives $1.55M at list and `55_K4` gives $1.37M. ADR-055 owns the headline convention (booked vs used, X1-G-62).
- **DI deltas for ADR-054:**
  - `migration_verify_h` 12 → 48;
  - new `migration_screen_h` = 4;
  - `dual_write_gpus_mean` 170 and `dual_write_gpus_peak` 221, with the pool rule above;
  - `w_both_reservation_gpus` 224 × 48 h;
  - `migration_lifecycle_h` ≈ 246;
  - `migration_bake_h` = 72 and `migration_bake_tiers` = T0, T1 (DI-266 kept);
  - `archive_until` by roots.
- **INV-6** holds: every hour from C0 to contract has a named owner and pool. **INV-57** holds: lent reclaim is unchanged, and only a non-bindable generation's writes are added there. **INV-59** holds: rollback targets keep their floor, and archived sets are served for every root. **INV-173** holds: no dark read runs outside opt-in.
- **Risk.** If lending availability is low at the read peak, B's dual-write lags and the cutover slips. K2 measures `lent_gpu_h_by_hour`, and the plan switches the verifying interval to a follow-on reservation (≈ $56k per 2 days at price book v2's block rate; ≈ $64k on v1).

## Alternatives considered

- **Dual-write pool:**
  - (a) on-demand list breaks REQ-K4-18 and costs the most;
  - (b) a permanent committed dual-write increment of 221 GPUs costs ≈ $9.4M a year at $4.86 (≈ $5.75M at v1's $2.97) for ≈ 4% use at ≤ 2 migrations a year (≈ 74k of ≈ 1.94M GPU-h);
  - (c) carving dual-write out of the block slows the backfill past the 4-day booking, and the next whole-day booking adds ≈ $0.26M (≈ $0.29M on v1);
  - (d) chosen: class by bindability, idle committed capacity for non-bindable writes and one short reservation for `W_both`.
- **Gate time:** (a) idling the block during gates costs ≈ $10.6k/h (≈ $12.2k/h on v1); (b) unbounded speculation spends the abort option; (c) chosen: bounded screens plus a 48 h M gate.
- **Frame:** (a) re-embedding a month-old frame costs ≈ 41k GPU-h; (b) a C0 frame leaves B without the C0 versions of documents that changed during the backfill (≈ 68% of T0 by 96 h at 25%/day); (c) closed-corpus only misses web-scale behaviour; (d) chosen: live-cut dual-view frames plus closed corpus.
- **Dark reads:** (a) E5 as written overrides the Q-41(f) default; (b) dropping operational pre-checks entirely; (c) chosen: opt-in per ADR-064 plus synthetic replay on staged replicas.
- **Bake:** (a) none; (b) every tier for 72 h ($84k); (d) 30 days ($842k, 57% of the migration again); (c) chosen: T0 + T1 for 72 h (`28_E5` D4).
- **Archive:** (a) 7 days only breaks frames and frozen cuts; (b) keeping M_A forever; (c) chosen: by retention roots.

## Revisit trigger

Reopen this decision if any of the following happens:
- ADR-010 adopts reading (b) of X1-G-04 (embedding before admission, ≈ 3.4×). The dual-write lines and the `W_both` reservation then grow to ≈ 580 GPUs, and the pool choice must be redone.
- ADR-064 or G2 changes the opt-in default or its consent scope (OQ-239).
- ADR-065 admits judge-only M-class evidence.
- K2 measures lending plus troughs below the dual-write mean at the read peak on two migrations.
- G2 overrules OQ-155's 72 h.
- ADR-057 moves GPU capacity to owned hardware.
- Block pricing or the 2,048-GPU ceiling changes (price book v2 changed both: ADR-075).
- A migration's M gate exceeds 48 h twice.
