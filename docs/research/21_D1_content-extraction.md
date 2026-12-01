# 21_D1 — Content extraction: HTML, PDF and office documents to a versioned, section-labelled content artifact

**Stream:** D (document processing)
**Ledger rows covered:** D1
**Researched:** 2026-11-29 (`date -u` at writing: 2026-11-29T23:16:00Z; fetches 2026-11-29T23:06:22Z–23:13:28Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort as dispatched)
**Depends on notes:** 11_B1 (dep; §4.2 Contents, §5.2 fidelity rows), 13_B2 + `docs/design/capacity/`, 14_B3 (INV-1…18, D1, D7, D9, D12), Y2 (HLD v1 frame), 04_A4 (F2, F13, F19, processing digest), 01_A7, 12_B4 (QC-09 slice), 08_A6 via the design-inputs register (DI-056, DI-061, DI-068, DI-073, DI-084, DI-099, DI-140, DI-153). No upstream D-stream note exists; C4/C5 notes are absent (soft deps, assumptions flagged in Open questions).
**Confidence overall:** medium-high. The contract obligations (E2) and the mechanism comparison (E4: three independent 2025–2026 benchmarks plus OSS docs) agree. The CPU and PDF numbers come from a small local timing run and published throughputs (E5 over E4), so they are good to about 2×. Exa's extraction internals are **unknown** beyond five dated disclosures.

> **Labels.** DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids introduced here: `CT-D1-01…06`, `INV-D1-a…c`, `REQ-D1-01…24`, `OQ-D1-1…8`, `RK-D1-1…5`, `CF-D1-1…3`, `DI-D1-1…8`, `CL-D1-1…14`, `S-D1-01…24`. The coordinator assigns final ids at fold. Facts about Exa are as of 2026-11-29 (Q-20).

---

## 0. Verdict

1. **The contract forces a structured artifact, not a text blob.** Exa's `text` options are verbosity `compact | standard | full`, seven section filters, Markdown or light HTML, and two link styles. They apply "to any page Exa holds with section structure, whether cached or fetched live" (F1, DOCUMENTED). So the extraction artifact must be a **section-labelled block document** (`ContentDocument`, CT-D1-01), and text is *rendered* from it per request by a pure, versioned renderer (CT-D1-02). Storing it costs about **+16% bytes at the median** over compact Markdown (+57% at p75), measured on 33 pages (F12). Re-extracting per read would cost ≈ 4,600 vCPUs plus cold history reads (§3).
2. **Main-content extraction is solved for articles and open for everything else.** On a 2026 multi-type benchmark every top system scores F1 ≥ 0.87 on articles, but no system exceeds 0.80 on forums, 0.72 on collections or 0.68 on products. Neural extractors do not close the gap, and they cost 36–237× more per page (F3). The design is therefore a **deterministic native rule-based extractor with layout-type routing, a host-template frequency signal and a JSON-LD fallback** at C0. **Model-labelled template profiles**, distilled into CPU selector rules (the AICC method: GPU inference on ≈ 0.4% of pages, F5), come at C1. Per-page model extraction would need ≈ 22,900 A100-class GPUs at our rate (F6), so it is excluded.
3. **CPU is the cost lever, and implementation speed decides it.** A widely used Python rule cascade measured a 121 ms mean per page. A native C++ DOM extractor measured 7.7 ms (F11). B2's `parse_cpu_ms` = 25 ms holds only for a native-speed implementation. At our extraction rate (≈ 70,600 docs/s mean after skipping byte-identical refreshes) the difference is ≈ 1,800 vs ≈ 8,500–12,800 vCPUs (§3).
4. **PDFs are about 1% of fetches, but their tail cost is two to three orders above HTML.** The text layer costs ≈ 2 ms/page. Layout models cost 6–10 CPU-thread-seconds per page, and VLM OCR ≈ 4.2 pages/s per H100 (F7–F9). So PDFs run in **tiers**: the text layer always, then layout or OCR models only in the background, by trigger and inside a GPU budget (D7). The deadline-bound Contents path never waits on a GPU tier.
5. **Versioning the extractor as a transformation (INV-2) has two traps.** First, an extractor change re-emits FC-1 and can cascade into a full re-embed (181k GPU-h) and a claim re-extraction. Second, a definition digest that covers *all* template profiles would invalidate every document whenever one profile changes. The design separates **three version axes**: the extraction definition (changes the IR), the renderer (changes text from the same IR) and the embedding/claim input projection. It keys each artifact on the *applied* profile only, and gates downstream cascades on materiality (D2, D3).
6. **Evaluation has to be per slice and carry negative controls.** The slices are the seven layout types × the source formats. The negative controls are empty-truth pages, boilerplate "without" snippets, nonce-perturbed copies and post-cutoff pages. A shadow re-extraction diff on stored observations runs before any release (D9). Exa's WebCode separates contents quality from retrieval and builds gold from rendered screenshots + DOM with a multimodal model (F2, DISCLOSED 2026-03).

---

## 1. Scope and boundaries

**D1 owns** the transformation *payload bytes of one committed observation → one `ContentDocument`*, plus the pure renderer that turns a `ContentDocument` and the `text`/`extras` options into Contents and Search text.

| Concern | Owner | D1's interface to it |
|---|---|---|
| Fetching, redirects, SSRF, body-size caps | C4 / C6 | consumes `ObservationCommitted` (CT-B3-10); never fetches anything itself (no subresources) |
| Deciding to render with JS; the browser fleet | C5 | D1 emits the content-insufficiency signal (CT-D1-03); rendered DOM returns as a new observation (representation profile `rendered`) |
| Title, author, dates, language, canonical, JSON-LD *interpretation*, document category | D2 | D1 passes the head metadata and raw structured-data blocks verbatim inside the IR; D2 interprets them |
| Dedup, soft-404, spam, quality, corpus selection, value tier | D3 | D1 provides the main-content projection (the input to fingerprints) and quality signals; D1 never drops content for quality |
| Passage segmentation, highlights, summaries, token budgeting | H5 | D1 provides block ids and span locators (CT-D1-05); H5 segments over blocks |
| Embedding input | G2 | D1 defines the embedding-input projection and its version (D3); G2 owns the model |
| Claim extraction | F2 via FC-1 | FC-1 records carry the content artifact key; evidence cites CT-D1-05 locators |
| The table, backfill engine and activation | E2 / E4 | D1's output is a derived column `content_doc`; activation follows INV-12 |
| Extraction-fidelity evaluation plane | K1 | D1 defines the metric set, slices and gates (D9); K1 runs them |
| Code corpus specifics | I5 | D1 provides code blocks verbatim with a language tag (`extras.codeBlocks`) |

**Out of scope:** OCR model training (HD-9); image understanding beyond alt text and captions at C0; audio and video transcripts.

---

## 2. Requirements

### 2.1 Functional (from the contract; `11_B1` §4.2, §5.2)

- **FR-1 Default text is Markdown with boilerplate stripped** (`includeHtmlTags: false`); light HTML on request.
- **FR-2 Verbosity** `compact` (main content), `standard` (more surrounding page context), `full` ("the most complete rendered text"); "some pages may produce identical standard and full output" (F1).
- **FR-3 Section filters** over {header, navigation, banner, body, sidebar, footer, metadata}, best-effort, with an honest "classification may be unavailable or incomplete" (F1).
- **FR-4 `linkStyle`** `full` (`[anchor](url)`) or `citation` (`[anchor][n]` plus `[n]: url` at the end, which `maxCharacters` may cut off); links removed when omitted (F1).
- **FR-5 Extras** `links`, `imageLinks`, `richImageLinks{url, alt}`, `richLinks{url, anchor}`, `codeBlocks{text, source}` (source = annotated language), 0–1,000 each, in page order (F1).
- **FR-6 `maxCharacters`** up to 5,000,000 on `/contents` (default 5,000,000) and 1,000,000 inline on Search; per URL.
- **FR-7 PDFs and JS-rendered pages "automatically"** (03_A3 F14; Exa Contents quickstart, F1), and office documents (compatible behaviour, PROPOSED).
- **FR-8 Per-URL status.** Extraction failures surface as per-URL statuses inside a 200 (`11_B1` §4.2). D1 adds materialisation states (§5) so that "empty" is distinguishable from "failed" (DI-073).

### 2.2 Non-functional

| # | Requirement | Source |
|---|---|---|
| NFR-1 | Throughput ≥ 91,800 docs/s at peak (mean ≈ 70,600 docs/s that need extraction) | §3 E-1 |
| NFR-2 | L1i allocation: parse + extract + classify ≤ 30 s at p50 *including queueing* (`bud_l1_parse`); CPU work ≪ 1 s | `13_B2` §4.4 |
| NFR-3 | Contents live path: extraction adds ≤ 100 ms p50 / ≤ 300 ms p99 for HTML within the `T + 2 s` deadline | `11_B1` §4.2 (PROPOSED split) |
| NFR-4 | Deterministic: same (definition, payload, context) → byte-identical IR on any host (INV-2 schedule independence) | `14_B3` INV-2 |
| NFR-5 | Attribution: every rendered character maps to a block id and to the observation (INV-5) | `14_B3` INV-5 |
| NFR-6 | Bounded: every input finishes or is classified as failed within time, memory and size guards | DI-061 |
| NFR-7 | Fidelity is measured per slice, and a release cannot regress a slice beyond its confidence interval | REQ-A4-08; DI-153 |

---

## 3. Numbers

All rows are the design point (Q-23). Worksheet ids are cited where they exist. New assumptions are proposed for `assumptions.csv` in Register deltas.

| # | Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|---|
| E-1 | Successful fetches to process | 88,459 /s mean (7.64×10⁹/day) | docs/s, all successful fetches incl. renders | E5 | parse runs on every success | `stage_parse_per_s` |
| E-1b | …minus byte-identical refreshes (reuse the artifact, D2) | **70,579 /s mean; 91,752 /s peak** | docs/s needing extraction | E5 (`identical_refresh_fraction` 0.3 × 5.14×10⁹ refreshes/day skipped) | content-addressed keys save 20% of extraction | `refresh_per_day`, `identical_refresh_fraction` |
| E-2 | CPU at B2's 25 ms/doc | 1,765 vCPU mean | vCPU, extraction only | E5 | native implementation required | `parse_cpu_ms` |
| E-2b | CPU at a Python rule cascade's measured mean (121 ms) | 8,512 vCPU raw; ≈ 12,800 with a 1.5× laptop-to-server factor (E5) | vCPU | E5 on local measurement (F11) | ≈ 7–11k vCPU swing on implementation speed | F11 |
| E-3 | Per-page small-LM extraction for every doc | ≈ 22,900 A100-class GPUs | GPUs at 3.08 pages/s each | E5 on E4 | excluded; total write-GPU line is ≈ 444 | F6; `13_B2` §4.5 |
| E-3b | Template-distilled model labels at 0.4% / 0.5% / 1% of extractions | ≈ 92 / 115 / 229 GPUs | GPUs | E5 on E4 (AICC 0.4%, F5) | C1 budget ≤ 0.5% (D4) | F5, F6 |
| E-4 | PDF share of fetches | ≈ 1% (Common Crawl CC-MAIN-2026-47: 0.95% by header, 0.96% by detected type) | captures, CC crawl mix (≠ our mix) | E4 anchor → E5 | 884 PDFs/s at our rate | F10 |
| E-4b | PDF pages | 8,843 pages/s at 10 pages/PDF (E5 assumption; our arXiv sample averaged 25.3) | pages/s | E5 | sizes every PDF tier | F9 (sample) |
| E-4c | Text-layer extraction | ≈ 2.2 ms/page median → ≈ 20 vCPU | vCPU | E5 measured (F9) | always on, all PDFs | F9 |
| E-4d | Layout-model pipeline on CPU | 6.5–10.2 thread-s/page → 57k–90k threads for all PDF pages | threads | E5 on E4 (Docling Table 1) | never for all PDFs; background trigger only | F8 |
| E-4e | VLM OCR | ≈ 4.2 pages/s per H100 → ≈ 2,100 H100s for all pages; **≈ 42 at a 2% page budget** | GPUs | E5 on E4 (olmOCR Table 6) | `pdf_vlm_page_fraction` = 0.02 (D7) | F7 |
| E-4f | One-off OCR backfill of a 350M-publication vertical at 12 pages each (E5) | 4.2×10⁹ pages ≈ 278k H100-h ≈ $0.74M | pages, one-off | E5 on E1 (350M) + E4 ($176/M pages) | publication vertical is a priced backfill, not a lane | F7; `04_A4` row 37 |
| E-5 | Content store per doc (B2) | 3,500 B (6 KB Markdown ÷ 3 + 1.5 KB extras) → 350 TB/region | bytes, served docs | E5 | baseline for the IR overhead | `content_bytes_per_doc` |
| E-5b | IR overhead: all-sections text ÷ compact Markdown | median 1.16, p25 0.97, p75 1.57 | ratio, 33-page sample | E5 measured (F12) | storing every section is cheap (≈ +16–57% on a store that is ≈ 0.6% of cost) | F12; `cost_content_storage_std` |
| E-5c | Markdown compression | deflate ratio median 2.85 (raw HTML 5.77) | ratio | E5 measured | confirms `content_compression` = 3.0 | F12 |
| E-6 | Compact main-text length | WCXB type-weighted mean ≈ 9,490 chars (articles 11.8k, docs 16.6k, products 3.0k); B2 assumes 6 KB Markdown | chars, benchmark mix (≠ served mix) | E4 → E5 | `text_bytes_per_doc` is the #3 cost mover (+34% total at 12 KB); measure it early | F3; `13_B2` §7 |
| E-7 | Full re-extraction of the served set at 25 ms | 6.94×10⁵ vCPU-h ≈ 69 h on 10,000 vCPUs | vCPU-h, 10¹¹ docs | E5 | ride the refresh sweep (≈ 13 days) unless urgent | `sweep_days` |
| E-8 | Re-render per read instead of storing the IR | 184,179 reads/s × 25 ms ≈ 4,600 vCPU + cold history GETs | vCPU | E5 | store the IR (D1) | `content_reads_per_s` |
| E-9 | A full re-embed caused by an extractor change | 1.36×10¹⁴ tokens ≈ 181k GPU-h ≈ $1.25M | one event | E5 (B2) | materiality gate on the embedding projection (D3) | `backfill_*` |

