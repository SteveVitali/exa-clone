# ADR-058: Premium synthesis SKUs (Q-41(f) working default, item 9): class S within Exa-like prices

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K4-09, REQ-K4-10, REQ-K4-11, REQ-K4-22; INV-8
- **Spec:** Part XII (cost model: routing and ceilings); Part X (Answer and Search deep tiers)

## Context

**Reconciles:** Q-41(f) item 9, OQ-381. Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it.

- **Price-feasible routing.** `55_K4` D3 puts Answer (all aliases, including `pro`/`research`), `auto` with schema, `deep-lite`, `deep` and summaries on **class S**.
  - On mid-class (M) models every Answer or `deep` request would cost more than its price. The same tokens cost $41.5M/month on class M against $2.54M on D3 routing (`55_K4` Verdict 1, DD3).
  - `deep` is under water even on class S (−8% margin at list). Pool-then-rerank and a ≤ 50k small-class token cap make it positive (REQ-K4-11).
- **OQ-381.** Should quality-premium variants exist as separately priced SKUs? Mid class costs ≈ $0.012–0.062 per Answer and ≈ $0.11 per deep request. The working default (Y11 q15) is class S within Exa-like prices.

## Decision

1. **Every fixed-price synchronous product stays on class S.** That covers Answer and every alias, `auto` with schema, `deep-lite`, `deep` and summaries. Each runs under its CT-375 ceiling (ρ_mean 0.4 p50, ρ_cap 0.6 p99; REQ-K4-09/10).
2. **No separately priced quality-premium SKU at C0.** The public price list mirrors Exa's documented per-request prices (`55_K4` F1).
3. **If quality falls short.** If K1 finds class S non-inferiority failing on a gated slice for `deep` or Answer `pro`, there are two remedies:
   - a self-hosted mid class that fits the ceiling (admitted by `55_K4` D6);
   - a new priced SKU, which is an operator decision at that time.

   A silent class upgrade that breaks the ceiling is never a remedy (INV-8; REQ-K4-22: routes change only through I4's eval-gated class versions).
4. **The metered products are unchanged.** Agent keeps its ≤ 15% frontier share under metered caps, and Websets keeps its self-hosted Stage 1 lane with class M Stage 2. This ADR does not touch them.

## Consequences

- Margins hold at Exa-like prices. LLM spend stays near $2.54M/month rather than $5.4M with a premium mid-class share.
- There is a quality-gap risk on hard synthesis (Q-31, RK-004). K1 tracks it per gated slice, with `stop_reason = budget` per profile.
- There is no upsell path at C0. A premium tier is later a pricing change plus an eval-gated route, not an architecture change.

## Alternatives considered

- **Premium mid-class SKUs now.** Rejected: there is no measured quality gap to justify them yet. They add a rate-card product and gates for every alias.
- **Mid class for Answer `pro`/`research` inside the current price.** Rejected: it breaks the ceiling (≈ 20× smaller token caps on class M; `55_K4` D5).

## Revisit trigger

- A K1 gate shows class S failing non-inferiority on a gated slice for `deep` or Answer `pro`.
- Class M prices fall far enough that M fits the ρ_mean ceilings.
- A customer segment asks for a priced quality tier.
- G2 overrules the working default.
