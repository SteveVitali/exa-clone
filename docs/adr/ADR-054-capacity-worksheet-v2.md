# ADR-054: Capacity worksheet v2 and HLD v2 §6.2 (applies Q-41(c)): one regeneration from every cluster's DI deltas, named populations, the design-point mix, the LLM token line and self-hosted lane, the superseded cost row

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-B2-01, REQ-B2-02, REQ-B2-15, REQ-B2-16, REQ-A7-05, REQ-K4-07, REQ-K4-19, REQ-K4-20; INV-23, INV-191
- **Spec:** Part II (requirements and capacity model); App. H (capacity worksheet); Part III (HLD v2 §6.2, the per-plane numbers)

## Context

**Reconciles:** Q-41(c), OQ-390, CF-005, CF-015, OQ-057, Y11-X11, CF-202, Y11-X5, CF-144, Y9-X3, Y11-X8, OQ-287. Cluster `frame-capacity-cost` (`docs/research/_meta/X2_plan.md` §3.9).

The B2 worksheet (CT-064: `docs/design/capacity/assumptions.csv`, `capacity.py`, `capacity_output.md`; `13_B2`) is the single source of capacity numbers (REQ-B2-02). Since G1 it has not been regenerated. Four kinds of drift have built up.

1. **Stream deltas outside the worksheet.** Every W2/W3 note proposed worksheet rows as design inputs, under REQ-B2-02/15/16, without editing the worksheet. The design-inputs register held **118 DI rows** targeting B2 with disposition `proposed` at the 2026-11-30 snapshot (among them DI-464…DI-475 from the K stream and DI-481…DI-486 from `58_X1`). `55_K4` §1.4 reconciles B2's $8.25M list infrastructure to **≈ $8.68M** by synthesis arithmetic. The arithmetic covers the write pool provisioned at 540 GPUs (+$0.48M), extraction focus windows (−$0.51M), the read pool restated (+$0.12M), fetch and KV fleets (+$73k), the new KE lines (+$0.20–0.23M) and history tiering (≈ +$0.05M). That figure is not in the worksheet.
2. **Populations named three ways.** Exa's counts differ by source and date: people 1B+ vs 300M+, companies 70M+ vs 30M+, papers 350M vs 500M, pages 100B vs 130B+, history "> 400B snapshots" vs ≈ 700B crawl rows (CF-005, CF-015). The worksheet's KE rows use names that the F stream uses for other populations (Y12-X2; ADR-021).
3. **The LLM line.** B2 counted all agentic LLM work as unpriced tokens ("tokens, not GPUs"). `45_I4` then proposed a self-hosted bulk lane of ≈ 65–108 GPUs sized on B2's 2.0×10⁶ tok/s Websets line (CF-144). `55_K4` D3/D6 resolved the mix: self-host only flat, concurrency-bound load on committed GPUs (Websets Stage 1). I3's cascade then puts ≈ 1.36×10⁶ tok/s on Websets (≈ 1.17×10⁶ small tok/s on the lane) and ≈ 7.77×10¹¹ tokens/day in total (−3%). That makes the lane ≈ 38–63 GPUs (≈ 19–32 at I3's target cascade). The synchronous share rises from 0.72 to ≈ 0.79, above I4's `llm_quota_interactive_floor` of 0.70 (Y9 §6.8, X-3; Y11 X-8). K4's $361k external and $163k self-hosted lane figures are therefore upper bounds. One provider's top self-serve tier is ≈ 56× too small at the mean, so capacity rests on negotiated contracts with at least two providers plus the self-hosted lane (`45_I4` §1, F7; OQ-287).
4. **The frozen cost row.** HLD v1 (`Y2` §6.2) states "$8.25M/month ≈ $0.79 per 1k requests … LLM unpriced". G1 B10 asked K4 to price the tokens. `55_K4` did so: ≈ $2.54M/month on D3 routing, ≈ $11.2M/month total COGS at list and ≈ $6.9M committed. It also tested thesis T9 and found it only partly confirmed, because the serving-index RAM fleet is the largest infrastructure line (CF-202; `55_K4` DD7). Y11 X-5 lists K-stream hand-offs that no row priced: judge tokens, eval frames, the comparison adapter, telemetry compute and a US standby read region. `Y11` §6.6 does the labelled arithmetic for them.

Q-41(c) rules that the worksheet is regenerated once, at X2. Until then the spec leads with worksheet values and shows K4's reconciled values beside them (OQ-390). Q-38 accepted G1 B6, the design-point load of 4,000 req/s mean and 10,000 peak with the §6.2 surface mix, "until K1 measures a mix" (OQ-057). `52_K1` D14 makes that measurement priority 1 of the v0 campaign.

## Decision

1. **One regeneration, one writer.** Worksheet v2 is produced in **one change set**, after every X2 cluster's ADRs have landed. Each line of the change set cites the ADR that disposed of it.
   - **Inputs.** (a) The B2-targeted `proposed` DI rows, each applied only as its owning cluster's ADR disposes of it (adopt, amend or reject). For DI-only items, the owning cluster file disposes of it instead. (b) The DI deltas that cluster ADRs hand to this ADR. Examples are ADR-019's pool restatement, ADR-014's T2 tier tally, ADR-016/ADR-017's dual-write pool (DI-483), ADR-021's population renames, ADR-025's KE folds, ADR-030's `product` exclusion from the KE hot set (Q-39(d)), and ADR-045's Agent, Monitor and Answer sizing rows. (c) The `acquisition-storage` cluster's DI-only items (CF-052, CF-055, CF-056, CF-058, CF-063, CF-207, Y3-X5), which that cluster hands over without an ADR of their own.
   - **Procedure.** Edit `assumptions.csv` (value, unit, E-class, source, rationale, disposing ADR), run `capacity.py --check`, and regenerate `capacity_output.md` (REQ-B2-02).
   - **Application order.** Populations, then load mix, then per-plane derivations, then pools, then cost, then sensitivities and the K4 lever table (REQ-K4-20).
   - **Unapplied deltas.** A DI that no ADR disposes of is not applied. The output lists it under "unapplied deltas" with its id.
   - **Measured values.** No plane row restates a measured or revised number outside the worksheet after v2 (REQ-B2-16).
   - **Later changes.** A later change regenerates v3 the same way. No hand edits.
2. **Named populations (CF-005, CF-015; INV-23; REQ-A7-05).**
   - **Exa anchors.** Every Exa figure becomes its own dated anchor row (group `anchor`, E1), carrying its source id and event date: people 1B+ and 300M+, companies 70M+ and 30M+, papers 350M and 500M, pages 100B and 130B+, Snapshot "> 400B snapshots" and crawl-history ≈ 700B rows. Anchors are never ratioed against each other, never merged and never used as design-point values. A design-point row (E5, Q-23) names the anchor it scales from.
   - **Separate populations.** Our own design-point populations stay separate rows: tracked URLs, crawl-history rows, payload-bearing versions (= Snapshot versions), served docs per tier, vectors, postings, entity pages (view (a), DI-481), and the KE populations under ADR-021's names (`ke_statements`, `ke_claim_rows`, `ke_witness_rows`; `ke_claims` and `ke_evidence_rows` are retired with a rationale note under CT-064's rename rule).
