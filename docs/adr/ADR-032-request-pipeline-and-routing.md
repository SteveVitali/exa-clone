# ADR-032: Request pipeline and routing (HLD v1 §8 → v2): hop order, an advisory `recommendedTier`, deep-loop placement, additive tier hints, one definition of "fresh", recency as a prior, Answer alias stage sets and the router-release handle

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H1-01, REQ-H1-02, REQ-H1-03, REQ-H1-04, REQ-H1-06, REQ-H1-08, REQ-H1-10, REQ-H1-12, REQ-H1-13, REQ-H1-19, REQ-H2-03, REQ-H2-24, REQ-H3-18, REQ-H4-01, REQ-B4-02, REQ-B4-04, REQ-B4-05, REQ-B4-08; items Y8-X2, Y8-X1, Y9-X8, Y7-X13, Y8-X9, Y8-X10, CF-136, Y9-X10, OQ-238
- **Spec:** Part III (architecture overview: paths R1–R9, contracts map; HLD v2 §4.1, §4.3, §8); Part IX (H1 query understanding and routing, H2 request runtime); Part X (Answer alias profiles)

## Context

HLD v1 (`docs/synthesis/Y2_contracts-and-hld-v1.md`, frozen by Q-38) was drawn before the H and I notes. Five of them changed the read path while being written in parallel, and the Y7, Y8 and Y9 syntheses each registered the contradictions.

- **Hop order (Y8-X2).** HLD v1 §4.3 runs R2 "gateway → H1 classification" before R3 "H1 → H2 binds the read set". `40_H1` D1–D2 and `41_H2` §5.1 run S0 normalise → result cache → bind → classify. Binding must precede classification because the router's configuration (`RouterRelease`, CT-218) is part of the read set's model component `M`. The cache lookup must precede both, so that a hit costs no model work (REQ-H1-04).
- **Tier escalation (Y8-X1).** HLD v1 §8 lets a class "escalate the tier", and its routing table has a "Tier → escalation" column. `40_H1` D8 and REQ-H1-12 forbid any cross-tier change. A silent move from `auto` to a deep loop changes latency by 4–10× and the price class without consent, which INV-8 forbids.
- **Deep-loop placement (Y9-X8).** HLD v1 §4.1 draws "deep-lite / deep loops" inside I2's box. The loops are H2's `Expand` operator, driven by H4's loop policy (`41_H2` §5.4, REQ-H2-24; `43_H4` D11, CT-235). `47_I2` §0.1 and D7 exclude them from I2, and `46_I1` D7 calls them for the `pro` and `research` aliases.
- **Tier-routing hints (Y7-X13).** `35_G1` §6.7 says a T2-only literal "sends lite straight to T2". `39_G5` §6.5 sends it to all three tiers in parallel.
- **"Fresh" defined twice (Y8-X9).** HLD v1 §8's baseline is "lexical + dense over the web index + fresh-lane segments". `40_H1` §4.2 has a generator kind `fresh`, and its `ENCODER_DOWN` plan is "lexical + alias + fresh". `42_H3` D9 makes the "fresh window" a soft-prior filter-variant list for QC-07 and time facets. `39_G5` D2 puts the fresh lane inside each release as per-shard L0 segments, with no separate real-time fleet.
- **Recency (Y8-X10).** `12_B4` treats a publication window as a hard filter. `40_H1` D5 and D6 make an inferred window a soft prior and only an explicit date parameter a hard filter.
- **Answer's ranking stages (CF-136, alias Y9-X10).** REQ-H4-01 lists Answer under the `auto` cascade only, with no LLM ranking. `46_I1` D7 routes `fast` → `lite`, `pro` → deep-lite and `research` → deep, and the deep tiers include `LlmSelect`.
- **Router-release handle (OQ-238).** `40_H1` D1 needs the web release manifest to name the router release, and the activation report (CT-075) to echo it. Otherwise the read set needs a seventh field (D1 option b). `39_G5`'s manifest has `models` and `components[c]` slots but does not name the router. ADR-016 (published alongside this ADR) lets one release carry two bindable model sets during an embedding cutover, so `M` is no longer implied by `R` alone.

## Decision

