# ADR-036: Rerank ↔ highlight geometry and scorer roles: pair and window geometry, one K1 language gate for `light_ml` in both roles, the deep sub-search profile and window over-fetch

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H4-01, REQ-H4-03, REQ-H4-15, REQ-H4-16, REQ-H4-18, REQ-H4-19, REQ-H5-07, REQ-H5-13, REQ-H5-20, REQ-H5-26, REQ-H3-12, REQ-H2-24, REQ-K1-03 (every slice and the worst slice, applied per language sub-slice); DI-332, DI-337, DI-339, DI-347, DI-349, DI-350; items Y8-X3, Y8-X5, OQ-362, CF-131, OQ-251, OQ-255, Y8-X12
- **Spec:** Part IX (H4 cascade and deep loop; H5 windows and highlight scorer); Part VI (E3 model roles, via ADR-019); Part XII (K1 language gate); Part II (worksheet light, heavy and content-read lines, via ADR-054)

## Context

- **Pair and window geometry (Y8-X3).** H4 and H5 share the light cross-encoder and a request memo, but they describe the pair differently.
  - **H4** (`43_H4` D3, CT-234, §6.2): the light pair is query + title + host/path + **one 256-token window**, and "both models see 256 tokens per pair". T0 windows come from `best_slot`, i.e. G2's 448-token passages. `RankedList` names a window `{passage_id, char_span}` (CT-233). Light logits are quantised to 1/64 (D9).
  - **H5** (`44_H5` D3, §6.2): a pair is **256 positions including** the query (≤ 48) and the header (≤ 32), leaving ≤ 176 text tokens. H5 asks H4 to choose its window through the `rr-light` profile and return window ids (DI-350), snaps G2's T0 windows to units (DI-349), and memoises window scores at 1/256 to share with H4 (REQ-H5-07).
  - H5's memo reuse, and H4's "+0 cost of handing the window to H5", hold only if both use the same window, model and query.
- **Scorer languages (Y8-X5, OQ-362).** `43_H4` D2 binds a multilingual light role (`light_ml`), routed by the **query's** language. `44_H5` D2 and D11 score highlights with the English-only light model and fall back to lexical highlights for **documents** in other languages "until a multilingual scorer passes K1". `52_K1` OQ-K1-4 proposes one gate covering both, keyed on the query language for rerank and the document language for highlights.
- **Deep sub-search profile (CF-131, alias OQ-251).** `41_H2` §5.4, REQ-H2-24 and `13_B2`'s sizing run each deep iteration as a full `auto` cascade. `43_H4` D11 runs pool-then-rerank: retrieval and light rerank per sub-search, then one pooled heavy pass per round against the original request, then `LlmSelect`. Per `43_H4` §1.3, that lowers deep GPU-ms per request from 264.5 to 162.4, heavy pairs from all surfaces by 17%, and the heavy sub-pool from ≈ 171 to ≈ 141 in the primary region (≈ −$175k/month at v1's $6.88; ≈ −$282k at price book v2's $11.06, ADR-075).
- **Window over-fetch (Y8-X12).**
  - `42_H3` D4 sets W = 1.1 × light depth, so 55 content reads on `auto` against `41_H2`'s "× 50" and B2's `content_reads_per_s`.
  - `43_H4` D7 grows light depth to ⌈1.1·`numResults`⌉, i.e. 110 reads at 100 results.
  - The two formulas compound if they are read literally.
- **Exa's reranking post (OQ-255)** is INACCESSIBLE: the URL redirects (`43_H4` F4, open question 8).

## Decision

1. **One pair geometry for the light role, in both consumers.** A light pair is **256 positions** in total:
   - query ≤ 48;
   - header ≤ 32: title, then host/path, then the nearest heading path, truncated in that order;
   - window text ≤ 176 tokens.

   `tokens_light_pair` = 256 means positions, not document tokens. B2 and E3 already size 256 per pair, so the light GPU-ms per pair is unchanged. What changes is H4's description: the window carries 176 text tokens, not 256.

   The heavy pair uses **the same window and header**, plus H4's shared per-execution prefix (system prompt + class instruction + `objective` ≤ 128 tokens + query), computed once through E3 prefix sharing (`43_H4` D3). Per-pair positions in both roles are ≤ 256, so H4's heavy GPU-ms line stands as an upper bound. ADR-019 restates the read pool on this geometry.
