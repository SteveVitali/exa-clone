# Part XII — Cross-cutting: evaluation, observability, reliability, security and compliance, cost

## §XII.0 Overview: the cross-cutting planes

**Role in HLD v2.** Four cross-cutting boxes sit beneath the planes (`Y13` §4.1, §4.3). None is a data path: each owns **a gate, a register or a book** that every plane consumes, and none adds a stack (`Y11` §4.1, §4.4).

| Box (row) | Section | Owns | Contracts (§III.15) | Key ADRs |
|---|---|---|---|---|
| Evaluation plane (K1, with F6) | §XII.1 | the gate record every activation CAS checks; frames, judges, statistics | CT-308, CT-314, CT-340…350 | ADR-060…065 |
| Observability and reliability (K2) | §XII.2 | SLO, data-quality, state and drill registers; coordination; region state | CT-351…355, CT-357…360 | ADR-048, ADR-056, ADR-059, ADR-074, ADR-078, ADR-079 |
| Removal, security and compliance (K3) | §XII.3 | the removal service and quorum; basis table; holds; four security registers | CT-071, CT-361…371, CT-377 | ADR-048…053, ADR-074, ADR-077 |
| Cost model (K4) | §XII.4 | price book, unit costs, COGS roll-up, cost ceilings | CT-372…375 | ADR-054, ADR-055, ADR-057, ADR-058, ADR-075, ADR-077 |

**Paths.** K3 owns the one cross-cutting path, removal (§III.3.4). K1 sits on the publication edge of every write: no artifact version activates without kind-matched evidence (INV-169). K2 measures all four paths over the lanes of §III.5. K4 prices every path's usage records.

**How they connect** (`Y11` §4.1). K1's gate record and K2's data-quality verdicts are the two activation preconditions (§XII.1.7.1). K2's canaries and lane histograms measure K3's clocks. K2's dashboards carry K1's online aggregates (CT-348) and K4's unattributed ratio. K4 prices what the others spend: judge tokens, frames, telemetry, the US standby option (ADR-055 item 8).

**Seams.** The suppression record, reach table and `D_max` rule are §III.10's; purges and copy classes are §VI.5's; lanes and clocks are §III.5 and §III.4.2; region topology is §III.13; §II.7 summarises cost from §XII.4; the model plane (§VI.3) and lease broker (§XI.1) are cited, never restated. **Plane-wide REQs:** none.

## §XII.1 Evaluation science and the evaluation plane

### §XII.1.1 Problem & product contract

