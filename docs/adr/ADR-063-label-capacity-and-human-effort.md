# ADR-063: Label capacity and human effort as parameters (Q-41(f) working default, item 5), with F3 review and F6 audit hours consolidated

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-34; REQ-B2-02; INV-6
- **Spec:** Part XII (evaluation and KE quality: label operations); Part VII (entity resolution: review interface); Part II and App. H (the `human` worksheet group)

## Context

**Reconciles:** Q-41(f) item 5, OQ-358, OQ-186, OQ-222, Y6-X10. Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it.

Four notes size human effort separately. All the figures are E5 and hypothetical.

| Pool | Figure | Source |
|---|---|---|
| K1 labels (calibration, diff labels, audits) | ≈ 20 annotator-hours/day, plus ≈ 420 h once per judge version | `52_K1` D15 (OQ-358) |
| F6 KE audits | ≈ 80 annotator-hours/day ≈ 8.5k clustered statement labels/day | `34_F6` N7 (OQ-222) |
| F3 ER review | 10⁴ reviews/day ≈ 21 reviewers × 8 h ≈ 168 h/day; not priced | `31_F3` N17 (Y6 X-10) |
| K3 removal review | 10⁴ requests/month × 5 min ≈ 830 h/month ≈ 28 h/day | `54_K3` N5; DI-466 |

The notes agree on two things. Staffing, tooling and the review UI are non-goals (meta-plan §3.7), while the interfaces (F3's review queue, F6's label task feed CT-F6-2) are in scope. Lower capacity lengthens gates and never weakens them.

OQ-186 also asks whether structural operations on prominent **person** entities need review at C0 or only from C1. F3 already routes merges over the size guard, and any structural operation on an entity in the top 10⁷ by exposure, to review (`31_F3` D5, D9, D11).

## Decision

1. **One `human` worksheet group (ADR-054).**
   - **Rows:** `k1_label_hours_per_day` 20; `k1_judge_calibration_hours` 420 (one-off, per judge version); `f6_label_hours_per_day` 80; `f3_reviews_per_day` 10⁴ with `f3_review_min` 1 (≈ 60 reviews per reviewer-hour, → ≈ 168 h/day); `k3_removal_review_hours_per_day` ≈ 28 (from DI-466).
   - **Total:** `human_hours_per_day_total` ≈ 296 h/day in steady state, plus the one-offs. Every row is E5 hypothetical.
2. **One price-book rate.** `annotator_usd_per_h` is a placeholder, labelled UNVERIFIED (ADR-055). No dollar figure for human effort is quoted until K4 reads a rate. This retires the "F3 review is unpriced" gap as a known placeholder.
3. **Separate queues, one priority order.** Under contention the order is:
   1. removal review (legal clocks, RM0);
   2. release gates, in deadline order;
   3. F3 structural reviews;
   4. judge calibration;
   5. KE and drift audits;
   6. reservoir refresh.

   Each queue reports backlog and age to K2.
4. **Capacity lengthens, never weakens.**
   - **Label needs.** Every gate states its label need. A gate without its labels waits, and it never passes on fewer labels than its rule requires (`52_K1` D6, `34_F6` D10).
   - **ER under a backlog.** An ER operation awaiting review stays unapplied: the entities stay as they were, and the operation is counted with its age.
5. **Prominent persons at C0 (OQ-186).** Structural operations (merge, split, re-point) on prominent person entities, the top 10⁷ by exposure, **require review from C0**, not only from C1. While review is pending the operation stays unapplied. Person merges never rest on the name alone (`31_F3`'s per-type policy for persons).
6. **Interfaces in scope, staffing out.** The review queue (locks, audit sampling, correction intake) and the label task feed are specified contracts. Staffing, vendor choice and UI are non-goals.

## Consequences

- One number, ≈ 296 h/day (≈ 37 FTE-equivalents at 8 h), makes the human cost visible in one place and priceable once the rate is read.
- Prominent-person review at C0 adds latency to rare but high-impact ER operations and protects the most visible entities from wrong merges.
- The priority order makes a release storm (`52_K1` D15 failure mode) predictable: audits and reservoirs pause first, and they are alarmed.

## Alternatives considered

- **Four separate, unconsolidated pools.** Rejected: nobody can see the total, and contention between them is unmanaged (Y6 X-10).
- **Prominent-person review only from C1.** Rejected: C0 already serves entity paths (Q-38 C1), so a wrong merge of a prominent person is visible from the first release.
- **Fixed staffing in the spec.** Rejected: staffing is a non-goal. Parameters keep the design honest about effort without committing to an organisation.

## Revisit trigger

- K1's v0 campaign measures label throughput or reviewer minutes that differ by more than 50% from these placeholders.
- Any queue's p99 age exceeds its gate SLA for 2 weeks.
- K4 reads an annotator rate.
- G2 overrules the working default.