2. **One window source.** CT-239 `WindowPlan` is the **only** source of H4's light-stage window, on every tier, through profile `rr-light` (one window per candidate).
   - For T0, G2 packs its passage windows from the same units with profile `g2-t0` (DI-349). H3's `best_slot` is therefore a unit range, and it is passed to `prefilter()` as a hint.
   - Otherwise the window is the best query-term-overlap window over the units, or else the lead.
3. **Windows are identified by unit range.** A window id is `(content_key, seg_def_digest, profile, u_from, u_to)`. CT-233 `RankedList` carries `light_window_id` in this form, replacing `{passage_id, char_span}`, and returns k + 5 items (DI-350).
4. **The memo stores raw logits.**
   - The request memo keys window scores on `(model digest, query digest including the instruction, window id)` and stores the model's raw logit.
   - Each consumer quantises on its own scale: H4 at 1/64 logit for ordering (D9), H5 at its calibrated 1/256 scale (§6.11). Reuse needs the same model digest.
   - Determinism holds per consumer (INV-120; REQ-H5-20), because quantisation is a pure function of the raw logit, and E3's drift certificate bounds the raw logit's variation.
5. **One K1 language gate for `light_ml` in both roles (Y8-X5, OQ-362).**
   - K1 admits `light_ml` (and any multilingual scorer) **per language** with one gate record per `(model digest, language)` holding two reported sub-slices:
     - **rerank**, keyed on the query language (REQ-H4-18);
     - **highlight**, keyed on the document language (DI-354).

     Each sub-slice gates its own role.
   - **Rerank routing:** one light model per execution, chosen by the query language (`43_H4` D2), so that light scores within a list stay comparable.
   - **Highlight routing, per result:**
     1. the execution's light model, if its highlight gate has passed for the document's language (this keeps memo reuse);
     2. otherwise the other light model, if it has passed;
     3. otherwise the lexical profile (`44_H5` D11).
   - The role `highlight` may therefore bind `light_ml` in `M` (CT-144). Calibration per model id (`44_H5` D2) keeps the shared-budget allocator's scores comparable across models.
   - The lexical profile for an ungated language is a design choice, not a degradation. It has no `PARTIAL_RESULTS` reason. It is shown in `extended` provenance as `highlight_model: lexical`, and K1 reports its rate per language (ADR-037).
   - The measurements themselves (OQ-252, OQ-261) are K1's priority-1 experiments (`52_K1` D14).
6. **Deep tiers are pool-then-rerank (CF-131, OQ-251).** `43_H4` D11 is adopted.
   - Each sub-search runs the `auto` template's retrieval, fusion and light stages.
   - One pooled heavy pass per round ranks the top 40 against the **original** request.
   - `LlmSelect` runs per round: over 20 on deep-lite and over 30 on deep.
   - Rounds: ≤ 1 on deep-lite and ≤ 3 on deep. The stops are `sufficient`, `no_novelty`, `max_rounds` and `budget:*`.
   - `41_H2` §5.4 ("each iteration reuses the auto template") and REQ-H2-24 read: *each sub-search reuses the auto template's retrieval, fusion and light stages; the heavy stage runs once per round over the pool; one read set; budgets reserved per round*.
   - **Hand-offs.** DI-337 (deep heavy pairs = `req_deep_lite` × 1 × 40 + `req_deep` × 3 × 40) goes to ADR-054. The heavy sub-pool restatement (≈ 171 → 141 primary, 30 → 25 secondary) goes to ADR-019. The ≈ −$175k/month (≈ −$282k on price book v2) goes to ADR-055 (K4).
   - **Execution-unit weight.** `eu_deep` = 15 is kept, because the scatter fan-out (15 sub-searches × ≈ 47 shard RPCs) is unchanged and dominates shard load. K4 recalibrates the weights against the lower deep GPU cost (`41_H2` D10).
