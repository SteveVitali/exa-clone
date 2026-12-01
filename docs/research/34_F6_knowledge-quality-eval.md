# 34_F6 — Knowledge quality evaluation: the metric ladder, probability-sampled audits with judge strata, labels as a versioned store, paired-diff regression gates, coverage and fact currency, and planner-regret evaluation

**Stream:** F
**Ledger rows covered:** F6, with the gap G-2 amendment (planner-regret evaluation, shared with K1; Q-29 (f)). Discharges what upstream rows hand to F6: 30_F2 D2 (precision floors and coverage targets "each a REQ with an F6 acceptance"), D5 (calibrators "fit on F6's labelled sample"; model selection "by F6's per-predicate precision at equal GPU cost"), D10 (onboarding audit, precision ≥ 0.98 per mapped predicate), D12 (release gates; CT-F2-7), RK-F2-4 (sampled absence audits); 31_F3 D4 (band precision "measured on audited samples"), D8 (the incremental-vs-batch disagreement gate), D9 (policy gates), D13 (tombstone audits), D14 (CT-F3-9; "F6 defines the gates and the samples"), OQ-F3-3, CF-F3-3; 32_F4 D3 (audit labels as trust anchors; gates on `trust@v`), D6 (calibration exposure ≥ 500 labels and ECE ≤ 0.05; reliability-diagram gate), D9 (frozen-cut comparison), D11 (adversarial slice), D12 (CT-F4-8; the stratified audit sampler), OQ-F4-1; 33_F5 §7.9, D14, REQ-F5-28, OQ-F5-4, DI-F5-5 (planner gates on CT-F5-3); 29_F1 D2 and D9 (F6 owns the registry activation gate and the schema-change distribution-diff gate); DI-153 (quality and availability are separate objectives; frozen-cut comparison).
**Researched:** 2026-11-30 (fetches 2026-11-30T01:01:23Z–01:03:30Z; `date -u` at writing 2026-11-30T01:08:03Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort as dispatched)
**Depends on notes:** 30_F2 (`dep:`; §1, D2, D5, D10, D12, Open questions), 31_F3 (`dep:`; §1, D4, D8, D9, D11, D14, Open questions), 32_F4 (`dep:`; §1, D3, D5, D6, D9, D11, D12, Open questions), 33_F5 (§7.9, D1, D2, D14, Open questions), 29_F1 (D2, D9 failure modes), 14_B3 (D13 historical and bitemporal reads; RM-KA; INV-1…18), 16_C2 (CT-C2-03 reasons), Y2 (HLD v1 §4.1–§4.2, §10 B8, B15, B16), 13_B2 with `docs/design/capacity/` (KE rows), 05_A5 *(omitted from the public edition)* (KE–DI and KE–Query postings), 08_A6 via the design-inputs register (DI-140, DI-141, DI-153). The K1 note does not exist yet; the assumptions made about it are flagged in Open questions.
**Confidence overall:** **medium-high** for the mechanisms. They compose E4 evidence from three independent source families with the frozen F2–F5 semantics: evaluation-methodology papers (KG accuracy sampling, ER performance estimation, adaptive ER sampling, prediction-powered inference, atomic-fact judging, KB completeness, calibration, optimizer evaluation), OSS evaluation and testing tools read at pinned commits (an ER evaluation package, a database logic-bug tester, a data-quality library), and Exa first-party role text. **Low-medium** for the label-throughput and budget numbers: the annotator costs come from one paper's fitted cost function, and the label capacity is a hypothetical. v0 must measure both (REQ-F6-29). Exa's own evaluation internals are **unknown** beyond role text.

> **How to read this note.** Verdict · §0 scope · §1 requirements and numbers · §2 findings F1–F11 (fresh evidence) · §3 interfaces · §4 data model · §5 the evaluation plane · §6 decisions D1–D13 (the deep dives) · §7 a worked example · §8 alternatives compared · §9 failure drills · §10 evolution · §11 invariants. Provisional ids: `CT-F6-1…7`, `INV-F6-a…f`, `REQ-F6-01…30`, `OQ-F6-1…8`, `RK-F6-1…6`, `CF-F6-1…4`, `DI-F6-1…6`, `CL-F6-1…10`, `S-F6-01…15`. Labels: DOCUMENTED (E2), DISCLOSED (E1/E3, dated), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-30 (Q-20). Decisions are DECIDED (F6) for the spec's Part VII unless marked PROVISIONAL. PROPOSED values are design inputs that K1 and B2 may tune without reopening a decision. No paid calls were made (spend $0).

---

## Verdict

1. **F6 is a measurement system with a statistical contract, not a dashboard.** Every number it publishes is an *estimate*: an estimand, a frame (the KE cut and the population), a sampling design with known inclusion probabilities, an estimator, an interval and the labels behind it. A number without these is a monitor, and it can raise an alarm but never pass a gate (INV-F6-a).
2. **Quality is a ladder of units, each measured on its own.** Extraction fidelity (did the claim read the page correctly), claim truth (is the per-source value true), mention linkage and cluster correctness (ER), statement precision and calibration (truth discovery), coverage (are the entities and values there at all), currency (is the accepted value still true now), and plan correctness and regret (did the query engine return what the data supports, cheaply). They are separate because each upstream stage owns one rung, and the KE–DI posting asks for "lineage that pinpoints which source or stage broke and why" (F1).
3. **Audits are probability samples clustered by entity.** Sampling entities first and then a few statements per entity roughly halves human cost against simple random sampling, at the same margin of error. A published framework measured 1.4 h vs 3.53 h for ≈ 5% margin, with a fitted 45 s per entity identification plus 25 s per triple (F2). The entity is also ER's natural unit, so one task can audit membership and facts together.
4. **Off-the-shelf LLM judges define strata. They never stand in for labels.** The judge's verdict splits the frame into "judge says correct" and "judge says wrong" strata, and humans label both with a Neyman allocation. The estimator stays design-unbiased whatever the judge's quality, and a good judge makes it cheaper (≈ 2.7× effective sample in a worked case, §1). Judges are accurate in aggregate but imperfect per item (F8), and prediction-powered inference shows how to use them validly (F7).
5. **Regression gates label the diff, not the slice.** A deterministic re-run on a frozen cut (14_B3 D13, INV-2) makes unchanged outputs identical, so only changed outputs need labels. A release that changes 1% of a slice is gated on ≈ 10 paired labels for a 0.5-point non-inferiority bound. A blind re-audit would need hundreds. When a change touches more than ≈ 10% of a slice, the paired test costs as much as an absolute one, and the gate switches to absolute floors (D10).
6. **ER is evaluated from sampled entities with design-aware estimators.** Precision computed naively on benchmark clusters is badly biased: in one study the true precision was 52% and the naive estimate always exceeded 80% (F3). Estimators that model how clusters were sampled remove the bias. Merges, splits, bands and NIL each get their own audit stream.
7. **Coverage and currency need ground truth that the KE did not produce.** Entity coverage uses independent anchor populations, mention samples and (with caveats) capture–recapture (F9). Attribute recall uses audited entities. Fact currency uses *re-verification audits*: a fresh fetch (CT-C2-03 reason `audit`) of the authoritative source today, stratified by fact age, which also calibrates F4's `P_now`.
8. **Labels are a durable, versioned asset with a fit/eval split.** F2, F3 and F4 fit scalars on F6 labels (calibrators, Fellegi–Sunter bands, trust anchors) under G1 B15. Gating on the same labels would grade their own homework. Each sampled unit is assigned once, by hash, to a *fit* or an *eval* partition, and gates read only *eval* (INV-F6-c).
9. **Planner regret is measured three ways and correctness by oracles.** Correctness oracles are plan independence, a non-optimising reference evaluator, Kleene-partition checks of the three-valued semantics, and cardinality monotonicity. These are the database-testing family (F11). Regret is measured by shadow alternatives, true-cardinality replay (F10) and q-error. "Misses ones it should have found" is decomposed into plan, truth, coverage and grounding gaps, so a planner gate never blames the planner for a missing fact.
10. **Ownership.** F6 owns metric definitions, the slice and gate registry for the KE, the sampler, the label store, the estimators and the KE oracles. K1 hosts the shared gate runner, frozen cuts and replay harness, and the end-to-end retrieval slices. K2 alarms. F2–F5 emit telemetry and refuse activations without an F6 gate record. The cost is dominated by human labelling time: ≈ 80 annotator-hours a day (hypothetical) ≈ 8.5k entity-clustered statement labels a day. Compute and judge tokens are negligible (≤ 0.4% of agentic tokens).

---

## 0. Scope and boundaries

| Concern | Owner | F6's role |
|---|---|---|
| Metric definitions for every KE rung; slice and gate registry (KE) | **F6** | defines (D1, D2) |
| Audit sampler, sample designs, inclusion probabilities, estimators, intervals | **F6** | owns (D3) |
| Label store, rubrics, label tasks, adjudication, fit/eval partitions | **F6** | owns (D4); the review UI is shared with F3 D11 (tooling is a non-goal, meta-plan §3.7) |
| LLM judge templates, judge versions, judge strata | **F6** | owns (D5); the model runs behind the Q-30 gateway or the write pool (CT-016) |
| ER, truth, coverage and currency evaluation | **F6** | owns (D6–D9) |
| Gate definitions and verdicts for F1 registry, F2 extractors/templates/mappings/calibrators, F3 `policy@v`, F4 `trust@v`/`dep@v`/`policy@v`/`calibrator@v`, F5 planner/statistics/cost constants | **F6** (definitions, KE verdicts) | D10, D11; activation CAS refuses without a passing record (REQ-F4-09 pattern) |
| Gate runner, frozen-cut hosting, replay harness, end-to-end retrieval slices, LLM-judge calibration for retrieval | K1 | consumes F6's definitions and runs them; shared infrastructure (D12) |
| Alarms on telemetry and lanes (L8, L9, L10) | K2 | F6 supplies thresholds that are quality-derived |
| Telemetry production (CT-F2-7, CT-F3-9, CT-F4-8, CT-F5-3) | F2, F3, F4, F5 | F6 consumes |
| Recrawl execution for re-verification | C2 | F6 requests through CT-C2-03 (`audit`) |
| Removal and erasure | K3 | F6 applies INV-4 to labels and eval replays (D13) |

**Out of scope.** Training data for models (HD-9: no training). Staffing, vendor selection and UI for annotators (non-goals). Retrieval relevance evaluation for Search, Answer and Agent (K1). Document-extraction fidelity (D1) except where it feeds claims.

---

## 1. Requirements and the numbers that drive the design

**Functional requirements.**
- **R1. Precision and completeness, measured.** The KE–DI posting asks for measured precision and completeness: labelled evals for extraction and resolution, per-source coverage and correctness metrics, and lineage that locates the source or stage that broke. The KE–Query posting asks for end-to-end checks that every deployment must pass, evals that catch wrong or missing results, and a planner that "proves it chose well" (F1).
- **R2. Every quality-relevant release is gated.** These are F1 registry and schema changes, F2 extractor, template, mapping, model and calibrator changes, F3 ER policies, F4 trust, dependence, policy and calibrator versions, and F5 planner, statistics and cost-constant releases (upstream hand-offs in the header).
- **R3. Per slice and worst slice** (G1 B16). There is no weighted mean until K1 measures the demand mix.
- **R4. Valid uncertainty.** Every estimate states its interval and frame. Gates must control both false blocks and missed regressions.
- **R5. Cheap at the margin.** Human labels are the scarce resource. Labels are reused across releases while the labelled item is unchanged (incremental evaluation, F2).
- **R6. Independence of evaluation from fitting.** F2, F3 and F4 fit scalars on F6 labels (G1 B15). Evaluation must not use the labels a version was fit on.
- **R7. Freshness of facts as a measured property**, not only pipeline lag.
- **R8. Safety.** Labels carry no personal contact data (REQ-F1-23). Erasure propagates to labels (INV-4). Tenant-scoped data never enters shared audits (INV-10). Adversarial tests never publish (INV-3).
- **R9. Off-the-shelf models only** (HD-9). Judges are prompted, never trained. Estimators and calibrations are statistics (B15).

**Non-functional:** precision before recall ("a wrong or unattributable result costs more than a missing one", meta-plan §2.1). Gates must finish inside a release's normal cadence: hours for daily deltas, ≤ 2 days for weekly policies. Budget ownership (INV-6): labelling hours and judge tokens are charged to `ke_quality`.

**Numbers** (design point, Q-23; worksheet ids from `docs/design/capacity/`):

| # | Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | Claims · statements · slots | 6×10¹¹ · 3×10¹¹ · 2×10¹¹ | per-source claims · entity facts · slots | E5 | `ke_evidence_rows`, `ke_claims`; 32_F4 N1–N2 | estimates are about populations of 10¹¹; sampling is the only option |
| N2 | Canonical entities · mentions | 3×10⁹ · 1.2×10¹¹ (≈ 28 resolved per entity; hubs 10⁶+) | entities · mentions | E5 | `entities`; 31_F3 N1, N3, N5 | the entity is the sampling cluster; hubs need a second-stage cap |
| N3 | Claim emissions · lifecycle mutations | 1.36×10⁵/s · 2.7×10⁴/s | claim rows · claim versions | E5 | 30_F2 §1 | labels go stale; reuse keyed by item digest |
| N4 | Structural ER ops | 2×10⁶ mints · 2×10⁵ merges · 2×10⁴ splits per day | outcomes | E5 placeholders | 31_F3 N10 | merge and split audits are per-day streams |
| N5 | Contested · disputed slots | 10% · 1% | share of slots | E5 | 32_F4 N8 | truth audits oversample contested slots |
| N6 | Annotation cost | entity identification c₁ = 45 s; relationship validation c₂ = 25 s; 174 triples by SRS 3.53 h vs 178 triples in 24 entity clusters 1.4 h (both ≈ 5% MoE, 95%) | seconds per task · one 2019 movie KG | E4 | F2 | cluster by entity; m ≈ 5 per entity |
| N7 | Label capacity (F6 audits) | 80 annotator-hours/day (10 FTE-equivalents) | hours · audits only, separate from F3's review queue (10⁴ reviews/day) | E5 hypothetical (new) | this note; 31_F3 N17 | ≈ 8.5k clustered statement labels/day at m = 5 (§1 derived) |
| N8 | Precision floors | markup/identifier 0.98 · wrapper 0.95 · LLM 0.90 · mapped vendor fields 0.98 | claim precision per predicate slice | PROPOSED | 30_F2 D2, D10 | sample sizes per floor (D10) |
| N9 | Recall tolerance | −2 points vs previous version | extraction recall | PROPOSED | 30_F2 D12 | relative recall by pooling (D8) |
| N10 | ER thresholds | attach at P ≥ 0.91 (person) · 0.83 (org) · 0.75 (pub, place) | band precision | PROPOSED | 31_F3 D4 | band-precision audits per type |
| N11 | Truth exposure rule | ≥ 500 audited labels and ECE ≤ 0.05 per slice | labels · calibration error | PROPOSED | 32_F4 D6 | calibration audit budget; CF-F6-1 |
| N12 | Planner gates | zero exact-result diffs; p95 latency regret ≤ 1.5 per class slice; shadow fraction 0.001 | — | PROPOSED | 33_F5 D14 | adopted with refinements (D11) |
| N13 | KE queries | 3,000 mean / 7,500 peak per s | queries/s | E3-anchored E5 | `ke_qps`, `ke_qps_peak` | shadow 0.1% ≈ 3 shadow queries/s |
| N14 | Agentic LLM tokens | ≈ 8×10¹¹/day | tokens | E5 | 13_B2; 31_F3 §1 | judge tokens are a rounding error (§1 derived) |
| N15 | Literature anchors | naive ER precision on sampled clusters > 80% when the truth is 52% (F3) · adaptive importance sampling cut ER labels up to 83% (F4) · TWCS up to 60% (static) and 80% (incremental) cost reduction (F2) · LLM FActScore estimator within < 2% *aggregate* error, imperfect per item (F8) · with injected estimates, 78% (best system) to 53% of queries run < 2× slower than with true cardinalities (F10) | — | E4 | F2–F4, F8, F10 | D3, D5, D6, D11 |

