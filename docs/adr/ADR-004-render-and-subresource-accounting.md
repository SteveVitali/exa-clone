# ADR-004: Render and subresource accounting: the host render-view budget, the fleet attempt cap (INV-28), gateway sizing and the live-escalation inputs

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-078 (O6 review gaps: the crawl-cell count follows the egress-gateway node count; D3 "cell layout unchanged" superseded)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-28, INV-36, INV-165, INV-168; REQ-C2-04; REQ-C3-07, REQ-C3-09, REQ-C3-13; REQ-C4-08, REQ-C4-12; REQ-C5-02, REQ-C5-03, REQ-C5-10, REQ-C5-19, REQ-C5-22; REQ-C6-09; REQ-D1-13. Items: CF-060 (alias OQ-090), Y3-X3, Y3-X10, CF-064, Y3-X9, OQ-108. Hands CF-063 to ADR-054 as a DI delta.
- **Spec:** Part IV (C2 class plan, C3 host capacity, C4 gateway, C5 rendering, C6 live escalation); Part II (capacity rows); Part III (INV-28 and INV-165 text)

## Context

Renders multiply origin requests. A render makes about 93 network requests after blocking, 41% of them third-party (`19_C5` F10, N15). At 10,615 renders/s that is 4.2–9.9×10⁵ subresource attempts/s, or 3.8–8.9× the page-attempt mean (`19_C5` N17). Three frozen or proposed statements do not account for them.

- **Gateway sizing (CF-060, OQ-090).** `18_C4` §1 and `13_B2` size the egress gateway for page attempts only: 11 nodes as the B2 floor, 15 provisioned. `19_C5` D5 asks for a `subresource_attempts_per_s` row and measured per-request CPU (N18: 3–8 ms, or 7–41 nodes).
- **The fleet cap (Y3-X3).** INV-28 (`16_C2` INV-C2-a; REQ-C2-04) says "total ≤ `attempts_per_s_peak`". If subresource attempts count toward that total, the cap is exceeded by construction.
- **The per-host bound (Y3-X10).** INV-165 says a host's load is bounded by "its budget summed across all identities and crawl classes". `17_C3` D5 and REQ-C3-07 share that budget across all identities and *non-render* classes. D9 admits renders through a separate `render_view_rate`. On C3's defaults, 0.2 renders/s × about 24 first-party requests (N11) is about 4.8 requests/s on top of `cap_rate` = 1/s, so up to about 5.8 requests/s reach one continuously rendered host. The invariant names one budget, and REQ-C4-08 has no render term.
- **Live escalation inputs (CF-064, Y3-X9, OQ-108).**
  - `20_C6` D4 escalates on a "needs render" classifier verdict with a PROPOSED `render_p50` of 6 s.
  - `19_C5` D1 uses no trained model (HD-9). It uses rules plus a Beta posterior per host template, priced at C2's Λ_render, and it publishes the measured interactive `p75` (≈ 4 s) in CT-103 (`19_C5` D12).
  - `21_D1` assumed how its CT-D1-03 (CT-111) signal would be consumed while C5 was absent (OQ-D1-7).

## Decision

**D1. INV-165 states both budgets (amends the INV-165 text and REQ-C4-08).** INV-165 reads: "Load on every host is bounded by the sum of two budgets.
- **(a) Its page budget:** one token bucket (`cap_rate`, `burst`) and one outstanding cap (`cap_concurrency`), shared by every identity and every non-render fetch class (`page`, `robots`, `sitemap`, `feed`, `user_page`, `user_subpage`).
- **(b) Its render-view budget:** `render_view_rate` admitted renders per second, summed over bulk and live renders, each with at most `render_first_party_concurrency` (6) outstanding first-party requests and at most the grant's request cap (150).

Third-party subresources are bounded by their own host's leased `subresource_rate` (CT-334). Host groups are bounded the same way by group leases. Any degraded-mode overshoot is bounded by the outstanding leases and stated in advance."

Two coupling rules make the two budgets one bound:
1. Every request under (b) is recorded in the host's window counters and attempt log. A decrease signal from either budget (429/503, a latency rise, a 403 burst) lowers **both** `cap_rate` and `render_view_rate` (monotone-down, INV-168). Increases are earned per budget (`17_C3` D6).
2. HostPolicy (CT-332) publishes the combined bound `cap_rate + render_view_rate × render_first_party_requests` for K2 and owner support. On C3's defaults it is about 5.8 requests/s, which is what a host serving about one human page view every 5 s already sees (`17_C3` D9).

REQ-C4-08 adds the render term: rate and concurrency are counted per logical request, per host, across identities, *plus* first-party render requests against the render-view budget.

**D2. INV-28 names its population (amends the INV-28 text and REQ-C2-04).** INV-28 reads:

"Budget conservation per crawl class and 1-minute window over **C2-dispatched logical requests**. These are the CT-087 classes:
- refresh tiers;
- discovery, including polls and robots (ADR-006);
- fresh headroom;
- hygiene, probe, audit and recrawl requests.

Dispatched ≤ ceiling per class, total ≤ `attempts_per_s_peak`, and floors guaranteed while due work exists."

Two populations are outside INV-28. Each has its own fleet bound, and the gateway is provisioned for the sum of all three.

