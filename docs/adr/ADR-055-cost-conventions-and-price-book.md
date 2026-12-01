# ADR-055: Cost conventions and the price book: booked vs used GPU-hours, lifecycle migration cost, compute-unit and price placeholders, storage proration

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K4-01, REQ-K4-02, REQ-K4-03, REQ-K4-07, REQ-K4-09, REQ-K4-12, REQ-K4-17, REQ-K4-18, REQ-K4-22, REQ-B2-15; INV-188, INV-189, INV-190, INV-191
- **Spec:** Part XII (cost model); App. H (price groups of the worksheet); Part X (agentic unit costs)

## Context

**Reconciles:** X1-G-62 (= OQ-429), CF-092, Y12-X1, Y9-X14, OQ-268 (with OQ-280), CF-201, Y9-X15, CF-080. Cluster `frame-capacity-cost`.

The price book (CT-372, `55_K4` D1) is a versioned, forward-only artifact with list and effective rates. It is separate from J1's customer rate card (INV-188). Several notes still quote their own rates or conventions.

- **Re-embed cost has five figures.** `13_B2` gives ≈ $1.25M (`backfill_*`: 181k GPU-h at on-demand list). `26_E3` D8 gives ≈ $1.35M (a 2,048-GPU, 4-day block at a $6.88 list proxy) and ≈ $1.46M with dual-write. `28_E5` D3 gives the lifecycle as ≈ $1.55M. `55_K4` F4 read the block rate at **$5.97 per GPU-hour** and re-priced: the block is **$1.17M on booked hours** (2,048 × 96 h = 196,608 GPU-h). `55_K4` D9 gives **$1.08M on used GPU-h** (≈ 181k), ≈ $0.54M from idle committed capacity, and a lifecycle of ≈ $1.37M, which adopts CF-092. X1-G-62 asks for one headline convention.
- **The price placeholders disagree.** `47_I2` §1.1 uses $0.30 per 10⁶ blended small tokens (`price_small_blend`). `48_I3` uses $0.08 per 10⁶ self-hosted (`verify_small_usd_per_mtok`) and $0.70 per 10⁶ for the large verifier. `45_I4` §1 compares against $1 per MTok listed input (Y9 X-14). The price book has class S at ≈ $0.082–0.13 per 10⁶ blended, the self-hosted 8B job lane at $0.056 in / $0.167 out (3-year, utilisation 0.8), class M external at ≈ $1.32 blended, and a self-hosted ≈ 30B job lane at ≈ $0.12 (`55_K4` §1.2, OQ 8). I3's $0.70 sits between them (CF-201).
- **Two compute-unit stand-ins.** I2 PROPOSES a token-weighted ACU per model class (1 per 2×10⁵ small tokens, 1 per 2×10⁴ frontier tokens) and asks whether the definition is published (OQ-268). K4 states "$0.10 billed per compute unit, target COGS ≤ $0.04 per unit" (OQ-280, answered in part).
- **I3's own target.** I3's target cascade gives ≈ $3.7×10⁻⁵ per candidate against a ≤ $3×10⁻⁵ p50 target. Its hard example (≈ $0.90 on the PROPOSED cascade) exceeds Exa's documented retail (≈ $0.835), so RK-175 stands (Y9 X-15; `55_K4` Verdict 6).
- **Storage proration.** The storage-class table lists no minimum duration for one tiering class, while the provider price list has a proration line within 30 days. This is not load-bearing and stays unread (CF-080; OQ-383).

## Decision

1. **One rate source.** CT-372 is the only source of rates.
   - The worksheet's `price`, `llm_price` and `list_price` groups are **imported from a pinned price-book version** (`price_book_version`), never edited on their own. The customer rate card stays a separate J1 artifact (INV-188, REQ-K4-02).
   - Every COGS cap reads CT-375, which is derived from CT-372 and the rate-card version, and records both versions.
2. **Three GPU-hour quantities, and the headline convention (X1-G-62).**
   - **The three quantities.** `gpu_h_used` is the work done, for example 181,309 GPU-h for a full re-embed. `gpu_h_booked` is the reservation, block size × duration, for example 196,608 GPU-h. `gpu_h_provisioned` is the steady pool.
   - **The headline.** The headline cost of a reservation is on **booked** hours, because that is the cash committed and the amount that approval (REQ-K4-17) and reserve-before-dispatch (INV-6) are made in. Used hours are reported beside it as the reservation's utilisation.
3. **The re-embed figure, recited as one triple (CF-092, Y12-X1).**
   - **The triple.** ≈ $0.54M on idle committed capacity (used hours at $2.97); $1.17M for the reserved block, of which $1.08M is used hours; ≈ $1.37M lifecycle (booked block plus backfill-window dual-write plus verify, soak and bake; `55_K4` D9 adopting CF-092). These are price book v1 figures.
   - **The triple on price book v2 (ADR-075).** ≈ $0.88M on idle committed capacity (used hours at $4.86); $1.02M for the reserved block (DWS calendar mode, $5.20), of which $0.94M is used hours; ≈ $1.32M lifecycle (`migration_lifecycle_usd`, worksheet v3). This triple leads from worksheet v3 on.
   - **Superseded figures.** $1.25M (B2), $1.35M and $1.46M (E3) and $1.55M (E5) are list proxies. They are marked superseded with CF-092.
   - **Where the triple appears.** *(omitted from the public edition)*