**Derived here (E5).**
- **Label throughput.** Under the fitted cost function (N6), an entity-clustered task with m = 5 statements costs 45 + 5 × 25 = 170 s, i.e. 34 s per statement. Simple random sampling costs 70 s per statement. Eighty hours a day gives **≈ 8,470 clustered statement labels/day** (≈ 4,110 by SRS). Clustering has a design effect: with intra-entity correlation ≈ 0.1 and m = 5, deff ≈ 1 + (m − 1) × 0.1 = 1.4, so the effective gain is ≈ 2.06/1.4 ≈ **1.5×**. F2 measured 2.5× on one real KG.
- **Sample size for a floor.** The gate passes a slice when the point estimate is ≥ the floor *and* the one-sided 95% lower bound is ≥ floor − 2 points (D10). At an estimate equal to the floor, n ≥ 1.645² × p(1 − p)/0.02², times deff 1.4: **≈ 190 labels at 0.98, ≈ 450 at 0.95, ≈ 850 at 0.90**. A 1-point tolerance would need ≈ 4× as many (≈ 740 / 1,800 / 3,400). That is why the tolerance is 2 points.
- **Judge-stratified gain** (worked case). A slice has true precision 0.96. The judge calls 95% of items correct, with a true error rate of 1% among them, and 5% wrong, with a true error rate of 60%. Under a Neyman allocation of 1,000 labels (≈ 794 / 206), the variance of the error-rate estimate is 1.42×10⁻⁵, against 3.79×10⁻⁵ for SRS: **≈ 2.7× effective sample**. With a judge no better than chance, the stratified estimator stays unbiased and loses only the allocation gain.
- **Paired-diff gate size.** A release changes a fraction ρ of a slice's outputs. The precision change is ρ × d̄, where d̄ is the mean over the diff of (new correct − old correct) ∈ {−1, 0, 1}, with sd ≈ 0.9. Bounding the change at −0.5 points with 95% one-sided confidence for a neutral release needs n ≥ (1.645 × 0.9 × ρ/0.005)²: **≈ 9 labels at ρ = 1%, ≈ 220 at 5%, ≈ 880 at 10%, ≈ 3,500 at 20%**. Above ρ ≈ 10% the absolute-floor test on the new version is cheaper (D10).
- **ECE noise floor.** A perfectly calibrated slice with 500 labels in 10 equal-mass bins (50 each) shows an expected per-bin gap of √(2/π) × √(p(1 − p)/50): **≈ 0.034 at p = 0.9 and 0.025 at 0.95**. The 0.05 threshold therefore has ≈ 0.02 of headroom, and well-calibrated slices will fail it by chance. With 5 bins of 100, the noise is ≈ 0.024 / 0.017 (CF-F6-1).
- **Expected staleness** (to check F4's currency model). With F4's state-like change rate λ ≈ 0.3/yr, the chance that an accepted value has changed since it was last witnessed is 1 − e^(−λa): **2.4% at 30 days, 14% at 180 days, 26% at 1 year**. Re-verification audits measure the realised rate per age bucket against this.
- **Judge tokens.** Judging 10 frame items per human label is 8.5×10⁴ items/day. At ≈ 3,000 tokens each (claim, evidence spans, fresh source excerpt) that is ≈ 2.5×10⁸ tokens/day ≈ **0.03%** of N14. An aggressive 10⁶ judged items/day is ≈ 0.4%. K4 prices it.
- **Planner shadow.** 0.001 × 3,000/s ≈ 3 shadow executions/s ≈ 2.6×10⁵/day. At ≈ 1× the chosen plan's cost that is ≈ 0.1% of `cost_ke_fleet` ($556k/month) ≈ **$0.6k/month**. A nightly differential suite of 5×10³ golden queries × ≤ 16 admissible plans is ≈ 8×10⁴ executions plus the reference evaluator, on an off-peak replica.
- **Storage.** About 3×10⁶ labels/year × ≈ 2 KB (pointers and digests, not copied content) ≈ 6 GB/year. Judge verdicts ≈ 3×10⁷/year × 500 B ≈ 15 GB/year. Negligible.
- **Cost.** At a hypothetical $35 per annotator-hour, 80 h/day ≈ $2.8k/day ≈ **$85k/month ≈ 1.0%** of `cost_total_ex_llm` ($8.25M). Compute is < $5k/month. The judge tokens are priced by K4.

**New E5 assumptions proposed for `assumptions.csv`** (a B2 delta under REQ-B2-16; the worksheet is not edited here):

| Proposed id | Value | Unit | Rationale |
|---|---|---|---|
| `f6_label_hours_per_day` | 80 | annotator-hours/day | hypothetical; audits only; q_candidate 1 |
| `f6_c_entity_s` · `f6_c_fact_s` | 45 · 25 | seconds | F2's fitted cost function; re-fit in v0 |
| `f6_cluster_m` | 5 | statements per sampled entity | TWCS second stage; F2 |
| `f6_deff` | 1.4 | design effect | intra-entity correlation 0.1; measure |
| `f6_floor_tolerance` | 0.02 | precision points | D10 |
| `f6_diff_delta` | 0.005 | precision points | paired non-inferiority bound (D10) |
| `f6_diff_abs_switch` | 0.10 | changed share of a slice | above it, use absolute floors (D10) |
| `f6_gate_slices` | 350 | slices | D2 registry estimate |
| `f6_reservoir_days` | 90 | days | label freshness for baseline reservoirs (D3) |
| `f6_judge_items_per_label` | 10 | judged frame items per human label | D5 |
| `f6_er_recall_task_s` · `f6_pair_task_s` | 600 · 60 | seconds | ER recall reconstruction; pair review (D6) |
| `f6_reverify_per_month` | 5,000 | re-verification audits | D9 |
| `f6_label_usd_h` | 35 | USD per annotator-hour | hypothetical, not a market measurement |

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's KE postings name labelled evals for extraction and resolution, per-source metrics, lineage, deployment checks and plan-completeness evals

**Claim:** Both Knowledge Engine postings make measurement an explicit responsibility. The data-infrastructure posting asks for labelled evals for extraction and resolution plus per-source coverage and correctness metrics. The query posting asks for deployment checks and evals that show wrong or missed plan results, and a planner that "proves it chose well".
**Status:** VERIFIED (posting text read in the board JSON).
**Evidence class:** E3 role text
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa`. The "Software Engineer, Knowledge Engine – Data Infrastructure" posting (San Francisco `publishedAt` 2026-06-14; Zurich 2026-11-09) asks, in paraphrase, for measured precision and completeness (labelled evals for extraction and resolution, per-source coverage and correctness metrics, and lineage that "pinpoints which source or stage broke and why"), and for a graph that converges to the same state however runs interleave, fail or replay, with readers seeing only committed, consistent versions. The "Software Engineer, Knowledge Engine – Query" posting (San Francisco 2026-10-22; Zurich 2026-10-29) asks for end-to-end checks every deployment must pass, evals and metrics that show when a plan returns wrong results or misses some, and a planner that picks among graph, vector, full-text and geospatial retrieval and "proves it chose well". This re-verifies 05_A5 F1/F2 *(omitted from the public edition)*.
**Retrieved:** 2026-11-30T01:01:23Z
**Implication for the spec:** F6 must specify labelled evaluation of extraction and resolution, per-source metrics, stage attribution, deployment gates and plan-completeness evaluation. These are R1–R2.
**Outline delta:** CONFIRMS planner-regret evaluation (gap G-2) as F6 scope (Q-29 (f)).

### F2 — Entity-clustered, two-stage weighted sampling estimates KG accuracy without bias at roughly half the annotation cost, and supports incremental re-evaluation

**Claim:** Annotation cost is dominated by identifying the entity, so sampling entities with probability proportional to size and then a few triples per entity (TWCS) is unbiased and cheaper than SRS. Stratified incremental evaluation reuses earlier labels on an evolving KG.
**Status:** VERIFIED (read: abstract, §1, §3.1–§3.2, §5 TWCS, §6 incremental, §7.1–§7.2, Tables 3–6).
**Evidence class:** E4 paper
**Evidence:** Gao, Li, Xu, Sisman, Dong, Yang, "Efficient Knowledge Graph Accuracy Evaluation", arXiv:1907.09657v1 (2019-07-23; VLDB 2019), `https://arxiv.org/pdf/1907.09657`.
- The cost function is Cost(G′) = |E′| c₁ + |G′| c₂, with fitted c₁ = 45 s (entity identification) and c₂ = 25 s (relationship validation).
- On MOVIE (2.65×10⁶ triples), SRS took 174 entities / 174 triples, 3.53 h, giving 88% (MoE 4.85%). TWCS (m = 10) took 24 entities / 178 triples, 1.4 h, giving 90% (MoE 4.97%).
- The headline is "up to 60% cost reduction on static KG evaluation and up to 80% cost reduction on evolving KG evaluation, without loss of evaluation quality".
- The framework is iterative: it "stops as soon as the error of estimation is lower than user required threshold".
- Incremental evaluation uses "stratified sampling and a weighted variant of reservoir sampling".
- Against KGEval, TWCS was up to 10,000× faster in machine time and reduced annotation cost up to 80%.
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** The sampler clusters by entity (m ≈ 5, PROPOSED), stores inclusion probabilities, stops sequentially at a target margin, and reuses labels by stratifying old vs new (D3).
**Outline delta:** EXTENDS DI-153 (frozen-cut comparison) with a concrete sampling design.

### F3 — Naive ER precision from sampled clusters is severely biased; sampling-aware cluster estimators fix it, and reviewer anchoring makes estimates optimistic

**Claim:** Pairwise precision and recall computed directly on benchmark or sampled clusters can be wildly optimistic. Cluster-, record- and block-sampling representations yield nearly unbiased ratio estimators. Reviewers who start from the predicted cluster find only the most visible errors.
**Status:** VERIFIED (read: abstract, §1–§2.3, Table 3, Example 1).
**Evidence class:** E4 paper
**Evidence:** Binette, York, Hickerson, Baek, Madhavan, Jones, "Estimating the Performance of Entity Resolution Algorithms: Lessons Learned Through PatentsView.org", arXiv:2210.01230v2 (2023-04-17), `https://arxiv.org/pdf/2210.01230`.
- Example 1: the true precision is 52%, but "Precision estimates are usually very close to 100% and always higher than 80%". The naive bias is 0.467; the proposed estimator's bias is −0.001 (RMSE 0.068).
- Lemma 2: for clusters sampled with probability ∝ p_c, P = N·E[g(c,Ĉ)/p_c]/E[|c|/p_c] and R = E[f(c,Ĉ)/p_c]/E[C(|c|,2)/p_c]. Remark 2: the same holds when sampling predicted clusters.
- Estimators are ratio-of-means with a first-order bias correction and a Taylor variance.
- Hand-disambiguation sampled 100 inventors with probability ∝ patents. Its staff "used their best judgment … In cases where no errors were found, the current disambiguation was assumed to be correct. Performance estimates based on this data might therefore be slightly optimistic".
- Estimates: precision 88% (σ̂ 3.4%) and recall 95% (1.1%) for Staff 1; 87% / 96% for Staff 2.
- Class imbalance makes record-pair sampling inefficient. The paper references generalized merge distance (Maidasani et al., 2012) as one metric family.
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** ER precision and recall come from sampled entities with stored inclusion probabilities and ratio estimators. Recall audits start from sampled *mentions* and reconstruct the true entity. A blind fraction measures anchoring bias (D6).
**Outline delta:** EXTENDS 31_F3 D14 (how F6 computes band and cluster metrics).

### F4 — Adaptive importance sampling estimates ER F-measure under extreme class imbalance with up to 83% fewer labels

**Claim:** Uniform sampling of candidate pairs finds almost no matches. A sequential importance sampler with an instrumental distribution updated from labels (OASIS) converges to the true precision, recall and F-measure with far fewer labels.
**Status:** VERIFIED (read: abstract, §1).
**Evidence class:** E4 paper
**Evidence:** Marchant and Rubinstein, "In Search of an Entity Resolution OASIS: Optimal Asymptotic Sequential Importance Sampling", PVLDB 10(11), 2017; arXiv:1703.00617, `https://arxiv.org/pdf/1703.00617`. The abstract reports "labelling reductions of up to 83% without loss to estimate accuracy", and proves the estimates "converge to the true population values". The introduction notes imbalance "as high as 1 : n when matching two sources of n records", and that uniform sampling "can take thousands of samples before finding one match-labelled sample".
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** Pair-level audits within F3's score bands use importance sampling with logged weights, never uniform pairs. The simpler stratified-by-score-decile design is the v0 baseline (D6).
**Outline delta:** CONFIRMS 31_F3 OQ-F3-3 (band-precision sampling design).

### F5 — An OSS ER evaluation package implements entity-centric estimates with uncertainty, cluster metrics and error analysis

**Claim:** Entity-centric evaluation from a sample of resolved entities, with sampling weights, is packaged practice. It covers pairwise, B-cubed and cluster metric estimates with uncertainty and cluster-level error analysis.
**Status:** VERIFIED (README read at a pinned commit).
**Evidence class:** E4 OSS docs
**Evidence:** `OlivierBinette/er-evaluation` README via `https://api.github.com/repos/OlivierBinette/er-evaluation/readme`, at commit `d68c0bdcfdd73f1a727e63823c8164638c7d1096` (2023-12-03). It provides "an **entity-centric** approach to evaluation": from a sample of resolved entities it estimates performance with uncertainty (precision, recall, F1, B-cubed and cluster metrics) and supports cluster-level error analysis (paraphrased). Estimation takes sampling weights such as `"weights":"cluster_size"`.
**Retrieved:** 2026-11-30T01:02:38Z
**Implication for the spec:** The metric set (pairwise, B-cubed, cluster) and the weights-in-the-sample contract are established practice. Our label store records weights with every sample (D4, D6).
**Outline delta:** CONFIRMS F3 as practice (second family).

### F6 — Data-quality "unit tests" with metric histories and anomaly detection catch distribution shifts cheaply, but they test constraints, not truth

**Claim:** A production data-quality system declares constraints, computes metrics incrementally on growing data, and runs anomaly detection on the historical time series of those metrics. That is cheap and label-free. It detects breakage, not factual error.
**Status:** VERIFIED (read: abstract, §1, §3.1–§3.4; README).
**Evidence class:** E4 paper + OSS
**Evidence:** Schelter et al., "Automating Large-Scale Data Quality Verification", PVLDB 11(12):1781–1794, 2018, `https://www.vldb.org/pvldb/vol11/p1781-schelter.pdf`: "‘unit tests’ for data", "incremental validation of data quality on growing datasets", and "detecting anomalies in historic data quality time series". `awslabs/deequ` README (HEAD `d7f778310cad`, 2026-09-16) lists "Anomaly detection … on data quality metrics over time" and "Automatic suggestion of constraints".
**Retrieved:** 2026-11-30T01:01:43Z (paper); 2026-11-30T01:03:30Z (commit pin)
**Implication for the spec:** Unlabelled guard metrics are tier 1 of every gate: yield, null and valid-null rates, value-distribution shift, dispute and NIL rates, and component sizes. They block only beyond hard limits, and otherwise trigger labelled audits (D10).
**Outline delta:** EXTENDS 29_F1 D9 ("F6 distribution diffs on a golden set").

### F7 — Prediction-powered inference gives valid confidence intervals from many model predictions plus few gold labels

**Claim:** Imputing model predictions as labels is biased. Using only gold labels is valid but data-hungry. Rectifying the prediction-based estimate with a rectifier measured on the gold subset gives provably valid intervals that shrink as predictions improve.
**Status:** VERIFIED (read: abstract, §1 overview of the rectifier).
**Evidence class:** E4 paper
**Evidence:** Angelopoulos, Bates, Fannjiang, Jordan, Zrnic, "Prediction-Powered Inference", arXiv:2301.09633 (2023), `https://arxiv.org/pdf/2301.09633`: "provably valid confidence intervals … without making any assumptions on the machine-learning algorithm that supplies the predictions. Furthermore, more accurate predictions translate to smaller confidence intervals". The imputation approach "may be invalid because the predictions may have biases"; the rectifier Δ "captures how errors in the predictions lead to bias".
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** Judge outputs may enter estimates only through a design-unbiased route: judge-defined strata (chosen, D5) or a PPI rectifier (compared). Judge-only numbers are monitors.
**Outline delta:** EXTENDS DI-141 ("LLM judges calibrated") with the estimator contract.

### F8 — An LLM-based atomic-fact estimator tracks human factual precision within 2% in aggregate but is imperfect on individual judgments

**Claim:** Decomposing outputs into atomic facts and validating each against a knowledge source gives a fine-grained precision. A retrieval-plus-LLM estimator matches human aggregate scores within < 2% error and preserves model rankings, but its individual judgments are imperfect.
**Status:** VERIFIED (read: abstract, §4.2 metrics, discussion).
**Evidence class:** E4 paper
**Evidence:** Min et al., "FACTSCORE: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation", arXiv:2305.14251 (2023), `https://arxiv.org/pdf/2305.14251`: "an automated model that estimates FACTSCORE using retrieval and a strong language model, with less than a 2% error rate". Error rate is defined as "the difference between the ground truth and the estimated FACTSCORE" (aggregate). The paper also says the estimator "is not perfect in individual judgments". Human evaluation of 6,500 generations "would have cost $26K".
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** Judges are good for aggregates, rankings and triage, so they can stratify frames and pool recall candidates. A judge cannot certify a 0.98 floor whose error budget (2 points) equals its own aggregate error (D5).
**Outline delta:** CONFIRMS 43_H4's "K1 judge calibration on human-labelled samples" for the KE.

### F9 — KB recall cannot be read from the KB; it needs external samples, cardinality information or relative-recall notions

**Claim:** Completeness and recall in open-world KBs are estimated by statistical patterns, by cardinality assertions extracted from KBs and text, by mark–recapture-style estimators (with the caveat that the "capture" must sample the real world, not the KB), and by relaxed notions of relative recall.
**Status:** VERIFIED (read: abstract, §1, §2.3–§2.4, §3 mark-and-recapture, §6 heading).
**Evidence class:** E4 paper (survey)
**Evidence:** Razniewski, Arnaout, Ghosh, Suchanek, "Completeness, Recall, and Negation in Open-World Knowledge Bases: A Survey", arXiv:2305.05403 (2023), `https://arxiv.org/pdf/2305.05403`.
- The Petersen estimate N̂ = M/r "works only if the entities are captured from the real world, not from the sample that has already been 'captured' by the KB".
- The Good–Turing estimator for collaborative KBs is N̂ = D × (1 − f₁/n)⁻¹.
- The partial completeness assumption (PCA) "asserts that if a subject has some objects with the predicate, then no other objects are" missing, and is "frequently satisfied" empirically.
- Cardinality assertions (|σ(Kᵢ)| = n) let recall be computed against a stated count.
- §6 covers "relative recall".
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** Entity coverage is measured against anchor populations drawn independently of our pipeline. Attribute recall is measured on audited entities, using extracted cardinality statements where they exist. Extractor recall gates use relative recall over a pooled set (D8).
**Outline delta:** EXTENDS 32_F4 R5 (open world): coverage is measured, never assumed.

### F10 — Cardinality misestimation, not the cost model, dominates plan regret; injecting true cardinalities isolates it, and q-error is the right unit

**Claim:** In the JOB benchmark study, injecting each system's estimates into one engine showed most queries running slower than with true cardinalities, sometimes by > 100×. Cost-model errors were "dwarfed" by cardinality errors. The q-error (factor off) bounds plan quality.
**Status:** VERIFIED (read: abstract, §1, §3.1, §4.1).
**Evidence class:** E4 paper
**Evidence:** Leis, Gubichev, Mirchev, Boncz, Kemper, Neumann, "How Good Are Query Optimizers, Really?", PVLDB 9(3), 2015, `https://www.vldb.org/pvldb/vol9/p204-leis.pdf`.
- q-error "is the factor by which an estimate differs from the true cardinality … estimates of 10 or 1000 both have a q-error of 10". It "provides a theoretical upper bound for the plan quality if the q-errors of a query are bounded".
- The slowdown distribution against true-cardinality plans: with DBMS A's estimates, "78% of the queries are less than 2× slower"; with DBMS B's, "only 53%". The > 100× bucket holds 5.3%–25% of queries, depending on the system.
- "the influence of cost model errors is dwarfed by cardinality estimation errors".
**Retrieved:** 2026-11-30T01:01:43Z
**Implication for the spec:** Adopt 33_F5's three measurements: q-error per operator, shadow alternatives, and true-cardinality replay to split estimation regret from cost-model regret. Gate on regret per class slice (D11).
**Outline delta:** CONFIRMS 33_F5 D14 (F5 cited the same work as its F2; read fresh here).

### F11 — Database logic-bug testing uses differential and partitioning oracles that map directly onto KE plan correctness

**Claim:** Mature DBMS testing finds wrong-result bugs with test oracles that need no hand labels: a non-optimising reference execution (NoREC), Ternary Logic Partitioning (TLP), differential execution of different plans for the same query (DQP), and cardinality-restriction checks for performance bugs (CERT).
**Status:** VERIFIED (README read at a pinned commit).
**Evidence class:** E4 OSS docs
**Evidence:** `sqlancer/sqlancer` README via `https://raw.githubusercontent.com/sqlancer/sqlancer/main/README.md`, HEAD `a513c87781ed879e5aae6bc78f8b6c6056bd7a99` (2026-11-15).
- SQLancer finds "logic bugs, which are bugs that cause the DBMS to fetch an incorrect result set (e.g., by omitting a record)".
- TLP "partitions a query into three partitioning queries, whose results are composed and compared to the original query's result set".
- DQP finds logic bugs "by controlling the execution of different query plans for a given query and validating that they produce a consistent result".
- CERT "derives a more restrictive query, whose estimated cardinality should be no more than that of the original query. A violation indicates a potential performance issue".
**Retrieved:** 2026-11-30T01:03:30Z
**Implication for the spec:** The KE planner suite uses plan independence (DQP-style), a reference evaluator (NoREC-style), a **Kleene partition** oracle that matches F5's three-valued semantics exactly (yes ∪ no ∪ unknown = all, disjoint; TLP-style), and an estimate-monotonicity check (CERT-style) (D11).
**Outline delta:** EXTENDS 33_F5 §7.9 (differential checking) with partition and monotonicity oracles.

*Also attempted:* Menestrina, Whang, Garcia-Molina, "Evaluating Entity Resolution Results" (VLDB 2010) at `https://www.vldb.org/pvldb/vldb2010/papers/R18.pdf` and `http://www.vldb.org/pvldb/vldb2010/pvldb_vol3/R18.pdf`: both returned the PVLDB site's HTML "404: Not Found" page (2026-11-30T01:02Z). **INACCESSIBLE.** Generalized merge distance appears here only as referenced in F3. Expected calibration error is defined from Guo, Pleiss, Sun, Weinberger, "On Calibration of Modern Neural Networks", arXiv:1706.04599 (2017), §2, read at `https://arxiv.org/pdf/1706.04599` (2026-11-30T01:01:43Z): ECE "approximates [E|P(Ŷ = Y | P̂ = p) − p|] by partitioning predictions into M equally-spaced bins". KGEval (Ojha and Talukdar, arXiv:1610.06912, abstract read) estimates accuracy by coupling constraints and crowdsourcing chosen facts. Per F2 it has no unbiasedness or interval guarantee.

---

## 3. Interfaces (contracts consumed and produced)

**Consumed:**

| Contract | From | F6 uses it for |
|---|---|---|
| CT-F2-7 extraction telemetry | F2 | yield, grounding and drop rates, churn and L8 as guard metrics; slice keys (extractor@v, predicate, source, cluster) |
| CT-F3-9 ER telemetry; CT-F3-1 policy registry | F3 | pair completeness, band stats, NIL and pending, structural ops, flaps, id churn, incremental-vs-batch disagreement; band definitions |
| CT-F4-8 truth telemetry; CT-F4-6 explanation records | F4 | contested, disputed and flip rates, calibration bins, fact age; explanations rendered to annotators |
| CT-F5-3 plan explain records | F5 | estimates vs actuals, alternatives, re-plans, `B_exact` scope |
| RM-KA KE as-of reads (14_B3 D13; CT-067 promotion record) | F5 | frozen-cut frames and replays at `T_tx` |
| CT-C2-03 `RecrawlRequest` (reason `audit`) | C2 | fresh fetches for re-verification audits |
| CT-016 model serving / Q-30 LLM gateway | E3 / I4 | judge inference, charged to `ke_quality` (INV-6) |
| Deny set (K3) | K3 | label rendering and replays honour removal (INV-4) |

**Produced:**

| Contract | Consumers | Key semantics |
|---|---|---|
| **CT-F6-1** label record and label store | F2 (calibrators), F3 (bands, FS fitting), F4 (trust anchors, calibrators), K1, K2 | immutable; keyed by `(unit, item_digest, rubric@v)`; carries design id, π, stratum, partition (fit / eval), annotator role, sources consulted |
| **CT-F6-2** audit task feed | review UI (shared with F3 D11) | blinded tasks; audit vs review indistinguishable to the annotator; priority by deadline |
| **CT-F6-3** gate definition registry | K1 gate runner, F1–F5 release tooling | per artifact kind: slices, tiers, metrics, floors, tolerances, minimum n, stop rule, oracle set |
| **CT-F6-4** gate record | activation CAS of F1–F5 (refuse without `PASS` or a logged waiver), K2 | `{release_id, kind, from→to, frame cut, slices[{metric, estimate, CI, floor, n, verdict}], judge@v, labels used, verdict, waiver?}` |
| **CT-F6-5** quality estimates feed | K2 dashboards, F4 (exposure rule), F3 (band precision), B2 (measured shares) | per slice and period: estimate, CI, frame, design, label age |
| **CT-F6-6** KE golden query suite and reference answers | F5, K1 | queries per QC class with reference results at fixed K; known-positive sets from audited statements; grounding cases |
| **CT-F6-7** quality hints | F2 (mapping and template quarantine), F3 (split and merge review), F4 (calibration fallback), C2 (re-verification demand) | audit-derived, rate-limited, advisory (as CT-F4-9) |

---

## 4. Data model

```
slice            (slice_id, rung, key{type, predicate_family, source_class, method, band, qc_class, tier},
                  kind ∈ {gate, monitor}, min_n, floor?, tolerance?, owner, active_from)
frame            (frame_id, rung, population_def, ke_cut{T_tx, ts}, size_N, built_at, digest)
sample_design    (design_id, frame_id, strata[{stratum_id, N_h, n_h, rule}], stage1 ∈ {entity∝size, entity∝slice_count,
                  mention_uniform, pair_importance, statement_uniform}, m, seed, stop_rule{target_moe, max_n}, judge@v?)
sample_unit      (unit_id, design_id, stratum_id, π₁, π₂|₁, partition ∈ {fit, eval}  -- hash(unit key) at first draw, never reassigned)
label            (label_id, unit_id, item_ref{claim_id | statement(slot, value, rank) | mention_id+entity_id | pair | cluster | query_id},
                  item_digest, rubric@v, verdict, aux{true_value?, true_cardinality?, fragments?}, unverifiable_reason?,
                  sources_consulted[{url_key | obs_id, t_fetch}], annotator{pseudonym, role, tier}, t_label,
                  blind ∈ {blind, assisted}, adjudicates? → label_id, is_gold_anchor)
judge_verdict    (unit_id, judge_model@v, prompt@v, verdict, reason_code, t)      -- never a label
estimate         (estimate_id, slice_id, design_ids[], estimator, value, ci{lo, hi, level}, n, deff, label_age_p50, frame_ids[])
gate_definition  (kind, version, slices[], tiers[], metrics[], floors, tolerances, oracles[], stop_rule)
gate_record      (release_id, kind, from_v, to_v, frame_cut, results[], verdict ∈ {PASS, FAIL, PASS_WITH_WAIVER}, waiver{owner, reason, expiry}?)
```

**Label validity.** A label is about `item_digest`: the value, the evidence spans, the entity profile and the rubric version the annotator saw. It is valid for every frame whose item has the same digest, which is what makes incremental reuse safe (F2). An item whose digest changes makes the old label *historical*: it remains valid for the cut it was taken at, so frozen-cut replays stay reproducible. Adjudication adds a label; it never edits one (INV-1 style).

**Verdict vocabularies (rubric@v 1, PROPOSED):**
- extraction: `faithful`, `unfaithful_value`, `wrong_subject`, `wrong_qualifier_or_time`, `not_asserted`, `unverifiable`;
- claim or statement truth: `true_current`, `true_historical`, `false`, `partially_true` (precision back-off level noted), `unverifiable`, `ambiguous_entity`;
- ER membership and pair: `same`, `different`, `unclear`;
- cluster recall reconstruction: `fragments[]` (the entity ids holding the true entity's mentions) plus `missing_mentions[]`;
- currency: `still_true`, `changed(new_value, change_bound)`, `source_gone`, `unverifiable`;
- citation support: `supports`, `does_not_support`, `contradicts`.

`unverifiable` is never counted as correct. It is excluded from the precision denominator, reported as its own rate and gated (D1).

---

## 5. Design: the evaluation plane

```
   F2 CT-F2-7 ─┐  F3 CT-F3-9 ─┐  F4 CT-F4-8 ─┐  F5 CT-F5-3 ─┐        (telemetry: tier-1 guards, slice keys)
               ▼               ▼               ▼               ▼
        ┌──────────────────── F6 evaluation plane (KE) ─────────────────────────────────────────┐
        │ slice & gate registry (CT-F6-3)                                                         │
        │ frames at KE cut (RM-KA) ─▶ judge pass (strata) ─▶ sampler (TWCS / mention / pair-IS)   │
        │        │                                                     │                          │
        │        │                          audit tasks (CT-F6-2) ─▶ review UI ─▶ labels (CT-F6-1)│
        │        │                                                     │   fit │ eval partitions  │
        │        ▼                                                     ▼                          │
        │ estimators (HT / ratio / stratified; CIs) ─▶ estimates (CT-F6-5) ─▶ K2 dashboards       │
        │ re-verification: CT-C2-03 `audit` fetch ─▶ currency labels ─▶ P_now calibration (F4)    │
        │ planner oracles: plan independence · reference evaluator · Kleene partition · monotone  │
        └───────────────┬───────────────────────────────────────────┬───────────────────────────┘
                        │ gate definitions + KE verdicts             │ fit-partition labels
                        ▼                                            ▼
   K1 gate runner (frozen cuts, replay harness) ─▶ gate record CT-F6-4 ─▶ activation CAS (F1–F5) — refused without PASS
```

The plane runs four loops:
1. **Standing measurement.** Weekly per-slice estimates from reservoirs refreshed within 90 days.
2. **Release gating.** Per release, on a frozen cut, using labels on the diff.
3. **Streams for rare structural events.** Daily merge, split and mint audits, and flagged slots.
4. **Re-verification.** Monthly fact-currency and event-panel measurement.

---

## 6. Decisions

### D1 — The metric ladder: one rung per stage, each with its own unit, estimand and estimator

**Decision.**

| Rung | Unit | Estimand (per slice) | Owner of the stage | Principal estimator |
|---|---|---|---|---|
| 1. Extraction fidelity | claim (per source) | share of claims that faithfully state what the cited span says (subject, value, qualifiers, time) | F2 | TWCS over source docs (doc as cluster) |
| 2. Claim truth | claim | share of per-source claims that are true in the world (current or historical, as asserted) | F2 × source | TWCS over entities |
| 3. Linkage | mention membership | membership precision (mention belongs to its entity); NIL precision (NIL mentions that truly have no entity) | F3 | TWCS over entities ∝ size; uniform over NIL mentions |
| 4. Clusters | entity | pairwise P/R, B-cubed P/R, cluster exactness; false-merge and false-split rates of structural ops | F3 | sampled-entity ratio estimators (F3); op-stream SRS |
| 5. Statements | slot · accepted value | accepted precision; accept rate (coverage of slots); disputed-appropriateness; calibration (ECE, reliability) | F4 | TWCS over entities, stratified by status |
| 6. Coverage | entity · slot | entity recall vs anchor populations; attribute recall on audited entities; relative recall of extractors | F2–F4 jointly | D8 |
| 7. Currency | accepted current statement | share still true at evaluation time, by fact age; event-to-accept lag on event panels | F4 + C2 | D9 |
| 8. Explanations | citation | citation support precision (INV-5) | F4/H5 | SRS over cited supports |
| 9. Plans | query | exact-result correctness (zero diffs), candidate recall, latency regret, q-error | F5 | oracles and shadow (D11) |

- Precision excludes `unverifiable` from the denominator. The **unverifiable rate** is reported and gated (≤ 5% per gate slice, PROPOSED), so a stage cannot hide errors in hard-to-check slices.
- Statement precision is reported **with** the accept rate. A risk–coverage pair stops a stricter threshold from looking like an improvement (D7).
- Metrics are reported per rung. A cross-rung "KE accuracy" is published only as a derived view, never gated.

**Evidence class:** E3 (F1: "lineage that pinpoints which source or stage broke"), E4 (F2, F3, F5, F8), E5.
**Options considered:** (a) one end-to-end accuracy per entity type; (b) per-rung metrics with stage attribution (chosen); (c) per-rung metrics without the unverifiable and accept-rate companions.
**Why not the others:** (a) cannot say whether a wrong CEO came from a misread page, a false merge or a bad trust weight, which is exactly the posting's lineage requirement. (c) is gameable: abstaining or marking hard items unverifiable raises precision for free.
**Invariant:** **INV-F6-b**: every published quality number names its rung, slice, frame cut, design and estimator; INV-7 for its clocks.
**Failure mode:** **Rung confusion.** An extraction regression shows up only as a statement-precision drop weeks later, after trust has adapted. *Mitigation:* rung-1 and rung-2 slices are gated on every F2 release, so the regression is caught at its own stage, before F4 sees it.
**Implication for the spec:** REQ-F6-01…03.
**Outline delta:** EXTENDS DI-153 (per-plane quality metrics) into a rung-by-rung catalogue.

---

### D2 — Slices: a declared gate-slice registry, worst-slice gating, and monitor slices that never block

**Decision.**
1. **Slice key.** `(rung, type, predicate_family, source_class, method, band | status, tier)`; F5 slices key on `(qc_class, tier)`. Families are F1 registry groupings, roughly 8–12 per type at C0.
2. **Gate slices.** These are declared in CT-F6-3 with a floor or tolerance and a minimum n. There are ≈ 350 at C0 (PROPOSED): ≈ 200 extraction and claim slices (5 types × ≈ 8 families × ≈ 5 method classes, where they exist), ≈ 48 ER slices (4 types × 3 bands × 4 source classes), ≈ 100 truth slices, and ≈ 28 planner slices (14 classes × 2 tiers).
3. **Monitor slices** cover any other key combination: per host, per template, per dataset. They are estimated when labels exist and alarm on guard metrics, but never block a release.
4. **Worst slice** (G1 B16). A release passes only if *every* gate slice it touches passes. There is no weighted aggregate. The report also shows the worst slice's margin.
5. **Touched slices only.** A slice whose outputs are byte-identical at the frozen cut is untouched and passes with zero labels (D10, INV-F6-d).
6. **Minimum support.** A gate slice with < 10⁴ items in the frame is merged into its family's parent for gating, because the per-slice sample would exceed a meaningful share of the slice.

**Evidence class:** E5; G1 B16 (ruling).
**Options considered:** (a) one global metric per stage; (b) every key combination gated; (c) a declared registry with worst-slice gating plus monitor slices (chosen).
**Why not the others:** (a) is B16's rejected weighted mean. (b) explodes multiplicity: thousands of slices at α = 0.05 block every release by chance, and label demand is unbounded.
**Invariant:** INV-F6-b; the registry is versioned, and a gate record names the registry version it used.
**Failure mode:** **A regression hides in a monitor slice** (one CMS template family). *Mitigation:* guard metrics on monitor slices raise CT-F6-7 hints and targeted audits. A monitor slice that alarms twice in 30 days is promoted to a gate slice by registry change (reviewed).
**Implication for the spec:** REQ-F6-04, REQ-F6-05.
**Outline delta:** CONFIRMS G1 B16 for the KE.

---

### D3 — Sampling: entity-clustered, stratified, judge-stratified, sequential, with stored inclusion probabilities and incremental reuse

**Decision.**
1. **Frames** are defined at a KE cut through RM-KA (`T_tx` and `ts`, 14_B3 D13), never "the live KE". A frame records its population definition and size N.
2. **Stage 1, the unit:**
   - entities with probability ∝ the number of in-slice items (statements or claims) for rungs 2 and 5;
   - source documents ∝ the number of in-slice claims for rung 1;
   - entities ∝ resolved-mention count for rung 3;
   - mentions uniformly for ER recall and NIL;
   - pairs by importance weights for bands;
   - structural ops uniformly within stratum.
3. **Stage 2.** Take m = 5 items per sampled entity (`f6_cluster_m`), drawn uniformly without replacement. This caps hub cost, as TWCS does (F2).
4. **Strata.** Gate slice × judge verdict (D5) × recency (items created or changed in the last 30 days vs older), with a Neyman allocation using the previous period's stratum variances, and a floor of 30 per stratum.
5. **Stopping.** Draw in batches of 50 units. Stop when the target margin is met or the maximum n is reached (F2's iterative framework). Every estimate stores n, deff and the stop reason.
6. **Estimators.**
   - Horvitz–Thompson and ratio-of-means estimators with first-order bias correction and Taylor variance (F3).
   - Stratified combination across strata.
   - Wilson intervals for simple proportions; cluster-robust variance under TWCS.
   - No estimate is computed from units without a stored π (INV-F6-a).
7. **Incremental reuse** (F2's stratified incremental evaluation):
   - Labels whose `item_digest` is unchanged at the new frame are reused in the "old" stratum.
   - Only the "new or changed" stratum is sampled fresh.
   - Baseline reservoirs are refreshed so that each gate slice holds ≥ min_n labels younger than 90 days.
8. **Partition.** Each sampled unit is assigned `fit` (60%) or `eval` (40%) by `hash(unit key) mod 10`, once, and never reassigned (D4).

**Evidence class:** E4 (F2, F3, F4), E5 (allocations, partitions).
**Options considered:** (a) SRS of items; (b) KGEval-style inference-driven selection; (c) TWCS with strata, judge strata and incremental reuse (chosen); (d) fully adaptive importance sampling for every rung.
**Why not the others:**
- (a) costs ≈ 2× as much per label (§1) and needs more items for rare-error strata.
- (b) gives no unbiasedness or interval guarantee and does not scale (F2).
- (d) is the right tool for imbalanced pairs (F4) and is used there. Elsewhere its adaptivity complicates reuse and audit trails for little gain, because errors are not rare enough at item level.

**Invariant:** **INV-F6-a**: an estimate is computed only from probability-sampled units with stored inclusion probabilities, at a named frame cut.
**Failure mode:** **Frame drift.** The frame is built at cut c, but labels are collected over days while items change. *Mitigation:* the annotator sees the item *as of the frame cut* (rendered via RM-KA), and the label stores the digest it saw. A currency question is a separate rung (D9).
**Implication for the spec:** REQ-F6-06…09.
**Outline delta:** EXTENDS DI-153 with the sampling contract; RESOLVES OQ-F4-1 (sampler strata and sizes).

---

### D4 — Labels: rubrics, blinded tasks, adjudication, gold anchors, and fit/eval partitions to prevent self-grading

**Decision.**
1. **Rubric@v** is versioned per rung. A rubric change is a gate-definition change: estimates across rubric versions are not compared without a bridge study, in which 200 items are labelled under both rubrics.
2. **Tasks are entity-first.** The annotator first confirms the entity's identity from the rendered profile (c₁), then validates the m sampled items (c₂).
   - Sources consulted are logged as URLs and `obs_id`s.
   - The annotator may use the open web and our content store, but never our own `truth_status`, `truth_probability` or confidence. Those are hidden.
3. **Blind vs assisted.** By default, ER membership tasks show the predicted entity (assisted). A fixed 20% are **blind**: the annotator reconstructs identity from the mention alone. The blind-vs-assisted gap measures anchoring bias (F3's "slightly optimistic" caveat). If the gap exceeds 3 points, the estimates are reported as bounds.
4. **Agreement and adjudication.**
   - 10% of tasks are double-labelled independently.
   - Disagreements go to an adjudicator, whose label supersedes as a new label.
   - Per-rung agreement (Cohen's κ) is reported. κ < 0.6 on a rung suspends that rung's gates pending a rubric fix, because a gate on noise is worse than none.
5. **Gold anchors.** 2% of tasks are known items with adjudicated verdicts, mixed in unmarked. An annotator whose anchor accuracy drops below 90% over 50 anchors has their recent labels down-weighted to the adjudication queue.
6. **Audit vs review.**
   - F3's review queue (D11 there) produces *decisions*, which can become locks. Those decisions are labels with unknown inclusion probabilities, so they never enter estimates.
   - F6's audit tasks ride the same UI and are indistinguishable to the annotator. Their labels may *also* inform F3 locks, but only through F3's own review rules.
7. **Fit/eval partitions** (R6).
   - **Fit** labels (60%) may be exported to F2 calibrators, F3 band precision and Fellegi–Sunter checks, and F4 trust anchors and calibrators (CT-F6-1 export filtered by partition).
   - **Eval** labels (40%) are never exported for fitting and are the only labels gates read.
   - The partition is a property of the sampled unit, keyed by entity or document hash. An entity's labels therefore stay on one side even when the entity is sampled again.
8. **Immutability.** Labels are append-only. Correction is by adjudication, and erasure is by D13 deletion.

**Evidence class:** E4 (F2 annotation model; F3 reviewer anchoring), E5.
**Options considered:**
- one label pool shared by fitting and gating;
- a temporal split (fit on older labels, evaluate on newer);
- a unit-hash partition (chosen).

**Why not the others:**
- A shared pool lets F4's trust EM, anchored on audit labels (32_F4 D3), be evaluated on its own anchors. The result is optimistic accuracy and a gate that cannot fail.
- A temporal split leaks across time for the same entity: an entity labelled last month and this month sits on both sides.

**Invariant:** **INV-F6-c**: no label used to fit a version is used to gate that version; gates read only eval-partition labels.
**Failure mode:** **Partition starvation.** A small slice has too few eval labels to gate after the 60/40 split. *Mitigation:* the minimum n is computed on the eval side. The sampler oversamples to meet it, and the extra units fall randomly into fit, which F2–F4 welcome.
**Implication for the spec:** REQ-F6-10…13.
**Outline delta:** EXTENDS 32_F4 D3 and 31_F3 D4 (fitting on audit labels) with the leakage guard.

---

### D5 — LLM judges: off-the-shelf, independent of the extractor, used to stratify, triage and pool, never to certify

**Decision.**
1. **Model and access.** An off-the-shelf model (HD-9) runs behind the Q-30 gateway, charged to `ke_quality`. A different model family from F2's extractor and F3's verifier is preferred, so judge and system errors are less correlated. `judge_model@v` and `prompt@v` are pinned per gate definition.
2. **Inputs.** The claim or statement, the cited evidence spans, and a fresh excerpt of the cited source where re-verification applies. The judge never sees our confidence or status. It outputs a verdict enum from the rung's rubric, closed reason codes, and temperature 0.
3. **Uses.**
   - **Strata** (D3.4). The judge verdict defines strata, and humans label within strata. The estimator stays design-unbiased, and judge quality affects only efficiency (§1: ≈ 2.7× in the worked case).
   - **Triage.** Judge-flagged items in monitor slices raise CT-F6-7 hints (for example, many `unfaithful_value` on one template) and trigger targeted audits.
   - **Pooling for recall.** Judges propose candidate facts missed by all extractor versions on sampled documents. Humans confirm the pool, which is the relative-recall denominator (D8).
   - **PPI** (F7) is a *compared* estimator for continuous metrics (for example, fact age) where strata are awkward. It may be used only with a stated rectifier sample.
4. **Not allowed:**
   - a judge-only estimate in a gate;
   - a judge certifying a floor;
   - judge verdicts as fit labels for F2–F4 (that would be distillation through the back door, a likely HD-9 violation).
5. **Judge drift.** Every judge version is measured on the gold anchors (D4.5) and on 500 eval labels before use, giving agreement per rung and per verdict. The strata adapt automatically, because allocation uses the observed stratum variances.

**Evidence class:** E4 (F7, F8), E5.
**Options considered:**
- (a) human labels only;
- (b) judge as labeller (imputation);
- (c) judge-defined strata plus human labels (chosen), with PPI as a compared estimator;
- (d) judge with a calibration map treated as truth.

**Why not the others:**
- (a) gives up a 2–3× efficiency gain in mid-precision slices and the recall pool.
- (b) is biased by construction (F7). An aggregate error near 2% (F8) equals the whole tolerance of a 0.98 floor.
- (d) is (b) with extra steps. Calibration maps estimated on few labels inherit their variance and add model drift.

**Invariant:** INV-F6-a (judge verdicts are never labels); HD-9 (prompted only).
**Failure mode:** **A judge correlated with the extractor.** The same model family makes the same misreading, so judge-correct strata hide errors. *Mitigation:* stratified sampling still labels the "judge says correct" stratum at its Neyman share, so the error is found and the estimate stays unbiased. The cross-family preference reduces the correlation. The per-stratum error rate is itself a monitored metric.
**Implication for the spec:** REQ-F6-14, REQ-F6-15.
**Outline delta:** EXTENDS DI-141 (judge calibration) to the KE, with a stricter rule: judges stratify, humans certify.

---

### D6 — ER evaluation: sampled entities for precision, sampled mentions for recall, op streams for merges and splits, importance-sampled pairs for bands

**Decision.**
1. **Precision (rungs 3–4).** Sample entities ∝ resolved-mention count within a type slice, then m = 5 mentions. The annotator partitions the sampled mentions into true-identity groups relative to the entity.
   - This yields membership precision. It is also the B-cubed precision estimate: the share of correct co-members per mention, weighted by mention.
   - Within-sample pair counts give pairwise precision under predicted-cluster sampling (F3, Lemma 2 and Remark 2), with ratio estimators.
2. **Recall (false splits).** Sample mentions uniformly in a type slice. The annotator reconstructs the true entity's mention set by searching our alias index and the web, and records the fragments (entity ids) and the missing mentions.
   - The estimates are pairwise recall (F3, record-sampling representation), the fragmentation rate (true entities spread over ≥ 2 ids) and the expected fragments per entity.
   - Cost is ≈ 10 min a task. The budget is 300 per type per quarter.
3. **NIL precision.** Uniform sampling of mentions resolved `nil`, labelled: does a matching entity exist? It is reported with the NIL rate, because a policy that NILs more must not look more precise (31_F3 D14 failure mode).
4. **Structural op streams.**
   - Daily SRS of 200 merges, stratified by type, component size, bridge count and verifier involvement, labelled as correct or false merge.
   - Daily SRS of 50 splits.
   - At 1,400 merges a week and a 2% false-merge rate, the standard error is ≈ 0.37 points.
   - Mints are sampled weekly for duplicate creation (a mint that should have attached).
5. **Band precision** (F3 D4 thresholds).
   - Pairs are drawn within each score band by importance sampling (OASIS-style, F4). Weights are logged, the v0 baseline is stratified by score decile, and the target is ±2 points on each band at its threshold.
   - F3 consumes *fit*-partition band estimates to set thresholds. The gate reads *eval*.
   - ≈ 12 cells (4 types × 3 bands) × 600 pairs a month × 60 s ≈ 4 h/day.
6. **Blocking pair completeness.** It is measured on sampled true-match pairs from recall reconstructions (item 2). That is unbiased, unlike F3's silver positives, which F3 reports alongside with the bias stated (REQ-F3-05).
7. **Operational metrics (unlabelled guards).** Id churn per re-run, flap rate, component-size distribution, bridge counts, and incremental-vs-batch disagreement (CF-F3-3).
8. **ER gates** (per policy change, 31_F3 D9):
   - paired-diff precision on changed memberships (D10);
   - false-merge rate on a stratified sample of the diff's merges at ≤ 1.5× the baseline op-stream rate, and in absolute terms ≤ 2% for persons and ≤ 3% for others (PROPOSED);
   - NIL-rate change ≤ +2 points;
   - id churn ≤ 0.1% of entities;
   - incremental-vs-batch disagreement ≤ 0.5% of mentions (PROPOSED).

**Evidence class:** E4 (F3, F4, F5), E5.
**Options considered:** (a) labelled benchmark sets with naive metrics; (b) uniform pair sampling; (c) design-aware entity and mention sampling with op streams and importance-sampled bands (chosen).
**Why not the others:**
- (a) is the 52%-vs-> 80% bias of F3.
- (b) finds almost no matches under 1 : n imbalance (F4).

**Invariant:** INV-F6-a; INV-9 (id churn is a gated quantity, not just a monitor).
**Failure mode:** **Anchored reviewers miss false merges in hubs** (a 10⁵-mention company holding a few mentions of a namesake). *Mitigation:* the hub cap (m = 5 per sampled entity) spreads effort. The blind fraction measures the anchoring. F4's `SplitHint` (CT-F4-9) directs a targeted, non-estimating audit stream.
**Implication for the spec:** REQ-F6-16…18.
**Outline delta:** RESOLVES OQ-F3-3 (band sampling, adversarial pairs via the op streams and blind tasks, the disagreement gate, silver-positive bias correction).

---

### D7 — Truth evaluation: accepted precision with accept rate, calibration with a noise-aware test, trust-version gates and adversarial canaries in shadow

**Decision.**
1. **Strata.** Statements are sampled per family slice, stratified by status (accepted single-group, accepted multi-group, contested, disputed, unknown and withdrawn) and authority overlap. This answers 32_F4 D12.2. Contested and single-group accepted slots are oversampled.
2. **Metrics.**
   - Accepted precision (`true_current` or `true_historical`, matching the rank).
   - Accept rate (accepted ÷ slots with ≥ 1 support).
   - Disputed-appropriateness: the share of disputed slots where the truth is genuinely contested or unknowable, against those where one value is clearly right. A low value means truth is under-confident.
   - Unknown-recoverability: the share of unknown slots where an annotator finds the true value among our supports. This is the coverage cost of caution.
3. **Calibration** (32_F4 D6). Reliability diagrams per family use **5 equal-mass bins** at ≥ 500 eval labels. ECE is reported both raw and with its expected noise floor subtracted (§1). The exposure gate is ECE ≤ 0.05 in the 5-bin form, or a calibration intercept within ±0.03 and a slope within [0.8, 1.2] (CF-F6-1). The equal-width 10-bin test at 500 labels sits too close to its noise floor.
4. **Authority overlap as silver.** Slots with an authority source (a registry or a vendor of record) get automatic agreement metrics. These monitor but never gate, because authority-covered slots are easier than the rest.
5. **Version gates** for `trust@v`, `dep@v`, `policy@v` and `calibrator@v`:
   - paired-diff precision on changed accepted values (D10);
   - accept-rate change ≥ −1 point unless precision rises by ≥ 2× the loss (a declared risk–coverage trade);
   - no calibration regression;
   - flip share within F4 D9's diff gate.
   Daily trust deltas are gated on guard metrics plus the existing eval reservoir. They need no new labels unless the diff exceeds 0.1% of accepted statements.
6. **Adversarial canaries.** Synthetic campaigns are injected **only in a shadow scope on a frozen-cut replay**: n new hosts assert a planted value for a sampled slot, with realistic templates. The measure is planted-value acceptance per `trust@v`. Canaries never enter shared scope or any published read (INV-3). Gate: planted acceptance must not increase over the baseline (32_F4 D11).

**Evidence class:** E4 (F2, F8; ECE from Guo et al.), E5.
**Options considered:**
- for calibration: (a) ECE with 10 equal-width bins at 500 labels (F4 as written); (b) equal-mass bins with a noise-aware threshold or slope and intercept (chosen); (c) 2,000 labels per slice;
- for the adversarial test: live planted facts vs shadow canaries (chosen).

**Why not the others:**
- (a) fails well-calibrated slices by chance (≈ 0.025–0.034 noise against 0.05).
- (c) quadruples calibration labelling across ≈ 100 truth slices.
- Planting false facts on the public web harms third parties and pollutes other systems. It is not acceptable.

**Invariant:** INV-F6-c (calibrators fit on fit labels, gated on eval labels); INV-3 (canaries unpublished); INV-8 (a slice failing calibration falls back to `truth_probability = null`, disclosed in telemetry).
**Failure mode:** **A stricter policy looks like a win.** Precision rises from 0.95 to 0.97 because the accept rate falls 8 points. *Mitigation:* the paired accept-rate rule makes the trade explicit, and it needs a waiver if it exceeds the declared ratio.
**Implication for the spec:** REQ-F6-19…21.
**Outline delta:** REFINES 32_F4 D6 (CF-F6-1); RESOLVES OQ-F4-1 (strata, slice minimums, version gates, adversarial slice, layer-(ii) A/B via paired diffs).

---

### D8 — Coverage: anchor populations for entities, audited entities for attributes, pooled relative recall for extractors; fill rate is a monitor

**Decision.**
1. **Entity coverage** per type, with three estimators reported side by side:
   - **Anchor populations.** Sample entities from sources drawn independently of our crawl and ER pipeline, for example a public company registry, a DOI registry and a place gazetteer, each used under its licence through F2's vendor path or a sampled lookup. Measure the share that resolves to a KE entity. Each anchor is a declared, biased population ("registered companies in country X"). It is never extrapolated to "all companies".
   - **Mention samples.** Sample entity mentions from a random sample of processed documents (FC-1, pre-selection) and measure the share that link to an entity. This is web-weighted coverage: coverage of what the web talks about.
   - **Capture–recapture** between two sources that are independent *in their selection* (F9's caveat). It is reported only with an independence argument, because a correlated pair overstates coverage.
2. **Attribute recall.** On entities audited for rung 5, the annotator also lists the true values for the slice's predicates from authoritative sources. Recall = found ∩ true ÷ true. Cardinality statements (F9) set the denominator where present, for example "founded by three people". Under the PCA-like assumption, true values on audited entities are taken as complete only when an authority or a cardinality statement exists. Otherwise recall is a lower bound.
3. **Extractor recall (relative).** F2's "−2 points" gate (30_F2 D12) is measured on sampled documents as **relative recall** against a pool: the union of correct claims from the old and new versions plus judge-proposed candidates, confirmed by humans (D5.3; F9 §6 relative recall). The pool is versioned per frame.
4. **Fill rate.** The share of entities with an accepted value per predicate is a label-free monitor. It is never reported as coverage, because applicability is unknown (not every company has a CEO in our ontology's sense).
5. **Targets.** F2's coverage targets (30_F2 D2: 100% of eligible pages reach some extractor, ≥ 95% of LLM-eligible pages within the deadline) are *process coverage*, measured from CT-F2-7 without labels. F6 adds the labelled *knowledge coverage* above.

**Evidence class:** E4 (F9), E5.
**Options considered:** (a) fill rate as coverage; (b) capture–recapture alone; (c) three estimators plus audited attribute recall and pooled relative recall (chosen).
**Why not the others:**
- (a) confuses missing with not applicable, and rises when extractors hallucinate.
- (b) assumes independence that web sources rarely have. Syndication is the norm (32_F4 R2).

**Invariant:** INV-15 (open world: coverage is estimated, never inferred from absence); **INV-F6-e**: a coverage figure names its reference population.
**Failure mode:** **An anchor drifts toward us.** An anchor registry is also ingested as a vendor source, so "coverage" becomes tautological. *Mitigation:* an anchor used as a source is reported as such, and coverage is computed only for entities whose resolution did not depend on that source (by lineage, INV-5).
**Implication for the spec:** REQ-F6-22, REQ-F6-23.
**Outline delta:** EXTENDS 30_F2 D2 (process vs knowledge coverage) and OQ-F2-9 (measured shares feed B2).

---

### D9 — Freshness of facts: pipeline lag, fact currency by re-verification, event panels, and calibration of `P_now`

**Decision.**
1. **Pipeline lag** (label-free) aggregates L8 (crawl → KE-committed), L9 (ER) and L10 (truth) from CT-F2-7, CT-F3-9 and CT-F4-8 into an observation-to-accepted lag per slice. It is reported as mergeable histograms with named clocks (INV-7).
2. **Fact currency.** Each month, sample accepted current statements of state-like predicates, stratified by type × fact-age bucket (`now − held_through`: ≤ 30 d, 30–180 d, 180 d–1 yr, > 1 yr). The budget is ≈ 5,000 a month (`f6_reverify_per_month`).
   - For each, request a fresh fetch of the highest-trust cited source and of a first-party source through CT-C2-03 (reason `audit`).
   - The annotator labels `still_true`, `changed(new_value, change_bound)`, `source_gone` or `unverifiable`, from the fresh content and open-web checks.
   - Estimates are currency per bucket, plus the time-since-change distribution for changed items, bounded by witnesses.
3. **Calibrating `P_now`** (32_F4 D5). A reliability diagram of F4's projected `P_now` against re-verification outcomes, per family. A mismatch beyond ±5 points per bucket is a CT-F6-7 hint to F4: its lag and change-rate parameters are off. §1 gives the expected staleness at λ = 0.3/yr: 2.4% / 14% / 26%.
4. **Event panels.** These are declared streams of real-world change events with an independent event time: vendor feeds carrying `t_event` (funding rounds, leadership changes) and dated press releases. The metric is `t_accept − t_event` (p50, p90) for the panel's events, which is the "a fact that changes on the web reaches it in minutes" claim (E3), measured end to end. The population is named: panel events, never "all facts".
5. **Budget and safety.** Re-verification fetches (≈ 170/day) go through C2's admission, politeness and `REJECTED{robots}` handling. A robots-blocked source labels `unverifiable(source_blocked)`, which counts in the unverifiable rate, not as stale.

**Evidence class:** E3 (the KE postings' "minutes"), E5; 16_C2 CT-C2-03.
**Options considered:**
- (a) pipeline lag only;
- (b) fact age only (`now − held_through`);
- (c) lag plus currency audits plus event panels plus `P_now` calibration (chosen).

**Why not the others:**
- (a) measures how fast we process what we see, not whether we see change.
- (b) is a proxy: an old witness of a stable fact is fine, and a recent witness of a stale page is not.

**Invariant:** INV-7 (clocks named: `t_fetch`, `t_ke_commit`, `t_event`, `held_through`); INV-6 (re-verification fetches charged to `ke_quality` via `audit`).
**Failure mode:** **Re-verification samples the easy part.** First-party pages that block us are under-represented, so currency looks better than it is. *Mitigation:* `source_blocked` is reported per stratum, and the currency estimate is published with it as a bound (worst case: all blocked items stale).
**Implication for the spec:** REQ-F6-24, REQ-F6-25.
**Outline delta:** EXTENDS 32_F4 D5 and D12.4 (re-verification demand) with the measurement side.

---

### D10 — Regression gates: four tiers on a frozen cut, paired diffs for small changes, absolute floors for new or large ones, sequential top-up, waivers

**Decision.**
1. **Frozen cut.** Old and new versions are both evaluated on the same KE cut through K1's replay harness (14_B3 D13). Deterministic derivation (INV-2) makes unchanged outputs byte-identical. The diff `D = {items whose output differs}` is exact, computed per slice, with ρ_s = |D_s| ÷ |slice_s|.
2. **Tier 1, guards** (label-free, F6):
   - yield;
   - null and valid-null rates;
   - value-distribution shift per predicate (Jensen–Shannon divergence against the baseline, with a threshold per family);
   - unit and format checks;
   - dispute, NIL, flip and id-churn rates;
   - component sizes;
   - cost per claim.
   Beyond hard limits they **block**. Otherwise they route the slice to tier 2 or 3 regardless of ρ.
3. **Tier 2, paired diff** (changes to an existing version, ρ_s ≤ 10%):
   - Sample from D_s, stratified by change kind (value changed, item added, item dropped).
   - Label each sampled diff item once for both old and new outputs.
   - Estimate ΔTP and ΔFP per slice, and the resulting Δprecision and Δ(relative recall).
   - Pass if the one-sided 95% lower bound of Δprecision ≥ −0.5 point and of Δrecall ≥ −2 points (30_F2 D12).
   - The label cost scales with ρ² (§1: ≈ 9 at 1%, ≈ 220 at 5%).
4. **Tier 3, absolute floors** (new templates, mappings, predicates and models, or ρ_s > 10%). Pass if the point estimate ≥ floor and the one-sided 95% lower bound ≥ floor − 2 points, with minimum n of ≈ 190 / 450 / 850 eval labels at floors 0.98 / 0.95 / 0.90 (§1, deff included; CF-F6-2).
5. **Tier 4, calibration and special gates.** These are D7.3 calibration, D6.8 ER operational floors and D11 planner oracles.
6. **Sequential top-up.** A slice failing tier 2 or 3 at the first sample gets one top-up batch that doubles n. The verdict uses the combined sample and the same bounds. This halves chance blocks near the boundary while keeping the stated confidence for passes.
7. **Untouched slices** (ρ_s = 0) pass without labels (INV-F6-d).
8. **Gate record** (CT-F6-4) and **refusal.** The activation CAS of the artifact (`extractor@v`, `mapping@v`, `policy@v`, `trust@v`, registry version, planner release) carries the gate record id. An activation without `PASS` or an unexpired waiver is refused (as REQ-F4-09).
9. **Waivers.** A waiver needs a named owner and reason, a scope of slices and an expiry of ≤ 14 days, and it must schedule a follow-up audit. Waivers are reported weekly. A slice can be waived at most twice in 90 days.
10. **Shadow and canary.** After a pass, F2–F4 run their shadow scopes (30_F2 D12, 31_F3 D9). The first week of live production is monitored with tier-1 guards at tightened limits.

**Gate matrix:**

| Artifact (owner) | Tier 1 | Tier 2 / 3 | Tier 4 | Typical labels |
|---|---|---|---|---|
| template / wrapper / profile (F2) | yield, null, distribution, cost | 3 on new; 2 on edits | — | 0–450 |
| mapping@v (F2 vendor) | key uniqueness, null, distribution | 3 at 0.98 per mapped predicate (30_F2 D10) | — | ≈ 190 per predicate |
| extractor model (F2) | all | 3 (ρ usually > 10%) | calibrator ECE | 850+ per LLM slice |
| calibrator@v (F2, F4) | — | — | D7.3 | 0 new (eval reservoir) |
| ER policy@v (F3) | churn, NIL, flaps, sizes | 2 on changed memberships | D6.8 | 200–1,000 |
| trust@v / dep@v (F4) | flip share, disputed delta | 2 on changed accepted values | calibration; canaries | 0–500 |
| truth policy@v (F4) | flip share, mass-flip | 2 or 3 | calibration | 200–850 |
| registry or schema change (F1) | distribution diff on a golden set | 3 for new predicates | — | ≈ 190–450 |
| planner, statistics, cost constants (F5) | q-error, latency | — | D11 oracles and regret | 0 (oracles) + grounding set |

**Evidence class:** E4 (F2 incremental; F6 guards), E5; 14_B3 D13; G1 B16.
**Options considered:**
- (a) re-audit each touched slice from scratch;
- (b) paired diffs for small changes plus absolute floors otherwise (chosen);
- (c) guard metrics only;
- (d) online A/B on live traffic.

**Why not the others:**
- (a) costs 10–100× more labels for typical small releases.
- (c) cannot see factual errors (F6).
- (d) exposes users to the regression, and the KE has no click signal to measure. It is used only after the gate, as a shadow.

**Invariant:** **INV-F6-d**: gates compare versions on the same frozen cut, and an output unchanged at that cut needs no new label; INV-3 (a version becomes visible only through a gated activation); INV-12 (activation is a fenced CAS carrying the gate record).
**Failure mode:** **Non-determinism inflates the diff.** A sampling-temperature bug makes ρ = 30% for a no-op release. *Mitigation:* a no-op re-run (same version twice) must yield ρ = 0, and this is checked weekly as the determinism canary. A non-zero ρ blocks all gates for that artifact kind (INV-2).
**Implication for the spec:** REQ-F6-26…28.
**Outline delta:** EXTENDS DI-153; RESOLVES 30_F2 D12, 31_F3 D9/D14, 32_F4 D9 "F6 owns the gates".

---

### D11 — Planner regret and plan correctness (A5 G-2, shared with K1): oracles for correctness, three measurements for regret, and attribution of misses

**Decision.**
1. **Correctness oracles** run nightly and on every planner, statistics or cost-constant release. All are hard gates, at zero diffs. Each runs at a fixed K on an off-peak replica.
   - (a) **Plan independence** (DQP-style). Every admissible plan for a golden query returns the same exact result set (INV-F5-a).
   - (b) **Reference evaluator** (NoREC-style). A slow, index-free evaluator over the KE tables at K must match the chosen plan.
   - (c) **Kleene partition** (TLP-style). For a predicate p in query Q, results(Q ∧ p = yes), results(Q ∧ p = no) and results(Q ∧ p = unknown) are pairwise disjoint and their union equals results(Q) (33_F5 D2 three-valued semantics). INV-15 is checked directly: unknown never leaks into yes.
   - (d) **Removal.** Results for queries touching a suppressed source's statements match the reference evaluator with the deny set applied (INV-4).
2. **Performance oracle** (monitor, not hard gate): **cardinality monotonicity** (CERT-style). est(Q ∧ p) ≤ est(Q). Violations are filed as estimator bugs.
3. **Completeness metrics** (gates per class slice):
   - **candidate recall**: for candidate operators (ANN, sampled hops), recall against the exact reference at the same K ≥ baseline − 0.5 point;
   - **known-positive recall**: queries generated from eval-partition `true_current` statements, such as "companies whose CEO is X", must return the audited entity when the KE holds it as accepted;
   - **grounding accuracy**: on a human-judged set of natural-language questions → typed plans (33_F5 D1 grounder), exact match of predicates, filters and types ≥ baseline − 1 point, and zero cases where an unmapped phrase satisfies a typed filter (INV-20).
4. **Regret** (33_F5 §7.9):
   - **Latency regret** from the 0.1% shadow: cost(chosen) ÷ cost(best rejected). Gate: p95 ≤ 1.5 per class slice, and not worse than the baseline by > 10%. This is a lower bound on true regret, because the shadow tests only the best rejected alternative.
   - **Estimation vs cost-model regret** from offline true-cardinality replay of 10⁴ logged plans a day (F10): re-plan with injected actuals and compare. This attributes regret to statistics or to cost constants.
   - **q-error** per operator type, p50/p95/max. A p95 worse than the baseline by > 2× is a tier-1 guard.
5. **Attribution of "misses ones it should have found"** (F1). Each known-positive miss is classified through DI-140's missing-result trace as:
   - a *knowledge gap* (the fact is not in the KE: rungs 2 and 6);
   - a *truth gap* (present but unknown or disputed: rung 5);
   - a *plan gap* (a candidate operator or `B_exact` truncation dropped it);
   - a *grounding gap* (the question mapped to the wrong predicate).
   Only plan and grounding gaps count against planner gates.
6. **Split with K1.** F6 owns the KE golden suite (CT-F6-6), the oracles and the KE slices. K1 owns the shared runner, the frozen cuts, the end-to-end retrieval slices and the release registry. Planner gate records use the same CT-F6-4 shape.

**Evidence class:** E3 (F1), E4 (F10, F11), E5.
**Options considered:**
- (a) latency monitoring only;
- (b) an offline benchmark only;
- (c) 33_F5's three measurements plus differential checks;
- (d) (c) plus the Kleene-partition, removal and monotonicity oracles, known-positive recall and miss attribution (chosen).

**Why not the others:**
- (a) cannot tell a bad plan from a hard query.
- (b) misses statistics drift.
- (c) does not test three-valued semantics or removal on the plan path, and it would blame the planner for knowledge gaps.

**Invariant:** INV-F5-a (plan independence), INV-15, INV-4, INV-20.
**Failure mode:** **The reference evaluator shares the bug** (both use the same predicate-evaluation library). *Mitigation:* the reference evaluator is deliberately minimal and separately implemented: scans and nested loops over the base tables, with its own Kleene evaluation. The partition oracle needs no reference at all.
**Implication for the spec:** REQ-F6-29 (part), REQ-F6-30.
**Outline delta:** RESOLVES A5 gap G-2 and OQ-F5-4 (thresholds, shadow fraction, grounding slice); EXTENDS 33_F5 D14.

---

### D12 — Budget and ownership: label hours are the constrained resource, allocated by loop

**Decision.**

| Loop | Labels or tasks/day | Annotator-hours/day | Notes |
|---|---|---|---|
| Baseline reservoirs (rungs 1, 2, 5) | ≈ 1,600 statements | ≈ 15 | 350 slices × ≈ 400 labels per 90 days |
| Release paired diffs and floors | ≈ 2,000 | ≈ 19 | ≈ 30 releases a week; bursts borrow from reservoirs |
| ER streams (merges, splits, bands, recall) | ≈ 250 ops + 240 pairs + 13 reconstructions | ≈ 20 | D6 |
| Calibration top-up (truth slices) | ≈ 1,000 | ≈ 10 | until each exposed slice holds ≥ 500 eval labels |
| Coverage (anchors, mention samples, attribute recall) | ≈ 300 tasks | ≈ 8 | D8 |
| Currency re-verification | ≈ 170 | ≈ 4 | D9 |
| Double-labelling, adjudication, anchors | 10% + 2% | ≈ 4 | D4 |
| **Total** | | **≈ 80** | `f6_label_hours_per_day` |

- **Priority** under contention: release gates (deadline-bound) > op streams > calibration > reservoirs > coverage. Reservoir staleness beyond 120 days alarms.
- **Ownership.** F6 owns definitions, designs, labels and KE verdicts. K1 runs gates and hosts frozen cuts. K2 alarms. Charges go to `ke_quality` (INV-6). Judge tokens are reserved before dispatch through the gateway.
- **v0.** The same structure at ≈ 1/10 the hours. Small v0 slices are labelled exhaustively, so estimates are census values (D-evolution, §10).

**Evidence class:** E5 (on F2's cost function).
**Options considered:** (a) labels on demand only; (b) standing allocation by loop with priorities (chosen).
**Why not the others:** (a) starves standing measurement whenever releases cluster, and the reservoirs go stale exactly when a regression is most likely.
**Invariant:** INV-6.
**Failure mode:** **A release storm.** A model swap plus a policy change in one week needs ≈ 5k labels. *Mitigation:* the priority order holds; reservoir refresh pauses for ≤ 2 weeks (alarmed); bundled releases are discouraged, because one gate per change keeps attribution.
**Implication for the spec:** REQ-F6-29.
**Outline delta:** EXTENDS 31_F3 N17 (separates audit capacity from review capacity).

---

### D13 — Removal, privacy and tenancy for evaluation data

**Decision.**
1. **Labels store pointers and digests**, not copies of page content. Annotators see content rendered at the label's cut through the deny set, so removed content is never shown (INV-4).
2. **Source removal.** A label whose cited sources are later suppressed keeps its verdict, a fact about a past item, but its evidence pointers are hidden. Replays exclude suppressed items from both numerator and frame, and differences are classified as `removal` (14_B3 D13 replay classes).
3. **Data-subject erasure.** Labels whose unit is an erased person entity, or whose item is a claim about one, are **deleted**. Estimates are recomputed with the unit removed from the frame. Hashed do-not-resurrect keys (31_F3 D13) are not used by F6.
4. **No contact data.** Rubrics never ask annotators to record personal contact details, and `aux.true_value` refuses contact predicates (REQ-F1-23).
5. **Tenancy.** Tenant-scoped data (Websets items, tenant enrichments) is never in an F6 frame (INV-10). HD-8 write-back claims are shared, lower-trust sources and may be sampled as their own source class.
6. **Annotators** are pseudonymous in labels. Identity mapping lives in the labelling operator's system, which is out of scope.

**Evidence class:** E5; 14_B3 D13; INV-4, INV-10.
**Options considered:** copy evidence into labels for reproducibility; pointers only (chosen).
**Why not the others:** copies would be a second, unindexed content store that the removal service must also purge, which is the classic forgotten-copy failure.
**Invariant:** INV-4 on eval data; **INV-F6-f**: an F6 frame never contains tenant-scoped data.
**Failure mode:** **Erasure skews a small slice.** Deleting labels changes an estimate. *Mitigation:* the frame removes the unit too, so the estimate stays design-consistent. The change is logged as `removal`.
**Implication for the spec:** REQ-F6-13 (part).
**Outline delta:** CONFIRMS 14_B3 D13 for eval data.

---

## 7. Worked example (fictional; extends 30_F2 §7 and 32_F4 §7)

A wrapper edit for a careers-page template family changes `employee_count` extraction on host cluster H. The frozen cut is c.

1. **Diff.** The replay shows that the edit touches the slice (company, headcount family, wrapper) in 3.1% of its 2.4×10⁶ claims (ρ = 0.031). Every other slice is untouched and passes with zero labels.
2. **Tier 1.** Yield +0.4%. Distribution shift: JS divergence 0.02, under the 0.05 limit. Null rate unchanged. Cost per claim unchanged.
3. **Tier 2.** The judge pass splits the diff into "new looks right" (88%) and "new looks wrong" (12%). A Neyman allocation draws 90 entities × ≤ 5 diff items (≈ 140 items). Labels: of 120 value changes, the new value is correct and the old wrong in 71, both correct (unit normalisation) in 30, the old correct and the new wrong in 9, and neither correct in 10. Of 20 adds, 17 are correct. Weighted to the diff, Δprecision ≈ +1.4 points of the slice, with a lower bound of +0.6. Δrecall ≈ +0.5 points.
4. **Verdict.** PASS. The gate record names cut c, judge@v, 140 eval labels and the design id. F2's `mapping@v` activation CAS carries the record id.
5. **Contrast.** Had the edit been a new LLM model for all headcount extraction (ρ = 0.6), tier 3 would require ≈ 850 eval labels for the 0.90 slice. At ≈ 106 labels an hour that is ≈ 8 h of labelling, done in ≈ 1 day under D12's priority.

---

## 8. Trade-offs and alternatives

| Concern | Options (mechanism) | Chosen | Why | Switch when |
|---|---|---|---|---|
| Sampling unit | SRS of triples · entity clusters (TWCS) · inference-driven selection (KGEval) | TWCS with strata | ≈ 2× cheaper per label at equal margin; unbiased (F2) | intra-entity correlation measured > 0.3 (deff eats the gain) → smaller m |
| Use of LLM judges | none · labeller (imputation) · strata · PPI rectifier | strata (+ PPI compared) | unbiased whatever the judge; 2–3× efficiency (§1; F7) | judge agreement on anchors > 99% per rung → PPI on continuous metrics |
| ER estimates | naive benchmark metrics · uniform pairs · design-aware entity/mention sampling + IS pairs | design-aware | naive bias 0.47 (F3); pair imbalance (F4) | — |
| Gate test | fresh re-audit · paired diff · guards only · online A/B | paired diff + floors + guards | label cost ∝ ρ² on small changes | ρ > 10% → floors |
| Calibration test | ECE 10 bins @ 500 · equal-mass 5 bins / slope-intercept · 2,000 labels | equal-mass + slope/intercept | noise floor (§1) | labels ≥ 2,000 per slice exist → 10-bin ECE |
| Coverage | fill rate · capture–recapture · anchors + mention samples + attribute recall | three estimators | each biased differently; reported side by side (F9) | an independent census of a type appears → census recall |
| Planner correctness | latency watch · benchmark · differential + partition + reference + monotonicity | full oracle set | three-valued semantics and removal need their own oracles (F11) | — |
| Label tooling | bespoke · open-source annotation tools · labelling vendor | **interface only** (non-goal) | the spec fixes CT-F6-1/2, not the product | X3 rules |
| Data-quality engine | hand-written checks · a constraint/metric library with anomaly detection (Deequ-style, F6) · dataflow-native assertions | compared at X3 | tier-1 guards are a few dozen metrics per slice | — |

**Exa's disclosed approach** (labelled): DISCLOSED (E3; F1). The postings ask for labelled evals for extraction and resolution, per-source coverage and correctness metrics, stage lineage, deployment checks, and plan evals for wrong and missed results. UNKNOWN: sampling designs, label operations, thresholds, judge use and gate mechanics.

---

## 9. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| F6-F1 | rubric@v change shipped without a bridge study | estimate step change at the rubric boundary; anchor accuracy shifts | revert to the old rubric for gates; run the 200-item bridge | INV-F6-b |
| F6-F2 | fit labels leak into a gate (wrong partition filter) | gate record shows fit-partition label ids; the partition checker fails | void the gate; re-run on eval only; the activation is rolled back if passed | INV-F6-c |
| F6-F3 | judge model upgraded silently by the gateway | anchor agreement drops; stratum error rates shift | pin judge@v; re-measure; designs stay unbiased (D5) | INV-F6-a |
| F6-F4 | non-deterministic extractor makes ρ = 30% on a no-op | the weekly determinism canary shows ρ > 0 | block gates for that kind; fix seeding or caching (INV-2) | INV-F6-d |
| F6-F5 | anchored reviewers pass a hub false merge | blind-vs-assisted gap > 3 points; F4 `SplitHint` | targeted audit; F3 split; estimates reported as bounds | INV-9 |
| F6-F6 | a stricter truth policy trades 8 points of accept rate for 2 of precision | paired accept-rate rule fails | waiver with owner, or revise the policy | INV-8 |
| F6-F7 | re-verification sources robots-blocked in one country | `source_blocked` share spikes in a stratum | currency published as a bound; C2 rejects; no retry storm (CT-C2-03 dedup) | INV-6 |
| F6-F8 | planner release returns unknown rows as yes on one operator | Kleene-partition oracle overlap ≠ ∅ | release blocked; INV-15 | INV-15 |
| F6-F9 | a person is erased while 40 labels reference them | K3 erasure event | labels deleted; frames recomputed; logged `removal` | INV-4 |
| F6-F10 | release storm (≈ 5k labels needed in a week) | label queue age > SLA | priority order; reservoir refresh paused (alarmed); no gate bypass | INV-3 |

---

## 10. Evolution: v0 → design point → 10×

- **v0** (10⁴ entities, 10⁶ claims; `entities` v0 = 10⁴):
  - Gate slices are mostly small enough to label exhaustively or nearly so (census, not estimate).
  - One rubric per rung, SRS, Wilson intervals, guards plus floors.
  - The planner oracles run from day one, because they need no labels.
  - The label store and partitions exist from the first label, so v0 labels stay usable at the design point.
  - v0 measures what B2 lacks (REQ-F6-29): annotation costs c₁ and c₂, deff, judge agreement, contested and disputed shares, NIL share, merge rates and entity-primary shares.
- **Design point (C0):** everything above, with ≈ 350 gate slices, 80 h/day and TWCS with judge strata.
- **10×** (more types and predicates): slices grow roughly linearly.
  - Monitor slices use empirical-Bayes shrinkage across sibling slices for *estimation*. Gates keep per-slice design-based tests.
  - Judges take a larger triage share. OASIS-style adaptivity extends to rare-error statement strata.
  - Label hours grow sub-linearly, because paired diffs dominate release cost.
- **Deliberately not built:** a trained quality model (HD-9); a public quality score per entity (q_candidate 3); online A/B for KE releases.

---

## 11. Invariants upheld and proposed

**Upheld:** INV-2 (determinism makes diffs exact), INV-3 (activation only after a gate; canaries never published), INV-4 (removal on labels and replays), INV-5 (lineage from estimate to labels to items to observations), INV-6 (labelling hours and judge tokens charged to `ke_quality`), INV-7 (named clocks for lag and currency), INV-8 (failed calibration disclosed; waivers logged), INV-9 (id churn gated), INV-10 (no tenant data in frames), INV-12 (fenced activation CAS carries the gate record), INV-15 (coverage estimated, never inferred; the Kleene oracle), INV-20 (grounding cannot relax a typed filter), INV-F5-a (plan independence oracle).

**Proposed:**
- **INV-F6-a:** an estimate that can pass a gate is computed only from probability-sampled units with stored inclusion probabilities, at a named frame cut. Judge verdicts are never labels.
- **INV-F6-b:** every published quality number names its rung, slice, frame cut, design, estimator, interval and rubric version.
- **INV-F6-c:** no label used to fit a version (calibrator, band, trust anchor) is used to gate that version. Gates read only eval-partition labels.
- **INV-F6-d:** gates compare versions on the same frozen cut, and an output unchanged at that cut needs no new label. A no-op re-run yields an empty diff.
- **INV-F6-e:** a coverage figure names its reference population and never extrapolates beyond it.
- **INV-F6-f:** an F6 frame never contains tenant-scoped data.

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (public KE–DI job posting, 2026-06-14 / 2026-11-09; F1): "labeled evals for extraction and resolution, per-source coverage and correctness metrics, and lineage that pinpoints which source or stage broke and why".
> - **DISCLOSED** (public KE–Query job posting, 2026-10-22 / 2026-10-29; F1): "evals and metrics that show when a plan returns wrong results or misses ones it should have found"; "proves it chose well".
> - **UNKNOWN:** sampling, labelling, thresholds and gate mechanics.

---

## Open questions

**Returned as `q_candidates`:**
1. **Human labelling capacity.** Confirm that the spec sizes ≈ 80 annotator-hours a day for audits, separate from F3's review capacity, as a parameter (`f6_label_hours_per_day`), with staffing and tooling non-goals (meta-plan §3.7). *Hedge used here:* yes, as a parameter. Every gate states its label need, so a lower capacity lengthens gates rather than weakening them.
2. **HD-9 and the judge.** May F6's judges be larger off-the-shelf models behind the Q-30 gateway, above G1 B8's ≤ 1.5B write-pool cap, given that they run on ≈ 10⁵–10⁶ items a day (≤ 0.4% of agentic tokens)? Are judge-defined strata and PPI rectification statistics rather than training (B15)? *Hedge used here:* yes to both. Judge verdicts never become fit labels.
3. **Publishing quality estimates.** Should per-type precision and coverage estimates (with intervals) be exposed in the `extended` profile or documentation, as PatentsView does to inform users (F3)? *Hedge used here:* internal only at C0. This is a candidate C2 extension with no Exa evidence either way.
4. **(Coordinator)**
   - Adopt CF-F6-1 (calibration test form in 32_F4 D6) and CF-F6-2 (floor-test semantics for 30_F2 D2/D10).
   - Record `audit` as F6's CT-C2-03 reason.
   - Fold the 13 proposed `f6_*` rows into B2.
   - Confirm the K1/F6 split in D11/D12.

**For plane rows (not §Q):**
- **OQ-F6-1 (K1):** the shared gate runner, frozen-cut hosting and replay classes; adopt CT-F6-3/4 shapes for retrieval gates too.
- **OQ-F6-2 (F2):** emit per-item diff keys in CT-F2-7 shadow runs (value changed / added / dropped) so tier 2 can stratify; confirm calibrators accept a fit-partition label export.
- **OQ-F6-3 (F3):** consume eval-only band estimates for gating and fit-only for thresholds; expose the blind-task hook in the review UI; confirm the D6.8 operational floors.
- **OQ-F6-4 (F4):** adopt the 5-bin / slope–intercept calibration test (CF-F6-1); consume `P_now` calibration hints (D9.3); confirm shadow-scope canary injection on replays.
- **OQ-F6-5 (F5):** implement the index-free reference evaluator and the Kleene-partition rewrite; expose admissible-plan enumeration for golden queries; known-positive query templates.
- **OQ-F6-6 (C2):** admit `audit` re-verification requests (≈ 170/day) with per-class ceilings and robots outcomes returned as labels.
- **OQ-F6-7 (K3):** erasure events must reach the label store; deletion within RM2.
- **OQ-F6-8 (X3):** compare data-quality engines for tier-1 guards and annotation tooling against CT-F6-1/2.

---

## Spec requirements emitted

1. **REQ-F6-01 (MUST)** Quality is reported per rung (D1 table) with rung-specific units. No gate uses a cross-rung aggregate. *Acceptance:* the CT-F6-5 schema has a required `rung`, and gate definitions reject aggregate metrics.
2. **REQ-F6-02 (MUST)** Precision excludes `unverifiable` from the denominator and reports the unverifiable rate, which is gated (≤ 5% per gate slice, PROPOSED). *Acceptance:* a slice with 10% unverifiable fails its gate.
3. **REQ-F6-03 (MUST)** Statement precision is always reported and gated together with the accept rate. *Acceptance:* a truth gate record without an accept-rate result is invalid.
4. **REQ-F6-04 (MUST)** Gate slices are declared in a versioned registry (CT-F6-3), and every touched gate slice must pass (worst slice; G1 B16). *Acceptance:* a release failing one slice is refused even if the aggregate improves.
5. **REQ-F6-05 (SHOULD)** A monitor slice that alarms twice in 30 days is proposed for promotion to a gate slice. *Acceptance:* a registry change log entry.
6. **REQ-F6-06 (MUST)** Every estimate is computed at a named KE frame cut (RM-KA) from probability-sampled units with stored inclusion probabilities (INV-F6-a). *Acceptance:* the estimator refuses a unit without π.
7. **REQ-F6-07 (MUST)** Statement and claim audits use entity-clustered two-stage sampling with m ≤ 5 per entity (PROPOSED), with stratification by slice, judge verdict and recency. *Acceptance:* sample-design records show stage-1 weights and m.
8. **REQ-F6-08 (SHOULD)** Sampling is sequential in batches with a declared stop rule (target margin, max n). *Acceptance:* estimate records carry the stop reason.
9. **REQ-F6-09 (MUST)** Labels are reused across frames while the item digest is unchanged, and baseline reservoirs keep ≥ min_n eval labels younger than 90 days per gate slice. *Acceptance:* the reservoir-age alarm at 120 days.
10. **REQ-F6-10 (MUST)** Labels are immutable and keyed by `(unit, item_digest, rubric@v)`. Adjudication appends. *Acceptance:* an update API does not exist; adjudication creates a new label id.
11. **REQ-F6-11 (MUST)** Each sampled unit is assigned once to `fit` or `eval` by hash. Gates read only `eval`, and exports for fitting contain only `fit` (INV-F6-c). *Acceptance:* the partition checker on every gate record and export.
12. **REQ-F6-12 (MUST)** 10% double-labelling, 2% hidden gold anchors and a 20% blind fraction for ER membership. A rung with κ < 0.6 suspends its gates. *Acceptance:* the agreement report per rung per week.
13. **REQ-F6-13 (MUST)** Labels hold pointers and digests, not copied content. Removal hides evidence, and data-subject erasure deletes the labels and removes the unit from frames. *Acceptance:* an erasure test shows zero labels referencing the erased entity within RM2.
14. **REQ-F6-14 (MUST)** Judge verdicts never enter an estimate except through judge-defined strata or a declared PPI rectifier, and never become fit labels. *Acceptance:* the estimator accepts judge input only as a stratum key or with a rectifier sample id.
15. **REQ-F6-15 (MUST)** `judge_model@v` and `prompt@v` are pinned per gate definition and measured on gold anchors and 500 eval labels before use. *Acceptance:* the gate runner refuses an unmeasured judge version.
16. **REQ-F6-16 (MUST)** ER precision and recall are estimated from sampled entities (∝ size) and sampled mentions with design-aware ratio estimators. Naive benchmark metrics are never reported as estimates. *Acceptance:* the estimator unit tests reproduce the F3 bias example.
17. **REQ-F6-17 (MUST)** Daily op-stream audits sample ≥ 200 merges and ≥ 50 splits, stratified by type, component size, bridge count and verifier involvement. *Acceptance:* the weekly false-merge estimate with its interval.
18. **REQ-F6-18 (MUST)** ER policy gates include paired-diff membership precision, false-merge rate on the diff, NIL-rate change, id churn and incremental-vs-batch disagreement (D6.8). *Acceptance:* the F3 policy activation carries all five results.
19. **REQ-F6-19 (MUST)** Truth audits stratify by status and authority overlap and oversample contested and single-group accepted slots. *Acceptance:* the design record shows the strata.
20. **REQ-F6-20 (MUST)** Calibration exposure uses equal-mass 5-bin ECE ≤ 0.05, or intercept ±0.03 and slope [0.8, 1.2], on ≥ 500 eval labels per slice (CF-F6-1). *Acceptance:* a perfectly calibrated simulated slice passes ≥ 95% of the time.
21. **REQ-F6-21 (MUST)** Adversarial canaries run only in shadow scope on frozen-cut replays, and planted-value acceptance must not rise across `trust@v`. *Acceptance:* no canary claim appears in any shared-scope read; the gate record shows the rate.
22. **REQ-F6-22 (MUST)** Entity coverage is reported per type against named anchor populations and mention samples. Capture–recapture is reported only with an independence statement. *Acceptance:* coverage records carry `reference_population`.
23. **REQ-F6-23 (SHOULD)** Extractor recall gates use relative recall over a human-confirmed pool of old ∪ new ∪ judge-proposed claims. *Acceptance:* the pool id in the gate record.
24. **REQ-F6-24 (MUST)** Monthly re-verification audits of accepted current statements, stratified by type × fact age, via CT-C2-03 `audit`. Blocked sources are reported as a bound. *Acceptance:* the currency report per bucket with `source_blocked` share.
25. **REQ-F6-25 (SHOULD)** Event panels measure `t_accept − t_event` (p50, p90) per type, and `P_now` is calibrated against re-verification outcomes. *Acceptance:* the panel report; CT-F6-7 hints to F4 when a bucket is off by > 5 points.
26. **REQ-F6-26 (MUST)** Release gates evaluate old and new versions on the same frozen cut. Untouched slices pass with no labels, and a weekly no-op re-run must produce an empty diff. *Acceptance:* the determinism canary.
27. **REQ-F6-27 (MUST)** Tier-2 paired-diff gates (ρ ≤ 10%) require the one-sided 95% lower bound of Δprecision ≥ −0.5 point and of Δrecall ≥ −2 points. Tier-3 floors require point ≥ floor and lower bound ≥ floor − 2 points with the minimum n of §1. One sequential top-up is allowed. *Acceptance:* gate records show tier, n, bounds and the top-up.
28. **REQ-F6-28 (MUST)** Every F1–F5 activation CAS carries a CT-F6-4 gate record id, and activation without PASS or an unexpired waiver is refused. Waivers have an owner, a scope and an expiry of ≤ 14 days. *Acceptance:* a forced activation without a record fails.
29. **REQ-F6-29 (MUST)** v0 measures and reports the inputs B2 lacks: annotation costs c₁ and c₂, deff, judge agreement, contested and disputed shares, NIL share, merge rates and entity-primary shares. Label hours are budgeted by loop (D12). *Acceptance:* the v0 measurement report folds into `assumptions.csv`.
30. **REQ-F6-30 (MUST)** Planner, statistics and cost-constant releases pass the D11 oracles (plan independence, reference evaluator, Kleene partition, removal) at zero diffs, p95 latency regret ≤ 1.5 per class slice and not > 10% worse than baseline, candidate recall ≥ baseline − 0.5 point, and grounding accuracy ≥ baseline − 1 point with zero typed-filter relaxations. Misses are attributed to knowledge, truth, plan or grounding gaps. *Acceptance:* the planner gate record.

---

## Register deltas

**Sources** (title · kind · domain · E-class · published · retrieved · URL · status):
- S-F6-01 · Exa job board (KE–Data Infrastructure SF/Zurich; KE–Query SF/Zurich) · role postings JSON · api.ashbyhq.com · E3 · 2026-06-14 / 2026-11-09 / 2026-10-22 / 2026-10-29 · 2026-11-30T01:01:23Z · https://api.ashbyhq.com/posting-api/job-board/exa · read
- S-F6-02 · Gao et al., Efficient Knowledge Graph Accuracy Evaluation (VLDB 2019) · paper · arxiv.org · E4 · 2019-07-23 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/1907.09657 · read
- S-F6-03 · Ojha & Talukdar, KGEval · paper · arxiv.org · E4 · 2016 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/1610.06912 · abstract read
- S-F6-04 · Binette et al., Estimating the Performance of ER Algorithms: PatentsView · paper · arxiv.org · E4 · 2023-04-17 (v2) · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/2210.01230 · read
- S-F6-05 · er-evaluation README @ d68c0bd · OSS docs · github.com · E4 · 2023-12-03 · 2026-11-30T01:02:38Z · https://api.github.com/repos/OlivierBinette/er-evaluation/readme · read
- S-F6-06 · Marchant & Rubinstein, OASIS (PVLDB 10(11)) · paper · arxiv.org · E4 · 2017 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/1703.00617 · read (abstract, §1)
- S-F6-07 · Angelopoulos et al., Prediction-Powered Inference · paper · arxiv.org · E4 · 2023 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/2301.09633 · read (abstract, §1)
- S-F6-08 · Min et al., FActScore · paper · arxiv.org · E4 · 2023 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/2305.14251 · read
- S-F6-09 · Razniewski et al., Completeness, Recall, and Negation in Open-World KBs: A Survey · paper · arxiv.org · E4 · 2023 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/2305.05403 · read (§1–§3, §6 heading)
- S-F6-10 · Guo et al., On Calibration of Modern Neural Networks · paper · arxiv.org · E4 · 2017 · 2026-11-30T01:01:43Z · https://arxiv.org/pdf/1706.04599 · read (§2)
- S-F6-11 · Leis et al., How Good Are Query Optimizers, Really? (PVLDB 9(3)) · paper · vldb.org · E4 · 2015 · 2026-11-30T01:01:43Z · https://www.vldb.org/pvldb/vol9/p204-leis.pdf · read
- S-F6-12 · Schelter et al., Automating Large-Scale Data Quality Verification (PVLDB 11(12)) · paper · vldb.org · E4 · 2018 · 2026-11-30T01:01:43Z · https://www.vldb.org/pvldb/vol11/p1781-schelter.pdf · read
- S-F6-13 · awslabs/deequ README (HEAD d7f778310cad) · OSS docs · github.com · E4 · 2026-09-16 · 2026-11-30T01:03:30Z · https://raw.githubusercontent.com/awslabs/deequ/master/README.md · read
- S-F6-14 · sqlancer/sqlancer README @ a513c87 · OSS docs · github.com · E4 · 2026-11-15 · 2026-11-30T01:03:30Z · https://raw.githubusercontent.com/sqlancer/sqlancer/main/README.md · read
- S-F6-15 · Menestrina et al., Evaluating Entity Resolution Results (VLDB 2010) · paper · vldb.org · E4 · 2010 · 2026-11-30T01:02Z · https://www.vldb.org/pvldb/vldb2010/papers/R18.pdf (and pvldb_vol3/R18.pdf) · INACCESSIBLE (site 404 page)

**Claims:**
- CL-F6-1 · KE–DI posting: "labeled evals for extraction and resolution, per-source coverage and correctness metrics, and lineage that pinpoints which source or stage broke and why" · E3 · KE evaluation · 2026-06-14 / 2026-11-09 · VERIFIED · S-F6-01
- CL-F6-2 · KE–Query posting: "evals and metrics that show when a plan returns wrong results or misses ones it should have found"; "proves it chose well" · E3 · planner · 2026-10-22 / 2026-10-29 · VERIFIED · S-F6-01
- CL-F6-3 · TWCS: 1.4 h vs 3.53 h at ≈ 5% MoE; c₁ = 45 s, c₂ = 25 s; up to 60% / 80% cost reduction (static / incremental) · E4 · KG audit · 2019 · VERIFIED · S-F6-02
- CL-F6-4 · naive ER precision on sampled clusters > 80% vs true 52% (bias 0.467); design-aware estimator bias −0.001 · E4 · ER eval · 2023 · VERIFIED · S-F6-04
- CL-F6-5 · OASIS reduces ER labelling up to 83% with consistent F-measure estimates · E4 · ER eval · 2017 · VERIFIED · S-F6-06
- CL-F6-6 · PPI gives valid CIs from predictions + gold labels; imputation alone may be invalid · E4 · estimation · 2023 · VERIFIED · S-F6-07
- CL-F6-7 · FActScore's LLM estimator has < 2% aggregate error, imperfect per item · E4 · judging · 2023 · VERIFIED · S-F6-08
- CL-F6-8 · mark-recapture applies only when captures sample the real world, not the KB; PCA frequently holds · E4 · coverage · 2023 · VERIFIED · S-F6-09
- CL-F6-9 · cardinality errors dominate cost-model errors; 78% / 53% of queries < 2× slower than true-cardinality plans (best / worst of two systems) · E4 · planner · 2015 · VERIFIED · S-F6-11
- CL-F6-10 · TLP, DQP, NoREC and CERT oracles find logic and performance bugs without hand labels · E4 · planner testing · 2026-11-15 (README) · VERIFIED · S-F6-14

**Glossary:**
- *Rung*: one evaluated stage of the KE quality ladder (D1).
- *TWCS*: two-stage weighted cluster sampling (entities ∝ size, then m items).
- *Frame*: the population at a KE cut from which a sample is drawn.
- *Judge strata*: strata defined by an LLM judge's verdict; humans label within them.
- *Paired diff*: labels on items whose output differs between versions at a frozen cut.
- *ρ (diff fraction)*: changed share of a slice.
- *Fit / eval partition*: hash split of sampled units; fit labels may train scalars, and only eval labels gate.
- *Relative recall*: recall against a pooled set of known-correct items.
- *Fact currency*: the share of accepted current statements still true at evaluation time.
- *Event panel*: a declared stream of real-world changes with independent event times.
- *Kleene partition oracle*: yes/no/unknown results must be disjoint and union to the unfiltered result.
- *Known-positive recall*: planner recall on queries built from audited true statements.

**Contracts:**
- CT-F6-1 label record and store · F6 → F2, F3, F4, K1, K2 · immutable; `(unit, item_digest, rubric@v)`; π, stratum, partition · new
- CT-F6-2 audit task feed · F6 → review UI (shared with F3 D11) · blinded, deadline-prioritised · new
- CT-F6-3 gate definition registry · F6 → K1 runner, F1–F5 release tooling · slices, tiers, floors, tolerances, min n, oracles · new
- CT-F6-4 gate record · F6/K1 → F1–F5 activation CAS, K2 · verdict per slice with bounds; waiver · new
- CT-F6-5 quality estimates feed · F6 → K2, F3, F4, B2 · estimate, CI, frame, design, label age · new
- CT-F6-6 KE golden query suite and reference answers · F6 → F5, K1 · per QC class; known positives; grounding set · new
- CT-F6-7 quality hints · F6 → F2, F3, F4, C2 · advisory, rate-limited · new
- CT-C2-03 · consumer F6 added with reason `audit` (≈ 170/day) · changed (consumer)

**Invariants:**
- INV-F6-a (probability samples with stored π; judges are not labels) · proposed
- INV-F6-b (every quality number names rung, slice, cut, design, estimator, interval, rubric) · proposed
- INV-F6-c (fit/eval separation) · proposed
- INV-F6-d (frozen-cut comparison; unchanged outputs need no labels; no-op ⇒ empty diff) · proposed; refines INV-2/INV-3 for gates
- INV-F6-e (coverage names its reference population) · proposed; refines INV-15
- INV-F6-f (no tenant data in frames) · proposed; refines INV-10
- INV-3, INV-4, INV-15 · confirmed for evaluation data and planner oracles

**Conflicts:**
- **CF-F6-1** · 32_F4 D6 / REQ-F4: "ECE ≤ 0.05 on ≥ 500 labels" (bins unspecified, conventionally 10 equal-width) · vs F6 §1: a perfectly calibrated slice shows ≈ 0.025–0.034 binning noise at 500 labels in 10 bins · recommended: equal-mass 5 bins, or slope [0.8, 1.2] and intercept ±0.03, on ≥ 500 eval labels (REQ-F6-20).
- **CF-F6-2** · 30_F2 D2/D10 precision floors stated as point values · vs F6 D10: floors are tested as point ≥ floor and one-sided 95% lower bound ≥ floor − 2 points with minimum n (≈ 190 / 450 / 850) · recommended: adopt as the floor semantics (REQ-F6-27).
- **CF-F6-3** · 31_F3 D4 "a band attaches when its measured precision is ≥ τ_T" · vs F6 D4/D6: thresholds are set on fit-partition estimates and gated on eval-partition estimates · recommended: adopt; no change to τ values.
- **CF-F6-4** · 33_F5 D14 shadow regret "cost(chosen)/cost(best)" · vs F6 D11: the shadow compares against the best *rejected* alternative only, a lower bound; true-cardinality replay gives the cost-model optimum · recommended: label shadow regret as a lower bound in CT-F5-3 consumers.

**Open questions:** OQ-F6-1…OQ-F6-8 as listed under §Open questions (owners K1, F2, F3, F4, F5, C2, K3, X3).

**Risks:**
- RK-F6-1 · label capacity below 80 h/day lengthens gates and stales reservoirs · mitigation: priority order, paired diffs, judge strata · owner F6
- RK-F6-2 · judge and extractor errors correlate, so the "looks right" stratum hides errors · mitigation: Neyman share still labelled; cross-family judge · owner F6
- RK-F6-3 · reviewer anchoring makes ER precision optimistic · mitigation: 20% blind tasks; report bounds · owner F6
- RK-F6-4 · fit/eval leakage through re-sampled entities · mitigation: partition fixed per unit hash · owner F6
- RK-F6-5 · anchor populations ingested as sources make coverage tautological · mitigation: lineage-based exclusion · owner F6
- RK-F6-6 · non-determinism inflates diffs and blocks gates · mitigation: weekly determinism canary · owner F6/E2

**Design inputs:**
- DI-F6-1 · F2 emits per-item diff kinds in shadow runs; calibrators take fit-only exports → F2
- DI-F6-2 · F3 consumes fit-only band estimates; blind-task hook; D6.8 floors → F3
- DI-F6-3 · F4 adopts the CF-F6-1 calibration test, `P_now` calibration hints and shadow canaries → F4
- DI-F6-4 · F5 builds the reference evaluator, Kleene-partition rewrite and admissible-plan enumeration → F5
- DI-F6-5 · K1 hosts the gate runner and frozen cuts with CT-F6-3/4 shapes → K1
- DI-F6-6 · B2 folds the 13 `f6_*` assumption rows; v0 measures them → B2
