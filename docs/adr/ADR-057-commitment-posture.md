# ADR-057: Commitment posture (Q-41(f) working default, item 8): the 55_K4 D2 portfolio and reserved-block pricing

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K4-01, REQ-K4-13, REQ-K4-17, REQ-K4-18; INV-190
- **Spec:** Part XII (cost model: commitments); App. H (portfolio rows)

## Context

**Reconciles:** Q-41(f) item 8, OQ-380, OQ-143, Y5-X11. Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it.

- **The price half is answered.** `26_E3` D8 planned migrations against reserved GPU blocks without reading block prices (`26_E3` F12; Y5 X-11), so every migration figure was a list proxy. `55_K4` F4 read the reference block rate: **$5.97 per GPU-hour** in every listed region, fixed at purchase. That answers the price half of OQ-143.
- **GCP (Q-43(a); ADR-075).** Commitments are GCP **committed-use discounts**. Resource-based CUDs are 0.63 (1-year) and 0.45 (3-year) of list for C3 and C4, 0.68 and 0.44 for Z4M, and 0.694 and 0.439 for A3; GPU and Local SSD commitments need attached reservations, and commitments cannot be cancelled. Compute flexible (spend-based) CUDs are 0.72 and 0.54, and A3 is not eligible. Spot multipliers (2026-11-30, us-central1) are 0.354 (C3), 0.599 (C4), 0.400 (Z4M) and 0.596 (A3). The reserved-block analogue is a DWS calendar-mode reservation at **$5.20 per H100-hour** (1–90 days, 1–80 VMs per request, ≥ 87 h lead, no CUD).
- **The posture half is open (OQ-380).** The choice is between the `55_K4` D2 portfolio (3-year terms on floor fleets and ≈ 80% of GPUs) and 1-year commitments only (≈ 0.65× instead of ≈ 0.45×). Owning the GPU floor is a further option, which Exa's disclosures are consistent with (CL-039).
- **What commitments are worth.** They halve list infrastructure ($8.25M → ≈ $4.13M, ×0.50; `55_K4` Verdict 2). On price book v2, worksheet v3 gives $11.5M → $5.86M (×0.51). They risk stranded capacity when a fleet shrinks: render may fall 30% once measured, extraction falls 37% with focus windows, and a GPU generation turns over in ≈ 2–3 years (`55_K4` D2).

## Decision

1. **Adopt the `55_K4` D2 portfolio:**
   - floor-sized fleets (index, KE query, KV): 70% 3-year + 30% 1-year;
   - read GPUs: 80% 3-year + 20% on-demand;
   - write GPUs: 80% 3-year + 20% spot;
   - render: 30% 3-year + 70% spot;
   - fetch, processing and gateway: 50% 3-year + 50% spot;
   - storage and transfer at list.

   Spot is used only for work with idempotent retry (INV-6). On GCP the 3-year and 1-year terms are resource-based CUDs and the GPU 1-year term is priced (`gpu_r1_mult`); the shares are unchanged (ADR-075).
2. **The commitment ceiling.** No fleet is committed beyond its 12-month floor forecast (INV-190, REQ-K4-13). `commit_utilisation` below 0.8 opens a portfolio review.
3. **Migrations.** Migrations are planned against the reserved-block rate (DWS calendar mode, $5.20 per GPU-hour at price book v2; $5.97 Capacity Block at v1) or against idle committed capacity ($4.86 at v2; $2.97 at v1), never on-demand list (REQ-K4-18). DWS flex-start ($4.79, ≤ 7-day runs, allocation not guaranteed) is admissible for retryable `backfill`-class work, not for a migration's fixed window. Approvals use the ADR-055 booked-hours convention and the `55_K4` D9 thresholds.
4. **The 1-year alternative stays visible.** The worksheet carries the 1-year multipliers as a sensitivity row (ADR-054), so the cost of the 1-year-only posture is always one row away.
5. **Owned hardware is outside the spec.** Owning the GPU floor is a capex and operations decision. It is recorded as an alternative, without design depth. The spec's interfaces (pools, priority classes, the price book) do not depend on who owns the hardware.

## Consequences

- The cost baseline is the committed figure: worksheet v3's $5.86M infrastructure on price book v2 (K4's ≈ $4.35M on v1, `55_K4` §1.3). Under it, LLM tokens ($3.23M) are the largest single line, ahead of read-path GPUs ($1.49M committed).
- A demand drop strands some reserved capacity. The 12-month-floor rule bounds that, and E3 D7's lending absorbs some of it.
- Migration plans become cheaper and comparable across options: idle committed, reserved block or lifecycle.

## Alternatives considered

- **All on-demand.** Rejected: it costs ≈ 2× (`55_K4` F3).
- **All 3-year.** Rejected: it strands render and extraction capacity when they shrink.
- **1-year commitments only.** Kept as the sensitivity row. Rejected as the default because it costs ≈ 0.65/0.45 ≈ 1.4× on committed lines (0.63/0.45 on GCP; worksheet v3 `cost_total_ex_llm_1yr` $6.63M against $5.86M) for flexibility that the 12-month-floor rule already provides.
- **Compute flexible (spend-based) CUDs instead of resource-based.** Region- and family-portable, but +5.5% on committed infrastructure (`cost_total_ex_llm_flex` $6.18M) and A3 is ineligible. Kept as a scenario row (ADR-075).
- **DWS flex-start for the write pool's Spot share.** ≈ −$0.12M/month (`scenario_write_gpu_flexstart`), but allocation is not guaranteed; a K2-measured obtain rate decides (ADR-075).
- **Own the GPU floor.** Not specified: it needs an operator capex decision outside the spec.

## Revisit trigger

- A GPU generation change.
- A floor forecast that falls by more than 20%.
- `commit_utilisation` below 0.8 for a quarter.
- A reserved-block or 3-year rate change above 10% in a new price-book version (fired by price book v2; this amendment is the restatement, ADR-075).
- A Spot multiplier drift above 0.1 for a family carrying a Spot share.
- An operator decision to own hardware.
- G2 overruling the working default.
