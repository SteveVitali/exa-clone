# ADR-061: Judges above the write-pool cap (Q-41(f) working default, item 3), behind the Q-30 gateway

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-14, REQ-K1-15, REQ-K1-19, REQ-K1-33; INV-6, INV-103, INV-170, INV-173
- **Spec:** Part XII (evaluation: judging service, judge registry); Part X (LLM gateway admission for evaluation)

## Context

**Reconciles:** Q-41(f) item 3, OQ-356 (and the judge half of OQ-223). Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it.

- **K1 judging needs.** `52_K1` D5 judges retrieval with off-the-shelf graded pointwise judges for breadth, swap-both pairwise judges for close calls, and reference-guided answer grading. That is ≈ 10⁵–10⁶ judgments a day.
- **A small judge fails exactly where gates need it.** LLM judging is weakest among the top systems and when the judge is also the ranker (`52_K1` F5). A judge capped at the write pool's ≤ 1.5B class (G1 B8) would be no stronger than the system under test.
- **The working default** (`52_K1` q-candidate 1, `34_F6` q-candidate 2) is that judges may be larger off-the-shelf models behind the Q-30 gateway, external providers included, that PPI rectifier fitting is configuration, and that judge verdicts never become fit labels.

## Decision

1. **Judges may be any class.** K1 and F6 judges may be off-the-shelf models of any class (S, M, F), external or self-hosted, admitted through the Q-30 gateway. B8's cap does not apply to them (ADR-060 item 6).
2. **Pinned judges.** Each judge is pinned as `judge@v` in the judge registry (CT-346). A judge gates only after its calibration report exists for each gated slice (CT-347, REQ-K1-15).
3. **Independence (INV-170, REQ-K1-14).**
   - **Excluded families.** A judge never evaluates a system whose model set, `LlmSelect`, synthesis or verifier roles include a model from the judge's excluded families. For gateway judges the excluded families include the judge's own provider family whenever that family serves a product role.
   - **Gold.** Gold derived from a model's own outputs never gates that model.
4. **No tenant text reaches a judge.** Judge inputs are evaluation data only (INV-173, REQ-K1-19), so external providers raise no ZDR question. Opted-in C2 eval logs (ADR-064) are judged in the region that holds them (data minimisation; ADR-074).
5. **Statistics and fit labels.** PPI rectifiers and strata are C-stats configuration (ADR-060). Judge verdicts never become fit labels (INV-103).
6. **Spend.** Every judge call reserves on owner `eval` through I4 before dispatch (INV-6, REQ-K1-33). It is priced at the judge's class in the price book (ADR-055). For scale (`Y11` §6.6): an incremental gate costs ≈ $2–3 on class S and ≈ $76 on class F, and a first full suite costs ≈ $66–104 on S and ≈ $2,500 on F.
7. **Judge-only gates** are bounded by ADR-065. A strong judge does not replace human diff labels for M-class, A-class or circularity-sensitive releases.

## Consequences

- Gates can use a judge stronger than the system under test. This addresses the circularity and top-system failure modes that `52_K1` F5 documents.
- Evaluation depends on an external provider for some judges. A provider outage delays gates but never weakens them, because no fallback judge is substituted silently.
- Excluding the judge's own family narrows the product's model choices whenever a strong judge family is also a candidate product model. K1 keeps at least two judge families registered, so that one is always independent.

## Alternatives considered

- **Judges inside the ≤ 1.5B write-pool class.** Rejected: too weak among top systems, and circular with small rerankers.
- **Self-hosted judges only.** Rejected as the only option at C0. It limits judges to models we can host, which makes it harder to keep two independent judge families, and it adds GPU capacity for ≈ 10⁵–10⁶ judgments a day. Self-hosted judges remain allowed.
- **Human labels for every gate.** Rejected: ≈ 25,000 labels (≈ 420 h) per release cannot be sustained at ≈ 20 gated releases a week (`52_K1` D6).

## Revisit trigger

- A judge's Δ-agreement with humans on any gated slice falls below the calibration floor.
- A judge family becomes a product model.
- Judge spend exceeds 1% of LLM spend.
- G2 overrules the working default.
