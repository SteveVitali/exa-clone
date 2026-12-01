# Part V — Document processing

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §V.0 Overview: the processing plane

**Role in HLD v2 (§III.1).** Processing turns a committed observation into three things: text that can be served, a description of the document, and a decision about whether to serve it. Three components do this, and each is one subsystem section:
- **D1 extraction** (§V.1): payload bytes → a section-labelled block IR, plus a pure renderer that produces Contents and Search text at read time.
- **D2 metadata and classification** (§V.2): IR plus observation context → per-observation evidence, then per-document metadata (dates, language, category, title, author, mentions, canonical evidence).
- **D3 quality, deduplication and corpus selection** (§V.3): processed document version plus host, link and demand aggregates → one selection verdict, a duplicate cluster, host quality and a daily tier plan.

D1 and D2 are typed derived columns on the one table and dataflow substrate (§VI.2). D3's verdict is a streaming step that runs **before embedding**, and it is what the release cut reads (§VIII.5). Every mechanism in this Part is PROPOSED (E5, first principles under Q-5 as amended by Q-21). The *shape* follows the disclosed one: dozens of derived artifacts per page, gates before serving, value-tiered indexes, and change-gated re-embedding (`Y4` §4.4).

**Paths (§III.3; `Y13` §4.4).**
- **Write path.** Hop W3b (observation → D1, D2) at `H:stage_parse_per_s` = 70,602 docs/s mean (design point), then hop W4 (processing → selection → embedding), with `select` as its own L1i hop allocation (`H:bud_l1_select` = 10 s p50; ADR-010).
- **Read path.** Hydration reads one immutable content record (IR + units + display metadata + extras) and renders it with the release's `renderer_version` (§IX.5; ADR-037 item 1).
- **On-demand path.** A Contents live fetch (§IV.6) commits its own observation, which the same extractor processes inside the request deadline (§I.6.2).
- **Removal path.** D3 submits never-serve classes as `policy` suppressions to the removal service (§III.10, §XII.3). It never enforces removal itself.

**Component-register boxes (`Y13` §4.3).** D1 and D2 sit in the "table / dataflow substrate" box (CT-109…118, CT-120, CT-121). D3 sits in the "web-index build and publication" box (CT-122…128).

```
ObservationCommitted CT-074 ─▶ D1 extract ─▶ content_doc CT-109 ─▶ D2 evidence CT-115 ─▶ doc_meta CT-116, mentions CT-117
                                   │  CT-111 insufficiency ─▶ C5                      │
                                   ▼                                                   ▼
                        FC-1 CT-068 (every processed doc, before selection) ─▶ F2     D3 features ─▶ dedup ─▶ verdict CT-122
                                                                                       │  policy suppression CT-127 ─▶ removal
                                                                                       ▼
                                                    G5 cut V_n: admit / evict / tier move in one manifest (INV-17)
```

**Seams (PLAN.md §4).**
- One D1-owned `ChangeClass@v` governs every consumer's re-derivation trigger (REQ-X2-16, §V.1; ADR-009). Consumers cite it.
- The G4 filter-column encodings and per-document agreement are §VIII.4's (REQ-D2-25). The release manifest's `selection{policy_version, plan_id}` field is §VIII.5's (REQ-D3-26). Tier exclusivity is INV-17 (§III.14), enforced at publication.
- Wire fields, statuses and error codes are Part I's (§I.6.1, §I.6.2). Identities (`doc_key`, `url_key`, `obs_id`) and clocks (`t_pub`, `t_mod`, `t_fetch`) are §III.4's. Contract rows are §III.15's. Numbers are Appendix H's (`H:` line ids).
- The shared model-serving plane (CT-016) is §VI.3's. Every GPU tier in this Part is a write-pool reservation charged to a crawl class (INV-6).
- FC-1 (CT-068) is owned by E2 (§VI.2); its semantics are in §III.8. Its emission predicate is ADR-031 item 1, which D3's change classes never gate.

**Plane-wide rules** (the six patterns the three rows reached independently, `Y4` §4.3). Label, don't drop. Separate the version axes and gate every expensive cascade on `ChangeClass@v`. Models label or advise, and rules on CPU do the per-page work (ADR-060). Unknown is a value. Every definition ships through a per-slice gate that also reports its downstream cost. Every transformation is pure, offline and deterministic. No REQ is allocated to §V.0.

## §V.1 Content extraction

### §V.1.1 Problem & product contract

- **In scope.** Payload bytes of one committed observation → one `ContentDocument` (CT-109), and the pure renderer (CT-110) that turns it into Contents and Search text and extras. Also the IR projections and `ChangeClass@v`, the content-insufficiency signal (CT-111), span locators (CT-113) and the extractor definition registry (CT-112).
- **Out of scope.** Fetching, redirects and rendering (§IV.4, §IV.5); interpreting metadata (§V.2); dedup, quality and selection (§V.3); passages and highlights (§IX.5); claim extraction (§VII.2); OCR model training (HD-9); audio and video transcripts. Tenant-private corpus documents (§XI.3; ADR-077) are not observations: they reuse D1's extractor with a corpus-scoped context digest, and their output never enters the shared document table, dedup, quality or selection.
- **Assumptions.** Payloads are durably committed under P-OBS (§III.7) and read by digest. Model tiers use only off-the-shelf models through CT-016 (§VI.3). Populations are worksheet v4's (price book v2, GCP; ADR-075; `73_X13`).
- **The hard part.** One stored artifact has to serve every verbosity, section filter and link style byte-exactly for cached and live pages at ≈ 70,602 docs/s, and a cosmetic extractor change must never re-embed the web.

The component serves the Contents contract (§I.6.2) and the contents options on Search (§I.6.1), with the deltas in §I.7.

### §V.1.2 Requirements

**Functional (top three first).**

- **REQ-D1-01 (MUST, C0)** `stage: S0` D1 produces one `ContentDocument` (CT-D1-01) per (applied definition, payload digest, fetch context), with section labels over the seven Exa classes, visibility, main score and typed blocks (§5 [§V.1.5]). *Acceptance:* a schema test; every block has a section label or `unlabelled` with `section_coverage` recorded. *(source: `21_D1`; CT-D1-01 = CT-109)*
  - *Extended by ADR-031 item 3:* each block also carries `masked_text_hash` (volatile tokens masked by a versioned `mask@v` inside the definition digest) and `template_repeat_ratio` (absent when no profile is active), which F2 uses for its unchanged-block gate.
- **REQ-D1-02 (MUST, C0)** `stage: S0` Contents and Search text are rendered at read time by a pure renderer (CT-D1-02) honouring `verbosity`, `includeSections`/`excludeSections`, `includeHtmlTags`, `linkStyle` and `maxCharacters`, exactly per the pinned Exa schema in `compat`. *Acceptance:* a golden-file suite over the option matrix; the INV-18 schema validation. *(source: `21_D1`; ADR-037)*
- **REQ-D1-05 (MUST, C0)** `stage: S0` `content_key = H(base digest, applied profile@version|none, payload digest, context digest)`, and commits are put-if-absent. A byte-identical refresh writes only a pointer. *Acceptance:* duplicate and redelivery injection creates no second artifact; an identical-refresh test. *(source: `21_D1`)*
- **REQ-D1-03 (MUST, C0)** `stage: S0` `renderer_version` is a component of the web release manifest (CT-B3-02), and a pinned read re-renders byte-identically. *Acceptance:* a pin-replay test across a renderer upgrade. *(source: `21_D1`; CT-B3-02 = CT-066, field owned by §VIII.5)*
- **REQ-D1-04 (MUST, C0)** `stage: S0` `extras.{links, imageLinks, richImageLinks, richLinks, codeBlocks}` come from the IR in page order with the documented shapes (`codeBlocks.source` = annotated language or empty). *Acceptance:* a contract test on fixtures with known links, images and code. *(source: `21_D1`)*
- **REQ-D1-06 (MUST, C0)** `stage: S0` The definition digest covers parser version, rules, router, guard limits, output schema and any model ids (CT-016). *Acceptance:* a CI test perturbs each component and asserts a digest change. *(source: `21_D1`)*
- **REQ-D1-08 (MUST, C0)** `stage: S0` Decoding follows the WHATWG encoding steps, records charset source and confidence, and counts replacement characters. *Acceptance:* a fixture suite (BOM, header/meta conflict, undeclared legacy encodings). *(source: `21_D1`)*
- **REQ-D1-10 (MUST, C0)** `stage: S0` Materialisation states distinguish `ok`, `empty_legitimate`, `empty_suspected_client_rendered`, `unsupported_format`, `guard_tripped`, `decode_failed` and `parse_failed`. Serving maps them to per-URL statuses or notices, never to boilerplate text. *Acceptance:* NC-1 fixtures return empty and flagged. *(source: `21_D1`)*
- **REQ-D1-11 (MUST, C0)** `stage: S0` D1 drops no content for quality or policy reasons. Every visible text byte is in one block or a recorded pruned class (INV-D1-b). *Acceptance:* a conservation checker on a fixture corpus. *(source: `21_D1`; INV-D1-b = INV-42)*
- **REQ-D1-12 (MUST, C0)** `stage: S0` Tables, code, lists, math and images render per §7.4 [§V.1.7.3]. Code text is verbatim. *Acceptance:* code-block recall and edit similarity and table recall per slice in the D9 gate. *(source: `21_D1`)*
- **REQ-D1-13 (MUST, C0)** `stage: S0` D1 emits CT-D1-03 content-insufficiency signals with reasons, and never requests renders itself. *Acceptance:* an SPA-shell fixture yields the signal; no render without C5's decision. *(source: `21_D1`; ADR-001; ADR-004)*
- **REQ-D1-14 (MUST, C0)** `stage: S0` D1 maintains `embed_input`, `claim_input` and `dedup_input` projections with versions and hashes. Downstream re-embedding and FC-1 re-emission key on projection hashes. *Acceptance:* a renderer-only or whitespace-only change re-emits zero FC-1 records and zero embeddings on a test corpus. *(source: `21_D1`; ADR-009; ADR-031)*
  - *Reconciled (O5-ke-data-1):* E2 keys downstream artifacts on the projection's value digest, not on its artifact key (REQ-E2-03 as amended, §VI.2.5). An extractor-definition change that leaves a projection byte-identical therefore changes no downstream key.
- **REQ-D1-15 (MUST, C0)** `stage: S0` Every downstream content reference uses CT-D1-05 span locators, and the renderer returns a block map. *Acceptance:* round-trip locator → characters across two renderer versions; a purged artifact resolves to `PURGED`. *(source: `21_D1`; CT-D1-05 = CT-113)*
- **REQ-D1-17 (SHOULD, C0)** `stage: S0` DOCX, PPTX, XLSX and ODT convert into the same IR (slides as sections, sheets as capped tables). *Acceptance:* a format fixture suite. *(source: `21_D1`)*
- **REQ-D1-20 (SHOULD, C1)** `stage: S4` Template profiles (CT-D1-06) are learned from off-the-shelf model labels on cluster representatives, distilled to selector rules and activated per cluster after a gate. GPU use is ≤ 0.5% of extractions. Clusters fall back to C0 on drift. *Acceptance:* drift injection (a template redesign) triggers fallback within one refresh cycle. *(source: `21_D1`; ADR-060 class C-rules)*
- **REQ-D1-23 (MUST, C0)** `stage: S0` In `includeHtmlTags` mode the renderer emits only an allow-list of tags and http(s) `href`/`src` attributes. *Acceptance:* a script-injection fixture suite. *(source: `21_D1`)*
- **REQ-D1-24 (SHOULD, C0)** `stage: S0` Hidden text is excluded from `compact` and `standard`, and counted in `quality.hidden_text_chars` for D3. *Acceptance:* NC-5 fixtures. *(source: `21_D1`)*
  - *Amended by ADR-037 item 7:* non-revealable hidden text appears in **no** verbosity, `full` included, and produces no units; collapsed UI (tabs, accordions, `<details>`) is excluded from `compact` and included in `standard` and `full`; `aria-hidden` decoration is excluded everywhere.
  - *Corrected at G2 (Q-43(e); ADR-076 item 6; the reference documents `verbosity` as scoping surrounding page context, S-048):* the collapsed-UI clause above is withdrawn. Collapsed UI is included in **every** verbosity, `compact` included: verbosity scopes surrounding page context (boilerplate and sections), not revealable content. Units keep the `collapsed` visibility, and `extended` may offer `excludeCollapsed`. Non-revealable hidden text stays excluded from every verbosity (INV-125).
- **REQ-X2-16 (MUST)** `stage: S0` One D1-owned `ChangeClass@v`, and every consumer cites it with a projection and a reference. *Acceptance:* the registry lint finds no consumer-local materiality threshold. *(source: `59_X2`; ADR-009 items 1–4; stage: D1 builds it in S0-G)*

**Non-functional.**

- **REQ-D1-07 (MUST, C0)** `stage: S0` The extractor is deterministic: same inputs → byte-identical IR on two CPU architectures. *Acceptance:* the replay gate on ≥ 10⁵ stored observations per release (INV-D1-a). *(source: `21_D1`; INV-D1-a = INV-41)*
  - *Traces to:* §V.1.7.2 · drill D1-FD-9 (§V.1.9) · metric `replay_diff_docs` (§V.1.11).
- **REQ-D1-09 (MUST, C0)** `stage: S0` Guards on input bytes, decompressed bytes, node count, depth, time and memory produce `guard_tripped(*)` states, never worker crashes. *Acceptance:* bomb and deep-DOM fixtures; worker survival. *(source: `21_D1`)*
  - *Traces to:* §V.1.7.2 · drill D1-FD-4 · metric `guard_trips{kind}`.
- **REQ-D1-16 (MUST, C0)** `stage: S0` PDFs always get P0 text-layer extraction with page-break blocks. P1/P2 model tiers run only in the background, by trigger and within `pdf_vlm_page_fraction`. The live Contents path never waits on a GPU tier. *Acceptance:* a live-fetch PDF test meets `T + 2 s`; budget accounting on the crawl class. *(source: `21_D1`; ADR-019 §4)*
  - *Traces to:* §V.1.7.3 · drill D1-FD-6 · metrics `live_extract_ms` p50/p99 and `pdf_p2_page_fraction`.
- **REQ-D1-18 (MUST, C0)** `stage: S0` Activation of a new extraction definition requires the D9 [§V.1.11] gate: no slice regresses beyond its CI, negative controls pass, the shadow-diff projection-change fraction is reported, and the replay gate passes. *Acceptance:* the gate report is attached to the CT-D1-04 registry entry. *(source: `21_D1`; ADR-065 class X)*
  - *Traces to:* §V.1.7.2 · drill D1-FD-5 · metric `projection_change_fraction`.
- **REQ-D1-19 (MUST, C0)** `stage: S0` The evaluation slices are layout type (seven) × source format × language × value tier, and include negative controls NC-1…NC-5. *Acceptance:* the K1 metric catalogue lists every slice with N and CI. *(source: `21_D1`)*
  - *Traces to:* §V.1.7.4 · drill D1-FD-1 · metric per-slice fidelity with CIs (§V.1.11).
- **REQ-D1-21 (MUST, C0)** `stage: S0` The core extractor meets ≤ 25 ms mean CPU per HTML document on the reference server class, measured on a stratified sample. *Acceptance:* a K4 benchmark; on failure, B2's `parse_cpu_ms` is updated. *(source: `21_D1`; CF-070)*
  - *Traces to:* §V.1.7.4 · drill D1-FD-8 · metric `extract_cpu_ms` mean.
