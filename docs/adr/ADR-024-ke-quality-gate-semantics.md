# ADR-024: KE quality-gate semantics: the calibration test form, floor tests, fit vs eval band setting, shadow regret as a lower bound, publishing quality estimates

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F4-21, REQ-F6-11, REQ-F6-20, REQ-F6-24, REQ-F6-26, REQ-F6-27, REQ-F6-28, REQ-F6-30, REQ-F2-03, REQ-F3-07, REQ-F5-33
- **Spec:** Part VII (Knowledge Engine: quality evaluation); Part XII (cross-cutting evaluation: the K1 gate runner and the gate-record schema)

## Context

**Reconciles:** CF-117, CF-118, CF-119, CF-120, OQ-225, OQ-224 (operator candidate Y6 §9.1 Q-G). Y6 §9.2 lists "calibration test form; floor-test semantics; `audit` as a CT-086 reason; the K1/F6 split" as a coordinator adoption (OQ-225).

1. **Calibration (CF-117).** `32_F4` D6.1 and REQ-F4-21 expose `truth_probability` only for slices with "≥ 500 audited labels and ECE ≤ 0.05". The bins are unspecified, and the convention is 10 equal-width bins. A perfectly calibrated slice with 500 labels in 10 equal-mass bins of 50 shows an expected per-bin gap of √(2/π)·√(p(1−p)/50): ≈ 0.034 at p = 0.9 and 0.025 at p = 0.95. Against a 0.05 threshold that leaves ≈ 0.02 of headroom, so well-calibrated slices fail by chance. Five bins of 100 bring the noise to ≈ 0.024 / 0.017 (`34_F6` §1, re-derived here).
2. **Floors (CF-118).** `30_F2` D2/D10 states precision floors as point values: markup and identifier 0.98, wrapper 0.95, grounded LLM 0.90. `34_F6` D10.4 tests a floor f as "point ≥ f and one-sided 95% lower bound ≥ f − 2 points", with a minimum n. That n is n ≥ (1.645 / 0.02)² · f(1 − f) · deff at deff 1.4, which gives ≈ 190 / 450 / 850 eval labels at f = 0.98 / 0.95 / 0.90 (re-derived: 186 / 450 / 852).
3. **Bands (CF-119).** `31_F3` D4.3: "a band attaches when its measured precision is ≥ τ_T". `34_F6` D4.7 and D6.5 set thresholds on *fit*-partition estimates and gate on *eval*-partition estimates. Doing both on one pool lets a calibrator grade itself (RK-140; INV-103).
4. **Regret (CF-120).** `33_F5` D14 gates "p95 latency regret ≤ 1.5" from a 0.1% shadow that compares the chosen plan only with the best *rejected* alternative. That is a lower bound on true regret. True-cardinality replay gives the cost-model optimum (`34_F6` D11.4).
5. **OQ-225** asks the coordinator to:
   - adopt CF-117 and CF-118;
   - record `audit` as F6's CT-086 reason;
   - fold the 13 `f6_*` rows into B2;
   - confirm the K1/F6 split in `34_F6` D11/D12.
6. **OQ-224 (Y6 Q-G)** asks whether per-type precision and coverage estimates, with intervals, should be published in `extended` or in documentation. The note's hedge is internal only at C0. Neither Q-39 nor Q-41(f) names it, so under Q-26 drafting proceeds on the hedge and G2 rules.

## Decision

