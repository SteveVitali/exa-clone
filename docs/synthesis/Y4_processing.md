# Y4 — Document processing stream synthesis (L2): extraction, metadata, and what to serve

**Stream:** D (document processing)
**Ledger row:** Y4 (synthesises D1–D3; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T01:34:06Z; inputs read from 2026-11-30T01:32:45Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief, effort xhigh)
**Mode:** living until stream D closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:** medium-high for the mechanism families and the contract obligations, which agree across E2 docs, E4 papers and OSS code in all three notes. Medium for the numbers: they are E5 arithmetic over E4 constants plus small local measurements (33 HTML pages, 6 PDFs, 120 metadata pages), good to about 2× (`21_D1` header; `22_D2` header; `23_D3` header). Low for every Exa internal. Exa discloses the *shape* of processing (a custom parser, Markdown by default, dozens of derived artifacts per page, gates between crawl and serve, value-tiered indexes, Simhash re-embed gating, OCR for publications) and nothing about the algorithms (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`21_D1 F3`, `23_D3 D6`), a capacity id quoted by a note (`` `parse_cpu_ms` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`). The D-stream registers are folded (`docs/research/README.md`), so this file uses **final register ids** and gives the note's provisional id on first use where it helps (CT-109 = `CT-D1-01`). Where this synthesis adds up numbers from several notes, the line says "synthesis arithmetic". Exa facts are as of 2026-11-29 (Q-20). Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1, dated) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:** D1 (content extraction), D2 (metadata & classification), D3 (quality, spam, dedup & corpus selection, value tiers; HD-12).

**Notes read in full:**

| Note | Path | Findings · decisions · REQs | Folded register ids |
|---|---|---|---|
| 21_D1 | `docs/research/21_D1_content-extraction.md` | F1–F20 (F2b) · D1–D12 · REQ-D1-01…24 | CT-109…114; INV-41…43; CL-363…376; CF-070…072; OQ-102…109; RK-067…071; DI-210…217 |
| 22_D2 | `docs/research/22_D2_metadata-and-classification.md` | F1–F20 · D1–D12 · REQ-D2-01…26 | CT-115…121; INV-44…46; CL-377…392; CF-073…075; OQ-110…118; RK-072…076; DI-218…225 |
| 23_D3 | `docs/design/23_D3_quality-dedup-corpus-selection.md` | F1–F15 · D1–D14 · REQ-D3-01…26 | CT-122…128; INV-47…50; CL-393…404; CF-076…078; OQ-119…127; RK-077…082; DI-226…234 |

**Register rows read:** contracts CT-016, CT-018, CT-066, CT-068, CT-071, CT-074, CT-080, CT-082, CT-086, CT-088, CT-109…128; invariants INV-2, 4, 7, 11, 15, 17, 20, 24, 41…50; conflicts CF-059…078; open questions OQ-003, OQ-027, OQ-063, OQ-102…127; risks RK-065…082; design inputs DI-020, DI-051, DI-059, DI-089, DI-210…234; claims CL-060, CL-061, CL-064, CL-065, CL-363…404. **Frame:** `Y2` §4.1 (system shape), §4.3 (hops W4, W5, E1), §6.2 (per-plane numbers), §7 (identities, clocks), §10 (G1 list; Q-38 accepted all).

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger rows D1–D3 still read `open` (`docs/research-ledger.md` lines 115–117), while the research index lists all three as "done (folded)".
- Three provenance cells point at the wrong note decision. INV-47 cites "23_D3 D3", but eligible-only election is `23_D3` D5 (D3 is the near-dup index). DI-227 (20-table Simhash) cites "(D2)", but that is `23_D3` D3. DI-228 (star clusters + election) cites "(D3)", but that is `23_D3` D4/D5.
- `23_D3` was written treating D2 and C2 as absent (OQ-126). `22_D2` and `16_C2` both exist now. §9.3 checks D3's assumptions against them.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem

A crawler produces bytes. An agent-facing search engine has to serve **clean, attributable text with trustworthy metadata, for a small chosen subset of what it crawled**. That breaks into three transformations, each with its own literature:
1. **Extraction:** bytes → structured main content (HTML, rendered DOM, PDF, office).
2. **Metadata:** content → dates, title, author, language, canonical evidence, structured data, category, entity mentions.
3. **Selection:** documents → eligible or not, duplicate or not, how valuable, which tier.

The canonical difficulty is the same in all three. The easy 80% (articles with good markup) is solved, and quality is decided on the long tail (forums, listings, products, docs, undated pages, syndicated copies, error pages). Per-page models are unaffordable at web rates (`21_D1` F3, F6; `22_D2` F11, M-4; `23_D3` §7.7).

### 2.2 Main-content extraction

**Mechanism families, cheapest first** (`21_D1` §7.2, §9.1):

| Family | Example | Quality (WCXB F1, dev / held-out) | Cost per page | Characteristic failure |
|---|---|---|---|---|
| Full visible text | WET, html2text | trafilatura bench F 0.66–0.69 | cheapest | boilerplate and menus everywhere; FineWeb found WET "retained too much boilerplate and menu text" (`21_D1` F14) |
| DOM density scoring | Readability | 0.674 | 80 ms mean (Python port, measured) | single-node: misses multi-section and listing pages (F13) |
| Shallow block features | boilerpipe, jusText | 0.687 / 0.707 | fast | drops short blocks (code, tables, comments); jusText −3.6 pp HumanEval (F16) |
| Rule cascade + fallbacks | Trafilatura | 0.791 / 0.841 | 121 ms mean measured (F11) | code edit similarity 0.131; forums 0.575 |
| Fast native rules | Resiliparse | 0.797 / 0.817 | 7.7 ms mean measured (F11) | 22.8% boilerplate-snippet inclusion |
| Page-type-routed rules | rs-trafilatura | **0.859 / 0.903** (the author's own system) | 44 ms (WCXB run) | router misclassification |
| Small-LM block labelling | MinerU-HTML / Dripper 0.6B | 0.827; MainWebBench 0.818 vs 0.636 | 3.08 pages/s per A100 (F6) | GPU cost; article bias |
| Template distillation | AICC | "equivalent to individual page processing" (authors) | model on ≈ 0.4% of pages (F5) | template drift |
| Generative small LM | ReaderLM-v2 1.5B | 0.741 | 10,410 ms (A100) | can invent text; no span locators |
| Frontier VLM on screenshot + DOM | WebCode's gold | gold quality | ~$6k per million pages class | cost, nondeterminism |

**What the evidence says** (`21_D1` F3, F5, F16; CL-367…369, CL-374):
- Articles are saturated: every top system scores F1 0.871–0.932. No system exceeds 0.80 on forums, 0.72 on collections or 0.68 on products (WCXB, 2,008 pages, seven structural types). Neural extractors are 36–237× slower and do not close the gap (CL-368).
- The structural failure modes are named: comment containers treated as boilerplate, JSON-LD-only product content, multi-section service pages, single-node extraction on listings. For an SPA shell, the correct output is **empty** (F3).
- Template distillation is the scale trick. Cluster pages by subdomain and structure, label one representative with a model, distil retain/prune selectors, and run them on CPU: ≈ 1.2B clusters over 300B pages (F5). PACE reaches the same shape agentically (F15).
- Extractors disagree a lot: 61% of pages kept under a fixed filter are kept by only one of three extractors. Extractor choice moves WikiTQ by up to 10 pp and HumanEval by 3.6 pp (F16). Structure (tables, code) is where downstream quality is lost.
- The converging representation is a **typed intermediate representation**: MinerU's typed content list and Docling's `DoclingDocument` both feed Markdown and lossless JSON exports (F5, F8).
- Benchmarks carry author bias. WCXB's leader is the author's own system, and MainWebBench is MinerU's own set (`21_D1` §7.2; RK-070).

**Determinism prerequisites.** The WHATWG parser defines a tree for *any* byte stream ("error handling for parse errors is well-defined"). It expects nesting-depth limits. Encoding detection has tentative and certain confidence, with a 1,024-byte meta prescan (`21_D1` F4). Header MIME types are hints: Common Crawl's `text/html` is 98.37% by header but 91.86% by detected type (F10).

### 2.3 PDFs and office documents

PDFs are ≈ 1% of web captures (0.95% by header, 0.96% detected, CC-MAIN-2026-47; F10; CL-373). The cost tiers span three orders of magnitude (`21_D1` F7–F9; CL-371, CL-372):
- **Text layer:** ≈ 2.2 ms per page, measured on born-digital arXiv PDFs.
- **Layout + table models** (DocLayNet/TableFormer class): 0.60–2.45 pages/s on a 16-core CPU, with 2–6 s per typical table.
- **VLM OCR** (olmOCR class): ≈ $176 per million pages on an L40S and ≈ 4.2 pages/s per H100, against $6,240 per million for GPT-4o batch. It measured a 12% retry rate. "Document anchoring" feeds text-layer tokens into the prompt as a hallucination control.

Office formats convert into the same IR, as in Jina Reader (via LibreOffice) or Docling (native DOCX/PPTX/XLSX) (F8, F17).

### 2.4 Metadata

- **Dates are semantics plus distrust.**
  - The vocabularies separate "first published" from "last changed" (schema.org `datePublished`; OpenGraph `article:published_time` vs `modified_time`). A `<time>` value without an offset is floating local time (`22_D2` F7).
  - Google "doesn't depend on a single date factor because all factors can be prone to issues". It wants visible and structured dates to match and forbids future dates (F5; CL-381). It uses sitemap `lastmod` only when "consistently and verifiably" accurate (F6; CL-382).
  - The open heuristic benchmark reaches accuracy 0.863–0.903, but only on pages "containing identifiable dates" (F8; CL-383).
  - External "carbon dating" estimated dates for 75.9% of 1,200 URIs and was correct on 32.78% (F9; CL-384).
- **Structured data** is on 51.25% of 2.39×10⁹ Common Crawl pages: JSON-LD on 833.8M, microdata on 574.6M, RDFa on 49.6M. `WebPage`, `WebSite` and `Organization` are among the most common JSON-LD types (`22_D2` F14; CL-387). These are self-assertions.
- **Canonical declarations are hints with validity rules.** Under RFC 6596 the target must be duplicative or a superset, and redirect sources, chains, 4xx targets and page 1 of a series are to be avoided. Google ranks redirects and `rel=canonical` as strong signals and sitemap inclusion as weak, and it ignores canonicals carrying `hreflang`/`lang`/`media`/`type` (`22_D2` F13; `23_D3` F8; CL-400).
- **Language ID** is cheap: tens of microseconds, with 101–1,665 languages covered (GlotLID). FineWeb2 uses per-language thresholds `max{0.3, min{0.9, Med − σ}}`. Google ignores `lang` and `hreflang` for detection (`22_D2` F17; CL-390).
- **Format classification** has an open taxonomy and released models. WebOrganizer has 24 formats, and its 140M classifiers distilled from a 405B labeller reach 91.8% average and 80.5% worst-group agreement. Embedding clusters align with topic (NMI 0.46) far more than with format (0.13) (`22_D2` F16; CL-389).
- **NER costs.** CPU pipelines run ≈ 10k words/s and transformer pipelines ≈ 0.7k words/s on CPU and 3.8k on GPU (`22_D2` F18; CL-391). Aho-Corasick gazetteers cost ≈ 348 B per alias and scan 11–21 MB/s per Python core (F19; CL-392).

### 2.5 Dedup, spam, quality and selection

- **Near-duplicates.**
  - Broder defines resemblance and containment over shingles, both estimable from min-wise samples (`23_D3` F3).
  - Charikar/Manku Simhash: 64 bits suffice at 8B pages for k = 3, answered by permuted sorted tables whose prefixes approach log₂ N (F4; CL-061, CL-395). The k = 3 operating point is P ≈ R ≈ 0.75 (CL-061).
  - MinHash-LSH banding (FineWeb: 112 hashes, 14 × 8) targets ≥ 75% similarity (F6; CL-397).
  - Main-content input makes near-dup detection recall-oriented, and full content makes it precision-oriented (`21_D1` F19).
- **Clustering pitfalls** (training-corpus practice). Datatrove's union-find keeps an order-dependent root with "no quality ranking or source preference". Post-dedup filters "can remove the kept document even when the discarded copies would have passed" (`23_D3` F7; CL-398). FineWeb's global dedup kept data "of worse quality than the 90% of data that was removed" (F6).
- **Duplicate share.** Per-snapshot MinHash dedup took ≈ 36T to 20T tokens (≈ 44% of tokens) in base-filtered Common Crawl (`23_D3` N-17). That figure is for tokens in a training corpus, not for served documents.
- **Serving primitives.** Collapse keeps "the top sorted document per collapse key" among matches (Elasticsearch; F9; CL-404). Google clusters by primary content, picks "the most complete and useful" page, and crawls duplicates less (F8; CL-400).
- **Soft-404s and decay.** Google flags 2xx error-like content as soft 404s, removes indexed 4xx pages (except 429) and eventually drops persistent 5xx (F11; CL-401). Redirect studies find "sink" URIs, and almost half of custom 404s are soft (F12).
- **Spam.**
  - TrustRank propagates trust from a curated seed set (178 seeds over 31M sites, 20 iterations) on "approximate isolation of the good set" (F5; CL-399).
  - Google's spam taxonomy covers cloaking, doorways, expired-domain abuse, hidden text, keyword stuffing, link spam, scaled content, scraping, site-reputation abuse and thin affiliation (F13).
- **Quality classifiers encode a pretraining notion of quality.** FineWeb-Edu scores *educational value* in English (F1 82% at threshold 3; 6,000 H100-h for 15T tokens). DCLM's fastText model separates curated Q&A-like text from Common Crawl (`23_D3` F10; CL-402).
- **Semantic dedup** (SemDeDup) removes 50% of a training set "with minimal performance loss". That is a training objective, not a retrieval one (F14).

### 2.6 Canonical numbers (literature and comparables; not ours)

| Quantity | Value | Population | Source |
|---|---|---|---|
| Article vs structured-type extraction | F1 ≥ 0.87 vs ≤ 0.80 / 0.72 / 0.68 | WCXB forums / collections / products | `21_D1` F3 |
| Small-LM extraction throughput | 3.08 pages/s per A100 | Dripper 0.6B | `21_D1` F6 |
| Template distillation | model inference on ≈ 0.4% of pages | 300B HTML docs, 1.2B clusters | `21_D1` F5 |
| PDF share | ≈ 0.95% | CC captures | `21_D1` F10 |
| VLM OCR | ≈ $176 per million pages; ≈ 4.2 pages/s per H100 | olmOCR | `21_D1` F7 |
| Heuristic date accuracy | 0.863–0.903 | 1,000 *dated* pages | `22_D2` F8 |
| Structured-data coverage | 51.25% of pages | WDC, Oct 2024 | `22_D2` F14 |
| Format classifier agreement | 91.8% avg / 80.5% worst | WebOrganizer, confident labels | `22_D2` F16 |
| Simhash operating point | 64-bit, k = 3, P ≈ R ≈ 0.75 | 8B pages, 2007 | `23_D3` F4; CL-061 |
| Duplicate share | ≈ 44% of tokens | base-filtered CC, per snapshot | `23_D3` N-17 |
| Soft-404 share | ≈ half of custom 404s | that redirect study's population | `23_D3` F12 |

### 2.7 Classic failure modes

- Boilerplate in "main" text, and chrome-only output from JS shells (`21_D1` F3, F14).
- Code and tables flattened into prose (`21_D1` F5, F16).
- Mojibake from header-trusted charsets (`21_D1` §6 step 1).
- An extractor or definition change that silently re-derives everything downstream (`21_D1` D3).
- Dates fabricated on undated pages; `Last-Modified` taken as a publication date; template dates stamped across a host (`22_D2` F10, F11).
- Declared languages trusted over the text (`22_D2` F17).
- Union-find chaining into giant clusters, an arbitrary kept copy, losing the last copy (`23_D3` F7).
- A raw-HTML hash that misses every near-duplicate (`23_D3` D2).
- A bot-challenge or CDN wave misread as a soft-404 wave (`23_D3` §0 item 8).
- Usage-driven selection that only ever rewards what is already exposed (`23_D3` §7.9).

---

## 3. Exa's position (evidence-labelled, dated)

| Label | What | Date (publication / event; retrieved 2026-11-29) | Source |
|---|---|---|---|
| DISCLOSED | A "custom-built html parser"; output stored in S3 | 2025-03 | `04_A4` F2; CL-064 |
| DISCLOSED | Markdown as the default extraction, boilerplate stripped | 2025-06 | `04_A4` F19; `21_D1` §9.3 |
| DISCLOSED | Query language is detected and results are returned "only in that language", on by default | 2025-11-05 (changelog) | `22_D2` F3; CF-073 |
| DISCLOSED | Category renames: `linkedin` → `people` (2025-12-19); `research paper` → `publication`, with `pdf`/`github`/`tweet` deprecated (2026-07-23); company search uses "a fine-tuned retrieval model and entity-matching pipeline" (2026-01-21) | as listed | `22_D2` F2; CL-379 |
| DISCLOSED | "Each page produces dozens of artifacts such as extracted text, metadata, and search signals"; "news articles may change hourly, academic papers may never change"; a change "triggers a messy cascade of derived features" | 2026-01-13 (exa-d) | `22_D2` F4; CL-380; `04_A4` row 23 |
| DISCLOSED | WebCode evaluates contents separately from retrieval, with gold from rendered screenshots + DOM fed to a multimodal model; seven metrics on 250 URLs; Exa first on six of seven (self-reported); a JS-shell fetch was "answered correctly" from memorised docs; "a dedicated ingestion pipeline focused on fresh, clean results over full-page chrome" for code | 2026-03-23 | `21_D1` F2; CL-365 |
| DISCLOSED | A demo races a `news_index` beside the web and inverted indexes | 2026-04-17 | `01_A7` F10; `22_D2` F4 |
| DISCLOSED | Publications: "OCR and document-parsing models" turn research PDFs into searchable text for a ~350M-publication index; the same paper appears at several URLs | 2026-07-23 | `21_D1` F2b; CL-366 |
| DISCLOSED (E3) | Corpus decisions run on learned signals plus hand-picked thresholds, and a signal "only counts if a decision changes and search gets better"; dedup must not collapse pages a user would want to see separately; demote "pages written to be found rather than read"; cover every page in every language; trace a bad result back to "the page-level prediction that caused it" (paraphrased except where quoted) | role postings 2026-10-01 / 2026-10-29 | `23_D3` F1; CL-393 |
| DISCLOSED | "We only want to serve maybe like 100 billion, but we're crawling way more. So we want to have some kind of gates"; two mutually exclusive value-tiered indexes with different serving stacks; a feature store of domain and URL scores; Simhash from the previous crawl decides whether to re-embed; Skeleton transforms on CPU or GPU "including moderation classifiers" | event 2026-11-05 (Skeleton talk) | `01_A7` F18, F20, F22; `04_A4` row 49; CL-060 |
| DISCLOSED | The index "grows around what our customers search for" | — | `04_A4` F14; `23_D3` §0 item 7 |
| DOCUMENTED | Contents `verbosity` (compact/standard/full), seven section filters, `linkStyle`, `includeHtmlTags`, `maxCharacters` ≤ 5,000,000, typed extras; filters apply "to any page Exa holds with section structure, whether cached or fetched live"; PDFs and JS pages "automatically" | fetched 2026-11-29 | `21_D1` F1; CL-363, CL-364 |
| DOCUMENTED | `publishedDate` is "an estimate of the creation date, from parsing HTML content", UTC, day-only as `T00:00:00.000Z`; date filters return "only links with a published date after this"; `author` "If available" | fetched 2026-11-29 | `22_D2` F1; CL-377, CL-378 |
| DOCUMENTED | `category`: six enum values plus open-string hints; `company`/`people` reject date filters (INFERRED: separately served indexes); best practices call `category` "a legacy parameter" | fetched 2026-11-29 | `22_D2` F2; CF-009 |
| DOCUMENTED | `moderation` boolean, default `false`, allowed on `lite` | fetched 2026-11-29 | `23_D3` F2; CL-394 |
| INFERRED | A section-labelled IR exists in their content store, because the documented filters apply to cached pages | — | `21_D1` §9.3 |
| INFERRED | Metadata is a per-observation derived column ("dozens of artifacts") | — | `22_D2` §9.4 |
| UNKNOWN | the main-content algorithm; whether models label pages; PDF tiering; extractor versioning and backfill policy; date precedence; the category classifier; the language model; the treatment of `und` documents; whether date filters exclude undated documents (the documented text implies it); cross-URL dedup; canonical policy; whether Search collapses syndicated copies (OQ-027); the tier criterion (OQ-003) | — | `21_D1` §9.3; `22_D2` §9.4; `23_D3` reference product |

**Fidelity reading (Q-5/Q-21).** The *contract* forces three things on us: an IR with section structure (`21_D1` D1), a creation-date estimate where an unknown date fails a date filter (`22_D2` D4), and an opt-in moderation filter (`23_D3` D10). The disclosed *shape* (derived artifacts per page, gates before serving, two or more value tiers, Simhash change gating) is the shape we adopt (§4.4). All internals are first-principles, and Exa's mechanisms appear only as compared alternatives.

---

## 4. Our position

### 4.1 The pipeline on one page

```
ObservationCommitted CT-074 (pointer + keys; byte-identical refresh = pointer row, E1 D4)
  │
  ▼ D1  sniff + decode (WHATWG) → guarded parse → prune/normalise → blocks → layout-type route → section labels
  │     → main-content score (+ template profile at C1, + JSON-LD fallback) → typed elements → quality vector
  │     → projections {embed, claim, dedup} → content_doc CT-109 (put-if-absent on content_key)
  │     PDFs: P0 text layer always; P1 layout / P2 VLM OCR in the background by trigger and budget
  │     signal: ContentInsufficiency CT-111 → C5 (render escalation)
  ▼ D2  DocEvidence CT-115 (pure f(content_doc, header context); reused on byte-identical refresh)
  │     → resolution per (doc_key, obs_id): previous DocMetadata, C1 hints, HostProfile CT-118, taxonomy CT-120
  │     → DocMetadata CT-116 (emit downstream only if material_hash changed) · MentionSet CT-117 (+ alias dict CT-119)
  │     → rel_canonical column → C1 alias edges CT-080
  ▼ D3  selection_features (fingerprints, rules, CPU classifier, status) → soft-404/challenge check
  │     → exact + near-dup lookup (20 tables, batched) → verify vs cluster canonical → star cluster CT-123
  │     → eligibility gates → value score V → tier_target from TierPlan CT-125 (+ hysteresis, probation)
  │     → SelectionVerdict CT-122 · policy suppressions CT-127 → removal service CT-071
  ▼ G5  release cut V_n reads verdicts: admit / evict / tier move in one manifest CT-066 (INV-17)
  ⟲ post-embedding refinement (minutes): D2 category stage C and D3 exemplar centroids on G2 vectors;
     GPU band classifiers (C1) → verdict_gen + 1 · daily: host graph → HostQuality CT-124, TierPlan, mirrors
FC-1 CT-068 carries every processed document to the KE *before* selection; F4 later reads clusters (CT-123)
```

Sources: `21_D1` §6; `22_D2` §6; `23_D3` §6, §7.10; `Y2` §4.1, §4.3 (W4, W5, E1).

**The ordering is load-bearing.** Admission happens *before* embedding, because B2 embeds only admitted and changed documents. So D2's kNN category stage and D3's exemplar centroids can run only on the ≈ 20,668 documents/s that G2 embeds. They refine a verdict that the CPU-only stages already produced. The cost of a wrong admission is bounded by one embedding (`23_D3` §6; `22_D2` §7.3 Stage C).

### 4.2 Decisions

The decisions are note decisions with design-input ids (ADRs are created later in the program). Grouped by row:

| Note decision | What | DI | Invariants |
|---|---|---|---|
| **D1 D1** | The artifact is a section-labelled block IR (CT-109); text is rendered per request by a pure, versioned renderer (CT-110). Options rejected: compact Markdown only, pre-rendered verbosities, re-extract on read (≈ 4,600 vCPU + cold GETs, E-8) | DI-210 | INV-11, INV-3, INV-18 |
| D1 D2 | `content_key = H(base digest, applied profile@v \| none, payload digest, context digest)`; not `obs_id` (identical refreshes are free), not payload alone (purge scope), not the whole profile set (re-keys everything) | DI-211 | INV-2, INV-4 |
| **D1 D3** | Three version axes: extraction definition (IR), renderer (text), projections (`embed_input`, `claim_input`, `dedup_input`). Downstream re-embedding and FC-1 re-emission key on the **projection hash** | DI-212 | INV-2, INV-12, INV-24 |
| **D1 D4** | C0: native, WHATWG-conformant rule core with layout routing, section labels, host-template frequency and JSON-LD fallback, ≤ 25 ms mean CPU. C1: model-labelled template profiles distilled to selectors, ≤ 0.5% GPU. Never generative per-page extraction | DI-213 | INV-2, INV-6, HD-9 |
| D1 D5 | Fidelity, not filtering: D1 never drops content for quality, spam or policy | — | INV-42, INV-5 |
| D1 D6 | Structured elements survive as structure (GFM or inline-HTML tables, verbatim code with a language tag, nested lists, TeX math, image alt/caption) | — | INV-5 |
| D1 D7 | PDF tiers: P0 always; P1/P2 by trigger within `pdf_vlm_page_fraction` = 2%; the live path serves P0 and discloses pending enrichment; office formats convert into the same IR | DI-214 | INV-6, INV-2, INV-8 |
| D1 D8 | JS shells are `empty_suspected_client_rendered` plus an advisory signal (CT-111); C5 decides on a render | — | INV-8, INV-6 |
| D1 D9 | Release gate: per-slice fidelity with CIs, negative controls NC-1…5, a shadow diff reporting the projection-change fraction, byte-identical replay on two architectures | DI-215 | INV-3, INV-2 |
| D1 D10 | Strict purity (no clock, randomness, network or locale; fixed-order scoring); guards in the definition digest; model outputs persisted | — | INV-41, INV-2 |
| D1 D11 | One observation → one document; pagination as edges, never merges; page-addressed PDFs | — | INV-11, INV-4 |
| **D1 D12** | Span locators `{content_key, block_id, start, end}` (CT-113) are the attribution contract; the renderer returns a block map | DI-216 | INV-5, INV-43 |
| **D2 D1** | Two layers: per-observation evidence (CT-115, reused on identical refresh) and per-document resolution (CT-116, ≪ 1 ms); downstream emission only when `material_hash` changes | DI-218 | INV-2, INV-12, INV-24, INV-46 |
| D2 D2 | `t_pub` = original publication or creation; `t_mod` = last *significant* modification, a separate `extended` clock; precision explicit | — | INV-7, INV-18 |
| **D2 D3** | Family-ranked date resolution (typed SD > OG > named meta > labelled byline > `time` > URL path > discovery bound), with agreement for confidence, bounds, template suppression, category conditioning (text heuristics only for article-like formats), stickiness and freshness-spam rejection. `Last-Modified` and `lastmod` never set `t_pub` | DI-219 | INV-7, INV-15, INV-5, INV-45 |
| **D2 D4** | Date filters exclude unknown dates; a labelled discovery estimate only for high-trust fresh-source URLs | DI-220 | INV-15, INV-8 |
| D2 D5 | Language from text with the declaration as a prior; per-language thresholds; `und` and `zxx` pass the query-language filter | DI-221 | INV-20, INV-8 |
| **D2 D6** | Two-axis category (format × source type) mapped to Exa's public categories by a versioned manifest component (CT-120); training-free cascade A rules → B host prior → C exemplar kNN → D (C1) a released format classifier on the ambiguous ≈ 15% | DI-222 | HD-9, INV-3, INV-20 |
| D2 D7 | D2 validates canonical declarations (RFC 6596 + Google exclusions) and emits evidence; D3 selects; D2 never changes an id | — | INV-2, INV-16 |
| D2 D8 | Structured data parsed offline (no remote `@context`), guarded, a normalised subset with `dom_position` | — | INV-2, INV-5 |
| D2 D9 | Mentions: checksum-validated identifiers + a selective gazetteer on every document; model NER only inside F2's ≤ 10% budget; new aliases back-filled by lexical-index query, never by rescan | DI-223 | INV-5, INV-6, INV-4 |
| D2 D10 | Title (headline/`og:title` checked against H1, else `<title>` minus host-learned affixes), author (persons over publishers), image, favicon precedence | — | INV-18, INV-5 |
| D2 D11 | Evaluation gate with evergreen abstention controls, flap rate and the materiality-fraction cost report | — | INV-3 |
| D2 D12 | Filter columns: `pub_day` u16, `pub_flags` u8, `lang` u16, `cat_mask` u32 (≈ 9 B), all derived from the indexed observation's row, which hydration also returns | DI-224 | INV-11, INV-44 |
| **D3 D1** | Selection is a versioned verdict system (CT-122): eligibility + cluster role + value + tier, derived, published through releases, never destructive | DI-226 | INV-1, 2, 3, 5, INV-48 |
| D3 D2 | A fingerprint per purpose, all on D1's main-text projection: projection hash (exact), 64-bit Simhash (candidates and change), 32×32 MinHash (resemblance and containment); three change classes (identical / cosmetic / material) | DI-020 (refined), DI-089 (resolved) | INV-2 |
| **D3 D3** | Near-dup index: 20 permuted tables (6 blocks choose 3) on NVMe with an in-RAM block index, batched, sketch verification; LSH bands as the switch option | DI-227 | rebuildable (NFR-5) |
| D3 D4 | Canonical-anchored star clusters; online assignment plus a weekly deterministic re-cluster; growth caps per host per day | DI-228 | INV-47 |
| D3 D5 | Election among eligible, unsuppressed members by ranked signals (declared target, host trust, originality, completeness, HTTPS, URL length, `doc_key`) with an incumbency margin | DI-228 | INV-4, INV-47 |
| **D3 D6** | Collapse, never drop: same-host variants are aliases; trusted cross-domain copies are indexed **secondaries** at T2 cost with the canonical's vector; fusion collapses by `cluster_id` *after* hard filters | DI-229 | INV-50, INV-20 |
| D3 D7 | Soft-404 and dead-page policy with confirmations; challenges are fetch failures; a host circuit breaker (> 5% in 24 h) | DI-230 | INV-8, INV-48 |
| D3 D8 | D3 owns the host-level link graph (answers `15_C1` OQ 6): TrustRank + distrust + link-farm density + mirror detection + content-spam rules | DI-231 | INV-5, INV-6 |
| D3 D9 | Quality cascade S0 rules → S1 released CPU classifiers → S2 exemplar centroids → S3 released GPU classifier on the uncertain band; models are features calibrated per language and page type | — | HD-9, INV-6 |
| D3 D10 | Safety: filterable classes are labels (CT-126) and `moderation: true` excludes labelled *and* `unknown` docs; never-serve classes become `policy` suppressions (CT-127) | — | INV-4 |
| **D3 D11** | Value score `V` + a daily quantile planner (CT-125) + hysteresis + probation + a 2% exploration floor + GPU-aware admission | DI-232 | INV-17, INV-49, INV-6 |
| D3 D12 | Eviction by value and condition rules; evicted docs stay tracked and in history | — | INV-1 |
| D3 D13 | D3 publishes feedback: `y_d`, soft-404 rate, mirrors and alias evidence to C1; tier, value and duplicate role to C2; clusters and origin to F4 | — | INV-16 |
| **D3 D14** | Every selection change passes a counterfactual replay gate on a frozen cut and demand-seeded eval tasks, reported per slice; a decision log per verdict | DI-233 | INV-5 |

Bold rows are the load-bearing decisions.

### 4.3 The six patterns the three notes converged on

They were reached independently in each row, so they are the stream's real design rules:

1. **Label, don't drop.**
   - D1 drops nothing for quality and classifies every byte (D1 D5; INV-42).
   - D2 labels and never decides whether to serve (`22_D2` §7.8).
   - D3's verdicts annotate and collapse and never delete (D3 D1, D6; INV-48).

   The shared reason: a filter inside a transformation is invisible to lineage and irreversible without re-crawling (`21_D1` D5; `23_D3` D1; DI-070 via `21_D1`).

2. **Separate the version axes, then gate every expensive cascade on materiality.**
   - D1 separates definition, renderer and projection, and cascades on the projection hash (D1 D3).
   - D2 separates evidence, resolution and mention axes, and emits on `material_hash` (D2 D1).
   - D3 has three change classes, and embeddings and claims follow *material* only (D3 D2).

   All three exist to stop a cosmetic change from becoming a 181k GPU-h re-embed or a KE-wide claim re-extraction (`21_D1` E-9; RK-067).

3. **Models teach or advise; rules and CPU do the per-page work.**
   - D1: models label template representatives (≤ 0.5%), never per page.
   - D2: a released format classifier runs only on the ambiguous ≈ 15%, and NER stays inside F2's budget.
   - D3: classifiers are features; S3 runs on ≤ 10% plus T0 material changes.

   Each GPU tier runs in the background and never blocks a deadline-bound path (`21_D1` D4, D7; `22_D2` D6, D9, REQ-D2-16; `23_D3` D9).

4. **Unknown is a value.**
   - D1: materialisation states separate empty from failed from client-rendered (D1 D8; REQ-D1-10).
   - D2: `t_pub` unknown fails date filters, never imputed from the crawl time (D2 D4).
   - D3: safety `unknown` is excluded under `moderation` (D3 D10), and a challenge page is a fetch failure, not content (D3 D7).

   All of these implement INV-8 and INV-15.

5. **Every definition ships through a per-slice gate with negative controls and a cost report.**
   - D1: NC-1…5 plus the projection-change fraction.
   - D2: evergreen abstention, flap rate, materiality fraction.
   - D3: counterfactual replay on a frozen cut (`21_D1` D9; `22_D2` D11; `23_D3` D14).

   Each gate reports **what the change will cost downstream** before activation.

6. **Pure, offline, deterministic transformations.**
   - The WHATWG parser and guards (D1 D10).
   - No remote JSON-LD context (D2 D8).
   - Deterministic batch re-clustering with total-order tie-breaks (D3 D4).
   - Persisted model outputs on every model tier (DI-084 via `21_D1` §7.2, §7.5).

   This is INV-2's schedule independence applied to processing.

### 4.4 System-shape consistency check (Q-21)

| Shape element (HLD v1) | Stream D's placement | Consistent? |
|---|---|---|
| One table/dataflow substrate; D1, D2 as typed derived columns (`Y2` §4.1 "parse → extract → classify") | `content_doc`, `doc_evidence`, `doc_meta`, `mentions`, `selection_features` are derived columns keyed by artifact key; activation by column generation (`21_D1` §4; `22_D2` §4; `23_D3` §5) | **yes**. Matches Exa's "dozens of artifacts" per page (CL-380) |
| W4 "re-embed only new or changed docs (simhash gate, REQ-B2-08)" | projection-keyed cascades (D1 D3) + three change classes (D3 D2) | **yes, refined**: cosmetic vs material is a new distinction (CF-077, §9.3) |
| W5 "substrate → corpus selection → index build; value tiers; INV-17" | D3 verdicts at cut `V_n`; tier moves inside one manifest; `selection{policy_version, plan_id}` in CT-066 | **yes**. Matches the disclosed gates and the mutually exclusive tiers (`01_A7` F20, F22) |
| E1 "FC-1 over every processed document, before corpus selection" | D1 adds `content_key` + `projection_version` to CT-068; D2 adds `t_pub` + artifact keys; re-emission only on projection or material change; F4 reads clusters later | **yes** |
| Model-serving plane, write pool, "classifiers · backfills ◀── D" | template labelling, PDF P1/P2, format classifier, S3 band; all via CT-016, charged to crawl classes (INV-6) | **yes in shape; not in size**: B2's write pool has no D-stream lines (§9.3 N1) |
| Removal service + deny set (CT-071) | D3 never enforces removal; never-serve → `policy` suppression; re-election skips suppressed members | **yes** (INV-4) |
| Fetch/render boundary (C4, C5) | D1 never fetches (not even subresources) and never requests renders; it signals (CT-111) | **yes**; CF-061 remains on the head rule (§9.3) |
| Host-level link graph | not drawn in HLD v1; D3 builds and scores it, E1 stores the edge column (CT-082 note; DI-231) | **new box inside D3**; additive, no shape change |

**Conclusion.** Stream D adds no stack and no new arrow class. It fills the "parse → extract → classify" column chain and the "D3 corpus selection" box, and it adds three host-level records whose ownership needs consolidating (§9.3 N4).

### 4.5 First-principles internals (Q-5)

None of the following is disclosed by Exa. Each is a first-principles choice with compared alternatives in the notes:
- the IR schema (`21_D1` §5);
- layout-type routing and the host-template frequency signal (§6 steps 5–7);
- template distillation (§7.2);
- projections (§7.3);
- the PDF tiers (§7.5);
- the date rank table and its eight rules (`22_D2` §7.1);
- the category cascade and public mapping (§7.3);
- the selective gazetteer (§7.6);
- the fingerprint-per-purpose design and the 20-table index (`23_D3` §7.1, §7.2);
- star clusters and election (§7.3);
- secondaries and filter-before-collapse (§7.4);
- the soft-404 policy and the breaker (§7.5);
- TrustRank on the host graph (§7.6);
- the S0–S3 cascade (§7.7);
- the value score and planner (§7.9).

Exa's disclosed mechanisms are used only for comparison: the custom parser, Markdown default, rendered gold, OCR for publications, Simhash re-embed gating and value tiers.

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`)