1. **Hop order: S0 → cache → bind → classify → plan.** HLD v2 §4.3 replaces R1–R3 with the following rows. R4–R9 keep their numbers, with the amendments of ADR-035, ADR-036 and ADR-037.

   | Hop | From → to | Contract | What crosses, and the guarantee |
   |---|---|---|---|
   | R1 | client → gateway (J1) → H2 `admit()` | CT-027…CT-030; CT-226 | request id and ingress time; tenant bucket and queue ≤ `max_queue_ms`; execution-unit admission (503 before any work); region and compliance profile (INV-10) |
   | R2 | gateway → H1 S0 → H2 result cache | CT-316 `FilterSpec`; the cache key of ADR-033 | S0 is deterministic, model-free and **release-independent**: Unicode NFKC, whitespace, quote style and operator parse, with case and tokens preserved. It emits the normalised text and `FilterSpec`. The cache key evaluates `(R, M)` by the binding rule (ADR-034, ADR-016). A hit is filtered against the current deny set and responds (R9) with no H1 model work and no encoder span (REQ-H1-04). A miss joins an in-flight execution or creates one |
   | R3a | H2 bind | CT-065, CT-327 | the read set `{region, R, K_R, E_min, M}` by ADR-034's rule, using the same `(R, M)` that keyed the lookup. `M` comes from the region's cohort pointer during a cutover (ADR-016). `R`'s manifest names the router release (item 8). The token is minted |
   | R3b | H1 classify + route | CT-061, CT-218 | S1 explicit parameters → S2 detectors → S3 query embeddings (one per vector model in `M`; the only model call on `lite`/`auto`, REQ-B4-05) → S4 LLM interpretation on deep tiers only. Release-versioned projections (the boilerplate registry behind `lexicalText`) are computed here, after binding. CT-061 is produced after binding |
   | R3c | H1 → H2 plan | CT-062 → CT-223 | the `PlanTemplate` from the policy in the bound `RouterRelease`. H2 type-checks it, instantiates the DAG and starts the baseline generators speculatively. Hard filters are copied verbatim from the request (INV-109) |

