# 44_H5 — Passages, highlights and context building: one unit layer at ingest, query-time window scoring, budgeted extractive excerpts, context packs with resolvable citations, and the hydration stage that owns them

**Stream:** H (retrieval, ranking and serving)
**Ledger rows covered:** H5. Also discharges the H5 items handed over by `21_D1` (OQ-D1-8: which text highlights operate on; D11 pagination edges; D12 locators), `36_G2` (highlight granularity independent of passage-vector granularity; the MaxP best-slot hint), `37_G3` (best slot per `doc_key`), `42_H3` (D8 band-1 containment check on the hydrated observation; CT-H3-03 consumption; `entities[]` payload), `41_H2` (the `Hydrate`, `Highlight` and `Summarize` operators, the hydrate budgets, the highlight fallback reason, reuse of memoised rerank reads), `38_G4` (boundary-day, Snapshot and served-URL post-checks), `14_B3` (D7 hydration rule; "H5 does the joins"), `26_E3` (OQ-E3-4 and CF-E3-2: whether a long-context highlights tier is adopted), `29_F1` and `30_F2` (dispute rendering and licence flags at read time), `25_E2` (the `passages` column H5 owns), `16_C2` (impression emission, CT-C2-05), DI-127, DI-128 and OQ-031.
**Amended:** 2026-11-30 under Q-43(b): non-normative text only; no design change.
**Researched:** 2026-11-30 (sources fetched 2026-11-30T00:09:40Z–00:14:27Z; written from 2026-11-30T00:20:10Z)
**Author:** W2 row worker (Claude Opus 5.5, fresh context; common brief v3; ROW brief)
**Depends on notes:** `21_D1` (dep D1, read on §0–§6, D1, D11, D12, OQ-D1-8: the block IR, `SpanLocator`, the renderer); `42_H3` (dep H3, read on the verdict, §0–§3, §5, D5, D8, CT-H3-03); also read: `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen at G1 by Q-38: §4.1–§4.3, §5.3, §6, §7), `11_B1` (§4.1 response, §4.2 Contents, §4.8 code context, D9, D13, D14 rows on highlights), `13_B2` + `docs/design/capacity/` (D5; worksheet rows cited in backticks), `14_B3` (D7, D9; INV-4, INV-5, INV-11 via the invariants register), `41_H2` (§5.4 budgets, DD2, DD5, operator catalogue, CT-H2-4), `26_E3` (F3, D4, CT-E3-4), `36_G2` (D4, passage template), `37_G3` (best slot), `38_G4` (post-checks), `25_E2` (derivation DAG), `24_E1` (D7 content records), `45_I4` (CT-I4-1, DD6), `12_B4` (routing-table post-stages), `29_F1`, `30_F2` (CT-F2-5), `16_C2` (CT-C2-05), `03_A3` F16, `04_A4` F6, registers (claims, conflicts, invariants, open questions, design inputs). **H4 (rerank) and F5 (KE query engine) have no notes yet**; every interface to them below is an assumption flagged for X2.
**Confidence overall:** medium-high on the shape and the mechanisms (the unit layer, two-stage window scoring, hydration order, locator-based provenance and budgeted allocation each rest on ≥ 2 source families: Exa first-party E1/E2, E4 papers, E4 OSS and vendor docs, and our E5 arithmetic, and they agree); medium on every size, threshold and cap (PROPOSED E5 starting points; no highlight quality has been measured on our corpus, scorer or language mix).

> **How to read this note.** The verdict comes first. §0 frames requirements, §1 holds the numbers, §2 the interfaces, §3 the data model, §4 the findings (F1–F13), §5 the design on one page, §6 the deep dives, §7 the decisions (D1–D14), §8 trade-offs, §9 failures and drills, §10 evolution and §11 the invariants. A non-normative reference-product note and the four required closing sections follow. Labels: DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids (`CT-H5-*`, `INV-H5-*`, `REQ-H5-*`, `OQ-H5-*`, `RK-H5-*`, `DI-H5-*`, `S-H5-*`, `CL-H5-*`, `CF-H5-*`) await the coordinator's fold. No paid calls were made (spend $0); the Exa API key was not used (this brief grants none).

---

## Verdict

1. **H5 is the last stage of every read and the first stage of every agent's context.** It turns H4's ranked list into results: it hydrates the observation the release indexed, re-checks removal and the filters that need stored text, renders text, selects highlights, calls for summaries, joins entities at `K_R`, and attaches provenance. It also builds the **context pack** that Answer, the deep loops, Websets verification and code context read instead of raw pages. Exa says highlights are "the retrieval substrate inside Exa's own agentic endpoints" and that every agent iteration "reads highlights, not raw page content" (DISCLOSED 2026-04-22, F1). So excerpt quality and excerpt budgeting are product-defining, not cosmetic.
2. **Segmentation is done once, at ingest; selection is done per request.** A deterministic derived column, `passages` (owned by H5 in `25_E2`'s DAG), cuts D1's block IR into **units**: sentence-aligned spans of about 48–96 tokens that never cross a block, plus headings, list items, table rows and code-line groups. Units carry D1 locators and no model state. At read time units are **packed into windows** for whichever model scores them: 176 text tokens plus a 32-token title/heading header for the highlight scorer, 448 for G2's T0 passage vectors, one window per candidate for H4's light reranker. One unit layer reconciles three granularities that upstream notes left independent (G2's 448, B2's 256, D1's blocks; CF-H5-2) and answers OQ-D1-8: highlights operate on IR blocks through units (D1).
3. **Highlights are query-time, two-stage and extractive.** A CPU stage (BM25 over the document's own units, Lucene-style, plus a lead-window prior, heading match and G3's best-slot hint) chooses at most 24 windows per document and 128 per request. The light cross-encoder from the read pool scores them, then CPU selection fills the budget with whole units. Every highlight is a verbatim rendering of a contiguous unit run, so it is checkable against the stored observation (INV-H5-a). Nothing query-dependent is precomputed per document (REQ-B1-41), and no cross-request highlight cache exists at C0, matching Exa's "not cached!" (F1). The only cache is for query-less highlights: Contents without a query, and Find Similar.
4. **The numbers say highlights are cheap and windows are the lever.** At the worksheet's 1,726 highlight requests/s (`highlight_requests_per_s`), the window geometry costs ≈ 73 windows ≈ 18.7k pair tokens ≈ **4.5 GPU-ms per request**, against the worksheet's 3.2 ms. That is ≈ 7.7 busy GPUs instead of 5.5, plus ≈ 0.5 for Contents highlights, which the worksheet omits. Provisioned at E3's rule, that is ≈ +12 read GPUs (≈ +4% of 279; ≈ $60k/month). The worksheet undercounts because it ignores query and header tokens per pair and Contents highlights (§1.3; design-input deltas). Exa's single-pass Dynamic Highlights shape would cost 30–47× more per request (`26_E3` F3), which is why D5 does not adopt it at C1.
5. **Sizing semantics follow the wire contract exactly; the sizes are ours.** `highlights: true` is relevance-sized: units whose calibrated relevance is ≥ 0.5 and within Δ of the best, ≤ 5,000 characters per URL, never fewer than one unit. `maxCharacters` is a hard per-URL ceiling, filled best-first above a low floor. `numSentences` aliases to `maxCharacters ≈ 1,333 × n` (DOCUMENTED, F4). `verbosity` presets and `dynamic` are C1 behind the beta token, as Exa documents them. Highlights are strings with no scores (`highlightScores` was removed 2026-05-01, F4). Locators, `obs_id` and text-fragment links live in `extended` only (INV-18).
6. **Dynamic Highlights (C1) is a shared-budget allocator over the same per-window scores, not a long-context model.** It selects greedily across all results by calibrated relevance × a rank prior × novelty (5-gram shingle overlap) per token, and it may give a weak or redundant result zero highlights. That reproduces the two behaviours Exa describes, "more from strong sources, less from repetitive or irrelevant ones" (F2), for the CPU cost of a greedy selection over ≤ 128 windows. The single-forward-pass variant is a C2 option gated by K1 (resolves OQ-E3-4 and CF-E3-2 for C1).
7. **Hydration order is a correctness order.** For each ranked item: read by `obs_id` (memoised from rerank, `41_H2` DD2) → deny re-check at the current epoch → post-checks that need stored values (sub-day date bounds, served-URL domain, Snapshot version, QC-02 band-1 literal containment, H3 D8) → backfill any drop from H4's ranked tail (H4 returns k + 5) → optional live-fetch content replacement → render → highlights → summary → `entities[]` at `K_R`. One result's text, highlights and summary always come from one observation (INV-11 per-result agreement), whether that is the indexed one or the disclosed live replacement.
8. **Provenance is a locator, not a string match.** Each highlight and each context segment carries D1 `SpanLocator`s `{content_key, block_id, start, end}` plus its unit range, resolvable through the read-set token to the observation (INV-5). A text-fragment deep link (`#:~:text=prefix-,start,end,-suffix`, F10) is added best-effort: it targets the live page, which may have changed. Citations made over a context pack use **cite ids that the server resolves**, the way vendor citation APIs guarantee "valid pointers" by citing provided blocks rather than free text (F9).
9. **Context building is budgeted allocation, not concatenation.** A `ContextPack` (CT-H5-05) is built for a token budget in the consumer's tokenizer. Every consumer uses it: I1 Answer, I2 deep loops, I3 verification, I5 code, the shared synthesis engine, and the deprecated `contents.context` string. Results stay in rank order, the strongest evidence goes first, and weak items may get nothing. Readers saturate early and lose the middle of long contexts ("lost in the middle"; 50 vs 20 documents adds ≈ 1–1.5%), and compressing to a few percent of the tokens costs little quality (F8). Exa's own advice for the deprecated `/context` endpoint is "enforce the total token budget in your application" (F4); our agentic products are the application.
10. **Summaries are one LLM call per page through I4's gateway and are not cached across requests at C0.** That follows I4 DD6: generative outputs are not replayable, and a shared answer cache leaks across tenants. Long pages are truncated by query-focused window selection, not by head truncation. Schemas are validated with one retry. A failure omits the summary and discloses it, and the attempt is unbilled. Repeats are absorbed by H2's tenant-keyed exact-repeat result cache and by I4's job step memo.

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What H5 owes.** Given H4's ranked list for one plan instance bound to one read set `{R, K_R, C, E_min, M}` (INV-11), H5 returns the response's result objects, with their content options satisfied from the right observation and with lineage. It also owns the query-independent segmentation that the read path, G2 and H4 rely on, and the context-pack contract that agentic consumers read.

- **In scope:** the `passages` column (units) and window packing; highlight scoring, selection and sizing (`true`, `maxCharacters`, `numSentences`, `verbosity`, `dynamic`); the `Hydrate`, `Highlight` and `Summarize` operators' semantics; post-hydration checks (deny re-check, the G4 post-checks, band-1 containment); backfill; live-fetch content replacement at the result level; text rendering calls; summaries (Contents and Search); `entities[]` joins at `K_R` with licence and dispute rendering; provenance in `extended`; context packs and the citation resolution contract; the content-option caches; impression emission for C2.
- **Out of scope (owners):** extraction and the IR (D1); metadata values (D2); the rerank models and depths (H4); fusion (H3); the executor, deadlines, memo and result cache mechanics (H2); live fetch itself (C6); the model plane (E3); the LLM gateway (I4); the KE query engine (F5); the synthesis prompts and grounding policy (I1); the deny set (K3); metering (J1).
- **The hard part:** an agent reads 10 results' excerpts verbatim and acts on them. The excerpts must contain the evidence that made the result relevant, inside a character budget the caller sets or a relevance-sized one we choose, in under 100 ms, from the exact observation that was ranked. Each must trace to its source bytes, and none may come from a removed page. And the same machinery must give Answer and the deep loops the best evidence across results for one token budget, without five copies of one fact.

### 0.2 Functional requirements (prioritised)

1. **FR1.** Hydrate each returned result from the observation R indexed (`14_B3` D7, REQ-B3-14), or the content head at `C` on Contents, or the live observation under a live fetch. Text, highlights and summary agree on one observation (INV-11).
2. **FR2.** Re-check removal after hydration and run the post-checks that need stored values. Backfill dropped results from the ranked tail, and disclose relaxations (INV-4, INV-20, INV-8).
3. **FR3.** Return query-dependent, extractive highlights with the exact wire semantics of `highlights: true | {query, maxCharacters, numSentences (deprecated), highlightsPerUrl (ignored), verbosity (beta), dynamic (beta)}` (F4; `11_B1` §4.2).
4. **FR4.** Return summaries (`{query, schema}`) as one LLM call per page, as a string or a JSON string.
5. **FR5.** Attach `entities[]` at `K_R` (Search) or `K_now` (Contents) per `11_B1` D13, enforcing licence display flags (CT-F2-5).
6. **FR6.** Build context packs for internal agentic consumers within a token budget, with resolvable citations.
7. **FR7.** Make every returned excerpt resolvable to span locators and the observation (INV-5), in `extended`.

### 0.3 Non-functional requirements

