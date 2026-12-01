# 52_K1 — Evaluation science: judged slices, calibrated LLM judges, frozen-frame replays, diff-first paired gates and the release-gate plane for models, indexes and routing

**Stream:** K
**Ledger rows covered:** K1. The ledger row has no `+` amendment. The gap G-2 amendment on F6 (planner-regret evaluation, "shared with K1") is discharged jointly with `34_F6` D11. This note also discharges the requirements that upstream notes placed on K1 while it had no note: `12_B4` REQ-B4-10/12 and the slice table; `40_H1` REQ-H1-02/14/17 and D10; `42_H3` REQ-H3-21; `43_H4` D14 and REQ-H4-18/19/21; `44_H5` REQ-H5-08/11/13/15; `36_G2` CT-G2-04, D11 and REQ-G2-09; `37_G3` CT-G3-05 and REQ-G3-30; `35_G1` REQ-G1-07/13/16/21/22; `39_G5` REQ-G5-22; `21_D1` §8 and REQ-D1-19; `19_C5` REQ-C5-16/23; `16_C2` REQ-C2-18; `23_D3` D14; `28_E5` REQ-E5-06; `26_E3` REQ-E3-23/24; `46_I1` REQ-I1-06/20/25/27; `47_I2` REQ-I2-25…27; `48_I3` REQ-I3-07/18; `49_I5` §6.8 and REQ-I5-20; `45_I4` CT-I4-6; `09_A8` REQ-A8-17…19; `04_A4` REQ-A4-08; `14_B3` D13 and REQ-B3-35; and `34_F6` OQ-F6-1.
**Researched:** 2026-11-30 (fetches 2026-11-30T04:05:34Z–04:09:30Z; `date -u` at writing 2026-11-30T04:09:30Z)
**Author:** claude-opus-5-5 (W3 row worker, common brief v3, ROW brief; effort as dispatched)
**Depends on notes:** 12_B4 (taxonomy, routing, slice table, REQs), 34_F6 (label store, judge strata, paired-diff gates, planner regret), 21_D1 (§8 extraction evaluation, NC-1…NC-5), syntheses Y2 (HLD v1 §4, §10), Y7 (indexing contracts and risks), Y8 (serving contracts, X-5, X-14), Y9 (agentic contracts and risks), Y6 via 34_F6. Sections extracted from: 35_G1, 36_G2, 37_G3, 39_G5, 40_H1, 43_H4, 44_H5, 47_I2, 49_I5, 45_I4, 14_B3 (D13), 09_A8 (F17–F19), 04_A4 (F13, F14), the capacity worksheet (`docs/design/capacity/`) and the registers (contracts, open questions, risks, invariants, design inputs). Plane notes 38_G4, 41_H2, 42_H3, 46_I1 and 48_I3 were read through their REQ lines and the Y7/Y8/Y9 contract tables only.
**Confidence overall:** **medium-high** for the mechanisms: they compose E4 evaluation-methodology papers (LLM relevance judging, its limits, judge biases, prediction-powered inference, pooling bias, fixed-corpus agent evaluation, offline replay), OSS evaluation code (an IR evaluation library, Exa's public harness) and Exa first-party disclosures, all fetched in this row or in `09_A8`/`04_A4`. **Low-medium** for the budget numbers (label hours, release counts, per-slice variances). They are hypothetical inputs that v0 must measure (D14). Exa's internal gating is **unknown**. Only its public evaluation methodology is disclosed.

> **How to read this note.** Verdict · §1 requirements and numbers · §2 findings F1–F13 · §3 interfaces · §4 data model · §5 the plane · §6 decisions D1–D15 · §7 worked example · §8 alternatives · §9 failure drills · §10 evolution · §11 invariants · reference product · closing sections. Provisional ids: `CT-K1-1…11`, `INV-K1-a…g`, `REQ-K1-01…34`, `OQ-K1-1…9`, `RK-K1-1…7`, `DI-K1-1…6`. Labels: DOCUMENTED (E2), DISCLOSED (E1, dated), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-29 (Q-20). Decisions are PROPOSED (E5) inside the frozen HLD v1 frame. PROPOSED values are design inputs that v0 measurement may tune without reopening a decision. No paid calls were made (spend $0).

---

## Verdict

1. **K1 is a release-gate plane, not a leaderboard.** Its product is a **gate record** that an artifact's activation CAS must carry (INV-3, INV-12). The record shows whether a new router release, model set, embedding space, codebook, analyzer, extractor, selection policy, effort profile or model-class routing policy is non-inferior to its predecessor on **every gated slice and the worst slice** (REQ-B4-12; G1 B16). A number that does not name its slice, frame, label source, estimator and interval is a monitor. It can raise an alarm but never pass a gate (INV-K1-c, generalising `34_F6` INV-F6-b).
2. **One plane with F6, split by domain.** F6 owns the KE metric ladder and KE gate definitions. K1 owns the retrieval, extraction, highlight, answer and agent definitions, and also the **shared machinery**: gate runner, frozen frames, replay harness, judge registry and statistics library. Both use the same label store (CT-211), gate registry shape (CT-213) and gate record (CT-214) (OQ-F6-1 resolved; D1).
3. **Gates are matched to the kind of change.** A 60-second data release is never slice-gated: `39_G5` says a slice suite cannot run every 60 s. It passes the manifest checker and is watched by online canaries. A runtime or kernel change gets a label-free **numerical certificate**. A scalar-policy change (fusion weights, thresholds, exemplars) gets a **diff-first paired gate** on judge labels. A new model, space or structure gets the **full slice suite plus human-labelled diffs**. Agentic changes are gated on the **cost–quality point per effort** (D2).
4. **Frames are frozen, so only the diff needs labels.** Old and new are replayed on the same frame: a retained production release on G5's pin pool (open-index mode), or a 10⁷-document closed eval corpus (closed-corpus mode). Deterministic derivation (INV-2) makes unchanged rankings identical. Judgments are cached by `(query digest, content_key, rubric@v, judge@v)`, so a release that changes 20% of a slice's top-10 lists needs judgments only for the new (query, document) pairs. This is F6's "label the diff" principle carried over to ranking (D10).
5. **LLM judges supply breadth, and humans anchor the verdict.** Off-the-shelf judges, with graded 0–3 pointwise prompts and position-swapped pairwise prompts for close calls, label everything at low cost. The literature supports this with limits. Prompt choice moves agreement with trained assessors from κ 0.20 to 0.64 (F3). An open reproduction reaches system-ranking τ ≈ 0.87–0.94 but only "fair" label agreement (F4). Rankings collapse among the **top** systems and under **circularity**, when the judge is also the reranker (top-20 τ 0.51; top-5 τ −0.40) (F5). So judge verdicts are strata and predictions, never labels (INV-101). Slice estimates are **PPI-rectified** against a human-labelled subset (F7), and any release that brings an LLM into ranking is gated on human-labelled diffs (INV-K1-b).
6. **The statistics are designed for multiplicity.** Gating 25 slices with a non-inferiority test powered at 80% each would block a harmless release 99.6% of the time (0.8²⁵ ≈ 0.4% pass). K1 therefore powers each gated slice at ≈ 99.6%, which needs ≈ 830 queries per slice at a 1-point nDCG margin with a diff-SD of 0.067. It runs one sequential top-up before blocking. Zero-tolerance properties (filter violations, version-bound violations, removal leaks, introduced package names) are **census checks** over the whole slice, never sampled (INV-K1-d; D7).
7. **Evaluation data respects ZDR by construction.** No raw tenant query enters a suite (INV-K1-e). Suites come from five provenance kinds: public benchmarks at pinned revisions; synthetic queries generated from **k-anonymous aggregate demand topics** (CT-018, as Exa says ATLAS does; `04_A4` F14); KE-derived known-positive queries from audited statements (CT-216); fixtures served by an eval-only index (nonce pages, removed APIs); and, at C2, opt-in tenant eval logs (OQ-071). Suites are regenerated every 3–6 months against memorisation (RK-173).
8. **Agents give no click signal.** K1 does not gate on online A/B tests. Online measurement covers canary probes on live serving, shadow execution on opted-in traffic, ε-bounded exploration with logged propensities for offline replay estimates (F11; `40_H1` D10), and aggregate implicit signals (re-query rate, Contents-after-Search rate, notice rates). These are drift monitors and rollback triggers, not gates (D11).
9. **The HD-9 gap is measured, not assumed.** The agentic reference harness, a fixed Scout-like loop with swappable retrieval adapters (`09_A8` F17), runs the clone and an **Exa comparison adapter** on the same suites. The per-slice gap is a tracked risk (Q-31; RK-004), and running the full suite costs ≈ $175 at list price (D12).
10. **Budget.** At the design point the constrained resources are human label hours (≈ 20 annotator-hours a day for K1 at steady state, plus a one-off ≈ 420 h per judge version; hypothetical) and pin-pool time. Replay compute is ≈ 0.02 GPU-s per execution, and judge tokens are ≈ 2.4×10⁷ per incremental gate (≈ 0.003% of a day's agentic tokens), so both are negligible. A gate finishes in under 2 h on judge evidence alone, or under 48 h when it needs human-labelled diffs (D15).

---

## 1. Requirements and the numbers that drive the design

### 1.1 Functional requirements (what K1 owes)

| # | Requirement | Source |
|---|---|---|
| FR-1 | Per-slice + worst-slice release gates for models, indexes, routing policy, exemplar sets | REQ-B4-12; Y2 §4.2 |
| FR-2 | Lexical-only vs dense-only vs hybrid ablation per class slice per retrieval-model or index release | REQ-B4-10; REQ-H3-21 |
| FR-3 | Routing gate is regret against candidate plans (mean, p90, worst slice); class accuracy reported, never gating | REQ-H1-17; `40_H1` D10 |
| FR-4 | Stage-to-stage recall, fallback-mode quality, feature ablations, skip regret, language slices, stability replay, deep correctness × groundedness | REQ-H4-18; `43_H4` D14 |
| FR-5 | Best-window recall@24, length-distribution gate, replay identity ≥ 99.5%, locator re-render audit ≥ 99.9% | REQ-H5-08/11/15 |
| FR-6 | Embedding retention ratio ρ ≥ 0.97 per slice; equivalence certificates; bake-offs | REQ-G2-09; CT-G2-04; `36_G2` D11 |
| FR-7 | ANN recall reports R_idx/R_full per tier and selectivity bucket | CT-G3-05; REQ-G3-30 |
| FR-8 | Lexical exhaustive-vs-pruned identity; new-literal probe ≥ 99.9%; structural-release evidence | REQ-G1-07/13/21 |
| FR-9 | Extraction fidelity per slice with NC-1…NC-5 | REQ-D1-19; `21_D1` §8 |
| FR-10 | Separate metrics: extraction fidelity, in-document groundedness, retrieval groundedness, answer correctness, list completeness; point-in-time replay | REQ-A4-08 |
| FR-11 | Answer/synthesis slices; verifier calibration; checkpoint selection against an independent judge | REQ-I1-06/20/25/27 |
| FR-12 | Agent harnesses: reference loop + product agent, validity ablations, per-effort cost–quality gates | REQ-I2-25…27; REQ-A8-17/18 |
| FR-13 | Websets known-population recall slices; verdict precision per slice | REQ-I3-07/18 |
| FR-14 | S-QC09 sub-slices with four negative controls and context harm | REQ-I5-20 |
| FR-15 | Latency methodology and load test | REQ-A8-19; REQ-B2-14; REQ-H2-26 |
| FR-16 | Replay classification of diffs (removal, model set, content, unexplained) | `14_B3` D13; REQ-B3-35 |
| FR-17 | Shared KE gate runner, frozen cuts, planner-regret split with F6 | `34_F6` D11, D12; OQ-F6-1 |
| FR-18 | Label operations as interfaces (tasks, labels, rubrics, partitions) | ledger row K1 |

### 1.2 Non-functional requirements

- **Validity before speed.** A gate that passes a regression is worse than a slow gate. False-pass probability is ≤ 5% per regressed slice (one-sided). False-block probability across all gated slices is ≤ 10% for a truly neutral release (D7).
- **Reproducibility.** Every gate record can be re-derived from its frame, suite version, judge version, labels and seed (INV-5).
- **Privacy.** ZDR and region confinement hold for all evaluation data (INV-10, INV-30, INV-106).
- **Cost.** Evaluation spends ≤ 1% of read-path GPU and ≤ 0.5% of agentic tokens (PROPOSED). Both are charged to `eval` budget owners through I4 (INV-6).

### 1.3 Numbers

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Retrieval executions, design point | 4,176 mean, 10,439 peak | executions/s, all surfaces | derived (E5) | worksheet `exec_total`, `exec_peak` |
| GPU per full-cascade execution | 0.0176 | GPU-s, excl. highlights | derived | `read_gpu_s_per_full_exec` |
| Served documents | 10¹¹ | docs | E1-anchored | `served_docs` |
| Index bytes per served doc | 2,356 | bytes/doc, weighted | derived | `index_bytes_per_doc_avg` |
| One full segment set | ≈ 236 TB | bytes, one release | derived (2,356 × 10¹¹) | this note |
| Cold object storage | $0.004 | USD/GB-month | E4 | `s3_cold_usd_gb_mo` |
| Retained eval release | ≈ $940 | USD/month per full set | derived | this note |
| Crawl-history payload retention | 180 | days | ruled (G1 B7) | Y2 §10 |
| Pin classes | hot ≈ 15 min; pins ≤ 7 days on pin pool | — | ruled (G1 B13) | Y2 §10; `39_G5` D7 |
| Agentic LLM tokens | ≈ 8×10¹¹ | tokens/day | derived | Y2 §10 B10 |
| Gated slices (retrieval + agentic) | ≈ 25 | slices | PROPOSED (14 class + facet + router + lite + language) | `12_B4` slice table; this note |
| Queries per gated slice | ≈ 1,000 | queries | derived (D7 power) | this note |
| Exa search list price | $0.007 per request (+$0.001 per extra result) | USD | E1 (harness fallback) | `09_A8` F17 |
| Human retrieval-label time | 60 (hypothetical) | s/label, web page | hypothetical; Exa reports 10 s–30 min per document for complex queries (F1) | this note |
| F6 annotator budget | 80 | h/day | hypothetical | `34_F6` D12 |

**Power arithmetic (D7).** For a paired non-inferiority test with margin δ, one-sided α = 0.05 (z = 1.645), per-slice power 1 − β and per-query diff SD σ_d, n = ((z_α + z_β) σ_d / δ)². S = 25 gated slices with an all-pass probability of 0.90 under a null effect needs (1 − β)²⁵ ≥ 0.9, so β ≈ 0.004 (z_β ≈ 2.65) and (z_α + z_β)² ≈ 18.5. When a fraction f = 0.2 of queries change their top-10 with a changed-query SD of 0.15, σ_d ≈ 0.067. At δ = 0.01 nDCG@10 this gives **n ≈ 830**, rounded up to 1,000. At conventional 80% power the same 25-slice gate would let a neutral release through only 0.8²⁵ ≈ 0.4% of the time.

**PPI arithmetic (D6).** Take a slice with 1,000 judge-labelled queries (per-query nDCG SD 0.25, so SE 0.0079) and a rectifier on 100 fully human-labelled queries (SD of human − judge nDCG ≈ 0.08, so SE 0.008). The combined SE is ≈ 0.0112, against 0.025 for 100 human-only queries. That is ≈ 4.9× the effective sample per human label (hypothetical variances, measured in v0).

**Judge-token arithmetic (D15).** One incremental gate judges ≈ 15,000 new (query, doc) pairs (25 slices × 1,000 queries × f = 0.2 × 3 new documents) at ≈ 1,600 tokens each, which is ≈ 2.4×10⁷ tokens, or ≈ 3×10⁻⁵ of a day's agentic tokens. A first full suite (≈ 5×10⁵ pairs) is ≈ 8×10⁸ tokens, or ≈ 0.1% of a day.

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's "open evals" grade the top 5 per query with an LLM judge tuned against human preferences; Exa names false negatives from sparse labels as the failure of fixed benchmarks

**Claim:** Exa evaluates search with query lists run against any index ("open" because not designed with a fixed index). GPT-4.1 grades each query–result pair pointwise on a 0–1 scale over the top 5 results, with occasional pairwise checks. The query sets are ≈ 5,000 de-identified real queries, 10,000 MS MARCO queries and ≈ 500 hand-crafted "Olympiad" queries. Exa reports the mean with confidence intervals and says engine rankings are stable across mean, median, rank-weighted mean and NDCG. The grading prompt was iterated against collected human preferences until it matched them 97% of the time on easy examples and 83% on hard or ambiguous ones, which Exa calls near human–human agreement. Exa criticises fixed benchmarks for sparse-label false negatives, for scale mismatch, for MRR penalising larger indexes and for outdated query distributions. It reports labelling costs of 10 s to 30 min per document.
**Status:** VERIFIED (vendor self-report; numbers not reproduced)
**Evidence class:** E1 disclosure (post dated 2025-05-30)
**Evidence:** https://exa.ai/blog/evals-at-exa (also `04_A4` F13).
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** Open-index evaluation needs **on-demand judging** of whatever a candidate system retrieves (D5, D10), because a fixed qrel set mislabels the new documents a bigger or better index finds as non-relevant (F8). Exa's use of de-identified real queries is not available to us under ZDR without opt-in (D4).
**Outline delta:** CONFIRMS `04_A4` F13; EXTENDS it with the grading depth (top 5), the human-agreement figures and the false-negative argument.

### F2 — Exa's public harness computes task-level percentile-bootstrap intervals per system, with no paired comparison

**Claim:** `harness/statistics.py` at the pinned commit resamples whole tasks with replacement, never documents or judge calls: 10,000 resamples, seed 0, 95% percentile interval. The docstring says the intervals measure task-sampling uncertainty, not run-to-run variation. The file has no paired between-system test.
**Status:** VERIFIED (code)
**Evidence class:** E1 (code)
**Evidence:** https://raw.githubusercontent.com/exa-labs/benchmarks/a6a9590b/harness/statistics.py (extends `09_A8` F18).
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** K1 adopts task-level resampling (REQ-A8-18). For gating it must compare **paired differences** on the same tasks, which is a stronger test than overlapping per-system intervals, and it must estimate run-to-run variance separately for stochastic systems such as agents (D7).
**Outline delta:** EXTENDS `09_A8` F18 (what the harness does not do).

### F3 — LLM relevance labels can match trained assessors, but agreement swings with prompt wording, and LLM labels may favour LLM-based rankers

**Claim:** Across 32 prompt variants, Cohen's κ against TREC assessors (binarised) ranged from ≈ 0.20 to 0.64. The best prompt, with description, narrative and aspects, scored 0.64, and 42 paraphrases of it averaged κ 0.50–0.72. Reference points: crowd workers 0.24–0.52, trained assessors 0.52, controlled-lab workers 0.58. Asking for aspects added +0.208 κ, while simulating multiple "judges" in the prompt cost −0.127. The LLM said "not relevant" more often than assessors (44% vs 33%). Agreement with the assessors was 68% when the LLM said "not relevant" and 94% when it said relevant. Relative to crowd labelling, GPT-4 labels came at about 1/20 the cost and 10× the throughput. Ranking agreement was τ 0.82 for best runs but only τ 0.43 for identifying the hardest queries. The authors warn that optimising toward LLM labels risks overfitting to the LLM's quirks and may favour rankers that use LLMs.
**Status:** VERIFIED
**Evidence class:** E4 (Thomas, Spielman, Craswell, Mitra; arXiv 2309.10621, v1 2023-09-19, v3 2024-05-16)
**Evidence:** https://arxiv.org/abs/2309.10621; https://arxiv.org/html/2309.10621v3
**Retrieved:** 2026-11-30T04:05:34Z–04:09:30Z
**Implication for the spec:** The judge **template is a versioned artifact** with its own calibration report (CT-K1-7, CT-K1-8). A template change is a judge-version change and needs recalibration. A paraphrase is not a no-op.
**Outline delta:** EXTENDS DI-141 ("LLM judges calibrated") with the size of the prompt effect.

### F4 — An open reproduction (UMBRELA) gets system rankings right (τ ≈ 0.87–0.94) with only fair per-label agreement (κ ≈ 0.31–0.37 graded)

**Claim:** UMBRELA, an open-source reproduction of the Bing relevance assessor using GPT-4o, a 0–3 scale and the descriptive–narrative–aspects prompt at temperature 0, reached graded κ 0.308–0.373 and binary κ 0.418–0.499 against human qrels on TREC DL 2019–2023. System-ranking correlation under nDCG@10 was Kendall τ 0.873–0.944. Per-grade accuracy was ≈ 75% for grade 0, ≈ 50% for grade 1, ≈ 30% for grade 2 and ≈ 45% for grade 3. The tool was announced for TREC 2024 RAG assessments.
**Status:** VERIFIED
**Evidence class:** E4 (paper + OSS toolkit; arXiv 2406.06519, 2024-06-10)
**Evidence:** https://arxiv.org/abs/2406.06519; https://arxiv.org/html/2406.06519v1
**Retrieved:** 2026-11-30T04:05:34Z–04:09:30Z
**Implication for the spec:** Judges are good at **ordering systems** and weak at **absolute grades**, especially the middle grades. Gates therefore use **paired differences**, which are what system ordering measures, and binarise at "relevant (≥ 2)" for precision metrics. Absolute slice levels are reported only after PPI rectification (D6).
**Outline delta:** CONFIRMS `43_H4` D14's "LLM-judge labels calibrated on human samples"; EXTENDS it with which uses are safe.

### F5 — LLM judging fails where gates need it most: among the top systems, and when the judge is also the ranker

**Claim:** On TREC 2024 RAG, Kendall τ between manual and UMBRELA rankings was 0.89 over all 75 systems but 0.51 over the top 20 and 0.56 over the top 15. A run built to exploit the automatic judge ranked 5th under automatic assessment and 28th under manual. When every system used UMBRELA as a final-stage reranker and was then judged by UMBRELA, τ fell to 0.63 (top 60), 0.44 (top 20), 0.38 (top 10) and −0.40 (top 5). Twelve systems scored above 0.95 NDCG under UMBRELA but 0.68–0.72 under manual judgments. Only 27 queries were manually judged and no error bars were given. The authors keep humans as the gold standard.
**Status:** VERIFIED
**Evidence class:** E4 (Clarke & Dietz; arXiv 2412.17156, v1 2024-12-22, v3 2026-01-19)
**Evidence:** https://arxiv.org/abs/2412.17156; https://arxiv.org/html/2412.17156v3
**Retrieved:** 2026-11-30T04:05:34Z–04:09:30Z
**Implication for the spec:** Two hard rules follow. (i) **Judge independence**: the judge model may not be, or share a checkpoint family with, any model in the candidate's read-set model set `M`, `LlmSelect` or synthesis classes (INV-K1-b). (ii) **Close calls go to humans**: when a slice's judge-based lower bound lands within the margin, or a release introduces or changes an LLM in ranking, the verdict rests on human-labelled diffs (D6). Release-to-release comparison of a production system against its own predecessor is exactly the "top systems" regime.
**Outline delta:** EXTENDS DI-141; CONTRADICTS any reading of `43_H4` D14 or `36_G2` D11 under which LLM-judge labels alone may gate a model change.

### F6 — LLM-as-judge biases are measurable: position, verbosity and self-preference; swapping positions and references help

**Claim:** On MT-bench, pairwise judges were inconsistent when answer order was swapped. Consistency was 65.0% for GPT-4, 46.2% for GPT-3.5 and 23.8% for Claude-v1, and few-shot examples raised GPT-4 to 77.5%. A "repetitive list" verbosity attack fooled the weaker judges 91.3% of the time and GPT-4 8.7%. GPT-4 gave itself a ≈ 10% higher win rate than humans did, though the data were called too limited to confirm self-enhancement. Proposed mitigations: judge both orders and call a tie unless the same answer wins both; few-shot examples; chain-of-thought; reference-guided judging (math failure rate 70% → 15%). Strong judges reached > 80% agreement with humans, the human–human level.
**Status:** VERIFIED
**Evidence class:** E4 (Zheng et al.; arXiv 2306.05685, v1 2023-06-09, v4 2023-12-24; NeurIPS 2023 D&B)
**Evidence:** https://arxiv.org/abs/2306.05685; https://arxiv.org/html/2306.05685v4
**Retrieved:** 2026-11-30T04:05:34Z–04:09:30Z
**Implication for the spec:** Pairwise judging always runs both orders, and a disagreement counts as a tie (D5). Graded relevance prompts truncate documents at a fixed budget so that length cannot buy relevance; this is the mitigation `43_H4` D14 asked for ("LLM-judge bias rewards verbose pages"). Answer grading is reference-guided wherever a gold answer exists.
**Outline delta:** EXTENDS `43_H4` D14 failure mode with measured magnitudes.

### F7 — Prediction-powered inference gives valid intervals from many model predictions plus a small gold set; ARES applies it to RAG evaluation with a few hundred annotations

**Claim:** PPI supplements a gold-labelled sample with predictions from any ML system to build confidence intervals for means, quantiles and regression coefficients. The abstract states the intervals are provably valid "without making any assumptions on the machine-learning algorithm", and more accurate predictions give smaller intervals. ARES scores context relevance, answer faithfulness and answer relevance with lightweight judges, then uses a few hundred human annotations and PPI to correct their errors. It evaluates RAG systems accurately across eight KILT, SuperGLUE and AIS tasks.
**Status:** VERIFIED (abstract-level; the estimator form is restated from `34_F6` F7)
**Evidence class:** E4 (Angelopoulos et al., arXiv 2301.09633, v1 2023-01-23; Saad-Falcon et al., arXiv 2311.09476, v1 2023-11-16, NAACL 2024)
**Evidence:** https://arxiv.org/abs/2301.09633; https://arxiv.org/abs/2311.09476; `34_F6` F7.
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** Slice estimates are reported PPI-rectified at the **query level**: judge nDCG over all queries, plus the mean human-minus-judge difference on a random subset of fully human-judged queries (D6). ARES fine-tunes its judges, which HD-9 forbids for us. We keep the statistics and use off-the-shelf judges. Fitting PPI's rectifier is estimation, not training (G1 B15).
**Outline delta:** CONFIRMS `34_F6` D5 (judges never certify); EXTENDS it to retrieval slices.

### F8 — Pooling bias grows with collection size: small pools favour relevant documents that contain the topic's title words

**Claim:** When judging pools are small relative to the collection, the resulting judgments "favor relevant documents that contain topic title words". The bias depends on collection size, not on the number of relevant documents per topic. It was observed on AQUAINT (TREC 2005) and suspected for GOV2. The authors propose changes to pooling for very large reusable collections.
**Status:** VERIFIED (abstract via the NIST publication page; full text not read)
**Evidence class:** E4 (Buckley, Dimmick, Soboroff, Voorhees; *Information Retrieval* 10(6), 2007)
**Evidence:** https://www.nist.gov/publications/bias-and-limits-pooling-large-collections
**Retrieved:** 2026-11-30T04:05:34Z–04:09:30Z
**Implication for the spec:** At 10¹¹ documents a static qrel set is biased toward lexical matches, which would penalise dense retrieval on exactly the classes where it should win (QC-04). K1 therefore judges **every document a candidate surfaces in the evaluated depth** and never scores an unjudged document as non-relevant (D10). Static qrels are used only in the closed corpus, where pooling can be exhaustive.
**Outline delta:** CONFIRMS F1 (Exa's false-negative argument) from an independent source family.

### F9 — A fixed curated corpus isolates the retriever's contribution to agent accuracy

**Claim:** BrowseComp-Plus replaces live web search with a fixed, curated corpus that includes human-verified supporting documents and mined hard negatives. The motivation is that live web APIs are dynamic and opaque, which prevents fair comparison and hides the retriever's contribution. Agent accuracy depends strongly on the retriever: Search-R1 with BM25 reached 3.86%, GPT-5 55.9%, and GPT-5 with the Qwen3-Embedding-8B retriever 70.1% with fewer search calls.
**Status:** VERIFIED (abstract)
**Evidence class:** E4 (Chen, Ma et al.; arXiv 2508.06600, 2025-08-08)
**Evidence:** https://arxiv.org/abs/2508.06600
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** The closed-corpus mode (D3) is the right instrument for component bake-offs: embedding models (`36_G2` D11), code kinds (REQ-G3-30) and reranker-input ablations (REQ-H4-19). It is also the right instrument for agent-controller attribution in `47_I2` DD6's "fixed reference loop". Open-index replays answer the end-to-end question.
**Outline delta:** CONFIRMS `12_B4` S-QC14's BrowseComp-Plus family; EXTENDS `47_I2` DD6.

### F10 — Closed-answer grading rewards abstention; nugget evaluation scales answer grading with LLMs calibrated to humans

**Claim:** SimpleQA grades each answer as correct, incorrect or not attempted, and it rewards declining over guessing because the benchmark targets whether models "know what they know". AutoNuggetizer, used for TREC 2024 RAG, has LLMs create nuggets and assign them to answers, calibrated against a semi-manual process in which humans create and assign nuggets. On 21 topics and 45 runs it reported a strong correlation with mostly manual evaluation; the coefficients are not in the abstract.
**Status:** VERIFIED (abstracts)
**Evidence class:** E4 (Wei et al., arXiv 2411.04368, 2024-11-07; Pradeep et al., arXiv 2411.09607, 2024-11-14)
**Evidence:** https://arxiv.org/abs/2411.04368; https://arxiv.org/abs/2411.09607
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** For W-first classes (QC-02, QC-03; `12_B4` D9) the gate metric keeps "not attempted" as its own category. Long-form Answer and Agent reports are graded on nugget recall with citation support (REQ-I1-27). The nugget set is a versioned gold artifact, created by a committee of model families and audited by humans (`47_I2` D12).
**Outline delta:** CONFIRMS `12_B4` S-QC03; EXTENDS `46_I1` REQ-I1-27.

### F11 — Logged exploration supports unbiased offline policy evaluation by replay

**Claim:** The replay method evaluates contextual-bandit policies offline from logged data without building a simulator, which would introduce modelling bias. On a large Yahoo! Front Page dataset, offline replay estimates agreed with online bucket evaluation.
**Status:** VERIFIED (abstract; the exploration assumptions are in the full paper, not read)
**Evidence class:** E4 (Li, Chu, Langford, Wang; arXiv 1003.5956, v1 2010-03-31, WSDM 2011)
**Evidence:** https://arxiv.org/abs/1003.5956
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** `40_H1` D10's ε ≤ 1% exploration among additive-safe plans on opted-in traffic must **log propensities**, so that a future router policy can be estimated offline without a live A/B (D11). Without agent clicks, the reward is a judged outcome, so a K1 judge labels a sample of the logged results.
**Outline delta:** CONFIRMS `40_H1` D10 ("logging propensities so that … replay gives unbiased estimates").

### F12 — IR significance tooling: the paired t-test is the field's default; randomisation and bootstrap tests are the main alternatives

**Claim:** ranx computes the standard IR metrics (tested against trec_eval) and compares runs with a paired Student's t-test (default), Fisher's randomisation test or Tukey's HSD. It provides fusion functions (RRF, CombSUM, CombMNZ and others) with automatic fusion optimisation. A SIGIR 2019 simulation study of over 500 million p-values on TREC data reports that the t-test is the most popular choice among IR researchers, that bootstrap and permutation tests had been proposed on theoretical grounds and Wilcoxon on empirical grounds, and that prior empirical studies could not control the null.
**Status:** PARTIALLY VERIFIED. ranx's README was read. For Urbano et al. only the abstract was read: the PDF came back as compressed binary that could not be extracted locally (no PDF text tool available), so the paper's per-test error rates and recommendations are **INACCESSIBLE** here.
**Evidence class:** E4 (OSS: https://github.com/AmenRa/ranx; paper: Urbano, Lima, Hanjalic, arXiv 1905.11096)
**Evidence:** https://github.com/AmenRa/ranx; https://arxiv.org/abs/1905.11096 (abstract); https://arxiv.org/pdf/1905.11096 (binary; not extractable)
**Retrieved:** 2026-11-30T04:05:34Z–04:07:09Z
**Implication for the spec:** K1 uses a **paired randomisation (sign-flip) test or a paired bootstrap of the per-query difference** for non-inferiority, with the t-test as a cross-check. The choice of test is a statistics-library version recorded in the gate record. Which test has the best error rates on our data is a v0 measurement (OQ-K1-3).
**Outline delta:** EXTENDS F2.

### F13 — Topic-set-size design (power analysis for the number of queries): INACCESSIBLE

**Claim:** Not established in this row.
**Status:** INACCESSIBLE. https://link.springer.com/article/10.1007/s10791-015-9273-z returned `303 See Other` to an authorisation endpoint (`idp.springer.com/authorize…`). A search-result snippet describing the paper is not cited as evidence.
**Evidence class:** —
**Evidence:** fetch failure as stated.
**Retrieved:** 2026-11-30T04:07:09Z
**Implication for the spec:** §1.3's sample-size formula is our own derivation from the standard paired-test power formula (E5). Its variance inputs must come from v0 run matrices (D14).
**Outline delta:** none.

---

## 3. Interfaces (contracts consumed and produced)

### 3.1 Produced

| Id | Contract | Consumers | Key semantics |
|---|---|---|---|
| **CT-K1-1** | `EvalSuite@v` + slice registry entries (extends CT-213 to retrieval, extraction, highlights, answers, agents) | gate runner; artifact owners (G, H, I, D, C, E); K2 | per slice: `{slice_id, keys{qc_class, facets, language, tier, length_bucket, selectivity_bucket, sub_slice}, kind ∈ {gate, monitor}, primary_metric, hard_checks[], negative_controls[], δ (margin), min_n, power_target, owner}`; worst slice always reported |
| **CT-K1-2** | `QuerySet@v` | suites; F6 (KE golden queries interop with CT-216) | `{query_set_id, provenance ∈ {public@rev, synthetic_from_aggregate, ke_known_positive, fixture, opt_in_tenant(C2)}, generator@v, created_at, regenerate_by, contamination{closed_book_share, degraded_search_sensitivity}, partition ∈ {dev, gate, sealed}}`; query text stored only for non-tenant provenance |
| **CT-K1-3** | `EvalFrame` | runner; replay harness; G5 pin pool | `{frame_id, mode ∈ {open_index, closed_corpus, snapshot_asof}, release R (retained) or corpus_id, K cut, M, deny epoch E at replay, region, retention_root_id, expires_at ≤ payload retention}` |
| **CT-K1-4** | `Judgment` (a judge verdict, never a label) | estimators; label sampler (strata) | key `(query_digest, content_key, rubric@v, judge@v, template@v, order?)`; grade or verdict; `swap_consistent?`; cost; cached |
| **CT-K1-5** | `EvaluationRequest` | runner | `{artifact_kind, from_digest, to_digest, gate_class (D2), candidate bundle (RouterRelease, M, space, codebook, …), requester, deadline, waiver?}`; idempotent on `(artifact_kind, to_digest, suite@v)` |
| **CT-K1-6** | Gate record (adopts **CT-214** shape) | activation CAS of every gated artifact; K2; migration controller (CT-157) | adds: `gate_class`, `frames[]`, `suite@v`, `judge@v[]`, `labels_used{human, judge}`, `replay_diff_classes{removal, model_set, content, unexplained}`, `power_achieved per slice`, `independence_attestation`, `stats_lib@v`, `seed` |
| **CT-K1-7** | Judge registry entry | judging service; I4 gateway (class `judge`) | `{judge@v = (model_id pinned, template@v, rubric@v, truncation, scale, pairwise_policy=swap_both)}`, `independence_exclusions[]` (model families it may not judge), calibration report id, status |
| **CT-K1-8** | Calibration report | gate runner; owners | per (judge@v, slice): κ graded and binary, confusion matrix, per-grade accuracy, PPI rectifier and SE, Δ-agreement on past releases (sign agreement of judge vs human paired diffs), drift canary result |
| **CT-K1-9** | Online quality aggregates | K2; H1 drift; D3/C2 utility | per (class, facet, tier, region, day): canary pass rates, zero-result rate, notice rates, re-query-within-60 s rate, Contents-after-Search rate, PARTIAL_RESULTS rate; k-tenant gated, ZDR and region-pinned excluded (INV-30) |
| **CT-K1-10** | Comparison run record | Q-31 risk tracking; K4 | per (suite@v, adapter ∈ {clone tier, Exa preset}, date): metrics with CIs, cost per task, adapter request-body digest, SDK pin |
| **CT-K1-11** | Measurement report (v0 campaign, D14) | owners of each OQ; B2 worksheet | per OQ id: estimand, frame, estimate, CI, the worksheet row it updates |
| CT-308 (CT-G2-04) | `EquivalenceCertificate` (K1 harness; G2 definition) | E3 admission; G5 publication check | probe-set cosine p01 and top-k overlap per (space, runtime) |
| CT-314 (CT-G3-05) | `AnnRecallReport` (K1 harness; G3 definition) | G5 gate; K2 | R_idx@k, R_full@k per tier, slice and selectivity bucket |
| CT-086 / CT-097 (producer role) | `RecrawlRequest` reason `eval_audit`; `RenderRequest` for gold | C2; C5 | staleness-at-serve audits (REQ-C2-18), rendered gold (REQ-D1-19; REQ-C5-16) |
| CT-132 (producer role) | Retention-root registration for eval frames | E1 | keeps retained releases' segments and their hydrated observations readable until `expires_at` |

### 3.2 Consumed

`QueryClassification` CT-061 (slice labels at replay; never live tenant text); `RouterRelease` CT-218 with `FusionPolicy` CT-228 and `RerankPolicy` CT-232; plan templates CT-223; fusion and rank explain records CT-231/CT-237; node spans CT-225; release manifest CT-066 and read-set token CT-065; model set CT-144, model registry CT-141, runtime descriptor CT-143; `EmbeddingSpace` CT-305, `Codebook` CT-310, `FilterSpec` CT-316, `FilterStatistics` CT-319, `CollectionStats@gen` CT-329, `AnalyzerDefinition` CT-297; `ContentDocument` CT-109 and extractor registry CT-112; `SelectionVerdict` CT-122 and `TierPlan` CT-125; table cut CT-130; migration record CT-157; the F6 contracts CT-211 (labels), CT-213 (gate definitions), CT-214 (gate record) and CT-216 (KE golden suite); `GroundingVerifier` CT-247, `SynthesisRecord` CT-250, `EffortProfile` CT-252, agent eval record CT-259, verdict record CT-262, recall estimate CT-266, step record CT-273, model-class routing policy CT-275, S-QC09 suite CT-284; demand aggregates CT-018/CT-088/CT-286; version index CT-017; deny set CT-B3-07; the I4 LLM gateway (class `judge`, budget owner `eval`).

---

## 4. Data model

```
suite            (suite_id, version, slices[slice_id], query_sets[query_set_id@v], frames_policy, created_at)
slice            (slice_id, keys{…}, kind ∈ {gate, monitor}, primary_metric, secondary[], hard_checks[],
                  negative_controls[], delta, min_n, power_target, failure_order ∈ perms(W,M,S), owner)
query            (query_id, query_set_id@v, text | template_ref, provenance, partition ∈ {dev, gate, sealed},
                  facets_declared{…}, gold_ref?, created_at)            -- no tenant text, ever (INV-K1-e)
frame            (frame_id, mode, release_id | corpus_id, ke_cut, model_set_id, region, retention_root_id,
                  built_at, expires_at)
run              (run_id, frame_id, system_bundle_digest, suite@v, seed, started_at, determinism_canary_ok)
result           (run_id, query_id, rank, doc_key, content_key, obs_id, scores{stage→score}, explain_ref)
diff             (run_a, run_b, query_id, changed ∈ {none, reorder, set_change}, added[content_key], dropped[…],
                  replay_class ∈ {identical, removal, model_set, content, unexplained})
judgment         (key{query_digest, content_key, rubric@v, judge@v, template@v, order?}, grade, reason_code,
                  swap_consistent?, tokens, t)                          -- never a label (INV-101)
label            -- CT-211 (34_F6 §4): unit, item_digest = H(query_digest, content_key, rubric@v), verdict,
                  partition ∈ {fit, eval}, π, stratum, annotator pseudonym, sources_consulted
estimate         (slice_id, run_ids, metric, estimator ∈ {judge_only, ppi, human_only, census}, value, ci, n,
                  power_achieved, label_counts)
gate_record      -- CT-214 + CT-K1-6 fields
calibration      (judge@v, slice_id, kappa_graded, kappa_binary, confusion[4×4], rectifier{mean, se, n_queries},
                  delta_agreement{n_releases, sign_agree}, t)
```

**Label validity.** A retrieval label's item digest covers the query, the document's **content_key** (the D1 content artifact, not the URL) and the rubric. A changed page is a new item, and the old label stays valid for frames that served the old content. Removal follows `34_F6` D13: labels keep their verdict, their evidence is hidden, and replays exclude suppressed items from both numerator and frame (`replay_class = removal`).

---

## 5. The evaluation plane

```
 artifact owners (G1–G5, H1–H5, I1–I5, D1–D3, C5, E3, E5, F1–F5)
        │ CT-K1-5 EvaluationRequest (gate class from artifact kind)
        ▼
 ┌──────────────────────────── K1 gate runner (home region, BATCH class) ─────────────────────────────┐
 │ 1 resolve suite@v + slices (CT-K1-1; F6 CT-213 for KE kinds)                                         │
 │ 2 pick frames (CT-K1-3): open-index retained release on pin pool │ closed corpus │ snapshot as-of    │
 │ 3 replay baseline + candidate (one read set per execution, INV-11) ─▶ results + explain records      │
 │ 4 determinism canary (baseline twice ⇒ empty diff) ─▶ diff + replay classes (B3 D13)                 │
 │ 5 hard checks (census): filter violations · version bound · removal leaks · H-PKG · locator re-render│
 │ 6 judging service: cached Judgments for new (query, content_key) pairs; swap-both for pairwise       │
 │ 7 label requests (F6 label store CT-211): PPI subsets; human diff labels for close calls             │
 │ 8 estimators (paired, PPI, census) + power check + sequential top-up                                  │
 │ 9 gate record (CT-214/CT-K1-6) ─▶ artifact activation CAS (refuses without PASS or waiver)          │
 └────────────────────────────────────────────────────────────────────────────────────────────────────┘
        ▲ label-free instruments: EquivalenceCertificate (CT-308) · AnnRecallReport (CT-314) ·
        │ lexical exhaustive-vs-pruned identity · stats-rotation rank correlation · score-drift certificate
        ▲ online plane (D11): canaries on live serving · shadow on opted-in traffic · ε-exploration log ·
          CT-K1-9 aggregates ─▶ K2 alarms ─▶ rollback trigger (one release back, G5)
```

The plane runs five loops:
1. **Release gating** per artifact version (D2).
2. **Nightly component audits** (ANN recall, lexical pruning identity, certificates on live runtimes, judge drift canary).
3. **Standing measurement**: a weekly absolute estimate per slice on the current production release, PPI-rectified. This is the "where are we" number and the Q-31 gap tracker.
4. **Online monitoring** (D11).
5. **The v0 measurement campaign** (D14), which turns the PROPOSED constants of the G, H and I notes into measured values.

---

## 6. Decisions

### D1 — One evaluation plane shared with F6: K1 owns the runner, frames, judges and statistics library plus the retrieval and agentic definitions; F6 owns the KE definitions and the label store

**Decision.**
- **K1 owns:** the gate runner, frame management (retention roots, pin-pool scheduling), the replay harness and diff classes, the judge registry and judging service, the statistics library, the online plane, and the slice definitions for retrieval, extraction, highlights, answers, agents and code.
- **F6 owns:** the KE metric ladder, the KE slices, the KE oracles, the sampler designs for KE audits and the **label store** (CT-211), which K1 uses for retrieval labels with its own rubrics.
- **Shared shapes:** CT-213 (gate definitions) and CT-214 (gate records), with K1's additive fields (CT-K1-6). Planner gates (`34_F6` D11) run on the K1 runner with F6 definitions.
**Options considered:** (a) separate KE and retrieval evaluation stacks; (b) K1 owns everything, F6 only defines metrics; (c) shared machinery, split definitions (chosen).
**Why not the others:** (a) duplicates frames, judges and statistics, and two label stores would each need removal and erasure wiring (`34_F6` D13). (b) separates the KE definitions from the people who understand ER and truth semantics.
**Invariant:** INV-3, INV-12 (no activation without a gate record); INV-102 (a number names its frame).
**Failure mode:** **Definition drift between planes**: a retrieval slice and a KE slice measure "entity lookup" differently. *Mitigation:* S-QC05 and S-QC10 reference F6's CT-216 known-positive sets as their gold where available, so one gold serves both.

### D2 — Gate classes follow the artifact's kind; each class names its evidence

**Decision.** Each gateable artifact kind maps to one gate class. The activation CAS checks that the gate record's class matches the kind (INV-K1-a).

| Class | Artifact kinds (owner) | Evidence required | Typical wall time |
|---|---|---|---|
| **D — data release** | 60 s web releases (G5), KE promotions under unchanged definitions (F5) | manifest checker; none from K1 (online canaries watch) | — |
| **N — numerical equivalence** | inference runtime, kernel, hardware class (E3); model gateway route version for external LLMs (I4) | `EquivalenceCertificate` (cos p01, top-k overlap; `36_G2` D8); H4 score-drift certificate (OQ-253); daily canary prompts for external routes (REQ-E3-23) | minutes |
| **P — policy scalars** | `RouterRelease` exemplars, rules, calibration, fusion weights, reserved slots, rerank caps and feature scalars, thresholds (`verifier@v`, Websets λ), alias profiles (H1, H3, H4, I1, I3) | diff-first paired gate on judge labels with PPI rectifier; routing regret for router changes; human diff labels only for close calls | ≤ 2 h |
| **M — model or structure** | new model in `M`, new `EmbeddingSpace` or `QueryEncoderConfig`, codebook or quantizer profile, analyzer or field weights, stats-rotation policy, shard map, selection policy, highlight model (G1–G5, H4, H5, D3, E5) | full slice suite (open + closed frames); component reports (ρ, R_idx, stage recall); hybrid ablation (REQ-B4-10); human-labelled diffs on every gated slice; staged per REQ-G5-22 | ≤ 48 h |
| **A — agentic** | `EffortProfile`, controller or prompt versions, model-class equivalence sets, Websets verification cascade, code-context policy (I1–I5) | reference loop + product agent suites; validity ablations; per-effort cost–quality non-inferiority; stop-reason mix bounds (REQ-I2-27) | ≤ 48 h |
| **X — extraction and render** | extractor definitions (D1), render profiles and browser builds (C5), metadata classifiers (D2) | `21_D1` §8 gate: per-slice fidelity, NC-1…NC-5, shadow diff with projection-change fraction, byte-identical replay | ≤ 24 h |
| **K — knowledge** | F1–F5 artifacts | F6 gate matrix (`34_F6` D10) on the K1 runner | per F6 |

**Evidence class:** E5 on `39_G5` (data vs structural), `34_F6` D10, `36_G2` D8.
**Options considered:** (a) one universal gate for every change; (b) per-release slice suites, including data releases; (c) kind-matched classes (chosen).
**Why not the others:** (a) either over-spends on scalar tweaks or under-tests model swaps. (b) is impossible at Δ ≈ 60 s and unnecessary, because data releases do not change definitions (INV-2).
**Invariant:** **INV-K1-a**: an artifact version activates only with a gate record of its kind's class, or an unexpired waiver (`34_F6` D10.9 rules).
**Failure mode:** **A change is mis-declared as a lower class**, for example a new reranker checkpoint shipped as "policy". *Mitigation:* the class is derived from the artifact digest diff (a changed `model_id` in `M` forces M), not chosen by the requester.

### D3 — Three frame modes, retained releases as eval roots, and a 180-day ceiling

**Decision.**
1. **Open-index frames.** Once a month (PROPOSED) K1 registers a retention root (CT-132) on one production release per region class. Its full segment set (≈ 236 TB) is kept in cold object storage at ≈ $940/month, and its hydrated observations are already retained by the observation layer. The frame mounts on the **pin pool** (CT-G5-07) under J1 class `BATCH` and never borrows serving replicas (`39_G5` D7). Two frames are live at once (current and previous), so a gate can run while the next frame warms. A frame expires before the 180-day payload horizon (G1 B7), because hydration needs payloads.
2. **Closed-corpus frames.** A stratified 10⁷-document sample keeps tier proportions and oversamples languages, code and long documents (`36_G2` D11). It is rebuilt quarterly, indexed with the candidate's own builders and small enough (≈ 24 GB of index; vectors exact-searchable) to compute **exact ground truth** for ANN recall and to pool exhaustively. This mode serves bake-offs, component ablations and the reference-loop agent suites (F9).
3. **Snapshot as-of frames.** For QC-07 and QC-14, queries are replayed with `snapshotAsOf` against the version index (CT-017), so time-sliced judgments are leakage-free (`04_A4` F13: Snapshot "for reproducible evaluations"). This rides on Q-32's Snapshot tier and is C2 for the public surface, though the internal version index exists at C0 for this use.
4. **Removal at replay.** Every replay applies the **current** deny set (INV-4). Differences caused by removal are classified `removal` and excluded from both the numerator and the frame (`14_B3` D13).
**Options considered:** (a) evaluate on live serving; (b) 7-day pins only; (c) retained eval releases + closed corpus + as-of (chosen).
**Why not the others:** (a) the baseline moves every 60 s, so old and new never see the same documents, and live traffic is tenant data. (b) a frame must outlive several releases (a month) for paired comparisons to share labels.
**Invariant:** INV-11 (each replayed execution binds one read set: the frame's R, K, M and the current E); INV-4.
**Failure mode:** **The frame ages away from the live web**: a month-old release misses new events, so QC-07 evaluated on it says nothing about freshness. *Mitigation:* QC-07 and the new-literal probe (REQ-G1-13) run on the **latest** release as census checks, not paired gates. The lane metrics (L-series, K2) own freshness.

### D4 — Query sets: five provenance kinds, no tenant text, dev/gate/sealed partitions, regeneration against memorisation

**Decision.**
1. **Provenance kinds:**
   - (a) **public** benchmarks at pinned revisions, per the `12_B4` slice table and `09_A8` F18: BEIR, BRIGHT, FreshQA, SimpleQA, FRAMES, BrowseComp, WideSearch, WebCode, CoIR and others;
   - (b) **synthetic from aggregate demand**: an off-the-shelf generator writes queries from k-anonymous topic clusters and facet distributions in CT-018/CT-088. It sees topic names and facet histograms only, never raw queries, which matches Exa's ATLAS statement (`04_A4` F14);
   - (c) **KE known-positive**: queries templated from eval-partition `true_current` statements (CT-216), for S-QC03, S-QC05, S-QC06 and S-QC10;
   - (d) **fixtures**: nonce pages, removed-API docs, empty-intersection filters and non-existent identifiers, served from an **eval-only index** that never enters a serving release (`49_I5` §6.8);
   - (e) **opt-in tenant logs (C2)**: only for tenants whose policy permits eval logging (OQ-071), region-confined.
2. **Partitions.** Every query is hash-assigned once to `dev` (owners tune on it), `gate` (used by gates) or `sealed` (run quarterly only, to detect overfitting to `gate`). Fitting PROPOSED scalars (fusion weights, feature caps, `13_B2` tunables) uses `dev` only. This is G1 B15 configuration tuning, and the F6 fit/eval rule (INV-103) extends to queries.
3. **Validity checks per suite** (`47_I2` DD6): a closed-book memorisation share (answerable without retrieval), and degraded-search sensitivity (hide the top k of 10). A suite that does not move under degraded search is a monitor, not a gate.
4. **Regeneration.** Synthetic and KE-derived sets are regenerated every 3–6 months, and gold for agentic suites is built by a committee of model families (`47_I2` D12; RK-173).
5. **Slice coverage.** Each gated slice needs ≥ 1,000 `gate` queries (§1.3). Thin slices (S-QC08, language tails) start as monitors until they reach min_n.
**Options considered:** (a) public benchmarks only; (b) sampled production queries (Exa uses ≈ 5,000 de-identified real queries, F1); (c) five provenance kinds under ZDR (chosen).
**Why not the others:** (a) public sets are memorised, often pre-2020 (F1), and do not match agent traffic (RK-030). (b) conflicts with ZDR and with our no-raw-query stance (`14_B3` D13) unless a tenant opts in.
**Invariant:** **INV-K1-e**: no raw tenant query or tenant result enters a suite, frame or label store except under an explicit opt-in tenant policy, region-confined (refines INV-30, INV-106).
**Failure mode:** **The synthetic generator's style differs from real agent queries** (shorter, more fluent), so router and lexical behaviour diverge. *Mitigation:* the online class-mix and query-length aggregates (CT-K1-9) are compared monthly with the suite's distribution, and a divergence beyond a threshold triggers regeneration. C2 opt-in logs calibrate it.

### D5 — Judging: off-the-shelf graded pointwise judges for breadth, swap-both pairwise for close calls, reference-guided answer grading, deterministic graders first, a cache, and an independence rule

**Decision.**
1. **Deterministic first** (REQ-A8-18): identity graders (DOI, canonical URL, entity id, homepage), literal containment for QC-02, exact or tolerance cell matching for tables, filter and version-bound checks, and locator re-render. An LLM judges only what remains.
2. **Graded relevance** uses a 0–3 descriptive–narrative–aspects template per class: the query, the class's success definition from the `12_B4` taxonomy, and aspects (intent, content match, trust). The document is truncated to a fixed 1,500-token budget with lead plus best window, so length cannot buy relevance (F6). Output is the grade only, at temperature 0. "Relevant" means grade ≥ 2 for precision metrics (F4).
3. **Pairwise preference** is used for close calls and for stability checks. Both orders are judged, and a split verdict is a tie (F6).
4. **Answers and reports** are graded reference-guided (gold answer or nuggets) on two axes, correctness ∈ {correct, incorrect, not attempted} and groundedness ∈ {grounded, partial, ungrounded}, plus citation precision (`09_A8` F18; F10). In-document groundedness is checked against nonce controls (`21_D1` NC-3).
5. **Cache.** Judgments are keyed by `(query_digest, content_key, rubric@v, judge@v, template@v, order)` and reused across releases while the key holds (D10).
6. **Independence.** A judge's exclusion list names model families. A judge never evaluates a system whose `M`, `LlmSelect` role, synthesis class or verifier comes from an excluded family (F5). Judges run through the I4 gateway in class `judge` on budget owner `eval` (INV-6). They may be larger than the write-pool cap, because they run at ≤ 10⁶ items a day; `34_F6` q_candidate 2 is extended here (OQ-K1-1).
7. **Drift canary.** A fixed set of 2,000 (query, doc) pairs with human labels is re-judged daily. A shift beyond tolerance in κ or in the grade distribution freezes the judge version for gating, which RK-181 covers for provider-side model changes under a stable name.
**Options considered:** (a) human-only labelling; (b) LLM-judge only; (c) click models; (d) judges as strata and predictions, humans as anchors (chosen).
**Why not the others:** (a) cannot judge on demand at open-index scale, and Exa reports 10 s–30 min per document (F1). (b) fails at the top and under circularity (F5). (c) agents produce no clicks.
**Invariant:** INV-101 (judges are not labels); **INV-K1-b** (judge independence).
**Failure mode:** **A provider silently updates the judge model**, so κ falls from 0.6 to 0.45 and gates start passing a verbose-page bias. *Mitigation:* pinned model versions where the provider offers them, the daily drift canary, and Δ-agreement tracking (D6). On breach, gating falls back to human diff labels until a new judge@v is calibrated.

### D6 — Calibration and label operations: PPI-rectified slice estimates, Δ-calibration of each judge, human-labelled diffs for close calls and circularity-sensitive releases

**Decision.**
1. **Per judge@v calibration** (CT-K1-8). On each gated slice, 100 random `gate` queries have their top-10 human-labelled in the F6 label store (eval partition), ≈ 25,000 labels per judge version. The report holds κ, the confusion matrix, per-grade accuracy and the **query-level PPI rectifier**: mean(nDCG_human − nDCG_judge) with its SE.
2. **Absolute slice estimates** are PPI-rectified: θ̂ = mean_judge(all n) + mean(human − judge on the n_h subset), with the interval from both terms (F7; §1.3 arithmetic).
3. **Paired release differences.** Δ̂ is estimated from judge labels on the diff. Its **Δ-rectifier** comes from human labels on a stratified sample of diff items (added and dropped documents and reordered pairs), which is `34_F6` D10 tier 2 applied to ranking. The human sample size per slice is set by the remaining margin:
   - judge-only lower bound ≥ −δ/2, release class P, judge Δ-agreement ≥ 0.9 on the last 10 releases: **no human diff labels** (judge-only pass, recorded as such);
   - otherwise, or release class M or A, or any **circularity-sensitive** release (one that introduces or changes an LLM in ranking, selection or verification): ≥ 50 human diff labels per gated slice, with one sequential top-up to 100.
4. **Label tasks** go through F6's audit task feed (CT-F6-2). They are blinded, with annotators unaware which system produced an item or whether it is an audit. The rubric is versioned and 10% are double-labelled.
5. **Fit/eval separation.** Calibration labels for thresholds (`verifier@v`, Websets λ, Platt parameters per model id; REQ-H5-11, REQ-I1-06) come from the `fit` partition, and gates read `eval` only (INV-103).
**Evidence class:** E4 (F3–F7), E5.
**Options considered:** (a) trust judge labels after one calibration study; (b) human labels for every gate; (c) PPI for levels, Δ-rectified diffs, humans on close calls (chosen).
**Why not the others:** (a) is the failure mode F5 documents. (b) costs ≈ 25,000 labels per release (≈ 420 h), which cannot be sustained at ≈ 20 gated releases a week.
**Invariant:** INV-101, INV-103, INV-K1-b.
**Failure mode:** **Human labellers anchor on the judge's grade** (assisted review), which makes the rectifier optimistic, as reviewer anchoring does in ER estimates (`34_F6` F3). *Mitigation:* calibration and diff labels are **blind**, with no judge grade shown.

### D7 — Statistics: paired per-query non-inferiority, power for multiplicity, census for hard checks, sequential top-up, worst-slice reporting, task-level bootstrap

**Decision.**
1. **Unit.** The query (task) is the resampling unit, never documents or judge calls (F2).
2. **Test.** Each gated slice runs a one-sided non-inferiority test on the paired per-query difference of the slice's primary metric: a paired sign-flip randomisation test, with a paired bootstrap of Δ (10,000 resamples, recorded seed) for the interval. **Pass** iff the 95% one-sided lower bound of Δ ≥ −δ_s.
3. **Margins by failure order** (`12_B4` D9; REQ-B4-11), all PROPOSED:
   - W-first classes (QC-01, 02, 03, 05, 11, 13, 14): δ = 0.5 points on the primary metric;
   - M-first and S-first (QC-04, 06, 07, 09, 10, 12): δ = 1 point;
   - agentic cost–quality: δ = the suite CI, with cost non-increasing or priced by K4.
4. **Power for multiplicity.** min_n per slice is set so that the all-slice false-block probability for a neutral release is ≤ 10% (§1.3: ≈ 830, rounded to 1,000 queries at δ = 1 point; W-first slices at δ = 0.5 need ≈ 4× queries, or tighter σ_d from diff-first evaluation). The gate record states the achieved power per slice. A slice below its power target is reported as **underpowered** and cannot be the sole reason for a pass or a block.
5. **Sequential top-up.** A failing slice gets one extra batch that doubles n (queries or human diff labels) before the verdict (`34_F6` D10.6).
6. **Hard checks are census** (**INV-K1-d**): filter violations (S-QC13), version-bound violations and removal leaks (S-QC14), H-PKG introduced by context (S-QC09), removal-oracle mismatches, locator re-render mismatches (REQ-H5-15) and the S-router hard-filter invariant (INV-20). Each is counted over **every** query in the slice and every negative control. Any non-zero count blocks.
7. **Reporting.** Every slice and the worst slice are reported, with no weighted mean (G1 B16) until the class mix is measured (D14), and even then the mean is never a gate (INV-K1-f). Empty results score 0 (REQ-A8-18).
8. **Stochastic systems.** Agent suites run R = 3 seeds per task. The interval covers task sampling, and run-to-run variance is reported separately (F2's docstring caveat).
**Options considered:** (a) unpaired per-system CIs compared for overlap (Exa's harness style); (b) a weighted aggregate with a global threshold; (c) per-slice at conventional 80% power; (d) per-slice non-inferiority powered for multiplicity, with census hard checks (chosen).
**Why not the others:** (a) wastes the pairing and is conservative in the wrong places. (b) lets a critical-slice regression hide in an aggregate win (DI-141). (c) blocks ≈ 99.6% of neutral releases at 25 slices (§1.3).
**Invariant:** INV-K1-d, INV-K1-f, REQ-B4-12.
**Failure mode:** **Margins are set so wide that gates never block.** *Mitigation:* every margin is a registry value with an owner. K2 reports gate pass rates and the share of post-activation rollbacks whose gate had passed. A slice with rollbacks after passes has its margin reviewed.

### D8 — The metric catalogue: one layer per stage, each separately reported (REQ-A4-08)

**Decision.** Metrics are layered so a regression points to its stage (`43_H4` D14: "cannot tell a light-model regression from a heavy one"). Primary metrics per class come from `12_B4`'s slice table. The table below adds the per-stage instruments.

| Layer | Metrics (per slice) | Gate or report | Requested by |
|---|---|---|---|
| Extraction | word-bag F1, ROUGE-LSum, with/without snippets, code and table recall, structure, signal, NC-1…NC-5 pass rates | gate (class X) | REQ-D1-19 |
| Generator | lexical: exhaustive-vs-pruned top-k identity (census, nightly), new-literal retrievability ≥ 99.9%; dense: ρ ≥ 0.97, R_idx@100 ≥ 0.95 (T0/T1) / 0.90 (T2), filtered R_idx@10 ≥ 0.90 per selectivity bucket | gate (N, M) | REQ-G1-07/13; REQ-G2-09; REQ-G3-… |
| Fusion | window recall@W vs the post-rerank top-10 and the labelled relevant set; reserved-slot share; duplicate ratio; cap overflow that later wins; lexical/dense/hybrid ablation | gate (P, M) + report | REQ-H3-21; REQ-B4-10 |
| Rerank | NDCG@10, P@1/5/10; stage-to-stage recall (window → light top-15 → heavy top-10); per-fallback-mode quality; feature ablations; skip regret; `light_ml` language slices; stability replay (top-10 RBO ≥ 0.99 at the same read set) | gate + report | REQ-H4-18/21 |
| Routing | regret per slice (mean, p90, worst) against the candidate-plan set; class accuracy (report only); abstention rate | gate (P) | REQ-H1-17 |
| Highlights | best-window recall@24 per page-length slice ≥ 0.95; median/p90 chars per URL within ±15% on a model swap; replay identity ≥ 99.5%; locator re-render ≥ 99.9% | gate | REQ-H5-08/11/15 |
| Groundedness | in-document (nonce-checked), retrieval groundedness@10, citation precision | gate for QC-03/09/11 | REQ-A4-08; REQ-I5-20 |
| Answer | statement citation recall and precision (independent judge); correct / incorrect / not attempted; dropped statements per answer; repair rate; TTFT; confidence calibration (monotone accuracy by label); injection resistance | gate (A, P for `verifier@v`) | REQ-I1-25/27 |
| Lists | row, item and discovery F1 at a stated cost; recall-estimate coverage (true total inside `bounds` at the stated rate) | gate (A) | REQ-I3-18; REQ-A8-18 |
| Agent | cost–quality point per effort; stop-reason mix; budget adherence; memorisation share; degraded-search sensitivity | gate (A) | REQ-I2-25…27 |
| Code | S-QC09 six sub-slices; H-PKG/API/VER/DEP; context harm; four negative controls | gate | REQ-I5-20 |
| Latency, cost | p50/p99 per stage under the load test; GPU-ms and tokens per execution | gate on budgets | REQ-B2-14; REQ-H2-26 |

**Options considered:** (a) end-to-end metrics only; (b) a layered catalogue (chosen).
**Why not the others:** (a) cannot attribute a regression or price a fallback.
**Invariant:** INV-5 (every number traces to versions), INV-K1-c.
**Failure mode:** **Metric sprawl**: 200 metrics, nobody reads them. *Mitigation:* each slice has **one** primary gate metric. Everything else is diagnostic and appears in the record but gates only if listed as a hard check.

### D9 — Label-free component instruments are certificates and recall reports, run by the K1 harness and defined by their owners

**Decision.** K1 executes, schedules and records these instruments. Their definitions stay with G2, G3, G1, H4 and G5.
- **`EquivalenceCertificate`** (CT-308): probe-set cosine p01 ≥ 0.999 and top-100 overlap ≥ 0.99 (PROPOSED, `36_G2` D8). K1 calibrates the thresholds from run-to-run variance on a fixed runtime (OQ-325): the threshold sits at the variance-implied p01 minus a margin.
- **`AnnRecallReport`** (CT-314): exact ground truth over the same int8 representation. It is census on the closed corpus, and on a sampled 10⁴-query set per tier on the open frame using an exact brute-force scan job (`37_G3` §6.5), nightly and on every codebook, profile or build-definition change.
- **Lexical pruning identity** (REQ-G1-07): exhaustive vs pruned top-k on sampled queries per tier, nightly, requiring identity.
- **Stats-rotation rank correlation** (REQ-G5-17): a golden query set's top-10 under old and new `CollectionStats@gen`, with Kendall τ ≥ a threshold.
- **Score-drift certificate** for heavy-rerank quantisation (OQ-253): per-class logit-gap distribution (OQ-254) versus the 1/256-logit bound.
**Options considered:** fold these into slice gates; keep them as separate label-free instruments (chosen).
**Why not the others:** they need no labels, run in minutes and isolate numerics from relevance. Folding them in would delay N-class changes by hours.
**Invariant:** INV-25 (no candidate returned on code score alone, guarded by ρ); "no unmeasured recall claim" (`37_G3` D8).
**Failure mode:** **A runtime passes the certificate but drifts on a rare input shape** (long documents). *Mitigation:* the probe set is stratified by length bucket and language, and the online norm and centroid drift alarms (`36_G2` FM-2) stay on.

### D10 — Diff-first evaluation: replay, classify and judge only what changed

**Decision.**
1. Replay baseline and candidate on the frame. Run the **determinism canary**, baseline twice: any non-empty diff blocks all gates of that artifact kind (INV-K1-g, from `34_F6` D10 failure mode).
2. Compute per-query `changed ∈ {none, reorder, set_change}` and per-item added and dropped `content_key`s. Unchanged queries contribute Δ = 0 exactly, which is why σ_d scales with √f (§1.3).
3. Classify each diff as `identical`, `removal`, `model_set`, `content` or `unexplained` (`14_B3` D13). Gates count only `model_set` diffs, since the candidate is the model-set or policy change. `content` diffs mean the frame was not frozen, which is a harness bug and blocks. `unexplained` blocks.
4. Judge only (query, content_key) pairs not already cached. **Unjudged documents are never scored as non-relevant** (F1, F8). A run cannot be scored until all its top-k items are judged.
5. For pairwise close calls, judge (old top-10, new top-10) set preferences per query in both orders.
**Options considered:** (a) static qrels; (b) re-judge everything per release; (c) diff-first with a judgment cache (chosen).
**Why not the others:** (a) carries pooling bias at web scale (F8) and penalises newly surfaced relevant documents (F1). (b) costs 10–50× more judge tokens and human labels.
**Invariant:** INV-2 (deterministic derivation makes diffs exact); INV-104 (frozen-cut comparison).
**Failure mode:** **A cache key misses a rubric change**, so stale judgments are reused. *Mitigation:* `rubric@v` and `template@v` are in the key, and a rubric edit is a new version by construction (content-addressed).

### D11 — Online measurement: canaries, shadow, ε-exploration with propensities, aggregate implicit signals; monitors and rollback triggers, never gates

**Decision.**
1. **Canary probes on live serving**, every minute per region: known-item queries (QC-01) with expected top-1, new-literal probes, filter census probes, removal probes (a suppressed fixture URL must never appear, INV-4) and Snapshot bound probes. The fixtures live in the eval-only index for nonce cases. On public pages, probes use stable known items.
2. **Shadow execution** on opted-in traffic only, at 0.1% (PROPOSED, `40_H1` D10): an alternative plan runs without being returned, and its result set is judged offline from a sample. Shadow is region-local (INV-10).
3. **ε-exploration** (≤ 1%) among additive-safe superset plans on opted-in tenants, with propensities logged, enables replay estimates for the next router policy (F11).
4. **Aggregate implicit signals** (CT-K1-9), k-tenant gated and ZDR-excluded (INV-30): re-query within 60 s, Contents fetch of a returned URL within the session, zero-result rate, notice and PARTIAL_RESULTS rates, Answer dropped statements, Agent stop-reason mix.
5. **Post-activation bake.** For 24 h after an M- or A-class activation (PROPOSED; `28_E5` OQ-155 bake windows), canary and aggregate deltas beyond thresholds trigger rollback to the previous release. G5 keeps the previous structural segment sets on NVMe (`39_G5` failure mode).
**Options considered:** (a) online A/B tests as the primary gate; (b) interleaving; (c) offline gates plus online monitors (chosen).
**Why not the others:** (a) agents give no click feedback, results are consumed by models, ZDR forbids logging most traffic, and it spends exploration on tenants who did not consent (`40_H1` D10). (b) interleaving needs a user choosing among merged results, and agents do not choose observably.
**Invariant:** INV-30, INV-10, INV-8 (a rollback is disclosed through the release token; nothing silently changes the contract).
**Failure mode:** **Implicit signals move for reasons unrelated to quality**: a large tenant changes its agent loop, and the re-query rate jumps. *Mitigation:* the signals are per class and per tenant-count bucket, they are monitors only, and a rollback trigger needs a canary failure or two independent signals.

### D12 — Agentic evaluation: two harnesses, an Exa comparison adapter, validity ablations, per-effort cost–quality gates

**Decision** (formalises `47_I2` DD6 and `09_A8` F17/F18 as K1 machinery).
1. **Reference loop.** A fixed, versioned Scout-like harness: one off-the-shelf model, a `search` tool with the same schema for every adapter, budgets, forced degraded synthesis, and stop reasons recorded. It swaps only the retrieval adapter: clone `lite`, `auto` and `deep-lite` presets, closed-corpus retrieval, or the **Exa comparison adapter** with a pinned SDK and request body. It measures **serving for agents** (REQ-A8-17).
2. **Product agent.** The real I2 controller on the clone. It measures planning, stopping and assembly. A regression visible in the reference loop is a serving problem, while one that appears only in the product agent is a controller problem.
3. **Suites**: width (ATLAS-style, WideSearch), depth (FRAMES, BrowseComp; BrowseComp-Plus on the closed corpus), single-entity verification, long-form reports (nuggets + citation precision), code (S-QC09).
4. **Validity per suite**: memorisation share and degraded-search sensitivity (D4.3).
5. **Gate** (class A): for each effort, the (cost, quality) point is non-inferior within the CI on every gated suite, and the stop-reason mix at fixed effort stays within bounds (REQ-I2-27).
6. **Exa gap tracking** (Q-31): monthly, the reference loop runs each gated suite with the Exa adapter. A full retrieval-suite pass at ≈ 25,000 queries costs ≈ $175 at list price (`09_A8` F17). Results go to CT-K1-10 and RK-004. The adapter uses the operator's key only where a row's brief grants it (Q-12); whether competitor benchmarking is permitted under the provider's terms is OQ-K1-2. *(Public edition: the adapter runs only with the reference provider's written permission, ADR-062 and ADR-081, and no result of a run is published.)*
**Options considered:** (a) public suites only; (b) product agent only; (c) two harnesses + internal suites + comparison adapter (chosen).
**Why not the others:** (a) is memorised and not search-sensitive (`47_I2` F3). (b) cannot separate controller from retrieval.
**Invariant:** INV-6 (every eval run reserves its budget through I4); INV-5.
**Failure mode:** **The comparison adapter measures Exa plus hydration rather than search alone**, because of SDK defaults (`09_A8` F19). *Mitigation:* the request body is pinned and recorded in CT-K1-10, and the default text hydration is disabled explicitly.

### D13 — Latency and load methodology

**Decision.** The load test drives the worksheet's surface mix (`mix_*` rows) at design-point and peak rates on a staging replica group. It reports server-side p50/p99 per stage against the `bud_*` allocations (REQ-B2-14) and executor self-time (REQ-H2-26). Client-side measurement (REQ-A8-19) pins the client and request body, reports client and server latency separately, salts queries against caches, runs a warm-up, records region and host, and labels results "p50/p99 of n requests from one host". The result-cache hit-rate assumption (`result_cache_hit` = 0.1; RK-151) is re-measured from aggregates (D14).
**Options considered:** reuse Exa's latency bench as is; pinned methodology (chosen).
**Why not the others:** the public bench has no warm-up or region capture and an unpinned SDK (`09_A8` F19).
**Invariant:** INV-7 (every latency names its clock, population and quantile).
**Failure mode:** **The load test hits the result cache** and reports optimistic p99s. *Mitigation:* query salting, and a reported cache hit ratio per run.

### D14 — The v0 measurement campaign turns PROPOSED constants into measured ones

**Decision.** Each measurement open question becomes a registered experiment (CT-K1-11) with an estimand, a frame and the worksheet row or REQ it updates. Priority order, before C0 ratification:

| Priority | OQ | Measurement | Frame | Updates |
|---|---|---|---|---|
| 1 | OQ-052/057 | class and facet mix from CT-018 aggregates (k-gated) | live aggregates | `mix_*`; B16 weighting (report only) |
| 1 | OQ-055 | per-class hybrid gain | open + closed | `12_B4` D6 table; REQ-B4-04 removal gates |
| 1 | OQ-252, OQ-261, X-5 | `light_ml` and multilingual highlight scorer quality per language | open | H4/H5 language routing |
| 1 | OQ-254, OQ-253 | heavy logit-gap distribution; score-drift bound | closed | REQ-H4-12 |
| 1 | — (REQ-H4-19) | reranker input lead vs preselected vs MaxP-2 on QC-04/QC-09 | closed | H4 D-input |
| 1 | — (G2 D11, REQ-G3-30) | embedding bake-off; code kinds | closed | G2 D1; G3 code kind |
| 2 | OQ-325 | certificate threshold calibration | probe sets | CT-308 thresholds |
| 2 | OQ-316, OQ-313, OQ-318 | positions-on-leads; bytes per posting; query-term cap | open | G1 levers |
| 2 | OQ-127 | D3 selection thresholds via the D14 replay gate | open | D3 |
| 2 | OQ-183, OQ-165 | F2 entity-primary shares; claim change fraction | stratified v0 sample | F2/F1 caps |
| 2 | OQ-281, OQ-273 | Websets calibration sets; agent exhaustion thresholds | agent suites | I3 λ; I2 thresholds |
| 2 | OQ-249, OQ-299 | code-score completion; A-I5 assumptions | open | H3, I5 |
| 3 | OQ-128 | Snapshot QPS | aggregates | E1 D8 crossover |
| 3 | OQ-237 | opted-in head-query interpretation cache value | opt-in | H1 |
| 3 | OQ-303 | quota charged for invalid requests (probe) | Exa probe, if granted | J1 |
| 3 | RK-151 | result-cache hit rate | aggregates | `result_cache_hit` |

**Options considered:** leave each OQ to its owner; one campaign on one plane (chosen).
**Why not the others:** owners would build N incompatible harnesses, and their numbers would not share frames.
**Invariant:** INV-23 (every capacity figure names its worksheet id); INV-K1-c.
**Failure mode:** **The campaign stalls on label capacity.** *Mitigation:* priorities 1–2 are mostly label-free or closed-corpus. Human labels go to the calibration of the first judge version.

### D15 — Budget and SLAs: label hours are the constraint; compute and tokens are not

**Decision** (hypothetical; v0 measures).

| Item | Quantity | Basis |
|---|---|---|
| Judge calibration per judge@v | ≈ 25,000 labels ≈ 420 h, one-off | 25 slices × 100 queries × 10 docs × 60 s |
| Human diff labels | ≈ 50–100 per slice per M/A-class release; ≈ 4 such releases a week ≈ 5,000–10,000 labels ≈ 12–24 h/day | D6.3 |
| Drift and reservoir audits | ≈ 1,000 labels a week ≈ 2.5 h/day | D5.7 |
| Agent grading audits | ≈ 2–4 h/day | D12 |
| **K1 steady state** | **≈ 20 annotator-hours/day** (`k1_label_hours_per_day`), separate from F6's 80 | — |
| Replay compute per gate | 25,000 queries × 2 systems ≈ 50,000 executions × 0.0176 GPU-s ≈ 15 GPU-min; ≈ 20–30 min of pin-pool wall time at ≈ 30–50 exec/s | `read_gpu_s_per_full_exec` |
| Judge tokens | ≈ 2.4×10⁷ per incremental gate; ≈ 8×10⁸ per new suite | §1.3 |
| Eval frames | ≈ 2 retained releases ≈ $1.9k/month cold storage | §1.3 |
| Exa comparison | ≈ $175 per retrieval-suite pass; agentic suites priced by K4 | `09_A8` F17 |
| SLAs | N: minutes · P: ≤ 2 h · X: ≤ 24 h · M, A: ≤ 48 h | D2 |

**Priority under contention:** release gates in deadline order, then calibration, then the campaign, then reservoirs. Bundled releases are discouraged, because one gate per change keeps attribution (`34_F6` D12).
**Invariant:** INV-6 (judge and adapter calls reserve before dispatch on owner `eval`).
**Failure mode:** **A release storm**: a model swap, a router release and a verifier change in one week. *Mitigation:* the priority order holds, P-class releases fall back to judge-only where D6.3 allows, and reservoir refresh pauses (alarmed).

---

## 7. Worked example (fictional): a heavy-reranker checkpoint swap

A new off-the-shelf heavy reranker checkpoint (same family, a newer revision) is proposed for `M`.
1. **Class.** The `model_id` for role `heavy` changes, so the class is **M** (D2). The requester cannot downgrade it.
2. **Independence.** The current judge belongs to a different model family than every role in the candidate `M`, so the attestation passes (D5.6). Had the change introduced an LLM-based `LlmSelect`, the release would be circularity-sensitive and need human diff labels on every slice.
3. **Numerical pre-check.** The runtime certificate for the new checkpoint passes. The score-drift bound is checked on the closed corpus.
4. **Replay.** The current open frame (retained release, region class A) and the closed corpus run 25 slices × 1,000 `gate` queries × 2 systems. The determinism canary is empty. Results: 18% of queries change their top-10, and 3.1 new documents enter per changed query. All diffs classify `model_set`, plus 41 `removal` diffs from suppressions since the frame was cut, which are excluded.
5. **Judging.** 13,950 new pairs are judged (≈ 2.2×10⁷ tokens); everything else is a cache hit.
6. **Estimates.** On S-QC04 the PPI-rectified Δ nDCG@10 = +1.4 points, with a lower bound of +0.6, a pass. On S-QC02, literal precision@10 is unchanged and the census hard check shows 0 literal violations. On S-QC05, Δ = −0.3 with a lower bound of −0.9 against δ = 0.5, a **fail at first sample**. The top-up doubles the human diff labels on S-QC05 from 50 to 100; the lower bound becomes −0.45, a pass. The worst slice is S-QC05 at −0.3, which is reported.
7. **Component reports.** Stage-to-stage recall (light top-15 → heavy top-10) is unchanged within its CI. Quality in light-only fallback mode is unchanged, because the light model did not change. Feature ablations are reported.
8. **Record.** CT-K1-6 lists 25 slice verdicts, power achieved, 2,700 human labels used, judge@v and seed. The model-set activation CAS accepts it, and the 24 h bake begins. Rollback is one release back.

---

## 8. Trade-offs and alternatives (compared by mechanism)

| Concern | Our choice | Alternatives (mechanism) | Exa (labelled) |
|---|---|---|---|
| Ground truth | judge breadth + human anchors (PPI, Δ-rectified diffs) | human qrels only (pooled, static: biased at scale, F8); judge only (top-system collapse, F5); clicks (none from agents) | **DISCLOSED** (2025-05-30): GPT-4.1 pointwise on top 5; prompt tuned to 97% / 83% human agreement (F1) |
| Corpus | retained open frames + closed 10⁷ corpus + as-of | live index (moving baseline); fixed public corpora only (scale mismatch, F1) | **DISCLOSED**: "open evals" over any index (F1); Snapshot pitched for reproducible evals (`04_A4` F13) |
| Comparison | paired per-query non-inferiority, sign-flip test + paired bootstrap | per-system percentile CIs (Exa harness, F2); paired t-test (ranx default, F12); Tukey HSD for many systems | **DISCLOSED** (code): task-level percentile bootstrap, no paired test (F2) |
| Aggregation | per slice + worst slice, power for multiplicity | weighted mean on a prior mix (hides critical slices); Bonferroni (controls false passes, not false blocks) | **DISCLOSED**: mean with CIs; ranking stable across aggregators (F1) |
| Online | canaries, shadow, ε-exploration with propensities, aggregates | A/B on all traffic (ZDR, no clicks); interleaving (needs observable choice) | **UNKNOWN** |
| Agent eval | reference loop + product agent + Exa adapter | public suites only; LLM judge only | **DISCLOSED** (code): Scout harness, fixed loop, swappable adapters (`09_A8` F17) |
| Query sources | public + aggregate-synthetic + KE + fixtures + opt-in (C2) | sampled real queries | **DISCLOSED**: ≈ 5,000 de-identified real queries (F1); ATLAS from aggregate topic names (`04_A4` F14) |
| Answer grading | two-axis reference-guided + nuggets + citation precision | preference judging (fooled by unsupporting citations, `12_B4` F3) | **DISCLOSED** (code): correctness × groundedness × citation precision (`09_A8` F18) |
| Tooling (X3) | language-neutral library with the D7 tests | an OSS IR evaluation library (ranx-class, trec_eval-validated metrics); trec_eval; RAG evaluation frameworks | — |

---

## 9. Failure modes and drills

| # | Inject | Naive system shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| 1 | A provider updates the judge model under a stable name | gates pass a verbose-page regression | daily drift canary: κ −0.12, grade distribution shift | freeze judge@v for gating; human diff labels; recalibrate a new judge@v | INV-101, INV-K1-b |
| 2 | A new `LlmSelect` uses the judge's model family | judge-scored precision +6 points, humans see −1 | independence attestation refuses the run | switch judge family; human diff labels on all slices | INV-K1-b |
| 3 | Sampling temperature left non-zero in a reranker runtime | ρ_diff = 30% on a no-op | determinism canary non-empty | block the kind's gates; fix the runtime; certificate re-issue | INV-K1-g, INV-2 |
| 4 | A synthetic suite leaks into a dev tuning loop | `gate` scores rise while `sealed` stays flat | quarterly sealed-suite run: gap > CI | regenerate `gate`; re-run the last releases on `sealed` | INV-103 (queries) |
| 5 | A suppressed URL reappears in a replay frame | removal leak counted as "relevant" | census removal check; replay class `removal` | exclude and fix the frame's deny application | INV-4 |
| 6 | 25-slice gate at 80% power | every release blocks; owners waive by habit | K2 gate pass-rate and waiver-rate dashboards | min_n by D7.4; sequential top-up | INV-K1-f |
| 7 | A tenant's raw query is pasted into a fixture set | ZDR breach | provenance validator on QuerySet: tenant text refused | delete; audit log; K3 | INV-K1-e |
| 8 | The pin pool is saturated by a replay campaign | serving pins slow; gates late | pin-pool queue depth (BATCH class) | priority order; replicas never borrowed | `39_G5` D7 |
| 9 | Frame expires mid-gate (payload horizon) | hydration fails for some docs | `expires_at` check before scheduling | re-run on the newer frame (labels reused by content_key) | INV-3 |
| 10 | A structural release passes offline and regresses live on uncovered traffic | aggregate re-query rate +20% on one class | bake-window canary + two aggregate signals | rollback one release; add a slice from the failure | `39_G5` failure mode |

**Advanced drill.** *Inject:* a new embedding space passes every retrieval slice, but its rare-entity recall loss is hidden because S-QC05's gold comes from KE records that were themselves resolved with entity vectors from the same space (circular gold). *Detect:* S-QC05 known positives are drawn from F6's **eval-partition audited** statements, whose truth comes from human labels and not from the space. A disagreement between KE-derived and fixture-derived rare-name probes shows up as a split between monitor slices. *Recover:* make the fixture rare-name slice gated. *Invariant kept:* INV-K1-b, extended so that gold derived from a model's own outputs cannot gate that model.

---

## 10. Evolution: v0 → design point → 10×

| Stage | Scale | K1 shape |
|---|---|---|
| v0 | 5×10⁶ docs (`served_docs` v0); 5 req/s | closed corpus = the whole index; census human labelling on small slices (≈ 200 queries); one judge version calibrated; slices start as monitors; D14 priority-1 measurements; Exa adapter monthly if granted |
| C0 design point | 10¹¹ docs; 4,176 exec/s mean | §§5–6 in full: retained open frames, 25 gated slices at ≈ 1,000 queries, PPI, Δ-rectified human diffs, ≈ 20 annotator-h/day |
| 10× | 10¹² docs or 10× traffic | frames unchanged in kind (cost scales with segment bytes); more slices from the measured mix (language × class); judge distillation is out (HD-9), so judge cost scales with diff volume only. Deliberately unchanged: per-slice gating, no tenant text, no online A/B gate |

---

## 11. Invariants upheld and proposed

- **Upheld:**
  - INV-2: determinism makes diffs exact (D10).
  - INV-3, INV-12: activation carries a gate record (D2).
  - INV-4: replays and labels honour the current deny set (D3, D5).
  - INV-5: records trace to versions (D8).
  - INV-6: judge and adapter budgets (D5, D12).
  - INV-7: latency clocks (D13).
  - INV-10: shadow and frames are region-confined.
  - INV-11: one read set per replayed execution.
  - INV-20, INV-21: hard filters are census-checked; baseline removal needs a passed slice gate (REQ-B4-04).
  - INV-22: recall-estimate calibration slices.
  - INV-30: aggregates only.
  - INV-101…106: F6 evaluation invariants, extended to retrieval.
- **Proposed:**
  - **INV-K1-a.** Kind-matched gate class: an artifact version activates only with a gate record of its kind's class, or an unexpired waiver.
  - **INV-K1-b.** Judge and gold independence: no judge evaluates a system containing a model from its excluded families, and no gold derived from a model's outputs gates that model.
  - **INV-K1-c.** Every evaluation number names slice, frame, suite@v, label source (judge@v and/or human), estimator, interval, n and achieved power.
  - **INV-K1-d.** Zero-tolerance properties are census checks, never sampled.
  - **INV-K1-e.** No raw tenant query or result enters evaluation data except under explicit opt-in, region-confined.
  - **INV-K1-f.** Gates are per slice with the worst slice reported. No weighted mean gates.
  - **INV-K1-g.** Determinism canary: the same version replayed twice on the same frame yields an empty diff, or that kind's gates are blocked.

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`evals-at-exa`, 2025-05-30; F1): open evals over any index; GPT-4.1 pointwise grading of the top 5; prompt matched human preferences 97% (easy) / 83% (hard); mean with CIs.
> - **DISCLOSED** (code `benchmarks@a6a9590b`; F2, `09_A8` F17): a fixed agent loop with swappable search adapters and task-level percentile bootstrap intervals.
> - **UNKNOWN**: release-gating policy, slice structure, human-label volume, online measurement.

---

## Open questions

**Returned as `q_candidates`:**
1. **Judge models above the write-pool cap (HD-9 / G1 B8).** May K1's relevance and answer judges be larger off-the-shelf models behind the Q-30 gateway, including external providers, given ≈ 10⁵–10⁶ judgments a day? Is PPI rectifier fitting "configuration tuning" under G1 B15? *Hedge used here:* yes to both, and judge verdicts never become fit labels. This extends `34_F6` q_candidate 2 to retrieval.
2. **Competitor benchmarking.** Does the operator want the Exa comparison adapter run monthly at ≈ $175 per retrieval-suite pass (more for agentic suites), and is it compatible with the provider's terms (K3)? *Hedge:* the adapter is designed, and running it needs an explicit grant (Q-12 pattern) and, in the public edition, the reference provider's written permission (ADR-081).
3. **K1 label capacity.** Confirm `k1_label_hours_per_day` ≈ 20 (hypothetical) separate from F6's 80, plus ≈ 420 h per judge-version calibration, as worksheet parameters. *Hedge:* yes. A lower capacity lengthens M/A-class gates rather than weakening them.
4. **Opt-in eval logs (OQ-071 / OQ-B3-08).** Adopt a per-tenant opt-in eval log at C2 as provenance (e)? *Hedge:* C2, region-confined, never default.

**For plane rows (not §Q):**
- **OQ-K1-1 (X2):** reconcile `43_H4` D14, `36_G2` D11 and `46_I1` REQ-I1-20 with D6. A judge-only gate is never sufficient for M-class releases (Y8 X-14 item "K1's slices and hooks").
- **OQ-K1-2 (G5):** confirm retention-root registration for monthly eval releases (CT-132) and pin-pool BATCH capacity for ≈ 50,000 executions per gate.
- **OQ-K1-3 (v0):** measure per-slice diff SD (σ_d), the judge–human rectifier SD and the false-block rate. Choose between sign-flip and bootstrap on our data, since F12's comparison study was not readable (INACCESSIBLE).
- **OQ-K1-4 (X2):** Y8 X-5. One K1 language gate covers both `light_ml` rerank and highlight scorer roles, keyed on the query language for rerank and the document language for highlights. Both are reported.
- **OQ-K1-5 (E1/C2):** the internal Snapshot as-of frame needs the version index at C0 for eval use even though the public Snapshot surface is C2.
- **OQ-K1-6 (F6):** S-QC05/S-QC10 gold from CT-216 eval-partition statements only, never from KE outputs derived with the space under test (§9 advanced drill).
- **OQ-K1-7 (K4):** price judge tokens, frames and the comparison adapter (D15) on the Q-30 stance.
- **OQ-K1-8 (K2):** alarms on gate pass rates, waiver rates and post-pass rollbacks (D7 failure mode).
- **OQ-K1-9 (H1):** propensity logging schema for ε-exploration on opted-in tenants (D11.3).

---

## Spec requirements emitted

1. **REQ-K1-01 (MUST)** Every gateable artifact kind maps to one gate class (D, N, P, M, A, X, K). The class is derived from the artifact digest diff, and the activation CAS refuses a gate record of the wrong class. *Acceptance:* a heavy-model change submitted as class P is refused.
2. **REQ-K1-02 (MUST)** Gate records use the CT-214 shape with the CT-K1-6 fields (frames, suite@v, judge@v, label counts, replay diff classes, power per slice, independence attestation, stats library version, seed). *Acceptance:* schema validation on every record.
3. **REQ-K1-03 (MUST)** Each gated slice reports its primary metric with a one-sided 95% non-inferiority bound on the paired per-query difference. Every slice and the worst slice appear, with no weighted-mean gate. *Acceptance:* the record lists all registered gated slices.
4. **REQ-K1-04 (MUST)** min_n per gated slice is set so the all-slice false-block probability for a neutral release is ≤ 10%. Underpowered slices are labelled and cannot alone pass or block. *Acceptance:* a simulated neutral release on v0 variances passes ≥ 90% of 1,000 runs.
5. **REQ-K1-05 (MUST)** Zero-tolerance properties (filter violations, version-bound violations, removal leaks, H-PKG introduced, locator re-render mismatches, hard-filter survival) are census-checked over every query and negative control in their slices. *Acceptance:* a seeded single violation blocks.
6. **REQ-K1-06 (MUST)** A failing slice gets exactly one sequential top-up doubling n before the verdict. *Acceptance:* gate-log fields `topup_n` and the final bound.
7. **REQ-K1-07 (MUST)** Replays run on frozen frames (open-index retained release, closed corpus or as-of). Each replayed execution binds one read set, and the current deny set applies. *Acceptance:* the frame id and read-set token are recorded per execution.
8. **REQ-K1-08 (MUST)** A determinism canary (baseline replayed twice) must yield an empty diff, or that artifact kind's gates are blocked. *Acceptance:* a seeded non-deterministic runtime blocks.
9. **REQ-K1-09 (MUST)** Diffs are classified as identical, removal, model_set, content or unexplained. Content and unexplained diffs block, and removal diffs are excluded from numerator and frame. *Acceptance:* a fixture with a mid-frame suppression yields `removal` and passes.
10. **REQ-K1-10 (MUST)** Unjudged documents in the evaluated depth are never scored as non-relevant. A run is scored only when all its top-k items have judgments or labels. *Acceptance:* the scorer refuses an incompletely judged run.
11. **REQ-K1-11 (MUST)** Judgments are cached by `(query_digest, content_key, rubric@v, judge@v, template@v, order)` and are never stored as labels. *Acceptance:* the label store refuses judge-origin writes.
12. **REQ-K1-12 (MUST)** Deterministic graders (identity, containment, tolerance cells, filter and version checks) run before any LLM judge. *Acceptance:* grader-order trace per item.
13. **REQ-K1-13 (MUST)** Pairwise judgments run in both orders, and a split verdict is a tie. *Acceptance:* swap-consistency field present on every pairwise judgment.
14. **REQ-K1-14 (MUST)** A judge never evaluates a system whose model set, `LlmSelect`, synthesis or verifier roles include a model from the judge's excluded families. Gold derived from a model's own outputs never gates that model. *Acceptance:* the independence attestation refuses a seeded conflict.
15. **REQ-K1-15 (MUST)** Each judge@v has a calibration report per gated slice (κ graded and binary, confusion, per-grade accuracy, PPI rectifier with SE, Δ-agreement) before it may gate. *Acceptance:* a gate with an uncalibrated judge is refused.
16. **REQ-K1-16 (MUST)** Absolute slice estimates are PPI-rectified with a human-labelled query subset. *Acceptance:* estimator `ppi` with both terms' SEs in the record.
17. **REQ-K1-17 (MUST)** M- and A-class releases, circularity-sensitive releases, and any slice whose judge-only bound is within δ/2 of the margin carry ≥ 50 blind human diff labels per affected slice. *Acceptance:* the record shows human counts per slice.
18. **REQ-K1-18 (MUST)** A daily judge drift canary (≥ 2,000 human-labelled pairs) freezes a judge version for gating on breach. *Acceptance:* a seeded shift freezes it.
19. **REQ-K1-19 (MUST)** No raw tenant query or result enters a QuerySet, frame or label store except under an opt-in tenant policy (C2), region-confined. *Acceptance:* the provenance validator refuses tenant text; a ZDR-mode test shows no retention.
20. **REQ-K1-20 (MUST)** Queries are hash-partitioned into dev, gate and sealed. Scalar fitting reads dev only, and gates read gate only. The sealed partition runs quarterly. *Acceptance:* partition audit; a sealed-vs-gate gap alarm.
21. **REQ-K1-21 (MUST)** Every gated suite reports its closed-book memorisation share and degraded-search sensitivity. An insensitive suite is a monitor only. *Acceptance:* both numbers per suite per regeneration (extends REQ-I2-26 to retrieval).
22. **REQ-K1-22 (SHOULD)** Synthetic and KE-derived suites are regenerated every 3–6 months, and agentic gold is built by a committee of model families. *Acceptance:* suite metadata `regenerate_by`.
23. **REQ-K1-23 (MUST)** K1 produces `EquivalenceCertificate` (CT-308) and `AnnRecallReport` (CT-314) on every relevant change and nightly. Certificate thresholds are calibrated from measured run-to-run variance. *Acceptance:* certificates and reports attached to registrations.
24. **REQ-K1-24 (MUST)** K1 runs the lexical exhaustive-vs-pruned identity audit nightly per tier and the stats-rotation rank-correlation check per rotation. *Acceptance:* audit records (REQ-G1-07, REQ-G5-17).
25. **REQ-K1-25 (MUST)** The metric catalogue reports extraction fidelity, in-document groundedness, retrieval groundedness, answer correctness and list completeness separately (REQ-A4-08), with the per-stage instruments of D8. *Acceptance:* the catalogue lists each with slice, N and CI.
26. **REQ-K1-26 (MUST)** The routing gate is regret per slice against the candidate-plan set, with class accuracy reported only (REQ-H1-17). Expansion and objective toggles are ablated per release. *Acceptance:* gate log fields.
27. **REQ-K1-27 (MUST)** The agentic harness runs a fixed versioned reference loop with swappable adapters (including a comparison adapter with a pinned request body) and the product agent. Class-A gates require per-effort cost–quality non-inferiority and stop-reason-mix bounds. *Acceptance:* one suite runs on both adapters; class-A records carry CT-I2-8 fields per effort.
28. **REQ-K1-28 (MUST)** Agent suites run ≥ 3 seeds per task and report run-to-run variance separately from task-sampling intervals. *Acceptance:* record fields.
29. **REQ-K1-29 (MUST)** Online measurement is canaries, shadow on opted-in traffic, ε ≤ 1% exploration with logged propensities, and k-gated aggregates. None of them is a gate. A post-activation bake can trigger a one-release rollback. *Acceptance:* a seeded live regression on a canary rolls back.
30. **REQ-K1-30 (MUST)** Latency measurement follows D13: server-side per stage against `bud_*`; client-side with a pinned client and body, salting, warm-up, region and host, p50/p99 with n. *Acceptance:* the latency report template.
31. **REQ-K1-31 (MUST)** Eval frames are registered retention roots with `expires_at` before the payload horizon. Replays run on the pin pool under BATCH admission and never borrow serving replicas. *Acceptance:* the retention-root registry; pin-pool queue metrics.
32. **REQ-K1-32 (SHOULD)** The v0 measurement campaign (D14) produces a CT-K1-11 report for each listed OQ before C0 ratification, updating the named worksheet rows. *Acceptance:* each report names its worksheet row.
33. **REQ-K1-33 (MUST)** Every judge, comparison-adapter and replay call reserves budget on owner `eval` through I4 before dispatch. *Acceptance:* the budget ledger shows reservations per gate.
34. **REQ-K1-34 (SHOULD)** Waivers follow `34_F6` D10.9 (owner, reason, slice scope, ≤ 14 days, follow-up audit, ≤ 2 per slice per 90 days), and K2 reports gate pass, waiver and post-pass rollback rates weekly. *Acceptance:* the weekly report.

---

## Register deltas

### Sources (provisional ids)

- S-K1-01 · "Evals at Exa" · blog · exa/evaluation · E1 · 2025-05-30 · 2026-11-30T04:05:34Z–04:07:09Z · https://exa.ai/blog/evals-at-exa · read
- S-K1-02 · exa-labs/benchmarks `harness/statistics.py` @ a6a9590b · code · exa/evaluation · E1 · — · 2026-11-30T04:05:34Z–04:07:09Z · https://raw.githubusercontent.com/exa-labs/benchmarks/a6a9590b/harness/statistics.py · read
- S-K1-03 · Thomas, Spielman, Craswell, Mitra, "Large language models can accurately predict searcher preferences" · paper · IR evaluation · E4 · 2023-09-19 (v3 2024-05-16) · 2026-11-30T04:05:34Z–04:09:30Z · https://arxiv.org/abs/2309.10621; https://arxiv.org/html/2309.10621v3 · read
- S-K1-04 · Upadhyay et al., "UMBRELA" · paper + OSS · IR evaluation · E4 · 2024-06-10 · 2026-11-30T04:05:34Z–04:09:30Z · https://arxiv.org/abs/2406.06519; https://arxiv.org/html/2406.06519v1 · read
- S-K1-05 · Clarke & Dietz, "LLM-based relevance assessment still can't replace human relevance assessment" · paper · IR evaluation · E4 · 2024-12-22 (v3 2026-01-19) · 2026-11-30T04:05:34Z–04:09:30Z · https://arxiv.org/abs/2412.17156; https://arxiv.org/html/2412.17156v3 · read
- S-K1-06 · Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" · paper · LLM evaluation · E4 · 2023-06-09 (v4 2023-12-24) · 2026-11-30T04:05:34Z–04:09:30Z · https://arxiv.org/abs/2306.05685; https://arxiv.org/html/2306.05685v4 · read
- S-K1-07 · Angelopoulos et al., "Prediction-Powered Inference" · paper · statistics · E4 · 2023-01-23 · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/2301.09633 · read (abstract)
- S-K1-08 · Saad-Falcon et al., "ARES" · paper · RAG evaluation · E4 · 2023-11-16 · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/2311.09476 · read (abstract)
- S-K1-09 · Buckley, Dimmick, Soboroff, Voorhees, "Bias and the limits of pooling for large collections" · paper (abstract page) · IR evaluation · E4 · 2007 · 2026-11-30T04:05:34Z–04:09:30Z · https://www.nist.gov/publications/bias-and-limits-pooling-large-collections · read (abstract)
- S-K1-10 · Chen, Ma et al., "BrowseComp-Plus" · paper · agent evaluation · E4 · 2025-08-08 · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/2508.06600 · read (abstract)
- S-K1-11 · Wei et al., "Measuring short-form factuality in large language models" (SimpleQA) · paper · QA evaluation · E4 · 2024-11-07 · 2026-11-30T04:05:34Z–04:09:30Z · https://arxiv.org/abs/2411.04368 · read (abstract)
- S-K1-12 · Pradeep et al., "Initial Nugget Evaluation Results for the TREC 2024 RAG Track with the AutoNuggetizer Framework" · paper · RAG evaluation · E4 · 2024-11-14 · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/2411.09607 · read (abstract)
- S-K1-13 · Li, Chu, Langford, Wang, "Unbiased offline evaluation of contextual-bandit-based news article recommendation algorithms" · paper · online/offline evaluation · E4 · 2010-03-31 (WSDM 2011) · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/1003.5956 · read (abstract)
- S-K1-14 · ranx README · OSS · IR evaluation tooling · E4 · — · 2026-11-30T04:05:34Z–04:09:30Z · https://github.com/AmenRa/ranx · read
- S-K1-15 · Urbano, Lima, Hanjalic, "Statistical significance testing in IR" · paper · IR statistics · E4 · 2019-05-27 · 2026-11-30T04:05:34Z–04:07:09Z · https://arxiv.org/abs/1905.11096 · read (abstract); PDF body INACCESSIBLE (compressed binary, no local text extraction)
- S-K1-16 · Sakai, "Topic set size design" · paper · IR statistics · E4 · 2016 · 2026-11-30T04:07:09Z · https://link.springer.com/article/10.1007/s10791-015-9273-z · INACCESSIBLE (303 to an authorisation endpoint)

### Claims (load-bearing)

- CL-K1-1 · Exa grades the top 5 per query pointwise with GPT-4.1 tuned to 97% (easy) / 83% (hard) human-preference agreement, and uses ≈ 5,000 de-identified real queries · E1 · evaluation · 2025-05-30 · VERIFIED · S-K1-01
- CL-K1-2 · Exa's public harness intervals are task-level percentile bootstrap (10,000, seed 0, 95%) with no paired test · E1 · evaluation · pinned commit · VERIFIED · S-K1-02
- CL-K1-3 · LLM vs TREC-assessor κ ranges 0.20–0.64 by prompt; aspects +0.208 κ; LLM labels may favour LLM-based rankers · E4 · judging · 2023–2024 · VERIFIED · S-K1-03
- CL-K1-4 · Open LLM assessor: graded κ 0.31–0.37, system τ 0.87–0.94 on TREC DL 2019–2023 · E4 · judging · 2024 · VERIFIED · S-K1-04
- CL-K1-5 · Manual vs LLM τ falls to 0.51 (top 20); under circularity to −0.40 (top 5); exploit run 5th vs 28th · E4 · judging · 2024–2026 · VERIFIED · S-K1-05
- CL-K1-6 · Pairwise judge position consistency 65% (GPT-4), 77.5% few-shot; swap-both mitigation · E4 · judging · 2023 · VERIFIED · S-K1-06
- CL-K1-7 · Pooling bias toward title-word documents grows with collection size · E4 · ground truth · 2007 · VERIFIED (abstract) · S-K1-09
- CL-K1-8 · A fixed corpus isolates retriever effects on agent accuracy (55.9% → 70.1% with a stronger retriever) · E4 · agent eval · 2025 · VERIFIED (abstract) · S-K1-10
- CL-K1-9 · At 25 slices, 80%-power non-inferiority passes a neutral release ≈ 0.4% of the time; ≈ 830 queries per slice at δ = 1 point, σ_d = 0.067, β = 0.004 · E5 · statistics · 2026-11-30 · derived · this note

### Glossary

- **Gate class (D, N, P, M, A, X, K):** the evidence tier an artifact kind requires (D2).
- **Eval frame:** a frozen, retained evaluation corpus/release binding R, K, M and region (open-index, closed-corpus, as-of).
- **Diff-first evaluation:** replay both versions on one frame and judge only the changed (query, content) pairs.
- **Judgment vs label:** a judgment is an LLM verdict (strata and predictions), and a label is a human verdict in the label store.
- **Δ-rectifier / Δ-agreement:** the human-labelled correction of a judge's paired difference, and the judge's sign agreement with human Δ over past releases.
- **Circularity-sensitive release:** a release that introduces or changes an LLM in ranking, selection or verification.
- **Census check:** an exhaustive count over the whole slice, used for zero-tolerance properties.
- **dev / gate / sealed partitions:** query partitions for tuning, gating and overfitting detection.
- **Comparison adapter:** a retrieval adapter in the reference agent loop that calls another provider's API.

### Contracts

- CT-K1-1 `EvalSuite@v` + slice registry (extends CT-213 to retrieval/agentic) · K1 → runner, owners, K2 (new)
- CT-K1-2 `QuerySet@v` with provenance and partitions · K1 → suites, F6 (new)
- CT-K1-3 `EvalFrame` · K1 → runner, G5 pin pool, E1 retention roots (new)
- CT-K1-4 `Judgment` · K1 judging service → estimators, samplers (new; refines F6 `judge_verdict`)
- CT-K1-5 `EvaluationRequest` · artifact owners → K1 runner (new)
- CT-K1-6 gate record fields (adopts CT-214) · K1 → every activation CAS, K2, E5 (refines CT-214)
- CT-K1-7 judge registry entry · K1 → judging service, I4 gateway (new)
- CT-K1-8 calibration report · K1 → runner, owners (new)
- CT-K1-9 online quality aggregates · serving → K1, K2, H1, D3/C2 (new; refines CT-018/CT-088)
- CT-K1-10 comparison run record · K1 → RK-004 tracking, K4 (new)
- CT-K1-11 measurement report · K1 → OQ owners, B2 worksheet (new)
- CT-308, CT-314: K1 confirmed as harness producer
- CT-086 / CT-097 / CT-132: K1 added as producer (reasons `eval_audit`; gold renders; eval retention roots)

### Invariants

- Proposed: INV-K1-a (kind-matched gate class), INV-K1-b (judge and gold independence), INV-K1-c (evaluation numbers name slice, frame, suite, label source, estimator, CI, n, power), INV-K1-d (zero-tolerance properties are census), INV-K1-e (no tenant text in evaluation data without opt-in), INV-K1-f (per-slice gating, no weighted-mean gate), INV-K1-g (determinism canary).
- Refined: INV-101…106 (34_F6) extended from KE to retrieval and agentic evaluation; INV-3/INV-12 (activation carries a kind-matched gate record).

### Conflicts

- CF-K1-1 · `43_H4` D14 and `36_G2` D11 allow LLM-judge labels "calibrated on human samples" or a "1% human audit" to gate model changes. F5 and D6 require human-labelled diffs for M-class releases and for any circularity-sensitive release · X2 to reconcile (OQ-K1-1).
- CF-K1-2 · `12_B4`'s S-QC07 is listed as a gated slice. D3 makes freshness a census check on the latest release, because paired replays on month-old frames cannot measure freshness. Lane metrics (K2) carry the publication→searchable lag · X2.
- CF-K1-3 · Pins are ≤ 7 days (G1 B13), while K1 frames need ≈ 30–60 days. These are resolved as K1 retention roots on cold storage, not as public pins · G5 to confirm (OQ-K1-2).

### Open questions

- OQ-K1-1…OQ-K1-9 as listed under §Open questions (owners X2, G5, v0, X2, E1/C2, F6, K4, K2, H1).
- Resolves: OQ-226 (OQ-F6-1), OQ-276 (OQ-I2-9: K1 has no note), OQ-052/057 (method: D14 priority 1), OQ-055 (method), OQ-325 (method: D9).
- Assigns methods to: OQ-071, OQ-127, OQ-128, OQ-183, OQ-237, OQ-249, OQ-252, OQ-253, OQ-254, OQ-261, OQ-273, OQ-281, OQ-299, OQ-303, OQ-313, OQ-316, OQ-318 (D14 table).

### Risks

- RK-K1-1 · LLM judge unreliable among strong systems and under circularity · high / high · independence rule; human diffs; PPI · K1
- RK-K1-2 · Judge drift under a stable provider model name · medium / high · pinned versions; daily drift canary · K1, I4
- RK-K1-3 · Multiplicity false blocks lead to waiver culture · high / medium · power for multiplicity; top-up; waiver limits · K1, K2
- RK-K1-4 · Synthetic suites diverge from real agent queries · medium / medium · aggregate-distribution comparison; opt-in calibration (C2) · K1
- RK-K1-5 · Human label capacity below ≈ 20 h/day lengthens M/A gates · medium / medium · priority order; judge-only for P where allowed · K1
- RK-K1-6 · Competitor benchmarking blocked by terms · unknown / low · internal suites still gate; the Q-31 gap is then unmeasured · K1, K3
- RK-K1-7 · Frames expire before multi-release comparisons finish · low / low · monthly frames; label reuse by content_key · K1, G5
- Updates: RK-004 (measured monthly via CT-K1-10), RK-030 (D4 provenance), RK-173 (D4 partitions, regeneration), RK-151 (D14).

### Design inputs

- DI-K1-1 · Gate-class matrix (D2) · K1 → all artifact owners, X2
- DI-K1-2 · Frame modes and retention (D3) · K1 → G5, E1
- DI-K1-3 · Judge protocol (D5) and calibration (D6) · K1 → I4 (class `judge`), F6
- DI-K1-4 · Statistics (D7): paired non-inferiority, power for multiplicity, census hard checks · K1 → spec Part XII
- DI-K1-5 · v0 measurement campaign (D14) · K1 → owners, B2
- DI-K1-6 · Worksheet rows proposed: `k1_gated_slices` = 25, `k1_queries_per_slice` = 1,000, `k1_label_hours_per_day` = 20, `k1_label_s` = 60 (hypothetical), `k1_judge_tokens_per_pair` = 1,600, `k1_frames_retained` = 2, `k1_frame_days` = 60 · K1 → B2
- Discharges: DI-141 (retrieval evaluation discipline), DI-153 (K1 side), DI-354 (H5 slices), G2-DI-7 (D11 bake-off), DI-B4-4 (slice table with negative controls).