| CT | Name | Producer → consumers | Semantics in one line |
|---|---|---|---|
| CT-109 | `ContentDocument` (`content_doc`) | D1 → H5, Contents/Search hydration, G1, G2, D2, D3, F2 via FC-1, I5, K1 | section-labelled typed blocks + head + raw structured data + outlinks + quality + projections + materialisation; immutable; keyed per D1 D2 |
| CT-110 | `TextRendering` | D1 → serving | `render(doc, text_opts, extras_opts, renderer_version) → {text, extras, block_map}`; deterministic; `renderer_version` in the manifest |
| CT-111 | `ContentInsufficiency` | D1 → C5, C2, K2 | `{reason ∈ empty_main, spa_shell_markers, noscript_only, script_text_ratio, consent_wall, truncated_input; score; host_template_id}`; advisory |
| CT-112 | Extractor definition registry | D1 → control plane, E2, K1 | digest over parser, rules, router, guards, schema, model ids; activation is a gated desired generation |
| CT-113 | `SpanLocator` | D1 → F2 evidence, H5, Answer citations | `{content_key, block_id, start, end}`; stable for the artifact's life; `PURGED` after purge |
| CT-114 | Template profile store | D1 internal (C1) | per host × template cluster: selectors, source model id, validation stats |
| CT-115 | `DocEvidence` | D2 → D2, K1 | per observation; keyed on `content_key` + header context |
| CT-116 | `DocMetadata` | D2 → G4, H5, D3, C2, F2 via FC-1, Snapshot | per `(doc_key, obs_id)`; confidence, precision, provenance; materiality-gated |
| CT-117 | `MentionSet` | D2 → F2, F3, H5 | identifiers + dictionary candidates with CT-113 locators |
| CT-118 | `HostProfile` | D2 → D2, D3, C2, K2 | template dates, title affixes, host type, favicon, author diversity; versioned per table cut |
| CT-119 | Alias dictionary | F3/F5 → D2 (assumed) | selective, versioned on the KE cut |
| CT-120 | Category taxonomy + public mapping | D2 → H1, G4, K1; a manifest component | pinned reads reproduce slices |
| CT-121 | Metadata definition registry | D2 → control plane, K1 | digests incl. the LID and classifier model ids |
| CT-122 | `SelectionVerdict` | D3 → G5, C2, H3, K1, K2 | eligibility + reasons, cluster role, value components, tier target, plan and policy ids; `verdict_gen` order |
| CT-123 | `DupCluster` + change feed | D3 → G5, H3, F4, C2, C1, K1 | generation-scoped ids; `canonical_changed{old, new}` |
| CT-124 | `HostQuality` | D3 → C1, C2, C3, F4, H4, K2 | trust, distrust, spam, mirror, soft-404 rate, yield, challenge rate |
| CT-125 | `TierPlan` | D3 → G5, C2, K4, K1 | quotas, cut-offs, hysteresis, move budgets, exploration share; forward-only, fenced |
| CT-126 | `SafetyLabels` | D3 → G4/G5 filter view, H2 | bitset + confidence; `unknown` distinct |
| CT-127 | Policy-suppression request | D3 → removal service (CT-071), K3 | idempotent on `(scope, basis, request_id)` |
| CT-128 | Selection definition registry | D3 → control plane, K1, E2 | models, scalars, exemplar sets, seed lists, eval report id |