4. **Placeholders retired (Y9-X14, CF-201).**
   - **Price-book class rows.** `price_small_blend` ($0.30), `verify_small_usd_per_mtok` ($0.08), I4's $1/MTok basis and `verify_large_usd_per_mtok` ($0.70) are replaced by price-book class rows.
   - **The large verifier class.** It is priced as **class M external** (≈ $1.32 per 10⁶ blended) until a self-hosted ≈ 30B job lane passes `55_K4` D6's admission rule (REQ-K4-12). It is then priced at that lane's rate (≈ $0.12 on price book v1; ≈ $0.20 on v2's 3-year A3 rate, ADR-075). The switch is an I4 eval-gated class version (REQ-K4-22), never a silent substitution.
   - **Re-derived figures.** I2's fixed-effort COGS estimates are re-derived on the price book. They fall, because I2 D11 puts its small roles on the self-hosted class.
5. **One compute unit (OQ-268, OQ-280).**
   - **Name and definition.** One brand-neutral unit, the **compute unit (CU)**, which accepts the Exa name ACU as an input alias (Q-38 B2 naming). A CU is a token-weighted unit per model class, and the weights are defined in the rate card. I2's PROPOSED weights are the starting values.
   - **Prices.** It is billed at $0.10 per CU (our list, set equal to Exa's documented list; `55_K4` F1, F2). Its COGS target is ≤ $0.04 per CU (ρ_mean 0.4; CT-375).
   - **Publication.** The CU's weights per class are published with the rate card, so a metered bill is predictable from the token mix. The COGS target is internal and never published. This is low-stakes and listed for G2.
6. **Targets become ceilings (Y9-X15).**
   - I3's per-candidate p50 target is restated as a CT-375 ceiling row derived from list price and ρ_mean, not as a fixed constant.
   - The miss at the target cascade (≈ $3.7×10⁻⁵) and the hard-example gap against retail are disclosed in Part X as RK-175. X2 does not change I3's cascade. K1 measures Stage 0 coverage in the v0 campaign before any C0 price commitment.
7. **Storage proration (CF-080).**
   - **Price-book rows.** Storage rows carry each class's minimum-duration and early-deletion proration terms, labelled UNVERIFIED until read (OQ-383).
   - **Cost rule.** Storage cost applies the minimum duration to bytes expected to be deleted early: history payloads that age out at 180 days, and purges under RM2.
   - **Scope.** No new mechanism, because the line is ≤ 1% of cost.
8. **Unpriced hand-offs (Y11-X5, price half).** Price-book v1 gains rows for:
   - judge tokens, priced at the judge's class (ADR-061);
   - cold frames;
   - telemetry compute;
   - the US standby read region (ADR-056), at both list and committed multipliers.

   `Y11` §6.6's labelled arithmetic is the first estimate: ≈ $2–3 per incremental gate on class S, ≈ $1.9k/month for two frames, ≈ $0.17M/month telemetry ceiling, and ≈ $1.0M/month standby at list (≈ $0.48M for the index part at the committed multiplier). On price book v2 (ADR-075, worksheet v3): telemetry ceiling ≈ $0.23M; the 99.99% path (us-east4 sized to the home read side) ≈ $2.36M list / $1.28M committed; one more US read region ≈ $1.59M / $0.85M.
9. **Attribution unchanged.** The COGS roll-up (CT-374) stays hourly with `unattributed` as a first-class row (INV-189, REQ-K4-14). A reservation settles under the price-book version it was made with (INV-190, REQ-K4-03).

## Consequences

- One convention per figure. A recited re-embed cost always names its basis (idle committed, used, booked or lifecycle), and approvals compare like with like.
- I2, I3 and I4 COGS estimates move. I3's large-verifier cost rises (0.7 → ≈ 1.32 per 10⁶) until a self-hosted lane is admitted, which tightens Websets margins and makes RK-175 more visible.
- Publishing CU weights lets customers predict metered bills. It also exposes our class mix to competitors, which is accepted because the class prices are public anyway.
- The price book becomes a hard dependency of the worksheet (ADR-054). A stale book is caught by REQ-K4-04's staleness alarm.

## Alternatives considered

- **Headline on used GPU-hours.** Rejected: it understates the cash committed to a reservation, and approvals would be made on a figure below the bill.
- **Keep per-note placeholders and reconcile at O-rows.** Rejected: COGS caps would move with whichever note a reader opened, and INV-188/INV-191 could not be tested.
- **Price the large verifier at I3's $0.70.** Rejected: it matches no class in the price book. It is cheaper than any external class M route and dearer than an admitted self-hosted lane.
- **Keep the ACU definition internal.** Rejected as the default: customers cannot predict metered bills. It remains the fallback if G2 prefers.

## Revisit trigger

- A new price-book version changes the reserved-block or 3-year GPU rate by more than 10%, which re-states the re-embed triple. (Fired by price book v2: block −13%, 3-year +64%; restated above, ADR-075.)
- A self-hosted ≈ 30B lane is admitted under `55_K4` D6.
- K1's v0 campaign measures Stage 0 coverage for I3.
- The operator overrules CU publication at G2.
- A storage proration term, once read, exceeds 1% of the storage line.