7. **Over-fetch is one formula (Y8-X12).**
   - Light depth: `d_L = max(d_class, numResults)`.
   - Window: `W = max(d_L + 2, ⌈1.1·d_L⌉)`. That gives 55 on `auto` by default, 22 on `lite`, and 110 at `numResults` = 100 or on QC-04/QC-09.
   - The light stage scores every window item whose content arrived. Content reads and light pairs per execution are therefore ≈ W.
   - Heavy stays 15 on the head. QC-04's 25 is a C1 option behind a gate.
   - REQ-H3-12 and `43_H4` D7 both cite this formula.
   - **Worksheet deltas (ADR-054):** `content_reads_per_s` and `light_pairs_per_s` gain `fuse_window_factor` (1.1, DI-332), and a new `num_results_mix` row replaces the fixed 10. The light GPU delta goes to ADR-019, together with DI-339 (`light_ml`, ≈ +3.3 GPUs mean at a 30% non-English share) and DI-347 (L sub-pool ≈ +11–12).
8. **Exa's reranking post (OQ-255) has no build dependency.** Internals are first-principles (Q-21; Q-5), so the post could only add a dated, non-normative reference-product comparison. It is re-read if the URL becomes reachable (revisit trigger). Disposition: deferred to App. F.

## Consequences

- **Good.**
  - H4 and H5 now score the same object with the same model, so a window is scored once per request (REQ-H5-07), and H4's handover of the window to H5 really costs nothing.
  - Non-English documents get model-scored highlights wherever K1 has shown the scorer works, and lexical highlights elsewhere, without a hidden quality cliff.
  - The deep tiers cost ≈ 39% less GPU per request, and they rank against what the response must answer.
  - The worksheet's content-read and light-pair lines match the mechanism.
- **Bad.**
  - The light model sees ≈ 31% less document text per pair (176 vs 256 tokens). K1's input ablation (REQ-H4-19: lead vs preselected vs MaxP-2) is the guard.
  - The ≈ 10% window over-fetch raises content reads and light pairs by ≈ 10% on the Search share.
  - Highlight model choice per result adds a routing branch, and mixed-model highlight sets rely on per-model calibration.
- **Text amended (the coordinator folds):** `43_H4` D3, §6.2, D7, CT-233, CT-234; `44_H5` D2, D11 (language rule); `41_H2` §5.4 deep text and REQ-H2-24; `42_H3` D4 and REQ-H3-12 (W formula); `13_B2` deep sizing (via ADR-054).

## Alternatives considered

- **256 document tokens plus query and header (H4's reading; `44_H5` D3 option a).** Rejected: the pair overflows, or the query and header are silently truncated.
- **512-position pairs.** Rejected: half the windows, coarser highlights and ≈ 4× attention cost per pair (`44_H5` D3 option c).
- **H4 keeps its own window choice from G2's 448-token passages.** Rejected: the memo cannot be shared, and the two notes would score different text for one result.
- **Quantised scores in the memo.** Rejected: two consumers with different quanta would disagree on ties, or one would inherit the other's coarser scale.
- **English-only highlights until a separate multilingual highlighter exists.** Rejected: the plane already serves `light_ml`. One gate with two sub-slices answers the question at no extra model.
- **A full `auto` cascade per deep sub-search.** Rejected: +63% GPU per deep request, and it ranks against LLM-generated sub-queries (`43_H4` D11 option b).
- **Treat H3's and H4's over-fetch factors as independent.** Rejected: they compound to ≈ 1.21 for the same purpose.

## Revisit trigger

- K1's input ablation (REQ-H4-19) shows a quality loss from 176-token windows on QC-04 or QC-09 above the slice gate. MaxP-2 for heavy, or a 512-position profile, is then reconsidered per class.
- `light_ml` fails both sub-slices for a language with more than 2% of traffic. The heavy-direct path (`43_H4` D2 mitigation) is then adopted for that language.
- K1 measures deep-tier quality below the per-sub-search cascade on S-QC11.
- The `numResults` distribution has a p90 above 25. The window caps are then re-derived.
- Exa's reranking post becomes readable.