### 5.2 Contracts refined or consumed

- **CT-066 release manifest** gains `renderer_version` (`21_D1`) and `selection{policy_version, plan_id}` (`23_D3`).
- **CT-068 FC-1** records carry `content_key` and `projection_version`; D2 fills `t_pub` and the `doc_meta`/language/class/`mentions` artifact keys. Re-emission happens only on a projection or material change.
- **CT-018 demand aggregates.** `23_D3` proposes `DocUtilityAggregate` (OQ-119). It overlaps CT-088 `ServedDocAggregate`; see §9.3 N3.
- **CT-080 alias edges.** D2's `rel_canonical` column is their source.
- **CT-082 host discovery record.** It carries D3's feedback (`y_d`, soft-404 rate, mirrors, alias-rule evidence).
- **Consumed:** CT-074 `ObservationCommitted`; CT-016 model gateway; CT-071 deny set; CT-086 `RecrawlRequest` (D3 is a listed producer).

### 5.3 Invariants

- **New (candidates, X2 to ratify):**
  - INV-41 extraction determinism
  - INV-42 extraction conservation
  - INV-43 locator stability
  - INV-44 metadata agreement
  - INV-45 date stickiness
  - INV-46 conservation of emission
  - INV-47 last servable copy
  - INV-48 reversible selection
  - INV-49 quota adherence ± 1%
  - INV-50 filter before collapse
