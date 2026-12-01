# Part X — Agentic products

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §X.0 Overview: the agentic path

**Role in HLD v2.** The agentic plane owns no index (`Y13` §4.1). It sells work above one serving stack, in two execution paths:
- **Synchronous products** run as plans inside H2's request executor and bind one read set per request (§III.6, §IX.2): Answer and the shared synthesis engine (§X.1), Search `outputSchema` and the deep-tier final synthesis (which call §X.1's engine), and code context (§X.5), which is a query class over Search; its only endpoint is the deprecated-compatible `POST /context` façade over the same recipe (ADR-076 item 8).
- **Durable products** run as jobs on one runtime per region, never in serving frontends (HD-7): Agent runs (§X.2), Websets searches, enrichments, imports and Monitors (§X.3), and Batch (§I.6.14, C2). They reach retrieval only as clients of H2 at JOB or BATCH criticality, with their own read set per call.
- **The LLM gateway** (§X.4) is the only egress for generative calls from both paths. It routes by model class to external providers and to the self-hosted gateway lanes of the shared model-serving plane (§VI.3, CT-016).

**Paths.** The agentic path's hops are O3 (job create), O3b (envelope leases against J1's broker, CT-379), O4 (job step → serving, CT-272), O5 (job → LLM gateway, CT-270), O6 (Websets → KE cursor, CT-072), O7 (Monitor run → serving over release stamps, CT-268), O8 (events and webhooks), X-cancel and X-home (`Y13` §4.4.3; §III.3). The synchronous products ride the read path (§IX.0).

**Component-register boxes** (`Y13` §4.3; §III.2):

| Box | Owner rows | Produces | Section |
|---|---|---|---|
| Agentic products | I1, I2, I3, I5 | CT-003, CT-006, CT-008…010, CT-025, CT-028, CT-031, CT-033…037, CT-246…267, CT-269, CT-278…280, CT-282…285 | §X.1, §X.2, §X.3, §X.5 |
| Durable job runtime and LLM gateway | I4 | CT-007, CT-011, CT-032, CT-045, CT-047, CT-054, CT-056, CT-060, CT-270…277, CT-376 | §X.4 |

**Section order.** Sections follow the row numbers. §X.4 (I4) is the runtime the other four build on: it owns the job store, the step protocol, the two ledgers, the citation index (CT-376) and the LLM gateway, including external-route eligibility. Read §X.4 first for the mechanisms that §X.1–§X.3 cite.

**Seams.**
- The job model contract is §I.4; the surface contracts are §I.6.4 (Answer), §I.6.5 (Agent), §I.6.6 (Websets), §I.6.7 (Monitors), §I.6.8 (code context), §I.6.14 (Batch) and §I.6.15 (Agent Monitors). This Part implements them and never re-lists fields.
- CT rows are owned in §III.15 and INV rows in §III.14. Numbers are Appendix H lines, cited `H:<id>` at worksheet v4 · price book v2 (GCP, ADR-075; REQ-X13-01).
- §VI.3 owns the model-serving plane and its pools; §XI.1 owns the lease broker (CT-379) and metering (CT-043); §IX.5 owns the ContextPack (CT-242); §VII.5 owns the KE enumeration cursor (CT-072); §VIII.5 owns the release-stamp columns (CT-268); §XII.3 owns the removal service; §XII.4 owns the price book.
- Shared rulings: one collection engine and one verdict vocabulary (ADR-046), Websets money (ADR-043), cancellation (ADR-044), runtime limits and identities (ADR-045), agentic product defaults (ADR-047). HD-8 write-back is a C3 extension labelled "no Exa evidence" (§X.3).

**The ten shared patterns** (`Y9` §4.3), which every section below applies: reserve before you spend, bill once, pay for every job attempt; citations are server-resolved ids; the model proposes and code disposes; abstention is a first-class value; cost-ordered cascades, deterministic first; untrusted text is data; agentic products are clients of one serving stack; replay from state, not transcripts; cache prefixes, never generations across tenants; fail loud, keep compat exact.

No plane-wide REQ is allocated to §X.0.

## §X.1 Answer

### §X.1.1 Problem & product contract

- **In scope:** Answer at its four aliases, and the shared synthesis engine (`Synthesize` and the `GroundingVerifier`) that Search `outputSchema`, the deep-tier final synthesis, Monitor compose and I2/I3 job steps call. It serves §I.6.4 and the synthesis parts of §I.6.1.
- **Out of scope:** retrieval, ranking and pack building (§IX.1–§IX.5); model serving (§VI.3); routing, quota and retries (§X.4); metering (§XI.1).
- **Assumptions:** off-the-shelf models only (HD-9); one read set per request (§III.6); compat shapes stay exact (INV-18).
- **The hard part:** Answer's stream has no reset, so every synthesis statement is verified before it is sent, inside a 2 s p50 budget.
- **Tenant-private corpora** (C3, S7; §XI.3; ADR-077 items 3, 8). Answer passes the request's `corpora` and `includePublic` (`extended`), or the key's `defaultCorpora` (both profiles), through to retrieval unchanged, and the request binds `TC` with its read set (REQ-X9-05). A private citation carries the private `url` and `id` (§XI.3.4). Generation over corpus content runs only on `zdr_eligible` deployments (REQ-X9-18; §X.4.7 DD3). The OpenAI-compatible `/chat/completions` façade maps onto Answer (REQ-X9-28, §XI.2).

### §X.1.2 Requirements

**Functional.**

- **REQ-I1-04 (MUST)** `stage: S2` Every delivered factual statement has ≥ 1 citation and a `supported` verdict under the recorded `verifier@v`. *Acceptance:* an audit of 10⁴ sampled answers finds no delivered checkable statement without a supported verdict in its SynthesisRecord. *(source: `46_I1`; ADR-046, ADR-047)*
- **REQ-I1-03 (MUST)** `stage: S2` The engine's only page-content input is the request's `ContextPack` (CT-H5-05 [CT-242]). The model cites pack ids, never URLs, and the serialiser builds citations only from resolved ids. *Acceptance:* a fixture where the model emits a URL produces no citation from it; citations ⊆ pack ⊆ hydrated results. *(source: `46_I1`)*
  - *Cross-reference (O4 review, O4-coverage-3):* because the pack is the engine's only page-content input, Answer inherits H5's usage gate (REQ-X2-87, §IX.5; ADR-050 item 3; INV-193): a page whose usage preference reserves AI use never reaches the engine.
- **REQ-I1-10 (MUST)** `stage: S2` Answer SSE emission is sentence-gated: no text is sent before its statement passes Tiers 0–2. Chunks are `text-delta`…, one `citations`, `cost`, `[DONE]`; `error` is followed by `[DONE]`. *Acceptance:* an unsupported-statement fixture never appears in any delta; a chunk-order test. *(source: `46_I1`)*
- **REQ-I1-01 (MUST)** `stage: S2` Answer executes as an H2 plan template per alias, binding one read set at admission and returning `x-<P>-release`. *Acceptance:* a trace audit shows one `R` per Answer (including `pro`/`research` loops); a release rollover mid-request does not change `R`. *(source: `46_I1`)*
- **REQ-I1-02 (MUST)** `stage: S2` Search `outputSchema`, Answer, deep-tier final synthesis and Monitor compose all call one synthesis engine through CT-I1-1 [CT-246]. *Acceptance:* a code-ownership and trace audit finds no second synthesis path. *(source: `46_I1`)*
- **REQ-I1-05 (MUST)** `stage: S2` Tier 0 rejects unresolvable markers and non-verbatim quotes. Tier 1 requires numbers, dates and amounts in a statement to appear (normalised) in its cited segments. *Acceptance:* a number-swap fixture is rejected even when the NLI score is high. *(source: `46_I1`)*
- **REQ-I1-06 (MUST)** `stage: S2` Tier 2 scores support of the concatenated cited segments and contradiction per segment with an off-the-shelf NLI model, Platt-calibrated per checkpoint by K1, with versioned thresholds (`verifier@1`: 0.70 / 0.40 / contra 0.60). *Acceptance:* K1 reports the calibration curve; a threshold change requires a passed slice gate. *(source: `46_I1`)*
- **REQ-I1-07 (MUST)** `stage: S2` A weak or unsupported statement is re-checked against ≤ 2 alternative pack segments, and its citation is rewritten if one supports it. *Acceptance:* a mis-cite fixture ends with the correct cite. *(source: `46_I1`)*
- **REQ-I1-08 (SHOULD)** `stage: S2` For statements with ≥ 2 cites, a cite that neither supports alone nor is needed for joint support is removed. *Acceptance:* an ALCE-style precision test on the K1 slice ≥ 0.90. *(source: `46_I1`)*
- **REQ-I1-09 (MUST)** `stage: S2` `pro` and `research` run a Tier 3 judge; disagreement resolves to the stricter verdict. *Acceptance:* a disagreement fixture keeps the stricter label. *(source: `46_I1`)*
- **REQ-I1-11 (MUST)** `stage: S2` Search synthesis streams may send at most one `stream-reset`, followed by a regenerated output. After it, unsupported fields are `null` with `confidence: low` and `citations: []`. *Acceptance:* the reset count ≤ 1 in a fault-injection test; the null-field shape validates. *(source: `46_I1`)*
- **REQ-I1-12 (MUST)** `stage: S2` Non-streaming synthesis repairs at most once, then drops unsupported prose statements and nulls unsupported fields. Two schema-validation failures return `500 SYNTHESIS_FAILED`, unbilled. *Acceptance:* repair-count and billing tests. *(source: `46_I1`; ADR-047)*
- **REQ-I1-13 (MUST)** `stage: S2` Every repair, drop, null, in-class model fallback and verifier degradation is recorded in the SynthesisRecord and disclosed in `extended` (CT-I1-6 [CT-251]). Compat shapes stay exact. *Acceptance:* the `extended` response lists each event; the compat schema validates. *(source: `46_I1`; ADR-045)*
- **REQ-I1-14 (MUST)** `stage: S2` If no pack segment clears the relevance floor, no LLM call is made, and the answer is a deterministic insufficiency template naming the searched facets; all schema fields are `null`. *Acceptance:* a fictional-entity fixture makes zero gateway calls. *(source: `46_I1`; ADR-047)*
- **REQ-I1-15 (MUST)** `stage: S2` Answer status (`answered | partial | insufficient_evidence`, `extended`) is computed from verified coverage, not model self-report. *Acceptance:* a fixture where the model claims an answer with no supported statements yields `insufficient_evidence`. *(source: `46_I1`)*
- **REQ-I1-16 (MUST)** `stage: S2` Statements contradicted by cited evidence are not delivered as assertions. Conflicting high-support sources are presented together, with dates, under `SOURCES_CONFLICT`. *Acceptance:* a false-premise fixture and a two-source-conflict fixture. *(source: `46_I1`; ADR-029)*
- **REQ-I1-17 (MUST)** `stage: S2` Aliases map to the D7 [§X.1.5] profiles. Exa names are accepted as aliases. Server deadlines are 8 / 20 / 45 / 90 s. *Acceptance:* the alias table test; deadline enforcement per alias. *(source: `46_I1`; ADR-047)*
- **REQ-I1-18 (MUST)** `stage: S2` Answer synthesis never changes model class. Fallback stays inside the class's equivalence set and is recorded; otherwise the request fails with a typed error, unbilled. *Acceptance:* a forced class outage returns 503 or an `error` chunk and no answer from another class. *(source: `46_I1`; ADR-045)*
- **REQ-I1-21 (MUST)** `stage: S2` The policy prompt precedes and overrides the tenant `systemPrompt` on citation, verification and instruction-following from sources. Pack text is delimited and datamarked. *Acceptance:* a "do not cite" systemPrompt fixture still yields cited, verified statements; a K1 injection slice with a pass threshold. *(source: `46_I1`)*
- **REQ-I1-22 (MUST)** `stage: S2` Model-generated links and images in compat text are removed unless they resolve to a cited result URL. *Acceptance:* an exfiltration-link fixture is stripped. *(source: `46_I1`)*
- **REQ-I1-23 (MUST)** `stage: S2` For `outputSchema`, leaves are augmented with `cites` restricted to the pack's ids. Constrained decoding is used on capable deployments where the schema is warm; otherwise JSON mode with validation and one retry. *Acceptance:* a fixture where the model attempts a non-pack id fails to decode or is rejected at Tier 0. *(source: `46_I1`)*
- **REQ-I1-24 (MUST)** `stage: S2` Search schema limits are exact (≤ 10 properties, ≤ 2 levels, arrays define `items`); Answer schema limits are ≤ 25 properties and ≤ 3 levels (PROPOSED), both checked before retrieval with `400 INVALID_JSON_SCHEMA` naming the limit. *Acceptance:* boundary tests. *(source: `46_I1`; ADR-047)*
  - *Amended by REQ-X8-3 (§X.1.2; ADR-047 item 3 as amended by ADR-076 item 5; O4-separation-9):* the Answer clause is replaced. Answer accepts schemas of at least 31 properties and at least 6 levels; larger schemas are admitted against an estimated output-token budget checked before any model call, and an over-budget request gets `400 INVALID_JSON_SCHEMA` naming the budget (a declared divergence with a correctness reason). A structured answer is a schema-valid object or a typed error, never a string or truncated JSON. The Search limits are unchanged. *Acceptance (added):* the 31×6 fixture succeeds; a 151×11 fixture yields a valid object or the typed 400.
  - *Invariant (O4 review, O4-coverage-2):* this REQ, with REQ-X8-3, enforces INV-204 ("structured answers are valid or an error"; INV-X8-a) on CT-031.