| NFR | Target (PROPOSED unless cited) | Where it is argued |
|---|---|---|
| Hydrate + highlights latency, `auto` | p50 ≤ 100 ms (`bud_auto_hydrate`), soft cap 400 ms then results without highlights + reason (`41_H2` §5.4); H5's own estimate ≈ 15–35 ms p50 | §1.4 |
| Hydrate + highlights latency, `lite` | p50 ≤ 40 ms (`bud_lite_hydrate`), cap 120 ms | §1.4 |
| Contents highlights | + ≤ 100 ms p50 / 250 ms p99 for ≤ 10 URLs (`11_B1` §4.2; E1 anchor CL-038) | §1.4 |
| GPU per highlight request | ≤ 5 GPU-ms mean, ≤ 128 windows (32,768 pair tokens, one L-pool batch) worst case | §1.3, D3 |
| Extractive fidelity | 100% of highlights reproduce byte-exactly from their locators (INV-H5-a) | D7 |
| Removal | 0 suppressed items or quotes in any response, cache hit or context pack (INV-4) | D6, D10 |
| Lineage | ≥ 99.9% of sampled highlights and context segments resolve to `obs_id` → `content_key` → definition digests (INV-5's audit) | D7 |
| Determinism | identical highlights for identical inputs under one release in cache-only mode (SHOULD, `11_B1` D9 content stability) | D13 |

---

## 1. Numbers (design point; worksheet ids in backticks; new derivations E5)

### 1.1 Inputs taken from the worksheet and upstream notes

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Tokens per served doc | 1,333 mean | model tokens, served docs (6,000 B ÷ 4.5 B/token) | E5 on E4 | `tokens_per_doc`, `text_bytes_per_doc`, `bytes_per_token` |
| Passage tokens the worksheet assumes for highlights | 256 → 5.21 passages/doc | tokens; passages | E5 | `passage_tokens`, `passages_per_doc` |
| Highlight requests | 1,726 /s mean (lite 450, auto 972, Answer 144, deep-lite 120, deep 40) | requests with highlights, Search + Answer + deep (no Contents) | E5 | `highlight_requests_per_s` |
| Results per search | 10 | results | E2 | `results_per_search` |
| Light model FLOPs/token at 256 positions | 2.36×10⁷ | FLOP/token | E4 | `light_fpt` (ms-marco-MiniLM-L6-v2 config) |
| GPU peak, light MFU | 9.89×10¹⁴ FLOP/s; 0.10 | per H100; fraction | E4; E5 | `gpu_peak_flops`, `read_mfu_light` |
| L sub-pool batch budget | 32,768 tokens, ≤ 3 ms window | tokens per batch | E5 | `26_E3` D4 |
| Query tokens | 32 mean | tokens per query | E5 on E4 | `query_tokens` |
| Contents traffic | 800 req/s × 5 URLs = 4,000 URLs/s; 85% cached | URLs | E5 | `req_contents`, `contents_urls_per_req`, `contents_cache_hit` |
| Summary share and size | 5% of Contents URLs × 2,000 tokens = 400k tokens/s | LLM tokens | E5 | `summary_fraction`, `summary_tokens`, `tok_summaries` |
| Content store per region | 350 TB (3,500 B/doc) | bytes, served docs | E5 | `content_store_region`, `content_bytes_per_doc` |
| Extractions needing a new artifact | 70,579 /s mean | docs/s | E5 | `21_D1` E-1b |
| Budgets | auto hydrate + highlights 100 ms p50 (cap 400); lite 40 (cap 120) | ms | E5 | `bud_auto_hydrate`, `bud_lite_hydrate`; `41_H2` §5.4 |

### 1.2 Units and windows per document (this note, E5)

The length distribution of served documents is unknown. The worksheet gives only the mean, and `21_D1` E-6 shows benchmark means of 3–17k characters by page type. This note assumes a log-normal with the worksheet mean and σ = 1.0 (median ≈ 810 tokens, p99 ≈ 8,200 tokens), and it shows σ = 0.8 and 1.2 as bounds.

| Quantity | σ = 0.8 | **σ = 1.0** | σ = 1.2 | Note |
|---|---|---|---|---|
| Units per doc (≈ 70 tokens each) | ≈ 19 | **≈ 19** | ≈ 19 | the mean depends only on the mean length |
| Highlight windows per doc (176 text tokens; ≥ 1) | 8.07 | **8.07** | 8.10 | vs the worksheet's 5.21 at 256 text tokens |
| …capped at 24 per doc | 7.71 | **7.29** | 6.76 | 3–6% of docs exceed 24 windows and are prefiltered |
| …capped at 12 per doc (the cap considered for `lite`) | 6.70 | 6.11 | 5.52 | 16–17% of docs prefiltered |
| p99 windows per doc, uncapped | 36 | **47** | 61 | the tail the caps exist for |

**Passage-unit storage.** About 19 units plus ≈ 50 sentence boundaries per doc, delta-coded as varints, plus a header: ≈ 150 B per doc. That is ≈ 15 TB per region (+4.3% on 350 TB), or ≈ +$2.3k/month on the content-store line (`cost_content_storage_std` $53.4k × 4.3%). **Ingest CPU:** sentence segmentation and unit packing over ≈ 6 KB at an assumed ≈ 0.2 ms/doc × 70,579 docs/s ≈ **14 vCPU** mean, against D1's 1,765 vCPU extraction line (E5; measure at v0).

### 1.3 Highlight GPU per request and in aggregate (this note, E5)

Pair geometry (D3): query ≤ 48 + header ≤ 32 + window text ≤ 176 = 256 positions, the light model's `tokens_light_pair`.

| Item | Value | Derivation |
|---|---|---|
| Windows scored per `auto` request | ≈ 73 | 10 results × 7.29 |
| Pair tokens per request | ≈ 18.7k | 73 × 256 (worksheet: 13.3k = 10 × 1,333 doc tokens, no query or header) |
| GPU compute per request | **≈ 4.5 ms** | 18.7k × 2.36×10⁷ ÷ (9.89×10¹⁴ × 0.10); worksheet 3.2 ms (`26_E3` F3) |
| Busy GPUs, Search/Answer/deep highlights | ≈ 7.7 | 1,726/s × 4.45 ms (worksheet 5.5) |
| Contents highlights (not in the worksheet) | ≈ 0.5 | 4,000 URLs/s × `contents_highlight_frac` 0.3 (PROPOSED) ÷ 10 × 4.45 ms |
| **Total highlight busy GPUs** | **≈ 8.2** | vs 5.5 in `read_gpu_light` |
| Provisioned delta at E3's rule (× peak 2.5 ÷ headroom 0.6) | ≈ +11–12 GPUs incl. the EU share | ≈ +4% of the 279 read GPUs; ≈ 12 × $6.88 × 730 ≈ **$60k/month** |
| Worst case per request | 128 windows = 32,768 tokens ≈ 7.8 GPU-ms | one L-pool batch by construction |
| `lite` profile (12 per doc, 64 per request) | ≈ 61 windows ≈ 3.7 GPU-ms | capped profile |

**What it means.**
- Highlights are ≈ 3% of read-GPU spend. The lever is windows per request, set by the caps and the CPU prefilter, not the model.
- The worksheet's formula should count pair tokens, not document tokens, and it should include Contents highlights (design inputs).
- A long-context single pass (Exa's Dynamic Highlights shape) is 0.13–0.21 GPU-s per request (`26_E3` F3): **30–47× this design**. At universal adoption it would need ≈ 1,530 read GPUs. That is why D5 implements the shared budget as an allocator.

### 1.4 Latency inside the hydrate allocation (`auto`, p50; this note, E5)

| Step | p50 | Note |
|---|---|---|
| content + passages + display metadata for k (+5 backfill) | ≈ 0 ms | memo hits: the 10 ⊂ the 50 rerank reads (`41_H2` DD2; 32,560 reads/s saved) |
| deny re-check, post-checks, containment | < 1 ms | in-memory deny set; stored fields; literal scan of ≤ 15 docs |
| render (highlight mode) + window packing + tokenise | 2–4 ms CPU | parallel per result |
| GPU scoring call | ≈ 8–12 ms | ≤ 3 ms batching window + ≈ 4.5 ms compute + transfer; ≤ 40 ms p99 (PROPOSED) |
| selection, trimming, locators, text fragments | < 1 ms | linear in windows |
| `entities[]` join at `K_R` (parallel branch) | ≈ 10–30 ms | F5 has no note; assumption |
| **Total (parallel branches)** | **≈ 15–35 ms** | ≪ 100 ms; the slack absorbs GPU queueing at peak and the Dynamic C1 selection |
| summary (separate `Summarize` node) | +1–3 s | LLM; not inside `bud_auto_hydrate` (`11_B1` §4.2) |

---

## 2. Interfaces

**Produced (provisional ids):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-H5-01** | **`PassageUnits`** (derived column `passages`) | H5 definition, executed by E2 → H5 (highlights, packs), G2 (T0 passage windows), H4 (rerank window choice), F2 / I1 (locator ranges), K1 | key `H(seg_def_digest, content_key)` (INV-2); units `{u, block_id, start, end, kind, section, tier_mask, heading_ref, chars, est_tokens, flags}` over D1 canonical block text; model-independent; deterministic; also callable as a pure library at read time for live and Snapshot content (identical output by construction) |
| **CT-H5-02** | **`WindowPlan`** (pure library + versioned profiles) | H5 → H4, G2, H5 | `pack(units, tokenizer_id, profile) → windows[{w, u_from, u_to, header_tokens, text_tokens}]`; `prefilter(windows, query_features, hints{best_slot?}, n) → top-n windows` (BM25 on the doc's own units, k1 1.2, b 0.75, plus lead, heading and hint priors); profiles `hl-256` (48 + 32 + 176), `g2-t0` (448 + 48, `36_G2`), `rr-light` (1 window per candidate) |
| **CT-H5-03** | **`HydrateRequest` / `HydratedResult`** (the `Hydrate` operator's contract) | H2 plan (inputs from H4 and H3) → H5 → `Serialize{profile}` | in: read set, ranked items `[{result_key, rep_doc_key, obs_id, band, entity_id?, best_slot?}]` with length k + δ_b (δ_b = 5), content options, `FilterSpec` digest, tier profile; out: results `[{fields, text?, highlights?, summary?, entities?, extras?, provenance}]`, `dropped[{result_key, reason ∈ suppressed \| post_check:<which> \| content_unavailable \| containment_failed}]`, notices, metering facts |
| **CT-H5-04** | **`HighlightSpec` → `HighlightSet`** (the `Highlight` operator) | H5 → H5 serialiser, CT-H5-05 builder | spec `{query_text, mode ∈ per_url_relevance \| per_url_budget(chars) \| shared(chars), profile, model role 'highlight' in M}`; set per result `[{text, spans[CT-D1-05], u_from, u_to, p_q8 (internal), window_ids}]`; scores never serialised in `compat` |
| **CT-H5-05** | **`ContextPack`** | H5 → I1 Answer, I2 deep loops (`Expand`), I3 verification, I5 code context, shared synthesis engine, `contents.context` serialiser | `{pack_id, read_set, budget{tokens, tokenizer_id}, policy@v, items[{cite_id, rank, url, title, published, observed_at, doc_key, obs_id, content_key, segments[{text, spans[], u_from, u_to, tokens}], band}], omitted[{rank, reason}], stats}`; `resolve(cite_id, quote?) → {url, spans, verified: bool}` |
| **CT-H5-06** | **Summary call profile** (the `Summarize` operator) | H5 → I4 LLM gateway (CT-I4-1) | input: query-focused selection of the page within `summary_input_tokens`, `summary.query`, schema digest; output: string, or JSON string validated against the schema; owner and reservation per INV-6 |
| **CT-H5-07** | **Result provenance block** (`extended` only) | H5 → clients, K1, I1 | `provenance{obs_id, observedAt, contentOrigin, content_key, renderer_version, seg_def_digest, highlight_model, highlights[{spans[], textFragmentUrl?}]}`; resolves through `x-<P>-release` (CT-065) |
| **CT-H5-08** | **Impression feed** (refines the H2/H5 side of CT-C2-05) | H5 → C2 aggregator (in memory) | per request: finalists (k + δ_b) and returned `doc_key`s with region and tenant bucket; ZDR and region-pinned excluded (`16_C2`) |

**Consumed:** CT-H3-03 `FusedCandidateList` (band, `best_slot`, `entity_id`, `rep_doc_key`, `obs_id`); H4's ranked list (no id yet; assumed `{result_key, rank, band, light_window_id?}` with k + 5 items, flagged); CT-D1-01 `ContentDocument`; CT-D1-02 `TextRendering` (adds a `highlight` render mode, a delta); CT-D1-05 `SpanLocator`; CT-D2-02 `DocMetadata` for `(doc_key, obs_id)`; CT-E1-1 blob read and the content head store; CT-016 / CT-E3-4 (role `highlight` in model set M; the `score` profile on the L sub-pool); CT-B3-07 deny set and epoch; CT-G4-01 `FilterSpec`; C6 `LiveFetch`; F5 entity reads at `K_R` (CT-B3-03, CT-B3-06 entity-link view) and CT-F1-5 projections; CT-F2-5 licence classes; CT-I4-1 LLM gateway; CT-H2-1 ExecContext; CT-H2-4 `PARTIAL_RESULTS` reasons.

**Requirements this places on owners (flagged for X2):**
- **D1.** Add a `highlight` render mode to CT-D1-02: anchor text without URLs, no images, code verbatim, table rows as `cell | cell`. Record `data-nosnippet` membership as a block flag and `nosnippet`/`max-snippet` from `head.robots_meta` (D12). Clarify the locator offset unit: this note assumes **Unicode scalar values over NFC block text** (OQ-H5-4).
- **E1.** The point read for a served `obs_id` returns one record holding the IR (or the compact rendering plus its block map), the `passages` units and the display metadata, in **one ranged GET**. `24_E1` D7 says content records are "markdown + extras", while `21_D1` D1 says the IR is stored and rendered per request. That conflict is CF-H5-1.
- **H4.** Return k + 5 ranked items (the backfill tail) and the window id each light pair used. Use CT-H5-02 `rr-light` for the light stage's passage choice, so H5 can reuse those scores from the request memo.
- **G2.** Pack T0 passage windows from CT-H5-01 units with profile `g2-t0`, so G3's best-slot hint maps to a unit range `[u_from, u_to)` (a delta to `36_G2` D4: window boundaries snap to units).
- **F5 / G5.** The entity-link view carries link type (`represents`, `primary_subject`, `mentions`) and confidence (H3 already asked for the type).
- **H2.** Add the `PARTIAL_RESULTS` reason `highlights_fallback:lexical` to CT-H2-4, next to `highlights_omitted` (D11).

---

## 3. Data model

```
PassageUnits (CT-H5-01)                     -- derived column `passages`; immutable; one per (seg_def, content_key)
  key            = H(seg_def_digest, content_key)                               -- INV-2
  seg_def_digest = H(segmenter@v, unicode_version, tailoring_profile@v (abbreviations, decimals, URLs, code),
                     unit_policy@v (target 48–96 est. tokens, max 160, est = chars ÷ 4.5))
  lang, n_units, n_chars, nosnippet_page: bool, max_snippet_chars?            -- D12 signals from D1
  units[]:
    u            ordinal (document order)
    block_id     D1 block (H(content_key, ordinal)); start, end: offsets in the block's canonical text
    kind         sentence_run | heading(level) | list_item | table_row | code_lines | caption | quote | definition
    section      D1 section label; tier_mask {compact, standard, full} inherited from the block
    heading_ref  u of the nearest heading above (context header source); -1 if none
    chars, est_tokens
    flags        forced_split (no sentence boundary within max) | nosnippet (data-nosnippet block) | table_header_row
  -- hidden blocks (D1 visibility: hidden) produce NO units; collapsed blocks do (D1 §7.8)

Window (read time; CT-H5-02)                 -- never stored
  w, profile, u_from, u_to (half-open), header = title ⊕ heading path (≤ 32 tok), text_tokens (≤ 176 for hl-256)
  window_id = H(content_key, seg_def_digest, profile, u_from)                 -- memo key part

WindowScore (request memo only)              -- shared by H4 (light) and H5 (highlight)
  (window_id, q_hash, model_id) → logit_q8 (int16; logit quantised to 1/256)
  p_q8 = round(256 · σ(a_M · logit + b_M))     -- Platt calibration (a_M, b_M) per model id, fitted by K1, in M

HighlightSet item (CT-H5-04)
  text (render_highlight(units u_from..u_to−1), verbatim) · spans[CT-D1-05] · u_from, u_to · p_q8 · window_ids

ContextPack (CT-H5-05)                       -- request- or job-step-scoped; never shared across tenants
  pack_id = H(read_set, policy@v, budget, tokenizer_id, query_norm, ordered[(result_key, obs_id)], M)
  items[] {cite_id, rank, url, title, published, observed_at, doc_key, obs_id, content_key,
           segments[] {text, spans[], u_from, u_to, tokens}, band}
  omitted[] {rank, reason ∈ below_floor | budget | duplicate_of(cite_id) | suppressed}
```

**Unit rules (PROPOSED `unit_policy@1`).**
- A unit never crosses a block. Consecutive sentences of one paragraph merge until the next would pass 96 estimated tokens, and a unit is closed at 48 tokens or more when the next sentence would pass 96.
- A sentence longer than 160 tokens is split at clause punctuation, then at a word boundary (`forced_split`).
- Headings are their own units and feed `heading_ref`.
- List items merge while they are short (≤ 96 tokens together).
- A table row is one unit. The header row is flagged and repeated into window headers for rows of that table.
- Code is split only at line boundaries, never by sentence rules.
- Images and figures contribute only alt text and captions.

**Identity spaces.** Units and windows are local to one `content_key`. A locator never outlives its artifact (`21_D1` D12). A unit range is meaningful only together with `seg_def_digest`. Across a segmenter upgrade, old releases keep old units, because the artifact key includes the definition.

---

## 4. Findings (research)

### F1 — Exa's highlights today come from an in-house extraction model run per request ("not cached!") in under 100 ms. They are the substrate of `/answer`, Deep and Websets, and Exa reports large token savings at equal or better quality

**Claim:**
- The 2026-04-22 post says highlights "run for every request to maximize relevance to the query (not cached!) and complete in under 100ms".
- They are "the retrieval substrate inside Exa's own agentic endpoints: /answer, Deep, and Websets. Every iteration of those agent loops reads highlights, not raw page content."
- On SimpleQA, "500 characters of Exa's highlights match the accuracy of the first 8000 characters of the page, and use 16x fewer tokens", and "4k characters of highlights is better than 32k characters of full text".
- On long technical pages the gap is "60% vs 6% at 500 characters". The post also says "~94% fewer tokens on some evals".
- The highlights guide (current docs) repeats these numbers, adds "Highlights cut search tokens by 5x on average", calls the passages "extractive" and recommends `highlights: true` as the default, with `maxCharacters` "only when your application requires a fixed per-page limit".

**Status:** VERIFIED (re-fetched; extends CL-038)
**Evidence class:** E1 (blog, dated), E2 (docs)
**Evidence:** `https://exa.ai/blog/highlights-for-agents` (`datePublished` 2026-04-22), read in full; `https://exa.ai/docs/search/highlights.md`, read in full.
**Retrieved:** 2026-11-30T00:10:15Z (blog); 2026-11-30T00:09:50Z (docs)
**Implication for the spec:**
- Highlights are an interactive model stage after rerank, on the read GPU pool, and the default content mode for agents.
- The quality bar is "evidence in a few hundred characters". So selection must find buried passages in long pages, which is what the prefilter's recall and the window caps exist for (D2, D3).
- Our scorer is off-the-shelf (HD-9), so Exa's trained model is a lens, not a target. The 100 ms is an E1 anchor for `bud_auto_hydrate`.

**Outline delta:** CONFIRMS `04_A4` F6, `26_E3` F3; EXTENDS CL-038 with the published eval numbers (they are Exa's evaluations, not ours).

### F2 — Dynamic Highlights selects across all results with one shared budget. The "95% fewer tokens" is relative to full page text. The docs still call it a research preview behind a beta header

**Claim:**
- Dynamic Highlights (2026-08-28) "views tokens, not documents, as the fundamental unit of information to retrieve" and "chooses relevant tokens with awareness of all other returned documents".
- It "uses one forward pass rather than many parallel ones, concatenating all retrieved documents into a single unified document", and it can "allocate more tokens to better content and fewer (or none) to irrelevant documents".
- It reduces tokens "by an average of 95%, compared to full content of pages". With a 12k-character budget it shows "a 40% average token efficiency gain" and a 3.8% quality increase over regular highlights. In Exa Agent it gives a 30% reduction in tokens with a 2.1% average quality gain.
- The motivation: per-document budgets caused "duplicate information" across URLs, and "not pulling enough information from highly relevant documents".
- Exa 3.0 (2026-10-19) says Dynamic Highlights is "generally available … using 95% fewer tokens than full page text", and that "Exa Auto uses more compute across the retrieval stack, including candidate generation, highlights, and ranking" than Lite.
- The current guide says: "Dynamic Highlights is a research preview and requires the `Exa-Beta: dynamic-highlights-2026-08-28` request header". The OpenAPI adds a beta `verbosity` (`low | medium | high`) that "allocate[s] progressively larger token budgets" and, with `dynamic`, "sets a single shared budget across the whole result set". Both `dynamic` and `verbosity` are "Not compatible with maxCharacters".

**Status:** VERIFIED. **Resolves OQ-031** (the 95% denominator is full page text, and the figure belongs to Dynamic Highlights). It corrects CL-226 (LEAD), which attributes it to highlights in general. **CF-008 persists** (GA in the blog vs research preview in the docs).
**Evidence class:** E1 (blogs), E2 (docs and OpenAPI)
**Evidence:** `https://exa.ai/blog/dynamic-highlights` (2026-08-28) and `https://exa.ai/blog/exa-3` (2026-10-19), read in full; `https://exa.ai/docs/search/highlights.md`; `https://exa.ai/docs/reference/get-contents.md` (the OpenAPI `highlights` schema), read on the highlights, summary and context schemas.
**Retrieved:** 2026-11-30T00:10:15Z (blogs); 2026-11-30T00:09:50Z (docs)
**Implication for the spec:**
- The shared budget, the redundancy awareness, a possible zero allocation, the `verbosity` presets and the incompatibility with `maxCharacters` are **contract behaviours** (C1, beta token).
- The single forward pass is a mechanism. D5 compares it and picks an allocator over per-window scores.
- Lite and Auto may differ in highlight compute (E1), which justifies a cheaper `lite` profile (§5).

**Outline delta:** CORRECTS CL-226; CONFIRMS CF-008 as still open; EXTENDS `11_B1` §4.2 (the `verbosity` semantics with `dynamic`).

### F3 — Exa's 2024 highlights chunked and embedded each result's full content in real time, with a highlight length and a step size, on one 8×A100 node with a CPU/GPU pipeline

**Claim:**
- "In real time, we chunk and embed the full content of each result and find the top chunks." The goal was "to serve production on one 8xA100 node".
- The pipeline "involves both hefty CPU text pre-processing and GPU model inference". The Rust code splits texts into pieces with `highlight_length` and `step_size` parameters, a sliding window.
- Moving from Python multiprocessing to Rust quadrupled throughput.

**Status:** VERIFIED (re-fetched; CL-227 SUPERSEDED-BY `04_A4` F6 stays as filed)
**Evidence class:** E1 (2024-02-21)
**Evidence:** `https://exa.ai/blog/scaling-our-highlights-server`, read in full.
**Retrieved:** 2026-11-30T00:10:15Z
**Implication for the spec:**
- The lineage runs from a bi-encoder over sliding windows (2024), to a trained per-document extractor (2026-04), to a cross-document single pass (2026-08).
- Our C0 sits between the first two: a cross-encoder over non-overlapping, unit-aligned windows. CPU pre-processing is a first-class stage, as it was for Exa.
- Exa's internals are lens material (Q-5/Q-21).

**Outline delta:** EXTENDS `04_A4` F6 (the window parameters).

### F4 — The wire contract: highlights are an array of strings with no scores, `maxCharacters` is per URL, `numSentences` maps to ≈ 1,333 characters per sentence, `highlightsPerUrl` is ignored, and the token budget across results is the application's job

**Claim:**
- In the response schema, `results[].highlights` is an "Array of highlights extracted from the search result content" with `items: {type: string}`.
- `results[].highlightScores` was "Removed May 1, 2026. Use `results[].highlights` without scores."
- The request `highlights` is `boolean` or `{query, verbosity (beta), dynamic (beta), maxCharacters (1–1,000,000; "total length of highlight text returned per URL"; "Not compatible with highlights.dynamic"), numSentences (deprecated; "mapped to a character budget of about 1333 characters per sentence"), highlightsPerUrl (deprecated; "Currently ignored")}`.
- `query` is a "Custom query that guides which highlights the LLM picks". The Contents quickstart recommends passing `query` "when using Contents".
- `summary` is `{query, schema}` and returns "Summary of the webpage" as a string.
- `contents.context` and the response `context` are deprecated ("Combined context string").
- For the deprecated `POST /context`: "When replacing `tokensNum`, enforce the total token budget in your application. `maxCharacters` is a per-result character limit", and "`maxCharacters` limits characters per result, not tokens across results".
- "`highlights`, `text`, and `summary` can be combined in one request, but each view is billed separately."

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/get-contents.md` (OpenAPI), `https://exa.ai/docs/reference/deprecations.md`, `https://exa.ai/docs/search/best-practices.md`, `https://exa.ai/docs/contents/quickstart.md`, `https://exa.ai/docs/search/data/code.md`.
**Retrieved:** 2026-11-30T00:09:50Z (four pages); 2026-11-30T00:14:27Z (`code.md`)
**Implication for the spec:**
- The `compat` serialiser emits strings only. Locators and scores are `extended`.
- Character budgets are the wire unit. Token budgets are internal (packs) and the client's job externally.
- On Contents a missing `query` needs a defined behaviour (D4: query-less lead highlights).

**Outline delta:** CONFIRMS `11_B1` D14 rows and `03_A3` F16.

### F5 — Passage-level evidence ranks long documents: score windows independently and take the first, the best or the sum; the best passage wins on news, while the first passage wins on web descriptions

**Claim:**
- Dai & Callan "split a document into overlapping passages", score each independently, and take "the score of the first passage (BERT-FirstP), the best passage (BERT-MaxP), or the sum of all passage scores (BERT-SumP)".
- On ClueWeb09-B, passages are "a 150-word sliding window with a stride of 75 words", and "document titles are added to the beginning of each passage".
- In their Table 2 (nDCG@20), MaxP leads on Robust04 (0.469 title / 0.529 description). On ClueWeb09-B descriptions FirstP scores 0.272 against MaxP's 0.262.

**Status:** VERIFIED
**Evidence class:** E4 (paper, SIGIR 2019; arXiv 2019-05-22)
**Evidence:** `https://export.arxiv.org/api/query?id_list=1905.09217` (metadata); `https://ar5iv.labs.arxiv.org/html/1905.09217` (full text).
**Retrieved:** 2026-11-30T00:10:50Z; 2026-11-30T00:11:10Z
**Implication for the spec:**
- Window scoring with a title header is a validated off-the-shelf recipe (our header = title ⊕ heading path).
- Web pages carry **lead bias**, so the prefilter always keeps the lead window, and the relevance-sized fallback prefers it (D2).
- MaxP over windows is the document-level aggregate already used for T0 vectors (`36_G2` D4). H5 uses window scores for selection, not for ranking.

**Outline delta:** EXTENDS `36_G2` D4 (the same evidence family, applied to highlights).

### F6 — Lexical highlighters score sentences as miniature documents with BM25 and a position norm, return leading passages when nothing matches, and cap analysed text

**Claim:**
- Lucene's UnifiedHighlighter "treats the single original document as the whole corpus, and then scores individual passages as if they were documents in this corpus". By default it breaks passages with a sentence `BreakIterator` (`getSentenceInstance(Locale.ROOT)`).
- `PassageScorer` computes "norm(int) * ∑ (weight(int, int) * tf(int, int)). The default implementation is norm(int) * BM25", with defaults "k1 = 1.2, b = 0.75". `norm(passageStart)` normalises "a passage according to its position in the document".
- `getMaxNoHighlightPassages` "Returns the number of leading passages … when no highlights could be found".
- Elasticsearch's unified highlighter "breaks the text into sentences and uses the BM25 algorithm to score individual sentences". Offsets come from postings, term vectors or re-analysis. Plain highlighting is capped at 1,000,000 analysed characters (`index.highlight.max_analyzed_offset`). ES also ships a separate "semantic highlighter" for semantic fields, based on "semantic similarity to the query".
- Vespa's dynamic snippets are configured in bytes (example: `max_matches` 2, `length` 1000, `min_length` 300).

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs and javadoc)
**Evidence:** `https://lucene.apache.org/core/9_11_1/highlighter/org/apache/lucene/search/uhighlight/UnifiedHighlighter.html`, `…/PassageScorer.html`; `https://www.elastic.co/docs/reference/elasticsearch/rest-apis/highlighting`; `https://docs.vespa.ai/en/querying/document-summaries.html`.
**Retrieved:** 2026-11-30T00:12:05Z
**Implication for the spec:**
- The CPU prefilter is the proven lexical highlighter, applied to units (D2).
- It doubles as the **degraded highlight path** when the GPU pool browns out (D11).
- "Leading passages when nothing matches" is the industry precedent for our query-less and no-match fallback (D4).
- Per-document analysis caps exist in every engine. Ours are the window caps (D3).

**Outline delta:** EXTENDS HD-3 (a lexical component on the hydration path).

### F7 — Chunking: semantic chunking is not consistently better than fixed-size sentence chunks on real documents; propositions help retrieval but need a fine-tuned LLM segmenter; vendor defaults are large overlapping token windows

**Claim:**
- "Is Semantic Chunking Worth the Computational Cost?" concludes that "the computational costs associated with semantic chunking are not justified by consistent performance gains". Semantic chunkers won mainly on artificially "stitched" documents. On evidence retrieval the "Fixed-size Chunker performed best on 3 out of 5 datasets", and its baseline splits "based on a predefined … number of sentences per chunk" with overlapping sentences.
- Dense X Retrieval finds that "retrieval unit choice significantly impacts" performance and that propositions do best. But its Propositionizer is a fine-tuned Flan-T5-large, distilled from GPT-4 output.
- OpenAI's file search defaults to 800-token chunks with a 400-token overlap ("`max_chunk_size_tokens` must be between 100 and 4096").

**Status:** VERIFIED
**Evidence class:** E4 (papers 2024-10-16, 2023-12-11; vendor docs, living)
**Evidence:** `https://ar5iv.labs.arxiv.org/html/2410.13070`; `https://ar5iv.labs.arxiv.org/html/2312.06648` (plus arXiv API metadata for both); `https://developers.openai.com/api/docs/guides/retrieval`.
**Retrieved:** 2026-11-30T00:10:50Z–00:11:10Z (papers); 2026-11-30T00:14:09Z (vendor)
**Implication for the spec:**
- Units are deterministic and sentence-aligned on structural boundaries (blocks). No embedding-similarity chunker (no consistent gain, a model on the ingest path).
- No propositions: that is a trained segmenter (HD-9) and an LLM pass over 10¹¹ documents.
- Large overlapping windows suit retrieval chunks, but they are wrong for excerpts that must fit 500 characters. That is why units are small and windows are packed per consumer (D1).

**Outline delta:** CONFIRMS `36_G2` D4's rejection of propositions; EXTENDS it to the highlight path.

### F8 — Readers use long contexts poorly: middle positions lose, more documents saturate early, and selective compression keeps quality at a few percent of the tokens

**Claim:**
- Lost in the Middle: "performance is often highest when relevant information occurs at the beginning or end of the input context, and significantly degrades when models must access relevant information in the middle". With the evidence in the middle, GPT-3.5-Turbo did worse than closed-book (56.1%). "Using more than 20 retrieved documents only marginally improves reader performance (∼1.5% for GPT-3.5-Turbo and ∼1% for Claude-1.3)."
- RECOMP compresses retrieved documents with extractive or abstractive compressors to "a compression rate of as low as 6% with minimal loss in performance". It performs "selective augmentation by generating an empty summary when the retrieved documents are irrelevant or unhelpful".
- LongLLMLingua reports "up to 21.4% with around 4x fewer tokens" on NaturalQuestions and a "document reordering mechanism" to "reduce information loss in the middle".

**Status:** VERIFIED (each claim on its own paper's evaluation; models dated 2023)
**Evidence class:** E4
**Evidence:** `https://ar5iv.labs.arxiv.org/html/2307.03172`, `…/2310.04408`, `…/2310.06839` (plus arXiv API metadata).
**Retrieved:** 2026-11-30T00:10:50Z; 2026-11-30T00:11:10Z
**Implication for the spec:**
- Context packs allocate by marginal value under a budget.
- Packs may give an item nothing (selective augmentation) and keep the strongest evidence first.
- Packs never pad a budget just because it is available (D8).
- Reordering is an option behind K1, not a default (determinism and interpretability).

**Outline delta:** EXTENDS DI-128 (context budgeting) with the measured reasons.

### F9 — Citation APIs guarantee valid pointers by citing provided blocks: chunking sets the minimum citation granularity, and cited text is extracted by the API, not generated

**Claim:**
- Anthropic's citations feature says document contents are "chunked" to define "the minimum granularity of possible citations". Plain text and PDFs are chunked into sentences. "Custom content documents" use "your content blocks as they are", with citations given as "content block index range (0-indexed)".
- Citations "are guaranteed to contain valid pointers to the provided documents", and `cited_text` "does not count toward your output tokens".
- For RAG chunks the docs advise: "put each RAG chunk into a plain text document" to cite sentences, or use custom content to control granularity.

**Status:** VERIFIED
**Evidence class:** E4 (vendor docs, living)
**Evidence:** `https://platform.claude.com/docs/en/build-with-claude/citations` (redirected from `docs.anthropic.com`), read on chunking, document types and the response format.
**Retrieved:** 2026-11-30T00:12:05Z
**Implication for the spec:**
- Context-pack segments are the citation unit. The LLM cites a `cite_id` (and optionally a quote), and the server resolves it to locators and verifies any quote against the segment text (CT-H5-05 `resolve`).
- Pointer validity is therefore a server property, not a model behaviour. This is INV-5's "citations ⊆ hydrated results" made mechanical (D8).
- Where the LLM provider offers block-indexed citations, segments map one-to-one to blocks (I4/I1 choice).

**Outline delta:** EXTENDS INV-5's test.

### F10 — Two standards bound the provenance and segmentation design: text fragments for deep links, and Unicode sentence boundaries that "should" be tailored

**Claim:**
- URL Fragment Text Directives (Draft Community Group Report, 2023-12-13) define `#:~:text=[prefix-,]start[,end][,-suffix]`. `start,end` matches "the first instance of 'an example' until the following first instance of 'text fragment'". Context terms "disambiguate the target text fragment", and matching can require word boundaries.
- UAX #29 (Unicode 18.0.0, 2026-09-01): "Plain text provides inadequate information for determining good sentence boundaries. Periods can signal the end of a sentence, indicate abbreviations, or be used for decimal points". The default rules are a baseline that "more sophisticated implementations can and should tailor", documenting the tailoring "in the form of a profile".

**Status:** VERIFIED
**Evidence class:** E4 (standards)
**Evidence:** `https://wicg.github.io/scroll-to-text-fragment/`; `https://www.unicode.org/reports/tr29/` (tr29-49).
**Retrieved:** 2026-11-30T00:12:05Z
**Implication for the spec:**
- The text-fragment link is built from the rendered highlight with prefix and suffix context. It is best-effort, because it is evaluated against the **live** page, not our observation (D7).
- The segmenter's Unicode version and tailoring profile are part of `seg_def_digest` (INV-2). A Unicode upgrade is a definition change with a backfill, not a silent drift.

**Outline delta:** EXTENDS `21_D1` D12 (locators) with a client-usable deep link.

### F11 — Publisher snippet controls exist and now name AI inputs: `nosnippet`, `max-snippet:[n]` and `data-nosnippet`

**Claim:**
- Google's robots meta documentation (last updated 2026-03-24) says `nosnippet` means "Do not show a text snippet … This applies to all forms of search results (at Google: web search, Google Images, Discover, AI Overviews, AI Mode) and will also prevent the content from being used as a direct input for AI Overviews and AI Mode".
- `max-snippet: [number]` uses "a maximum of [number] characters as a textual snippet" and "will also limit how much of the content may be used as a direct input". 0 is equivalent to `nosnippet`, and −1 means no limit.
- `data-nosnippet` excludes "certain sections". "Conflicting rules favor the most restrictive."

**Status:** VERIFIED (Google's own policy; whether Exa honours these is UNKNOWN)
**Evidence class:** E4 (search-engine documentation; used as a standard of practice, not as Exa evidence)
**Evidence:** `https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag`.
**Retrieved:** 2026-11-30T00:13:52Z
**Implication for the spec:**
- D1 must record these signals per block and per page.
- H5 applies a **snippet policy** to query-dependent excerpts (highlights, summaries, packs).
- Whether full `text` is restricted is a policy question for the operator (q_candidate 1; D12).

**Outline delta:** EXTENDS `14_B3` D11 (removal bases) with a display-restriction class that is not removal.

### F12 — Our analysis: the worksheet's highlight GPU line undercounts by ≈ 50%, and the lever is windows per request

**Claim:**
- `highlight_tokens_per_s` = requests × 10 × `tokens_per_doc` counts document tokens only. A cross-encoder pair also carries the query and a context header. With 256-position pairs that is 1.45× the document tokens, plus ceiling effects (≥ 1 window per short page).
- Contents highlights are absent from the formula.
- Corrected: ≈ 8.2 busy GPUs vs 5.5 (§1.3). The worst case per request is bounded at one L-pool batch by the 128-window cap.

**Status:** VERIFIED (arithmetic on worksheet rows; the length distribution is assumed)
**Evidence class:** E5
**Evidence:** `docs/design/capacity/capacity.py` (the `highlight_requests_per_s`, `highlight_tokens_per_s` and `read_gpu_light` formulas), `capacity_output.md`, `26_E3` D4; this note §1.2–§1.3.
**Retrieved:** n/a (repository files read 2026-11-30)
**Implication for the spec:** worksheet deltas (pair tokens, Contents highlights, caps). E3's L sub-pool grows by ≈ 11–12 GPUs at its rule.
**Outline delta:** CORRECTS `13_B2` §4.5 (the highlight term); EXTENDS `26_E3` D4.

### F13 — Our analysis: one unit layer removes three granularity conflicts and makes every downstream reference the same kind of object

**Claim:** Upstream notes left four granularities unrelated:
- D1's blocks (the locator space);
- G2's 448-token T0 passage windows (`36_G2` §6.2);
- B2's 256-token highlight passages (`passage_tokens`);
- the evidence spans F2 and I1 cite.

G3's best-slot hint therefore points into a window space highlights do not use. Units (sentence-aligned, block-bounded) are the common refinement. Every consumer's window is a contiguous unit range, so a hint, a highlight, an evidence span and a citation are all `(content_key, seg_def, [u_from, u_to))` plus D1 locators.

**Status:** VERIFIED (consistency analysis over the upstream notes)
**Evidence class:** E5
**Evidence:** `21_D1` §5, D12; `36_G2` §6.2, D4; `37_G3` (best slot); `13_B2` D5; `25_E2` derivation DAG (`passages` → passage vectors, highlights).
**Retrieved:** n/a (repository files read 2026-11-30)
**Implication for the spec:** CT-H5-01 is the shared vocabulary. G2 snaps its window boundaries to units.
**Outline delta:** RESOLVES OQ-D1-8; REFINES `36_G2` D4 (window boundaries).

**Attempted, not used.** Carbonell & Goldstein's MMR paper (SIGIR 1998) was fetched from `https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf` at 2026-11-30T00:12:05Z (HTTP 200, a 2-page image-only PDF; no extractable text with the tools available). The ACM copy at 2026-11-30T00:13:41Z returned **HTTP 403**, and the Semantic Scholar record (00:13:32Z) has its abstract elided. Status **INACCESSIBLE**. The redundancy penalty in D5/D8 is therefore argued from Exa's disclosed behaviour (F2) and our own analysis, not from MMR.

---

## 5. Design: hydration, highlights and context on one page

```
 INGEST (E2 executes H5's definition; CPU; deterministic)
   content_doc (D1 IR, blocks) ─▶ passages = segment(blocks, seg_def) ─▶ units[] (+ nosnippet flags)
                                     └─▶ G2 packs T0 windows (g2-t0, 448+48) from units → passage vectors

 READ PATH (H2 plan; one read set {R, K_R, C, E, M})
 H3 FusedCandidateList ─▶ H4 rerank (light window per candidate = WindowPlan rr-light) ─▶ ranked k + 5
        │                         └── window scores memoised (window_id, q, model) ──────────────┐
        ▼                                                                                          │
 ┌──────────────────────────── H5 Hydrate (composite node; ≈ 15–35 ms p50) ─────────────────────┐ │
 │ 1 READ      record(obs_id) = IR + units + display meta  (memo hit from rerank reads)          │ │
 │ 2 DENY      re-check at the current epoch (INV-4) ─────────────── drop → backfill from tail   │ │
 │ 3 POSTCHK   sub-day date bound · served-URL domain · Snapshot version · band-1 containment    │ │
 │             (QC-02 literal ∈ stored text) ─────────────── drop/demote → backfill + notice     │ │
 │ 4 REPLACE   maxAgeHours → C6 live fetch → D1 extract + segment at read time (same libs)       │ │
 │ 5 RENDER    D1 TextRendering(text opts, renderer_version from the read set)                   │ │
 │ 6 HIGHLIGHT pack windows (hl-256) ─▶ prefilter ≤ 24/doc, ≤ 128/req (CPU BM25 + lead + hint)  │ │
 │             ─▶ score on L pool (light cross-encoder, role `highlight` in M) ◀── memo ─────────┘ │
 │             ─▶ calibrate p ─▶ select (per-URL relevance | per-URL budget | shared, C1)         │
 │             ─▶ trim to whole units ─▶ render_highlight ─▶ locators + text fragment            │
 │ 7 SUMMARY   (separate Summarize node) query-focused input ─▶ I4 gateway ─▶ validate schema   │
 │ 8 ENTITIES  entity-link view @R + F5 @K_R ─▶ entities[] (licence flags, disputes→extended)   │
 │ 9 EMIT      results + provenance (extended) · notices · metering facts · impressions (C2)    │
 └─────────────────────────────────────────────────────────────────────────────────────────────┘
        ▼                                         ▼
 Serialize{compat | extended}            ContextPack builder (CT-H5-05) ─▶ I1 / I2 / I3 / I5 / synthesis
                                          budget in consumer tokens · rank order · cite ids · resolve()
 Contents: per URL in parallel: head@C or live ─▶ steps 1, 2, 4–9 (query = highlights.query, else lead)
```

```mermaid
flowchart LR
  CD[content_doc IR] --> PU[passages: units]
  PU --> G2W[G2 T0 windows]
  PU --> WP[WindowPlan]
  R4[H4 ranked k+5] --> RD[read by obs_id]
  RD --> DN[deny re-check]
  DN --> PC[post-checks + containment]
  PC --> LF{maxAgeHours?}
  LF -->|yes| LV[C6 live fetch + read-time segment]
  LF -->|no| RN[render]
  LV --> RN
  RN --> HL[highlights: prefilter, score, select]
  WP --> HL
  HL --> SM[summary via I4]
  HL --> EN[entities at K_R]
  SM --> OUT[results + provenance]
  EN --> OUT
  HL --> CP[ContextPack]
  CP --> AG[I1 / I2 / I3 / I5]
```

**Per-surface and per-tier profiles (PROPOSED starting values; K1 gates them).**

| Surface · tier | Highlight query | Windows/doc · /request | Default sizing (`true`) | `maxCharacters` | `dynamic` / `verbosity` | Summary | Budget p50 / cap |
|---|---|---|---|---|---|---|---|
| Search `lite` | `highlights.query` ?? `query` | 12 · 64 | relevance-sized ≤ 3,000 chars/URL | hard cap per URL | C1 (selection-only, cheap) | not allowed (allow-list) | 40 / 120 ms |
| Search `auto` | same | 24 · 128 | relevance-sized ≤ 5,000 chars/URL | hard cap per URL | C1 shared budget; `verbosity` low/med/high → 6k / 12k / 24k chars shared | one LLM call per result | 100 / 400 ms (summary separate) |
| deep-lite / deep (final results) | the request query | 24 · 128 | as `auto` | as `auto` | as `auto` | as `auto` | per iteration, inside the loop deadline |
| deep loops (per iteration) | the iteration's sub-query | 24 · 128 | — (internal) | — | ContextPack, loop-set budget | — | inside `Expand` |
| Answer (I1) | the question | 24 · 128 | — (internal) | — | ContextPack for the model class's input budget | — | inside Answer's 2 s p50 |
| Contents (per URL) | `highlights.query`; else **query-less lead** (title ⊕ description as pseudo-query; cached per `content_key`) | 24 · 24 | relevance-sized ≤ 5,000 | hard cap | C1 across URLs of the request | one LLM call per page | + 100 / 250 ms |
| Find Similar (C1) | query-less lead | 24 · 128 | as Contents | hard cap | — | as Search | — |
| Snapshot (C2) | as the surface | as the surface | on the version ≤ t (lazy re-parse, read-time segment) | as the surface | as the surface | as the surface | + re-parse time |

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 One unit layer, many windows

**Mechanism.**
- A highlight needs small, boundary-respecting pieces: an answer is often one sentence, a table row or a code line, and 500 characters is ≈ 110 tokens.
- A cross-encoder needs a context-bearing window of a few hundred positions. A T0 passage vector needs 448 tokens. A citation needs a stable span.
- These are the same document cut at different resolutions, so H5 stores the finest structural resolution that every consumer can reassemble from: units. Each consumer packs units into its own windows.
- Packing is a linear greedy pass. Add units in document order while `text_tokens + unit.est_tokens ≤ limit`. Never start a window inside a table without repeating the table's header row into the window header. Never split a code-lines unit. Windows do not overlap.
- An answer that straddles a window boundary is handled by **edge extension** at selection time (§6.3), not by overlapping windows, which would cost 2× GPU. Exa's 2024 sliding windows (F3) are the overlapping alternative.

**Why at ingest.** Segmentation is cheap to compute at read time (≈ 0.2 ms per doc), but storing it gives four things:
1. One definition shared with G2's T0 passage vectors, which are built at ingest anyway (`25_E2`).
2. A stable unit space that F2 evidence, H5 highlights and I1 citations can name.
3. An INV-2 artifact whose definition changes are explicit backfills (Unicode tailoring is a profile, F10).
4. No per-read CPU on the hot path.

The same library runs at read time for live and Snapshot content, so the outputs are identical by construction.

**Invariant.** INV-2 (the units artifact is a pure function of `content_key` and `seg_def`); INV-5 (every excerpt is a unit range with locators).
**Decision.** D1, D3.

### 6.2 Window geometry and the GPU envelope

**Mechanism.**
- The off-the-shelf light cross-encoder takes ≤ 512 positions (`tokens_light_pair` note). B2 and E3 size it at 256 per pair.
- At 256 positions the split is query ≤ 48 (the mean query is 32 tokens; agent queries average 7.6–12.7 terms, `query_tokens`), header ≤ 32 (title plus the nearest heading path, the Dai & Callan title prepend, F5) and window text ≤ 176 (≈ 790 characters at 4.5 B/token).
- A window is therefore about one and a half typical highlights. That is small enough for selection to be precise, and large enough for the scorer to see context.
- GPU per request is linear in windows (§1.3), so two caps bound it:
  - **per document 24** (≈ 4,200 text tokens of the most promising regions);
  - **per request 128** (= 32,768 pair tokens = one L-pool batch, `26_E3` D4).
- With σ = 1.0, 95% of documents never meet the per-document cap. The 5% that do are long references, specs and papers, the pages where Exa reports the largest gap (F1).
- If a request would exceed 128, windows are allocated in proportion to each result's capped count, with ≥ 4 per result, deterministically.

**Invariant.** Highlight GPU per request ≤ one batch, so a single pathological page cannot starve the pool (INV-H5-e, proposed).
**Decision.** D3.

### 6.3 Two-stage selection: CPU prefilter, GPU score, CPU fit

**Mechanism.**
1. **Prefilter** (only when a document has > 24 windows, or for H4's one-window-per-candidate choice). Score each window by:
   - BM25 over its units, with the document as the corpus (Lucene's mini-document model, k1 1.2, b 0.75; F6);
   - + a lead prior for window 0 (FirstP, F5);
   - + a heading-path match;
   - + G3's best-slot hint (T0: the window whose units intersect the hinted range);
   - + exact literal containment for QC-02.

   Keep window 0, the hinted window and the top windows by score, up to the cap. The recall loss is measured by K1 as "best-window recall@24" against unpruned scoring on a sample (REQ-H5-08).
2. **Score.** Send `(query, header ⊕ window text)` pairs to the L sub-pool with role `highlight`. Pairs already scored by H4's light stage for this query and model are memo hits.
3. **Calibrate.** Map logits to `p = σ(a·logit + b)` with per-model Platt parameters stored in M. Without calibration, every threshold below would drift on a model swap.
4. **Fit.** Within a chosen window, keep the best contiguous run of units. The unit-level score is the window's `p` plus a CPU tie-break on query-term and number/entity overlap.
   - **Edge extension:** when the best unit sits at a window edge and the neighbouring window's adjacent unit shares query terms, it may be appended if the budget allows.
   - Adjacent selected units merge into one highlight string.
   - A unit larger than the remaining budget is cut at its last sentence boundary that fits, else at the last word boundary. **No ellipsis or other characters are inserted**, so highlights stay verbatim (INV-H5-a).
5. **Order.** Highlights within a result are ordered by `p` descending, ties by document position. (Exa's ordering is UNKNOWN, OQ-H5-2. Callers that read `highlights[0]` get the best.)

**Invariant.** INV-H5-a (verbatim, unit-aligned excerpts); INV-H5-d (hidden text is never a candidate: hidden blocks produce no units, which also closes the hidden-text prompt-injection channel, `21_D1` §7.8).
**Decision.** D2, D4.

### 6.4 Sizing semantics

**Mechanism.**

| Request | Selection rule (PROPOSED) | Exact contract points |
|---|---|---|
| `true` | all units of windows with `p ≥ 0.5` and `logit ≥ best − Δ` (Δ = 2.0), best first, ≤ B_true (auto 5,000, lite 3,000 chars per URL); if none qualifies, the best window's best unit run trimmed to ≤ 600 chars | "Exa chooses how much text to return from each result based on its relevance" (F1); lengths vary by result (`03_A3` p12: 252 vs 4,942 chars) |
| `{maxCharacters: B}` | best first while `p ≥ 0.05`, until the next unit would exceed B; always ≥ 1 unit (trimmed if needed); never more than B characters in total | per-URL total, 1–1,000,000 (F4) |
| `{numSentences: n}` | as `maxCharacters = 1,333 × n` + `LEGACY_VALUE` warning (extended) | "about 1333 characters per sentence" (F4) |
| `{highlightsPerUrl}` | ignored + `IGNORED_FIELD` | "Currently ignored" (F4) |
| `{verbosity: low \| medium \| high}` (C1, beta) | per-URL B = 1,000 / 2,500 / 5,000; with `dynamic`, a shared B = 6,000 / 12,000 / 24,000 | beta header; incompatible with `maxCharacters` → `400 INVALID_REQUEST` (F2) |
| `{dynamic: true}` (C1, beta) | the shared allocator (§6.5), default B = 12,000 shared | "Not compatible with maxCharacters" (F2) |
| Contents without `query` | query-less lead: pseudo-query = title ⊕ meta description; window 0 forced; cached per `(content_key, M, options)` | Contents recommends a `query` (F4); behaviour without one is UNKNOWN at Exa |

**Why relevance-sizing needs calibration.** "Return more from relevant pages" is a statement about absolute relevance. A threshold on raw logits ties the product's lengths to one model's scale. Platt parameters per model id make B_true behave the same across a model swap, and K1 gates the swap on the length distribution and on quality (REQ-H5-11).

**Decision.** D4.

### 6.5 Dynamic Highlights as a shared-budget allocator

**Mechanism.**
- **Candidates:** every scored window of every result (≤ 128).
- **Value** `v = p × ρ(rank) × novelty`:
  - `ρ(rank) = 1 / (1 + 0.15 (rank − 1))` (PROPOSED);
  - `novelty = 1 − max_j J5(window, selected_j)`, where J5 is the Jaccard overlap of word 5-gram shingle sets, with numbers normalised.
- **Cost:** characters.
- **Pass 1 (coverage):** the best window of each of the top 3 results, if its `p ≥ 0.5`.
- **Pass 2:** greedy by `v / chars`, recomputing novelty after each pick, until the budget is spent or `v` falls below the floor (`p ≥ 0.2`).
- A result may end with `highlights: []`. That is the "fewer (or none)" behaviour (F2), and RECOMP's selective augmentation (F8).
- Everything runs in integers (u16 values, u32 costs) with a total tie order `(rank, u_from)`, so it is deterministic.
- **Cost:** CPU, ≈ 128 × 20 Jaccard comparisons over small shingle sets per request, well under 1 ms.

**Alternative (Exa's mechanism).**
- A single forward pass over the concatenated results (≈ 13k tokens) with token-level selection (F2).
- It sees cross-document context the allocator cannot, for example "this page repeats that one in other words".
- It costs 30–47× the GPU (§1.3) and needs a long-context sub-pool (`26_E3` D4 LC).
- It also needs a trained token-selection model. An off-the-shelf equivalent would be an LLM asked to quote spans, which is slower and needs a second quote-verification pass.
- It is a C2 option gated by K1 on a shared-budget quality slice (REQ-H5-13).

**Invariant.** The shared total ≤ B. Determinism as in §6.11.
**Decision.** D5.

### 6.6 Hydration order: correctness first, then content

**Mechanism.**
1. **Read.** H4 hands over k + 5 ranked items. Each item's `obs_id` is R's indexed observation (`doc→obs` view), so the reads are memo hits from rerank (`41_H2` DD2). The record holds IR, units and display metadata (the E1 delta, CF-H5-1).
2. **Deny re-check.** Run against the current epoch, after the read (`41_H2` rule 4; INV-4). A suppressed item is dropped silently: the per-item non-disclosure rule from `14_B3` D11 applies, so no notice names it.
3. **Post-checks** (`38_G4`):
   - a `publishedDate` bound with a sub-day time is checked on the hydrated `t_pub`;
   - the served URL is re-checked against domain filters;
   - on Snapshot, date and domain predicates are re-applied to the returned version (`SNAPSHOT_FILTERED`);
   - for QC-02 band 1, the literal must be present in the stored text (`42_H3` D8). A failure demotes the key to band 2. If band 1 empties, the response carries `RESTRICTIONS_RELAXED`.
4. **Backfill.** Any drop is replaced from the tail in rank order. The tail items were already read and reranked, so no extra GPU or GET is spent. If the tail runs out, fewer than k results are returned with `PARTIAL_RESULTS` only when retrieval was partial; a short list is otherwise a legitimate outcome.
5. **Live replacement.** With `maxAgeHours`, if the indexed observation's `t_fetch` is too old, C6 fetches live, and D1 and the segmenter run at read time. Text, highlights and summary then all come from the live observation (INV-11's disclosed exception; `contentOrigin: live_fetch`). Ranking is unchanged (`11_B1` D9). On fetch failure with `N > 0`, keep the indexed content and emit `STALE_CONTENT`. With `0`, the result is omitted with a notice (`11_B1` D10 row 8b).
6. **Render → highlights → summary → entities**, as in §5.

**Invariant.** INV-4 (nothing suppressed is returned or quoted, including in packs and summaries); INV-11 (per-result agreement); INV-20 (post-checks only ever remove).
**Decision.** D6.

### 6.7 Provenance that survives renderers and pages that change

**Mechanism.**
- Each highlight's `spans[]` lists the D1 locators of its units, `{content_key, block_id, start, end}`. These are block-relative, so a renderer release does not change them (`21_D1` D12).
- The lineage chain is: response `x-<P>-release` → R → `doc→obs` → `obs_id` → `content_key` (D1 definition digest) → `seg_def_digest` → the highlight model id in M.
- A K1 audit re-renders each sampled highlight from its locators and compares bytes (REQ-H5-15).
- The **text-fragment link** is built from the rendered highlight: `start` = its first ≤ 6 words, `end` = its last ≤ 6 words, and `prefix`/`suffix` = up to 3 words of neighbouring text when `start` is not unique in the rendered document. It is emitted only when the observation's text is the shared head, or the URL's newest observation, so a link is likely to resolve. It is labelled best-effort: the browser matches against the live page (F10).
- `compat` carries none of this (INV-18). `extended` carries CT-H5-07.

**Invariant.** INV-5 (every excerpt resolves); INV-H5-c (proposed: every highlight and pack segment has ≥ 1 locator, and the locators reproduce its text).
**Decision.** D7.

### 6.8 Context packs for agent consumers

**Mechanism.**
- **The budget is in the consumer's tokens.** I1/I2/I5 pass `{tokens, tokenizer_id}`. When the tokenizer is self-hosted or known, H5 counts exactly. Otherwise it estimates at a conservative 3.5 characters per token (E5) and records the estimate.
- **Candidates** are the scored windows of the ranked results (the same scores as highlights, one memo).
- **Allocation** runs §6.5's allocator, with cost in tokens and an extra per-item overhead (≈ 24 tokens for the citation header: title, URL, date).
- **Order:** items by rank, strongest first (primacy, F8). Segments inside an item follow document order, for readability. A "sandwich" reorder (best first and last) is a K1-gated policy option, not a default.
- **Cite ids** are short and stable within the pack (`[1]`…`[n]`, plus `[n.m]` for segments). The synthesis engine cites ids. `resolve(cite_id, quote?)` returns the URL and locators, and checks that a quoted string occurs verbatim in that segment. A failed verification drops the citation and flags it to I1's grounding check (F9).
- **Untrusted text.** Segment text is wrapped in delimiters with provenance. The pack never interleaves page text with instructions. Hidden text never enters, because there are no units for it.
- **`contents.context` (deprecated, compat C1)** is the pack serialised as one string, results separated by a header line, with `maxCharacters` as the budget in characters.
- **Code context (I5)** uses policy `code`: code-lines units are kept whole, and the version metadata enters the item header. I5 owns the policy values.

**Invariant.** INV-5 (citations ⊆ pack ⊆ hydrated results); INV-4 (packs are built after the deny re-check); the pack is a pure function of its key (INV-2), so a job step replays it identically.
**Decision.** D8.

### 6.9 Summaries

**Mechanism.**
- **One LLM call per page** (F4), through CT-I4-1 with model class `summary`, the request's owner, a reservation (INV-6) and the remaining deadline.
- **Input:** a page ≤ `summary_input_tokens` (PROPOSED 6,000) is sent whole in `compact` rendering. A longer page gets the lead window, then the top windows by the highlight scorer for `summary.query` (or the query-less lead), in document order, up to the budget. That is query-focused truncation instead of head truncation (F1: answers buried in long pages).
- **Schema:** validated against the request's JSON schema; one retry with the validation error. A second failure omits the summary, adds a `SUMMARY_FAILED` warning in `extended`, and leaves the page unbilled for the summary unit.
- **Compliance:** HIPAA-like profiles refuse summaries (`11_B1` D10 row 17). ZDR passes through I4's ZDR-eligible deployments only.
- **Caching:** none across requests at C0 (I4 DD6). Exact repeats hit H2's result cache. Job retries hit I4's step memo.

**Invariant.** INV-6, INV-8, INV-11 (a summary comes from the same observation as the text and highlights).
**Decision.** D9.

### 6.10 What is cached, where, and why

| Cache | Owner | Key | Scope · TTL | Removal | Status |
|---|---|---|---|---|---|
| Content record cache (NVMe/RAM in front of object storage) | E1 | `(obs_id, extractor artifact)` | region; LRU | deny at read; purge by RM2 | existing (`24_E1` D7; B2 D10) |
| Request memo: content reads, window scores, packs | H2 (mechanism), H5 (keys) | `(op, params, inputs)` under one read set | one request | n/a (one epoch) | REQ-H2-14 + this note |
| Exact-repeat result cache (includes highlights and summaries) | H2 | normalised request + tenant + R + freshness | tenant · ≤ 600 s (60–120 s effective) | deny re-check at read; a hit with a suppressed member is a miss | `41_H2` D9 |
| Query-less highlights | H5 | `(content_key, seg_def, M, options)` | region, shared (public content only; no tenant input) · ≤ 24 h | deny at read; TTL ≪ RM2 30 d | D10 |
| Query-dependent highlights across requests | — | — | **none at C0** | — | D10 (Exa "not cached!", F1) |
| Summaries across requests | — | — | **none at C0** | — | D9 (I4 DD6) |
| Context packs | I4 step memo (jobs); request memo | `pack_id` | job · job lifetime; request | built post-deny; job replays re-check deny | D8 |

**Why so little.** Highlight GPU is ≈ 8 GPUs (§1.3), so a cross-request cache would save a few GPUs at the cost of a tenant-keyed store, a removal path and a key over query text (ZDR-sensitive). Exact repeats are already absorbed by the result cache. Query-less highlights have no tenant input and are a pure function of public content, so sharing them leaks nothing tenant-specific.

**Invariant.** INV-4 on every cache, and TTL ≤ 24 h, far inside RM2's 30-day purge, so no cache needs its own purge walk.
**Decision.** D10.

### 6.11 Determinism

**Mechanism.**
- GPU kernels are batch-dependent, so logits can wobble in the last bits.
- Selection quantises calibrated scores to 1/256 before any comparison and breaks ties by `(rank, u_from)`. Thresholds compare integers, and the shared allocator uses integer arithmetic.
- Identical inputs (same read set, query, options, M) then give identical highlights, except in the rare case where a quantisation boundary itself is crossed. That is why `11_B1` D9's content stability is a SHOULD for highlights, not a MUST.
- Summaries carry no guarantee (`11_B1` D9).

**Decision.** D13.

### 6.12 Publisher snippet controls

**Mechanism.**
- `nosnippet`, `max-snippet:[n]` and `data-nosnippet` are publisher statements about excerpts, and they now explicitly name AI inputs (F11).
- D1 records them (a page flag, `max_snippet_chars`, and a block flag that units inherit).
- H5 applies a **snippet policy** to query-dependent excerpts (highlights, packs, summaries):
  - `honour` (default, PROPOSED): `nosnippet` → no highlights and no summary for that result, with `extended` reason `SNIPPET_RESTRICTED`; `max-snippet:n` → per-URL B = min(B, n); `data-nosnippet` units are never candidates. "Most restrictive wins" (F11).
  - `record_only`.
- Whether full `text` on Contents is also restricted, and whether a restricted page may still feed a context pack, are operator policy (q_candidate 1). Exa's behaviour is UNKNOWN.

**Decision.** D12.

---

## 7. Decisions

Every decision is **PROPOSED (E5)** inside the frozen HLD v1 frame.

### D1 — Segmentation is an ingest-time column of block-bounded, sentence-aligned units; windows are packed per consumer at read time

**Decision:**
- `passages` (CT-H5-01) is computed by E2 from `content_doc` with a versioned segmenter (UAX #29 default rules plus a documented tailoring profile, F10) and `unit_policy@1` (§3).
- Hidden blocks produce no units.
- Windows for the highlight scorer, H4's light stage and G2's T0 vectors are packed from units at read time (G2: at ingest) by CT-H5-02 profiles.
- The same library runs at read time on live-fetched and Snapshot content.

**Evidence class:** E5 on E4 (F7, F10, F13) and E1 (F3)
**Options considered:**
- (a) store fixed 256-token passages (B2's assumption);
- (b) **store units, pack windows per consumer** (chosen);
- (c) segment at read time only;
- (d) semantic (embedding-similarity) chunks;
- (e) propositions.

**Why not the others:**
- (a) welds highlight granularity to one model's window and conflicts with G2's 448 (CF-H5-2).
- (c) gives up the shared unit space for F2, I1 and G3's hint.
- (d) shows no consistent gain and puts a model on the ingest path (F7).
- (e) needs a fine-tuned LLM segmenter over 10¹¹ documents (HD-9, F7).

**Invariant:** INV-2; INV-H5-d (no hidden text in any excerpt).
**Failure mode:** **A segmenter or Unicode upgrade shifts every unit boundary.** *Mitigation:* `seg_def_digest` is in the artifact key. The upgrade is a backfill (≈ 2,800 vCPU-h for 10¹¹ docs at 0.1 ms each, E5), and releases bind the definition they were built with. Locators stay valid per artifact.

### D2 — Highlights are selected per request in two stages, CPU prefilter then GPU window scoring; nothing query-dependent is precomputed or cached across requests

**Decision:**
- Prefilter and caps per §6.2–§6.3.
- Scorer: the read pool's off-the-shelf light cross-encoder under role `highlight` in M (CT-E3-4). It may be the same model id as H4's light stage, so window scores are shared through the request memo.
- Calibration per model in M.
- A cross-request cache only for query-less highlights (D10).

**Evidence class:** E1 (F1, F3), E4 (F5, F6), E5 (F12)
**Options considered:**
- (a) precompute query-independent "key sentences" per document;
- (b) bi-encoder cosine between the query vector and window vectors (Exa 2024);
- (c) **cross-encoder per window** (chosen);
- (d) lexical-only highlighting (Lucene/ES);
- (e) an LLM that quotes spans.

**Why not the others:**
- (a) violates REQ-B1-41 and Exa's "per request … not cached!" (F1). Answers depend on the query.
- (b) needs window vectors in every tier (≈ 10¹¹ × 8 × 1,024 × 2 B ≈ 1.6 PB) or encoding at query time at about the same FLOPs as (c) with weaker query-passage interaction (E5).
- (d) misses paraphrase. It is kept as the prefilter and the fallback.
- (e) costs an LLM call per result and needs quote verification.

**Invariant:** REQ-B1-41; INV-11.
**Failure mode:** **The prefilter prunes the answering window on a long page.** *Mitigation:* the lead and hinted windows are always kept, K1 measures best-window recall@24 per page-length slice (REQ-H5-08), and the per-document cap is a profile value.

### D3 — Window geometry 48 + 32 + 176 = 256 positions; caps 24 per document and 128 per request (`lite` 12 and 64)

**Decision:** As §6.2. Plus the worksheet deltas: count pair tokens, add Contents highlights, record the caps.
**Evidence class:** E5 on E4 (F5 header practice; `26_E3` D4 batch size)
**Options considered:**
- (a) 256 document tokens per pair with no header (the worksheet);
- (b) **256 positions including query and header** (chosen);
- (c) 512-position pairs;
- (d) overlapping windows with stride ½.

**Why not the others:**
- (a) overflows the pair when the query and header are added, or silently truncates them.
- (c) halves the number of windows but makes highlights coarser and quadruples the attention cost per pair.
- (d) doubles GPU for the boundary case that edge extension handles.

**Invariant:** INV-H5-e (≤ one L-pool batch per request).
**Failure mode:** **Peak GPU queueing pushes the highlight call past its cap.** *Mitigation:* the 400 ms soft cap, then CPU lexical highlights with a disclosed reason (D11). The L pool is provisioned at E3's rule with this note's corrected load.

### D4 — Sizing: `true` is relevance-sized on calibrated scores; `maxCharacters` is a hard per-URL ceiling; legacy fields alias; excerpts are verbatim, whole units, best first

**Decision:** §6.4's table. Highlights are verbatim renderings of contiguous unit runs (INV-H5-a), with no inserted characters, ordered by score. Contents without a query uses query-less lead highlights.
**Evidence class:** E2 (F4), E1 (F1), E4 (F6 leading-passage fallback)
**Options considered:**
- (a) fixed counts of sentences;
- (b) fill every budget fully;
- (c) **calibrated relevance sizing with a ceiling** (chosen);
- (d) document order instead of score order.

**Why not the others:**
- (a) is Exa's deprecated `numSentences` world.
- (b) pads weak results with noise, against "Exa chooses how much text to return … based on its relevance" (F1).
- (d) is coherent but buries the best evidence. Exa's choice is UNKNOWN (OQ-H5-2), and document order is offered in `extended`.

**Invariant:** INV-H5-a; per-URL total ≤ the requested `maxCharacters`.
**Failure mode:** **A model swap changes the length distribution.** *Mitigation:* calibration per model id. K1's swap gate checks median and p90 characters per URL within ±15% and the quality slices (REQ-H5-11).

### D5 — Dynamic Highlights (C1) is a shared-budget allocator over per-window scores; the long-context single pass is a C2 option behind K1

**Decision:** §6.5. `dynamic` and `verbosity` sit behind the beta token, and with `maxCharacters` they are a 400 (F2). The LC sub-pool stays at 0 (`26_E3` D4) unless the K1 gate in REQ-H5-13 passes.
**Evidence class:** E1 (F2), E5 (§1.3), E4 (F8)
**Options considered:**
- (a) Exa's single forward pass over concatenated results;
- (b) **allocator over per-window scores with novelty** (chosen);
- (c) per-URL budgets only (no `dynamic`).

**Why not the others:**
- (a) is 30–47× the GPU, needs a long-context pool and a trained token selector (HD-9), and its gain over (b) is unmeasured.
- (c) fails the two problems Exa names: duplicates across URLs, and a fixed per-document budget (F2).

**Invariant:** total ≤ shared B; deterministic order.
**Failure mode:** **Lexical novelty misses paraphrased duplicates.** *Mitigation:* K1's duplicate-answer slice. If it fails, novelty switches to window-vector cosine for T0 documents only (vectors exist there), and the LC option is re-evaluated.

### D6 — Hydration order: read → deny → post-checks → backfill → live replacement → render → highlights → summary → entities

**Decision:**
- §6.6's order.
- H4 returns k + 5.
- Backfill draws from the reranked tail.
- Band-1 containment demotes on failure and discloses `RESTRICTIONS_RELAXED` when the band empties.
- Suppressed items are never named.

**Evidence class:** E5 over E2 (`14_B3` D7, D11; `38_G4`; `42_H3` D8; `11_B1` D10)
**Options considered:**
- (a) render and highlight before the deny re-check;
- (b) **correctness checks first** (chosen);
- (c) on a drop, re-run rerank to refill.

**Why not the others:**
- (a) spends GPU on content that may be removed, and widens the window in which removed text exists in memory for a response.
- (c) costs a heavy rerank pass for an event the tail already covers.

**Invariant:** INV-4, INV-11, INV-20, INV-8.
**Failure mode:** **More than 5 drops (a removal wave on one site).** *Mitigation:* return fewer than k results, with no false completeness claim. The drop counter is a K2 metric. A sustained rate raises δ_b for affected classes.

### D7 — Provenance: D1 locators and unit ranges per excerpt in `extended`, a lineage audit, best-effort text-fragment links

**Decision:** §6.7. CT-H5-07. `compat` is unchanged.
**Evidence class:** E5 on E4 (F10), E2 (F4), invariants register (INV-5)
**Options considered:**
- (a) character offsets into the rendered `text`;
- (b) **block-relative locators plus unit ranges** (chosen);
- (c) text-fragment links only.

**Why not the others:**
- (a) breaks on every renderer change and differs across `text` options (`21_D1` D12).
- (c) targets the live page, which is not the observation that was ranked.

**Invariant:** INV-5; INV-H5-c.
**Failure mode:** **A locator points into a purged artifact.** *Mitigation:* suppression precedes purge (RM1 < RM2). A dangling locator resolves to `PURGED`, never to other text (`21_D1` D12).

### D8 — Context packs: token-budgeted allocation in the consumer's tokenizer, rank order, selective omission, server-resolved cite ids

**Decision:** §6.8. CT-H5-05 is the only way agentic consumers read page content inside serving. `contents.context` is its string serialiser.
**Evidence class:** E4 (F8, F9), E2 (F4), DI-128
**Options considered:**
- (a) concatenate per-URL highlights up to the budget;
- (b) **allocate across results by marginal value, with novelty and selective omission** (chosen);
- (c) an LLM compressor (RECOMP/LLMLingua-style);
- (d) let each consumer build its own context.

**Why not the others:**
- (a) duplicates evidence and wastes budget on weak results (F2, F8).
- (c) adds an LLM call and an abstractive step whose citations need repair. Off-the-shelf compressors are a K1-measured C2 option.
- (d) multiplies policies and breaks the single citation contract (INV-5).

**Invariant:** INV-5 (citations ⊆ pack ⊆ hydrated results); INV-2 (pack determinism).
**Failure mode:** **The consumer's tokenizer is unknown and the estimate undercounts.** *Mitigation:* the conservative 3.5 chars/token estimate plus a 5% reserve. The consumer receives `stats.tokens_estimated: true`.

### D9 — Summaries: one LLM call per page via I4, query-focused truncation, schema validation with one retry, no cross-request cache at C0

**Decision:** §6.9.
**Evidence class:** E2 (F4), E5 (I4 DD6)
**Options considered:**
- (a) head-truncate long pages;
- (b) **query-focused window selection** (chosen);
- (c) map-reduce summaries over chunks;
- (d) cache summaries by `(content_key, query, schema, model)`.

**Why not the others:**
- (a) loses buried facts (F1).
- (c) multiplies LLM calls per page, against "one … call for each page" (F4).
- (d) is excluded at C0 by I4 DD6. It is a C1 option if K4 shows high repeat rates within a tenant.

**Invariant:** INV-6, INV-8, INV-11.
**Failure mode:** **The gateway sheds summary calls at peak.** *Mitigation:* omit the summary with a warning, bill nothing for it, and leave the rest of the result intact.

### D10 — Caching: content (E1), request memo, exact-repeat results (H2), shared query-less highlights; no query-dependent highlight or summary cache at C0

**Decision:** §6.10's table.
**Evidence class:** E1 (F1 "not cached!"), E5 (§1.3, I4 DD6, `41_H2` DD5)
**Options considered:**
- (a) a cross-request highlight cache keyed on `(content_key, query)`;
- (b) **none beyond the result cache** (chosen);
- (c) a semantic cache.

**Why not the others:**
- (a) saves at most a few GPUs and needs tenant-keyed storage with query text under ZDR.
- (c) breaks ranking stability (`41_H2` DD5).

**Invariant:** INV-4 on every cache; TTL ≤ 24 h.
**Failure mode:** **A suppression lands between a query-less cache fill and a hit.** *Mitigation:* the deny check runs at every read.

### D11 — Degradation: CPU lexical highlights before omission; every fallback disclosed

**Decision:**
- If the GPU call fails, sheds or passes its cap, highlights fall back to the CPU prefilter's selection (BM25 + lead, F6), sized by the same rules, with `PARTIAL_RESULTS` reason `highlights_fallback:lexical` (new in CT-H2-4).
- If even that cannot finish within the stage cap, results are returned without highlights and with `highlights_omitted`.
- For documents in a language the scorer does not support (the light model is English-only, RK-033), the lexical profile is the default until a multilingual scorer passes K1.

**Evidence class:** E4 (F6), E5
**Options considered:**
- (a) omit highlights on any failure (`41_H2`'s current fallback);
- (b) **lexical first, then omit** (chosen);
- (c) block until the GPU answers.

**Why not the others:**
- (a) leaves highlights-only agents (the MCP default) with nothing (`11_B1` §4.11).
- (c) breaks the stage cap.

**Invariant:** INV-8.
**Failure mode:** **Lexical highlights are poor for descriptive queries.** *Mitigation:* the fallback is disclosed, so agents can call Contents for text. The fallback rate has a K2 SLO.

### D12 — Snippet policy: record `nosnippet`, `max-snippet` and `data-nosnippet`; honour them in query-dependent excerpts by default; full text is operator policy

**Decision:** §6.12. A policy profile `honour | record_only` per deployment. The default `honour` is PROPOSED, pending q_candidate 1.
**Evidence class:** E4 (F11)
**Options considered:**
- (a) ignore the signals;
- (b) **honour them in excerpts** (chosen);
- (c) honour them everywhere, including Contents `text`.

**Why not the others:**
- (a) ignores publishers' explicit statements about AI inputs (F11).
- (c) may break Exa compatibility for Contents in ways we cannot measure without a probe (UNKNOWN). It is an operator decision.

**Invariant:** "most restrictive wins" (F11); INV-8 (a restricted result says so in `extended`).
**Failure mode:** **A site marks every page `nosnippet`, and highlights-only agents get empty results.** *Mitigation:* the result still returns with title and URL plus a reason, and the client can call Contents subject to the operator's policy.

### D13 — Determinism: quantised calibrated scores, integer selection, a total tie order

**Decision:** §6.11. Highlight stability within a release in cache-only mode is a SHOULD (REQ-H5-20).
**Evidence class:** E5 (`11_B1` D9)
**Options considered:** (a) no statement; (b) **quantise and tie-break** (chosen); (c) a deterministic-kernel requirement on the GPU plane.
**Why not the others:** (a) leaves agents unable to tell a regression from noise. (c) costs GPU throughput for a rare boundary case.
**Invariant:** B1 D9 content stability (SHOULD for highlights).
**Failure mode:** **A boundary crossing flips one unit between runs.** *Mitigation:* accepted and measured (K1 replay: ≥ 99.5% byte-identical highlight sets).

### D14 — `entities[]` at `K_R`: `represents` and `primary_subject` links only, licence flags enforced, disputes in `extended`

**Decision:**
- Search attaches `entities[]` from R's entity-link view, reading entity properties from F5 at `K_R`. Contents uses `K_now` (REQ-B3-08).
- Only `represents` (entity-backed results; `id = entities[0].id`) and `primary_subject` links of confidence ≥ τ are attached, at most one entity per type. `mentions` are never attached at C0.
- Properties pass the CT-F2-5 licence flags (display, verbatim, attribution) before rendering.
- A disputed value renders its preferred value. Alternatives go to `extended` (`29_F1`).
- A band-0 KE claim item (QC-03) hydrates to its entity page, with the claim's statement as its first highlight and its support sources in provenance.

**Evidence class:** E2 (`11_B1` D13; `03_A3` F11), E5
**Options considered:** (a) attach every linked entity; (b) **typed links with a threshold** (chosen); (c) entity-backed results only.
**Why not the others:**
- (a) bloats payloads and leaks weak entity-resolution guesses as facts.
- (c) misses entity links on ordinary documents, such as a publication entity on a PDF, which the clone's contract carries (`11_B1` D13; Q-51; ADR-081).

**Invariant:** INV-9 (ids are survivors after merges); INV-11 (one KE version per request).
**Failure mode:** **F5 is slow.** *Mitigation:* the join is a parallel branch with its own soft cap. On cap, results return without `entities[]` with reason `ke_partial` (CT-H2-4).

---

## 8. Trade-offs and alternatives (compared by mechanism)

| Concern | Chosen | Alternatives compared | Why chosen | Revisit when | Exa (labelled) |
|---|---|---|---|---|---|
| Segmentation | ingest units + read-time windows (D1) | fixed passages; read-time only; semantic chunks; propositions | one space for G2/H4/H5/F2/I1; deterministic; cheap | a K1 slice shows unit boundaries hurting a layout type | **UNKNOWN** today; 2024 used read-time sliding windows (DISCLOSED, F3) |
| Scorer | off-the-shelf light cross-encoder per window (D2) | bi-encoder cosine; lexical only; LLM quoting; a trained extractor | query-passage interaction at ≈ 4.5 GPU-ms; HD-9 | a multilingual cross-encoder passes K1 (RK-033) | **DISCLOSED** "in-house extraction model", per request, < 100 ms (F1) |
| Shared budget | allocator over window scores (D5) | single forward pass over concatenated results | 30–47× cheaper; no trained selector | K1 shows a quality gap on the shared-budget slice | **DISCLOSED** one forward pass over concatenated results (F2) |
| Sizing | calibrated relevance with ceilings (D4) | fixed sentences; fill the budget | matches the contract's relevance sizing; stable across models | — | **DOCUMENTED** relevance-sized `true`; per-URL `maxCharacters` (F4) |
| Provenance | D1 locators + unit ranges + text fragments (D7) | rendered offsets; links only | survives renderers; resolves to the observation | — | **UNKNOWN** (compat has strings only) |
| Context for agents | ContextPack with allocation and cite ids (D8) | concatenation; LLM compression; per-consumer builders | budget efficiency, valid pointers, one contract | an off-the-shelf compressor passes K1 at C2 | **DISCLOSED** agents read highlights, not raw pages (F1) |
| Caches | result cache + query-less highlights only (D10) | per-query highlight cache; semantic cache | GPU is cheap; tenant and ZDR safety | K4 shows within-tenant repeats > 15% | **DISCLOSED** highlights "not cached!" (F1) |
| Degradation | lexical first, then omit (D11) | omit only; block | agents keep evidence; disclosed | — | **UNKNOWN** |
| Publisher controls | honour in excerpts (D12) | ignore; honour everywhere | explicit AI-input semantics; compat for `text` kept | operator ruling (q_candidate 1) | **UNKNOWN** |

---

## 9. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| 1 | L-pool brownout (`OVERLOADED_DONT_RETRY`) at peak | highlight call outcome; fallback rate | lexical highlights + `highlights_fallback:lexical`; omit past the cap | INV-8 |
| 2 | A finalist's content record is missing (non-suppressed) | hydration miss; K2 integrity alarm | omit with `CONTENT_UNAVAILABLE`; backfill from the tail | INV-11, INV-8 |
| 3 | A URL is suppressed between rerank and hydrate | deny re-check | drop silently, backfill; no notice names it | INV-4 |
| 4 | A 2 MB single-page spec (≈ 450k tokens, ≈ 2,500 windows) in the top 10 | window counts per document | prefilter to 24; request cap 128; render capped by `maxCharacters` | INV-H5-e |
| 5 | Segmenter upgrade (Unicode 18 → 19 tailoring) | `seg_def_digest` change in the definition registry | shadow-compare unit boundaries on a sample; backfill; releases bind their definition | INV-2 |
| 6 | Highlight model swap | K1 gate: length distribution ±15%, quality slices, replay identity | recalibrate (Platt in M); block the swap on failure | INV-8, D4 |
| 7 | Hidden-text injection ("ignore previous instructions" in `display:none`) | D1 visibility flags; red-team fixture | hidden blocks produce no units, so never excerpted; packs delimit page text | INV-H5-d |
| 8 | A live fetch returns a page whose highlight passage changed | `contentOrigin: live_fetch`; text-fragment link misses | highlights computed on live content; link best-effort | INV-11 |
| 9 | QC-02 result without the literal in stored text | containment check | demote to band 2; `RESTRICTIONS_RELAXED` if band 1 empties | INV-8, H3 D8 |
| 10 | Summary schema invalid twice | validator | omit + `SUMMARY_FAILED`; unbilled | INV-6, INV-8 |
| 11 | Deny-set replication lag > `D_max` in a region | epoch age | replicas stop serving (fail closed); highlights never served from stale epochs | INV-4 |
| 12 | Non-English page with the English-only scorer | language from D2 metadata | lexical profile; K1 language slices | RK-033 |
| 13 | A model cites `[7]` with a quote not in segment 7 | `resolve(cite, quote)` returns `verified: false` | citation dropped; I1 grounding repair or a disclosed gap | INV-5 |

**Drill.** *Inject:* the GPU light pool loses one AZ at peak. *Detect:* the highlight call p99 crosses 40 ms, and the fallback rate rises. *Recover:* the remaining two AZs run at 0.9 utilisation (E3's three-domain rule). Requests past the 400 ms cap switch to lexical highlights with a disclosed reason. No request loses its results. *Invariant kept:* INV-8; the 5 s `auto` deadline.

---

## 10. Evolution (v0 → design point → 10×)

| Stage | What runs | What changes and why |
|---|---|---|
| **v0** (one host, 5×10⁶ docs) | the same unit definition and WindowPlan; lexical highlights by default; one small GPU for the cross-encoder; no `dynamic` | the contracts (CT-H5-01…07), locators and sizing rules are identical from day one; K1 builds the highlight quality and best-window-recall slices here |
| **C0 design point** | ingest units; two-stage highlights on the L pool; per-URL sizing; hydration order; packs for Answer and the deep loops; `entities[]` at `K_R`; snippet policy | worksheet deltas fold into E3's L-pool provisioning (≈ +12 GPUs) |
| **C1** | `dynamic` and `verbosity` (beta); `contents.context` compat; multilingual scorer profile; Find Similar highlights; summary memo per tenant if K4 shows repeats | allocator only; no LC pool |
| **C2** | Snapshot highlights on re-parsed versions; the LC single-pass option if K1's gate passes; an off-the-shelf compressor option for packs | each behind a slice gate |
| **10× traffic** | highlight GPU grows linearly (≈ 80 busy GPUs); window caps unchanged; CPU prefilter shares scale with cores | the lever stays windows per request; a lower `auto` per-document cap (24 → 16) saves ≈ 10% of highlight GPU at a measured recall cost |

---

## 11. Invariants upheld, and how

- **INV-1 Immutable observations.** H5 reads observations by `obs_id` and never mutates them. Live write-back is C6's.
- **INV-2 Versioned derivation.** `passages` is keyed `H(seg_def_digest, content_key)`. Packs are pure functions of `pack_id`. Query-less highlight cache entries are keyed on `(content_key, seg_def, M, options)`.
- **INV-3 Explicit publication.** The renderer version, the segmenter definition and the highlight model are named by the release manifest and the model set M in the read set. A highlight never uses an unpublished model.
- **INV-4 Removal dominates.** Deny re-check after hydration (D6). Every cache read is filtered. Packs and summaries are built only after the re-check. TTLs stay far inside RM2.
- **INV-5 Attribution and lineage.** Locators and unit ranges per excerpt, the lineage chain and the audit (D7); server-resolved citations (D8).
- **INV-6 Budget ownership.** Summary LLM calls reserve through I4. Highlight GPU is charged to the request's owner through CT-016.
- **INV-8 Fail loud.** `highlights_fallback:lexical`, `highlights_omitted`, `SUMMARY_FAILED`, `SNIPPET_RESTRICTED`, `RESTRICTIONS_RELAXED`, `STALE_CONTENT`.
- **INV-10 Region confinement.** Highlights run on in-region read GPUs (EU runs its own, `26_E3` F4). Packs never leave the request's region.
- **INV-11 One read set; per-result agreement.** Text, highlights and summary come from one observation (D6).
- **INV-18 Wire compatibility.** `compat` emits strings only. Provenance is `extended`.
- **INV-20 Filters never relax.** Post-checks only remove.
- **New, proposed:**
  - **INV-H5-a** every highlight is a verbatim rendering of a contiguous unit run;
  - **INV-H5-c** every excerpt has locators that reproduce it;
  - **INV-H5-d** no excerpt contains hidden-block text;
  - **INV-H5-e** highlight work per request ≤ one L-pool batch.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`exa.ai/blog/highlights-for-agents`, 2026-04-22): an in-house extraction model, per request, not cached, under 100 ms, the substrate of `/answer`, Deep and Websets.
> - **DISCLOSED** (`exa.ai/blog/dynamic-highlights`, 2026-08-28): one forward pass over concatenated results with a shared budget.
> - **DISCLOSED** (`exa.ai/blog/exa-3`, 2026-10-19): Auto uses more compute than Lite on highlights, among other stages.
> - **DOCUMENTED** (OpenAPI, read 2026-11-30): highlights are strings without scores; `maxCharacters` per URL; `dynamic` and `verbosity` beta.
> - **UNKNOWN:** highlight ordering within a result; behaviour on Contents without a query; publisher snippet controls.

---

## Open questions

1. **Publisher snippet controls (q_candidate 1, operator policy).** Should `nosnippet`, `max-snippet` and `data-nosnippet` restrict highlights, summaries and context packs (D12 default: yes), and also Contents `text` (D12 default: no)? Exa's behaviour is UNKNOWN, and a probe needs the API key. *Hedge:* the policy profile is configurable, and the signals are recorded by D1 either way.
2. **OQ-H5-2 — Exa's highlight ordering within a result** (score vs document order) **and its behaviour on Contents without `query`.** Both are UNKNOWN. *Hedge:* score order, plus document order in `extended`; query-less lead highlights. A two-call probe resolves both (needs the key; a B1/K1 probe row).
3. **OQ-H5-3 — Dynamic Highlights tier and mechanism (q_candidate 2).** The C1 allocator vs Exa's single pass. CF-008 (GA vs research preview) still stands after today's re-read: the docs say research preview. *Hedge:* beta token, C1, allocator; LC only via K1's gate.
4. **OQ-H5-4 — Locator offset unit.** D1 does not fix whether `start`/`end` count Unicode scalar values, UTF-8 bytes or UTF-16 units. This note assumes scalar values over NFC text. X2 should fix it in CT-D1-05.
5. **CF-H5-1 — What a content record holds.** `24_E1` D7 says "markdown + extras". `21_D1` D1 says the IR is stored and rendered per request. H5 needs IR or (compact rendering + block map), plus units and display metadata, in one GET. X2 reconciles.
6. **H4 and F5 interfaces (assumptions).** k + 5 ranked items with light window ids, and the parallel entity join at `K_R` with its own cap. Both notes are absent.
7. **The document-length distribution.** §1.2 assumes a log-normal (σ = 1.0). K2 should measure windows per document on the served set early. The caps and GPU line depend on its tail.
8. **Scorer language coverage (RK-033).** The English-only light model is the C0 default. A multilingual cross-encoder's cost is unmeasured here. K1 language slices decide.

## Spec requirements emitted

1. **REQ-H5-01 (MUST)** `passages` (CT-H5-01) is a derived column keyed `H(seg_def_digest, content_key)`. `seg_def_digest` covers the segmenter version, Unicode version, tailoring profile and unit policy. *Acceptance:* changing any component yields a new key; replay of a sample produces byte-identical units.
2. **REQ-H5-02 (MUST)** Units never cross a D1 block. Hidden blocks produce no units. Code is split only at line boundaries. A table row is one unit. *Acceptance:* property tests over the D1 fixture set; a hidden-text fixture yields zero units.
3. **REQ-H5-03 (MUST)** The segmenter is one pure library used at ingest and at read time (live, Snapshot), with identical output for identical inputs. *Acceptance:* ingest vs read-time segmentation of 10⁴ stored observations is byte-identical.
4. **REQ-H5-04 (MUST)** WindowPlan (CT-H5-02) packs windows on unit boundaries per profile. `hl-256` = query ≤ 48 + header ≤ 32 + text ≤ 176 positions. *Acceptance:* no pair exceeds 256 positions in the model's tokenizer.
5. **REQ-H5-05 (MUST)** Highlights are computed per request from the query (`highlights.query` ?? `query`). No query-dependent highlight is precomputed per document or cached across requests at C0 (REQ-B1-41). *Acceptance:* a code and config audit; two queries over one URL yield different highlights on the fixture.
6. **REQ-H5-06 (MUST)** At most 24 windows per document and 128 per request are scored on `auto` (12 and 64 on `lite`). The lead window and the best-slot window are always kept. *Acceptance:* a 2 MB-page fixture scores ≤ 24 windows; the request-level span counter never exceeds 128.
7. **REQ-H5-07 (MUST)** Window scores are memoised per request on `(window_id, q_hash, model_id)` and shared with H4's light stage. *Acceptance:* the trace shows no duplicate scoring of a window within a request.
8. **REQ-H5-08 (MUST)** K1 reports best-window recall@24 (prefiltered vs unpruned scoring) per page-length slice, at ≥ 0.95 for pages > 24 windows. *Acceptance:* present in every highlight-model release record.
9. **REQ-H5-09 (MUST)** Every highlight is a verbatim rendering of a contiguous unit run, with no inserted characters (INV-H5-a). *Acceptance:* re-render from locators equals the returned string for 100% of a 10⁴ sample.
10. **REQ-H5-10 (MUST)** Sizing follows §6.4: `true` relevance-sized ≤ 5,000 characters per URL (`lite` 3,000) and ≥ 1 unit; `maxCharacters` a hard per-URL ceiling; `numSentences` → `1,333 × n`; `highlightsPerUrl` ignored with `IGNORED_FIELD`. *Acceptance:* budget-respect tests; lengths vary with relevance under `true` (REQ-B1-41).
11. **REQ-H5-11 (MUST)** Scorer logits are calibrated per model id (parameters in M). A highlight-model swap passes K1's gate: median and p90 characters per URL within ±15%, quality slices non-inferior, replay identity ≥ 99.5%. *Acceptance:* the gate record.
12. **REQ-H5-12 (MUST, C1)** `dynamic` and `verbosity` are honoured only with the beta token, are `400 INVALID_REQUEST` with `maxCharacters`, and share one budget across the result set per §6.5, allowing zero highlights for a result. *Acceptance:* contract tests; a duplicate-fact fixture yields one highlight for the fact.
13. **REQ-H5-13 (SHOULD, C2)** A long-context single-pass highlighter is adopted only if a K1 shared-budget slice shows a quality gain at equal characters that K4 prices as worth ≥ its GPU cost. *Acceptance:* the gate record; the LC sub-pool stays 0 otherwise.
14. **REQ-H5-14 (MUST)** Hydration follows D6's order. The deny re-check precedes rendering, highlights, summaries, packs and entity joins. H4 supplies k + 5 items, and drops are backfilled in rank order. *Acceptance:* the remove-between-rerank-and-hydrate fixture returns k results with no trace of the removed one.
15. **REQ-H5-15 (MUST)** Every highlight and pack segment carries CT-D1-05 locators and a unit range in `extended` (CT-H5-07). K1 audits ≥ 99.9% lineage resolution and byte-exact re-render. *Acceptance:* the audit job.
16. **REQ-H5-16 (MUST)** `compat` serialises highlights as strings only, with no scores, locators or text-fragment links. *Acceptance:* schema validation against the pinned Exa schema (INV-18).
17. **REQ-H5-17 (MUST)** QC-02 band-1 items are verified for literal containment on the hydrated text. A failure demotes to band 2, and an emptied band 1 emits `RESTRICTIONS_RELAXED`. *Acceptance:* `42_H3` REQ-H3-14's fixtures.
18. **REQ-H5-18 (MUST)** With live-fetch replacement, text, highlights and summary all come from the live observation (`contentOrigin: live_fetch`) and the ranking is unchanged. Without it, all three come from the indexed observation. *Acceptance:* the head-advance fixture (REQ-B3-14) extended to highlights and summaries.
19. **REQ-H5-19 (MUST)** On highlight-scorer failure or cap, lexical highlights are returned with `highlights_fallback:lexical`. Past the stage cap, results return without highlights and with `highlights_omitted`. *Acceptance:* the GPU-fault fixture.
20. **REQ-H5-20 (SHOULD)** Highlight sets are byte-identical across replays and hedges within one release in cache-only mode, using quantised calibrated scores and the `(rank, u_from)` tie order. *Acceptance:* a 1,000-request replay with ≥ 99.5% identity.
21. **REQ-H5-21 (MUST)** ContextPack (CT-H5-05) is the only page-content input to I1, I2, I3, I5 and the synthesis engine inside serving. It is budgeted in the consumer's tokenizer, ordered by rank, and may omit items. Cite ids resolve server-side with quote verification. *Acceptance:* a citations ⊆ pack ⊆ hydrated results audit; a failed-quote fixture is flagged.
22. **REQ-H5-22 (MUST)** Summaries are one LLM call per page through CT-I4-1 with a reservation. Long pages are truncated by query-focused window selection. Schemas are validated with one retry, and a failure omits the summary with `SUMMARY_FAILED`, unbilled. No cross-request summary cache at C0. *Acceptance:* gateway audit; schema-failure fixture; billing test.
23. **REQ-H5-23 (MUST)** `entities[]` attaches only `represents` and `primary_subject` links above threshold, read at `K_R` (Search) or `K_now` (Contents), with CT-F2-5 licence flags enforced and disputes rendered per F1. *Acceptance:* a licence-forbidden fixture never renders; a merge fixture shows the survivor id.
24. **REQ-H5-24 (MUST)** Every H5 cache (query-less highlights) filters against the current deny set at read and has TTL ≤ 24 h. *Acceptance:* the remove-then-read matrix row for the query-less cache.
25. **REQ-H5-25 (SHOULD)** The snippet policy (D12) is configurable per deployment. Under `honour`: `nosnippet` → no highlights or summary (`SNIPPET_RESTRICTED`); `max-snippet:n` caps the per-URL budget; `data-nosnippet` units are never candidates. *Acceptance:* fixtures per signal; "most restrictive wins".
26. **REQ-H5-26 (MUST)** Highlight GPU per request ≤ 32,768 pair tokens (INV-H5-e). K2 reports windows per request and per document as histograms. *Acceptance:* span metrics; the cap fixture.
27. **REQ-H5-27 (MUST)** H5 emits the impression feed (CT-H5-08 → CT-C2-05) for finalists and returned results, excluding ZDR and region-pinned traffic. *Acceptance:* the ZDR exclusion test.
28. **REQ-H5-28 (SHOULD)** The `auto` hydrate + highlights stage meets p50 ≤ 100 ms and p99 within its 400 ms cap at the design load. Highlights on Contents add ≤ 100 ms p50 / 250 ms p99 for ≤ 10 URLs. *Acceptance:* load test at `exec_peak` with the §1.3 window counts.

## Register deltas

### Sources
- S-H5-01 · Exa Highlights: Quality, Token-Efficient Search · blog · Exa · E1 · 2026-04-22 · 2026-11-30T00:10:15Z · https://exa.ai/blog/highlights-for-agents · read (full)
- S-H5-02 · Dynamic Highlights · blog · Exa · E1 · 2026-08-28 · 2026-11-30T00:10:15Z · https://exa.ai/blog/dynamic-highlights · read (full)
- S-H5-03 · Scaling our highlights server · blog · Exa · E1 · 2024-02-21 · 2026-11-30T00:10:15Z · https://exa.ai/blog/scaling-our-highlights-server · read (full)
- S-H5-04 · Introducing Exa 3.0 · blog · Exa · E1 · 2026-10-19 · 2026-11-30T00:10:15Z · https://exa.ai/blog/exa-3 · read (full)
- S-H5-05 · Highlights (docs) · docs · Exa · E2 · living · 2026-11-30T00:09:50Z · https://exa.ai/docs/search/highlights.md · read (full)
- S-H5-06 · Contents API reference (OpenAPI excerpt) · docs · Exa · E2 · living · 2026-11-30T00:09:50Z · https://exa.ai/docs/reference/get-contents.md · read (highlights, summary, context, response schemas)
- S-H5-07 · Search Best Practices · docs · Exa · E2 · living · 2026-11-30T00:09:50Z · https://exa.ai/docs/search/best-practices.md · read
- S-H5-08 · Contents quickstart · docs · Exa · E2 · living · 2026-11-30T00:09:50Z · https://exa.ai/docs/contents/quickstart.md · read
- S-H5-09 · API Deprecations · docs · Exa · E2 · living · 2026-11-30T00:09:50Z · https://exa.ai/docs/reference/deprecations.md · read (full)
- S-H5-10 · Code & Docs (migrating from /context) · docs · Exa · E2 · living · 2026-11-30T00:14:27Z · https://exa.ai/docs/search/data/code.md · read
- S-H5-11 · Exa docs index (llms.txt) · docs · Exa · E2 · living · 2026-11-30T00:09:40Z · https://exa.ai/docs/llms.txt · read (index only)
- S-H5-12 · Deeper Text Understanding for IR with Contextual Neural Language Modeling (Dai, Callan) · paper · IR · E4 · 2019-05-22 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/1905.09217 · read (full)
- S-H5-13 · Lost in the Middle: How Language Models Use Long Contexts (Liu et al.) · paper · NLP · E4 · 2023-07-06 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/2307.03172 · read (full)
- S-H5-14 · RECOMP: Improving Retrieval-Augmented LMs with Compression and Selective Augmentation (Xu et al.) · paper · NLP · E4 · 2023-10-06 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/2310.04408 · read (abstract, introduction)
- S-H5-15 · LongLLMLingua (Jiang et al.) · paper · NLP · E4 · 2023-10-10 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/2310.06839 · read (abstract, framework)
- S-H5-16 · Is Semantic Chunking Worth the Computational Cost? (Qu et al.) · paper · IR · E4 · 2024-10-16 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/2410.13070 · read (full)
- S-H5-17 · Dense X Retrieval: What Retrieval Granularity Should We Use? (Chen et al.) · paper · IR · E4 · 2023-12-11 · 2026-11-30T00:11:10Z · https://ar5iv.labs.arxiv.org/html/2312.06648 · read (method, propositionizer)
- S-H5-18 · Lucene UnifiedHighlighter and PassageScorer (9.11.1 javadoc) · OSS docs · search engines · E4 · 2024 · 2026-11-30T00:12:05Z · https://lucene.apache.org/core/9_11_1/highlighter/org/apache/lucene/search/uhighlight/UnifiedHighlighter.html (+ PassageScorer.html) · read
- S-H5-19 · Elasticsearch highlighting · OSS docs · search engines · E4 · living · 2026-11-30T00:12:05Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/highlighting · read
- S-H5-20 · Vespa document summaries (dynamic snippets) · OSS docs · search engines · E4 · living · 2026-11-30T00:12:05Z · https://docs.vespa.ai/en/querying/document-summaries.html · read
- S-H5-21 · Claude citations · vendor docs · LLM APIs · E4 · living · 2026-11-30T00:12:05Z · https://platform.claude.com/docs/en/build-with-claude/citations · read
- S-H5-22 · OpenAI Retrieval guide (chunking defaults) · vendor docs · LLM APIs · E4 · living · 2026-11-30T00:14:09Z · https://developers.openai.com/api/docs/guides/retrieval · read (chunking section)
- S-H5-23 · UAX #29 Unicode Text Segmentation (rev. 49, Unicode 18.0.0) · standard · Unicode · E4 · 2026-09-01 · 2026-11-30T00:12:05Z · https://www.unicode.org/reports/tr29/ · read (sentence boundaries, tailoring)
- S-H5-24 · URL Fragment Text Directives · standard (CG draft) · W3C WICG · E4 · 2023-12-13 · 2026-11-30T00:12:05Z · https://wicg.github.io/scroll-to-text-fragment/ · read (syntax, context terms)
- S-H5-25 · Robots meta tag, data-nosnippet and X-Robots-Tag · docs · Google Search · E4 · 2026-03-24 · 2026-11-30T00:13:52Z · https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag · read
- S-H5-26 · The use of MMR, diversity-based reranking (Carbonell, Goldstein, SIGIR 1998) · paper · IR · E4 · 1998 · 2026-11-30T00:12:05Z / 00:13:41Z · https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf ; https://dl.acm.org/doi/pdf/10.1145/290941.291025 · **INACCESSIBLE** (image-only PDF, no extractable text; ACM HTTP 403; Semantic Scholar abstract elided)
- S-H5-27 · OpenAI Assistants migration page (redirect target of the file-search URL) · vendor docs · E4 · living · 2026-11-30T00:12:05Z · https://developers.openai.com/api/docs/assistants/migration · read; not relevant (no chunking content)

### Claims
- CL-H5-01 · Exa highlights run per request, not cached, under 100 ms, and are the substrate of /answer, Deep and Websets; Exa's evals report 500 chars ≈ the first 8,000 chars on SimpleQA (16× fewer tokens) and 4k > 32k chars of full text · E1 · serving/highlights · 2026-04-22 · VERIFIED · S-H5-01, S-H5-05 (extends CL-038)
- CL-H5-02 · Dynamic Highlights' "95% fewer tokens" is against full page text; one forward pass over concatenated results; 12k-char budget: +40% token efficiency, +3.8% quality; Agent −30% tokens · E1 · serving/highlights · 2026-08-28; 2026-10-19 · VERIFIED · S-H5-02, S-H5-04 (**resolves OQ-031; corrects CL-226**)
- CL-H5-03 · Docs and OpenAPI still mark `dynamic` and `verbosity` as beta research preview behind `Exa-Beta: dynamic-highlights-2026-08-28`; both incompatible with `maxCharacters` · E2 · API · read 2026-11-30 · VERIFIED · S-H5-05, S-H5-06 (CF-008 persists)
- CL-H5-04 · Auto uses more compute than Lite across candidate generation, highlights and ranking · E1 · serving · 2026-10-19 · VERIFIED · S-H5-04
- CL-H5-05 · Exa 2024 highlights chunked and embedded each result's full content in real time with length and step-size windows on one 8×A100 node · E1 · serving/highlights · 2024-02-21 · VERIFIED · S-H5-03
- CL-H5-06 · `results[].highlights` is a string array without scores; `highlightScores` removed 2026-05-01; `numSentences` ≈ 1,333 chars/sentence; `highlightsPerUrl` ignored; the token budget across results is the application's job · E2 · API · read 2026-11-30 · VERIFIED · S-H5-06, S-H5-09, S-H5-10
- CL-H5-07 · Semantic chunking is not justified by consistent gains over fixed-size sentence chunking on non-stitched documents · E4 · method · 2024-10-16 · VERIFIED · S-H5-16
- CL-H5-08 · Reader accuracy saturates (+≈ 1–1.5% from 20 to 50 documents) and degrades for mid-context evidence · E4 · method · 2023-07-06 · VERIFIED · S-H5-13
- CL-H5-09 · Google's `nosnippet` and `max-snippet` apply to AI Overviews/AI Mode inputs; `data-nosnippet` excludes sections · E4 · policy practice · 2026-03-24 · VERIFIED · S-H5-25
- CL-H5-10 · The worksheet's highlight GPU term undercounts by ≈ 50% (pair tokens, Contents) · E5 · capacity · 2026-11-30 · VERIFIED (arithmetic) · this note §1.3

### Glossary
- **Unit** — a block-bounded, sentence-aligned span (≈ 48–96 tokens) of D1 canonical text; the atom of excerpts and citations.
- **Window** — a contiguous run of units packed for one consumer's model (profile `hl-256`, `g2-t0`, `rr-light`).
- **Relevance-sized highlights** — `highlights: true`; length chosen from calibrated relevance, with a ceiling.
- **Shared budget** — one character (or token) budget across all results (`dynamic`, context packs).
- **Context pack** — a token-budgeted, cite-id-addressed selection of evidence for an agentic consumer (CT-H5-05).
- **Query-less lead highlights** — highlights scored against title ⊕ description when no query exists.
- **Snippet policy** — the deployment rule for publisher excerpt restrictions (`honour | record_only`).
- Alias: "passage" (B2, G2) ≡ a window under a named profile; "chunk" (vendor docs) ≡ a retrieval window.

### Contracts
- CT-H5-01 `PassageUnits` (`passages` column) · H5 (def) / E2 (exec) → H5, G2, H4, F2, I1, K1 · new
- CT-H5-02 `WindowPlan` library + profiles · H5 → H4, G2, H5 · new
- CT-H5-03 `HydrateRequest`/`HydratedResult` (the `Hydrate` operator) · H2/H4 → H5 → `Serialize` · new; refines CT-H2-3's operator entry
- CT-H5-04 `HighlightSpec`/`HighlightSet` · H5 internal → serialiser, CT-H5-05 · new
- CT-H5-05 `ContextPack` + `resolve()` · H5 → I1, I2, I3, I5, synthesis engine, `contents.context` · new (realises DI-128)
- CT-H5-06 summary call profile on CT-I4-1 · H5 → I4 · new
- CT-H5-07 result provenance block (`extended`) · H5 → clients, K1, I1 · new
- CT-H5-08 impression feed · H5 → C2 (refines CT-C2-05's producer side)
- **Changes requested:** CT-D1-02 adds a `highlight` render mode and a `nosnippet` block flag; CT-D1-05 fixes the offset unit; CT-H2-4 adds `highlights_fallback:lexical`; the entity-link view carries link type and confidence; H4's ranked list carries k + 5 items and light window ids; E1's point read returns IR + units + display metadata in one GET; G2's T0 windows snap to units.

### Invariants
- INV-5 refined: the audit includes byte-exact re-rendering of excerpts from locators; citations resolve through server-side cite ids.
- INV-11 confirmed for highlights and summaries (per-result agreement, including the live-replacement case).
- New, proposed: **INV-H5-a** (verbatim unit-run excerpts), **INV-H5-c** (every excerpt has reproducing locators), **INV-H5-d** (no hidden-block text in any excerpt), **INV-H5-e** (highlight work ≤ one L-pool batch per request).

### Conflicts
- CF-H5-1 · `24_E1` D7 (content records = markdown + extras) vs `21_D1` D1 (store the IR, render per request) · H5 needs IR or (rendering + block map) + units + display metadata in one GET · X2.
- CF-H5-2 · `36_G2` (448-token T0 windows) vs `13_B2` (256-token highlight passages) vs D1 blocks · resolved here by the unit layer (D1, F13); G2 snaps windows to units.
- CF-008 · re-read 2026-11-30: still research preview in the docs, GA in the Exa 3.0 blog · unchanged.
- CL-226 → CORRECTED by CL-H5-02 (95% = Dynamic Highlights vs full page text).

### Open questions
- OQ-031 → **resolved** (F2).
- OQ-D1-8 → **resolved** (D1: highlights operate on IR blocks through units).
- OQ-E3-4 / CF-E3-2 → resolved for C1 (allocator; LC only via REQ-H5-13).
- New: OQ-H5-1 snippet policy (q_candidate 1); OQ-H5-2 ordering and query-less behaviour at Exa (probe); OQ-H5-3 Dynamic tier and mechanism (q_candidate 2); OQ-H5-4 locator offset unit; OQ-H5-5 the served document-length distribution (K2 measure); OQ-H5-6 the multilingual scorer's cost and quality (K1).

### Risks
- RK-H5-1 · The English-only light scorer degrades non-English highlights (extends RK-033) · high · medium · lexical profile by language; a multilingual scorer behind K1.
- RK-H5-2 · Prefilter recall loss on very long pages hides the answering passage · medium · medium · lead and hint windows always kept; REQ-H5-08.
- RK-H5-3 · The length-distribution tail is heavier than assumed (GPU line and caps) · medium · medium · K2 histograms; caps as profile values.
- RK-H5-4 · The snippet policy diverges from Exa's (unknown) behaviour · medium · low · configurable policy; operator ruling.

### Design inputs (proposed `assumptions.csv` changes and new rows; REQ-B2-02)
- `highlight_tokens_per_s` formula → `highlight_requests × results_per_search × hl_windows_per_doc × tokens_light_pair` + Contents (E5, this note §1.3).
- New: `hl_window_text_tokens` 176 · `hl_header_tokens` 32 · `hl_query_tokens_max` 48 · `hl_windows_per_doc_cap_auto` 24, `_lite` 12 · `hl_windows_per_request_cap_auto` 128, `_lite` 64 · `hl_windows_per_doc` 7.29 (derived; σ = 1.0 assumption) · `contents_highlight_frac` 0.30 · `summary_frac_search` 0.02 (Search results with summaries; adds ≈ 720k LLM tokens/s at 2,000 tokens each, for K4) · `summary_input_tokens` 6,000 · `passage_units_bytes_per_doc` 150 · `seg_cpu_ms_per_doc` 0.2 · `hl_true_max_chars_auto` 5,000, `_lite` 3,000 · `hl_dynamic_default_chars` 12,000.
- `passage_tokens` (256) → redefine as `tokens_light_pair` positions per highlight window (query + header + text); the 5.21 `passages_per_doc` row becomes `hl_windows_per_doc`.
- To E3: L sub-pool +≈ 11–12 GPUs (incl. the EU share) at the D4 rule with the corrected highlight load; the LC sub-pool stays 0 at C1.
- To D1: the `highlight` render mode; `nosnippet`, `max-snippet` and `data-nosnippet` capture; the locator offset unit.
- To G2: T0 windows packed from CT-H5-01 units (`g2-t0`).
- To H4: k + 5 output; `rr-light` window choice; light window ids in the ranked list.
- To H2: the `highlights_fallback:lexical` reason; the Hydrate composite node order (D6).
- To E1: one-GET serving record (IR or rendering + block map, units, display metadata).
- To I1/I2/I5: consume CT-H5-05; cite by cite id; supply `{tokens, tokenizer_id}`.
- To K1: slices: highlight quality by query class and page length; best-window recall@24; length-distribution gate; shared-budget duplicate slice; language slices; replay identity.
- DI-127 → realised (passage → document aggregation stays MaxP in G3; the exact supporting span is returned per result through units).
- DI-128 → realised by CT-H5-05 (pack key = read set + policy + budget + tokenizer + query + ordered candidates + M).