- **REQ-D1-22 (MUST, v0)** `stage: S0` D1 measures served-population compact text bytes, tokens per document, the IR overhead ratio and the PDF share and pages, and updates `assumptions.csv` (`text_bytes_per_doc`, `pdf_fraction`, `pdf_pages_per_doc`, `ir_overhead_ratio`). *Acceptance:* a worksheet diff with the sample description. *(source: `21_D1`; ADR-012 item 3; ADR-037 item 1)*
  - *Amended by ADR-012 item 3 and ADR-071 §2 (as applied in worksheet v2):* the measured values re-size `H:content_bytes_per_doc` (IR + extras + `DocMetadata` + units), whose planning value is 4,470 B/doc until v0 measures it.
  - *Traces to:* §V.1.7.1 · drill D1-FD-8 (backlog sizing rests on the measured bytes) · metric served-population sample (§V.1.11).

### §V.1.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Documents to extract | 70,602 docs/s mean, payload-bearing observations (byte-identical refreshes excluded); v0 2.26 docs/s | derived | the per-document path is sized after byte-identical reuse | `H:stage_parse_per_s` · design point, v0 |
| Byte-identical refreshes skipped | 1.54×10⁹ refreshes/day, served-set refreshes | derived | key on payload digest, not `obs_id` (REQ-D1-05) | `H:pointer_refresh_per_day` · design point |
| Extraction CPU budget | 25 ms/doc mean, HTML documents | hypothetical (E5) | only a native rule core fits (REQ-D1-21; CF-070) | `H:parse_cpu_ms` · all |
| Processing fleet | 2,189 vCPU mean busy (D1 + D2 + D3 + F2 gate + entity render); 27 nodes (176 vCPU each) | derived | D1 dominates; a 5× slower extractor is a fleet decision | `H:proc_vcpu`, `H:proc_nodes` · design point |
| Content record | 4,470 B/doc served; 447.0 TB per region | derived | store the IR, never per-verbosity renderings | `H:content_bytes_per_doc`, `H:content_store_region` · design point |
| IR overhead | 1.16 (all sections ÷ compact text), served docs | measurement (33 pages, E5) | the IR costs ≈ 16% at the median; v0 re-measures | `H:ir_overhead_ratio` · all |
| Compact text | 6,000 B/doc, served docs | hypothetical | the cost mover REQ-D1-22 measures (CF-071) | `H:text_bytes_per_doc` · all |
| Full re-embed | 1.36×10¹⁴ tokens, whole served set | derived | the cascade a cosmetic change must never trigger (REQ-D1-14) | `H:backfill_tokens` · design point |
| C1 / C2 GPU tiers | 133.1 GPUs (C1: template labelling A100-class + D2 + D3); 47.0 GPUs (C2: PDF VLM) | derived | GPU tiers run in the background, budgeted, never per page | `H:write_c1_extra_provisioned`, `H:write_c2_extra_provisioned` · design point |
| Parse allocation | 30 s p50, crawl → retrievable (lane L1i), incl. queueing | hypothetical (E5) | CPU work ≪ 1 s; queueing dominates | `H:bud_l1_parse` · all |

### §V.1.4 Interfaces / API

**Core entities.**
- `ContentDocument` (CT-109): the immutable block IR of one (applied definition, payload, context).
- `TextRendering` (CT-110): `render(doc, text_opts, extras_opts, renderer_version) → {text, extras, block_map}`.
- `SpanLocator` (CT-113): `{content_key, block_id, start, end}`, the attribution handle.
- Extractor definition registry (CT-112): definition digests, `ChangeClass@v`, gate report ids.

The REQ texts keep `21_D1`'s note-local ids: CT-D1-01…06 are CT-109…114, CT-B3-02 is CT-066, CT-B3-04 is CT-068 and CT-B3-10 is CT-074 (§III.15).

| CT | Direction | What D1 does with it |
|---|---|---|
| CT-074 `ObservationCommitted` | consumed | reads the payload by digest; at-least-once delivery, idempotent on `content_key` (INV-16) |
| CT-109 `ContentDocument` | produced → H5, G1, G2, D2, D3, F2 (via FC-1), I5, K1 | committed put-if-absent; activation by column generation (INV-12) |
| CT-110 `TextRendering` | produced → serving (§IX.5) | pure; `renderer_version` is pinned by the read set |
| CT-111 `ContentInsufficiency` | produced → C5 (§IV.5), C2, K2 | advisory; C5 decides whether to render (REQ-D1-13) |
| CT-112 extractor registry | produced → control plane, E2, K1 | holds `ChangeClass@v` (ADR-009 item 2); activation is a gated desired generation |
| CT-113 `SpanLocator` | produced → F2 (§VII.2), H5, Answer | stable for the artifact's life; `PURGED` after purge (INV-43) |
| CT-114 template profiles | internal (C1) | applied only after the cluster's gate (REQ-D1-20) |
| CT-066 release manifest | field contributed (`renderer_version`) | owned by §VIII.5 |
| CT-068 FC-1 | fields contributed (`content_key`, `projection_version`) | owned by E2 (§VI.2), semantics §III.8; predicate per ADR-031 item 1 |
| CT-016 model gateway | consumed (C1/C2 tiers) | reservations charged to the crawl class (INV-6) |

**Errors and statuses.** Materialisation states map to the per-URL statuses and notices of §I.6.2. D1 defines the states, and Part I owns the codes. **Idempotency.** Put-if-absent on `content_key`. **Versioning.** Three axes: the extraction definition (IR), `renderer_version` (text) and the IR-projection versions (`embed_input`, `claim_input`, `dedup_input`).

### §V.1.5 Data model

- **Record.** One `ContentDocument` per `content_key = H(definition_digest_applied, payload_digest, context_digest)` (`21_D1` §5). The context covers `url_key`, final URL, base href, header and sniffed types, representation profile (`static | rendered | pdf_text | pdf_ocr | office`) and charset hint.
- **Blocks.** Each block has `block_id = H(content_key, ordinal)`, a kind (heading, paragraph, list, table, code, quote, math, image, figure, caption, page break, …), one of the seven section labels (header, navigation, banner, body, sidebar, footer, metadata), a visibility (`visible | collapsed | hidden`), a main score, canonical NFC text, inline runs, a source anchor (DOM path hash, or PDF page and box) and a text hash. Field-level definitions are CT-109's (§III.15).
- **Side records.** Raw structured-data blocks with `dom_position` (for D2), head fields, outlinks (also feeding C1), pagination edges (never merges), the quality vector (`main_chars`, link density, `hidden_text_chars`, `template_repeat_ratio`, …), IR-projection hashes and versions, and the materialisation state.
- **Keys and partitioning.** The `content_doc` column of the document table, keyed by artifact key and partitioned with the table (§VI.2). A pointer row `obs_id → content_key` records each byte-identical refresh.
- **Retention.** Immutable. Purge scope is per `url_key` because the context digest includes it (RM2; §VI.5). A locator into a purged artifact resolves to `PURGED`.
- **Logical vs physical.** Logically a derived column. Physically, the serving content record holds the IR, the passage units, the display metadata and the extras, read by one ranged GET (ADR-037 item 1); its size is `H:content_bytes_per_doc`. Long documents are stored chunked up to the 5,000,000-character contract ceiling.

### §V.1.6 High-level design

**Data flow (PROPOSED; `21_D1` §6).**
- *Write:*
  1. Sniff magic bytes and decode with the WHATWG steps (BOM → header → meta prescan → sniff), recording source and confidence.
  2. Parse with a WHATWG-conformant parser under the guards.
  3. Prune script, style and comments, and mark hidden content without dropping it.
  4. Segment into blocks.
  5. Route by structural layout type (seven types).
  6. Label sections from landmarks, roles, class tokens, position and host-template frequency.
  7. Score main content per layout strategy (an active template profile replaces steps 6–7; JSON-LD fallback for thin product pages).
  8. Keep structured elements as structure.
  9. Compute the quality vector and, when warranted, CT-111.
  10. Compute the IR projections and their hashes; commit put-if-absent; the outbox feeds D2, D3 and FC-1.
- *Read:* hydration reads the content record and calls the renderer named by the read set's `renderer_version`.
- *On-demand:* a live fetch is extracted by the same code at P0 only; a GPU-tier result later lands as a new `content_doc` generation for the same observation.

```
ObservationCommitted ─▶ [sniff+decode] ─▶ [guarded parse] ─▶ [prune] ─▶ [blocks] ─▶ [layout route]
   ─▶ [sections] ─▶ [main score | template profile] ─▶ [tables·code·lists·math·images·links]
   ─▶ [quality + CT-111 ─▶ C5] ─▶ [IR projections + hashes] ─▶ content_doc (put-if-absent) ─▶ D2, D3, FC-1
PDF/office: P0 text layer (always) ──▶ same IR      P1/P2 (background, triggered, budgeted) ──▶ new generation
Read: content record + text options ─▶ TextRendering(renderer_version) ─▶ text, extras, block map
```

```mermaid
flowchart TD
  OC[ObservationCommitted CT-074] --> DEC[sniff and decode]
  DEC --> PARSE[guarded parse]
  PARSE --> BLK[prune, blocks, layout route, sections]
  BLK --> MAIN[main-content score or template profile]
  MAIN --> EL[structured elements]
  EL --> Q[quality vector]
  Q --> INS[CT-111 to C5]
  Q --> PROJ[IR projections and hashes]
  PROJ --> CD[content_doc CT-109 put-if-absent]
  CD --> OUT[outbox to D2, D3, FC-1]
  PDF[PDF or office] --> P0[P0 text layer]
  P0 --> CD
  CD --> R[TextRendering CT-110 at read time]
```

### §V.1.7 Deep dives

#### §V.1.7.1 Store the IR, render at read time

*Discharges* REQ-D1-22 (record bytes) and the live-path part of REQ-D1-16. *Invariants:* INV-18 (exact `compat` shapes), INV-3 (the renderer is a release component), INV-11.

The contract exposes three verbosities, seven section filters, link styles and HTML-tag mode, for cached and live pages alike. Storing compact Markdown would make `full` and the section filters impossible. Storing every rendering multiplies bytes. Re-extracting on read costs ≈ 4,600 vCPU plus cold GETs (`21_D1` D1). So D1 stores one section-labelled block IR and renders per request with a pure function whose version the manifest pins. The price is the IR overhead (`H:ir_overhead_ratio` = 1.16 at the median), and v0 re-measures it (REQ-D1-22). **Chose** IR + read-time rendering; **switch when** a measured served-population overhead pushes `H:content_store_region` past the storage envelope (§II.7), and then store a compact rendering beside a cold IR.

#### §V.1.7.2 Versioning, IR projections and the determinism envelope

*Discharges* REQ-D1-07, REQ-D1-09 and REQ-D1-18. *Invariants:* INV-2, INV-41 (extraction determinism), INV-46 (conservation of emission), INV-24.

- **Key granularity.** The key covers the base digest plus the *applied* template profile only, so a new profile re-keys only its cluster. The input id is the payload digest plus a context digest, not `obs_id`, so byte-identical refreshes are free and a URL purge removes exactly its artifacts.
- **IR projections and `ChangeClass@v`.** Downstream work keys on IR-projection hashes, not on `content_key`. A new extractor that leaves a projection hash unchanged causes no re-embed and no FC-1 re-emission. D1 owns `ChangeClass@v` (REQ-X2-16): for each IR projection p, a new observation is **identical** (hash equal), **cosmetic** (Simhash₆₄ Hamming ≤ `h_change(p)`, initially 3) or **material** (otherwise), against a named reference (`prev` or `source`). ADR-009's consumer map is the only place a consumer's trigger is defined: embeddings re-derive on *material*, and claim extraction keys on any claim-projection change (REQ-E2-17, §VI.2; ADR-031).
- **Determinism.** No clock, randomness, network or locale inside a definition; fixed-order scoring; every dependency (parser, Unicode tables) pinned inside the definition digest (REQ-D1-06); model outputs persisted and reused on replay. Guards are part of the digest, and a tripped guard is a state, not a crash.
- **Rollout.** Shadow-extract ≥ 10⁵ stratified stored observations, report per-slice fidelity and the **projection-change fraction** (which predicts the GPU bill), then activate as a desired generation. The new generation rides the refresh sweep by default; a targeted backfill selected by lineage query handles urgent fixes. A release holds at most two extractor generations, and each document's views agree on one (INV-11).

**Chose** projection-keyed cascades with a cost-reporting gate; **switch when** the gate's projection-change fraction is persistently near zero for renderer-only changes, which would let the gate drop the shadow diff for that change class.

#### §V.1.7.3 Structured elements, PDFs and office documents

*Discharges* REQ-D1-16 (and the functional REQ-D1-12 and REQ-D1-17). *Invariants:* INV-6 (GPU tiers reserve against the crawl class), INV-2 (P2 output is a persisted model output), INV-8.

- **Tables.** A rectangular table (no spans, at most one header row) renders as a GFM table; anything else as a minimal HTML table inside the text, never flattened into prose. Layout tables are demoted to paragraphs. The IR keeps spans.
- **Code** stays verbatim with whitespace. The language tag comes from `language-*`, `lang-*`, `highlight-*` or a data attribute and fills `codeBlocks.source`. Gutters, prompt spans and copy buttons are stripped.
- **Lists** keep nesting and ordinals. **Math** keeps a TeX source verbatim or converts MathML to TeX. **Images** keep the resolved `src`, `alt` and caption; an image with no alt appears in `imageLinks` only. **Links** are resolved and normalised under C1's normaliser version; `citation` style numbers distinct URLs in first-appearance order.
- **PDF tiers.** P0, the text layer with positions, reading order and page breaks, always runs (≈ 2 ms/page measured, `21_D1` F9). P1 (layout and table models) and P2 (VLM OCR) run only in the background, triggered by a missing or failed text layer, a table-dense T0 document or a publications source, within `pdf_vlm_page_fraction` (2%; C2 per ADR-019 §4). A live Contents fetch gets P0 with a pending-enrichment notice.
- **Office documents** convert through format converters into the same IR: slides become sections, sheets capped tables.

**Chose** P0-always with budgeted background tiers; **switch when** the K1 publications slice shows P0 fidelity below its gate on born-digital PDFs, which would move P1 forward for that source class.

#### §V.1.7.4 Main content: native rules, models as teachers

*Discharges* REQ-D1-21 and REQ-D1-19. *Invariants:* INV-6, INV-2; HD-9 under ADR-060.

At 70,602 docs/s, a scripted rule cascade at its measured 121 ms mean would need ≈ 8,500–12,800 vCPU, and a small LM per page ≈ 22,900 accelerators (`21_D1` E-2b, E-3). So the C0 core is a native, WHATWG-conformant rule extractor: layout-type routing, landmark and density features, host-template frequency (a block whose text hash recurs across a host is template), and a JSON-LD fallback. At C1, an off-the-shelf model labels one representative per host × template cluster; the labels are distilled into selector rules (a C-rules artifact under ADR-060, gate class X), activated per cluster after its gate, and run on ≤ 0.5% of extractions. The heuristic keeps running in shadow on a sample, and a profile whose selector match rate or length ratio drifts falls back to C0. **Chose** rules per page and models as teachers; **switch when** a released model's per-page cost falls within the CPU budget *and* it beats the routed rules on the structured layout slices; it still could not generate text, because generated text has no span locators (INV-5). **Deliberately not:** generative per-page extraction.