3. **The design-point mix (OQ-057).** Q-38 (G1 B6) stands: 4,000 req/s mean and 10,000 peak, with the §6.2 surface mix.
   - v2 applies the agentic-shell deltas to the derived rows only: Agent sizing, Monitor LLM calls per run, and the Answer alias mix (≈ +130 exec/s; Y9 §6.8), as ADR-045 disposes of them.
   - The `mix_*` rows are replaced by K1's measured class and facet mix (CT-350, `52_K1` D14 priority 1) when v0 reports it. That is a v3 regeneration, not an ADR.
4. **The LLM token line and the self-hosted lane (CF-144, Y9-X3, Y11-X8, OQ-287).**
   - The worksheet emits tokens per product (`tok_*`) from the v2 mix, and the self-hosted lane is a worksheet calculation.
   - **Lane rows.** A lane exists only for a class that `55_K4` D6's rule admits (Websets Stage 1 today). It is sized from that lane's own token rate: ≈ 1.17×10⁶ small tok/s on I3's PROPOSED cascade, ≈ 0.59×10⁶ at the target cascade. B2's 2.0×10⁶ Websets line is not the basis.
   - **The interactive floor.** `llm_quota_interactive_floor` becomes a **derived output**, the synchronous token share (≈ 0.79 on the PROPOSED cascade). I4's policy floor is set at or below that output, never above it.
   - **Provider capacity.** The worksheet reports the ratio of external peak tokens per minute to a `provider_tier_tok_per_min` assumption as a check row (≈ 56× at the mean today). The capacity basis is "negotiated capacity across ≥ 2 providers plus the self-hosted lane". It is labelled UNVERIFIED (OQ-287) and is not an operator ruling.