1. **The calibration test form (amends `32_F4` D6.1 and REQ-F4-21 to REQ-F6-20's form). It applies to every KE calibrator: F2 extraction calibrators, F4 truth calibrators, and `P_now` calibration hints.**
   - **Exposure condition.** A slice exposes a calibrated probability only if it has ≥ 500 **eval-partition** labels **and** one of these passes:
     - (a) ECE over **5 equal-mass bins** ≤ 0.05; or
     - (b) calibration intercept within ±0.03 **and** slope within [0.8, 1.2].
   - **Reporting.** ECE is reported raw and with its expected noise floor subtracted.
   - **Test of the test.** A simulated, perfectly calibrated slice passes ≥ 95% of the time (REQ-F6-20 acceptance).
   - **Failure.** A failing slice falls back to `truth_probability = null` with status-only confidence buckets, disclosed in telemetry (INV-8).
   - **Not decided here.** Whether a fitted calibrator is allowed under HD-9 is ruled in ADR-060. If ADR-060 rules calibrators out, every slice takes the fallback and this test is moot.
2. **Floor-test semantics (amends the floors of `30_F2` D2/D10, REQ-F2-03, and every other KE precision floor stated as a point value).**
   - **The rule.** A floor f passes only if the point estimate is ≥ f **and** the one-sided 95% lower bound is ≥ f − 0.02 (`f6_floor_tolerance`), on at least n_min eval labels (≈ 190 / 450 / 850 at f = 0.98 / 0.95 / 0.90 with deff 1.4).
   - **Top-up.** One sequential top-up that doubles n is allowed. The verdict uses the combined sample and the same bounds (`34_F6` D10.6; REQ-F6-27).
   - **What does not change.** The floor values themselves are unchanged.
   - **Ceilings keep their stated form.** The ER false-merge caps of `34_F6` D6.8 are ceilings, not floors.
3. **Fit vs eval (amends `31_F3` D4.3 and REQ-F3-07; INV-103).**
   - F3 sets band thresholds from **fit**-partition band-precision estimates. The activation gate for `policy@v` reads **eval**-partition estimates only.
   - The same split binds F2 calibrators and F4 trust anchors and calibrators: fit on fit, gate on eval (REQ-F6-11).
   - The τ values (persons 0.91, organisations 0.83, publications and places 0.75) are unchanged.
   - The partition is fixed per unit hash, so an entity sampled twice stays on one side (`34_F6` D4.7).
4. **Shadow regret is a lower bound (CF-120).**
   - The 0.1% shadow's `cost(chosen) ÷ cost(best rejected)` is named `regret_lower_bound` in CT-203 and in every consumer: F6's planner gate, K1 dashboards and K2 alarms.
   - The gate "p95 ≤ 1.5 per class slice and not > 10% worse than baseline" (REQ-F6-30) is a gate on that lower bound. Passing it does not certify that true regret is ≤ 1.5.
   - True-cardinality replay of ≈ 10⁴ logged plans/day gives the attributed estimate: statistics vs cost constants (`34_F6` D11.4).
   - CT-203's producer-owner (F5, in the `ke-boundary` cluster) carries the field rename.
5. **The OQ-225 coordinator items.**
   - **(a) `audit` reason.** `audit` is F6's reason value on CT-086 `RecrawlRequest`: ≈ 170/day, bounded by `f6_reverify_per_month` = 5,000 (REQ-F6-24). It is an additive enum value, and the enum's owner (ADR-006, one counted-reason enum) registers it. Robots outcomes come back as labels, and blocked sources are reported as a bound.
   - **(b) The K1/F6 split is confirmed.**
     - **F6 owns:** the KE metric ladder and estimands; the KE slices and gate definitions (CT-213 for KE artifact kinds); the sampler; the label store (CT-211); the estimators; the KE golden query suite (CT-216); and the KE correctness oracles (plan independence, reference evaluator, Kleene partition, removal).
     - **K1 owns:** the shared gate runner; frozen cuts and the replay harness; the release registry; end-to-end retrieval slices (CT-340 extends CT-213 to them); and the gate-record schema CT-345, which adopts CT-214.
     - **Rule for every F1–F5 activation.** The activation CAS carries a gate-record id with `PASS` or an unexpired waiver (REQ-F6-28).
   - **(c) Worksheet rows.** The 13 `f6_*` rows go to ADR-054 as DI deltas. `f6_label_hours_per_day` and `f6_label_usd_h` go through ADR-063 (label capacity as a parameter) and ADR-055 (price placeholders).
6. **Publishing quality estimates: the working default (Y6 Q-G; for G2 to ratify).**
   - Estimates stay **internal only at C0**. CT-215's consumers are K2, F3, F4 and B2. No `extended` field and no documentation table is published.
   - Any later publication is a C2 candidate with no Exa evidence either way. It must:
     - carry every INV-102 field (rung, slice, cut, design, estimator, interval, rubric);
     - publish eval-partition estimates only;
     - never publish per-entity or per-source figures.

## Consequences

- **Good.**
  - Well-calibrated slices stop failing by chance, and the test has a stated false-reject rate (≤ 5%).
  - Floors become testable statements with a fixed label budget. Lower label capacity lengthens a gate's time to verdict, never weakens it (ADR-063).
  - No calibrator, band or trust anchor is gated on the labels that fitted it.
  - Regret dashboards no longer read as certification.
- **Bad.**
  - Floors are stricter than the point reading. A slice at a point estimate of exactly f with too few labels now fails, and certification costs ≈ 190 / 450 / 850 eval labels per slice, set against ≈ 8,470 clustered labels a day (`34_F6` §1).
  - Five bins give a coarser reliability diagram than ten.
  - Keeping estimates internal forgoes a transparency feature that some users value. OQ-224 records that option.

## Alternatives considered

- **Calibration:**
  - (a) 10 equal-width bins at 500 labels. Fails calibrated slices by chance.
  - (b) 5 equal-mass bins, or a slope/intercept test (chosen).
  - (c) 2,000 labels per slice. Quadruples calibration labelling across ≈ 100 truth slices.
- **Floors:**
  - (a) the point estimate only. Passes noise.
  - (b) lower bound ≥ f. Needs ≈ 4× the labels for a 1-point tolerance.
  - (c) point ≥ f and lower bound ≥ f − 2 points (chosen).
- **Bands:**
  - one shared label pool. The gate cannot fail.
  - a temporal split. It leaks across re-sampled entities.
  - a unit-hash partition (chosen).
- **Regret:**
  - rename only. Chosen, because the replay already exists and supplies the attribution.
  - exhaustive alternative enumeration per shadow. A cost multiplier on the off-peak replica for no gate change.
- **Publication:**
  - publish at C0;
  - internal only (chosen default);
  - never publish.

## Revisit trigger

Reopen this decision if any of these happens:
- The simulated calibrated-slice pass rate falls below 95% under the 5-bin test.
- More than 10% of truth slices sit on the `truth_probability = null` fallback for 30 days.
- Label capacity (ADR-063) falls below what the active gate slices' n_min requires within their cadence (hours for daily deltas, ≤ 2 days for weekly policies).
- Replay attribution shows true regret above 2× the shadow lower bound on any class slice.
- G2 rules on Q-G differently from item 6.
- ADR-060 rules calibrators or fitted bands out of HD-9.