- **Refined:**
  - INV-2: the extraction input identity is `(payload digest, fetch context)`, not `obs_id`, and the digest covers the *applied* profile only (CF-072).
  - INV-7: `t_mod` is proposed as a registered clock (OQ-117).
  - INV-11: refined by INV-44.
  - INV-15: confirmed for date and category filters by `22_D2`.
  - INV-17: confirmed by `23_D3`.
  - INV-20: refined by INV-50.
  - INV-24: refined by INV-46 and applied to projections.
- **Upheld unchanged:** INV-1 (nothing writes observations), INV-3, INV-4, INV-5, INV-6, INV-8, INV-12, INV-13, INV-16, INV-18 (`21_D1` §13; `22_D2` §13; `23_D3` §12).

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations

| Population | Value | Source |
|---|---|---|
| Successful fetches (incl. renders) | 88,459/s mean; 7.64×10⁹/day | `stage_parse_per_s` via `21_D1` E-1 |
| …needing extraction, evidence and selection (byte-identical refreshes reuse artifacts) | **70,579/s mean · 91,752/s peak** (6.10×10⁹/day) | `21_D1` E-1b; `22_D2` M-1; `23_D3` N-1 |
| Byte-identical refreshes (skipped) | 1.54×10⁹/day (`identical_refresh_fraction` 0.3 × 5.14×10⁹ refreshes) | `21_D1` E-1b; `23_D3` N-3 |
| Refresh change classes | material 14,873/s · cosmetic 26,771/s · identical 1.54×10⁹/day | `23_D3` N-3 |
| Near-dup lookups (discovery + material) | 43,808/s mean · ≈ 57,000/s peak | `23_D3` N-4 |
| Embedded docs (where kNN stages run) | 20,668/s | `stage_embed_docs_per_s` via `22_D2` M-7 |
| PDFs | ≈ 884/s; 8,843 pages/s at 10 pages/PDF (E5; the arXiv sample averaged 25.3) | `21_D1` E-4, E-4b |
| Served set | 10¹¹ = T0 2×10⁹ / T1 8×10⁹ / T2 9×10¹⁰ | `served_t0…t2` via `23_D3` §0 |
| Admits = evictions | 5×10⁸/day (0.5%/day; mean residence ≈ 200 days) | `23_D3` N-5; CL-403 |