2. **The tier is fixed by `type`; `recommendedTier` is advisory.** `type` (with `11_B1` §4.1's aliases) fixes the capability profile, compute profile, deadline and bill. The router never escalates to a deep loop or demotes from one. Inside a tier it may choose a plan variant (generators, fusion weights, rerank depth within the tier deadline). `QueryClassification.recommendedTier` (CT-061) is advisory. At C0 it is internal, for agentic callers (I2, I4), which choose a tier per tool call. A synchronous mismatch that changes what the caller may conclude is disclosed: an enumeration (QC-06) on synchronous Search gets `RESULTS_NOT_EXHAUSTIVE` naming Websets and Agent (INV-22); near-me without coordinates gets `LOCATION_UNRESOLVED` (CT-063). HLD v2 §8 renames the routing table's "Tier → escalation" column to "Requested tier → `recommendedTier` (advisory)". The routing-rules sentence becomes: *a class may add generators, reweight fusion, change rerank depth within the tier's deadline, or attach verification on deep tiers; it never changes the tier and never drops a hard constraint.*
3. **The deep loops belong to serving.** Deep-lite and deep are H2 `Expand` instances driven by H4's loop policy (CT-235), under one read set (REQ-H2-24) and the pool-then-rerank profile (ADR-036). HLD v2 §4.1 moves the label "deep-lite / deep loops" from the I2 box to the H2/H4 lines of the serving box. I2 and I1 call those tiers as tools.
4. **Tier hints only add.** A tier-routing signal (the T2-only presence filter and per-tier document frequencies in CT-330 / CT-329) can add a tier to a plan and never removes one (INV-20, INV-21). `auto` and every deeper tier query T0, T1 and T2 in parallel. `lite` queries T0 and T1. It adds T2 **in parallel from the start** when the presence filter reports a rare literal as T2-only (`39_G5` §6.5), or adds it later as the `UNDERFILL` contingency (`40_H1` D9). `35_G1` §6.7's "sends lite straight to T2" reads as "adds T2 to lite's T0 + T1 scatter".
5. **One definition of "fresh".** *Fresh-lane segments* are the per-shard L0 segments of the bound release `R` (`39_G5` D2). Every base generator's views include them, so they are not a generator. The baseline of every plan is **lexical + dense over `R`** across the tiers the tier policy names. The CT-062 generator kind `fresh` is renamed **`fresh_window`**. It is an optional filter-variant heap in the same shard RPC (`42_H3` D9, REQ-H3-18), added by a time facet or by QC-07, weighted in fusion and never part of the baseline. The `ENCODER_DOWN` plan is lexical + entity alias, plus the lexical `fresh_window` heap when the plan had a time facet. New documents stay retrievable lexically, because a T0 vector update may lag up to `t0_update_vector_cap_s` (1,800 s, `39_G5` D3). HLD v2 §8's baseline sentence reads "lexical + dense over the bound release, whose views include its fresh-lane L0 segments".
6. **Recency is a prior.** Only explicit `startPublishedDate`/`endPublishedDate` are hard filters, on the publication clock. An inferred temporal phrase resolves to a soft publication-clock prior (`40_H1` D6). The prior enters fusion as a `fresh_window` list and enters H4 as the bounded freshness feature (`43_H4` D5; INV-119). `maxAgeHours` and `snapshotAsOf` are never inferred. The recency rule reads (the coordinator folds it): *an explicit publication-date filter is hard; an inferred window is a soft publication-clock prior; "newest" is a ranking prior plus the fresh window; "fresh copy" is `maxAgeHours` on the fetch clock; always name the clock.*
7. **Answer's stage set follows its alias's tier.** REQ-H4-01 is amended to: *the stage set per tier is `lite` = light; `auto` = light → heavy → blend; deep-lite and deep = light per sub-search → pooled heavy → `LlmSelect`. A surface uses the stage set of the tier it runs: Answer `fast` → `lite`, `standard` → `auto`, `pro` → deep-lite, `research` → deep (`46_I1` D7). Job tool calls use their requested tier. No LLM call participates in ranking on `lite` or `auto`, whichever surface invokes them.* CF-136 and Y9-X10 close on this text.
8. **The router release is a manifest handle.**
   - The web release manifest (CT-066) names one `router_release_id` per release, beside its bindable model set(s) (CT-144; ADR-016 allows up to two during a cutover).
   - The read set therefore covers the router through `R`, and gains no field. Its exemplar sets are per encoder model (`40_H1` §4.4), so the bound `M` selects which set the kNN uses.
   - Activation reports (CT-075) echo the handle. K2 alarms on a skew of more than one release between regions (`40_H1` D11).
   - A router-only change is a data release at the normal Δ (`40_H1` D1 option c).
   - ADR-018 decides how exemplars and `FusionPolicy` are keyed per encoder space during a migration.

## Consequences

- **Good.**
  - A cache hit costs no GPU, and the plan is a pure function of a request bound to one read set (INV-107, INV-11).
  - The tier stays a price and latency contract that agents can budget against (INV-8).
  - "Baseline", "fresh lane" and "fresh window" each mean one thing on the wire, in CT-062 and in H3's per-class table.
  - The deep loops have one owner, and HLD v2's boxes match the notes.
- **Bad.**
  - S0 cannot use any release-versioned normaliser. A boilerplate preface therefore lands in the cache key's text, so two requests that differ only in a registered preface are two cache entries. That cost is small at a ≈ 5% hit rate (ADR-033).
  - A misrouted query gets a weaker in-tier plan rather than an automatic upgrade. The S-router regret gate measures that cost (`40_H1` D10).
- **Text amended (no note is edited; the coordinator folds):** HLD v1 §4.1 (loop label), §4.3 R1–R3, §8 (column name, routing-rules sentence, baseline sentence); CT-061 (produced after binding; `recommendedTier` advisory); CT-062 (`fresh` → `fresh_window`); CT-066 (`router_release_id`); REQ-H4-01; `35_G1` §6.7 wording.
- **Hand-offs.** ADR-018 owns space-keyed `RouterRelease` contents. ADR-064 owns consent for randomised plan choice (OQ-239). ADR-033 owns the cache key and ADR-034 the binding rule that R2 and R3a use.

## Alternatives considered

- **Classify before binding (HLD v1 as drawn).** Rejected: the router's own configuration is versioned in `M`. Classifying first would either read an unbound router release, which breaks INV-11, or need a second read-set field.
- **Cache after classification.** Rejected: it spends the query embedding on every hit for no quality gain (`40_H1` D2 option b).
- **Let `auto` escalate to a deep loop for hard classes.** Rejected: a silent 4–10× latency and price change (INV-8) that breaks the caller's own budgets (`40_H1` D8 option a).
- **Expose `recommendedTier` on the wire now.** Deferred. It is not in Exa's contract and is an additive `extended` field that can come later. The two disclosure notices cover the cases where the synchronous answer is materially incomplete.
- **`fresh` as a separate baseline generator.** Rejected: the fresh lane is already inside every release (`39_G5` D2), so a separate generator would double-count L0 documents and add an RPC for no recall.
- **A seventh read-set field for the router (`40_H1` D1 option b).** Rejected: it adds a second publication protocol for one small artifact.

## Revisit trigger

- K1's S-router regret slice shows a class whose in-tier plans lose more than the gate allows against a deeper tier. Then an explicit, opt-in `autoEscalate` request field is considered; escalation stays opt-in and never silent.
- A client asks for `recommendedTier` on the wire.
- G5 moves the fresh lane out of the release, for example into a separate fresh component with different ranking. Item 5 is then re-opened.
- A router-only change ever needs to ship faster than Δ.