**What the numbers say.** Storage is cheap and GPUs are scarce, so the IR is stored, models are kept off the per-page path and every cascade is gated. CPU is large, but it scales linearly with implementation speed, so X3 must treat "native-speed DOM extraction" as a hard constraint.

---

## 4. Interfaces

| Contract | Direction | Semantics |
|---|---|---|
| **CT-B3-10** `ObservationCommitted` | E1 → D1 (consumed) | pointer + keys; D1 reads the payload by digest; at-least-once, idempotent on the D1 artifact key (INV-16) |
| **CT-D1-01** `ContentDocument` (derived column `content_doc`) | D1 → H5, Contents/Search hydration, G1, G2, D2, D3, F2 (via FC-1), I5, K1 | §5; keyed per D2; immutable; activation by column generation (INV-12) |
| **CT-D1-02** `TextRendering` (pure renderer) | D1 → serving (Contents, Search hydration, Answer citations) | `render(ContentDocument, text_opts, extras_opts, renderer_version) → {text, extras, block_map}`; deterministic; `renderer_version` is a **release-manifest component** (CT-B3-02), so a pinned read re-renders identically |
| **CT-D1-03** `ContentInsufficiency` signal | D1 → C5 (render escalation), C2 (host history), K2 | `{obs_id, url_key, reason ∈ {empty_main, spa_shell_markers, noscript_only, script_text_ratio, consent_wall, truncated_input}, score, host_template_id}`; advisory, never blocking |
| **CT-D1-04** Extractor definition registry | D1 → control plane (model registry CT-016 pattern), E2, K1 | `{definition_digest, components{parser@v, rules@v, layout_router@v, guards, output_schema@v}, model ids (CT-016) for model tiers, eval report id}`; activation is a gated desired generation |
| **CT-D1-05** `SpanLocator` | D1 → F2 evidence (DI-099), H5 highlights, Answer citations | `{content_key, block_id, start, end}` over the block's canonical text; stable for the life of the artifact; resolvable to the observation (INV-5) |
| **CT-D1-06** Template profile store | D1 internal (C1) | `{host, template_cluster_id, profile_version, selector rules, source model id, validation stats}`; a profile is applied only after it passes its cluster's gate |
| **CT-B3-04** FC-1 | D1 contributes `content_key` and `projection_version` to the record | re-emission on an extractor change only when a projection changes beyond threshold (D3) |
| **CT-016** model gateway | D1 → write GPU pool (consumed; C1/C2 tiers only) | template labelling, PDF layout/OCR; reservations charged to the crawl-class owner (INV-6) |

---

## 5. Data model

```
ContentDocument                                   -- one per (definition, payload, context); immutable
  content_key        = H(definition_digest_applied, payload_digest, context_digest)       -- D2
  definition_digest_applied                        -- base extractor digest + applied profile id@version (or none)
  context            {url_key, final_url, base_href, content_type_header, sniffed_type,
                      representation_profile (static | rendered | pdf_text | pdf_ocr | office), charset_hint}
  lineage            {first_obs_id, payload_digest, t_fetch_first}  -- later identical observations point here
  source_format      html | xhtml | rendered_dom | pdf | docx | pptx | xlsx | odt | text | feed | unsupported
  decode             {charset, source: bom | header | meta_prescan | sniff, confidence: certain | tentative,
                      replacement_chars}
  layout_type        article | forum | product | collection | listing | documentation | service | unknown
                                                     -- structural (WCXB taxonomy); D2 owns the semantic category
  blocks[]           {block_id, parent_id, ordinal,
                      kind: heading(level) | paragraph | list(ordered) | list_item | table | code | quote |
                            math | image | figure | caption | hr | definition | embed | page_break,
                      section: header | navigation | banner | body | sidebar | footer | metadata,
                      visibility: visible | collapsed (tabs, accordions) | hidden,
                      main_score ∈ [0,1], tier_flags {compact, standard, full},
                      text (canonical, NFC), inline runs {link{href_abs, anchor, rel}, emphasis, code},
                      table {rows[][cells{text, colspan, rowspan, header}], caption, rectangular: bool},
                      code {text verbatim, lang?, lang_source: class | data_attr | none},
                      math {tex?, mathml?}, image {src_abs, alt?, caption?, width?, height?},
                      source_anchor {dom_path_hash | (pdf_page, bbox)}, text_hash}
  structured_data[]  {kind: json_ld | microdata | rdfa | opengraph | meta, raw (size-capped), dom_position}  -- for D2
  head               {title_tag, meta_description, canonical_href, robots_meta, hreflang[], base_href}
  outlinks[]         {href_abs, anchor, section, rel, block_id}   -- also feeds C1 discovery
  pagination         {rel_next?, rel_prev?, page_index?}           -- edges, never merges (D11)
  quality            {total_chars, main_chars, boilerplate_char_ratio, link_density_main, hidden_text_chars,
                      template_repeat_ratio, extractor_agreement? (C1 shadow), parse_error_count,
                      insufficiency_reason?}
  projections        {main_text_projection_hash, embed_input_version, claim_input_version}  -- D3
  materialization    ok | empty_legitimate | empty_suspected_client_rendered | unsupported_format |
                     guard_tripped(time | memory | size | depth) | decode_failed | parse_failed
```

**Rules.**
- `block_id` = `H(content_key, ordinal)`. It is stable only within one artifact. A locator never outlives its artifact, and lineage resolves through `content_key` (INV-5).
- `materialization` follows DI-073: `empty_legitimate` (a real empty page) ≠ `empty_suspected_client_rendered` (a JS shell; signal to C5) ≠ `guard_tripped` (a failure, retried under a different profile).
- Hidden text is kept, but marked `visibility: hidden`, and it never appears in `compact` or `standard` (§7.8).

---

## 6. Design: the pipeline

```
ObservationCommitted ─▶ [1 sniff + decode] ─▶ [2 parse, guarded] ─▶ [3 prune + normalise] ─▶ [4 segment into blocks]
   ─▶ [5 layout-type route] ─▶ [6 section labels] ─▶ [7 main-content scoring (+ template profile, + JSON-LD fallback)]
   ─▶ [8 structured elements: tables · code · lists · math · images · links] ─▶ [9 quality + insufficiency]
   ─▶ [10 projections] ─▶ commit content_doc (put-if-absent on content_key) ─▶ outbox → D2, D3, G2, FC-1
PDF/office branch at [1]: text layer (always) ─▶ layout/OCR tier (background, triggered, budgeted) ─▶ same IR
Read time: content_doc + text options ─▶ TextRendering(renderer_version from the read set) ─▶ text, extras
```

1. **Sniff and decode.** The Content-Type header is a hint, not a fact. Common Crawl's header-based and content-detected MIME distributions differ (text/html 98.37% vs 91.86%, F10). So D1 sniffs magic bytes (PDF, ZIP-based office files, BOM, `<html`). It decodes with the WHATWG encoding steps: BOM, then the transport header, then a meta prescan of the first 1,024 bytes, then a sniff with "tentative" confidence (F4). Charset source and confidence are recorded, because mojibake is a silent fidelity failure.
2. **Parse.** An HTML parser that conforms to the WHATWG algorithm builds the same tree for *any* byte sequence, because "the error handling for parse errors is well-defined" (F4). That is what makes extraction deterministic across hosts and versions. The guards cap input bytes, decompressed bytes, node count and nesting depth (the spec itself expects "nesting depth constraints", F4), plus wall time and memory. A tripped guard becomes a materialisation state, never a crash (Resiliparse ships TimeGuard/MemGuard for this, F13).
3. **Prune and normalise.** Drop script, style, template and comments. Mark hidden content (the `hidden` attribute, `aria-hidden`, inline `display:none`, common hidden classes) rather than dropping it. Keep `<noscript>` text as a candidate and as an SPA signal. Resolve URLs against `<base href>`. Normalise text to NFC and collapse whitespace, except inside `pre`/`code`.
4. **Segment.** Block-level elements become blocks, and inline runs keep links and emphasis.
5. **Route by layout type.** A cheap CPU classifier assigns one of seven structural types from DOM features (repeated-card patterns, comment structures, code density, JSON-LD `@type`, section count). The router selects the extraction strategy (F3: page-type routing is what separates the leader from the field). This is a *structural* type, distinct from D2's semantic category.
6. **Section labels.** Exa's seven sections come from landmarks (`header`, `nav`, `aside`, `footer`, `main`, `article`), ARIA roles (`banner`, `navigation`, `complementary`, `contentinfo`, `main`), class and id tokens, position, and **host-template frequency**: a block whose text hash recurs on many pages of the host is template, not body. `metadata` covers bylines, dates and tags near the title. Unlabelled pages fall back to "body = main-content candidates, everything else unlabelled", and a `section_coverage` flag makes the filters honestly best-effort (FR-3).
7. **Main-content scoring.** Inside `body`, blocks are scored on text length, link density, punctuation and stop-word density (language-aware), tag priors, template frequency, and continuity with neighbours. Then the per-type strategy applies:
   - forums keep comment and post containers;
   - service pages merge multiple `<section>`s;
   - listings keep every card;
   - products fall back to JSON-LD (`description`, offers) when the visible DOM is thin;
   - documentation drops the TOC and sidebar navigation but keeps code.

   These are the four structural failure modes WCXB names (F3). `compact` = `body` blocks with `main_score ≥ θ_c`; `standard` adds `metadata`, captions and adjacent context blocks; `full` = every visible section. A C1 template profile (CT-D1-06), when it is active for the page's cluster, replaces steps 6–7 with its selector rules. The heuristic still runs in shadow on a sample for drift detection.
8. **Structured elements** (§7.4).
9. **Quality and insufficiency.** Compute the quality vector and, when warranted, emit CT-D1-03 (§7.7).
10. **Projections.** Compute the main-text projection (whitespace-normalised compact text without URLs) and hash it. This is the input for D3 fingerprints, G2 embeddings and F2 claims, and the hash drives the materiality gates (D3).

**Commit.** `content_doc` is put-if-absent on `content_key`. A redelivered `ObservationCommitted` finds the key and writes nothing new (INV-2, INV-16). A byte-identical refresh of the same URL produces the same key and reuses the artifact; only a pointer row `obs_id → content_key` is written.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Store the IR, render at read time

**Mechanism.** The option space is 3 verbosities × 2⁷ section subsets × 2 markup modes × 3 link modes × `maxCharacters`. Precomputing renderings is combinatorial. Re-extracting from raw bytes per read means a cold history GET (raw payloads sit in the 48.9 PB history, cold after 30 days) plus ≈ 25 ms CPU on 184k reads/s (E-8). The IR keeps every section with labels, and the renderer is a cheap linear walk.
**Invariant.** INV-11 per-result agreement: ranking inputs, text, highlights and summary come from one observation. The renderer adds nothing beyond that observation's IR. Because `renderer_version` is pinned in the release manifest, a pinned read (RM-P) reproduces text exactly (INV-3).
**Decision.** D1 (§10).

### 7.2 Main content: heuristics first, models as rule teachers