### 6.2 CPU

| Stage | Value | Note | Source |
|---|---|---|---|
| D1 HTML extraction at 25 ms/doc | ≈ 1,765 vCPU mean; ≈ 1,800 mean / ≈ 2,300 peak at the C0 design point | native core required | `21_D1` E-2, §12 |
| …at the measured Python-cascade mean (121 ms) | 8,512 vCPU raw; ≈ 12,800 with a 1.5× laptop-to-server factor | the implementation-speed swing | `21_D1` E-2b; CF-070 |
| D1 PDF text layer | ≈ 20 vCPU | 2.2 ms/page measured | `21_D1` E-4c |
| D2 evidence + resolution at 3 ms | ≈ 212 vCPU mean · 275 peak (vs ≈ 1,270 for Python libraries that each re-parse) | read D1's IR; never re-parse | `22_D2` M-2, M-2b |
| D2 language ID | ≈ 3–7 vCPU | free | `22_D2` M-3 |
| D2 gazetteer | ≈ 77 cores (Python, 4M aliases) · ≈ 8 (native, assumed) | 842 MB/s of main text | `22_D2` M-5 |
| D2 exemplar kNN | ≈ 17 vCPU | on embedded docs only | `22_D2` M-7 |
| D3 per-doc path at 2 ms (hypothetical, unmeasured) | ≈ 141 vCPU mean · 184 peak | REQ-D3-24 measures it | `23_D3` N-2 |
| D3 host graph | ≈ 33 core-minutes per daily run (3×10⁸ hosts, 10¹⁰ edges, 20 iterations) | page-level would be ≈ 56 core-hours | `23_D3` N-10, N-11 |
| **Stream total at targets** | **≈ 2,150 vCPU mean** (1,765 + 20 + 212 + 141, plus ≈ 25 for native gazetteer and kNN) | synthesis arithmetic | — |
| B2's per-doc budget split | `parse_cpu_ms` 25 (D1) · `classify_cpu_ms` 5 = D2 ≤ 3 + D3 2 | fits (CF-075) | `22_D2` NFR-2; `23_D3` NFR-1 |

### 6.3 GPU (write pool, all via CT-016, charged to the crawl class)

| Line | Value | Tier | Source |
|---|---|---|---|
| *Excluded:* per-page small-LM extraction | ≈ 22,900 A100-class | — | `21_D1` E-3 |
| *Excluded:* VLM OCR on every PDF page | ≈ 2,100 H100 (≈ 5× the whole write line) | — | `21_D1` E-4e, D7 |
| *Excluded:* model NER on every document | ≈ 19,200 GPUs or ≈ 7,200 CPU cores | — | `22_D2` M-4 |
| *Excluded:* format classifier on every document | ≈ 41 H100 (≈ $206k/month) | — | `22_D2` M-6 |
| *Excluded:* LLM quality judge per page | ≈ 2.4×10¹² prompt tokens/day, about the embedding fleet's cost | — | `23_D3` §7.7 |
| Template labelling at ≤ 0.5% of extractions | ≈ 115 A100-class (0.4% / 1% → 92 / 229) | C1 | `21_D1` E-3b, D4 |
| PDF P2 VLM OCR at 2% of PDF pages | ≈ 42 H100 | C2 | `21_D1` E-4e |
| Format classifier on the ambiguous 15% | ≈ 6 H100 (≈ $31k/month) | C1 | `22_D2` M-6b |
| D3 S3 band (≤ 10%) + T0 material changes | ≈ 6–8 H100 (≈ 170 GPU-h/day) | C1 | `23_D3` N-12, N-13 |
| **Stream total at C2** | **≈ 170 GPUs**, against a write pool of ≈ 444 (embedding ≈ 170 + claims ≈ 274) that has **no D-stream line** | synthesis arithmetic | `Y2` §6.2; §9.3 N1 |
| One-off: publication OCR backfill | 4.2×10⁹ pages ≈ 278k H100-h ≈ $0.74M | C2 | `21_D1` E-4f; OQ-103 |
| One-off: full re-embed after an ungated extractor change | 1.36×10¹⁴ tokens ≈ 181k GPU-h ≈ $1.25M | the event the gates prevent | `21_D1` E-9; RK-067 |
| One-off: full re-extraction of the served set | 6.94×10⁵ vCPU-h ≈ 69 h on 10,000 vCPUs | rides the ≈ 13-day sweep by default | `21_D1` E-7 |

### 6.4 Storage, RAM and churn