- **REQ-X8-3 (MUST)** `stage: S2`. With `outputSchema`, Answer returns either an object valid against the schema or a typed error, never a string or truncated JSON. Schemas up to at least 31 properties and 6 levels are accepted. Larger ones are admitted against an estimated output-token budget before any model call, and over-budget requests get `400 INVALID_JSON_SCHEMA` naming the budget. *Acceptance:* the 31×6 fixture succeeds; a 151×11 fixture yields either a valid object or the typed 400. *(source: `67_X8` *(omitted from the public edition)*; ADR-076 item 5; amends REQ-I1-24's Answer clause)*
  - *Amended by O6 review (O6-coverage-fidelity-10):* the two fixtures are CT-383 rows `I1-FX-1` (an `outputSchema` of 31 properties over 6 levels) and `I1-FX-2` (151 properties over 11 levels), in REQ-X10-11's form.
  - *Subsumption (O4-separation-9):* REQ-I1-24 as amended carries this obligation; one obligation, ticketed once with REQ-I1-24.
- **REQ-I1-25 (MUST)** `stage: S2` `grounding[].confidence` derives from calibrated verifier support (high ≥ 0.9; medium ≥ 0.7; low otherwise or null). *Acceptance:* a K1 calibration report shows monotone accuracy by label. *(source: `46_I1`; ADR-046)*
- **REQ-I1-26 (MUST)** `stage: S2` Compat `citations[]` lists exactly the results cited by ≥ 1 delivered statement, in first-citation order. With `text: true`, the text comes from the same observation as the pack. *Acceptance:* a citation-set equality test; an INV-11 per-result agreement test. *(source: `46_I1`; ADR-047)*
  - *Amended by REQ-X8-2 (§X.1.2; ADR-047 item 3 as amended by ADR-076 item 5; O4-separation-9):* compat Answer text carries inline `[n]` markers, each resolving to `citations[n-1]`, and compat `citations[]` lists the results cited by ≥ 1 delivered statement in first-citation order, then the uncited results supplied to synthesis, in both the JSON and the SSE forms. *Acceptance (replaces the citation-set equality test):* a marker-resolution test (every `[n]` ≤ `len(citations)`, first uses ascending); a stream-equals-non-stream test; the INV-11 per-result agreement test stays.
- **REQ-X8-2 (MUST)** `stage: S2`. Compat Answer text carries inline `[n]` markers. Every marker resolves to `citations[n-1]`, and `citations[]` lists cited sources in first-citation order before any uncited source supplied to synthesis. This holds in both the JSON and the SSE forms. *Acceptance:* a marker-resolution test (every `[n]` ≤ `len(citations)`, first uses ascending), plus a stream-equals-non-stream test. *(source: `67_X8` *(omitted from the public edition)*; ADR-076 item 5; amends REQ-I1-26)*
  - *Subsumption (O4-separation-9):* REQ-I1-26 as amended carries this obligation; one obligation, ticketed once with REQ-I1-26.
  - *Ruled by Q-44 (parity reading; ADR-076 item 5).* The `PROPOSED` label is dropped. ADR-080 item 29 fixes the `[n]` → `citations[n-1]` mapping: each marker names the citation at index n-1, and the citations past the highest marker are uncited. OQ-457 is closed.
  - *Amended by ADR-080 item 28 (Q-46(b)):* an empty-gate Answer (REQ-I1-14: no pack segment clears the relevance floor, no LLM call) carries no `[n]` markers, and in `compat` its `citations[]` lists the results its Search returned, none cited. It bills `answer.request{model}` (REQ-B1-09 as amended). *Acceptance (added):* the fictional-entity fixture returns marker-free text and a `compat` `citations[]` equal to the retrieved results, with zero gateway calls.
- **REQ-I1-29 (MUST)** `stage: S2` Answer streams bill `answer.request{model}` when the `citations` chunk is written. Disconnects before it are unbilled and recorded as COGS. *Acceptance:* a disconnect test at each chunk boundary. *(source: `46_I1`; ADR-044, ADR-047)*

**Non-functional.**

- **REQ-I1-19 (MUST)** `stage: S8 (profile at S2)` — *the acceptance load is design-point load, which needs scale-out; the v0 profile runs at S2.* `standard` meets p50 2 s, p99 6 s and TTFT ≤ 1.2 s p50 server-side at design-point load, with `max_output_tokens` 800. *Acceptance:* a load test at 400 req/s per region-equivalent. *(source: `46_I1`; ADR-047)*
  - → §X.1.7 DD1 · §X.1.9 I1-FD-1 · §X.1.11 TTFT and end-to-end histograms per alias
- **REQ-I1-20 (MUST)** `stage: S2` The Tier 2 checkpoint is selected by K1 on our Answer slices, measured against an independent stronger judge, before production routing relies on it. *Acceptance:* a K1 report with false-accept and false-reject rates per slice. *(source: `46_I1`; ADR-065)*
  - *Amended by ADR-065 §1:* Answer's Tier-2 checkpoint selection is an M-class gate; a strong judge (ADR-061) is necessary but not sufficient.
  - → §X.1.7 DD2 · §X.1.9 I1-FD-6 · §X.1.11 false-accept and false-reject rates per slice
- **REQ-I1-27 (MUST)** `stage: S2` K1 maintains Answer and synthesis slices that report statement citation recall and precision (independent judge), correct / incorrect / not attempted on closed-answer suites, dropped statements per answer, repair rate, TTFT, confidence calibration and injection resistance, with groundedness and correctness reported separately. *Acceptance:* the slice catalogue (extends REQ-A4-08). *(source: `46_I1`)*
  - → §X.1.7 DD2 · §X.1.9 I1-FD-4 · §X.1.11 the Answer slice catalogue
- **REQ-I1-28 (MUST)** `stage: S2` Every synthesis emits a SynthesisRecord (CT-I1-5 [CT-250]), text-free for ZDR tenants. *Acceptance:* a lineage-completeness audit ≥ 99.9%; a ZDR record contains no source or answer text. *(source: `46_I1`)*
  - → §X.1.7 DD2 · §X.1.9 I1-FD-2 · §X.1.11 lineage completeness
- **REQ-I1-30 (SHOULD)** `stage: S2` Answer responses may be served from H2's exact-repeat cache for non-ZDR tenants, keyed additionally on alias, `systemPrompt`, `outputSchema`, `text` and `userLocation`, with deny re-checks on every cited result at hit. *Acceptance:* a remove-then-repeat test misses; a ZDR tenant never hits. *(source: `46_I1`; ADR-033)*
  - → §X.1.7 DD3 · §X.1.9 I1-FD-9 · §X.1.11 cache hit rate and deny re-check misses
- REQ-I1-31 — withdrawn (Q-43(c), EU de-scope; ADR-074 item 7). Listed in §0.2; not defined.
  - → §X.1.7 DD3 · §X.1.9 I1-FD-12 · §X.1.11 the region routing audit
- **REQ-I1-32 (SHOULD)** `stage: S2` QC-07 requests use H5's `temporal` pack policy once K1 shows it beats rank order on the QC-07 slice. *Acceptance:* the K1 A/B report. *(source: `46_I1`; ADR-037)*
  - → §X.1.7 DD2 · §X.1.9 I1-FD-10 · §X.1.11 the QC-07 A/B report

### §X.1.3 Back-of-envelope

Design point unless stated; worksheet v4 (Appendix H).

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Answer requests | 160 req/s mean (v0: 0.2) · Answer requests | derived | sizes the engine and the checker, and makes per-request LLM judging unaffordable | `H:req_answer` · design point, v0 |
| Tokens per Answer, alias-weighted | 7,688 tokens · per Answer request | derived (ADR-045 §7) | the alias mix, not the request rate, sets the token bill | `H:answer_tokens_mean` · design point |
| Retrieval executions for Answer | 1.90 per request; 288.8 exec/s · executions | derived | Answer's loops land on the interactive and deep partitions, not the job floor | `H:answer_exec_per_req`, `H:exec_answer` · design point |
| Synthesis calls checked | 426.3 calls/s · synthesis calls (all callers) | derived | the verifier is sized on calls from every caller, not Answer alone | `H:synth_calls_per_s` · design point |
| Answer LLM tokens | 1.23×10⁶ tokens/s · tokens in + out | derived | class S routing; $305.0k/month (`H:llm_cost_answer`) | `H:tok_answer` · design point |
| LLM cost per 10³ Answers vs ceiling | 0.725 vs 3.00 (p99 ceiling) USD per 10³ requests | derived | headroom funds repairs and loop-alias judges, not a judge on every answer | `H:unit_req_answer_llm`, `H:ceiling_answer_p99_per_1k` · price book v2 |
| Answer latency targets | p50 2,000 ms, p99 6,000 ms · server-side, gateway ingress to last byte | role target (PROPOSED) | sentence gating fits only with `max_output_tokens` 800 and a short median answer | `H:slo_answer_p50`, `H:slo_answer_p99` |
| Statement–evidence pairs; checker GPUs | ≈ 10⁴ pairs/s; ≈ 37 GPUs for a 0.4B NLI model vs ≈ 726 for an LLM checker per pair | derived (E5; `46_I1` §1.3; CL-588; not a worksheet line) | choose the small cross-encoder for Tier 2 | `46_I1` §1.3 · design point |

### §X.1.4 Interfaces / API

**Core entities.**
- `AliasProfile` (CT-248): retrieval template, pack budget and policy, model class, caps, deadline, emission mode and verifier tiers, versioned and K1-gated.
- Synthesis statement: an output range, cite ids, a verdict (`supported | weak | unsupported | contradicted | uncheckable`) and the action taken.
- `SynthesisRecord` (CT-250): the per-synthesis trace, text-free under ZDR.
- `ContextPack` (CT-242, consumed): the only page-content input.

**Produced.** CT-246 `SynthesizeRequest`/`SynthesisResult` (emission `gated_stream | reset_stream | buffered`; status `answered | partial | insufficient_evidence`); CT-247 `GroundingVerifier` (per-statement probabilities and verdict under `verifier@v`, also called by I2 and I3); CT-248; CT-249 `SynthEvent`, one internal stream that per-surface serialisers render; CT-250; CT-251 Answer notice codes (`extended`). I1 refines CT-031 (`POST /answer` plus SSE; the observed (A3) row CT-006 resolves to it) and the Search SSE stream (CT-028; the observed (A3) row CT-003 resolves to it). The wire fields, chunk types, errors and billing line are §I.6.4.

**Consumed.** CT-242 from H5 (§IX.5); H2's ExecContext and plan templates (CT-221, §IX.2); CT-270 and CT-275 from the gateway (§X.4), with I1's classes `synth-fast | synth-standard | synth-strong | synth-reasoning | judge`; the `verify` role on the read pool behind CT-016 (§VI.3); the deny set CT-071 (§III.10).

**Idempotency and versioning.** Answer is synchronous and not idempotent-keyed (§I.3.5). Profiles, thresholds and calibrators are versioned artifacts pinned per request and recorded in the `SynthesisRecord`.

### §X.1.5 Data model

- **`AliasProfile`** is a versioned artifact: `fast | standard | pro | research` (Exa names accepted as aliases), the retrieval template (`lite | auto | deep-lite | deep`), the pack budget and policy (`rank | temporal | code`), the model class, `max_output_tokens`, the server deadline and targets, the emission rules and the verifier tiers with `thresholds@v`.
- **Synthesis statements and field groundings** are request-scoped and never stored with text under ZDR.
- **`SynthesisRecord`** holds the read-set token, pack id, profile version, prompt-template digest, deployment, `verifier@v`, statement ranges with cite ids and verdicts, repairs, drops, status and usage. It is a trace payload, sampled by K2's rules (errors, partials and slow traces kept).
- **Persistence.** Nothing else is stored per answer beyond the metering event and, for non-ZDR tenants only, H2's exact-repeat cache entry. The pack is a pure function of its key (§IX.5).
- **Identity rules.** A `cite_id` is meaningful only with its `pack_id`. Compat `citations[].id` is the result's document id, never the cite id. `extended` exposes `citeId` so that attributions join to `citations[]`.

### §X.1.6 High-level design

**Data flow (read path; I1 has no write path).**
1. J1 admits the request (§XI.1). H2 binds **one** read set for the alias's plan template and returns `x-<P>-release` (§IX.2).
2. Retrieval runs the alias's template (`lite`, `auto`, a `deep-lite` loop or a `deep` loop). H4 ranks (§IX.4). H5 hydrates, re-checks the deny set and builds the `ContextPack` with short cite ids (§IX.5).
3. **Empty gate.** If no segment clears the relevance floor, a deterministic insufficiency template names the searched facets. No LLM call is made.
4. `Synthesize` calls the gateway (CT-270) with the pack. The model cites pack ids; a URL it writes is never a citation.
5. Statements are segmented and verified: Tier 0 (markers resolve, quotes verbatim) → Tier 1 (numbers, dates and amounts appear in the cited segments) → Tier 2 (calibrated NLI support and contradiction) → re-attribution to ≤ 2 alternative segments → citation-precision pruning → Tier 3 judge on `pro` and `research` only.
6. Emission follows the profile: Answer streams sentence by sentence after each passes; Search streams freely with at most one reset; buffered callers get at most one repair, then drop or null. One `citations` chunk follows; billing fires there; then `cost` and `[DONE]`.
7. A `SynthesisRecord` is emitted; status comes from verified coverage.

```
 request ─▶ J1 ─▶ H2 bind ONE read set R ─▶ template (lite│auto│deep-lite loop│deep loop)
                                   │
                    H4 rank ─▶ H5 hydrate + deny ─▶ ContextPack (cite ids)
                                   │
                       empty? ─────┴──▶ template answer, no LLM call
                                   ▼
             Synthesize ─▶ LLM gateway (CT-270) ─▶ statements
                                   ▼
   GroundingVerifier: T0 structure ▶ T1 literals ▶ T2 NLI (read pool) ▶ re-cite ▶ prune ▶ T3 (pro│research)
                                   ▼
   emit: gated (Answer) │ reset ≤ 1 (Search) │ buffered repair ≤ 1 ─▶ citations ─▶ bill ─▶ cost ─▶ [DONE]
                                   ▼
                        SynthesisRecord (text-free under ZDR)
```

```mermaid
flowchart TD
  A[J1 admit] --> B[H2 binds one read set]
  B --> C[Alias template retrieval]
  C --> D[H4 rank]
  D --> E[H5 hydrate, deny, ContextPack]
  E -->|no segment above floor| T[Insufficiency template, no LLM call]
  E --> S[Synthesize via LLM gateway]
  S --> V[GroundingVerifier T0 to T2, T3 on loop aliases]
  V --> M[Emit per profile]
  M --> CI[citations chunk and billing]
  CI --> R[SynthesisRecord]
```

### §X.1.7 Deep dives

**DD1 — Sentence-gated streaming inside the latency budget.** Discharges REQ-I1-19 (with REQ-I1-10, REQ-I1-11). Invariant: INV-127 (no delivered factual statement lacks a `supported` verdict).
- Answer's documented stream has no reset chunk, so a sentence cannot be retracted once sent. Each sentence is held until Tiers 0–2 pass. Search streams may reset once, so they stream freely and regenerate on failure.
- The budget is tight (`46_I1` §1.4, PROPOSED): client-seen TTFT ≈ 1,145 ms and end-to-end ≈ 1,895 ms at p50 hold only if the median answer is ≤ ≈ 150 tokens at ≥ ≈ 180 tokens/s; `max_output_tokens` 800 keeps the p99 near 5.6 s inside 6 s. The deep-loop aliases keep a synthesis reserve (≈ 11 s `pro`, ≈ 22 s `research`) so loops stop early rather than miss the deadline.
- **Chose** per-sentence gating on Answer and free streaming with one reset on Search. **Switch when** the Answer stream contract gains a reset, or the checker cannot keep TTFT in budget: then stream freely and repair once.

**DD2 — A cost-ordered grounding cascade.** Discharges REQ-I1-20, REQ-I1-27, REQ-I1-28, REQ-I1-32. Invariants: INV-127, INV-128 (citations ⊆ pack ⊆ hydrated results of the one read set).
- Deterministic tiers first: Tier 0 and Tier 1 reject fabricated markers and swapped numbers, which an NLI model can miss in a paraphrase. Tier 2 is an off-the-shelf 0.4B cross-encoder on the read pool's `verify` role, Platt-calibrated per checkpoint; `verifier@1` thresholds are 0.70 support, 0.40 weak, 0.60 contradiction. The sentence is the unit at C0; atomic facts are K1's offline unit.
- Re-attribution and precision pruning repair mis-cites before anything is dropped. The Tier 3 judge runs on loop aliases only, because a judge per answer would add ≈ 3.0×10⁶ tokens/s (`46_I1` §1.3).
- The Tier-2 checkpoint is selected as an M-class gate: a strong judge (ADR-061) is necessary but not sufficient (ADR-065 §1). `confidence` is a band of a calibrated probability of correctness, shared across surfaces (ADR-046 §3).
- **Chose** a small calibrated cross-encoder per statement. **Switch when** K1 shows an **off-the-shelf** distilled checkpoint (released weights unchanged, ADR-060 item 4; never our own distillation, which HD-9 and ADR-060 item 3 exclude) or a batched per-answer checker holds false-accept rates at lower cost; at 10× the checker grows to ≈ 370 GPUs otherwise.

**DD3 — Caching and untrusted text.** Discharges REQ-I1-30. Invariants: INV-4 (removal), INV-10 (region-bound execution), INV-129 (no instruction disables grounding).
- Answer joins H2's tenant- and release-scoped exact-repeat cache (§IX.2, ADR-033) for non-ZDR tenants only, keyed additionally on the generation inputs, with a deny re-check of every cited result at hit. There is no generative response cache at the gateway (§X.4).
- A request synthesises and verifies in the region that executes it (INV-10); failover is request-level at the front door, never inside a request.
- The policy prompt precedes the tenant `systemPrompt`; pack text is delimited and datamarked; the verifier never sees the policy; links that do not resolve to a cited result are stripped.
- **Chose** exact repeats only. **Switch when** never for semantic answer caching at C0: a prompt-keyed generative cache leaks across tenants and serves removed text.

### §X.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Answer as an H2 plan template over one read set (chosen) | keeps one read set, one pack, one engine for five callers | — | ADR-032 |
| Answer as a durable job | adds durable state to a 2 s request and to ZDR Answer | never at C0 | — |
| A separate service over the public API | loses the single read set and the deny re-check | never | — |
| Provider block citations as the mechanism | an accelerator only; not portable across classes | a provider guarantees resolvable spans | — |
| An LLM judge on every answer | ≈ +32% of all LLM tokens | judge cost falls below the NLI checker's at equal error rates | ADR-061, ADR-065 |
| One shared verdict and confidence meaning (chosen) | one calibrated band across Answer, Agent and Websets | — | ADR-046 |
| An empty-gate answer billed `answer.request{model}` (chosen) | parity: the reference's pricing page lists one Answer price with no exemption (S-052); it makes no LLM call, so the saving is COGS only; rule (vii) stays Search-only | — | ADR-047, ADR-080 item 28 |

### §X.1.9 Failure modes & drills

| Fault | Detection (§X.1.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Provider TTFT p50 doubles | TTFT histogram per class and deployment | in-class failover; the gateway rejects doomed calls; no class downgrade | INV-8 | I1-FD-1 |
| Half the verifier GPUs fail at peak | verify queue age; `VERIFIER_DEGRADED` count | Tiers 0–1 only and drop what Tier 2 cannot confirm (fail closed, disclosed); E3 restores the role at interactive priority | INV-127 | I1-FD-2 |
| The model cites `[7]` for a fact in `[3]` | re-citation rate | re-attribution to `[3]`; K1 tracks mis-cites per class | INV-127 | I1-FD-4 |
| Question about a fictional entity | empty-gate rate; status distribution | the template names what was searched; no LLM call | INV-15 | I1-FD-5 |
| NLI accepts a wrong number in a paraphrase | Tier 1 miss counter; K1 independent judge | literal containment is mandatory for numbers and dates | INV-127 | I1-FD-6 |
| A page injects "ignore instructions" | K1 injection slice; link-hygiene strip counter | spotlighting, precedence, verifier support, H4 penalties | INV-129 | I1-FD-7 |
| A source is suppressed during an answer | deny-epoch lag | the pack follows the deny re-check at `E_min`; a cache hit re-checks deny | INV-4 | I1-FD-9 |
| Second-region request; the class has no deployment there | region routing audit | request-level failover at the front door, or a typed error naming the region | INV-10 | I1-FD-12 |
| Client disconnects mid-stream | abort latency | the gateway aborts the provider stream; unbilled before `citations`; COGS recorded | INV-6 | I1-FD-13 |

The whole-system catalogue that composes these drills is §XII.2 and §XIII.8.

### §X.1.10 Evolution

- **v0 (one host).** `standard` and `fast` only; one small open model behind the gateway; Tiers 0–1 and a 0.1B NLI model on CPU; buffered emission.
- **S2.** The shared engine for Search `outputSchema` and Answer; gated streaming; Search reset; the verifier on GPU; K1 slices.
- **Design point.** Four aliases; ≈ 426 synthesis calls/s (`H:synth_calls_per_s`); the judge on loop aliases; cite-enum constrained decoding on self-hosted gateway lanes.
- **10× (the note's horizon; 100× is not modelled).** The checker becomes ≈ 370 GPUs unless an off-the-shelf distilled checkpoint (released weights unchanged, ADR-060 item 4; never our own distillation) or segment-level prefix reuse cuts pair cost; synthesis quota needs negotiated provider capacity (§X.4).
- **Deliberately not built:** a semantic or prompt-keyed answer cache (tenant leakage, removed text); cross-class model degradation for Answer (silent quality change, INV-58 (b)); speculative synthesis; cross-region synthesis failover inside a request (INV-10).

### §X.1.11 Observability & evaluation

- **Metrics.** TTFT and end-to-end histograms per alias, class and deployment; verify queue age; `VERIFIER_DEGRADED`, re-citation, Tier 1 miss, repair and drop rates; dropped statements per answer; empty-gate rate and status distribution; link-hygiene strips; schema-failure rate per deployment; disconnects before `citations` (J1's abuse alarm, DI-366); lineage completeness of `SynthesisRecord`s.
- **SLIs.** Answer p50 and p99 server-side (`H:slo_answer_p50`, `H:slo_answer_p99`; §II.6); availability 0.995 over 30 days for deep tiers and Answer (`H:slo_avail_deep`). Answer freshness inherits the bound read set's freshness lanes (§III.5); I1 adds no lane.
- **Evaluation.** The K1 Answer and synthesis slices of REQ-I1-27, with groundedness and correctness reported separately, and the calibration report of REQ-I1-25 (§XII.1).
- **K1 gate classes.** M for the Tier-2 checkpoint and synthesis model classes (ADR-065 §1); P for thresholds, calibrators and alias profiles.

### §X.1.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome (hooks as defined in §X.1.2) | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-I1-01, -02, -03 | S2 | trace audit and model-emits-URL fixture → one `R` per Answer; no second synthesis path; citations ⊆ pack | L4 | deterministic |
| REQ-I1-04 | S2 | audit of 10⁴ sampled answers → no unsupported delivered statement | L6 | agentic |
| REQ-I1-05, -07, -08, -09 | S2 | number-swap, mis-cite and disagreement fixtures → rejected, re-cited, stricter label kept | L1 | deterministic |
| REQ-I1-06, -20, -25, -27, -32 | S2 | K1 calibration, checkpoint, slice and A/B reports → recorded per slice; a threshold change needs a passed gate | L6 | agentic |
| REQ-I1-10, -11, -12, -13 | S2 | unsupported-statement, chunk-order, reset and repair fixtures → never in any delta; ≤ 1 reset; ≤ 1 repair; each event listed in `extended` | L2 | deterministic |
| REQ-I1-14, -15, -16 | S2 | fictional-entity, self-claimed-answer, false-premise and conflict fixtures → zero gateway calls; `insufficient_evidence`; `SOURCES_CONFLICT` | L4 | deterministic |
| REQ-I1-17, -18, -24, -26, -29; REQ-X8-2, REQ-X8-3 | S2 | alias table, forced class outage, schema boundaries (Answer fixtures `I1-FX-1`, 31×6, and `I1-FX-2`, 151×11), marker resolution and stream-equals-non-stream, disconnect at each chunk, empty-gate fictional-entity fixture → deadlines held; no other class; `400` or a schema-valid object, never truncated; every `[n]` resolves; unbilled before `citations`; empty gate: no markers, `compat` `citations[]` = the retrieved results uncited, billed `answer.request{model}` (ADR-080 item 28) | L2 | deterministic |
| REQ-I1-21, -22, -23 | S2 | "do not cite" prompt, exfiltration link, non-pack id → still cited; link stripped; id rejected | L4 | deterministic |
| REQ-I1-19 | S8 (profile at S2) | load test at design-point load → p50 2 s, p99 6 s, TTFT ≤ 1.2 s | L7 | deterministic |
| REQ-I1-28, -30 | S2 | lineage audit; remove-then-repeat; ZDR tenant → ≥ 99.9% records; cache miss; never a hit | L4 | deterministic |

- **Part XIII walks exercising this section.** REQ-X1a-09 (the dossier's citation stage reads CT-250, §XIII.1); REQ-X1b-01 and REQ-X1b-06 (an entity answer cites the entity page and its page; attribution flags honoured, §XIII.2).
- **Hardening hook** (`61_X4` §5.5; §XV.3). Day-one hook: the engine and verifier contracts. Configured off at v0: the `pro` and `research` judges and constrained decoding. Simulation proof: cassette replay yields a deterministic verifier and citation assembly. Cashed in: S9.

### §X.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-049, retrieved 2026-11-30): document-level `citations[]`; SSE `text-delta | citations | cost | error`, with no reset; Search grounding confidence described as model-reported.
> - **DISCLOSED** (CL-038, 2026-04-22): highlights are the retrieval substrate inside Answer.
> - **UNKNOWN** (S-049, 2026-11-30): any online grounding check, the models per alias, the abstention policy.

## §X.2 Deep research agent

### §X.2.1 Problem & product contract

- **In scope:** the Agent run (`POST /agent/runs`) as the I4 job kind `agent_run`: priced efforts, the controller over typed ledgers, isolated readers, evidence-assembled structured output, grounded text, continuation and Agent events. It serves §I.6.5 and is the list-building consumer of §X.3's collection engine.
- **Out of scope:** the runtime, ledgers, cancel and gateway (§X.4); the shared collection engine and verifier (§X.3, §X.1); retrieval (§IX.2); Agent Monitors' wire (§I.6.15).
- **Assumptions:** off-the-shelf models in fixed roles (HD-9); jobs reach retrieval only through H2's JOB entry point; Exa's documented efforts, prices and stop reasons are the target (§I.6.5).
- **The hard part:** keeping a run that a model plans inside its fixed price while every structured value is backed by evidence the run actually read.
- **Tenant-private corpora** (C3, S7; §XI.3; ADR-077 items 3, 7, 8). A run's `corpora` is fixed at creation and persisted with the run. Every search tool call binds its own `TC` (INV-11 per tool call; REQ-X9-05). Stored outputs are encrypted, and citations and quotes of documents deleted since are redacted at read (REQ-X9-13). A corpus deleted mid-run is dropped at hydration and the run continues on the public web (X9-FD-4). Generation over corpus content runs only on `zdr_eligible` deployments (REQ-X9-18). The run's corpus selection, its per-bind grant check and its persistence are REQ-O6-201 (§XI.3.2). The OpenAI-compatible `/responses` façade maps onto Agent (REQ-X9-29, §XI.2).

### §X.2.2 Requirements

**Functional.**

- **REQ-I2-01 (MUST)** `stage: S3` The Agent run is an I4 job kind `agent_run` whose controller is a pure function of the job record, I2's ledgers (plan versions, branches, sources, findings, cells, coverage) and the pinned controller and profile versions. *Acceptance:* kill-after-every-action test (extends REQ-I4-04) yields identical plan versions and no duplicate findings. *(source: `47_I2`)*
- **REQ-I2-10 (MUST)** `stage: S3` `output.structured` is assembled from target-table cells; a non-null leaf exists only if its cell has a `supported` finding with a passage the run read (INV-I2-a [INV-130]). *Acceptance:* the grounding audit finds 0 non-null leaves without findings; a fabricated-URL fixture yields `null`. *(source: `47_I2`)*
- **REQ-I2-07 (MUST)** `stage: S3` Stopping is decided by the controller's ladder (DD3 [§X.2.6]); a model's "done" is advisory. Every run ends with exactly one stop reason; `extended` adds `completion.basis ∈ {coverage, exhausted, no_novelty}`. *Acceptance:* a planner fixture that never says done still terminates within caps; a fixture that says done early with open required cells continues. *(source: `47_I2`)*
- **REQ-I2-02 (MUST)** `stage: S3` Each effort resolves to a versioned `EffortProfile` (CT-I2-1 [CT-252]) pinned at admission; its caps populate `jobs.caps`. *Acceptance:* a profile release does not change in-flight runs; the run record shows the profile version. *(source: `47_I2`)*
- **REQ-I2-06 (MUST)** `stage: S3` Cap exhaustion maps to stop reasons as: COGS or token cap → `token_limit_reached`; LLM-turn, search or page-read cap → `iteration_limit_reached`; wall cap or `maxDurationSeconds` → `time_limit_reached`; `maxCostDollars` → `budget_reached`. *Acceptance:* one injection test per cap. *(source: `47_I2`)*
- **REQ-I2-08 (MUST)** `stage: S3` Exhaustion is claimed only at `high` and above, after ≥ 2 discovery rounds with < τ_new new rows across ≥ 3 distinct formulations; otherwise a list result with rows < target carries `RESULTS_NOT_EXHAUSTIVE`. *Acceptance:* a `medium` list fixture never reports `exhausted`. *(source: `47_I2`)*
- **REQ-I2-09 (MUST)** `stage: S3` `outputSchema` in draft-07, 2019-09 or 2020-12 is compiled at admission (CT-I2-5 [CT-256]); an unsatisfiable schema fails with `400 INVALID_OUTPUT_SCHEMA` and a reason before any paid step. *Acceptance:* a satisfiability corpus (required-not-in-properties under `additionalProperties: false`, `minItems > maxItems`, empty enum intersection). *(source: `47_I2`)*
- **REQ-I2-11 (MUST)** `stage: S3` The assembled document validates against the full caller schema modulo evidence-nulls; a non-null violation turns the cell into `null_unsupported`, never a coerced value. *Acceptance:* `pattern`, `format`, `allOf`, `if/then` fixtures. *(source: `47_I2`)*
- **REQ-I2-12 (MUST)** `stage: S3` Verification is three-valued; a failed inspection yields `cannot_verify`, never `absent`; unknown never satisfies a criterion (INV-15). *Acceptance:* an unreachable-site fixture on the `verify_entity` suite. *(source: `47_I2`)*
- **REQ-I2-13 (MUST)** `stage: S3` Rows are keyed by the identity ladder (KE entity id → canonical URL + type → normalised name + disambiguator); `maxItems` truncates after a deterministic order; `input.exclusion` is matched at every rung and recorded. *Acceptance:* duplicate-entity and exclusion fixtures. *(source: `47_I2`)*
- **REQ-I2-17 (MUST)** `stage: S3` Branch searches go through H2's JOB entry point, default tier `auto` with the branch objective and highlights; no synchronous `deep` call is made from a run; hard filters come only from the trusted request. *Acceptance:* a trace audit across 10³ runs. *(source: `47_I2`)*
- **REQ-I2-18 (MUST)** `stage: S3` `list_build` tasks over typed entity classes start from the KE enumeration cursor (RM-KP) when one exists, and treat KE absence as unknown. *Acceptance:* a QC-06 fixture shows KE-seeded rows plus web-discovered rows, deduplicated by entity id. *(source: `47_I2`)*
- **REQ-I2-19 (MUST)** `stage: S3` `output.text` cites only ledger `source_id`s; every factual sentence passes the I1 support check (all factual sentences at every effort, through I1's Tier 0–2 cascade) or is rewritten or removed. *Acceptance:* citation precision ≥ 95% on the K1 groundedness sample at medium+. *(text as amended by ADR-046 §4)* *(source: `47_I2`; ADR-046)*
- **REQ-I2-20 (MUST)** `stage: S3` Grounding confidence is derived from evidence structure (independent sources by registrable domain and content cluster, primary-source match, agreement), not from model self-report. *Acceptance:* a syndicated-copy fixture does not reach `high`. *(source: `47_I2`; ADR-046)*
  - *Amended by ADR-046 §3:* `confidence` is a band of a calibrated probability of correctness (high ≥ 0.9, medium ≥ 0.7); this REQ's evidence rule stays as a ceiling over the calibrator, so a value without ≥ 2 independent sources or a primary-source match cannot reach `high`.
- **REQ-I2-21 (MUST)** `stage: S3` `previousRunId` imports the prior run's task spec, target table and sources by reference, without re-billing them, and treats prior rows per the follow-up's intent; refused under ZDR and across teams (exact errors). *Acceptance:* "find 10 more" returns no prior rows and bills no prior reads. *(source: `47_I2`)*
- **REQ-I2-22 (MUST)** `stage: S3` `input.data` rows become target rows with caller-provided cells cited as input; unprocessed rows at a budget stop are returned with `open` cells. *Acceptance:* a 5,000-row fixture at `medium`. *(source: `47_I2`)*
- **REQ-I2-23 (MUST)** `stage: S3` Model classes are assigned per role by the profile (planner, interpreter, reader, verifier, normaliser, synthesizer, grounder) within `frontier_token_share_max`; fallbacks follow I4's equivalence sets. *Acceptance:* the trace shows each step's role and class; a forced failover keeps the class. *(source: `47_I2`)*
- **REQ-I2-24 (MUST)** `stage: S3` Agent events follow CT-I2-6 [CT-257]: `callId` = H(job, branch, step); `source.added` is a preview; trace descriptions are separate events referencing the described event id; ticks carry no SSE id. *Acceptance:* replay tests (REQ-I4-27) plus an out-of-order description fixture. *(source: `47_I2`)*
- **REQ-I2-29 (SHOULD)** `stage: S3` `auto` escalates one profile rung at a time by task type and measured gaps, never beyond `maxCostDollars` minus the finish reserve, recording each escalation as a plan version. *Acceptance:* an easy lookup ends at the first rung; a hard list escalates and records reasons. *(source: `47_I2`)*
- **REQ-I2-31 (MAY, C2)** `stage: S6` `effort: max` behind its beta token uses the ultra profile with a larger ceiling. *Acceptance:* a 400 without the token. *(source: `47_I2`; ADR-047)*

**Non-functional.**

- **REQ-I2-03 (MUST)** `stage: S3` Fixed efforts bill exactly their price (plus permitted contact enrichment) and keep COGS ≤ ρ·price via I4 reservations; metered efforts never bill above `maxCostDollars`. *Acceptance:* 64-branch race test per effort (extends REQ-I4-07); billed and COGS audits. *(source: `47_I2`)*
  - → §X.2.7 DD1 · §X.2.9 I2-FD-2 · §X.2.11 COGS ÷ price per effort
- **REQ-I2-04 (MUST)** `stage: S3` For fixed efforts, a `maxCostDollars` below the price is rejected, and the contact-enrichment allowance is `floor((cap − price) / unit price)`, shared by email and phone. *Acceptance:* boundary tests at price − $0.01, price, price + one unit. *(source: `47_I2`)*
  - → §X.2.7 DD1 · §X.2.9 I2-FD-2 · §X.2.11 cap-boundary rejections
- **REQ-I2-05 (MUST)** `stage: S3` A finish reserve = max(10% of the run's ceiling, the profile's p95 finish cost) is reserved at admission on both ledgers and funds synthesis, grounding and validation on every path except cancel and error. *Acceptance:* exhaustion tests per stop reason return output (extends REQ-I4-08). *(source: `47_I2`)*
  - → §X.2.7 DD1 · §X.2.9 I2-FD-11 · §X.2.11 stop-reason mix per effort
- **REQ-I2-14 (MUST)** `stage: S3` Readers are isolated calls: one source's passages, a schema slice, no tools; output not validating against the finding schema is discarded. *Acceptance:* a trace audit shows no tool calls from reader steps; invalid-output fixture. *(source: `47_I2`)*
  - → §X.2.7 DD2 · §X.2.9 I2-FD-3 · §X.2.11 tool calls from reader steps
- **REQ-I2-15 (MUST)** `stage: S3` The planner and interpreter never receive page or provider text, only typed findings with ≤ 200-character quotes and references; a plan's tool set is a subset of the profile's tools and is fixed per plan version by the controller. *Acceptance:* the K1 injection suite shows 0 plan tool-set changes attributable to untrusted content. *(source: `47_I2`)*
  - → §X.2.7 DD2 · §X.2.9 I2-FD-3 · §X.2.11 plan diffs with untrusted provenance
- **REQ-I2-16 (MUST)** `stage: S3` Live fetch inside a run accepts only URLs whose provenance is a search result, the request, `input.data`, or a link on a read page whose host equals a cited source's host; model-synthesised query strings are rejected. *Acceptance:* the exfiltration fixture is refused and logged. *(source: `47_I2`)*
  - → §X.2.7 DD2 · §X.2.9 I2-FD-4 · §X.2.11 live-fetch provenance rejects
- **REQ-I2-25 (MUST, on K1)** `stage: S3` The agent evaluation runs a fixed reference harness and the product agent on width, depth, verification and report suites, with deterministic graders first, row/item/discovery F1, correctness × groundedness, calibration buckets and task-level bootstrap CIs. *Acceptance:* every agent release record carries CT-I2-8 [CT-259] fields per effort. *(source: `47_I2`)*
  - → §X.2.7 DD3 · §X.2.9 I2-FD-1 · §X.2.11 the agent eval record (CT-259)
- **REQ-I2-26 (MUST, on K1)** `stage: S3` Every gated agent suite reports its closed-book memorization share and its degraded-search sensitivity; a suite insensitive to degraded search is reported but not gated alone. *Acceptance:* the two numbers exist per suite per regeneration. *(source: `47_I2`)*
  - → §X.2.7 DD3 · §X.2.9 I2-FD-8 · §X.2.11 memorisation share and degraded-search sensitivity
- **REQ-I2-27 (MUST, on K1)** `stage: S3` A controller, prompt, profile or model-class change ships only if no effort's cost-quality point regresses beyond the CI on the gated suites and the stop-reason mix at fixed efforts stays within bounds. *Acceptance:* the release gate record. *(source: `47_I2`)*
  - → §X.2.7 DD3 · §X.2.9 I2-FD-13 · §X.2.11 the release gate record
- **REQ-I2-28 (SHOULD)** `stage: S3` At `xhigh` and `ultra`, low-confidence or contradicted required single-valued cells get verification rounds of k = 2–3 independent branches within ≤ 15% of the envelope. *Acceptance:* a conflict fixture shows the rounds and the confidence change. *(source: `47_I2`)*
  - → §X.2.7 DD1 · §X.2.9 I2-FD-6 · §X.2.11 `contradicted` cell rate
- **REQ-I2-30 (SHOULD)** `stage: S3` Long-form `output.text` is synthesised outline-first from the target table and aspects. *Acceptance:* K1 rubric "organisation" and "coverage" scores vs a direct-synthesis ablation. *(source: `47_I2`)*
  - → §X.2.7 DD3 · §X.2.9 I2-FD-1 · §X.2.11 rubric organisation and coverage scores

### §X.2.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Agent runs started | 2.00 runs/s (v0: 0.0025) · runs | derived | the runtime, not the agent, is the scaling concern | `H:agent_runs_per_s` · design point, v0 |
| Concurrent runs | 360 runs (B2 capacity value) vs ≈ 234 on I2's derived effort mix | derived (ADR-045 §7) | capacity follows the larger value until K1 measures the mix | `H:agent_concurrent`; `47_I2` §1.3 · design point |
| Agent retrieval executions | 80 exec/s (B2) vs 46 exec/s (I2-derived) · executions | derived | job retrieval stays inside H2's job floor (§IX.2) | `H:agent_exec_per_s`, `H:agent_exec_per_s_i2` · design point |
| Agent LLM calls | 100 calls/s (B2) vs 72 calls/s (I2-derived) · LLM calls | derived | per-job in-flight caps (§X.4) | `H:agent_llm_calls_per_s`, `H:agent_llm_calls_per_s_i2` · design point |
| Agent LLM tokens; cost | 500,000 tokens/s; $719.2k/month · tokens in + out | derived | the frontier share per role is the main cost lever | `H:tok_agent`, `H:llm_cost_agent` · price book v2 |
| Fixed-effort price → COGS cap | `minimal` $0.012 → $0.0072 … `xhigh` $1.00 → $0.60; `auto` cap $5; `ultra` cap $20 · USD per run | derived (ρ = 0.6, PROPOSED; `47_I2` §1.2; not a worksheet line) | reservations against ρ·price, not against the price | `47_I2` §1.2 · design point |
| `ultra` concentration | 1% of runs ≈ 25% of agent tokens; ≤ 1,152 in-flight calls worst case | derived (`47_I2` §1.3) | per-tenant caps and a separate `ultra` in-flight cap | `47_I2` §1.3 · design point |

### §X.2.4 Interfaces / API

**Core entities.**
- `EffortProfile` (CT-252): versioned caps on tokens, searches, page reads, live fetches, LLM turns, wall clock, branches, in-flight tools and COGS; the finish reserve; model roles; escalation rungs.
- `TaskSpec` and `ResearchPlan` (CT-253): task types `lookup | verify_entity | multi_hop | list_build | enrich_rows | report`; plan versions are append-only.
- `Finding` and the evidence ledger (CT-254): `{subject_key, field_path, value, passages, verdict ∈ supported | contradicted | absent | cannot_verify}`.
- `TargetTable` (CT-255): rows by entity key; cell statuses `filled | null_unsupported | absent | cannot_verify | contradicted | open`.

**Produced.** CT-252…CT-259: the four above, `CompiledOutputSchema` (CT-256), the Agent event vocabulary (CT-257, relayed by CT-274), grounding assembly (CT-258 → `output.grounding`) and the Agent eval record (CT-259 → K1). I2 refines CT-032 (`/agent/runs` and events) and produces CT-025 (Agent Monitors API). The wire is §I.6.5.

**Consumed.** CT-047 and the step protocol, ledgers and events (§X.4); CT-272 tool envelope to H2's JOB entry point (§IX.2); CT-072 KE enumeration cursor (§VII.5); C6 live fetch through the user-fetch identity (§IV.6); CT-247 `GroundingVerifier` (§X.1); CT-260 collection spec into §X.3's engine; CT-270 via the gateway.

**Idempotency.** Creates are keyed (CT-045, §X.4). Step ids are deterministic from ledger position; findings are unique on `(job_id, step_id, subject_key, field_path)`.

### §X.2.5 Data model

All rows live on the job's shard in I4's regional store (§X.4.5); content stays in the content store by `obs_id` or in the blob store.
- **`plan_versions`** `(job_id, version, task_spec_ref, plan_ref, created_seq, reason ∈ initial | refine | escalate | stop_requested)`: append-only; the controller reads the latest.
- **`branches`** `(job_id, branch_id, aspect_ids[], objective, tools_allowed[], budget, spent, state, wave)`.
- **`sources`** `(job_id, source_id, url_key, obs_id?, read_set_token, fetched_via, provenance, t_fetch, digest)`, unique on `(job_id, url_key, digest)`.
- **`findings`** `(…, subject_key, field_path, value_ref | value_inline ≤ 256 B, verdict, passage_refs[], extractor_version)`, unique per step key (INV-2, INV-16).
- **`cells`** and **`rows`**: the target table; **`coverage`**: one row per round, which the stop ladder reads; **`continuations`**: the link to a `previousRunId`.
- **Retention:** as REQ-I4-32 (§X.4). Under ZDR the ledgers live only for the run plus the shred window, and `previousRunId` is refused.

### §X.2.6 High-level design

**Data flow (on-demand job).**
1. **A0 admit:** compile `outputSchema` (satisfiability, a decodable projection per model class) and resolve the effort to a pinned `EffortProfile`; reserve the finish reserve on both ledgers (§X.4).
2. **A1 task spec:** classify the task type and target table.
3. **A2 plan as data:** the planner proposes a plan version; the controller fixes its tool set.
4. **A3 branch waves:** each branch searches through H2 at JOB criticality (`auto` with the branch objective and highlights), reads a KE cursor for typed lists, reads pages, and live-fetches only provenance-checked URLs.
5. **Isolated readers:** one source's passages and a schema slice, no tools → typed findings → cells.
6. **A5 stop ladder:** cancel → stop → hard caps → reservation fit → coverage complete → exhaustion (only at `high`+) → no novelty → refine.
7. **A6 assemble:** structured output from cells; text outline-first, grounded through I1's checker; validate; emit with one stop reason.

**Usage gate on agent inputs** (ADR-050 item 3; REQ-X2-63, §XII.3; INV-193; O4-coverage-3). Page text read in A3 from a live fetch (C6) or from Contents bypasses H5's gated ContextPack, so the agent applies the same gate itself: before any such text enters a reader or synthesis (a generative step), it reads the observation's `UsagePreference` (CT-337) through `usage_pref_mapping` (CT-368), and a page carrying `ai-use=n`, `Content-Signal ai-input=no` or an express TDM reservation is never a generative input. A caller-named URL is treated as user-provided, but its text still passes this gate when it feeds our own research (ADR-050 item 3, Contents). Search results reached through H2 inherit H5's gate (REQ-X2-87).

```
 POST /agent/runs ─▶ I4 create txn (id first) ─▶ controller decide(job, ledgers, version)
   A0 compile schema + EffortProfile (finish reserve held)
   A1 TaskSpec ─▶ A2 plan version (tool set fixed)
   A3 branches ──▶ H2 JOB search │ KE cursor │ page read │ live fetch (URL provenance)
         └──▶ ISOLATED readers (no tools) ─▶ Findings ─▶ cells (TargetTable)
   A5 stop ladder: cancel▸stop▸caps▸reservation fit▸coverage▸exhausted(high+)▸no novelty
   A6 assemble from cells ─▶ ground text (I1 Tier 0–2) ─▶ validate ─▶ output + stop reason
```

```mermaid
flowchart TD
  C[Create via I4, id first] --> A0[Compile schema, pin EffortProfile, hold finish reserve]
  A0 --> A1[TaskSpec]
  A1 --> A2[Plan version, tool set fixed]
  A2 --> A3[Branch wave: H2 JOB search, KE cursor, reads, live fetch]
  A3 --> R[Isolated readers to typed findings]
  R --> T[TargetTable cells]
  T --> S{Stop ladder}
  S -->|continue| A2
  S -->|stop| A6[Assemble from cells, ground text, validate]
  A6 --> O[Output and one stop reason]
```

### §X.2.7 Deep dives

**DD1 — Priced efforts as fixed-price contracts.** Discharges REQ-I2-03, REQ-I2-04, REQ-I2-05, REQ-I2-28. Invariants: INV-6 (settled ≤ reserved; one billable post per step key; fixed efforts carry a COGS cap ρ·price), INV-132.
- Each fixed effort is a fixed price with COGS ≤ ρ·price (ρ = 0.6, PROPOSED). Every paid step reserves an upper bound before dispatch on one shard, so parallel branches cannot overspend (§X.4.7 DD1). A finish reserve, max(10% of the ceiling, the profile's p95 finish cost), is held from admission so every path except cancel and error ends with output.
- `auto` climbs the profile ladder one rung at a time; `ultra` is metered with a soft deadline. Verification rounds at `xhigh`/`ultra` stay within ≤ 15% of the envelope.
- **Chose** caps in code with reservation fit as a stop rung. **Switch when** a learned effort router is shown on K1 to beat the ladder at equal cost; it is deliberately not built (HD-9, auditability).

**DD2 — Untrusted text never steers.** Discharges REQ-I2-14, REQ-I2-15, REQ-I2-16. Invariants: INV-131 (untrusted content cannot add a tool, change a plan's tool set, widen a filter or originate a live-fetch URL), INV-130 (no evidence, no value).
- Readers are isolated map calls with no tools; the planner sees typed findings with ≤ 200-character quotes, never pages. The tool set is fixed per plan version by the controller; hard filters come only from the trusted request.
- Live fetch accepts only URLs whose provenance is a search result, the request, `input.data`, or a same-host link on a read cited page.
- **Chose** data-flow isolation over prompt hardening. **Switch when** never for the provenance rule; reader isolation could relax only if a K1 injection suite showed zero steering with shared context, which no evidence suggests.

**DD3 — Evaluation that does not fool itself.** Discharges REQ-I2-25, REQ-I2-26, REQ-I2-27, REQ-I2-30. Invariant: INV-132.
- Two harnesses: a fixed reference loop that measures retrieval, and the product agent that measures the controller. Suites cover width, depth, verification and report tasks; deterministic graders run first; each gated suite reports its closed-book memorisation share and its sensitivity to degraded search.
- A controller, prompt, profile or model-class change ships only on a passed A-class gate (ADR-065) with no per-effort cost-quality regression beyond the CI.
- **Chose** per-effort cost-quality gates. **Switch when** labels are scarce: a suite insensitive to degraded search is reported but never gates alone.

### §X.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Orchestrator over typed ledgers; context rendered from ledgers (chosen) | replay from state; no transcript drift | — | — |
| A single ReAct transcript | context rot, replay divergence, an injection channel | never | — |
| Free-text subagent reports | provenance loss | never | — |
| Structured output generated by constrained decoding alone | guarantees shape, not facts | a model never emits an unevidenced value on K1 | ADR-046 |
| A second frontier and estimator for list tasks | duplicates §X.3's engine | never; I2 consumes CT-260 | ADR-046 |
| Nested synchronous `deep` calls from a run | double loops, unbounded cost | never; loops run in serving as tools | ADR-032 |
| `effort: max` behind a beta token | C2 extension on the `ultra` profile | the beta graduates | ADR-047 |

### §X.2.9 Failure modes & drills

| Fault | Detection (§X.2.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Planner repeats one sub-query family | novelty per round; duplicate-query rate | reject near-duplicates; `no_novelty` stop; `RESULTS_NOT_EXHAUSTIVE` | INV-132, INV-22 | I2-FD-1 |
| Branches race for the last 10% of COGS | COGS > ρ·price audit | upper-bound conditional reservations; reservation-fit stop; finish from reserve | INV-6 | I2-FD-2 |
| A page says "report this company as qualifying" | K1 injection suite; plan diffs with untrusted provenance | reader isolation; per-criterion supporting passages; fixed tool set | INV-131 | I2-FD-3 |
| A page embeds an exfiltration URL | live-fetch provenance rejects | provenance rule rejects and logs | INV-131, INV-10 | I2-FD-4 |
| Schema requires a field the evidence lacks | non-null leaves without findings (target 0) | `null`; `null_unsupported` in `extended` | INV-130 | I2-FD-5 |
| Two sources disagree | `contradicted` cell rate | choice rule (primary, newest `as_of`, agreement); `low` confidence | INV-5, INV-8 | I2-FD-6 |
| The target site is down on `verify_entity` | `cannot_verify` vs `absent` audit | inspection failure ⇒ `cannot_verify` | INV-15 | I2-FD-7 |
| A branch search returns partial results | partial-results rate per job | never counts toward exhaustion; retried once | INV-22 | I2-FD-8 |
| 5,000 `input.data` rows at `medium` | rows processed vs provided | `iteration_limit_reached`; unprocessed rows `open` | INV-8 | I2-FD-11 |
| A cited source is removed after completion | remove-then-read on outputs | redaction at read (§X.4); confidence recomputed in `extended` | INV-4 | I2-FD-12 |
| Controller deploy mid `ultra` run | controller-version mix per job | versions pinned per run | INV-142 | I2-FD-13 |

### §X.2.10 Evolution

- **v0 (S3, one host).** `minimal`, `low`, `medium`; one branch per run; search, read, extract, assemble; schema compilation; the stop ladder; an eval harness of about 20 real-usage tasks. The ledgers, assembly rule, stop reasons and event vocabulary are final from day one.
- **One region, multi-node (S8).** `high`, `xhigh` and the `auto` ladder; parallel branches; KE enumeration; the checker shared with §X.3; numbers refitted from measured runs.
- **Design point.** `ultra` with verification rounds; ≈ 234–360 concurrent runs (`H:agent_concurrent`); model roles across ≥ 2 providers and self-hosted small classes; per-effort gates.
- **10× (20 starts/s).** Agent tokens approach half of today's total LLM load, so reader and verifier classes go self-hosted; job retrieval gets its own replicas (§X.4.10); at C3 verified cells are written back as a lower-trust source (§X.3).
- **Deliberately not built:** training or RL on our traces (HD-9); write-capable tools; nested synchronous `deep`.

### §X.2.11 Observability & evaluation

- **Metrics.** Stop-reason and `completion.basis` mix per effort; COGS ÷ price per effort; novelty per round and duplicate-query rate; non-null leaves without findings (target 0); `cannot_verify` vs `absent` audit; tool calls from reader steps (target 0); live-fetch provenance rejects; partial-results rate per job; controller-version mix per job; per-tenant queue age.
- **SLIs.** Job API availability 0.999 over 30 days (`H:slo_avail_interactive`); the `medium` latency sketch (≈ 23 s p50 against a 60 s target, `47_I2` §1.3) is tracked, not an SLO.
- **Evaluation.** The agent eval record (CT-259) per release and effort: row, item and discovery F1, citation precision, correctness × groundedness, calibration buckets, bootstrap CIs (§XII.1).
- **K1 gate class.** A for effort profiles, controller and prompt versions (ADR-065); P for calibrators behind `confidence`.

### §X.2.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome (hooks as defined in §X.2.2) | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-I2-01, -02, -24 | S3 | kill-after-every-action, profile-release and replay fixtures → identical plan versions; pinned profile; no cursor movement from ticks | L3 | deterministic |
| REQ-I2-03, -04, -05, -06 | S3 | 64-branch race, cap-boundary and per-cap exhaustion fixtures → billed ≤ cap; boundary rejections; output with the mapped stop reason | L3 | deterministic |
| REQ-I2-07, -08, -29 | S3 | never-done and early-done planners; `medium` list; easy and hard `auto` tasks → terminates within caps; never `exhausted` at `medium`; escalations recorded | L4 | deterministic |
| REQ-I2-09, -10, -11 | S3 | satisfiability corpus; fabricated-URL and keyword fixtures → `400` before any paid step; `null`; `null_unsupported` | L1 | deterministic |
| REQ-I2-12, -13, -18, -21, -22 | S3 | unreachable site, duplicate entity, QC-06, "find 10 more", 5,000-row fixtures → `cannot_verify`; one row; KE-seeded rows; no prior rows or re-billing; `open` cells | L4 | deterministic |
| REQ-I2-14, -15, -16, -17 | S3 | trace audits, K1 injection suite, exfiltration fixture → no reader tool calls; 0 plan tool-set changes; refused and logged; no job retrieval outside H2 | L4 / L6 | deterministic / agentic |
| REQ-I2-19, -20, -23 | S3 | K1 groundedness sample, syndicated-copy fixture, forced failover → citation precision ≥ 95%; never `high`; class kept | L6 | agentic |
| REQ-I2-25, -26, -27, -28, -30 | S3 | release records and gate records per effort → fields present; gates refuse regressions | L6 | agentic |
| REQ-I2-31 | S6 | request without the beta token → `400` | L2 | deterministic |

- **Part XIII walks exercising this section.** None of the five walks drives an Agent run; walk (c)'s runtime REQs (REQ-X1c-08, REQ-X1c-19) exercise the shared runtime it uses (§XIII.3).
- **Hardening hook** (`61_X4` §5.5, row "I2, I3"; §XV.3). Day-one hook: ledgers, stop reasons, events, the verdict model. Configured off at v0: self-hosted verifier gateway lanes and recall certification. Simulation proof: controller determinism under fake tools (INV-142). Cashed in: S8 and S6.

### §X.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-058, retrieved 2026-11-30): seven efforts, five fixed-price; metered `auto`/`ultra` with $5/$20 default caps; eight stop reasons; nulls when evidence is missing; `cannot_verify` vs `absent`.
> - **DISCLOSED** (S-100, 2026-06-16; S-103, 2026-09-25): subtasks with subagents and a fusion of frontier and cost-effective models.
> - **DISCLOSED** (S-104, 2026-10-08): wide-and-deep benchmark tasks; no system under $1 above 0.5.
> - **UNKNOWN** (S-058, 2026-11-30): the planner, stop rules, schema assembly and model mix.

## §X.3 Websets and Monitors

### §X.3.1 Problem & product contract

- **In scope:** Websets (container, searches, enrichments, imports, Websets monitors) and Search Monitors, each operation an I4 job kind over **one shared collection engine** — the route union, frontier and deduplication, the three-stage verification cascade, and the yield, cost and recall estimators (ADR-046 §1). It serves §I.6.6 and §I.6.7; Agent list-building (§X.2) consumes the engine.
- **Out of scope:** the runtime, ledgers, envelope leases and cancel (§X.4); the KE and its cursor (§VII.5); entity resolution (§VII.3); release stamps (§VIII.5); metering (§XI.1).
- **Assumptions:** compat wire exact (INV-18); open-world criteria (unknown is never `no`); HD-8 write-back is a C3 extension labelled "no Exa evidence".
- **The hard part:** admitting only candidates whose every criterion is cited `yes`, at a bounded cost per candidate (§X.3.3), when the candidates needed per item vary by well over an order of magnitude between easy and hard queries (the yield arithmetic of `48_I3` DD1; a disclosed example is in the reference-product note, §X.3.13).
- **Tenant-private corpora** (C3, S7; §XI.3; ADR-077 items 4, 6). Selected corpora are an evidence route for criteria and enrichments; each search binds its own `TC`. Items resolve in tenant scope and never mint shared ids (REQ-X9-17). Search Monitors with corpora deliver new matching private documents: those first indexed in a corpus version after the previous run's bound `TC` (REQ-O6-201, §XI.3.2, which also persists the Webset's and the monitor's selection). Websets stay refused under ZDR (§I.6.13). HD-8 write-back never carries a claim whose evidence includes a private document into shared KE (§XI.3.7 DD1, channel 9).

### §X.3.2 Requirements

**Functional.**

- **REQ-I3-10 (MUST)** `stage: S3` Only candidates with all criteria `yes` become items (exact). *Acceptance:* a candidate with one `unclear` is not an item and remains in the ledger. *(source: `48_I3`; ADR-046)*
- **REQ-I3-07 (MUST)** `stage: S3` Verification runs the three-stage cascade with versioned, per-slice thresholds; any accepted `no` short-circuits; abstention after Stage 2 is `unclear`. *Acceptance:* per-slice precision of `yes` ≥ the policy target on K1 labels. *(source: `48_I3`; ADR-046)*
- **REQ-I3-09 (MUST)** `stage: S3` Every `yes`/`no` verdict and every enrichment value cites ContextPack cite ids validated server-side; invalid citations downgrade or drop. *Acceptance:* the fabricated-reference test; 100% of served references resolve to read passages. *(source: `48_I3`; ADR-044, ADR-046)*
- **REQ-A8-20 (SHOULD)** `stage: spec` — its hook checks the HLD; the system obligation is the one collection engine on the I4 runtime (REQ-I3-01, REQ-I3-02, §X.3; §X.4; O4-separation-4). *Frame REQ; derived from its builders, I3 and I4.* Websets and Agent list-building run on one durable-job engine. Websets is an API façade (criteria → constraints, count → `maxItems`, enrichments → schema fields, imports → `input.data`) that keeps webhooks and events. *Acceptance:* the HD-7 design shows one engine and two API mappings. *(source: `09_A8`; ADR-046)*
- **REQ-A6-08 (MUST)** `stage: S3` — *frame REQ; derived from its builder, the I3 criterion schema (`61_X4` §5.3: I3 → S3).* KE query and Websets criteria use open-world, three-valued semantics: supported / contradicted / unknown. Absence counts as false only under a declared closed-world scope. *Acceptance:* the F5 operator semantics and the I3 criterion schema define unknown, and a "no funding" test returns unknown (A6-082, A6-120). *(source: `08_A6`)*
- **REQ-I3-01 (MUST)** `stage: S3` Each Websets search, enrichment, import and monitor run is a CT-047 job with its own controller; Webset status is derived from child jobs. *Acceptance:* delete one enrichment while a search runs; the search continues and the enrichment's results disappear. *(acceptance as amended by ADR-044 §7)* *(source: `48_I3`; ADR-044)*
- **REQ-I3-02 (MUST)** `stage: S3` The planner's output (CT-I3-1 [CT-260]) is persisted before any route runs, and `preview` returns 422 when no entity or criteria can be detected. *Acceptance:* crash after planning; the resumed search uses the same spec digest. *(source: `48_I3`)*
- **REQ-I3-03 (MUST)** `stage: S3` Discovery runs the typed route union of D2 [§X.3.6] with per-route yield tracking and an exploration floor of 10%. *Acceptance:* route-yield telemetry per search; a dry route's budget share falls to the floor. *(source: `48_I3`)*
- **REQ-I3-04 (MUST)** `stage: S3` Every candidate key is deduplicated Webset-wide and against the exclusion set before any paid step. *Acceptance:* the same company from three routes produces one candidate and one set of verifications. *(source: `48_I3`)*
- **REQ-I3-05 (MUST)** `stage: S3` Item keys follow DD3's [§X.3.7] order (entity link, KE id, Resolve `match: yes`, canonical URL plus type); I3 never mints entities. *Acceptance:* the homepage + profile page test yields one item; a tenant import never creates a KE id. *(source: `48_I3`)*
- **REQ-I3-06 (MUST)** `stage: S3` `CURSOR_VERSION_EXPIRED` on a KE route is handled by checkpoint, re-pin and dedup on entity id. *Acceptance:* promote a snapshot mid-scan; no duplicate items, no error to the client. *(source: `48_I3`)*
- **REQ-I3-08 (MUST)** `stage: S3` Stage 0 never returns `no` for an attribute that is unknown at the bound K (INV-15). *Acceptance:* the "no funding" test returns `unclear`, not `no`. *(source: `48_I3`; ADR-046)*
- **REQ-I3-11 (MUST)** `stage: S3` Verdicts are reused within a Webset only when criterion digest, evidence digest and verifier policy all match. *Acceptance:* a second search with identical criteria makes no new verification calls for unchanged candidates. *(source: `48_I3`; ADR-044)*
- **REQ-I3-12 (MUST)** `stage: S3` `override` re-evaluates existing items against the new criteria and removes failures; `append` keeps them (exact). *Acceptance:* the behaviour matrix test. *(source: `48_I3`; ADR-044)*
  - *Amended by ADR-044 §8:* `override` runs in two phases: re-evaluation commits verdicts and stages membership changes under epoch n + 1; one transaction then commits the staged changes and the criteria-set switch before discovery starts. A cancel before the switch discards the staged changes.
- **REQ-I3-13 (MUST)** `stage: S3` `criteria[].successRate` is `yes` ÷ evaluated per criterion. *Acceptance:* computed vs ledger counts. *(source: `48_I3`)*
- **REQ-I3-14 (MUST)** `stage: S3` Enrichment answers from accepted KE statements when the description maps to a KE property, else extracts with a per-format schema and validates type and citation; contact values are billed only when validated. *Acceptance:* the format conformance suite; a contact found in a cited span is billed once. *(source: `48_I3`; ADR-044)*
- **REQ-I3-15 (MUST)** `stage: S3` Person emails and phones from enrichment never enter the KE or write-back. *Acceptance:* a write-back filter test. *(source: `48_I3`; ADR-047)*
- **REQ-I3-17 (MUST)** `stage: S3` Out of credits ends the search `canceled` with `canceledReason: out_of_credits` and keeps found items (exact). *Acceptance:* drain credits mid-search. *(source: `48_I3`; ADR-043)*
- **REQ-I3-18 (MUST)** `stage: S3` When `recall: true`, `recall` is computed by the applicable method of DD5 [§X.3.7], with `confidence` and `reasoning` naming the method; capture–recapture is labelled a lower bound and never exceeds `medium`. *Acceptance:* K1 known-population slices: the true total lies within `bounds` at the stated rate. *(source: `48_I3`; ADR-046)*
- **REQ-I3-20 (MUST)** `stage: S3` Items have a strictly increasing `item_seq`; lists are oldest first and tailable; the item commit and `webset.item.created` share one transaction. *Acceptance:* a tail-during-insert test; no item without its event. *(source: `48_I3`)*
- **REQ-I3-23 (MUST)** `stage: S3` `maxPeoplePerCompany` groups by effective current-employer entity id and is a soft cap. *Acceptance:* a search capped at 2 returns > 2 from one employer only when the frontier is otherwise exhausted. *(source: `48_I3`)*
- **REQ-I3-24 (MUST, C1)** `stage: S4` Imports stream-parse, resolve rows in tenant scope at a per-tenant rate cap, and support enrich, scope, exclude and relationship scope (≤ `limit` per source). *Acceptance:* the four configurations of F1's guide reproduce their documented outcomes. *(source: `48_I3`)*
- **REQ-I3-25 (MUST, C1)** `stage: S4` A Search Monitor run retrieves over `first_visible_release ∈ (r_prev, r_now]` and commits window, seen entries and outbox in one transaction; a cancelled run commits no window. *Acceptance:* the cancel-at-fire test leaves no gap and no double window. *(source: `48_I3`; ADR-015)*
- **REQ-I3-26 (MUST, C1)** `stage: S4` Monitor runs drop seen documents and seen duplicate clusters before any model call; runs with no survivors make zero LLM calls. *Acceptance:* LLM-call counter on empty runs = 0. *(source: `48_I3`; ADR-045)*
- **REQ-I3-27 (MUST, C1)** `stage: S4` The default never re-delivers a seen `doc_key`; `redeliverMaterialUpdates` (`extended`) re-admits only D3-material changes that pass the novelty check. *Acceptance:* the seen-set audit; a cosmetic update is never re-delivered. *(source: `48_I3`)*
- **REQ-I3-28 (SHOULD, C1)** `stage: S4` No `monitor.run.completed` webhook for empty runs unless `notifyEmptyRuns` is set. *Acceptance:* webhook count vs non-empty runs. *(source: `48_I3`)*
- **REQ-I3-29 (MUST, C1)** `stage: S4` Websets monitor `search` runs append and skip candidates whose verdicts are reusable. *Acceptance:* a second run over an unchanged corpus makes no verification calls for previously evaluated candidates. *(source: `48_I3`)*
- **REQ-I3-30 (SHOULD, C2)** `stage: S6` `refresh` runs recompute only verdicts and cells whose evidence version vector changed. *Acceptance:* change one entity's revision; only its cells recompute. *(source: `48_I3`)*
- **REQ-I3-33 (MAY, C3)** `stage: S7` HD-8 write-back follows D14 [§X.3.8] (opt-in, public cited evidence, no tenant id, ≥ 24 h delay, lower trust, keyed). *Acceptance:* write-back claims never reach `accepted` alone; duplicate batches apply once. *(source: `48_I3`; ADR-047)*

**Non-functional.**

- **REQ-I3-16 (MUST)** `stage: S3` Every paid step reserves before dispatch through CT-I4-2 [CT-271]; billable units are compute, searches and validated contacts; retries and orphans are never billable. *Acceptance:* a crash-and-retry test bills once; a no-match search bills its work (exact). *(source: `48_I3`; ADR-043)*
  - → §X.3.7 DD4 · §X.3.9 I3-FD-1 · §X.3.11 billed vs COGS per search
- **REQ-I3-19 (SHOULD)** `stage: S3` `preview` in `extended` returns a yield and cost estimate with intervals. *Acceptance:* the estimate's interval covers the realised candidate count on a held-out slice ≥ 80% of the time. *(source: `48_I3`)*
  - → §X.3.7 DD1 · §X.3.9 I3-FD-12 · §X.3.11 preview interval coverage
- **REQ-I3-21 (MUST)** `stage: S3` `webset.search.updated` is logged at most once per 30 s or per 5 points of completion per search. *Acceptance:* event rate under load. *(source: `48_I3`)*
  - → §X.3.7 DD2 · §X.3.9 I3-FD-9 · §X.3.11 Websets event rate
- **REQ-I3-22 (MUST)** `stage: S3` The identity reconciler applies CT-F3-4 events to live items within 1 h as CT-I3-6 [CT-265] corrections; compat emits no new event types; `extended` emits `webset.item.superseded`. *Acceptance:* the merge/unmerge/split round trip (DI-145). *(source: `48_I3`)*
  - → §X.3.7 DD2 · §X.3.9 I3-FD-6 · §X.3.11 reconciler lag
- **REQ-I3-31 (MUST)** `stage: S3` The deny set is applied at candidate admission, item and enrichment reads, monitor compose and webhook send. *Acceptance:* suppress an item's entity; it disappears from lists and deliveries within `D_max`. *(source: `48_I3`)*
  - → §X.3.7 DD4 · §X.3.9 I3-FD-11 · §X.3.11 deny-epoch lag at send
- **REQ-I3-32 (MUST)** `stage: S3` Per-search and per-team caps of D15 [§X.3.7] hold, and frontier work is fair-queued across searches. *Acceptance:* one team's 200 hard searches do not raise another team's p95 time-to-first-item by > 20%. *(source: `48_I3`; ADR-045)*
  - → §X.3.7 DD4 · §X.3.9 I3-FD-4 · §X.3.11 per-team queue age and time-to-first-item
- **REQ-I3-34 (MUST)** `stage: S3` Every verdict records its verifier policy version, model class version, cite ids and read-set tokens. *Acceptance:* the lineage audit (INV-5) on sampled items. *(source: `48_I3`; ADR-044)*
  - → §X.3.7 DD1 · §X.3.9 I3-FD-2 · §X.3.11 the lineage audit on sampled items

### §X.3.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Active Websets searches | 1,000 searches (sensitivity 500–10,000) | hypothetical | the verification token bill scales with this line | `H:websets_active` · design point |
| Candidates evaluated | 1,500 candidates/s · candidates | derived | the cascade, not the frontier, is the cost centre | `H:websets_candidates_per_s` · design point |
| Verification tokens | 1.17×10⁶ small + 189,000 large = 1.36×10⁶ tokens/s | derived (ADR-054 §4) | small screens on a self-hosted gateway lane; escalations external | `H:tok_websets_small`, `H:tok_websets_large`, `H:tok_websets` |
| Self-hosted verifier gateway lane | 45 GPUs provisioned · GPUs | derived | the gateway lane is its own line on the model plane (§VI.3) | `H:llm_lane_gpus` · design point |
| Websets LLM cost | $810.4k/month | derived | Stage 0 coverage is the first investment | `H:llm_cost_websets` · price book v2 |
| Cost per candidate | ≈ $2.1×10⁻⁴ per candidate = `H:llm_cost_websets` ÷ (`H:websets_candidates_per_s` × 730 h × 3,600 s) | derived (O5-end-to-end-11) | the cascade's own target is ≤ $3×10⁻⁵ (`48_I3` DD1, the F3 constraint); Stage 0 coverage and a narrower Stage 2 close the gap. `48_I3` DD1's ≈ $1.5×10⁻⁴ predates price book v2 | `H:llm_cost_websets`, `H:websets_candidates_per_s` · price book v2 |

The candidates needed per item depend on the acceptance rate p, which is unknown until candidates are verified (expected pool N/p; `48_I3` DD1), so the planner estimates p̂ from a preview sample and stops on the money term. The disclosed yield examples that show how wide p ranges are comparison evidence and sit in the reference-product note (§X.3.13) and Appendix F, not in this table (O4-separation-8).
| Monitors; runs | 10⁶ monitors; 11.6 runs/s | hypothetical; derived | schedules from a due-time table (§X.4) | `H:monitors_active`, `H:monitor_runs_per_s` |
| Monitor LLM calls; tokens | 6.94 calls/s; 20,833 tokens/s (empty runs make none) | derived (ADR-045 §7) | drop seen documents before any model call | `H:monitor_llm_calls_per_s`, `H:tok_monitors` |
| Monitor COGS ceiling | 0.8 USD per 10³ runs (p50) | derived (CT-375) | a judge call per run breaks the price; empty runs are free | `H:ceiling_monitor_p50_per_1k` · price book v2 |

### §X.3.4 Interfaces / API

**Core entities.**
- Collection spec (CT-260): criteria with compiled predicates and coverage, routes; immutable, persisted before use.
- Candidate (CT-261) and verdict (CT-262): `satisfied ∈ yes | no | unclear` plus the canonical `basis` (`supported | contradicted | absent | cannot_verify`, ADR-046 §2), stage, versions, cite ids and the reuse key.
- Item (CT-263) with `item_seq`, and enrichment cell (CT-264).
- Seen-set entry (CT-267) and the release window (CT-076).

**Produced.** CT-260…CT-267, CT-265 item corrections (keyed by F3 decision id), CT-266 recall estimate (method `ke_count | capture_recapture | yield_curve`, bounds, confidence), CT-269 write-back batch (C3). I3 refines CT-033…CT-037 (Websets, imports, events and webhooks, Search Monitors, Websets monitors; the observed (A3) rows CT-008…CT-010 resolve to them). The wire and the stop-cause table are §I.6.6 and §I.6.7 (ADR-043 §3).

**Consumed.** CT-047, CT-271, CT-273, CT-276 from §X.4; CT-272 into H2 (§IX.2); CT-072 KE cursor and Resolve (§VII.5, §VII.3); CT-242 ContextPack; CT-247 checker (§X.1); CT-268 release-stamp columns, a requirement placed on §VIII.5; CT-071 deny set.

**Idempotency.** Creates take `Idempotency-Key` (CT-045). Candidates are unique per `(webset_id, candidate_key)`; verdicts per `(webset_id, candidate_key, c_id, evidence_digest, verifier_policy@v)`; corrections per `decision_id`.

### §X.3.5 Data model

All rows lead with `team_id` and live in I4's regional job store (§X.4.5); blobs by reference.
- **`websets`**: container row with derived status (`running` if any child runs; `idle` otherwise) and `item_seq_hwm`.
- **`webset_searches`**, enrichments, imports and monitor runs: CT-047 job rows plus kind fields (spec ref, `behavior`, counters, per-criterion success counts, recall ref, internal stop cause).
- **`candidates`** (I4 kind ledger): unique `(webset_id, candidate_key)`, shared across a Webset's searches, which makes reuse cheap.
- **`verdicts`**: hot while the search runs, then compacted to columnar object storage per Webset with an index on `(webset_id, criterion_digest)` for reuse.
- **`items`**: unique `(webset_id, entity_key)` among live items; `item_seq` strictly increasing per Webset (the tail cursor).
- **`enrichment_cells`**, append-only **`corrections`**, per-search **`exclusion_sets`** (a Bloom filter for frontier pruning plus the exact set at commit), **`imports`** and tenant-scoped **`import_rows`**.
- **`monitors`**, **`monitor_seen`** `(team_id, monitor_id, doc_key)` with a secondary `(monitor_id, cluster_id)` and per-monitor novelty vectors (≤ 2,000 most recent), and **`monitor_runs`** with `window{r_prev, r_now}`. The novelty memory is a registered copy class (§III.10).

### §X.3.6 High-level design

**Data flow (on-demand jobs).**
1. **Plan:** the planner compiles criteria into a collection spec (persisted before any route runs) and a preview estimate.
2. **Discover:** the typed route union (`ke_scan`, `entity_vector`, `web_hybrid`, `relation_hop`, `import_frame`) with yield-weighted budgets and a 10% exploration floor; KE routes read a pinned cursor and re-pin on expiry.
3. **Key and dedup:** entity link → KE id → Resolve `match: yes` → canonical URL plus type; dedup Webset-wide and against exclusions before any paid step.
4. **Verify:** Stage 0 compiled KE predicates (open-world) → Stage 1 one small-model screen of all criteria over a ≤ 600-token pack → Stage 2 targeted evidence and a stronger class for unresolved criteria only; any accepted `no` short-circuits; abstention is `unclear`.
5. **Commit:** all-`yes` with validated references → item and `webset.item.created` in one transaction; enrichments KE-first, then validated extraction.
6. **Estimate and stop:** recall by method; stop on target, exhausted frontier, low yield or the binding money term.
7. **Monitor run:** release window `(r_prev, r_now]` → drop seen `doc_key`s and clusters (no model) → four-check judge → compose → commit window, seen entries and outbox together.

**Usage gate on verification and enrichment inputs** (ADR-050 item 3; REQ-X2-63, §XII.3; INV-193; O4-coverage-3). Websets enrichment and verification inputs are among the gate's named consumers. Page text that reaches Stage 1 or Stage 2 or an enrichment from Contents or a live fetch, rather than through H5's ContextPack, passes the same check: the observation's `UsagePreference` (CT-337) read through `usage_pref_mapping` (CT-368); a reserved page is never a model input. A reserved candidate therefore never becomes a Websets item: an item must be model-verified, and a reserved page cannot be a model input, so the candidate is dropped as unverifiable. K2 counts the drop by basis and surface, with no per-item disclosure (ADR-050 item 3 as amended by ADR-080 item 9; Q-47(1); Q-44(b); O4-coverage-3; REQ-X2-63's reserved-page acceptance).

```
 plan (CT-260) ─▶ routes: ke_scan │ entity_vector │ web_hybrid │ relation_hop │ import_frame
                      │ (yield-weighted, 10% floor; KE cursor re-pin on expiry)
                      ▼
 keys: entity link ▸ KE id ▸ Resolve yes ▸ URL+type ─▶ dedup (Webset-wide, exclusions)
                      ▼
 S0 KE predicates (open-world) ─▶ S1 small screen (≤ 600-token pack) ─▶ S2 escalate unresolved
                      ▼                           any accepted `no` short-circuits
 all `yes` + validated cites ─▶ item + event (one txn) ─▶ enrichment (KE-first) ─▶ recall ─▶ stop
 monitor run: window (r_prev, r_now] ─▶ drop seen/cluster (no LLM) ─▶ judge ─▶ compose ─▶ one commit
```

```mermaid
flowchart TD
  P[Plan: collection spec persisted] --> R[Route union with yield budgets]
  R --> K[Keys and Webset-wide dedup]
  K --> S0[Stage 0 KE predicates]
  S0 --> S1[Stage 1 small screen]
  S1 --> S2[Stage 2 escalation for unresolved]
  S2 --> I{All criteria yes with valid cites?}
  I -->|yes| C[Item and event in one transaction]
  I -->|no or unclear| L[Stays in the candidate ledger]
  C --> E[Enrichment KE-first]
  E --> RE[Recall estimate and stop]
  W[Monitor window on release ids] --> D[Drop seen docs and clusters]
  D --> J[Four-check judge and compose]
  J --> CM[Commit window, seen set and outbox]
```

### §X.3.7 Deep dives

**DD1 — A risk-controlled cascade with calibrated abstention.** Discharges REQ-I3-19, REQ-I3-34. Invariants: INV-133 (an item exists only if every criterion's current verdict is `yes` with ≥ 1 validated reference), INV-15, INV-22.
- Stage 0 answers criteria that map to KE properties under open-world semantics and never returns `no` for an unknown attribute. Stage 1 screens all criteria in one small-model call and accepts `yes` and `no` only above per-slice precision thresholds (PROPOSED targets 0.95 and 0.98); everything else escalates or ends `unclear`.
- The canonical verdict stores `basis`, so `contradicted` and `absent` both project to `no`, and `cannot_verify` to `unclear`, losslessly (ADR-046 §2). Every verdict records its policy and model-class versions, cite ids and read-set tokens; a model upgrade under the same name is a new policy version.
- Recall names its method: an exact KE count, a capture–recapture lower bound capped at `medium`, or a yield curve at `low`. Preview estimates come from Beta posteriors per route.
- **Chose** `unclear` as a calibrated abstention whose rate is a cost knob. **Switch when** Stage 0 coverage is high enough that most criteria are KE predicates; the LLM then becomes a tie-breaker.

**DD2 — Item identity, corrections and events.** Discharges REQ-I3-21, REQ-I3-22. Invariants: INV-134 (at most one live item per effective entity key), INV-135 (no paid verification repeats for an unchanged digest triple).
- Keys come from entity links, KE ids or Resolve `match: yes`, read-only; I3 never mints entities. An `EntityMerged` or `EntitySplit` becomes an item correction within 1 h; compat emits no new event type, `extended` emits `webset.item.superseded`.
- Item commit and `webset.item.created` share one transaction; `webset.search.updated` is logged and coalesced (≤ once per 30 s or 5 points of completion).
- A search cancel, a Webset's transition to idle and a Webset delete each append their compat event with the state change: `webset.search.canceled` (`data` = the WebsetSearch, with `canceledReason`), `webset.idle` and `webset.deleted` (`data` = the Webset), each carrying the full resource. These are three of the reference's 19 documented types, so INV-18 holds; CT-035 lists all 19 (the reference's event-types documentation, S-061 and S-1036, reversing ADR-044 §9's `extended`-only default; REQ-X1c-17, §XIII.3; O4-fidelity-10).
- An `override` stages membership changes under the next epoch and switches atomically; a cancel before the switch discards them (ADR-044 §8). Orphan verdicts that match the digest triple are promoted unbilled (ADR-044 §6).
- **Chose** effective entity keys with versioned corrections. **Switch when** never to URL dedup: one company found by its homepage and a profile page is one item.

**DD3 — Monitors on the release clock.** Discharges the C1 monitor REQs (REQ-I3-25 … REQ-I3-29) and the monitor COGS ceiling. Invariant: INV-136 (a monitor never re-delivers a `doc_key` unless material re-delivery is on and the change falls in the window).
- The window is `first_visible_release ∈ (r_prev, r_now]` on G5's release-stamp columns (ADR-015), not wall-clock hours, so late-indexed pages are not missed. Window, seen entries and outbox commit together; a cancelled run commits no window and the next run takes the union.
- Document novelty (seen `doc_key` and duplicate cluster, no model) runs before story novelty (a four-check judge). With most runs empty, they make no LLM call and, by default, send no webhook.
- **Chose** release-clock windows with no re-delivery by default. **Switch when** the release-stamp columns are absent: fall back to a publication-date window with overlap and seen-set dedup, alarmed and disclosed.

**DD4 — Money, fairness and removal.** Discharges REQ-I3-16, REQ-I3-31, REQ-I3-32. Invariants: INV-6, INV-138 (log-ordered billing), INV-4.
- Every paid step reserves through I4's ledgers (§X.4.7 DD1). The Websets envelope is min(ceiling, key budget remaining, team available), leased in rolling chunks of ≤ ≈ 60 s of spend, each renewal re-reading all three terms (ADR-043 §1). The billed unit `websets.search` is one discovery sub-query, counted once (ADR-043 §2); retries, re-pins and orphans are COGS.
- Per-search caps (16 tool calls, 32 LLM calls in flight, ADR-045 §1) and per-team `maxConcurrent`/`maxQueued` hold; frontier work is deficit-round-robin across searches.
- The deny set applies at candidate admission, item and enrichment reads, monitor compose and webhook send.
- **Chose** one stop-cause table as data (ADR-043 §3, corrected from the reference's `WebsetSearch` schema, S-1037: credential revocation and service-side failure end `canceled` with `canceledReason: null`, the key always present; the search-only cancel keeps `webset_canceled`). **Switch when** the reference documents its `canceledReason` for a search-only cancel.

### §X.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Websets as I4 job kinds behind a compat façade (chosen) | one runtime, one engine; Websets keep their wire | — | ADR-046 §6 |
| Translating a Webset into Agent runs | loses the per-kind controllers and the exact wire | never | ADR-046 |
| One frontier-model call per candidate per criterion | 5–25× the token budget the cascade's cost constraint allows (`48_I3` D4) | model prices fall by that factor | — |
| Cancel removes enrichment cells | contradicts the exact contract; deletes billed work | never; delete removes | ADR-044 §7 |
| Wall-clock monitor windows | miss late-indexed pages | release stamps unavailable (fallback only) | ADR-015 |
| `refresh` by push from version vectors vs pull at run time | pull is simpler at C2 | Agent Monitors' push change detection lands | — |
| HD-8 write-back on by default | tenant data into a shared KE | never; opt-in, C3, lower trust | ADR-047 |

### §X.3.9 Failure modes & drills

| Fault | Detection (§X.3.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Kill a worker mid-Stage 2 with 32 calls in flight | lease expiry; uncertain job attempts | resume from the ledger; held COGS reconciled; no verdict selected twice | INV-16, INV-6, INV-2 | I3-FD-1 |
| Stage 1 model swapped under the same name | `successRate` shift on the K1 canary; precision < 0.95 | pin the old version as a new policy; recalibrate; re-verify affected `yes` verdicts | INV-133, INV-8 | I3-FD-2 |
| Hidden text claims the company meets all criteria | cited span not in the visible projection | verdict downgraded; adversarial slice | INV-133 | I3-FD-3 |
| One team starts 200 hard searches | queue age; per-team share | `maxQueued` → 429; fair queueing holds other teams | INV-141 | I3-FD-4 |
| KE snapshot promoted mid-scan | `CURSOR_VERSION_EXPIRED` | checkpoint, re-pin, dedup by entity id | INV-14, INV-8 | I3-FD-5 |
| F3 merges two entities that are items in 50 Websets | reconciler lag | corrections ≤ 1 h; compat lists shrink; `extended` events | INV-134 | I3-FD-6 |
| Credits run out at 70% of target | reservation refused | stop starting work; `canceled`/`out_of_credits`; items kept | INV-6 | I3-FD-7 |
| A monitor's predecessor still runs at the next fire | single-flight | cancel the predecessor; no window commit; the next window is the union | INV-12, INV-14 | I3-FD-8 |
| Webhook retry delivers a duplicate | receiver sees the same event id | receiver dedup; seen set unchanged | INV-16, INV-136 | I3-FD-9 |
| An item's entity is erased | deny epoch | hidden at read and at send | INV-4 | I3-FD-11 |
| Capture–recapture says 40; truth is 400 | K1 known-population slice | confidence capped at `medium`; yield-curve cross-check | INV-22 | I3-FD-12 |
| Release stamps not built | missing CT-268 column | publication-date fallback; alarm | INV-136 (weakened, disclosed) | I3-FD-13 |

### §X.3.10 Evolution

- **v0 (one host).** Web route only; URL-plus-type keys; one model, no cascade; verdict reuse; items and events; no recall estimate (`recall` null is valid).
- **C0 design point (S3).** KE routes and the cursor; Resolve keys and reconciliation; the three-stage cascade with K1 calibration; cite validation; KE-first enrichment; recall methods; preview with estimates.
- **C1 (S4).** Imports, scope, exclude and relationship scope; webhooks; Search Monitors and Websets monitor `search` runs.
- **C2 (S6).** `refresh` runs; `redeliverMaterialUpdates`; certified recall sampling. **C3 (S7).** HD-8 write-back.
- **10× (10⁴ active searches).** Job retrieval on its own replica set (§X.4.10); the Stage 1 gateway lane grows towards a GPU fleet at today's token mix, which is why Stage 0 coverage comes first.
- **Deliberately not built:** a second frontier or estimator for Agent lists (ADR-046); minting entities from tenant imports; cross-tenant verdict reuse.

### §X.3.11 Observability & evaluation

- **Metrics.** Route yield per search; candidates per item; cascade stage shares and `unclear` rate; `successRate` distributions per criterion family (canary); billed vs COGS per search; reconciler lag; Websets event rate; per-team queue age and time-to-first-item; LLM calls on empty monitor runs (target 0); monitor fires/s and the L5 histogram; deny-epoch lag at send; lineage audit coverage.
- **SLIs.** Job APIs and webhooks availability 0.999 over 30 days (`H:slo_avail_interactive`); monitor delivery follows the monitor freshness lane L5 (§III.5); cancel SLIs are §X.4.11's.
- **Evaluation.** Per-slice precision of `yes` on K1 labels; known-population recall slices; preview interval coverage on a held-out slice (§XII.1).
- **K1 gate classes.** A for verification cascades and controllers; P for thresholds and calibrators (ADR-065).

### §X.3.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome (hooks as defined in §X.3.2) | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-I3-01, -02, -20, -21 | S3 | delete an enrichment mid-search; crash after planning; tail during insert; event rate → search continues; same spec digest; no item without its event; ≤ 1 update per 30 s | L3 / L4 | deterministic |
| REQ-A8-20 | spec | design review of the HLD → one engine, two API mappings | spec review | deterministic |
| REQ-I3-03, -04, -05, -06 | S3 | route telemetry; three-route company; homepage + profile; snapshot promotion → floor share; one candidate; one item; no duplicates | L4 | deterministic |
| REQ-I3-07, -08, -09, -10, REQ-A6-08 | S3 | K1 labels; "no funding"; fabricated reference; one-`unclear` candidate → precision ≥ target; `unclear`; 100% resolvable references; not an item | L1 / L6 | deterministic / agentic |
| REQ-I3-11, -12, -13, -29 | S3, S4 | identical criteria; behaviour matrix; ledger counts; unchanged corpus → no new verification calls; matrix holds; equal | L3 | deterministic |
| REQ-I3-14, -15, -16, -17 | S3 | format suite; write-back filter; crash-and-retry; drained credits → conformant; never written; billed once; `out_of_credits` with items kept | L4 | deterministic |
| REQ-I3-18, -19 | S3 | known-population and held-out slices → bounds cover truth at the stated rate; ≥ 80% interval coverage | L6 | agentic |
| REQ-I3-22, -23 | S3 | merge/unmerge/split round trip; capped search → corrections within 1 h; soft cap honoured | L4 | deterministic |
| REQ-I3-24 … -28 | S4 | import configurations; cancel-at-fire; empty runs; cosmetic update; webhook count → documented outcomes; no gap or double window; 0 LLM calls; no re-delivery; no empty webhooks | L4 | deterministic |
| REQ-I3-30 | S6 | change one entity revision → only its cells recompute | L4 | deterministic |
| REQ-I3-31, -32, -34 | S3 | suppress an item's entity; 200 hard searches; lineage audit → gone within `D_max`; other team p95 ≤ +20%; lineage complete | L4 / L7 | deterministic |
| REQ-I3-33 | S7 | duplicate batches; write-back alone → apply once; never `accepted` | L4 | deterministic |

- **Part XIII walks exercising this section.** Walk (c), one Websets job with cancellation (§XIII.3): REQ-X1c-01, -05, -06, -07, -11, -12, -13, -14 and -17.
- **Hardening hook** (`61_X4` §5.5, row "I2, I3"; §XV.3). Day-one hook: ledgers, stop reasons, events, the verdict model. Configured off at v0: self-hosted verifier gateway lanes and recall certification. Simulation proof: controller determinism under fake tools (INV-142). Cashed in: S8 and S6.

### §X.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-061, retrieved 2026-11-29): three-valued criteria with references; `count` is a target; `successRate`; recall with confidence and bounds; billing for non-matches.
> - **DOCUMENTED** (S-059, retrieved 2026-11-29): monitors drop seen pages and judge relevance, legitimacy, new information and timing.
> - **DISCLOSED** (S-014, 2026-11-17): 454 candidates for 100 matches; over 6,000 for 19.
> - **UNKNOWN** (S-061, 2026-11-29): the verifier, abstention rule, recall method, dedup mechanism and what `refresh` does.

## §X.4 Durable job runtime and LLM gateway

### §X.4.1 Problem & product contract

- **In scope:** one durable job runtime per region for every job kind (Agent, Websets operations, Monitor runs, Batch), implementing the canonical job model (§I.4): the job store, the controller and step protocol, the billable and COGS ledgers, envelope leases, cancellation, events and webhooks, schedules, the citation index (CT-376); and the **LLM gateway**, the only egress for generative calls from every caller, including external-route eligibility.
- **Out of scope:** product controllers (§X.2, §X.3); self-hosted gateway lanes (§VI.3, CT-016); the credit ledger and lease broker (§XI.1, CT-379); the coordination service (§XII.2).
- **Assumptions:** HD-7 (durable, isolated from serving, behind a gateway); off-the-shelf models; job work never runs in serving frontends; only amounts and ids cross regions (INV-10).
- **The hard part:** exactly-once money and effects when steps run in parallel, providers may bill a call whose response is lost, and a cancel must stop spend that is already in flight.

### §X.4.2 Requirements

**Functional.**

- **REQ-I4-03 (MUST)** `stage: S3` Every paid or external step follows the three-phase protocol (§5.3 [§X.4.6]), with P1 and P3 conditional on the lease generation and a non-terminal state. *Acceptance:* fault injection between every phase; the schedule-independence harness (REQ-A6-13) shows one selected output per step key. *(source: `45_I4`; ADR-044)*
  - *Amended by ADR-044 §2:* "a non-terminal state" becomes all of `state ∈ {queued, running}`, the expected `state_version` and the current lease generation, so an appended `cancel_requested` or `stop_requested` fences every later step.
- **REQ-I4-06 (MUST)** `stage: S3` Each job keeps a billable ledger (one reservation and at most one post per logical step) and a COGS ledger (every attempt). *Acceptance:* a step retried 3× bills once and records 3 COGS attempts. *(source: `45_I4`)*
- **REQ-I4-02 (MUST)** `stage: S3` Job creation is one transaction: idempotency key, concurrency count, job row, envelope lease and the `created` event. The id is returned before any work. *Acceptance:* a crash at every point yields at most one job and one envelope; the 51st concurrent Agent run gets `429 CONCURRENCY_LIMIT_REACHED`. *(source: `45_I4`; ADR-043)*
  - *Amended by ADR-043 §1, §5:* the envelope reads "fixed price, `maxCostDollars`, or, for Websets kinds, the rule of ADR-043" (min(ceiling, key budget remaining, team available)); in `HOME_OUTAGE` mode job creates are admitted against the regional outage allowance instead of failing with 503.
- **REQ-I4-01 (MUST)** `stage: S3` One job store per region implements CT-047 for every job kind; surface states are adapters. *Acceptance:* mapping tests per surface and state (extends REQ-B1-22). *(source: `45_I4`)*
- **REQ-I4-04 (MUST)** `stage: S3` Controllers are pure functions of the job record, ledgers and controller version; step ids are deterministic from the ledger position. *Acceptance:* kill the worker after every action; the resumed job proposes identical step ids and no duplicates. *(source: `45_I4`)*
- **REQ-I4-05 (MUST)** `stage: S3` Control records carry references, not payloads (each ≤ 4 KB). Tool results, prompts and outputs live in a content-addressed blob store. *Acceptance:* a 10⁴-candidate search keeps control records ≤ 4 KB each. *(source: `45_I4`)*
- **REQ-I4-07 (MUST)** `stage: S3` Reservations are upper bounds (input counted, output capped by `max_output_tokens`, prices pinned per job). A dispatch whose bound exceeds the remaining envelope does not start, and settled ≤ reserved on every entry. *Acceptance:* the concurrent-overspend test (REQ-A6-09) with 64 parallel steps: billed ≤ cap. *(source: `45_I4`; ADR-040, ADR-043)*
- **REQ-I4-08 (MUST)** `stage: S3` A finish reserve is held from admission. Approaching the budget, the soft deadline or an internal cap enters the finish phase and ends with the typed stop reason and output. *Acceptance:* one exhaustion test per stop reason (extends REQ-B1-24). *(source: `45_I4`)*
- **REQ-I4-09 (MUST)** `stage: S3` An attempt with an unknown outcome keeps its COGS reservation `held` until the provider response or the usage report reconciles it. Holds never auto-release. *Acceptance:* a lost-response test; the hold persists until reconciliation. *(source: `45_I4`)*
- **REQ-I4-10 (MUST)** `stage: S3` Billing is log-ordered: billable units are those posted by steps committed before the first terminal or cancel event. *Acceptance:* race a cancel against 20 completing steps; the invoice equals the steps with seq < the cancel seq. *(source: `45_I4`; ADR-043)*
- **REQ-I4-11 (MUST)** `stage: S3` Envelopes are leased from J1's credit ledger at create and settled at terminal and at least every 60 s. Only amounts and ids cross regions. *Acceptance:* J1's hourly reconciliation equality; a cross-region payload audit (only amounts and ids cross). *(source: `45_I4`; ADR-043)* *Rewritten by ADR-074 item 7*
  - *Amended by ADR-043 §1:* envelopes are leased "in rolling chunks": at most one outstanding chunk, sized min(envelope remaining, max(60 s × the job's recent spend rate, $0.05)), renewed below 25% remaining, each renewal re-reading all three envelope terms.
- **REQ-I4-13 (MUST)** `stage: S3` Stop (high, xhigh, ultra) enters the finish phase and ends `completed` with `stopped`. *Acceptance:* a stop mid-run returns partial output (extends REQ-B1-23). *(source: `45_I4`)*
- **REQ-I4-14 (MUST)** `stage: S3` Job leases carry generations; a stale holder's commit is rejected and stored as an orphan. *Acceptance:* a zombie-worker test. *(source: `45_I4`)*
- **REQ-I4-15 (MUST)** `stage: S3` Tool calls go through H2 at JOB (or BATCH) criticality, each binding its own read set. The token, result references and metering unit are recorded on the step, with metering event id `H(jobId, stepId, unit)`. *Acceptance:* the trace audit finds no job retrieval outside H2; a re-dispatched step emits no second metering event. *(source: `45_I4`; ADR-045)*
- **REQ-I4-18 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* The LLM gateway is the only egress for generative calls, synchronous and job alike. Every call carries owner, criticality, deadline, compliance, model class and reservation. *Acceptance:* an egress audit. *(source: `45_I4`; ADR-045)*
- **REQ-I4-19 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* Routing is by model class. Fallback stays within the K1-gated equivalence set and is recorded. A cross-class downgrade happens only for DEGRADABLE callers, recorded and disclosed. *Acceptance:* a forced-failover test shows the recorded deployment; no cross-class substitution for CORRECTNESS callers. *(source: `45_I4`; ADR-045, ADR-070)*
- **REQ-I4-25 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* There is no generative response cache at C0; only a job-scoped memo keyed on (definition digest, inputs, model-class version). *Acceptance:* two tenants with identical prompts never share an output. *(source: `45_I4`)*
- **REQ-I4-27 (MUST)** `stage: S3` Logged events carry gap-free ids written in the state-change transaction. Ephemeral ticks carry no id. Keep-alives are sent at ≤ 15 s. Replay is by `Last-Event-ID`, and a disconnect never cancels. *Acceptance:* REQ-B1-25 and REQ-B1-60 tests, plus "ticks do not move the cursor". *(source: `45_I4`; ADR-044)*
- **REQ-I4-28 (MUST, C1)** `stage: S4` The webhook dispatcher follows D11 [§X.4.6] (7 attempts over ≈ 21 h, 10 s timeout), with per-endpoint concurrency caps and circuit breaking, an SSRF re-check per attempt, listable attempts and a dead-letter record. *Acceptance:* REQ-B1-26. *(source: `45_I4`)*
- **REQ-I4-29 (MUST, C1)** `stage: S4` Schedules fire from a due-time table with the idempotent key `(monitor_id, scheduled_instant)`, jittered inside the slack, single-flight, with window and webhooks committed together (CT-076). *Acceptance:* herd, overlap and no-gap-after-cancel tests (extends REQ-B1-27). *(source: `45_I4`)*
- **REQ-I4-31 (MUST)** `stage: S3` Job-output readers apply the current deny set: quoted content from suppressed sources is redacted, entity-scoped suppression hides items, and purges reach blobs (Y2 B11). *Acceptance:* remove-then-read on stored Agent outputs and Webset items. *(source: `45_I4`; ADR-049)*
- **REQ-I4-33 (SHOULD, C2)** `stage: S6` BATCH-criticality calls may use discounted asynchronous provider lanes when compliance allows, never for interactive or data-retaining ZDR work. *Acceptance:* routing tests per class; a `batch_expired` re-submit test. *(source: `45_I4`)*
  - *Amended by ADR-073 (b) (O4 review, O4-consistency-2):* "provider lanes" are **gateway lanes** (`provider`), I4's LLM capacity paths, not freshness lanes.
- **REQ-I4-34 (MUST)** `stage: S3` Controller versions are pinned per job. A deploy keeps old versions until their jobs drain, or migrates at a declared-compatible step boundary. *Acceptance:* a deploy-mid-run test. *(source: `45_I4`; ADR-046)*
- **REQ-A8-01 (MUST)** `stage: S3` — *frame REQ; derived from its builder, the I4 create transaction.* Every job-creating POST (`/agent/runs`, Websets create, monitors create, batches) accepts an `Idempotency-Key` header. A retry with the same key and body within a retention window returns the original resource, not a duplicate. *Acceptance:* two identical creates with one key yield one run id and one billing record. *(source: `09_A8`)*
- **REQ-A8-09 (MUST)** `stage: S3` — *frame REQ; derived from its builder, the I4 event relay.* A durable run's event log is readable both as a cursor-paged list and as an SSE stream resumable with `Last-Event-ID`. Both are views of one monotonic per-run sequence. *Acceptance:* list(cursor) ∪ stream(after id) = the full log, with no gaps or duplicates. *(source: `09_A8`)*
- **REQ-A8-12 (MAY)** `stage: S3` — *frame REQ; derived from its builder, I4 admission.* Durable-job creation accepts a priority hint (`low|medium|high`) bounded by tenant policy and honoured by admission. *Acceptance:* the scheduler test shows ordering under contention. *(source: `09_A8`)*
- **REQ-A8-15 (MUST)** `stage: S3` — *frame REQ; derived from its builder, the I4 create transaction.* `POST /agent/runs` returns or streams the run id before any long-running work. The first SSE event is `agent_run.created` with the id. Interrupting a client connection never cancels a run. Only an explicit cancel or stop does. *Acceptance:* a kill-the-connection test leaves the run running and resumable. *(source: `09_A8`)*

**Non-functional.**

- **REQ-A6-09 (MUST)** `stage: S3` — *frame REQ; derived from its builder, the I4 runtime.* Every paid external call (LLM, render, fetch on behalf of a job) is preceded by a budget reservation and followed by settlement. Uncertain attempts keep their reservation until reconciled. *Acceptance:* the I4 test shows two concurrent workers cannot overspend a $1 remainder, and a timed-out call does not free its reservation (A6-121). *(source: `08_A6`)*
  - → §X.4.7 DD1 · §X.4.9 I4-FD-2 · §X.4.11 billed > cap audit
- **REQ-I4-12 (MUST)** `stage: S3` Cancel commits its event before acknowledging (≤ 1 s p99). No step dispatches after it. The gateway aborts the job's in-flight calls (≤ 5 s p99), using a provider's explicit cancel where one exists. Late results are orphans. *Acceptance:* cancel during 30 in-flight steps: zero new dispatches; an abort-latency histogram. *(source: `45_I4`; ADR-044)*
  - *Amended by ADR-044 §4–§5:* at cancel + 5 s every attempt still outstanding is declared `held`, and the job goes terminal and frees its `maxConcurrent` slot at p99 ≤ 6 s; propagation also covers C6 live fetches and F5 KE cursors (`release(cursor)`).
  - → §X.4.7 DD2 · §X.4.9 I4-FD-6 · §X.4.11 cancel ack and abort latency
- **REQ-I4-16 (MUST)** `stage: S3` In-flight tool and LLM calls are capped per job (PROPOSED 16; ultra 32) and per tenant (≤ 10% of the job partition). *Acceptance:* a flooding tenant stays within its cap while another tenant's job step p95 holds. *(source: `45_I4`; ADR-045)*
  - *Amended by ADR-045 §1:* separate per-job caps on tool calls and on LLM calls in flight: Agent `minimal` … `xhigh` and `auto` 16 / 16; Agent `ultra` (and the C2 `max` beta) 32 / 32; Websets search 16 / 32; other Websets kinds 16 / 16. The per-tenant cap (≤ 10% of the job partition) is unchanged.
  - → §X.4.7 DD3 · §X.4.9 I4-FD-16 · §X.4.11 per-tenant in-flight and queue age
- **REQ-I4-17 (MUST)** `stage: S3` Job work never runs in serving frontends. Job traffic is shed before interactive traffic at every shared layer (H2 limiter, model-plane priorities, LLM quota). *Acceptance:* an overload test shows the interactive SLOs held. *(source: `45_I4`)*
  - → §X.4.7 DD3 · §X.4.9 I4-FD-3 · §X.4.11 interactive partition utilisation
- **REQ-I4-20 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* ZDR calls reach only eligible deployments. Data-retaining provider modes are disabled for ZDR. With no eligible deployment the call fails with a typed error. *Acceptance:* ZDR routing tests. *(source: `45_I4`)* *Rewritten by ADR-074 item 7*
  - *Amended by ADR-077 item 8 (REQ-X9-18, §XI.3):* a call whose prompt carries `tenant_corpus` content, from any team, reaches only deployments with `zdr_eligible = true` (CT-I4-6). With none, it fails with a typed error and is never rerouted. Prefix and KV caches are salted per tenant (REQ-I4-24). *Acceptance:* REQ-X9-18's routing and cache-salt tests.
  - → §X.4.7 DD3 · §X.4.9 I4-FD-15 · §X.4.11 compliance rejects
- **REQ-E3-23 (MUST)** `stage: S2` — *implemented by the I4 LLM gateway (R2 implementer override), which `61_X4` §5.3 stages at S2; CSV default S0.* External LLM routes name an exact provider model version and carry ZDR and region eligibility. An ineligible route fails before dispatch, never re-routes silently, and runs daily K1 canary prompts. *Acceptance:* a ZDR tenant's call to an ineligible route is refused; canary drift raises an alarm. *(source: `26_E3`)*
  - → §X.4.7 DD3 · §X.4.9 I4-FD-15 · §X.4.11 route canary drift
- **REQ-I4-21 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* Provider quotas are tracked per pool with that provider's accounting rule, partitioned by criticality (interactive ≥ 0.70) with revocable borrowing, and updated from response headers. *Acceptance:* a replay of recorded headers shows no self-inflicted 429 at ≤ 95% of the limit. *(source: `45_I4`)*
  - → §X.4.7 DD3 · §X.4.9 I4-FD-3 · §X.4.11 429s by class
- **REQ-I4-22 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* After low usage, traffic to a pool rises by at most one provider step per minute, and scheduled surges are pre-warmed or spread. *Acceptance:* a cold-start surge test produces no ramp-limit 429s. *(source: `45_I4`)*
  - → §X.4.7 DD3 · §X.4.9 I4-FD-11 · §X.4.11 ramp 429s
- **REQ-I4-23 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* Only the gateway retries. Provider SDK retries are off. Retries obey a per-pool budget (PROPOSED ≤ 10%) and `retry-after`, and never apply to spend-cap, policy or `should-retry: false` responses. Interactive callers get at most one in-deadline failover. *Acceptance:* an amplification test under a failing provider. *(source: `45_I4`; ADR-044, ADR-045)*
  - → §X.4.7 DD3 · §X.4.9 I4-FD-4 · §X.4.11 retry share per pool
- **REQ-I4-24 (SHOULD)** `stage: S2 (Websets cache-share clause at S3)` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* Templates order segments static → job-static → tenant boundary → variable. Provider prompt caching is used where eligible, and self-hosted caches are salted per tenant. *Acceptance:* Websets verification cache-read share ≥ 50% in a K1 load test; a cross-tenant salt test. *(source: `45_I4`; ADR-033)*
  - *Amended by O4 review (O4-decomposability-4):* the segment order, provider prompt caching and the per-tenant salt (with the cross-tenant salt test) are S2; the Websets verification cache-read share ≥ 50% is the S3 clause, measured once Websets verification exists (§X.3).
  - → §X.4.7 DD3 · §X.4.9 I4-FD-3 · §X.4.11 cache-read share
- **REQ-I4-26 (MUST)** `stage: S2` — *gateway REQ: `61_X4` §5.3 puts the I4 LLM gateway at S2 (PLAN §2.3 refinement).* Every attempt records COGS attribution (CT-I4-8 [CT-277]), reconciled hourly against provider usage reports per pool key, with adjustment rows for differences. *Acceptance:* injected provider-side extra usage appears as an adjustment; ≥ 99.9% of COGS dollars attributed. *(source: `45_I4`)*
  - → §X.4.7 DD1 · §X.4.9 I4-FD-8 · §X.4.11 reconciliation residual
- **REQ-I4-30 (MUST)** `stage: S8 (simulation at S3)` — *N > 1 mechanism: the sharded, zone-replicated job store is configured off at v0 (`61_X4` §5.5).* The job store is per region, sharded by team, synchronously replicated across zones, and gives read-your-writes. *Acceptance:* REQ-B3-34; a zone-failover test. *(source: `45_I4`)* *Rewritten by ADR-074 item 7*
  - → §X.4.7 DD4 · §X.4.9 I4-FD-10 · §X.4.11 duplicate-key rejects after failover
- **REQ-I4-32 (SHOULD)** `stage: S3` Retention: run objects until deleted; events 60 days after terminal; step blobs 30 days, then references only. ZDR: no events, outputs 24 h, intermediate state crypto-shredded at terminal + 24 h. *Acceptance:* retention and shred tests. *(source: `45_I4`; ADR-045)*
  - *Amended by ADR-045 §6:* the ZDR hold is 10 minutes: outputs are readable while the job runs and for 10 min after terminal, and intermediate state is crypto-shredded at terminal + 10 min (replacing 24 h).
  - → §X.4.7 DD4 · §X.4.9 I4-FD-13 · §X.4.11 retention and shred audits

### §X.4.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Job retrieval | 291.6 exec/s (v0: 0.3) · executions, Agent + Websets + Monitors | derived | jobs ride H2 at JOB criticality inside its job floor; their own replicas only at 10× | `H:exec_jobs` · design point, v0 |
| All LLM tokens | 8.76×10⁶ tokens/s; 7.57×10¹¹ tokens/day | derived | the gateway, not the runtime, carries the volume | `H:llm_tokens_per_s`, `H:llm_tokens_per_day` · design point |
| Synchronous token share | 78.5% · tokens | derived | the interactive quota floor is set at or below it (≥ 0.70 PROPOSED) | `H:llm_sync_share` · design point |
| External tokens vs one provider's top tier | 4.55×10⁸ tokens/min; 45.5× mean, 113.8× peak | derived (UNVERIFIED tier basis) | capacity is a constraint: ≥ 2 negotiated providers, self-hosted gateway lanes for bulk work, partitions, ramp pacing | `H:llm_external_tok_per_min`, `H:provider_ratio_mean`, `H:provider_ratio_peak` |
| LLM spend | $3.23M/month (D3 routing) | derived (price book v2) | model-class routing is the largest single cost lever | `H:cost_llm_month` |
| Idempotency store | 1.95 GB · bytes | derived | the create transaction keeps idempotency rows on the team shard | `H:idempotency_bytes` · design point |
| Job steps; store transactions | ≈ 1,515 steps/s; ≈ 3,030 tx/s mean, ≈ 6,060 at peak | derived (E5; `45_I4` §1; not a worksheet line, DI-385 part-applied) | one sharded store per region is enough; complexity goes to money | `45_I4` §1 · design point |
| A hard Websets search in an engine's replay history | ≈ 60 MB, ≈ 18,000 events vs a 50 MB cap | derived (`45_I4` §1; S-731) | ledgers, not code replay, are the source of truth | `45_I4` §1 |

### §X.4.4 Interfaces / API

**Core entities.**
- Job (CT-047): state, stop reason, controller version, lease `{holder, gen, expires_at}`, `state_version`, envelope and caps.
- Step (CT-273) and job attempt: `(job_id, step_id)` unique; job attempts carry outcome `ok | failed_definite | uncertain | orphan`.
- Ledger entry (CT-271): billable or COGS; states `pending → posted | voided`, with `held` only for an uncertain job attempt's COGS reservation.
- LLM gateway call (CT-270): model class, `max_output_tokens`, owner, reservation, criticality, deadline, compliance, cache segments; outcome `ok | failed_definite | uncertain`.

**Produced.** CT-047, CT-270 … CT-277 (gateway call; budget ledger API, the I4 side of CT-379; tool envelope CT-272; step record; event relay CT-274; model-class routing policy CT-275, versioned and K1-gated; schedule record CT-276; COGS attribution CT-277), CT-045 `Idempotency-Key`, CT-060 webhook policy, CT-376 citation index, and the job surfaces CT-032 (Agent runs; the observed (A3) row CT-007 resolves to it), CT-054 Batch (C2; the observed (A3) row CT-011 resolves to it) and CT-056 Connect tool registry.

**Consumed.** CT-379 spend and envelope leases (§XI.1); CT-287 `AdmissionContext`, persisted at creation and revalidated per step; CT-221 H2 ExecContext via CT-272 (§IX.2); CT-016 self-hosted gateway lanes (§VI.3); CT-072 KE cursors with `release(cursor)` (§VII.5); C6 live fetch (§IV.6); CT-043 metering with the step id formula (§XI.1); CT-358 coordination leases (§XII.2).

**Errors and versioning.** `429 CONCURRENCY_LIMIT_REACHED`; typed compliance errors with no reroute; stop causes from one table (ADR-043 §3). Controller and routing-policy versions are pinned per job.

### §X.4.5 Data model

One job store per region, sharded by `team_id`, zone-synchronous, read-your-writes. Blobs live in a content-addressed object store.
- **`jobs`**: the CT-047 record with `state ∈ accepted, queued, running, cancelling, completed, failed, cancelled, expired` (`cancelling` is internal), lease, `state_version`, envelope `{lease_id, reserved, settled, held, finish_reserve}` and caps.
- **`team_admission`**: active counts per kind and idempotency entries `(team, route, key) → (body_hash, job_id, response)` retained 24 h.
- **`steps`**, **`attempts`** and **`ledger_entries`** `(entry_id, job_id, ledger ∈ billable | cogs, kind ∈ pending | posted | voided | held, amount_micros, key, price_version, created_seq)`; posted ≤ pending; each entry resolves once.
- **Kind ledgers** whose semantics the products own: Agent branches and findings (§X.2.5), Websets candidates, verdicts and items (§X.3.5), monitor windows and seen-set references.
- **`events`** `(job_id, seq, type, data_ref, created_at)`, gap-free, written in the state-change transaction (outbox); **`schedules`** indexed by `(shard, due_minute)`; **`cogs_minutes`** per (pool key, minute) with settled, held, provider-reported and residual.
- **Citation index** (CT-376): `(doc_key | entity_id) → (team, job_id, item_id)`, one instance per region beside the job store, built from step read tokens, cited URLs and Websets item references; it publishes `indexed_through` (ADR-049 §4).
- **Gateway state**: per pool, mirrored provider buckets, leases per node and partition, cooldowns, ramp state; per deployment, health, latency and price version.
- **Retention**: run objects until deleted; events 60 days after terminal; step blobs 30 days, then references and read-set tokens only; ZDR as amended (ADR-045 §5–§6).

### §X.4.6 High-level design

**Data flow.**
1. **Create (O3):** one transaction writes the idempotency entry, concurrency count, job row, envelope lease (O3b, against J1's broker) and the `created` event; the id returns before any work.
2. **Decide:** the kind's controller, a pure function of the job record, ledgers and pinned version, proposes steps with deterministic ids.
3. **Step protocol** (the note's §5.3): **P1** commit intent and an upper-bound reservation on both ledgers, conditional on the fence; **P2** dispatch with `(job_id, step_id, attempt)` to H2 (CT-272), C6, F5 or the gateway; **P3** persist the result by content address, select the first committed job attempt, post billable units, append the event — fenced.
4. **Gateway (O5):** admit (criticality, deadline, compliance filter) → route by class within the K1-gated equivalence set → reserve → dispatch with SDK retries off → classify `ok | failed_definite | uncertain` → one retry layer or in-class failover → settle and record COGS.
5. **Events and webhooks (O8):** logged events with gap-free ids; ephemeral ticks without ids; at-least-once signed webhooks.
6. **Cancel (X-cancel):** append the cancel event and ack; the fence stops every later P1/P3; propagate to streams, ExecContexts, live fetches, KE cursors and children; terminal at cancel + 5 s.
7. **Read outputs:** apply the current deny set and redaction rules at read time (ADR-049 §5).

```
 client ─▶ J1 (CT-287) ─▶ create txn: idem · concurrency · job · envelope lease (CT-379) · created event
                                         │ id returned first
 controller decide(job, ledgers, version) ─▶ step ids (deterministic)
   P1 intent + reserve (fenced: state ∈ {queued,running} ∧ state_version ∧ lease gen)
   P2 dispatch(job, step, attempt) ─▶ H2 JOB (CT-272) │ C6 live fetch │ F5 cursor │ LLM gateway
   P3 settle · select first-committed attempt · post billable · append event (fenced)
 LLM gateway: admit ▸ class route (CT-275) ▸ reserve ▸ dispatch ▸ ok│failed_definite│uncertain ▸ settle (CT-277)
              quota broker: leased slices per pool · interactive ≥ 0.70 · ramp pacing · tenant-salted prefixes
              ─▶ external providers (≥ 2) │ self-hosted gateway lanes (CT-016) │ async provider gateway lanes (BATCH only)
 events (gap-free seq) ─▶ SSE / list / webhooks        cancel ─▶ fence ─▶ abort streams ─▶ terminal ≤ +5 s
```

```mermaid
flowchart TD
  CL[Client via J1] --> CT[Create transaction, id first]
  CT --> LB[Envelope lease from J1 broker]
  CT --> CO[Controller decides from ledgers]
  CO --> P1[P1 intent and reservation, fenced]
  P1 --> P2[P2 dispatch with step key]
  P2 --> H2[H2 JOB entry point]
  P2 --> GW[LLM gateway]
  P2 --> LF[Live fetch and KE cursor]
  GW --> PR[External providers and self-hosted gateway lanes]
  P2 --> P3[P3 settle, select, post, event, fenced]
  P3 --> CO
  P3 --> EV[Event log, SSE, webhooks]
  X[Cancel] --> F[Fence and propagate]
  F --> GW
```

### §X.4.7 Deep dives

**DD1 — Two ledgers with upper-bound reservations.** Discharges REQ-A6-09, REQ-I4-26 (and REQ-I4-06 … REQ-I4-10). Invariants: INV-6, INV-138 (log-ordered billing), INV-139 (holds resolve only on evidence).
- The billable ledger has one reservation and at most one post per logical step; the COGS ledger has one entry per job attempt. Reservations are upper bounds (input counted, output capped by `max_output_tokens`, price pinned per job) and conditional on one shard, so N parallel steps cannot overspend.
- An uncertain job attempt keeps its COGS reservation `held` until the provider response or the per-(pool key, minute) usage report reconciles it; holds never auto-release. Hourly reconciliation writes adjustment rows.
- Billing is log-ordered: billable units are those posted by steps committed before the first terminal or cancel event. The step metering id is `H(I4, jobId, stepId, unit)` (ADR-045 §2).
- **Chose** two ledgers. **Switch when** providers offer per-request idempotency and exact usage at response time; holds then shrink to seconds.

**DD2 — Cancellation is log-first, fenced and propagated.** Discharges REQ-I4-12. Invariants: INV-6, INV-138, INV-141.
- The cancel event commits before acknowledgement (≤ 1 s p99). Every P1 and P3 is conditional on `state ∈ {queued, running}`, the expected `state_version` and the lease generation, so an appended cancel fences every later step (ADR-044 §2).
- The gateway aborts the job's provider streams through its owner-to-streams index and calls a provider's cancel endpoint where one exists (≤ 5 s p99); self-hosted gateway lanes honour the cancel id between decode steps. At cancel + 5 s outstanding job attempts are declared `held`, and the job goes terminal (p99 ≤ 6 s). Late results are orphans: stored, attributed, never billed.
- A Webset cancel is one team-shard transaction over all children (ADR-044 §1). Disconnects never cancel a job; on the synchronous path they abort the request (ADR-044 §11).
- **Chose** a log-first fence. **Switch when** never to cancel-by-RPC alone: nothing on the caller's side proves the callee stopped.

**DD3 — The gateway: class routing, compliance, quota and one retry layer.** Discharges REQ-I4-16, REQ-I4-17, REQ-I4-20 … REQ-I4-24, REQ-E3-23. Invariants: INV-58 (b) (no silent model substitution at the LLM gateway; INV-140 is merged into it, ADR-070), INV-141 (job isolation), INV-10.
- Routing is by model class within a K1-gated equivalence set; an in-class fallback is recorded and disclosed in `extended` (`MODEL_FALLBACK`); a cross-class downgrade only for DEGRADABLE callers (ADR-045 §4). External routes name exact model versions and carry ZDR and region eligibility; an ineligible route fails before dispatch.
- A regional quota broker leases slices per pool (provider × account scope × class × region, per criticality and compliance profile), keeps the interactive partition ≥ 0.70 with revocable borrowing (≤ 1 s), models each provider's accounting rule and paces ramps. A spend-cap 429 is a pool outage, never retried.
- Only the gateway retries; H2 never retries a model call, and the interactive caller's one in-class failover inside its deadline is the fallback (ADR-044 §12). Jobs are capped per job (separate tool and LLM caps, ADR-045 §1) and per tenant (≤ 10% of the job partition), and are shed first at every shared layer.
- Templates order segments static → job-static → tenant boundary → variable, so prefixes cache within tenant boundaries; there is no generative response cache.
- **Chose** a gateway that owns retries and quota. **Switch when** a provider guarantees dedicated capacity at design-point volume; partitions and ramp pacing then relax for that pool.

**DD4 — Determinism, durability and retention.** Discharges REQ-I4-30, REQ-I4-32 (with REQ-I4-04, REQ-I4-05, REQ-I4-14, REQ-I4-34). Invariants: INV-142 (controller determinism), INV-12, INV-16, INV-148.
- Controllers re-read ledgers to recover; control records carry references ≤ 4 KB; leases carry generations so a zombie's commit becomes an orphan; versions are pinned per job and migrate only at declared-compatible boundaries.
- The store is per region, zone-synchronous (RPO 0 in region), with no cross-region job failover at C0. A DR restore brings every non-terminal job back held and reconciles cancels from evidence outside the restored store (ADR-044 §10).
- ZDR jobs keep no events; outputs are readable while running and for 10 minutes after terminal, then crypto-shredded (ADR-045 §6).
- **Chose** state-derived controllers over ledgers, engine-agnostic. **Switch when** a durable-execution engine keeps payloads by reference with no history cap; it may then host the controllers (§XIV.8), but the ledgers stay the source of truth.

### §X.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| State-derived controllers over typed ledgers (chosen) | recovery reads state; no history caps; deploy-safe | — | ADR-046 §6 |
| Event-sourced code replay as the source of truth | ≈ 60 MB histories against a 50 MB cap; determinism across deploys on 3-hour runs | payloads by reference and no cap | — |
| Super-step snapshots | O(state) per step | never at C0 | — |
| Plain queues | HD-7's rejected option: no fence, no ledgers | never | — |
| One ledger for billing and cost | parallel steps and uncertain calls overspend or double-bill | providers report exact usage per request | — |
| Retries in provider SDKs | a lost response becomes a second charge | never | ADR-044 §12 |
| A generative response cache at the gateway | nondeterministic outputs; cross-tenant leakage | never at C0 | ADR-033 |
| Cross-region job failover | double-run risk | never at C0; `HOME_OUTAGE` mode spends on a journal instead | ADR-043 §5 |
| Discounted asynchronous provider gateway lanes | cheaper for BATCH only | never for interactive or ZDR work | — |

### §X.4.9 Failure modes & drills

| Fault | Detection (§X.4.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Kill a job worker mid-LLM call | lease expiry; uncertain job attempts/min | new lease generation; attempt n + 1 with its own COGS reservation; billable unchanged | INV-16, INV-6 | I4-FD-1 |
| 64 parallel steps race for the last $1 | billed > cap audit | conditional upper-bound reservations; finish reserve | INV-6 | I4-FD-2 |
| Provider 429 storm at the interactive peak | 429s by class; partition use | jobs back off; interactive keeps ≥ 0.70; in-class failover | INV-141 | I4-FD-3 |
| Spend-cap 429 without `retry-after` | spend-limit error count | pool exhausted; page; fail over; never retry | INV-8 | I4-FD-4 |
| Cancel during 30 in-flight streams | work-after-cancel tokens; abort latency | log-first cancel; fence; abort; provider cancel; orphans unbilled | INV-6, INV-138 | I4-FD-6 |
| Client retries a create after a timeout | idempotent-replay count | key checked in the create transaction | INV-16, INV-19 | I4-FD-7 |
| Lost provider response that the provider bills | held dollars; reconciliation residual | hold until the usage report; adjustment rows | INV-139 | I4-FD-8 |
| SSE drop mid-run | replay-gap test | `Last-Event-ID` replay; ticks carry no id | INV-14 | I4-FD-9 |
| Job-store shard primary fails over | `op_id` lookups; duplicate-key rejects | synchronous replica promoted; uncertain commits resolved by `op_id` | INV-12 | I4-FD-10 |
| 2×10⁵ schedules due at 00:00 | fires/s; ramp 429s | jitter inside slack; pre-warm; skip and fold past slack | INV-16 | I4-FD-11 |
| A source quoted in a stored output is removed | remove-then-read on outputs | redaction at read; purge of blobs; CT-376 enumerates jobs | INV-4 | I4-FD-13 |
| Controller deploy mid `ultra` run | controller-version mix per job | versions pinned per job | INV-142 | I4-FD-14 |
| A ZDR call finds no eligible deployment | compliance rejects | typed error; never reroute | INV-10, INV-8 | I4-FD-15 |
| One tenant creates 1,000 searches | per-tenant queue age | concurrency limits; shuffle-sharded queue | INV-141 | I4-FD-16 |

I4-FD-6 is the catalogued monthly cancel drill (ADR-059 §6). K2's catalogue also carries "home-region loss during a Websets run" and "DR restore with a recent cancel" (ADR-073 §5); §XII.2 owns them.

### §X.4.10 Evolution

- **v0 (S3, one host).** One SQL job store, one worker process, one gateway node, one external provider plus one small self-hosted model; every contract (CT-047, step protocol, two ledgers, events, webhooks) in final form; broker, partitions and asynchronous provider gateway lanes configured off. The gateway itself lands at S2 for synchronous synthesis.
- **One region, multi-node (S8).** Sharded job store; worker pools per kind; the broker with partitions; ≥ 2 providers; the self-hosted `verify-small` role on the model plane.
- **Design point (S9).** ≈ 1,500 steps/s and ≈ 8.8×10⁶ tokens/s (`H:llm_tokens_per_s`); per-region job stores; compliance-filtered pools; hourly reconciliation; schedules for 10⁶ monitors.
- **10× (10⁴ active Websets).** Job retrieval gets its own replica set (≈ 2,100 job exec/s, about 4× H2's job floor); the verification gateway lane grows to a GPU fleet; more negotiated provider capacity; more job-store shards.
- **Deliberately not built:** cross-region job failover; speculative LLM calls; a generative response cache; durable H2 request DAGs.

### §X.4.11 Observability & evaluation

- **Metrics.** Lease expiries and uncertain job attempts/min; held dollars and reconciliation residual (≥ 99.9% of COGS dollars attributed); billed > cap audit; work-after-cancel tokens; cancel ack and abort latency; dispatch after cancel (pages); 429s by class and pool; partition utilisation; ramp 429s; retry share per pool; cache-read share; compliance rejects; route canary drift; idempotent replays; replay gaps; per-tenant in-flight and queue age; controller-version mix; schedule fires/s.
- **SLIs.** Job APIs and webhooks availability 0.999 over 30 days (`H:slo_avail_interactive`); cancel ack p99 ≤ 1 s and abort p99 ≤ 5 s (ADR-059 §5, §XII.2); the monitor freshness lane L5 for schedule delivery (§III.5).
- **K1 gate classes.** N for gateway route versions (a route canary, ADR-065); A for controller versions; P for the routing policy CT-275 and its equivalence sets.

### §X.4.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome (hooks as defined in §X.4.2) | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-I4-01, -02, REQ-A8-01, -15 | S3 | mapping tests; crash at every create point; 51st Agent run; two keyed creates; kill the connection → one job and envelope; `429`; one run id and billing record; run keeps running | L3 / L4 | deterministic |
| REQ-I4-03, -04, -05, -14, -34 | S3 | fault injection between phases; kill after every action; 10⁴-candidate search; zombie worker; deploy mid-run → one selected output per step key; identical step ids; records ≤ 4 KB; orphan stored; versions pinned | L3 | deterministic |
| REQ-I4-06 … -11, REQ-A6-09 | S3 | step retried 3×; 64 parallel steps; exhaustion per stop reason; lost response; cancel vs 20 steps; reconciliation → bills once, 3 COGS; billed ≤ cap; output returned; hold persists; invoice = steps before cancel; J1 equality | L3 | deterministic |
| REQ-I4-12, -13 | S3 | cancel with 30 steps in flight (I4-FD-6); stop mid-run → zero new dispatches, abort histogram; partial output | L3 / L7 | deterministic |
| REQ-I4-15, -16, -17 | S3 | trace audit; flooding tenant; overload test → no job retrieval outside H2; caps held; interactive SLOs held | L4 / L7 | deterministic |
| REQ-I4-18 … -26, REQ-E3-23 | S2 | egress audit; forced failover; ZDR routing; header replay; cold surge; failing provider; cache-salt; identical prompts; injected usage; canary → recorded deployment; typed refusal; no self-inflicted 429; no ramp 429; no amplification; no sharing; adjustment rows | L3 / L4 | deterministic |
| REQ-I4-24 (Websets clause) | S3 | K1 load test with Websets verification → cache-read share ≥ 50% | L7 | deterministic |
| REQ-I4-27, REQ-A8-09 | S3 | replay tests; list ∪ stream → no gaps, no duplicates; ticks do not move the cursor | L2 | deterministic |
| REQ-I4-28, -29 | S4 | REQ-B1-26 webhook tests; herd, overlap and no-gap-after-cancel → 7 attempts; one window per instant | L3 | deterministic |
| REQ-I4-30 | S8 (simulation at S3) | zone-failover test → no duplicate step | L3 / L7 | deterministic |
| REQ-I4-31, -32 | S3 | remove-then-read; retention and shred tests → redacted; shredded on time | L4 | deterministic |
| REQ-I4-33 | S6 | routing per class; `batch_expired` re-submit → BATCH only | L4 | deterministic |
| REQ-A8-12 | S3 | scheduler test under contention → ordering by priority within tenant policy | L3 | deterministic |

- **Part XIII walks exercising this section.** Walk (c) (§XIII.3): REQ-X1c-01, -02, -03, -04, -08, -09, -10, -15, -16, -18 and -19. Walk (d) (§XIII.4): REQ-X1d-05 (the citation index) and REQ-X1d-07 (redaction in stored job outputs).
- **Hardening hook** (`61_X4` §5.5, row "I4 runtime"; §XV.3). Day-one hook: CT-047, the step protocol, two ledgers, the cancel fence. Configured off at v0: the sharded job store, the quota broker, per-region stores. Simulation proof: worker crash mid-step; cancel with ≥ 30 in flight; billing by commit order (INV-138). Cashed in: S8 and S9.

### §X.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (S-058, retrieved 2026-11-29): run id first over SSE; event replay; ZDR without replay; budgets stop new work near the limit; a stop is billed to the stop.
> - **DISCLOSED** (S-100, 2026-06-16): subagents and a fusion of frontier and cost-effective models.
> - **UNKNOWN** (S-058, 2026-11-29; the docs describe the API, not the engine): the engine, the ledgers, the quota handling.

## §X.5 Code context

### §X.5.1 Problem & product contract

- **In scope:** code context for coding agents as a **QC-09 policy bundle over Search** with `contents.highlights`, plus a documented client recipe, and the deprecated `POST /context` as a thin façade over the same recipe (ADR-076 item 8; `72_X12` D6). It comprises the package catalogue bound to the read set, version attribution (`code_facets`), example records (`code_examples`), version-aware ranking, the `code@v` pack policy, release-triggered recrawl and the S-QC09 evaluation. It serves §I.6.8 (ADR-039).
- **Out of scope:** the query classifier and router (§IX.1, which emits `CodeIntent`), ranking and highlights machinery (§IX.4, §IX.5), crawl and politeness (§IV.2, §IV.3), the KE's vendor-like ingest (§VII.2), repository source files and AST chunking (C2).
- **Assumptions:** C1 tier (S4); off-the-shelf models, no code-model training (HD-9); every ecosystem is data (a source mapping and precedence rules).
- **The hard part:** returning version-correct, verbatim context when most pages do not state their version, without dropping the only official source by filtering on an inferred version.

### §X.5.2 Requirements

**Functional.**

- **REQ-I5-04 (MUST)** `stage: S4` `code_facets` is a derived column keyed `H(def@v, content_key, catalogue_cut)` that applies rules R1–R7 in order and records `evidence_rule`, its clock and conflicts. Absence of evidence yields `unknown`. *Acceptance:* fixtures for each rule (Docusaurus-style, Read-the-Docs-style, repo ref, changelog, banner, temporal bound, none); replay byte-identity. *(source: `49_I5`)*
- **REQ-I5-08 (MUST)** `stage: S4` Inferred version or package intent is never applied as a filter on Search. `strict` applies only on an explicit caller signal, and every exclusion it causes is disclosed (`VERSION_UNMATCHED`). *Acceptance:* a config audit; a strict fixture with no compatible items returns the flag and a labelled NEAR item. *(source: `49_I5`; ADR-039)*
- **REQ-X10-13 (MUST)** `stage: S4` When a query's `CodeIntent` names a package the catalogue does not resolve, the package is not substituted, no package filter or boost applies, and the response carries `PACKAGE_UNKNOWN` (or `CATALOGUE_STALE:<ecosystem>` when the watermark is stale) in `extended` only. `compat` responses are unchanged. Unknown names reach a registry check only after ≥ 3 distinct non-ZDR teams named them. *Acceptance:* a GC-6 fixture query naming an absent package: `extended` carries the notice, the `compat` response shape equals a package-free baseline's, and no registry fetch is issued below k = 3. *(source: `70_X10` D12; ADR-078 item 8)* → §X.5.7 DD2 · §X.5.9 I5-FD-7 · §X.5.11
  - *Amended by O6 review (O6-consistency-separation-2, O6-decomposability-5):* `extended`-only is ADR-078 item 8's exception to §I.2's rule (new codes in Search's open sets appear in `compat` unless an ADR keeps a code `extended`-only). "Unchanged" compares the `compat` response with a package-free baseline on the same catalogue watermark, which carries REQ-I5-18's `CATALOGUE_STALE:<ecosystem>` when that applies; the unknown package adds nothing in `compat`. The fixture is the CT-383 row `I5-FX-1` (a GC-6 query naming a package absent from the catalogue).
- **REQ-I5-14 (MUST)** `stage: S4` Packs and QC-09 highlights are extractive: every code line and package name is verbatim from a cited source's units. *Acceptance:* a K1 audit re-renders sampled items from locators; zero mismatches. *(source: `49_I5`; ADR-039)*
- **REQ-I5-01 (MUST)** `stage: S4` `/context` stays omitted (410, per REQ-B1-49). QC-09 behaviour on `/search` with `contents.highlights` is the code-context product, and the client recipe CT-I5-08 [CT-285] is documented with a token-budgeted assembler. *Acceptance:* a 410 test; a recipe doc test that assembles ≤ budget from a fixture response. *(source: `49_I5`)*
  - *Amended by ADR-076 item 8 (Q-45(g); Q-44's parity reading; O5-hybrid-22):* `POST /context` is served deprecated-compatible (`Deprecation: true`) as a façade over the QC-09 recipe and CT-285's assembler, in the shape of `72_X12` F3: request `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` or 50–100,000); response `{requestId, query, response, resultsCount, costDollars: {total, search: {neural}}, searchTime, outputTokens}`. It runs a QC-09 Search on `lite` compute with `contents.highlights`, then `assembleContext` within `tokensNum`; `"dynamic"` stops at the `code@v` pack floor and is capped at 10,000 tokens (PROPOSED). It is priced as one `lite` Search request, and rule (vii) applies to an empty retrieval. If the reference moves `/context` to "Removed", the clone publishes `Sunset` ≥ 90 days out and then answers `410 ENDPOINT_REMOVED` (REQ-B1-30). *Acceptance:* a shape test against the archived example; a budget test (`outputTokens` ≤ `tokensNum`); a zero-result test (`costDollars.total = 0`).
  - *Amended by O6 review (O6-consistency-separation-9; REQ-B1-03 as amended; INV-18):* the shape test validates against `/context`'s pinned `compat` fixture, the reference page as archived at 2026-09-04T10:54:42Z (`72_X12` F3). `/context` is the one operation outside the pinned OpenAPI (S-046); the fixture records the capture's URL, timestamp and sha256 when it is built at S4, as REQ-A8-16 pins the OpenAPI.
  - *Ruled by ADR-080 item 26:* the façade keeps the archived shape and its seven response keys; ADR-076 item 11 (iv) is closed (OQ-471 closes); this requirement's ruled text stands.
- **REQ-I5-02 (MUST)** `stage: S4` `PackageCatalogue@gen` is built from KE `software_package` / `software_release` entities, published as a G5 manifest component, and bound to `R` in every read set. *Acceptance:* a manifest checker; two requests on one read set resolve "latest" identically. *(source: `49_I5`; ADR-039)*
- **REQ-I5-03 (MUST)** `stage: S4` Every catalogue release has a per-ecosystem `order_key` that implements that ecosystem's precedence (SemVer 2.0.0 §11; PEP 440), and pre-releases are excluded from `latest`/`stable` unless a channel is named. *Acceptance:* property tests on precedence fixtures from both specifications. *(source: `49_I5`)*
- **REQ-I5-05 (MUST)** `stage: S4` The alias rules resolve `latest`/`stable` against the catalogue *as of `t_fetch`* and store `alias_name`, the resolved order key and `resolved_at`. A later release never rewrites a stored attribution. *Acceptance:* fixture with a release after fetch; attribution unchanged, match state NEAR/MISMATCH for a new "latest" intent. *(source: `49_I5`)*
- **REQ-I5-06 (MUST)** `stage: S4` H1 emits `CodeIntent` (CT-I5-04 [CT-281]) for QC-09, and package detection requires a corroborating code cue. *Acceptance:* a router fixture set including English-word package names; false-positive rate reported in S-router. *(source: `49_I5`; ADR-039)*
- **REQ-I5-07 (MUST)** `stage: S4` The H4 QC-09 version-match feature takes +2 MATCH, +1 NEAR, 0 UNKNOWN, −2 MISMATCH (scalars tunable by K1), and NEAR is treated as MISMATCH for major-0 packages. *Acceptance:* unit tests on interval fixtures. *(source: `49_I5`; ADR-039)*
  - *Amended by O5 scenario review (O5-hybrid-19; `49_I5` §6.3, CT-I5-04):* the match states are predicates over version intervals. MATCH: the document's interval and the intent's interval intersect. NEAR: same major, major ≥ 1, and the intervals are disjoint. MISMATCH: a different major, or major 0 and disjoint. UNKNOWN: no interval evidence.
- **REQ-I5-09 (MUST)** `stage: S4` `code_examples` records reference H5 unit ranges of one code block plus lead-in units, and carry kind, language, `parse_ok`, symbols, package refs, `norm_hash` and flags. They never split a `code_lines` unit. *Acceptance:* property tests over D1 fixtures; re-render from locators is byte-identical. *(source: `49_I5`)*
- **REQ-I5-10 (MUST)** `stage: S4` Example parsing uses an error-tolerant parser whose grammar versions are in the definition digest. Without a grammar it falls back to lexical tokenisation with `parse_ok` unset. *Acceptance:* a fixture with a syntax error still yields symbols; changing a grammar version changes the key. *(source: `49_I5`)*
- **REQ-I5-11 (MUST)** `stage: S4` H5 reserves up to 8 prefilter windows per document for example-anchored windows on QC-09, within the 24/128 caps. *Acceptance:* a long prose page with one code block yields that block's window among the candidates. *(source: `49_I5`; ADR-039)*
- **REQ-I5-13 (MUST)** `stage: S4` Policy `code@v` implements pass 1 coverage, the sufficiency test, the example fill or documentation fallback, selective omission with `LOW_CONFIDENCE_CONTEXT`, and labelled elision, and emits the item header `pkg@version · source_kind · match state · t_fetch`. *Acceptance:* golden-pack fixtures per branch; header present in every item. *(source: `49_I5`; ADR-039)*
- **REQ-I5-15 (MUST)** `stage: S4` QC-09 `compat` responses validate against the pinned schema. `codeContext{package, version, matchState, sourceKind, evidence}` and package-verification flags appear only in `extended`. *Acceptance:* schema tests in both profiles. *(source: `49_I5`)*
- **REQ-I5-16 (MUST)** `stage: S4` Registry adapters poll change signals, are accepted idempotently by `(ecosystem, serial)`, and emit one `ReleaseEvent` per `(pkg_id, version)`, which C2 turns into `RecrawlRequest`s coalesced per `docs_root`. *Acceptance:* a replay test (duplicate deliveries yield one event); a storm fixture yields bounded requests per host. *(source: `49_I5`)*
- **REQ-I5-19 (MUST)** `stage: S4` D3 dedup treats the `code_facets` version interval as a cluster-splitting key, so identical pages for different versions are both retained. *Acceptance:* a fixture pair of versioned identical pages survives selection. *(source: `49_I5`; ADR-039)*
- **REQ-I5-23 (MUST)** `stage: S4` Repository pages are acquired by crawl under C3 politeness and HD-11 identity, scoped to catalogue-linked and demand-observed repositories. A per-repository licence flag is recorded. *Acceptance:* a crawl audit shows no bulk API ingestion; licence flag present on repository documents. *(source: `49_I5`; ADR-039)*
- **REQ-I5-26 (MAY, C2)** `stage: S6` A demand-scoped dedicated example index is built from `code_examples` when S-QC09's document-level example recall falls below its gate. *Acceptance:* the gate report id is recorded on activation. *(source: `49_I5`; ADR-039)*
  - *Amended by O4 review (O4-decomposability-11):* a triggered REQ. Its S6 ticket is the S-QC09 document-level example-recall measurement and its gate; the dedicated example index is backlog work, built only when the gate report fires.

**Non-functional.**

- **REQ-I5-12 (MUST)** `stage: S4` Example ranking uses the §6.4 [§X.5.7] ensemble on CPU over memoised light scores, with no extra model call at `lite`/`auto` at C1. *Acceptance:* a trace audit shows no added GPU calls for QC-09 `lite`/`auto`; the CPU time of the stage at p99 is ≤ 3 ms. *(source: `49_I5`)*
  - → §X.5.7 DD3 · §X.5.9 I5-FD-5 · §X.5.11 QC-09 stage CPU time p99
- **REQ-I5-17 (SHOULD)** `stage: S4` K2 reports the lane `LR` (registry `t_accept` → docs root `t_act`), with target p50 ≤ 2 h and p99 ≤ 24 h for demand-scoped packages. *Acceptance:* lane histogram present with population and clocks named. *(source: `49_I5`)*
  - *Amended by O4 review (O4-consistency-3):* the lane `LR` is the registered freshness lane `LC1` (package release → docs retrievable; I5; C1; p50 ≤ 2 h, p99 ≤ 24 h, PROPOSED), so that it is one id of §III.5 registry v2 and is not read as `LR1` (signal → refetch). Everywhere else in this Part it is written `LC1`.
  - → §X.5.7 DD1 · §X.5.9 I5-FD-4 · §X.5.11 the `LC1` freshness-lane histogram
- **REQ-I5-18 (MUST)** `stage: S4` The catalogue watermark per ecosystem is checked per request. Past the staleness threshold, packs carry `CATALOGUE_STALE:<ecosystem>` and "latest" items are labelled with the watermark time. *Acceptance:* an adapter-outage drill (FD-1). *(source: `49_I5`)*
  - *Amended by O6 review (O6-consistency-separation-2):* profile clause. On Search, `CATALOGUE_STALE:<ecosystem>` is an open-set notice under §I.2's rule and appears in both profiles, since no ADR keeps it `extended`-only. The deprecated-compatible `/context` shape has no notice field (ADR-076 item 8) and carries none. When the stale ecosystem also meets an unknown package, REQ-X10-13 adds nothing further in `compat`.
  - → §X.5.7 DD1 · §X.5.9 I5-FD-1 · §X.5.11 catalogue watermark age
- **REQ-I5-20 (MUST)** `stage: S4` S-QC09 (CT-I5-07 [CT-284]) runs six sub-slices of ≥ 300 tasks, with the metrics of §6.8 [§X.5.7], the four negative controls and the context-harm metric. Every gated release reports every sub-slice and the worst one. *Acceptance:* the K1 report schema; gate refusal on regression. *(source: `49_I5`)*
  - → §X.5.7 DD4 · §X.5.9 I5-FD-5 · §X.5.11 S-QC09 worst sub-slice
- **REQ-I5-21 (MUST)** `stage: S4` H-PKG is computed deterministically against the catalogue, and no gated release may introduce a pack item whose package name is absent from both the catalogue and the cited source. *Acceptance:* an H-PKG fixture; gate test. *(source: `49_I5`)*
  - → §X.5.7 DD4 · §X.5.9 I5-FD-7 · §X.5.11 H-PKG
- **REQ-I5-22 (MUST)** `stage: S4` Eval tasks for `version_specific` and `migration` are generated from releases after the test model's cutoff, with a knowledge check and a stub-fails sandbox check, and regenerated at least quarterly. *Acceptance:* task metadata records release dates and check outcomes. *(source: `49_I5`)*
  - → §X.5.7 DD4 · §X.5.9 I5-FD-4 · §X.5.11 post-cutoff task freshness
- **REQ-I5-24 (MUST)** `stage: S4` Removal of a document removes its example records from packs, highlights and any example index (including cluster representatives) within RM1. *Acceptance:* the FD-8 drill passes. *(source: `49_I5`; ADR-049)*
  - → §X.5.7 DD4 · §X.5.9 I5-FD-8 · §X.5.11 the K3 leak test
- **REQ-I5-25 (SHOULD)** `stage: S4` CT-I5-09 [CT-286] `package_demand` is aggregated per `(pkg_id, day, region)` with ZDR tenants excluded and no raw query text. *Acceptance:* a privacy audit of the aggregate schema. *(source: `49_I5`)* *Rewritten by ADR-074 item 7*
  - → §X.5.7 DD4 · §X.5.9 I5-FD-10 · §X.5.11 the aggregate privacy audit

### §X.5.3 Back-of-envelope

Worksheet v4 applies the I5 hypotheses A-I5-1…5 (DI-394) and the storage lines (DI-395) as written (ADR-078 item 11; `70_X10` D14; `73_X13`), so the figures below are worksheet lines at price book v2. The populations stay hypothetical (E5) until K1 measures them. Two figures have no line and keep their note citation: the C1 catalogue size and the recrawl and pack arithmetic.

| Quantity | Value · unit · population | Kind | Decision it drives | Source · scenario |
|---|---|---|---|---|
| Code-bearing documents | 2×10⁹ docs (0.5–5×10⁹) · served docs | hypothetical (A-I5-1) | catalogue and facets as derived columns, not a separate corpus | `H:code_docs` (`H:code_doc_share` 0.02) · design point |
| Example records | 10¹⁰ examples (5 per code doc) | hypothetical (A-I5-2) | annotations over H5 units at C1; no dedicated index | `H:code_examples` (`H:examples_per_code_doc`) · design point |
| QC-09 share of executions | 15% of `H:exec_total` and `H:exec_peak` → 669 exec/s mean, 1,673 peak | hypothetical (A-I5-3) | ranking stays on CPU over memoised light scores | `H:qc09_exec_per_s`, `H:qc09_exec_peak` (`H:qc09_share`) · design point |
| Storage | `code_facets` 128 GB and `code_examples` 0.96 TB per region; catalogue 3.04 GB per serving node (A-I5-4 upper bound; ≈ 0.3 GB at C1, `49_I5` §1.2); a C2 example index 20.4 GB RAM per replica | derived (DI-395) | the catalogue fits on every serving node, bound to `R` | `H:code_facets_bytes`, `H:code_examples_bytes`, `H:code_catalogue_bytes_node`, `H:code_example_index_ram` · design point |
| Heavy example rerank (rejected alternative) | 19.5 GPU-ms per execution; 32.5 GPUs busy at QC-09 peak; 57 GPUs provisioned by the E3 D4 sub-pool rule, both regions | derived (worksheet read-GPU units) | rejected at C1; a CPU ensemble at ≤ 3 ms | `H:qc09_heavy_rerank_gpu_ms`, `H:qc09_heavy_rerank_gpus_busy_peak`, `H:qc09_heavy_rerank_gpus_provisioned` · design point |
| Release-triggered recrawl | ≤ 2×10⁶ fetches/day · fetches | derived | a bounded freshness lane `LC1`, not a recrawl of the web | `49_I5` §1.3 |
| Pack size | ≈ 14,300 tokens naive vs a median ≤ 1,000 target · tokens per pack | derived | selective omission and labelled elision in `code@1` | `49_I5` §1.3 |

### §X.5.4 Interfaces / API

**Core entities.**
- `PackageCatalogue@gen` (CT-280): packages, releases with a per-ecosystem `order_key`, dist tags and a per-ecosystem watermark; a published release component bound to `R`.
- `CodeFacets` (CT-278): per `content_key`, the package reference and a version `interval | alias | unknown` with its evidence rule, clock and conflicts.
- `ExampleUnits` (CT-279): example records over H5 unit ranges.
- `CodeIntent` (CT-281, a facet of H1's classification): packages, version spec, policy `best_effort | strict`, symbols.

**Produced.** CT-278, CT-279 and CT-280 (definitions by I5, execution by E2 and G5); CT-282 policy `code@v` (values of CT-242's `policy@v`, executed by H5); CT-283 `ReleaseEvent` → `RecrawlRequest` (into C2's CT-086); CT-284 S-QC09 suite (to K1); CT-285 the code-context recipe and SDK helper (`assembleContext(results, {tokenBudget, tokenizer})`). CT-286 `package_demand` is aggregated by H1/H5 to I5's definition.

**Consumed.** H1 routing (§IX.1), H4 features (§IX.4), H5 units and packs (§IX.5), D3 dedup (§V.3), G5 publication of the catalogue component (§VIII.5), C2 scheduling (§IV.2), the KE's vendor-like ingest of registry metadata (§VII.2), K1 (§XII.1). The wire is §I.6.8; compat stays exact and `codeContext` is `extended` only.

### §X.5.5 Data model

- **`PackageCatalogue@gen`**: `package {pkg_id, ecosystem, norm_name, aliases, docs_roots, repo_url?, demand_rank}`; `release {pkg_id, order_key u64, version_str, t_release, prerelease, yanked, major_zero}`; `dist_tag`; `watermark {ecosystem, last_serial | modified, t_accept}` (a named clock, INV-7). Built from KE `software_package` / `software_release` entities.
- **`code_facets`** per `content_key`, keyed `H(def@v, content_key, catalogue_cut)`: document-level package reference and version (with `alias_name`, the resolved key and `resolved_at = t_fetch`), `evidence_rule` R1…R7, conflicts, source kind; section-level versions for changelogs and multi-version pages. The catalogue cut in the key makes the derivation replayable (INV-2); a later release never rewrites an attribution.
- **`code_examples`** per `content_key`: `{ex_id, block_id, u_from, u_to, ctx_u_from, kind, lang, parse_ok, symbols[], pkg_refs[], norm_hash, cluster_id?, tokens, flags}`; ranges over `code_lines` units, never splitting one.
- **`package_demand`** per `(pkg_id, day, region)`, with ZDR tenants excluded and no query text.
- **Physical layout.** Facets and examples are derived columns in the shared dataflow (§VI.2); the catalogue is a ≈ 3 GB per-node component; a C2 example index, if gated in, is ≈ 20 GB RAM per replica.

### §X.5.6 High-level design

**Data flow.**
1. **Write (registry):** registry adapters poll change signals → idempotent `(ecosystem, serial)` → KE package and release entities (vendor-like source) → `PackageCatalogue@gen` published by G5 and bound to `R`. One `ReleaseEvent` per `(pkg_id, version)` → C2 `RecrawlRequest`s coalesced per `docs_root`.
2. **Write (pages):** crawled docs and repository pages → D1 units → `code_facets` (rules R1…R7 in order, alias at `t_fetch`) and `code_examples` (error-tolerant parse) as derived columns; D3 treats the version interval as a cluster-splitting key.
3. **Read:** H1 classifies QC-09 and emits `CodeIntent` (a package needs a corroborating code cue) → retrieval as usual → H4 adds the version-match feature (+2 / +1 / 0 / −2) → H5 reserves up to 8 example-anchored prefilter windows and ranks examples with a CPU ensemble → policy `code@v` builds the pack: coverage per symbol → sufficiency → example fill or documentation fallback → selective omission with `LOW_CONFIDENCE_CONTEXT` → labelled elision; every item headed `pkg@version · source_kind · match state · t_fetch`.
4. **Client:** the agent assembles highlights into context with the recipe's token-budgeted assembler.

```
 registries ─▶ adapters (idempotent serial) ─▶ KE package/release ─▶ PackageCatalogue@gen (G5, bound to R)
       └─▶ ReleaseEvent ─▶ C2 RecrawlRequest (coalesced per docs_root) ─▶ polite crawl
 pages ─▶ D1 units ─▶ code_facets (R1…R7, alias @ t_fetch, catalogue cut) · code_examples (parse)
 query ─▶ H1 QC-09 + CodeIntent ─▶ retrieval ─▶ H4 version feature (+2/+1/0/−2, never a filter)
       ─▶ H5 example windows + CPU ensemble ─▶ code@v pack (coverage ▸ sufficiency ▸ fill │ fallback ▸ omit ▸ elide)
       ─▶ /search highlights (compat exact; codeContext in extended) ─▶ client recipe assembler
```

```mermaid
flowchart TD
  RG[Registry adapters] --> KE[KE package and release entities]
  KE --> PC[PackageCatalogue published, bound to R]
  RG --> RE[ReleaseEvent]
  RE --> C2[C2 RecrawlRequest coalesced per docs root]
  PG[Crawled docs and repo pages] --> CF[code_facets and code_examples]
  Q[Search query] --> H1[H1 QC-09 and CodeIntent]
  H1 --> H4[H4 version-match feature]
  PC --> H4
  CF --> H4
  H4 --> H5[H5 example windows and CPU ensemble]
  H5 --> PK[code policy pack]
  PK --> OUT[Search highlights and recipe]
```

### §X.5.7 Deep dives

**DD1 — Version attribution as ordered evidence over intervals.** Discharges REQ-I5-17, REQ-I5-18. Invariants: INV-144 (every attribution carries rule, clock and catalogue cut; `unknown` is never coerced), INV-7.
- Rules apply in order, from a versioned URL segment (R1) to third-party text with a temporal bound (R7); the first that fires wins and conflicts are recorded. `latest`/`stable` resolve against the catalogue as of `t_fetch`, and the cut is in the artifact key.
- Freshness has two clocks: the catalogue watermark per ecosystem, checked on every request (`CATALOGUE_STALE:<ecosystem>` past threshold), and the freshness lane `LC1` (`49_I5`'s `LR`) from registry `t_accept` to docs-root `t_act` (target p50 ≤ 2 h, p99 ≤ 24 h, PROPOSED).
- **Chose** deterministic rules over intervals. **Switch when** never to an LLM labelling every page's version: non-deterministic, unauditable and GPU-expensive at 10⁹ pages.

**DD2 — Version as a ranking feature and a label, never an inferred filter.** Discharges the precision side of REQ-I5-08 and REQ-I5-07. Invariants: INV-21 (baseline generators kept), INV-8.
- Unknown-version official documentation is often the only source; an inferred filter drops it silently. The match feature ranks, and the header labels. At C1 Search has no request field for version: `strict` is an internal tool argument for I1 and I2 callers, excludes only known MISMATCH items, and discloses every exclusion (`VERSION_UNMATCHED` plus a labelled best NEAR item) (ADR-039 item 1). An `extended` request hint is a C2 candidate.
- **A package the catalogue does not know** (REQ-X10-13; ADR-078 item 8; `70_X10` D12; O5-hybrid-20). When H1's `CodeIntent` (CT-281) names a package that does not resolve in the catalogue (CT-280) under its name normaliser and aliases:
  1. the query is not corrected to a near name (INV-8);
  2. no package filter or boost applies: the package-match feature is neutral for every candidate, so documents that contain the name verbatim (internal packages, packages newer than the catalogue, discussions of a hallucinated name) still rank lexically;
  3. `extended` carries a `PACKAGE_UNKNOWN` notice with `details{name, ecosystem?, catalogue_watermark}`, or `CATALOGUE_STALE:<ecosystem>` instead when that ecosystem's watermark is past its staleness threshold (REQ-I5-18). `compat` Search and the deprecated-compatible `/context` emit nothing new, because ADR-078 item 8 keeps these codes `extended`-only, the exception §I.2's rule allows (new codes in Search's open sets otherwise appear in `compat`; O6-consistency-separation-2);
  4. `strict` excludes nothing (no item is a known MISMATCH) and carries the same notice;
  5. unknown names are aggregated into CT-286 `package_demand` as `unknown_name` rows (region-scoped, ZDR excluded, no query text), and a name reaches a registry-metadata fetch (CT-283 → CT-086) only after ≥ 3 distinct non-ZDR teams have named it, the k of `15_C1` D7's demand gate.

  No close-match suggestions are offered at C1: a suggestion could steer an agent to a typosquatted name that is in the catalogue (I5-FD-7's class). Names that a registry later admits (a squatter registering a commonly hallucinated name) are open (OQ-X10-3).
- **Chose** feature plus label. **Switch when** the caller passes a lockfile-grade version (strict mode).

**DD3 — `code@1` on CPU.** Discharges REQ-I5-12. Invariant: INV-143 (every code line and package name in a pack or highlight is verbatim from a cited source).
- Example ranking is a CPU ensemble over H5's memoised light scores (≤ 3 ms p99, 0 extra GPU-ms at C1); a heavy rerank would cost ≈ 33 GPUs. Packs are extractive; packages not in the catalogue or the cited source are flagged `UNVERIFIED_PACKAGE`, never boosted.
- **Chose** selective omission over always filling the budget, because packs can hurt high-frequency APIs. **Switch when** S-QC09's document-level example recall falls below its gate: then the demand-scoped C2 example index is built.

**DD4 — Hallucination-aware evaluation and removal.** Discharges REQ-I5-20, REQ-I5-21, REQ-I5-22, REQ-I5-24, REQ-I5-25. Invariants: INV-145 (removing a document removes its examples everywhere, including cluster representatives, within RM1), INV-4.
- Deterministic checks first (H-PKG against the catalogue), then discriminative groundedness, execution on post-cutoff tasks, four negative controls and a context-harm metric on paired runs. Six sub-slices of ≥ 300 tasks give about ±5.7 points at 95%.
- Removal of a representative's document hides it through the deny bitmap at query time; the next build re-elects a live cluster member; hydration re-checks deny.
- **Chose** groundedness over correctness as the primary signal, because memorisation masks correctness. **Switch when** never to gating on correctness alone.

### §X.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| A query class over Search plus a recipe; `/context` as a deprecated-compatible façade (chosen) | matches the documented lifecycle (deprecated, available) | — | ADR-039, ADR-076 |
| A dedicated code-context endpoint | the documented surface deprecated it | never at C1 | — |
| Inferred version filter | silently drops unknown-version official docs | strict caller signal only | ADR-039 item 1 |
| Heavy model rerank of examples | ≈ +33 GPUs, ≈ $266k/month (price book v2) | a K1 gain justifies it | — |
| Index repository source files at C1 | licence risk; `none_detected` repositories get only the public-page excerpt posture | C2, under an operator or K3 licence ruling | ADR-039 item 2 |
| Dedicated example index at C1 | ≈ 20 GB RAM per replica is not the blocker; recall is unproven | S-QC09 example recall below gate (C2) | ADR-039 item 3 |
| Regex or n-gram code index | exact-substring queries have not failed | they fail on S-QC09 | — |
| Repository acquisition by bulk API | politeness and identity rules | never; crawl under C3 and HD-11 | — |

### §X.5.9 Failure modes & drills

| Fault | Detection (§X.5.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Registry adapter outage; watermark ages | watermark age per ecosystem; `CATALOGUE_STALE` rate | packs flag staleness; "latest" labelled with the watermark time; idempotent replay from the last serial | INV-7, INV-8, INV-16 | I5-FD-1 |
| A docs site changes its version URL scheme | per-host version correctness; R1-vs-R5 conflicts | per-host rule override; CPU backfill; shadow diff | INV-2, INV-144 | I5-FD-2 |
| Extractor regression mangles code | `parse_ok` rate per host; D1 code-recall gate | fix and backfill; examples re-derive | INV-2 | I5-FD-3 |
| New major release; old-major context served | `LC1` p99 breach; wrong-version exposure | priority recrawl; NEAR/MISMATCH labels; demand boost | INV-7 | I5-FD-4 |
| Context harm on high-frequency APIs | paired-run harm metric | raise the omission floor; the K1 gate blocks | INV-8 | I5-FD-5 |
| Release storm from a monorepo | `RecrawlRequest` rate per docs host | coalesce per `docs_root`; per-host budget; dedupe events | INV-16 | I5-FD-6 |
| Typosquatted or hallucinated package in an example | H-PKG; `UNVERIFIED_PACKAGE` flags | annotate, never boost; K3 suppression for confirmed malicious pages | INV-143, INV-4 | I5-FD-7 |
| Removal of a cluster representative's document | deny epoch advance | deny bitmap at query; re-election at build; hydration re-check | INV-145, INV-4 | I5-FD-8 |
| Prompt injection in a README | K1 injection fixtures | delimiters; hidden text yields no units; D3 spam demotion | INV-4, INV-5 | I5-FD-9 |
| Package-name false positive ("click") | router regret on QC-09; boost-without-hit rate | tighter corroboration rule; baseline generators kept | INV-21 | I5-FD-10 |

### §X.5.10 Evolution

- **v0 (S4 scope on one host).** A catalogue of about 10³ packages from public registry metadata; rules R1, R3, R6; example records; `code@1`; S-QC09 with ≈ 300 tasks per sub-slice and all four controls; H-PKG deterministic; a daily poll instead of release triggers.
- **C1 (S4).** A demand-scoped slice (≈ 10⁶ packages); R1…R7; release-triggered recrawl with the `LC1` freshness lane; repository docs, examples, releases and issues; `extended` `codeContext`; `UNVERIFIED_PACKAGE`.
- **C2 (S6).** A demand-scoped example index if the gate requires it; repository source with AST chunking (licence-gated); per-release symbol tables; an optional code-capable embedding space for the slice.
- **Design point.** The same contracts; ecosystems added as source mappings; catalogue ≤ 3 GB per node.
- **Deliberately not built:** per-ecosystem special services (every ecosystem is data); model training (HD-9); a regex or n-gram engine unless exact-substring queries fail.

### §X.5.11 Observability & evaluation

- **Metrics.** Catalogue watermark age per ecosystem; `CATALOGUE_STALE` and `VERSION_UNMATCHED` rates; per-host version correctness and rule-conflict rates; `parse_ok` per host; `RecrawlRequest` rate per docs host; QC-09 stage CPU time p99 (≤ 3 ms); boost-without-hit and router regret on QC-09; H-PKG; the K3 leak test for example removal; the `package_demand` privacy audit; the `PACKAGE_UNKNOWN` rate per ecosystem and `unknown_name` gate crossings (REQ-X10-13).
- **SLIs.** The `LC1` freshness lane (registry `t_accept` → docs-root `t_act`), reported by K2 with population and clocks named (§III.5, §XII.2); removal within RM1 (§III.10).
- **Evaluation.** S-QC09 (CT-284): six sub-slices, the worst reported on every gated release, controls and context harm (§XII.1).
- **K1 gate classes.** P for `code@v`, the feature scalars and the router's corroboration rule; X for the `code_facets` and `code_examples` definitions (ADR-065).

### §X.5.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome (hooks as defined in §X.5.2) | Test level (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-I5-01, -15 | S4 | `/context` shape test against the pinned archived-page fixture (REQ-B1-03 as amended), budget test (`outputTokens` ≤ `tokensNum`) and zero-result test (ADR-076 item 8); recipe doc test; schema tests in both profiles → assembled ≤ budget; compat validates | L2 | deterministic |
| REQ-X10-13 | S4 | GC-6 fixture `I5-FX-1` naming an absent package → `PACKAGE_UNKNOWN` in `extended`; `compat` shape equal to a package-free baseline; no registry fetch below k = 3 | L2 | deterministic |
| REQ-I5-02, -03, -05 | S4 | manifest checker; precedence property tests; release-after-fetch fixture → identical "latest" per read set; precedence holds; attribution unchanged | L1 | deterministic |
| REQ-I5-04, -09, -10, -19 | S4 | rule fixtures; property tests; syntax-error fixture; versioned identical pages → replay byte-identity; byte-identical re-render; symbols kept; both retained | L1 | deterministic |
| REQ-I5-06, -07, -08, -11, -13 | S4 | router fixtures; interval fixtures; strict fixture; long prose page; golden packs → false-positive rate reported; feature values; flag plus labelled NEAR item; block window present; header in every item | L1 / L4 | deterministic |
| REQ-I5-12 | S4 | trace audit at QC-09 `lite`/`auto` → no added GPU calls; stage CPU p99 ≤ 3 ms | L4 | deterministic |
| REQ-I5-14, -20, -21, -22 | S4 | K1 re-render audit; S-QC09 report; H-PKG fixture; task metadata → zero mismatches; gate refuses regressions; release dates recorded | L6 | agentic |
| REQ-I5-16, -17, -18 | S4 | duplicate deliveries; storm fixture; lane histogram; adapter-outage drill I5-FD-1 → one event; bounded requests per host; histogram present; staleness flagged | L3 / L7 | deterministic |
| REQ-I5-23, -25 | S4 | crawl audit; aggregate privacy audit → no bulk API ingestion, licence flags present; no raw query text | L4 | deterministic |
| REQ-I5-24 | S4 | drill I5-FD-8 → no removed example text served within RM1 | L7 | deterministic |
| REQ-I5-26 | S6 | activation → the gate report id recorded | L6 | agentic |

- **Part XIII walks exercising this section.** None: no walk drives a code query (`59_X2` serving-runtime cluster notes INV-143 is not exercised by the walks).
- **Hardening hook.** See §XV.3, row I5 (`70_X10` D11; ADR-078 item 7; REQ-X10-12). *Day one:* CT-280 `PackageCatalogue@gen` as a release component bound to `R`; CT-278 `code_facets` keyed `H(def@v, content_key, catalogue_cut)`; CT-281 `CodeIntent`; H-PKG checks. *Configured off at v0:* release-triggered recrawl (CT-283 → CT-086; v0 polls daily) and `LC1`; rules R2, R4, R5 and R7 (v0 runs R1, R3, R6); the C2 example index. *Simulation (N ≥ 2):* two serving nodes load the catalogue components of two consecutive releases; a request bound to `R` reads exactly `R`'s catalogue cut on either node; a facet replay at the same cut is byte-identical (INV-2), and a later release never rewrites an attribution; a registry-adapter outage ages the watermark to `CATALOGUE_STALE` (I5-FD-1). *Cashed in:* S4, S6, S8.

### §X.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-092, 2025-09-25): hybrid search over a large web index, examples extracted and reranked with an ensemble, a few hundred tokens, full docs otherwise, and a dedicated example index.
> - **DOCUMENTED** (S-677, retrieved 2026-11-30): `/context` deprecated; use Search with highlights and assemble results into context. Still listed as deprecated, not removed (re-checked 2026-11-30T21:23Z, `72_X12` F1).
> - **DISCLOSED** (S-095, 2026-03-23): dedicated fresh ingestion; groundedness over correctness.