### §V.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Full visible text (no main-content step) | cheapest; puts chrome into every answer and pollutes dedup and embeddings | — (kept as the `full` rendering only) | — |
| Single-node DOM density scoring | misses multi-section, listing and forum pages | — (a feature, not the core) | — |
| Rule cascade with fallbacks (scripted) | good article quality; 121 ms mean measured, weak on code and listings | a native port meets 25 ms and the slices | — (CF-070) |
| **Page-type-routed native rules (chosen, C0)** | fits `H:parse_cpu_ms`; routing fixes the structural failure modes | — | ADR-060 |
| **Template distillation from model labels (chosen, C1)** | per-template quality at ≤ 0.5% GPU | profile drift exceeds the fallback budget | ADR-060 |
| Small-LM block labelling per page | ≈ 22,900 accelerators | per-page cost fits the CPU budget | ADR-019 |
| Generative small LM to Markdown | invents text; no span locators (INV-5) | never | — |
| Frontier VLM on screenshot + DOM | gold quality, unaffordable and nondeterministic per page | — (evaluation gold only, §V.1.11) | ADR-065 |
| Store compact text only | `full` and section filters become impossible | — | ADR-037 |
| Re-extract on every read | ≈ 4,600 vCPU plus cold GETs | — | ADR-037 |
| Union of several extractors as output | conflicting texts for one result | — (a disagreement monitor only) | — |
| VLM OCR on every PDF page | ≈ 5× the whole write pool (`21_D1` E-4e) | — (P2 by trigger at ≤ 2%) | ADR-019 |

### §V.1.9 Failure modes & drills

| Drill | Fault | Detection (§V.1.11) | Recovery | INV kept |
|---|---|---|---|---|
| D1-FD-1 | an extractor release strips main content on one CMS | per-host `main_chars` collapse; D3 cluster-growth cap; shadow disagreement | pin the previous generation for those hosts; lineage query finds the `content_key`s; re-derive; republish | INV-1, INV-2, INV-3 |
| D1-FD-2 | a template redesign breaks a C1 profile | selector match rate; length ratio vs. the shadow heuristic | auto-fallback to C0 for the cluster; re-label | INV-2, INV-12 |
| D1-FD-3 | charset misdetection for one country-code domain | `replacement_chars` rate; D2 language-ID confidence drop | fix the decode rule; targeted backfill by decode source × domain | INV-2 |
| D1-FD-4 | a decompression bomb or a 10⁶-deep DOM | `guard_trips{kind}` | `guard_tripped` state; worker survives; host flagged to C3 | INV-41 |
| D1-FD-5 | a cosmetic rule change would re-emit 10¹¹ FC-1 records | shadow-diff `projection_change_fraction` | the gate blocks activation; ship as renderer-only or revisit `h_change` | INV-24, INV-46 |
| D1-FD-6 | P2 OCR hallucinates table digits | P0 agreement score; numeric-token audit | revert the P2 generation for those pages; keep P0 | INV-2, INV-8 |
| D1-FD-7 | a host serves chrome-only HTML to the crawler | `empty_suspected_client_rendered` rate per host | C5 renders by default for the host; D3 cloaking signal | INV-8 |
| D1-FD-8 | extraction backlog after a fleet outage | queue age and bytes | reduce fetch admission; payloads stay durable; replay idempotently | INV-16 |
| D1-FD-9 | a dependency upgrade (a Unicode table) changes outputs | byte-identical replay fails on two architectures | pin the dependency inside the definition digest | INV-41 |

D1-FD-1 composes with D3-FD-1 (§V.3.9) as the plane's end-to-end drill: it crosses D1 → D3 → G5 and recovers purely by recomputation (INV-48).

### §V.1.10 Evolution

- **v0 (S0, ≈ 5×10⁶ docs, < 1 core).** One native rule core; IR and renderer; P0 PDFs; office via converters; public benchmark plus a small rendered gold; the replay test.
- **Design point (C0).** Layout router, host-template frequency, JSON-LD fallback, IR projections and gates, CT-111 to C5, per-slice gates in K1: `H:proc_vcpu` at the design point.
- **C1 / C2.** Template profiles (≤ 0.5% GPU) and P1 by trigger at C1; P2 OCR (≤ 2% of PDF pages), the publication OCR backfill (a separate operator-approved impact plan, ADR-019 §4) and image captions for T0 docs at C2.
- **100×.** CPU and GPU scale with fetch rate, not with the served set. Per-page generation stays off, the IR schema stays, and rendering stays at read time.
- **Deliberately not built.** Customer-supplied selectors (ADR-037 item 8: they bypass section labelling and hidden-text rules); per-page generative extraction (no span locators); merging paginated pages into one document (mixes clocks and breaks INV-11).

### §V.1.11 Observability & evaluation

- **Online metrics.** Per-host `main_chars` and section-coverage drift; materialisation-state rates; `replacement_chars` rate; `guard_trips{kind}`; extractor disagreement (native heuristic vs. active profile, sampled); `extract_cpu_ms` mean; `live_extract_ms` p50/p99; `pdf_p2_page_fraction`; queue age and bytes; cluster-size alarms shared with D3.
- **SLIs.** The `parse` hop of lane L1i against `H:bud_l1_parse` (§III.5; §XII.2); the Contents live deadline `T + 2 s` (§I.6.2), within which extraction takes ≤ 100 ms p50 and ≤ 300 ms p99 for HTML (`21_D1` NFR-3, PROPOSED).
- **Evaluation method (the D9 gate).** Gold: public multi-type benchmarks plus our own rendered gold (browser screenshot + DOM given to an off-the-shelf multimodal model, sampled human audit), stratified by layout type × source format × language × value tier. Metrics per slice with bootstrap CIs: word-bag P/R/F1, order-sensitive overlap, snippet recall and boilerplate inclusion, code-block recall and edit similarity, table recall and structure, signal ratio, accuracy of numbers and names, section-label accuracy, materialisation-state accuracy.
- **Negative controls.** NC-1 empty-truth pages (SPA shells, soft-404s, consent walls); NC-2 boilerplate that must not appear; NC-3 nonce-perturbed copies, which defeat a judge answering from memory; NC-4 pages newer than the judge's training; NC-5 adversarial hidden text that must not reach `compact`.
- **Release gate.** No slice regresses beyond its CI; NC pass rates hold; the shadow diff reports the projection-change fraction and its implied GPU cascade (above a threshold the release needs approval as a planned backfill); byte-identical replay holds on two architectures.
- **K1 gate class.** X (extraction and render; ADR-065 item 4): a CT-345 record of class X plus CT-354 template-drift verdicts on the shadow output (§XII.1). REQ-A4-08 (§XII.1) names extraction fidelity among the evaluation outputs.

### §V.1.12 Acceptance criteria, build stage & hardening hooks

All rows are work package S0-G except where the stage says otherwise. No acceptance hook in this section names a CT-X4-3 fixture id yet (REQ-X4-23); the fixtures are GC-0 fixture-web pages (§XV.7).

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test layer (§XV.5) |
|---|---|---|---|---|
| REQ-D1-01 | S0 | schema test on GC-0 output → every block labelled or `unlabelled` with coverage | deterministic | L1, L2 |
| REQ-D1-02 | S0 | option-matrix golden files → byte-equal renderings; INV-18 validation passes | deterministic | L2 |
| REQ-D1-03 | S0 | pinned read across a renderer upgrade → byte-identical text | deterministic | L4 |
| REQ-D1-04 | S0 | link, image and code fixtures → extras in page order with documented shapes | deterministic | L2 |
| REQ-D1-05 | S0 | duplicate, redelivery and identical-refresh injection → one artifact, pointer rows only | deterministic | L3 |
| REQ-D1-06 | S0 | perturb each digest component in CI → digest changes each time | deterministic | L0, L1 |
| REQ-D1-07 | S0 | replay ≥ 10⁵ observations on two architectures → zero byte diff | deterministic | L6 |
| REQ-D1-08 | S0 | BOM, header/meta-conflict and legacy-encoding fixtures → recorded source, confidence, counts | deterministic | L1 |
| REQ-D1-09 | S0 | bomb and deep-DOM fixtures → `guard_tripped(*)`, worker alive | deterministic | L1, L4 |
| REQ-D1-10 | S0 | NC-1 fixtures → empty and flagged, mapped to a status, never boilerplate | deterministic | L2 |
| REQ-D1-11 | S0 | conservation checker over the fixture corpus → zero unaccounted visible bytes | deterministic | L1 |
| REQ-D1-12 | S0 | D9 gate run → code-block recall, edit similarity and table recall per slice within CI | agentic (K1 X gate) | L6 |
| REQ-D1-13 | S0 | SPA-shell fixture → CT-111 emitted, no render request from D1 | deterministic | L2 |
| REQ-D1-14 | S0 | renderer-only and whitespace-only change on a test corpus → 0 FC-1 records, 0 embeddings | deterministic | L4 |
| REQ-D1-15 | S0 | locator round trip across two renderer versions → same characters; purged → `PURGED` | deterministic | L1, L4 |
| REQ-D1-16 | S0 | live-fetch PDF → served within `T + 2 s` at P0; crawl-class budget accounting balances | deterministic | L4 |
| REQ-D1-17 | S0 | DOCX/PPTX/XLSX/ODT fixtures → same IR shape | deterministic | L1 |
| REQ-D1-18 | S0 | new definition without a gate report → registry refuses activation | deterministic | L0, L6 |
| REQ-D1-19 | S0 | K1 metric catalogue → every slice listed with N and CI | agentic (K1 review) | L6 |
| REQ-D1-20 | S4 | template-redesign injection → cluster falls back to C0 within one refresh cycle | deterministic | L3 |
| REQ-D1-21 | S0 | K4 benchmark on a stratified sample → ≤ 25 ms mean CPU, else `parse_cpu_ms` updated | deterministic | L7 |
| REQ-D1-22 | S0 | v0 served-population sample → `assumptions.csv` diff with sample description | deterministic | L0 (`capacity.py --check`) |
| REQ-D1-23 | S0 | script-injection fixtures → only allow-listed tags and http(s) attributes | deterministic | L1 |
| REQ-D1-24 | S0 | NC-5 fixtures → hidden text in no rendering, counted in `hidden_text_chars` | deterministic | L1 |
| REQ-X2-16 | S0 | registry lint → no consumer-local materiality threshold | deterministic | L0 |

**Part XIII walk REQs that exercise this section.** REQ-X1d-01 (F2's block gate fires on any text-key change, using D1's `masked_text_hash`; §XIII.4) and REQ-X1d-09 (Monitor re-delivery keys on a content-key change, not on a change class; §XIII.4). Walk (a) (§XIII.1) runs the whole write path.