| Quantity | Value | Source |
|---|---|---|
| Content store (B2 baseline) | 3,500 B/doc (6 KB Markdown ÷ 3 + 1.5 KB extras) → 350 TB/region | `content_bytes_per_doc` via `21_D1` E-5 |
| IR overhead (all sections ÷ compact Markdown) | median 1.16 · p25 0.97 · p75 1.57 (33 pages) | `21_D1` E-5b, F12 |
| Markdown deflate ratio | 2.85 (raw HTML 5.77) | `21_D1` E-5c |
| Compact main-text length | WCXB type-weighted ≈ 9,490 chars vs B2's 6 KB assumption (#3 cost mover, +34% at 12 KB) | `21_D1` E-6; CF-071; RK-071 |
| `DocMetadata` | ≈ 0.5 KB compressed → ≈ 50 TB/region (placed inside `content_extras_bytes`) | `22_D2` M-13; §9.3 N5 |
| Filter columns in RAM | ≈ 9 B of the 96 B `metadata_ram_bytes` → ≈ 0.9 TB/region | `22_D2` M-8 |
| Alias automaton | ≈ 348 B/alias → 3.5 GB at 10⁷ per worker (10⁸ does not fit) | `22_D2` M-5b |
| Near-dup state | tables 16 TB + exact index 3.2 TB + map 2.4 TB + sketches 12.8 TB + records 6.4 TB ≈ **41 TB per copy**, × 2 ≈ 82 TB ≈ 5 NVMe nodes ≈ $40k/month (≈ 0.5% of $8.25M); in-RAM block index ≈ 32 GB | `23_D3` N-7, N-8 |
| …vs B2/HLD v1 | `simhash_copies` = 4 → 3.2 TB | `Y2` §6.2; CF-076 |
| Cross-domain secondaries | 5% of served = 5×10⁹ docs at T2 cost (232 B RAM + ≈ 2 KB NVMe), +0 GPU | `23_D3` N-16 (hypothetical) |
| Tier moves | ≤ 1%/day per tier; per release (Δ = 60 s) ≈ 3.5×10⁵ admits + evictions and ≈ 7×10⁴ moves (≈ 6% of B2's 1.24×10⁶ upserts per release) | `23_D3` N-14, N-15 |

### 6.5 Latency allocations

- **Write path.** Parse + extract + classify fit inside `bud_l1_parse` = 30 s p50, including queueing, and the CPU work is ≪ 1 s (`21_D1` NFR-2; `22_D2` NFR-3). The D3 verdict lands ≤ 10 s p50 after the D1 commit, out of the L1i slack; this is a proposed `bud_l1_select` (`23_D3` NFR-2). News never waits on a GPU stage (`22_D2` NFR-3; REQ-D2-16).
- **Contents live path.** Extraction adds ≤ 100 ms p50 / ≤ 300 ms p99 for HTML inside `T + 2 s`, and PDFs get P0 only (`21_D1` NFR-3; REQ-D1-16).

### 6.6 Our measured quality anchors (E5, small samples)

| Measurement | Result | Source |
|---|---|---|
| Declared-date cascade | 85% coverage at 97.7% precision (102 feed-dated news/blog pages) | `22_D2` F10 |
| Structured date families | typed JSON-LD 56/57 · OG 47/47 · URL path 34/34 correct ±1 d; no two structured signals disagreed by > 1 day on 48 pages | `22_D2` F10 |
| `Last-Modified` as a publication date | right on 8/21 | `22_D2` F10 |
| Extensive heuristic on undated pages | emitted a date for 17/18, several fabricated | `22_D2` F11 |
| Declared `lang` vs detection | 104/110 agree; the 6 misses were detector failures | `22_D2` F17 |
| Canonicals | 98/120 declared: 84 self, 13 tracking-strip, 1 cross-host mirror | `22_D2` F13 |
| Structured types | identify news (36/41) but not blogs (9/61 `BlogPosting`, 18 with nothing) | `22_D2` F15 |
| Native vs cascade extraction | native kept < 30% of the cascade's text on 3 listing/home pages | `21_D1` F11 |

---

## 7. Failure modes & drills

These compose drills across the three notes. Each row names the note drills it combines.

| # | Inject | A naïve system shows | Detect | Recover | Invariants | Note drills |
|---|---|---|---|---|---|---|
| P-1 | An extractor release strips the body on one CMS | its pages hash alike → one giant cluster → good pages collapse or evict; embeddings refresh to empty text | per-host `main_chars` collapse; D3 cluster growth cap trips; disagreement with the shadow heuristic; the shadow diff's projection-change fraction before release | pin the previous D1 generation for those hosts; freeze merges; lineage query finds the affected `content_key`s; recompute verdicts from `selection_features`; republish | INV-1, 2, 3, INV-47 | `21_D1` FD-1; `23_D3` FD-1 |
| P-2 | A cosmetic rule change is about to re-emit 10¹¹ FC-1 records | 181k GPU-h re-embed plus a KE-wide claim re-extraction | shadow diff reports the projection-change fraction | the gate blocks activation; ship as renderer-only or revisit the threshold | INV-24, INV-46 | `21_D1` FD-5; `22_D2` D1 |
| P-3 | A template redesign breaks a C1 profile | selectors match nothing or the wrong region | selector match rate; length ratio vs shadow heuristic | auto-fallback to C0 for the cluster; re-label | INV-2, INV-12 | `21_D1` FD-2; RK-068 |
| P-4 | Charset misdetection for a ccTLD | mojibake indexed and embedded | `replacement_chars` rate; LID confidence drop (D2) | fix the decode rule; targeted backfill by `decode.source = sniff` × ccTLD | INV-2 | `21_D1` FD-3 |
| P-5 | A decompression bomb, a 10⁶-deep DOM or a 50 MB JSON-LD block | worker crash loop; parse stalls | guard-trip counters | `guard_tripped` state; item dropped; page continues; host flagged | NFR-6 / INV-2 | `21_D1` FD-4; `22_D2` FD-7 |
| P-6 | OCR hallucinates table digits | wrong numbers cited as evidence | P0 agreement score; numeric-token audit | revert the P2 generation for those pages; keep P0 | INV-2, INV-8 | `21_D1` FD-6; RK-069 |
| P-7 | A host starts serving chrome-only HTML to the crawler | navigation chrome served as "content" | `empty_suspected_client_rendered` rate per host | C5 renders by default for the host; D3 cloaking signal | INV-8 | `21_D1` FD-7; `23_D3` §7.6 |
| P-8 | A CMS stamps today's date in every page's JSON-LD; or dates flap between A/B templates; or a site bumps `dateModified` daily | a host floods "this week" filters; Monitor windows re-deliver; recency gamed | template-date share in `HostProfile`; `t_pub` histogram spike; `date_flap_suppressed`; projection hash unchanged | suppress the template date; re-resolve only that host (cheap); stickiness holds prior values; `significant = false` | INV-45, INV-2 | `22_D2` FD-1, FD-2, FD-8 |
| P-9 | A language-model upgrade labels short Portuguese pages as Spanish | Portuguese queries lose results under the query-language filter | per-language result-count and `und`-rate alarms; per-language FPR in the gate | roll back the model id (CT-121) by a forward release | INV-20, INV-3 | `22_D2` FD-4 |
| P-10 | A taxonomy change moves review blogs into `news` | `news` precision falls | slice-diff report at activation; precision audit | forward release with the previous mapping | INV-3 | `22_D2` FD-5 |
| P-11 | The alias dictionary doubles after a KE import | workers OOM; mentions stall parsing | worker RSS alarms; dictionary-size gate | hot/long-tail split; reject an over-cap dictionary | INV-6 | `22_D2` FD-6; RK-075 |
| P-12 | A CDN or bot-challenge wave: 10⁷ URLs return a 200 challenge page | 10⁷ soft-404 evictions of good pages | challenge-fingerprint matches; host breaker (> 5% of served docs in 24 h) | classify as fetch failures; keep indexed observations; re-fetch rendered samples; lift the breaker after good fetches | INV-8, INV-48 | `23_D3` FD-5; RK-077 |
| P-13 | 10⁶ scraped copies of top articles on new domains; a link farm inflates a host | scrapers elected canonical; spam rises | young low-trust members; originality loses; reciprocal-density alarms | never canonical, never secondary; raise spam score; distrust propagation; cap trust gain per day | INV-5 | `23_D3` FD-3, FD-4 |
| P-14 | The tier planner writes θ_T0 too low; or the utility feed stalls | 10% of T0 moves; an eviction storm on zero utility | plan diff gate (> 1% of T0); feed watermark lag | reject the plan and keep the previous `plan_id`; hold `Û` at its last value | INV-17, INV-49, INV-8 | `23_D3` FD-6, FD-7 |
| P-15 | The canonical of a syndicated cluster is suppressed; or two members' signals oscillate | the story vanishes; Search ids and Monitors churn | deny set hides it at once; `canonical_changed` rate | a secondary is already indexed and surfaces; re-elect among unsuppressed members; incumbency margin | INV-4, INV-47 | `23_D3` FD-9, FD-2; RK-080 |
| P-16 | The near-dup index loses a replica set; or extraction backlogs after a fleet outage | admission stops; queues grow without bound | KV health; queue age and bytes | fail open with `provisional` clusters inside the admission budget, rebuild from features; reduce fetch admission and replay idempotently | NFR-5, INV-16 | `23_D3` FD-10; `21_D1` FD-8 |
| P-17 | A Unicode-table or library upgrade changes outputs | spurious cascades; irreproducible Snapshot re-parse | the byte-identical replay gate fails on two architectures | pin the dependency inside the definition digest | INV-41 | `21_D1` FD-9 |

**The most instructive drill** is P-12 (`23_D3`). It is self-inflicted, it looks like a content signal, and the fix is a policy (confirmations, challenge exclusion, a breaker), not a model. P-1 is the best end-to-end drill, because it crosses D1 → D3 → G5 and is recovered purely by recomputation (INV-48).

---

## 8. Summary and misreadings

### 8.1 In brief (document processing, end to end)

> After fetch there are three transformations: extract, describe, select. They follow one rule: **label, don't drop**, and gate every expensive cascade on materiality.
>
> **Extract.** The contract offers compact, standard and full verbosity, seven section filters and link styles, for cached and live pages. So we store a section-labelled block document per observation and render text per request with a pure, versioned renderer. That costs about 16% more bytes at the median. The core is native, deterministic rules: a WHATWG parser, layout-type routing, a host-template frequency signal and a JSON-LD fallback. At about 90,000 pages a second at peak, a Python extractor is around ten thousand cores and a small LM per page is over twenty thousand GPUs. Models only label one page per template, and we distil that into selectors. PDFs get the text layer always, and OCR runs in the background on a 2% page budget.
>
> **Describe.** `publishedDate` is a creation-date estimate, and date filters drop unknowns, so unknown is a real value. We rank date families from typed structured data down to the URL path, and require two independent families agreeing for high confidence. `Last-Modified` is never a publication date. Text heuristics run only for article-like pages, because on evergreen pages they fabricate dates. Category is format × source type, mapped to the public categories by a versioned table, and computed without training anything.
>
> **Select.** The served set is a fixed 10¹¹, and we admit about 5×10⁸ a day, so we also evict 5×10⁸ a day. Selection is therefore a versioned verdict per document plus a daily quantile plan with hysteresis. Dedup uses a fingerprint per purpose: a main-text hash for exact copies, Simhash candidates from twenty permuted tables, and MinHash verification. Clusters are anchored on the canonical, and we collapse *after* hard filters, so a syndicated copy still satisfies `includeDomains`.
>
> **The trap.** A cosmetic extractor change can re-embed the web, about 181k GPU-hours. So embeddings and claims key on a projection hash, and every release runs a shadow diff that prices its own cascade first.

Sources: `21_D1`; `22_D2`; `23_D3`; numbers per §6.

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

- "Readability solves it." It is a single-node density scorer that misses multi-section, listing and forum pages (`21_D1`).
- "LLMs extract better, so use them." Small LMs trail the best rules on most non-article types and cost two to three orders more per page (`21_D1` F3).
- "6 KB per page" stated as a fact. It is an assumption, and the benchmark main text is ≈ 9.5k characters for that mix (CF-071).
- "Use `Last-Modified`" (right 8/21 locally), or "`lang` tells you the language" (Google ignores it) (`22_D2`).
- "Canonical tags define the URL." They are hints. Validate them and let dedup decide (`22_D2` D7; `23_D3` D5).
- "Run NER on everything." Do the arithmetic first (`22_D2` M-4).
- "Dedup deletes the copy." It annotates and collapses (`23_D3` D6).
- "The web is 29% duplicate pages." That figure is about sites, and FineWeb's ≈ 44% is tokens (`23_D3`).
- "Use FineWeb-Edu as page quality." It scores educational value in English (`23_D3` F10).
- "Semantic dedup for serving." It merges different outlets covering one event, which an agent wants to see separately (`23_D3` F14; CL-393).
- "Exa uses library X." Exa disclosed a custom parser, Markdown by default, OCR for publications and Simhash re-embed gating. The algorithms are unknown (§3).

### 8.4 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (q-candidates)

| OQ | Question | The notes' assumption |
|---|---|---|
| OQ-102 | HD-9: is synthesising per-template selectors from an off-the-shelf model's labels "configuration"? | yes (no weights change; rules are versioned config). Otherwise C1 falls back to heuristic-only profiles |
| OQ-120 | HD-9: are third-party released classifier heads (FineWeb-Edu, DCLM) "off-the-shelf", and are exemplar centroids "configuration"? | yes to both; only scalars are fitted (consistent with Q-38 B15) |
| OQ-103 | Adopt `pdf_vlm_page_fraction` = 2% (≈ 42 H100) and a one-off publication OCR backfill (≈ $0.74M)? | yes, at C2. The capacity model has no PDF line |
| OQ-110 | Undated documents under date filters: exclude or include? | exclude (≈ $0.01 probe pair not run) |
| OQ-111 | `und` documents under query-language filtering: keep? | keep (a recall-preserving compatible delta, CF-073) |
| OQ-119 | May serving emit the per-document `DocUtilityAggregate` (non-ZDR, public, k ≥ 3, no query text)? | yes, off by default until K3 reviews it |
| OQ-121 | Collapse syndicated near-duplicates by default, or return them separately? | collapse with filter-before-collapse (≈ $0.01 probe not run; OQ-027) |

The three HD-9 questions (OQ-102, OQ-120, and `22_D2`'s released format classifier per F16) share one ruling. A single operator answer, "released third-party models and model-labelled configuration count as off-the-shelf; only scalars are fitted", would settle all three.

### 9.2 Non-operator open questions (for plane rows and X2)

- **D1**
  - OQ-104: the PDF cap (CF-059: adopt 64 MiB).
  - OQ-105: collapsed UI per verbosity.
  - OQ-106: served-population `text_bytes_per_doc`.
  - OQ-107: customer-supplied selectors as `extended`.
  - OQ-108: C5's acceptance of CT-111, now answerable since `19_C5` exists.
  - OQ-109: highlights over IR blocks.
  - OQ-063: server-factor parse CPU, partly answered by `21_D1` F11.
- **D2**
  - OQ-112: the `classify_cpu_ms` split.
  - OQ-113: the multi-author format.
  - OQ-114: the alias dictionary contract (F3/F5).
  - OQ-115: canonical ownership and id stability.
  - OQ-116: the worksheet assumptions.
  - OQ-117: `t_mod` and the `extended` date fields.
  - OQ-118: re-measuring on a stratified sample.
- **D3**
  - OQ-122: cosmetic changes and lexical inputs (CF-077).
  - OQ-123: the secondary share.
  - OQ-124: `alternates[]`.
  - OQ-125: Monitor seen-sets across `canonical_changed`.
  - OQ-126: assumed upstream interfaces.
  - OQ-127: thresholds to tune on v0/S1 through the replay gate.
  - OQ-003: the tier criterion stays UNKNOWN for Exa.
  - OQ-027: answered in design, open for fidelity.

### 9.3 Contradictions and gaps (each becomes an X2 item)

**Registered conflicts the stream raised or touched:**

| CF | Between | Status and proposed resolution |
|---|---|---|
| CF-076 | **HLD v1 / B2** `simhash_copies` = 4 (3.2 TB, `Y2` §6.2) vs `23_D3` §7.2: 4 tables need ≈ 6×10⁶ checks per k = 3 query at 10¹¹ | open. Adopt 20 tables, ≈ 41 TB per copy × 2 (DI-234 `simhash_tables` = 20). **This changes HLD v1's KV-state line** (73.9 TB per copy) |
| CF-077 | **HLD v1 / B2** REQ-B2-08 and `Y2` §6.2 "metadata-only touches 44,643 docs/s" vs `14_B3` D7 hydration. 44,643/s ≈ cosmetic 26,771 + identical 17,824 (synthesis arithmetic from `23_D3` N-3), so cosmetic refreshes are treated as metadata-only, and Search then shows text up to one material change stale | open (OQ-122). Lexical, doc→obs and highlight inputs follow *cosmetic*; vectors and claims follow *material*; ≈ +26,800 CPU-only lexical upserts/s; G1/G5 decide |
| CF-070 | `parse_cpu_ms` 25 ms vs the measured 121 ms Python cascade | resolved: consistent only with a native implementation (REQ-D1-21); an **X3 constraint** |
| CF-071 | `text_bytes_per_doc` 6 KB vs WCXB ≈ 9.5k chars | open; measure at v0 (REQ-D1-22) |
| CF-072 | B3 `artifact_key` "ordered input ids" read as `obs_id` vs D1's payload digest + context | refinement; E2 to confirm the INV-2 wording |
| CF-073 | Exa "only in that language" vs `und` passes | compatible delta; X2 to ratify (OQ-111) |
| CF-074 | B1 Search `id` = canonical URL vs canonical as evidence, with D3 selecting | `23_D3` places election in D3 (CT-123); B1 ratifies id semantics and stability under the incumbency margin (OQ-115, OQ-125) |
| CF-075 | `classify_cpu_ms` 5 ms unsplit | D2 ≤ 3 ms + D3 2 ms (hypothetical) fit; B2 splits the row |
| CF-078 | *(omitted from the public edition)* | — |
| CF-059 | D1's assumed 50 MB PDF cap vs C4's 64 MiB | D1 adopts 64 MiB |
| CF-061 | D1 §7.7 "the content head (rule W1) picks the newest admissible one" vs `19_C5` D2's policy-designated primary representation | open (B3/E1/X2; OQ-091). D1's static-vs-rendered choice depends on it |

**New items found in this synthesis** (none is registered yet; each is stated from the notes' own numbers and text):

- **N1. The D-stream GPU lines are not in B2's write pool.**
  - The notes' chosen tiers add ≈ 115 (template labelling, C1) + ≈ 42 (PDF P2, C2) + ≈ 6 (format classifier, C1) + ≈ 6–8 (D3 S3, C1) ≈ 170 GPUs. That is synthesis arithmetic over `21_D1` E-3b and E-4e, `22_D2` M-6b and `23_D3` N-13, and it mixes A100- and H100-class units.
  - HLD v1's write pool is ≈ 444 (embedding ≈ 170 + claim extraction ≈ 274; `Y2` §6.2), and `21_D1` OQ-D1-2 notes that the capacity model has no PDF line.
  - So the D stream adds ≈ 38% to the write-GPU line at C2. B2 should add rows from DI-217, DI-225 and DI-234 (`extract_model_fraction`, `pdf_vlm_page_fraction`, `fmt_classifier_fraction`, `select_gpu_h_day`).
- **N2. Three definitions of a "material" change.**
  - `21_D1` D3 gates re-embedding on the exact projection hash first, then on near-identity under B2's Simhash gate.
  - `22_D2` sets `t_mod.significant` whenever the projection hash changes (§7.1 rule 8; REQ-D2-11). That includes D3's *cosmetic* class. But D2's stickiness rule 6 needs a change "beyond the D1 materiality threshold".
  - `23_D3` D2 defines identical / cosmetic (Hamming ≤ 3) / material.
  - X2 should adopt D3's three-class vocabulary as the one shared definition and map each consumer to a class: embeddings → material; FC-1 → material per D1's projection; `t_mod.significant` → cosmetic or material (a choice); stickiness → material; lexical → cosmetic (CF-077).
- **N3. Two demand-aggregate proposals.**
  - `23_D3` proposes `DocUtilityAggregate` as a CT-018 extension: hourly, per `doc_key`, exposure counted per tier searched (OQ-119). It was written treating C2 as absent.
  - CT-088 `ServedDocAggregate` (`16_C2`) already lists D3 as a consumer: daily, per region, k-tenant gated.
  - X2 should merge them or state why D3 needs the hourly, exposure-corrected variant (the lite tier-first bias, RK-B2-6 via `23_D3` §0 item 7).
- **N4. Three host-level records with overlapping fields.**
  - CT-082 (C1 host discovery record: `wildcard_200`, lastmod accuracy, push and sitemap facts).
  - CT-118 `HostProfile` (D2: host type, template dates, title affixes, favicon, author diversity).
  - CT-124 `HostQuality` (D3: trust, spam, mirror, soft-404 rate, value prior).
  - `23_D3` §4 does not list CT-118 among its inputs, although `22_D2` names D3 as a consumer.
  - X2 should fix one owner per field (for example host type in D2, trust and value prior in D3) and one feature-store key.
- **N5. `content_extras_bytes` may be double-counted.**
  - B2's content-store line is 3,500 B/doc = 6 KB ÷ 3 + **1.5 KB extras** (`21_D1` E-5).
  - `22_D2` M-13 places `DocMetadata` (≈ 0.5 KB, ≈ 50 TB/region) "inside B2's `content_extras_bytes` 1.5 KB line; no new storage line". D1's own extras (links, images, code, raw structured data) already draw on that line.
  - Together with D1's IR overhead (median ×1.16, p75 ×1.57; E-5b), the content-store line needs re-sizing from measured values (REQ-D1-22, REQ-D2-24; `ir_overhead_ratio`, `doc_meta_bytes`).
- **N6. "Unknown" semantics differ by filter.**
  - Explicit filters treat unknown as not satisfied: date and category (`22_D2` D4, D6), and `moderation` (`23_D3` D10).
  - The default query-language filter lets `und` pass (`22_D2` D5).
  - Both are defensible: one filter is explicit, the other inferred by default (INV-20). But INV-15 is scoped to "KE predicates and Websets criteria", and `22_D2` extends it to date and category filters.
  - X2 should write the rule into INV-15/INV-20: *unknown never satisfies an explicit filter; an inferred default filter never excludes unknown.*
- **N7. HLD v1's processing throughput is pre-reuse.**
  - `Y2` §6.2 sizes "parse/extract/classify 88,459 docs/s (30 nodes at peak)". All three notes size the per-document path on 70,579/s mean (91,752 peak) after byte-identical reuse (`21_D1` E-1b).
  - This is a refinement, not a conflict. B2 should derive `extract_per_s` (DI-217).
- **N8. HLD v1's L1 budget has no selection row.**
  - `bud_l1_*` allocates queue 20 + parse 30 + embed batch 60 + commit 30 + publish 60 = 200 s of 300 s (`Y2` §6.2).
  - `23_D3` NFR-2 proposes `bud_l1_select` = 10 s out of the 100 s slack, between parse and embed (admission precedes embedding).
  - B2 adds the row.
- **N9. D3's assumed D2 interface mostly holds, with two gaps.**
  - `22_D2` delivers language + confidence, `t_pub`, category and canonical evidence, with "D3 selects" (D2 D7 ↔ D3 D5).
  - Gap one: `23_D3` §1 lists "`rel=canonical` / hreflang interpretation" as D2's. D2 only uses `hreflang` to invalidate canonical annotations, and D1 records `head.hreflang[]`. Nobody interprets `hreflang` as a language-alternate relation.
  - Gap two: CT-118 is unconsumed (N4).
  - X2 should close OQ-126 against `22_D2` and decide whether `hreflang` alternates matter (for example, for language-aware duplicate election).
- **N10. Register provenance lags** (§1): INV-47, DI-227, DI-228, and the ledger statuses for D1–D3.

**No contradiction was found between the three notes on:**
- the artifact keys: D2 evidence keys on D1's `content_key`, and D3 features reuse the same byte-identical skip;
- the materiality-gated cascade direction;
- the "D1 labels, D3 decides" boundary (`21_D1` D5 ↔ `23_D3` §1);
- the filter-before-collapse rule vs `22_D2`'s per-document metadata agreement (INV-44, INV-50 both bind hydration to the indexed observation).

### 9.4 Risks

| RK | Risk | Mitigation (note) |
|---|---|---|
| RK-067 | A cascade from an extractor change (re-embed ≈ 181k GPU-h; KE re-extraction) | projection-keyed cascades and the gate (`21_D1` D3, D9) |
| RK-068 | A template-profile drift storm after a popular CMS update | per-cluster fallback to C0 (`21_D1` D4) |
| RK-069 | OCR hallucination in numeric tables | document anchoring, P0 agreement, numeric audit (`21_D1` D7) |
| RK-070 | Benchmark-author bias (WCXB, MainWebBench) | own rendered gold, multiple anchors (`21_D1` §8) |
| RK-071 | Under-measured `text_bytes_per_doc` (+34% total cost swing) | v0 measurement (REQ-D1-22) |
| RK-072 | Date quality on the served mix is unmeasured beyond 102 news/blog pages | category conditioning, evergreen controls, v0 measurement (`22_D2` D3, D11) |
| RK-073 | `personal site` precision needs enough pages per host | abstain = out of slice; K1 slice |
| RK-074 | The released format classifier is English-only | rules and kNN for other languages; per-language slice |
| RK-075 | Gazetteer memory grows with the KE | hot/long-tail split; shard by prefix (`22_D2` §12) |
| RK-076 | Excluding undated docs may lose recall vs Exa if Exa imputes dates | OQ-110 probe |
| RK-077 | A self-inflicted eviction wave (challenge pages, CDN errors) | confirmations, challenge exclusion, breaker (`23_D3` D7) |
| RK-078 | Quality models encode pretraining or English bias | per-slice calibration and gates (`23_D3` D9) |
| RK-079 | Without `DocUtilityAggregate`, tiering falls back to priors | OQ-119 (and N3) |
| RK-080 | Canonical churn destabilises Search ids and Monitor seen-sets | incumbency margin; OQ-125 |
| RK-081 | The secondary share exceeds 5% and consumes the quota | measure at S1; re-plan (OQ-123) |
| RK-082 | A selection-quality gap vs Exa's trained signals (Q-31 accepts a gap) | tracked by K1 |
| (synthesis) | The D-stream GPU lines (≈ 170) are unbudgeted in the write pool | N1: B2 adds the rows; until then, C1/C2 tiers stay off |

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream D emitted **76 REQs**: REQ-D1-01…24, REQ-D2-01…26, REQ-D3-01…26. Y4 emits none (no new facts). Part targets are this synthesis's mapping onto meta-plan §7. Part V (document processing) is primary for every row; the other Parts listed are where the REQ is enforced or consumed. O1 ratifies the targets.

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-D1-01 | `ContentDocument` schema: seven sections, visibility, main score, typed blocks | V |
| REQ-D1-02, 04 | read-time renderer over the option matrix; extras from the IR in page order | V, IX |
| REQ-D1-03 | `renderer_version` in the release manifest; pinned reads re-render identically | V, III, VIII |
| REQ-D1-05, 06, 07 | content-addressed key, put-if-absent; definition digest coverage; byte-identical determinism on two architectures | V, VI |
| REQ-D1-08, 09, 10, 11 | WHATWG decoding with provenance; resource guards; materialisation states; conservation (no quality drops) | V |
| REQ-D1-12 | tables, code, lists, math, images as structure | V |
| REQ-D1-13 | content-insufficiency signal; no self-requested renders | V, IV |
| REQ-D1-14 | projections with versions; downstream cascades key on projection hashes | V, VI |
| REQ-D1-15 | span locators and block maps for every content reference | V, VII, IX |
| REQ-D1-16, 17 | PDF tiers (P0 always; GPU tiers background, budgeted); office formats into the IR | V |
| REQ-D1-18, 19 | the extraction release gate; slices and negative controls NC-1…5 | V, XII |
| REQ-D1-20 | template profiles (C1, ≤ 0.5% GPU, per-cluster gate and fallback) | V |
| REQ-D1-21 | ≤ 25 ms mean CPU per HTML document (native core) | V, II, XIV |
| REQ-D1-22 | v0 measurement of text bytes, IR overhead, PDF share and pages into `assumptions.csv` | II, App. H |
| REQ-D1-23, 24 | `includeHtmlTags` allow-list sanitisation; hidden text excluded from compact and standard | V, XII |
| REQ-D2-01, 02 | `DocEvidence` put-if-absent; `DocMetadata` per `(doc_key, obs_id)` with materiality-gated emission | V, VI |
| REQ-D2-03 | `publishedDate` wire rendering (UTC, ms, day precision as midnight) | V, IX |
| REQ-D2-04…09 | date rank table and rules; no text heuristics for non-article formats; provenance; bounds; template suppression; stickiness | V |
| REQ-D2-10 | date filters match only known `t_pub`; labelled discovery estimate | V, IX |
| REQ-D2-11 | `t_mod` with `significant` and the `extended` date fields (C1) | V, IX |
| REQ-D2-12, 13 | document language with thresholds, `und`/`zxx`, secondary set; document side of the query-language filter | V, IX |
| REQ-D2-14, 15, 16 | taxonomy + public mapping as a manifest component; training-free cascade; no GPU stage blocks resolution | V, IX |
| REQ-D2-17 | offline, guarded structured-data parsing with provenance | V |
| REQ-D2-18 | canonical evidence per RFC 6596; D2 never changes `doc_key` or `id` | V, IV |
| REQ-D2-19, 20, 21 | title, author, image and favicon precedence | V, IX |
| REQ-D2-22, 23 | mentions (identifiers + selective gazetteer; no emails or phones); index-query backfill and per-worker cap | V, VII |
| REQ-D2-24 | v0 measurement of date, language, category quality and `doc_meta` bytes | II, App. H |
| REQ-D2-25 | filter-column encodings; hydration of the indexed observation's metadata | VIII, IX |
| REQ-D2-26 | the metadata release gate | V, XII |
| REQ-D3-01, 02, 03 | one verdict per non-identical document version; nothing deleted, all recomputable; identical refreshes reuse the verdict | V, VI |
| REQ-D3-04, 05 | fingerprint per purpose on the main-text projection; three change classes with material-only cascades | V, VI |
| REQ-D3-06 | near-dup index at k = 3 over 10¹¹ with ≤ 1,000 checks per query | V, II |
| REQ-D3-07, 08 | canonical-anchored clusters (no transitive merges); growth caps | V |
| REQ-D3-09 | eligible, unsuppressed, deterministic election with an incumbency margin | V, III |
| REQ-D3-10, 11 | same-host variants never indexed; trusted secondaries; collapse after hard filters | V, VIII, IX |
| REQ-D3-12, 13, 14 | soft-404 verdicts and eviction table; challenges are fetch failures; host breaker | V, IV |
| REQ-D3-15, 16 | host link graph and `HostQuality` daily; mirror detection | V, IV |
| REQ-D3-17 | off-the-shelf quality models as features, per-slice calibration, scalars only | V |
| REQ-D3-18, 19 | safety labels with `moderation` semantics; never-serve via policy suppression | V, IX, XII |
| REQ-D3-20, 21, 22 | daily `TierPlan`, hysteresis, move budgets, quota ± 1%; exposure-corrected utility and exploration floor; GPU-aware admission | V, VIII, II |
| REQ-D3-23 | feedback feeds to F4, C1, C2, idempotent | V, IV, VII |
| REQ-D3-24 | per-doc path ≤ 2 ms CPU and ≤ 10 s p50, measured at v0 | V, II |
| REQ-D3-25 | counterfactual replay gate for every selection-policy change | V, XII |
| REQ-D3-26 | `selection{policy_version, plan_id}` in the release manifest | VIII, III |
