# 22_D2 — Metadata & classification: dates, titles, authors, language, canonical evidence, structured data, document category and entity mentions

**Stream:** D (document processing)
**Ledger rows covered:** D2
**Researched:** 2026-11-29 (`date -u` at writing: 2026-11-29T23:37:05Z; fetches 2026-11-29T23:26:26Z–23:33:31Z; local sample fetched 23:30:26Z–23:30:51Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort as dispatched)
**Depends on notes:** 21_D1 (the `dep:`; CT-D1-01 `ContentDocument`, CT-D1-05 span locators, D2/D3 artifact keys and projections), 15_C1 (soft; landed during this row: `t_disc`, `hint_news_pub`, `hint_lastmod`, CT-C1-04 alias edges, CT-C1-06 host record), Y2 (HLD v1 frame), 11_B1 (§4.1 Search contract and category matrix, D10 clock table), 13_B2 + `docs/design/capacity/`, 14_B3 (INV-1…18; D2 clock registry; D9 FC-1 record), 12_B4 (facets, QC-07/QC-13), 40_H1 (F12, D5 language filter rule), 36_G2 (embedding population), 01_A7, 03_A3 (F7, F10, F11), 04_A4. No D3, F2 or G4 note exists yet (soft consumers; assumptions flagged in Open questions).
**Confidence overall:** medium. The contract obligations (E2) are clear, and the date-precedence design rests on three independent families (the Google and schema.org/OGP/WHATWG vocabularies, an open benchmark, and a 120-page local measurement). The local sample is small and skewed to news and blogs (102 of 120 pages), so its percentages are good to about ±10 points. Exa's metadata and classification internals are **unknown** beyond the contract text and a handful of dated disclosures.

> **Labels.** DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids introduced here: `CT-D2-01…07`, `INV-D2-a…c`, `REQ-D2-01…26`, `OQ-D2-1…9`, `RK-D2-1…5`, `CF-D2-1…3`, `DI-D2-1…7`, `CL-D2-1…16`, `S-D2-01…31`. The coordinator assigns final ids at fold. Facts about Exa are as of 2026-11-29 (Q-20).

---

## 0. Verdict

