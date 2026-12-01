# Digest: Part X — Agentic products

Digest of [Part X](../../exa-clone-spec.md#part-x--agentic-products) (ledger row O8, Q-43(d)). It adds no facts, and where it differs from the spec, the spec governs. Numbers are worksheet v4 · price book v2 (GCP list, us-central1), design point unless marked, and they resolve in [§H.3](../../exa-clone-spec.md#h3-derived-quantities-by-line-id).

## What this Part owns

Part X owns the products that sell work above the one serving stack. It owns no index ([§X.0](../../exa-clone-spec.md#x0-overview-the-agentic-path)). There are two execution paths. **Synchronous** products run as plans inside the request executor over one read set: Answer and the shared synthesis engine ([§X.1](../../exa-clone-spec.md#x1-answer)), and code context, a query class over Search whose only endpoint is the deprecated-compatible `POST /context` façade over the same recipe ([§X.5](../../exa-clone-spec.md#x5-code-context); ADR-076 item 8). **Durable** products run as jobs on one runtime per region, never in serving frontends: Agent runs ([§X.2](../../exa-clone-spec.md#x2-deep-research-agent)), and Websets, enrichments, imports and Monitors ([§X.3](../../exa-clone-spec.md#x3-websets-and-monitors)), plus Batch. The runtime ([§X.4](../../exa-clone-spec.md#x4-durable-job-runtime-and-llm-gateway)) owns the job store, the step protocol, the billable and COGS ledgers, cancellation, events and webhooks, the citation index and the **LLM gateway**, the only egress for generative calls. Every section applies ten shared patterns. Examples: reserve before you spend, citations are server-resolved ids, the model proposes and code disposes, untrusted text is data, and replay comes from state, not transcripts ([§X.0](../../exa-clone-spec.md#x0-overview-the-agentic-path)). Round 2 lets Answer, Agent, Websets and Monitors read tenant-private corpora (C3): each search binds its own `TC`, items never mint shared ids, and corpus content reaches only `zdr_eligible` model deployments (ADR-077; [§XI.3](../../exa-clone-spec.md#xi3-tenant-private-corpora-c3)).

## Contracts

The owner is a ledger row. Rows are defined in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)), and each section's item 4 is its interface ([§X.1.4](../../exa-clone-spec.md#x14-interfaces--api), [§X.2.4](../../exa-clone-spec.md#x24-interfaces--api), [§X.3.4](../../exa-clone-spec.md#x34-interfaces--api), [§X.4.4](../../exa-clone-spec.md#x44-interfaces--api), [§X.5.4](../../exa-clone-spec.md#x54-interfaces--api)). Observed compat rows (CT-003, CT-006, CT-008…010, CT-011) resolve to the normative rows below.

| Section (row) | CT · interface |
|---|---|
| [§X.1](../../exa-clone-spec.md#x1-answer) Answer (I1) | CT-028 Search SSE stream · CT-031 `POST /answer` plus SSE · CT-246 `SynthesizeRequest` / `SynthesisResult` · CT-247 `GroundingVerifier` · CT-248 alias profile artifact · CT-249 `SynthEvent` internal stream · CT-250 `SynthesisRecord` · CT-251 notice codes (`INSUFFICIENT_EVIDENCE` …) |
| [§X.2](../../exa-clone-spec.md#x2-deep-research-agent) Agent (I2) | CT-025 Agent Monitors API (`POST /agent/monitors`) · CT-252 `EffortProfile` · CT-253 `TaskSpec` + `ResearchPlan` · CT-254 `Finding` / evidence ledger · CT-255 `TargetTable` · CT-256 `CompiledOutputSchema` · CT-257 Agent event vocabulary · CT-258 grounding assembly · CT-259 Agent eval record |
| [§X.3](../../exa-clone-spec.md#x3-websets-and-monitors) Websets and Monitors (I3) | CT-033 Websets API · CT-034 Imports API · CT-035 Websets events and webhooks · CT-036 Search Monitors API and webhook payloads · CT-037 Websets monitors API · CT-076 Monitor window cursor · CT-260 collection spec · CT-261 candidate record · CT-262 verdict record · CT-263 item → `webset_item` · CT-264 enrichment cell · CT-265 item correction · CT-266 recall estimate · CT-267 seen-set entry and novelty memory · CT-269 write-back batch (C3) |
| [§X.4](../../exa-clone-spec.md#x4-durable-job-runtime-and-llm-gateway) Runtime and gateway (I4) | CT-032 Agent runs API plus events · CT-045 `Idempotency-Key` · CT-047 canonical job model, state machine and events · CT-054 Batch API (C2) · CT-056 Connect tool registry (C2) · CT-060 webhook delivery policy · CT-270 LLM gateway call · CT-271 budget ledger API (+ envelope lease) · CT-272 tool-call envelope · CT-273 step record · CT-274 job event relay and stream · CT-275 model-class routing policy · CT-276 schedule record · CT-277 COGS attribution record · CT-376 citation index |
| [§X.5](../../exa-clone-spec.md#x5-code-context) Code context (I5) | CT-278 `CodeFacets` · CT-279 `ExampleUnits` · CT-280 `PackageCatalogue@gen` · CT-282 policy `code@v` · CT-283 `ReleaseEvent` → `RecrawlRequest` · CT-284 S-QC09 suite · CT-285 code-context recipe + SDK helper |

Consumed, not owned: CT-016 model-serving envelope (§VI.3), CT-379 lease broker (§XI.1), CT-242 ContextPack (§IX.5), CT-072 KE cursor (§VII.5) and CT-268 release stamps (§VIII.5).

## Invariants

The one-line texts are from the register ([§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210)).

- **INV-6** Budget ownership: settled ≤ reserved, and one billable post per step key.
- **INV-14** Stable continuation for job and Webset cursors.
- **INV-18** Wire compatibility: compat shapes stay exact.
- **INV-19** Run-id-first.
- **INV-22** Completeness needs a recall estimate.
- **INV-127** No unsupported delivered statement.
- **INV-128** Citations ⊆ pack ⊆ read set.
- **INV-129** No instruction disables grounding.
- **INV-130** No evidence, no value.
- **INV-131** Untrusted content never steers.
- **INV-132** The controller owns stopping.
- **INV-133** An item exists only if all its criteria are `yes`.
- **INV-134** One live item per entity key.
- **INV-135** No repeated paid verification.
- **INV-136** No monitor re-delivery.
- **INV-137** Enrichments are valid and cited.
- **INV-138** Log-ordered billing.
- **INV-139** Holds resolve only on evidence.
- **INV-140** No silent model substitution (merged into INV-58).
- **INV-141** Job isolation.
- **INV-142** Controller determinism.
- **INV-143** Code lines and package names are verbatim.
- **INV-144** Version attribution carries rule, clock and cut.
- **INV-145** Removal reaches code examples, including clusters.
- **INV-204** Structured answers are valid or an error.

## Key decisions

| Decision | Alternative rejected | ADR · anchor |
|---|---|---|
| Answer is an H2 plan template over one read set: one pack and one engine for five callers | Answer as a durable job; a separate service over the public API | ADR-032 · [§X.1.8](../../exa-clone-spec.md#x18-trade-offs--alternatives) |
| Answer gates each sentence through a small calibrated cross-encoder before sending, because its stream has no reset | an LLM judge on every answer (≈ +32% of all LLM tokens) | ADR-061, ADR-065 · [§X.1.7](../../exa-clone-spec.md#x17-deep-dives) |
| Agent: an orchestrator over typed ledgers, with context rendered from the ledgers | one ReAct transcript (context rot, replay divergence, an injection channel) | [§X.2.8](../../exa-clone-spec.md#x28-trade-offs--alternatives) |
| Priced efforts are fixed-price contracts: reservations against a COGS cap of ρ·price, enforced by a stop ladder in code | a learned effort router | [§X.2.7](../../exa-clone-spec.md#x27-deep-dives) |
| Websets are I4 job kinds over **one shared collection engine** and verdict vocabulary, behind a compat façade | translating a Webset into Agent runs (loses the per-kind controllers and the exact wire) | ADR-046 · [§X.3.8](../../exa-clone-spec.md#x38-trade-offs--alternatives) |
| Verification is a cost-ordered cascade in which `unclear` is a calibrated abstention whose rate is a cost knob. Criteria are open-world, so unknown is never `no` | one frontier-model call per candidate per criterion (5–25× the token budget) | [§X.3.7](../../exa-clone-spec.md#x37-deep-dives), [§X.3.8](../../exa-clone-spec.md#x38-trade-offs--alternatives) |
| Monitor windows follow the release clock, and seen documents are dropped before any model call | wall-clock windows (miss late-indexed pages) | ADR-015, ADR-045 · [§X.3.8](../../exa-clone-spec.md#x38-trade-offs--alternatives) |
| Two ledgers (billable and COGS) with upper-bound reservations and evidence-only holds | one ledger; retries inside provider SDKs | ADR-044 · [§X.4.7](../../exa-clone-spec.md#x47-deep-dives), [§X.4.8](../../exa-clone-spec.md#x48-trade-offs--alternatives) |
| State-derived controllers over ledgers. Cancellation is log-first and fenced | event-sourced code replay (≈ 60 MB histories against a 50 MB cap); cross-region job failover | ADR-043, ADR-044, ADR-046 · [§X.4.8](../../exa-clone-spec.md#x48-trade-offs--alternatives) |
| The gateway owns class routing, quota and the only retry layer. It has no generative response cache | a gateway response cache (nondeterminism, cross-tenant leakage) | ADR-033 · [§X.4.8](../../exa-clone-spec.md#x48-trade-offs--alternatives) |
| Code context is a QC-09 policy bundle over Search plus a recipe; `/context` is served as a deprecated-compatible façade over it (`Deprecation: true`, the last documented shape, ADR-080 item 26, OQ-471 closed). Version is a ranking feature and a label, never an inferred filter | a dedicated endpoint; a 410 for `/context` (the round-1 reading); an inferred version filter | ADR-039, ADR-076 item 8 · [§X.5.8](../../exa-clone-spec.md#x58-trade-offs--alternatives) |
| A package the catalogue does not know is never substituted or boosted; `extended` carries `PACKAGE_UNKNOWN` (an ADR-kept `extended`-only code); a registry fetch needs ≥ 3 distinct non-ZDR teams; no close-match suggestions | suggesting a near name (could steer an agent to a typosquatted package) | ADR-078 item 8 · [§X.5.7](../../exa-clone-spec.md#x57-deep-dives); see REQ-X10-13 |
| Compat Answer text carries inline `[n]` markers resolving to `citations[n-1]`, cited sources first (ADR-080 item 29; OQ-457 closed); Answer schemas are admitted against an estimated output-token budget | fixed Answer schema limits (≤ 25 properties, ≤ 3 levels) | Q-44(e); ADR-047 item 3 as amended by ADR-076 item 5 · [§X.1.2](../../exa-clone-spec.md#x12-requirements); see REQ-X8-2, REQ-X8-3 |
| An empty-gate Answer (no grounding) makes no LLM call but bills `answer.request{model}`, because the reference's pricing page lists no exemption, so the saving is COGS only; billing rule (vii) stays Search-only | a zero-priced empty-gate Answer (round 2) | ADR-047, ADR-080 item 28 · [§X.1.2](../../exa-clone-spec.md#x12-requirements) |
| A usage-reserved page never becomes a Websets item: an item must be model-verified and a reserved page cannot be a verifier input, so the candidate is dropped as unverifiable; K2 counts drops by basis and surface, with no per-item disclosure | admitting reserved pages without verification | Q-47(1); Q-44(b); ADR-050 item 3 as amended by ADR-080 item 9 · [§X.3.6](../../exa-clone-spec.md#x36-high-level-design) |
| A model call whose prompt carries `tenant_corpus` content reaches only `zdr_eligible` deployments, else fails typed and is never rerouted; prefix and KV caches are salted per tenant | rerouting corpus content to any available deployment | ADR-077 item 8 · [§X.4](../../exa-clone-spec.md#x4-durable-job-runtime-and-llm-gateway); see REQ-X9-18 |

## Numbers

| Quantity | Value | Line |
|---|---|---|
| Answer requests | 160.0 req/s (v0 0.2) | `H:req_answer` |
| Tokens per Answer, alias-weighted | 7,688 tokens | `H:answer_tokens_mean` |
| Synthesis calls checked by the verifier, all callers | 426.3 calls/s | `H:synth_calls_per_s` |
| Answer LLM cost per 10³ requests vs the p99 ceiling | 0.725 vs 3.00 USD | `H:unit_req_answer_llm`, `H:ceiling_answer_p99_per_1k` |
| Answer latency targets | p50 2,000 ms · p99 6,000 ms | `H:slo_answer_p50`, `H:slo_answer_p99` |
| Agent runs started · concurrent | 2.00 runs/s · 360.0 runs | `H:agent_runs_per_s`, `H:agent_concurrent` |
| Websets candidates evaluated · self-hosted lane | 1,500 candidates/s · 45.0 GPUs | `H:websets_candidates_per_s`, `H:llm_lane_gpus` |
| Job retrieval executions (Agent + Websets + Monitors) | 291.6 exec/s | `H:exec_jobs` |
| All LLM tokens · synchronous share | 8.76×10⁶ tokens/s · 78.5% | `H:llm_tokens_per_s`, `H:llm_sync_share` |
| External tokens vs one provider's top tier · LLM spend | 45.5× mean · $3.23M/month | `H:provider_ratio_mean`, `H:cost_llm_month` |
| QC-09 executions (hypothetical), mean · peak | 669.1 · 1,673 exec/s | `H:qc09_exec_per_s`, `H:qc09_exec_peak` |
| Code-bearing docs · example records (hypothetical) · catalogue per serving node | 2.00×10⁹ · 1.00×10¹⁰ · 3.04 GB | `H:code_docs`, `H:code_examples`, `H:code_catalogue_bytes_node` |
| Heavy example rerank, rejected: GPUs provisioned | 57.0 GPUs | `H:qc09_heavy_rerank_gpus_provisioned` |

The back-of-envelope tables are [§X.1.3](../../exa-clone-spec.md#x13-back-of-envelope), [§X.2.3](../../exa-clone-spec.md#x23-back-of-envelope), [§X.3.3](../../exa-clone-spec.md#x33-back-of-envelope), [§X.4.3](../../exa-clone-spec.md#x43-back-of-envelope) and [§X.5.3](../../exa-clone-spec.md#x53-back-of-envelope). §X.5's figures are derived in the note on the v2 basis, and no worksheet line covers them yet.

## Build

- **Stages** ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)): S2 builds the LLM gateway, the synthesis engine and Answer (WPs S2-A, S2-B, S2-D). S3 builds the job runtime with its citation index, Agent runs and the Websets core (S3-A…S3-D). S4 adds Monitors, imports and code context (C1), with the deprecated-compatible `/context` and `PACKAGE_UNKNOWN` (see REQ-X10-13). S6 adds Batch, Connect, Agent Monitors and `effort: max` (C2). S7 adds HD-8 write-back and tenant-private corpora on every product (C3). Load at the design point is S8.
- **Hardening hooks** ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)): I1 has the engine and verifier contracts from day one, the `pro`/`research` judges off, and cassette replay as its proof, cashed in at S9. I2 and I3 have ledgers, stop reasons, events and the verdict model, with self-hosted verification pools and recall certification off. Their proof is controller determinism (INV-142), cashed in at S8 and S6. I4 has CT-047, the step protocol, two ledgers and the cancel fence. Its sharded job store and broker are off, and its proof is a worker crash mid-step, a cancel with ≥ 30 in flight, and billing by commit order (INV-138), cashed in at S8 and S9. I5 now has its own hook row (see REQ-X10-12; ADR-078 item 7), closing the round-1 GAP: `PackageCatalogue@gen` bound to `R`, `code_facets` and `CodeIntent` from day one, with release-triggered recrawl and the C2 example index off at v0 ([§X.5.12](../../exa-clone-spec.md#x512-acceptance-criteria-build-stage--hardening-hooks)).

## Where to read next

- [§X.0](../../exa-clone-spec.md#x0-overview-the-agentic-path): the two paths, the component boxes and the ten shared patterns.
- [§X.4.7](../../exa-clone-spec.md#x47-deep-dives): ledgers, cancellation, the gateway and determinism (read first; §X.1–§X.3 cite it).
- [§X.1.7](../../exa-clone-spec.md#x17-deep-dives): sentence-gated streaming and the grounding cascade.
- [§X.3.7](../../exa-clone-spec.md#x37-deep-dives): the verification cascade, item identity, Monitors on the release clock.
- [§X.2.7](../../exa-clone-spec.md#x27-deep-dives): priced efforts and untrusted-text isolation.
- [§X.5.7](../../exa-clone-spec.md#x57-deep-dives): version attribution and `code@1` packs.
