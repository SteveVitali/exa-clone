# ADR-062: The comparison adapter (Q-41(f) working default, item 4): designed, run only under an explicit grant

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-27, REQ-K1-33; Q-12; Q-31
- **Spec:** Part XII (evaluation: agentic harness, competitor gap tracking); Part XII (security and compliance: provider terms)

## Context

**Reconciles:** Q-41(f) item 4, OQ-357. Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it.

- **The adapter.** `52_K1` D12 designs a reference loop whose retrieval adapter can be swapped. One of the adapters is an **Exa comparison adapter**, with a pinned SDK and request body and default text hydration disabled (CT-349). It feeds Q-31's tracked quality gap (RK-004).
- **What a run costs.** A full retrieval-suite pass at ≈ 25,000 queries costs ≈ $175 at list price (`09_A8` F17), and agentic suites cost more.
- **What constrains a run.**
  - Q-12 permits paid probes only under the operator's key, with spend capped at **$10 total**, raised only with operator approval.
  - The provider's terms of service were INACCESSIBLE to `54_K3` (its OQ 10), so whether competitor benchmarking is permitted is unknown.
  - The working default (`52_K1` q-candidate 2) is that the adapter is designed, and running it needs an explicit grant.

## Decision

1. **Designed, not run by default.** The adapter is specified at full depth: CT-349 records each run with a pinned request body, the hydration setting and the SDK version. It is **not run by default**.
2. **What a run needs.** Each run, or each recurring campaign, needs three things:
   - an **explicit operator grant** that names the suites, the query count, the spend and the key (the Q-12 pattern; the key is never written into notes or logs);
   - K3's confirmation, before the first run, that competitor benchmarking is compatible with the provider's terms;
   - a budget reserved on owner `eval` before dispatch (REQ-K1-33), with spend logged per run.
3. **What fits the current cap.** A full retrieval-suite pass (≈ $175) exceeds the current Q-12 cap. Without a cap raise, a grant can cover at most a smoke slice of ≤ $10 in total spend.
4. **When unrun.** Gap tracking (Q-31, RK-004) continues on public suites, on the clone's own presets and on the closed-corpus reference loop. CT-349 records "no comparison run".

## Consequences

- No spend or terms risk without an operator decision. The harness stays able to run the comparison the day it is granted.
- The Q-31 gap is measured only indirectly until a grant, through public benchmarks and Exa's own published evaluations. Those are weaker evidence and are labelled as such.

## Alternatives considered

- **Run monthly by default.** Rejected: one full pass is ≈ 17× the whole Q-12 cap, and the terms are unread.
- **Drop the adapter.** Rejected: the gap against Exa is the one number Q-31 asks K1 to track, and the design costs nothing until it runs.

## Revisit trigger

- The operator grants a run or raises the Q-12 cap.
- K3 reads the provider's terms.
- The provider publishes benchmark-use terms.
- G2 overrules the working default.

- **Amended by:** ADR-081 (item 2; Q-51): the revisit trigger "K3 reads the provider's terms" has fired: the terms were read on 2026-12-01 (ADR-081 Context). Item 2's second condition (K3's confirmation that benchmarking fits the terms) becomes the reference provider's written permission, and that gate now covers every call to the reference API, not only this adapter: REQ-X8-1's checks, REQ-A8-17's comparison against the reference, MG-S0 item 10 and any other requirement that calls the reference run only with the reference provider's written permission, and otherwise against recorded documentation. No result of such a call is published.