| Population | Fleet bound | Owner |
|---|---|---|
| C2-dispatched attempts | ≤ `attempts_per_s_peak` (INV-28) | C2 |
| Render subresource attempts | renders are reserved before start against CT-102 and held at `render_fraction` by Λ_render (INV-36). So subresource attempts/s ≤ admitted renders/s × the grant's 150-request cap. They are planned at `render_per_s × net_requests_per_render × (1 − cacheable_share × cache_hit)` (`19_C5` D5) | C5 |
| User-fetch attempts (`user_page`, `user_subpage`) | the sum of per-team live quotas (CT-108), under C6's global shedding order (`20_C6` D11) and per host under D1's page budget | C6 |

**D3. Gateway sizing (closes CF-060 and OQ-090; DI delta to ADR-054).** The gateway is sized for page, user and subresource attempts. Until K2 measures (Y3 §6.4), the working values follow `19_C5` OQ 1's hedge:
- `subresource_attempts_per_s` = 5×10⁵ (measured range 4.2–9.9×10⁵, N17);
- `subresource_cpu_ms` = 4 (range 3–8, N18).

That is about 2,000 vCPU, or about 11 gateway nodes on top of `18_C4`'s 15 page-attempt nodes, before ADR-054 applies the peak factor and the N+1 failure-domain rule. Zonal cache hits make no network request and cost nothing (`19_C5` D5). The C4 cell layout is unchanged: subresources go through the owning cell's gateway by interception (REQ-C4-12).

**D4. What the render decision consumes (closes OQ-108).**
- C5 accepts CT-111 (`21_D1` CT-D1-03 `ContentInsufficiency`) as **advisory evidence only**. Its reasons shift the per-host-template Beta posterior by fixed likelihood ratios (`spa_shell_markers` or `noscript_only` with `empty_main` → ×8; `script_text_ratio` alone → ×2; `consent_wall` → ×0.5; none → ×0.3; `19_C5` D1).
- D1 never requests a render (REQ-D1-13). There is no trained classifier (HD-9).
- C5 alone decides: hard refusals first (REQ-C5-02), then the price test `p_gain × V_i ≥ Λ_render × E[service_s]` (REQ-C5-03).

**D5. Live escalation inputs (closes CF-064 and Y3-X9; replaces `20_C6` D4's classifier rule and `render_p50`).** C6 escalates a live fetch to a live render **iff** both conditions hold.
1. **Policy test** on CT-100, the host template's render policy:
   - `always` → render directly, skipping the static live fetch (`19_C5` D12);
   - `on_signal` → render only if the static live fetch's D1 result carries a shell reason (`spa_shell_markers`, `noscript_only` or `empty_main`);
   - `never` → no live render.
2. **Capacity test** on CT-103: remaining deadline ≥ `p75_service(interactive)` + 0.5 s, **and** a free interactive slot exists.

Otherwise C6 returns the static extraction, with `LIVE_RENDER_SKIPPED` in `extended`. A live render reserves browser-seconds in CT-102 under the live fetch's owner (INV-36). Its first-party requests draw the host's render-view budget (D1), and its observation is written back under ADR-002 with `render_mode = rendered`.

**D6. Render worksheet values (CF-063; DI delta to ADR-054).**
- Plan at `render_service_s` = 3.5 s (E5, measured on 106 pages, `19_C5` F9).
- Provision at 6 s until K2 measures fleet service time (`19_C5` F9 implication).
- `render_ctx_mem_gib` = 0.6 (measured upper bound, N12).

ADR-054 regenerates `render_nodes` from these and states both the measured-basis count (≈ 115, `19_C5` N14) and the provisioned count.

## Consequences

- Both invariants hold end to end. Each fleet-level population has one named bound, and the per-host bound has two named terms. `attempts_per_s_peak` remains a C2 dispatch cap and never becomes a gateway request cap.
- The gateway roughly doubles, by about 11 nodes, until K2 measures per-subresource CPU. That is the largest acquisition number still unmeasured, and K2 measures it first.
- C6 no longer depends on a classifier that does not exist. Its escalation uses the same posterior and capacity record as bulk rendering, so a template C5 marks `never` is never rendered live either.
- A default host that is rendered continuously may see about 5.8 requests/s. That is stated in HostPolicy and visible to owners, rather than hidden under a single-budget claim.

## Alternatives considered

- **Charge every first-party subresource to the page bucket** (`19_C5` D5's literal text). Lost because a render would take about 24 s of first-party requests at 1/s, past the 10 s settle cap, so renders would fail by construction (`17_C3` D9, N11).
- **Bound the render term inside `cap_rate`** (`render_view_rate × requests_per_render ≤ cap_rate`). Lost because it starves rendering on default hosts (≤ 0.04 renders/s) to protect a budget sized for page fetches. The coupled AIMD in D1 already lowers both terms on the first overload signal.
- **Count subresources inside INV-28.** Lost because subresources alone are 3.8–8.9× the page-attempt mean (N17). The cap would be exceeded by construction, and no page budget could make room.
- **Keep C6's 6 s `render_p50`.** Lost because it is unmeasured and too conservative against the measured interactive p75 (≈ 4 s, `19_C5` D12).

## Revisit trigger

- K2 measures subresource attempts per render or per-request gateway CPU outside the working range: more than 7.2×10⁵/s, or more than 6 ms.
- Origin feedback (429, 403 bursts) on rendered hosts exceeds non-rendered hosts' rate by 2× at equal page rate. The render term is then too generous.
- The fleet-measured render service time departs from 3.5 s by more than 30%. Replace the 6 s provisioning value.
- A trained render classifier becomes permissible, which needs an HD-9 change.