1. **`publishedDate` is an estimate with a contract, and the hard part is semantics, not parsing.** Exa documents it as "an estimate of the creation date, from parsing HTML content", in UTC, with `00:00:00.000Z` for day-only dates. Its date filters return "only links with a published date after this" (F1). So D2 must estimate **original publication or creation** (`t_pub`, B3's clock), keep the last *significant* modification as a separate clock (`t_mod`), record precision and provenance, and say "unknown" when it does not know. A date-filtered query never matches an unknown date (INV-15, D4).
2. **Signal precedence is family-based and type-conditioned.** On 102 feed-dated news and blog pages, typed structured data (JSON-LD article types, OpenGraph `article:published_time`) was right within a day on 103 of 104 assertions, and no two structured signals disagreed by more than a day. A cascade of page-level declarations covered 85% of pages at 97.7% precision. A heuristic text extractor covered 95% at 97.9% precision (F8, F10). On 18 undated "evergreen" pages, though, the *extensive* heuristic emitted a date for 17. At least four were fabricated: a homepage dated to the fetch day, others dated to random copyright-era strings (F11). HTTP `Last-Modified` matched publication on only 8 of 21 pages. So the design is: declared, typed dates first; independent families must agree for "high" confidence; text heuristics only for article-like categories; per-host template-date suppression; first discovery as an upper bound; and never `Last-Modified` as a publication date (D3).
3. **Two layers keep re-derivation cheap.** Per-observation **evidence** (`DocEvidence`, CT-D2-01) is a pure function of D1's artifact, so a byte-identical refresh reuses it, just as D1's `content_key` is reused. Per-document **resolution** (`DocMetadata`, CT-D2-02) combines the evidence history, C1's discovery hints, a versioned host profile and the KE alias dictionary. It is cheap (well under 1 ms of CPU) and **materiality-gated**: a host-profile or rule change re-emits only documents whose resolved fields actually change (D1, mirroring 21_D1 D3).
4. **Category is a two-axis label (format × source type) mapped to Exa's public categories by a versioned table, and it is computed without training.** Exa's categories are `company`, `people`, `publication`, `news`, `personal site`, `financial report` plus open-string hints (F2). Structured types separate news well (36 of 41 news pages carried a `NewsArticle`-family type) but not blogs (9 of 61 carried `BlogPosting`, 3 were mis-typed as news, 18 had nothing; F15). So C0 is a CPU rule cascade over structured types, D1's layout type, URL and host patterns and a **host profile**, plus exemplar kNN on the document vector for documents G2 embeds anyway. At C1 an off-the-shelf format classifier (a released 140M encoder; 91.8% average and 80.5% worst-class agreement with a 405B labeller, F16) runs only on ambiguous documents: ≈ 6 H100-class GPUs at a 15% ambiguity rate, versus ≈ 41 for every document. No per-page LLM, no linear probes (HD-9; Q-38 B15) (D6).
5. **Language is detected from text, with the declaration as a prior, and the filter rule is two-sided.** The page's `lang` attribute agreed with text detection on 104 of 110 pages. The 6 disagreements were 4 detector failures on pages with no extractable text and 2 misdetections of English technical pages (F17). Google states it ignores `lang` and `hreflang` for language detection (F17). D2 emits a primary language with confidence, a script, a secondary-language set and the declared tag. A document whose language is `und` is never dropped by the query-language filter unless it is confidently another language (D5), which complements H1's query-side confidence rule.
6. **D2 produces evidence for canonical selection, it does not select.** 98 of 120 sampled pages declared a canonical. 84 were self-referential, 13 stripped tracking parameters and 1 pointed cross-host to a mirror (F13). D2 validates each declaration against RFC 6596 (one link only; not to page 1 of a series; not to a redirect source or an error; cross-host allowed but flagged) and Google's exclusions (a canonical carrying `hreflang`, `lang`, `media` or `type` is ignored). It emits the result as the `rel_canonical` column that C1 turns into alias edges. D3 chooses the served URL, and therefore the public `id` (D7).
7. **Entity mentions at full scale are identifiers plus a gazetteer; model NER is F2's selective budget.** Model NER on every processed document would cost ≈ 7,200 CPU cores (CPU pipeline at ≈ 10k words/s) or ≈ 19,000 GPUs (transformer pipeline) (F18). D2's C0 mentions are checksum-validated identifiers (DOI, arXiv, ISBN, ORCID, LEI, ISIN, CVE, tickers in context, repository slugs, profile URLs and domains from outlinks), structured-data entities, authors and publishers, plus an Aho-Corasick scan against a versioned, selective KE alias dictionary. That scan costs ≈ 350 bytes per alias and ≈ 11–21 MB/s per core even in Python (F19). New aliases are back-filled by querying the lexical index, not by rescanning 10¹¹ documents (D9).
8. **The filter-column footprint is small and must agree with hydration.** `publishedDate` (2 bytes, days), flags (1 byte), language (2 bytes) and a category bitmask (4 bytes) use ≈ 9 of B2's 96 RAM bytes per document (`metadata_ram_bytes`; ≈ 0.9 TB per region at 10¹¹). The value a filter tests must be the value the result displays, so metadata columns are derived per `(doc_key, obs_id)` and ride the release that indexes that observation (INV-11; INV-D2-a; D12).

---

## 1. Scope and boundaries

**D2 owns** the transformation *(one committed `ContentDocument` + its observation context) → `DocEvidence`*, and the resolution *(evidence history + discovery hints + host profile + dictionaries) → `DocMetadata` and `MentionSet`*. It also owns the metadata half of the result record: `title`, `author`, `publishedDate`, `image`, `favicon`, plus the internal language, category, canonical evidence, structured-data items and mentions.

| Concern | Owner | D2's interface to it |
|---|---|---|
| HTML/PDF parsing, sections, blocks, raw structured-data blocks, head fields | D1 | consumes CT-D1-01 (`head`, `structured_data[]`, `blocks[]` with `section = metadata`, `layout_type`, `source_format`, `outlinks`, `materialization`); never re-parses bytes |
| URL identity, alias edges, discovery time and hints, host discovery record | C1 | consumes `t_disc_first`, `src_mask`, `hint_news_pub`, `hint_lastmod` and its per-host accuracy (CT-C1-02, CT-C1-06); produces the `rel_canonical` column that C1 turns into alias edges (CT-C1-04) |
| Canonical / served-URL selection, dedup clusters, mirrors, soft-404s, spam, quality, value tier | D3 | D2 supplies canonical evidence, category, language and date confidence as features; D3 decides |
| Filter postings and column layout in the index | G4 | D2 defines the column values and encodings (D12); G4 builds postings and statistics |
| Query-language detection and the filter decision | H1 | D2 defines the document side of the match rule (D5) |
| Claim extraction, structured-data → claims, model NER and relation extraction | F2 | consumes `sd_items` and `MentionSet` via FC-1 artifact keys; model NER runs under F2's ≤ 10% budget, not D2's |
| Entity resolution, alias dictionary content | F3 / F5 | D2 consumes a versioned alias dictionary (CT-D2-05, assumed) and emits candidate mentions only |
| Result hydration (which observation's metadata is shown) | H5 / G5 | D2's `DocMetadata` is keyed by `(doc_key, obs_id)`; hydration reads the row of the indexed observation |
| Metadata evaluation plane | K1 | D2 defines metrics, slices, negative controls and gates (D11); K1 runs them |
| Purges | E5 | `DocEvidence`, `DocMetadata` and mentions are purge-scoped by `url_key` (INV-4) |

**Out of scope:** training any classifier (HD-9); image classification; moderation and safety classifiers (D3/K3); author *identity* resolution (F3).

---

## 2. Requirements

### 2.1 Functional (from the contract; `11_B1` §4.1, §4.2, D10)

- **FR-1 `publishedDate`**: "an estimate of the creation date, from parsing HTML content", ISO 8601 UTC with milliseconds; a day-only date renders `T00:00:00.000Z` (F1). On entity pages and render-on-request documents B1 D10 assigns other clocks; D2 owns the web-document clock only.
- **FR-2 Date filters** `startPublishedDate` / `endPublishedDate` on the publication clock. They are rejected for `company` and `people` (exact). Exa returns "only links with a published date after this" (F1).
- **FR-3 `title`** is required in every result; **`author`** is "If available"; **`image`** and **`favicon`** are optional URLs (03_A3 F11).
- **FR-4 Query-language filtering**: by default, results are limited to the language detected in the query (since 2025-11-05; F3). D2 must supply a document language.
- **FR-5 `category`** routing and slices: `news`, `personal site` and `financial report` are web-index slices; `publication` is fused with a dedicated index; `company` and `people` route to entity indexes; other strings are hints; `tweet` is a 400 (B1 §4.1 matrix; F2).
- **FR-6 Snapshot**: "title, author, date, text, highlights and summary all come from that version" (`11_B1` §4.9). Metadata is therefore per observation version, not only per URL.
- **FR-7 Entity mentions for F2** (ledger row text) and entity links joined onto web documents at read time (`11_B1` §4.10).

### 2.2 Non-functional

| # | Requirement | Source |
|---|---|---|
| NFR-1 | Evidence throughput ≥ 91,752 docs/s at peak (70,579 mean), the D1 population after byte-identical reuse | `21_D1` E-1b |
| NFR-2 | CPU ≤ 3 ms mean per document for evidence + resolution, inside B2's `classify_cpu_ms` = 5 ms (shared with D3's quality and spam classifiers) | `13_B2`; §3 |
| NFR-3 | Inside `bud_l1_parse` (30 s p50 for parse + extract + classify, including queueing); news must not wait on any GPU stage | `13_B2` §4.4; Exa news "searchable within minutes" (F4) |
| NFR-4 | Deterministic: same inputs and versions → byte-identical evidence and metadata (INV-2) | `14_B3` |
| NFR-5 | Every resolved field names its evidence family and a locator (INV-5) | `14_B3` |
| NFR-6 | Stable: a document's `t_pub` and category do not flap across refreshes without new evidence | Monitors and filters (§7.1) |
| NFR-7 | Filter columns ≤ 12 bytes per document of the 96-byte RAM budget | `metadata_ram_bytes` |

---

## 3. Numbers

Design point (Q-23) unless stated. Worksheet ids are cited where they exist.

| # | Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|---|
| M-1 | Documents needing evidence | 70,579 mean · 91,752 peak | docs/s, after byte-identical reuse | E5 | evidence reuses D1's key (D1) | `21_D1` E-1b; `stage_parse_per_s` 88,459 |
| M-2 | C0 CPU at the 3 ms target | ≈ 212 vCPU mean · 275 peak | vCPU | E5 | native, single pass over D1's IR | NFR-2 |
| M-2b | A Python-class stack (heuristic date library 4.6 ms mean + generic metadata extractor 13.4 ms mean, each re-parsing HTML) | ≈ 1,270 vCPU | vCPU | E5 on local timing (F20) | read D1's IR; never re-parse | F20 |
| M-3 | Language ID | 0.04 ms mean (n-gram profile detector, ≤ 20k chars); 38–94 µs (fastText-class, `40_H1` F12) | per doc | E5 / E4 | ≈ 3–7 vCPU in total: free | F17, F20 |
| M-4 | Model NER on every document | ≈ 7,200 cores (CPU pipeline, 10,014 words/s) · ≈ 19,200 GPUs (transformer pipeline, 3,768 words/s) | at ≈ 1,025 words/doc (`tokens_per_doc` 1,333 ÷ 1.3) | E5 on E4 | excluded at C0; F2-selective only (≈ 905 cores on 8,846 docs/s) | F18; `stage_ke_extract_per_s` |
| M-5 | Gazetteer scan | 842 MB/s of main text (11.9 KB/doc measured mean) → ≈ 77 cores at 11 MB/s (Python, 4M aliases) · ≈ 8 at 100 MB/s (native, assumed) | cores | E5 measured / assumed | C0 for every document | F19 |
| M-5b | Alias automaton memory | ≈ 348 B/alias → 3.5 GB at 10⁷ · 35 GB at 10⁸ | per worker process | E5 measured | selective dictionary ≤ 10⁷ aliases per worker (D9) | F19 |
| M-6 | Format classifier (140M encoder, 512 tokens) on every document | ≈ 41 H100-class GPUs ≈ $206k/month | GPUs at MFU 0.25 | E5 on E4 | C1 only, ambiguity-gated | F16; `gpu_peak_flops`, `gpu_usd_h` |
| M-6b | …on the ambiguous 15% only | ≈ 6 GPUs ≈ $31k/month | GPUs | E5 (15% is a PROPOSED planning value) | `fmt_classifier_fraction` (new assumption) | §7.3 |
| M-7 | Exemplar kNN on document vectors | ≈ 4.1×10⁷ FLOP/doc (20 labels × 10³ exemplars × 1,024 dims) → ≈ 17 vCPU on 20,668 embedded docs/s | vCPU at 50 GFLOP/s/core (E5) | E5 | free C0 refinement for embedded documents | `stage_embed_docs_per_s`; `36_G2` |
| M-8 | Filter columns in RAM | 9 B (date 2 · flags 1 · language 2 · category bitmask 4) of 96 B → ≈ 0.9 TB per region at 10¹¹ | bytes per served doc | E5 | encoding (D12) | `metadata_ram_bytes` |
| M-9 | Structured data on the web | 51.25% of 2.39×10⁹ pages; JSON-LD 34.9%, microdata 24.0%, RDFa 2.1% of pages | Common Crawl, Oct 2024 (≠ our served mix) | E4 | JSON-LD + microdata at C0; RDFa at C1 | F14 |
| M-10 | Date coverage, local sample | typed structured 56% · OG 46% · any declaration or URL 85% (97.7% precise) · heuristic library 95% (97.9% precise) | 102 feed-dated news/blog pages, 35 hosts | E5 measured | precedence (D3) | F10 |
| M-11 | Heuristic dates on undated pages | extensive mode 17 of 18 emitted; fast mode 13 of 18 | 18 evergreen pages | E5 measured | category-conditioned heuristics (D3) | F11 |
| M-12 | Benchmark date accuracy | fast P 0.924 · R 0.929 · A 0.863; extensive P 0.908 · R 0.993 · A 0.903 | 1,000 pages "containing identifiable dates" | E4 | ≈ 7–10% residual error even on dated pages | F8 |
| M-13 | `DocMetadata` bytes | ≈ 0.5 KB compressed (title, author list, canonical evidence, image, dates, language, category, capped `sd_items` subset) → ≈ 50 TB per region at 10¹¹ | per served doc | E5 | inside B2's `content_extras_bytes` 1.5 KB line; no new storage line | `content_extras_bytes` |

**What the numbers say.** D2's CPU is small *if* it reads D1's IR instead of re-parsing HTML (≈ 212 vs ≈ 1,270 vCPU). Model-based steps are either free because the vectors already exist (exemplar kNN) or cheap because they are gated (format classifier). The one thing that does not fit is model NER on every page, which is why mentions split between D2 (identifiers, gazetteer) and F2 (selective models).

---

## 4. Interfaces

| Contract | Direction | Semantics |
|---|---|---|
| **CT-D1-01** `ContentDocument` | D1 → D2 (consumed) | `head`, `structured_data[]` (raw, capped), `blocks[]` (sections incl. `metadata`, headings, `time`-bearing inline runs), `outlinks[]`, `layout_type`, `source_format`, `materialization`, `context{url_key, final_url, …}` |
| **CT-B3-10** `ObservationCommitted` | E1 → D2 (consumed) | `obs_id`, `url_key`, `t_fetch`, `generation`, a header subset (`Content-Language`, `Last-Modified`, `Link: rel=canonical`), the redirect chain |
| **CT-C1-02 / CT-C1-06** URL registry + host record | C1 → D2 (consumed) | `t_disc_first`, `src_mask`, `hint_news_pub`, `hint_lastmod`, per-host lastmod accuracy |
| **CT-D2-01** `DocEvidence` (derived column `doc_evidence`) | D2 → D2 resolution, K1 | per observation; key `H(evidence_def_digest, content_key, H(header subset, redirect chain))`; immutable; reused on byte-identical refresh |
| **CT-D2-02** `DocMetadata` (derived column `doc_meta`) | D2 → G4 (filter columns), H5 (hydration), D3, C2, F2 via FC-1, Snapshot | per `(doc_key, obs_id)`; resolved fields with confidence, precision and provenance; materiality-gated emission |
| **CT-D2-03** `MentionSet` (derived column `mentions`) | D2 → F2 (FC-1 artifact key), F3, H5 entity-link joins | candidate mentions with CT-D1-05 locators, scheme-validated identifiers and dictionary candidates |
| **CT-D2-04** `HostProfile` | D2 → D2 resolution, D3, C2, K2 | per host, recomputed on a table cut `V`; template dates, title-suffix patterns, host-type distribution, favicon, author diversity; versioned |
| **CT-D2-05** Alias dictionary (assumed) | F3/F5 → D2 (consumed) | `{dict_version, ke_cut, aliases[{alias_norm, entity_ids[≤ k], prior, ambiguity}]}`; selective (D9) |
| **CT-D2-06** Category taxonomy + public mapping | D2 → H1 (hint matching), G4, K1; a **release-manifest component** | `{taxonomy_version, labels, public_category → label predicate, hint aliases}`; pinned reads reproduce slices |
| **CT-D2-07** Metadata definition registry | D2 → control plane, K1 | `{definition_digest(evidence rules, date grammar, LID model id, classifier ids, guards), eval report id}`; activation is a gated desired generation (INV-12) |
| **CT-B3-04** FC-1 | D2 contributes `t_pub` and the artifact keys of `doc_meta`, language, class labels and `mentions` | already in B3's record shape (`14_B3` D9); re-emitted only on a material change (D1) |
| **CT-016** model gateway | D2 → write GPU pool (C1 format classifier only) | reservations charged to the crawl class (INV-6) |

---

## 5. Data model

```
DocEvidence                                      -- one per (evidence definition, content_key, header/redirect context); immutable
  evidence_key        = H(evidence_def_digest, content_key, context_digest)
  dates[]             {family: sd_typed | sd_untyped | og | meta_named | microdata | citation | time_elem |
                               byline_text | url_path | http_last_modified,
                       role: published | modified | unknown,
                       value_raw, value_utc?, local_date, tz: offset | floating | none,
                       precision: year | month | day | minute | second,
                       sd_type? (e.g. NewsArticle), locator (block_id | sd_item idx | header), label_text? ("Updated")}
  titles[]            {family: sd_headline | og_title | twitter_title | title_tag | h1_main | pdf_meta | url_slug, text, locator}
  authors[]           {family: sd_author | meta_author | article_author | rel_author | byline_text | citation_author | dc_creator,
                       name, kind?: person | organization, profile_url?, locator}
  images[]            {family: og_image | twitter_image | sd_image | first_main_figure, url_abs (http/https only), w?, h?}
  icons[]             {rel, href_abs, sizes?}
  lang                {detected{code, script, score, model_id}, secondary[{code, share}], declared{html_lang, og_locale,
                       content_language_header}, text_chars_used}
  canonical           {declared[{href_abs, source: link_elem | http_link | og_url | sd_url, attrs_flags}],
                       status: self | same_host_other | cross_host | invalid(reason) | none}
  sd_items[]          {kind: json_ld | microdata | rdfa | opengraph, type[], props{subset}, dom_position, parse: ok | repaired | failed}
  cat_signals         {sd_types[], og_type, layout_type (D1), source_format (D1), url_pattern_ids[], host_type_hint?,
                       citation_meta: bool, feed_like: bool, homepage: bool, form_hints[]}
  ident_mentions[]    {scheme: doi | arxiv | isbn | issn | orcid | lei | isin | cve | ticker | cik | repo | profile_url | domain,
                       value_norm, valid_checksum?, locator}
  guards              {sd_bytes, sd_nodes, tripped?}

DocMetadata                                      -- one row per (doc_key, obs_id); the served metadata of that observation
  meta_key            = H(resolution_def_digest, evidence_key, history_digest, host_profile@v, disc_hints_digest)
  title               {text, source_family, suffix_stripped: bool}
  authors[]           {name, kind, profile_url?, source_family}    -- `author` (compat) = render(authors)
  t_pub               {value_utc | unknown, precision, confidence: high | medium | low, families[], rule_id, sticky_since_obs?}
  t_mod               {value_utc | unknown, significant: bool, families[]}      -- extended only
  language            {primary | und, confidence, script, set[], declared, rule_id}
  category            {format_labels[{label, p}], source_type{label, p}, public_mask (bitmask), provenance[stage], abstain: bool}
  canonical_evidence  {chosen_declared?, status, conflicts[]}                   -- D3 selects the served URL
  image?, favicon?    {url_abs, source_family}
  sd_summary          {types[], ids{doi?, isbn?, …}}                            -- full items stay in DocEvidence
  material_hash       = H(served fields)                                        -- drives re-emission (D1)

MentionSet                                       -- one per (mention_def, evidence_key, dict_version)
  mentions[]          {locator (CT-D1-05), surface, kind: identifier | alias | sd_entity | author | publisher,
                       scheme?/value?, candidates[{entity_id, prior}] (≤ k), ambiguity, section}

HostProfile                                      -- one per (host_key, profile_version, table cut V)
  template_dates[]    {local_date, page_share}     -- a date on ≥ θ of the host's pages is template, not publication
  title_affixes[]     {affix, side, share}         -- e.g. " | Site Name"
  host_type           {news_outlet | personal | company | academic | government | platform_ugc | docs | commerce | other, p}
  author_diversity, feed_present, sd_type_mix, favicon_url, lastmod_accuracy (from C1), stats_window
```

**Rules.**
- `DocEvidence` is a pure function of D1's artifact and the header context. It never reads the host profile, the dictionary or history, so it is reused on every byte-identical refresh (D1).
- `DocMetadata` is keyed per `(doc_key, obs_id)`. Hydration and filter columns read the row of the observation the release indexed (INV-11; D12).
- `unknown` is a value, not a missing field. No resolver substitutes the fetch time, `t_disc` or "now" for an unknown `t_pub`, except under D4's bounded feed rule, which is recorded as its own family.

---

## 6. Design: the pipeline

```
ObservationCommitted + content_doc (D1) ─▶ [E1 evidence: head · sd parse (guarded) · date grammar over the metadata
   section, near-title blocks and time elements · URL date patterns · titles/authors/images/icons · LID on the main
   projection · canonical validation · category signals · identifier detectors] ─▶ doc_evidence (put-if-absent)
        │
        ├─▶ [R resolution, per (doc_key, obs_id)]: + previous DocMetadata of the doc (stickiness) + C1 hints (t_disc_first,
        │     hint_news_pub, hint_lastmod with host accuracy) + HostProfile@v + taxonomy@v
        │     → t_pub / t_mod · title · authors · language · category stages A–C · canonical evidence · image · favicon
        │     → doc_meta (put-if-absent); emit to G4 / FC-1 / D3 only if material_hash changed
        ├─▶ [M mentions]: identifiers (from evidence) + gazetteer scan (dictionary@v) + sd entities + authors → mentions
        └─▶ [C1 tier] ambiguous category → format classifier via CT-016 (background; never blocks R)

Periodic: HostProfile builder over table cut V (per host, sampled) ─▶ profile@v+1 ─▶ re-resolve affected docs (cheap R only)
```

1. **Evidence (E1).** One pass over D1's IR: no byte re-parse and no network. Structured-data blocks are parsed offline with size and node guards (§7.5). The date grammar runs on three places only: D1's `metadata` section, blocks within a few positions of the main title, and `time` elements. That is where bylines live, and running it on body text is what fabricates dates (F11). Language ID runs on D1's main-text projection (≤ 20k characters) and on the title. Identifier detectors run over the main-text projection and the outlinks.
2. **Resolution (R).** Pure, CPU-only and cheap. It reads the document's previous `DocMetadata`, so the date is sticky (§7.1), plus C1's hints and the host profile. It writes a row per `(doc_key, obs_id)`. If `material_hash` equals the previous row's, the row is a pointer and **nothing downstream is re-emitted**.
3. **Mentions (M).** The identifier mentions come straight from evidence. The gazetteer scan reads `dictionary@v`. A dictionary upgrade does not rescan the corpus (D9).
4. **Host profiles.** Built on a table cut from a sample of each host's resolved evidence (≤ 1,000 recent documents per host, PROPOSED). A new profile version re-runs only R for that host's documents, gated by `material_hash`.
5. **C1 tier.** Documents whose category stages A–C abstain or disagree are queued for the format classifier through CT-016. When the label returns, R re-resolves the document in the background. The first answer is never delayed.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Dates: what the clock means, and the precedence that estimates it

**Mechanism: semantics first.** Exa's field is a *creation* estimate (F1). schema.org defines `datePublished` as "Date of first publication or broadcast". OpenGraph separates `article:published_time` ("first published") from `article:modified_time` ("last changed") (F7). Google says its byline date is when a page "was updated or published", and that it "doesn't depend on a single date factor because all factors can be prone to issues" (F5). So we keep two clocks. **`t_pub`** is the original publication or creation estimate; it backs `publishedDate`, the date filters and L0. **`t_mod`** is the last *significant* modification; it is an `extended` field, and a recency prior may use `max(t_pub, t_mod)` (H's choice).

**Families, in precedence order** (each emits `(role, value, precision, locator)`; precision is kept):

| Rank | Family | Example | Trust and caveats (evidence) |
|---|---|---|---|
| 1 | **Typed structured** | JSON-LD `datePublished` on `Article`/`NewsArticle`/`BlogPosting`/`ScholarlyArticle`/…; microdata `itemprop=datePublished`; `citation_publication_date` | 56/57 correct ±1 d locally (F10). A `datePublished` on `WebPage`, `WebSite` or `Organization` is rank 3, because CMS plugins stamp page-creation dates there (Wikipedia's JSON-LD says 2001 for a page last edited in 2026, F11) |
| 2 | **OpenGraph article** | `article:published_time` | 47/47 correct ±1 d (F10) |
| 3 | **Named meta and untyped SD** | `date`, `pubdate`, `DC.date.issued`, `parsely-pub-date`, `sailthru.date`; `WebPage.datePublished` | 17/18 correct (F10); long tail of CMS idioms |
| 4 | **Labelled byline text** | "Published 4 Feb 2019", "Updated …" in the `metadata` section or near the title | Google's own guidance format (F5); the label sets the role |
| 5 | **`time` elements in metadata blocks** | `<time datetime="2026-11-29T10:00">` | 56/59 correct when present (F10); a `datetime` without an offset is *floating* local time (WHATWG, F7) |
| 6 | **URL path date** | `/2026/11/29/…`, `/20261129/` | 34/34 correct when present (F10); month-name forms (`/2026/Nov/29/`) need the grammar |
| 7 | **Discovery-bounded estimate** | `hint_news_pub` from a news sitemap or feed; else `t_disc_first` when the URL came from a fresh-only source | C1's high-trust fast path (`15_C1` F6, D11); an *upper bound*, never an estimate for long-tail URLs |
| — | **Never a publication date** | HTTP `Last-Modified`; sitemap `lastmod` | `Last-Modified` matched only 8/21 (F10); `lastmod` is a *modification* hint that Google uses only if "consistently and verifiably" accurate (F6). Both feed `t_mod` evidence only, weighted by C1's per-host accuracy |

**Resolution rules** (the `rule_id` is recorded on every value):
1. **Role first.** Only `published` evidence feeds `t_pub`. `modified` evidence feeds `t_mod`. Unlabelled text dates count as `published` only for article-like categories.
2. **Agreement sets confidence.** `high` = two independent families agree within one day (independence: ranks 1–3 count as one family when they come from the same CMS block, e.g. a JSON-LD graph and OG tags emitted together). `medium` = one rank-1/2 family. `low` = ranks 3–7 alone. Locally, no two structured signals disagreed by more than a day on 48 pages that had two or more (F10), so *disagreement is a red flag*, not routine noise.
3. **Bounds.** `t_pub ≤ t_disc_first + ε` and `t_pub ≤ t_fetch_first + ε` (ε = 1 day, for time zones). A future date is rejected (Google: "Don't specify future dates", F5). A floor of 1990-01-01 (PROPOSED) applies except for `ScholarlyArticle`, `citation_*` and archive hosts, which carry older true dates.
4. **Template suppression.** A date that appears on ≥ θ of a host's sampled pages (θ PROPOSED 0.3) is a template date (a CMS default, a footer build stamp). It is dropped unless a typed family confirms it.
5. **Category conditioning.** For non-article categories (homepage, product, listing, docs, repository, profile), ranks 4–6 are not used. `t_pub` comes only from typed structured data, otherwise it is `unknown`. This is what stops the fabrications in F11: a heuristic library's extensive mode dated a homepage to the fetch day, and three more homepages and product pages to arbitrary strings.
6. **Stickiness.** Once a document has `t_pub` at `medium` or `high`, a later observation changes it only if (a) new evidence of equal or higher confidence disagrees by more than a day **and** (b) the main-text projection changed beyond the D1 materiality threshold, so the URL now carries new content (a recycled URL). Otherwise the old value stays, and the disagreement is counted (`date_flap_suppressed`). Without this, date filters and Monitor windows become nondeterministic across refreshes (FD-2).
7. **Time zones and precision.** A value with an offset converts to UTC. A floating or date-only value keeps its local date and renders `T00:00:00.000Z` with `precision = day`. Exa's format does exactly this for day-only dates (F1). We never shift a floating date by a guessed zone. Locally, about 2% of values differed from the feed by exactly one day, which is the zone effect (F10).
8. **Freshness spam.** A `dateModified` later than the previous observation's, on a document whose main-text projection hash did not change, is `t_mod.significant = false`. Sitemap `lastmod` is judged the same way (Google's "verifiably accurate" test, F6). This removes the payoff from bumping dates daily.

**Invariant.** INV-7 (`t_pub` is B3's registered clock; every value names its family and precision), INV-15 (unknown is unknown), INV-2 (resolution is a pure function of inputs ≤ the cut), INV-D2-b (stickiness: below).
**Decision.** D2, D3, D4.

### 7.2 Two layers, three version axes, and the cascade they prevent

**Mechanism.** D2's outputs depend on four things that change on different clocks. The page bytes change per observation. Our extraction rules change per release. Host profiles change weekly. The KE dictionary changes per KE cut. If everything were one artifact keyed on all four, a weekly host-profile rebuild would re-key every document of the host, re-emit FC-1 and re-run F2's claim extraction downstream. That is the same cascade D1 guards against (`21_D1` D3). So:
- **Evidence** keys on `(evidence_def, content_key, header context)`. It is reused on byte-identical refreshes, which are ≈ 20% of fetches (`21_D1` E-1b).
- **Resolution** keys on `(resolution_def, evidence_key, history_digest, host_profile@v, hints)`. It costs ≪ 1 ms, so recomputing it is cheap. *Emitting* it is what costs money downstream. Emission is therefore gated on `material_hash` over the served fields: a profile rebuild that changes nothing for a document writes a pointer and emits nothing.
- **Mentions** key on `(mention_def, evidence_key, dict_version)`. A dictionary bump does **not** re-key existing mention sets (D9).

**Invariant.** INV-2 (one selected output per key; schedule independence: the history input is "the previous `DocMetadata` in generation order", so replay in generation order reproduces it), INV-12 (a new definition activates as a desired generation), INV-24 (no expensive re-derivation below threshold).
**Decision.** D1.

### 7.3 Category: taxonomy, cascade, and mapping to Exa's public categories

**Taxonomy (CT-D2-06, versioned).** Two axes, because the public categories mix them. `news` and `financial report` are about the *format* of a document. `personal site` is about the *source*. `company` and `people` are about which *entity* a page describes.
- **Format** (multi-label, ≤ 32 labels): news article · blog post · academic paper · financial filing/report · company or organisation page (home, about) · person profile · product page · documentation · code repository · Q&A/forum · listing/index · legal/government record · reference/encyclopedia · event · job posting · recipe · video/podcast page · social post · other. This is aligned with WebOrganizer's 24 formats (F16) and D1's 7 structural layout types.
- **Source type** (per host, from `HostProfile`): news outlet · personal · company · academic/publisher · government · UGC platform · documentation site · commerce · other.

**Public mapping (a release component, so pinned reads reproduce slices):**

| Public category | Predicate over D2 labels | Served by (B1 §4.1) |
|---|---|---|
| `news` | format = news article, or (source = news outlet and format ∈ {article-like}) | web-index slice (G4 bitmask) |
| `personal site` | source = personal and format ∈ {blog post, person profile, about, article-like} | web-index slice |
| `financial report` | format = financial filing/report (EDGAR forms, annual and quarterly reports, earnings releases and transcripts) | web-index slice |
| `publication` | format = academic paper; plus the publication entity join | dedicated index fused with web (view d); D2 labels the web side |
| `company`, `people` | format = company/organisation page or person profile → **input to F (KE ER)**, not a web slice | entity indexes (view d) + entity pages (view a) |
| hint strings, `pdf`, `github` | H1 matches the string against label names and aliases (and `source_format = pdf`, host `github.com`) as a **ranking hint** | soft (exact behaviour: a hint) |

**Cascade (no training; HD-9, Q-38 B15).**
- **Stage A, CPU rules, every document (≤ 0.5 ms).** Structured types (`NewsArticle`→news; `ScholarlyArticle` or `citation_*` meta → academic; `Product`/`Offer` → product; `ProfilePage`/`Person` as main entity → profile; `SoftwareSourceCode` → repository; `FAQPage`/`QAPage` → Q&A; `JobPosting`, `Event`, `Recipe`); `og:type`; D1's `layout_type`; `source_format`; a curated URL-pattern registry (repository paths, preprint abstract pages, filing archives, profile-URL shapes); the homepage test (path depth 0). Each rule emits a label with a weight, or abstains.
- **Stage B, host prior (from `HostProfile`).** The host-type distribution and the per-host label mix. This is what rescues blogs. Locally, 18 of 61 blog posts carried no structured type and 3 were typed as news (F15), but their hosts are single-author, feed-publishing personal sites. Combination is a fixed rule with recorded weights (scalar tuning is allowed by Q-38 B15).
- **Stage C, exemplar kNN on the document vector**, for the ≈ 20,668 docs/s that G2 embeds anyway. A labelled exemplar set (≤ 10³ per label, versioned config like H1's exemplar index) and cosine kNN cost ≈ 17 vCPU in total (M-7). This is not training: exemplars are data, and the model is G2's off-the-shelf encoder.
- **Stage D (C1), the off-the-shelf format classifier**, on documents where A–C abstain or the top two labels' margin is below τ. It is a released 140M encoder distilled by its authors from a 405B model's labels: 91.8% average and 80.5% worst-class agreement on confident labels, 88.9% without URL features (F16). It is English-trained, so non-English documents stay on A–C. Its cost is ≈ 6 GPUs at a 15% ambiguity rate (M-6b). Using a released fine-tuned model is "off the shelf" in the same sense as G2's encoder; we do not train it.
- **Never** a per-page generative LLM on the write path. LLM labels exist only as K1 gold (D11).

**Why category is a filter input and must be precise.** A `news` filter that returns a product page is a visible defect, whereas a missing label only costs recall. So the public mask includes a label only above a precision-calibrated threshold per label (set by K1 on gold). Abstain means "not in the slice".

**Invariant.** INV-20 (an inferred category never relaxes an explicit filter; a hint is soft), INV-3 (taxonomy and mapping change only through a manifest), HD-9.
**Decision.** D6.

### 7.4 Language: document side of the query-language filter

**Mechanism.** Detection runs on the main-text projection, which removes navigation chrome in other languages, plus the title. The model is an n-gram or fastText-class identifier. Candidates were compared on cost and coverage (F17): 101 to 1,665 languages; tens of microseconds per document. Output: primary language, a confidence, a script, and a secondary set for mixed pages (any language with ≥ 20% of characters, PROPOSED). The declared `lang`, `og:locale` and `Content-Language` are recorded and used only as a prior. Google says it does not use them for detection (F17). Locally they agreed with detection 95% of the time, and the disagreements were detector failures, not wrong declarations (F17). The rule:
- text ≥ 200 characters and confidence ≥ τ_doc (per language, FineWeb2-style thresholds in [0.3, 0.9], F17) → the detected language;
- else, if the declared tag is present → the declared language, at `medium`;
- else → `und`.

**The filter rule (two-sided, with H1 D5).** H1 applies query-language filtering only when the query is long and confident. On the document side, a document **matches** a query language `q` if `q ∈ language.set`, or if `language.primary = und`. A document is excluded only when it is confidently another language. Language-neutral formats (code repositories, data files) are `zxx` and always match. Fidelity note: Exa says results come back "only in that language" (F3). Keeping `und` documents is a recall-preserving compatible delta, logged as CF-D2-1.

**Invariant.** INV-20 (no inferred field narrows an explicit filter); INV-8 (`language.reason` on every value).
**Decision.** D5.

### 7.5 Structured data and canonical evidence: parse offline, trust nothing, keep provenance

**Mechanism.** About half of crawled pages carry structured data. JSON-LD is on ≈ 35% of pages and microdata on ≈ 24% (F14), and both are publisher self-assertions.
- **Parsing is deterministic and offline.** JSON-LD is parsed as JSON, with bounded repairs: HTML-entity unescape, stripped comment and CDATA wrappers, trailing commas, multiple top-level values. `@graph` is flattened. Remote `@context` URLs are **never** dereferenced: schema.org is a built-in context, others are recorded as `unknown_context`. That gives determinism (no network, INV-2) and safety (no fetch triggered by page content, DI-061). Microdata follows the WHATWG item algorithm. RDFa Lite is C1. Guards cap bytes per block (256 KB PROPOSED), nodes and depth; a tripped guard is a recorded state. Locally 1 of 71 JSON-LD pages had a parse failure (F14).
- **Normalisation keeps a subset.** Only the types downstream consumers use are kept: article family, Organization, Person, Product/Offer, Event, JobPosting, Place/PostalAddress/GeoCoordinates, ScholarlyArticle, SoftwareSourceCode, BreadcrumbList, FAQ/QA, VideoObject, PodcastEpisode, Dataset. Each item keeps its `dom_position` so F2's claims can cite it (INV-5).
- **Self-asserted data is evidence with a source, never truth.** F2/F4 weigh it. D2 only flags *inconsistency with the visible page*: a structured date with no visible counterpart, a headline sharing no tokens with the H1. Google requires the visible and structured values to match (F5).

**Canonical evidence.** Candidates come from the `link rel=canonical` element, the HTTP `Link` header, `og:url` and the structured-data `url`/`mainEntityOfPage`. Validation:
- RFC 6596: one canonical per resource; the target must be a duplicate or superset; avoid redirect sources, chained canonicals, error targets, and page 1 of a paginated series (F13);
- Google: annotations carrying `hreflang`, `lang`, `media` or `type` are ignored (F13);
- relative targets resolve against `base_href`;
- a canonical set by JavaScript is recorded only from the rendered observation and flagged.

Output: `status ∈ {self, same_host_other, cross_host, invalid(reason), none}`. This is the `rel_canonical` column that C1 turns into `rel_canonical_observed` alias edges (`15_C1` CT-C1-04). D3 selects the served URL, so the public `id` (which B1 sets to the canonical URL) is a D3 decision built on D2's evidence and content verification. Locally, 13 of 14 non-self canonicals only stripped tracking or cookie parameters, and one pointed cross-host to a mirror domain (F13).

**Invariant.** INV-2 (offline, deterministic parsing), INV-5 (item provenance), INV-9 by way of D3 (ids stable; D2 never changes an id itself).
**Decision.** D7, D8.

### 7.6 Entity mentions: cheap precise anchors for everyone, models for the selected few

**Mechanism.**
1. **Identifiers** are found with a regular grammar plus checksum validation where one exists (ISBN-10/13, ISSN, LEI's ISO 17442 mod-97, ISIN's Luhn, ORCID's mod 11-2). They cover DOIs, arXiv ids, CVE ids, SEC CIKs, tickers only in an exchange context (`NASDAQ: AAPL`, `$AAPL` within a finance-labelled page), repository slugs, profile URLs, and outlink domains (`company ↔ domain` is F3's strongest blocking key, DI-102). These resolve exactly and are close to 100% precise.
2. **The gazetteer** is an Aho-Corasick automaton over a **selective** alias dictionary from the KE (CT-D2-05). It holds aliases with low ambiguity or high prior: company names and brands, notable people, places with qualifiers. Matching uses word boundaries, case policy per alias, and an ambiguity count. Cost: ≈ 348 B per alias and 11–21 MB/s per core in Python at 0.1–4M aliases (F19), so ≈ 77 Python cores or ≈ 8 native cores for the whole stream (M-5). Ten million aliases per worker fits in ≈ 3.5 GB; 10⁸ does not (M-5b). The dictionary is therefore sharded by prior: a hot dictionary on every worker, plus a long-tail dictionary applied only to F2-selected documents.
3. **Structured-data entities, authors and publishers** come from evidence: `Organization`, `Person`, `author`, `publisher`.
4. **Model NER** (an off-the-shelf CPU pipeline, or a compact zero-shot encoder such as GLiNER, F18) runs **only** on F2's selected ≤ 10% of documents, inside F2's budget. On every document it would need ≈ 7,200 cores or ≈ 19,200 GPUs (M-4).

**Backfill without rescans.** When the KE adds an alias, its mentions in existing documents are found by a **lexical index query** for the alias phrase, restricted to the live release (G1 postings already exist). The hits are re-matched and appended as a mention delta keyed `(dict_version, doc_key)`. A full rescan of 10¹¹ documents is never the backfill path. Mentions in documents not served (pre-selection, FC-1 only) are caught by the normal refresh sweep.

**Privacy.** Emails and phone numbers are not mention kinds. Personal contact data is not harvested into the mention stream (Q-10 spirit; D3/K3 own PII policy). Profile URLs are kept, because they are public identifiers that F3 needs.

**Invariant.** INV-5 (every mention has a CT-D1-05 locator), INV-6 (model NER charged to F2's owner), INV-4 (mentions are purge-scoped).
**Decision.** D9.

### 7.7 Title, author, image, favicon

- **Title.** Locally, 67% of `<title>` tags contained a separator, typically a site-name suffix, and `og:title` differed from `<title>` on 70% of pages that had both (F12). Precedence: the JSON-LD `headline` or `og:title` when it shares ≥ 50% of its tokens with the main H1 (PROPOSED); else `<title>` with the host's learned affix stripped (`HostProfile.title_affixes`, or `og:site_name`); else the H1; for PDFs, the document metadata title, then the first heading; last, the URL slug. `title` is required by the contract, so a slug fallback is marked `source_family = url_slug`. Entity pages take their title from the KE renderer.
- **Author.** Coverage was 53% from JSON-LD, 37% from meta tags, and 70% when byline heuristics are included (F12). Precedence: typed structured authors (Person over Organization), `citation_author` (ordered, for papers), then meta, then a byline in the `metadata` section ("By …"). Values that equal the site name, or a publisher rather than a writer, are demoted to `publisher`. The compat `author` string joins up to 3 person names with ", " (PROPOSED; Exa's multi-author format is unknown, OQ-D2-4). The full list with profile URLs goes to F2/F3.
- **Image.** `og:image`, then `twitter:image`, then the structured `image`, then the first main-content figure from D1. Only absolute http(s) URLs; tracking pixels are excluded (< 32 px when dimensions are declared).
- **Favicon.** A host-level value (`HostProfile.favicon_url`) from `link rel=icon` / `apple-touch-icon` on the host's pages, falling back to `/favicon.ico`. D2 never fetches it (C4 may, as an ordinary fetch).

**Invariant.** INV-5, INV-18 (wire shapes exact).
**Decision.** D10.

### 7.8 Adversarial and untrusted metadata

Metadata is the most spammable part of a page, because it is invisible to readers. Attacks and their controls:
- **Date freshness spam** (bumping `dateModified` or `lastmod`) → the projection-hash test (§7.1 rule 8).
- **Back-dating or future-dating** → the bounds (rule 3) and stickiness (rule 6).
- **Fake author or organisation claims** → kept as evidence with a source; F4's trust policy weighs them; D2 never asserts identity.
- **Category stuffing** (a product page typed as `NewsArticle` to enter the news slice) → per-label precision thresholds, host-type disagreement, K1's slice audits.
- **Structured-data bombs** → guards (§7.5).
- **Cloaked structured data** (values that disagree with visible text) → `sd_visible_mismatch` flag for D3.

D2 labels; D3 decides whether to serve and at which tier (D1's "fidelity, not filtering" stance carries over).

---

## 8. Evaluation method (feeds K1)

| Field | Gold | Metrics | Slices | Negative controls |
|---|---|---|---|---|
| `t_pub` | (a) feed- and news-sitemap-dated URLs: cheap and plentiful, but self-declared by the same publisher, so errors correlate; (b) a human-audited stratified sample; (c) the open 1,000-page date benchmark as a fixed anchor (F8) | coverage; accuracy@day; precision of emitted dates; **abstention correctness on undated pages**; flap rate across refreshes | format × source type × language × value tier × "declared vs heuristic" | evergreen pages (homepages, products, docs, repositories) where the correct output is `unknown` or a typed creation date; nonce-date pages we control (a canary with a known date) |
| `title`, `author` | human audit; structured/visible agreement | exact and token-F1; suffix-strip precision | host type × language | pages where the site name is the right title (homepages) |
| `language` | public LID sets (FLORES/UDHR-style) for the model; a web sample with audited labels | accuracy and FPR per language (GlotLID's F1-plus-FPR framing, F17); `und` rate | text-length buckets × script | code pages (`zxx`), mixed-language pages, empty-text pages |
| `category` | LLM-labelled gold on a stratified sample (eval-only; 405B-class labellers agree with themselves only 97–98%, F16) + human adjudication | per-label precision at the slice threshold (hard), recall; worst-label precision | label × language × host type | product pages typed as `NewsArticle`; blogs on news hosts |
| `canonical` evidence | audited sample | validity-rule precision; cross-host flag precision | host type | paginated series pointing at page 1; JS-set canonicals |
| mentions | annotated sample; identifier checksums | identifier precision (target ≈ 1.0); alias precision/recall by ambiguity bucket | entity type × language | common-word aliases ("Apple", "Notion") in non-company contexts |

**Release gate (D11).** A new evidence or resolution definition activates only if: no slice regresses beyond its CI; abstention on undated controls does not fall; the flap rate does not rise; the **materiality fraction** (documents whose `material_hash` would change) is reported with its downstream cost, as D1's shadow diff reports projection changes; and a byte-identical replay passes.

---

## 9. Trade-offs and alternatives

### 9.1 Date estimation

| Approach | Mechanism | Strength | Failure mode | Verdict |
|---|---|---|---|---|
| Structured-only | typed JSON-LD/OG/microdata | very precise when present (F10) | ≈ 15–45% of article pages have none; misses small blogs (F10) | rank 1–3 of our cascade |
| Heuristic library (htmldate-class: markup → structural markers → text) | patterns + disambiguation | P ≈ 0.91–0.92, R ≈ 0.93–0.99 on dated pages (F8) | fabricates dates on undated pages in extensive mode (F11); Python cost | the rank 4–6 idea, reimplemented natively and category-conditioned |
| External "carbon dating" (first share, first archive capture, backlinks) | poll third-party sources | works with no on-page date | 75.9% coverage, 32.78% correct; depends on external services (F9) | only `t_disc_first` as an upper bound (rank 7) |
| HTTP `Last-Modified` | server header | free | it is the serve or deploy time: 8/21 matched (F10) | never for `t_pub` |
| LLM per page | read the page, answer the date | handles odd layouts | ≈ GPU fleet scale per page (cf. M-4); unverifiable span | eval gold only |

### 9.2 Category

| Approach | Cost at design point | Quality | HD-9 | Verdict |
|---|---|---|---|---|
| Rules over structured types, URL patterns, layout type | ≈ 0.5 ms CPU | precise for news, papers, products, repos; weak for blogs (F15) | yes | Stage A |
| Host profile priors | periodic batch | rescues personal sites, news outlets | yes | Stage B |
| Exemplar kNN on existing vectors | ≈ 17 vCPU (M-7) | topic-leaning: embedding clusters align with topic more than format (NMI 0.46 vs 0.13, F16) | yes (no weights change) | Stage C, weighted below A |
| Off-the-shelf format classifier | ≈ 6 GPUs gated, ≈ 41 ungated | 91.8% avg / 80.5% worst agreement (F16); English | yes (released model) | Stage D at C1 |
| Linear probe or fine-tune on our labels | small | likely best | **no** (Q-38 B15 defers probes; HD-9 forbids training) | excluded |
| Per-page LLM | ≫ GPU line | high | yes, but unaffordable | eval gold only |

### 9.3 Language ID

| Option | Coverage | Cost | Note |
|---|---|---|---|
| n-gram profile (CLD2-class, resiliparse-class) | ≈ 100 languages | ≈ 0.03–0.04 ms measured (F20) | fails on very short or code-heavy text (F17) |
| fastText lid.176 | 176 | 38–94 µs (`40_H1` F12) | FineWeb used it at ≥ 0.65 for English (F17) |
| GlotLID (fastText) | 1,665 | fastText speed (F17) | FineWeb2's choice, with per-language thresholds and "noise" labels (F17) |
| Declared `lang` only | as declared | zero | Google ignores it (F17); right 95% of the time locally |

**Choice.** A fastText-class model with GlotLID-scale coverage at C0 (the model id is a CT-D2-07 component), the declaration as a prior, per-language thresholds. X3 picks the library.

### 9.4 How Exa appears to do it (comparison only; Q-14)

- **DOCUMENTED (E2, fetched 2026-11-29):** `publishedDate` is "An estimate of the creation date, from parsing HTML content"; `author` "If available"; the category enum and semantics, and narrower filter sets for `company`/`people`; crawl-date filters ignored (F1, F2).
- **DISCLOSED (E1 changelog, 2025-11-05):** query-language detection and filtering, on by default (F3). **2025-12-19:** `linkedin` → `people`. **2026-07-23:** `research paper` → `publication`; `pdf`, `github`, `tweet` deprecated (F2).
- **DISCLOSED (E1, exa-d post, 2026-01):** "each page produces dozens of artifacts such as extracted text, metadata, and search signals"; "news articles may change hourly, academic papers may never change at all" (F4). That matches our per-observation derived-column shape.
- **DISCLOSED (E1, 2026-04-17):** a demo races a `news_index` beside the web and inverted indexes (01_A7 F10). That fits `news` being a routed slice. **E1, 2026-11-05:** CPU or GPU transforms "including moderation classifiers" in Skeleton (04_A4 row 49).
- **UNKNOWN:** Exa's date precedence, its category classifier, its language model, how it treats `und` documents, and whether its publication-date filter excludes undated documents (the documented text implies it does).

---

## 10. Decisions

### D1 — Two layers (per-observation evidence, per-document resolution) with materiality-gated emission

**Decision:** `DocEvidence` = f(D1 artifact, header context), keyed on `content_key`. `DocMetadata` = g(evidence, previous `DocMetadata`, C1 hints, `HostProfile@v`, taxonomy@v), keyed per `(doc_key, obs_id)`. Downstream emission (G4 columns, FC-1, D3 features) happens only when `material_hash` changes.
**Options considered:** (a) one artifact per observation with all inputs in its key; (b) metadata computed at read time; (c) **evidence + resolution (chosen)**; (d) a per-URL mutable metadata row.
**Why not the others:** (a) re-keys a whole host on every profile rebuild and cascades into FC-1 and F2 re-extraction (§7.2). (b) puts ≈ 3 ms of CPU and history reads on 184k content reads/s, and filters need the value at index time anyway. (d) breaks Snapshot (FR-6) and per-document agreement (INV-11), and it cannot be replayed (INV-2).
**Invariant:** INV-2, INV-12, INV-24; INV-D2-c (conservation of emission: a definition change that alters no served field emits nothing).
**Failure mode:** a served field is left out of `material_hash`, so a real change is never emitted and the index serves stale metadata. *Mitigation:* `material_hash` is generated from the `DocMetadata` schema's `served` annotation, never hand-listed; a CI test perturbs each served field and asserts emission.

### D2 — `t_pub` means original publication or creation; `t_mod` is separate; precision is explicit

**Decision:** `publishedDate` (compat) = `t_pub` rendered in UTC with milliseconds, `T00:00:00.000Z` when `precision ≤ day`. `t_mod` (significant modifications only) and `publishedDatePrecision` / `publishedDateSource` are `extended` fields (B1 governs naming).
**Options considered:** (a) one "best date" (Google's byline style: updated or published); (b) **two clocks (chosen)**; (c) modification date as `publishedDate`.
**Why not the others:** (a) and (c) break Exa's "creation date" contract (F1) and make `startPublishedDate` select edited old pages, which is wrong for the "newer publications" use Exa documents (F1 best-practices table).
**Invariant:** INV-7 (registered clocks; B3 D2 gains `t_mod`), INV-18.
**Failure mode:** an evergreen page with only a typed `dateModified` gets no `t_pub` and falls out of date-filtered queries. *Mitigation:* that is the correct contract behaviour (unknown is unknown), and the evergreen negative controls measure it; the `extended` profile exposes `t_mod` for callers who want "updated since".

### D3 — Family-ranked, agreement-scored, bounded, template-suppressed, category-conditioned, sticky date resolution

**Decision:** §7.1 rules 1–8, with the rank table. Text heuristics (ranks 4–6) only for article-like formats. HTTP `Last-Modified` and sitemap `lastmod` never feed `t_pub`.
**Options considered:** (a) adopt a heuristic library's single answer; (b) structured-only; (c) **ranked families with agreement and conditioning (chosen)**; (d) an LLM per page.
**Why not the others:** (a) fabricates dates on undated pages (17/18 emitted in extensive mode, F11). (b) leaves ≈ 15% of article pages undated that a byline grammar dates correctly (F10). (d) costs a GPU fleet and its answer cannot be attributed to a span.
**Invariant:** INV-7, INV-15, INV-5 (every value carries family and locator), INV-D2-b (stickiness: a document's `t_pub` changes across observations only with new evidence of at least equal confidence plus a material content change).
**Failure mode:** stickiness preserves a wrong early date. *Mitigation:* the stickiness rule yields to `high`-confidence disagreeing evidence; K1 tracks `date_flap_suppressed` per host, and a resolution-definition release can clear stickiness for a host.

### D4 — Date filters exclude unknown dates; the discovery estimate is bounded and labelled

**Decision:** `startPublishedDate`/`endPublishedDate` match only documents with `t_pub` known at confidence ≥ `low`. A `t_disc_first`-based estimate (rank 7) is emitted only for URLs whose first discovery came from a high-trust fresh source (news sitemap, feed, owner push) and that have no page-level date. It is labelled `source_family = discovery`.
**Options considered:** (a) undated documents pass date filters; (b) **undated excluded (chosen)**; (c) impute `t_fetch_first` for every undated document.
**Why not the others:** (a) contradicts "only links with a published date after this" (F1) and INV-15. (c) dates the long tail to when we crawled it, which is wrong for any page we discovered late (the carbon-dating result shows how weak first-seen evidence is, F9).
**Invariant:** INV-15, INV-8 (the date source is disclosed in `extended`).
**Failure mode:** a news outlet with no on-page dates disappears from "this week" queries. *Mitigation:* rank 7 covers feed- and sitemap-discovered news; K1's QC-07 slice measures recall; C1 prioritises feed discovery for news hosts.

### D5 — Document language from text, declaration as a prior; `und` passes the query-language filter

**Decision:** §7.4. Per-language confidence thresholds; secondary-language set; `zxx` for language-neutral formats.
**Options considered:** (a) trust the declared `lang`; (b) text-only detection; (c) **text with a declared prior (chosen)**; and for the filter, (i) exclude `und`, (ii) **include `und` (chosen)**.
**Why not the others:** (a) is wrong where declarations are template defaults (Google ignores them, F17). (b) fails on empty or code-heavy text (6 failures locally, F17). (i) silently drops pages we could not read, which is the worst failure for an agent.
**Invariant:** INV-20, INV-8; consistent with H1 D5.
**Failure mode:** a detector regression mislabels a language slice as another language, and the query-language filter drops it. *Mitigation:* a per-language release gate on accuracy and FPR; the `und` and `set` rules bound the damage; K2 alarms on per-language result-count drops.

### D6 — Two-axis taxonomy, versioned public mapping, training-free cascade

**Decision:** §7.3. Stages A (rules) → B (host prior) → C (exemplar kNN where vectors exist) → D (C1: off-the-shelf format classifier, ambiguity-gated, `fmt_classifier_fraction` ≈ 0.15). The public category mask uses per-label precision thresholds. The taxonomy and mapping are a release-manifest component.
**Options considered:** (a) per-page LLM; (b) a classifier we train; (c) rules only; (d) **cascade (chosen)**.
**Why not the others:** (a) ≫ the GPU line; (b) violates HD-9 (Q-38 B15 defers probes); (c) is weak on blogs and personal sites (F15).
**Invariant:** HD-9, INV-3, INV-20.
**Failure mode:** a mapping change silently reshapes the `news` slice. *Mitigation:* the mapping is a manifest component with a K1 slice-diff report (documents entering and leaving each public category) attached to the activation.

### D7 — D2 validates canonical declarations; D3 selects; ids never change in D2

**Decision:** §7.5 canonical rules; output as the `rel_canonical` column for C1's alias edges and as D3 features.
**Options considered:** (a) D2 rewrites `doc_key` to the declared canonical; (b) **evidence only (chosen)**.
**Why not the others:** (a) lets any page claim to be any other (RFC 6596 requires duplication or a superset, which only content comparison verifies), and it would change public `id`s on a page edit, breaking INV-9-style stability for web ids.
**Invariant:** INV-2, INV-16 (alias edges idempotent), id stability by way of D3.
**Failure mode:** a site-wide canonical bug (every page canonical to the homepage) is accepted. *Mitigation:* `HostProfile` counts canonical targets, and a host whose pages collapse onto one target is flagged `canonical_collapse` (an RFC 6596 "improper designation", which applications may ignore, F13).

### D8 — Structured data: offline, guarded, normalised subset, provenance kept

**Decision:** §7.5 parsing rules. No remote `@context`. A normalised subset with `dom_position`. Repairs are bounded and recorded.
**Options considered:** (a) a full RDF processor with context dereferencing; (b) **offline JSON-LD + microdata at C0, RDFa Lite at C1 (chosen)**; (c) ignore structured data.
**Why not the others:** (a) is network-dependent (non-deterministic, SSRF surface). (c) discards the single best date and type signal (F10, F14).
**Invariant:** INV-2, INV-5, DI-061.
**Failure mode:** a repair heuristic changes meaning (a trailing-comma fix merges two objects). *Mitigation:* each repair is a named rule recorded per item; an item parsed only after repair is `medium` trust.

### D9 — Mentions: identifiers + selective gazetteer at C0; model NER only inside F2's budget; backfill by index query

**Decision:** §7.6.
**Options considered:** (a) model NER on every document; (b) **identifiers + gazetteer (chosen)**; (c) no mentions in D (F2 does everything).
**Why not the others:** (a) ≈ 7,200 cores or ≈ 19,200 GPUs (M-4). (c) leaves F2 without a cheap selection signal over the pre-selection stream, so it cannot choose its 10% well.
**Invariant:** INV-5, INV-6, INV-4.
**Failure mode:** a common-word alias ("Notion", "Apple") floods mentions. *Mitigation:* ambiguity counts and per-alias case and context policy; aliases whose measured precision on the annotated sample falls below a threshold move to the long-tail dictionary, which only F2-selected documents use.

### D10 — Title, author, image, favicon precedence

**Decision:** §7.7.
**Options considered:** (a) `<title>` verbatim; (b) **headline/`og:title` checked against H1, else stripped `<title>` (chosen)**.
**Why not the others:** (a) carries site-name suffixes on ≈ 2/3 of pages (F12), which wastes agent tokens and hurts lexical title matching (QC-01).
**Invariant:** INV-18, INV-5.
**Failure mode:** affix stripping removes a real title part ("Release notes – v2.1"). *Mitigation:* only host-learned affixes with share ≥ θ are stripped, never a generic separator split.

### D11 — Evaluation and release gate

**Decision:** §8, including the evergreen-page abstention controls, the flap-rate metric and the materiality-fraction cost report.
**Options considered:** (a) benchmark accuracy on dated pages only; (b) **dated + undated controls + stability + cost (chosen)**.
**Why not the others:** (a) rewards emitting a date for everything, which is exactly the failure F11 shows.
**Invariant:** INV-3.
**Failure mode:** feed-based gold shares the publisher's own errors. *Mitigation:* a human-audited stratum, and the open benchmark as a fixed anchor.

### D12 — Filter-column encoding and per-document agreement

**Decision:** G4 columns: `pub_day` (u16 days since 1900-01-01; 0 = unknown), `pub_flags` (u8: precision 2 bits, confidence 2 bits, source class 2 bits, `has_mod` 1 bit), `lang` (u16 code into a ≤ 2,048-entry table, 0 = `und`, 1 = `zxx`), `cat_mask` (u32). These are derived from the `DocMetadata` row of the observation the release indexes, and hydration returns the same row.
**Options considered:** (a) epoch-second timestamps (8 B); (b) **day precision in 2 B (chosen)**; and for agreement, (i) hydrate the latest metadata, (ii) **hydrate the indexed observation's metadata (chosen)**.
**Why not the others:** (a) quadruples the date's RAM for no filter gain (filters are ISO dates, and most values are day-precision). (i) can show a date outside the filter window that the filter tested on another observation.
**Invariant:** INV-11, INV-D2-a (metadata agreement: the `publishedDate`, language and category a filter tested equal the ones returned).
**Failure mode:** a time-precise filter bound (`2026-11-29T15:00Z`) cannot be evaluated exactly at day precision. *Mitigation:* the day column pre-filters, and a post-check on the hydrated `t_pub` (which the result needs anyway) decides boundary-day documents.

---

## 11. Failure modes and drills

| # | Inject | A naïve system shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| FD-1 | A CMS bug stamps today's date in every page's JSON-LD on a large host | a whole host looks fresh; it floods "this week" filters and recency ranking | template-date detector (share ≥ θ) in the next `HostProfile`; per-host `t_pub` histogram spike in K2 | the profile suppresses the date; R re-resolves the host; stickiness keeps prior dates | INV-D2-b, INV-2 |
| FD-2 | Dates flap between two values across refreshes (two templates served by A/B testing) | Monitor windows re-deliver; filter results change between releases | `date_flap_suppressed` counter by host | stickiness holds the first confident value; audit | INV-D2-b |
| FD-3 | A time-zone bug converts floating dates through the server's zone | systematic one-day shifts for one region | the ±1-day bucket rises in the feed-gold slice | fix the rule; a resolution-only release (no evidence rebuild) | INV-7 |
| FD-4 | A language-model upgrade mislabels short Portuguese pages as Spanish | Portuguese queries lose results under the query-language filter | per-language result-count and `und`-rate alarms; the release gate's per-language FPR | roll back the model id (CT-D2-07) by a forward release | INV-20, INV-3 |
| FD-5 | A taxonomy change moves review blogs into `news` | `news` precision falls | slice-diff report at activation; post-activation precision audit | forward release with the previous mapping | INV-3 |
| FD-6 | The alias dictionary doubles after a KE import | workers OOM; the mention stage stalls parsing | worker RSS alarms; dictionary-size gate | the hot/long-tail split; reject a dictionary above the per-worker cap | INV-6 |
| FD-7 | A 50 MB JSON-LD block with deep nesting | parser stalls; worker dies | guard trips (`guards.tripped`) | recorded state, item dropped, page continues | NFR-4 |
| FD-8 | A site bumps `dateModified` daily with no content change | it looks fresh to recency features | projection hash unchanged → `significant = false` | none needed | §7.1 rule 8 |

---

## 12. Evolution (v0 → design point)

- **v0 (reference build, 10⁶–10⁷ docs):** evidence and resolution in one process; JSON-LD, microdata, OG and meta; a byline-date grammar; an off-the-shelf language identifier; category stages A and B; identifier mentions; feed-gold and evergreen controls. Measure the served-population numbers M-10, M-11 and M-13 and feed `assumptions.csv` (REQ-D2-24).
- **C0 design point:** native single-pass evidence over D1's IR (≤ 3 ms); host profiles on table cuts; stickiness; category stage C on embedded documents; the selective gazetteer; materiality-gated emission; the G4 encodings; the release gate.
- **C1:** the ambiguity-gated format classifier; RDFa Lite; the long-tail dictionary on F2-selected documents; the `extended` fields `t_mod`, `publishedDatePrecision`, `publishedDateSource`.
- **C2:** Snapshot as-of metadata from stored `DocMetadata` rows plus lazy re-resolution for older observations (`13_B2` D6); KE-joined publication dates (DOI → publication entity date) as a typed family for papers.
- **At 10×:** everything is linear in documents per second. The gazetteer's per-worker memory is the first constraint to bind, so the hot dictionary is sharded by alias prefix across a worker group.

---

## 13. Invariants upheld

| Invariant | How D2 upholds it |
|---|---|
| INV-1 | reads observations only; never mutates them |
| INV-2 | evidence keyed on `content_key`; resolution a pure function of inputs ≤ cut in generation order; offline parsing; definition digests (CT-D2-07) |
| INV-3 | metadata definitions, taxonomy and mapping activate only through a gated generation or manifest |
| INV-4 | evidence, metadata and mentions are purge-scoped by `url_key`; mentions of suppressed documents are dropped at hydration by the deny set like any field |
| INV-5 | every resolved field records family, rule and locator; mentions carry CT-D1-05 locators |
| INV-6 | GPU stages (format classifier) reserve through CT-016 under the crawl-class owner; model NER is charged to F2 |
| INV-7 | `t_pub` and the proposed `t_mod` are registered clocks with precision |
| INV-8 | unknown stays unknown; sources disclosed in `extended` |
| INV-11 | filter columns and hydrated metadata come from the same `(doc_key, obs_id)` row (D12) |
| INV-12 | activation is forward-only by desired generation |
| INV-13 | `DocMetadata` rows apply in observation-generation order; a late lower generation is stored, not visible |
| INV-15 | date-filtered and category-filtered queries never count unknown as satisfied (D4, D6 abstain = out of slice) |
| INV-16 | all artifacts put-if-absent on their keys; alias-edge emission idempotent |
| INV-18 | wire shapes of `title`, `author`, `publishedDate`, `image`, `favicon` exact |
| INV-20 | inferred language and category never narrow an explicit filter; hints stay soft |
| **INV-D2-a (new)** | metadata agreement between filter columns and returned fields |
| **INV-D2-b (new)** | date stickiness across observations |
| **INV-D2-c (new)** | conservation of emission: no downstream re-emission without a served-field change |

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (Search API reference, fetched 2026-11-29): `publishedDate` is an estimated creation date, UTC, day-only as midnight.
> - **DOCUMENTED:** `company`/`people` reject date filters (INFERRED: separately served indexes, 03_A3 F10); `category` also accepts open strings as hints.
> - **DISCLOSED** (changelog, 2025-11-05): query-language detection and filtering, on by default.
> - **DISCLOSED** (exa-d post, 2026-01): dozens of artifacts per page, "extracted text, metadata, and search signals".

---

## Findings (evidence)

### F1 — Exa's metadata contract: `publishedDate` is an estimated creation date; date filters require a date; `author` is optional

**Claim:** The OpenAPI describes `SearchResultOutput.publishedDate` as "An estimate of the creation date, from parsing HTML content", an ISO 8601 UTC date-time in which a day-only date has the time `00:00:00.000Z`. `author` is the content's author when available, and `startPublishedDate` returns only links published after the given date (paraphrased). Best practices: for "Newer publications" use publication-date filters, not `maxAgeHours`; `startCrawlDate`/`endCrawlDate` are ignored.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/search.md` (lines for `startPublishedDate`, `SearchResultOutput`); `https://exa.ai/docs/search/best-practices.md` (the freshness table and the deprecations table). Consistent with 03_A3 F7, F11.
**Retrieved:** 2026-11-29T23:26:27Z; 2026-11-29T23:26:51Z
**Implication for the spec:** `t_pub` = creation/original publication; unknown dates do not pass date filters (D2, D4).
**Outline delta:** CONFIRMS `11_B1` D10 clock table; EXTENDS it with precision and the unknown-date rule.

### F2 — Exa's categories: an enum plus open hints; renames and deprecations by date; a "legacy" label in best practices

**Claim:** The enum is `company, publication, news, personal site, financial report, people`; "Other strings are accepted and used as category hints". `publication` returns "scholarly publications … with metadata like authors, venue, and citations". The changelog records `linkedin` → `people` (2025-12-19), `research paper` → `publication` and `pdf`/`github`/`tweet` deprecated (2026-07-23), and company search with "a fine-tuned retrieval model and entity-matching pipeline" (2026-01-21). Best practices: "Do not use `category` to narrow a search. It is a legacy parameter."
**Status:** VERIFIED (the legacy-label conflict is the existing CF-009)
**Evidence class:** E2, E1 (changelog)
**Evidence:** `https://exa.ai/docs/reference/search.md` (`category`); `https://exa.ai/docs/changelog.md`; `https://exa.ai/docs/search/best-practices.md`.
**Retrieved:** 2026-11-29T23:26:27Z; 2026-11-29T23:26:51Z
**Implication for the spec:** a versioned public mapping (CT-D2-06), hint matching for open strings, and company/people labels as KE inputs (D6).
**Outline delta:** CONFIRMS `11_B1` §4.1 matrix and CF-009.

### F3 — Exa filters results to the query's language by default (since 2025-11-05)

**Claim:** "Exa now detects your query language and returns results only in that language. Enabled by default for all users" (changelog entry dated November 5, 2025).
**Status:** VERIFIED
**Evidence class:** E1/E2 (changelog)
**Evidence:** `https://exa.ai/docs/changelog.md` ("Added Language Filtering"). Already cited as 03_A3 F7; query side in `40_H1` F12, D5.
**Retrieved:** 2026-11-29T23:26:51Z
**Implication for the spec:** a document language column with an `und` rule (D5).
**Outline delta:** CONFIRMS 03_A3 F7.

### F4 — Exa's processing disclosures relevant to metadata

**Claim:** The exa-d post says each page produces "dozens of artifacts" (extracted text, metadata and search signals such as embeddings), that change rates differ by kind (news hourly, academic papers perhaps never), and that each change "triggers a messy cascade of derived features". The News guide says new articles become searchable within minutes of publication. The 2026-04 composing post's demo races a `news_index` (01_A7 F10). Skeleton transforms run on CPU or GPU "including moderation classifiers" (04_A4 row 49).
**Status:** VERIFIED (exa-d and News re-fetched; the others cited from 01_A7 and 04_A4)
**Evidence class:** E1, E2
**Evidence:** `https://exa.ai/blog/exa-d.md`; `https://exa.ai/docs/search/data/news.md`; `https://exa.ai/blog/composing-a-search-engine.md` (re-fetched; the `news_index` text is per 01_A7 F10).
**Retrieved:** 2026-11-29T23:33:30Z; 2026-11-29T23:26:51Z; 2026-11-29T23:33:31Z
**Implication for the spec:** metadata as derived columns with cascade control (D1); no GPU on the news path (NFR-3). Exa's date and category algorithms remain UNKNOWN.
**Outline delta:** CONFIRMS HD-2 (derived columns).

### F5 — Google's byline-date guidance: several factors, visible and structured dates must match, no future dates

**Claim:** Google says it "doesn't depend on a single date factor" because every factor can be wrong. Publishers are told to show a labelled visible date ("Published", "Last updated") and to use `datePublished`/`dateModified` on a `CreativeWork` subtype. In paraphrase, the guidance also asks that the visible and structured dates match, that no future dates be given, that the dates describe the page's own publication or update rather than the events it reports, and that other dates on the page be kept to a minimum.
**Status:** VERIFIED (page last updated 2025-12-10)
**Evidence class:** E4
**Evidence:** `https://developers.google.com/search/docs/appearance/publication-dates`
**Retrieved:** 2026-11-29T23:26:28Z
**Implication for the spec:** multi-family evidence, the future-date bound and the visible/structured consistency flag (D3, §7.8).
**Outline delta:** EXTENDS `14_B3` D2 (`t_pub` "estimated, untrusted").

### F6 — Sitemap `lastmod` is a modification hint, trusted only when verifiably accurate

**Claim:** sitemaps.org: `<lastmod>` is "The date of last modification of the page … not when the sitemap is generated", separate from If-Modified-Since. Google uses `<lastmod>` only when it is "consistently and verifiably" accurate; a significant update is a change to the main content, the structured data or links, and a copyright-date change is not one (paraphrased).
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.sitemaps.org/protocol.html`; `https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap`. Consistent with `15_C1` F6 (per-host lastmod accuracy).
**Retrieved:** 2026-11-29T23:26:29Z; 2026-11-29T23:26:28Z
**Implication for the spec:** `lastmod` feeds `t_mod` only, weighted by C1's accuracy score; the projection-hash test (§7.1 rule 8).
**Outline delta:** CONFIRMS `15_C1` F6.

### F7 — The date vocabularies: schema.org, OpenGraph, HTML `time`

**Claim:** schema.org `datePublished`: "Date of first publication or broadcast", on `CreativeWork` and `Certification`. OpenGraph article: `article:published_time` "When the article was first published", `article:modified_time` "When the article was last changed", `article:author` a profile array. WHATWG: a `time` element's machine-readable value is its `datetime` attribute; local date-time strings without an offset are valid ("useful for specifying events … at the same specific time in each time zone").
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://schema.org/datePublished`; `https://ogp.me/`; `https://html.spec.whatwg.org/multipage/text-level-semantics.html` (the `time` element).
**Retrieved:** 2026-11-29T23:26:29Z; 2026-11-29T23:26:32Z
**Implication for the spec:** roles (published/modified) and the floating-time rule (§7.1 rules 1, 7).
**Outline delta:** EXTENDS `14_B3` D2.

### F8 — An open date-extraction benchmark: heuristics reach ≈ 0.86–0.90 accuracy on dated pages

**Claim:** On "1000 web pages containing identifiable dates" (as of 2026-10-01), htmldate fast: P 0.924, R 0.929, A 0.863, F 0.926, time 1×; extensive: P 0.908, R 0.993, A 0.903, time 1.8×. Alternatives score A 0.54–0.68 at 4.3–52× the time. The authors: "date extraction is not a completely solved task but one for which extractors have to resort to heuristics and guesses". The method layers header markup (incl. OpenGraph and "CMS idiosyncrasies"), then structural markers (`abbr`/`time`), then text heuristics; fast mode trades recall for precision. Only pages with "clearly" determinable dates are evaluated.
**Status:** VERIFIED (a maintainer-run benchmark; E4 with self-evaluation bias)
**Evidence class:** E4
**Evidence:** `https://htmldate.readthedocs.io/en/latest/evaluation.html`; `https://htmldate.readthedocs.io/en/latest/`; JOSS paper page `https://joss.theoj.org/papers/10.21105/joss.02439` (Barbaresi 2020).
**Retrieved:** 2026-11-29T23:26:27Z; 2026-11-29T23:26:34Z
**Implication for the spec:** the benchmark excludes undated pages, so our gate adds undated controls (D11).
**Outline delta:** EXTENDS — (new evidence).

### F9 — External "carbon dating" sources are weak

**Claim:** Polling first-share, first-tweet, first-archive-capture, last-crawl and `Last-Modified` sources estimated a creation date for 75.90% of 1,200 gold URIs, with 32.78% correct.
**Status:** VERIFIED (abstract)
**Evidence class:** E4
**Evidence:** `https://arxiv.org/abs/1304.5213` (SalahEldeen & Nelson, TempWeb 2013).
**Retrieved:** 2026-11-29T23:26:29Z
**Implication for the spec:** first discovery is an upper bound, not an estimate (D4).
**Outline delta:** EXTENDS —.

### F10 — Local measurement: date signal coverage and accuracy on feed-dated pages

**Claim:** On 102 pages from public news and blog feeds (35 hosts; reference = the feed's item date, ±1 day):

| Signal | Present | Within ±1 d | Wrong (> 1 d) |
|---|---|---|---|
| JSON-LD `datePublished` on an article type | 57 | 56 | 1 |
| OG `article:published_time` | 47 | 47 | 0 |
| Named meta (`date`, `DC.date.issued`, `parsely-pub-date`, …) | 18 | 17 | 1 |
| microdata `datePublished` | 3 | 3 | 0 |
| first `time[datetime]` | 59 | 56 | 3 |
| URL path date | 34 | 34 | 0 |
| HTTP `Last-Modified` | 21 | 8 | 13 |
| JSON-LD/OG modified | 54 / 49 | (≠ pub on 17 of 69 pages) | — |
| heuristic library, fast | 97 | 95 | 2 |
| heuristic library, extensive | 102 | 96 | 6 |

A declaration-first cascade (typed SD → OG → meta → microdata → untyped SD → `time` → URL) covered 87/102 and was correct on 85 (97.7%). The 15 uncovered were small blogs and two technical sites with neither structured data nor URL dates. Among 48 pages with two or more structured published dates, none disagreed by more than one day. About 2% differed from the feed by exactly one day (time zones).
**Status:** VERIFIED (our measurement; small, news/blog-skewed sample; the feed is itself publisher-declared)
**Evidence class:** E5
**Evidence:** local run over pages fetched 2026-11-29T23:30:26Z–23:30:51Z from public feeds (BBC, Guardian, Ars Technica, The Verge, TechCrunch, NPR, Al Jazeera, Le Monde, Spiegel, NHK, DW, ABC AU, El País, Corriere, Hindustan Times, and engineering/personal blogs incl. Cloudflare, GitHub, AWS, Go, Rust, Kubernetes); extractor versions htmldate 1.11.0, trafilatura 2.4.0, lxml; scripts kept in the session scratchpad (not redistributed).
**Retrieved:** 2026-11-29T23:30:51Z
**Implication for the spec:** the rank table and "Last-Modified never" (D3).
**Outline delta:** EXTENDS `14_B3` D2.

### F11 — Local measurement: undated (evergreen) pages expose fabrication and semantic drift

**Claim:** On 18 pages without a feed date (encyclopedia, repositories, docs, homepages, product, forum, paper, fact sheet, government index), the extensive heuristic emitted a date for 17 and fast mode for 13. Extensive-only outputs included a docs page dated to the fetch day and three corporate homepages or product pages dated to arbitrary strings (2026-01-01, 2026-02-20, 2026-07-16), where fast mode abstained. The emitted dates that look right mean different things: an encyclopedia page's JSON-LD `datePublished` is its 2001 creation (`dateModified` 2026-11-08); a repository's is its creation; a fact sheet's is its last update; a paper's abstract page gives v1 submission.
**Status:** VERIFIED (our measurement; n = 18)
**Evidence class:** E5
**Evidence:** the same local run as F10.
**Retrieved:** 2026-11-29T23:30:51Z
**Implication for the spec:** category-conditioned heuristics and evergreen negative controls (D3, D11).
**Outline delta:** EXTENDS —.

### F12 — Local measurement: titles and authors

**Claim:** Of 120 pages, 80 `<title>` values contain a separator (` | `, ` - `, ` – `, …), `og:title` exists on 108 and differs from `<title>` on 76. Authors on the 102 article pages: JSON-LD article `author` 54, meta `author`/`article:author` 38, a byline-heuristic extractor 71.
**Status:** VERIFIED (our measurement)
**Evidence class:** E5
**Evidence:** the same local run.
**Retrieved:** 2026-11-29T23:30:51Z
**Implication for the spec:** D10 precedence; author coverage is ≈ 50–70%, so `author` is often null.
**Outline delta:** EXTENDS —.

### F13 — Canonical declarations are hints with validity rules; locally most are self or tracking-strip

**Claim:** RFC 6596: the target "MUST identify content that is either duplicative or a superset"; it MAY be relative, self-referential or on another host; administrators should specify one canonical and avoid redirect sources, chained canonicals, 4xx targets and page 1 of a multi-page series; improper declarations may be ignored. Google ranks redirects and `rel=canonical` as strong signals and sitemap inclusion as weak, and ignores canonical annotations that carry `hreflang`, `lang`, `media` or `type`. Locally, 98 of 120 pages declared one: 84 self, 13 stripping tracking or cookie parameters (`at_medium`, `traffic_source`, `#ref=rss`, `maca`, `error=cookies_not_supported`), 1 cross-host to a mirror domain; none relative; none multiple.
**Status:** VERIFIED
**Evidence class:** E4, E5
**Evidence:** `https://www.rfc-editor.org/rfc/rfc6596.txt`; `https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls`; local run. Consistent with `15_C1` F8 (canonical signals as ranked hints).
**Retrieved:** 2026-11-29T23:26:30Z; 2026-11-29T23:30:51Z
**Implication for the spec:** D7 validation rules; D3 selects.
**Outline delta:** CONFIRMS DI-038 and `15_C1` D1.

### F14 — Structured data covers about half the crawl; JSON-LD dominates

**Claim:** Web Data Commons' October 2024 extraction found structured data on 1,245,622,627 of 2,391,039,772 HTML pages (51.25%) and 44.12% of pay-level domains. By format (URLs): embedded JSON-LD 833,818,654; microdata 574,648,578; hCard 179,698,044; RDFa 49,636,704. Top JSON-LD classes by domain count include WebSite (8.46M), Organization (6.57M), WebPage (6.31M), BreadcrumbList (6.21M), Person (4.73M), Article (2.36M), Product (2.35M), LocalBusiness (1.26M), BlogPosting (0.97M), ProfilePage (0.83M). Locally, 71 of 120 pages carried JSON-LD and 1 failed to parse.
**Status:** VERIFIED
**Evidence class:** E4, E5
**Evidence:** `https://webdatacommons.org/structureddata/` (release 2025-01-10); `https://webdatacommons.org/structureddata/2024-12/stats/stats.html`; local run.
**Retrieved:** 2026-11-29T23:26:31Z; 2026-11-29T23:27:59Z
**Implication for the spec:** JSON-LD + microdata at C0, RDFa at C1; `WebPage.datePublished` is common, so type-condition it (D3, D8).
**Outline delta:** EXTENDS —.

### F15 — Structured types identify news but not blogs

**Claim:** Locally, 36 of 41 news pages carried a `NewsArticle`-family JSON-LD type. Of 61 blog posts, 9 carried `BlogPosting`, 7 `Article`/`TechArticle`, 3 `NewsArticle`, 5 other types, 19 only `og:type=article`, and 18 nothing.
**Status:** VERIFIED (our measurement)
**Evidence class:** E5
**Evidence:** the same local run.
**Retrieved:** 2026-11-29T23:30:51Z
**Implication for the spec:** host profiles (Stage B) are required for `personal site` and blog formats (D6).
**Outline delta:** EXTENDS `11_B1` §4.1 (slices need a classifier).

### F16 — An open format taxonomy and off-the-shelf format classifier

**Claim:** WebOrganizer defines 24 formats (About (Org.), About (Personal), Academic Writing, Audio Transcript, Comment Section, Content Listing, Creative Writing, Documentation, FAQ, Knowledge Article, Legal Notices, Listicle, News (Org.), News Article, Nonfiction Writing, Personal Blog, Product Page, Q&A Forum, Spam/Ads, Structured Data, Customer Support, Truncated, Tutorial, User Review). It distils Llama-3.1-405B-Instruct labels into 140M-parameter classifiers initialised from gte-base-en-v1.5 (8,192-token context), with URL features. Format accuracy on confident (> 75%) LLM labels: 91.8% average, 80.5% worst group (88.9% without URL features). The 405B labeller agrees with itself only 97–98% across seeds. k-means clusters of embeddings align with topic (NMI 0.46) far more than with format (0.13). The work is open-sourced.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/abs/2502.10341`; `https://arxiv.org/html/2502.10341` (§2, Table 4, Appendix B, Table 7).
**Retrieved:** 2026-11-29T23:26:31Z; 2026-11-29T23:28:45Z
**Implication for the spec:** an off-the-shelf Stage D at C1; exemplar kNN is weaker for format than for topic (D6).
**Outline delta:** EXTENDS HD-9 practice (a released fine-tuned model counts as off the shelf).

### F17 — Language identification: coverage, thresholds, declared tags

**Claim:** GlotLID-M (fastText) identifies 1,665 languages and "had the best throughput of the candidate solutions"; it is evaluated on F1 and FPR. FineWeb2 adopted GlotLID with per-language thresholds `max{0.3, min{0.9, Med − σ}}`; FineWeb used fastText lid.176 at 0.65 for English, and ≈ 40% of Common Crawl documents met it. Google: it "doesn't use hreflang or the HTML lang attribute to detect the language of a page; instead, we use algorithms". The n-gram detector we timed documents that ranks "above 1200 are usually false results" and covers 101 profiles. Locally, `lang` was declared on 110 of 120 pages and agreed with detection on 104; the 6 disagreements were 4 pages with no extractable text and 2 English technical pages detected as Swedish and Turkish (ranks 575, 597).
**Status:** VERIFIED
**Evidence class:** E4, E5
**Evidence:** `https://arxiv.org/abs/2310.16248` and `https://arxiv.org/html/2310.16248`; `https://arxiv.org/abs/2506.20920` and `https://arxiv.org/html/2506.20920` (§4.2); `https://developers.google.com/search/docs/specialty/international/localized-versions`; the installed resiliparse `detect_fast` docstring; local run. Short-text unreliability: `40_H1` F12.
**Retrieved:** 2026-11-29T23:26:31Z–23:28:45Z; 2026-11-29T23:26:34Z; 2026-11-29T23:30:51Z
**Implication for the spec:** D5 (text first, declared prior, per-language thresholds, `und`).
**Outline delta:** EXTENDS `40_H1` F12 (document side).

### F18 — NER cost: CPU pipelines ≈ 10k words/s; transformer pipelines ≈ 0.7k CPU / 3.8k GPU; compact zero-shot NER exists

**Claim:** spaCy's speed table (10,000 Reddit comments, end-to-end): `en_core_web_lg` 10,014 WPS CPU / 14,954 GPU; `en_core_web_trf` 684 CPU / 3,768 GPU; Stanza 878 / 2,180; Flair 323 / 1,184. GLiNER is "a compact NER model trained to identify any type of entity" with a bidirectional encoder and parallel extraction, outperforming ChatGPT zero-shot on NER benchmarks.
**Status:** VERIFIED (spaCy table; GLiNER abstract only)
**Evidence class:** E4
**Evidence:** `https://spacy.io/usage/facts-figures`; `https://arxiv.org/abs/2311.08526`.
**Retrieved:** 2026-11-29T23:26:32Z
**Implication for the spec:** M-4; model NER only under F2's selection (D9).
**Outline delta:** EXTENDS `13_B2` (`ke_extract_params` applies to F2, not D2).

### F19 — Local measurement: Aho-Corasick gazetteer memory and throughput

**Claim:** A Python Aho-Corasick automaton (pyahocorasick) over synthetic 1–3-word aliases drawn from the sample's vocabulary: 10⁵ aliases → 43 MB, 20.8 MB/s; 10⁶ → 378 MB, 13.1 MB/s; 4×10⁶ → 1,393 MB (≈ 348 B/alias), 11.1 MB/s, scanning 116 documents of main text (mean 11.9 KB). Throughput includes Python iteration over unbounded substring hits, so it is a lower bound for a native, word-boundary implementation. A native SIMD-accelerated library exists (the Rust aho-corasick crate), but its README gives no throughput figure.
**Status:** VERIFIED (our measurement; synthetic aliases)
**Evidence class:** E5, E4
**Evidence:** local run between 2026-11-29T23:33:31Z and 23:37:05Z; `https://raw.githubusercontent.com/BurntSushi/aho-corasick/master/README.md`.
**Retrieved:** 2026-11-29T23:26:32Z (README)
**Implication for the spec:** M-5, M-5b; the selective dictionary and the sharding plan (D9).
**Outline delta:** EXTENDS —.

### F20 — Local measurement: CPU per page for metadata stages

**Claim:** On 120 pages (laptop core, Python 3.15): lxml parse + meta/JSON-LD/`time`/canonical extraction 3.02 ms median, 3.95 mean; heuristic date library fast 3.26 ms median, 4.56 mean; extensive 13.74 mean; a generic metadata extractor 8.50 median, 13.39 mean; rule-based main-text extraction 1.72 median; n-gram language ID 0.03 ms median, 0.04 mean. Each library re-parses the HTML.
**Status:** VERIFIED (our measurement)
**Evidence class:** E5
**Evidence:** the same local run.
**Retrieved:** 2026-11-29T23:30:51Z
**Implication for the spec:** reading D1's IR instead of re-parsing is the CPU lever (M-2 vs M-2b); LID is free.
**Outline delta:** CONFIRMS `13_B2` `classify_cpu_ms` = 5 ms is ample for D2's share.

---

## Open questions

- **OQ-D2-1 (q-candidate) Undated documents and date filters.** Exclude them (our reading of "only links with a published date after this") or include them? *Assumption:* exclude (D4). A probe pair (a filtered query whose top results Exa returns without `publishedDate`) would settle compatible behaviour for ≈ $0.01; not run, since this row has no key grant.
- **OQ-D2-2 (q-candidate) `und` documents under query-language filtering.** Our design keeps them (CF-D2-1), a recall-preserving delta from "only in that language". *Assumption:* keep; flag for X2.
- **OQ-D2-3** `classify_cpu_ms` split: D2 claims ≤ 3 ms of B2's 5 ms "quality; spam; category". D3 must confirm its share fits in the remaining 2 ms, or B2 raises the row.
- **OQ-D2-4** Exa's multi-author `author` format (join, first author, or list) is unknown. *Assumption:* up to 3 names joined with ", ". A probe on a multi-author paper page would settle it.
- **OQ-D2-5** The alias dictionary contract (CT-D2-05) is assumed; F3/F5 notes are absent. Size, selectivity and the version cadence must be agreed (X2).
- **OQ-D2-6** Canonical selection ownership: B1 sets `id` = canonical URL; C1 reserves "canonical" for D2/D3; this note puts the selection in D3. D3 must confirm, including id stability when a site changes its canonical.
- **OQ-D2-7** New assumptions for `assumptions.csv`: `fmt_classifier_fraction` 0.15, `d2_cpu_ms` 3, `alias_dict_hot_size` 10⁷, `doc_meta_bytes` 500. B2 to fold (REQ-B2-16).
- **OQ-D2-8** `t_mod` as a registered clock in `14_B3` D2, and `extended` fields `publishedDatePrecision`/`publishedDateSource`/`modifiedDate`: B1/X2 to name and ratify.
- **OQ-D2-9** The local sample is news/blog-heavy and mostly English. v0 must re-measure M-10, M-11 and F15 on a stratified served-population sample (REQ-D2-24).

---

## Spec requirements emitted

1. **REQ-D2-01 (MUST, C0)** D2 produces `DocEvidence` (CT-D2-01) per `(evidence definition, content_key, header context)`, put-if-absent; a byte-identical refresh writes no new evidence. *Acceptance:* identical-refresh and redelivery tests create no second artifact.
2. **REQ-D2-02 (MUST, C0)** D2 produces `DocMetadata` (CT-D2-02) per `(doc_key, obs_id)`, and emits to G4, FC-1 and D3 only when `material_hash` (generated from the schema's served fields) changes. *Acceptance:* a host-profile change that alters no served field emits zero records; a CI test perturbs each served field and observes emission.
3. **REQ-D2-03 (MUST, C0)** `publishedDate` renders `t_pub` in UTC with milliseconds, and `T00:00:00.000Z` for day precision. *Acceptance:* golden tests over offset, floating and date-only inputs.
4. **REQ-D2-04 (MUST, C0)** `t_pub` resolution follows the §7.1 rank table and rules 1–8; HTTP `Last-Modified` and sitemap `lastmod` never set `t_pub`. *Acceptance:* rule unit tests; a fixture where only `Last-Modified` exists yields `unknown`.
5. **REQ-D2-05 (MUST, C0)** Text-heuristic date families (ranks 4–6) are not used for non-article formats. *Acceptance:* the evergreen control set yields `unknown` or a typed creation date, never a heuristic date.
6. **REQ-D2-06 (MUST, C0)** Every resolved date records family, rule id, precision, confidence and a locator. *Acceptance:* schema test; lineage resolves to a block, item or header.
7. **REQ-D2-07 (MUST, C0)** Date bounds: `t_pub ≤ min(t_disc_first, t_fetch_first) + 1 day`; future dates rejected; floor 1990-01-01 except scholarly and archive sources. *Acceptance:* fixtures for each bound.
8. **REQ-D2-08 (MUST, C0)** Host template-date suppression at share ≥ θ (PROPOSED 0.3) unless a typed family confirms. *Acceptance:* FD-1 injection on a test host.
9. **REQ-D2-09 (MUST, C0)** Stickiness (INV-D2-b): a confident `t_pub` changes only with equal-or-higher-confidence disagreeing evidence plus a material projection change; suppressed flaps are counted. *Acceptance:* FD-2 injection; the flap-rate metric.
10. **REQ-D2-10 (MUST, C0)** Date filters match only known `t_pub`; a discovery estimate applies only to high-trust fresh-source URLs and is labelled. *Acceptance:* filter tests with undated and feed-discovered fixtures.
11. **REQ-D2-11 (SHOULD, C1)** `t_mod` with `significant` = (projection hash changed); `extended` exposes it with precision and source fields. *Acceptance:* FD-8 fixture shows `significant = false`.
12. **REQ-D2-12 (MUST, C0)** Language: text detection on the main projection and title with per-language thresholds; the declared tag as a prior; `und` and `zxx`; a secondary-language set. *Acceptance:* per-language accuracy and FPR on the K1 set; empty-text and code fixtures.
13. **REQ-D2-13 (MUST, C0)** Document side of query-language filtering: match if the query language ∈ `language.set`, or `primary ∈ {und, zxx}`. *Acceptance:* an end-to-end test with H1 D5.
14. **REQ-D2-14 (MUST, C0)** Category: the two-axis taxonomy and the public mapping are a versioned release-manifest component (CT-D2-06); public masks use per-label precision thresholds; abstain = out of slice. *Acceptance:* manifest pin-replay reproduces slices; a slice-diff report on mapping change.
15. **REQ-D2-15 (MUST, C0)** Category stages A–C run without training any model; Stage D (C1) uses only a released model, on ambiguous documents within `fmt_classifier_fraction`, via CT-016. *Acceptance:* a registry audit (no trained artifacts); GPU accounting on the crawl class.
16. **REQ-D2-16 (MUST, C0)** No GPU stage blocks resolution; a Stage D label re-resolves in the background. *Acceptance:* news fixtures meet `bud_l1_parse` with the GPU pool paused.
17. **REQ-D2-17 (MUST, C0)** Structured data is parsed offline (no remote `@context`), with byte, node and depth guards and named repairs; a normalised subset keeps `dom_position`. *Acceptance:* a network-isolated test; bomb fixtures; a repair-rule audit.
18. **REQ-D2-18 (MUST, C0)** Canonical evidence follows RFC 6596 and the attribute exclusions in §7.5, and is emitted as the `rel_canonical` column; D2 never changes `doc_key` or `id`. *Acceptance:* fixtures for each invalid class; a host-level `canonical_collapse` fixture.
19. **REQ-D2-19 (MUST, C0)** Title precedence per D10, with host-learned affix stripping; `title` is always present, with `url_slug` as the marked last resort. *Acceptance:* suffix-strip precision on the audit set; no empty titles.
20. **REQ-D2-20 (MUST, C0)** `author` per D10 (persons preferred; site-name authors demoted to `publisher`); full lists to F2/F3. *Acceptance:* audit-set precision; publisher-as-author fixtures.
21. **REQ-D2-21 (SHOULD, C0)** `image` and `favicon` per D10: absolute http(s) only; favicon host-level; D2 fetches nothing. *Acceptance:* fixtures with relative, data: and javascript: URLs.
22. **REQ-D2-22 (MUST, C0)** Mentions: checksum-validated identifiers and a selective gazetteer on every document, with CT-D1-05 locators; no emails or phone numbers. Model NER runs only on F2-selected documents under F2's budget. *Acceptance:* identifier precision ≥ 0.99 on the annotated set; a privacy lint.
23. **REQ-D2-23 (MUST, C0)** Alias-dictionary changes never trigger corpus rescans; new aliases are back-filled by lexical-index queries over the live release; the hot dictionary is capped per worker (PROPOSED 10⁷ aliases). *Acceptance:* a dictionary-bump test shows no rescans; a memory gate.
24. **REQ-D2-24 (MUST, v0)** Measure on a stratified served-population sample: date coverage and accuracy by format, the evergreen abstention rate, author coverage, the `und` rate, category label precision and `doc_meta` bytes; update `assumptions.csv`. *Acceptance:* a worksheet diff with the sample description.
25. **REQ-D2-25 (MUST, C0)** G4 filter columns use the D12 encodings, and hydration returns the `DocMetadata` of the indexed observation (INV-D2-a). *Acceptance:* a per-document agreement checker over a release; a boundary-day post-check test.
26. **REQ-D2-26 (MUST, C0)** Activation of a new D2 definition requires the D11 gate: per-slice CIs, evergreen abstention, flap rate, the materiality fraction with cost, and byte-identical replay. *Acceptance:* the gate report attached to the CT-D2-07 registry entry.

---

## Register deltas

**Sources** (title · kind · domain · E-class · published · retrieved · URL · status):
- S-D2-01 Exa Search API reference (Markdown) · docs · exa · E2 · — · 2026-11-29T23:26:27Z · https://exa.ai/docs/reference/search.md · read
- S-D2-02 Exa Search best practices · docs · exa · E2 · — · 2026-11-29T23:26:51Z · https://exa.ai/docs/search/best-practices.md · read
- S-D2-03 Exa News data guide · docs · exa · E2 · — · 2026-11-29T23:26:51Z · https://exa.ai/docs/search/data/news.md · read
- S-D2-04 Exa changelog · docs · exa · E1/E2 · entries 2025-11-05, 2025-12-19, 2026-01-21, 2026-07-23 · 2026-11-29T23:26:51Z · https://exa.ai/docs/changelog.md · read
- S-D2-05 Exa docs index llms.txt · docs · exa · E2 · — · 2026-11-29T23:26:26Z · https://exa.ai/docs/llms.txt · read
- S-D2-06 Exa Data Index overview · docs · exa · E2 · — · 2026-11-29T23:26:56Z · https://exa.ai/docs/search/data/overview.md · read (nothing metadata-specific beyond "many sites, formats, and languages")
- S-D2-07 exa-d: Data Framework to Process the Web · post · exa/data-platform · E1 · 2026-01 (per 04_A4 row 23) · 2026-11-29T23:33:30Z · https://exa.ai/blog/exa-d.md · read (re-fetch)
- S-D2-08 Composing a search engine · post · exa/serving · E1 · 2026-04-17 · 2026-11-29T23:33:31Z · https://exa.ai/blog/composing-a-search-engine.md · fetched (re-fetch; content per 01_A7 F10)
- S-D2-09 htmldate evaluation · docs · dates · E4 · 2026-10-01 run · 2026-11-29T23:26:27Z · https://htmldate.readthedocs.io/en/latest/evaluation.html · read
- S-D2-10 htmldate documentation · docs · dates · E4 · — · 2026-11-29T23:26:27Z · https://htmldate.readthedocs.io/en/latest/ · read
- S-D2-11 htmldate (JOSS, Barbaresi) · paper page · dates · E4 · 2020-07-30 · 2026-11-29T23:26:34Z · https://joss.theoj.org/papers/10.21105/joss.02439 · read (metadata page)
- S-D2-12 Influence your byline dates in Google Search · docs · dates · E4 · updated 2025-12-10 · 2026-11-29T23:26:28Z · https://developers.google.com/search/docs/appearance/publication-dates · read
- S-D2-13 Build and submit a sitemap (Google) · docs · sitemaps · E4 · — · 2026-11-29T23:26:28Z · https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap · read
- S-D2-14 sitemaps.org protocol · spec · sitemaps · E4 · — · 2026-11-29T23:26:29Z · https://www.sitemaps.org/protocol.html · read
- S-D2-15 schema.org datePublished · spec · vocab · E4 · — · 2026-11-29T23:26:29Z · https://schema.org/datePublished · read
- S-D2-16 The Open Graph protocol · spec · vocab · E4 · — · 2026-11-29T23:26:29Z · https://ogp.me/ · read
- S-D2-17 WHATWG HTML, text-level semantics (`time`) · spec · html · E4 · living · 2026-11-29T23:26:32Z · https://html.spec.whatwg.org/multipage/text-level-semantics.html · read (§ time)
- S-D2-18 Carbon Dating the Web (SalahEldeen & Nelson) · paper · dates · E4 · 2013-04 · 2026-11-29T23:26:29Z · https://arxiv.org/abs/1304.5213 · read (abstract)
- S-D2-19 RFC 6596 The Canonical Link Relation · spec · urls · E4 · 2012-04 · 2026-11-29T23:26:30Z · https://www.rfc-editor.org/rfc/rfc6596.txt · read
- S-D2-20 How to specify a canonical URL (Google) · docs · urls · E4 · — · 2026-11-29T23:26:30Z · https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls · read
- S-D2-21 Localized versions / hreflang (Google) · docs · language · E4 · — · 2026-11-29T23:26:34Z · https://developers.google.com/search/docs/specialty/international/localized-versions · read
- S-D2-22 Web Data Commons structured data · dataset page · structured-data · E4 · release 2025-01-10 · 2026-11-29T23:26:31Z · https://webdatacommons.org/structureddata/ · read
- S-D2-23 WDC extraction report, October 2024 corpus · dataset stats · structured-data · E4 · 2025-01 · 2026-11-29T23:27:59Z · https://webdatacommons.org/structureddata/2024-12/stats/stats.html · read
- S-D2-24 Organize the Web: WebOrganizer (Wettig et al.) · paper · classification · E4 · 2025-02 (ICML 2025) · 2026-11-29T23:26:31Z / 23:28:45Z · https://arxiv.org/abs/2502.10341 · read (HTML)
- S-D2-25 GlotLID (Kargaran et al.) · paper · language-id · E4 · 2023-10 (EMNLP 2023) · 2026-11-29T23:26:31Z / 23:28:45Z · https://arxiv.org/abs/2310.16248 · read (HTML, partial)
- S-D2-26 FineWeb2 · paper · corpora/language-id · E4 · 2025-06 · 2026-11-29T23:26:33Z / 23:28:45Z · https://arxiv.org/abs/2506.20920 · read (HTML §4.1–4.2)
- S-D2-27 spaCy Facts & Figures · docs · nlp · E4 · — · 2026-11-29T23:26:32Z · https://spacy.io/usage/facts-figures · read
- S-D2-28 GLiNER (Zaratiana et al.) · paper · nlp · E4 · 2023-11 · 2026-11-29T23:26:32Z · https://arxiv.org/abs/2311.08526 · read (abstract)
- S-D2-29 aho-corasick (Rust crate README) · oss · strings · E4 · — · 2026-11-29T23:26:32Z · https://raw.githubusercontent.com/BurntSushi/aho-corasick/master/README.md · read
- S-D2-30 resiliparse `detect_fast` docstring (installed package) · oss docs · language-id · E4 · — · 2026-11-29T23:26:10Z (install) · package documentation (pip) · read
- S-D2-31 Local metadata measurement (120 public pages from 39 news and blog feeds plus 18 seed URLs; htmldate 1.11.0, trafilatura 2.4.0, resiliparse, pyahocorasick) · measurement · metadata · E5 · — · 2026-11-29T23:30:26Z–23:30:51Z · session scratchpad (not redistributed) · run

**Claims:**
- CL-D2-1 · Exa `publishedDate` = estimated creation date from HTML, UTC, day-only at midnight · E2 · contract · 2026-11-29 · VERIFIED · S-D2-01
- CL-D2-2 · Exa date filters return only links with a published date in range · E2 · contract · 2026-11-29 · VERIFIED · S-D2-01
- CL-D2-3 · Exa categories: enum of six plus open-string hints; renames 2025-12-19 and 2026-07-23 · E2/E1 · contract · 2026-11-29 · VERIFIED · S-D2-01, S-D2-04
- CL-D2-4 · Exa: each page yields dozens of artifacts incl. metadata; news changes hourly, papers never · E1 · data platform · 2026-01 · VERIFIED · S-D2-07
- CL-D2-5 · Google uses several date factors; visible and structured must match; no future dates · E4 · dates · 2025-12-10 · VERIFIED · S-D2-12
- CL-D2-6 · Google uses `lastmod` only if consistently and verifiably accurate · E4 · sitemaps · — · VERIFIED · S-D2-13
- CL-D2-7 · Heuristic date extraction reaches A 0.863 (fast) / 0.903 (extensive) on 1,000 dated pages · E4 · dates · 2026-10-01 · VERIFIED · S-D2-09
- CL-D2-8 · External carbon-dating sources: 75.90% estimated, 32.78% correct · E4 · dates · 2013 · VERIFIED · S-D2-18
- CL-D2-9 · Local: declaration cascade 85% coverage, 97.7% precision; Last-Modified 8/21 · E5 · dates · 2026-11-29 · VERIFIED · S-D2-31
- CL-D2-10 · Local: extensive heuristic dated 17/18 undated pages, several fabricated · E5 · dates · 2026-11-29 · VERIFIED · S-D2-31
- CL-D2-11 · 51.25% of Common Crawl pages carry structured data; JSON-LD on 833.8M of 2.39B · E4 · structured data · 2024-10 · VERIFIED · S-D2-23
- CL-D2-12 · Local: structured types identify news (36/41) but not blogs (9/61 BlogPosting) · E5 · classification · 2026-11-29 · VERIFIED · S-D2-31
- CL-D2-13 · WebOrganizer format classifier: 91.8% avg / 80.5% worst agreement with confident 405B labels; 140M · E4 · classification · 2025-02 · VERIFIED · S-D2-24
- CL-D2-14 · Google does not use `lang`/`hreflang` to detect page language · E4 · language · — · VERIFIED · S-D2-21
- CL-D2-15 · CPU NER ≈ 10k words/s; transformer NER ≈ 0.7k CPU / 3.8k GPU words/s · E4 · nlp · — · VERIFIED · S-D2-27
- CL-D2-16 · Local: Aho-Corasick ≈ 348 B/alias, 11–21 MB/s per Python core · E5 · mentions · 2026-11-29 · VERIFIED · S-D2-31

**Glossary:**
- `t_mod` — last *significant* modification time of a page (content projection changed); distinct from `t_pub`.
- evidence family — a class of date/title/author signal with its own trust (typed SD, OG, named meta, byline text, `time`, URL path, discovery).
- template date — a date shared by ≥ θ of a host's pages; treated as boilerplate.
- stickiness — the rule that a confident `t_pub` survives later observations without stronger evidence.
- `und` / `zxx` — undetermined language / no linguistic content (code, data).
- format × source type — D2's two-axis category taxonomy; public categories are predicates over it.
- materiality hash (`material_hash`) — hash of served metadata fields; gates downstream emission.
- selective gazetteer — the KE alias dictionary restricted to low-ambiguity, high-prior aliases.

**Contracts:**
- CT-D2-01 `DocEvidence` · D2 → D2 resolution, K1 · per observation, keyed on `content_key`; immutable
- CT-D2-02 `DocMetadata` · D2 → G4, H5, D3, C2, F2 (FC-1), Snapshot · per `(doc_key, obs_id)`; materiality-gated
- CT-D2-03 `MentionSet` · D2 → F2, F3, H5 · CT-D1-05 locators; identifiers + dictionary candidates
- CT-D2-04 `HostProfile` · D2 → D2, D3, C2, K2 · per host per table cut; versioned
- CT-D2-05 Alias dictionary · F3/F5 → D2 (assumed) · selective, versioned on KE cut
- CT-D2-06 Category taxonomy + public mapping · D2 → H1, G4, K1 · a release-manifest component
- CT-D2-07 Metadata definition registry · D2 → control plane, K1 · digests incl. LID and classifier model ids
- CT-B3-04 FC-1 (refined) · D2 fills `t_pub` and the `doc_meta`, language, class-label and `mentions` artifact keys; re-emits only on material change
- CT-C1-04 (consumer note) · D2's `rel_canonical` column is the source of `rel_canonical_observed` edges

**Invariants:**
- INV-D2-a (new, proposed) · metadata agreement: filter columns and returned `publishedDate`/language/category come from the same `(doc_key, obs_id)` row · serving, index · refines INV-11
- INV-D2-b (new, proposed) · date stickiness across observations · D2 · refines INV-7 practice
- INV-D2-c (new, proposed) · conservation of emission: no downstream re-emission without a served-field change · data platform · refines INV-2 / INV-24
- INV-7 · refined: `t_mod` proposed as a registered clock; `t_pub` carries precision and family
- INV-15 · confirmed for date and category filters (unknown never satisfies)

**Conflicts:**
- CF-D2-1 · Exa "returns results only in that language" vs our `und`-passes rule (recall-preserving) · compatible delta; X2 to ratify (OQ-D2-2)
- CF-D2-2 · B1 `id` = canonical URL vs C1/D2 "canonical is evidence; D3 selects" · ownership to confirm in D3 (OQ-D2-6)
- CF-D2-3 · B2 `classify_cpu_ms` 5 ms is shared by D2 and D3 with no split · OQ-D2-3

**Open questions:** OQ-D2-1 … OQ-D2-9 (above); OQ-D2-1 and OQ-D2-2 are q-candidates.

**Risks:**
- RK-D2-1 · Date quality on the served mix is unmeasured beyond a news/blog sample (n = 102); evergreen fabrication could pollute date filters · mitigated by D3/D11; measure at v0
- RK-D2-2 · Category precision for `personal site` depends on host profiles that need enough pages per host; small hosts stay `abstain` · K1 slice
- RK-D2-3 · The off-the-shelf format classifier is English-only; non-English category quality relies on rules and kNN · K1 per-language slice
- RK-D2-4 · Gazetteer memory grows with the KE; per-worker cap may bind before 10× · shard by prefix
- RK-D2-5 · Excluding undated documents from date filters may lose recall versus Exa if Exa imputes dates · OQ-D2-1 probe

**Design inputs:**
- DI-D2-1 · Two-layer evidence/resolution with materiality-gated emission (D1) → E2, E4, F2
- DI-D2-2 · Date rank table and rules 1–8 (D3) → G4, H (recency), K1
- DI-D2-3 · Unknown dates excluded from filters; labelled discovery estimate (D4) → H1, G4, B1
- DI-D2-4 · `und`/`zxx` pass the query-language filter (D5) → H1
- DI-D2-5 · Category cascade without training; public mapping as manifest component (D6) → H1, G4, G5, K1
- DI-D2-6 · Mentions: identifiers + selective gazetteer; index-query backfill (D9) → F2, F3, G1
- DI-D2-7 · Filter encodings ≈ 9 B/doc and per-document agreement (D12) → G4, G5, H5
- New assumptions for `assumptions.csv` (OQ-D2-7): `d2_cpu_ms` 3 · `fmt_classifier_fraction` 0.15 · `alias_dict_hot_size` 1e7 · `alias_bytes` 348 · `doc_meta_bytes` 500 · `d2_filter_ram_bytes` 9
