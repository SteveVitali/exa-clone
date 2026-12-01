# ADR-060: HD-9 boundary across planes: configuration vs training for fitted scalars, calibrators, wrappers, centroids and rotations, and the scope of G1 B8's ≤ 1.5B cap

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** HD-9; Q-38 (G1 B8, B15); REQ-K1-01, REQ-K1-15; REQ-F2-01…04; INV-101, INV-103
- **Spec:** Part III (decision register: the HD-9 boundary rule); Parts V, VII, VIII, IX (each fitted artifact's class); Part XII (evaluation: gate class per artifact class); App. B

## Context

**Reconciles:** OQ-053, OQ-102, OQ-120, OQ-173, OQ-184, OQ-198, OQ-223, OQ-250, OQ-320, OQ-326, Y6-X7 (one ruling for OQ-173/184/198/223), OQ-185, Y6-X8 (one ruling for OQ-185/223). Cluster `frame-capacity-cost`. This ADR rules the boundary once for every plane.

**What is already ruled.**
- **HD-9:** "training is out of scope and we will only use off-the-shelf models". There is no training and no fine-tuning, and models stay versioned, pluggable artifacts.
- **Q-38 (G1 B15):** "fitting a handful of scalar parameters (fusion weights, thresholds) is configuration tuning, allowed". Linear probes are deferred, because the D2 cascade does not need them.
- **Q-38 (G1 B8):** KE extraction runs on ≤ 10% of documents with a ≤ 1.5B model.

**What the planes then asked, each hedged "yes, as configuration":**
- per-template selector rules synthesised from an off-the-shelf model's labels (`21_D1`, OQ-102);
- third-party released classifier heads, and exemplar centroids over frozen embeddings (`23_D3`, OQ-120);
- LLM-labelled, rule-synthesised wrappers with validation-weighted voting, plus Platt calibrators, with trained classifiers in the style of CERES excluded (`30_F2`, OQ-173);
- EM-fitted Fellegi–Sunter m/u parameters (≈ 300 scalars per type), TF tables and band-calibration maps (`31_F3`, OQ-184);
- EM-fitted per-source accuracy (≈ 10⁸ Beta posteriors), per-pair copy probabilities and per-family Platt calibrators (`32_F4`, OQ-198);
- judge-defined strata and PPI rectification (`34_F6`, OQ-223; `52_K1`, OQ-356);
- bounded linear blends with ≤ 8 scalars per class (`43_H4`, OQ-250);
- PCA, ITQ and OPQ rotations (`36_G2`, OQ-320);
- k-means centroids, PQ sub-codebooks and random rotations (`37_G3`, OQ-326).

Separately, OQ-185 and OQ-223 ask whether B8's ≤ 1.5B cap binds model uses other than claim extraction: the ER verifier's escalation band (≤ 0.5% of items) and evaluation judges.

The parameter counts range from 2 (a Platt calibrator) to 10⁸ (per-source posteriors). A rule based on parameter count alone cannot separate these cases, so the rule needs a different test.

## Decision

1. **The test.** An artifact is **training**, and excluded under HD-9, if it changes the weights of any neural model, or if it is an iterative loss-minimising fit of a predictor over **anonymous features** (embedding dimensions, token or byte features). Everything else listed below is **configuration**, and allowed. A configuration artifact must be versioned, reproducible from (data snapshot, configuration, seed), and registered with its class.
2. **Four allowed classes.** Every fitted artifact declares exactly one class in its registry entry:

   | Class | What it is | Examples (the rows above) | K1 gate class (`52_K1` D2) |
   |---|---|---|---|
   | **C-policy** | Policy and calibration parameters over **named** scores or signals: thresholds, weights, monotone one-dimensional maps. A multi-input combination has ≤ 16 free scalars per decision. | fusion weights; linear blends ≤ 8 per class (OQ-250, B15); Platt, isotonic and temperature calibrators; band boundaries and band-calibration maps (OQ-173, -184, -198) | P |
   | **C-stats** | Statistics of our data or sources, where each parameter has a declared meaning. The count may scale with the data, like an index. Fits are counting, closed form, or EM under a fixed, declared generative model. | TF/IDF tables; Fellegi–Sunter m/u (OQ-184); per-source accuracy posteriors and copy probabilities (OQ-198); PPI rectifiers and judge-defined strata (OQ-223, OQ-356); validation-weighted vote weights computed from measured per-rule accuracy (OQ-173); exemplar centroids, as closed-form means of labelled exemplars over frozen embeddings (OQ-120) | P (a definition change) or D (a data refresh under an unchanged definition) |
   | **C-index** | Unsupervised structures for storing or searching frozen representations | k-means centroids, PQ sub-codebooks, PCA/ITQ/OPQ rotations, random rotations (OQ-320, OQ-326); Simhash tables | M (codebook or quantizer profile, rotation policy) |
   | **C-rules** | Human-readable rule sets, synthesised from an off-the-shelf model's labels and validated on held-out data | per-template selectors (OQ-102); extraction wrappers (OQ-173) | X (extraction) or P |
3. **Excluded, always.** These are training, and never configuration:
   - fine-tuning, adapters or LoRA, and distillation into a student;
   - linear probes, logistic regression, gradient-boosted trees or MLP heads over embedding dimensions or raw features (OQ-053's probe half stays out, as B15 deferred it);
   - learned rerankers or learning-to-rank models;
   - trained wrapper classifiers in the style of CERES;
   - any model whose output becomes a feature for another fit without a declared meaning.
4. **Third-party models.** A third-party released model, classifier heads included, is **off-the-shelf** when it is used with its released weights unchanged (OQ-120). Model-licence policy (ADR-020) applies.
5. **Fit/eval separation.** Every configuration artifact fitted on labels uses the `fit` partition, and gates read `eval` only (INV-103, `52_K1` D6.5). Judge verdicts never become fit labels.
6. **The scope of B8 (OQ-185, OQ-223, Y6-X8).**
   - **What B8 binds.** G1 B8's "≤ 10% of docs, ≤ 1.5B" binds the **bulk claim-extraction lane** only: the `ke_extract_*` worksheet rows and the write-pool extraction workload. Every other model use has its own budget and class.
   - **The ER verifier.** Its main band uses the ≤ 1.5B class on the write pool (`31_F3` hedge). The **escalation band (≤ 0.5% of work items)** may use a larger off-the-shelf model through the Q-30 gateway, on class M per `55_K4` D3. It is priced by the price book and reserved before dispatch (INV-6).
   - **Judges.** Evaluation judges may use any class behind the gateway (ADR-061).
7. **Enforcement.**
   - **Registry lint.** The model and policy registries refuse a fitted artifact with no class, and they refuse any weight change to a registered model.
   - **Gate class.** K1 derives the gate class from the class and the artifact digest diff (REQ-K1-01). The requester does not choose it.

## Consequences

- One rule replaces nine pending operator rows. Every plane's fitted artifact has a class, a gate class and a reproducibility rule.
- The ≈ 10⁸ trust posteriors and ≈ 300 m/u scalars per type are allowed because each parameter has a declared meaning about the data. A per-parameter audit stays possible, unlike with an opaque learned head.
- The quality gap against Exa's trained embeddings and rerankers (Q-31) is unchanged and still tracked by K1. This rule permits no training workaround.
- The ER escalation band and judges add gateway spend outside B8. K4 prices it, and it is small: ≤ 0.5% of ER items, and judges at ≤ 0.4% of agentic tokens (`34_F6`).

## Alternatives considered

- **Count parameters (for example ≤ 1,000 per artifact).** Rejected: it would exclude data statistics that are as harmless as an index (trust posteriors) and admit a 1,000-weight probe over embedding dimensions.
- **Everything except neural weight updates is allowed.** Rejected: it admits learned heads over embeddings, which is the training HD-9 rules out, done through a side door.
- **Rule each row separately.** Rejected: nine rulings would drift apart. Y6 X-7 and X-8 asked for one.
- **Bind B8 to every write-pool model use.** Rejected: the ER escalation band would then be impossible, and judges cannot be capped at the system-under-test's size (circularity, `52_K1` F5).

## Revisit trigger

- The operator rules otherwise at G2.
- A plane proposes a fitted artifact that fits none of the four classes.
- A C-policy combination needs more than 16 free scalars.
- K1 finds a configuration artifact whose fit leaks eval labels.
- The quality gap tracked under Q-31 makes the operator reconsider HD-9 itself.
