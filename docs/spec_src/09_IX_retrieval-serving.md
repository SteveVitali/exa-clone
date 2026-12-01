# Part IX — Retrieval, ranking and serving

## §IX.0 Overview: the read path

**Role in HLD v2.** The serving plane turns one client request into one ranked, hydrated response bound to exactly one read set (§III.6). It reads two stacks it does not own: the web-index stack's published releases (§VIII.5) and the Knowledge Engine at `K_R` (§VII.5). It calls the shared model-serving plane for every encode, rerank and highlight score (§VI.3; CT-016). It owns no durable state: the request DAG is ephemeral, and jobs and derivations keep their own lifecycles (`41_H2` D2). The plane adds no stack and no new arrow class to HLD v2; it fills the five serving boxes of the component register (`Y13` §4.3; `Y8` §4.4).

**Paths.** The plane serves the interactive read path R1–R9 (§III.3; `Y13` §4.4.2) and the agentic path's tool calls (O4: each job tool call binds its own read set). The hop order is fixed (ADR-032 item 1; REQ-X2-45, §IX.2):

```
client ─▶ J1 gateway ─▶ H2 admit (503 before work) ─▶ H1 S0 normalise ─▶ H2 result cache ─hit─▶ deny filter ─▶ respond
                                                                              │ miss
            H2 bind {region, R, K_R, E_min, M} ◀──────────────────────────────┘
               ▼
            H1 classify + plan (RouterRelease in R) ─▶ H2 execute typed DAG (deadline, criticality, spans)
               ▼
            scatter T0/T1/T2 + class generators ─▶ H3 Fuse (merge → eligibility → collapse → fuse → bands → window)
               ▼
            content reads × W ─▶ H4 light ─▶ heavy ─▶ blend ─▶ H5 hydrate (deny re-check → highlights → entities) ─▶ serialise
DEEP: H2 Expand + H4 loop policy (pool-then-rerank, LlmSelect) under the same read set
AGENTS: H5 ContextPack is the only page-content input to I1, I2, I3, I5 (§X.1–§X.5)
```

**Component-register boxes** (`Y13` §4.3):

| Box | Row | Section | Principal contracts | Stage |
|---|---|---|---|---|
| Router / classifier | H1 | §IX.1 | CT-061, CT-062, CT-218, CT-219, CT-281, CT-286, CT-316 | S0 |
| Request runtime + result cache | H2 | §IX.2 | CT-027, CT-029, CT-038, CT-059, CT-065, CT-018, CT-221…226, CT-300 | S0 (`Expand` S2) |
| Candidate generation + fusion | H3 | §IX.3 | CT-030, CT-227…231 | S0 |
| Rerank cascade | H4 | §IX.4 | CT-232…237 | S0 (`LlmSelect` S2) |
| Hydration, highlights, ContextPack | H5 | §IX.5 | CT-088, CT-238…245 | S0 (`ContextPack` S2; entity joins S1) |

**Seams.** The wire contracts are Part I's (Search §I.6.1, Contents §I.6.2, Find Similar §I.6.3; the result-cache contract §I.3.6); this Part implements them and never re-lists fields. Query classes and the routing policy are §II.4's. Read sets, read modes and pins are §III.6's; the removal model is §III.10's; CT and INV rows are §III.15's and §III.14's. Numbers are Appendix H line ids (`H:<id>`, worksheet v4 · price book v2; REQ-X13-01). The entity-page renderer (CT-378) is §VIII.5's, the warm tier for `product` entities is §VII.5's, the model pools are §VI.3's, the citation index is §X.4's. This Part owns the exact-repeat result cache and the deep loops' `Expand` (§IX.2; ADR-033, ADR-032 item 3), the single `Fuse` order (§IX.3; ADR-035), the rerank and highlight geometry (§IX.4, §IX.5; ADR-036), and ContextPack (§IX.5). No plane-wide REQ is allocated to §IX.0.

**Labels.** Every mechanism in this Part is PROPOSED (E5) unless marked otherwise. Exa's disclosed mechanisms appear only in the reference-product notes (item 13) (Q-5, Q-14).

## §IX.1 Query understanding and routing

### §IX.1.1 Problem & product contract

- **In scope.** Router step R0 normalisation and the cache-key query projection; explicit-parameter parsing into hard constraints; cheap detectors; one query encode per execution and calibrated exemplar classification with abstention; temporal and language facets; the plan template with declared contingencies; the deep tiers' one LLM interpretation (`QueryInterpretation`, CT-219); the `RouterRelease` artifact and its gate.
- **Out of scope.** The class taxonomy and routing table (§II.4); executing the plan (§IX.2); fusion weights' semantics (§IX.3) and rerank depths (§IX.4), which the router only selects.
- **Assumptions.** Off-the-shelf models only (HD-9), so the router is not trained; exemplar kNN and scalar calibration are the learning budget. `type` is the client's tier choice (§I.6.1).
- **Hard part.** Picking a plan in ≤ 3 ms (`lite`) of CPU without ever turning a guess into a hard filter, while staying a pure function a replay can reproduce.

The router serves the Search contract (§I.6.1) and, through the deep tiers and `QueryInterpretation`, Answer (§I.6.4), Agent (§I.6.5) and the Websets preview (§I.6.6).

### §IX.1.2 Requirements

**Functional.**

- **REQ-H1-01 (MUST)** `stage: S0` H1 computes the plan as a pure function of (normalised request, read set, tenant policy). Given identical inputs on a non-generative tier, the plan is byte-identical. *Acceptance:* replay of a pinned request set yields identical `PlanTemplate` digests. *(source: `40_H1`; ADR-032)*
- **REQ-H1-08 (MUST)** `stage: S0` Hard constraints in a plan are copied verbatim from explicit request fields. No hard-constraint value originates in model or LLM output. Inferred constraints are soft priors or added generators only. *Acceptance:* a mutation test injecting inferred values never changes `hardFilters`; S-QC13 filter violations = 0. *(source: `40_H1`; ADR-032, ADR-038)*
- **REQ-H1-12 (MUST)** `stage: S0` The plan's tier profile comes only from `type` (with the `11_B1` aliases). The router never escalates to or demotes from a deep loop. An enumeration on synchronous Search carries `RESULTS_NOT_EXHAUSTIVE`; near-me without coordinates carries `LOCATION_UNRESOLVED`. *Acceptance:* plan audit of profile vs `type`; S-QC06 sync notice. *(source: `40_H1`; ADR-032)*
- **REQ-H1-03 (MUST)** `stage: S0` S0 normalisation changes only Unicode form, whitespace and quote style, preserves case and tokens, and emits `normalizedRequestKey` covering every hard parameter, `type`, profile, contents options and region. *Acceptance:* property test over S-QC02 identifiers; key-coverage test per parameter. *(source: `40_H1`; ADR-032, ADR-033)*
  - *Amended by ADR-033 item 1:* the key is the one `ResultCacheKey` defined there, which REQ-H1-03 cites instead of restating; the per-parameter key-coverage test is part of this acceptance.
  - *Amended by O4 review (O4-separation-10, O4-consistency-4):* "S0" here is router step R0 (§IX.1.6; §D.3), not build stage S0.