5. **The superseded cost row (Y11-X11, CF-202).** HLD v2 §6.2 is generated from worksheet v2 output. It is not hand-written.
   - **Cost row.** The cost row gives `cost_total_ex_llm` (list and committed), the LLM line on D3 routing, and `cost_total_with_llm`, all priced at a pinned price-book version (ADR-055). The v1 row "$8.25M … LLM unpriced" is marked superseded, and G1 B10 is discharged.
   - **T9.** The row states the T9 verdict as `55_K4` DD7 found it. Serving search is cheap per request, but its RAM fleet is the largest infrastructure line, and model-class routing is the largest single lever. CF-202 is resolved as "partly confirmed". The ledger thesis text is ADR-068's.
   - **Other HLD v1 amendments.** The CT-B3-07 enum and HD-10 / `14_B3` D14 amendments that Y11 X-11 also lists belong to ADR-048.
6. **Unpriced K-stream hand-offs (Y11-X5).** v2 adds these rows, and ADR-055 prices them in the price book:
   - judge tokens (`k1_judge_tokens_per_pair`, gates per week);
   - eval frames (`k1_frames_retained` 2, `k1_frame_days` 60);
   - the comparison adapter, at 0 runs by default (ADR-062);
   - a telemetry-compute ceiling (`telemetry_share_max` 0.02 of infrastructure, `53_K2` NFR3);
   - the US standby read region, as a **scenario column** outside the base case (ADR-056).

   The `exposed` spend clamp is already ruled by Q-39(b). It is a J1/K3 parameter and not a worksheet cost.
7. **The headline before and after v2 (Q-41(c), OQ-390).**
   - **Before v2 lands.** A recited figure gives the v1 worksheet value with K4's reconciled value beside it, for example "$8.25M/month (worksheet v1); ≈ $8.68M reconciled (`55_K4` §1.4)".
   - **After v2 lands.** v2 values lead without further review, and a correction table keeps only the deltas v2 did not absorb.
8. **Provenance pin (INV-191).** `capacity_output.md` v2 records the worksheet version and the price-book version (CT-372) it priced against. Every unit-cost row (CT-373) cites both. Until v2 lands, K4's §1.4 figures are labelled "synthesis arithmetic, not reproducible from the worksheet". **Amended by ADR-075:** the current pin is worksheet v3 · price book v2 (GCP); v2's output is frozen as `capacity_output_v2_aws.md`, and the next regeneration (the measured mix, item 3) is v4.

## Consequences

- One mechanical, auditable change replaces about 120 scattered proposals. Spec Parts II and IV–XII cite v2 ids, and frozen notes keep their own figures as history.
- INV-23 and INV-191 become checkable. The `--check` run and the assumption-usage check fail on an unsourced or unused row, and every K4 figure traces to (worksheet v2, price book v1).
- The regeneration must wait for the slowest cluster. Before it lands, the spec carries two numbers per contested line (rule 7). That is deliberate: it is honest and it is temporary.
- Several recited figures move: KE hot set (Q-39(d)), the write pool, the self-hosted lane (≈ 38–63 GPUs instead of 65–108) and total LLM tokens (−3%). The X1 walks' numbers move slightly but no walk verdict depends on them.
- The provider-capacity basis stays an assumption. If enterprise capacity cannot be bought, the self-hosted lane is the overflow sink, and that is a v3 regeneration with a larger lane.

## Alternatives considered

- **Each cluster edits the worksheet as it decides.** Rejected: CT-064 needs one writer (Q-41(c)). Changes would depend on order, and partial regenerations would mix bases.
- **Keep v1 and carry K4's §1.4 table as a permanent correction.** Rejected: INV-191 would never hold, and every recited figure would carry two values indefinitely.
- **Regenerate now with only the K-stream deltas.** Rejected: the X2 clusters change more lines (pools, KE hot set, T2 budget), so the worksheet would be regenerated twice and the spec would cite two versions.
- **Set the design-point mix from K4's revenue model instead of B6.** Rejected: Q-38 accepted B6 until K1 measures a mix. A revenue-weighted mix is circular when the purpose is to test prices (`55_K4` D4).

## Revisit trigger

Regenerate as v3 through the same procedure, never by hand, when any of these occurs:

- K1's v0 campaign reports the measured class and facet mix (CT-350 for OQ-052/OQ-057).
- A measured value moves one of `13_B2` §7's top cost movers by more than 20%.
- A later ADR changes a pool or fleet size by more than 10%.
- A price-book version changes a line that is at least 5% of COGS by more than 5% (REQ-K4-04).

Reopen this ADR itself only if the one-writer rule fails, for example because two worksheets are being edited at once.

- **Amended by:** ADR-080 (item 34): item 8's current pin is worksheet v4 · price book v2 (`73_X13`); the measured-mix regeneration is v5.
