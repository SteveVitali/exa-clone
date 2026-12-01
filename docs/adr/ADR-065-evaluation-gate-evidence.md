# ADR-065: Evaluation gate evidence: judge-only gates, the freshness census, eval retention roots vs pins, one activation precondition list per artifact kind, gate-health alarms

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K1-01, REQ-K1-02, REQ-K1-05, REQ-K1-07, REQ-K1-08, REQ-K1-31, REQ-K1-34, REQ-K2-06, REQ-K2-10, REQ-H4-18, REQ-G2-14, REQ-I1-20; INV-169, INV-171, INV-172, INV-174, INV-175
- **Spec:** Part XII (evaluation: gate classes and evidence; observability: gate-health alarms); Part VIII (publication: retention roots); Part IX (H4 evaluation hooks); Part X (Answer checkpoint selection)

## Context

**Reconciles:** CF-188, OQ-359, CF-189, CF-190, Y11-X6, Y11-X4. Cluster `frame-capacity-cost`. CT-214 (F6's gate record) is adopted by K1 as CT-345 and placed here by seam.

1. **Judge-only gates (CF-188, OQ-359).**
   - **What three notes say.** `43_H4` D14 accepts "LLM-judge labels calibrated on human samples" plus "a 1% human audit" for model changes. `36_G2` D11 and `46_I1` REQ-I1-20 (the Tier-2 checkpoint is "measured against an independent stronger judge") read the same way.
   - **What K1 says.** `52_K1` D6.3 allows a judge-only pass only for class P with a margin and a track record. Class M, class A and every circularity-sensitive release need human-labelled diffs.
   - 58_X1 notes that this sets the label load behind X1-G-34.
2. **Freshness (CF-189).** `12_B4` lists S-QC07 (time-sliced nDCG with stale demotion) as a gated slice. `52_K1` D3 shows that paired replays on month-old frames cannot measure freshness. QC-07 therefore runs as a census on the latest release, and the K2 lanes carry the publication → searchable lag.
3. **Retention (CF-190).** G1 B13 keeps public pins ≤ 7 days on a colder path, while K1's eval frames need ≈ 30–60 days. K1 D3 puts frames on retention roots (CT-132) in cold storage, and G5 is to confirm (OQ-360). 58_X1 cites this as context for X1-G-35 and X1-G-59.
4. **Two activation artifacts (Y11-X6).** K1 makes a kind-matched gate record (CT-345) the activation CAS precondition (INV-169). K2 makes a CT-354 data-quality "gate verdict id" a required CAS input (REQ-K2-10). K1's class D names its evidence as "manifest checker; none from K1". Neither note says which artifact is required for which kind.
5. **Gate health (Y11-X4).** K1 asks K2 for pass-rate, waiver-rate and post-pass-rollback alarms and a weekly report (REQ-K1-34; RK-224, waiver culture; OQ-366). K2's catalogue lacks them.

## Decision

1. **K1 D6.3 governs every plane's judge-only gates.**
   - **When judge-only is allowed.** A **judge-only pass** is allowed only for **class P** when three conditions hold: the judge-only lower bound is ≥ −δ/2, the judge's Δ-agreement is ≥ 0.9 over the last 10 releases, and the judge is calibrated for each gated slice. The pass is recorded as judge-only.
   - **When human diff labels are required.** Class M, class A and every circularity-sensitive release need ≥ 50 human diff labels per gated slice, with one sequential top-up to 100. A release is circularity-sensitive if it introduces or changes an LLM in ranking, selection or verification.
   - **Amended text.** `43_H4` D14's "1% human audit", `36_G2` D11's gate protocol and REQ-I1-20 are amended to cite this rule: Answer's Tier-2 checkpoint selection is an M-class gate. A strong judge (ADR-061) is necessary but not sufficient.
2. **Freshness is a census plus lanes (CF-189).**
   - S-QC07 leaves the paired-gate slice list in `12_B4`. QC-07 and the new-literal probe run as **census checks on the latest release** (INV-172).
   - Time-sliced relevance uses Snapshot as-of frames (`52_K1` D3.3).
   - Publication → searchable lag is measured by the K2 lane SLIs (L0, L1i, LR1, LD2; ADR-059), never by a gate.
3. **Retention roots, not pins (CF-190).**
   - **Where frames live.** Eval frames are K1 retention roots (CT-132, CT-342) on cold object storage. At most 2 are live, and each expires before the 180-day payload horizon (REQ-K1-31).
   - **How frames run.** Frames mount on the pin pool under BATCH admission and never borrow serving replicas.
   - **Public pins are unchanged** (≤ 7 days, colder path, G1 B13). G5 confirms pin-pool BATCH capacity for ≈ 50,000 executions per gate (OQ-360, G5's row).
4. **One precondition list per artifact kind (Y11-X6).** The activation CAS checks every listed artifact. If any is missing or of the wrong class it refuses, unless an unexpired waiver exists (`34_F6` D10.9: owner, reason, slice scope, ≤ 14 days, follow-up audit, ≤ 2 per slice per 90 days).

   | K1 class | Artifact kinds | Required evidence at activation |
   |---|---|---|
   | D data release | 60 s web releases; KE promotions under unchanged definitions | CT-354 verdicts at manifest (and promotion) placement; the manifest checker |
   | N numerical equivalence | runtime, kernel, hardware class; gateway route versions | the CT-308 equivalence certificate (or route canary) |
   | P policy scalars | router exemplars, fusion weights, thresholds, calibrators, C-policy and C-stats definitions (ADR-060) | CT-345 record of class P |
   | M model or structure | new model, embedding space, codebook or quantizer, shard map, selection policy | CT-345 record of class M **and** CT-354 verdicts for the data it produced (re-embedded columns, rebuilt segments) |
   | A agentic | effort profiles, controller or prompt versions, verification cascades | CT-345 record of class A |
   | X extraction and render | extractor definitions, render profiles, metadata classifiers | CT-345 record of class X **and** CT-354 template-drift verdicts on the shadow output |
   | K knowledge | F1–F5 artifacts | CT-345 record of class K (the F6 gate matrix on the K1 runner) **and** CT-354 verdicts at promotion |

   - **One schema.** CT-214 is merged into CT-345, so there is one gate-record schema, and F6 produces K-class records in it.
   - **Class from the diff.** The class is derived from the artifact digest diff, never chosen by the requester (REQ-K1-01).
5. **Gate-health alarms (Y11-X4).**
   - **New series** in CT-352/CT-353:
     - gate pass rate per class per week;
     - waiver rate per slice, alarmed at the waiver limit;
     - post-pass rollback rate, meaning bake-triggered rollbacks within 24 h of an activation (`52_K1` D11.5);
     - determinism-canary failures (INV-175).
   - **Response.** All of them ticket and none pages (REQ-K2-06). K2 publishes the weekly report (REQ-K1-34), and K1 consumes it.

## Consequences

- No plane can ship an M-class or circularity-sensitive change on judge labels alone. This raises the human label load behind migration gates (X1-G-34, ADR-017) within ADR-063's capacity.
- Freshness claims rest on measured lanes, not on stale-frame evaluation. QC-07 relevance still gets time-sliced judgments through Snapshot frames.
- Activation has one checklist per kind. The two-artifact ambiguity is gone, at the cost of the CAS reading two registries for M, X and K.
- Waiver culture becomes visible weekly.

## Alternatives considered

- **Accept H4's "1% human audit" for model changes.** Rejected: it is the failure mode `52_K1` F5 documents, where judges are weakest among top systems.
- **Keep S-QC07 as a paired gate on a fresh frame per release.** Rejected: frames must outlive several releases for paired labels to be shared (`52_K1` D3), and per-release frames would multiply cold storage and labels.
- **Hold eval frames as public pins.** Rejected: pins are ≤ 7 days, and holding frames hot costs serving capacity (G1 B13).
- **K1 record only, with CT-354 advisory.** Rejected: data-quality failures in a model's output data (empty re-embeds, template drift) would ship behind a passing quality gate.

## Revisit trigger

- K1's v0 campaign measures judge Δ-agreement or σ_d that changes D6.3's thresholds.
- The post-pass rollback rate exceeds 10% of activations in a quarter.
- G5 cannot provide pin-pool BATCH capacity for a gate.
- A new artifact kind appears that fits no class.
