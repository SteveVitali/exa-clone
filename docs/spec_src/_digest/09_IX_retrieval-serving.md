# Digest: Part IX — Retrieval, ranking and serving

<!-- digest of docs/spec_src/09_IX_retrieval-serving.md (row O8; Q-43(d)). Non-normative companion: it restates no requirement and adds no fact. Regenerate when the spec is rebuilt. -->

Companion to [Part IX](../../exa-clone-spec.md#part-ix--retrieval-ranking-and-serving) of the spec. Numbers are worksheet v4 · price book v2 (GCP, us-central1 list), design point, from `docs/design/capacity/capacity_output.md` ([Appendix H](../../exa-clone-spec.md#appendix-h--capacity-worksheet)).

## 1. What this Part owns

The serving plane turns one client request into one ranked, hydrated response bound to exactly one read set `{region, R, K_R, E_min, M}` ([§IX.0](../../exa-clone-spec.md#ix0-overview-the-read-path)). It reads two stacks it does not own, the published web-index releases ([§VIII.5](../../exa-clone-spec.md#viii5-build-shard-tier-and-publication-with-the-entity-page-renderer)) and the KE at `K_R` ([§VII.5](../../exa-clone-spec.md#vii5-ke-serving-and-query-planning)), and calls the shared model-serving plane for every encode, rerank and highlight score ([§VI.3](../../exa-clone-spec.md#vi3-batch-gpu-and-the-shared-model-serving-plane)). It owns no durable state. Five boxes fill it: the router ([§IX.1](../../exa-clone-spec.md#ix1-query-understanding-and-routing)), the request runtime and exact-repeat result cache ([§IX.2](../../exa-clone-spec.md#ix2-request-runtime-latency-and-the-result-cache)), hybrid candidate generation and fusion ([§IX.3](../../exa-clone-spec.md#ix3-hybrid-candidate-generation-and-fusion)), the rerank cascade and deep-loop policy ([§IX.4](../../exa-clone-spec.md#ix4-ranking-and-reranking)), and hydration, highlights and ContextPack ([§IX.5](../../exa-clone-spec.md#ix5-passages-highlights-and-contextpack)). The wire contracts are Part I's; this Part implements them and never re-lists their fields. Round 2 adds tenant-private corpora on every tier (C3): a per-corpus `TC` binding, one lexical and one dense generator per selected corpus on the corpus serving pool, and separate RRF inputs with reserved slots ([§IX.2.6](../../exa-clone-spec.md#ix26-high-level-design), [§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives); ADR-077). It gives `lite` a cache-only content stage (ADR-078 item 10) and applies Q-44(a): `compat` returns syndicated copies separately (ADR-076 item 1).

## 2. Contracts produced

Field-level definitions live in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)).

| CT | Interface (one line) | Anchor |
|---|---|---|
| CT-316 | `FilterSpec`: canonical, request-only hard filters and their digest; the cache key and every generator read it | [§IX.1.4](../../exa-clone-spec.md#ix14-interfaces--api) |
| CT-061 · CT-062 | `QueryClassification` (class distribution, margin, abstention, facets), produced after binding · the plan | [§IX.1.4](../../exa-clone-spec.md#ix14-interfaces--api) |
| CT-218 · CT-219 | `RouterRelease`: the immutable bundle of every routing tunable, named in the manifest · `QueryInterpretation` (deep tiers; no hard-constraint field) | [§IX.1.4](../../exa-clone-spec.md#ix14-interfaces--api) |
| CT-281 · CT-286 · CT-018 | `CodeIntent` facet · `package_demand` aggregate · class and facet aggregates with no raw text | [§IX.1.4](../../exa-clone-spec.md#ix14-interfaces--api) |
| CT-065 · CT-059 | Read-set token, minted once at bind and returned in the release header | [§IX.2.4](../../exa-clone-spec.md#ix24-interfaces--api) |
| CT-221 · CT-222 | `ExecContext` envelope on every internal call · shard query RPC (G5 implements; carries CT-300) | [§IX.2.4](../../exa-clone-spec.md#ix24-interfaces--api) |
| CT-223 · CT-224 · CT-225 | Plan-template schema and its seven checks · `PARTIAL_RESULTS` details · node spans | [§IX.2.4](../../exa-clone-spec.md#ix24-interfaces--api) |
| CT-226 · CT-038 | Admission signal `admit()`, called before any work · Snapshot read mode execution (C2) | [§IX.2.4](../../exa-clone-spec.md#ix24-interfaces--api) |
| CT-227 · CT-228 | `CandidateList` (every generator produces one) · `FusionPolicy` (k, weights, slots, W; authored in CT-218) | [§IX.3.4](../../exa-clone-spec.md#ix34-interfaces--api) |
| CT-229 · CT-230 · CT-231 | `FusedCandidateList` · `SimilarPlan` for Find Similar (refines CT-030) · fusion explain record | [§IX.3.4](../../exa-clone-spec.md#ix34-interfaces--api) |
| CT-232 · CT-233 | `RerankPolicy` · `RankedList` (quantised scores, the k + 5 tail, `model_set_id`) | [§IX.4.4](../../exa-clone-spec.md#ix44-interfaces--api) |
| CT-234 · CT-235 · CT-236 · CT-237 | Rerank pair profile · `ExpandDecision` · `LlmSelect` (schema-bound selector) · rank explain record | [§IX.4.4](../../exa-clone-spec.md#ix44-interfaces--api) |
| CT-238 · CT-239 | `PassageUnits` cut once at ingest · `WindowPlan` profiles `hl-256`, `g2-t0`, `rr-light` | [§IX.5.4](../../exa-clone-spec.md#ix54-interfaces--api) |
| CT-240 · CT-241 · CT-242 | `Hydrate` request and result · `HighlightSet` · `ContextPack` with `resolve(cite_id, quote?)` | [§IX.5.4](../../exa-clone-spec.md#ix54-interfaces--api) |
| CT-243 · CT-244 · CT-245 | Summary call profile (I4 serves) · provenance block (`extended`) · impression feed to CT-088 | [§IX.5.4](../../exa-clone-spec.md#ix54-interfaces--api) |

## 3. Invariants enforced

One line each; the register is [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210).

- **INV-107 · INV-108** Routing determinism · encoder/view agreement: one encode per execution with `M`'s encoder ([§IX.1.7](../../exa-clone-spec.md#ix17-deep-dives)).
- **INV-109** Hard constraints come from the request only; inferred values stay soft priors ([§IX.1.7](../../exa-clone-spec.md#ix17-deep-dives)).
- **INV-110 · INV-113** Deadline safety · bounded amplification (the hedge budget) ([§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives)).
- **INV-112** Correctness nodes (binding, hard filters, deny, region and tenant checks) never degrade ([§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives)).
- **INV-114** Interest-counted cancellation of shared memoised nodes ([§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives)).
- **INV-115 · INV-116 · INV-117** Deterministic fusion · one result per key (in `compat`, a key's expanded syndicated members, every eligible member seen with no per-key cap, may share a `cluster_id`; ADR-076 item 1 as amended by ADR-080 item 1) · fused scores are internal ([§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives), [§IX.3.4](../../exa-clone-spec.md#ix34-interfaces--api)).
- **INV-50** Filter before collapse ([§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives)).
- **INV-118 · INV-119 · INV-120** Stage monotonicity · bounded promotion · deterministic, internal scores ([§IX.4.7](../../exa-clone-spec.md#ix47-deep-dives)).
- **INV-121 · INV-122** A terminating deep loop · rerank reads indexed text only ([§IX.4.4](../../exa-clone-spec.md#ix44-interfaces--api), [§IX.4.7](../../exa-clone-spec.md#ix47-deep-dives)).
- **INV-123 · INV-124 · INV-125** Verbatim unit-run excerpts · every excerpt has reproducing locators · no hidden-block text in any excerpt ([§IX.5.7](../../exa-clone-spec.md#ix57-deep-dives)).
- **INV-126** Highlight work ≤ one L-pool batch per request ([§IX.5.7](../../exa-clone-spec.md#ix57-deep-dives)).
- **INV-205 · INV-207** (C3) Corpus-derived data stays in scope (`TC` in cache and coalescing keys) · one-way statistics in fusion ([§IX.2.6](../../exa-clone-spec.md#ix26-high-level-design), [§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives)).
- Frame invariants it relies on: **INV-4** removal dominates, **INV-8** fail loud, **INV-11** one read set per request, **INV-20** inference never relaxes a hard constraint, **INV-21** additive routing, **INV-22** completeness needs a recall estimate.

## 4. Key decisions

| Decision | Alternative rejected | Where |
|---|---|---|
| The tier (`type`) is the client's contract: the router varies the plan inside it and never escalates or demotes | LLM query rewriting on `lite`/`auto` (≈ 300 ms against 3 ms of `lite` slack) | [§IX.1.7](../../exa-clone-spec.md#ix17-deep-dives), [§IX.1.8](../../exa-clone-spec.md#ix18-trade-offs--alternatives); ADR-032 |
| Rules → calibrated exemplar kNN → abstain, reusing the one query vector | A trained router (training excluded by HD-9) | [§IX.1.8](../../exa-clone-spec.md#ix18-trade-offs--alternatives); ADR-032, ADR-060 |
| One in-process executor over typed, versioned plan templates | A durable workflow engine on the request path; mesh-level hedging and retries | [§IX.2.8](../../exa-clone-spec.md#ix28-trade-offs--alternatives); ADR-032 |
| Hedge at the sliding p95, only to a replica holding the bound `R` (≈ 96% on time for ≈ 5% extra RPCs) | A bigger deadline | [§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives) |
| Strict-`R` exact-repeat result cache, deny-filtered at every read | Bounded staleness; a semantic answer cache | [§IX.2.8](../../exa-clone-spec.md#ix28-trade-offs--alternatives); ADR-033 |
| Weighted RRF in fixed point with reserved slots per baseline generator | Convex combination at C0 (needs every missing score); per-query score normalisation | [§IX.3.8](../../exa-clone-spec.md#ix38-trade-offs--alternatives); ADR-035 |
| Filter, then collapse, then rank, inside `Fuse`; `compat` then emits the representative followed by every eligible, servable syndicated member seen in the execution, with no per-key cap, `extended` one result plus `alternates[]` | A linear post-fusion filter chain; collapsing syndicated copies in `compat`; the ≤ 5 expansion cap (lifted by Q-46(a)) | [§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives); ADR-035 item 5 as amended by ADR-076 item 1 (Q-44(a)) and ADR-080 item 1 |
| Find Similar in `compat` excludes only the source `doc_key` (and, with `excludeSourceDomain`, the source's hostname, exactly), so the source's cross-host copies may be returned; `extended` also excludes the source cluster | excluding the whole source cluster in `compat` (flipped by the parity sweep) | Q-46(b); ADR-080 item 31; `76_X14` D2; [§IX.3.2](../../exa-clone-spec.md#ix32-requirements) |
| `lite` reads no tenant corpora: its closed allow-list has neither `corpora` nor `includePublic`, so either is `400 INVALID_REQUEST_BODY` in both profiles, and a key's `defaultCorpora` are skipped with `CORPORA_SKIPPED`; `lite` reserves no corpus fan-out | adding corpus fan-out inside `lite`'s 3 ms slack | Q-47(8); ADR-080 item 16; [§IX.2.6](../../exa-clone-spec.md#ix26-high-level-design) |
| `lite` reads its rerank window's content from the regional content cache only, in an 8 ms stage with a 15 ms soft cap; unread slots keep their fused rank (`content_partial`); T0 content is pinned in the cache | an unbudgeted content read on `lite` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope); ADR-078 item 10; see REQ-X10-14 |
| Each selected corpus is a separate RRF input; ⌈W/5⌉ rerank window slots go to the best corpus candidates, so rerank GPU is unchanged; private documents take the neutral value of authority and quality features | comparing raw scores across scopes; a public-web prior that buries private documents | [§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives), [§IX.4.6](../../exa-clone-spec.md#ix46-high-level-design); ADR-077 item 4; see REQ-X9-06 |
| H2 neither hedges nor retries KE router calls; the KE hedges its partition RPCs internally | serving-side hedging of KE calls | [§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives); ADR-079 item 8 |
| A light → heavy cross-encoder cascade (50 → 15 → k) plus a bounded feature blend | Heavy over the whole window (3.3× GPU); LLM listwise reranking; click-trained LTR | [§IX.4.8](../../exa-clone-spec.md#ix48-trade-offs--alternatives); ADR-036 |
| Deep tiers pool-then-rerank, and the LLM selects but never orders | A full cascade per sub-search (≈ 39% more deep GPU) | [§IX.4.7](../../exa-clone-spec.md#ix47-deep-dives); ADR-036 item 6 |
| Passage units cut once at ingest; per-request two-stage highlight scoring | Precomputed highlights; a long-context single pass (30–47× the GPU) | [§IX.5.8](../../exa-clone-spec.md#ix58-trade-offs--alternatives); ADR-037 |

## 5. Numbers worth reciting

| Quantity | Value | Line | Anchor |
|---|---|---|---|
| Retrieval executions (mean · peak) | 4,460 · 11,151 exec/s | `H:exec_total`, `H:exec_peak` | [§IX.1.3](../../exa-clone-spec.md#ix13-back-of-envelope) |
| `lite` routing allocation · slack against the 200.0 ms p50 target (the slack ratified as the default by Q-47(9), PROPOSED until K2 measures it) | 3.00 ms · 3.00 ms | `H:bud_lite_route`, `H:bud_lite_slack`, `H:slo_lite_p50` | [§IX.1.3](../../exa-clone-spec.md#ix13-back-of-envelope) |
| Shard RPCs per execution · at peak, all regions | 38.7 · 431,541 RPC/s | `H:fanout_per_exec`, `H:shard_rpcs_peak` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |
| All shards on time | 67.8% | `H:p_all_shards_on_time` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |
| `auto` p50 allocation · deadline | 525.0 ms · 5,000 ms | `H:bud_auto_sum`, `H:slo_auto_deadline` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |
| Result-cache hit · memory per region | 0.05 · 35.5 GB | `H:result_cache_hit`, `H:result_cache_bytes` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |
| Light depth (`auto` · `lite`) · window factor | 50.0 · 20.0 · 1.10 | `H:cands_light_auto`, `H:cands_light_lite`, `H:fuse_window_factor` | [§IX.3.3](../../exa-clone-spec.md#ix33-back-of-envelope) |
| Heavy · light rerank GPU per `auto` execution | 14.6 · 3.36 GPU-ms | `H:heavy_rerank_gpu_ms`, `H:light_rerank_gpu_ms` | [§IX.4.3](../../exa-clone-spec.md#ix43-back-of-envelope) |
| Rerank quantum | 0.0156 logit (1/64) | `H:rerank_quantum` | [§IX.4.3](../../exa-clone-spec.md#ix43-back-of-envelope) |
| Highlight GPU per `auto` request | 4.45 GPU-ms | `H:highlight_gpu_ms_per_request` | [§IX.5.3](../../exa-clone-spec.md#ix53-back-of-envelope) |
| `lite` p50 allocation · its content and fuse stages | 197.0 ms · 8.00 ms · 1.00 ms | `H:bud_lite_sum`, `H:bud_lite_content`, `H:bud_lite_fuse` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |
| `lite` content reads · T0 content pinned in the cache (share) | 20,900 reads/s · 8.94 TB (40.0%) | `H:lite_content_reads_per_s`, `H:content_cache_t0_pin_bytes`, `H:content_cache_t0_pin_fill` | [§IX.2.3](../../exa-clone-spec.md#ix23-back-of-envelope) |

## 6. Build

- **Stage.** All five boxes are S0 (work package S0-J: S0 routing rules and CPU encoder; executor, read-set binding, deadlines, `PARTIAL_RESULTS`, the result cache; RRF k = 60 over lexical and dense; light 50 → heavy 15; hydration and highlights) ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites), [§IX.0](../../exa-clone-spec.md#ix0-overview-the-read-path)). Round 2: the `lite` content stage is S0 (see REQ-X10-14); `compat`'s syndicated-member expansion is S0 and `extended`'s `alternates[]` field S4 (see REQ-H3-08 as amended; round 3 adds the 8-copy fixture `H3-FX-2` and the mobile-copy Find Similar fixture `H3-FX-3`, CT-383 rows); corpus binding, generators and fusion are S7 (see REQ-X9-05, REQ-X9-06). Later: `Expand`, `LlmSelect` and `ContextPack` at S2; entity joins at S1; C1 clauses at S4; five runtime clauses at S8, simulated from S0 ([§IX.2.12](../../exa-clone-spec.md#ix212-acceptance-criteria-build-stage--hardening-hooks), [§IX.3.12](../../exa-clone-spec.md#ix312-acceptance-criteria-build-stage--hardening-hooks), [§IX.4.12](../../exa-clone-spec.md#ix412-acceptance-criteria-build-stage--hardening-hooks), [§IX.5.12](../../exa-clone-spec.md#ix512-acceptance-criteria-build-stage--hardening-hooks)).
- **Hardening hooks** ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)). Routing: the `RouterRelease` behind its gate from day one; multilingual exemplars and per-tier filter statistics off; routing determinism across N ≥ 2 replicas; cashed in at S9 ([§IX.1.12](../../exa-clone-spec.md#ix112-acceptance-criteria-build-stage--hardening-hooks)). Runtime: `ExecContext`, binding, deadlines, `PARTIAL_RESULTS` and spans from day one; scatter, hedging, ARS and the execution-unit limiter off; ≈ 39 shard RPCs with tail injection and the hedge budget; cashed in at S8 ([§IX.2.12](../../exa-clone-spec.md#ix212-acceptance-criteria-build-stage--hardening-hooks)). Fusion, rerank and hydration: their contracts from day one; weighted RRF, features and the L pool off; an eligibility-and-collapse property test; cashed in at S9 ([§IX.3.12](../../exa-clone-spec.md#ix312-acceptance-criteria-build-stage--hardening-hooks)).

## 7. Where to read next

- [§IX.0](../../exa-clone-spec.md#ix0-overview-the-read-path): the fixed hop order of the read path, in one diagram.
- [§IX.2.7](../../exa-clone-spec.md#ix27-deep-dives): the fan-out tail, binding under independent activation, the degradation lattice and caching.
- [§IX.3.7](../../exa-clone-spec.md#ix37-deep-dives): score where comparable, rank where not; why reserved slots.
- [§IX.4.7](../../exa-clone-spec.md#ix47-deep-dives): the cascade as admission control, the bounded blend and determinism.
- [§IX.5.7](../../exa-clone-spec.md#ix57-deep-dives): one unit layer, the GPU envelope, hydration order and ContextPack.