- **REQ-H1-04 (MUST)** `stage: S0` The result-cache lookup precedes query embedding and classification. *Acceptance:* trace shows zero encoder spans on cache hits. *(source: `40_H1`; ADR-032, ADR-033)*
- **REQ-H1-05 (MUST)** `stage: S0` Every dense probe uses a query vector from the probed view's `(model_id, instruction_id, dims)`. A read set binds one model set, so H1 encodes once per execution. *Acceptance:* the FS-20 drill; a plan-audit check of encoder/view pairs. *(text as amended by ADR-018 item 1)* *(source: `40_H1`; ADR-018)*
- **REQ-X2-40 (MUST)** `stage: S0` One encode per execution. M is complete only with a space-keyed `RouterRelease` (and `FusionPolicy` where CC is enabled), each P-gated. *Acceptance:* a plan audit across a migration finds one encode per trace, and the checker refuses an incomplete M_B. *(source: `59_X2`, was X2MM-11 in `model-migration`)*
- **REQ-H1-07 (MUST)** `stage: S0` Class detection is calibrated, with an explicit `abstained` outcome. Abstention selects the generic hybrid baseline; a top-2 margin below τ_u selects the capped union. *Acceptance:* calibration reliability curve per release; plan audit on abstained queries. *(source: `40_H1`)*
- **REQ-H1-09 (MUST)** `stage: S0` The query-language result filter applies only when the class is not language-neutral, the language-ID confidence ≥ τ_lang, and `lexicalText` has ≥ 3 alphabetic tokens. The decision and its reason are recorded. *Acceptance:* short-query and identifier controls return results in all languages. *(source: `40_H1`; ADR-038)*
- **REQ-H1-10 (MUST)** `stage: S0` Temporal expressions resolve against `t_req` and an assumed time zone (the country's single zone, otherwise UTC widened by ±14 h) to a publication-clock interval at a grain, applied as a soft prior. `maxAgeHours` and `snapshotAsOf` are never inferred. *Acceptance:* a per-locale expression corpus; a check that no inferred field sets a live fetch or a snapshot bound. *(source: `40_H1`; ADR-032)*
- **REQ-H1-11 (MUST)** `stage: S0` `site:` and quoted spans are run as containment-gated generators. On zero exact hits they are relaxed once, with `RESTRICTIONS_RELAXED`, `path: /query` and `details.relaxed`. Body filters still apply. *Acceptance:* the S-QC02 negative control. *(source: `40_H1`; ADR-035)*
- **REQ-X2-46 (MUST)** `stage: S0` No plan's tier profile differs from the one `type` implies. `RESULTS_NOT_EXHAUSTIVE` / `LOCATION_UNRESOLVED` disclose the two named mismatches. *Acceptance:* a plan audit over 10⁴ sampled traces. *(source: `59_X2`, was X2SR-02 in `serving-runtime`)*
- **REQ-H1-13 (MUST)** `stage: S0` Adaptivity on `lite`/`auto` is expressed only as declared plan contingencies (`EXACT_HITS_ZERO`, `UNDERFILL`, `KE_EMPTY`, `GEN_TIMEOUT`, `ENCODER_DOWN`), each executed at most once within the tier deadline. *Acceptance:* the contingency-rate metric; no plan has an unbounded branch. *(source: `40_H1`; ADR-032)*
- **REQ-H1-14 (MUST)** `stage: S2` — generative rewriting runs only on deep tiers, which arrive at S2. Generative rewriting and expansion run only on deep tiers and agentic callers, through the `QueryInterpretation` schema, with guardrails: schema validation, verbatim must-keep spans, relevance ≥ τ_rel, diversity ≤ τ_div, original query retained, hard constraints re-attached. Every expansion type has a K1 ablation per release. *Acceptance:* guardrail unit tests; a prompt-injection corpus produces no hard-filter change. *(source: `40_H1`)*
- **REQ-H1-15 (SHOULD)** `stage: S1` — KE alias expansion needs the entity path (S1). KE alias expansion on `lite`/`auto` is rank-only or confidence-weighted and is served from the alias snapshot in the router release, without an RPC. *Acceptance:* S-QC05 recall with and without; zero added RPCs in traces. *(source: `40_H1`; ADR-027)*
- **REQ-H1-16 (SHOULD)** `stage: S0` QC-13 plans choose a filter strategy from per-release selectivity statistics, and fall back to "broad" (post-filter, over-fetch, re-check) when statistics are missing. *Acceptance:* S-QC13 recall by selectivity bucket; the missing-stats drill. *(source: `40_H1`; ADR-038)*
  - *Amended by REQ-G4-14 and INV-20 (O5 scenario review, O5-hybrid-2; `38_G4` D7):* per-release selectivity statistics choose only the plan's class and deadline; the shard chooses its filter strategy from exact counts (§VIII.3, §VIII.4), and statistics never choose a shard strategy or remove or widen a hard filter. "Broad" here names the plan class the router assumes when statistics are missing (a wider latency and recall budget), not a post-filter strategy chosen by the router. The acceptance's missing-stats drill checks the class and deadline, and REQ-G4-14's wrong-statistics test checks that only latency changes.
- **REQ-H1-19 (MUST)** `stage: S0` H1 degrades static or partial, never closed: last loaded router release on load failure, generic baseline on kNN failure, `ENCODER_DOWN` plan on encoder failure, original + `additionalQueries` on LLM failure; result-changing degradations carry `PARTIAL_RESULTS`. *Acceptance:* fault-injection drills (§10 [§IX.1.9]). *(source: `40_H1`; ADR-032)*
- **REQ-H1-22 (MAY)** `stage: S3` — its consumers (the Websets preview and the Agent planner) arrive at S3. The `QueryInterpretation` primitive serves the Websets preview (entity type + criteria) and the Agent planner under one versioned prompt and schema. *Acceptance:* I3/I2 reference CT-H1-2. *(source: `40_H1`)*
- **REQ-H1-02 (MUST)** `stage: S0` Every router tunable (exemplars, rules, grammar, LID model, calibration scalars, policy table, boilerplate registry, notice map) is packaged in one immutable, content-addressed `RouterRelease` that is released through K1's per-slice gate and named in the web release manifest. *Acceptance:* manifest schema check; gate record per release. *(source: `40_H1`; ADR-032)*

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-H1-06 (MUST)** `stage: S0` On `lite` and `auto`, H1 makes no model call other than the retrieval query embeddings, embeds neither `objective` nor rewrites, and spends ≤ 3 ms (`lite`) / ≤ 5 ms (`auto`) p99 CPU. *Acceptance:* span budget alarms; trace audit. *(source: `40_H1`; ADR-032)* → §IX.1.7, §IX.1.9, §IX.1.11
- **REQ-H1-17 (MUST)** `stage: S0` The routing-policy gate is regret against candidate plans, per slice (mean and p90) and worst slice. Class accuracy is reported but does not gate. *Acceptance:* the K1 gate log. *(source: `40_H1`)* → §IX.1.7, §IX.1.9, §IX.1.11
- **REQ-H1-18 (SHOULD)** `stage: S0` Online plan evaluation (shadow, and ε-exploration if ruled) runs only on traffic whose tenant policy allows eval logging, stays in region, and logs propensities. All other traffic contributes only aggregate drift counters. *Acceptance:* a ZDR-mode test with no raw query persisted; propensity log schema. *(source: `40_H1`)* → §IX.1.7, §IX.1.9, §IX.1.11
- **REQ-H1-20 (SHOULD)** `stage: S0` The worksheet's `query_tokens` includes the encoder's retrieval-instruction tokens, and a dual-encode factor is modelled for migration windows (REQ-B2-16 submission). *Acceptance:* an `assumptions.csv` delta. *(source: `40_H1`; ADR-018)* → §IX.1.7, §IX.1.9, §IX.1.11
  - *Amended by ADR-018 item 1:* the instruction tokens stay in `query_tokens`, and the dual-encode migration factor is deleted (DI-317's factor is retired).
- **REQ-H1-21 (SHOULD)** `stage: S0` The router exports per-region aggregate drift metrics: stage-decided mix, abstention rate, margin and top-similarity quantiles, contingency rates, fan-out per execution. *Acceptance:* K2 dashboard with alarms. *(source: `40_H1`)* → §IX.1.7, §IX.1.9, §IX.1.11

### §IX.1.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Executions routed | 4,460 exec/s mean; 11,151 exec/s peak (retrieval executions, all surfaces; cache hits excluded) | derived | the router runs once per execution after the cache, so CPU, not GPU, is the budget | `H:exec_total`, `H:exec_peak` · design point |
| `lite` routing allocation | 3 ms p50 (critical-path allocation, server-side) | role target | rules + one encode + kNN; no LLM, no second model call | `H:bud_lite_route` · design point |
| `lite` slack | 3 ms p50 against a 200 ms p50 target (worksheet v4: the content-read and fuse lines take 9 ms of v3's 12 ms; `70_X10` D13) | derived | an optimised LLM call (≈ 300 ms, CL-530) is excluded by arithmetic before any quality argument | `H:bud_lite_slack`, `H:slo_lite_p50` · design point |
| Query tokens per encode | 52 tokens (query + retrieval instruction, per execution) | hypothetical | one encode per execution; instruction tokens stay in the key cost (ADR-018 item 1) | `H:query_tokens` · design point |
| Query-encode GPUs busy | 0.837 GPUs mean (read sub-pool Q) | derived | the encoder is < 1% of the read pool; a cache hit saves it entirely | `H:read_busy_q` · design point |
| Shard RPCs per execution | 38.7 shards per execution | derived | the fan-out cap in the plan is a fleet decision, gated on cost (H1-FD-8) | `H:fanout_per_exec` · design point |

The exemplar index (14 classes × ≤ 10³ vectors, ≈ 57 MB fp32) and the filter-statistics sketch (≈ 240 MB per release per region) are note-level sizes (`40_H1` §2, D5), not worksheet lines; they drive no fleet decision.

### §IX.1.4 Interfaces / API

**Core entities.**
- *Normalised request:* `normText`, two query projections (`lexicalText` without operators and registered boilerplate; `denseText` in full) and the `FilterSpec` (CT-316).
- *QueryClassification* (CT-061): class distribution, margin, `abstained`, facets, the hard/soft constraint split, advisory `recommendedTier`; produced after binding (ADR-032 item 1).
- *PlanTemplate* (inside CT-062, typed by CT-223): generators, `FusionPolicy` (CT-228), `RerankPolicy` (CT-232), soft priors, contingencies, fan-out cap.
- *RouterRelease* (CT-218): the immutable bundle of every tunable, named by `router_release_id` in the web release manifest (CT-066; ADR-032 item 8).
- *QueryInterpretation* (CT-219): the deep tiers' schema-bound LLM output; it has no hard-constraint field.

| CT | Role here | What this component does with it |
|---|---|---|
| CT-027, CT-029 | consumes | reads `query`, `type`, `category`, filters, `userLocation`, `objective`, `additionalQueries`, `contents.*` (§I.6.1, §I.6.2) |
| CT-316 `FilterSpec` | produces | canonical, request-only hard filters and their digest; the cache key and every generator read it |
| CT-061, CT-062, CT-218, CT-219 | produces | classification, plan, release bundle, deep interpretation |
| CT-281 `CodeIntent`, CT-286 `package_demand` | produces | the code-context facet and its demand aggregate (§X.5) |
| CT-016 / CT-307 | consumes | the query-encode profile `(model_id, instruction_id, dims)` on the Q sub-pool (§VI.3) |
| CT-319 `FilterStatistics` | consumes | per-release selectivity for QC-13 class, tier and deadline; never a shard strategy (REQ-G4-14; realises CT-220; ADR-038; O6-ke-hybrid-4) |
| CT-063, CT-048 | triggers | maps contingencies to `RESTRICTIONS_RELAXED`, `RESULTS_NOT_EXHAUSTIVE`, `LOCATION_UNRESOLVED`, `PARTIAL_RESULTS` (§I.3.9) |
| CT-018 | produces | class and facet aggregates, no raw text |

The provisional ids in the REQ text map as CT-H1-1 = CT-218 and CT-H1-2 = CT-219.

### §IX.1.5 Data model

- **RouterRelease** (immutable, content-addressed; one per web release, carried by `R`): exemplar sets per encoder model (texts, vectors, labels), detector rules, temporal grammar, gazetteer snapshot id (KE alias and place snapshot), language-ID model, calibration scalars `{temperature, τ_abs, τ_u}` per encoder, policy table (including CT-228 and CT-232), boilerplate registry, notice map, gate record. Exemplars come from curated or opted-in evaluation sets, never raw production queries.
- **QueryClassification** (per execution, in the trace): projections, class distribution, margin, `stageDecided`, resolved time window `{clock, interval, grain, tzAssumed, widenedBy}`, language decision and reason, entity candidates, hard/soft split, `recommendedTier`, encoder list. Under ZDR the text fields are dropped.
- **Query-vector LRU** (per region, keyed on the encoder config id): ≈ 10⁶ entries; repeats skip the encode.
- Nothing is durable on the request path; the release is the only persisted artifact, and it lives in the segment store with its manifest (§VIII.5).

### §IX.1.6 High-level design

The router's pipeline steps are written R0–R4 (router steps; `40_H1` numbers them S0–S4). They are not build stages (§0.1.9; §D.3).

1. **Read (miss).** Router step R0 normalises (NFKC, whitespace, quote style; case and tokens preserved; operator parse) and emits the projections and `FilterSpec`. H2 looks up the result cache; on a miss H2 binds the read set.
2. Router step R1 copies explicit parameters into hard constraints verbatim and fixes the tier profile from `type`.
3. Router step R2's detectors find literals, identifiers, URLs, temporal and geo cues, language, and entity mentions (a bounded alias lookup from the release's snapshot).
4. Router step R3 encodes once with `M`'s encoder and runs calibrated exemplar kNN; abstention selects the generic hybrid baseline, and a small top-2 margin selects the capped union.
5. Router step R4 (deep tiers and agentic callers only) makes one schema-bound LLM call producing `QueryInterpretation`.
6. The policy table (a pure function of classification, tier, tenant policy and the bound `RouterRelease`) emits the `PlanTemplate` with its contingencies; H2 type-checks and runs it.
7. **Write (offline).** A new `RouterRelease` is built, passes K1's P-class gate, and ships as a manifest handle at the normal release cadence.

```
gateway ─▶ R0 normalise ─▶ [H2 cache] ─hit─▶ (no H1 model work)
                 │ miss ─▶ [H2 bind R, M]
                 ▼
   R1 explicit params ─▶ hard constraints (verbatim), tier from `type`
   R2 detectors ─▶ literals · ids · time · geo · LID · alias lookup
   R3 one encode (M) ─▶ exemplar kNN ─▶ calibrated classes / abstain
   R4 deep only: LLM ─▶ QueryInterpretation (no filter field)
                 ▼
   policy(RouterRelease) ─▶ PlanTemplate + contingencies ─▶ H2
```

```mermaid
flowchart TD
  GW[gateway] --> R0[R0 normalise]
  R0 --> RC{H2 result cache}
  RC -->|hit| OUT[respond, no model work]
  RC -->|miss| BIND[H2 bind R and M]
  BIND --> R1[R1 explicit params: hard constraints, tier]
  R1 --> R2[R2 detectors]
  R2 --> R3[R3 one encode + exemplar kNN]
  R3 --> R4{deep tier?}
  R4 -->|yes| LLM[R4 QueryInterpretation]
  R4 -->|no| POL[policy from RouterRelease]
  LLM --> POL
  POL --> PT[PlanTemplate to H2]
```

### §IX.1.7 Deep dives

**DD-1 — Hard from the request only, soft from inference.** Discharges REQ-H1-08, REQ-H1-09, REQ-H1-10 and the functional half of REQ-H1-06. *Invariant:* INV-109, INV-20. Inferred constraints (a date range, a language, a site) are wrong often enough that a filter would cost recall silently; as a prior they cost at most rank. The one gated exception is the query-language filter, applied only on a non-language-neutral class with confidence ≥ τ_lang and ≥ 3 alphabetic tokens, with its reason recorded (ADR-038). Temporal phrases resolve on the publication clock against `t_req` and an assumed zone, widened by ±14 h when the zone is unknown. *Chose* two-sided constraints; *switch when* a class's K1 slice shows the prior loses more than a filter would (not expected under HD-9).

**DD-2 — One encode, reused, and a pure plan.** Discharges REQ-H1-01, REQ-H1-05, REQ-X2-40, REQ-H1-06 and REQ-H1-20. *Invariant:* INV-107, INV-108, INV-11. The read set binds one `M`, so the router encodes once per execution with `M`'s encoder; that vector feeds kNN classification, every dense generator and entity search (ADR-018 item 1). Because the router configuration is inside `R`, a replayed request reproduces its plan, contingencies included. *Chose* exemplar kNN with scalar calibration and explicit abstention; *switch when* an off-the-shelf zero-shot classifier under ≈ 5 ms CPU passes the same regret gate (`40_H1` §11).

**DD-3 — The tier is a contract; adaptivity is declared.** Discharges REQ-H1-12, REQ-X2-46, REQ-H1-13, REQ-H1-17. *Invariant:* INV-8, INV-22, INV-21. `type` fixes latency and price; the router may vary the plan inside the tier but never escalates to or demotes from a deep loop (ADR-032 item 2). Adaptivity on `lite`/`auto` is a static plan with binary contingencies (`EXACT_HITS_ZERO`, `UNDERFILL`, `KE_EMPTY`, `GEN_TIMEOUT`, `ENCODER_DOWN`), each run at most once. Tier hints only add tiers (ADR-032 item 4). The gate is regret against candidate plans per slice, not class accuracy. *Chose* advise-and-disclose (`recommendedTier`, notices); *switch when* never on synchronous tiers, because a silent 4–10× latency change breaks INV-8.

### §IX.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Rules → calibrated exemplar kNN → abstain (chosen) | CPU-cheap, reuses the query vector, calibrated without training | a zero-shot model under ≈ 5 ms CPU wins the regret gate | ADR-032, ADR-060 |
| A trained router or cascade | wins on cost in the literature but needs training (HD-9) | HD-9 is lifted | ADR-060 |
| LLM query rewriting on `lite`/`auto` | ≈ 300 ms against 3 ms of `lite` slack (`H:bud_lite_slack`) | never on interactive tiers | ADR-032 |
| Infer hard filters from the query | silent recall loss on a wrong guess | never; inferred values stay priors | ADR-038 |
| Router config as a live feature flag | breaks ranking stability and replay | never; the router is a manifest handle | ADR-032 item 8 |
| Online ε-exploration on all traffic | privacy and region confinement | only opted-in traffic with propensities logged | ADR-064 |

### §IX.1.9 Failure modes & drills

| Fault | Detection (§IX.1.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Query encoder down in one region | encode error rate; `ENCODER_DOWN` rate | lexical + entity alias (+ lexical `fresh_window` under a time facet) with `PARTIAL_RESULTS`; LRU covers repeats; in-region failover only | INV-8, INV-10, INV-20 | H1-FD-1 |
| Migration half done: views on two models | manifest encoder list; plan audit | one `M` per read set; one encode per execution; never cross-probe | INV-108, INV-11 | H1-FD-2 |
| Bad exemplar refresh mislabels a class | regret on the class slice before publish; margin drift after | gate blocks; else a forward release with the previous handle | INV-12 | H1-FD-3 |
| Time-zone edge ("today" at 23:30 local) | temporal unit corpus; recency slice | widened soft time window keeps the item | INV-7, INV-109 | H1-FD-4 |
| Prompt injection in a deep query | schema rejects filter fields; guardrail drops low-similarity sub-queries | hard filters re-attached from the request | INV-109, INV-20 | H1-FD-5 |
| Language-ID error on a short query | apply rate by query length | confidence and length rule: no filter | INV-20 | H1-FD-6 |
| Contingency storm (`UNDERFILL` on 60% of `lite`) | contingency-fire rate; `lite` p99 | revert the tier-touch policy in a router release | INV-8 | H1-FD-7 |
| Fan-out blow-up (τ_u lowered) | fan-out per execution vs `H:shard_rpcs_peak` | the cap holds; gate on fan-out cost | INV-21 | H1-FD-8 |
| Router release fails to load | load error; cross-region skew > 1 release | keep the last loaded release; page | INV-8 | H1-FD-9 |

Drill ids `H1-FD-n` number the rows of `40_H1` §10 in order.

### §IX.1.10 Evolution

- **v0 (S0, one host).** Router steps R0–R2 as rules, a CPU query encoder, exemplar kNN for the S0 classes, no KE alias, no LLM; the release is a file beside the index.
- **Staged C0.** Build stage S1 adds KE alias expansion and the entity classes; build stage S2 adds `QueryInterpretation` for deep tiers; build stage S3 lets Agent and Websets consume it.
- **Design point.** Multilingual exemplar sets per language family; per-tier filter statistics; routine two-model migrations through one encode per execution.
- **100×.** The router stays CPU; the lever is fan-out per execution, which §IX.2 meets with tier-first routing.
- **Deliberately not built.** No LLM on `lite`/`auto`, no trained router, no inferred hard filter. A head-query interpretation cache waits for evidence of a real agent head (`40_H1` §11).

### §IX.1.11 Observability & evaluation

- **Metrics.** Per region and release: stage-decided mix, abstention rate, margin and top-similarity quantiles, contingency-fire rates, fan-out per execution, language-filter apply rate by length, encoder error rate, router-release skew across regions (REQ-H1-21).
- **SLIs.** The routing span is inside the tier latency SLIs of §II.6 (`lite` p50 ≤ 200 ms, p99 ≤ 600 ms; `auto` 1.0 / 2.5 s, server-side, gateway ingress to last byte). The router produces no freshness lane; Search inherits L1i and L2 through the bound release (§III.5).
- **K1 gate.** A `RouterRelease` is a **class P** artifact (policy scalars, exemplars, calibrators; ADR-065), gated on routing regret per slice and worst slice (REQ-H1-17), with per-release expansion ablations (§XII.1).

### §IX.1.12 Acceptance criteria, build stage & hardening hooks

Test layers are §XV.5's (L0 static … L7 load); D = deterministic, A = agentic.

| REQ | Stage | Acceptance outcome (fixture or run → result) | D/A | Test level (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-H1-01 | S0 | pinned request set replayed → identical `PlanTemplate` digests | deterministic | L1 unit/property | — |
| REQ-H1-08 | S0 | mutation test injecting inferred values → `hardFilters` unchanged; 0 filter violations | deterministic | L1 unit/property | S-QC13 |
| REQ-H1-12 | S0 | plan audit → profile always equals `type`; sync QC-06 carries its notice | deterministic | L1 unit/property | S-QC06 |
| REQ-H1-03 | S0 | property test → case and tokens preserved; one key-coverage test per parameter passes | deterministic | L1 unit/property | S-QC02 |
| REQ-H1-04 | S0 | cache-hit traces → zero encoder spans | deterministic | L4 integration | — |
| REQ-H1-05 | S0 | FS-20 drill + plan audit → every encoder/view pair matches | deterministic | L3 simulation | FS-20 |
| REQ-X2-40 | S0 | migration plan audit → one encode per trace; checker refuses an incomplete M_B | deterministic | L1 unit/property | — |
| REQ-H1-07 | S0 | release record → reliability curve present; abstained queries get the generic baseline | agentic | L6 evaluation | — |
| REQ-H1-09 | S0 | short-query and identifier controls → results in all languages | deterministic | L1 unit/property | — |
| REQ-H1-10 | S0 | per-locale corpus → no inferred field sets a live fetch or snapshot bound | deterministic | L1 unit/property | — |
| REQ-H1-11 | S0 | negative control → one relaxation with `RESTRICTIONS_RELAXED`; body filters still applied | deterministic | L1 unit/property | S-QC02 |
| REQ-X2-46 | S0 | audit of 10⁴ sampled traces → zero tier mismatches | deterministic | L6 evaluation | — |
| REQ-H1-13 | S0 | plan lint → no unbounded branch; contingency-rate metric emitted | deterministic | L1 unit/property | — |
| REQ-H1-14 | S2 | guardrail unit tests + prompt-injection corpus → no hard-filter change | deterministic | L1 unit/property | — |
| REQ-H1-15 | S1 | recall with and without alias expansion; traces → zero added RPCs | agentic | L6 evaluation | S-QC05 |
| REQ-H1-16 | S0 | recall by selectivity bucket; missing-stats drill → broad class and deadline; shard strategy mix unchanged (REQ-G4-14) | agentic | L6 evaluation | S-QC13 |
| REQ-H1-19 | S0 | fault-injection drills of §IX.1.9 → static or partial plan, never closed | deterministic | L3 simulation | — |
| REQ-H1-22 | S3 | I3 and I2 contract tests reference CT-219 | deterministic | L2 contract | — |
| REQ-H1-02 | S0 | manifest schema check → one `router_release_id`; gate record per release | deterministic | L0 static | — |
| REQ-H1-06 | S0 | span budget alarms → ≤ 3 ms / ≤ 5 ms p99 CPU; no extra model span | deterministic | L7 load/drill | — |
| REQ-H1-17 | S0 | K1 gate log → regret per slice and worst slice; accuracy not gating | agentic | L6 evaluation | — |
| REQ-H1-18 | S0 | ZDR-mode test → no raw query persisted; propensity log schema valid | deterministic | L4 integration | — |
| REQ-H1-20 | S0 | `capacity.py --check` → `query_tokens` includes instruction tokens | deterministic | L0 static | — |
| REQ-H1-21 | S0 | K2 dashboard → drift metrics present with alarms | deterministic | L4 integration | — |

**Part XIII walk REQs that exercise this section:** REQ-X1a-10 (hop order), REQ-X1b-04 (QC-03 attribute lexicon on `lite`/`auto`), REQ-X1e-10 and REQ-X1e-11 (one encode; space-keyed `RouterRelease` gate), REQ-X1-01 (walks as golden tests).

**Hardening hook** (`61_X4` §5.5, row "H1 routing"; §XV.3): *day-one hook* — the `RouterRelease` artifact behind its gate; *configured off at v0* — multilingual exemplars, per-tier filter statistics; *simulation proof* — routing determinism (INV-107) across N ≥ 2 replicas; *cashed in* — S9.

### §IX.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-522, as of 2026-11-29): query expansion lives inside the deep types; `useAutoprompt` is ignored and `resolvedSearchType` is deprecated.
> - **INFERRED** (CL-522, 2026-11-29): server-side rewriting on fast tiers appears retired, and the route is no longer exposed.
> - **UNKNOWN** (CL-522, 2026-11-29): how Exa classifies queries internally.

## §IX.2 Request runtime, latency and the result cache

### §IX.2.1 Problem & product contract

- **In scope.** Admission on execution units; read-set binding; the typed, versioned plan template and its one in-process executor; deadlines, scatter-gather, hedging, replica choice and coverage; the degradation lattice and `PARTIAL_RESULTS`; cancellation, memoisation and coalescing; the exact-repeat result cache; the deep loops' `Expand` operator; spans and explain-by-replay.
- **Out of scope.** What the plan contains (§IX.1); the gateway's tenant buckets and edge order (§XI.1); the binding rule's publication side and the serving directory (§VIII.5, CT-327); durable jobs (§X.4).
- **Assumptions.** The request DAG is ephemeral; nothing on the request path is durable (`41_H2` D2). Tier latency targets are server-side, gateway ingress to last byte (§II.6).
- **Hard part.** A ≈ 39-shard fan-out inside a 3 ms `lite` slack (`H:bud_lite_slack`, worksheet v4), where only 67.8% of executions see every shard inside its own p99, without ever degrading binding, hard filters or removal.

The runtime serves every interactive surface (§I.6.1–§I.6.4, job tool calls) and owns the result-cache contract of §I.3.6, the read-set token header (CT-059, CT-065) and the Snapshot read mode's execution (CT-038, C2).

### §IX.2.2 Requirements

**Functional.**

- **REQ-H2-01 (MUST)** `stage: S0` Every interactive request (Search, all tiers; Contents; Answer retrieval; Find Similar; job tool calls) executes as an instance of a versioned plan template through one executor, and every remote call goes through that executor. *Acceptance:* a trace audit finds no backend traffic without a parent executor span; templates are versioned artifacts. *(source: `41_H2`)*
- **REQ-H2-03 (MUST)** `stage: S0` Each request binds one read set at admission by the binding rule (the newest `R` activated on ≥ h_min replicas of every touched shard group) and never re-binds. *Acceptance:* the rollover-during-request and activation-skew tests; the trace audit shows one `R` and one `K` per trace (extends REQ-B3-06). *(source: `41_H2`; ADR-016, ADR-032, ADR-034)*
  - *Amended by ADR-034 items 1–3 and ADR-016 item 3:* H2 binds one `R` and one model set `M` (from the region's `model_set_target` cohort pointer); `R` is the newest release bindable for that `M` on `h_target = min(h_min(region), n_healthy_bindable(group))` in-sync replicas, floor 1; below h_min the group binds degraded with no hedge target and binding never stalls.
- **REQ-H2-10 (MUST)** `stage: S0` Every node is CORRECTNESS, REQUIRED_ONE_OF or DEGRADABLE. CORRECTNESS nodes have no fallback and fail closed. Each DEGRADABLE node declares a fallback and a reason code. *Acceptance:* a failure-injection matrix per node class: a hard-filter failure never yields unfiltered results; a heavy-rerank failure yields light order plus the reason. *(source: `41_H2`; ADR-035)*
- **REQ-X2-45 (MUST)** `stage: S0` The read path runs S0 → result cache → bind → classify → plan. S0 is release-independent, and CT-061 is produced after binding. *Acceptance:* traces show zero encoder spans on hits, and a classification timestamp later than the bind timestamp. *(source: `59_X2`, was X2SR-01 in `serving-runtime`)*
  - *Amended by O4 review (O4-separation-10, O4-consistency-4):* "S0" here is router step R0 (§IX.1.6; §D.3), not build stage S0.
- **REQ-X2-47 (MUST)** `stage: S0` One result-cache key (ADR-033 item 1) covers every field that can change the response, includes `tenant_id` and (R, M), and excludes the deny epoch. *Acceptance:* a key-coverage test per parameter; a remove-then-read test. *(source: `59_X2`, was X2SR-03 in `serving-runtime`)*
- **REQ-H2-16 (MUST)** `stage: S0` The exact-repeat result cache keys on the canonical request with every option and profile, the tenant, the policy class, the freshness policy, the template version and the bound `R`. It is reachable only by requests that bound the same `R`, filters every hit against the current deny set, bypasses live-fetched content, and lives ≤ min(hot retention of `R`, `result_cache_ttl_s`). *Acceptance:* remove-after-fill (a hit becomes a miss); a cross-tenant isolation test; a release-rollover miss test (extends REQ-B1-15). *(source: `41_H2`; ADR-033)*
  - *Amended by ADR-033 items 1–3:* the key is ADR-033 item 1's `ResultCacheKey` (it includes `tenant_id`, the tenant policy class and `(R, M)`, and never the deny epoch); an entry is reachable only by requests whose lookup evaluates the same `(R, M)`.
- **REQ-X2-33 (MUST)** `stage: S0` The exact-repeat result cache keys on (R, M). *Acceptance:* a cross-model-set cache-hit test finds zero hits. *(source: `59_X2`, was X2MM-04 in `model-migration`)*
- **REQ-H2-11 (MUST)** `stage: S0` `PARTIAL_RESULTS` carries `details.reasons` in both profiles and `details.coverage` in `extended` only, at most once per response, with a count (refines REQ-B1-33). *Acceptance:* schema tests per profile; an INV-18 compat validation. *(source: `41_H2`; ADR-037, ADR-038)*
- **REQ-H2-04 (MUST)** `stage: S0` The deadline is fixed at gateway ingress, propagated as remaining duration on every hop, checked at dequeue and at each stage, and an outgoing deadline never exceeds the incoming remaining time. *Acceptance:* injected clock skew of ±5 s changes no outcome; a hardcoded-timeout lint; a work-after-deadline metric per backend. *(source: `41_H2`)*
- **REQ-H2-05 (MUST)** `stage: S0` For every template, Σ stage caps on the critical path + `max_queue_ms` + the serialisation margin ≤ the tier deadline. *Acceptance:* a checker rule, plus a fault test in which every stage hits its cap and the response still meets the deadline (extends REQ-B1-35). *(source: `41_H2`)*
- **REQ-H2-06 (MUST)** `stage: S8 (simulation at S0)` — hedging needs N > 1 replicas. Shard RPCs carry sub-deadlines. Idempotent reads are hedged at the sliding p95 of their (backend, tier, shard group), only to replicas holding the bound `R`, with the loser cancelled. *Acceptance:* delay one shard and see a hedge and the deadline met (REQ-B2-10); hedges target only replicas listing `R`. *(source: `41_H2`)*
  - *Amended by ADR-079 item 8 (`71_X11` D5; REQ-X11-08, §VII.5):* H2 does not hedge or retry KE router calls; the KE hedges its partition RPCs internally, at the sliding p95, only to replicas with `w ≥ t`, within its own 5% per-region budget.
- **REQ-H2-07 (MUST)** `stage: S8 (simulation at S0)` — the hedge budget needs N > 1 replicas. Hedges are limited to ≤ `hedge_extra_frac` of RPCs per backend by a token budget, run at lower criticality, and are disabled when the backend signals overload or the region sheds deep traffic. Heavy rerank and live fetch are never hedged. *Acceptance:* the hedge ratio stays ≤ budget under an N−1 replica fault at peak load. *(source: `41_H2`; ADR-034)*
- **REQ-H2-08 (SHOULD)** `stage: S8 (simulation at S0)` — replica choice needs N > 1 replicas. Replica choice uses EWMA service time and piggybacked queue length, with latency-induced probation and shadow probes. *Acceptance:* a slowed replica's share falls below 10% within 30 s and recovers after the fault clears. *(source: `41_H2`)*
- **REQ-H2-09 (MUST)** `stage: S8 (simulation at S0)` — scatter coverage needs N > 1 shards per tier. Scatter returns after the tier's minimum coverage plus a bounded adaptive wait, or at the stage cap. Coverage is computed per tier in documents of `R`. *Acceptance:* a coverage-accounting test with known shard sizes. *(source: `41_H2`)*
- **REQ-X2-48 (MUST)** `stage: S8 (simulation at S0)` — the health clamp acts only with N > 1 replicas per shard group. Binding uses h_min per region with the health clamp. Below h_min, the group binds at h = n_healthy with no hedge target and `binding_degraded` in the span and the token. *Acceptance:* second-region N−1 and 2-of-3 primary drills never stall binding, never mix releases, and alarm. *(source: `59_X2`, was X2SR-04 in `serving-runtime`)* *Rewritten by ADR-074 item 7*
- **REQ-H2-13 (MUST)** `stage: S0` Cancellation is interest-counted: a shared node is cancelled only at interest zero or root cancellation; remote calls receive a cancel; aborted or failed memo entries are evicted. *Acceptance:* REQ-A6-10's test (cancel one of two branches sharing the query embedding; the other completes); a work-after-cancel metric. *(source: `41_H2`)*
- **REQ-A6-10 (MUST)** `stage: S0` The request runtime implements shared-dependency cancellation ownership: reference-counted interests, abort only on the last release or root cancellation, and eviction of failed or aborted attempts. *Acceptance:* the H2 test cancels one of two branches sharing a query embedding, and the other branch completes (A6-111). *(source: `08_A6`)*
- **REQ-H2-14 (MUST)** `stage: S0` Within a request, identical node invocations under the bound read set run once. Hydration reuses rerank's content reads. *Acceptance:* the trace shows one `EncodeQuery` per request and content GETs ≤ the distinct `obs_id`s read. *(source: `41_H2`)*
- **REQ-X10-14 (MUST)** `stage: S0` Lite's request plan has a content-read stage before the light rerank, budgeted `H:bud_lite_content`. It reads only from the regional content cache and has a 15 ms soft cap, after which unread slots keep their fused rank with reason `content_partial`. Hydration reuses the stage's reads (REQ-H2-14), and T0 content is pinned in the content cache. *Acceptance:* a plan lint shows the content edge and its budget for lite (REQ-A4-03); a cache-restart test shows `content_partial` slots and no lite deadline miss; trace content GETs ≤ distinct `obs_id`s. *(source: `70_X10` D13; ADR-078 item 10)*
- **REQ-H2-15 (SHOULD)** `stage: S0` Identical concurrent requests (same result-cache key) coalesce onto one execution, kept alive by interest counting. Each caller is metered in full. *Acceptance:* 50 concurrent identical requests cause one execution and 50 metering events. *(source: `41_H2`)*
- **REQ-H2-17 (MAY, C1)** `stage: S4` Session-scoped semantic candidate reuse: re-rank the cached candidates of a near-duplicate query in the same session and `R`. Opt-in, disclosed in `extended`, disabled for QC-02/07/08 and on any hard-parameter difference. *Acceptance:* a ranking-stability test with the feature off; the disclosure field present when it is on. *(source: `41_H2`)*
- **REQ-H2-18 (MUST)** `stage: S0` System admission (`admit()`, CT-H2-6) admits execution units against an adaptive per-region limit with criticality partitions (floors: interactive 0.80, deep 0.15, jobs/batch 0.05) and sheds with `503 SERVICE_OVERLOADED` before any work, in the order batch → deep → auto → lite above the floors. *Acceptance:* an overload test shows goodput held and the shed order respected; shed requests show zero downstream spans. *(source: `41_H2`)*
  - *Amended by O5 scenario review (O5-hybrid-17; `41_H2` DD4):* the adaptive limit is estimated from latency (Vegas- or gradient-style), never configured statically, and unused partition share can be borrowed. The per-class execution-unit weights are PROPOSED in `41_H2` DD4 and calibrated from K4's per-stage costs; they enter the worksheet with DI-321, which is unapplied (OQ-452), so this Part quotes no weight beyond "a deep request is 15 executions".
- **REQ-H2-19 (MUST)** `stage: S0` Every internal call carries ExecContext (CT-H2-1), including criticality. Backends drop work at dequeue when the remaining time is less than their expected service time, and the model gateway maps criticality to priority and remaining time to a queue timeout. *Acceptance:* a doomed-request test at each backend type. *(source: `41_H2`)*
- **REQ-H2-20 (MUST)** `stage: S0` Only the SDK retries whole requests. The executor does not retry shard or model calls (it hedges once or falls back), honours `OVERLOADED_DONT_RETRY`, and applies client-side adaptive throttling per backend. *Acceptance:* an amplification test shows ≤ 3.15 attempts per logical shard call under a failing backend. *(source: `41_H2`)*
- **REQ-H2-21 (MUST)** `stage: S0` Per-tenant isolation: per-tenant caps on EU in flight (default ≤ 10% of the region limit), a per-execution shard cost cap with coverage, and tenant-keyed caches and coalescing. *Acceptance:* one tenant flooding deep requests leaves another tenant's auto p99 within SLO. *(source: `41_H2`)*
  - *Amended by O4 review (O4-coverage-10, O5-end-to-end-16, O5-hybrid-18):* "EU" in this verbatim text is the execution unit, written XU everywhere else in this Part (§IX.2.4). It is not a region: Q-43(c) removed the EU from the spec (REQ-X7-04).
- **REQ-H2-24 (MUST)** `stage: S2` — `Expand` (the deep loops) is an S2 exception of §XV.2. Deep-lite and deep loops run as append-only expansions of one instance under one read set, with search, token and deadline budgets. The loop stops when remaining < p95(one iteration) + the synthesis reserve, with `PARTIAL_RESULTS{loop_budget}`. *Acceptance:* budget-injection tests (extends REQ-B1-38); the trace shows one `R`. *(source: `41_H2`; ADR-032, ADR-036)*
  - *Amended by ADR-036 item 6:* each sub-search reuses the auto template's retrieval, fusion and light stages; the heavy stage runs once per round over the pool; one read set; budgets reserved per round.
- **REQ-H2-25 (MUST)** `stage: S0` A query fingerprint that correlates with shard crashes is quarantined (no hedge or retry) for a configured period, and new template versions roll out behind canary gating. *Acceptance:* a crash-injection test where hedges do not multiply crashes. *(source: `41_H2`)*
- **REQ-H2-02 (MUST)** `stage: S0` Templates pass the seven §5.3 [§IX.2.7] checks (totality, single I/O boundary, read-set typing and encoder/view compatibility, correctness placement, additive baseline with rescoring, deadline safety, hedge eligibility) before release. *Acceptance:* the checker rejects one negative fixture per rule. *(source: `41_H2`)*
- **REQ-X2-56 (MUST)** `stage: S0` Under region state FROZEN, every Search response carries `INDEX_FROZEN{since, region}` (and every Contents response in `extended`). *Acceptance:* the K2-1 drill. *(source: `59_X2`, was X2SR-12 in `serving-runtime`)*
- **REQ-X2-58 (MUST)** `stage: S0` Search's `maxAgeHours` test uses `t_seen = max(t_fetch, t_verified)` from the bound release. *Acceptance:* a byte-identical refresh triggers no live fetch. *(source: `59_X2`, was X2SR-14 in `serving-runtime`)*
- **REQ-H2-23 (SHOULD)** `stage: S0` An explain mode replays a request against its read-set token within retention and reports, for a named URL, the generators, ranks and dropping node. It refuses when `R` is no longer retained. *Acceptance:* a fixture where a URL is dropped by a hard filter is explained exactly. *(source: `41_H2`)*
  - *Amended by O5 scenario review (O5-hybrid-6; `41_H2` D12):* "within retention" means the hot window of `R` (900 s; §IX.2.7 DD-2) at C0 and C1, or pin retention at C2 (Snapshot pins). Outside it the replay refuses with `RELEASE_NOT_RETAINED` semantics and never explains against another release (INV-8). A day-old question is answerable only from a retained release (a C2 pin) or from the fusion explain record (CT-231; REQ-H3-23) and a kept span (REQ-H2-22).

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-H2-12 (SHOULD)** `stage: S0` The partiality SLO (`slo_partial_lite`, `slo_partial_auto`) is measured per region per hour and alarmed. *Acceptance:* the K2 metric exists; an alarm test. *(source: `41_H2`; ADR-037)* → §IX.2.7, §IX.2.9, §IX.2.11
- **REQ-H2-22 (MUST)** `stage: S0` Every node emits a span (CT-H2-5). Traces with errors, partial results, > p99 latency or hedges are kept at 100%, the rest sampled; no raw query or content is kept under ZDR. *Acceptance:* the span schema validates; a ZDR trace contains no query text. *(source: `41_H2`)* → §IX.2.7, §IX.2.9, §IX.2.11
- **REQ-H2-26 (MUST)** `stage: S0` Executor overhead (scheduling, memo, spans) stays ≤ 2 ms p50 per lite request and ≤ 5 ms per auto request. *Acceptance:* span self-time on the K1 load test. *(source: `41_H2`)* → §IX.2.7, §IX.2.9, §IX.2.11

### §IX.2.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Executions at peak | 11,151 exec/s (retrieval executions, all surfaces) | derived | admission counts execution units, not requests: a deep request is 15 executions on one bill | `H:exec_peak` · design point |
| Fan-out | 38.7 shard RPCs per execution; 431,541 RPC/s at peak, all regions | derived | per-shard sub-deadlines and a budgeted hedge, not a bigger deadline | `H:fanout_per_exec`, `H:shard_rpcs_peak` · design point |
| All shards on time | 67.8% of executions (P(every touched shard within its own p99)) | derived | hedge at p95: ≈ 96% on time at ≈ 5% extra RPCs; derivation in §IX.2.7 DD-1 (`41_H2` DD1; CL-536) | `H:p_all_shards_on_time` · design point |
| `auto` p50 allocation | 525 ms of 1,000 ms (critical path, server-side); deadline 5,000 ms | role target | Σ soft caps 2,320 ms + 1,000 ms queue ≤ 5,000 ms (deadline-safety lint) | `H:bud_auto_sum`, `H:slo_auto_deadline` · design point |
| `lite` p50 allocation | 197 ms of 200 ms; deadline 1,000 ms | role target | Σ v3 stage caps 540 ms + the content stage's 15 ms soft cap + 250 ms queue = 805 ms ≤ 1,000 ms; executor overhead ≤ 2 ms comes out of the 3 ms slack | `H:bud_lite_sum`, `H:bud_lite_slack` · design point |
| `lite` content reads | 20,900 reads/s at the design point (inside `H:content_reads_per_s`); T0 content pinned in the regional content cache, 8.94 TB = 40% of it | derived | the `lite` content stage is cache-only and memoised; head-tier reads hit by construction (REQ-X10-14) | `H:lite_content_reads_per_s`, `H:content_cache_t0_pin_bytes`, `H:content_cache_t0_pin_fill` · design point |
| Result-cache hit | 5% of cacheable requests; TTL cap 600 s | hypothetical (K1 measures) | strict-`R` binding beats a stale-hit cache; caching cuts the mean, not p99 | `H:result_cache_hit`, `H:result_cache_ttl_s` · design point |
| Result-cache memory | 35.5 GB per region | derived | an in-memory cache per region is enough | `H:result_cache_bytes` · design point |
| h_min | 2 replicas per shard group, each region (v0: 1) | role target | bind the newest `R` on ≥ h_min replicas; below it, bind degraded | `H:h_min_primary`, `H:h_min_secondary` · design point |

**The `lite` p50 stage allocation** (worksheet v4; `41_H2` §5.4 as corrected by `70_X10` D13 and ADR-078 item 10; it answers §II.6's former `lite` budget marker, O5-hybrid-4, for this Part and gives REQ-A4-03 its `lite` content budget):

| Stage | p50 allocation | Cap and fallback | Line |
|---|---|---|---|
| admit | 5 ms | — | `H:bud_lite_admit` |
| route (R0–R4) | 3 ms | — | `H:bud_lite_route` |
| query encode | 10 ms | — | `H:bud_lite_qembed` |
| retrieve (T0 + T1 first) | 100 ms | T2 only by the `lite` T2 rule (§IX.2.6 step 5) | `H:bud_lite_retrieve` |
| fuse | 1 ms | — | `H:bud_lite_fuse` (DI-330) |
| content reads (cache-only, memoised) | 8 ms (PROPOSED) | soft cap 15 ms; on the cap, unread slots keep their fused rank with reason `content_partial` (REQ-X10-14) | `H:bud_lite_content` |
| light rerank | 20 ms | — | `H:bud_lite_light` |
| hydrate | 40 ms | misses for the returned top k are fetched here; reuses the content stage's reads (REQ-H2-14) | `H:bud_lite_hydrate` |
| serialise | 10 ms | — | `H:bud_lite_serialize` |
| **sum** | **197 ms** of `H:slo_lite_p50` 200 ms; slack 3 ms | | `H:bud_lite_sum`, `H:bud_lite_slack` |

The 3 ms slack is not the only margin: `bud_lite_hydrate` (40 ms) sits above `44_H5` §1.4's 15–35 ms estimate. If K2 measures the content stage above 8 ms, lowering `bud_lite_hydrate` is the fallback, and a RAM-resident rerank head for T0 is the switch option when the K1 `lite` slice shows a loss against a full-content replay (`70_X10` D13). The 3 ms slack is ratified as the default by Q-47(9) (ADR-080 item 17; ADR-078 item 10); its stage values stay PROPOSED until K2 measures them.

Hedge budget (≤ 5% per backend), stage caps, execution-unit weights, limiter floors and the partiality SLO are `41_H2` D4–D10 parameters; DI-321 registers them; worksheet v4 applies only the KE hedge budget (`H:ke_hedge_frac`, ADR-079 item 8), and the serving tier's rows stay unapplied (`capacity_output.md` DI table).

### §IX.2.4 Interfaces / API

**Core entities.**
- *Plan template* (CT-223): a versioned graph of typed operators with node classes (CORRECTNESS, REQUIRED_ONE_OF, DEGRADABLE), caps and fallbacks; a *plan instance* is one per request.
- *ExecContext* (CT-221): request id, tenant, region, read-set token, remaining deadline, criticality, hedge/attempt number, cancel id, trace parent, cost owner.
- *Read set* (CT-065): `{region, R, K_R, E_min, M}`, bound once at admission.
- *Execution unit (XU; the admission unit of REQ-H2-18; written XU so that it is not read as a region)* and the admission signal (CT-226).
- *Result-cache entry*, keyed by ADR-033 item 1's `ResultCacheKey`.

| CT | Role here | What this component does with it |
|---|---|---|
| CT-027, CT-029, CT-031 | consumes | runs Search, Contents and Answer retrieval as plan instances (§I.6.1, §I.6.2, §I.6.4) |
| CT-065, CT-059 | produces | mints the read-set token at bind; returns it in `x-<P>-release` |
| CT-221 `ExecContext` | produces | the envelope on every internal call |
| CT-222 shard query RPC (with CT-300 `LexicalQuery`) | produces (G5 implements) | multi-view, multi-heap top-n from `R`; coverage; `RELEASE_NOT_LOADED`, `OVERLOADED_DONT_RETRY` |
| CT-223 plan-template schema and type rules | produces | the seven checks run at template release |
| CT-224 `PARTIAL_RESULTS` details | produces | reasons in both profiles, coverage in `extended` (refines CT-048) |
| CT-225 node spans | produces | spans at every node; `binding_degraded` attribute; no raw text under ZDR |
| CT-226 admission signal, `admit()` | produces | J1 calls it after the tenant bucket, before any work |
| CT-038 Snapshot read mode | produces | executes QC-14 reads at C2 |
| CT-327 serving directory, CT-066 manifest, CT-071 deny set | consumes | binding inputs and the deny filter at every cache read |
| CT-016 | consumes | remaining deadline as queue timeout; criticality as priority |
| CT-018 | produces | ZDR-safe demand aggregates after the response |

The provisional ids map as CT-H2-1…6 = CT-221…226.

### §IX.2.5 Data model

All in memory; nothing on the request path is durable.
- **Plan template:** `{template_id, version, tier, classes, nodes[], edges[], deadline_ms, max_queue_ms, caps, partial_policy, cache_policy, checker_digest}`; released with the routing policy through K1.
- **Plan instance:** read set, monotonic `deadline_at`, node states, `memo[(op, canonical params, input digests) → future]`, `interest[key → count]`, partial ledger, cost ledger `{XU, shard_rpcs, gpu_ms, content_gets, live_fetches}`.
- **Result-cache entry (per region):** key per ADR-033 item 1; value `{ranked (doc_key, obs_id), serialised payload, notices, R, M, created_at}`; lifetime ≤ min(hot retention of `R`, `result_cache_ttl_s`). ZDR tenants never populate or hit it (ADR-033 item 2).
- **Coalescing table (per region, per tenant):** cache key → shared instance and interest count, alive only in flight.
- **Latency statistics** per backend × tier × shard group × replica (sliding histograms, EWMA, queue length, probation); **budgets** (hedge token bucket per backend, per-tenant XU in flight); **quarantine list** (query fingerprint → blocked-until).

### §IX.2.6 High-level design

1. **Ingress and admit.** J1 stamps the request id and ingress time and checks the tenant bucket; `admit(class, XU, tenant)` grants or sheds with `503` before any work, in the order batch → deep → auto → lite above the floors.
2. **Cache.** H1's router step R0 builds the key; a hit is filtered against the current deny set (a suppressed member makes it a miss); otherwise the request joins an identical in-flight execution or creates one.
3. **Bind.** Choose `R` and `M` by the binding rule, `K_R` from the manifest, `E_min` from the region's deny epoch; mint the token.
   - **Tenant-private corpora** (C3, S7; §XI.3; ADR-077 item 3; REQ-X9-05). On every tier except `lite` (ADR-080 item 16, Q-47(8): `lite`'s closed allow-list carries neither `corpora` nor `includePublic`, so either is `400 INVALID_REQUEST_BODY` in both profiles, and a key's `defaultCorpora` are skipped on `lite` with the warning `CORPORA_SKIPPED`, §I.6.1), a request that selects corpora also binds `TC: {corpus_id → v}`, once at admission, per corpus by ADR-034's rule over the corpus serving pool's in-sync replicas. Cursor pages and job tool calls bind their own `TC`. Corpus versions are not pinnable beyond the 900 s hot window. The result-cache and coalescing keys include `TC` (ADR-033 item 1 as amended by ADR-077), and a hit whose private members include a document deleted since is a miss (ADR-033 item 6(b) as amended; REQ-X9-13).
4. **Plan.** H1 classifies; H2 type-checks the template and starts the baseline generators speculatively.
5. **Execute.** Demand-driven DAG: scatter with sub-deadlines, hedges and coverage wait; class generators; `Fuse`; memoised content reads; light and heavy rerank; `Hydrate`; serialise. Deep tiers append `Expand` rounds to the same instance under the same read set.
   - **The `lite` content stage** (REQ-X10-14; ADR-078 item 10; `70_X10` D13). On `lite`, the light rerank window's reads come from the regional content cache only, inside `H:bud_lite_content` (8 ms) with a 15 ms soft cap; on the cap, unread slots keep their fused rank with reason `content_partial` in the trace and the response is unchanged (INV-8). Misses for the returned top k are fetched by `Hydrate`, which reuses the stage's reads (REQ-H2-14). The deny re-check still runs at hydration (INV-4). T0 content is pinned in the content cache (`H:content_cache_t0_pin_bytes`), so `lite`'s head-tier reads hit by construction. A 22-way read's p50 sits near the 97th percentile of one read, which is why `lite` can wait on cache-hit latency only.
   - **Corpus generators** (C3, S7; §XI.3.6; REQ-X9-06, -23, -24). H1 adds one lexical and one dense generator per selected corpus. Their RPCs go to the corpus serving pool, in parallel with the public scatter and inside its deadline. A corpus generator that misses its sub-deadline yields `CORPUS_PARTIAL`, and an explicitly selected corpus that cannot be read is an error naming it; neither is ever a silent public-only answer (INV-8).
   - **The `lite` T2 rule** (`41_H2` §5.4, lite budget table; O5-hybrid-12). `lite` scatters T0 + T1 first. It launches the T2 (NVMe) scatter only if T0 + T1 under-fill and the remaining time is ≥ p95(T2) + the downstream reserve, or speculatively when H1 flags a rare literal or a tail class; otherwise it skips T2 with `generator_skipped:tail_tier`. Both triggers are kept; the `lite` p99 slice guards them, with `35_G1` D6's promotion of long-list impact prefixes to RAM as the failure path (ADR-014 item 7, closing OQ-061). The worksheet's `tier_touch_t2` (0.7, E5) does not yet split this by tier class, so the 38.7 RPCs per execution (`H:fanout_per_exec`) and the 67.8% are derived from an E5 hypothesis; the split by class waits for the next worksheet regeneration.
6. **Respond.** Token header, notices, `searchTime`; metering event; demand aggregate; spans closed with tail-based retention.

```
J1 ─▶ admit(XU) ──503──▶ shed
        │
        ▼
   S0 key ─▶ result cache ─hit─▶ deny filter ─▶ respond
        │ miss / coalesce
        ▼
   bind {R, K_R, E_min, M} ─▶ plan (H1) ─▶ executor
        ├─ scatter ×≈47 (sub-deadline, hedge@p95 ≤ 5%, ARS, coverage wait)
        ├─ class generators (KE @K_R, geo, live)
        ├─ Fuse ─▶ content reads ×W ─▶ light ─▶ heavy ─▶ Hydrate
        └─ deep: Expand rounds (same R) ─▶ pool ─▶ heavy ─▶ LlmSelect
        ▼
   serialise (token, PARTIAL_RESULTS reasons) ─▶ respond · meter · spans
```

```mermaid
flowchart TD
  GW[J1 gateway] --> AD{H2 admit XU}
  AD -->|shed| E503[503 before work]
  AD --> S0[H1 S0 key]
  S0 --> RC{result cache R M tenant}
  RC -->|hit| DF[deny filter at read] --> OUT[respond]
  RC -->|miss| BIND[bind read set]
  BIND --> PL[H1 plan]
  PL --> EX[executor]
  EX --> SC[scatter with hedges and coverage]
  EX --> CG[class generators]
  SC --> FU[H3 Fuse]
  CG --> FU
  FU --> RR[H4 rerank]
  RR --> HY[H5 hydrate]
  EX --> XP[deep Expand rounds]
  XP --> FU
  HY --> SER[serialise and meter] --> OUT
```

### §IX.2.7 Deep dives

**DD-1 — The fan-out tail and what it costs to cut it.** Discharges REQ-H2-26 and the latency half of REQ-H2-06, REQ-H2-07, REQ-H2-09. *Invariant:* INV-110, INV-113. With 38.7 shards per execution, 0.99^38.7 = 67.8% of executions see every shard within its own p99. A hedge at the sliding p95 of (backend, tier, shard group), only to a replica holding the bound `R`, lifts that to ≈ 96% for ≈ 5% extra RPCs (CL-536). *Derivation* (`41_H2` DD1, recomputed at `H:fanout_per_exec` = 38.7): a hedged shard misses its sub-deadline D only when the original is late (q = 0.01 at the p99) **and** the hedge cannot finish in D − t_h, so q_h = q · r with r = P(service time > D − t_h). With D − t_h at the shard's p80, p90 or p95, r = 0.2, 0.1 or 0.05, and P(all on time) = (1 − q·r)^38.7 = 92.5%, 96.2% or 98.1%. The note's 91.1/95.4/97.7% were computed at 46.6 shards (O5-hybrid-5). A token budget caps it, and it switches off under overload, because at N−1 replicas T0 nodes run at ≈ 92% and hedges would push them past saturation (`41_H2` DD1). Replica choice by EWMA and queue length steers away from stragglers; coverage wait returns after the tier's minimum coverage. *Chose* budgeted p95 hedging plus ARS; *switch when* fan-out RPCs dominate cost (≈ 10× traffic), then tier-first routing and tied requests inside the shard service.

**DD-2 — One read set when replicas activate independently.** Discharges REQ-H2-03, REQ-X2-48, REQ-H2-24. *Invariant:* INV-11, INV-8, INV-10. Binding picks the newest `R` bindable for the bound `M` on `h_target = min(h_min(region), n_healthy_bindable)` replicas of every touched shard group, never re-binds, and the hot window (900 s) is ≥ 10× the longest deadline (90 s). Below h_min a group binds degraded with no hedge target, disclosed internally (`binding_degraded`) and on the wire only through its effects (ADR-034 item 3). Deep loops append to the same instance, so one deep request sees one release (ADR-032 item 3). *Chose* bind-once at admission; *switch when* never: re-binding mid-request mixes releases.

**DD-3 — Correctness never degrades; quality degrades loudly.** Discharges REQ-H2-10, REQ-H2-11, REQ-H2-12. *Invariant:* INV-112, INV-8, INV-4. Node classes are part of the template: binding, hard filters, deny, region and tenant checks are CORRECTNESS and fail closed; ≥ 1 baseline generator is REQUIRED_ONE_OF; every DEGRADABLE node declares a fallback and a reason code (`shard_timeout`, `generator_skipped:*`, `rerank_fallback:*`, `highlights_*`, `loop_budget:*`). The template checker's seven rules (totality; a single I/O boundary; read-set typing; correctness placement — `HardFilter` before any top-k, `DenyFilter` before the first cut and after `Hydrate`; additive baseline; deadline safety; hedge eligibility) run at release (REQ-H2-02). The partiality SLO keeps "degraded" from becoming normal. *Chose* a declared lattice; *switch when* never for CORRECTNESS nodes.

**DD-4 — Caching under a ≈ 60 s release cadence.** Discharges REQ-H2-16, REQ-X2-47, REQ-X2-33, REQ-H2-15. *Invariant:* INV-4, INV-11. The key evaluates `(R, M)` by the binding rule before binding, so a hit is a read of exactly one read set; the deny epoch is never keyed, and every hit is deny-filtered at read. Under Δ ≈ 60 s an entry lives 60–120 s, so the hit rate is ≈ 5% and executions rise ≈ 3.5% (ADR-033 item 3; CL-545). *Chose* strict-`R` hits over bounded staleness; *switch when* K1's measured exact-repeat gap distribution justifies an ADR amending RM-F (ADR-033 item 4).

**DD-5 — Interest-counted cancellation** (`41_H2` D7; O5-hybrid-16). Discharges REQ-H2-13 and REQ-A6-10. *Invariant:* INV-114, INV-6. Root cancellation cascades through the instance. A memoised node with several consumers (the query embedding feeds the exemplar classifier, three dense tiers and the KE entity vector) is cancelled only when its interest count reaches zero or the root is cancelled. A local abort is followed by a remote cancel RPC, aborted or failed memo entries are evicted, and work after cancel is metered per backend and alarmed (drill H2-FD-11). A client disconnect cancels the remaining synchronous SSE stages, never a durable job (§X.4). *Chose* interest counting; *deliberately not* tree cancellation that ignores sharing (it starves a live consumer, REQ-A6-10's case) or no cancellation (the losers of every race and timeout keep spending). *Switch when:* no switch stated (`41_H2` D7).

### §IX.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| One in-process executor over typed templates (chosen) | one place for deadlines, cancel, memo, spans; templates are diffable data | — | ADR-032 |
| Durable workflow engine for requests | checkpoints cost more than a seconds-long request; no replay value | never on the request path | ADR-032 item 3 |
| Mesh-level hedging and retries | a proxy hedge may not cancel the first try (CL-541); retries multiply (3⁵ = 243) | never; one retrying layer (the SDK) | — |
| Strict-`R` result cache (chosen) vs bounded staleness | staleness changes RM-F's newest-release guarantee for ≈ 5 points of hit rate | K1 measures a gap distribution that justifies it | ADR-033 |
| Semantic answer cache | changes results silently | C1 opt-in candidate reuse only (REQ-H2-17) | ADR-033 item 5 |
| h_min per region with a health clamp (chosen) vs stall below h_min | a stall turns a replica loss into an outage | — | ADR-034, ADR-016 |

### §IX.2.9 Failure modes & drills

| Fault | Detection (§IX.2.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| One T0 replica +200 ms | per-shard p99; hedge rate and win rate | hedge at p95 to a replica holding `R`; ARS; probation | INV-110, INV-8 | H2-FD-1 |
| Correlated cold start while another replica is out | hedge win rate collapses; partial rate | hedge budget off; coverage wait with `shard_timeout`; shed deep first | INV-113, INV-8 | H2-FD-2 |
| Read-GPU saturation | model queue depth; queue-timeout rejects | priority by tier; doomed calls rejected at the queue; heavy → light | INV-8 | H2-FD-3 |
| Release rollover mid deep request | trace audit: two release ids | bind once; hot window 900 s | INV-11 | H2-FD-6 |
| Hedge target lacks `R` | `RELEASE_NOT_LOADED` count | binding rule; never re-bind; counts as coverage | INV-11, INV-8 | H2-FD-7 |
| Replica deny epoch past `D_max` | epoch lag per replica | excluded from routing; region sheds if none left | INV-4 | H2-FD-8 |
| Query of death | crash-with-fingerprint correlation | quarantine the fingerprint (no hedge, no retry); canary templates | INV-113 | H2-FD-9 |
| Removal between cache fill and hit | remove-then-read test | read-time deny filter: hit → miss | INV-4 | H2-FD-10 |
| One consumer of a shared node cancels | sibling-fail count; work after cancel | interest counting | INV-114 | H2-FD-11 |
| Retry storm after a regional 503 | retry ratio; throttle rejects | `Retry-After`, jitter, adaptive throttle, `OVERLOADED_DONT_RETRY` | INV-113 | H2-FD-5 |
| Region loss doubles the survivor's load | in-flight XU at the limit | adaptive limit; shed order; affinity traffic fails over to the survivor at request level (ADR-056) | INV-10 | H2-FD-14 |

Drill ids `H2-FD-n` are the row numbers of `41_H2` §9.

### §IX.2.10 Evolution

- **v0 (S0, one host, one shard per tier).** The same executor, templates, binding, deadlines, `PARTIAL_RESULTS`, spans and result cache; hedging, ARS and the XU limiter are configured off.
- **Design point.** Scatter with sub-deadlines over ≈ 39 shards; budgeted hedging; ARS; adaptive limiter with criticality partitions; per-region h_min; the partiality SLO; tail-based span retention; explain by replay. Deep loops arrive at S2 (`Expand`).
- **10× and 100×.** Fan-out becomes the cost (`H:shard_rpcs_peak` = 431,541 RPC/s at the design point, so ≈ 4.3M at 10× and ≈ 43M at 100×; `41_H2` §10's 4.9M predates worksheet v2): tier-first and cluster routing to touch fewer shards, larger shards, two-level aggregation, tied requests, a per-query cost model in the limiter.
- **Deliberately not built.** Durable request DAGs, cross-region hedging (INV-10), a semantic answer cache at C0, speculative LLM calls on interactive tiers.

### §IX.2.11 Observability & evaluation

- **Metrics.** Per region, tier and backend: admission grants and sheds by class; queue time; per-stage latency histograms; hedge rate, win rate and budget use; work after deadline and after cancel; coverage; `PARTIAL_RESULTS` rate by reason (REQ-H2-12); result-cache hit rate (K1 measures the 5% assumption); coalescing ratio; `binding_degraded` duration and share; executor self-time (REQ-H2-26).
- **SLIs.** Tier latency and availability SLIs (§II.6; `H:slo_avail_interactive` 0.999, `H:slo_avail_deep` 0.995) and the partiality SLO (≤ 1% of `lite`, ≤ 0.5% of `auto` requests per region per hour; `41_H2` §5.4), owned by K2 (§XII.2). Freshness lanes are inherited through the bound release (L1i, L2; §III.5).
- **K1 gate.** Plan templates are released with the routing policy as **class P** artifacts; runtime and kernel changes are **class N** (equivalence certificate) (ADR-065; §XII.1).

### §IX.2.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome (fixture or run → result) | D/A | Test level (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-H2-01 | S0 | trace audit → no backend span without an executor parent | deterministic | L4 integration | — |
| REQ-H2-03 | S0 | rollover and activation-skew tests → one `R` and one `K` per trace | deterministic | L3 simulation | FS-02 |
| REQ-H2-10 | S0 | failure matrix per node class → hard-filter failure never unfiltered | deterministic | L3 simulation | — |
| REQ-X2-45 | S0 | traces → no encoder span on hits; classify timestamp after bind | deterministic | L4 integration | — |
| REQ-X2-47 | S0 | per-parameter key-coverage test + remove-then-read → pass | deterministic | L1 unit/property | — |
| REQ-H2-16 | S0 | remove-after-fill → miss; cross-tenant and rollover → miss | deterministic | L3 simulation | FS-10 |
| REQ-X2-33 | S0 | cross-model-set lookup → zero hits | deterministic | L1 unit/property | — |
| REQ-H2-11 | S0 | schema tests per profile → reasons in both, coverage in `extended` only | deterministic | L2 contract | — |
| REQ-H2-04 | S0 | ±5 s clock skew → no outcome change; hardcoded-timeout lint clean | deterministic | L3 simulation | — |
| REQ-H2-05 | S0 | checker rule + all-caps fault test → response within deadline | deterministic | L0 static | — |
| REQ-H2-06 | S8 (sim. S0) | delay one shard → hedge issued only to replicas listing `R`; deadline met | deterministic | L3 simulation | — |
| REQ-H2-07 | S8 (sim. S0) | N−1 replica fault at peak → hedge ratio ≤ budget; heavy and live fetch never hedged | deterministic | L3 simulation | — |
| REQ-H2-08 | S8 (sim. S0) | slowed replica → share < 10% within 30 s, then recovers | deterministic | L3 simulation | — |
| REQ-H2-09 | S8 (sim. S0) | known shard sizes → coverage counted in documents of `R` | deterministic | L1 unit/property | — |
| REQ-X2-48 | S8 (sim. S0) | second-region N−1 and 2-of-3 primary drills → binding never stalls or mixes releases; alarm fires | deterministic | L3 simulation | — |
| REQ-H2-13 | S0 | cancel one of two sharing branches → the other completes | deterministic | L3 simulation | — |
| REQ-A6-10 | S0 | shared query-embedding cancel test → sibling completes | deterministic | L3 simulation | — |
| REQ-H2-14 | S0 | trace → one `EncodeQuery`; content GETs ≤ distinct `obs_id`s | deterministic | L4 integration | — |
| REQ-X10-14 | S0 | plan lint → `lite` content edge with `H:bud_lite_content`; cache restart → `content_partial` slots, no `lite` deadline miss; content GETs ≤ distinct `obs_id`s | deterministic | L1 unit/property + L3 simulation | — |
| REQ-H2-15 | S0 | 50 identical concurrent requests → 1 execution, 50 metering events | deterministic | L4 integration | — |
| REQ-H2-17 | S4 | feature off → ranking stable; on → disclosure field present | agentic | L6 evaluation | — |
| REQ-H2-18 | S0 | overload test → goodput held; shed order kept; shed requests have no downstream span | deterministic | L7 load/drill | — |
| REQ-H2-19 | S0 | doomed-request test per backend type → dropped at dequeue | deterministic | L4 integration | — |
| REQ-H2-20 | S0 | failing backend → ≤ 3.15 attempts per logical shard call | deterministic | L3 simulation | — |
| REQ-H2-21 | S0 | one tenant floods deep → another tenant's auto p99 within SLO | deterministic | L7 load/drill | — |
| REQ-H2-24 | S2 | budget injection → one `R` per trace; `loop_budget` stop | deterministic | L3 simulation | — |
| REQ-H2-25 | S0 | crash injection → hedges do not multiply crashes | deterministic | L3 simulation | — |
| REQ-H2-02 | S0 | checker → one negative fixture rejected per rule (7) | deterministic | L0 static | — |
| REQ-X2-56 | S0 | K2-1 drill → `INDEX_FROZEN{since, region}` on every Search response | deterministic | L5 golden walk | — |
| REQ-X2-58 | S0 | byte-identical refresh → no live fetch | deterministic | L1 unit/property | — |
| REQ-H2-23 | S0 | hard-filter-drop fixture → explain names the dropping node | deterministic | L4 integration | — |
| REQ-H2-12 | S0 | K2 metric present; alarm test fires | deterministic | L4 integration | — |
| REQ-H2-22 | S0 | span schema validates; ZDR trace has no query text | deterministic | L2 contract | — |
| REQ-H2-26 | S0 | K1 load test → executor self-time ≤ 2 ms / ≤ 5 ms p50 | deterministic | L7 load/drill | — |

**Part XIII walk REQs that exercise this section:** REQ-X1a-10 (the canonical hop order), REQ-X1e-02 and REQ-X1e-13 (binding during a model switch), REQ-X1e-09 (dark reads outside the response path), REQ-X1c-09 (cancel id honoured end to end), REQ-X1-01 and REQ-X1-08.

**Hardening hook** (`61_X4` §5.5, row "H2 runtime"; §XV.3): *day-one hook* — `ExecContext`, read-set binding, deadlines, `PARTIAL_RESULTS`, spans; *configured off at v0* — scatter, hedging, ARS, the XU limiter; *simulation proof* — ≈ 39 shard RPCs (`H:fanout_per_exec`) with tail injection, the hedge budget (INV-113) and partial results; *cashed in* — S8.

### §IX.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-534, 2026-04-17): searches run as a typed, serialisable DAG with memoised diamonds, cascading cancellation and traces at every boundary.
> - **DISCLOSED** (CL-535, 2026-02-12): the "sub-200ms" figure was client-measured with ≈ 50 ms of network.

## §IX.3 Hybrid candidate generation and fusion

### §IX.3.1 Problem & product contract

- **In scope.** The generator contract every candidate source implements (CT-227); two-level fusion (score-merge inside a generator, rank fusion across generators); eligibility (hard filter and deny) inside `Fuse`; collapse keys and representatives; bands; the rerank window with reserved slots and the site cap; soft priors as extra lists; union mode; Find Similar's plan (C1); fusion explain records.
- **Out of scope.** Index internals and per-shard top-k (§VIII.1, §VIII.3, §VIII.4); near-duplicate clustering itself (§V.3); reranking (§IX.4).
- **Assumptions.** Lexical scores use release-global statistics (ADR-013); duplicate clusters and entity links arrive as R-bound metadata views (§VIII.5); fused scores are never exposed (§I.6.1).
- **Hard part.** Turning a few thousand items from lists with incomparable scores into ≈ 55 rerank slots, deterministically, so that a rare identifier only one generator finds still gets a slot and no duplicate or ineligible item consumes one.

The section serves the Search contract (§I.6.1) and Find Similar (§I.6.3).

### §IX.3.2 Requirements

**Functional.**

- **REQ-H3-02 (MUST)** `stage: S0` Every list consumed by one `Fuse` comes from the request's bound R and `K_R` (INV-11). *Acceptance:* the trace audit shows one release id across all generator spans. *(source: `42_H3`)*
- **REQ-H3-05 (MUST)** `stage: S0` Hard filters and the deny filter are applied to every merged list before rank assignment, collapse or any cut. *Acceptance:* the remove-then-read and S-QC13 fixtures show zero violations and no fused rank consumed by an ineligible item. *(source: `42_H3`; ADR-035)*
- **REQ-H3-09 (MUST)** `stage: S0` The C0 cross-generator function is weighted RRF computed as Σ w_g · ⌊2³²/(k + r_g)⌋ in u64, with 1-based ranks among eligible collapsed keys, absent keys contributing 0, k and weights from CT-H3-02. *Acceptance:* a golden-vector test across two language implementations gives identical bits. *(source: `42_H3`)*
- **REQ-A7-03 (MUST)** `stage: S0` The read path retrieves in parallel from at least two physically separate indexes, then runs one fusion and rerank stage. *Acceptance:* the request DAG has a retrieval node per index and a joint rerank (F10). *(source: `01_A7`)*
- **REQ-H3-01 (MUST)** `stage: S0` Every candidate source implements CT-H3-01 and declares `identity_space`, `scores_comparable`, `filters_applied` and coverage. *Acceptance:* a contract test per generator adapter rejects a list missing any declaration. *(source: `42_H3`)*
- **REQ-H3-03 (MUST)** `stage: S0` Within a generator whose `scores_comparable = release_global`, shard lists are merged by (score desc, `doc_key` asc) across tiers, and every touched tier is asked for the generator's full K. *Acceptance:* on a fixture, the merged top-N equals the exact top-N over the union of per-shard top-k_s. *(source: `42_H3`)*
  - *Amended by O5 scenario review (O5-hybrid-1):* the acceptance proves the merge exact over the union of per-shard top-k_s lists; it does not prove the merged list equals the global top-N. Capture of the global top-K is REQ-G3-07's bound (≥ 99.9%, dense) under the k_s rule (§IX.3.7 DD-1).
- **REQ-H3-04 (MUST)** `stage: S0` Lists with weaker comparability are fused as separate RRF inputs per tier. *Acceptance:* a fixture with per-tier statistics yields per-tier inputs in the explain record. *(source: `42_H3`)*
- **REQ-X2-49 (MUST)** `stage: S0` Hard filter and deny precede rank assignment, collapse and any cut inside `Fuse`. Collapse precedes rank assignment. *Acceptance:* a property test on random lists with ineligible and duplicate members. *(source: `59_X2`, was X2SR-05 in `serving-runtime`)*
- **REQ-H3-06 (MUST)** `stage: S0` Collapse keys are computed from R's metadata views: entity id for `represents` links, `cluster_id` for indexed clusters, else `doc_key`. Each list is deduplicated by key with ranks renumbered before fusion. *Acceptance:* a 21-copy cluster fixture gives the next document dense rank 2, not 22. *(source: `42_H3`; ADR-035)*
- **REQ-H3-07 (MUST)** `stage: S0` The representative of a collapsed key is the member with the highest member-level fused score, then the canonical, then the lowest `doc_key`. A filter-excluded canonical is never elected. *Acceptance:* the syndicator-filter fixture returns the syndicator's copy. *(source: `42_H3`; ADR-035)*
- **REQ-H3-08 (MUST)** `stage: S0 (extended alternates[] clause at S4)` — the `alternates[]` field in `extended` is C1 (§IX.3.10; §I.7). No response contains two items with the same `doc_key`, `cluster_id` or represented entity (INV-H3-b). *Acceptance:* an invariant check on 10⁵ replayed responses. *(source: `42_H3`; ADR-035)*
  - *Amended by ADR-076 item 1 (Q-44(a)):* no response contains two items with the same `doc_key` or represented entity. In `extended`, none share a `cluster_id`. In `compat`, items that share one are the expanded members of one key, with no per-key cap. *Acceptance:* the 10⁵-replay invariant check per profile; a syndicated-pair fixture returns both copies in `compat` and one copy plus `alternates[]` in `extended`.
  - *Amended by O6 review (O6-decomposability-3, O6-coverage-fidelity-10):* the S0 clause computes the member set that `compat` expands (the `alternates[]` set) and checks both copies in `compat` on the syndicated-pair fixture `H3-FX-1` (a CT-383 row: one story on two hosts, the copy a cross-host syndicated duplicate of the canonical). The `extended` clause (one copy plus the `alternates[]` field) is a second ticket at S4, with C1.
  - *Amended by ADR-080 (Q-46(a); item 1):* the ≤ 5 expansion cap is lifted. *Acceptance (added):* a syndicated fixture with 8 cross-host copies and `numResults: 10` (fixture `H3-FX-2`, a CT-383 row: one story on 9 hosts) returns all 8 after their representative in `compat`, and one result plus `alternates[]` (≤ 5) in `extended`.
- **REQ-H3-11 (MUST)** `stage: S0` Fused scores are never serialised to clients, never thresholded across plans and never compared across requests (INV-H3-c). *Acceptance:* a schema lint; a code search shows no consumer outside H3/H4. *(source: `42_H3`; ADR-038)*
- **REQ-H3-12 (MUST)** `stage: S0` The rerank window admits each baseline generator's top q_g keys before filling to W by the sort key. W = light depth × 1.1 (at least depth + 2), and `out_len` = 2W. *Acceptance:* a fixture where a lexical-only identifier at rank 3 reaches the window under k = 60. *(source: `42_H3`; ADR-036)*
  - *Amended by ADR-036 item 7:* light depth is `d_L = max(d_class, numResults)` and the rerank window is `W = max(d_L + 2, ⌈1.1·d_L⌉)` (55 on `auto`, 22 on `lite`, 110 at `numResults` = 100); REQ-H3-12 and `43_H4` D7 cite this one formula.
- **REQ-H3-13 (MUST)** `stage: S0` UNDERFILL is signalled when fewer distinct keys than the light depth survive eligibility and collapse, and it triggers the plan's contingency. *Acceptance:* the lite T0+T1 under-fill fixture touches T2. *(source: `42_H3`)*
- **REQ-H3-14 (MUST)** `stage: S0` Bands: band 0 (pinned deterministic sources) bypasses rerank; band 1 requires verified containment on the hydrated observation; H4 reorders only within bands; an empty declared band 1 raises `RESTRICTIONS_RELAXED`. *Acceptance:* QC-02 and QC-08 fixtures. *(source: `42_H3`; ADR-035)*
  - *Amended by ADR-035 item 4:* "verified containment on the hydrated observation" reads "verified by H4 at pair construction on the indexed observation's stored text".
- **REQ-H3-15 (MUST)** `stage: S1` — union mode serves QC-06 over entity generators (S1). Union mode (QC-06) emits a set ordered by (best rank, `entity_id`) with `exhaustive: false` unless a declared-scope predicate scan proves completeness; synchronous Search adds `RESULTS_NOT_EXHAUSTIVE`. *Acceptance:* an enumeration fixture. *(source: `42_H3`)*
- **REQ-H3-16 (SHOULD)** `stage: S0` Same-site window cap ⌈W/4⌉ per `site_id` (eTLD+1, full PSL including the private section); overflow to backfill; disabled for QC-01, entity-backed plans, ≤ 3-site `includeDomains`, `site:` literals and docs-site QC-09. *Acceptance:* a docs-site fixture shows overflow in the backfill, none dropped; a `github.io` fixture treats two users as two sites. *(source: `42_H3`; ADR-035)*
- **REQ-H3-17 (MAY)** `stage: S0` `SiteCrowd(m)` at display, executed after the heavy rerank, default off in `compat`. *Acceptance:* feature-flag test. *(source: `42_H3`; ADR-035)*
- **REQ-H3-18 (MUST)** `stage: S0` Soft priors enter fusion only as extra weighted lists from filter-variant heaps in the same shard RPC, never as score multipliers; at most 2 variant heaps per plan. *Acceptance:* a policy lint; a QC-07 fixture where a fresh item outside the base lists reaches the window. *(source: `42_H3`; ADR-032)*
- **REQ-H3-19 (MUST)** `stage: S0` A generator that cannot evaluate a request's hard filter is post-filtered at the broker before ranking with over-fetch, or the combination is refused per the category matrix. *Acceptance:* the geo listing plus date-filter fixture. *(source: `42_H3`; ADR-035)*
- **REQ-X2-55 (MUST)** `stage: S0` No explicit filter admits a document whose value for it is unknown, and the default language filter never excludes `und` or `zxx`. *Acceptance:* a K1 census (REQ-K1-05) with zero violations. *(source: `59_X2`, was X2SR-11 in `serving-runtime`)*
- **REQ-H3-20 (MUST, C1)** `stage: S4` Find Similar per D10 [§IX.3.7]: `GetVector` seed or the live-fetch path, doc vectors only, every tier, exclusions (source `doc_key`, source cluster, hostname-exact `excludeSourceDomain`), no fused score, `score` = calibrated cosine, p50 ≤ 150 ms with a stored source. *Acceptance:* the documented Find Similar shape plus a latency test. *(source: `42_H3`; ADR-018, ADR-035)*
  - *Amended by ADR-080 (Q-46(b); item 31; `76_X14` D2):* in `compat` the exclusions are the source `doc_key` and, with `excludeSourceDomain`, the source's hostname. The source's cross-host cluster members are not excluded, and the source `doc_key` is removed before the shard's tie collapse. `extended` also excludes the source cluster. *Acceptance (added):* the mobile-copy fixture `H3-FX-3` (a CT-383 row: a source whose indexed copy sits on another hostname, a mobile host) returns that copy in `compat`, and never the source `doc_key`. With `excludeSourceDomain: true`, a copy on the source's own hostname is excluded, and one on another hostname is not.
- **REQ-H3-22 (SHOULD, C1)** `stage: S4` CC on shard-completed scores (TM2C2) for the lexical + dense pair is enabled per class only behind a slice gate, with α keyed to `(space_id, lexical scoring version)`; a key mismatch falls back to RRF with a logged reason. *Acceptance:* a model-swap fixture falls back. *(source: `42_H3`; ADR-018)*
- **REQ-H3-23 (MUST)** `stage: S0` Every drop or demotion writes a CT-H3-05 explain record usable by REQ-H2-23, and suppression reasons never appear outside the tenant-safe trace. *Acceptance:* the hard-filter-drop explain fixture; a ZDR trace lint. *(source: `42_H3`)*
- **REQ-H3-24 (MUST)** `stage: S0` A collapse key with `members_seen` > 100 in one execution is not collapsed; the event is logged and alarmed. *Acceptance:* the giant-cluster fixture. *(source: `42_H3`)*
- **REQ-H3-26 (SHOULD)** `stage: S0` G1 scores with release-global statistics and supports multi-heap scans and (C1) ordinal completion; G4/G5 expose `cluster_id`/role, `host_id` and typed entity links as R-bound metadata views; G3 collapses exact cluster ties before the k_s cut. *Acceptance:* X2 interface check against those notes. *(source: `42_H3`; ADR-038)*

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-H3-10 (MUST)** `stage: S0` The fused order sorts by (band asc, fused_fx desc, min rank asc, representative `doc_key` asc) and is bit-identical across replicas, hedges and replays given the same arrived lists (INV-H3-a). *Acceptance:* REQ-B1-13's 1,000-query replay with injected hedges shows 100% identical orders. *(source: `42_H3`)* → §IX.3.7, §IX.3.9, §IX.3.11
- **REQ-H3-21 (MUST)** `stage: S0` K1 reports per class slice: window recall (recall@W against the post-rerank top-10 and the labelled relevant set), the reserved-slot share of the final top-10, the duplicate ratio, cap overflow that later wins, and the lexical-only/dense-only/hybrid ablation (REQ-B4-10). *Acceptance:* the fields are present in every release record. *(source: `42_H3`)* → §IX.3.7, §IX.3.9, §IX.3.11
- **REQ-H3-25 (MUST)** `stage: S0` Fusion CPU ≤ 1 ms p50 per execution on `auto` and `lite` at the design-point budgets. *Acceptance:* a microbenchmark on the §1.2 [§IX.3.3] item counts; span self-time in production. *(source: `42_H3`)* → §IX.3.7, §IX.3.9, §IX.3.11

### §IX.3.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Light depth | 50 candidates per `auto`-class execution; 20 on `lite` | role target | the rerank window W is sized from it | `H:cands_light_auto`, `H:cands_light_lite` · design point |
| Rerank-window over-fetch | 1.1 × light depth (W = 55 `auto`, 22 `lite`, 110 at `numResults` = 100) | role target | one formula for H3 and H4 (ADR-036 item 7); each slot is a content read and a light pair | `H:fuse_window_factor` · design point |
| Light pairs | 212,871 pairs/s mean (rerank-window over-fetch included) | derived | the rerank window, not the algorithm, sets fusion's downstream cost | `H:light_pairs_per_s` · design point |
| Content reads | 216,271 reads/s → 43,254 GETs/s behind the cache | derived | content reads × W are memoised and reused by hydration | `H:content_reads_per_s`, `H:content_gets_per_s` · design point |
| Metadata views | 1.92 B/doc (`cluster_id`/role, `host_id`, entity links), RAM on T0/T1 | derived | collapse and the site cap read R-bound views, never live state | `H:meta_view_bytes_per_doc` · design point |

Note-level figures (`42_H3` §1.2–§1.4, not worksheet lines): ≈ 2,626 shard-returned items per `auto` QC-04 execution; fusion arithmetic ≈ 0.1–0.3 ms; at k = 60 a key ranked ≤ 61 in two lists beats a single list's rank 1 (CL-555). DI-332's `rrf_k` and reserved-slot rows are unapplied in worksheet v3.

### §IX.3.4 Interfaces / API

**Core entities.**
- *CandidateList* (CT-227): one per (generator, execution), with identity space, score comparability, filters applied and coverage.
- *FusionPolicy* (CT-228): function, k, weights, CC pair (C1), reserved slots, W, bands, collapse, tie rule; carried in the `RouterRelease`.
- *FusedCandidateList* (CT-229): result keys, representatives, bands, per-generator provenance, internal fused score, drop statistics.
- *Collapse key*: `entity_id` for a `represents` link, else `cluster_id`, else `doc_key`.

| CT | Role here | What this component does with it |
|---|---|---|
| CT-227 `CandidateList` | consumes (every generator produces; CT-202 implements it for KE) | merges, filters, collapses and fuses |
| CT-228 `FusionPolicy` | consumes (authored in CT-218) | the only source of k, weights, slots and W |
| CT-229 `FusedCandidateList` | produces | input to H4 and the fallback order; representatives and `best_slot` to H5 |
| CT-230 `SimilarPlan` | produces | Find Similar at C1 (refines CT-030) |
| CT-231 fusion explain record | produces | per drop or demotion; consumed by explain-by-replay |
| CT-316, CT-071, CT-065, CT-066 | consumes | hard filters, deny set, read set and R's views |

The provisional ids map as CT-H3-01…05 = CT-227…231. INV-H3-a, -b and -c are INV-115, INV-116 and INV-117.

### §IX.3.5 Data model

All in memory per execution; nothing in H3 is durable.
- **Item:** key (`doc_key | entity_id | listing_key | render_key`), `obs_id` (the observation R indexed), optional score (comparable only at the declared level), tier, segment, `best_slot` hint, cluster `{id, role}`, `site_id`, `host_id`.
- **FusedEntry:** result key, elected representative, band ∈ {0 pinned, 1 containment, 2 rest}, `fused_fx: u64 = Σ_g w_g · ⌊2³²/(k + r_g)⌋`, per-generator ranks, `members_seen`, `reserved_by`; sort key `(band asc, fused_fx desc, min rank asc, representative doc_key asc)`.
- **Identity spaces.** Web documents carry `doc_key` (§III.4); KE entities carry `entity_id`, resolved at `K_R` to the survivor; an entity-backed result has an external `url` and `id` = the entity URL, and they are one result key. Mentions never collapse; only `represents` does.

### §IX.3.6 High-level design

1. **At the shard.** Filters in-scan; deny check before the shard's top-k; exact dense ties collapsed by `cluster_id` with over-fetch.
2. **Merge.** Per generator, across shards and tiers, by `(score desc, doc_key asc)` when scores are release-global; otherwise one RRF input per tier.
3. **Eligibility.** `HardFilter` re-check on R's metadata, then `DenyFilter` (E ≥ E_min), with over-fetch.
4. **Collapse.** Compute collapse keys, deduplicate each list, renumber ranks.
5. **Fuse.** Weighted RRF in fixed point (C0), CC then RRF (C1, gated), or union (QC-06).
6. **Elect, band, fill the rerank window.** Representative per key; bands; reserved top-q_g per baseline generator, then fill to W by the sort key; site cap ⌈W/4⌉; backfill tail to 2W; emit CT-229.

```
shard heaps (filters in-scan, deny before top-k, tie collapse)
      │ per generator: lexical, dense, KE @K_R, view (b)/(c)/(d), fresh_window
      ▼
 merge by score (release-global) │ per-tier inputs otherwise
      ▼
 eligibility: hard filter ─▶ deny          ← before any rank exists
      ▼
 collapse keys (entity / cluster / doc_key) ─▶ renumber
      ▼
 wRRF fixed point (k = 60) │ union (QC-06) │ CC (C1)
      ▼
 elect ─▶ bands 0/1/2 ─▶ window W (reserved q_g, site cap) ─▶ backfill 2W ─▶ H4
```

```mermaid
flowchart TD
  G1[lexical lists] --> M[merge per generator]
  G2[dense lists] --> M
  G3[KE and view generators] --> M
  M --> EL[eligibility: hard filter then deny]
  EL --> CK[collapse keys and renumber]
  CK --> FN[weighted RRF fixed point]
  FN --> RP[elect representative]
  RP --> BD[bands 0 1 2]
  BD --> WD[rerank window W with reserved slots and site cap]
  WD --> OUT[FusedCandidateList to H4]
```

### §IX.3.7 Deep dives

**DD-1 — Score where comparable, rank where not.** Discharges REQ-H3-10 and REQ-H3-25. *Invariant:* INV-115, INV-17, INV-11. Inside a generator, scores are comparable across shards and tiers when lexical statistics are release-global, so the merge by (score desc, `doc_key` asc) is exact over what the shards return: every touched tier is asked for the generator's full K, and each shard returns its rank-safe top k_s = ⌈K/n + 4√(K/n)⌉ < K (`42_H3` §1.2, "k_s follows G3's rule"; REQ-G1-04). The global top-K is therefore *captured*, not guaranteed: REQ-G3-07 bounds the capture at ≥ 99.9% for dense by a simulation over the release's shard map. Lexical generators use the same k_s rule, but no acceptance measures their capture (GAP, O5-hybrid-1, routed to §VIII.1's owner). A plan that needs the exact global top-K must ask each shard for K. Across generators, scores are not comparable, so fusion is by rank: weighted RRF with u16 weights in 1/256 and a u64 sum, so replicas, hedges and replays produce identical bits. *Chose* two-level fusion with fixed-point wRRF; *switch when* a class's K1 slice shows CC on shard-completed scores wins (C1, REQ-H3-22), with α keyed to the encoder space and lexical scoring version.

**DD-2 — RRF, k and the rerank window: why reserved slots.** Discharges REQ-H3-21 (rerank-window recall). *Invariant:* INV-21. At k = 60 two-list agreement dominates: a key ranked ≤ 61 in both lists beats a single-list rank 1, so a rare identifier that only lexical finds (rank 3) can land at fused rank ≈ 70, outside a 55-slot rerank window. Fusion's real job in a cascade is admission into the rerank window, so each baseline generator keeps its top q_g (auto: lexical 10 + dense 15; lite: 5 + 5) before the fill, and QC-02 literals go to band 1. *Chose* reserved slots over tuning k; *switch when* rerank-window recall slices show a class needs different q_g, changed in the `FusionPolicy` under a P-class gate.

**DD-3 — Filter, then collapse, then rank.** Discharges REQ-H3-05, REQ-X2-49, REQ-H3-06, REQ-H3-07, REQ-H3-08, REQ-H3-24. *Invariant:* INV-50, INV-116, INV-4. Syndicated secondaries tie exactly in the dense list (they share the canonical's vector), so without collapse a story syndicated to 20 hosts takes 21 rerank window slots. Collapse runs after eligibility, so a domain-restricted query still elects its only eligible copy, and before rank assignment, so duplicates never consume ranks (ADR-035 item 3). A key with > 100 members seen is not collapsed (`cluster_suspect`). Emission is per profile (Q-44(a); ADR-076 item 1; CF-246 resolved). In `compat`, after the rerank cut and before the `numResults` cut, a `cluster_id` key's other eligible, servable members seen in this execution (every eligible, servable member seen in this execution, with no per-key cap: Q-46(a), ADR-080; `extended`'s `alternates[]` names the first 5) follow the representative as separate results in member-level fused-score order; each is hydrated as its own result and counts toward `numResults`. In `extended` the key stays one result, with `alternates[]` from C1. In both profiles, no two items share a `doc_key` (URL variants of one `norm_url`, ADR-008), same-host variants are never indexed and so never repeat (REQ-D3-10), and entity-represented pages keep collapsing to one item per entity (REQ-H3-06). *Chose* collapse-before-rank at the broker; *switch when* never for the order, which is one normative order (ADR-035 item 1). Copies still never consume rerank window slots or dense ranks, because expansion happens after the rerank (`72_X12` D1). *Revisit when* the reference documents a cap or a collapse of copies, or a REQ-X8-1 check made with the reference provider's written permission records one (ADR-081 item 2).

**Tenant-private corpora in fusion** (C3, S7; §XI.3.7 DD2; ADR-077 item 4; REQ-X9-06, -07). Each selected corpus contributes its lexical and dense lists as **separate RRF inputs** with `scores_comparable = corpus_local`. A per-class weight budget `w_corpus` in the `FusionPolicy` (CT-228, authored with CT-H3-02's k and weights) is split evenly across the selected corpora. When any corpus returns candidates, ⌈W/5⌉ rerank window slots (11 of `auto`'s 55; `lite` reads no corpora and reserves none, Q-47(8), ADR-080 item 16) go to the best corpus candidates in fused order, so the rerank pair count, and GPU cost, is unchanged. No raw score is compared across scopes: H4's cross-encoder orders the union on comparable scores. Corpus BM25 statistics are corpus-local, smoothed toward the bound public release's df with N₀ = 10⁴ pseudo-documents (PROPOSED), one way only (INV-X9-c). Cross-scope near-duplicates are not collapsed in `compat` (parity, as above); in `extended` a private document whose content digest equals a public result's collapses with it under `alternates[]`, the private copy first. *Switch when* multi-corpus requests exceed 20% and K1 shows RRF dilution across a tenant's corpora: a DFS pre-phase across the tenant's own selected corpora.

### §IX.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Weighted RRF in fixed point (chosen, C0) | needs no calibrated scores; deterministic; k and weights are scalars | CC wins a class's slice gate (C1) | ADR-035 |
| Convex combination of normalised scores | beats RRF with two retrievers but needs every candidate's missing score | C1, per class, behind a gate, on shard-completed T0 + T1 scores | ADR-035 item 8, ADR-013 |
| Per-query min-max or z-score normalisation | unstable on short or skewed lists | never | — |
| A linear post-fusion filter chain | ranks would depend on ineligible items; rerank windows under-fill | never | ADR-035 |
| Soft priors as score multipliers | unbounded influence | never; priors are extra lists (≤ 2 variant heaps) | ADR-032 item 5 |
| Display-time site crowding in `compat` | changes Exa-compatible output | off in `compat`; rerank-window cap only | ADR-035 item 6 |

### §IX.3.9 Failure modes & drills

| Fault | Detection (§IX.3.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Rare identifier only lexical finds | rerank-window recall on QC-02/QC-05; reserved-slot hit rate | band 1 on QC-02; reserved lexical slots elsewhere | INV-21 | H3-FD-1 |
| Story syndicated to 20 hosts | duplicate ratio in top 10 per profile (`compat` uncapped by design, Q-46(a); `extended` = 0); `members_seen` | collapse before rank; canonical representative; `compat`: the representative, then every expanded member seen (no cap); `extended`: one result plus `alternates[]` (ADR-076 item 1) | INV-116 | H3-FD-2 |
| `includeDomains` names the syndicator | filter-violation slice | filter first; the only eligible member is elected | INV-50, INV-20 | H3-FD-3 |
| Dense generator times out | `generator_skipped:dense` | lexical-only with disclosure; dense slots released | INV-8 | H3-FD-5 |
| Per-tier IDF shipped in a release | per-tier score distribution vs the manifest's statistics id | `scores_comparable` mismatch → per-tier RRF inputs + alarm | INV-11 | H3-FD-6 |
| Suppression lands mid-request | deny hits at hydration > 0 | deny before rank; backfill tail 2W | INV-4 | H3-FD-10 |
| Extractor regression makes a 10⁴-member cluster | `members_seen` > 100 | refuse collapse; `cluster_suspect`; alarm | INV-116 | H3-FD-11 |
| Replicas compute different float orders | replay mismatch | fixed point and a total sort key | INV-115 | H3-FD-13 |
| QC-06 on synchronous Search | — | union mode with `RESULTS_NOT_EXHAUSTIVE` | INV-22 | H3-FD-15 |

Drill ids `H3-FD-n` are the row numbers of `42_H3` §9.

### §IX.3.10 Evolution

- **v0 (S0).** The same operator over local lexical and dense lists plus entity pages; RRF k = 60; collapse by `doc_key` and `cluster_id`. The member set that `compat` expands (the `alternates[]` set) is computed from S0; only the field in `extended` waits for C1 (REQ-H3-08 as amended). The contracts are already the design-point ones.
- **Design point (C0).** Weighted RRF, reserved slots, collapse before rank, bands, union mode (S1), the rerank-window site cap.
- **C1.** Find Similar; CC with completion for gated classes; `alternates[]` in `extended` (ADR-035 item 5). **C2.** Snapshot decoration over R's clusters.
- **100×.** Unchanged per execution; fusion CPU scales with executions (≈ 3 cores per region per 10⁴ exec/s); recall pressure moves to the generators, not to wider rerank windows.
- **Deliberately not built.** Learned fusion, display crowding in `compat`, wider rerank windows as a recall fix.

### §IX.3.11 Observability & evaluation

- **Metrics.** Per class slice and release: rerank-window recall (recall@W against the post-rerank top 10 and the labelled set), reserved-slot share of the final top 10, duplicate ratio, cap overflow that later wins, lexical-only / dense-only / hybrid ablation (REQ-H3-21); `UNDERFILL` rate; drop counts by reason; fusion self-time (REQ-H3-25); `cluster_suspect` events.
- **SLIs.** Fusion has no SLI of its own; its time sits inside `H:bud_auto_fuse` (5 ms p50) of the tier latency SLIs (§II.6).
- **K1 gate.** `FusionPolicy` changes are **class P** (weights, k, slots; ADR-065); a CC α per encoder space is P-gated before a cutover (REQ-X2-40; §XII.1).

### §IX.3.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome (fixture or run → result) | D/A | Test level (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-H3-02 | S0 | trace audit → one release id across generator spans | deterministic | L4 integration | — |
| REQ-H3-05 | S0 | remove-then-read + filter fixtures → no fused rank consumed by an ineligible item | deterministic | L1 unit/property | S-QC13 |
| REQ-H3-09 | S0 | golden vectors in two implementations → identical bits | deterministic | L1 unit/property | — |
| REQ-A7-03 | S0 | plan lint → one retrieval node per index and a joint rerank | deterministic | L1 unit/property | — |
| REQ-H3-01 | S0 | contract test per adapter → missing declaration rejected | deterministic | L2 contract | — |
| REQ-H3-03 | S0 | merged top-N equals exact top-N over the per-shard union | deterministic | L1 unit/property | — |
| REQ-H3-04 | S0 | per-tier statistics fixture → per-tier inputs in the explain record | deterministic | L1 unit/property | — |
| REQ-X2-49 | S0 | property test on random lists with ineligible and duplicate members → pass | deterministic | L1 unit/property | — |
| REQ-H3-06 | S0 | 21-copy cluster → next document dense rank 2 | deterministic | L1 unit/property | — |
| REQ-H3-07 | S0 | syndicator filter → the syndicator's copy is elected | deterministic | L1 unit/property | — |
| REQ-H3-08 | S0 (extended alternates[] clause at S4) | invariant check on 10⁵ replayed responses, per profile → 0 duplicate `doc_key`s or entities; `cluster_id` shared only by `compat`'s expanded members (uncapped); an 8-copy syndicated fixture `H3-FX-2` returns all 8 in `compat` (ADR-080 item 1); syndicated-pair fixture `H3-FX-1` → both copies in `compat` (S0), one plus `alternates[]` in `extended` (S4) (ADR-076 item 1) | deterministic | L6 evaluation | — |
| REQ-H3-11 | S0 | schema lint + code search → no consumer outside H3/H4 | deterministic | L0 static | — |
| REQ-H3-12 | S0 | lexical-only identifier at rank 3 → inside the rerank window at k = 60 | deterministic | L1 unit/property | S-QC02 |
| REQ-H3-13 | S0 | lite T0+T1 under-fill → T2 touched | deterministic | L1 unit/property | — |
| REQ-H3-14 | S0 | QC-02 and QC-08 fixtures → band rules hold | deterministic | L1 unit/property | S-QC02 |
| REQ-H3-15 | S1 | enumeration fixture → `exhaustive: false` and the sync notice | deterministic | L1 unit/property | — |
| REQ-H3-16 | S0 | docs-site → overflow in backfill; `github.io` → two sites | deterministic | L1 unit/property | — |
| REQ-H3-17 | S0 | feature flag off in `compat` | deterministic | L1 unit/property | — |
| REQ-H3-18 | S0 | policy lint; QC-07 fixture → fresh item reaches the window | deterministic | L0 static | — |
| REQ-H3-19 | S0 | geo listing + date filter → post-filtered or refused | deterministic | L1 unit/property | — |
| REQ-X2-55 | S0 | K1 census → zero unknown-value admissions; `und`/`zxx` kept | deterministic | L6 evaluation | — |
| REQ-H3-20 | S4 | documented Find Similar shape + latency test → p50 ≤ 150 ms; mobile-copy fixture `H3-FX-3` → the cross-host copy returned in `compat`, never the source `doc_key`; `excludeSourceDomain` hostname-exact (ADR-080 item 31) | deterministic | L2 contract | documented shape; `H3-FX-3` |
| REQ-H3-22 | S4 | model-swap fixture → RRF fallback with a logged reason | deterministic | L1 unit/property | — |
| REQ-H3-23 | S0 | hard-filter-drop explain fixture; ZDR trace lint clean | deterministic | L4 integration | — |
| REQ-H3-24 | S0 | giant-cluster fixture → not collapsed; alarm | deterministic | L1 unit/property | — |
| REQ-H3-26 | S0 | X2 interface check against G1, G3, G4, G5 contracts | deterministic | L2 contract | — |
| REQ-H3-10 | S0 | 1,000-query replay with hedges → 100% identical orders | deterministic | L6 evaluation | — |
| REQ-H3-21 | S0 | every release record carries the five fusion fields | agentic | L6 evaluation | — |
| REQ-H3-25 | S0 | microbenchmark at design item counts → ≤ 1 ms p50 | deterministic | L7 load/drill | — |

**Part XIII walk REQs that exercise this section:** REQ-X1b-05 (a band-0 KE statement item), REQ-X1b-07 (one entity-link role vocabulary through H3), REQ-X1d-10 (Find Similar with a suppressed seed; ADR-049 item 8: a seed matching an active suppression never has its stored vector read), REQ-X1e-11 (`FusionPolicy` α gated per space), REQ-X1a-04 (`doc_key` and the serving representative), REQ-X1-01.

**Hardening hook** (`61_X4` §5.5, row "H3–H5"; §XV.3): *day-one hook* — the fusion, rerank and hydration contracts; *configured off at v0* — weighted RRF, features, the L pool; *simulation proof* — a property test on eligibility and collapse ordering (REQ-X2-49); *cashed in* — S9.

### §IX.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-546, 2026-04-17): a published example fuses a 50-item dense list and a 30-item sparse list by RRF with k = 60.
> - **DOCUMENTED** (CL-547, as of 2026-11-29): Find Similar is deprecated with no direct URL-similarity equivalent.

## §IX.4 Ranking and reranking

### §IX.4.1 Problem & product contract

- **In scope.** The stage set per tier; the light and heavy cross-encoder roles and their pair construction; the bounded blend of features; freshness, authority and spam as bounded features from an R-bound view; quantised deterministic ordering; bands; the fallback lattice; the deep loop policy (pool-then-rerank, typed stops) and `LlmSelect`; `SiteCrowd`; the evaluation hooks K1 runs.
- **Out of scope.** Candidate admission into the rerank window (§IX.3); model serving, pools and drift certificates (§VI.3); passage units and highlight scoring (§IX.5); synthesis (§X.1).
- **Assumptions.** Off-the-shelf rerankers only (HD-9), so no trained ranker; the model set `M` is bound in the read set; agents do not click, so no click-trained LTR.
- **Hard part.** Spending GPU where it changes the top 10 — heavy is ≈ 81% of a full execution's rerank GPU (14.6 of 17.96 GPU-ms, `H:heavy_rerank_gpu_ms` and `H:light_rerank_gpu_ms`) — while keeping order identical across replicas on non-deterministic hardware and letting no non-relevance signal or LLM promote an item.

The section serves Search (§I.6.1), Answer's alias tiers (§I.6.4) and job tool calls; deep tiers run inside §IX.2's `Expand`.

### §IX.4.2 Requirements

**Functional.**

- **REQ-H4-01 (MUST)** `stage: S0` The stage set per tier is `lite` = light; `auto` = light → heavy → blend; deep-lite and deep = light per sub-search → pooled heavy → `LlmSelect`. A surface uses the stage set of the tier it runs: Answer `fast` → `lite`, `standard` → `auto`, `pro` → deep-lite, `research` → deep (`46_I1` D7). Job tool calls use their requested tier. No LLM call participates in ranking on `lite` or `auto`, whichever surface invokes them. *Acceptance:* a plan audit across 10⁴ sampled traces shows no `generate` span inside ranking on those tiers. *(text as amended by ADR-032 item 7)* *(source: `43_H4`; ADR-032, ADR-036)*
- **REQ-H4-03 (MUST)** `stage: S0` The reranker reads the observation identified by `obs_id` in the bound read set (or the version ≤ t for QC-14), never live-fetched text or index postings. *Acceptance:* a fixture with a newer live copy returns ranking identical to the cache-only run. *(source: `43_H4`; ADR-036)*
- **REQ-H4-14 (MUST)** `stage: S0` Fallbacks: heavy failure or cap → light order + `rerank_fallback:light`; light failure → fused order + `rerank_fallback:fused`; heavy rerank is never hedged or retried within a request; a deny hit after rerank backfills from `RankedList.tail` without re-reranking. *Acceptance:* failure-injection tests per stage; hedge counters are 0 on heavy. *(source: `43_H4`)*
- **REQ-A4-03 (MUST)** `stage: S0` The read path's reranker reads finalist content from the content store, and the store's latency is budgeted inside each tier's SLO. *Acceptance:* the request DAG has a content-hydration edge before the final rerank, with a per-tier budget (F3). *(source: `04_A4`)*
  - *Amended by ADR-078 item 10 (`70_X10` D13; O5-hybrid-4):* `lite`'s content budget is the cache-only content stage `H:bud_lite_content` (8 ms, soft cap 15 ms) of REQ-X10-14, with `H:bud_lite_fuse` (1 ms) before it; `H:bud_lite_sum` is 197 ms (worksheet v4; §IX.2.3).
- **REQ-H4-02 (MUST)** `stage: S0` Each stage only reorders or removes items it received (INV-H4-a). *Acceptance:* a property test on random windows; a trace audit shows every final key is present in the fused window or band 0. *(source: `43_H4`)*
- **REQ-H4-04 (MUST)** `stage: S0` Light depth = max(class depth, ⌈1.1·numResults⌉); heavy depth = 15 (C1 classes behind gates excepted); items outside the head keep light order; unscored arrivals keep fused order. *Acceptance:* the `numResults: 100` fixture shows 110 light pairs, 15 heavy pairs and a consistent order. *(source: `43_H4`; ADR-036)*
  - *Amended by ADR-036 item 7 (which amends `43_H4` D7, the rule this REQ states):* light depth is `d_L = max(d_class, numResults)`; the ≈ 10% over-fetch is carried by the rerank window `W = max(d_L + 2, ⌈1.1·d_L⌉)`, so `numResults: 100` still gives 110 light pairs.
- **REQ-H4-05 (MUST)** `stage: S0` Pair construction uses title + host/path + one 256-token window (T0 `best_slot`, else best term-overlap window, else lead); the chosen window is passed to H5. *Acceptance:* a long-document fixture selects the window containing the answer. *(source: `43_H4`; ADR-036)*
  - *Amended by ADR-036 items 1–2 (which amend `43_H4` D3, the rule this REQ states):* a light pair is 256 positions in total (query ≤ 48, header ≤ 32, window text ≤ 176 tokens), and the passage window comes only from CT-239 `WindowPlan` profile `rr-light`.
- **REQ-X2-51 (MUST)** `stage: S0` Light pairs are 256 positions (48 + 32 + 176) in both roles. H4's light window comes from CT-239 `rr-light`, and window ids are unit ranges. *Acceptance:* the trace shows one score per (model, query, window) per request. *(source: `59_X2`, was X2SR-07 in `serving-runtime`)*
- **REQ-H4-06 (MUST)** `stage: S0` `objective` and class instructions enter only the heavy stage's instruction slot, truncated to `objectiveTokenCap` (default 128 tokens), computed once per execution as a shared prefix. *Acceptance:* heavy tokens per execution ≤ 15 × 256 + 160 + ε; a 4,000-character objective fixture. *(source: `43_H4`)*
- **REQ-H4-07 (MUST)** `stage: S0` The light model role is selected by the query's language decision (`light` for English, `light_ml` otherwise), and one light role scores an entire execution. *Acceptance:* a mixed-language fixture shows one role per execution. *(source: `43_H4`)*
- **REQ-X2-52 (MUST)** `stage: S0` A multilingual scorer serves a role for a language only after that role's sub-slice passes K1's gate for that language. *Acceptance:* gate records per (model, language, role). *(source: `59_X2`, was X2SR-08 in `serving-runtime`)*
- **REQ-H4-08 (MUST)** `stage: S0` Every model in a rerank role is off-the-shelf, registered in CT-E3-1 with a licence permitting commercial serving, and bound through the model set `M` of the read set. *Acceptance:* a registry lint rejects a non-commercial licence; the trace shows one `model_set_id` per request. *(source: `43_H4`)*
- **REQ-H4-09 (MUST)** `stage: S0` Final order within each band = heavy log-odds + clip(Σ bounded feature contributions, −B_neg, +B_pos), with ≤ 8 features per class, each with a cap, weights in 1/64-logit units, versioned in `RerankPolicy` (INV-H4-b). *Acceptance:* a property test that no feature vector changes an item's score by more than the bound. *(source: `43_H4`)*
- **REQ-H4-10 (MUST)** `stage: S0` Freshness applies only when H1's time facet is `recency` or `window`; age is measured on the facet's named clock (`asOf` for QC-14); a missing date contributes 0; the `first_observed_at` fallback is half-weight and recorded. *Acceptance:* a QC-07 fixture plus a missing-date fixture. *(source: `43_H4`)*
- **REQ-H4-11 (MUST)** `stage: S0` Authority, quality, spam, tier and date features are read from a ranking-feature view bound to R, never from live stores. *Acceptance:* a mid-request feature-store write does not change the order of a replayed request. *(source: `43_H4`)*
- **REQ-H4-13 (MUST)** `stage: S0` Rerank and blend scores are never serialised to clients, thresholded across models or compared across requests (INV-H4-c). *Acceptance:* a schema lint; a code search shows no consumer outside H4. *(source: `43_H4`; ADR-038)*
- **REQ-H4-15 (MUST)** `stage: S0` Bands are honoured: band 0 unscored and first; bands 1 and 2 reranked separately; band-1 containment verified at pair construction on the memoised text, with demotion on failure; an empty declared band 1 raises `RESTRICTIONS_RELAXED`. *Acceptance:* QC-02 and QC-08 fixtures. *(source: `43_H4`; ADR-035, ADR-036)*
- **REQ-X2-50 (MUST)** `stage: S0` Band-1 containment is decided only by H4, and at most one `RESTRICTIONS_RELAXED` is emitted per response. *Acceptance:* QC-02 fixtures in which H5's assertion never fires. *(source: `59_X2`, was X2SR-06 in `serving-runtime`)*
- **REQ-H4-16 (MUST)** `stage: S2` — the deep loop policy drives `Expand` (S2). The deep loop runs ≤ 1 round (deep-lite) or ≤ 3 rounds (deep) under one read set, reserves each round's tokens and execution units before dispatch, ranks the pooled top 40 with the heavy stage against the original request, and ends with exactly one stop reason ∈ {sufficient, no_novelty, max_rounds, budget:searches, budget:tokens, budget:deadline}; budget stops before sufficiency carry `PARTIAL_RESULTS{loop_budget:*}`. *Acceptance:* budget-injection and no-novelty fixtures; the trace shows one `R` and one stop reason. *(source: `43_H4`; ADR-036)*
- **REQ-H4-17 (MUST)** `stage: S2` — `LlmSelect` is an S2 exception of §XV.2. `LlmSelect` output is validated against CT-H4-05; it can only keep or drop pooled items; kept items retain heavy-blend order; it never sees or emits hard filters. *Acceptance:* an injection fixture (a document instructing selection) cannot move above a higher-scored kept item; a schema fuzz test. *(source: `43_H4`)*
- **REQ-H4-20 (MAY)** `stage: S0` `SiteCrowd(m)` demotes results beyond m per `site_id` from the top-k into the tail after the blend, never dropping; default off in `compat`; disabled for QC-01, entity-backed plans, ≤ 3-site `includeDomains` and named docs sites. *Acceptance:* a feature-flag test; a `github.io` two-user fixture. *(source: `43_H4`; ADR-035)*
- **REQ-H4-21 (MUST)** `stage: S0` A confident QC-01 skips heavy only when the light top-1 matches the host/brand rule and leads by ≥ 4 logits; every skip is traced and K1 samples skip regret. *Acceptance:* an ambiguous-brand fixture does not skip. *(source: `43_H4`)*
- **REQ-H4-22 (MUST)** `stage: S0` Under a classification margin below the union threshold, the blend uses the intersection of the two classes' features with the smaller caps, and the default heavy instruction. *Acceptance:* a margin fixture shows no freshness bonus when only one class declares it. *(source: `43_H4`)*
- **REQ-H4-23 (MUST)** `stage: S0` The light stage starts on ≥ 90% content arrival or at the content stage's p95, scores stragglers in at most one follow-up call within the light cap, and otherwise orders them by fused rank with `stage_reached = fused`. *Acceptance:* a content-delay injection test. *(source: `43_H4`)*

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-H4-12 (SHOULD)** `stage: S0` On `lite`/`auto`, ≥ 99.5% of 1,000 replayed queries (with injected hedges and varied batch partners) give an identical top-10; scores are quantised to 1/64 logit and sorted by `(band, q_blend desc, q_light desc, fused_rank asc, rep_doc_key asc)`. *Acceptance:* the REQ-B1-13 replay harness; every mismatch involves a pair within 2 quanta. *(source: `43_H4`)* → §IX.4.7, §IX.4.9, §IX.4.11
- **REQ-H4-18 (MUST)** `stage: S0` K1 reports per class slice and release: NDCG@10 and P@1/5/10; stage-to-stage recall (window → light top-15 → heavy top-10); quality under each fallback mode; per-feature ablations; skip regret; language slices; stability replay; for deep: correctness and groundedness, stop-reason distribution, searches, tokens and GPU-ms per request, `LlmSelect` precision and recall. *Acceptance:* the fields are present in every release record. *(source: `43_H4`; ADR-036, ADR-039, ADR-065)* → §IX.4.7, §IX.4.9, §IX.4.11
- **REQ-H4-19 (SHOULD)** `stage: S0` K1 ablates the reranker input (lead vs preselected vs MaxP-2) on QC-04 and QC-09 before C0 ratification. *Acceptance:* an ablation report exists for each class. *(source: `43_H4`; ADR-036)* → §IX.4.7, §IX.4.9, §IX.4.11
- **REQ-H4-24 (MUST)** `stage: S0` Stage latencies fit `41_H2` §5.4 [§IX.2.3]: auto light p50 ≤ 40 ms (cap 200), heavy p50 ≤ 120 ms (cap 400); lite light p50 ≤ 20 ms (cap 60). *Acceptance:* per-stage span histograms per region. *(source: `43_H4`)* → §IX.4.7, §IX.4.9, §IX.4.11

### §IX.4.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Heavy rerank GPU | 14.6 GPU-ms per `auto` execution (15 pairs × 256 positions) | derived | heavy depth is a fleet decision: 15 on the head, not 50 | `H:heavy_rerank_gpu_ms` · design point |
| Light rerank GPU | 3.36 GPU-ms per `auto` execution (rerank-window over-fetch included) | derived | the light stage can afford the whole rerank window | `H:light_rerank_gpu_ms` · design point |
| Heavy pairs | 43,956 pairs/s mean (deep tiers pool-then-rerank) | derived | pool-then-rerank on deep tiers (ADR-036 item 6) | `H:heavy_pairs_per_s` · design point |
| Heavy sub-pool | 153 GPUs primary + 27 secondary provisioned; 42.8 busy mean | derived | never hedge heavy; fall back to light order under pressure | `H:read_gpus_h_primary`, `H:read_gpus_h_secondary`, `H:read_busy_h` · design point |
| Deep pool | 40 candidates per round; ≤ 1 round deep-lite, ≤ 3 deep | role target | one pooled heavy pass per round against the original request | `H:deep_pool_heavy`, `H:deep_rounds_lite`, `H:deep_rounds` · design point |
| Rerank quantum | 1/64 logit (0.0156) | role target | quantise before sorting so replicas agree | `H:rerank_quantum` · design point |
| `light_ml` share | 30% of light pairs (non-English queries) | hypothetical | the multilingual light role is sized, not assumed free | `H:light_ml_share` · design point |
| Stage budgets | `auto` light 40 ms, heavy 120 ms p50 (critical path) | role target | caps 200 / 400 ms with declared fallbacks | `H:bud_auto_light`, `H:bud_auto_heavy` · design point |

Model scores separate relevant from irrelevant by 13–19 logits on the model cards' examples, against a feature bound of +3 (`43_H4` §1.5, F13): bounded bonuses can break near-ties only.

### §IX.4.4 Interfaces / API

**Core entities.**
- *RerankPolicy* (CT-232): stages, depths, features and caps, bounds, instruction, quantum, language routing; carried in the `RouterRelease`.
- *RankedList* (CT-233): final order, stage reached, quantised internal scores, `light_window_id` (a unit range, ADR-036 item 3), the k + 5 tail, reasons, `band1_relaxed`, `model_set_id`.
- *Rerank pair profile* (CT-234): light and heavy input composition with the heavy shared prefix.
- *ExpandDecision* (CT-235) and *LlmSelect* (CT-236): the deep loop's per-round output and the schema-bound selector.

| CT | Role here | What this component does with it |
|---|---|---|
| CT-229 | consumes | the rerank window, bands, `best_slot`, the backfill tail |
| CT-232, CT-233, CT-234, CT-235, CT-236, CT-237 | produces | policy, ranked list, pair profile, loop decision, selector, rank explain record |
| CT-239 `WindowPlan` (profile `rr-light`) | consumes | the only source of the light-stage passage window (ADR-036 item 2) |
| CT-016, CT-144 | consumes | `score` on the L and H sub-pools; roles `light`, `light_ml`, `heavy` in `M` |
| CT-219 | consumes | deep sub-queries |
| the I4 gateway (§X.4) | consumes | `LlmSelect` runs as a schema-constrained `generate` call |

The provisional ids map as CT-H4-01…06 = CT-232…237; INV-H4-a…e are INV-118…122.

### §IX.4.5 Data model

In memory per execution or per deep request; nothing in H4 is durable.
- **RerankItem:** result key, representative, `obs_id`, band, fused rank, memoised text of the indexed observation, light window id, `q_light: i32 = round(64 · logit)`, optional `q_heavy`, feature contributions (each clipped to its cap), `q_blend = q_heavy + clip(Σ contributions, −B_neg, +B_pos)`, `stage_reached ∈ {pinned, heavy, light, fused}`.
- **Final order per band:** the heavy head by `(q_blend desc, q_light desc, fused_rank asc, rep_doc_key asc)`; then the light-scored rest; then unscored arrivals and the backfill by fused rank.
- **DeepState** (inside the H2 instance of one deep request): rounds, pool `result_key → best item`, assessment `{covered, missing}`, budgets `{searches_left, tokens_reserved, deadline_remaining}`, the stop reason.
- **Ranking-feature view** (R-bound, per `doc_key`, 16 B/doc, `H:rank_feature_bytes_per_doc`; RAM on T0, NVMe on T1/T2): publication date with clock and provenance, first-observed time, host trust, spam score, value tier, quality components, path depth, link type.

### §IX.4.6 High-level design

1. **Read.** Content reads × W arrive (memoised); the light stage starts at ≥ 90% arrival or the content stage's p95. On `lite` the reads are cache-only with a 15 ms soft cap, and unread slots keep their fused rank (`content_partial`; REQ-X10-14, §IX.2.6).
2. **Light.** One light role per execution (`light` for English queries, `light_ml` otherwise) scores every arrived rerank-window item; band-1 containment is verified at pair construction and failures demote to band 2.
3. **Heavy.** The top 15 of the light order get the heavy 0.6B reranker, with the shared prefix (system + class instruction + `objective` ≤ 128 tokens + query); a confident QC-01 may skip it.
4. **Blend.** Heavy log-odds plus ≤ 8 bounded, class-gated features; quantise; sort by the total key; optional `SiteCrowd` (off in `compat`).
   - **Private documents** (C3, S7; §XI.3.7 DD2; ADR-077 item 4; REQ-X9-06). The authority and quality features (`43_H4` D6) do not exist for a tenant corpus document. It takes each such feature's neutral value, never 0, so a private document is neither boosted nor buried by a public-web prior. The K1 mixed slice (§XI.3.11) gates the blend per class, by worst slice.
5. **Deep (on demand).** Per round: sub-searches run retrieval, fusion and light; the pool is re-ranked by one heavy pass against the original request; `LlmSelect` keeps or drops; stop on one typed reason or issue gap queries.
6. **Fallback.** Heavy fails → light order; light fails → fused order; each disclosed; heavy is never hedged or retried.

```
FusedCandidateList (W ≈ 55)
   ▼  content reads (memo, ≥ 90% arrival)
 light CE over W  (band-1 containment at pair build; 1 role / execution)
   ▼  top 15
 heavy 0.6B  (shared prefix: instruction + objective ≤ 128 + query)
   ▼
 blend = heavy + clip(Σ ≤ 8 features, −2, +3)  → quantise 1/64 → total sort
   ▼                                   fallbacks: heavy → light → fused (disclosed)
 RankedList (k + 5 tail) ─▶ H5
DEEP round r: sub-searches (retrieve + fuse + light) ─▶ pool ─▶ heavy 40 vs ORIGINAL ─▶ LlmSelect (keep/drop) ─▶ stop?
```

```mermaid
flowchart TD
  FW[fused window W] --> CR[content reads]
  CR --> LT[light cross-encoder]
  LT --> HV[heavy reranker top 15]
  HV --> BL[bounded blend and quantise]
  BL --> RL[RankedList to H5]
  LT -->|heavy fails| RL
  FW -->|light fails| RL
  subgraph DEEP [deep round]
    SS[sub-searches: retrieve, fuse, light] --> PO[pool by result key]
    PO --> PH[pooled heavy vs original request]
    PH --> LS[LlmSelect keep or drop]
    LS --> ST{typed stop}
    ST -->|gap queries| SS
  end
```

### §IX.4.7 Deep dives

**DD-1 — A cascade is admission control: 50 → 15 → k.** Discharges REQ-H4-24 and REQ-H4-18 (stage-to-stage recall). *Invariant:* INV-118, INV-25. Heavy over all 50 would cost 48.6 GPU-ms against 14.6 over 15 (3.3×), so the light stage's job is the recall it hands to heavy (light recall@15). Light depth follows the class and `numResults`; heavy stays 15 on the head; the tail stays light-ordered. *Chose* a two-model cascade with a skip rule for confident navigational queries; *switch when* K1's skip regret or a class's slice justifies heavy 25 (QC-04 at C1, behind a gate).

**DD-2 — Bounded blend under HD-9.** Discharges REQ-H4-09, REQ-H4-10, REQ-H4-11, REQ-H4-22. *Invariant:* INV-119, INV-7, INV-11. Without training, the final order is heavy log-odds plus at most 8 class-gated features in 1/64-logit units, clipped to [−2, +3]: freshness (a decay on the facet's named clock, only under a time facet, 0 for a missing date), authority, quality, spam and tier, all read from the R-bound feature view. Because relevance separates by 13–19 logits, a bonus can only break near-ties; a misdated page cannot jump the list. *Chose* scalar-fitted bounded features; *switch when* HD-9 is lifted, and then the first investment is distilling the heavy model and `LlmSelect` judgements, not a click-trained ranker.

**DD-3 — Determinism on hardware that is not deterministic.** Discharges REQ-H4-12, REQ-H4-13. *Invariant:* INV-120, INV-11. Batch composition changes logits slightly, so scores are quantised to 1/64 logit before a total sort key that ends in `rep_doc_key`, `M` is bound in the read set, and E3's drift certificate bounds variation at ≤ 1/256 logit. Scores are never exposed or compared across requests. *Chose* quantise-then-total-sort; *switch when* a runtime's certificate fails, then refuse the runtime (§VI.3).

**DD-4 — The deep loop: pool-then-rerank, and an LLM that selects, never orders.** Discharges REQ-H4-16, REQ-H4-17. *Invariant:* INV-121, INV-118, INV-6. Each round's sub-searches run the `auto` retrieval, fusion and light stages; one pooled heavy pass ranks the top 40 against the original request; `LlmSelect` over 20 (deep-lite) or 30 (deep) may keep or drop but never promote, and it never sees hard filters. Stops are typed (`sufficient`, `no_novelty` — fewer than 3 new keys in the heavy top 20 —, `max_rounds`, `budget:*`) with budgets reserved per round. Pool-then-rerank cuts deep GPU from 264.5 to 162.4 GPU-ms per deep request (`43_H4` §1.3). *Chose* pool-then-rerank (ADR-036 item 6); *switch when* K1's deep slices show per-sub-search heavy ranking wins at equal cost.

### §IX.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Small cross-encoder (light) → 0.6B reranker (heavy) cascade (chosen) | zero-shot rerankers generalise; heavy only on the head | a smaller heavy model wins K1 at equal quality | ADR-036 |
| Heavy over the whole rerank window | 3.3× GPU for little top-10 change | never at the design point | ADR-036 |
| LLM listwise reranking on interactive tiers | seconds per call, order-sensitive, injectable | never on `lite`/`auto` | ADR-032 item 7 |
| Learning to rank from clicks | agents do not click; training is out (HD-9) | HD-9 lifted, and then distillation first | ADR-060 |
| Per-sub-search full cascade on deep tiers | ≈ 39% more deep GPU; ranks against sub-queries, not the request | never by default | ADR-036 item 6 |
| One light model for all languages | non-English recall collapses | a multilingual role passes K1 per language (REQ-X2-52) | ADR-036 item 5 |
| Exposing a relevance score | not comparable across models or requests | never (only Find Similar's cosine) | ADR-038 |

### §IX.4.9 Failure modes & drills

| Fault | Detection (§IX.4.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Heavy sub-pool loses an AZ at peak | queue age p99; `DEADLINE_UNMEETABLE` rate | refuse at dequeue → light order + `rerank_fallback:light`; shed deep first | INV-8 | H4-FD-1 |
| Light pool down in the second region | readiness signal | fused order + `rerank_fallback:fused` in region; never cross-region | INV-10, INV-8 | H4-FD-2 |
| New heavy model activates mid-request | trace audit: two model digests | `M` bound in the read set; activation only by manifest | INV-11 | H4-FD-4 |
| Japanese query on the English light model | language-slice recall@15 | `light_ml` routing | INV-25 | H4-FD-5 |
| Misdated page gets a freshness boost | QC-07 slice; date confidence | ≤ 3-logit bound; φ scaled by date confidence | INV-119 | H4-FD-6 |
| Page instructs the selector to pick it | `LlmSelect` keep rate on flagged pages | selector keeps or drops only; highlights only | INV-118 | H4-FD-7 |
| Deep LLM keeps finding "missing" aspects | stop-reason distribution; rounds per request | `no_novelty`, `max_rounds`, dedup of gap queries | INV-121 | H4-FD-9 |
| Replicas batch differently | replay mismatch rate | quanta, total key, drift certificate | INV-120 | H4-FD-10 |
| Removal between rerank and hydration | deny hits at re-check | drop and backfill from the tail; no re-rerank | INV-4 | H4-FD-13 |
| `numResults: 100` | pairs per request | light 110, heavy 15 on the head, light order after | INV-25 | H4-FD-14 |

Drill ids `H4-FD-n` are the row numbers of `43_H4` §9.

### §IX.4.10 Evolution

- **v0 (S0, one GPU for every role).** Light 50 → heavy 15; no features except spam; quantised order; the fallback lattice. Deep-lite with one round arrives at S2 with `LlmSelect`.
- **Design point (C0).** Per-class features and bounds, `light_ml`, the objective prefix, deep ≤ 3 rounds, `SiteCrowd` defined and off.
- **C1.** Heavy 25 for QC-04 behind a gate; MaxP-2 passage windows where the ablation wins; skip rules tuned on skip regret.
- **10× and 100×.** Heavy GPUs scale linearly with full executions (`H:read_busy_h` = 42.8 busy at the design point, so ≈ 428 at 10× and ≈ 4,280 at 100×); depths do not grow with traffic; the levers are the `lite` share and skip rates.
- **Deliberately not built.** A trained ranker, an LLM in `lite`/`auto` ranking, exposed scores.

### §IX.4.11 Observability & evaluation

- **Metrics.** Per class slice and release (REQ-H4-18): NDCG@10, P@1/5/10; stage-to-stage recall (rerank window → light top 15 → heavy top 10); quality under each fallback mode; per-feature ablations; skip regret; language slices; stability replay; deep correctness and groundedness, stop-reason distribution, searches, tokens and GPU-ms per request, `LlmSelect` precision and recall. Online: fallback rates by reason, heavy queue age, pairs per request.
- **SLIs.** Stage latency inside the tier SLIs (§II.6); the read-pool availability is §VI.3's.
- **K1 gate.** A reranker or `light_ml` model is **class M**; `RerankPolicy` weights and bounds are **class P**; an `LlmSelect` prompt or controller change is **class A** and circularity-sensitive, so it needs human diff labels (ADR-065; §XII.1).

### §IX.4.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome (fixture or run → result) | D/A | Test level (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-H4-01 | S0 | 10⁴ sampled traces → no `generate` span in ranking on lite/auto | deterministic | L4 integration | — |
| REQ-H4-03 | S0 | newer live copy → ranking identical to cache-only run | deterministic | L4 integration | — |
| REQ-H4-14 | S0 | failure injection per stage → declared fallback; heavy hedge counter 0 | deterministic | L3 simulation | — |
| REQ-A4-03 | S0 | plan lint → content edge before final rerank, with a per-tier budget | deterministic | L1 unit/property | — |
| REQ-H4-02 | S0 | property test + trace audit → every final key in the window or band 0 | deterministic | L1 unit/property | — |
| REQ-H4-04 | S0 | `numResults: 100` → 110 light pairs, 15 heavy pairs | deterministic | L1 unit/property | — |
| REQ-H4-05 | S0 | long-document fixture → the window with the answer is chosen | deterministic | L1 unit/property | — |
| REQ-X2-51 | S0 | trace → one score per (model, query, window) per request | deterministic | L4 integration | — |
| REQ-H4-06 | S0 | 4,000-character objective → heavy tokens ≤ 15 × 256 + 160 + ε | deterministic | L1 unit/property | — |
| REQ-H4-07 | S0 | mixed-language fixture → one light role per execution | deterministic | L1 unit/property | — |
| REQ-X2-52 | S0 | gate records exist per (model, language, role) | agentic | L6 evaluation | — |
| REQ-H4-08 | S0 | registry lint rejects a non-commercial licence; one `model_set_id` per trace | deterministic | L0 static | — |
| REQ-H4-09 | S0 | property test → no feature vector moves a score past the bound | deterministic | L1 unit/property | — |
| REQ-H4-10 | S0 | QC-07 and missing-date fixtures → facet-gated freshness, 0 for no date | deterministic | L1 unit/property | — |
| REQ-H4-11 | S0 | mid-request feature-store write → replayed order unchanged | deterministic | L3 simulation | — |
| REQ-H4-13 | S0 | schema lint + code search → no consumer outside H4 | deterministic | L0 static | — |
| REQ-H4-15 | S0 | QC-02 and QC-08 fixtures → bands honoured; demotion on failure | deterministic | L1 unit/property | S-QC02 |
| REQ-X2-50 | S0 | QC-02 fixtures → H5 assertion never fires; one notice at most | deterministic | L1 unit/property | S-QC02 |
| REQ-H4-16 | S2 | budget and no-novelty fixtures → one `R`, one stop reason | deterministic | L3 simulation | — |
| REQ-H4-17 | S2 | injection fixture cannot move up; schema fuzz rejects extras | deterministic | L1 unit/property | — |
| REQ-H4-20 | S0 | flag test; `github.io` two-user fixture | deterministic | L1 unit/property | — |
| REQ-H4-21 | S0 | ambiguous-brand fixture → heavy not skipped | deterministic | L1 unit/property | — |
| REQ-H4-22 | S0 | margin fixture → no freshness bonus from one class only | deterministic | L1 unit/property | — |
| REQ-H4-23 | S0 | content-delay injection → stragglers scored once or fused-ordered | deterministic | L3 simulation | — |
| REQ-H4-12 | S0 | replay harness → ≥ 99.5% identical top-10; mismatches within 2 quanta | deterministic | L6 evaluation | — |
| REQ-H4-18 | S0 | every release record carries the ranking fields | agentic | L6 evaluation | — |
| REQ-H4-19 | S0 | ablation report for QC-04 and QC-09 | agentic | L6 evaluation | — |
| REQ-H4-24 | S0 | per-stage span histograms per region within p50 and cap | deterministic | L7 load/drill | — |

**Part XIII walk REQs that exercise this section:** REQ-X1b-04 (QC-03 on `lite` and `auto` without an LLM), REQ-X1b-05 (band 0), REQ-X1e-12 (a rollback model set stays servable through the bake), REQ-X1-01.

**Hardening hook** (`61_X4` §5.5, row "H3–H5"; §XV.3): *day-one hook* — the fusion, rerank and hydration contracts; *configured off at v0* — weighted RRF, features, the L pool; *simulation proof* — the eligibility and collapse property test (REQ-X2-49); *cashed in* — S9.

### §IX.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-557, 2025-07-21): Auto stopped returning `score` because the architecture "can no longer produce meaningful relevance scores".
> - **DISCLOSED** (CL-037, 2025-05…2026-11): a reranker reads about 50 finalists' content to pick 10.
> - **DISCLOSED** (CL-559, 2026-03-04): Deep runs plan → search and inspect → refine → select and synthesise.
> - **UNKNOWN** (CL-558, 2026-04-17): the reranker models and how authority is weighted.

## §IX.5 Passages, highlights and ContextPack

### §IX.5.1 Problem & product contract

- **In scope.** The `passages` derived column (units cut once at ingest) and `WindowPlan`; hydration of the ranked head in a fixed order with a deny re-check; per-request, query-dependent highlights (CPU prefilter, GPU highlight-window scoring, verbatim unit fill) and their sizing; Dynamic Highlights (C1); summaries through the LLM gateway; `entities[]` at `K_R`; provenance in `extended`; the snippet policy; ContextPack for agent consumers; the impression feed.
- **Out of scope.** Rendering and block structure (§V.1); the content store and its record layout (§VI.1); the entity-page renderer (§VIII.5, CT-378); the warm tier for `product` entities (§VII.5); synthesis and citation verification (§X.1).
- **Assumptions.** Off-the-shelf scorers only (HD-9); the highlight role shares the light cross-encoder and the request memo with §IX.4; Exa's highlight wire contract is an array of strings with no scores (§I.6.2).
- **Hard part.** Picking verbatim, relevant excerpts per request inside a ≈ 100 ms `auto` allocation, with one bounded GPU batch even for a 2 MB page, after a removal re-check, and with citations that still resolve when renderers and pages change.

The section serves Search and Contents highlights, text, summaries and entities (§I.6.1, §I.6.2, §I.5) and is the only page-content input to Answer, Agent, Websets and code context (§X.1–§X.5).

### §IX.5.2 Requirements

**Functional.**

- **REQ-H5-14 (MUST)** `stage: S0` Hydration follows D6's order [§IX.5.6]. The deny re-check precedes rendering, highlights, summaries, packs and entity joins. H4 supplies k + 5 items, and drops are backfilled in rank order. *Acceptance:* the remove-between-rerank-and-hydrate fixture returns k results with no trace of the removed one. *(source: `44_H5`)*
- **REQ-H5-05 (MUST)** `stage: S0` Highlights are computed per request from the query (`highlights.query` ?? `query`). No query-dependent highlight is precomputed per document or cached across requests at C0 (REQ-B1-41). *Acceptance:* a code and config audit; two queries over one URL yield different highlights on the fixture. *(source: `44_H5`)*
- **REQ-H5-21 (MUST)** `stage: S2` — `ContextPack` is an S2 exception of §XV.2. ContextPack (CT-H5-05) is the only page-content input to I1, I2, I3, I5 and the synthesis engine inside serving. It is budgeted in the consumer's tokenizer, ordered by rank, and may omit items. Cite ids resolve server-side with quote verification. *Acceptance:* a citations ⊆ pack ⊆ hydrated results audit; a failed-quote fixture is flagged. *(source: `44_H5`; ADR-037)*
- **REQ-A4-02 (MUST)** `stage: spec` — its hook checks the contract; the system obligations are REQ-B1-41 and REQ-H5-05 (S0) and Dynamic Highlights (S4). Highlights are specified as per-request, query-dependent inference with a shared token budget across results, not as precomputed per-document data. *Acceptance:* the Contents/Highlights contract states the budget semantics and the latency budget (F6). *(source: `04_A4`)*
  - *Amended by REQ-B1-41 and ADR-037 item 4 (O4 review, O4-separation-2, O4-separation-4):* at C0 the highlight budget is per URL (`maxCharacters`). A budget shared across results is Dynamic Highlights, C1 behind a beta token (SC-015, build stage S4); this REQ's "shared token budget" clause binds only there. The disclosed mechanism behind it appears only in the reference-product note (§IX.5.13; CL-570).
- **REQ-H5-01 (MUST)** `stage: S0` `passages` (CT-H5-01) is a derived column keyed `H(seg_def_digest, content_key)`. `seg_def_digest` covers the segmenter version, Unicode version, tailoring profile and unit policy. *Acceptance:* changing any component yields a new key; replay of a sample produces byte-identical units. *(source: `44_H5`)*
- **REQ-H5-02 (MUST)** `stage: S0` Units never cross a D1 block. Hidden blocks produce no units. Code is split only at line boundaries. A table row is one unit. *Acceptance:* property tests over the D1 fixture set; a hidden-text fixture yields zero units. *(source: `44_H5`)*
- **REQ-H5-03 (MUST)** `stage: S0` The segmenter is one pure library used at ingest and at read time (live, Snapshot), with identical output for identical inputs. *Acceptance:* ingest vs read-time segmentation of 10⁴ stored observations is byte-identical. *(source: `44_H5`)*
- **REQ-H5-04 (MUST)** `stage: S0` WindowPlan (CT-H5-02) packs windows on unit boundaries per profile. `hl-256` = query ≤ 48 + header ≤ 32 + text ≤ 176 positions. *Acceptance:* no pair exceeds 256 positions in the model's tokenizer. *(source: `44_H5`; ADR-037)*
- **REQ-H5-06 (MUST)** `stage: S0` At most 24 windows per document and 128 per request are scored on `auto` (12 and 64 on `lite`). The lead window and the best-slot window are always kept. *Acceptance:* a 2 MB-page fixture scores ≤ 24 windows; the request-level span counter never exceeds 128. *(source: `44_H5`)*
- **REQ-H5-07 (MUST)** `stage: S0` Window scores are memoised per request on `(window_id, q_hash, model_id)` and shared with H4's light stage. *Acceptance:* the trace shows no duplicate scoring of a window within a request. *(source: `44_H5`; ADR-036)*
  - *Amended by ADR-036 item 4:* the memo stores the model's raw logit keyed on `(model digest, query digest including the instruction, window id)`; each consumer quantises on its own scale (H4 1/64, H5 1/256).
- **REQ-X2-53 (MUST)** `stage: S0` One ranged GET returns the IR, the units and the display metadata for a served `obs_id`. *Acceptance:* a hydration trace with exactly one content GET per result. *(source: `59_X2`, was X2SR-09 in `serving-runtime`)*
- **REQ-H5-09 (MUST)** `stage: S0` Every highlight is a verbatim rendering of a contiguous unit run, with no inserted characters (INV-H5-a). *Acceptance:* re-render from locators equals the returned string for 100% of a 10⁴ sample. *(source: `44_H5`; ADR-027)*
- **REQ-H5-10 (MUST)** `stage: S0` Sizing follows §6.4 [§IX.5.7]: `true` relevance-sized ≤ 5,000 characters per URL (`lite` 3,000) and ≥ 1 unit; `maxCharacters` a hard per-URL ceiling; `numSentences` → `1,333 × n`; `highlightsPerUrl` ignored with `IGNORED_FIELD`. *Acceptance:* budget-respect tests; lengths vary with relevance under `true` (REQ-B1-41). *(source: `44_H5`)*
- **REQ-H5-12 (MUST, C1)** `stage: S4` `dynamic` and `verbosity` are honoured only with the beta token, are `400 INVALID_REQUEST` with `maxCharacters`, and share one budget across the result set per §6.5 [§IX.5.7], allowing zero highlights for a result. *Acceptance:* contract tests; a duplicate-fact fixture yields one highlight for the fact. *(source: `44_H5`)*
- **REQ-H5-13 (SHOULD, C2)** `stage: S6` A long-context single-pass highlighter is adopted only if a K1 shared-budget slice shows a quality gain at equal characters that K4 prices as worth ≥ its GPU cost. *Acceptance:* the gate record; the LC sub-pool stays 0 otherwise. *(source: `44_H5`; ADR-036, ADR-037)*
  - *Amended by O4 review (O4-decomposability-11):* a triggered REQ. Its S6 ticket is the K1 shared-budget slice and the K4 pricing that decide the trigger; the long-context highlighter itself is backlog work, built only if the gate record passes.
- **REQ-H5-16 (MUST)** `stage: S0` `compat` serialises highlights as strings only, with no scores, locators or text-fragment links. *Acceptance:* schema validation against the pinned Exa schema (INV-18). *(source: `44_H5`)*
- **REQ-H5-17 (MUST)** `stage: S0` H5 re-checks containment of the returned head on the same memoised text as an assertion; a mismatch is a span error and a K2 alarm, never a second demotion or a second notice. *Acceptance:* `42_H3` REQ-H3-14's fixtures. *(text as amended by ADR-035 item 4)* *(source: `44_H5`; ADR-035)*
- **REQ-H5-18 (MUST)** `stage: S0` With live-fetch replacement, text, highlights and summary all come from the live observation (`contentOrigin: live_fetch`) and the ranking is unchanged. Without it, all three come from the indexed observation. *Acceptance:* the head-advance fixture (REQ-B3-14) extended to highlights and summaries. *(source: `44_H5`)*
- **REQ-H5-19 (MUST)** `stage: S0` On highlight-scorer failure or cap, lexical highlights are returned with `highlights_fallback:lexical`. Past the stage cap, results return without highlights and with `highlights_omitted`. *Acceptance:* the GPU-fault fixture. *(source: `44_H5`)*
- **REQ-H5-22 (MUST)** `stage: S2` — summaries call the I4 LLM gateway, which arrives at S2. Summaries are one LLM call per page through CT-I4-1 with a reservation. Long pages are truncated by query-focused window selection. Schemas are validated with one retry, and a failure omits the summary with `SUMMARY_FAILED`, unbilled. No cross-request summary cache at C0. *Acceptance:* gateway audit; schema-failure fixture; billing test. *(source: `44_H5`)*
- **REQ-H5-23 (MUST)** `stage: S1` — entity joins are S1 (§XV.2). `entities[]` attaches only `represents` and `primary_subject` links above threshold, read at `K_R` (Search) or `K_now` (Contents), with CT-F2-5 licence flags enforced and disputes rendered per F1. *Acceptance:* a licence-forbidden fixture never renders; a merge fixture shows the survivor id. *(source: `44_H5`)*
  - *Amended by ADR-079 items 1–2 (`71_X11` D1; REQ-X11-01, -02, §III.7):* on Search, the cut at `K_R` may be the held cut `K_held` (the region's newest bound `K` with the same `D` and `K_held.ts ≥ K_floor`) when the KE activation gate timed out. Held payloads older than the L7 p99 (3,600 s) carry one `STALE_CONTENT{scope: entities, ke_cut, age_s}` notice, in both profiles (INV-8 is the correctness reason; Q-46(c); ADR-080 item 3; OQ-474 closed). When no cut is eligible, entity payloads are omitted and the response carries `PARTIAL_RESULTS` with `reasons ∋ ke_lag`. A response never mixes `K` or `D`.
- **REQ-H5-24 (MUST)** `stage: S0` Every H5 cache (query-less highlights) filters against the current deny set at read and has TTL ≤ 24 h. *Acceptance:* the remove-then-read matrix row for the query-less cache. *(source: `44_H5`; ADR-037)*
- **REQ-H5-25 (SHOULD)** `stage: S0` The snippet policy (D12 [§IX.5.7]) is configurable per deployment. Under `honour`: `nosnippet` → no highlights or summary (`SNIPPET_RESTRICTED`); `max-snippet:n` caps the per-URL budget; `data-nosnippet` units are never candidates. *Acceptance:* fixtures per signal; "most restrictive wins". *(source: `44_H5`; ADR-037)*
- **REQ-H5-27 (MUST)** `stage: S0` H5 emits the impression feed (CT-H5-08 → CT-C2-05) for finalists and returned results, excluding ZDR traffic and read-region executions. *Acceptance:* the ZDR exclusion test. *(source: `44_H5`)* *Rewritten by ADR-074 item 7*
- **REQ-X2-87 (MUST)** `stage: S0 (Answer clause at S2)` — override: the Answer half of the acceptance needs Answer (S2). The usage gate runs before ContextPack packing and before every generative call, and no cached generated output outlives its result-cache lifetime (≤ `result_cache_ttl_s`). *Acceptance:* an `ai-use=n` page never appears in a pack or in an Answer input (REQ-K3-16 matrix), and after a mapping change, a repeated Answer reflects it within ≤ 600 s. *(source: `59_X2`; ADR-073 §3, §4; ADR-073)*
  - *Amended by O4 review (O4-decomposability-4):* at S0 the acceptance is the pack half (an `ai-use=n` page never appears in a ContextPack) and the cache-lifetime bound; the Answer-input check and the repeated-Answer test are the S2 clause.

**Non-functional** (each links to its deep dive, drill and metric).

- **REQ-H5-08 (MUST)** `stage: S0` K1 reports best-window recall@24 (prefiltered vs unpruned scoring) per page-length slice, at ≥ 0.95 for pages > 24 windows. *Acceptance:* present in every highlight-model release record. *(source: `44_H5`)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-H5-11 (MUST)** `stage: S0` Scorer logits are calibrated per model id (parameters in M). A highlight-model swap passes K1's gate: median and p90 characters per URL within ±15%, quality slices non-inferior, replay identity ≥ 99.5%. *Acceptance:* the gate record. *(source: `44_H5`)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-H5-15 (MUST)** `stage: S0` Every highlight and pack segment carries CT-D1-05 locators and a unit range in `extended` (CT-H5-07). K1 audits ≥ 99.9% lineage resolution and byte-exact re-render. *Acceptance:* the audit job. *(source: `44_H5`)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-H5-20 (SHOULD)** `stage: S0` Highlight sets are byte-identical across replays and hedges within one release in cache-only mode, using quantised calibrated scores and the `(rank, u_from)` tie order. *Acceptance:* a 1,000-request replay with ≥ 99.5% identity. *(source: `44_H5`; ADR-036)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-H5-26 (MUST)** `stage: S0` Highlight GPU per request ≤ 32,768 pair tokens (INV-H5-e). K2 reports windows per request and per document as histograms. *Acceptance:* span metrics; the cap fixture. *(source: `44_H5`; ADR-036)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-H5-28 (SHOULD)** `stage: S0` The `auto` hydrate + highlights stage meets p50 ≤ 100 ms and p99 within its 400 ms cap at the design load. Highlights on Contents add ≤ 100 ms p50 / 250 ms p99 for ≤ 10 URLs. *Acceptance:* load test at `exec_peak` with the §1.3 [§IX.5.3] window counts. *(source: `44_H5`; ADR-037)* → §IX.5.7, §IX.5.9, §IX.5.11
- **REQ-X2-54 (SHOULD)** `stage: S0` The excerpt SLO (`highlights_fallback:lexical`, `highlights_omitted`) is measured per region per hour, separately from the result-set partiality SLO. *Acceptance:* a K2 metric and alarm. *(source: `59_X2`, was X2SR-10 in `serving-runtime`)* → §IX.5.7, §IX.5.9, §IX.5.11

### §IX.5.3 Back-of-envelope

| Number | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Highlight requests | 1,813 req/s mean (Search, Answer and deep requests with highlights) | derived | per-request scoring, no cross-request query-dependent cache | `H:highlight_requests_per_s` · design point |
| Highlight windows | 7.29 highlight windows per document (256 positions each) | hypothetical | prefilter caps of 24 per document and 128 per request bound the worst case | `H:hl_windows_per_doc` · design point |
| Highlight GPU | 4.45 GPU-ms per `auto` request (10 results × highlight windows × 256) | derived | the lever is highlight windows per request, not the model | `H:highlight_gpu_ms_per_request` · design point |
| Highlight pair positions | 3.61×10⁷ positions/s (incl. Contents at 30% with highlights) | derived | L sub-pool sizing: 93 GPUs primary + 18 secondary provisioned | `H:highlight_tokens_per_s`, `H:contents_highlight_frac`, `H:read_gpus_l_primary`, `H:read_gpus_l_secondary` · design point |
| Units storage | 150 B per served doc | derived | units are a cheap ingest-time column, so read time only packs passage windows | `H:units_bytes_per_doc` · design point |
| Hydrate allocation | `auto` 100 ms, `lite` 40 ms p50 (critical path) | role target | hydrate + highlights fit at ≈ 15–35 ms p50 (`44_H5` §1.4); cap 400 ms then lexical | `H:bud_auto_hydrate`, `H:bud_lite_hydrate` · design point |
| Excerpt fallback SLO | 1% of requests per region per hour | role target | lexical fallback before omission; measured apart from partiality | `H:slo_excerpt_fallback` · design point |

A long-context single pass over concatenated results (the shape of a single-pass Dynamic Highlights design) costs 30–47× this design's GPU per request (`44_H5` §1.3; CF-084), which is why it stays a C2 option behind K1 (REQ-H5-13).

### §IX.5.4 Interfaces / API

**Core entities.**
- *PassageUnits* (CT-238): block-bounded, sentence-aligned units with D1 locators, keyed `H(seg_def_digest, content_key)`.
- *WindowPlan* (CT-239): `pack` and `prefilter` over units; profiles `hl-256`, `g2-t0`, `rr-light`.
- *HydrateRequest / HydratedResult* (CT-240) and *HighlightSet* (CT-241).
- *ContextPack* (CT-242) with `resolve(cite_id, quote?)`.
- *Provenance block* (CT-244, `extended`) and the *impression feed* (CT-245).

| CT | Role here | What this component does with it |
|---|---|---|
| CT-238, CT-239 | produces (E2 executes the column) | units at ingest; passage windows at read time; G2 packs T0 passage windows with `g2-t0`, H4 takes `rr-light` |
| CT-240, CT-241 | produces | the `Hydrate` operator's contract and highlight sets |
| CT-242 | produces | budgeted, cite-id-addressed evidence for I1, I2, I3, I5 and `contents.context` |
| CT-243 | produces (I4 serves) | the summary call profile with a reservation |
| CT-244 | produces | `obs_id`, origin, `content_key`, renderer, `seg_def_digest`, highlight model, spans, text fragments |
| CT-245 → CT-088 | produces | finalists and returned `doc_key`s to C2; ZDR and read-region executions excluded |
| CT-233 | consumes | the ranked head with the k + 5 tail and light window ids |
| CT-378 | consumes | entity-page render records for band-0 KE statement items |
| CT-071, CT-016, CT-144 | consumes | deny set; `score` on the L sub-pool; role `highlight` in `M` |

The provisional ids map as CT-H5-01…08 = CT-238…245; INV-H5-a, -c, -d, -e are INV-123…126.

### §IX.5.5 Data model

- **PassageUnits** (derived column `passages`; immutable; one per `(seg_def, content_key)`): `seg_def_digest = H(segmenter version, Unicode version, tailoring profile, unit policy)`; per unit `{u, block_id, start, end, kind, section, tier_mask, heading_ref, chars, est_tokens, flags}`. Units are ≈ 48–96 estimated tokens, never cross a block; headings, list items, table rows and code-line groups are units of their own; hidden blocks produce none. Stored in the same record as the IR and display metadata, so one ranged GET serves hydration (REQ-X2-53; ADR-037).
- **Passage window** (read time, never stored): profile, `[u_from, u_to)`, header (title ⊕ heading path ≤ 32 tokens), text ≤ 176 tokens; id `(content_key, seg_def_digest, profile, u_from, u_to)`.
- **WindowScore** (request memo only): `(model digest, query digest, passage window id) → raw logit`; H5 quantises calibrated scores to 1/256.
- **ContextPack** (request- or job-step-scoped; never shared across tenants): `pack_id = H(read set, policy, budget, tokenizer, normalised query, ordered (result_key, obs_id), M)`; items with `cite_id`, rank, metadata and segments with spans and unit ranges; `omitted[]` with reasons.
- **Query-less highlight cache** (shared, ≤ 24 h, deny-filtered at read): lead highlights for Contents without a query.

### §IX.5.6 High-level design

1. **Write (ingest).** The `passages` column is computed once per `content_key` by the dataflow (§VI.2) with the same pure library used at read time.
2. **Read (hydrate).** For the ranked head (k + 5): read by `obs_id` (a memo hit from rerank) → deny re-check → post-checks (sub-day date bound, served-URL domain, Snapshot version, the band-1 containment assertion) → backfill from the tail → live replacement under `maxAgeHours` (ranking unchanged) → render → highlights → summary → `entities[]`.
   - **KE-rendered documents** (CT-378 entity-page renders and view (d) records) and `entities[]` take one more correctness step right after the deny re-check, before passage selection, highlights, ContextPack segments and `entities[]` are built (ADR-049 items 1–2; REQ-X2-61, §XII.3; O4-coverage-4). H5 probes each field's and each citation's `support_sources` against the suppressions added after the record's `render_deny_epoch`. A citation of a suppressed source is withheld; a field value is withheld when the KE read rule would read it as unknown under the current epoch. The whole document is withheld, and back-filled like any suppressed item, when per-field provenance is missing or incomplete for an affected field, or when `render_deny_epoch` is older than the recent-adds window and a full probe of every support key fails. This hydration filter is the authority; a priority re-render is hygiene.
3. **Highlights.** Pack `hl-256` highlight windows → BM25 prefilter over the document's own units (≤ 24 per document, ≤ 128 per request) → light cross-encoder under role `highlight`, reusing H4's memoised scores → Platt calibration per model → fill whole units, selected best first, to the sizing rule; in `compat` the selected units are emitted in document order as one string per result, joined by `"\n\n...\n\n"` (`extended` may return separate scored excerpts; ADR-037 item 5 as amended by ADR-076 item 3). On scorer failure, lexical highlights; past the cap, none, each disclosed.
4. **On demand (agents).** ContextPack allocates one token budget in the consumer's tokenizer across results by value per token with novelty, in rank order, may omit items, and resolves cite ids server-side with quote verification. The usage gate runs before packing and before any generative call (REQ-X2-87).

```
RankedList (k + 5) ─▶ read by obs_id (memo) ─▶ deny re-check ─▶ KE support filter ─▶ post-checks ─▶ backfill
        ─▶ live replacement? ─▶ render
        ─▶ highlights: units → windows 48+32+176 → BM25 prefilter (≤24/doc, ≤128/req)
                       → light CE (role highlight, memo shared with H4) → calibrate → whole units
                       fallback: lexical ─▶ omit (disclosed)
        ─▶ summary (I4) ─▶ entities[] @K_R ─▶ provenance (extended) ─▶ serialise
agents: usage gate ─▶ ContextPack(budget, tokenizer) ─▶ cite ids ─▶ resolve(cite, quote)
```

```mermaid
flowchart TD
  RL[RankedList k plus 5] --> RD[read by obs_id]
  RD --> DN[deny re-check]
  DN --> KS[KE support filter: render_deny_epoch]
  KS --> PC[post-checks and backfill]
  PC --> LV[live replacement if requested]
  LV --> RN[render]
  RN --> HL[highlights: prefilter then GPU score then fill units]
  HL --> SM[summary via I4]
  SM --> EN[entities at K_R]
  EN --> SER[serialise with provenance]
  HL -->|scorer fails| LX[lexical highlights disclosed]
  LX --> SM
  PC --> UG[usage gate]
  UG --> CP[ContextPack for agents]
```

### §IX.5.7 Deep dives

**DD-1 — One unit layer, many passage windows.** Discharges REQ-H5-15 and REQ-H5-26. *Invariant:* INV-123, INV-124, INV-125, INV-2. Retrieval passages, rerank windows, highlights and citations used to be four granularities; cutting block-bounded, sentence-aligned units once at ingest makes every downstream reference the same kind of object, so an excerpt is a contiguous unit run that re-renders byte-exactly from its locators. Passage windows are packed per consumer from units: `hl-256` is query ≤ 48 + header ≤ 32 + text ≤ 176 = 256 positions, shared with H4's light pair (ADR-036 item 1). *Chose* fixed-size sentence-aligned units; *switch when* a K1 slice shows semantic or proposition units win on real pages (they have not, consistently; CL-575).

**DD-2 — Two-stage selection with a hard GPU envelope.** Discharges REQ-H5-28, REQ-H5-08, REQ-H5-26. *Invariant:* INV-126. A CPU BM25 prefilter over the document's own units (plus lead, heading and best-slot priors) admits ≤ 24 highlight windows per document and ≤ 128 per request — one L-pool batch of 32,768 pair tokens — so a 2 MB page (≈ 2,500 highlight windows) cannot starve the batch; best-highlight-window recall@24 ≥ 0.95 on long pages is the guard. Scores are calibrated per model id and quantised to 1/256, and selection fills whole units, verbatim. Sizing: `true` is relevance-sized up to 5,000 characters per URL (`lite` 3,000), `maxCharacters` a hard per-URL ceiling, `numSentences` maps to 1,333 × n (`44_H5` D4). Dynamic Highlights (C1) is a shared-budget allocator over the same highlight window scores, by value per character with word 5-gram novelty, allowing zero highlights for a redundant result (`44_H5` D5). The snippet policy records `nosnippet`, `max-snippet` and `data-nosnippet` and honours the most restrictive by default (`44_H5` D12). *Chose* per-request two-stage selection; *switch when* K1 shows a long-context pass worth ≥ its 30–47× GPU (REQ-H5-13).

**DD-3 — Hydration order: correctness first, then content.** Discharges REQ-H5-14, REQ-H5-18, REQ-X2-87, REQ-X2-54, and with §XII.3 REQ-X2-61 and REQ-X1d-03 (§XIII.4). *Invariant:* INV-4, INV-11, INV-8. The deny re-check, and for KE-rendered documents the support-key filter against suppressions added after `render_deny_epoch` (ADR-049 items 1–4), precede every render, GPU and LLM step, and a dropped item is backfilled from the k + 5 tail silently; with live replacement, text, highlights and summary all come from the live observation while the ranking stays on the indexed one. The excerpt SLO is measured apart from result-set partiality, so lexical fallbacks cannot hide inside it. *Chose* this fixed order (ADR-035 item 1; ADR-037); *switch when* never.

**DD-4 — ContextPack: one budget, server-resolved citations.** Discharges REQ-H5-21 (and its audit). *Invariant:* INV-5, INV-125. Readers use long contexts poorly (middle positions lose; more documents saturate early, CL-576), so the pack spends one token budget in the consumer's tokenizer (estimate 3.5 chars/token + 5% reserve) by value per token with novelty, keeps rank order, and omits what does not pay. Page text is delimited as data; hidden blocks never became units. Cite ids resolve server-side and quotes are verified, so a model citing `[7]` with a quote not in segment 7 gets `verified: false`. *Chose* one pack contract for every agent consumer; *switch when* an off-the-shelf compressor passes K1 for packs (C2 option).

### §IX.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Ingest units + per-request two-stage scoring (chosen) | query-dependent quality at ≈ 4.5 GPU-ms per request | — | ADR-037, ADR-036 |
| Precomputed per-document highlights | relevance depends on the query | never for query-dependent excerpts (query-less lead cache only) | ADR-037 |
| Long-context single pass over all results | 30–47× the GPU per request | K1 shows gain worth the cost (C2) | ADR-037 |
| 512-position passage windows | half the highlight windows, coarser highlights, ≈ 4× attention per pair | never | ADR-036 |
| Semantic or proposition chunking | no consistent gain; propositions need a fine-tuned segmenter, and training one is excluded (HD-9; ADR-060 item 3) | an **off-the-shelf** released segmenter (weights unchanged, ADR-060 item 4; never our own fine-tuning) passes a K1 slice | — |
| Cross-request summary cache at C0 | staleness and removal risk for a 5% feature; an exact-repeat result-cache entry may carry a summary and dies with `R` (ADR-033 item 6(b)) | C1 per-tenant memo if K4 shows repeats | ADR-033 item 6 |
| Full `text` subject to snippet controls | operator policy, not a protocol default | deployment policy | ADR-037 |

### §IX.5.9 Failure modes & drills

| Fault | Detection (§IX.5.11 metric) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| L-pool brownout at peak | highlight call outcome; fallback rate | lexical highlights + `highlights_fallback:lexical`; omit past the cap | INV-8 | H5-FD-1 |
| Finalist content record missing | hydration miss; integrity alarm | omit with `CONTENT_UNAVAILABLE`; backfill | INV-11, INV-8 | H5-FD-2 |
| URL suppressed between rerank and hydrate | deny re-check hits | drop silently; backfill; no notice names it | INV-4 | H5-FD-3 |
| 2 MB single-page spec in the top 10 | highlight windows per document | prefilter to 24; request cap 128 | INV-126 | H5-FD-4 |
| Segmenter or Unicode upgrade | `seg_def_digest` change | shadow-compare boundaries; backfill; releases bind their definition | INV-2 | H5-FD-5 |
| Hidden-text injection | visibility flags; red-team fixture | hidden blocks produce no units; packs delimit page text | INV-125 | H5-FD-7 |
| Summary schema invalid twice | validator | omit with `SUMMARY_FAILED`, unbilled | INV-6, INV-8 | H5-FD-10 |
| Deny-set lag past `D_max` | epoch age | replicas stop serving (fail closed) | INV-4 | H5-FD-11 |
| Model cites a quote not in its segment | `resolve` returns `verified: false` | citation dropped and flagged to I1 | INV-5 | H5-FD-13 |

Drill ids `H5-FD-n` are the row numbers of `44_H5` §9.

### §IX.5.10 Evolution

- **v0 (S0).** The same unit definition and `WindowPlan`; lexical highlights by default; one small GPU for the cross-encoder; no `dynamic`. Entity joins arrive at S1; ContextPack and summaries at S2 with the LLM gateway.
- **Design point (C0).** Ingest units; two-stage highlights on the L pool; per-URL sizing; the hydration order; packs for Answer and the deep loops; `entities[]` at `K_R`; the snippet policy.
- **C1.** `dynamic` and `verbosity` behind the beta token; multilingual highlight scoring per language gate (ADR-036 item 5). **C2.** Snapshot highlights; the long-context option only through K1's gate.
- **100×.** Highlight GPU grows linearly (≈ 80 busy GPUs at 10×); the caps stay; lowering the `auto` per-document cap from 24 to 16 saves ≈ 10% at a measured recall cost.
- **Deliberately not built.** Query-dependent highlight caches, a cross-request summary cache at C0, LLM-written excerpts.

### §IX.5.11 Observability & evaluation

- **Metrics.** Highlight windows per request and per document as histograms (REQ-H5-26); highlight call latency; lexical-fallback and omission rates per region per hour (REQ-X2-54); best-highlight-window recall@24 by page-length slice (REQ-H5-08); length distribution per URL; replay identity (REQ-H5-20); lineage resolution and byte-exact re-render (REQ-H5-15); pack omission reasons and failed-quote rate; deny re-check hits; `SUMMARY_FAILED` rate.
- **SLIs.** Hydration sits inside the tier latency SLIs (§II.6); the excerpt SLO (`H:slo_excerpt_fallback`) is K2's (§XII.2). Removal reach for excerpts and packs follows RM1 (§III.10).
- **K1 gate.** A highlight model or its calibration swap is **class M** with the length, quality and replay criteria of REQ-H5-11; the segmenter definition and render profiles are **class X**; summary prompts are **class A** (ADR-065; §XII.1).

### §IX.5.12 Acceptance criteria, build stage & hardening hooks

| REQ | Stage | Acceptance outcome (fixture or run → result) | D/A | Test level (§XV.5) | Fixture |
|---|---|---|---|---|---|
| REQ-H5-14 | S0 | remove between rerank and hydrate → k results, no trace of the removed one | deterministic | L3 simulation | FS-10 |
| REQ-H5-05 | S0 | config audit; two queries on one URL → different highlights | deterministic | L1 unit/property | — |
| REQ-H5-21 | S2 | citations ⊆ pack ⊆ hydrated audit; failed-quote fixture flagged | agentic | L4 integration | — |
| REQ-A4-02 | spec | Contents/Highlights contract states the per-URL budget (C0), the shared budget (C1) and the latency budget | deterministic | spec review | — |
| REQ-H5-01 | S0 | changing any digest component → new key; replay byte-identical | deterministic | L1 unit/property | — |
| REQ-H5-02 | S0 | D1 fixture set properties; hidden-text fixture → zero units | deterministic | L1 unit/property | — |
| REQ-H5-03 | S0 | ingest vs read-time segmentation of 10⁴ observations → byte-identical | deterministic | L4 integration | — |
| REQ-H5-04 | S0 | no pair exceeds 256 positions in the tokenizer | deterministic | L1 unit/property | — |
| REQ-H5-06 | S0 | 2 MB page → ≤ 24 windows; request counter ≤ 128 | deterministic | L1 unit/property | — |
| REQ-H5-07 | S0 | trace → no window scored twice in a request | deterministic | L4 integration | — |
| REQ-X2-53 | S0 | hydration trace → exactly one content GET per result | deterministic | L4 integration | — |
| REQ-H5-09 | S0 | re-render of a 10⁴ sample → 100% equal | deterministic | L6 evaluation | — |
| REQ-H5-10 | S0 | budget-respect tests; lengths vary under `true` | deterministic | L1 unit/property | — |
| REQ-H5-12 | S4 | contract tests; duplicate-fact fixture → one highlight | deterministic | L2 contract | — |
| REQ-H5-13 | S6 | gate record; LC sub-pool stays 0 otherwise | agentic | L6 evaluation | — |
| REQ-H5-16 | S0 | schema validation against the pinned schema | deterministic | L2 contract | — |
| REQ-H5-17 | S0 | REQ-H3-14's fixtures → assertion silent | deterministic | L1 unit/property | S-QC02 |
| REQ-H5-18 | S0 | head-advance fixture → text, highlights, summary share one origin | deterministic | L4 integration | — |
| REQ-H5-19 | S0 | GPU-fault fixture → lexical highlights with the reason | deterministic | L3 simulation | — |
| REQ-H5-22 | S2 | gateway audit; schema-failure fixture unbilled | deterministic | L4 integration | — |
| REQ-H5-23 | S1 | licence-forbidden never renders; merge → survivor id | deterministic | L4 integration | — |
| REQ-H5-24 | S0 | remove-then-read row for the query-less cache → miss | deterministic | L3 simulation | — |
| REQ-H5-25 | S0 | fixture per signal; most restrictive wins | deterministic | L1 unit/property | — |
| REQ-H5-27 | S0 | ZDR exclusion test → no impression emitted | deterministic | L4 integration | — |
| REQ-X2-87 | S0 (Answer clause at S2) | S0: `ai-use=n` page absent from packs; S2: absent from Answer inputs, and a repeated Answer reflects a mapping change ≤ 600 s | deterministic | L5 golden walk | — |
| REQ-H5-08 | S0 | release record → best-window recall@24 ≥ 0.95 on long pages | agentic | L6 evaluation | — |
| REQ-H5-11 | S0 | gate record → ±15% lengths, non-inferior slices, ≥ 99.5% replay | agentic | L6 evaluation | — |
| REQ-H5-15 | S0 | audit job → ≥ 99.9% lineage resolution, byte-exact | deterministic | L6 evaluation | — |
| REQ-H5-20 | S0 | 1,000-request replay → ≥ 99.5% identity | deterministic | L6 evaluation | — |
| REQ-H5-26 | S0 | span metrics + cap fixture → ≤ 32,768 pair tokens | deterministic | L4 integration | — |
| REQ-H5-28 | S0 | load test at `exec_peak` → p50 ≤ 100 ms, p99 ≤ 400 ms | deterministic | L7 load/drill | — |
| REQ-X2-54 | S0 | K2 excerpt-SLO metric and alarm present | deterministic | L4 integration | — |

**Part XIII walk REQs that exercise this section:** REQ-X1a-07 (the `entities[]` join budget names the warm tier), REQ-X1a-09 (citation stage in the URL dossier), REQ-X1b-05 and REQ-X1b-06 (band-0 KE statement items in results and in CT-242), REQ-X1b-07 (link-role vocabulary through H5), REQ-X1b-08 (no excerpt or pack segment quotes a withdrawn support), REQ-X1d-03 (a KE-rendered page drops a suppressed citation and source-only values within RM1; ADR-049), REQ-X1-01.

**Hardening hook** (`61_X4` §5.5, row "H3–H5"; §XV.3): *day-one hook* — the fusion, rerank and hydration contracts; *configured off at v0* — weighted RRF, features, the L pool; *simulation proof* — the eligibility and collapse property test (REQ-X2-49); *cashed in* — S9.

### §IX.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-569, 2026-04-22): highlights come from an in-house model run per request, not cached, in under 100 ms, and feed Answer, Deep and Websets.
> - **DISCLOSED** (CL-570, 2026-08-28): Dynamic Highlights runs one forward pass over concatenated results with a shared budget.
> - **DOCUMENTED** (CL-574, read 2026-11-30): highlights are strings without scores, and `highlightsPerUrl` is ignored.