**Mechanism.** The mechanism families, ordered by cost:
- (a) full visible text. FineWeb found Common Crawl's WET text "retained too much boilerplate and menu text", and trafilatura-on-WARC trained better models (F14).
- (b) DOM density scoring (Readability);
- (c) shallow block features (boilerpipe, jusText);
- (d) rule cascades with fallbacks (Trafilatura);
- (e) fast native rules (Resiliparse);
- (f) page-type-routed rules;
- (g) small-LM block labelling with constrained decoding (MinerU-HTML/Dripper 0.6B);
- (h) small-LM generation of Markdown (ReaderLM-v2 1.5B);
- (i) a frontier VLM over a screenshot plus the DOM (WebCode's gold).

The evidence (F3, F5, F6):
- (f) leads WCXB at F1 0.859 dev / 0.903 held-out.
- (g) scores 0.827, (e) 0.797, (d) 0.791 and (h) 0.741.
- (g)'s own benchmark puts it at ROUGE-N F1 0.818 vs Trafilatura 0.636, and code-block edit similarity at 0.909 vs 0.131.

Two caveats: the WCXB author built the leading system (tested on the held-out split), and MainWebBench is (g)'s authors' own benchmark. Each benchmark favours its author, but both agree that structured elements and non-article layouts are where quality is decided.

**The scale trick** (AICC, F5). Pages generated from one template share a DOM. Cluster by subdomain and structure, run the model on one representative per cluster, distill its block labels into XPath/CSS retain/prune rules, and apply the rules on CPU to the rest. On 300B Common Crawl HTML documents this gave ≈ 1.2B clusters, i.e. model inference on ≈ 0.4% of pages. PACE (F15) reaches the same shape agentically: an LLM learns a publisher configuration, and a deterministic template runs at inference.
**Invariant.** INV-2: a profile is a versioned input to the definition. A model's labels are persisted with the profile, so replays reuse them and never re-sample (DI-084).
**Decision.** D4.

### 7.3 Versioning the extractor as a transformation (INV-2)

**Mechanism.** `artifact_key = H(definition digest, ordered input ids)` (`14_B3` D1). Three subtleties apply.
- **(i) Granularity of the digest.** If the digest covered the whole template-profile *set*, each of the thousands of daily new profiles would change every document's key. The key therefore covers the base extractor digest plus the **applied** profile id@version only, and a profile change re-keys only its cluster.
- **(ii) The input id is the payload digest plus a context digest, not `obs_id`.** That makes byte-identical refreshes free (E-1b), and including `url_key` keeps sharing within one URL, so a purge (RM2) of a URL deletes exactly its artifacts.
- **(iii) Cascades.** A new extractor re-emits FC-1 (`14_B3` D9 backfill) and changes the embedding input. Unchecked, a cosmetic rule tweak triggers a 181k GPU-h re-embed (E-9) and a KE claim re-extraction (the largest GPU line, `ke_gpu_h_day`).

So D1 defines **projections** with their own versions (embedding input, claim input, dedup input), and downstream work keys on the *projection hash*, not on `content_key`. A new extractor that leaves a document's projection hash unchanged causes no re-embed and no FC-1 re-emission for that document. Rendering changes (Markdown style, the citation-list format) never touch projections.

**Rollout.**
1. Shadow-extract a stratified panel of stored observations.
2. Report per-slice fidelity and the **projection-change fraction**, which predicts the GPU bill.
3. Activate as a desired generation.
4. Ride the refresh sweep (≈ 13 days for the served set; T2 every 45 days) by default.
5. Use a targeted backfill, selected by lineage query (host, profile, layout type, feature), for urgent fixes (DI-140).

A release may hold documents under at most two active extractor generations. Each document's views agree on one (INV-11).
**Decision.** D2, D3.

### 7.4 Structured elements

- **Tables.** A rectangular table (no spans, at most one header row) renders as a GFM table. Anything else renders as a minimal HTML `<table>` inside the Markdown, and is never flattened into prose. Layout tables (one column, or nested navigation) are demoted to paragraphs. The IR keeps cell spans. Evidence: table extraction swings WikiTQ by up to 10 points across extractors (F16), and WebCode scores table recall separately (F2).
- **Code.** Text stays verbatim, with whitespace preserved. The language comes from `class="language-*"`, `lang-*`, `highlight-*` or a data attribute, and populates `codeBlocks.source` (F1). Line-number gutters, prompt markers in separate spans and copy buttons are stripped. Inline `<code>` stays inline. Code is the class where heuristics fail worst: Trafilatura's code edit similarity is 0.131 on MainWebBench (F5), and code is QC-09's slice (`12_B4`).
- **Lists** keep their nesting and ordinals. Definition lists become term/definition pairs.
- **Math.** MathML is converted to TeX where possible. A TeX source (`script type="math/tex"`, KaTeX or MathJax annotations) is kept verbatim, and the rendered glyph spans are dropped.
- **Images** keep `src` (resolved), `alt` and the `figcaption`. With no alt, the image still appears in `imageLinks` but not in text. VLM captions (as an OSS reader does on request, F17) are C2, for T0 documents only and budgeted.
- **Links** are resolved and canonicalised by C1's normaliser policy version. Anchor text and section are kept; `citation` style numbers distinct URLs in first-appearance order.

### 7.5 PDF and office documents

**Mechanism.** The tiers:
- **P0, text layer.** Characters with positions from the PDF content stream; reading order by column and line heuristics; headings by font size; page breaks as blocks. Measured at ≈ 2 ms/page (F9). Always on.
- **P1, layout model.** Layout analysis and table structure, such as DocLayNet/TableFormer-class models. On CPU this costs 0.6–2.45 pages/s on a 16-thread machine (F8), so P1 runs on the write GPU pool.
- **P2, VLM OCR.** olmOCR reports $176 per million pages on an L40S and ≈ 4.2 pages/s per H100, against $6,240 per million for a frontier API (F7). Its "document anchoring" feeds the text layer into the prompt.

**Triggers.** P1/P2 run when the text layer is missing (scans), when its quality fails (replacement-character rate, impossible glyph runs, no spaces), when the document is a table-dense page in T0, or when the source is a dedicated vertical (publications). They always run in the background. A Contents live fetch gets P0 with `contentOrigin` and a `notice` that richer extraction is pending; the GPU result lands as a new `content_doc` generation for the same observation.

**Office documents** go through format converters into the same IR. Slides become sections and sheets become capped tables. The precedent is an OSS reader that converts Word, Excel and PowerPoint via an office suite and then processes the result as HTML/PDF, and Docling parses DOCX/PPTX/XLSX natively (F17, F8).
**Invariant.** INV-6: GPU tiers reserve against the crawl class's budget. INV-2: a P2 output is a nondeterministic model output, so it is persisted and reused on replay (DI-084).
**Decision.** D7.

### 7.6 Multi-page and long documents

- **One observation → one `ContentDocument`.** Paginated articles (`rel=next`, `?page=2`) stay separate documents linked by pagination edges. Merging them would mix observations with different clocks into one result and break INV-11 and INV-7.
- **PDFs are page-addressed.** `page_break` blocks and `(page, bbox)` anchors let a citation name a page.
- **Long documents are not truncated in the IR** up to the 5,000,000-character contract ceiling, and are stored chunked. WebCode notes documentation pages "up to millions of characters" (F2). The bash manual and the SQLite SELECT page in our sample produced 477k and 34k characters.
- **Subpages** (C1) are separate observations on the user-fetch identity, extracted identically.

### 7.7 Interplay with rendering (C5)

**Mechanism.** D1 sees the static DOM first. A JS shell (an empty `#root`/`#__next`, a noscript "enable JavaScript" message, high script bytes against low text) yields almost no main text. WCXB's convention is that the correct output for an SPA shell is **empty**, not boilerplate (F3). Our sample had one such page (0 characters from both extractors) and three listing or home pages where the fast native extractor kept < 30% of the cascade's text. Those were structural misses, not JS.

D1 therefore emits CT-D1-03 with a reason, and C5 decides whether to render (A6-033: escalate when cheap content is insufficient or when history shows client rendering). The rendered DOM returns as a separate observation and is extracted by the same code. If both copies exist, the content head (rule W1) picks the newest admissible one. D1 never prefers a render on its own.
**Invariant.** INV-8 (fail loud): an SPA shell is `empty_suspected_client_rendered`, which serving discloses (`CONTENT_NOT_CACHED` or a notice) rather than returning navigation chrome as content.

### 7.8 Untrusted content and safety

- **Page content is data, never instructions** (DI-061). D1 executes no script; rendering belongs to C5's sandbox.
- **Hidden text** is a known injection and spam vector. It is kept in the IR (`visibility: hidden`), excluded from `compact` and `standard`, included in `full` only when it is collapsed UI (tabs, accordions) rather than `display:none` (OQ-D1-4), and counted in `quality.hidden_text_chars` for D3.
- **Output sanitisation.** In `includeHtmlTags` mode the renderer emits a fixed allow-list of tags with no attributes except `href`/`src` (http(s) only). An OSS extractor's own guidance is to sanitise its output before rendering untrusted HTML (F13).
- **Resource guards** cover decompression bombs, giant DOMs and pathological nesting (NFR-6).

---

## 8. Evaluation method (extraction fidelity; feeds K1)

**Gold.**
- **(a) Public benchmarks.** WCXB (2,008 pages, 7 layout types, CC-BY-4.0, dev/test split, SPA negatives, `with`/`without` snippets; F3); the Bevendorff et al. combined set (≈ 3,985 pages from eight datasets; ROUGE-LSum and Levenshtein tooling; F18); MainWebBench and its 545-page structured subset (F5).
- **(b) Our own gold, built WebCode-style** (F2). Render the page in a browser, screenshot it end to end, and give the screenshots plus the DOM to an off-the-shelf multimodal model, asking for faithful Markdown of the substantive body. A sampled subset is human-audited. The gold is stratified by layout type × source format (static HTML, rendered, PDF born-digital, PDF scanned, office) × language × value tier.

**Metrics** (all per slice, with bootstrap CIs):
- word-bag P/R/F1 (WCXB);
- ROUGE-LSum (Bevendorff) or ROUGE-N F1 (n = 5, MainWebBench) for order-sensitive fidelity;
- `with`-snippet recall (completeness) and `without`-snippet inclusion (boilerplate contamination);
- **code-block recall and edit similarity**, **table recall** and **structure** (headings, lists, tables preserved; WebCode);
- **signal** = gold length ÷ extracted length;
- **accuracy** of numbers, names and code (LLM-judged, WebCode);
- section-label accuracy against a labelled sample (needed for FR-3's honesty);
- materialisation-state accuracy (empty vs failed vs SPA).

**Negative controls** (the WebCode-style option the row asks for, made concrete):
- **NC-1 empty-truth pages:** SPA shells, soft-404s, consent walls. The correct output is empty or flagged (WCXB scores 1.0 only for empty).
- **NC-2 boilerplate snippets** that must not appear.
- **NC-3 nonce-perturbed copies.** Insert a unique synthetic fact into a stored page copy. LLM-judged completeness and in-document groundedness must find the nonce, which defeats a judge answering from parametric memory. WebCode's example was a JS shell scored "correct" because the model had memorised the docs (F2).
- **NC-4 post-cutoff pages** (content newer than the judge model's training).
- **NC-5 adversarial hidden text** that must not reach `compact`.

**Downstream metrics** (K1 owns them; D1 consumes them): in-document groundedness (does the compact text contain the answer?); retrieval groundedness on QC-09 and other slices; KE extraction precision on fixed observations (F6 plane).

**Online monitors.**
- Per-host output-length and section-coverage drift.
- `materialization` state rates.
- **Extractor disagreement:** a native heuristic and the active profile, sampled. 61% of pages that survive a fixed filter do so for only one of three extractors (F16), so disagreement is a cheap error detector.
- Cluster-size alarms shared with D3.

**Release gate** for every new definition:
1. No slice regresses beyond its CI.
2. NC pass rates hold.
3. The shadow diff on ≥ 10⁵ stratified stored observations reports the projection-change fraction and the implied GPU cascade (E-9). Above a threshold, the release needs explicit approval as a planned backfill.
4. Byte-identical replay holds: same input → same IR on two architectures.

---

## 9. Trade-offs and alternatives

### 9.1 HTML extraction approaches

| Approach (mechanism) | Quality evidence | Cost evidence | Failure mode | Verdict |
|---|---|---|---|---|
| Full visible text (WET-style, html2text) | trafilatura bench F 0.66–0.69; WET "too much boilerplate and menu text" (FineWeb) | cheapest | chrome in every answer; dedup and embeddings polluted | `full` verbosity rendering only |
| DOM density scoring (Readability) | WCXB F1 0.674; trafilatura bench (readability-lxml) 0.853 | 785 ms/p (WCXB run); measured 80 ms mean (Python port) | single-node: drops multi-section and listing pages | building block (density feature) |
| Shallow block classifiers (boilerpipe, jusText) | WCXB 0.687 / 0.707; jusText −3.6 pts HumanEval on code | fast | drops short blocks: code, tables, comments | feature source only |
| Rule cascade + fallbacks (Trafilatura) | WCXB 0.791 dev / 0.841 test; own bench F 0.926 | 97 ms/p (WCXB); measured 121 ms mean, 66 ms median | weak on code (0.131 edit sim.), forums 0.575, collections 0.518 | reference baseline; not the production core (CPU) |
| Fast native rules (Resiliparse) | WCXB 0.797 dev / 0.817 test; 22.8% boilerplate inclusion | 28 ms/p (WCXB); measured 7.7 ms mean | high recall, more boilerplate; missed listings in our sample | speed reference for our native core |
| **Page-type-routed native rules (chosen core, C0)** | WCXB leader 0.859 / 0.903 (author's own system: caveat) | 44 ms/p (WCXB) | router misclassification; long tail of types | **chosen**: route + per-type strategy + template frequency + JSON-LD fallback |
| Small-LM block labelling, constrained (Dripper/MinerU-HTML 0.6B) | WCXB 0.827; MainWebBench 0.818 vs 0.636; code 0.909 | 3.08 pages/s/A100; 1,570 ms/p | article bias; GPU cost; no hallucination (labels only) | **teacher** for template profiles (C1), not per page |
| Template distillation (AICC) | quality "equivalent to individual page processing" (authors' claim) | GPU on ≈ 0.4% of pages | template drift; cluster mis-assignment | **chosen** for C1 (D4) |
| Agentic per-publisher config (PACE) | beats scalable non-manual baselines (abstract) | LLM at config time only | config staleness | variant of C1 for T0 hosts |
| Generative small LM (ReaderLM-v2 1.5B) | WCXB 0.741; below three heuristics | 10,410 ms/p | generative output can invent text (no span locators) | rejected: breaks INV-5 span attribution |
| Frontier VLM on screenshot + DOM | gold quality (WebCode) | ~$6k per million pages class (PDF analogue, F7) | cost; nondeterminism | **gold only** (§8) |
| Union of extractors | +71% token yield at equal benchmark scores (pretraining) | k× CPU | conflicting texts for one result | **monitor** (disagreement), not output |

### 9.2 PDF approaches

| Tier | Mechanism | Cost | Use |
|---|---|---|---|
| P0 text layer (pdfium/PDF.js class) | content-stream text + positions | ≈ 2 ms/page (measured) | always |
| P1 layout + table models (Docling class) | layout detection + table structure + OCR optional | 0.6–2.45 pages/s per 16-thread CPU node; GPU much faster | triggered, GPU pool |
| P2 VLM OCR (olmOCR class; MinerU; Marker) | page image (+ text-layer anchor) → linearised Markdown | $176 / $596 / $1,484 per M pages (olmOCR / MinerU / Marker, olmOCR's table) | scans, failed text layers, T0, verticals |
| Nougat-class academic OCR | ViT OCR to markup, math-strong | not measured here | option for publications math |

### 9.3 How Exa appears to do it (comparison only; Q-14)

- **DISCLOSED (2025-03, `04_A4` F2; CL-064):** a "custom-built html parser", with output stored in S3.
- **DISCLOSED (2025-06, `04_A4` F19):** Markdown as the default extraction, with boilerplate stripped.
- **DOCUMENTED (fetched 2026-11-29, F1):** section structure is held per page; verbosity and section filters apply "whether cached or fetched live". INFERRED: an IR with section labels exists in their content store (Nebula, "parsed content … from S3", 01_A7).
- **DISCLOSED (2026-03, F2):** a "dedicated ingestion pipeline focused on fresh, clean results over full-page chrome" for code, and an extraction evaluation with rendered gold. Self-reported WebCode scores (Exa vs two competitors, 250 URLs) put Exa first on six of seven dimensions (e.g. completeness 82.8, code recall 96.7, ROUGE-L 83.2). This is a vendor benchmark (E1), not a target (REQ-A4-10 spirit).
- **DISCLOSED (2026-07-23, F2b):** "OCR and document-parsing models" turn research PDFs into searchable text for a ~350M-publication index.
- **UNKNOWN:** their main-content algorithm, whether models label pages, their PDF tiering, their versioning and backfill policy.

---

## 10. Decisions

### D1 — The extraction artifact is a section-labelled block IR; text is rendered per request

**Options considered:** (a) store compact Markdown only; (b) store the three verbosities pre-rendered; (c) **IR + pure renderer (chosen)**; (d) re-extract from raw at read time.
**Why not the others:** (a) cannot honour `full`, section filters or `linkStyle` without re-extraction (FR-2…4). (b) still misses 2⁷ section subsets and link modes, and costs ≈ 3× storage. (d) costs ≈ 4,600 vCPU plus cold history GETs on the hot read path (E-8). (c) costs +16% bytes at the median (E-5b) on a store that is ≈ 0.6% of system cost.
**Invariant:** INV-11 (one observation per result), INV-3 (`renderer_version` in the manifest makes pinned reads reproducible), INV-18 (compat rendering exact).
**Failure mode:** a renderer bug corrupts text everywhere at once. *Mitigation:* the renderer version is a release component; roll back by a forward release that names the previous renderer. No re-extraction is needed.

### D2 — Content-addressed artifact key on the applied definition, payload digest and fetch context

**Decision:** `content_key = H(base_extractor_digest, applied_profile@version | none, payload_digest, H(url_key, final_url, base_href, content_type, representation_profile))`.
**Options considered:** (a) key on `obs_id` (B3's default reading); (b) key on the payload digest alone (cross-URL sharing); (c) **digest + URL context (chosen)**; (d) a digest over the whole profile set.
**Why not the others:** (a) re-extracts every byte-identical refresh (≈ 1.5×10⁹/day, E-1b). (b) breaks relative-link resolution and purge scoping (a purge of URL A must not delete URL B's artifact). (d) re-keys the corpus whenever any profile changes.
**Invariant:** INV-2 (one selected output per key; schedule independence), INV-4/RM2 (purge scope = URL).
**Failure mode:** a context field that affects output is missing from the key, so two different outputs collide under one key. *Mitigation:* the definition's output schema declares every input it reads; a CI test perturbs each context field and asserts that either the key changes or the output is identical.

### D3 — Three version axes, and materiality-gated cascades

**Decision:** separate (i) the extraction definition (IR), (ii) the renderer (text from the IR) and (iii) projections (`embed_input_version`, `claim_input_version`, `dedup_input_version`). Downstream re-embedding, FC-1 re-emission and claim re-extraction key on the **projection hash**, so a new extractor that leaves a document's projection unchanged triggers nothing. B2's simhash gate (REQ-B2-08) applies to projection changes.
**Options considered:** (a) one version for everything; (b) re-embed and re-emit on any `content_key` change; (c) **projection-keyed cascades (chosen)**.
**Why not the others:** (a) and (b) turn a whitespace fix into a 181k GPU-h re-embed and a KE-wide claim re-extraction (E-9; `ke_gpu_h_day`).
**Invariant:** INV-2, INV-12 (activation by desired generation), INV-B2-b (no expensive re-derivation below threshold).
**Failure mode:** a real semantic change slips under the materiality threshold (for example one changed number), so embeddings are stale. *Mitigation:* the gate compares the exact projection hash first; only near-identical projections are skipped, and the skip is recorded per document. Claim inputs use exact hashes, with no similarity skip, because claims are literal.

### D4 — Deterministic native rule core (C0); model-labelled template profiles (C1, ≤ 0.5% GPU)

**Decision:**
- **C0:** a native-speed, WHATWG-conformant parser plus layout-type routing, section labelling, host-template frequency, per-type strategies and a JSON-LD fallback. Target ≤ 25 ms mean CPU.
- **C1:** cluster pages by host and template. Off-the-shelf small-LM block labelling (constrained, labels only) runs on representatives and drift samples, and is distilled into selector rules. Rules activate per cluster only after passing that cluster's gold or agreement gate. The budget is ≤ 0.5% of extractions (≈ 115 A100-class GPUs, E-3b), charged to the crawl class.
- **Never** generative per-page extraction on the write path.

**Options considered:** (a) Trafilatura-class Python cascade; (b) per-page small LM; (c) **native rules + template distillation (chosen)**; (d) generative small LM; (e) a union of extractors.
**Why not the others:** (a) needs ≈ 8.5–12.8k vCPU (E-2b) and is weak on code and forums. (b) needs ≈ 22,900 GPUs (E-3). (d) is slower and worse, and its generated text breaks span attribution. (e) yields conflicting texts per result.
**Invariant:** INV-2 (profiles and labels persisted, replay reuses them; DI-084), INV-6 (GPU reservations), HD-9 (off-the-shelf models; rule synthesis is configuration, see OQ-D1-1).
**Failure mode:** a template redesign makes a profile's selectors match nothing or the wrong region. *Mitigation:* per-cluster drift monitors (main_chars collapse, disagreement with the shadow heuristic). When drift trips, the cluster automatically falls back to the C0 heuristic and the profile is re-labelled. The fallback is a new desired generation for that cluster only.

### D5 — Fidelity, not filtering

**Decision:** D1 never drops content for quality, spam or policy reasons. Every block lands in a labelled section, or in a recorded pruned class (script, style, hidden). Selection belongs to D3, safety to K3, ranking to H.
**Options considered:** (a) filter low-quality text during extraction; (b) **label only (chosen)**.
**Why not the others:** filtering inside an extractor is invisible to lineage. A quality-model change would then be indistinguishable from an extraction change, and dropped text cannot be recovered without re-extraction (DI-070: separate source, extraction and serving layers).
**Invariant:** INV-D1-b (conservation: every visible text byte of the parsed DOM is accounted for in exactly one block or one pruned class); INV-5.
**Failure mode:** IR bloat on pathological pages. *Mitigation:* size guards, with `guard_tripped(size)` and the first N MB kept (`truncated_input` flag).

### D6 — Structured elements survive as structure

**Decision:** tables (GFM if rectangular, else an inline HTML table; never prose), verbatim code with a language tag, nested lists, math as TeX, images as alt/caption/URL. Rules per §7.4.
**Options considered:** (a) flatten to text; (b) **typed blocks with format-specific rendering (chosen)**.
**Why not the others:** structured-element loss costs downstream quality measurably: up to 10 points on WikiTQ and 3 on HumanEval from extractor choice (F16); code edit similarity 0.13 vs 0.91 (F5); code is a first-class class (QC-09).
**Invariant:** INV-5 (cells and code lines are addressable by locator).
**Failure mode:** a layout table is rendered as a data table, or the reverse. *Mitigation:* a layout-table detector (one column, nested navigation, form controls) plus a table-recall slice metric.

### D7 — PDF and office tiering; GPU tiers in the background only

**Decision:** P0 text layer for every PDF (≈ 20 vCPU total, E-4c). P1/P2 models only by trigger (no or garbled text layer, T0 table-dense, vertical sources) within `pdf_vlm_page_fraction` = 2% of PDF pages (≈ 42 H100-class GPUs, E-4e). Vertical OCR backfills (publications) are planned, priced jobs (E-4f). The Contents live path serves P0 and discloses pending enrichment. Office formats convert into the same IR.
**Options considered:** (a) text layer only; (b) VLM OCR on every page (≈ 2,100 H100s); (c) **tiered (chosen)**.
**Why not the others:** (a) fails scans and complex tables, which are exactly the publication vertical's content (Exa: "important information may be buried in … a table, an appendix, or a scanned document", F2b). (b) costs ≈ 5× the whole write-GPU line.
**Invariant:** INV-6, INV-2 (persisted model output), INV-8 (the pending enrichment is disclosed).
**Failure mode:** an OCR model hallucinates digits in a table. *Mitigation:* document anchoring (text-layer tokens constrain the output, F7), a per-page agreement score against P0 where P0 exists, and a numeric-token audit in the gate.

### D8 — Content-insufficiency signal to C5; empty is a valid answer

**Decision:** D1 classifies JS shells as `empty_suspected_client_rendered` and emits CT-D1-03. It never substitutes chrome. Host-level rates feed C5's render-by-default host list.
**Options considered:** (a) D1 requests renders directly; (b) **advisory signal, C5 decides (chosen)**; (c) render everything.
**Why not the others:** (a) bypasses render budgeting (INV-6) and the admission accounting (HD-11). (c) renders 100% of fetches against a 12% budget (`render_fraction`).
**Invariant:** INV-8 (fail loud), INV-6.
**Failure mode:** a false SPA positive on short legitimate pages wastes renders. *Mitigation:* the signal carries reasons and a score, C5 thresholds per host with history, and K2 tracks the render yield.

### D9 — Evaluation method and release gate

**Decision:** §8 in full: per-slice metrics with CIs, five negative controls, shadow re-extraction diff with the projection-change fraction, byte-identical replay, online disagreement monitors.
**Options considered:** (a) one aggregate ROUGE score on an article benchmark; (b) LLM-judged correctness of downstream answers; (c) **sliced fidelity + negative controls + cascade cost (chosen)**.
**Why not the others:** (a) is saturated on articles (F1 ≥ 0.87 for all, F3) and blind to the 47% of non-article pages. (b) is masked by parametric memory (WebCode's JS-shell example, F2).
**Invariant:** INV-3 (no activation without a passing gate), INV-2.
**Failure mode:** the gold drifts from the live web (aging HTML). *Mitigation:* refresh a quarter of our gold every quarter from current crawl samples, and keep the public sets as fixed anchors.

### D10 — Determinism and safety envelope

**Decision:** the extractor is a pure function. It uses no wall clock, randomness, network or locale-dependent formatting, and no float-order-dependent scoring (fixed-point scores or fixed summation order). Guards cover bytes, decompressed bytes, nodes, depth, time and memory. Model tiers persist their outputs.
**Options considered:** (a) best-effort determinism; (b) **strict purity + persisted model outputs (chosen)**.
**Why not the others:** (a) breaks INV-2 schedule independence and the byte-identical replay gate, and it makes Snapshot's lazy re-parse (`13_B2` D6) irreproducible.
**Invariant:** INV-D1-a (determinism), INV-2.
**Failure mode:** a guard limit change alters outputs silently. *Mitigation:* guard limits are part of the definition digest.

### D11 — Multi-page: edges, not merges; page-addressed PDFs

**Decision:** per §7.6.
**Options considered:** (a) merge paginated series into one document; (b) **separate documents with pagination edges (chosen)**.
**Why not the others:** (a) mixes observations and clocks in one result (INV-11, INV-7), and one page's removal would have to rewrite the merged artifact (INV-4).
**Invariant:** INV-11, INV-4.
**Failure mode:** an agent gets page 2 without page 1's context. *Mitigation:* serving can expose `pagination` edges (an `extended` field, H5/B1 choice).

### D12 — Span locators are the attribution contract

**Decision:** every downstream reference to content (F2 evidence, H5 highlights, Answer citations) uses CT-D1-05 `{content_key, block_id, start, end}` over canonical block text. The renderer returns a `block_map` so rendered offsets map back.
**Options considered:** (a) character offsets into rendered Markdown; (b) **block-relative locators over the IR (chosen)**.
**Why not the others:** (a) changes whenever the renderer or options change (verbosity, link style), so evidence would rot on every renderer release.
**Invariant:** INV-5, DI-099 (evidence locator into a versioned artifact).
**Failure mode:** a locator points into an artifact that was purged. *Mitigation:* purge cascades to evidence rows (E5 owns purge); dangling locators resolve to `PURGED`, never to other text.

---

## 11. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | An extractor release strips main content on one CMS | per-host main_chars collapse; D3 giant-cluster alarm; disagreement monitor | pin the previous generation for affected hosts (desired generation); lineage query finds the affected `content_key`s; re-derive; republish | INV-1, INV-2, INV-3 |
| FD-2 | A template redesign breaks a C1 profile | profile drift monitor (selector match rate, length ratio vs shadow heuristic) | auto-fallback to C0 for the cluster; re-label | INV-2, INV-12 |
| FD-3 | Charset misdetection produces mojibake for a ccTLD | `replacement_chars` rate; language-ID confidence drop (D2) | fix the decode rule; targeted backfill by `decode.source = sniff` and ccTLD | INV-2 |
| FD-4 | A decompression bomb or a 10⁶-depth DOM | guard trip counters | `guard_tripped` state; no worker crash; host flagged to C3 | NFR-6 |
| FD-5 | A cosmetic rule change is about to re-emit 10¹¹ FC-1 records | shadow diff: projection-change fraction | gate blocks activation; the change ships as renderer-only, or the projection threshold is revisited | INV-B2-b |
| FD-6 | The OCR model hallucinates table digits | P0 agreement score; numeric audit | revert the P2 generation for affected pages; keep P0 | INV-2, INV-8 |
| FD-7 | A JS-shell host starts serving chrome-only HTML to the crawler (cloaking) | `empty_suspected_client_rendered` rate per host | C5 renders by default for the host; D3 cloaking signal | INV-8 |
| FD-8 | Extraction backlog after a fleet outage | queue age and bytes (DI-068) | reduce fetch admission, keep payloads durable, replay idempotently | INV-16 |
| FD-9 | A non-deterministic dependency upgrade (e.g. a Unicode table update) | the byte-identical replay gate fails on two architectures | pin the dependency inside the definition digest | INV-D1-a |

---

## 12. Evolution (v0 → design point)

| Stage | Extraction | Scale |
|---|---|---|
| **v0** (X4 S0) | one native rule core; IR + renderer; P0 PDFs; office via converter; WCXB plus a small rendered gold; replay test | 5×10⁶ docs; < 1 core |
| **C0 design point** | layout router; host-template frequency; JSON-LD fallback; projections + gates; CT-D1-03 to C5; per-slice gates in K1 | ≈ 1,800 vCPU mean, ≈ 2,300 peak |
| **C1** | template profiles (≤ 0.5% GPU); P1 layout models by trigger; PACE-style config for T0 publishers | + ≈ 115 GPUs |
| **C2** | P2 VLM OCR (≤ 2% of PDF pages); publication backfill; VLM image captions for T0 docs without alt | + ≈ 42 GPUs; one-off ≈ $0.74M |
| **10× (deliberately unchanged)** | per-page generation stays off; IR schema stays; rendering stays read-time | CPU and GPU scale linearly with fetch rate, not with the served set |

---

## 13. Invariants upheld

- **INV-1:** D1 reads payloads by digest and never writes to observations.
- **INV-2:** content-addressed keys (D2), persisted model outputs, determinism (D10), schedule independence (put-if-absent).
- **INV-3:** activation by desired generation and gate (D9); the renderer is a release component (D1).
- **INV-4:** purge scope per URL (D2); locators never resolve to other text after a purge (D12). Read-time suppression is upstream of rendering.
- **INV-5:** span locators and block maps (D12).
- **INV-6:** GPU tiers reserve against crawl-class budgets (D4, D7).
- **INV-7:** D1 stamps no freshness clocks; `t_fetch` comes from the observation.
- **INV-8:** materialisation states and the pending-enrichment notice (D7, D8).
- **INV-11:** one observation per artifact; edges, not merges (D11).
- **INV-12:** generations per column and per cluster.
- **INV-16:** idempotent commit.
- **INV-18:** exact `compat` rendering.

**Proposed (Δ):**
- **INV-D1-a Determinism.** The same (definition, payload, context) yields a byte-identical IR on every host and architecture.
- **INV-D1-b Conservation.** Every visible text byte of the parsed DOM is in exactly one block or a recorded pruned class. D1 never drops content for quality.
- **INV-D1-c Locator stability.** A span locator resolves to the same characters for the life of its artifact, and never to different text.

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`04_A4` F2, 2025-03): a custom HTML parser, S3 storage.
> - **DOCUMENTED** (Exa Contents API reference, fetched 2026-11-29): section filters and verbosity apply to cached and live pages.
> - **DISCLOSED** (WebCode blog, 2026-03): dedicated code ingestion; extraction gold from rendered screenshots + DOM with a multimodal model.
> - **DISCLOSED** (publications blog, 2026-07-23): OCR and document-parsing models for ~350M publications.

---

## Findings (evidence)

### F1 — Exa's text contract: verbosity, sections, link styles, extras, structure held "whether cached or fetched live"

**Claim:** Exa's Contents reference defines `verbosity` (compact = main content; standard = more surrounding context; full = "most complete rendered text"; standard and full may be identical), best-effort section filters over seven classes, `linkStyle` full/citation, `includeHtmlTags`, `maxCharacters` ≤ 5,000,000 (default 5,000,000), extras including `codeBlocks{text, source}`, `richImageLinks{url, alt}` and `richLinks{url, anchor}`. It states that "`verbosity` and section filters apply to any page Exa holds with section structure, whether cached or fetched live". The quickstart says Contents handles "JavaScript-rendered pages, PDFs, and complex layouts automatically".
**Status:** VERIFIED
**Evidence class:** E2 docs/API
**Evidence:** https://exa.ai/docs/reference/get-contents.md (OpenAPI excerpt, text options and extras schemas); https://exa.ai/docs/contents/quickstart.md.
**Retrieved:** 2026-11-29T23:06:22Z (reference); 2026-11-29T23:12:27Z (quickstart)
**Implication for the spec:** D1 (IR + renderer); FR-1…7; REQ-D1-01…04.
**Outline delta:** CONFIRMS `11_B1` §4.2; EXTENDS it with the "held with section structure" statement (INFERRED: a stored IR).

### F2 — WebCode: contents quality evaluated separately; rendered gold; seven metrics; memorisation masks correctness

**Claim:** Exa's WebCode separates contents quality from retrieval quality. Gold extractions come from rendering in a cloud browser, full-page screenshots and the DOM fed to a multimodal model. Scoring uses LLM-judged completeness, accuracy and structure plus deterministic signal, code recall, table recall and ROUGE-L on 250 URLs. Self-reported results put Exa first on six of seven dimensions (completeness 82.8, signal 94.5, structure 81.8, accuracy 89.3, code recall 96.7, ROUGE-L 83.2; table recall 91.9 vs a competitor's 92.2). Extraction lengths ranged 1×–13× of gold on one page. A JS-shell fetch was still "answered correctly" from memorised docs, which motivates discriminative groundedness. The post also discloses "a dedicated ingestion pipeline focused on fresh, clean results over full-page chrome" for code, and documentation pages that "run up to millions of characters".
**Status:** VERIFIED (vendor self-report; numbers not reproduced)
**Evidence class:** E1 disclosure
**Evidence:** https://exa.ai/blog/webcode.md (A4 dates the post 2026-03-23).
**Retrieved:** 2026-11-29T23:06:22Z
**Implication for the spec:** §8 gold method; NC-3/NC-4; metric set; long-document cap (§7.6).
**Outline delta:** CONFIRMS `04_A4` F13; EXTENDS with the metric definitions.

### F2b — Publications: OCR and document-parsing models; content buried in tables, appendices, scans

**Claim:** Exa's ~350M-publication index is built with "OCR and document-parsing models to turn research PDFs into high-quality searchable text". The post notes that information "may be buried in a long PDF, a table, an appendix, or a scanned document" and that the same paper appears at several URLs.
**Status:** VERIFIED
**Evidence class:** E1 disclosure
**Evidence:** https://exa.ai/blog/publications-search.md (dated Jul 23, 2026).
**Retrieved:** 2026-11-29T23:06:22Z
**Implication for the spec:** D7 triggers (vertical sources); E-4f backfill.
**Outline delta:** CONFIRMS `04_A4` row 37.

### F3 — WCXB: article extraction saturated; structured page types open; neural systems do not close the gap

**Claim:** On WCXB (2,008 pages, 1,613 domains, seven structural page types, collected Sep 2025–Mar 2026):
- every top system scores F1 0.871–0.932 on articles, but no system exceeds 0.80 on forums, 0.72 on collections or 0.68 on products;
- the page-type-routed rs-trafilatura leads (dev 0.859, held-out 0.903, 44 ms/page), but it was developed by the author on the dev set;
- MinerU-HTML 0.827 (1,570 ms/page on an A100), Resiliparse 0.797 (28 ms; 22.8% boilerplate-snippet inclusion), Trafilatura 0.791 (97 ms), ReaderLM-v2 0.741 (10,410 ms), Readability 0.674;
- the structural failures are comment classes treated as boilerplate (forums), JSON-LD-only content (products), multi-section layouts (service pages) and single-node extraction on listings;
- SPA shells have empty ground truth, and an extractor that returns boilerplate scores 0;
- mean main-content length by type ranges from 2,979 (product) to 16,632 (documentation) characters.
**Status:** VERIFIED (single-author benchmark; LLM-assisted annotation with one human reviewer; the author's own system leads)
**Evidence class:** E4 paper
**Evidence:** arXiv 2605.21097v1 abstract (export API) and full HTML (§3 taxonomy, §4.3 annotation, §6 Tables 5–9, §7).
**Retrieved:** 2026-11-29T23:07:15Z (abstract); 2026-11-29T23:07:24Z (HTML)
**Implication for the spec:** layout-type routing (§6 step 5); per-type strategies; per-slice gates (D9); E-6.
**Outline delta:** EXTENDS 12_B4's QC-09 slice to all layout types.

### F4 — WHATWG parsing makes any byte stream parse deterministically; encoding confidence; depth limits expected

**Claim:** The HTML standard "defines the parsing rules for HTML documents, whether they are syntactically correct or not". Error handling for parse errors "is well-defined". Implementations are recognised to impose "nesting depth constraints". Encoding detection has tentative/certain confidence, and a prescan over the first 1,024 bytes is encouraged.
**Status:** VERIFIED
**Evidence class:** E4 upstream spec
**Evidence:** https://html.spec.whatwg.org/multipage/parsing.html
**Retrieved:** 2026-11-29T23:08:56Z
**Implication for the spec:** a conformant parser is a determinism prerequisite (D10); decode provenance in the IR (§5).
**Outline delta:** EXTENDS INV-2 with a parser-conformance requirement.

### F5 — AICC / MinerU-HTML: block labelling by a 0.6B LM, template distillation to XPath rules on ≈ 0.4% of pages, typed intermediate representation

**Claim:** MinerU-HTML:
- frames extraction as block-level binary sequence labelling with constrained decoding (vocabulary restricted to "main"/"other");
- reports ROUGE-N F1 0.818 vs Trafilatura 0.636 on its own 7,887-page MainWebBench, and code-block edit similarity 0.909 vs 0.131;
- cuts input from 44,706 to 5,735 tokens by simplification;
- for web scale, clusters pages by subdomain and structure, runs the model on one representative per cluster, synthesises XPath/CSS rules and propagates them on CPU: ≈ 1.2B clusters over 300B HTML documents, i.e. GPU inference on ≈ 0.4% of pages;
- converts Main-HTML first to a typed content list (title, paragraph, code, table, formula) and then to Markdown;
- reports a +1.08 pp pretraining gain over identically filtered Trafilatura text.
**Status:** VERIFIED (authors' own benchmark and efficiency claims)
**Evidence class:** E4 paper
**Evidence:** arXiv 2511.16397v2 abstract; HTML §2.1–§2.2, §3.1–§3.3.
**Retrieved:** 2026-11-29T23:07:15Z; 2026-11-29T23:07:24Z
**Implication for the spec:** D4 (C1 template profiles); D1 (typed IR is the converging design).
**Outline delta:** — (new mechanism input).

### F6 — Dripper: 3.08 pages/s per A100 for a 0.6B extraction model

**Claim:** Dripper (the MinerU-HTML extraction model) reaches "a throughput of 3.08 pages per second on a single A100 GPU", and its authors claim it rivals much larger LLMs on WebMainBench (7,809 pages).
**Status:** VERIFIED (abstract)
**Evidence class:** E4 paper
**Evidence:** arXiv 2511.23119v3 abstract (export API).
**Retrieved:** 2026-11-29T23:07:56Z
**Implication for the spec:** E-3 (per-page model infeasible: ≈ 22,900 GPUs); E-3b.
**Outline delta:** —

### F7 — olmOCR: cost and throughput of VLM PDF linearisation; comparison table

**Claim:** olmOCR (a fine-tuned 7B VLM):
- converts a million PDF pages for ≈ $176 on an L40S ($178 on an H100: 3,050 tokens/s, 5,632 pages/USD at $2.69/h);
- compares with GPT-4o batch at $6,240, Marker at $1,484, MinerU at $596 and Gemini Flash 2 batch at $249 per million pages;
- measured a 12% retry rate;
- uses "document anchoring", which feeds a pypdf-derived representation of the page's text and structure into the prompt.
**Status:** VERIFIED
**Evidence class:** E4 paper
**Evidence:** arXiv 2502.18443v3 abstract; HTML Table 6, §4.3, Appendix A.
**Retrieved:** 2026-11-29T23:07:15Z; 2026-11-29T23:08:06Z
**Implication for the spec:** E-4e/E-4f; D7 (P2 tier, anchoring as hallucination control).
**Outline delta:** —

### F8 — Docling: layout + table-structure pipeline throughput on CPU; multi-format IR

**Claim:**
- Docling's standard pipeline (DocLayNet layout model, TableFormer tables, OCR disabled) processed 225 pages at 0.60–2.45 pages/s on 16-core CPUs (Xeon E5-2690 and M3 Max; 4 or 16 threads; native or pypdfium backend), with 2.4–6.2 GB peak memory.
- Typical tables take 2–6 s each.
- The current README lists PDF, DOCX, PPTX, XLSX, HTML and more, parsed into one "DoclingDocument" representation with Markdown and "lossless JSON" export.
**Status:** VERIFIED
**Evidence class:** E4 paper / OSS docs
**Evidence:** arXiv 2408.09869v5 HTML (Table 1, §3); https://raw.githubusercontent.com/docling-project/docling/main/README.md
**Retrieved:** 2026-11-29T23:08:06Z; 2026-11-29T23:12:14Z
**Implication for the spec:** E-4d (P1 is not affordable on CPU for all PDFs); office formats into one IR.
**Outline delta:** —

### F9 — Local measurement: PDF text-layer extraction ≈ 2 ms/page

**Claim:** Text-layer extraction with a pdfium binding on six born-digital arXiv PDFs (152 pages, 9–38 pages each, mean 25.3) took a median 2.2 ms CPU per page (1.6–17 ms) and yielded 2.4k–5.4k characters per page.
**Status:** VERIFIED (local run; small, born-digital-only sample)
**Evidence class:** E5 our measurement
**Evidence:** PDFs fetched from https://arxiv.org/pdf/{2605.21097, 2511.16397, 2502.18443, 2408.09869, 2406.17557, 2602.19548}; a timing script in session scratch (not committed); Apple M3 Pro core.
**Retrieved:** 2026-11-29T23:13:16Z (PDFs); run 2026-11-29T23:13:28Z
**Implication for the spec:** E-4c; P0 always on.
**Outline delta:** —

### F10 — Common Crawl MIME mix: ≈ 0.95% PDF; header and detected types differ

**Claim:** In CC-MAIN-2026-47, `application/pdf` is 0.9461% of captures by HTTP Content-Type and 0.9607% by Apache-Tika-detected type. `text/html` is 98.37% by header but 91.86% detected. Office formats are each ≤ 0.003%.
**Status:** VERIFIED (Common Crawl's crawl mix, which is HTML-biased by policy; not Exa's)
**Evidence class:** E4 published statistics
**Evidence:** https://commoncrawl.github.io/cc-crawl-statistics/plots/mimetypes (both tables).
**Retrieved:** 2026-11-29T23:08:06Z
**Implication for the spec:** E-4; sniffing (§6 step 1).
**Outline delta:** —

### F11 — Local measurement: CPU per page by extractor

**Claim:** On 33 public pages (median 204 KB, mean 365 KB of HTML; docs-heavy mix; one laptop core), median / mean CPU per page was:
- lxml parse 5.5 / 8.3 ms;
- Resiliparse parse 1.2 / 1.9 ms;
- Resiliparse main-content 3.7 / 7.7 ms;
- Trafilatura 2.4 Markdown 66.5 / 120.6 ms (p90 251 ms, max 1,074 ms on a 1 MB manual);
- Trafilatura fast 40.9 / 89.9 ms;
- readability-lxml 38.5 / 79.8 ms.

The native extractor kept < 30% of the cascade's text on three listing or home pages (a news front page 42 vs 7,506 characters). Both returned 0 characters on one blocked or JS page.
**Status:** VERIFIED (local; small sample; laptop core faster than a typical server vCPU, factor unmeasured)
**Evidence class:** E5 our measurement
**Evidence:** 40 public URLs fetched once each (33 returned 200 with content; 7 returned 403/503/202); timing script in session scratch (not committed); packages trafilatura 2.4.0, Resiliparse 2.1.0, readability-lxml 0.8.4.1, lxml 6.2.1.
**Retrieved:** pages 2026-11-29T23:10:21Z–23:10:41Z; run 2026-11-29T23:11:00Z–23:11:35Z
**Implication for the spec:** E-2/E-2b; native-speed core (D4); CF-D1-1 against B2's 25 ms.
**Outline delta:** CONFIRMS `13_B2` `parse_cpu_ms` only for a native implementation.

### F12 — Local measurement: all-sections text vs compact Markdown; compression

**Claim:** On pages with > 500 characters of main content, full visible text ÷ Trafilatura main Markdown had a median of 1.16 (p25 0.97, p75 1.57). Deflate ratios were 2.85 for Markdown and 5.77 for raw HTML (the latter implies ≈ 250 KB uncompressed per 44 KB gzip capture).
**Status:** VERIFIED (local; same sample as F11)
**Evidence class:** E5 our measurement
**Evidence:** same run; 2026-11-29T23:12:04Z.
**Retrieved:** 2026-11-29T23:12:04Z
**Implication for the spec:** E-5b/E-5c; D1 storage cost.
**Outline delta:** CONFIRMS `13_B2` `content_compression` = 3.0.

### F13 — OSS extractor behaviours: Readability (single-root density, JSON-LD precedence, sanitise output), Trafilatura (rules + readability/jusText fallbacks; own benchmark), Resiliparse (fast rule-based main content; guards)

**Claim:**
- **Readability.js** parses a DOM and returns one article root, with options for candidate count, character threshold and link-density modifier. It gives precedence to Schema.org JSON-LD for metadata. `isProbablyReaderable` is a quick, error-prone pre-check. Its README "strongly" recommends sanitising output (DOMPurify) for untrusted input.
- **Trafilatura** documents "own rule-based extractor with built-in versions of readability and jusText as fallbacks" and Markdown output. Its 2026-10-02 self-benchmark (990 documents) reports F 0.926 (standard) vs readability-lxml 0.853, Resiliparse 0.811 (recall 0.955) and html2text 0.663. It cites Bevendorff et al. 2023's ROUGE-LSum ranking in its favour.
- **Resiliparse** HTML2Text offers "very simple and fast rule-based main content extraction" that removes navigation, sidebars, footers and some ads. Comments and post metadata are kept by default, and hidden elements are dropped unless requested. The library ships TimeGuard/MemGuard process guards.
**Status:** VERIFIED (project docs; benchmark self-reported by Trafilatura)
**Evidence class:** E4 OSS docs
**Evidence:** https://raw.githubusercontent.com/mozilla/readability/main/README.md; https://trafilatura.readthedocs.io/en/latest/ and …/evaluation.html; https://resiliparse.chatnoir.eu/en/latest/man/extract/html2text.html
**Retrieved:** 2026-11-29T23:08:56Z
**Implication for the spec:** the alternatives table (§9.1); guards (D10); output sanitisation (§7.8).
**Outline delta:** —

### F14 — FineWeb: WET text keeps too much boilerplate; trafilatura-on-WARC trains better models

**Claim:** FineWeb found Common Crawl's WET text "retained too much boilerplate and menu text". Trafilatura applied to WARC HTML produced a "clearly" more performant ablation model, so FineWeb uses WARC extraction despite its cost.
**Status:** VERIFIED
**Evidence class:** E4 paper
**Evidence:** arXiv 2406.17557v2 abstract; HTML §3.2.
**Retrieved:** 2026-11-29T23:07:15Z; 2026-11-29T23:07:24Z
**Implication for the spec:** full-text dumps are not the default (§9.1).
**Outline delta:** —

### F15 — PACE: agentic learning of per-publisher extraction configs, deterministic at inference

**Claim:** PACE uses LLMs at training time to learn publisher-specific extraction configurations that instantiate a fixed deterministic extractor template at inference "without additional LLM calls". It reports beating scalable non-manual baselines and approaching hand-built parsers on article text, metadata, images and tables.
**Status:** VERIFIED (abstract only)
**Evidence class:** E4 paper
**Evidence:** arXiv 2608.27466v1 abstract (export API).
**Retrieved:** 2026-11-29T23:07:15Z
**Implication for the spec:** a C1 variant for T0 hosts (D4).
**Outline delta:** —

### F16 — Beyond a single extractor: extractors keep different pages; structure-heavy content swings downstream tasks

**Claim:**
- Under a fixed DCLM-Baseline filter, resiliparse, trafilatura and jusText keep substantially different page sets: 61% of kept pages are unique to one extractor.
- A union raises token yield by up to 71% at equal benchmark performance.
- Extractor choice moves WikiTQ by up to 10 pp (tables) and HumanEval by up to 3.6 pp (jusText on code).
**Status:** VERIFIED
**Evidence class:** E4 paper
**Evidence:** arXiv 2602.19548v1 abstract (export API); HTML §1, Figure 1 caption.
**Retrieved:** 2026-11-29T23:07:56Z; 2026-11-29T23:08:06Z
**Implication for the spec:** D6 (structure preservation); disagreement monitor (§8).
**Outline delta:** —

### F17 — Comparable products: Markdown readers with engine choice, PDFs, office via converters, VLM alt text; Firecrawl formats

**Claim:**
- **Jina Reader** (open-source branch of r.jina.ai) picks headless Chrome or a lightweight curl-impersonation fetch per page. It parses PDFs with PDF.js and converts Word, Excel and PowerPoint via LibreOffice before HTML/PDF processing. It optionally captions alt-less images with a VLM, and exposes target and remove selectors, link and image retention modes, and a cache tolerance.
- **Firecrawl Scrape** returns Markdown, HTML, raw HTML, screenshots and links. It auto-detects PDFs and DOCX, and bills PDF parsing per PDF page.
**Status:** VERIFIED
**Evidence class:** E4 OSS docs / E2 vendor docs (comparables; not Exa)
**Evidence:** https://raw.githubusercontent.com/jina-ai/reader/main/README.md; https://docs.firecrawl.dev/features/scrape.md
**Retrieved:** 2026-11-29T23:08:56Z
**Implication for the spec:** table stakes: PDFs, office documents, image alt text, selector overrides (OQ-D1-6).
**Outline delta:** CONFIRMS 03_A3 F38 (table stakes) for extraction.

### F18 — Bevendorff et al. 2023 benchmark tooling: eight datasets combined; ROUGE-LSum and Levenshtein; complexity clustering

**Claim:** The SIGIR 2023 reproducibility study's repository combines eight annotated datasets into one format, runs the extractors (including neural BoilerNet and Web2Text), scores ROUGE-LSum and Levenshtein, and clusters pages by HTML-feature complexity. WCXB quotes its finding that "performance is quite genre-dependent and no single extractor performs best on all types of web pages".
**Status:** PARTIALLY VERIFIED (the repository README was read; the paper itself was not fetched; the finding is read through WCXB §1)
**Evidence class:** E4 OSS repo / paper (secondary)
**Evidence:** https://raw.githubusercontent.com/chatnoir-eu/web-content-extraction-benchmark/main/README.md; arXiv 2605.21097v1 §1–2.
**Retrieved:** 2026-11-29T23:08:56Z
**Implication for the spec:** public anchor set and metric tooling (§8).
**Outline delta:** —

### F19 — Main-content extraction shifts near-duplicate detection toward recall

**Claim:** Comparing five content extraction methods on ClueWeb, Fröbe et al. find "the full content of pages serves precision-oriented near-duplicate-detection, while main content extraction is more recall-oriented".
**Status:** VERIFIED (abstract)
**Evidence class:** E4 paper
**Evidence:** arXiv 2111.10864v1 abstract (export API).
**Retrieved:** 2026-11-29T23:07:15Z
**Implication for the spec:** D3 must choose its fingerprint input per purpose. D1 exposes both a full-text and a main-content projection (`dedup_input_version`).
**Outline delta:** treats "hash main content" as a trade-off, not a rule.

### F20 — The SafeDocs untruncated-PDF corpus page could not be fetched

**Claim:** —
**Status:** INACCESSIBLE (`curl` returned HTTP 000 with 0 bytes: the connection failed, at 2026-11-29T23:08:42Z)
**Evidence class:** —
**Evidence:** https://digitalcorpora.org/corpora/file-corpora/cc-main-2021-31-pdf-untruncated/
**Retrieved:** 2026-11-29T23:08:42Z
**Implication for the spec:** web PDF page-count and truncation statistics remain unmeasured. `pdf_pages_per_doc` = 10 is an E5 assumption (OQ-D1-3).
**Outline delta:** —

---

## Open questions

- **OQ-D1-1 (q-candidate) HD-9 boundary.** Is synthesising per-template selector rules from an off-the-shelf model's labels "configuration" (like Q-38's "scalar fitting = tuning") rather than training? *Assumption:* yes. No weights change, the rules are versioned config, and models stay off-the-shelf. If ruled otherwise, C1 falls back to heuristic-only profiles, at a quality cost on structured types (F3).
- **OQ-D1-2 (q-candidate) PDF/OCR GPU budget and the publication backfill.** Adopt `pdf_vlm_page_fraction` = 2% (≈ 42 H100-class GPUs) and a one-off OCR backfill for the publication vertical (≈ 278k H100-h, ≈ $0.74M at olmOCR's quoted rates)? *Assumption:* yes, at C2. The capacity model currently has no PDF line.
- **OQ-D1-3** Web PDF size, page count and truncation statistics (F20 INACCESSIBLE). C4 must set a PDF body cap above the HTML cap. *Assumption:* 10 pages/PDF, a 50 MB cap (PROPOSED).
- **OQ-D1-4** Collapsed UI (tabs, accordions, `display:none` panels): should `standard` include them? Exa's `full` is "most complete rendered text". *Assumption:* compact excludes; standard includes collapsed tab panels and accordions; full includes every non-script text except `aria-hidden` decoration. A probe of Exa's three verbosities on a tabbed product page would settle the compatible behaviour (≈ $0.01; not run, since this row has no key grant).
- **OQ-D1-5** `text_bytes_per_doc`. WCXB's type-weighted mean main text is ≈ 9.5k characters (plain, compact) vs B2's 6 KB Markdown, and our docs-heavy sample's median Markdown was ≈ 21.7 KB. It is the #3 cost mover. *Hedge:* D1 measures served-population compact text on a stratified crawl sample at v0 and feeds `assumptions.csv` (REQ-D1-22).
- **OQ-D1-6** Customer-supplied selectors (a comparable reader exposes target and remove selectors) are not in Exa's contract. *Assumption:* omitted (NG for compat); an `extended` candidate for X2.
- **OQ-D1-7** C5 note absent: the render classifier's inputs and its acceptance of CT-D1-03 are assumed. X2 reconciles.
- **OQ-D1-8** Highlights (H5) operate on which text, the compact rendering or the IR blocks? *Assumption:* IR blocks with block-relative locators (D12); H5 decides the granularity.

---

## Spec requirements emitted

1. **REQ-D1-01 (MUST, C0)** D1 produces one `ContentDocument` (CT-D1-01) per (applied definition, payload digest, fetch context), with section labels over the seven Exa classes, visibility, main score and typed blocks (§5). *Acceptance:* a schema test; every block has a section label or `unlabelled` with `section_coverage` recorded.
2. **REQ-D1-02 (MUST, C0)** Contents and Search text are rendered at read time by a pure renderer (CT-D1-02) honouring `verbosity`, `includeSections`/`excludeSections`, `includeHtmlTags`, `linkStyle` and `maxCharacters`, exactly per the pinned Exa schema in `compat`. *Acceptance:* a golden-file suite over the option matrix; the INV-18 schema validation.
3. **REQ-D1-03 (MUST, C0)** `renderer_version` is a component of the web release manifest (CT-B3-02), and a pinned read re-renders byte-identically. *Acceptance:* a pin-replay test across a renderer upgrade.
4. **REQ-D1-04 (MUST, C0)** `extras.{links, imageLinks, richImageLinks, richLinks, codeBlocks}` come from the IR in page order with the documented shapes (`codeBlocks.source` = annotated language or empty). *Acceptance:* a contract test on fixtures with known links, images and code.
5. **REQ-D1-05 (MUST, C0)** `content_key = H(base digest, applied profile@version|none, payload digest, context digest)`, and commits are put-if-absent. A byte-identical refresh writes only a pointer. *Acceptance:* duplicate and redelivery injection creates no second artifact; an identical-refresh test.
6. **REQ-D1-06 (MUST, C0)** The definition digest covers parser version, rules, router, guard limits, output schema and any model ids (CT-016). *Acceptance:* a CI test perturbs each component and asserts a digest change.
7. **REQ-D1-07 (MUST, C0)** The extractor is deterministic: same inputs → byte-identical IR on two CPU architectures. *Acceptance:* the replay gate on ≥ 10⁵ stored observations per release (INV-D1-a).
8. **REQ-D1-08 (MUST, C0)** Decoding follows the WHATWG encoding steps, records charset source and confidence, and counts replacement characters. *Acceptance:* a fixture suite (BOM, header/meta conflict, undeclared legacy encodings).
9. **REQ-D1-09 (MUST, C0)** Guards on input bytes, decompressed bytes, node count, depth, time and memory produce `guard_tripped(*)` states, never worker crashes. *Acceptance:* bomb and deep-DOM fixtures; worker survival.
10. **REQ-D1-10 (MUST, C0)** Materialisation states distinguish `ok`, `empty_legitimate`, `empty_suspected_client_rendered`, `unsupported_format`, `guard_tripped`, `decode_failed` and `parse_failed`. Serving maps them to per-URL statuses or notices, never to boilerplate text. *Acceptance:* NC-1 fixtures return empty and flagged.
11. **REQ-D1-11 (MUST, C0)** D1 drops no content for quality or policy reasons. Every visible text byte is in one block or a recorded pruned class (INV-D1-b). *Acceptance:* a conservation checker on a fixture corpus.
12. **REQ-D1-12 (MUST, C0)** Tables, code, lists, math and images render per §7.4. Code text is verbatim. *Acceptance:* code-block recall and edit similarity and table recall per slice in the D9 gate.
13. **REQ-D1-13 (MUST, C0)** D1 emits CT-D1-03 content-insufficiency signals with reasons, and never requests renders itself. *Acceptance:* an SPA-shell fixture yields the signal; no render without C5's decision.
14. **REQ-D1-14 (MUST, C0)** D1 maintains `embed_input`, `claim_input` and `dedup_input` projections with versions and hashes. Downstream re-embedding and FC-1 re-emission key on projection hashes. *Acceptance:* a renderer-only or whitespace-only change re-emits zero FC-1 records and zero embeddings on a test corpus.
15. **REQ-D1-15 (MUST, C0)** Every downstream content reference uses CT-D1-05 span locators, and the renderer returns a block map. *Acceptance:* round-trip locator → characters across two renderer versions; a purged artifact resolves to `PURGED`.
16. **REQ-D1-16 (MUST, C0)** PDFs always get P0 text-layer extraction with page-break blocks. P1/P2 model tiers run only in the background, by trigger and within `pdf_vlm_page_fraction`. The live Contents path never waits on a GPU tier. *Acceptance:* a live-fetch PDF test meets `T + 2 s`; budget accounting on the crawl class.
17. **REQ-D1-17 (SHOULD, C0)** DOCX, PPTX, XLSX and ODT convert into the same IR (slides as sections, sheets as capped tables). *Acceptance:* a format fixture suite.
18. **REQ-D1-18 (MUST, C0)** Activation of a new extraction definition requires the D9 gate: no slice regresses beyond its CI, negative controls pass, the shadow-diff projection-change fraction is reported, and the replay gate passes. *Acceptance:* the gate report is attached to the CT-D1-04 registry entry.
19. **REQ-D1-19 (MUST, C0)** The evaluation slices are layout type (seven) × source format × language × value tier, and include negative controls NC-1…NC-5. *Acceptance:* the K1 metric catalogue lists every slice with N and CI.
20. **REQ-D1-20 (SHOULD, C1)** Template profiles (CT-D1-06) are learned from off-the-shelf model labels on cluster representatives, distilled to selector rules and activated per cluster after a gate. GPU use is ≤ 0.5% of extractions. Clusters fall back to C0 on drift. *Acceptance:* drift injection (a template redesign) triggers fallback within one refresh cycle.
21. **REQ-D1-21 (MUST, C0)** The core extractor meets ≤ 25 ms mean CPU per HTML document on the reference server class, measured on a stratified sample. *Acceptance:* a K4 benchmark; on failure, B2's `parse_cpu_ms` is updated.
22. **REQ-D1-22 (MUST, v0)** D1 measures served-population compact text bytes, tokens per document, the IR overhead ratio and the PDF share and pages, and updates `assumptions.csv` (`text_bytes_per_doc`, `pdf_fraction`, `pdf_pages_per_doc`, `ir_overhead_ratio`). *Acceptance:* a worksheet diff with the sample description.
23. **REQ-D1-23 (MUST, C0)** In `includeHtmlTags` mode the renderer emits only an allow-list of tags and http(s) `href`/`src` attributes. *Acceptance:* a script-injection fixture suite.
24. **REQ-D1-24 (SHOULD, C0)** Hidden text is excluded from `compact` and `standard`, and counted in `quality.hidden_text_chars` for D3. *Acceptance:* NC-5 fixtures.

---

## Register deltas

**Sources** (title · kind · domain · E-class · published · retrieved · URL · status):
- S-D1-01 Exa Contents API reference (Markdown) · docs · exa · E2 · — · 2026-11-29T23:06:22Z · https://exa.ai/docs/reference/get-contents.md · read
- S-D1-02 Exa Contents quickstart · docs · exa · E2 · — · 2026-11-29T23:12:27Z · https://exa.ai/docs/contents/quickstart.md · read
- S-D1-03 Exa FAQs · docs · exa · E2 · — · 2026-11-29T23:12:27Z · https://exa.ai/docs/admin/faqs.md · read (nothing extraction-specific)
- S-D1-04 Exa docs index llms.txt · docs · exa · E2 · — · 2026-11-29T23:06:23Z · https://exa.ai/docs/llms.txt · read
- S-D1-05 WebCode: Search Evals for Coding Agents · post · exa/eval · E1 · 2026-03-23 (per 04_A4) · 2026-11-29T23:06:22Z · https://exa.ai/blog/webcode.md · read (re-fetch)
- S-D1-06 SOTA Search Over Academic Publications · post · exa/verticals · E1 · 2026-07-23 · 2026-11-29T23:06:22Z · https://exa.ai/blog/publications-search.md · read (re-fetch)
- S-D1-07 WCXB: A Multi-Type Web Content Extraction Benchmark (Foley) · paper · extraction · E4 · 2026-05-20 · 2026-11-29T23:07:24Z · https://arxiv.org/abs/2605.21097 · read (HTML)
- S-D1-08 AICC: Parse HTML Finer (MinerU-HTML) · paper · extraction · E4 · 2025-11-20 · 2026-11-29T23:07:24Z · https://arxiv.org/abs/2511.16397 · read (HTML)
- S-D1-09 Dripper: Token-Efficient Main HTML Extraction · paper · extraction · E4 · 2025-11-28 · 2026-11-29T23:07:56Z · https://arxiv.org/abs/2511.23119 · read (abstract)
- S-D1-10 ReaderLM-v2 · paper · extraction · E4 · 2025-03-03 · 2026-11-29T23:07:15Z · https://arxiv.org/abs/2503.01151 · read (abstract)
- S-D1-11 The FineWeb Datasets · paper · corpora · E4 · 2024-06-25 · 2026-11-29T23:07:24Z · https://arxiv.org/abs/2406.17557 · read (HTML §3.2)
- S-D1-12 Beyond a Single Extractor (Li et al.) · paper · extraction · E4 · 2026-02-23 · 2026-11-29T23:08:06Z · https://arxiv.org/abs/2602.19548 · read (abstract + HTML §1)
- S-D1-13 PACE: Publisher-Adaptive Content Extraction · paper · extraction · E4 · 2026-07-20 · 2026-11-29T23:07:15Z · https://arxiv.org/abs/2608.27466 · read (abstract)
- S-D1-14 The Impact of Main Content Extraction on Near-Duplicate Detection · paper · dedup · E4 · 2021-11-21 · 2026-11-29T23:07:15Z · https://arxiv.org/abs/2111.10864 · read (abstract)
- S-D1-15 olmOCR · paper · PDF · E4 · 2025-02-25 · 2026-11-29T23:08:06Z · https://arxiv.org/abs/2502.18443 · read (abstract + HTML Table 6, App. A)
- S-D1-16 Docling Technical Report · paper · PDF · E4 · 2024-08-19 · 2026-11-29T23:08:06Z · https://arxiv.org/abs/2408.09869 · read (HTML)
- S-D1-17 Docling README · OSS docs · PDF/office · E4 · — · 2026-11-29T23:12:14Z · https://raw.githubusercontent.com/docling-project/docling/main/README.md · read
- S-D1-18 Nougat; OmniDocBench; MinerU (PDF) · papers · PDF · E4 · 2023-08-25; 2024-12-10; 2024-09-27 · 2026-11-29T23:07:15Z · arxiv 2308.13418, 2412.07626, 2409.18839 · read (abstracts only)
- S-D1-19 Common Crawl statistics: MIME types (CC-MAIN-2026-39/43/47) · statistics · crawl · E4 · rolling · 2026-11-29T23:08:06Z · https://commoncrawl.github.io/cc-crawl-statistics/plots/mimetypes · read
- S-D1-20 WHATWG HTML Standard, §13.2 Parsing · spec · HTML · E4 · living · 2026-11-29T23:08:56Z · https://html.spec.whatwg.org/multipage/parsing.html · read (targeted)
- S-D1-21 Mozilla Readability README · OSS docs · extraction · E4 · — · 2026-11-29T23:08:56Z · https://raw.githubusercontent.com/mozilla/readability/main/README.md · read
- S-D1-22 Trafilatura docs (index; evaluation 2026-10-02) · OSS docs · extraction · E4 · 2026-10-02 · 2026-11-29T23:08:56Z · https://trafilatura.readthedocs.io/en/latest/evaluation.html · read
- S-D1-23 Resiliparse HTML2Text docs · OSS docs · extraction · E4 · — · 2026-11-29T23:08:56Z · https://resiliparse.chatnoir.eu/en/latest/man/extract/html2text.html · read
- S-D1-24 Web Content Extraction Benchmark repo README (Bevendorff et al. 2023) · OSS repo · extraction · E4 · 2023 · 2026-11-29T23:08:56Z · https://raw.githubusercontent.com/chatnoir-eu/web-content-extraction-benchmark/main/README.md · read
- S-D1-25 Jina Reader README · OSS docs · comparable · E4 · — · 2026-11-29T23:08:56Z · https://raw.githubusercontent.com/jina-ai/reader/main/README.md · read
- S-D1-26 Firecrawl Scrape docs · vendor docs · comparable · E2 (non-Exa) · — · 2026-11-29T23:08:56Z · https://docs.firecrawl.dev/features/scrape.md · read
- S-D1-27 SafeDocs CC-MAIN-2021-31-PDF-UNTRUNCATED page · corpus docs · PDF · E4 · — · 2026-11-29T23:08:42Z · https://digitalcorpora.org/corpora/file-corpora/cc-main-2021-31-pdf-untruncated/ · **INACCESSIBLE** (HTTP 000, connection failed)
- S-D1-28 Local timing runs (33 HTML pages from 40 public URLs; 6 arXiv PDFs) · measurement · extraction · E5 · — · 2026-11-29T23:10:21Z–23:13:28Z · (session scratch, not committed) · measured

**Claims** (E-class · component · date · status · source):
- CL-D1-1 Exa Contents verbosity and section filters apply to any page held with section structure, cached or live · E2 · contents · 2026-11-29 · VERIFIED · S-D1-01
- CL-D1-2 `codeBlocks{text, source}`, `richImageLinks{url, alt}`, `richLinks{url, anchor}`; `maxCharacters` default 5,000,000 · E2 · contents · 2026-11-29 · VERIFIED · S-D1-01
- CL-D1-3 WebCode contents eval: 250 URLs; rendered screenshot + DOM gold via multimodal model; seven metrics; Exa self-reported first on six of seven · E1 · eval · 2026-03-23 · VERIFIED (self-report) · S-D1-05
- CL-D1-4 Publications ingestion uses OCR and document-parsing models (~350M publications) · E1 · processing · 2026-07-23 · VERIFIED · S-D1-06
- CL-D1-5 WCXB: articles F1 ≥ 0.87 for all top systems; forums ≤ 0.80, collections ≤ 0.72, products ≤ 0.68 · E4 · extraction · 2026-05-20 · VERIFIED · S-D1-07
- CL-D1-6 Neural extractors 36–237× slower per page than heuristics; MinerU-HTML 1,570 ms/p, ReaderLM-v2 10,410 ms/p (A100) · E4 · extraction · 2026-05-20 · VERIFIED · S-D1-07
- CL-D1-7 Template distillation: model inference on ≈ 0.4% of 300B HTML docs (≈ 1.2B clusters) · E4 · extraction · 2025-11-20 · VERIFIED (authors' claim) · S-D1-08
- CL-D1-8 Dripper-0.6B 3.08 pages/s per A100 · E4 · extraction · 2025-11-28 · VERIFIED · S-D1-09
- CL-D1-9 olmOCR ≈ $176 per million PDF pages (L40S); ≈ 4.2 pages/s per H100; GPT-4o batch $6,240 · E4 · PDF · 2025-02-25 · VERIFIED · S-D1-15
- CL-D1-10 Docling CPU 0.60–2.45 pages/s on 16-core machines (OCR off) · E4 · PDF · 2024-08-19 · VERIFIED · S-D1-16
- CL-D1-11 PDF ≈ 0.95% of Common Crawl captures (CC-MAIN-2026-47) · E4 · acquisition mix · 2026-11 · VERIFIED · S-D1-19
- CL-D1-12 Extractor choice: 61% of kept pages unique to one extractor; WikiTQ ±10 pp; HumanEval −3.6 pp · E4 · extraction · 2026-02-23 · VERIFIED · S-D1-12
- CL-D1-13 Measured CPU per page: native main-content 7.7 ms mean; Python rule cascade 120.6 ms mean (laptop core, 33 pages) · E5 · extraction · 2026-11-29 · VERIFIED (local) · S-D1-28
- CL-D1-14 Measured: all-sections text ÷ compact Markdown median 1.16 (p75 1.57); PDF text layer 2.2 ms/page · E5 · extraction · 2026-11-29 · VERIFIED (local) · S-D1-28
- CL-064 (owning row D1): no change; it stays SUPERSEDED-BY 04_A4 F2. D1 cites it as DISCLOSED (2025-03).

**Glossary:**
- *ContentDocument / content IR*: the section-labelled block representation of one observation's payload (CT-D1-01).
- *Renderer*: the pure function IR + options → text (CT-D1-02).
- *Projection*: a versioned, hashed view of the IR used as input by D3, G2 or F2.
- *Layout type*: the structural page type (WCXB taxonomy), distinct from D2's semantic category.
- *Template profile*: per-cluster selector rules distilled from model labels.
- *Content insufficiency*: D1's advisory signal that static HTML lacks content.
- *Materialisation state*: ok / empty / failed / guard-tripped.
- *Negative control (extraction)*: a page whose correct output is empty or must exclude specific text, or a nonce-perturbed copy.
- *Text layer (PDF)*: characters encoded in the PDF content stream, as opposed to OCR.
- *Document anchoring*: feeding text-layer tokens into a VLM prompt (olmOCR).
- Aliases: boilerplate removal = main content extraction = MCE.

**Contracts:** CT-D1-01 `ContentDocument` (D1 → H5, serving, G1, G2, D2, D3, F2 via FC-1, I5, K1); CT-D1-02 `TextRendering` (D1 → serving; `renderer_version` in CT-B3-02); CT-D1-03 `ContentInsufficiency` (D1 → C5, C2, K2); CT-D1-04 extractor definition registry (D1 → control plane, E2, K1); CT-D1-05 `SpanLocator` (D1 → F2, H5, I1); CT-D1-06 template profile store (D1 internal, C1). **Changes:** CT-B3-04 FC-1 records add `content_key` and `projection_version` (re-emit only on projection change); CT-B3-02 manifest adds a `renderer_version` component.

**Invariants:** INV-D1-a determinism (proposed); INV-D1-b conservation (proposed); INV-D1-c locator stability (proposed). INV-2 refined: the input identity for extraction is (payload digest, fetch context), not `obs_id`, and the definition digest covers the *applied* profile only. INV-B2-b applied to projections.

**Conflicts:**
- CF-D1-1 `13_B2` `parse_cpu_ms` = 25 ms vs a measured 121 ms mean for a Python rule cascade (F11): consistent only with a native implementation. Resolution: REQ-D1-21; X3 constraint.
- CF-D1-2 `13_B2` `text_bytes_per_doc` = 6 KB vs WCXB's ≈ 9.5k-character type-weighted mean (benchmark mix): open, REQ-D1-22.
- CF-D1-3 B3's `artifact_key` "ordered input ids" read as `obs_id` vs D2's payload-digest + context input: a refinement, not a contradiction. Coordinator to confirm with E2.

**Open questions:** OQ-D1-1…8 (above); OQ-1 and OQ-2 are q-candidates. OQ-063 (unmeasured parse CPU): partially answered by F11 (laptop core; server factor unmeasured).

**Risks:**
- RK-D1-1 A cascade from an extractor change (re-embed 181k GPU-h; KE re-extraction). Mitigated by D3 and the gate.
- RK-D1-2 A template-profile drift storm after a popular CMS update. Mitigated by per-cluster fallback.
- RK-D1-3 OCR hallucination in numeric tables. Mitigated by anchoring and audit.
- RK-D1-4 Benchmark-author bias in WCXB and MainWebBench. Mitigated by our own rendered gold and multiple anchors.
- RK-D1-5 Under-measured `text_bytes_per_doc` drives a +34% total cost swing.

**Design inputs:**
- DI-D1-1 IR + read-time renderer (D1).
- DI-D1-2 content-addressed extraction key with URL context (D2).
- DI-D1-3 three version axes and projection-keyed cascades (D3).
- DI-D1-4 native rule core + template distillation (D4).
- DI-D1-5 PDF tiering with a GPU page budget (D7).
- DI-D1-6 negative-control set NC-1…NC-5 (D9).
- DI-D1-7 span locators as the attribution contract (D12).
- DI-D1-8 **new worksheet assumptions** for `assumptions.csv`: `pdf_fraction` 0.01 (E4 anchor S-D1-19); `pdf_pages_per_doc` 10 (E5); `pdf_text_ms_per_page` 2.2 (E5, F9); `pdf_vlm_page_fraction` 0.02 (E5); `pdf_vlm_pages_per_gpu_s` 4.2 (E4, S-D1-15); `extract_model_fraction` 0.005 (E5); `extract_model_pages_per_gpu_s` 3.08 (E4, S-D1-09); `ir_overhead_ratio` 1.16 (E5, F12); and the derived `extract_per_s` that excludes byte-identical refreshes (E-1b).