**Hardening hook (`61_X4` §5.5, row D1–D3; §XV.3).**
- *Day-one hook:* versioned extractor definitions (CT-112) in their design-point form.
- *Configured off at v0:* the layout router and template profiles.
- *Simulation proof (N ≥ 2):* the determinism canary: the base replayed twice shows an empty diff, and two extractor workers on one input produce one artifact (with D3's INV-17 scenario, §V.3.12).
- *Cashed in:* S8, S9.

### §V.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-064, 2025-03): an in-house HTML parser, output in object storage.
> - **DOCUMENTED** (CL-363, fetched 2026-11-29): verbosity and section filters apply to cached and live pages.
> - **DOCUMENTED** (S-048, as of 2026-11-30): `compact` focuses on main content, `standard` adds surrounding page context, and some pages give identical `standard` and `full` output.
> - **DISCLOSED** (CL-365, 2026-03-23): contents evaluated separately from retrieval, with rendered-screenshot gold.
> - **DISCLOSED** (CL-366, 2026-07-23): OCR and document-parsing models for publications.
> - **UNKNOWN** (OQ-027 family, `21_D1` §9.3, 2026-11-29): the main-content algorithm, PDF tiering, extractor versioning and backfill policy.

## §V.2 Metadata and classification

### §V.2.1 Problem & product contract

- **In scope.** Per-observation evidence (CT-115) from D1's IR and the header context, and per-document resolution into `DocMetadata` (CT-116): `t_pub` and `t_mod`, language, category, title, author, image, favicon and canonical evidence. Also `MentionSet` (CT-117), `HostProfile` (CT-118), the category taxonomy and public mapping (CT-120) and the metadata definition registry (CT-121).
- **Out of scope.** Choosing the served URL, dedup and quality (§V.3); filter postings (§VIII.4); the query side of language filtering (§IX.1); claims and model NER (§VII.2); entity identity (§VII.3); training any classifier (HD-9).
- **Assumptions.** D1's IR is the only input text, so D2 never re-parses bytes. C1 supplies discovery clocks and hints (§IV.1). The alias dictionary (CT-119) comes from the KE (F3).
- **The hard part.** Estimate a *creation* date that is right or honestly `unknown`, at ≈ 3 ms per document, so that date filters neither admit fabricated dates nor flap between refreshes.

The component serves the Search result fields and the date, category and language filters (§I.6.1), and the Contents metadata fields (§I.6.2); the clocks are §III.4's and §I.3.7's.

### §V.2.2 Requirements

**Functional (top three first).**

- **REQ-D2-04 (MUST, C0)** `stage: S0` `t_pub` resolution follows the §7.1 [§V.2.7.1] rank table and rules 1–8; HTTP `Last-Modified` and sitemap `lastmod` never set `t_pub`. *Acceptance:* rule unit tests; a fixture where only `Last-Modified` exists yields `unknown`. *(source: `22_D2`; ADR-059 item 1)*
- **REQ-D2-10 (MUST, C0)** `stage: S0` Date filters match only known `t_pub`; a discovery estimate applies only to high-trust fresh-source URLs and is labelled. *Acceptance:* filter tests with undated and feed-discovered fixtures. *(source: `22_D2`)*
- **REQ-D2-02 (MUST, C0)** `stage: S0` D2 produces `DocMetadata` (CT-D2-02) per `(doc_key, obs_id)`, and emits to G4, FC-1 and D3 only when `material_hash` (generated from the schema's served fields) changes. *Acceptance:* a host-profile change that alters no served field emits zero records; a CI test perturbs each served field and observes emission. *(source: `22_D2`; CT-D2-02 = CT-116)*
  - *Read with ADR-031 item 1:* `material_hash` governs only whether the `doc_meta` artifact key changes; the FC-1 record itself follows ADR-031's emission predicate and is never suppressed by D2.
- **REQ-D2-01 (MUST, C0)** `stage: S0` D2 produces `DocEvidence` (CT-D2-01) per `(evidence definition, content_key, header context)`, put-if-absent; a byte-identical refresh writes no new evidence. *Acceptance:* identical-refresh and redelivery tests create no second artifact. *(source: `22_D2`; CT-D2-01 = CT-115)*
- **REQ-D2-03 (MUST, C0)** `stage: S0` `publishedDate` renders `t_pub` in UTC with milliseconds, and `T00:00:00.000Z` for day precision. *Acceptance:* golden tests over offset, floating and date-only inputs. *(source: `22_D2`)*
- **REQ-D2-05 (MUST, C0)** `stage: S0` Text-heuristic date families (ranks 4–6) are not used for non-article formats. *Acceptance:* the evergreen control set yields `unknown` or a typed creation date, never a heuristic date. *(source: `22_D2`)*
- **REQ-D2-06 (MUST, C0)** `stage: S0` Every resolved date records family, rule id, precision, confidence and a locator. *Acceptance:* schema test; lineage resolves to a block, item or header. *(source: `22_D2`)*
- **REQ-D2-07 (MUST, C0)** `stage: S0` Date bounds: `t_pub ≤ min(t_disc_first, t_fetch_first) + 1 day`; future dates rejected; floor 1990-01-01 except scholarly and archive sources. *Acceptance:* fixtures for each bound. *(source: `22_D2`)*
- **REQ-D2-08 (MUST, C0)** `stage: S0` Host template-date suppression at share ≥ θ (PROPOSED 0.3) unless a typed family confirms. *Acceptance:* FD-1 [§V.2.9] injection on a test host. *(source: `22_D2`)*
- **REQ-D2-09 (MUST, C0)** `stage: S0` Stickiness (INV-D2-b): a confident `t_pub` changes only with equal-or-higher-confidence disagreeing evidence plus a material projection change; suppressed flaps are counted. *Acceptance:* FD-2 [§V.2.9] injection; the flap-rate metric. *(source: `22_D2`; INV-D2-b = INV-45; ADR-009)*
  - *Read with ADR-009 item 4:* "material" is `ChangeClass@v`'s class on the main IR projection, against the observation that set the confident `t_pub`.
- **REQ-D2-11 (SHOULD, C1)** `stage: S4` `t_mod` with `significant` = a material main-projection change; `extended` exposes it with precision and source fields. *Acceptance:* FD-8 [§V.2.9] fixture shows `significant = false`. *(source: `22_D2`; text as amended by ADR-009 item 4; ADR-059 item 1)*
- **REQ-D2-12 (MUST, C0)** `stage: S0` Language: text detection on the main projection and title with per-language thresholds; the declared tag as a prior; `und` and `zxx`; a secondary-language set. *Acceptance:* per-language accuracy and FPR on the K1 set; empty-text and code fixtures. *(source: `22_D2`)*
- **REQ-D2-13 (MUST, C0)** `stage: S0` Document side of query-language filtering: match if the query language ∈ `language.set`, or `primary ∈ {und, zxx}`. *Acceptance:* an end-to-end test with H1 D5. *(source: `22_D2`; CF-073; query side §IX.1)*
- **REQ-D2-14 (MUST, C0)** `stage: S0` Category: the two-axis taxonomy and the public mapping are a versioned release-manifest component (CT-D2-06); public masks use per-label precision thresholds; abstain = out of slice. *Acceptance:* manifest pin-replay reproduces slices; a slice-diff report on mapping change. *(source: `22_D2`; CT-D2-06 = CT-120)*
- **REQ-D2-15 (MUST, C0)** `stage: S0` Category stages A–C run without training any model; Stage D (C1) uses only a released model, on ambiguous documents within `fmt_classifier_fraction`, via CT-016. *Acceptance:* a registry audit (no trained artifacts); GPU accounting on the crawl class. *(source: `22_D2`; ADR-060 items 2, 4)*
- **REQ-D2-17 (MUST, C0)** `stage: S0` Structured data is parsed offline (no remote `@context`), with byte, node and depth guards and named repairs; a normalised subset keeps `dom_position`. *Acceptance:* a network-isolated test; bomb fixtures; a repair-rule audit. *(source: `22_D2`)*
- **REQ-D2-18 (MUST, C0)** `stage: S0` Canonical evidence follows RFC 6596 and the attribute exclusions in §7.5 [§V.2.7.3], and is emitted as the `rel_canonical` column; D2 never changes `doc_key` or `id`. *Acceptance:* fixtures for each invalid class; a host-level `canonical_collapse` fixture. *(source: `22_D2`; ADR-008; ADR-012 item 2)*
  - *Read with ADR-008 and ADR-012 item 2:* the word *canonical* is reserved for D3's election, and this evidence column keeps the name `rel_canonical`; D2 also owns `hreflang` interpretation (reciprocity checks that invalidate cross-language canonicals, and `hreflang_alternates` in `extended`).
- **REQ-D2-19 (MUST, C0)** `stage: S0` Title precedence per D10 [§V.2.7.4], with host-learned affix stripping; `title` is always present, with `url_slug` as the marked last resort. *Acceptance:* suffix-strip precision on the audit set; no empty titles. *(source: `22_D2`)*
- **REQ-D2-20 (MUST, C0)** `stage: S0` `author` per D10 [§V.2.7.4] (persons preferred; site-name authors demoted to `publisher`); full lists to F2/F3. *Acceptance:* audit-set precision; publisher-as-author fixtures. *(source: `22_D2`)*
- **REQ-D2-21 (SHOULD, C0)** `stage: S0` `image` and `favicon` per D10 [§V.2.7.4]: absolute http(s) only; favicon host-level; D2 fetches nothing. *Acceptance:* fixtures with relative, data: and javascript: URLs. *(source: `22_D2`)*
- **REQ-D2-22 (MUST, C0)** `stage: S0` Mentions: checksum-validated identifiers and a selective gazetteer on every document, with CT-D1-05 locators; no emails or phone numbers. Model NER runs only on F2-selected documents under F2's budget. *Acceptance:* identifier precision ≥ 0.99 on the annotated set; a privacy lint. *(source: `22_D2`)*

**Non-functional.**

- **REQ-D2-16 (MUST, C0)** `stage: S0` No GPU stage blocks resolution; a Stage D label re-resolves in the background. *Acceptance:* news fixtures meet `bud_l1_parse` with the GPU pool paused. *(source: `22_D2`)*
  - *Traces to:* §V.2.7.3 · drill D2-FD-5 · metric `resolve_wait_on_gpu` = 0 and the `parse` hop of lane L1i (§V.2.11).
- **REQ-D2-23 (MUST, C0)** `stage: S0` Alias-dictionary changes never trigger corpus rescans; new aliases are back-filled by lexical-index queries over the live release; the hot dictionary is capped per worker (PROPOSED 10⁷ aliases). *Acceptance:* a dictionary-bump test shows no rescans; a memory gate. *(source: `22_D2`; ADR-022)*
  - *Refined by ADR-022:* the hot tier admits aliases with `ambiguity` ≤ 3 (PROPOSED), ordered by expected match value, up to the per-worker cap (≈ 3.5 GB at ≈ 350 B per alias).
  - *Traces to:* §V.2.7.4 · drill D2-FD-6 · metrics worker RSS and dictionary size.
- **REQ-D2-24 (MUST, v0)** `stage: S0` Measure on a stratified served-population sample: date coverage and accuracy by format, the evergreen abstention rate, author coverage, the `und` rate, category label precision and `doc_meta` bytes; update `assumptions.csv`. *Acceptance:* a worksheet diff with the sample description. *(source: `22_D2`; ADR-012 item 3)*
  - *Traces to:* §V.2.7.1 · drill D2-FD-3 · metrics in §V.2.11.
- **REQ-D2-26 (MUST, C0)** `stage: S0` Activation of a new D2 definition requires the D11 [§V.2.11] gate: per-slice CIs, evergreen abstention, flap rate, the materiality fraction with cost, and byte-identical replay. *Acceptance:* the gate report attached to the CT-D2-07 registry entry. *(source: `22_D2`; CT-D2-07 = CT-121; ADR-065 class X)*
  - *Traces to:* §V.2.7.2 · drills D2-FD-4, D2-FD-5 · metric `materiality_fraction` (§V.2.11).

REQ-D2-25 (filter columns and hydration agreement) is defined in §VIII.4, its implementing component.

### §V.2.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Documents to resolve | 70,602 docs/s mean, payload-bearing observations | derived | one pass over D1's IR; evidence reused on byte-identical refresh | `H:stage_parse_per_s` · design point |
| D2 CPU budget | 3 ms/doc mean, evidence + resolution | hypothetical (E5) | never re-parse bytes; native single pass | `H:d2_cpu_ms` · all |
| `DocMetadata` | 500 B/doc compressed, served docs | derived (`22_D2` M-13) | its own content-record line, not inside extras | `H:doc_meta_bytes` · all |
| Filter-column RAM budget | 96 B/doc for all metadata in RAM, served docs | hypothetical | the D2 encodings take ≈ 9 B of it (§VIII.4) | `H:metadata_ram_bytes` · all |
| Embedded docs (where category stage C runs) | 20,668 docs/s | derived | kNN only on docs G2 embeds anyway | `H:stage_embed_docs_per_s` · design point |
| Stage D format classifier | 8.50×10⁻⁵ GPU-s/doc averaged over parsed docs | hypothetical | only the ambiguous share, at C1 | `H:d2_fmt_gpu_s_per_doc` · all |
| Parse allocation | 30 s p50 (lane L1i) | hypothetical | news never waits on a GPU stage | `H:bud_l1_parse` · all |

The alias cap (10⁷ aliases per worker, ≈ 3.5 GB) is a PROPOSED REQ value (REQ-D2-23; ADR-022), not a worksheet line.

### §V.2.4 Interfaces / API

**Core entities.**
- `DocEvidence` (CT-115): per observation; a pure function of D1's IR and the header context.
- `DocMetadata` (CT-116): per `(doc_key, obs_id)`; resolved fields with confidence, precision and provenance.
- `MentionSet` (CT-117): identifiers and dictionary candidates with CT-113 locators.
- `HostProfile` (CT-118) and the category taxonomy + public mapping (CT-120).

The REQ texts keep `22_D2`'s note-local ids: CT-D2-01…07 are CT-115…121 (CT-D2-05, the alias dictionary, is CT-119, owned by F3).

| CT | Direction | What D2 does with it |
|---|---|---|
| CT-109 `ContentDocument` | consumed | reads `head`, raw structured data, metadata-section blocks, `layout_type`, `source_format`, materialisation |
| CT-074 `ObservationCommitted` | consumed | `obs_id`, `t_fetch`, a header subset (`Content-Language`, `Last-Modified`, `Link`), the redirect chain |
| C1 URL registry and host record | consumed | `t_disc_first`, source mask, news-publication and lastmod hints with per-host accuracy (§IV.1) |
| CT-115 `DocEvidence` | produced → D2, K1 | put-if-absent; reused on byte-identical refresh |
| CT-116 `DocMetadata` | produced → G4 (§VIII.4), H5 (§IX.5), D3, C2, F2 via FC-1, Snapshot | emitted only on a `material_hash` change |
| CT-117 `MentionSet` | produced → F2, F3, H5 | keyed by dictionary version; back-filled by index query |
| CT-118 `HostProfile` | produced → D2, D3, C2, K2 | per host on a table cut; one owner per field (ADR-012 item 1) |
| CT-119 alias dictionary | consumed (F3/F5 own it) | hot and long-tail tiers (ADR-022) |
| CT-120 taxonomy + mapping | produced → H1, G4, K1 | a release-manifest component; pinned reads reproduce slices |
| CT-121 metadata registry | produced → control plane, K1 | digests incl. the language-ID and classifier model ids |
| CT-068 FC-1 | fields contributed (`t_pub`, artifact keys of `doc_meta`, language, class labels, `mentions`) | predicate per ADR-031 item 1 |
| CT-016 model gateway | consumed (Stage D only) | reservations charged to the crawl class (INV-6) |

**Errors.** `unknown` is a value with a reason, never a missing field. **Idempotency.** Put-if-absent on each artifact key. **Versioning.** Three axes: evidence definition, resolution definition (with host profile and taxonomy versions) and mention definition (with dictionary version).

### §V.2.5 Data model

- **`DocEvidence`.** Key `H(evidence_def_digest, content_key, context_digest)`. Holds date candidates (family, role, raw and UTC value, time-zone kind, precision, locator), title, author, image and icon candidates, language detection and declarations, canonical candidates with a status (`self | same_host_other | cross_host | invalid(reason) | none`), structured-data items with `dom_position`, category signals and identifier mentions.
- **`DocMetadata`.** One row per `(doc_key, obs_id)`, key `H(resolution_def_digest, evidence_key, history_digest, host_profile@v, disc_hints_digest)`. Holds `t_pub` (value or `unknown`, precision, confidence, families, rule id), `t_mod` (`extended` only), language (primary or `und`, set, script), category (format labels, source type, public mask, abstain), canonical evidence, image, favicon, a structured-data summary and `material_hash` over the served fields.
- **`MentionSet`** keyed `(mention_def, evidence_key, dict_version)`; **`HostProfile`** keyed `(host_key, profile_version, table cut V)` with template dates and their page share, title affixes, host type, author diversity and favicon.
- **Partitioning and retention.** Derived columns of the document table (§VI.2), purge-scoped by `url_key` (§VI.5). Hydration and filter columns read the row of the indexed observation (INV-44; REQ-D2-25, §VIII.4).
- **Logical vs physical.** The display subset of `DocMetadata` lives in the serving content record (ADR-037 item 1); the filter subset is encoded into G4 columns (§VIII.4); full evidence stays in the table.

### §V.2.6 High-level design

**Data flow (PROPOSED; `22_D2` §6).**
- *Write:*
  1. **Evidence.** One pass over D1's IR: head fields, offline structured-data parse under guards, the date grammar over the metadata section, near-title blocks and `time` elements only, URL date patterns, title, author, image and icon candidates, language ID on the main IR projection, canonical validation, category signals and identifier detectors. Commit `doc_evidence` put-if-absent.
  2. **Resolution.** For each `(doc_key, obs_id)`: read the previous `DocMetadata` (stickiness), C1's hints, `HostProfile@v` and `taxonomy@v`; resolve dates, title, authors, language, category stages A–C, canonical evidence, image and favicon. Commit `doc_meta`; emit downstream only if `material_hash` changed.
  3. **Mentions.** Identifiers from evidence, a gazetteer scan with `dictionary@v`, structured-data entities, authors and publishers.
  4. **Background.** Ambiguous categories go to Stage D through CT-016; the label re-resolves the document later.
- *Periodic:* the host-profile builder runs on a table cut (≤ 1,000 recent documents per host, PROPOSED) and re-runs only resolution for that host's documents.
- *Read:* hydration returns the indexed observation's `DocMetadata`; `publishedDate` renders per REQ-D2-03.

```
content_doc + ObservationCommitted ─▶ [E evidence: head · SD (offline, guarded) · date grammar · URL dates ·
        titles/authors/images · language ID · canonical validation · category signals · identifiers] ─▶ doc_evidence
             ├─▶ [R resolution per (doc_key, obs_id): + prev DocMetadata + C1 hints + HostProfile@v + taxonomy@v]
             │        ─▶ doc_meta ─▶ (material_hash changed?) ─▶ G4 · FC-1 · D3
             ├─▶ [M mentions: identifiers + gazetteer(dictionary@v)] ─▶ mentions
             └─▶ [Stage D, C1: ambiguous category ─▶ CT-016, background] ─▶ re-resolve
periodic: HostProfile builder on cut V ─▶ profile@v+1 ─▶ re-run R for that host only
```

```mermaid
flowchart TD
  CD[content_doc CT-109] --> E[evidence pass]
  OC[ObservationCommitted CT-074] --> E
  E --> EV[doc_evidence CT-115]
  EV --> R[resolution per doc_key, obs_id]
  PREV[previous DocMetadata] --> R
  HP[HostProfile CT-118] --> R
  TX[taxonomy CT-120] --> R
  R --> DM[doc_meta CT-116]
  DM --> G{material_hash changed}
  G -->|yes| DOWN[G4, FC-1, D3]
  EV --> M[mentions CT-117]
  R --> SD[Stage D via CT-016, background]
  SD --> R
```

### §V.2.7 Deep dives

#### §V.2.7.1 Dates: what the clock means, and the precedence that estimates it

*Discharges* REQ-D2-24 (date accuracy measured) and the date REQs. *Invariants:* INV-7 (`t_pub` is a registered clock), INV-15 (unknown is unknown), INV-45 (date stickiness), INV-2.

`t_pub` is original publication or creation; `t_mod` is the last *significant* modification, a separate `extended` clock (ADR-059 item 1). Families in precedence order, each emitting `(role, value, precision, locator)`:

| Rank | Family | Trust and caveat |
|---|---|---|
| 1 | typed structured data (`datePublished` on an article type; `citation_publication_date`) | a date on a page-level or site-level type counts as rank 3 |
| 2 | OpenGraph `article:published_time` | |
| 3 | named meta and untyped structured data | long tail of CMS idioms |
| 4 | labelled byline text in the metadata section or near the title | the label sets the role |
| 5 | `time` elements in metadata blocks | no offset = floating local time |
| 6 | URL path date | |
| 7 | discovery-bounded estimate (news sitemap or feed hint; `t_disc_first` for fresh-only sources) | an upper bound, labelled; never for long-tail URLs |
| — | HTTP `Last-Modified`, sitemap `lastmod` | **never** `t_pub`; `t_mod` evidence only, weighted by C1's per-host accuracy |

**Rules** (the `rule_id` is recorded on every value):
1. *Role first:* only `published` evidence feeds `t_pub`; unlabelled text dates count only for article-like categories.
2. *Agreement sets confidence:* `high` = two independent families within one day (ranks 1–3 from one CMS block count once); `medium` = one rank-1 or rank-2 family; `low` = ranks 3–7 alone. Disagreement is a red flag.
3. *Bounds:* `t_pub ≤ t_disc_first + 1 day` and `≤ t_fetch_first + 1 day`; future dates rejected; floor 1990-01-01 except scholarly and archive sources.
4. *Template suppression:* a date on ≥ θ (0.3) of a host's sampled pages is dropped unless a typed family confirms it.
5. *Category conditioning:* non-article formats use no rank 4–6 family; `t_pub` comes only from typed structured data or is `unknown`.
6. *Stickiness:* a `medium` or `high` value changes only on equal-or-higher-confidence disagreement **and** a material main-projection change; otherwise the old value stays and `date_flap_suppressed` counts it.
7. *Time zones:* an offset converts to UTC; a floating or date-only value keeps its local date and renders `T00:00:00.000Z` with `precision = day`.
8. *Freshness spam:* a later `dateModified` with an unchanged main IR projection gives `t_mod.significant = false`.

Measured anchors (E5, small samples): the declared-date cascade reached 85% coverage at 97.7% precision on 102 feed-dated pages; `Last-Modified` matched 8 of 21; an aggressive heuristic dated 17 of 18 undated pages, several fabricated (`22_D2` F10, F11). **Chose** family ranking with agreement, bounds, suppression, conditioning and stickiness; **switch when** the v0 served-population sample (REQ-D2-24) shows rank 4–6 coverage gains on article formats outweigh their measured error. **Deliberately not** imputing `t_pub` from the crawl time.

#### §V.2.7.2 Two layers and materiality-gated emission

*Discharges* REQ-D2-26 (the materiality fraction with cost). *Invariants:* INV-2, INV-12, INV-24, INV-46.

D2's outputs depend on four things that change on different clocks: page bytes (per observation), our rules (per release), host profiles (per cut) and the KE dictionary (per KE cut). One artifact keyed on all four would make a host-profile rebuild re-key every document of the host and re-emit FC-1. So evidence keys on `(evidence_def, content_key, header context)` and is reused on byte-identical refreshes; resolution keys on its inputs and costs ≪ 1 ms, so recomputing it is cheap; *emission* is what costs downstream, and it is gated on `material_hash` over the served fields. A mention set keys on the dictionary version, and a dictionary bump never re-keys existing sets. **Chose** two layers with a served-field hash; **switch when** a served field is added whose change must propagate even with an unchanged hash (it then joins the hash by schema generation).

#### §V.2.7.3 Category, language and canonical evidence

*Discharges* REQ-D2-16. *Invariants:* INV-20 (an inferred field never relaxes an explicit filter), INV-3, INV-2, INV-5; HD-9 under ADR-060.

- **Category, two axes.** Format (multi-label, ≤ 32 labels: news article, blog post, academic paper, financial filing, company page, person profile, product, documentation, repository, Q&A, listing, …) × source type per host (news outlet, personal, company, academic, government, UGC platform, documentation, commerce). A versioned mapping turns labels into the public categories: `news`, `personal site` and `financial report` are web-index slices; `publication` labels the web side of a fused index; `company` and `people` are inputs to entity resolution (§VII.3); hint strings are soft ranking hints (§IX.1).
- **Training-free cascade.** Stage A: CPU rules (structured types, `og:type`, layout type, URL patterns) on every document. Stage B: the host prior from `HostProfile`. Stage C: exemplar kNN on the document vector, only for the docs G2 embeds (exemplar sets are C-stats configuration, ADR-060). Stage D (C1): a released format classifier on the ambiguous share, in the background. A public mask includes a label only above a per-label precision threshold; abstain means out of slice.
- **Language.** Detection on the main IR projection plus the title; text ≥ 200 characters and confidence ≥ a per-language threshold → detected; else the declared tag at `medium`; else `und`. Code and data are `zxx`. A document is excluded by the query-language filter only when it is confidently another language (REQ-D2-13), a compatible delta from the documented behaviour (CF-073; §I.7).
- **Structured data and canonicals.** JSON-LD is parsed offline with bounded repairs; remote contexts are never dereferenced; a normalised subset keeps `dom_position`. Canonical candidates (link element, HTTP `Link`, `og:url`, structured `url`) are validated against RFC 6596 (one canonical; the target a duplicate or superset; no redirect sources, chains, error targets or page 1 of a series). **Attribute exclusions:** annotations carrying `hreflang`, `lang`, `media` or `type` are ignored; relative targets resolve against the base href; a script-set canonical is recorded only from a rendered observation and flagged. Output is the `rel_canonical` column, which C1 turns into alias edges; D3 elects (§V.3.7.2).

**Chose** rules + host prior + exemplars, with the released classifier only as a background tier; **switch when** the per-language slices show Stage A–C precision under the per-label threshold for a language the released classifier covers. **Deliberately not** a per-page generative labeller on the write path (LLM labels exist only as K1 gold).

#### §V.2.7.4 Mentions, title, author, image and favicon

*Discharges* REQ-D2-23. *Invariants:* INV-5 (every mention has a locator), INV-6, INV-4 (mentions are purge-scoped), INV-18.

- **Mentions.** Identifiers by grammar with checksum validation where one exists (ISBN, ISSN, LEI, ISIN, ORCID; DOIs, arXiv ids, CVE ids, filer ids; tickers only in an exchange context; repository slugs; profile URLs; outlink domains). A gazetteer automaton over a **selective** alias dictionary (low ambiguity or high prior). Emails and phone numbers are never mention kinds. Model NER runs only on F2-selected documents under F2's budget: on every document it would need ≈ 7,200 cores (`22_D2` M-4). A new alias is back-filled by a lexical-index query over the live release (§VIII.1), never by a rescan.
- **Title (D10).** The structured `headline` or `og:title` when it shares ≥ 50% of its tokens with the main H1 (PROPOSED); else `<title>` minus the host's learned affix; else the H1; else `url_slug`, marked.
- **Author (D10).** Typed structured persons over organisations, then `citation_author` (ordered), then meta, then a byline in the metadata section; values equal to the site name or a publisher are demoted to `publisher`.
- **Image and favicon (D10).** `og:image`, then the card image, then structured `image`, then the first main-content figure; absolute http(s) only; tracking pixels excluded. The favicon is host-level from `HostProfile`; D2 fetches nothing.

**Chose** identifiers + a capped selective gazetteer; **switch when** the KE's hot dictionary outgrows the per-worker cap, and then shard it by alias prefix across a worker group.

### §V.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Family-ranked dates with agreement, bounds, suppression, stickiness (chosen)** | precise; `unknown` stays honest | — | ADR-059 |
| Aggressive text heuristics everywhere | fabricates dates on evergreen pages (17 of 18) | never for non-article formats | — |
| `Last-Modified` / `lastmod` as `t_pub` | right 8 of 21; a modification signal | never | ADR-059 |
| Impute crawl time for undated docs | admits wrong docs into date filters | the target documents that it imputes dates (OQ-110) | — |
| **Two-axis taxonomy + versioned mapping (chosen)** | the public categories mix format and source | — | ADR-060 |
| A released format classifier on every document | ≈ 41 accelerators | it fits the C0 budget and beats Stage A–C | ADR-019 |
| A trained or fine-tuned classifier | excluded (HD-9) | never | ADR-060 |
| Declared `lang` as truth | often wrong or absent | — (kept as a prior) | — |
| **`und` passes the query-language filter (chosen)** | recall for short and mixed pages | the target documents that it drops them (OQ-111) | — |
| Trust `rel=canonical` as the URL | a hint; D3 decides from content | never | ADR-008, ADR-012 |
| Model NER on every document | ≈ 7,200 cores | — (F2-selected only) | — |
| Rescan the corpus on a dictionary change | 10¹¹ documents per bump | never | ADR-022 |

### §V.2.9 Failure modes & drills

| Drill | Fault | Detection (§V.2.11) | Recovery | INV kept |
|---|---|---|---|---|
| D2-FD-1 | a CMS stamps today's date in every page's JSON-LD on a large host | template-date share in the next `HostProfile`; per-host `t_pub` histogram spike | profile suppresses the date; re-resolve only that host; stickiness keeps prior values | INV-45, INV-2 |
| D2-FD-2 | dates flap between two A/B templates | `date_flap_suppressed` by host | stickiness holds the first confident value; audit | INV-45 |
| D2-FD-3 | a time-zone bug shifts floating dates for one region | the ±1-day bucket rises in the feed-gold slice | fix the rule; a resolution-only release (no evidence rebuild) | INV-7 |
| D2-FD-4 | a language-ID upgrade labels short Portuguese pages as Spanish | per-language result-count and `und`-rate alarms; per-language FPR in the gate | roll back the model id (CT-121) by a forward release | INV-20, INV-3 |
| D2-FD-5 | a taxonomy change moves review blogs into `news` | slice-diff report at activation; precision audit | forward release with the previous mapping | INV-3 |
| D2-FD-6 | the alias dictionary doubles after a KE import | worker RSS alarms; dictionary-size gate | hot/long-tail split; reject an over-cap dictionary | INV-6 |
| D2-FD-7 | a 50 MB, deeply nested JSON-LD block | `sd_guard_trips` | recorded state; item dropped; page continues | INV-2 |
| D2-FD-8 | a site bumps `dateModified` daily with no content change | main IR projection unchanged | `significant = false`; nothing to recover | INV-46 |

### §V.2.10 Evolution

- **v0 (S0, 10⁶–10⁷ docs).** Evidence and resolution in one process; JSON-LD, microdata, OpenGraph and meta; a byline-date grammar; an off-the-shelf language identifier; category stages A and B; identifier mentions; feed-gold and evergreen controls; the served-population measurements of REQ-D2-24.
- **Design point (C0).** Native single-pass evidence over the IR (`H:d2_cpu_ms`); host profiles on table cuts; stickiness; Stage C on embedded docs; the selective gazetteer; materiality-gated emission; the gate.
- **C1 / C2.** Stage D, RDFa Lite, the long-tail dictionary on F2-selected docs, and the `extended` date fields at C1; Snapshot as-of metadata from stored rows and KE-joined publication dates for papers at C2.
- **100×.** Linear in documents per second. The gazetteer's per-worker memory binds first, so the hot dictionary is sharded by alias prefix.
- **Deliberately not built.** External "carbon dating" sources (weak, `22_D2` F9); author identity resolution in D2 (F3's job); a per-page generative labeller.

### §V.2.11 Observability & evaluation

- **Online metrics.** Date coverage by format and confidence; `date_flap_suppressed`; template-date share per host; `t_pub` histogram per host; the `und` rate and per-language result counts; category label rates and slice sizes; `material_hash` emission rate (`materiality_fraction`); `sd_guard_trips`; worker RSS and dictionary size; `resolve_wait_on_gpu` (must stay 0).
- **SLIs.** The `parse` hop of lane L1i against `H:bud_l1_parse` (§III.5, §XII.2); the publication-to-discovery lane LD1 uses trusted `t_pub` as its start event (ADR-059 item 2).
- **The D11 gate.** Per-slice accuracy with CIs (date by format, language, category label precision); the evergreen abstention rate on a control set of undated pages; the flap rate on a refresh replay; the materiality fraction with its downstream cost; byte-identical replay. LLM labels serve only as gold.
- **K1 gate class.** X for evidence and resolution definitions and metadata classifiers (ADR-065 item 4); P for thresholds and mapping scalars (ADR-060 C-policy); the taxonomy mapping ships as a manifest component with its slice-diff report (§XII.1).

### §V.2.12 Acceptance criteria, build stage & hardening hooks

Work package S0-G except where the stage says otherwise. No hook names a CT-X4-3 fixture id yet (REQ-X4-23).

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test layer |
|---|---|---|---|---|
| REQ-D2-01 | S0 | identical-refresh and redelivery injection → one evidence artifact | deterministic | L3 |
| REQ-D2-02 | S0 | host-profile change with no served-field change → 0 records; each served-field perturbation → emission | deterministic | L1, L4 |
| REQ-D2-03 | S0 | offset, floating and date-only goldens → exact UTC rendering | deterministic | L2 |
| REQ-D2-04 | S0 | rule unit tests; `Last-Modified`-only fixture → `unknown` | deterministic | L1 |
| REQ-D2-05 | S0 | evergreen control set → `unknown` or typed date only | deterministic | L1 |
| REQ-D2-06 | S0 | schema test → every date resolves to a block, item or header | deterministic | L1 |
| REQ-D2-07 | S0 | one fixture per bound → rejected or clamped as specified | deterministic | L1 |
| REQ-D2-08 | S0 | D2-FD-1 injection on a test host → template date suppressed | deterministic | L3 |
| REQ-D2-09 | S0 | D2-FD-2 injection → confident value kept; flap counted | deterministic | L3 |
| REQ-D2-10 | S0 | undated and feed-discovered fixtures under date filters → only known or labelled estimates match | deterministic | L2 |
| REQ-D2-11 | S4 | D2-FD-8 fixture → `significant = false` | deterministic | L1 |
| REQ-D2-12 | S0 | K1 language set → per-language accuracy and FPR reported; empty and code → `und`/`zxx` | agentic (K1 X gate) | L6 |
| REQ-D2-13 | S0 | end-to-end query-language test → `und`/`zxx` and set members match | deterministic | L5 |
| REQ-D2-14 | S0 | manifest pin replay → slices reproduce; mapping change → slice-diff report | deterministic | L4 |
| REQ-D2-15 | S0 | registry audit → no trained artifacts; Stage D GPU charged to the crawl class | deterministic | L0 |
| REQ-D2-16 | S0 | news fixtures with the GPU pool paused → within `bud_l1_parse` | deterministic | L4 |
| REQ-D2-17 | S0 | network-isolated run, bomb fixtures → no fetch, guards trip; repair-rule audit passes | deterministic | L1 |
| REQ-D2-18 | S0 | one fixture per invalid canonical class; host-level collapse fixture → correct status; ids unchanged | deterministic | L1 |
| REQ-D2-19 | S0 | audit set → suffix-strip precision reported; zero empty titles | agentic (audit review) | L6 |
| REQ-D2-20 | S0 | audit set and publisher-as-author fixtures → precision reported; demotion applied | agentic (audit review) | L6 |
| REQ-D2-21 | S0 | relative, `data:` and `javascript:` URL fixtures → rejected | deterministic | L1 |
| REQ-D2-22 | S0 | annotated set → identifier precision ≥ 0.99; privacy lint finds no email or phone mention | deterministic | L1, L0 |
| REQ-D2-23 | S0 | dictionary bump → zero rescans; memory gate holds | deterministic | L4 |
| REQ-D2-24 | S0 | v0 served sample → `assumptions.csv` diff with sample description | deterministic | L0 |
| REQ-D2-26 | S0 | definition without a gate report → registry refuses activation | deterministic | L0, L6 |

**Part XIII walk REQs that exercise this section.** REQ-X1a-04 (one `doc_key` definition with `cluster.canonical_doc_key` as the serving representative, so `rel_canonical` stays evidence; §XIII.1). Walk (a) (§XIII.1) carries `publishedDate` and the date filter end to end.

**Hardening hook (`61_X4` §5.5, row D1–D3; §XV.3).** *Day-one hook:* versioned metadata definitions (CT-121) and the taxonomy as a manifest component. *Configured off at v0:* covered by the row's layout router and streaming selection; D2's own C1 tier (Stage D) stays off. *Simulation proof (N ≥ 2):* the determinism canary over evidence and resolution, inside the row's INV-17 scenario (§V.3.12). *Cashed in:* S8, S9.

### §V.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (CL-377, fetched 2026-11-29): `publishedDate` is an estimated creation date, UTC, day-only as midnight.
> - **DOCUMENTED** (CL-379, CF-009, fetched 2026-11-29): six categories plus open-string hints; `company` and `people` use dedicated indices.
> - **DISCLOSED** (S-051, changelog entry 2025-11-05): query-language detection and filtering, on by default.
> - **DISCLOSED** (CL-380, 2026-01): dozens of derived artifacts per page, metadata among them.
> - **UNKNOWN** (`22_D2` §9.4, 2026-11-29): date precedence, the category classifier, the treatment of `und` documents.

## §V.3 Quality, deduplication and corpus selection

### §V.3.1 Problem & product contract

- **In scope.** For every processed document version: eligibility with reasons, exact and near-duplicate clustering, canonical election, soft-404 and challenge handling, host-level link graph and quality, safety labels and never-serve submissions, a value score, and one value tier under a daily plan. Feedback to acquisition and to the KE.
- **Out of scope.** URL identity and the seen-test (§IV.1); removal enforcement (§XII.3); serve-time collapse itself (§IX.3); ranking features at query time (§IX.4); entity-level dedup (§VII.3); training any model (HD-9). Tenant-private corpus documents (§XI.3; ADR-077) never enter dedup, quality or selection: D1 extracts them with a corpus-scoped context digest, and they are served only from their corpus's own segments.
- **Assumptions.** The served set is fixed at `H:served_docs` = 10¹¹ (design point) in three exclusive tiers (HD-12). D1's main IR projection is the dedup input. Demand aggregates arrive k-anonymised (CT-018/CT-088).
- **The hard part.** Admit and evict ≈ 5×10⁸ documents a day while collapsing copies without ever losing the last servable copy, hiding a copy a hard filter needs, or evicting good pages on a challenge wave.

The component serves the Search results contract (§I.6.1: result `id`, filters, `moderation`) through publication (§VIII.5) and fusion (§IX.3).

### §V.3.2 Requirements

**Functional (top three first).**

- **REQ-D3-01 (MUST)** `stage: S0` Every non-identical processed document version receives exactly one `SelectionVerdict` (CT-D3-01) with eligibility reasons, cluster role, value score, tier target, `plan_id` and `policy_version`. *Acceptance:* a coverage audit per cut: verdict rows = document versions at `V_n`. *(source: `23_D3`; CT-D3-01 = CT-122; ADR-010)*
  - *Read with ADR-010:* the verdict is published as a per-row diff into the KV narrow group under CT-122's key, in `verdict_gen` order (INV-13).
- **REQ-D3-04 (MUST)** `stage: S0` Cross-URL exact dedup uses D1's main-text projection hash; near-dup candidates use a 64-bit Simhash on the same projection; verification uses a MinHash sketch with resemblance and containment. *Acceptance:* fixtures for mirror, reprint-with-comments and ad-variant pairs. *(source: `23_D3`)*
- **REQ-X10-07 (SHOULD)** `stage: S0` The Simhash features in `features@v` (CT-D3-07) are word unigrams minus a pinned per-language stop-list plus all bigrams, from the main-text projection after NFKC normalisation and case folding, weighted 1 + ln tf, with no idf, hashed with a fixed seed. *Acceptance:* a determinism test: the same projection and the same `features@v` give the same `simhash64` across runs and builds; a definition change bumps `features@v`. *(source: `70_X10` D5; ADR-078 item 11)*
  - *Traces to:* §V.3.5 (`selection_features`) · §V.3.7.1 · metric: the K1 near-dup slice (recall on templated hosts).
- **REQ-D3-11 (MUST)** `stage: S0` Serve-time collapse by `cluster_id` runs after all hard filters (INV-D3-d, INV-20). *Acceptance:* an `includeDomains` query on a syndicator returns the syndicator's URL. *(source: `23_D3`; INV-D3-d = INV-50; ADR-008; implemented in fusion, §IX.3)*
- **REQ-D3-05 (MUST)** `stage: S0` Change detection emits three classes (identical, cosmetic, material), and embedding cascades key on *material* only; claim cascades key on the exact claim projection, and F2's block gate decides model work. *Acceptance:* embedded docs ÷ refreshes ≤ `change_fraction` + 0.05 (REQ-B2-08). *(source: `23_D3`; text as amended by ADR-031 item 1, after ADR-009 item 4)*
- **REQ-D3-07 (MUST)** `stage: S0` Clusters are anchored on their canonical: a member joins only after verifying against the canonical, and transitive merges are not performed. *Acceptance:* a chaining fixture (A~B, B~C, A≁C) yields two clusters. *(source: `23_D3`; ADR-008)*
- **REQ-D3-09 (MUST)** `stage: S0` The canonical is elected only among eligible, unsuppressed members, deterministically, with an incumbency margin (INV-D3-a, INV-4). *Acceptance:* a property test that never elects a suppressed member; flapping fixtures bounded by the margin. *(source: `23_D3`; INV-D3-a = INV-47; ADR-008)*
- **REQ-D3-10 (MUST)** `stage: S0` Same-host variants are never indexed separately; cross-domain members above the trust threshold are indexed as secondaries with the canonical's vector. *Acceptance:* the manifest checker counts secondaries ≤ the plan's `secondary_share` + 1%. *(source: `23_D3`; ADR-008)*
- **REQ-X2-57 (MUST)** `stage: S4` — the version interval comes from I5's `code_facets` (CT-278), and I5 is S4 by the owner rule. D3 never clusters two documents whose version intervals are disjoint at confidence ≥ medium. *Acceptance:* a versioned-docs fixture keeps both pages. *(source: `59_X2`; ADR-039 item 4)*
- **REQ-D3-12 (MUST)** `stage: S0` Soft-404 verdicts combine at least the probe-similarity, sink-redirect and error-pattern signals, and eviction follows the §7.5 [§V.3.7.3] table with confirmations. *Acceptance:* a labelled soft-404 fixture set; a single 404 never evicts. *(source: `23_D3`)*
- **REQ-D3-13 (MUST)** `stage: S0` Challenge and interstitial responses are classified as fetch failures and never create a new indexed version or an eviction. *Acceptance:* the FD-5 [§V.3.9] drill. *(source: `23_D3`)*
- **REQ-D3-15 (MUST)** `stage: S0` D3 builds the host-level link graph and publishes `HostQuality` (trust, distrust, spam, mirror, yield) daily. *Acceptance:* a run completes within its slot and K2 exports the score distribution per run. *(source: `23_D3`; CT-124; ADR-012 item 1)*
- **REQ-D3-16 (SHOULD)** `stage: S4` — `23_D3` §11 places mirror detection at C1. Mirror hosts are detected from cluster co-membership, and C1/C2 receive the primary/mirror relation. *Acceptance:* a mirror fixture pair is detected within one daily run. *(source: `23_D3`)*
  - *Label note (O4-consistency-4):* "at C1" is scope tier C1. "C1/C2 receive" names the acquisition rows C1 (discovery, §IV.1) and C2 (scheduling, §IV.2).
- **REQ-D3-17 (MUST)** `stage: S0` Quality models are off-the-shelf (HD-9), are used as features, and are calibrated per language and page type; only scalars are fitted. *Acceptance:* the registry (CT-D3-07) lists model ids and fitted scalars only; admission composition by language stays within gates. *(source: `23_D3`; CT-D3-07 = CT-128; ADR-060)*
- **REQ-D3-18 (MUST)** `stage: S4` — SC-022 tiers `moderation` filtering at C1; the labels themselves exist from S0-G. Filterable safety classes are labels in the filter view; `moderation: true` excludes labelled and `unknown` docs; `moderation` defaults to false. *Acceptance:* contract tests on `lite` and `auto`. *(source: `23_D3`; CT-126)*
- **REQ-D3-19 (MUST)** `stage: S0` Never-serve classes are submitted as `policy` suppressions (CT-D3-06) and never handled by a D3-local filter. *Acceptance:* the deny set contains every never-serve verdict within RM1. *(source: `23_D3`; CT-D3-06 = CT-127)*
- **REQ-D3-21 (SHOULD)** `stage: S0` Utility is exposure-corrected and blended with K1 counterfactual replays, and an exploration floor (PROPOSED 2%) is reserved in promotion budgets. *Acceptance:* a T2-exposure slice shows non-zero promotions per day. *(source: `23_D3`)*
- **REQ-D3-23 (MUST)** `stage: S0` D3 publishes cluster membership and origin to F4, `y_d`, soft-404 rate and alias-rule evidence to C1, and tier, value and duplicate role to C2, idempotent on `(key, verdict_gen)`. *Acceptance:* feed contract tests; duplicate delivery is a no-op. *(source: `23_D3`; ADR-012 item 1)*
  - *Label note (O4-consistency-4):* "C1" and "C2" here are the acquisition rows C1 (discovery, §IV.1) and C2 (scheduling, §IV.2), not scope tiers.
- **REQ-A5-09 (SHOULD)** `stage: spec` — its hook checks the design (each decision has a metric and a lineage hook), not the system; the system obligations are REQ-D3-01 (one `SelectionVerdict` with reasons per version, S0), REQ-D2-06 (date lineage, S0) and REQ-C2-11 (fetch lineage, S0) (O4-separation-4). D2/D3/C2 frame index admission, link following, dedup, staleness and "never should have picked up" as decisions with a stated downstream metric. Each result must be traceable to the page-level prediction that caused it. *Acceptance:* each decision has a metric and a lineage hook (HD-9 respected). *(source: Exa's public job postings, S-001, dated by `publishedAt`, retrieved 2026-11-29; stage: D3's decision log is S0-G)*
- **REQ-L1-14** — removed (omitted from the public edition)

**Non-functional.**

- **REQ-D3-02 (MUST)** `stage: S0` No selection decision deletes or mutates an observation, payload or derived content; every verdict is recomputable from committed inputs (INV-D3-b). *Acceptance:* a replay test recomputes a cut's verdicts byte-identically. *(source: `23_D3`; INV-D3-b = INV-48)*
  - *Traces to:* §V.3.7.2 · drills D3-FD-1, D3-FD-6 · metric `verdict_replay_diff` (§V.3.11).
- **REQ-D3-03 (MUST)** `stage: S0` Byte-identical refreshes reuse the previous verdict and run no D3 work. *Acceptance:* D3 work rate ≤ non-identical fetch rate + 1%. *(source: `23_D3`; ADR-009 item 1)*
  - *Traces to:* §V.3.7.1 · drill D3-FD-10 · metric `d3_work_rate` vs `H:stage_parse_per_s`.
- **REQ-D3-06 (MUST)** `stage: S8 (simulation at S0)` — the acceptance is a design-point load test on NVMe tables with two replicas; S0-G ships the 20-table structure in RAM, and its per-query check bound runs at S0 on synthetic fingerprints. The near-dup index supports k = 3 at 10¹¹ fingerprints with ≤ 1,000 fingerprint checks per query (20 permuted tables or equivalent). *Acceptance:* a load test at ≥ 5.7×10⁴ queries/s at the design point. *(source: `23_D3`; ADR-012 item 5)*
  - *Sized by ADR-012 item 5:* 20 NVMe-resident sorted tables with an in-RAM block index plus the exact index, map and 128 B sketches, `H:dup_state_replicas` = 2.
  - *Traces to:* §V.3.7.1 · drill D3-FD-10 · metrics `nd_checks_per_query`, `nd_lookup_ms` p99.
  - *Sized by worksheet v4 (`70_X10` D5; ADR-078 item 11):* the acceptance rate is `H:near_dup_lookups_peak` (56,961 lookups/s, one lookup per new or materially changed doc; mean `H:near_dup_lookups_per_s` 43,816/s), which probes `H:near_dup_probes_peak` (1.14×10⁶/s), `H:near_dup_iops_share` (29.2%) of one storage-dense node's read IOPS before replication; inserts are `H:near_dup_table_inserts_per_s` (4.13×10⁵ entries/s). How the 20 tables and `dup_index` shard across nodes is this REQ's S8 ticket.
- **REQ-D3-08 (MUST)** `stage: S0` Cluster growth is capped per host per day, and exceeding the cap freezes merges and alarms. *Acceptance:* the FD-1 [§V.3.9] drill. *(source: `23_D3`)*
  - *Traces to:* §V.3.7.1 · drill D3-FD-1 · metric `cluster_growth{host}`.
- **REQ-D3-14 (MUST)** `stage: S0` A host circuit breaker pauses evictions when > 5% (PROPOSED) of a host's served docs turn soft-404/4xx within 24 h. *Acceptance:* a synthetic host wave. *(source: `23_D3`)*
  - *Traces to:* §V.3.7.3 · drill D3-FD-5 · metric `breaker_open{host}`.
- **REQ-D3-20 (MUST)** `stage: S0` A daily `TierPlan` sets quantile cut-offs; streaming verdicts apply hysteresis, move budgets and probation; per-release tier counts and bytes stay within ± 1% (INV-D3-c, INV-17, REQ-B2-04). *Acceptance:* the manifest checker on every release; the plan diff gate. *(source: `23_D3`; INV-D3-c = INV-49; CT-125)*
  - *Traces to:* §V.3.7.4 · drill D3-FD-6 · metric `tier_quota_error` per release.
- **REQ-D3-22 (MUST)** `stage: S0` Admission is GPU-budget-aware: θ_served rises when the embedding queue exceeds its budget. *Acceptance:* an embed-backlog drill shows no unbounded queue. *(source: `23_D3`)*
  - *Traces to:* §V.3.7.4 · drill D3-FD-11 (the embed-backlog drill, registered in CT-360; `70_X10` D7; ADR-078 item 6) · metric embedding queue age vs budget.
- **REQ-D3-24 (MUST)** `stage: S0` The per-doc path is measured at v0 and stays ≤ 2 ms CPU/doc and ≤ 10 s p50 from the D1 commit. *Acceptance:* a K2 histogram; a `bud_l1_select` check. *(source: `23_D3`; ADR-010)*
  - *Traces to:* §V.3.7.1 · drill D3-FD-10 · metric the `select` hop of lane L1i.
- **REQ-D3-25 (MUST)** `stage: S0` Every selection-policy change passes a counterfactual replay gate on a frozen cut and demand-seeded eval tasks, reported per slice (D14 [§V.3.11]). *Acceptance:* the registry refuses activation without a passing report id. *(source: `23_D3`; ADR-065 class M)*
  - *Traces to:* §V.3.7.4 · drill D3-FD-8 · metric per-slice replay deltas.

REQ-D3-26 (the manifest's `selection` field) is defined in §VIII.5, its implementing component.

### §V.3.3 Back-of-envelope

| Quantity | Value · unit · population | Kind | Decision it drives | Line · scenario |
|---|---|---|---|---|
| Served set by tier | T0 2.00×10⁹ · T1 8.00×10⁹ · T2 9.00×10¹⁰ docs (v0: 10⁵ · 4×10⁵ · 4.5×10⁶) | hypothetical (Q-23) | one tier per doc; quantile cut-offs | `H:served_t0`, `H:served_t1`, `H:served_t2` · design point, v0 |
| Admissions | 5.00×10⁸ docs/day (= evictions at steady state) | derived | selection is a verdict system with a daily plan | `H:new_admits_per_day` · design point |
| Refresh change classes | material 1.29×10⁹ · cosmetic 2.31×10⁹ · byte-identical 1.54×10⁹ refreshes/day | derived | three classes; only material re-embeds | `H:changed_per_day`, `H:cosmetic_refresh_per_day`, `H:pointer_refresh_per_day` · design point |
| Simhash tables | 20 tables; 16.0 TB of tables | E5 | prefix ≈ log₂ N needs 6-choose-3 tables | `H:simhash_tables`, `H:simhash_bytes_total` · design point |
| Near-dup state | 40.8 TB per copy × 2 replicas (v0: 2.04 GB) | derived | NVMe-resident, rebuildable; fail open on loss | `H:near_dup_state_bytes`, `H:dup_state_replicas` · design point, v0 |
| Selection CPU | 2 ms/doc mean | hypothetical (unmeasured) | REQ-D3-24 measures it at v0 | `H:select_cpu_ms` · all |
| Select allocation | 10 s p50 from the D1 commit (lane L1i) | hypothetical | select before embed fits the slack | `H:bud_l1_select` · all |
| Embedded docs | 20,668 docs/s | derived | admission gates embedding; GPU-aware θ_served | `H:stage_embed_docs_per_s` · design point |
| Selection step-3 GPU band | 9.90×10⁻⁵ GPU-s/doc averaged over parsed docs | hypothetical | GPU classifier only on the uncertain band, at C1 | `H:d3_select_gpu_s_per_doc` · all |

The near-dup lookup rate in REQ-D3-06 is now worksheet lines (`70_X10` D5; ADR-078 item 11): `H:near_dup_lookups_per_s` 43,816/s mean and `H:near_dup_lookups_peak` 56,961/s at peak (one lookup per new or materially changed doc, `23_D3` N-4's method); each probes the 20 tables, so `H:near_dup_probes_peak` is 1.14×10⁶ probes/s, `H:near_dup_iops_share` = 29.2% of one storage-dense node's read IOPS (`H:dense_node_iops`) before the two replicas split the load. Inserts are `H:near_dup_table_inserts_per_s` = 4.13×10⁵ entries/s, batched into the sorted tables. K2 alarms when measured probes exceed 1.2× `H:near_dup_probes_peak`.

### §V.3.4 Interfaces / API

**Core entities.**
- `SelectionVerdict` (CT-122): eligibility and reasons, cluster role, value components, tier target, plan and policy ids, `verdict_gen`.
- `DupCluster` + change feed (CT-123): generation-scoped cluster ids, canonical, members with roles, `canonical_changed{old, new}`.
- `HostQuality` (CT-124) and `TierPlan` (CT-125).
- `SafetyLabels` (CT-126) and the policy-suppression request (CT-127).

The REQ texts keep `23_D3`'s note-local ids: CT-D3-01…07 are CT-122…128 in the order verdict, cluster, host quality, tier plan, safety labels, policy suppression, registry (§III.15).

| CT | Direction | What D3 does with it |
|---|---|---|
| CT-109 `ContentDocument` | consumed | quality vector, IR projections, layout type, materialisation, outlinks |
| CT-116 `DocMetadata`, CT-118 `HostProfile` | consumed | language, `t_pub`, category, `rel_canonical` as features (ADR-012 item 2) |
| CT-074 `ObservationCommitted` | consumed | status, redirect chain, `dedup_of`; byte-identical → reuse verdict |
| C1 alias edges and host record | consumed | alias evidence, `wildcard_200`, referring-domain sketch (§IV.1) |
| CT-018 / CT-088 demand aggregates | consumed | exposure-corrected utility (§IX.2 owns emission) |
| CT-122 `SelectionVerdict` | produced → G5 (§VIII.5), C2, H3, K1, K2, E2 | per-row diff in `verdict_gen` order (ADR-010) |
| CT-123 `DupCluster` | produced → G5, H3 (§IX.3), F4 (§VII.4), C2, C1, K1 | copy groups; F4 treats a cluster as one independent source |
| CT-124 `HostQuality` | produced → C1, C2, C3, F4, H4, K2 | one owner per field; C1 joins it by `host_key` (ADR-012 item 1) |
| CT-125 `TierPlan` | produced → G5, C2, K4, K1 | forward-only, fenced (INV-12) |
| CT-126 `SafetyLabels` | produced → filter view (§VIII.4), H2 | `unknown` is a distinct state |
| CT-127 policy suppression | produced → removal service CT-071 (§XII.3), K3 | idempotent on `(scope, basis, request_id)` |
| CT-128 selection registry | produced → control plane, K1, E2 | models, scalars, exemplar sets, seed lists, eval report id |
| CT-066 manifest | read by G5 | `selection{policy_version, plan_id}` is §VIII.5's field (REQ-D3-26) |
| CT-016 model gateway | consumed (selection step-3 band) | charged to the `selection` crawl class (INV-6) |

**Idempotency.** Feeds are idempotent on `(key, verdict_gen)` (REQ-D3-23). **Versioning.** `policy_version` (definition), `plan_id` (daily plan), `features_version`, cluster generation.

### §V.3.5 Data model

- **`selection_features`** (derived column per document version; immutable): `proj_hash128` (D1's main IR projection hash), `simhash64` (over the main-text IR projection after NFKC normalisation and case folding, with D1's tokenizer: word unigrams minus a pinned per-language stop-list plus all bigrams, each weighted 1 + ln tf with no idf, hashed to 64 bits with a fixed seed; the definition is `features@v` in CT-D3-07, REQ-X10-07, `70_X10` D5. No idf, because idf would tie every fingerprint to corpus statistics and break INV-2's replayability), a 32×32 MinHash over word 5-shingles, content and rule features, model scores with their CT-016 ids, and status (final HTTP, redirect sink, challenge match, soft-404 verdict and reasons). A byte-identical refresh points at the previous row.
- **`dup_index`** (KV on NVMe; a cache, rebuildable from features): exact index `proj_hash128 → [doc_key]`; 20 sorted permuted tables, NVMe-resident, with an in-RAM block index of ≈ 32 GB at the design point (`23_D3` N-7); fingerprint map; sketches (128 B each). It holds served and recently admitted docs only. How the 20 tables and the `dup_index` are sharded across nodes at the design point is owned by REQ-D3-06's S8 ticket (O5-crawl-17; `70_X10` D5). The lookup, probe and insert rates are worksheet lines (§V.3.3).
- **`dup_cluster`** (KV + table export): `cluster_id@gen`, canonical, members `{doc_key, role, similarity, origin, host_key}`, election reason and margin.
- **`selection_verdict`** (KV doc scalar, versioned export into the cut), a deterministic fold over `verdict_gen` that depends on the previous verdict only through hysteresis state (INV-13).
- **`host_quality`** (feature store), **`host_graph`** (derived table of host edges), **`tier_plan`** (registry), **`decision_log`** (append-only verdict inputs and reasons: the lineage REQ-A5-09 asks for).
- **Partitioning and retention.** Document-keyed records partition with the document table (§VI.2); host records by `host_key`. Evicted documents stay tracked and in history; nothing is deleted by a verdict (INV-48). Purges follow §VI.5.

### §V.3.6 High-level design

**Data flow (PROPOSED; `23_D3` §6).**
- *Write (per document version, ≤ 10 s p50 from the D1 commit):*
  1. Features: fingerprints, rule features, released CPU quality scores, status.
  2. Soft-404 and challenge check; a challenge is a fetch failure (no new version, no eviction).
  3. Dedup: exact index, then the 20 tables in sorted batches; check candidates against the **cluster's canonical** with the sketch (exact shingle comparison in the ambiguity band); join or found a cluster.
  4. Eligibility gates with reasons (status, soft-404, materialisation, never-serve class, spam threshold, alias of a servable URL).
  5. Value score V.
  6. Tier target from the current `TierPlan` with hysteresis, probation and move budget; commit the verdict and outbox; submit never-serve classes as policy suppressions.
- *Release:* the G5 cut `V_n` reads verdicts and applies admits, evictions and tier moves in one manifest (INV-17; §VIII.5).
- *Post-embedding (minutes):* exemplar-centroid scores and the selection step-3 GPU band on G2 vectors can demote or evict a wrong admission: `verdict_gen + 1`.
- *Batch (daily unless stated):* host graph → trust and distrust; mirror detection; utility roll-up; `TierPlan`; weekly deterministic re-cluster; the counterfactual replay gate for any policy change.
- *Read:* fusion collapses by `cluster_id` after hard filters (REQ-D3-11; §IX.3).

```
content_doc ─┐                 per-doc path (≈ 70.6k docs/s, ≤ 10 s p50)
status ──────┼─▶ [features] ─▶ [soft-404/challenge] ─▶ [exact + 20-table lookup ─▶ check vs canonical ─▶ cluster]
alias edges ─┤   ─▶ [eligibility] ─▶ [value V] ─▶ [tier target: TierPlan + hysteresis] ─▶ verdict (outbox)
host records ┘                                                       └─▶ policy suppression ─▶ removal service
G5 cut V_n ◀── verdicts: admit / evict / move in one manifest (INV-17)
post-embed: exemplar kNN + step-3 band ─▶ verdict_gen+1     daily: host graph, mirrors, TierPlan, weekly re-cluster
```

```mermaid
flowchart TD
  IN[content_doc, status, alias edges, host records] --> F[features]
  F --> S4[soft-404 and challenge check]
  S4 --> DD[exact and near-dup lookup]
  DD --> CL[check against canonical, assign star cluster]
  CL --> EL[eligibility gates]
  EL --> V[value score V]
  V --> T[tier target from TierPlan]
  T --> VD[SelectionVerdict CT-122]
  EL --> PS[policy suppression CT-127]
  VD --> G5[G5 cut: one manifest]
  VD --> FB[feeds to C1, C2, F4]
  PE[post-embedding refinement] --> VD
  B[daily host graph and TierPlan] --> T
```

### §V.3.7 Deep dives

#### §V.3.7.1 Four dedup decisions and the near-duplicate index

*Discharges* REQ-D3-03, REQ-D3-06, REQ-D3-08 and REQ-D3-24, with the four decisions (URL-seen, exact content, near-dup cluster, per-URL change detection) kept separate, versioned verdicts and per-member removal (INV-48). *Invariants:* INV-2 (fingerprints are derived artifacts), INV-1, INV-24.

Byte equality, text equality, near-equality and "changed since last time" are different questions with different error costs:
1. **URL-seen** is C1's (§IV.1).
2. **Exact content across URLs** uses D1's 128-bit main IR-projection hash: a mirror with different chrome but the same article is caught at zero false-positive cost.
3. **Near-duplicate clusters** use a 64-bit Simhash over the main IR projection (recall-oriented) for candidates and a MinHash sketch for resemblance and **containment**, which catches an article reprinted inside a page with comments.
4. **Per-URL change detection** uses `ChangeClass@v` (§V.1.7.2): identical, cosmetic (Hamming ≤ 3), material.

**Index sizing.** For f = 64 and k = 3, permuted sorted tables need a probed prefix of ≈ log₂ N (≈ 36.5 at 10¹¹) to keep matches per probe small. Splitting the bits into 6 blocks guarantees that ≤ 3 differing bits leave 3 blocks intact, so the C(6,3) = 20 block-triples cover every k = 3 neighbour. Four tables would check ≈ 6×10⁶ fingerprints per query; twenty check ≈ 470 (`23_D3` §7.2). Lookups are batched per table in sorted order. Candidates within Hamming 3 pass at resemblance ≥ 0.80, or containment ≥ 0.90 with the shorter doc ≥ 30% of the longer; estimates within ±0.1 of a threshold get an exact shingle comparison (a metered minority path). **Clusters are stars** around the canonical, so chaining is impossible; online assignment is reconciled by a weekly deterministic re-cluster with total-order tie-breaks; growth is capped per host per day (PROPOSED 10⁴) and a breach freezes merges. **Chose** 20 NVMe tables; **switch when** the K1 near-dup slice shows Simhash recall loss on heavily templated hosts, then add MinHash-LSH banding for those host classes only. While the index rebuilds, dedup fails open with `provisional` clusters inside the admission budget.

#### §V.3.7.2 Collapse, not drop: election, secondaries and filter-before-collapse

*Discharges* REQ-D3-02. *Invariants:* INV-47 (last servable copy), INV-50 (filter before collapse), INV-48 (reversible selection), INV-4, INV-20.

- **Election among eligible, unsuppressed members**, by ranked signals: the declared target when in the cluster (redirect target, then `rel_canonical` target, then sitemap inclusion; hints, never rules); host trust; originality (the earliest of `t_pub` and first `t_fetch`, each clock named); completeness; HTTPS; shorter normalised URL; lowest `doc_key`. An incumbent is displaced only by a margin (a higher rank class, or ≥ 2 positions within the class), because the canonical's URL is the Search `id` and Monitor seen-sets key on `doc_key` (§III.4; REQ-X1a-04, §XIII.1). Re-election never promotes a suppressed member; the deny set already hides a suppressed canonical at read time.
- **What the index holds.** Same-host variants are aliases, never indexed. Cross-domain members on hosts above a trust threshold are **secondaries** at T2-class cost with the canonical's vector (no GPU) and their own lexical postings. Other members (scrapers, low-trust copies) are recorded only.
- **Why keep secondaries.** Syndicated copies differ exactly on domain and date. An index holding only the canonical silently fails a query restricted to the syndicator's domain: an INV-20 violation, not a recall loss. So fusion collapses by `cluster_id` *after* hard filters, keeps the highest fused score (the canonical on ties) and over-fetches k + δ (§IX.3). `compat` returns cross-host syndicated copies as separate results (Q-44(a); ADR-076 item 1; CF-246 resolved), after their representative, with no per-key cap (Q-46(a); ADR-080 item 1). Collapse still runs after the hard filters and before rank assignment. In `compat` the key's other eligible members are emitted after the rerank as separate results (every eligible member seen); `extended` keeps one result per key with `alternates[]` (§IX.3.7 DD-3).
- **Version intervals split clusters.** For versioned documentation, two near-identical pages whose `code_facets` version intervals are disjoint at confidence ≥ medium never share a cluster (REQ-X2-57; ADR-039 item 4); intersecting intervals collapse normally.
- **Reversibility.** Verdicts are derived columns with plan and policy ids. Rolling back a bad policy pins the previous `policy_version`, recomputes from `selection_features` and publishes forward.

**Chose** collapse with indexed secondaries; **switch when** the measured secondary share exceeds the plan's `secondary_share` and consumes the T2 quota, then raise the trust threshold. **Deliberately not:** dropping non-canonicals (breaks hard filters and attribution, irreversible) or indexing every member (copies are ≈ 44% of tokens in a base-filtered open crawl, `23_D3` N-17).

#### §V.3.7.3 Soft-404s, challenges and the host breaker

*Discharges* REQ-D3-14. *Invariants:* INV-8 (a blocked fetch is never content), INV-48 (an eviction is a reversible verdict).

A soft-404 verdict is `yes` when any strong signal holds: resemblance ≥ 0.9 to the host's random-path probe response; a redirect to a sink (the host root, or a target shared by ≥ 50 sources); an error pattern in the title or headings with `main_chars` < 500; an empty materialisation on a host with `wildcard_200`. Weaker combinations give `suspected`. **Eviction table** (PROPOSED):

| Condition | Action |
|---|---|
| 410 | evict at the next cut |
| 404 or other 4xx except 429 | evict after 2 confirmations ≥ 24 h apart |
| soft-404 `yes` | evict after 2 confirmations, or 1 plus host `wildcard_200` |
| 5xx, timeouts | keep; evict if persistent ≥ 30 days and ≥ 3 fetch attempts |
| robots-disallowed (no refresh possible) | keep until the last successful fetch is > 90 days old |
| challenge, interstitial, consent wall | **never evict**: a fetch failure, sent to C4/C5 |

**Host circuit breaker.** If more than 5% of a host's served docs turn soft-404 or 4xx within 24 h, evictions for that host pause, K2 alarms, and C5 re-fetches a sample under the rendered profile; the breaker lifts after good fetches. **Chose** multi-signal verdicts with confirmations and a breaker; **switch when** the labelled soft-404 slice shows the confirmation delay keeps dead pages served beyond the freshness target, then shorten confirmations for hosts with high measured soft-404 precision.

#### §V.3.7.4 Value score, tier planner and GPU-aware admission

*Discharges* REQ-D3-20, REQ-D3-22 and REQ-D3-25. *Invariants:* INV-17 (tier exclusivity), INV-49 (quota adherence ± 1%), INV-6, INV-12.

- **Value** (PROPOSED, scalar weights): `V = w_u·log(1+Û) + w_p·prior + w_q·Q + w_a·A − penalties`. `Û` counts top-k impressions per exposure, only from executions that searched the doc's tier, smoothed over 28 days, and blended with K1's counterfactual "would retrieve" counts from demand-seeded replays that search every tier. `prior` covers host value, page type, demand-gap topic match, referring-domain breadth and news hints. `Q` is the quality composite (selection steps: rules at step 0, released CPU classifiers at step 1, exemplar centroids at step 2, and the step-3 GPU band on the uncertain ≤ 10%; step numbers are not build stages), calibrated per language and page type by quantile normalisation. `A` is host trust from the host graph (trust propagation from a reviewed seed list, distrust propagation, link-farm density).
- **Planner** (daily, on a cut): rank by V; set θ_T0, θ_T1 and θ_served at the quota quantiles (2% / 8% / 90%); fix hysteresis h so expected moves stay within budget (≤ 1% of each tier per day).
- **Streaming verdicts** promote at `V ≥ θ + h` and demote at `V < θ − h`; admit at `V_prior ≥ θ_served + h` and evict the lowest-V T2 docs to hold the quota; new docs take their prior's tier on **probation** and are re-tiered after 7 days of exposure; an **exploration floor** (2% of the promotion budget) goes to low-exposure docs; when the embedding queue exceeds its budget, θ_served rises temporarily, so admission never outruns the write pool.
- **Proof before activation.** A policy change is gated by counterfactual replay on a frozen cut plus demand-seeded eval tasks, reported per slice.

**Chose** a quantile plan with hysteresis and exploration; **switch when** byte budgets bind before counts do, then move to knapsack tiering on bytes (C2). **Deliberately not** an LLM judge per page: ≈ 2.4×10¹² prompt tokens a day, about the embedding fleet's cost, for an uncalibrated signal.

### §V.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| **Fingerprint per purpose (exact hash · Simhash · MinHash) on the main IR projection (chosen)** | each question gets its own error cost | — | ADR-009 |
| One full-page fingerprint | chrome differences defeat exact matching | — | — |
| **20 permuted tables (chosen)** | ≈ 470 checks per query at 10¹¹ | templated-host recall loss | ADR-012 |
| 4 tables | ≈ 6×10⁶ checks per query | never at the design point | ADR-012 |
| 35 tables | ≈ 34 checks per query at more storage | table storage is cheaper than probe CPU | ADR-012 |
| MinHash-LSH banding everywhere | more storage; recall gain only on templated hosts | the K1 near-dup slice shows Simhash loss | — |
| Transitive (union-find) clustering | chaining, order-dependent root, lost last copy | never for serving | ADR-008 |
| **Star clusters + eligible-only election (chosen)** | bounded diameter; INV-47 | — | ADR-008 |
| Drop non-canonical copies | breaks hard filters and attribution; irreversible | never | ADR-008 |
| Semantic (embedding) dedup for serving | merges different outlets covering one event | — (candidate generation research only, C2) | — |
| Trained quality classifier | excluded (HD-9) | never | ADR-060 |
| Released classifiers as features, calibrated per slice (chosen) | off-the-shelf; per-language calibration | — | ADR-060 |
| Usage-only tiering | rich-get-richer loop | — (exposure correction + replay + exploration) | — |
| Never-serve as a D3-local filter | a second removal mechanism | never (policy suppressions) | — |

### §V.3.9 Failure modes & drills

| Drill | Fault | Detection (§V.3.11) | Recovery | INV kept |
|---|---|---|---|---|
| D3-FD-1 | an extractor release strips main content on one CMS; its pages hash alike | `cluster_growth{host}` cap trips; cluster-size alarm; per-host unique-content yield drop | freeze merges for the host; pin the previous D1 generation; recompute verdicts from features; republish | INV-1, INV-2, INV-47 |
| D3-FD-2 | two members' signals oscillate | `canonical_changed` rate per cluster | incumbency margin; damp election to the weekly batch for that cluster | INV-12 |
| D3-FD-3 | 10⁶ scraped copies of top articles appear on new domains | clusters with many young low-trust members | never canonical or secondary; raise spam score; C1 budgets fall via `y_d` | INV-47 |
| D3-FD-4 | a link farm inflates a host's authority | reciprocal-density and young-host in-link alarms | distrust propagation; cap trust gain per day | INV-48 |
| D3-FD-5 | a bot-challenge wave: 10⁷ URLs return a 200 challenge page | challenge-fingerprint matches; `breaker_open{host}` | classify as fetch failures; keep indexed observations; re-fetch rendered samples | INV-8, INV-48 |
| D3-FD-6 | the planner writes θ_T0 too low | plan diff gate (> 1% of T0 would move); move-budget saturation | reject the plan; keep the previous `plan_id`; fix and replay | INV-17, INV-49 |
| D3-FD-7 | the utility feed stalls for 6 h | feed watermark lag | hold `Û` at its last value; no utility-driven evictions while stale | INV-8 |
| D3-FD-8 | a classifier update shifts scores | admission composition by language and page type | shadow run, slice gate, quantile recalibration before activation | INV-2 |
| D3-FD-9 | the canonical of a syndicated cluster is suppressed | deny set hides it at once; re-election at the next cut | an indexed secondary surfaces; re-elect among unsuppressed members | INV-4, INV-47 |
| D3-FD-10 | the near-dup index loses a replica set | KV health; `nd_lookup_ms` | fail open with `provisional` clusters inside the admission budget; rebuild from features; reconcile | INV-48 |
| D3-FD-11 | the embedding queue backs up after a pool outage (the embed-backlog drill of REQ-D3-22; registered in CT-360, monthly in staging; `70_X10` D7; ADR-078 item 6) | embedding queue age vs budget | θ_served rises; admission slows; queue stays bounded | INV-6 |

D3-FD-5 is the drill to lead with: self-inflicted, it looks like a content signal, and the fix is a policy, not a model (`Y4` §7).

### §V.3.10 Evolution

- **v0 (S0, 5×10⁶ docs, one host).** Exact + Simhash in RAM (20 tables, `H:near_dup_state_bytes` = 2.04 GB at v0); step-0 rules only; bootstrap host ranks as authority; static quantile tiers from priors; a daily batch.
- **Design point (C0).** The streaming per-doc path; NVMe dup index; star clusters; secondaries and collapse; the soft-404 policy and breaker; host graph and trust propagation; utility aggregates; the planner with hysteresis; the replay gate.
- **C1 / C2.** The selection step-3 GPU band, mirror detection, learned-alias evidence to row C1 (§IV.1), `moderation` filtering live and `alternates[]` in `extended` at C1; LSH banding for templated host classes, knapsack tiering if byte budgets bind, and semantic-dup research (candidate generation only) at C2.
- **100×.** Near-dup for refreshes becomes sorted batch joins over table shards instead of online probes. Cluster-not-drop, filter-before-collapse and quantile planning stay.
- **Deliberately not built.** An LLM quality judge per page; semantic dedup for serving; a D3-local removal filter.

### §V.3.11 Observability & evaluation

- **Online metrics.** `d3_work_rate`; `nd_checks_per_query`, `nd_lookup_ms` p99 and the exact-shingle path rate; `cluster_growth{host}` and the cluster-size distribution; `canonical_changed` rate; secondary share; soft-404 rate and `breaker_open{host}`; challenge matches; tier counts and bytes per release (`tier_quota_error`); move-budget use; utility-feed watermark lag; embedding queue age; `HostQuality` score distribution per run; `verdict_replay_diff`.
- **SLIs.** The `select` hop of lane L1i against `H:bud_l1_select` (§III.5, §XII.2); never-serve submissions reach the deny set within lane RM1 (§III.10).
- **The D14 gate.** Every selection-policy change runs a counterfactual replay on a frozen cut plus demand-seeded eval tasks that search every tier, reported per slice (language, page type, tier, value band). A decision log per verdict makes "why was this page served, evicted or demoted?" answerable (REQ-A5-09).
- **K1 gate class.** M for a selection policy (ADR-065 item 4: a CT-345 record of class M and CT-354 verdicts for the data it produced); P for thresholds and weights (ADR-060 C-policy); D for each release's manifest checker (tier counts, secondary share). Human diff labels apply when a release changes a model in selection (ADR-065 item 2).

### §V.3.12 Acceptance criteria, build stage & hardening hooks

Work package S0-G except where the stage says otherwise. No hook names a CT-X4-3 fixture id yet (REQ-X4-23).

| REQ | Stage | Acceptance (checkable outcome) | Kind | Test layer |
|---|---|---|---|---|
| REQ-D3-01 | S0 | per-cut coverage audit → verdict rows = document versions at `V_n` | deterministic | L4 |
| REQ-D3-02 | S0 | replay of a cut → byte-identical verdicts | deterministic | L3 |
| REQ-D3-03 | S0 | identical-refresh stream → D3 work rate ≤ non-identical fetch rate + 1% | deterministic | L4 |
| REQ-D3-04 | S0 | mirror, reprint-with-comments and ad-variant fixtures → correct exact/near decisions | deterministic | L1 |
| REQ-D3-05 | S0 | refresh replay → embedded ÷ refreshes ≤ `change_fraction` + 0.05 | deterministic | L4 |
| REQ-D3-06 | S8 | design-point load test → ≥ 5.7×10⁴ queries/s with ≤ 1,000 checks per query (S0: synthetic-fingerprint check bound) | deterministic | L7 (L1 at S0) |
| REQ-D3-07 | S0 | chaining fixture A~B, B~C, A≁C → two clusters | deterministic | L1 |
| REQ-D3-08 | S0 | D3-FD-1 drill → merges frozen and alarm raised | deterministic | L3 |
| REQ-D3-09 | S0 | election property test → never a suppressed member; flapping fixtures bounded by the margin | deterministic | L1 |
| REQ-D3-10 | S0 | manifest checker → secondaries ≤ `secondary_share` + 1% | deterministic | L4 |
| REQ-D3-11 | S0 | `includeDomains` query on a syndicator → the syndicator's URL returned | deterministic | L5 |
| REQ-D3-12 | S0 | labelled soft-404 fixtures → verdicts per table; a single 404 never evicts | deterministic | L1 |
| REQ-D3-13 | S0 | D3-FD-5 drill → no new indexed version, no eviction | deterministic | L3 |
| REQ-D3-14 | S0 | synthetic host wave > 5% in 24 h → evictions paused | deterministic | L3 |
| REQ-D3-15 | S0 | daily run → completes in its slot; K2 exports the score distribution | deterministic | L4 |
| REQ-D3-16 | S4 | mirror fixture pair → detected within one daily run | deterministic | L4 |
| REQ-D3-17 | S0 | registry audit → model ids and fitted scalars only; admission by language within gates | deterministic + agentic (K1 slice review) | L0, L6 |
| REQ-D3-18 | S4 | contract tests on `lite` and `auto` → labelled and `unknown` excluded under `moderation: true`; default false | deterministic | L2 |
| REQ-D3-19 | S0 | never-serve verdicts → all in the deny set within RM1 | deterministic | L4 |
| REQ-D3-20 | S0 | manifest checker on every release; plan diff gate → within ± 1% | deterministic | L4, L6 |
| REQ-D3-21 | S0 | T2-exposure slice → non-zero promotions per day | agentic (K1 slice) | L6 |
| REQ-D3-22 | S0 | embed-backlog drill D3-FD-11 → queue bounded | deterministic | L3 |
| REQ-D3-23 | S0 | feed contract tests; duplicate delivery → no-op | deterministic | L2 |
| REQ-D3-24 | S0 | v0 K2 histogram → ≤ 2 ms CPU/doc and ≤ 10 s p50; `bud_l1_select` check passes | deterministic | L7 |
| REQ-D3-25 | S0 | policy change without a passing report id → activation refused | deterministic | L0, L6 |
| REQ-X2-57 | S4 | versioned-docs fixture → both pages kept | deterministic | L1 |
| REQ-X10-07 | S0 | determinism test → same IR projection and `features@v` give the same `simhash64` across runs and builds; a definition change bumps `features@v` | deterministic | L1 |
| REQ-A5-09 | spec | decision catalogue → each decision has a metric and a lineage hook into `decision_log` (system obligations: REQ-D3-01, REQ-D2-06, REQ-C2-11) | agentic (O-row review) | L0 |

**Part XIII walk REQs that exercise this section.** REQ-X1a-02 (the `selection → doc_vec` edge and the `select` hop; §XIII.1), REQ-X1a-04 (one `doc_key` with `cluster.canonical_doc_key` as the serving representative; §XIII.1), REQ-X1d-01 (F2's block gate runs whatever D3's change class; §XIII.4) and REQ-X1d-09 (Monitor re-delivery is not keyed on D3's material class; §XIII.4).

**Hardening hook (`61_X4` §5.5, row D1–D3; §XV.3).**
- *Day-one hook:* versioned selection definitions (CT-128), `SelectionVerdict` (CT-122) and tier exclusivity, all in design-point form.
- *Configured off at v0:* streaming selection (v0 runs a daily batch) and host trust propagation (v0 uses bootstrap host ranks).
- *Simulation proof (N ≥ 2):* two concurrent cuts never double-tier a document (INV-17), plus the determinism canary.
- *Cashed in:* S8, S9.

### §V.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-007, event 2026-11-05): two mutually exclusive value-tiered indexes with different serving stacks; gates before serving.
> - **DISCLOSED** (CL-060, event 2026-11-05): a per-page Simhash from the previous crawl decides whether to re-embed.
> - **DOCUMENTED** (CL-394, fetched 2026-11-29): `moderation` defaults to false and is allowed on `lite`.
> - **UNKNOWN** (OQ-027, OQ-003, 2026-11-29): cross-URL dedup mechanism, canonical policy and the tier criterion.
