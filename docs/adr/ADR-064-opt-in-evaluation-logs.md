# ADR-064: Opt-in evaluation logs (Q-41(f) working default, item 6): C2, region-confined, never default; consent scope for randomised plans

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-19, REQ-K1-29; INV-10, INV-30, INV-173
- **Spec:** Part XII (evaluation: online measurement, query-set provenance); Part XI (tenancy: tenant policy flags); Part IX (routing exploration)

## Context

**Reconciles:** Q-41(f) item 6, OQ-239. Register alias: OQ-071 (`14_B3`, K1 row; `52_K1` q-candidate 4). Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it. It also constrains ADR-017's dark reads (X1-G-36).

- **What K1 allows today.** K1 admits no raw tenant query or result into evaluation data except under an opt-in tenant policy at C2, region-confined (INV-173, REQ-K1-19). The working default is "C2, region-confined, never default".
- **What H1 asks (OQ-239).** `40_H1` D10 wants ε-exploration (≤ 1%) among additive-safe plans on opted-in tenants, with logged propensities, so that a new router policy can be estimated by replay. Its OQ-H1-6 asks whether consent to eval logging covers randomised plan choice, which changes a tenant's results. The hedge is shadow-only until ruled.
- **Dark reads (X1-G-36).** `28_E5` runs dark reads on ≤ 1% of non-ZDR traffic, while K1 allows shadow execution only on opted-in traffic at 0.1%.

## Decision

1. **The log.** A per-tenant **opt-in evaluation log** exists at **C2**. It is region-confined: the log, its judgments and its derived query sets never leave the region where the log was recorded (data minimisation; residency is withdrawn by ADR-074). It is **never the default** and is never available to ZDR tenants. Its retention follows K3's schedule, and it is inside RM2's purge reach.
2. **Two consent flags in the tenant policy, both off by default:**
   - `eval_logging` allows queries and results to be logged as query-set provenance kind (e), and allows **shadow** execution, where an alternative plan runs without being returned.
   - `eval_exploration` allows **randomised plan choice** among additive-safe plans (ε ≤ 1%, propensities logged), which changes returned results. It requires `eval_logging`.

   This answers OQ-239: consent to logging does **not** cover randomised plan choice.
3. **Before C2.** No tenant text enters evaluation data. Online measurement is canaries and k-gated aggregates only (`52_K1` D11.1, D11.4), and router evaluation uses labelled query sets and regret (REQ-B4-12).
4. **The dark-read constraint (for ADR-017).** Dark reads during a migration may copy tenant queries only from tenants with `eval_logging`, in-region. Otherwise they run on evaluation query sets, synthetic load or replayed frames. A dark read that compares only aggregate counters (latency, empty-result rate) without retaining query text is a k-gated aggregate (INV-30), not eval data. ADR-017 owns the mechanism and must stay within this rule.

## Consequences

- Tenants keep control. Exploration that changes their results needs a separate, explicit flag.
- Router policy replay at C0 has no on-traffic exploration data. Policies are evaluated offline by regret and on aggregates, and improvement is slower until C2 tenants opt in.
- Dark-read sample sizes shrink at C0 to evaluation and synthetic sets. Migration bake confidence then rests on K1 gates and aggregates, which ADR-017 accounts for.

## Alternatives considered

- **One consent flag covering logging and exploration.** Rejected: exploration changes results, which is a materially different consent from logging.
- **Opt-in logs at C0.** Rejected under the working default: the consent and retention machinery is C2 tenancy work, and C0 measurement works without it.
- **Default-on logging with opt-out.** Rejected: it conflicts with ZDR expectations and with INV-173.

## Revisit trigger

- An enterprise tenant asks to opt in before C2.
- A regulator or contract requires different consent wording.
- K1 shows that router regret cannot be estimated without on-traffic exploration.
- G2 overrules the working default.

- **Amended by:** ADR-077 (X9, tenant-private corpora): corpus document text never enters evaluation data, even under `eval_logging`; the log may hold private result ids and queries only, team-scoped and region-confined.