- **In scope:** release gates for every definition change; frozen frames and replay; judges, labels and statistics; the metric catalogue; the agentic harness and comparison adapter; online monitors; the latency method; the v0 measurement campaign.
- **Out of scope:** the KE metric ladder and label store (F6, §VII.6, on K1's runner); any training (HD-9; ADR-060); online A/B gating.
- **Assumptions:** agents give no click signal; determinism (INV-2) makes unchanged rankings identical; human label hours are the binding constraint (`52_K1` D15).
- **The hard part:** gating ≈ 25 slices for non-inferiority without blocking every neutral release, with judges that are weakest among top systems and under circularity (`52_K1` F5).

K1 serves no wire surface; it certifies the quality behind §I.6.1, §I.6.4 and §I.6.5. The gap to the cloned service is a tracked risk (Q-31; RK-004).

### §XII.1.2 Requirements

**Functional (top three first).**

- **REQ-K1-01 (MUST)** `stage: S0` Every gateable artifact kind maps to one gate class (D, N, P, M, A, X, K). The class is derived from the artifact digest diff, and the activation CAS refuses a gate record of the wrong class. *Acceptance:* a heavy-model change submitted as class P is refused. *(source: `52_K1`; ADR-060, ADR-065)*
- **REQ-K1-02 (MUST)** `stage: S0` Gate records use the CT-214 shape with the CT-K1-6 fields (frames, suite@v, judge@v, label counts, replay diff classes, power per slice, independence attestation, stats library version, seed). *Acceptance:* schema validation on every record. *(source: `52_K1`; ADR-065)*
- **REQ-K1-03 (MUST)** `stage: S0` Each gated slice reports its primary metric with a one-sided 95% non-inferiority bound on the paired per-query difference. Every slice and the worst slice appear, with no weighted-mean gate. *Acceptance:* the record lists all registered gated slices. *(source: `52_K1`; ADR-036)*
   - *Amended by ADR-036:* every slice and the worst slice are applied per language sub-slice.
- **REQ-X2-72 (MUST)** `stage: S0` — derived: the activation CAS is S0 (K1, G5). The activation CAS checks the precondition list for the artifact's K1 class (ADR-065 §4). *Acceptance:* an M-class activation with a gate record but no CT-354 verdict is refused. *(source: `59_X2`, was REQ-X2-fcc-07, `frame-capacity-cost`; ADR-065)*
- **REQ-X2-69 (MUST)** `stage: S0` — derived: the registries that refuse unclassed artifacts exist from S0. Every fitted artifact declares one HD-9 class (C-policy, C-stats, C-index, C-rules). Registries refuse unclassed artifacts and any weight change to a registered model. *Acceptance:* a registry lint test with an unclassed artifact and a modified-weight artifact. *(source: `59_X2`, was REQ-X2-fcc-04, `frame-capacity-cost`; ADR-060)*
- **REQ-K1-07 (MUST)** `stage: S0` Replays run on frozen frames (open-index retained release, closed corpus or as-of). Each replayed execution binds one read set, and the current deny set applies. *Acceptance:* the frame id and read-set token are recorded per execution. *(source: `52_K1`; ADR-065)*
- **REQ-K1-09 (MUST)** `stage: S0` Diffs are classified as identical, removal, model_set, content or unexplained. Content and unexplained diffs block, and removal diffs are excluded from numerator and frame. *Acceptance:* a fixture with a mid-frame suppression yields `removal` and passes. *(source: `52_K1`)*
- **REQ-K1-10 (MUST)** `stage: S0` Unjudged documents in the evaluated depth are never scored as non-relevant. A run is scored only when all its top-k items have judgments or labels. *Acceptance:* the scorer refuses an incompletely judged run. *(source: `52_K1`)*
- **REQ-K1-11 (MUST)** `stage: S0` Judgments are cached by `(query_digest, content_key, rubric@v, judge@v, template@v, order)` and are never stored as labels. *Acceptance:* the label store refuses judge-origin writes. *(source: `52_K1`)*
- **REQ-K1-12 (MUST)** `stage: S0` Deterministic graders (identity, containment, tolerance cells, filter and version checks) run before any LLM judge. *Acceptance:* grader-order trace per item. *(source: `52_K1`)*
- **REQ-K1-13 (MUST)** `stage: S0` Pairwise judgments run in both orders, and a split verdict is a tie. *Acceptance:* swap-consistency field present on every pairwise judgment. *(source: `52_K1`)*
- **REQ-K1-14 (MUST)** `stage: S0` A judge never evaluates a system whose model set, `LlmSelect`, synthesis or verifier roles include a model from the judge's excluded families. Gold derived from a model's own outputs never gates that model. *Acceptance:* the independence attestation refuses a seeded conflict. *(source: `52_K1`; ADR-061)*
- **REQ-K1-16 (MUST)** `stage: S0` Absolute slice estimates are PPI-rectified with a human-labelled query subset. *Acceptance:* estimator `ppi` with both terms' SEs in the record. *(source: `52_K1`)*
- **REQ-K1-17 (MUST)** `stage: S0` M- and A-class releases, circularity-sensitive releases, and any slice whose judge-only bound is within δ/2 of the margin carry ≥ 50 blind human diff labels per affected slice. *Acceptance:* the record shows human counts per slice. *(source: `52_K1`)*
- **REQ-K1-20 (MUST)** `stage: S0` Queries are hash-partitioned into dev, gate and sealed. Scalar fitting reads dev only, and gates read gate only. The sealed partition runs quarterly. *Acceptance:* partition audit; a sealed-vs-gate gap alarm. *(source: `52_K1`)*
- **REQ-K1-21 (MUST)** `stage: S0` Every gated suite reports its closed-book memorisation share and degraded-search sensitivity. An insensitive suite is a monitor only. *Acceptance:* both numbers per suite per regeneration (extends REQ-I2-26 to retrieval). *(source: `52_K1`)*
- **REQ-K1-22 (SHOULD)** `stage: S0` Synthetic and KE-derived suites are regenerated every 3–6 months, and agentic gold is built by a committee of model families. *Acceptance:* suite metadata `regenerate_by`. *(source: `52_K1`)*
- **REQ-K1-23 (MUST)** `stage: S0` K1 produces `EquivalenceCertificate` (CT-308) and `AnnRecallReport` (CT-314) on every relevant change and nightly. Certificate thresholds are calibrated from measured run-to-run variance. *Acceptance:* certificates and reports attached to registrations. *(source: `52_K1`; ADR-014)*
- **REQ-K1-24 (MUST)** `stage: S0` K1 runs the lexical exhaustive-vs-pruned identity audit nightly per tier and the stats-rotation rank-correlation check per rotation. *Acceptance:* audit records (REQ-G1-07, REQ-G5-17). *(source: `52_K1`)*
- **REQ-K1-25 (MUST)** `stage: S0` The metric catalogue reports extraction fidelity, in-document groundedness, retrieval groundedness, answer correctness and list completeness separately (REQ-A4-08), with the per-stage instruments of D8 [§XII.1.11]. *Acceptance:* the catalogue lists each with slice, N and CI. *(source: `52_K1`)*
- **REQ-A4-08 (MUST)** `stage: S0` — derived: K1 builds the metric catalogue (S0). The evaluation design reports extraction fidelity, in-document groundedness, retrieval groundedness, answer correctness and list completeness (row-F1) separately, and supports point-in-time replay. *Acceptance:* K1 metric catalogue (F13). *(source: `04_A4`)*
- **REQ-A8-18 (MUST)** `stage: S0` — derived: K1 metric catalogue (S0). K1 metrics:
   - deterministic identity graders before LLM judges;
   - correctness × groundedness × citation precision for grounded answers;
   - row/item/discovery P/R/F1, with optional and ungraded gold, for list and table outputs;
   - empty retrieval = 0;
   - task-level bootstrap 95% CIs on every reported metric.
   *Acceptance:* the metric spec in K1. *(source: `09_A8`)*
- **REQ-K1-26 (MUST)** `stage: S0` The routing gate is regret per slice against the candidate-plan set, with class accuracy reported only (REQ-H1-17). Expansion and objective toggles are ablated per release. *Acceptance:* gate log fields. *(source: `52_K1`)*
- **REQ-A8-17 (MUST)** `stage: S0` — derived: the K1 harness with retrieval adapters is S0; its product-agent adapter is REQ-K1-27 (S3). The K1 harness runs a fixed, versioned reference agent loop with swappable retrieval adapters, including an Exa comparison adapter. It applies explicit budgets with degraded-result marking and per-task cost capture. *Acceptance:* one suite runs against both the clone and Exa. *(source: `09_A8`)*
  - *Amended by ADR-081 item 2 (Q-51):* the comparison against the reference runs only with the reference provider's written permission, as ADR-062 already gates the comparison adapter (REQ-X2-74). Without it, the acceptance is that one suite runs against the clone and the comparison adapter's requests validate against the documented contract (S-046), with no call dispatched.
- **REQ-K1-27 (MUST)** `stage: S3` — override: class-A gates read CT-I2-8 fields from the product agent, which exists from S3 (I2). The agentic harness runs a fixed versioned reference loop with swappable adapters (including a comparison adapter with a pinned request body) and the product agent. Class-A gates require per-effort cost–quality non-inferiority and stop-reason-mix bounds. *Acceptance:* one suite runs on both adapters; class-A records carry CT-I2-8 fields per effort. *(source: `52_K1`; ADR-062)*
- **REQ-X2-74 (MUST)** `stage: S0` — derived: K1 owns the comparison adapter (S0); a run needs an operator grant (ADR-062). A comparison-adapter run requires a recorded operator grant id and K3 terms confirmation in CT-349. *Acceptance:* a run without a grant id is refused before dispatch. *(source: `59_X2`, was REQ-X2-fcc-09, `frame-capacity-cost`; ADR-062)*
  - *Amended by ADR-081 item 2 (Q-51):* K3's terms confirmation is the reference provider's written permission; without it no comparison-adapter call is dispatched, whatever grant the operator records.
- **REQ-K1-28 (MUST)** `stage: S3` — override: agent suites need the S3 agent runtime (I2). Agent suites run ≥ 3 seeds per task and report run-to-run variance separately from task-sampling intervals. *Acceptance:* record fields. *(source: `52_K1`)*
- **REQ-K1-29 (MUST)** `stage: S0` Online measurement is canaries, shadow on opted-in traffic, ε ≤ 1% exploration with logged propensities, and k-gated aggregates. None of them is a gate. A post-activation bake can trigger a one-release rollback. *Acceptance:* a seeded live regression on a canary rolls back. *(source: `52_K1`; ADR-017, ADR-064)*
- **REQ-X2-73 (MUST)** `stage: S6` — derived: opt-in evaluation logs and exploration are a C2 extension (ADR-064). Tenant policy carries `eval_logging` and `eval_exploration`, both off by default. Exploration requires both. *Acceptance:* a router exploration on a tenant with only `eval_logging` is refused. *(source: `59_X2`, was REQ-X2-fcc-08, `frame-capacity-cost`; ADR-064)*
- **REQ-K1-30 (MUST)** `stage: S0` Latency measurement follows D13 [§XII.1.11]: server-side per stage against `bud_*`; client-side with a pinned client and body, salting, warm-up, region and host, p50/p99 with n. *Acceptance:* the latency report template. *(source: `52_K1`)*
- **REQ-A8-19 (MUST)** `stage: S0` — derived: K1 latency methodology (S0). The latency methodology pins the client and request body, reports client and server latency separately, salts queries against caches, runs a warm-up, records region and host, and reports p50 and p99 with n. *Acceptance:* the latency report template. *(source: `09_A8`)*
- **REQ-K1-32 (SHOULD)** `stage: S0` The v0 measurement campaign (D14 [§XII.1.10]) produces a CT-K1-11 report for each listed OQ before C0 ratification, updating the named worksheet rows. *Acceptance:* each report names its worksheet row. *(source: `52_K1`)*
- **REQ-K1-34 (SHOULD)** `stage: S0` Waivers follow `34_F6` D10.9 (owner, reason, slice scope, ≤ 14 days, follow-up audit, ≤ 2 per slice per 90 days), and K2 reports gate pass, waiver and post-pass rollback rates weekly. *Acceptance:* the weekly report. *(source: `52_K1`; ADR-063, ADR-065)*

**Non-functional** (each → deep dive · drill · metric).

- **REQ-K1-04 (MUST)** `stage: S0` min_n per gated slice is set so the all-slice false-block probability for a neutral release is ≤ 10%. Underpowered slices are labelled and cannot alone pass or block. *Acceptance:* a simulated neutral release on v0 variances passes ≥ 90% of 1,000 runs. *(source: `52_K1`)*
   - → §XII.1.7.2 · K1-FD-6 (§XII.1.9) · gate pass rate (§XII.1.11)
- **REQ-K1-05 (MUST)** `stage: S0` Zero-tolerance properties (filter violations, version-bound violations, removal leaks, H-PKG introduced, locator re-render mismatches, hard-filter survival) are census-checked over every query and negative control in their slices. *Acceptance:* a seeded single violation blocks. *(source: `52_K1`; ADR-038, ADR-065)*
   - → §XII.1.7.2 · K1-FD-5 (§XII.1.9) · census violations (§XII.1.11)
- **REQ-K1-06 (MUST)** `stage: S0` A failing slice gets exactly one sequential top-up doubling n before the verdict. *Acceptance:* gate-log fields `topup_n` and the final bound. *(source: `52_K1`)*
   - → §XII.1.7.2 · K1-FD-6 (§XII.1.9) · top-up share (§XII.1.11)
- **REQ-K1-08 (MUST)** `stage: S0` A determinism canary (baseline replayed twice) must yield an empty diff, or that artifact kind's gates are blocked. *Acceptance:* a seeded non-deterministic runtime blocks. *(source: `52_K1`; ADR-065)*
   - → §XII.1.7.1 · K1-FD-3 (§XII.1.9) · determinism-canary failures (§XII.1.11)
- **REQ-K1-15 (MUST)** `stage: S0` Each judge@v has a calibration report per gated slice (κ graded and binary, confusion, per-grade accuracy, PPI rectifier with SE, Δ-agreement) before it may gate. *Acceptance:* a gate with an uncalibrated judge is refused. *(source: `52_K1`; ADR-060, ADR-061)*
   - → §XII.1.7.3 · K1-FD-2 (§XII.1.9) · κ and Δ-agreement (§XII.1.11)
- **REQ-K1-18 (MUST)** `stage: S0` A daily judge drift canary (≥ 2,000 human-labelled pairs) freezes a judge version for gating on breach. *Acceptance:* a seeded shift freezes it. *(source: `52_K1`)*
   - → §XII.1.7.3 · K1-FD-1 (§XII.1.9) · drift-canary κ (§XII.1.11)
- **REQ-K1-19 (MUST)** `stage: S0` No raw tenant query or result enters a QuerySet, frame or label store except under an opt-in tenant policy (C2), region-confined. *Acceptance:* the provenance validator refuses tenant text; a ZDR-mode test shows no retention. *(source: `52_K1`; ADR-017, ADR-061, ADR-064)*
   - → §XII.1.7.4 · K1-FD-7 (§XII.1.9) · provenance refusals (§XII.1.11)
- **REQ-K1-31 (MUST)** `stage: S0 (pin-pool clause at S6)` — override: the pin pool is built at S6 (REQ-X4-36, §XV.1). Eval frames are registered retention roots with `expires_at` before the payload horizon. Replays run on the pin pool under BATCH admission and never borrow serving replicas. *Acceptance:* the retention-root registry; pin-pool queue metrics. *(source: `52_K1`; ADR-065)*
   - *Stage split (O4 review, Appendix E):* until S6 builds the pin pool, replays run in an S0 replay pool under BATCH admission on the `ref` profile and still never borrow serving replicas. The pin-pool clause binds from S6; retained open frames on the pin pool stay the S8 hook (§XV.3).
   - → §XII.1.7.4 · K1-FD-8, K1-FD-9 (§XII.1.9) · BATCH queue depth (§XII.1.11)
- **REQ-K1-33 (MUST)** `stage: S0` Every judge, comparison-adapter and replay call reserves budget on owner `eval` through I4 before dispatch. *Acceptance:* the budget ledger shows reservations per gate. *(source: `52_K1`; ADR-061, ADR-062)*
   - → §XII.1.7.4 · K1-FD-8 (§XII.1.9) · `eval` spend share (§XII.1.11)
- **REQ-X8-1 (MUST)** `stage: S0 (re-run at each C-stage sign-off)` A contract-fidelity check suite (the eleven X8 checks, plus any check a later ADR names) compares the clone's defaults with the reference's recorded documentation, pinned and dated (S-046 and the docs prose). A check runs against the reference's live API only with the reference provider's written permission (ADR-081 item 2; as ADR-062 gates the comparison adapter): then it runs read-only within a $1 budget per run, and each call is logged with its date, request shape (key redacted), request id and reported cost; the log is published only as far as that permission allows. Any contradiction opens an ADR amendment before sign-off. *Acceptance:* a dated check log exists for the gate, naming each check's documentation source or permission record, and every contradicted default has an ADR amendment. *(source: `67_X8` *(omitted from the public edition)*; Q-12; ADR-081 item 2)*
   - → MG-S0 item 10 and MG-C0 (§XV.1) · check-log readout per gate

### §XII.1.3 Back-of-envelope

Design point unless stated; worksheet v4 (these lines are unchanged from v3).

| Number | Value · unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|
| Gated slices | 25 slices | PROPOSED | the multiplicity the statistics absorb | `H:k1_gated_slices` |
| Queries per slice | 1,000 (n ≈ 830 at δ = 1 nDCG point, σ_d 0.067) | derived (E5) | suite size, min_n | `H:k1_queries_per_slice`; `52_K1` §1.3 |
| Neutral pass at 80% power | 0.8²⁵ ≈ 0.4% · all slices | derived | power each slice near 99.6% | `52_K1` §1.3 (not a worksheet line) |
| Judge cost per incremental gate | 2.40×10⁷ tokens; $2.26 (S) · $76.4 (F) | derived, price book v2 | any judge class is affordable (ADR-061) | `H:k1_judge_tokens_per_gate`, `H:k1_judge_usd_per_gate_s`, `H:k1_judge_usd_per_gate_f` |
| Retained frames | 2 frames · $1.75k/month cold | derived | retention roots, not pins | `H:k1_frames_retained`, `H:k1_frames_usd_month` |
| Annotators | 20 h/day + 420 h per judge version | hypothetical | capacity lengthens gates (ADR-063) | `H:k1_label_hours_per_day`, `H:k1_judge_calibration_hours` |
| Replay | 0.018 GPU-s per auto execution; ≈ 50,000 executions per gate | derived | pin-pool time, not GPU, binds | `H:read_gpu_s_per_full_exec`; OQ-360 |
| Comparison adapter | $0/month by default | ruled | runs only under a grant and the reference provider's written permission (ADR-062; ADR-081 item 2) | `H:adapter_usd_month` |

Gated slices ≠ queries ≠ judged (query, doc) pairs (`Y11` §6.1).

### §XII.1.4 Interfaces / API

**Core entities.** *Suite and slice* (CT-340: δ, min_n, owner; worst slice always reported). *Query set* (CT-341: provenance-typed, dev / gate / sealed). *Frame* (CT-342: a retention root). *Judgment* (CT-343: a cached prediction, never a label; labels live in CT-211). *Gate record* (CT-345, adopting CT-214).

**Produced.** CT-344 `EvaluationRequest` (idempotent on `(artifact_kind, to_digest, suite@v)`; K1 derives the class); CT-345 to every activation CAS, K2 and E5; CT-346 and CT-347 gate the judges; CT-348 k-gated aggregates to K2, H1, D3; CT-349 comparison runs with their grant; CT-350 measurement reports to the worksheet; CT-308 and CT-314 as harness producer (owners §VIII.2, §VIII.3); producer roles on CT-086, CT-097 and CT-132. **Consumed.** CT-065 and CT-066 (one read set per replay), CT-071 (the current deny set applies), CT-211 and CT-216 (F6), CT-018 (synthetic queries), CT-354 (the second activation precondition), CT-157, and the policy digests that define a diff.

### §XII.1.5 Data model

Records (`52_K1` §4): suite and slice `(suite_id, version)`; query `query_id` in `query_set_id@v`, partitioned by query hash into dev / gate / sealed, never tenant text; frame `frame_id` (open-index retained release, 10⁷-doc closed corpus, or as-of), ≤ 2 live, `expires_at` before the 180-day payload horizon; run, result and diff keyed `(run_id, query_id, rank)` with `replay_class ∈ {identical, removal, model_set, content, unexplained}`; judgment keyed `(query_digest, content_key, rubric@v, judge@v, template@v, order)`, cached across frames; estimate, gate record and calibration kept while the gated artifact is rooted. A label's item digest covers query, `content_key` and rubric, so a changed page is a new item; under removal, labels keep their verdict and replays drop the item from numerator and frame. Logically a frame is a reference to a retained release; physically its segments sit on cold object storage and mount on the pin pool under BATCH admission (ADR-065 item 3). The runner runs in the home region; opt-in C2 logs stay in the tenant's region (ADR-064).

### §XII.1.6 High-level design

1. *Gate path.* An owner submits CT-344; the runner derives the class from the digest diff, resolves suite and frames, and replays baseline and candidate on the pin pool, one read set per execution.
2. The determinism canary (baseline twice) runs; the diff is classified; census checks run over every query and negative control.
3. Only new `(query, content_key)` pairs are judged, cache first, both orders for pairwise; humans label PPI subsets and diffs where required.
4. Paired, PPI and census estimators run per slice with a power check and one top-up; the gate record goes to the activation CAS, which also reads the kind's CT-354 verdicts.
5. *Nightly:* CT-308 certificates, CT-314 recall, lexical pruning identity, judge drift canary. *Online:* canaries, opted-in shadow, ε-exploration, CT-348 aggregates: monitors and rollback triggers only.

```
owners ─CT-344─> K1 runner (home, BATCH): frames -> replay A,B -> canary -> diff -> census
                    -> judgments (cache) -> human labels -> estimators -> CT-345 ─┐
nightly audits (CT-308, CT-314, drift)  online monitors (CT-348) -> rollback      v
                                         CT-354 verdicts ───────────────> activation CAS
```

```mermaid
flowchart TD
  OWN[owners] -->|CT-344| RUN[K1 runner]
  RUN --> REP[replay on frames]
  REP --> CAN[canary, diff, census]
  CAN --> JUD[judgments and human labels]
  JUD --> EST[estimators, power, top-up]
  EST -->|CT-345| CAS[activation CAS]
  DQ[CT-354 verdicts] --> CAS
  ONL[online monitors] -.->|rollback| CAS
```

### §XII.1.7 Deep dives

#### §XII.1.7.1 Gate class from the diff; one precondition list per kind

*Discharges* REQ-K1-08. *Invariants:* INV-169, INV-175. A 60 s data release cannot be slice-gated and a model swap cannot ship on a scalar gate, so the class comes from the digest diff, never from the requester (ADR-060 item 7). The CAS refuses on any missing or wrong-class artifact unless a waiver is unexpired (ADR-065 item 4):

| Class | Kinds | Evidence at activation |
|---|---|---|
| D | 60 s releases; KE promotions under unchanged definitions | CT-354 verdicts; manifest checker |
| N | runtime, kernel, hardware; gateway routes | CT-308 certificate (or route canary) |
| P | exemplars, weights, thresholds, calibrators (C-policy, C-stats) | CT-345 class P |
| M | model, space, codebook, quantizer, shard map, selection policy | CT-345 class M **and** CT-354 on the data it produced |
| A | effort profiles, controllers, prompts, cascades | CT-345 class A |
| X | extractors, render profiles, classifiers | CT-345 class X **and** CT-354 template drift |
| K | F1–F5 artifacts | CT-345 class K (F6 matrix) **and** CT-354 at promotion |

A non-empty canary diff blocks every gate of that kind. **Chose** derived classes. **Switch when** a new kind appears: it gets a row by ADR.

#### §XII.1.7.2 Statistics designed for multiplicity

*Discharges* REQ-K1-04, -05, -06. *Invariants:* INV-174, INV-172. n = ((z_α + z_β) σ_d / δ)²; 25 slices passing a neutral release with probability 0.9 need β ≈ 0.004, so n ≈ 830 → 1,000 (`52_K1` §1.3). Underpowered slices cannot alone pass or block; one top-up doubles n. Zero-tolerance properties are counted over every query; QC-07 freshness is a census on the latest release and its lag a K2 lane (ADR-065 item 2). **Chose** powered per-slice non-inferiority plus census. **Switch when** v0 measures σ_d differently (OQ-K1-3): min_n changes, the method stays. Bonferroni controls false passes, not false blocks.

#### §XII.1.7.3 Judges for breadth, humans as anchors

*Discharges* REQ-K1-15, -18. *Invariants:* INV-170, INV-101, INV-103. Judges of any class sit behind the gateway, pinned with excluded families (ADR-061). Prompt wording moves judge–assessor κ from 0.20 to 0.64, and rankings collapse under circularity (top-5 τ −0.40) (`52_K1` F3, F5). PPI rectification gives ≈ 4.9× the effective sample per human label on hypothetical variances. A judge-only pass is allowed only for class P (bound ≥ −δ/2, Δ-agreement ≥ 0.9 over 10 releases, calibrated per slice); M, A and circularity-sensitive releases need ≥ 50 human diff labels per slice (ADR-065 item 1). **Chose** judge breadth, human anchors. **Switch when** a judge's record widens the class-P allowance; never for class M.

#### §XII.1.7.4 Frozen frames, privacy and spend

*Discharges* REQ-K1-19, -31, -33. *Invariants:* INV-173, INV-6. Frames never borrow serving replicas. Queries come from pinned public benchmarks, k-anonymous demand topics, audited KE statements, eval-only fixtures and, at C2 only, opt-in logs (`52_K1` D4; ADR-064); exploration needs both consent flags. Every judge, adapter and replay call reserves on owner `eval` before dispatch. **Chose** offline paired gates. **Switch when** tenants opt in at scale: propensity replay becomes a second input for router policy, never an A/B gate.

### §XII.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Judge breadth + human anchors | human-only pools bias at scale; judge-only collapses at the top | — | ADR-061, ADR-065 |
| Paired per-query non-inferiority (sign-flip, paired bootstrap) | over per-system intervals and the t-test | v0 favours one test | — |
| Per slice + worst slice | a weighted mean hides small-slice regressions | — | — |
| Canaries, shadow, ε-exploration | A/B breaks ZDR and needs clicks | opt-in at scale | ADR-064 |
| Retained frames + closed corpus + as-of | a live index is a moving baseline | — | ADR-065 |
| Fixed reference loop + comparison adapter | public suites cannot isolate retrieval | — | ADR-062 |

### §XII.1.9 Failure modes & drills

Ids follow ADR-059 item 6: `52_K1` §9 drill #n is **K1-FD-n**.

| Drill | Fault | Detection | Recovery | INV |
|---|---|---|---|---|
| K1-FD-1 | judge model updated under a stable name | drift canary κ −0.12 | freeze `judge@v`; human diffs; recalibrate | INV-101, INV-170 |
| K1-FD-2 | new `LlmSelect` shares the judge's family | attestation refuses | switch judge family | INV-170 |
| K1-FD-3 | non-zero sampling temperature in a runtime | canary diff non-empty | block the kind; fix; re-certify | INV-175, INV-2 |
| K1-FD-4 | synthetic suite leaks into tuning | sealed-vs-gate gap | regenerate `gate`; re-run on `sealed` | INV-103 |
| K1-FD-5 | suppressed URL reappears in a frame | census; class `removal` | fix the frame's deny application | INV-4 |
| K1-FD-6 | 25 slices at 80% power | pass and waiver rates | min_n per §XII.1.7.2; top-up | INV-174 |
| K1-FD-7 | tenant query pasted into fixtures | provenance validator; ZDR canary | delete; audit; K3 | INV-173 |
| K1-FD-8 | replay campaign saturates the pin pool | BATCH queue depth | priority order; never borrow replicas | INV-6 |
| K1-FD-9 | frame expires mid-gate | `expires_at` precheck | newer frame; labels reused by `content_key` | INV-3 |
| K1-FD-10 | structural release regresses live | bake canary + two aggregates | one-release rollback; add a slice | INV-174 |

**Drill, circular gold:** a space passes every slice because S-QC05 gold came from KE records resolved with that space; gold comes only from F6's eval-partition audited statements (OQ-K1-6).

### §XII.1.10 Evolution

v0 (`H:served_docs` 5×10⁶): the closed corpus is the whole index; census labels on ≈ 200-query slices; slices start as monitors (`61_X4` §5.10); D14 reports via CT-350. Design point: 25 gated slices at 1,000 queries, PPI, human diffs. 10×: frames scale with bytes, slices with the measured mix, judge cost with diff volume (no distillation, HD-9). **Deliberately not:** online A/B gates, tenant text without opt-in, weighted-mean gates, judges as labels.

### §XII.1.11 Observability & evaluation

- **Gate health** (REQ-X2-76): pass rate per class, waiver rate per slice, post-pass rollback rate, canary failures; all ticket (ADR-065 item 5).
- **Judges and overfitting:** κ, Δ-agreement, drift κ per `judge@v`; sealed-vs-gate gap; memorisation and degraded-search sensitivity.
- **Capacity:** BATCH queue depth; `eval` spend against ≤ 1% of read GPU and ≤ 0.5% of agentic tokens (`52_K1` §1.2); label backlog per queue (ADR-063).
- **Catalogue (D8):** extraction fidelity, in-document and retrieval groundedness, answer correctness, list completeness, each with slice, N, CI; correctness × groundedness × citation precision; row/item/discovery P/R/F1; empty retrieval = 0; task-level bootstrap CIs.
- **Latency (D13):** server-side per stage against `H:bud_auto_sum` and `H:bud_lite_sum`; client-side pinned, salted, warmed; p50/p99 with n; targets §II.6.
- **K1's own artifacts:** a `judge@v` gates only once calibrated; the statistics library passes REQ-K1-04's simulation.

### §XII.1.12 Acceptance criteria, build stage & hardening hooks

Each REQ's hook is in its definition; rows group REQs by how the hook is checked. *det* = deterministic (unit, property, DST, lint, replay); *agentic* = K1 gate or O-row review.

| REQs | Stage | Checkable outcome | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-K1-01, -10, -13, -14, -34, REQ-X2-72, -73 (S6), -74 | S0 | each REQ's seeded refusal fixture → refused | L1 | det |
| REQ-K1-02, -22, REQ-X2-69 | S0 | records and registries → schema or registry lint passes; bad fixture fails | L0 | det |
| REQ-K1-04 | S0 | 1,000 neutral releases on v0 variances → ≥ 90% pass | L3 | det |
| REQ-K1-03, -05…-09, -11, -12, -15, -16, -18, -20, -21, -23…-26, REQ-A4-08, REQ-A8-17, -18 | S0 | GC frames, gate runs and nightly audits → the record fields and verdicts each hook names | L6 | det |
| REQ-K1-27, -28 | S3 | one suite on both adapters → class-A fields per effort; ≥ 3 seeds | L6 | det |
| REQ-K1-19, -31, -33 | S0 (-31 pin-pool clause: S6) | ZDR-mode run, retention registry, budget ledger → no retention; `expires_at`; `eval` reservations | L4 | det |
| REQ-K1-29, -30, REQ-A8-19 | S0 | seeded canary regression → rollback; latency report → template complete | L7 | det |
| REQ-K1-17, -32 | S0 | human label counts per slice; CT-350 report names its row | L6 | agentic |
| REQ-X8-1 | S0, then each C-stage sign-off | dated check log against the recorded documentation (live calls only with the reference provider's written permission, read-only within $1 per run) → every contradicted default has an ADR amendment | L6 | det |

**Walk REQs:** REQ-X1e-07, REQ-X1e-08, REQ-X1e-09, REQ-X1e-11 (§XIII.5); REQ-X1b-04 (§XIII.2).

**Hardening hook** (`61_X4` §5.5; §XV.3). *Day one:* gate records, activation CAS, frames, judge registry. *Off at v0:* retained open frames on the pin pool, PPI, top-up. *Simulation:* neutral-release run, ≥ 90% of 1,000 (REQ-K1-04). *Cashed in:* S8, S9.

### §XII.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-088, 2025-05-30): an LLM grades the top 5 with a prompt tuned to 97% (easy) / 83% (hard) human agreement.
> - **DISCLOSED** (S-118, commit 2026-11-02): a fixed agent loop with swappable search adapters and bootstrap intervals.
> - **UNKNOWN** (S-088, 2025-05-30): release-gating policy, slices, label volume.

## §XII.2 Observability and reliability

### §XII.2.1 Problem & product contract

- **In scope:** the signal model; the SLO, alert, data-quality, authoritative-state and drill registers; the URL dossier; coverage and freshness dashboards; failure domains; backups and restores; the coordination service and fencing; regional failover; the drill programme.
- **Out of scope:** lane and clock definitions (§III.5, §III.4.2); removal semantics (§XII.3); region topology and replication transport (§III.13, §VIII.5); technology (§XIV.5).
- **Assumptions:** one fenced home region (HD-10); most bytes rebuildable (HD-2); ≈ 2–3×10² linearizable writes/s cover every pointer, lease and epoch (`53_K2` N8).
- **The hard part:** losing the home region without forking write authority and without every read region failing closed on removal freshness (`Y11` §7, XK-1).

K2 backs the notices of §I.3.9, the refuse-not-fall-back rule of §I.6.13, and every lane §I.3.7 promises.

### §XII.2.2 Requirements

**Functional (top three first).**

- **REQ-K2-01 (MUST)** `stage: S0` Every metric conforms to CT-K2-1: it names lane, surface or hop, population with exclusions, unit, and region, as a mergeable histogram or counter, with no host, URL, tenant or query labels. *Acceptance:* a schema lint over metric registrations; a cardinality budget alarm at 10⁴ histogram series per region. *(source: `53_K2`; ADR-059)*
- **REQ-K2-05 (MUST)** `stage: S0` The SLO registry (CT-K2-2) contains §5.2 [§XII.2.11]'s availability, latency, completeness, freshness and correctness SLIs per surface and region, with PROPOSED targets as configuration. *Acceptance:* a dashboard per SLO with a 30-day budget. *(source: `53_K2`; ADR-056, ADR-059)*
- **REQ-K2-12 (MUST)** `stage: S0` The URL dossier (CT-K2-5) returns the first blocking stage with a closed reason code over §5.4 [§XII.2.6]'s stages, states `unknown{stage}` when a record has aged out, and is audited and role-gated for suppression. *Acceptance:* seeded fixtures for each stage return the right stage; p95 ≤ 10 s. *(source: `53_K2`)*
- **REQ-K2-02 (MUST)** `stage: S0` Every telemetry sink is registered with its content classes in J2's sink registry, and emit libraries drop fields above them. *Acceptance:* a ZDR canary-token scan over every sink finds zero tokens. *(source: `53_K2`)*
- **REQ-K2-04 (MUST)** `stage: S0` Audit-class records (attempt log, membership log, fencing rejections, epoch acknowledgements, purge receipts, check verdicts) are written through the outbox and retained per §4 [§XII.2.5]. *Acceptance:* a crash-between-effect-and-audit test shows no missing audit row. *(source: `53_K2`)*
- **REQ-K2-06 (MUST)** `stage: S0` Paging uses multi-window burn rates (default 14.4× 1 h/5 min, 6× 6 h/30 min; ticket 1× 3 d/6 h) or an invariant-audit breach only. *Acceptance:* an alert lint rejects cause-only pages; replayed incidents show page precision ≥ 90%. *(source: `53_K2`; ADR-065)*
- **REQ-K2-07 (MUST)** `stage: S0` Availability counts our own shedding 429s, 5xx and deadline overruns as bad. `PARTIAL_RESULTS` counts as available and feeds the completeness SLI. *Acceptance:* SLI unit tests over labelled responses. *(source: `53_K2`)*
- **REQ-K2-08 (MUST)** `stage: S0` Suppression canaries run per region through every basis class and every enforcement point, and any canary served after its `t_rm_eff` pages. *Acceptance:* RM1 measured per point; an injected cache bypass is caught within 5 min. *(source: `53_K2`)*
- **REQ-K2-09 (MUST)** `stage: S4` — override: ZDR is C1 (SC-019; §0.1.4), so there are no ZDR requests to canary before S4; the canary harness itself exists from S0. ZDR canaries run per region over every sink and store. *Acceptance:* zero leaks over 30 days; an injected leak pages. *(source: `53_K2`)* *Amended by ADR-074*
   - *Pairs with REQ-J2-08 (§XI.2):* REQ-J2-08 issues the ZDR canary requests and scans every registered sink; this REQ runs them per region and pages on a leak. One canary population, two owners.
   - *ZDR scope for corpus uploads (C3, S7; O6-consistency-separation-11; REQ-X9-19; ADR-077):* a ZDR team's uploads persist in that team's own corpus stores until deleted, by contract, so a ZDR canary token found there is not a leak. Every other sink and store stays in the scan, including other tenants' corpus stores and the shared stores of the second population below; the matching scope on REQ-J2-08 (§XI.2) is Part XI's share of the same finding.
   - *Second population (C3, S7; REQ-X9-10; `69_X9` §1.11, D5; ADR-077 item 5):* the cross-tenant canary audit runs on this harness. Canary teams own canary corpora seeded with unique tokens; other canary teams and public-only requests query for them continuously through Search, Contents, Answer and the OpenAI-compatible façades; every registered shared store (the public term dictionary, near-duplicate tables, CT-018/CT-088 outputs, shared KE partitions, evaluation sets, log sinks) is scanned. Any hit pages K3 and fails the release gate.
- **REQ-K2-10 (MUST)** `stage: S0` The data-quality check registry (CT-K2-4) supports gate, alarm and quarantine actions at seal, cut, manifest and promotion. A gate verdict id is required by the activation CAS. *Acceptance:* an activation without a passing gate verdict is rejected. *(source: `53_K2`; ADR-065)*
- **REQ-K2-11 (SHOULD)** `stage: S0` Drift checks compare against a versioned reference (shadow run or last approved generation), not a moving window. *Acceptance:* a property test where a gradual drift over 30 days still trips the check. *(source: `53_K2`)*
- **REQ-K2-13 (MUST)** `stage: S0` G5 writes the membership change log (CT-K2-6) with each manifest, retained 30 days. *Acceptance:* for a random sample of evictions and tier moves, the log names release, op and reason. *(source: `53_K2`)*
- **REQ-K2-14 (MUST)** `stage: S0` Freshness dashboards show lane latency and corpus age per tier and region separately, and coverage panels show served docs against tier quotas, view coverage and KE coverage with intervals. *Acceptance:* the panels exist with named denominators (INV-K2-a lint). *(source: `53_K2`; ADR-059)*
- **REQ-X2-70 (MUST)** `stage: S0` — derived: K2 owns the SLIs (S0); each lane's SLI lands with the stage that builds the lane. Every lane in registry v2 has a K2 SLI or is labelled `reported`, and `t_ke_commit` carries its transaction kind. *Acceptance:* the metric-catalogue lint lists no lane without an SLI or a label. *(source: `59_X2`, was REQ-X2-fcc-05, `frame-capacity-cost`; ADR-059)*
- **REQ-K2-18 (MUST)** `stage: S0` Every store is registered in CT-K2-7 with class, replication, backup, RPO, RTO and restore order. Class-A stores without a registration fail the deploy lint. *Acceptance:* the lint. *(source: `53_K2`)*
- **REQ-K2-22 (MUST)** `stage: S5 (simulation at S0)` — override: the removal quorum (§0.1.4); S9 at scale. The removal service runs as a 5-voter consensus group (2 home, 2 second-region, 1 witness in a third US location). A removal is acknowledged after quorum commit, and deny-epoch heartbeats continue when either serving region is lost. *Acceptance:* the K2-1 drill (no second-region replica crosses `D_max`); the K2-11 drill (fail closed when quorum is lost). *(source: `53_K2`; ADR-048)* *Amended by ADR-074*
   - *Qualified by ADR-073 item 6(c):* "1 witness" is one **witness voter** (ADR-048), sited in us-west1 (ADR-075 item 8; REQ-X6-10).
- **REQ-K2-23 (MUST)** `stage: S5` — override: a second region (§0.1.4). Region state (CT-K2-9) drives FROZEN mode: last-release serving with an `INDEX_FROZEN{since}` notice, floors and lane alarms measured against replicated versions, Snapshot unavailable. *Acceptance:* the K2-1 drill shows the notice and no KE join failures. *(source: `53_K2`; ADR-028, ADR-038, ADR-056)*
- **REQ-K2-24 (MUST)** `stage: S5` — override: a second region (§0.1.4). No team is pinned to a region. On a region loss, traffic is steered to the surviving region with J1's shedding ladder and a floor for the receiving region's own affinity traffic. *Acceptance:* the home-loss and second-region-loss drills. *(source: `53_K2`; ADR-056)* *Amended by ADR-074*
- **REQ-K2-25 (MUST)** `stage: S5` — override: a second region (§0.1.4). Promotion of a new home is operator-initiated, fully automated and fenced: a new home epoch, D7 [§XII.2.5]'s restore order, old-epoch rejection at every resource. A returning old home boots fenced. *Acceptance:* the K2-2 and K2-3 game-day drills. *(source: `53_K2`; ADR-056)*
- **REQ-K2-26 (MUST)** `stage: S0` The coordination service (CT-K2-8) is linearizable, runs 5 voters across 3 AZs, never reuses epochs, exposes explicit read modes and `op_id` lookup, and treats watches as doorbells. *Acceptance:* a Jepsen-style partition and pause test suite (X4) shows no stale-epoch acceptance. *(source: `53_K2`)*
- **REQ-K2-29 (MUST)** `stage: S0` The drill catalogue (CT-K2-10) runs on §D12 [§XII.2.9]'s cadences with steady-state SLIs, hypotheses, abort conditions and recorded results. *Acceptance:* a drill report per period; an overdue drill opens a ticket. *(source: `53_K2`; ADR-059)*
- **REQ-X2-71 (SHOULD)** `stage: S0` — derived: the CT-360 catalogue and its id lint are K2's (S0). Drill ids use `<ROW>-FD-<n>` in CT-360, Part XIII and the walk files' maps. *Acceptance:* no duplicate drill id across the catalogue. *(source: `59_X2`, was REQ-X2-fcc-06, `frame-capacity-cost`; ADR-059)*
- **REQ-X2-76 (SHOULD)** `stage: S0` — derived: K2 publishes the report (S0). K2 reports gate pass rate, waiver rate, post-pass rollback rate and determinism-canary failures weekly. *Acceptance:* the weekly report exists. *(source: `59_X2`, was REQ-X2-fcc-11, `frame-capacity-cost`; ADR-065)*
- **REQ-K2-30 (SHOULD)** `stage: S0` K2 measures and publishes to the worksheet the numbers plane rows assigned it (Y3 §6.4; REQ-C4-15, REQ-C3-24, REQ-E2-25/26, REQ-E3-21, REQ-E5-27/28, REQ-G1-20, REQ-G3-25, REQ-G4-17, REQ-G5-28; OQ-244, OQ-260). *Acceptance:* each has a dashboard panel and an `assumptions.csv` update proposal. *(source: `53_K2`)*

**Non-functional** (each → deep dive · drill · metric).

- **REQ-K2-03 (MUST)** `stage: S0` Telemetry failure never fails or delays a request beyond the H2 overhead budget. *Acceptance:* a drill that kills the telemetry pipeline shows no SLO change. *(source: `53_K2`)*
   - → §XII.2.7.1 · K2-FD-8 (§XII.2.9) · SLOs during a telemetry outage (§XII.2.11)
- **REQ-K2-15 (MUST)** `stage: S8 (simulation at S0)` — override: survival of an AZ loss exists only with N > 1 AZs (§0.1.4). The home region survives the loss of any one AZ at peak with RPO 0 for class-A stores and with interactive SLOs held. *Acceptance:* the monthly AZ-evacuation drill. *(source: `53_K2`; ADR-056)*
   - → §XII.2.7.2 · K2-FD-4 (§XII.2.9) · availability per AZ event (§XII.2.11)
- **REQ-K2-16 (MUST)** `stage: S8 (simulation at S0)` — override: domain-by-domain rollout exists only with N > 1 failure domains (§0.1.4; cf. REQ-X1e-13). Every change type (binary, config, model, policy, data definition) rolls out one failure domain at a time with bake and an automatic halt on a 6× burn. *Acceptance:* a deploy-pipeline test where an injected regression halts at the first domain. *(source: `53_K2`; ADR-016)*
   - *Amended by ADR-016 (§4, reconciling X1-G-32 / CF-222):* for read-set-bound changes such as a model-set switch, the change domain is a request cohort (1 → 10 → 50 → 100%, halt at 6× burn), then a region.
   - → §XII.2.7.2 · K2-FD-9 (§XII.2.9) · 6× burn halts per change (§XII.2.11)
- **REQ-K2-17 (MUST)** `stage: S0` No data-plane failover step depends on a control-plane operation. *Acceptance:* the failover runbook's steps are audited against a list of control-plane calls; the drill runs with the control plane disabled. *(source: `53_K2`)*
   - → §XII.2.7.4 · K2-FD-1, K2-FD-2 (§XII.2.9) · failover-runbook audit (§XII.2.11)
- **REQ-K2-19 (MUST)** `stage: S0` Every class-A store has a restore test at least every 31 days, timed against its RTO (INV-K2-c). *Acceptance:* the restore-test log. *(source: `53_K2`)*
   - → §XII.2.7.2 · K2-FD-14 (§XII.2.9) · days since last timed restore (§XII.2.11)
- **REQ-K2-20 (MUST)** `stage: S0` Every restore and replay loads the current suppression set before any read path or emitter opens. *Acceptance:* a restore-then-probe test with a suppression newer than the backup. *(source: `53_K2`; ADR-048)*
   - → §XII.2.7.2 · K2-FD-7 (§XII.2.9) · suppression canary on restored stores (§XII.2.11)
- **REQ-K2-21 (MUST)** `stage: S0` Backups containing third-party page or tenant content are retained ≤ 21 days (PROPOSED), and transactional backups go to a separate account and region. *Acceptance:* a retention audit; the purge receipt enumerates backup classes. *(source: `53_K2`; ADR-053)*
   - → §XII.2.7.2 · K2-FD-7 (§XII.2.9) · backup-age audit (§XII.2.11)
- **REQ-K2-27 (MUST)** `stage: S0` Every correctness lease in §6.5 [§XII.2.7.3]'s table carries an epoch checked by the resource. Egress uses self-fence + quiet period with an audited overshoot bound. *Acceptance:* the daily zombie drill per protocol is rejected; the attempt-log epoch audit is clean. *(source: `53_K2`)*
   - → §XII.2.7.3 · K2-FD-3, K2-FD-6 (§XII.2.9) · fencing-rejection log (§XII.2.11)
- **REQ-K2-28 (SHOULD)** `stage: S0` The timing parameters of §6.6 [§XII.2.7.3] are configured in one registry and validated together (`V + pause margin < TTL`; heartbeat ≪ `D_max`). *Acceptance:* a config lint. *(source: `53_K2`)*
   - → §XII.2.7.3 · K2-FD-5 (§XII.2.9) · timing-registry lint (§XII.2.11)

### §XII.2.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|
| External load | 4,000 req/s mean, 10,000 peak | E5 anchored E1 | 99.9% over 30 days allows 43.2 min of full outage (`53_K2` N2) | `H:ext_req_per_s`, `H:ext_peak` · design point |
| Availability | 0.999 interactive; 0.995 deep and Answer · 30-day | PROPOSED | us-east4 is not sized to home peak at C0 (ADR-056) | `H:slo_avail_interactive`, `H:slo_avail_deep` |
| Telemetry ceiling | 2% of infrastructure = $227.2k/month list | E5 | the tail-sampling tier fits inside it | `H:telemetry_share_max`, `H:cost_telemetry` |
| Spans · stamps | ≈ 145 GB/day at ≈ 3% kept · ≈ 32 B per document version | E5 | spans for requests, stamps for items | `53_K2` N3, N4 |
| Replication | 76.6 TB/day to each secondary | derived | lag is a class-B RPO, not a backup | `H:repl_bytes_per_day` · design point |
| Region seed | 692.6 TB · 15.4 h at 100 Gbit/s | derived | read regions are pre-provisioned | `H:region_seed_bytes`, `H:region_seed_hours_100g` |
| Crawl history | 60.8 PB | derived | not copied cross-region at C0 | `H:history_bytes` |
| 99.99% path (scenario) | +$2.37M list · +$1.28M committed per month to size us-east4 to the home read side | derived | the price of 99.99% (ADR-056 item 3, as amended by ADR-074) | `H:scenario_secondary_home_peak_list`, `H:scenario_secondary_home_peak_committed` |
| One more read region (scenario) | $1.60M list · $858.1k committed per month | derived | a third region is not the 99.99% path | `H:scenario_us_standby_list`, `H:scenario_us_standby_committed` |
| us-east4 spillover at home loss | ≈ 12% of home peak (≈ 1,140 of 9,478 exec/s); ≈ 57% of home mean (≈ 2,140 of 3,791 exec/s); the H sub-pool binds | derived from v4 lines | degraded spillover under J1's ladder, not a full failover (ADR-056) | `H:read_gpus_h_secondary`, `H:read_busy_h`, `H:exec_total`, `H:exec_peak`, `H:region_share_primary` · design point |

v2 changed `53_K2`'s replication (11.5 → 76.6 TB/day) and seed (599 → 693 TB) figures (`62_X5` §1.2; ADR-015, ADR-071). The second region and the witness site are named by ADR-074 and ADR-075 (Q-43(a), (c)). Worksheet v4 (`73_X13` D3) moves the telemetry ceiling and both scenario columns: the KE support volumes enter both, and one region's KE bases enter the standby column.

**us-east4 spillover, recomputed on worksheet v4** (Q-47(16); ADR-080 item 24; derived from v4 lines, design point). The method is `53_K2` N14's: the second region's read GPUs, less its own load, against the home region's load.
- *Inputs.* us-east4's read sub-pools are Q 3, H 27, L 18 and V 6 GPUs (`H:read_gpus_q_secondary`, `H:read_gpus_h_secondary`, `H:read_gpus_l_secondary`, `H:read_gpus_v_secondary`; the archive GPU is left out). Mean busy GPUs, all regions, are Q 0.837, H 42.8, L 25.5 and V 8.23 (`H:read_busy_q` … `H:read_busy_v`) at 4,460 exec/s (`H:exec_total`), × 2.5 at peak (`H:exec_peak` = 11,151). Home carries 0.85 of the load (`H:region_share_primary`), so home peak is ≈ 9,478 exec/s and us-east4's own peak ≈ 1,673 exec/s.
- *Per sub-pool at peak.* us-east4's spare GPUs after its own peak load, as a share of home's peak load on that sub-pool: Q ≈ 151%, H ≈ 12.0% (10.95 of 90.95 GPUs), L ≈ 15.6%, V ≈ 16.7%. At the home mix the H sub-pool (heavy rerank) binds: ≈ 12% of home peak, ≈ 1,140 exec/s. At mean the same pool takes ≈ 57%.
- *Pooled, as N14 computed it.* 77.4 busy GPUs ÷ 4,460 exec/s ≈ 17.3 GPU-ms per execution, so the four sub-pools (54 GPUs) run ≈ 3,110 exec/s. The spare after us-east4's own peak is ≈ 1,440 exec/s, ≈ 15% of home peak (≈ 64% of home mean). This is an upper bound: it assumes any idle read GPU can take any sub-pool's work.
- *Index and KE.* Neither binds. us-east4's two T0 replicas sustain 8,800 exec/s (`H:replicas_secondary_t0` × `H:shard_capacity_t0`) against ≈ 2,810 exec/s at full spillover, and its KE CPU is 4.2% with all traffic (`H:ke_cpu_util_secondary_all`). This checks N14's unverified index-replica caveat from the worksheet's lines.
- *Against v1.* N14 gave ≈ 9% of peak and ≈ 48% of mean on the v1 read pool. Worksheet v4's figure is ≈ 12% and ≈ 57% (H-bound).
- *The reverse direction (OQ-374's question).* On us-east4 loss, home takes all of the peak. Its sub-pools are then ≈ 70% busy (H 107.0 of 153 GPUs; `H:read_gpus_h_primary`), its three T0 replicas run at ≈ 84% of their rated capacity (11,151 of 13,200 exec/s), and its KE CPU at ≈ 2.8% (`H:ke_cpu_util_peak` ÷ 0.85). So home absorbs us-east4's share at peak with every unit up. With one home T0 replica out, the full peak is ≈ 127% of the remaining two, and J1's ladder sheds the excess. That coincident double failure (us-east4 lost while one home T0 replica is out, at peak) is accepted: J1's shed ladder absorbs it under ADR-056's 99.9% posture, and `min_replicas_primary` is unchanged (`H:min_replicas_primary`; Q-49).
- *Status.* **OQ-374 is closed** by this recompute (ADR-080 item 24). The figures are GPU-, node- and CPU-bound estimates from worksheet lines. The measured headroom stays a K2 acceptance (the region-loss drills: K2-FD-1 and the quarterly game day, §XIII.8).

### §XII.2.4 Interfaces / API

**Core entities.** *Metric and span* (CT-351: named population, unit, region; no host, URL, tenant or query labels). *SLO and alert* (CT-352, CT-353: burn or invariant breach pages). *Check verdict* (CT-354). *Store registration* (CT-357). *Lease and epoch* (CT-358) and *region state* (CT-359).

**Produced.** CT-351…355 and CT-357…360. CT-358 offers `lease → {lease_id, epoch}` (epochs never reused), `renew`, `release`, `cas(ns, key, expected_rev, value, epoch)`, `get` (linearizable or serializable), `watch` (a doorbell) and `lookup(op_id)`. CT-359 states are `normal | degraded | frozen | evacuating | promoting`. CT-355 is `explain_url(url | url_key, region, as_of?, token?) → {stages[], first_blocking_stage, reason_code, evidence_refs[]}`, audited and role-gated. **Consumed.** CT-225 spans, CT-156 stamps, CT-095 attempt log, CT-356 membership log (G5 produces it), CT-140 lineage, CT-205 watermarks, CT-122 verdicts, CT-078 and CT-084, CT-332, CT-106, CT-075, CT-250 (dossier stage 13, REQ-X1a-09), CT-292 sink registry.

### §XII.2.5 Data model

| Store | Key | Retention | Class |
|---|---|---|---|
| Metrics; traces (≈ 3%) (per region) | series id × 10 s; trace id | 15 d full, 13 months of 5-min roll-ups; 7 d | C |
| Stamps (home) | `(doc_key, obs_id)` | 7 d; lane roll-ups kept | C |
| Attempt log; membership log | `(url_key, t_start)`; `(doc_key, release)` | 30 d | A-audit |
| Fencing rejections; epoch acks | `(ns, t)`; `(replica, epoch)` | 90 d | A-audit |
| Check verdicts | `(check_id@v, subject, cut)` | while the artifact is rooted | A-audit |
| SLO, alert, drill, state, timing registers | ids | versioned forever | A |

**Classes** (`53_K2` D7): A is authoritative (observation layer and tables, KE tables and commit log, the removal quorum, registries, job store, ledgers, key directory); A-audit is evidence; B is rebuildable at a cut; C is telemetry. **Restore order:** the removal quorum first, then registries and ledgers, then observations and the KE commit log, then dependents. Audit rows go through the outbox (INV-16) and spool locally, back-pressuring only non-critical work.

### §XII.2.6 High-level design

1. *Write path:* a stamp per document version per hop; attempt and membership logs written with their effects through the outbox.
2. *Read path:* a span per DAG node; tail sampling keeps errors, slow and exemplar traces.
3. Metrics are mergeable histograms; quantiles merge, never average (INV-176). Only burn or an invariant breach pages.
4. Data-quality checks run at seal, cut, manifest and promotion; per-region canaries probe freshness, suppression and ZDR, golden queries and fencing.
5. *On demand:* the dossier walks single-writer records in pipeline order and returns the first blocking stage: suppression → identity → frontier → schedule → politeness → fetch → observation → processing → selection → derivation → membership → regional activation → read-path replay → citation.
6. *Substrate:* the coordination service carries every lease, epoch and pointer CAS; the region-state controller drives FROZEN mode and fenced promotion.

```
planes ─CT-351─> sinks (by content class) ─> SLO engine ─> page | ticket   <─ canaries per region
   ├─ outbox: attempt log, membership log, epoch acks ─> dossier (CT-355)
   └─ CT-354 verdicts ─> activation CAS
coordination service (5 voters / 3 AZs) ─> fenced writers;  region state (CT-359) ─> J1, H2, F5, G5
removal quorum (2 home + 2 us-east4 + witness us-west1) ─ deny heartbeat ─> every enforcement point
```

```mermaid
flowchart TD
  P[planes] -->|CT-351| S[sinks]
  S --> SLO[SLO engine]
  CAN[canaries] --> SLO
  SLO --> PG[page or ticket]
  P -->|outbox| AUD[audit logs] --> DOS[dossier]
  P -->|CT-354| CAS[activation CAS]
  CO[coordination CT-358] --> FW[fenced writers]
  RS[region state CT-359] --> ADM[J1 H2 F5 G5]
  RQ[removal quorum] -->|heartbeat| EP[enforcement points]
```

### §XII.2.7 Deep dives

#### §XII.2.7.1 One signal model, subordinate by construction

*Discharges* REQ-K2-03. *Invariants:* INV-177, INV-176. Tracing 10⁹ documents a day costs terabytes; a 32 B stamp per hop answers the lane question exactly (`53_K2` D1). Every family keys on `request_id`, the read-set token hash, `doc_key`/`obs_id`, `op_id` and epoch. Emit libraries drop fields above a sink's class; a dead pipeline loses only class C. Lanes page only for RM1 and L1i fast burns and RM0's legal-clock breach (ADR-059 item 5). Availability counts our shedding 429s as bad and `PARTIAL_RESULTS` as available, with completeness as its own SLI (≤ 1% of `auto`, ≤ 0.5% of `lite`, PROPOSED). **Chose** stamps plus spans on one id space. **Switch when** a drill-down needs one document's history: sampled document traces are always allowed.

#### §XII.2.7.2 Failure domains, the state register, tested restores

*Discharges* REQ-K2-15, -16, -19, -20, -21. *Invariants:* INV-178, INV-4. Domains nest process → node → AZ (one replica group per AZ) → region; every change type is a domain too, rolled out one domain at a time, halting at 6× burn; for model sets the domain is a request cohort, then a region (ADR-016). The data plane is statically stable. Replication copies corruption, so bulk immutable bytes use soft deletion and version retention, transactional stores use PITR to a separate account and region, content-bearing backups expire within 21 days, and every restore applies the PurgeLog and the deny set before any reader opens (ADR-048 item 1; ADR-053 item 9). **Chose** a short class-A register with monthly timed restores. **Switch when** a Snapshot SLA makes history contractual.

#### §XII.2.7.3 Consensus for pointers, fencing at the resource

*Discharges* REQ-K2-27, -28. *Invariants:* INV-179, INV-12. A pause defeats a lease, so every correctness lease carries an epoch the resource checks by CAS on `(expected predecessor, epoch ≥ current)`; a stale epoch may store unreferenced bytes but never activate or publish. Efficiency leases (spend, quota, group budgets) need no token. Where the resource cannot check (an origin server), the holder self-fences at V, the grantor waits Q, and overshoot is bounded by admitted permits and audited (`53_K2` §6.5). Timings, PROPOSED and validated together: election ≈ 1–2 s; session TTL 10 s with 1 s renewal; V 3 s; Q ≈ 33 s; publisher, committer and relay TTL 10 s; deny heartbeat 10 s (`H:deny_epoch_s`) ≪ `D_max` 10 min; `T_freeze` 5 min, `T_promote` 4 h. A coordination outage pauses crawl and publish; serving continues. **Chose** one linearizable service per home region, namespaced per protocol. **Switch when** a protocol needs > 10³ writes/s: it batches or shards its namespace, never consensus per item.

#### §XII.2.7.4 Regional failover and the one cross-region quorum

*Discharges* REQ-K2-17. *Invariants:* INV-180, INV-4, INV-10. With home-only removal authority, a home loss stops deny heartbeats and every replica fails closed after `D_max`: a global outage. So removal state lives in the 5-voter quorum whose heartbeat is the freshness proof (ADR-048; §XII.3.7.1). Failover is asymmetric (ADR-056, as amended by ADR-074): no team is pinned, so a lost read region's affinity traffic fails over home at request level; a lost home freezes writes, us-east4 serves its last release in FROZEN mode with an `INDEX_FROZEN{since}` notice (ADR-038 item 6) and floors measured against replicated versions, and home traffic spills under J1's ladder with a floor for us-east4's own affinity traffic (≈ 12% of home peak and ≈ 57% of home mean fit, derived from v4 lines in §XII.2.3). Promotion is operator-initiated after `T_promote`, automated and fenced; write-plane RTO ≤ 24 h. **Chose** manual initiation. **Switch when** a year of drills proves detection precision ≥ 99%.

### §XII.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Stamps + histograms for items | per-document tracing costs terabytes | sampled traces always allowed | — |
| Burn rates + invariant audits | static cause thresholds page on noise | — | ADR-065 |
| 99.9% with us-east4 spillover | 99.99% needs us-east4 sized to home peak (+$2.37M/month list) | the operator funds it | ADR-056 |
| One consensus service + fencing | per-item consensus; timing-only leases rejected | — | — |
| One home + the removal quorum | multi-master and home-only removal rejected | — | ADR-048 |
| Soft deletion + PITR | second copies of 60 PB rejected | a Snapshot SLA | ADR-053 |
| Operator-initiated, fenced promotion | automatic promotion forks epochs | detection proven | ADR-056 |

### §XII.2.9 Failure modes & drills

The catalogue is CT-360; ids `K2-n` are aliased `K2-FD-n` (ADR-059 item 6). Cadence (`53_K2` D12): continuous drills (zombie writers, lost CAS responses, replica kills, lease expiry) daily in production at minimal blast radius; AZ evacuation and restore tests monthly; a home-loss game day quarterly in full-scale staging plus a read-only production rehearsal.

| Drill | Fault | Detection | Recovery | INV |
|---|---|---|---|---|
| K2-FD-1 | home unreachable from us-east4 30 min | FROZEN; quorum heartbeat continues | last release with notice; spillover | INV-4, INV-8, INV-10 |
| K2-FD-2 | home region destroyed | operator declaration | fenced promotion in restore order; history lost | INV-12, INV-178 |
| K2-FD-3 | old home returns after promotion | fencing-rejection spike | boots fenced; re-joins as a read region | INV-12 |
| K2-FD-4 | one home AZ lost at peak | AZ health; 3 of 5 voters | bind on 2 groups; rebalance | INV-11, INV-12 |
| K2-FD-5 | coordination down 60 s | renewals fail; self-fence | crawl and publish pause; serving continues | INV-12, INV-179 |
| K2-FD-6 | zombie publisher after a 40 s pause | stale-epoch CAS rejected | none needed | INV-12 |
| K2-FD-7 | job store restored from a 10-day backup | suppression canary on outputs | deny set first; redaction; purge replay | INV-4 |
| K2-FD-8 | telemetry store down 1 h | missing heartbeat metrics page | audits spool; gaps marked | INV-177 |
| K2-FD-9 | parser empties 5% of main texts on a template | template null-rate drift check | quarantine; E2 repair via lineage | INV-2, INV-3 |
| K2-FD-10 | suppression canary in a us-east4 result cache | per-point suppression canary | flush; fix the filter | INV-4 |
| K2-FD-11 | witness and us-east4 lost together | quorum lost | home fails closed after `D_max`; restore a voter | INV-4 |
| K2-FD-12 | Withdrawn (Q-43(c); ADR-074) | — | — | — |
| K2-FD-13 | stage record ages out mid-investigation | dossier `unknown{stage}` | extend audit retention; never guess | INV-15, INV-8 |
| K2-FD-14 | untested class-B rebuild | rebuild > RTO | budget builders; record RTO | INV-178 |
| K2-FD-15 | a job store restored by cross-region PITR loses a cancel acknowledged in its last 5 min | every restored non-terminal job comes back held; the reconciler reads the home ledger's envelope state and the DR copy of the outbox and webhook log | deny set first; found terminals and cancels applied; jobs with no evidence fail (`restored_after_disaster`), billed only for steps committed before the restore point; no spend after the restore | INV-6, INV-138, INV-178 |
| K2-FD-16 | home region lost during a Websets run | the lease broker cannot reach the home ledger for one lease validity (30 s) plus a grace lease: `HOME_OUTAGE` mode | running jobs renew chunks from the regional outage allowance min(B, S); every outage lease is journalled before use, and the home ledger replays the journal by lease id on recovery or promotion | INV-146 (as amended by ADR-043 item 5) |

K2-FD-15 and K2-FD-16 are ADR-073 item 5's two drills ("DR restore with a recent cancel", ADR-044 item 10; "home loss during a Websets run", ADR-043 item 5), numbered here under ADR-059's `<ROW>-FD-<n>` rule (REQ-X2-71). CT-360 also holds drills that plane sections define in their item 9:
- `I4-FD-6` (ADR-059 item 6);
- `D3-FD-11` (the embed backlog, §V.3.9), `C3-FD-13` (429s beyond one host), `C5-FD-12` (a template predicted before a first fetch), `C6-FD-13` (user permits under background saturation) and `J1-FD-13` (KE cursor caps) (`70_X10` D2–D4, D7, D9; ADR-078 item 6);
- `X11-FD-1` (the KE activation gate in a read region, §VIII.5.9), and `X11-FD-2` (a partition stall), `X11-FD-3` (router loss under a ranked cursor) and `X11-FD-4` (a slow replica and KE hedging), all three in §VII.5.9 (`71_X11` D1–D3, D5; ADR-079).

### §XII.2.10 Evolution

v0 (one host): the same contracts; a 1- or 3-voter coordination service with the same fencing; the dossier from day one; PITR with restores tested in CI; freshness and suppression canaries only. Design point: 3 AZs, the second region (us-east4), the quorum and witness (us-west1), FROZEN mode, the full drill programme. 10× or 99.99%: us-east4 sized to home peak (ADR-056 as amended); the witness becomes a full site; automatic promotion only after the drill record. **Deliberately not:** a second write region, which would need cross-region conflict resolution for heads, releases and KE commits (HD-10).

### §XII.2.11 Observability & evaluation

- **SLIs per surface and region** (CT-352): availability; latency as the fraction under each `H:slo_*_p99`; completeness; freshness for L0–L7, RM1, RM2 and registry v2's LD2, LR1, L8, L9, L10, RM0 (L0-KE reported); job cancel SLIs.
- **Correctness SLIs (page on any breach):** one `R` and one `K` per trace; no suppressed item served; no ZDR leak; lineage and stamp completeness ≥ 99.9%; zero accepted stale-epoch writes; billed ≤ cap.
- **Reliability evidence:** days since each class-A restore; fencing rejections per namespace; epoch-ack age; control-plane calls in the failover runbook; backup ages.
- **Alert quality:** page precision ≥ 90%; fast-burn detection ≤ 5 min (`53_K2` NFR5). Gate health (REQ-X2-76) and ADR-073 item 5's metrics are `reported` until v0 sets thresholds.
- **K2's own artifacts:** check definitions and SLO configurations are versioned policy artifacts rolled out per failure domain (REQ-K2-16).
- **KE alarms held by K2** (`71_X11` D1, D8, D9; ADR-079 items 11, 13, 14): the `K_floor` age alarm at 45 min and the delta-budget alarm at 80% of `H:ke_delta_budget_bytes` (REQ-X11-15); the commit-oracle alarm above 50% of `H:ke_oracle_rating_ts_s` sustained (`H:ke_oracle_util` = 37.5% at the design point; REQ-X11-14); the support-index IOPS alarm at 70% of provisioned IOPS (REQ-X11-12).

### §XII.2.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Checkable outcome | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-K2-01, -06, -14, -18, -28, REQ-X2-70, -71 | S0 | registrations, alerts, panels, stores, timings, drill ids → lint passes; seeded bad fixture fails | L0 | det |
| REQ-K2-07, -10, -11 | S0 | labelled responses; activation without verdict; 30-day gradual drift → SLI correct; rejected; trips | L1 | det |
| REQ-K2-04, -26, -27 | S0 | crash between effect and audit; partitions and pauses; daily zombie → no missing row; no stale-epoch acceptance | L3 | det |
| REQ-K2-02, -05, -12, -13, -19, -20, -21 | S0 | canary tokens, dashboards, seeded dossier fixtures (p95 ≤ 10 s), restores with newer suppressions → the result each hook names | L4 | det |
| REQ-K2-03, -08, -09 (S4), -29 | S0 | telemetry killed; injected cache bypass; injected leak; drill calendar → no SLO change; caught ≤ 5 min; pages; overdue → ticket | L7 | det |
| REQ-K2-15, -16 | S8 | AZ evacuation; injected regression → SLOs held, RPO 0; halt at the first domain | L3, L7 | det |
| REQ-K2-22, -23, -24 | S5 | K2-FD-1, K2-FD-11, second-region-loss drill → no replica crosses `D_max`; notice; affinity traffic served by the survivor | L3, L7 | det |
| REQ-K2-17, -25, -30, REQ-X2-76 | S0 (-25: S5) | runbook audit; game days; worksheet proposals; weekly report | L6, L7 | agentic |

**Walk REQs:** REQ-X1-01, REQ-X1-08 (§XIII.0, §XIII.6); REQ-X1a-08, REQ-X1a-09 (§XIII.1); REQ-X1b-09 (§XIII.2); REQ-X1c-15, REQ-X1c-16 (§XIII.3); REQ-X1e-13 (§XIII.5).

**Hardening hook** (`61_X4` §5.5; §XV.3). *Day one:* the coordination API with fencing (1 or 3 voters); spans, stamps and the dossier; PITR restore in CI. *Off at v0:* three AZs; the drill programme. *Simulation:* five voters with partitions behind CT-358; restore with the deny set first (INV-178). *Cashed in:* S5, S9.

### §XII.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-005, 2026-04-17): tracing at every invocation boundary to find which subsystem dropped a URL.
> - **DISCLOSED** (S-943, 90 days to 2026-11-30): a status page shows 99.99% for Search, method unknown.
> - **UNKNOWN** (S-944, 2026-11-30): SLA, RPO, RTO, write topology.

## §XII.3 Security, legal and compliance, and the removal service

### §XII.3.1 Problem & product contract

- **In scope:** the removal service (intake on every basis, validation, decision, the cross-region quorum, notices, RM0); the basis policy table; legal holds and the preservation store; personal-data rules in the schema; acquisition and usage posture; ZDR handling; the egress, isolation, custody and attestation registers; supply chain; value-correction intake (CT-377, ADR-051).
- **Out of scope:** the suppression record, reach and `D_max` (§III.10); purges, copy classes and receipts (§VI.5); read-time enforcement at each point; keys and abuse (§XI.1, §XI.2); measurement (§XII.2). No policy prose: only mechanisms a test can check (`54_K3` §0).
- **Assumptions:** the deny set fits in memory (`14_B3` N8); review, not writes, is the removal cost; counsel changes clocks and holds as configuration.
- **The hard part:** removal is a safety property, yet the channel is an attack surface: a forged takedown deletes a competitor; a missed copy breaks the law.

K3 backs §I.6.2's `SOURCE_NOT_AVAILABLE` for named URLs and §I.6.13's compliance profiles, and writes what §III.10 enforces.

### §XII.3.2 Requirements

**Functional (top three first).**

- **REQ-K3-01 (MUST)** `stage: S0` The removal service accepts requests on every CT-B3-07 basis through the channels of D1 [§XII.3.6]. Requests are idempotent on `request_id`, and records follow the §4 [§XII.3.5] state machine. *Acceptance:* a replayed intake produces one request. Each state transition is audited. *(source: `54_K3`; ADR-048, ADR-051)*
- **REQ-K3-02 (MUST)** `stage: S0` Machine bases (noindex, `usage_pref`, policy, vendor_withdrawal, tenant_delete, derived) are decided with zero intake delay (`t_rm_accept = t_received`). *Acceptance:* RM0 histogram = 0 for these bases. *(source: `54_K3`; ADR-050)*
- **REQ-K3-08 (MUST)** `stage: S0` No response discloses suppression per item. A suppressed named URL returns `SOURCE_NOT_AVAILABLE`, identical to an unreachable source, and HTTP 451 is never emitted. *Acceptance:* K3-FD-6 response-shape diff. *(source: `54_K3`; ADR-049, ADR-052)*
- **REQ-K3-03 (MUST, C0)** `stage: S0` A legal-takedown channel validates §512(c)(3)(A) elements, moves to `needs_info` when (ii)–(iv) are present but others are missing, and publishes a designated-agent contact. *Acceptance:* the K3-FD-3 fixture. *(source: `54_K3`)*
- **REQ-K3-04 (MUST)** `stage: S0` A takedown suppresses only the references it lists. Related scopes are suggestions and are never auto-suppressed. *Acceptance:* K3-FD-4. *(source: `54_K3`; ADR-052)*
- **REQ-K3-07 (MUST)** `stage: S0` Erasure suppressions default to `region_scope: global`. Region scope is used only for orders naming a jurisdiction that maps to serving regions. *Acceptance:* K3-FD-5. *(source: `54_K3`; ADR-052)*
- **REQ-K3-09 (MUST)** `stage: S0` Crawled-content takedowns carry no purge hold. Tenant-hosted takedowns (C3 tier) hold purge through the §512(g) put-back window and record a repeat-infringer strike on CT-294. *Acceptance:* a basis-table test per sub-basis. *(source: `54_K3`; ADR-053)*
  - *Scope note (O6-consistency-separation-1; ADR-053 item 1, whose trigger "a tenant-hosted (C3) corpus launches" SC-031 meets):* the tenant-hosted sub-basis covers `legal_takedown` of SC-031 corpus documents: suppressed at once (REQ-X9-15), purge held 14 business days + 2 days for the §512(g) put-back window, a strike on CT-294, and RM2 from hold expiry. The basis-table row is S0; the corpus case can be exercised only once the corpus API exists (S7).
  - *Amended by ADR-080 item 5 (Q-46(e); ADR-053 item 1 as amended), unchanged by ADR-081 item 1 (Q-50), because the put-back hold carries no legal preservation obligation:* a tenant's own delete of the held document, or of its corpus or team, ends the put-back hold for those bytes. A document delete purges its bytes ≤ 24 h after the delete is accepted; a corpus or team delete also destroys the corpus key ≤ 24 h (REQ-X9-13, -14; class 35). RM2's start at hold expiry no longer applies to them. The CT-294 strike stays. A `legal_takedown` of a corpus document that the tenant has not deleted still waits out the §512(g) put-back hold window.
- **REQ-K3-10 (MUST)** `stage: S4` — override: the owner console is scoped C1 in the text. The owner console (C1) verifies host control by DNS TXT or file token on every request and on every lift. *Acceptance:* the verification fixtures. *(source: `54_K3`)*
- **REQ-K3-11 (MUST)** `stage: S0` The basis policy table (CT-K3-3) is a versioned, signed artefact read by every enforcement point and by E5. Changing a clock or a hold needs no code change. *Acceptance:* a config-only change test. *(source: `54_K3`; ADR-050, ADR-052)*
- **REQ-K3-21 (MUST)** `stage: S0` Legal holds delay purge only, never suppression. They require an end date and a custodian role, are audited, and alert before expiry. *Acceptance:* schema test; the hold-expiry alert. *(source: `54_K3`; ADR-053)*
  - *Scope note (O6-consistency-separation-1; replaced by ADR-080 item 5 under Q-46(e) and narrowed by ADR-081 item 1 under Q-50, which scope INV-186 and amend ADR-053 item 1 and ADR-077 item 7):* a CT-364 hold may name a tenant-private corpus or a corpus document (C3, S7). It never defers a tenant's own delete; only a hold under a legal preservation obligation keeps a copy, and only in the sealed legal-records store.
    - A `tenant_delete` of the document, its corpus or its team hides the content from every read path at once. A document delete purges its bytes ≤ 24 h after acceptance (REQ-X9-13; LT2); a corpus or team delete also destroys the corpus key ≤ 24 h (REQ-X9-14; LT3). No hold defers either. LT3 never starts at hold expiry.
    - The purge reaches every registered copy of the uploaded bytes: copy class 35 (corpus stores), class 21's quotes in stored job outputs, and a class-27 export of those bytes (ADR-080 items 5 and 13).
    - **The one exception is a legal preservation obligation** (Q-50; ADR-081 item 1): a court order, subpoena or other legal process that requires preservation; a statutory duty, 18 U.S.C. §2258A(h) for reported apparent CSAM or a governmental preservation request under 18 U.S.C. §2703(f); or a litigation hold the operator is legally obliged to keep. The hold records which obligation it carries. A copy it covers is moved to the sealed legal-records store by the purge and re-encrypted under that store's key at seal time, so the corpus key is still destroyed ≤ 24 h. The sealed copy is never served, is read only under restricted, audited access (INV-186), and is destroyed when the obligation ends.
    - A hold with no legal obligation behind it never defers a tenant's own delete: the §512(g) put-back hold (REQ-K3-09) and any voluntary or policy hold lose to it.
    - Holds keep every other reach: a purge on another basis (a `legal_takedown` of a document the tenant has not deleted waits out the put-back hold window, REQ-K3-09), public content, a deleted team's other tenant-scoped stores (REQ-J2-19), and the legal-records store (ADR-053 item 3).
    - The residual legal risk is logged for counsel (RK-312, filed as RK-X16-1 in `77_X16` and mitigated by Q-50; OQ-497). Q-50 replaces Q-48: the sealed §2258A preservation capture of a tenant upload survives that tenant's own delete (REQ-K3-20 and its ADR-081 item 1 sub-bullet).
    - Part XI owns the matching REQ-X9-13 and -14 text.
- **REQ-K3-12 (MUST)** `stage: S0` Shared person entities carry no `special`-sensitivity predicates and no personal email or phone predicates. The schema lint rejects them. *Acceptance:* schema lint; F6 audit probe. *(source: `54_K3`; ADR-053)*
   - *List pointer (O5 scenario review, Appendix E):* the `special` sensitivity class is the product-policy list in §XII.3.7.4; the schema lint reads that list and nothing else.
- **REQ-K3-13 (MUST)** `stage: S0` Do-not-resurrect keys are salted hashes under a regional KMS salt. They are used only for re-mint blocking, excluded from analytics and exports, and rotated by derive-before-move. *Acceptance:* access-policy test; INV-85 resurrection fixture. *(source: `54_K3`; ADR-053)*
- **REQ-K3-14 (MUST)** `stage: S0` Every observation records `acquisition_basis`. Bootstrap observations whose terms carry `no_pii_harvest` never feed person-claim extraction. *Acceptance:* an extraction-gate test on a bootstrap sample. *(source: `54_K3`; ADR-053)*
- **REQ-K3-15 (MUST)** `stage: S0` Crawler robots evaluation is never more permissive than the `*` group when the site has no group for our token. *Acceptance:* C3-FD-3 → no crawl. *(source: `54_K3`; ADR-003)*
   - *Amended by ADR-003 (D1; Q-39(a)):* REQ-K3-15 becomes MUST. The header shows the ruled level; the note's level was SHOULD (q-candidate).
- **REQ-K3-16 (MUST)** `stage: S0` An express AI/TDM reservation excludes the page from generative inputs and from KE claim extraction, and leaves search indexing as the mapping states. *Acceptance:* the mapping matrix test. *(source: `54_K3`; ADR-050, ADR-053)*
- **REQ-X2-63 (MUST)** `stage: S0` — derived: K3 owns the gate (S0); each consumer's enforcement point is tested at that consumer's stage. The `ai-use` gate is enforced at H5, I1, I2, I3, Contents `summary` and F2, from CT-337. *Acceptance:* the REQ-K3-16 mapping matrix run per consumer. *(source: `59_X2`, was REQ-X2-RC-05, `removal-compliance`; ADR-050, ADR-070)*
  - *Amended by ADR-080 item 9 (Q-47(1); ADR-050 item 3 as amended):* a usage-reserved page never becomes a Websets item. An item must be model-verified, and a reserved page cannot be a model input, so the candidate is dropped as unverifiable. K2 counts the drop by basis and surface, with no per-item disclosure. *Acceptance (added):* the reserved-page fixture `X2-FX-1` (a CT-383 row: a usage-reserved page that a Websets search would otherwise return as a candidate) yields no item in a Websets search, and one K2 exclusion count.
- **REQ-X2-61 (MUST)** `stage: S1` — derived: rendered KE documents come from the entity renderer (S1). Rendered KE documents carry per-field `support_sources` and `render_deny_epoch`. H5 withholds citations and affected field values before highlights and packing, and withholds the whole document when provenance is missing. *Acceptance:* the REQ-X1d-03 fixture, plus a v0 no-provenance fixture. *(source: `59_X2`, was REQ-X2-RC-03, `removal-compliance`; ADR-049)*
- **REQ-K3-17 (MUST)** `stage: S0` ZDR job run data is retrievable for ≤ 10 minutes after a terminal state, then crypto-shredded. Intermediate state is shredded at the same time. *Acceptance:* K3-FD-7. *(source: `54_K3`)*
- **REQ-K3-18 (MUST)** `stage: S0` Under ZDR, `SynthesisRecord`s and every other diagnostic record contain no `doc_key`, URL, cite id or character range. *Acceptance:* the canary-token audit. *(source: `54_K3`; ADR-002)*
- **REQ-K3-19 (MUST)** `stage: S0` External LLM and Connect deployments carry `retention_days` and `zdr_eligible`. Non-ZDR traffic goes only to deployments with retention ≤ 28 days or deletion support; ZDR traffic only to eligible ones. Copy class 31 is registered. *Acceptance:* routing tests; class-31 receipt. *(source: `54_K3`)*
- **REQ-K3-20 (MUST)** `stage: S0` Only the `csam` content-policy category triggers a sealed preservation capture, under a one-year `LegalHold`. Every other category keeps hash, verdict and timestamp only. *Acceptance:* K3-FD-8; the ZDR audit. *(source: `54_K3`)*
  - *Amended by ADR-081 item 1 (Q-50, which replaces Q-48 and ADR-080 item 35; C3, S7):* the sealed preservation capture of a reported upload is a legal preservation obligation (18 U.S.C. §2258A(h)), so it survives the uploading tenant's own delete of the document, its corpus or its team. The capture is sealed in the legal-records store under that store's key, never under the corpus key, so the corpus key is still destroyed ≤ 24 h; it is never served, access to it is restricted and audited (INV-186), and it is destroyed when the one-year preservation duty ends. Every other copy of the upload is purged ≤ 24 h (REQ-K3-21 scope note). Public content keeps the same one-year hold. The residual risk is logged for counsel (RK-312, mitigated by Q-50; OQ-497). *Acceptance (added):* K3-FD-8's tenant-upload case.
- **REQ-K3-31 (MUST)** `stage: S0` The sink registry plus the citation index can enumerate the affected teams, data classes and items for any sink or scope within 24 h. *Acceptance:* K3-FD-15 tabletop. *(source: `54_K3`; ADR-049, ADR-053)*
- **REQ-K3-32 (MAY, C2)** `stage: S6` A data-broker deletion-list ingest matches lists against the strong-key index at least every 45 days and emits entity-scoped erasures. *Acceptance:* a list fixture → suppression. *(source: `54_K3`; ADR-053)*
- **REQ-K3-33 (SHOULD)** `stage: S0` Demand-derived URLs enter the shared frontier only at k ≥ 3 distinct non-ZDR teams, after the capability-URL heuristic and a deny-set check. *Acceptance:* admission tests. *(source: `54_K3`; ADR-006)* *Amended by ADR-074*
   - *Definition pointer (O5 scenario review, Appendix E):* "the capability-URL heuristic" is `15_C1` D7's `capability_risk` flag: a high-entropy path or query token of ≥ 96 bits, or a known share-link pattern. C1 owns it (§IV.1).
- **REQ-X7-03 (MUST)** `stage: S0` — derived: K3's basis table (§XV.2). Every basis in the removal basis table (CT-363) cites a US statute or "product policy", and none cites EU law (a scope decision under Q-43(c), not a conclusion that EU law cannot apply; §XII.3.7.4). The statutes are 17 U.S.C. §512, 18 U.S.C. §2258A, the CCPA for account and tenant data, and the Delete Act for DROP lists when registered. Erasure of crawled public pages is product policy: global, RM0 ≤ one month hard, with a public-interest review. *Acceptance:* a basis-table lint fails on a basis with no citation, or with an EU-law citation. *(source: `66_X7`; ADR-074)*
- **REQ-X2-65 (SHOULD)** `stage: S0` — derived: the removal service's report generator (K3, S0). Any published removal report merges per-basis cells below 10. *Acceptance:* a report-generator test. *(source: `59_X2`, was REQ-X2-RC-07, `removal-compliance`)*

**Non-functional** (each → deep dive · drill · metric).

- **REQ-K3-05 (MUST)** `stage: S0` RM0 for legal and erasure requests is ≤ one month (hard) and measured per basis. RM1 p99 ≤ 15 min from `t_rm_accept`. RM2 ≤ 30 days, or hold expiry + 30 days for held sub-bases. *Acceptance:* K2 lane histograms; RM1 drill. *(source: `54_K3`; ADR-048, ADR-052, ADR-053)*
   - *Amended by ADR-052 item 4:* RM0 is ≤ 5 business days target and ≤ one month hard; RM1 and RM2 are unchanged. ADR-053 item 1 makes the tenant-hosted takedown's RM2 start at hold expiry, unless the tenant deletes the document, its corpus or its team first: the bytes are then purged ≤ 24 h after that delete (ADR-080 item 5; Q-46(e)).
   - → §XII.3.7.1 · K3-FD-1 (§XII.3.9) · RM0/RM1/RM2 histograms (§XII.3.11)
- **REQ-K3-06 (MUST)** `stage: S5 (simulation at S0)` — override: the amended text is about the cross-region removal quorum (§0.1.4). Suppression adds may be proposed from any region and are committed by the cross-region removal quorum; region-originated adds are written only while the quorum is unreachable; lifts are issued only by the quorum leader and name the record ids they lift. *Acceptance:* K3-FD-1, K3-FD-2. *(text as amended by ADR-048 item 8)* *(source: `54_K3`; ADR-048)*
   - → §XII.3.7.1 · K3-FD-1, K3-FD-2 (§XII.3.9) · merge-diff size (§XII.3.11)
- **REQ-X2-59 (MUST)** `stage: S5 (simulation at S0)` — derived: the removal quorum (§0.1.4). The removal quorum's heartbeat is the `D_max` freshness proof. A replica fails closed only when its newest applied heartbeat is older than `D_max`. *Acceptance:* the K2-1 drill, plus a quiet-outage fixture (home lost, no adds for 30 min, no second-region replica fails closed). *(source: `59_X2`, was REQ-X2-RC-01, `removal-compliance`; ADR-048)* *Amended by ADR-074*
   - → §XII.3.7.1 · K2-FD-1 (§XII.2.9) · heartbeat age per replica (§XII.3.11)
- **REQ-X2-60 (MUST)** `stage: S5 (simulation at S0)` — derived: the removal quorum (§0.1.4). Region-originated adds are written only while the quorum is unreachable, are enforced locally at once, never renew freshness, and merge by union. *Acceptance:* the K2-11 drill, plus a merge-diff after reconnection. *(source: `59_X2`, was REQ-X2-RC-02, `removal-compliance`; ADR-048)*
   - → §XII.3.7.1 · K2-FD-11 (§XII.2.9) · adds pending merge (§XII.3.11)
- **REQ-K3-22 (MUST)** `stage: S0` Every workload has an egress-register row. Network policy is default-deny and lint-checked against the register. Arbitrary destinations are reachable only through the C4 guard library. *Acceptance:* deploy lint; K3-FD-9; quarterly egress canary. *(source: `54_K3`)*
   - → §XII.3.7.2 · K3-FD-9 (§XII.3.9) · default-deny drops (§XII.3.11)
- **REQ-K3-23 (MUST)** `stage: S0` `https` certificate failures are typed `tls_invalid` outcomes, with no insecure retry and no downgrade. *Acceptance:* K3-FD-10. *(source: `54_K3`)*
   - → §XII.3.7.2 · K3-FD-10 (§XII.3.9) · `tls_invalid` count (§XII.3.11)
- **REQ-K3-24 (MUST)** `stage: S0` Every parser and model-reading site has an isolation-register row (VM, PROC or DATAFLOW), and no secret is present in VM or PROC workloads. *Acceptance:* register lint; K3-FD-11; a secret-presence scan of parser images. *(source: `54_K3`)*
   - → §XII.3.7.2 · K3-FD-11 (§XII.3.9) · sandbox violations (§XII.3.11)
- **REQ-K3-25 (MUST)** `stage: S0` Every key class has a custody-register row with root, holders, rotation, revocation bound and leak response. *Acceptance:* a register-completeness check; the rotation drills. *(source: `54_K3`)*
   - → §XII.3.7.2 · K3-FD-12 (§XII.3.9) · custody completeness (§XII.3.11)
- **REQ-K3-26 (MUST)** `stage: S0` A verified data-plane key leak sets `exposed`, clamps spend at once and revokes at 1 h. A service-key leak, or a spend spike, revokes immediately. *Acceptance:* K3-FD-12. *(source: `54_K3`)*
   - *Amended by ADR-040 items 1–2 (Q-39(b)):* the clamp is `clamp_allowance = min(plan_floor_usd, $5)` of billable spend, counted from `t_exposed`. It is one ledger counter per credential, drawn on by synchronous spend leases and job envelope chunks alike, and revocation follows by `t_exposed + 1 h`, so the allowance is a total for the exposure window. "A spend spike" is K3's `exposed_spike_rule` (§XII.3.7.2).
   - → §XII.3.7.2 · K3-FD-12 (§XII.3.9) · hit-to-`exposed` time (§XII.3.11)
- **REQ-K3-27 (MUST)** `stage: S0` Deploy admission requires signed provenance (SLSA Build L2 at C0, L3 at the design point). *Acceptance:* K3-FD-13 (unsigned image refused). *(source: `54_K3`)*
   - → §XII.3.7.3 · K3-FD-13 (§XII.3.9) · admission refusals (§XII.3.11)
- **REQ-K3-28 (MUST)** `stage: S0` Model weights load only from non-executable tensor formats, are content-addressed and licence-gated. *Acceptance:* K3-FD-13 (pickle refused). *(source: `54_K3`)*
   - → §XII.3.7.3 · K3-FD-13 (§XII.3.9) · registry refusals (§XII.3.11)
- **REQ-K3-29 (MUST)** `stage: S0` Policy artefacts are signed, owner-reviewed and rolled out by epoch, and a permissiveness-widening change needs two reviewers. *Acceptance:* artefact registry checks. *(source: `54_K3`; ADR-003)*
   - → §XII.3.7.3 · K3-FD-14 (§XII.3.9) · two-reviewer widenings (§XII.3.11)
- **REQ-K3-30 (SHOULD)** `stage: S0` Critical CVEs in VM- or PROC-tier components are patched fleet-wide within 72 h. *Acceptance:* the patch-SLA report. *(source: `54_K3`)*
   - → §XII.3.7.3 · K3-FD-11 (§XII.3.9) · patch-SLA ages (§XII.3.11)

### §XII.3.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|
| Removal volume | 10⁶ URLs/month ≈ 0.39 URL/s; 10⁷ records/month | hypothetical | writes are trivial; review costs | `54_K3` N1 |
| Reviewed requests | 10⁴ requests/month × 5 min | hypothetical | lower capacity lengthens RM0, never weakens validation | `H:removal_requests_reviewed_month`, `H:review_min_per_request` · design point |
| Deny set | 10⁸ keys: a ≈ 125 MB pre-check filter (≈ 1% FPR, ≈ 10 bits/key) plus the exact set, ≈ 1.6 GB at 16 B/key, which confirms every filter hit; 10⁶–10⁷ probes/s per region at one probe per candidate (10³–10⁴ QPS × ≤ 10³ candidates); each candidate probes its whole key tuple (§III.10.1), so the rate scales with the tuple size and the path-prefix depth: a working cap of 8 path-prefix keys per candidate, PROPOSED and measured at build (OQ-493; Q-47(13), ADR-080 item 21) | derived | read-time authority with an exact confirm on a hit, so a filter false positive never suppresses a result; no new tier | `14_B3` N8 |
| Epoch cadence | every 10 s when non-empty; at once if expedited | PROPOSED | broadcast p99 ≤ 2 min within RM1 | `H:deny_epoch_s` |
| RM0 · RM1 · RM2 | 0 machine, ≤ 1 h owner, ≤ 5 business days target / one month hard · p99 ≤ 15 min · ≤ 30 days | PROPOSED; RM0's hard bound is a product commitment (ADR-074) | three lanes, three clocks | `H:rm0_business_days`; `54_K3` N8–N10 |
| Quorum | 5 voters | PROPOSED | 2 home + 2 us-east4 + witness (us-west1) | `H:removal_quorum_voters` |
| ZDR hold · CSAM preservation | 10 min · 365 d | E2 · E4 | one override; enumerate within 24 h | `54_K3` N15–N17 |

Removal requests ≠ URLs ≠ observation records ≠ deny-set keys.

**The RM1 budget and the hard bound.** RM1 is the SLO and `D_max` is the safety bound.
- *Budget* (PROPOSED, `54_K3` N8): decision → sealed epoch ≤ 10 s (`H:deny_epoch_s`; at once if expedited); epoch → applied at every enforcement point p99 ≤ 2 min; result-cache residue ≤ 10 min TTL, filtered at read time so it never serves a suppressed item; slack ≈ 3 min. Every term fits inside RM1 p99 ≤ 15 min.
- *Hard bound* (derived, E5): a replica that has not applied the epoch holding an accepted removal stops serving no later than quorum commit + ≤ 10 s (seal) + `D_max` (10 min). A heartbeat certifies every epoch up to its own (ADR-048 item 3), so a replica missing that epoch holds only heartbeats issued before the seal, and it fails closed once they age past `D_max`. The bound is about 10 min 10 s, inside RM1.

### §XII.3.4 Interfaces / API

**Core entities.** *Removal request* (CT-361: idempotent on `request_id`; sealed requester and scope text). *Decision* (CT-362: fixes `t_rm_accept`; writes CT-071 with hashed scopes). *Basis policy table* (CT-363: per `(basis, sub_basis)` reach, RM0 bound, hold rule, region default, lift rule; per-item disclosure always none). *Legal hold* (CT-364: delays purge only). *Registers:* egress CT-365, isolation CT-366, custody CT-367, attestation CT-368.

**Produced.** CT-071 (semantics §III.10), CT-361…371, and CT-377 `CorrectionRequest`, whose only outcomes are a priority recrawl and an F4 review item (ADR-051 item 4). CT-369 categories feed J1, D3, J2; CT-370 dataset terms feed `acquisition_basis` and `license_class`; CT-371 notices go to requesters, never per item to tenants. **Consumed.** CT-155 (epochs, heartbeats, the region-originated stream), CT-153, CT-160…164, CT-127, CT-336 and CT-337, CT-141 and CT-178, CT-183, CT-290…294, CT-376, CT-378's `support_sources`, and CT-056's `retention_days` and `zdr_eligible`.

### §XII.3.5 Data model

```
RemovalRequest  request_id = H(channel, requester_ref, canonical scopes, received_day)
                channel ∈ machine|owner_console|legal_form|erasure_form|court_order|list_ingest|internal
                basis_claimed; scopes[] {kind, scope_key = H128(canonical), clear_text SEALED}
                state: received -> needs_info -> validated -> decided -> suppressed(RM1) -> purged(RM2)
                       -> closed ; any -> lifted (new version)
                clocks: t_rm_recv, t_validated, t_rm_accept, t_suppressed_all_regions, t_purged
Quorum log      CT-071 adds and lifts; deny-epoch head; heartbeat (term, epoch, issued_at); PurgeLog head
LegalHold       hold_id, matter_ref, scope_keys[], copy_classes[], until, custodian_role, audit[]
Preservation    (CSAM only) hold_id, sealed bytes, digest, t_captured; no serving read path
```

The quorum log is replicated on 2 home voters, 2 us-east4 voters and a witness in us-west1 under regional KMS roots, holding hashed keys, bases, ids, epochs and timestamps only (ADR-048 item 6). Requests are append-only versions in the home intake log; review, the queue and the sealed legal-records store stay home. No serving, index or KE store ever holds requester identity, scope clear text or an identity document (only a verification outcome and a sealed reference, kept until close + 90 days, PROPOSED). Erasure scope clear text is dropped at close.

### §XII.3.6 High-level design

1. *Intake (any region, trust-split).* Machine directives are decided at once (`t_rm_accept = t_received`); verified owners self-serve; legal, erasure and court-order requests enter review (RM0).
2. *Decide.* An add is proposed to the quorum leader and acknowledged after a 3-of-5 commit.
3. *Enforce.* The leader seals an epoch every 10 s and publishes a heartbeat on CT-155; every point applies, acknowledges, and fails closed only when its newest applied heartbeat is older than `D_max`.
4. *Purge.* E5 purges within RM2, delayed only by a `LegalHold`; receipts reach the requester.
5. *Lift.* Home review produces a lift; the leader issues it by record id; the URL re-enters the frontier within the basis's lift deadline (ADR-050; INV-192).
6. *Quorum unreachable.* Intake writes region-originated adds, applied locally at once and merged by union later.
7. *Registers.* Deploy admission checks egress, isolation, custody and attestation rows.

```
machine | owner (auto) ─┐
legal | erasure | order ─> review (RM0) ─┴─> propose add ─> quorum 3/5 ─> epoch + heartbeat (CT-155)
home review ─> lift by id (leader only) ──────────────────────────┘          │
quorum unreachable: region-originated adds ─> local points ─> union merge    v
LegalHold ─ delays ─> E5 purge (RM2) ─> receipts                every point: apply, ack, fail closed past D_max
```

```mermaid
flowchart TD
  M[machine and owner] --> PR[propose add]
  L[legal, erasure, order] --> RQ[review RM0] --> PR
  PR --> Q[removal quorum]
  HR[home review] -->|lift by id| Q
  Q -->|epoch and heartbeat| EP[enforcement points]
  RO[region-originated adds] -.-> EP
  RO -.->|union merge| Q
  Q --> E5[E5 purge RM2]
  LH[LegalHold] -->|delays| E5
```

### §XII.3.7 Deep dives

#### §XII.3.7.1 Adds commute, lifts do not, inside one quorum

*Discharges* REQ-K3-05, REQ-K3-06, REQ-X2-59, REQ-X2-60. *Invariants:* INV-180 (combining INV-182, ADR-048 item 7), INV-4, INV-181. An add is an idempotent insert keyed by `(scope, basis, request_id)`: any order or origin yields the same set, and it can only make serving stricter. A lift naming a scope could race an unseen add, so a lift names exact record ids and comes only from the leader under its term, the fencing epoch (`54_K3` §7.1; ADR-048 item 2). The heartbeat is the freshness proof, so a home outage alone no longer trips fail-closed; only a partition from the quorum does (item 3). Region-originated adds are a buffer, never a freshness proof. RM0, RM1 and RM2 are separate lanes. **Chose** one quorum with add/lift asymmetry. **Switch when** never toward a single-region writer; at 10× the witness becomes a full site.

#### §XII.3.7.2 Egress, isolation and custody as registers

*Discharges* REQ-K3-22…26. *Invariants:* INV-183, INV-184, INV-6. Only the C4 egress gateway and the I4 webhook dispatcher dial untrusted hosts, through one guard library: pin the validated address, re-check every redirect hop, refuse mixed DNS answers, keep metadata endpoints unreachable. Everything else is allow-listed, with default-deny network policy linted against the register. Parsers and model readers sit in VM, PROC or DATAFLOW tiers, with no secret where untrusted bytes are parsed. A verified data-plane key leak sets `exposed`: spend clamps at once, revocation at 1 h; service keys revoke at once (`54_K3` D7–D9). **Spike rule** (`exposed_spike_rule`, K3-owned; ADR-040 item 1): an exposed credential is revoked at once if it consumes ≥ 50% of its clamp allowance within 10 min of exposure, or if the leak match came from a public package registry. The clamp is `min(plan_floor_usd, $5)` of billable spend counted from `t_exposed` (ADR-040 item 2). **Chose** registers checked at deploy, with drills. **Switch when** a third component needs arbitrary egress: it adopts the same library.

#### §XII.3.7.3 Supply chain and policy artefacts

*Discharges* REQ-K3-27…30. *Invariants:* INV-185, INV-187. Deploy admission verifies signed provenance (SLSA L2 at C0, L3 at the design point); weights load only from non-executable, content-addressed, licence-gated formats; policy artefacts are signed and rolled out by epoch, and a permissiveness-widening change needs two reviewers (ADR-003). Robots fallbacks, usage preferences, licence classes and dataset terms compose most-restrictively. **Chose** attestation at admission. **Switch when** never weaker.

#### §XII.3.7.4 Legal bases: US law and product policy

*Discharges* the basis rules behind REQ-K3-05, -07, -12, -16, -31 and -32 (their texts are unchanged; Q-43(c) re-bases their rationale). *Invariants:* INV-4, INV-193. The EU is outside the product's scope by an operator ruling (Q-43(c); ADR-074), and both serving regions and the witness site are in the US, so every basis in the CT-363 table cites a US statute or product policy, and none cites EU law (ADR-074 item 6; REQ-X7-03, `66_X7`). That is a scope decision, not a conclusion that EU law cannot apply: EU data-protection law can reach a service outside the EU that offers to, or monitors, people in the EU, and whether any non-US law applies stays open for counsel. This section is an engineering design, not legal advice; each statutory reading below is the design's working reading, for counsel to confirm.

| Basis or rule | Basis now (ADR-074 item 6) |
|---|---|
| `erasure`, crawled public pages | product policy, global because both regions are in one jurisdiction (ADR-052); the CCPA right to delete covers personal information collected from the consumer and excludes publicly available information (`66_X7` F1, per the Attorney General's summary; counsel to confirm) |
| `erasure`, account and tenant data | the CCPA right to delete (`66_X7` F1) |
| `erasure` from deletion lists | the Delete Act: a C2 extension, off by default (ADR-053 §7) |
| `erasure:objection` sub-basis | a product-policy objection; the CT-071 enum is unchanged (Q-38 C6) |
| correction routed to a claim-scope objection | product policy; the CCPA right to correct concerns personal information (ADR-051) |
| `legal_takedown` | 17 U.S.C. §512 |
| `csam` preservation | 18 U.S.C. §2258A. For a tenant upload, the capture is a legal preservation obligation (§2258A(h)): it survives the tenant's own delete of the document, its corpus or its team, sealed under the legal-records store's key, and is destroyed when the duty ends (Q-50; ADR-081 item 1; REQ-K3-20) |
| RM0 ≤ one month hard | a product commitment, value unchanged (REQ-K3-05) |
| public-interest review at intake | product policy (ADR-052 §4) |
| recipient enumeration ≤ 24 h; the reserved `removal.applied` event | product policy |
| AI-use and TDM reservations exclude generative use and KE extraction | product policy (ADR-050, ADR-053 §6); INV-193 is unchanged |
| no `special`-sensitivity predicates on shared persons | product policy (REQ-K3-12); the class is listed below |
| `region_scope` on CT-071 | reserved: both regions are in one jurisdiction (ADR-052 §2) |
| `tenant_delete` of a tenant-private corpus or a team (C3) | the tenant's request and product policy: CT-071 with the additive scope `tenant_corpus` through the quorum, then crypto-shredding ≤ 24 h (ADR-077 item 7; REQ-X9-14); no hold defers it, and a copy under a legal preservation obligation moves to the sealed legal-records store first (Q-50; ADR-081 item 1) |
| public bases reaching a tenant's uploads (C3) | product policy, ruled by Q-46(g): only `policy`, `legal_takedown` and `court_order` reach them (ADR-080 item 7; ADR-077 item 7; REQ-X9-15); counsel confirmation open (OQ-478) |
| legal holds and put-back holds on a tenant's corpus (C3) | ruled by Q-50 (ADR-081 item 1, amending ADR-080 items 5 and 35; INV-186 as scoped there): a tenant's own delete of a document purges its bytes ≤ 24 h, and a delete of a corpus or team also destroys the corpus key ≤ 24 h, whatever hold exists. A copy under a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep) moves to the sealed legal-records store under that store's key, is never served, and is destroyed when the obligation ends; the §2258A capture of a reported upload is one (REQ-K3-20). The §512(g) put-back hold and any voluntary or policy hold lose to the delete. A hold still governs a purge on another basis: `legal_takedown` of a corpus document the tenant keeps takes the §512(g) put-back hold and a CT-294 strike (REQ-K3-09, -21 scope notes). Residual risk logged for counsel (RK-312, mitigated by Q-50; OQ-497) |

**The `special` sensitivity class** (product policy; `54_K3` D4, kept as product policy by `66_X7` row 29). The predicate registry carries `sensitivity ∈ {none, personal, special}` (an F1 registry field, §VII.1). `special` is exactly: health; religion; political opinion; sexual orientation; ethnicity; trade-union membership; biometric or genetic data. Person-extraction prompts carry the same list as a refusal list, and the F6 audit samples person claims for leakage (`54_K3` D4). Sex and gender are not on the list, so a criterion such as a founder's gender stays evaluable on shared persons. Filtering real people by sex can fall under anti-discrimination and consumer-reporting limits for some downstream uses (employment decisions, for example), so this stays a product decision for counsel to review. Changing the list is a product-policy decision recorded by an ADR, not a lint edit.

**Tenant-private corpora (C3, S7; `69_X9` §1.7 DD4, D7; ADR-077 item 7).** Corpus content is the tenant's upload, held for the tenant, so the public removal bases do not all reach it.
- Corpus readers enforce `policy` (safety, including §2258A handling), `legal_takedown` and `court_order` suppressions, matched on `content_digest`, and on URL keys for documents that entered through `documents:fetch`. A one-shot fetch of a URL suppressed under a blocking basis is refused with `SOURCE_NOT_AVAILABLE`, as live fetch is (§III.10.2).
- `noindex`, `owner_request`, `erasure`, `usage_pref` and `vendor_withdrawal` govern the public index and do not reach a tenant's uploads. A removal request about corpus content is routed to the tenant as the data's owner.
- Per-document deletes stay inside the tenant boundary on the tenant tombstone log; corpus and team deletes use CT-071's additive scope `tenant_corpus` (Q-38 C6 allows additive values) with the existing basis `tenant_delete` (REQ-X9-13, -14).
- A tenant's own delete outranks every hold that carries no legal preservation obligation (Q-50; ADR-081 item 1, amending ADR-080 item 5). A document, corpus or team delete hides the content at once. A document delete purges its bytes ≤ 24 h after acceptance; a corpus or team delete also destroys the DEK ≤ 24 h (REQ-X9-13, -14; class 35). No hold defers either. The purge reaches every registered copy of the uploaded bytes, including a class-27 export (REQ-K3-21 scope note). A copy under a legal preservation obligation (a court order, subpoena or other legal process; §2258A(h) for reported apparent CSAM or a §2703(f) preservation request; a litigation hold the operator must keep; the sealed §2258A capture of a reported upload is one, REQ-K3-20) moves to the sealed legal-records store, re-encrypted under that store's key, so the DEK is still destroyed ≤ 24 h; it is never served and is destroyed when the obligation ends (INV-186). The §512(g) put-back hold and any voluntary or policy hold lose to the delete. Holds keep every other reach: a `legal_takedown` of a corpus document the tenant has not deleted holds purge through the §512(g) put-back hold window and records a CT-294 strike, the case ADR-053 item 1 names for C3 private corpora (REQ-K3-09 scope note).
- Both readings are ruled product policy within the law (Q-46(g) and Q-50; ADR-080 item 7; ADR-081 item 1). Counsel confirmation of the public bases' reach stays open (OQ-478, RK-304). The delete rule keeps every copy that a legal preservation obligation covers; its residual risk is logged for counsel (RK-312, mitigated by Q-50; OQ-497). The service-provider framing under US privacy law is UNVERIFIED (`69_X9` open question 2).

**Chose** US statutes where they bind and product policy elsewhere, one table for every basis. **Switch when** a region outside the US is funded: that is a new ADR, not a table edit.

### §XII.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| One quorum: adds anywhere, leader-only lifts | a home writer blocks removal in an outage; multi-writer lets lifts race adds | — | ADR-048 |
| Global erasure by default (product policy) | both regions are in one jurisdiction, and an API cannot see the end user's location | an order names a jurisdiction | ADR-052, ADR-074 |
| `SOURCE_NOT_AVAILABLE`, never 451 | 451 discloses a demand | — | ADR-052 |
| No purge hold for crawled takedowns; put-back hold for tenant-hosted | a location-tool notice is met by suppression (the design's working reading of §512(d); Contents serves cached text, so §512(b) or (c) may also apply; counsel to confirm) | — | ADR-053 |
| Robots never more permissive than `*` | most-restrictive composition | G2 or counsel | ADR-003 |
| AI-use and TDM reservations exclude generative use and KE extraction, not indexing | product policy (ADR-074 item 6) | counsel | ADR-053, ADR-074 |
| Clamp, then revoke a leaked data-plane key | avoids breaking callers on a false hit | — | — |

### §XII.3.9 Failure modes & drills

| Drill | Fault | Detection | Recovery | INV |
|---|---|---|---|---|
| K3-FD-1 | home down 2 h; noindex directives and an erasure arrive | RM1 histogram; merge diff | adds commit (or buffer); erasure waits in RM0; no lift; empty diff | INV-4, INV-180 |
| K3-FD-2 | a lift and a fresh erasure race | resurrection fixture | the lift names an old id; the new record stays | INV-180 |
| K3-FD-3 | forged takedown, elements (ii)–(iv), no signature | intake counts | `needs_info`; nothing suppressed | INV-181 |
| K3-FD-4 | takedown names one URL with 40 mirrors | scope diff | one URL suppressed; mirrors suggested | INV-181 |
| K3-FD-5 | erasure accepted via one region, then a query lands in the other | cross-region leak test | suppressed in both regions | INV-4 |
| K3-FD-6 | Contents request for an erased URL | response-shape diff | identical to an unreachable host | INV-8 (its exception) |
| K3-FD-7 | ZDR Agent run polled at +9 and +11 min | shred audit | 200, then not found | INV-148 |
| K3-FD-8 | CSAM classifier hit; tenant-upload case (C3, S7): the uploading tenant then deletes the document | preservation audit; purge receipt | suppressed; sealed capture; no serving read. Tenant-upload case: every other copy is purged and the corpus key destroyed ≤ 24 h after the delete, while the sealed capture survives under the legal-records store's key until its one-year duty ends, then is destroyed (REQ-K3-20 sub-bullet; Q-50; ADR-081 item 1) | INV-186 |
| K3-FD-9 | stock HTTP client to the metadata address | deploy lint; egress canary | refused at deploy; dropped at runtime | INV-183 |
| K3-FD-10 | `https` URL with an expired certificate | outcome counts | `tls_invalid`; no downgrade | INV-5 |
| K3-FD-11 | PROC parser crash with a sandbox violation | violation counter | kill; quarantine; repair after patch | INV-184 |
| K3-FD-12 | data-plane key in a public repository | scanner intake | `exposed` in seconds; clamp; revoke at 1 h | INV-6 |
| K3-FD-13 | unsigned image or pickle model | admission logs | refused | INV-185 |
| K3-FD-14 | provider retention moves to 90 days | provider review | ineligible for non-ZDR; rerouted within class | INV-8 |
| K3-FD-15 | breach tabletop: a sink leaked a day of metadata | tabletop timing | enumerate teams and data classes within 24 h | INV-177 |

Walk (d)'s home-loss-during-takedown drill rehearses K3-FD-1 (§XIII.8).

### §XII.3.10 Evolution

v0: a table with the machine bases and email-backed legal intake; basis table and egress register as linted config; a stock process sandbox; SLSA L1; bootstrap corpora carry `acquisition_basis = bootstrap:<terms_id>` with person extraction off. C0/C1: all channels but list ingest; the owner console (C1); the epoch cutter; SLSA L2; KMS custody; the preservation store. S5: the quorum and witness. Design point: review sized by `H:removal_requests_reviewed_month`; SLSA L3. 10×: the deny set stays in memory (≈ 1.25 GB of filter plus ≈ 16 GB exact for confirmation at 10⁹ keys, `14_B3` N8 scaled); staffing is the only linear cost. **Deliberately not:** per-request rebuilds, 451, auto-expanding takedowns, region-scoped erasure by default; a backed-up queue gets better requester tooling, never weaker validation.

### §XII.3.11 Observability & evaluation

- **Removal lanes** (K2): RM0 per basis (pages only on a legal-clock breach), RM1 per point and region, RM2 per copy class; heartbeat age per replica; adds pending merge; merge-diff size.
- **Canaries:** suppression per basis and point (REQ-K2-08); ZDR tokens (REQ-K2-09); meta-only noindex (ADR-049).
- **Registers and channel:** register coverage; default-deny drops; sandbox violations; custody completeness and rotation drills; admission refusals; patch ages; `needs_info` and refusal rates per channel.
- **Gate class:** policy artefacts are C-policy configuration with two-reviewer widening (REQ-K3-29); the `ai-use` gate is checked by the mapping matrix per consumer (REQ-X2-63).

### §XII.3.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Checkable outcome | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-K3-12, -22, -24, -25, -29 | S0 | schema, network, isolation, custody, artefact registers → lint rejects the seeded bad row | L0 | det |
| REQ-X7-03 | S0 | basis-table lint → fails a basis with no citation or an EU-law citation | L0 | det |
| REQ-K3-01, -03, -04, -09, -13, -15, -16, -21, -23, -33, REQ-X2-65 | S0 | each hook's fixture (K3-FD-3, -4, -10; C3-FD-3; mapping matrix) → the stated state or refusal | L1 | det |
| REQ-K3-08, -19 | S0 | response-shape diff; routing tests → identical shapes; class-31 receipts | L2 | det |
| REQ-K3-02, -07, -11, -14, -17, -18, -20, -26, -27, -28, -32 (S6) | S0 | K3-FD-5, -7, -8, -12, -13 and config-only changes → the outcome each hook names | L4 | det |
| REQ-K3-06, REQ-X2-59, -60 | S5 | K3-FD-1, -2, K2-FD-1, -11, quiet-outage fixture → empty merge diff; no false fail-closed | L3 | det |
| REQ-K3-10 | S4 | verification fixtures → proof checked on request and lift | L1 | det |
| REQ-K3-05, REQ-X2-63 | S0 | RM1 drill; mapping matrix per consumer → p99 ≤ 15 min; zero generative use | L6, L7 | det |
| REQ-X2-63 (Websets clause; ADR-080 item 9) | S3 | reserved-page fixture `X2-FX-1` in a Websets search → no item; one K2 exclusion count | L4 | det |
| REQ-K3-09, -21 (C3 corpus clauses; ADR-080 item 5; ADR-081 item 1) | S7 | a held document, and a held corpus, deleted by their tenant → bytes absent from every class-35 store ≤ 24 h in both cases, and the corpus DEK destroyed ≤ 24 h for the corpus, whatever hold exists; a copy under a legal preservation hold → present only in the sealed legal-records store, under that store's key, never served; a `legal_takedown` of a document the tenant keeps → purge waits out the put-back hold window | L4 | det |
| REQ-X2-61 | S1 | REQ-X1d-03 and no-provenance fixtures → document or field withheld | L5 | det |
| REQ-K3-30, -31 | S0 | patch-SLA report; K3-FD-15 tabletop | L7 | agentic |

**Walk REQs:** REQ-X1a-05 (§XIII.1); REQ-X1b-08 (§XIII.2); REQ-X1d-03, REQ-X1d-04, REQ-X1d-10, REQ-X1d-11 (§XIII.4); REQ-X1-04 (§XIII.6).

**Hardening hook** (`61_X4` §5.5; §XV.3). *Day one:* CT-071, the deny epoch, the basis table, the egress register. *Off at v0:* the cross-region quorum; the owner console. *Simulation:* deny-epoch propagation with fail-closed at `D_max` (INV-4). *Cashed in:* S5, S4.

### §XII.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-026, 2026-11-13): noindex removes at the next re-fetch; robots controls crawling only; removal requests go by email from the domain (also S-033).
> - **DOCUMENTED** (S-561, retrieved 2026-11-30): ZDR Agent run data is retrievable for up to 10 minutes after a terminal state.
> - **DOCUMENTED** (S-055, retrieved 2026-11-29): SOC 2 Type II; ZDR on some plans, not Websets; a cached-retrieval HIPAA mode.
> - **UNKNOWN** (S-946, 2026-06-29): takedown and erasure processes, clocks, holds, isolation.

## §XII.4 Cost model

### §XII.4.1 Problem & product contract

- **In scope:** the versioned internal price book; three-layer unit costs; ceilings for fixed-price products; price-feasible routing; the commitment portfolio; self-hosting admission; tier economics for TierPlan; the hourly COGS roll-up; dollar approvals; the lever table and unit-economics check.
- **Out of scope:** the customer rate card (J1, §XI.1); people, office and support; vendor licence fees (UNKNOWN); tax; owning hardware (ADR-057 item 5).
- **Assumptions:** quantities come only from the worksheet (Appendix H); K4 adds prices, never traffic; our list prices equal the cloned contract's documented list (ADR-055 item 5; `H:list_auto_per_1k` and siblings).
- **The hard part:** model class, not traffic, sets the LLM bill, so one silent routing change puts a fixed-price product under water.

K4 reaches §I.3.3's cost reporting only through J1's rate card; the price book never reaches a customer (INV-188). §II.7 summarises this section.

### §XII.4.2 Requirements

**Functional (top three first).**

- **REQ-K4-01 (MUST)** `stage: S0` The price book (CT-K4-1) is a versioned, forward-only artifact with list and effective rates per resource class, commitment, region and lane, each rate carrying `source_id` and `retrieved_at`. *Acceptance:* schema check; a new version never edits an old one. *(source: `55_K4`; ADR-055, ADR-057)*
   - *Qualified by ADR-073 item 6(b):* "lane" here is the LLM rate tier `{standard, batch, background, fast}` of the price-book schema (`55_K4` CT-K4-1), not a registered freshness lane.
- **REQ-K4-02 (MUST)** `stage: S0` The internal price book and the customer rate card (J1) are separate artifacts; every CostCeiling records both versions (INV-K4-a). *Acceptance:* a rate-card change does not alter any COGS rate; ceilings are recomputed and diffed. *(source: `55_K4`; ADR-055)*
- **REQ-K4-10 (MUST)** `stage: S2` — override: the listed synthesis and deep products arrive at S2. Fixed-price synchronous products (Answer, `auto` schema, `deep-lite`, `deep`, summaries) route to a class whose blended cost keeps p50 COGS ≤ the ceiling; a route whose class breaks the ceiling is rejected at configuration time (D3 [§XII.4.7.2]). *Acceptance:* config validator. *(source: `55_K4`; ADR-058)*
- **REQ-K4-05 (MUST)** `stage: S0` LLM rates are carried per usage type (uncached input, cache read, cache write 5 m / 1 h, output) and lane (standard, batch, background, fast). *Acceptance:* the gateway's CT-I4-8 records price each usage type separately. *(source: `55_K4`)*
   - *Qualified by ADR-073 item 6(b):* "lane (standard, batch, background, fast)" is the LLM rate tier, not a registered freshness lane.
- **REQ-K4-06** — removed (Q-43(c), EU de-scope)
- **REQ-K4-11 (SHOULD)** `stage: S2` — override: `deep` is an S2 surface. `deep` uses pool-then-rerank (one heavy rerank per request on the pooled set) and an S-class token cap ≤ 50k at price-book v1 (DD3 [§XII.4.7.2]). *Acceptance:* K1 eval plus COGS per deep ≤ $0.0072 p99. *(source: `55_K4`; ADR-058)*
   - *Amended (O4 review, Appendix E; `65_X6` §6):* "price-book v1" reads **price book v2**; the hyphenated form escaped `65_X6`'s substitution. The bound $0.0072 is CT-K4-4's p99 ceiling, ρ_cap 0.6 × the $0.012 list price (`55_K4` D5), and it is checked on **LLM-layer** COGS per `deep` request, the layer CT-K4-4 converts into token caps. Fully loaded `deep` cost is reported in the unit-cost table (§XII.4.3) and is not gated by this REQ.
- **REQ-K4-12 (MUST)** `stage: S2` — override: LLM lanes sit behind the I4 gateway (S2). A self-hosted LLM lane is admitted only if its effective cost at measured utilisation is ≤ 0.8 × the external blended cost for the same eval-gated class, and its load is concurrency-bound or batchable (D6 [§XII.4.7.4]). *Acceptance:* lane review artifact; `sh_lane_util` monitored, < 0.6 for 7 days triggers review. *(source: `55_K4`; ADR-055)*
   - *Qualified by ADR-073 item 6(b):* "LLM lanes" are the gateway lanes (`provider`, `self-hosted`), and "a self-hosted LLM lane" is the gateway lane `self-hosted`; neither is a freshness lane.
- **REQ-K4-13 (MUST)** `stage: S9` — override: v0 buys no commitments; the portfolio is the K4 hook cashed in at S9 (`61_X4` §5.5). The commitment portfolio never commits a fleet beyond its 12-month floor forecast; spot is used only for work with idempotent retry (D2 [§XII.4.7.4]). *Acceptance:* portfolio check at purchase; `commit_utilisation` ≥ 0.8. *(source: `55_K4`; ADR-057)*
- **REQ-K4-15 (SHOULD)** `stage: S0` C5 receives Λ_render in dollars per browser-second from the price book (≈ $6.2×10⁻⁶ list, ≈ $2.1×10⁻⁶ committed at v1). *Acceptance:* C5's escalation test reads CT-K4-2. *(source: `55_K4`)*
- **REQ-K4-16 (SHOULD)** `stage: S0` D3's TierPlan receives per-tier marginal cost per doc-month (T0 ≈ $0.00090, T1 ≈ $0.00013, T2 ≈ $0.000023 at v1 list) and recomputes quotas per price-book version (D7 [§XII.4.7.3]). *Acceptance:* TierPlan cites the UnitCost version. *(source: `55_K4`)*
- **REQ-K4-17 (MUST)** `stage: S0` Impact plans and migrations are approved in price-book dollars: auto ≤ $10k, team ≤ $150k, operator above; the 1.5× overrun pause stays (D9 [§XII.4.8]). *Acceptance:* E2/E5 approval records. *(source: `55_K4`; ADR-055, ADR-057)*
- **REQ-K4-18 (SHOULD)** `stage: S0` Migration capacity is planned against a reserved block (DWS calendar mode) or idle committed rates (v2: $5.20 and $4.86 per H100-hour), never on-demand list (F4 [§XII.4.3]). *Acceptance:* E5 plan cites the rate id. *(source: `55_K4`; ADR-017, ADR-019, ADR-020, ADR-055, ADR-057)* *Amended by ADR-075*
- **REQ-X2-68 (MUST)** `stage: S0` — derived: K4 cost conventions (S0). Every reservation cost names `gpu_h_booked` and `gpu_h_used`. The headline is booked. *Acceptance:* E5 plans cite both, plus the lifecycle figure. *(source: `59_X2`, was REQ-X2-fcc-03, `frame-capacity-cost`; ADR-055)* *Amended for the public edition*
- **REQ-K4-19 (SHOULD)** `stage: S0` The worksheet gains the price, portfolio, LLM-class and usage-shape rows listed under Design inputs [§XII.4.3], and `capacity_output.md` reports list, committed and with-LLM totals. *Acceptance:* the K4 tables cite worksheet ids (REQ-B2-15). *(source: `55_K4`; ADR-054)*
- **REQ-K4-20 (SHOULD)** `stage: S0` A lever table (one assumption at a time; Δ $/month) is regenerated per release with the sensitivity block, including the LLM routing scenarios (DD7 [§XII.4.8]). *Acceptance:* generated section present. *(source: `55_K4`; ADR-054, ADR-056)*
- **REQ-K4-21 (SHOULD)** `stage: S0` The unit-economics check (cost per product vs documented list prices, contribution margin, break-even mean req/s) is regenerated per price-book version, labels revenue at list as an upper bound, and shows contribution margin before fully-loaded margin (DD6, D4 [§XII.4.7.3]). *Acceptance:* dashboard. *(source: `55_K4`)*
- **REQ-K4-22 (MUST)** `stage: S2` — override: I4's eval-gated class versions exist from S2. Price-driven route changes go through I4's eval-gated class versions; no silent model substitution (INV-8, INV-E3-b). *Acceptance:* route-change audit log. *(source: `55_K4`; ADR-055, ADR-058)*
- **REQ-K4-23 (SHOULD)** `stage: S0` Spend leases (J1 D6) are sized from the largest tenant's peak spend rate in list-price dollars (v1 ≈ $17/s → overshoot ≤ ≈ $100) and re-sized per rate-card version (INV-146). *Acceptance:* J1 config cites the K4 sizing row. *(source: `55_K4`)*
- **REQ-K4-24 (MAY)** `stage: S0` A v0 price book may hold three LLM classes and list prices only. *Acceptance:* v0 build uses CT-K4-1 schema with defaults. *(source: `55_K4`)*
- **REQ-X6-01 (MUST)** `stage: spec` Price book v2 (CT-372) is GCP list at us-central1, read 2026-11-30. Every price row cites its source id and retrieval stamp, and list is the on-demand hourly price at 730 h. *Acceptance:* `assumptions.csv` price rows carry an S-X6 source and a `retrieved` stamp; `capacity.py --check` passes. *(source: `65_X6`; ADR-075)*
- **REQ-X6-06 (MUST)** `stage: spec` Commitments are resource-based CUDs at ADR-057's shares, with compute flexible CUDs reported as a scenario (`cost_total_ex_llm_flex`). *Acceptance:* worksheet rows `*_r1_mult`, `*_r3_mult` and `flex_*`; the drivers table shows the flexible scenario. *(source: `65_X6`; ADR-075, ADR-057)*
- **REQ-X6-07 (SHOULD)** `stage: S0` Spot multipliers in the price book are re-read at least every 30 days. REQ-K4-04's staleness alarm fires when one is older. *Acceptance:* a fixture with a 31-day-old Spot row raises the alarm. *(source: `65_X6`; ADR-075)*

**Non-functional** (each → deep dive · drill · metric).

- **REQ-K4-03 (MUST)** `stage: S0` Reservations made under price-book version vN settle under vN (INV-K4-c). *Acceptance:* injected mid-flight repricing gives `settle_version_mismatch` = 0. *(source: `55_K4`; ADR-055)*
   - → §XII.4.7.1 · K4-FD-1 (§XII.4.9) · `settle_version_mismatch` (§XII.4.11)
- **REQ-K4-04 (MUST)** `stage: S0` Provider LLM rates are re-read at least every 7 days and cloud rates every 30 days; a change > 5% opens a new version and recomputes CT-K4-2 and CT-K4-4. *Acceptance:* staleness alarm in K2; replay test. *(source: `55_K4`; ADR-054, ADR-055)*
   - → §XII.4.7.1 · K4-FD-1 (§XII.4.9) · `price_book_age_days` (§XII.4.11)
- **REQ-K4-09 (MUST)** `stage: S0` Every fixed-price product has a CostCeiling at ρ_mean = 0.4 (p50) and ρ_cap = 0.6 (p99) of list price, converted into token and execution caps per model class (D5 [§XII.4.7.2]). *Acceptance:* H2/I1/I2 budgets read CT-K4-4; an over-cap step stops with a typed reason. *(source: `55_K4`; ADR-055, ADR-058)*
   - → §XII.4.7.2 · K4-FD-2, K4-FD-5 (§XII.4.9) · `cogs_over_ceiling_rate` (§XII.4.11)
- **REQ-K4-08 (SHOULD)** `stage: S0` K2 measures per pool: output share, cache-read share, cache-write share and achieved prefix reuse; a template change that lowers `cache_read_share` by > 20% fails CI or alerts. *Acceptance:* prefix-lint test; dashboard. *(source: `55_K4`)*
   - → §XII.4.7.2 · K4-FD-2 (§XII.4.9) · `cache_read_share` (§XII.4.11)
- **REQ-K4-07 (MUST)** `stage: S0` Unit costs (CT-K4-2) are published in three layers (LLM, serving-variable, corpus) with the allocation rule; marginal and fully-loaded are separate rows; each row is reproducible from (worksheet version, price-book version) (INV-K4-d). *Acceptance:* CI recomputes and matches. *(source: `55_K4`; ADR-054, ADR-055)*
   - → §XII.4.7.3 · CI recomputation (no drill) · unit-cost CI check (§XII.4.11)
- **REQ-K4-14 (MUST)** `stage: S0` The COGS roll-up (CT-K4-3) joins CT-E3-8, CT-I4-8, CT-C5-06 and CT-C4-06 to cloud and provider exports hourly, with adjustment rows; ≥ 99.9% of monthly dollars are attributed (INV-K4-b). *Acceptance:* untagged-fleet injection appears as `unattributed` and alarms. *(source: `55_K4`; ADR-055)*
   - → §XII.4.7.3 · K4-FD-6 (§XII.4.9) · `cogs_unattributed_ratio` (§XII.4.11)

### §XII.4.3 Back-of-envelope

Worksheet v4 pins price book v2 (GCP list at us-central1, 2026-11-30; ADR-075; INV-191; `73_X13` D1). Design point, USD per 730 h month, list unless marked.

| Number | Value | Kind | Decision it drives | Source |
|---|---|---|---|---|
| Infrastructure excl. LLM | $11.6M list · $5.95M committed | derived | commit floor fleets (ADR-057) | `H:cost_total_ex_llm`, `H:cost_total_ex_llm_committed` |
| LLM, D3 routing | $3.23M on 7.57×10¹¹ tokens/day; $0.14 per 10⁶ blended | derived on E4 prices | class choice is the largest lever | `H:cost_llm_month`, `H:llm_tokens_per_day`, `H:llm_usd_per_mtok_blended` |
| Total COGS | $14.8M list · $9.18M committed; LLM 21.8% of list | derived | — | `H:cost_total_with_llm`, `H:cost_total_with_llm_committed`, `H:llm_share_of_total` |
| Per 10³ external requests | $1.41 list · $0.873 committed | derived | margin against $4–12 list prices | `H:cost_per_1k_requests_with_llm`, `H:cost_per_1k_requests_committed` |
| Largest infrastructure line | read-path GPUs $2.71M (23.3%); index fleet $2.30M (19.8%) next | derived | GPU price and pool sizing over RAM placement | `H:cost_read_gpu`, `H:cost_index_fleet` |
| `deep` LLM layer vs p50 ceiling | $5.44 vs $4.80 per 10³ `deep` requests | derived | the token cap is required | `H:unit_req_deep_llm`, `H:ceiling_deep_p50_per_1k` |
| Ceiling shares | ρ_mean 0.4 (p50), ρ_cap 0.6 (p99) of list | PROPOSED | caps for fixed-price products | `H:rho_mean`, `H:rho_cap` |
| Self-hosted Websets lane | 45 GPUs at utilisation 0.8 | derived | admitted; interactive lanes are not | `H:llm_lane_gpus`, `H:sh_util_jobs` |
| H100-hour | $11.06 on-demand; $5.20 DWS calendar block; $4.86 3-year; $4.79 flex-start (price book v2) | E4 | migrations use block or idle committed rates | `H:gpu_usd_h`; `65_X6` F1, F9 |
| Re-embed lifecycle | $1.32M | derived | operator approval (> $150k) | `H:migration_lifecycle_usd` |
| Largest sensitivity | `deep` on class M → +71% total COGS | derived | no silent upgrade (ADR-058) | sensitivity row `llm_m_share_deep` |
| Tenant-private corpora (scenario column, outside the base; hypothetical populations) | $253.9k list · $128.4k committed per month; 22 corpus pool nodes over both regions; 2.2% of infrastructure | derived (E5 on hypothetical DI-X9-1…17) | a pooled corpus tier and a storage-dominated price class (§XII.4.7.5) | `H:scenario_corpus_list`, `H:scenario_corpus_committed`, `H:corpus_pool_nodes_all`, `H:scenario_corpus_share_of_infra` |
| Corpus index COGS per 10⁶ document-months, 4 copies | $248.8 (RAM profile, T0 layout) · $48.4 (NVMe profile, T1 layout), list | derived (E5) | one metering unit per profile | `H:corpus_cogs_ram_per_mdoc_month`, `H:corpus_cogs_nvme_per_mdoc_month` |

K4's own totals ($8.68M, $2.54M, $11.2M) and worksheet v2's totals on price book v1 are superseded by v3 (`62_X5` Verdict 4; ADR-075), and v3's by v4 (`73_X13` D3: the KE support index and the KE bases enter the base, and the Snapshot cold-class read fees enter `cost_history`; tenant-private corpora stay a scenario column, D2). Per-search-type layers are K4's v1 quantities re-priced to GCP list, a price-only re-base (`65_X6` §4.2): per 10³ fully loaded, `lite` $0.40, `auto` $0.62, `deep-lite` $5.05, `deep` $15.1 (margin −26%) and Answer $1.21. On GCP list `deep` needs pool-then-rerank **and** the ≤ 50k token cap to clear break-even (≈ +4%); on price book v1 one fix sufficed. The price rows `55_K4` lists under Design inputs are now the worksheet groups `price`, `commit`, `llm_price` and `list_price` (ADR-055 item 1).

### §XII.4.4 Interfaces / API

**Core entities.** *Price book* (CT-372: forward-only list and effective rates per resource class, commitment, region and lane, each with `source_id` and `retrieved_at`). *Unit cost* (CT-373: per (worksheet version, price-book version), layer, basis and allocation rule). *COGS fact* (CT-374: hourly dollars per product, owner, resource class and price version; `unattributed` is a row). *Cost ceiling* (CT-375: both versions recorded).

**Produced.** CT-372 to I4, I2, I3, E2, E3, E5, C2, C5, D3, J1 (lease sizing only) and K2; CT-373 to D3, C2, C5, H1, H2, I1–I3, K1; CT-374 to K2 and finance; CT-375 to I1, H2, I2, I3, C6. **Consumed.** The worksheet (ADR-054); CT-148, CT-277, CT-102, CT-095, CT-087 usage; cloud and provider invoices; CT-252, CT-139 and CT-157, which K4 prices.

### §XII.4.5 Data model

```
PriceBook   {version, effective_from, supersedes,
             compute[] {resource_class, region, commitment ∈ od|r1|r3|flex1|flex3|spot|block|flexstart, list_rate, effective_rate, source_id, retrieved_at},
             storage[] {tier, usd_per_tb_month, bill_unit ∈ GiB|GB, request_fees, min_duration_days},  transfer[] {kind, usd_per_gb, bill_unit ∈ GiB|GB},
             llm[] {class ∈ S|M|F|SH-<size>, usage ∈ input|cache_read|cache_write_5m|cache_write_1h|output,
                    lane ∈ standard|batch|background|fast, usd_per_mtok, source_id, retrieved_at},
             portfolio[] {fleet_id -> {commitment: share}, term_end}}
UnitCost    {worksheet_version, price_version, unit, layer ∈ llm|serving_var|corpus, basis, allocation_rule, value, inputs[]}
CogsFact    {hour, product, owner, resource_class, quantity, unit, usd, price_version, source, adjustment_of?}
CostCeiling {product, rate_card_version, price_book_version, list_price, rho_mean, rho_cap, ceiling_p50, ceiling_p99,
             token_cap_by_class, exec_cap}
```

Versions are append-only. The roll-up holds ≈ 1.5×10⁷ rows/month before tenant fan-out, which comes from J1's hourly aggregates (`55_K4` §4). Reservations carry `gpu_h_booked` (the headline) and `gpu_h_used` (ADR-055 item 2). `block` is a DWS calendar-mode reservation; GCP bills storage and transfer per GiB, so each row carries its `bill_unit` (ADR-075; `65_X6` §6.3). The regional LLM price multiplier is withdrawn (ADR-074).

### §XII.4.6 High-level design

1. *Intake:* provider rates re-read weekly, cloud rates monthly; a change > 5% opens a version.
2. *Pricing:* the worksheet imports its price groups from a pinned version; the engine prices every `cost_*` and `tok_*` line at list and portfolio.
3. *Ceilings:* `ceiling = ρ × list`, converted to token and execution caps per class, read by H2, I1, I2, I3, C6.
4. *Reservations* reserve dollars at the version in force (INV-6) and settle under it.
5. *Roll-up:* usage joins invoices hourly with adjustment rows; `unattributed` alarms.
6. *Per release:* the lever table and the unit-economics check regenerate.

```
price sources ─re-read─> price book vN (CT-372) ─┬─> unit costs (CT-373)  <─ worksheet
                                                  ├─> ceilings (CT-375) ─> H2, I1, I2, I3, C6
                                                  └─> budget ledgers (INV-6)
usage (GPU, tokens, browser-s, attempts, J1 meters) ─> COGS roll-up (CT-374) <─ invoices ─> K2
```

```mermaid
flowchart TD
  SRC[price sources] --> PB[price book CT-372]
  WS[worksheet] --> UC[unit costs CT-373]
  PB --> UC
  PB --> CE[ceilings CT-375] --> BUD[H2 I1 I2 I3 C6]
  PB --> LED[ledgers INV-6]
  USE[usage] --> RU[COGS roll-up CT-374]
  INV[invoices] --> RU --> K2[K2]
```

### §XII.4.7 Deep dives

#### §XII.4.7.1 A price book apart from the rate card, forward-only

*Discharges* REQ-K4-03, -04. *Invariants:* INV-188, INV-190. If cost and price shared an artifact, a rate-card change would move COGS caps and a repricing would change what running work was charged. So the two are separate versions, every ceiling records both, and a reservation settles under its own version. Staleness is an alarm: weekly and monthly re-reads, a new version on any change > 5%, unit costs and ceilings recomputed per version. **Chose** forward-only versions. **Switch when** never toward retroactive repricing.

#### §XII.4.7.2 Ceilings and price-feasible routing: the `deep` problem

*Discharges* REQ-K4-08, -09. *Invariants:* INV-6, INV-8. Every fixed-price synchronous product stays on class S under its ceiling (ADR-058 item 1). `deep` runs ≈ 15 full cascades per request, and at the worksheet's token count its LLM layer alone is above its p50 ceiling (§XII.4.3); pool-then-rerank and a ≤ 50k class-S token cap fix it under K1's gate, and on GCP list both are needed (−26% → ≈ +4% margin, `65_X6` §4.2). Prefix reuse is a cost dependency: a broken shared prefix raised `deep`'s blended token price ≈ 46% in K4's arithmetic (`55_K4` FM-2), so K2 measures cache-read share per pool and CI lints prefixes. If class S fails a K1 slice, the remedies are a self-hosted mid class that fits the ceiling or a new priced SKU, never a silent upgrade (ADR-058 item 3). **Chose** class S with ceilings at 40% of list. **Switch when** K1 shows a gap customers pay for, as a separate SKU.

#### §XII.4.7.3 Activity-based unit costs; complete attribution

*Discharges* REQ-K4-07, -14. *Invariants:* INV-191, INV-189. Three layers with a published rule: **LLM** (own tokens); **serving-variable** (read-GPU seconds × provisioned-to-busy ratio, shard and gateway CPU, content reads); **corpus** (remaining fixed cost ÷ access units, one per retrieval execution or Contents page). Marginal and fully loaded are separate rows, contribution margin first. Per-tier cost per doc-month feeds TierPlan, which reads it from the CT-K4-2 table regenerated on worksheet v4 · price book v2 (REQ-K4-07), never from a quoted figure. K4's figures (T0 ≈ $0.00090 vs T2 ≈ $0.000023 per doc-month, ≈ 38×) are on the superseded price book v1 (AWS) and show the ratio only; worksheet v4 still has no per-tier line, which stays an open line for the next regeneration (v5). ≥ 99.9% of dollars map to (product, owner, resource class). **Chose** per-execution costing. **Switch when** pricing review needs a revenue-weighted view: a separate report, never the COGS basis.

#### §XII.4.7.4 Commitments and self-hosting by load shape

*Discharges* the rules of REQ-K4-12 and -13. *Invariants:* INV-190, INV-6. Buy the floor, rent the burst, interrupt the batch (ADR-057): floor fleets 70% 3-year + 30% 1-year; read GPUs 80% 3-year; write GPUs 80% 3-year + 20% spot; render 30% 3-year + 70% spot; fetch, processing, gateway 50/50; spot only for idempotent-retry work; never beyond the 12-month floor. Self-hosted LLM lanes need flat, batchable load at ≤ 0.8× the external cost for the same gated class: the Websets lane passes; an interactive deep lane at utilisation ≈ 0.24 loses (`55_K4` DD2). **Chose** load-shape commitments. **Switch when** the measured floor moves.

#### §XII.4.7.5 Tenant-private corpora: a storage-dominated price class

*Discharges* the metering side of REQ-X9-25 (C3, S7). *Invariants:* INV-188, INV-6. Sources: `69_X9` D11 and §1.3; ADR-077 item 11; worksheet v4 §15 (`73_X13` D2). Corpus cost is dominated by index bytes held in RAM across 4 copies, so K4 prices corpora by storage and ingest, not by query:
- **Units on CT-043:** `corpus.document_month{profile}` per 1,000 indexed documents (COGS ≈ $0.25 on the `ram` profile and ≈ $0.05 on `nvme`, list; `H:corpus_cogs_ram_per_mdoc_month`, `H:corpus_cogs_nvme_per_mdoc_month`); `corpus.ingest_tokens` per 10⁶ tokens embedded (COGS ≈ $0.015); `corpus.ke_extract_doc` per 1,000 documents for opt-in KE extraction (COGS ≈ $0.061); `corpus.fetch_page`, which reuses `contents.page` pricing.
- **Reads bill their ordinary units.** Searches, Answers, Agent runs and Websets over corpora carry no surcharge, because reserved slots keep the rerank cost unchanged.
- **The profile is derived, not chosen**, from the corpus size threshold (`corpus_profile_threshold_docs`), and metered per profile. A tenant cannot hold 10⁸ documents on the `ram` profile.
- **COGS basis.** The worksheet's corpus scenario is the corpus pool nodes, the corpus payloads and content records, and the corpus embedding and opt-in extraction GPU-hours (`H:scenario_corpus_index_list`, `H:scenario_corpus_storage_list`, `H:scenario_corpus_gpu_list`). It stays a scenario column outside the base until K1 or a market signal replaces the hypothetical populations (`73_X13` D2; ruled by Q-47(11), ADR-080 item 19).
- Prices are rate-card configuration (J1; INV-188), never a quoted figure.

**Chose** storage plus ingest units (`69_X9` D11 option (b)). **Deliberately not** a per-query surcharge, which charges for a cost that does not move, or flat per-corpus fees, which ignore a 10⁴× size range and the 5× profile difference.

### §XII.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Portfolio of 3-year CUDs, Spot, DWS calendar-mode blocks | on-demand list costs most; owned hardware out of scope | the floor moves | ADR-057 |
| External S/M/F + self-hosted job lanes | interactive self-hosting loses at low utilisation | utilisation ≥ 0.7 on a flat lane | ADR-055 |
| Class S under ceilings; no premium SKU at C0 | a mid-class Answer costs more than its price | K1 shows a paid-for gap | ADR-058 |
| Per-execution allocation | over per-request and revenue-weighted | — | — |
| Dollar approvals: auto ≤ $10k, team ≤ $150k, operator above; pause at 1.5× | GPU-hours hide price differences | — | ADR-055, ADR-057 |
| One-at-a-time lever table; lever #7 blocked by ADR-056 | routing levers lead | a new region-loss ADR | ADR-054, ADR-056 |
| Batch lane (0.5×) for Monitors and enrichment refresh | never for ZDR: background lanes store data | — | — |

### §XII.4.9 Failure modes & drills

Ids follow ADR-059 item 6: `55_K4` FM-n is **K4-FD-n**.

| Drill | Fault | Detection | Recovery | INV |
|---|---|---|---|---|
| K4-FD-1 | small-class output price doubles overnight | `price_delta_max` > 5%; over-ceiling rate | new version; recompute ceilings; in-flight settles under vN | INV-190, INV-6 |
| K4-FD-2 | template change breaks the shared prefix | `cache_read_share` falls | roll back; prefix lint | INV-6 |
| K4-FD-3 | 70% of render spot reclaimed in 10 min | queue age; `spot_reclaim_rate` | on-demand under budget; shed discovery renders | INV-36 |
| K4-FD-4 | render fleet cut 30% after a 3-year purchase | `commit_utilisation` < 0.8 | re-home within the CPU class; lend GPUs | INV-190 |
| K4-FD-5 | a prompt loop drives 20× tokens | reservation exhaustion | caps hold; leases bound overshoot | INV-6, INV-146 |
| K4-FD-6 | fleet launched without owner tags | `cogs_unattributed_ratio` > 0.1% | tag policy blocks; adjustment rows | INV-189 |
| K4-FD-7 | provider spend cap trips | 429s without `retry-after` | fail over within the gated class | INV-8 |

Whole-system scenario 12 of §XIII.8 (a provider reprices overnight) exercises K4-FD-1.

### §XII.4.10 Evolution

v0 (`H:cost_total_ex_llm` $4.78k + $3.68k LLM): a price-book file, three classes, list only, no commitments. C1: price book v2 (GCP); roll-up from GPU and LLM usage; ceilings on Answer and `deep`. Design point: the portfolio, self-hosted job lanes, TierPlan economics, hourly reconciliation. 10× traffic: LLM becomes most of COGS (the corpus is flat), and a self-hosted interactive class with trough lending starts to pay. **Deliberately not:** daily full refresh (≈ 6.6× the bill, `55_K4` DD7); engineering on lines ≤ 2% of cost; cost/price mixing.

### §XII.4.11 Observability & evaluation

- **Price health:** `price_book_age_days`, `price_delta_max`, `settle_version_mismatch` = 0.
- **Margin:** `cogs_over_ceiling_rate` per product; COGS against list; contribution before fully loaded margin.
- **Usage shape** (K2, per pool): output, cache-read and cache-write shares; prefix reuse.
- **Attribution and portfolio:** `cogs_unattributed_ratio` (> 0.1% alarms); reconciliation residuals; `commit_utilisation` (< 0.8 reviews); `spot_reclaim_rate`; `sh_lane_util` (< 0.6 for 7 days reviews).
- **Reproducibility:** CI recomputes every CT-373 row.
- **Gate class:** a price-driven route change is an I4 class version passing its K1 class (REQ-K4-22); the price book is data, recomputed, not gated.

### §XII.4.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Checkable outcome | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-K4-01, -07, -18, -19, -20, -23, -24 | S0 | schema, CI recomputation, plan and config citations → pass; an edited old version fails | L0 | det |
| REQ-K4-08 | S0 | prefix lint; per-pool dashboard | L0, L4 | det |
| REQ-K4-02, -09, -17 | S0 | rate-card change, over-cap step, approvals → COGS unchanged; typed stop; thresholds | L1 | det |
| REQ-K4-03 | S0 | injected mid-flight repricing → mismatch = 0 | L3 | det |
| REQ-K4-05, -15, -16 | S0 | CT-277, C5 and TierPlan contract tests → per-usage pricing; CT-373 cited | L2 | det |
| REQ-K4-04, -14 | S0 | stale book; untagged fleet → K2 alarm; `unattributed` row | L4 | det |
| REQ-X6-01, -06 | spec | price rows carry an S-X6 source and a `retrieved` stamp; `capacity.py --check`; the `*_r1_mult`, `*_r3_mult` and `flex_*` rows | L0 | det |
| REQ-X6-07 | S0 | a 31-day-old Spot row → REQ-K4-04's staleness alarm | L4 | det |
| REQ-K4-10, -22 | S2 | ceiling-breaking route → config rejects; audit log shows class versions only | L0, L4 | det |
| REQ-K4-11 | S2 | K1 eval passes and LLM-layer COGS per `deep` ≤ $0.0072 p99 (price book v2) | L6 | det |
| REQ-K4-13 | S9 | portfolio check at purchase; utilisation ≥ 0.8 | L0 | det |
| REQ-K4-12, -21, REQ-X2-68 | S2, S0, S0 | lane review; unit-economics dashboard; booked and used hours cited | L6 | agentic |

**Walk REQs:** REQ-X1c-02, REQ-X1c-03, REQ-X1c-12, REQ-X1c-18 (§XIII.3); REQ-X1e-06 (§XIII.5).

**Hardening hook** (`61_X4` §5.5; §XV.3). *Day one:* the price book as a file; COGS attribution. *Off at v0:* the commitment portfolio. *Simulation:* every metered unit attributed (INV-189). *Cashed in:* S9.

### §XII.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-052, retrieved 2026-11-30): flat per-request prices for search and Contents; metered compute units plus per-search fees for Agent and Websets.
> - **DISCLOSED** (CL-039; S-003, 2026-11-05): own GPU fleets, backfills on up to 4,000 GPUs.
> - **UNKNOWN** (S-052, 2026-11-30): costs, discounts, commitments.
