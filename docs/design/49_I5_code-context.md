# 49_I5 — Code context: a registry-anchored code slice of the general index, version attribution as interval evidence, examples as unit annotations, an example-first context policy with documentation fallback, and a hallucination-aware evaluation harness

**Stream:** I (agentic products)
**Ledger rows covered:** I5. It also discharges the I5 items handed over by `44_H5` (§6.8: "I5 owns the policy values" of ContextPack policy `code`), `21_D1` (§1: code blocks verbatim with a language tag, `extras.codeBlocks`), `12_B4` (QC-09 routing, D7a "no separate code index", slice S-QC09), `11_B1` §4.8 (the capability survives as a query class, a corpus and I5's ranking and extraction), `43_H4` (the QC-09 "version match (≤ 2)" feature whose values were left open), `40_H1` (the semver and code-symbol detectors; "code corpus slice for QC-09" at C1) and DI-128 / DI-151 (context budgeting; the code-context drill).
**Researched:** 2026-11-30 (sources fetched 2026-11-30T00:30:44Z–00:36:47Z; written from 2026-11-30T00:38:16Z)
**Author:** W2 row worker (Claude Opus 5.5, fresh context; common brief v3; ROW brief)
**Depends on notes:** `44_H5` (dep H5; read on the verdict, §2 contracts CT-H5-01…08, §6.5 allocator, §6.8 context packs, D1–D14 titles, F4); `21_D1` (dep D1; read on the verdict, FR-5, §5 IR (`code {text verbatim, lang?, lang_source}`), §7.4 structured elements, F2 WebCode, REQ-D1-04/12). Also read: `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen at G1 by Q-38: §4.1, §4.2, §6.3, §7 lanes, §8 routing), `11_B1` §4.8, `12_B4` F10, D7a and the QC-09 routing rows, `43_H4` (QC-09 rows, version-match feature), `42_H3` (QC-09 budgets), `40_H1` (S2 detectors), `22_D2` (format and source-type labels), `23_D3` (CT-D3-02 dup clusters), `03_A3` F29, `04_A4` timeline #19, #27 and F11, `09_A8` (MCP tool catalogue), `08_A6` A6-103 / A6-126 via DI-128 / DI-151, the invariants register, `docs/design/capacity/` (worksheet rows in backticks).
**Confidence overall:** medium. The shape (code as a query class and corpus slice of the general index, with no endpoint) is DOCUMENTED by Exa and already ratified in HLD v1. The mechanisms (version attribution from URL, alias and section evidence; examples as block-bounded unit runs; example-first packing with fallback; deterministic hallucination checks before LLM judges) rest on three or more source families that agree: Exa E1/E2, E4 papers, E4 OSS and engineering write-ups, E4 standards and registry docs, and our E5 arithmetic over the worksheet. Every share, threshold and size is a PROPOSED E5 starting point. No code-context quality has been measured on our corpus, and the share of code queries in an Exa-like workload is **unknown**.

> **How to read this note.** The verdict comes first. §0 covers requirements, §1 numbers, §2 interfaces, §3 the data model, §4 findings (F1–F12), §5 the design on one page, §6 deep dives, §7 decisions (D1–D13), §8 trade-offs and alternatives, §9 failures and drills, §10 evolution and §11 invariants. A non-normative reference-product note and the four required closing sections follow. Labels: DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids (`CT-I5-*`, `INV-I5-*`, `REQ-I5-*`, `OQ-I5-*`, `RK-I5-*`, `DI-I5-*`, `S-I5-*`, `CL-I5-*`, `CF-I5-*`, `A-I5-*`) await the coordinator's fold. No paid calls were made (spend $0). The Exa API key was not used, because this brief grants none.

---

## Verdict

1. **I5 is a policy bundle over the one search surface, not a product with its own index or endpoint.** Exa deprecated `POST /context` ("Exa Code"). Its replacement is "Search with highlights and assemble the context in your application", and code and docs are now a data category of the general index (DOCUMENTED, F1). HLD v1 already fixes the shape: `/context` returns 410, and code is QC-09 plus a corpus (`11_B1` §4.8; Y2 §4.1). I5 therefore owns five things inside that frame: (a) the **code slice** of the corpus, anchored on package registries; (b) two derived columns, **`code_facets`** (package, version, source kind) and **`code_examples`** (example annotations over H5 units); (c) a published **`PackageCatalogue`** release component that resolves version intent at query time; (d) the values of ContextPack policy **`code`**; (e) the **hallucination-aware evaluation** slice S-QC09.
2. **The load-bearing problem is version, not relevance.** Version-conditioned generation is hard even for frontier models: on one benchmark GPT-4o reaches pass@10 of 39.9% (F7). Exa's own advice is "Include the release channel or version when compatibility matters" (F1). In Exa's WebCode tasks, 77% of the cited evidence is GitHub issues, PRs, release pages or changelogs (E5 count over E1 data, F3). So the code slice must be *fresh on release*, and every code document must carry a version **interval** with its evidence rule and clock.
3. **Version attribution is ordered evidence over intervals, and unknown stays unknown.** The evidence rules, in order, are: a versioned URL segment that matches a known release; a repository ref in the URL; an alias slug (`latest`, `stable`, `next`) resolved against the catalogue *as of `t_fetch`*; changelog section headings (section-level); an in-page version banner; a temporal bound from `t_pub` against release dates; otherwise `unknown` (INV-15). The rules follow how documentation systems actually publish versions. Read the Docs builds `stable` from "your greatest stable semantic version number release" and excludes pre-releases, and Docusaurus routes `/docs/1.0.0/…` against an unversioned latest (F8).
4. **Version intent changes ranking and labels, never a silent filter on Search.** H1 infers a `CodeIntent` (packages, version spec, symbols). H4 scores the version-match feature as MATCH +2, NEAR +1, UNKNOWN 0, MISMATCH −2. Under SemVer, major version 0 means "Anything MAY change at any time", so NEAR collapses to MISMATCH (F8). The pack header tells the agent what each item is (`pydantic@2.9 · api_reference · MATCH`). *Strict* version policy exists only for agentic callers that hold a lockfile-grade version, and it discloses what it removed. This keeps INV-20 and INV-21: inference never adds or relaxes a hard constraint.
5. **Examples are annotations over H5's unit layer, not a separate index at C1.** Exa DISCLOSED a "dedicated code-example index sourced from GitHub and Exa's web index" with "code-specific retrieval models" (F2). We build the same *example records* as a derived column, which is cheap: ≈ 96 B × 10¹⁰ examples ≈ 0.96 TB per region, +0.27% of the content store (§1). We select examples *inside* retrieved documents, in the same window-scoring pass H5 already runs. A dedicated example index is a C2 step gated by S-QC09. Scoped to the 10⁵ highest-demand packages it costs ≈ 20 GB of RAM per replica, so cost does not block it. Missing evidence that the gate requires it does.
6. **Example ranking is a CPU ensemble over the light scores H5 already computes.** Exa says it reranks examples with "an ensemble method that maximizes recall and quality" (F2). Our ensemble combines calibrated light cross-encoder relevance, exact symbol coverage, the version state, source authority, parse health (an error-tolerant parser, F10), example kind and cluster novelty. Running the heavy reranker over 20 examples per `auto` QC-09 request would cost ≈ 19.5 GPU-ms each, ≈ +33 provisioned read GPUs (+12%, ≈ $166k/month). That number rules it out at C1 (§1.3).
7. **The pack is example-first, with a documented documentation fallback and selective omission.** exa-code returned "a few hundred tokens" of code examples when they were enough. "Otherwise, we return full documentation pages" (F2). Policy `code@1` works the same way under a token budget. Pass 1 covers each query symbol with its best compatible example. A sufficiency test then decides between more examples and prose API sections. When nothing clears a relevance floor, the pack shrinks and is flagged instead of being padded. Retrieval can *hurt*: one study measured a 39.02-point drop on high-frequency APIs when documentation came from a sub-optimal retriever (F6).
8. **Freshness is release-triggered, and it is cheap.** Registry metadata (PyPI: 954,896 projects and 10,353,773 releases; crates.io: 391,458 crates, measured 2026-11-30, F9) enters the KE as a vendor-like source. A new release emits a recrawl request for that package's docs root, changelog, release page and README. At ≤ 20 URLs per release and an assumed ≤ 10⁵ releases/day, that is ≤ 2×10⁶ fetches/day, or 0.026% of `fetch_success_per_day`. Release events are the cheapest freshness signal in the whole corpus.
9. **Evaluation is hallucination-aware: deterministic checks first, discriminative judges second, execution last.** A package that the registry does not list is a fact the catalogue can check, with no LLM (package hallucination rates are ≥ 5.2% for commercial models and 21.7% for open-source ones, F6). Groundedness is judged discriminatively ("does this context contain the answer?"), the formulation WebCode adopted because correctness clusters at ≈ 86% across providers (F3). Version-conditioned tasks run in a sandbox and are generated from releases after the test model's cutoff. Every report carries four negative controls (no context, irrelevant context, wrong-version context, a nonce API) and a **context-harm** rate.
10. **Supply-chain safety is part of correctness for this class.** A coding agent may *install* what the context names. So I5 is extractive end to end. It never generates a package name. In `extended`, each package reference is annotated with whether the catalogue knows it and how old it is. `compat` stays wire-identical (INV-18).

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What I5 owes.** A coding agent asks a programming question: an API call, a configuration, an error, a migration, or a library choice. It must get back the smallest set of *verbatim, current, version-correct* excerpts, code first, that lets it write working code. Every excerpt must trace to source bytes, and nothing may come from a removed page. It reaches us in three ways:
- **Search (`compat`)**: `POST /search` with `contents.highlights`, the documented recipe (F1). The wire is unchanged. I5 changes what QC-09 highlights *select*.
- **Our agentic products**: I1 Answer, I2 deep loops and Agent runs, and the synthesis engine consume CT-H5-05 `ContextPack` with policy `code` when H1 labels a step QC-09.
- **The client recipe**: documentation and an SDK helper that turn `results[].highlights` into a token-budgeted context string, Exa's own migration advice made concrete (`11_B1` §4.8).

**In scope:** the code-slice definition (seeds, source kinds, refresh triggers); registry source mappings; the `PackageCatalogue` component; the `code_facets` and `code_examples` column definitions; `CodeIntent` semantics; version-match semantics and values; the example ensemble; policy `code@v` values; the S-QC09 harness and gates; code-specific safety annotations.

**Out of scope (owners):** extraction and the IR (D1); units, windows, highlight scoring and the pack builder mechanics (H5); the router and detectors (H1); generator budgets and fusion (H3); rerank models and depths (H4); lexical analysers and postings (G1, which had no note at writing); filter postings (G4); the release manifest (G5); the KE engine and vendor ingest (F1, F2, F5); fetch, politeness and scheduling (C2–C4); removal (K3); the eval plane runtime (K1); the LLM gateway (I4).

**The hard part.** Code queries put a rare literal (`asset_uris`, `@materialize`), a version (`v0.20.0-Beta`) and an intent ("mark this function as producing the asset") into one string. Their answers live in pages that change on every release. The model reading the answer has often *memorised an older version*. So a plausible but stale excerpt is worse than none, because it confirms the hallucination.

### 0.2 Functional requirements (prioritised)

| # | Requirement | Tier |
|---|---|---|
| FR-1 | QC-09 Search returns highlights that prefer compact, verbatim code examples with their lead-in prose, and fall back to prose API sections when no example suffices | C1 |
| FR-2 | Every code document carries a package attribution and a version interval with its evidence rule and clock, or `unknown` | C1 |
| FR-3 | A query's version intent ("v2", "latest stable", "0.20.0-Beta", "after 1.4") resolves against the release list as of the read set's release `R` | C1 |
| FR-4 | ContextPack policy `code` packs examples first under the consumer's token budget, labels package, version and match state per item, dedups near-identical examples, and omits rather than pads | C1 |
| FR-5 | A new release of a tracked package makes its docs, changelog and release notes retrievable within a lane target | C1 |
| FR-6 | The corpus covers official docs, API references, changelogs and release notes, repository READMEs, docs and examples, issues and PRs, and Q&A. Repository source files come at C2 | C1 / C2 |
| FR-7 | S-QC09 measures retrieval groundedness, pack groundedness, version correctness, hallucination classes, execution pass rate, context harm and token efficiency, each per sub-slice | C1 |
| FR-8 | Package references in packs are verified against the catalogue (flag in `extended`). No package name is ever generated | C1 |
| FR-9 | `extended` exposes per-result `codeContext{package, version, matchState, sourceKind, evidence}` and pack-item provenance | C1 |

### 0.3 Non-functional requirements

- **Latency:** QC-09 runs at `lite` (p50 200 ms, p99 600 ms) and `auto` (p50 1.0 s, p99 2.5 s) (Y2 §6.3). I5's own serving work (catalogue lookup, version state, ensemble, policy) must fit within **≤ 3 ms of CPU** and **0 extra GPU-ms** at C1 (§1.3).
- **Correctness:** version state must never be asserted beyond its evidence (INV-15, INV-I5-b). No removed content may appear in a pack, an example record or a cluster representative (INV-4).
- **Freshness:** release → docs retrievable, p50 ≤ 2 h and p99 ≤ 24 h for the demand-scoped package set (PROPOSED; §6.6).
- **Determinism:** the derived columns are pure functions of their artifact keys (INV-2). Packs are pure functions of their key (H5 D8).
- **Cost:** the code slice adds < 1% to any worksheet line (§1).

---

## 1. Numbers

### 1.1 Populations (never ratioed against one another; REQ-A7-05)

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Served documents | 1.00×10¹¹ | docs, served set, design point | design | `served_docs` |
| **A-I5-1** share of served docs that carry ≥ 1 code block | **2%** (range 0.5–5%) | docs | E5 hypothesis (no source; K1 measures) | this note |
| → code-bearing docs | 2×10⁹ (0.5–5×10⁹) | docs | derived | A-I5-1 × `served_docs` |
| **A-I5-2** example records per code-bearing doc | **5** (range 2–10) | examples / doc | E5 hypothesis | this note |
| → example records | 10¹⁰ (0.4–5×10¹⁰) | examples | derived | |
| **A-I5-3** QC-09 share of retrieval executions | **15%** (range 5–30%) | executions | E5 hypothesis. Exa reports "a surge in code search queries" with no denominator (F3); the class mix is unknown (`12_B4` OQ-B4-1) | this note |
| → QC-09 executions | 626 mean · 1,566 peak | exec/s | derived | `exec_total` 4,176 × 0.15; × `peak_factor` 2.5 |
| PyPI | 954,896 projects · 10,353,773 releases | packages, releases | measurement (E4, registry front page) | F9 |
| crates.io | 391,458 crates | packages | measurement (E4, registry API) | F9 |
| **A-I5-4** all tracked ecosystems | ≤ 10⁷ packages · ≤ 10⁸ releases | packages, releases | E5 upper bound (npm and others not measured here) | this note |
| **A-I5-5** new releases per day, all tracked ecosystems | 10⁴–10⁵ | releases/day | E5 hypothesis (UNKNOWN) | this note |
| WebCode evidence mix (e2e citations) | 70 of 124 issues/PRs · 13 release pages · 13 changelog pages | citations | E5 count over E1 data | F3 |
| WebCode RAG source URLs with a version or alias path segment | 63 of 307 (20.5%) | URLs | E5 count over E1 data | F3 |

### 1.2 Storage (per region unless stated)

| Item | Arithmetic | Result | vs worksheet |
|---|---|---|---|
| `code_facets` (doc level, plus sections for changelogs) | ≈ 64 B × 2×10⁹ | ≈ 128 GB | +0.04% of the 350 TB content store |
| `code_examples` (unit range, kind, symbol hashes, cluster id, flags) | ≈ 96 B × 10¹⁰ | ≈ 0.96 TB | +0.27% of the content store |
| G4 facet postings (`pkg_id`, version-interval ordinals, `source_kind`, `lang`) | ≈ 12 B × 2×10⁹ | ≈ 24 GB per replica, all tiers | inside G4's headroom (`38_G4` §1 pattern) |
| Lexical: identifier sub-tokens plus whole identifiers on code docs | +30% tokens on 2% of docs (E5) | ≈ +0.6% lexical bytes | G1 to confirm |
| `PackageCatalogue` (all ecosystems) | 10⁷ × 64 B + 10⁸ × 24 B | ≈ 3.0 GB per serving node | RAM-resident; C1 scope (≈ 10⁶ demand-scoped packages) ≈ 0.3 GB |
| C2 dedicated example index, demand-scoped | 10⁵ packages × 300 pages × 5 = 1.5×10⁸ examples × 136 B (`code_bits`/8 + overhead) | ≈ 20 GB RAM per replica (+ ≈ 154 GB NVMe int8 rescoring) | < 0.01% of the 230.5 TB serving RAM |
| Prior design (DI-151), for contrast | 4 chunks × 768 × 4 B × 10⁸ docs | 1.2288 TB (fp32) | the binary-code layout is ≈ 60× smaller per vector |

### 1.3 Compute and latency

- **Example scoring reuses H5's windows.** Policy `code` reserves ≤ 8 of H5's ≤ 24 windows per document for `code_lines`-anchored windows. The request cap stays at 128 windows (H5 D3), so the GPU cost is H5's ≈ 4.5 GPU-ms per highlight request, unchanged. **I5 adds 0 GPU-ms at C1.**
- **CPU ensemble:** ≤ 128 windows × ≈ 5 µs of feature work (symbol-set intersection, version state lookup, priors) is < 1 ms. A catalogue lookup is an in-RAM hash plus a binary search over the release list, < 0.1 ms. Total ≤ 3 ms, inside `lite`'s 200 ms p50.
- **A heavy rerank over examples was considered and rejected.** It would score 20 pairs × `tokens_heavy_pair` 256 × `heavy_fpt` 9.40×10⁸ FLOP/token = 4.81×10¹² FLOP per request. Dividing by (`gpu_peak_flops` 9.89×10¹⁴ × `read_mfu_heavy` 0.25) gives **19.5 GPU-ms per request**. On `auto`-like QC-09 traffic (626 × 0.64 ≈ 400 exec/s, using the auto:lite mix of 0.45:0.25) that is ≈ 7.8 busy GPUs. The worksheet's provisioned-to-busy ratio is 270 / 64.5 ≈ 4.19 (`read_gpus_provisioned`, `read_gpus_avg`), so it needs ≈ **33 provisioned GPUs (+12%)**, or ≈ 33 × $6.88 × 730 h ≈ **$166k/month**. The decision is D8.
- **Ingest CPU:** parsing and annotating examples at an assumed ≈ 1 ms per code-bearing document (E5, unmeasured) costs ≈ 556 vCPU-h for a full backfill (2×10⁹ docs). Streaming costs ≈ 1.4 vCPU at D1's ≈ 70,600 extracted docs/s × 2%. Both are negligible.
- **Release-triggered recrawl:** ≤ 20 URLs × ≤ 10⁵ releases/day = ≤ 2×10⁶ fetches/day, against `fetch_success_per_day` 7.64×10⁹, i.e. ≤ 0.026%.
- **Pack size:** exa-code returned "a few hundred tokens" (DISCLOSED, F2). Naive concatenation of 10 relevance-sized highlights (≤ 5,000 characters each, H5 D4) can reach ≈ 14,300 tokens at 3.5 characters/token. Policy `code` targets a **median ≤ 1,000 tokens** for single-API intents (PROPOSED), an order of magnitude less.
- **Eval sample size:** a sub-slice of 300 tasks gives a ±5.7-point 95% interval at p = 0.5 (1.96 × √(0.25/300)). That is the minimum per gated sub-slice (§6.8).

---

## 2. Interfaces

**Produced (provisional ids):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-I5-01** | **`CodeFacets`** (derived column `code_facets`) | I5 definition, executed by E2 → G4 (facet postings), H4 (features), H5 (pack and highlight headers), H1 (demand aggregates), K1 | key `H(code_facets_def@v, content_key, catalogue_cut)`; doc level `{pkg_ref?, ecosystem?, version: Interval \| alias(name, resolved, t_fetch) \| unknown, evidence_rule, confidence, source_kind, is_official, langs[], code_density}`; section overrides for changelogs and multi-version pages |
| **CT-I5-02** | **`ExampleUnits`** (derived column `code_examples`) | I5 definition, executed by E2 → H5 (window prefilter, pack), C2 dedicated index (C2), K1 | `[{ex_id, block_id, u_from, u_to, ctx_u_from, kind, lang, parse_ok, symbols[u64], pkg_refs[], norm_hash, cluster_id?, tokens, flags}]`; locators are H5 units (INV-5) |
| **CT-I5-03** | **`PackageCatalogue@gen`** (release component) | KE projection via FC-4 (CT-B3-06), built by I5's definition, published in the G5 manifest → H1 (dictionary), H4, H5, I5 policy, K1 eval harness | `{ecosystem, name, norm_name, aliases[], pkg_id, docs_roots[], repo_url?, releases[{version, order_key, t_release, prerelease, yanked}], dist_tags{latest, next…}, watermark(t_accept per ecosystem)}`; bound to `R` in the read set (INV-11) |
| **CT-I5-04** | **`CodeIntent`** (a facet of CT-B4-1 `QueryClassification`) | H1 → H3, H4, H5, I1, I2 | `{task ∈ api_usage \| config \| error \| migration \| discovery \| concept, packages[{pkg_id, conf}], version_spec?: {raw, interval, channel ∈ stable \| pre \| next}, version_policy ∈ best_effort \| strict, symbols[], lang?}`; `strict` only from an explicit caller signal |
| **CT-I5-05** | **ContextPack policy `code@v`** (values for CT-H5-05 `policy@v`) | I5 → H5 pack builder and QC-09 highlight selection | pass structure, weights, floors, sufficiency test, fallback shares, per-item caps, header fields (§6.5) |
| **CT-I5-06** | **`ReleaseEvent` → `RecrawlRequest`** (feeds CT-C2-03 intake) | F2 registry adapter (I5 source mapping) → C2 | `{pkg_id, version, t_release, t_accept, targets[docs_root, changelog, release_page, readme], priority = f(package demand)}`; idempotent on `(pkg_id, version)` (INV-16) |
| **CT-I5-07** | **S-QC09 suite** (task sets, controls, metrics, gates) | I5 → K1 | sub-slices, metrics and gates of §6.8; harness budgeted through I4 (INV-6) |
| **CT-I5-08** | **Code-context recipe + SDK helper** (client documentation) | I5 → J2 developer surfaces | `assembleContext(results, {tokenBudget, tokenizer})` over `results[].highlights`, in rank order, with per-result headers; mirrors policy `code` client-side |
| **CT-I5-09** | **`package_demand` aggregate** (refines CT-018 / CT-C2-05) | H1 / H5 → C2, D3, K1 | per `(pkg_id, day, region)` counts of QC-09 intents; ZDR and region-pinned tenants excluded; no raw queries |

**Consumed:** CT-D1-01 `ContentDocument` (code blocks `{text, lang?, lang_source}`, headings), CT-D1-05 `SpanLocator`; CT-H5-01 `PassageUnits` (`code_lines` units, `heading_ref`), CT-H5-02 `WindowPlan`, CT-H5-04 `HighlightSet`, CT-H5-05 `ContextPack` + `resolve()`; CT-D2-02 `DocMetadata` (format labels "documentation" and "code repository"; source type "documentation site"; `t_pub`), CT-D2-04 `HostProfile`; CT-D3-02 `DupCluster` (pattern reused for example clusters); CT-F1-1 type registry and CT-F1-8 source mapping; CT-F2-4 delivery manifest and acceptance; CT-F2-5 licence policy record; CT-B4-1 / CT-B4-2; CT-G4-01 `FilterSpec`; CT-B3-07 deny set; CT-016 model gateway (role `highlight`); CT-018 demand; CT-C2-03 `RecrawlRequest`.

**Requirements this places on owners (flagged for X2):**
- **F1:** add entity types `software_package` and `software_release`, plus the predicates `has_release`, `docs_root`, `repo_url`, `dist_tag` (CT-F1-1).
- **F2:** add registry adapters as vendor-like sources, with acceptance by `(ecosystem, serial)` (CT-F2-4). The fetch traffic goes through C3/C4 under the background identity (HD-11).
- **G1:** a code-aware analyser on code-bearing documents. It splits camelCase, snake_case and dotted paths into sub-tokens *and* keeps the whole identifier. It indexes version strings as single tokens and adds a `code_symbols` field fed from CT-I5-02 (`12_B4` F10 asked for the same).
- **G4:** facet postings `pkg_id`, `ver_lo`/`ver_hi` order-key ordinals, `source_kind`, `lang`, served only as ranking inputs or explicit filters, never as inferred filters.
- **G5:** publish `PackageCatalogue@gen` as a manifest component, as CT-G4-05 `HostCanonPolicy` is published.
- **H1:** emit CT-I5-04. A package-name dictionary match counts only with corroborating code cues, because many package names are ordinary English words (D5).
- **H4:** use the version-state values of §6.3 for the QC-09 "version match (≤ 2)" feature.
- **H5:** honour policy `code@v` (CT-I5-05), including reserved code windows in the prefilter, item headers and elision markers.
- **C1/D1:** treat an advertised Markdown variant (`page.md`, llms.txt) as an *alternate representation* of the HTML URL, used only after an equivalence check (OQ-I5-5).

---

## 3. Data model

```
PackageCatalogue@gen                       // KE projection → release component (CT-I5-03)
  package   { pkg_id u32, ecosystem u8, norm_name str, display_name str, aliases[str],
              docs_roots[url_prefix], repo_url?, first_release t, demand_rank u32 }
  release   { pkg_id, order_key u64,        // total order per ecosystem precedence (SemVer §11, PEP 440)
              version_str, t_release, prerelease bool, yanked bool, major_zero bool }
  dist_tag  { pkg_id, tag (latest | next | …), order_key }
  watermark { ecosystem, last_serial | modified, t_accept }      // INV-7: named clock

code_facets (per content_key)                // CT-I5-01; key H(def@v, content_key, catalogue_cut)
  doc      { pkg_ref {pkg_id, conf q8, via (registry_docs_root | repo_url | install_cmd | text)},
             version  { kind: interval | alias | unknown,
                        lo_key?, hi_key?, alias_name?, alias_resolved_key?, resolved_at = t_fetch },
             evidence_rule (R1…R7), conflicts[rule], source_kind, is_official, langs[], code_density q8 }
  sections [{ block_from, block_to, version{…}, evidence_rule }]   // changelog headings, multi-version pages

code_examples (per content_key)              // CT-I5-02; key H(def@v, seg_def_digest, content_key)
  [{ ex_id u16, block_id, u_from, u_to,              // code_lines units of one code block
     ctx_u_from,                                     // lead-in prose units, same section, ≤ 64 tokens
     kind (snippet | program | command | config | signature | diff | output),
     lang, lang_source (tag | guessed), parse_ok, parse_error_ratio q8,
     symbols[u64]  (imports, dotted calls, class names, config key paths),
     pkg_refs[{name, via (install_cmd | manifest | import), in_catalogue?}],
     norm_hash u64, cluster_id?, tokens u16,
     flags (risky_command, has_imports, self_contained, truncated_by_extractor) }]

CodeIntent (per request; CT-I5-04)
  { task, packages[{pkg_id, conf}], version_spec {raw, lo_key, hi_key, channel}, version_policy,
    symbols[], lang? }
```

**Why intervals and order keys.** The registries publish versions as strings keyed by version (PyPI "keyed by the release version string"; npm `versions` plus `dist-tags.latest`, F9). Precedence is ecosystem-specific: SemVer compares major, minor and patch numerically and orders pre-releases first, while PEP 440 has epochs, post-releases and dev releases (F8). So the catalogue maps every release to a per-ecosystem `order_key`, and every version claim is an interval over order keys. A query's "v2" becomes `[2.0.0, 3.0.0)` and a page under `/docs/1.0.0/` becomes `[1.0.0, 1.0.0]`, so matching is an interval intersection that costs integer comparisons.

**Why the catalogue cut is in the facets key.** Alias resolution (`latest` → 2.9.1 at `t_fetch`) depends on what the catalogue knew then. Putting `catalogue_cut` in the artifact key makes the derivation replayable (INV-2). A *later* release does not rewrite old attributions. It triggers a recrawl, which produces a new observation (§6.6).

---

## 4. Findings

### F1 — Exa's code context is a Search recipe now: `/context` is deprecated, code and docs are a data category, and the token budget across results is the application's job

**Claim:** "`POST /context` (Exa Code) is deprecated." Clients should call `/search` with `contents.highlights` and assemble `results[]` into context themselves, using `lite` for cached content or `auto` for freshness controls and options `lite` lacks. When replacing `tokensNum`, the application enforces the total token budget, since `maxCharacters` is a per-result limit. The deprecations table says deprecated APIs "remain available unless otherwise noted", and `contents.context` is deprecated too. The Code & Docs page lists package registries among its sources and advises including the release channel or version when compatibility matters, to reduce results about older releases. Its example query is "breaking changes in the latest stable release of Pydantic v2". Its request example is `type: "lite"`, `numResults: 10`, `contents.highlights: true`. `docs/reference/context.md` now serves the Code & Docs page byte for byte.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/reference/deprecations.md`; `https://exa.ai/docs/search/data/code.md`; `https://exa.ai/docs/reference/context.md` (identical bytes to `code.md`, checked with `cmp`). Re-read of 03_A3 F29 (S-050) and `09_A8` (`get_code_context_exa` = `POST /search {type: "lite", contents{highlights{query}, text{maxCharacters: 300}}}`, deprecated and off).
**Retrieved:** 2026-11-30T00:30:45Z (deprecations, code); 2026-11-30T00:31:00Z (context)
**Implication for the spec:** I5 has no endpoint. QC-09 behaviour on Search *is* the product. Our agentic products are "the application" that enforces the budget (CT-H5-05). Exa still says deprecated APIs remain available, while B1 chose 410. That divergence is recorded as CF-I5-2 and kept (B1 D14).
**Outline delta:** CONFIRMS 03_A3 F29, `11_B1` §4.8, Y2 §4.1.

### F2 — exa-code (2025-09): hybrid search, code examples extracted and reranked by an ensemble, a few hundred tokens, documentation fallback, a dedicated code-example index, code-specific retrieval models

**Claim:** exa-code "returns the exact few hundred tokens from the web needed to ground coding agents". The process: (1) a hybrid search over 1B+ web pages; (2) code examples are extracted from those pages and reranked by an ensemble method tuned for recall and quality; (3) the response is a concatenated string of typically a few hundred tokens when the examples suffice, and full documentation pages otherwise. It uses a dedicated code-example index built from GitHub and the web index, plus code-specific retrieval models. The evaluation classifies hallucinations in code-completion tasks generated from documentation (with a dependency version where relevant), using an LLM classifier given the source documentation. The worked example is a wrong-parameter hallucination (`asset_uris`).
**Status:** VERIFIED (as a dated disclosure; the internals are not inspectable)
**Evidence class:** E1
**Evidence:** `https://exa.ai/blog/exa-code.md` (post dated Sep 25, 2025; 04_A4 timeline #19).
**Retrieved:** 2026-11-30T00:30:44Z
**Implication for the spec:** Exa's mechanism is the comparison baseline for D6–D9. "Code-specific retrieval models" were in-house and trained (`36_G2` §: "code-specific"), so they are unavailable to us under HD-9. Our substitutes are off-the-shelf models plus structure (symbols, versions, kinds). The surface was deprecated about seven months later in favour of highlights (F1), which suggests the example machinery moved *inside* highlight selection. That is INFERRED, and it is the shape D6 adopts.
**Outline delta:** EXTENDS `12_B4` D7a (an Exa-disclosed dedicated index existed in 2025-09; the current docs say "data category").

### F3 — WebCode (2026-03): fresh, clean ingestion; four evaluation layers; groundedness separates providers where correctness does not; the task evidence is mostly issues, PRs, releases and changelogs

**Claim:**
- Exa's post reports "a surge in code search queries over the past year" and "built a dedicated ingestion pipeline focused on fresh, clean results over full-page chrome", because "Documentation, changelogs, and issues update constantly".
- The evaluation has four layers: contents (250 URLs, rendered gold, seven metrics including code recall); highlights as in-document retrieval; RAG over the web (317 queries per the blog, groundedness and citation precision); and end-to-end sandboxed coding tasks.
- Discriminative groundedness ("do the highlights contain the gold target answer? The judge never sees the synthesized answer") is used because "Correctness scores cluster around ~86%". The worked example is a JavaScript shell that a model "answered correctly anyway", because "it had memorized Apple's docs".
- E2E seeding uses libraries with >200 stars and releases after August 1, 2025 with ≥ 3 breaking changes or new functions, a knowledge check against a frontier model, sandbox verification that the stub fails, and a difficulty gate.
- **Our counts over the published data** (`exa-labs/benchmarks` @ `a6a9590`, last commit 2026-11-02):
  - `data/webcode/` holds `contents.jsonl` 250 rows (url, title, tags only, no gold text), `highlights.jsonl` 250, `rag.jsonl` **307** and `e2e.jsonl` 33.
  - Of the 124 e2e citations, 70 are GitHub issues or PRs, 13 are GitHub release pages and 13 are changelog pages (77% in total).
  - 63 of 307 RAG source URLs carry a version or alias path segment.
  - The grader (`benchmarks/graders/rag.py`) labels GROUNDED / PARTIAL / UNGROUNDED, forces UNGROUNDED when no source index is cited, and computes citation precision as matching URLs / citations.
**Status:** VERIFIED (blog and repo); the counts are E5 over E1 data
**Evidence class:** E1 (blog), E4 OSS (repo), E5 (counts)
**Evidence:** `https://exa.ai/blog/webcode.md`; `https://api.github.com/repos/exa-labs/benchmarks/git/trees/master?recursive=1`; `https://raw.githubusercontent.com/exa-labs/benchmarks/a6a9590b1634fd4bf6f6ea7fd80b0084489c8e2b/data/webcode/{rag,e2e,highlights,contents}.jsonl` and `…/benchmarks/graders/rag.py`, parsed with `python3 -I`.
**Retrieved:** 2026-11-30T00:30:44Z (blog); 2026-11-30T00:31:12Z (tree and files); counts at 2026-11-30T00:36:47Z
**Implication for the spec:** (i) The code slice must include issues, PRs and release pages, not only docs (FR-6). (ii) The RAG file has 307 rows against the blog's 317 queries (CF-I5-1), so we never quote the blog count as the dataset size. (iii) S-QC09 adopts discriminative groundedness and citation precision directly (D12). (iv) Rendered-gold contents quality stays D1's (D9 there).
**Outline delta:** CONFIRMS `12_B4` F10 and `21_D1` F2; EXTENDS them with the evidence-mix counts.

### F4 — Documentation-augmented generation helps unseen and low-frequency APIs, and the gain depends on retrieval quality

**Claim:**
- DocPrompting (2022) retrieves documentation for an NL intent and generates from it. It improves CodeT5 "by 2.85% in pass@1 (52% relative gain)" on CoNaLa and gains up to 6.9% exact match on a Bash set. Its motivation is that libraries "are continuously growing and changing".
- CodeRAG-Bench (2024) aggregates five source types (competition solutions, tutorials, library documentation, StackOverflow, GitHub). It finds that "current retrievers still struggle to fetch useful contexts especially with limited lexical overlap", and that generators fail to improve when their context length or ability to integrate extra context is limited.
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API `2207.05987`, `2406.14497`.
**Retrieved:** 2026-11-30T00:31:38Z
**Implication for the spec:** Code context is worth building. Lexical overlap is the failure mode, so the exact-identifier path is mandatory (D5). "Generators fail to … integrate additional contexts" argues for small, dense packs (D9).
**Outline delta:** CONFIRMS `12_B4` F10 (QC-09 is hybrid-critical).

### F5 — Example-level and structure-aware chunking matter for code retrieval; code retrieval remains hard for current models

**Claim:**
- cAST (2025) chunks code by AST, recursively splitting large nodes and merging siblings under size limits, "boosting Recall@5 by 4.3 points on RepoEval retrieval and Pass@1 by 2.67 points on SWE-bench generation" over line-based heuristics that "break semantic structures".
- CoIR (2024), ten datasets across eight tasks, reports "significant difficulties in performing code retrieval tasks even with state-of-the-art systems".
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API `2506.15655`, `2407.02883`.
**Retrieved:** 2026-11-30T00:31:38Z (cAST); 2026-11-30T00:32:44Z (CoIR)
**Implication for the spec:** Code in docs pages is already block-bounded by D1, and H5 never splits code (REQ-H5-02), so examples are natural units (D6). AST chunking is needed only for repository *source files* (C2, D7). A code-capable embedding must win a CoIR-style bake-off on our S-QC09 slice before G2 adopts a second space (OQ-I5-3).
**Outline delta:** EXTENDS `44_H5` D1 (example records over code-lines units).

### F6 — Hallucinations in code are measurable and partly deterministic: packages, low-frequency APIs, and harm from bad context

**Claim:**
- Package hallucinations (2024): 16 LLMs and 576,000 code samples. "The average percentage of hallucinated packages is at least 5.2% for commercial models and 21.7% for open-source models", with "205,474 unique examples of hallucinated package names". The authors frame this as "a novel form of package confusion attack".
- CloudAPIBench (2024): GPT-4o reaches "only 38.58% valid low frequency API invocations". Documentation-augmented generation lifts that to 47.94% but "negatively impacts high frequency APIs when using sub-optimal retrievers (a 39.02% absolute drop)". Triggering retrieval "intelligently … against an API index or … confidence scores" gives an 8.20% absolute improvement.
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API `2406.10279`, `2407.09726`.
**Retrieved:** 2026-11-30T00:31:38Z; 2026-11-30T00:31:48Z
**Implication for the spec:** (i) Package existence is a catalogue lookup, so the eval checks it deterministically and packs annotate it (D12, D13). (ii) Context can *harm*. The pack must be able to shrink (selective omission), and K1 must measure **context harm** (D9, D12).
**Outline delta:** EXTENDS DI-151 ("no-context / irrelevant-context negative controls") with a harm metric.

### F7 — Version-conditioned code generation is a distinct, hard task with its own benchmarks

**Claim:**
- VersiCode (2024) defines version-specific code completion and version-aware migration, plus a Critical Diff Check metric. It finds version-controllable generation "a significant challenge, even for GPT-4o".
- GitChameleon (2024) has 116 version-conditioned Python problems with executable tests. "GPT-4o achieves a pass@10 of only 39.9% (43.7% when provided with error feedback)".
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API `2406.07411`, `2411.05830`.
**Retrieved:** 2026-11-30T00:31:38Z
**Implication for the spec:** Version is the primary axis of the S-QC09 sub-slices (version-specific and migration). Execution-based checks belong in the harness (D12).
**Outline delta:** CONFIRMS DI-151 ("strict vs best-effort version").

### F8 — Version semantics are ecosystem-defined, and documentation systems publish versions in URLs and alias slugs

**Claim:**
- SemVer 2.0.0: "MAJOR version when you make incompatible API changes"; "Major version zero (0.y.z) is for initial development. Anything MAY change at any time"; precedence compares major, minor and patch numerically.
- PEP 440: public versions follow `[N!]N(.N)*[{a|b|rc}N][.postN][.devN]`. `~= V.N` is approximately `>= V.N, == V.*`. By default, resolvers "exclude all other pre-releases from consideration". Local version labels exist for "fully API (and, if applicable, ABI)" compatible variants.
- Read the Docs: `latest` and `stable` are managed slugs. `stable` tracks "your greatest stable semantic version number release" and "excludes pre-release versions".
- Docusaurus: `versioned_docs/version-1.0.0/hello.md` is served at `/docs/1.0.0/hello`, the latest version at `/docs/hello`, and the current version at `/docs/next/hello` (configurable via `lastVersion`).
**Status:** VERIFIED
**Evidence class:** E4 (standards and OSS docs)
**Evidence:** `https://semver.org/spec/v2.0.0.html`; `https://peps.python.org/pep-0440/`; `https://docs.readthedocs.io/en/stable/versions.html`; `https://docusaurus.io/docs/versioning`.
**Retrieved:** 2026-11-30T00:31:49Z–00:31:50Z (SemVer, PEP 440); 2026-11-30T00:32:41Z–00:32:42Z (Read the Docs, Docusaurus)
**Implication for the spec:**
- Version attribution rules R1 (path segment) and R3 (alias slug) are grounded in the two most common docs toolchains.
- An unversioned path on a versioned site means "latest at `t_fetch`", not "all versions".
- Pre-releases are excluded from "latest" and "stable" unless the query names a channel.
- Major 0 makes NEAR unsafe.
- Matching uses per-ecosystem order keys (§3).
**Outline delta:** EXTENDS `43_H4` (version-match feature semantics).

### F9 — Registry metadata is cheap and machine-readable, and its scale is bounded

**Claim:**
- PyPI JSON API: `GET /pypi/<project>/json` returns project metadata at the latest version and "a list of all releases … keyed by the release version string", including upload times, `yanked` and `requires_python`. "Metadata returned comes from the values provided at upload time and does not necessarily match the content of the uploaded files". The response carries `last_serial`.
- npm registry: a package document has `dist-tags` "with at least one key, `latest`", `versions`, `time` (`created`, `modified`), `repository`, and `readme` ("full text of the `latest` version's `README`").
- Scale (registry front page and API, 2026-11-30): PyPI "954,896 projects 10,353,773 releases"; crates.io `num_crates` 391,458.
**Status:** VERIFIED
**Evidence class:** E4 (official docs; registry-reported measurements)
**Evidence:** `https://docs.pypi.org/api/json/`; `https://raw.githubusercontent.com/npm/registry/main/docs/REGISTRY-API.md`; `https://pypi.org/`; `https://crates.io/api/v1/summary`.
**Retrieved:** 2026-11-30T00:31:49Z (docs); 2026-11-30T00:35:10Z (counts)
**Implication for the spec:**
- The whole catalogue fits in a few GB (§1.2), so serving holds it in RAM as a release component.
- `last_serial` and `time.modified` are the change signals that drive CT-I5-06.
- Registry metadata is *author-declared*. A `docs_root` or `repository` URL is a hint that must be cross-checked (D2).
**Outline delta:** EXTENDS `11_B1` §4.8(ii) ("package registries with precise version and release details").

### F10 — Code-search engines index substrings and symbols, dedup by content address, and keep commit-level consistency; error-tolerant incremental parsers make symbol extraction cheap

**Claim:**
- GitHub's code search (2023-02-06) built Blackbird because "nothing off the shelf met our needs". It uses an ngram index (a special inverted index for code) with "sparse grams", because trigrams' posting lists saturate. It shards by Git blob object id, and content deduplication plus delta indexing reduce 115 TB to ≈ 28 TB unique, with a 25 TB index including content. Results are "consistent on a commit-level basis". A query occupies one CPU core for about 100 ms, so 64-core hosts top out near 640 QPS.
- Zoekt is a trigram-based engine that "ranks search results using a combination of code-related signals like whether the match is on a symbol", with ctags recommended because "symbol information is a key signal in ranking".
- Tree-sitter is "an incremental parsing library", "Robust enough to provide useful results even in the presence of syntax errors".
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up; OSS docs)
**Evidence:** `https://github.blog/engineering/architecture-optimization/the-technology-behind-githubs-new-code-search/` (`datePublished` 2023-02-06); `https://raw.githubusercontent.com/sourcegraph/zoekt/main/README.md`; `https://tree-sitter.github.io/tree-sitter/`.
**Retrieved:** 2026-11-30T00:31:48Z–00:31:51Z
**Implication for the spec:**
- Symbol matches are a ranking signal in both engines, which motivates the `code_symbols` field and the symbol-coverage feature.
- Content-address dedup is the right idea for copied examples (`norm_hash` clusters).
- Substring/ngram indexes are built for regex over source trees. They are not needed for NL-plus-identifier queries over docs, so D5 keeps the word/identifier index and defers ngram indexing of repository source to C2+.
- An error-tolerant parser gives `parse_ok` and symbols even for fragments.
**Outline delta:** EXTENDS `12_B4` F10 (code-aware tokenisation).

### F11 — Docs-context tools resolve a library first, then query its documentation; version comes from the prompt

**Claim:** Context7 exposes `resolve-library-id(query, libraryName)` and `query-docs(libraryId, query, language?)`. "If you already know exactly which library you want to use, add its Context7 ID … Context7 can skip the library-matching step". For versions: "just mention the version in your prompt … Context7 will automatically match the appropriate version". Its library entries are "community-contributed", and "the API backend, parsing engine, and crawling engine — are private".
**Status:** VERIFIED (README); the internals are UNKNOWN
**Evidence class:** E4 (OSS README of a comparable product)
**Evidence:** `https://raw.githubusercontent.com/upstash/context7/master/README.md`
**Retrieved:** 2026-11-30T00:31:48Z
**Implication for the spec:** The two-step "resolve the package, then retrieve within it" pattern is sound. We do it *implicitly* inside H1 with the catalogue, not as a client round trip, because Exa's contract is one Search call (F1). A curated library registry trades coverage for precision. Ours is registry-seeded and crawl-filled, which is a web-scale coverage choice.
**Outline delta:** EXTENDS D2 / D5 (implicit package resolution).

### F12 — Agent-oriented docs publication and repository constraints shape ingestion

**Claim:**
- The llms.txt proposal (v2.1) asks sites to publish `/llms.txt` and "a clean markdown version" of their pages at the original URL with `.md` appended or replacing the extension. It reports "thousands of sites" and documentation platforms that generate the file.
- GitHub REST: "personal rate limit of 5,000 requests per hour", 60/hour unauthenticated, plus secondary limits ("No more than 900 points per minute").
- GitHub licensing: "without a license, the default copyright laws apply … no one may reproduce, distribute, or create derivative works from your work".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://llmstxt.org/index.md`; `https://docs.github.com/api/article/body?pathname=/en/rest/using-the-rest-api/rate-limits-for-the-rest-api`; `https://docs.github.com/api/article/body?pathname=/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository`.
**Retrieved:** 2026-11-30T00:31:49Z (llms.txt); 2026-11-30T00:32:58Z (GitHub docs)
**Implication for the spec:**
- Markdown variants are a high-quality alternate representation for docs (OQ-I5-5).
- Bulk GitHub ingestion through the API is rate-bound: 5,000/h is 1.2×10⁵ requests/day per token. So repository pages are acquired as web pages through C4 under politeness (D11), scoped by registry links and demand.
- Licence status is a per-document flag. Whether excerpts may be served for no-licence repositories is an operator policy (q-candidate).
**Outline delta:** EXTENDS C1 (discovery hints) and K3 (licence posture).

---

## 5. The design on one page

```
                 REGISTRIES (PyPI JSON, npm docs, crates …)      ─ polled by C4 (HD-11 background identity, C3 politeness)
                         │  F2 registry adapter (I5 source mapping CT-F1-8), acceptance by (ecosystem, serial)  [L2]
                         ▼
 KE: software_package / software_release entities ──FC-4──▶ PackageCatalogue@gen (G5 manifest component, CT-I5-03)
                         │                                              │ bound to R in the read set (INV-11)
                         └─ ReleaseEvent (CT-I5-06) ─▶ C2 RecrawlRequest: docs root · changelog · release page · README
                                                                        │
 ACQUISITION C1–C6 ─▶ OBSERVATION ─▶ D1 ContentDocument (code verbatim + lang) ─▶ H5 passages (code_lines units)
                                                │                                     │
                                                ├─▶ I5 code_facets  (pkg, version interval + evidence rule, source kind)
                                                └─▶ I5 code_examples (unit ranges, kind, symbols, parse_ok, norm_hash)
                                                           │ G1 code_symbols field · G4 facet postings · K1
 READ PATH (QC-09)                                         ▼
  H1: class QC-09 + CodeIntent{packages, version_spec, symbols, policy}  ── catalogue lookup (< 0.1 ms)
  H3: code-aware lexical 200 + dense 200 (+ facet boosts) → fusion (110 window)
  H4: light 100 → heavy 15 → 10 with version-state feature (+2 / +1 / 0 / −2), official-host prior
  H5: hydrate → deny → windows (≤ 8 code windows reserved/doc) → light scores
       └─ policy code@v (I5): ensemble per window → Search highlights (strings, compat) │ ContextPack (I1/I2)
             pass 1 coverage per symbol → sufficiency test → examples ∥ doc fallback → omit floor
             item header: pkg@version · source_kind · MATCH|NEAR|UNKNOWN|MISMATCH (extended + packs)
 K1 S-QC09: groundedness · citation precision · version correctness · H-PKG/H-API/H-VER · exec pass · context harm
```

---

## 6. Deep dives

### 6.1 The code slice: what is in it and why

**Mechanism.**
- **Seeds:** the catalogue's `docs_roots`, `repo_url` and `homepage` for packages in the demand-scoped set. The set is the top N by CT-I5-09 demand, plus registry popularity, plus any package named in ≥ k QC-09 intents per week (PROPOSED N = 10⁶ across ecosystems, k = 3).
- **Source kinds** (`source_kind`, a CPU rule set over URL shape, D2's format labels and HostProfile; PROPOSED):

| Kind | Typical evidence | Why it matters | Tier |
|---|---|---|---|
| `official_docs` | host or prefix ∈ the package's `docs_roots`, D2 format "documentation" | authority | C1 |
| `api_reference` | official docs + signature-shaped code blocks + reference headings | signatures and parameters | C1 |
| `changelog` / `release_notes` | `CHANGELOG`, `/releases/tag/`, "What's new" headings | version deltas; 21% of WebCode e2e citations (F3) | C1 |
| `issue_pr` | `/issues/N`, `/pull/N` on a code host | workarounds and breaking-change discussion; 56% of e2e citations (F3) | C1 |
| `repo_readme` / `repo_docs` / `repo_examples` | repository root, `docs/`, `examples/` pages | quick-starts and canonical examples | C1 |
| `qa` | Q&A hosts | error queries | C1 |
| `tutorial_blog` | everything else with code density | coverage; lower authority | C1 |
| `repo_source` | source files on a code host | symbol truth; licensing; AST chunking | C2 |

- **Admission:** the code slice is part of D3's selection, not a bypass. I5 provides a value signal (demand × authority × version-freshness need) that D3 composes like its other features. Tier assignment stays D3's (INV-17).
- **Dedup:** docs are mirrored widely (versioned copies, mirrors, aggregators). D3's near-dup clusters apply. For versioned docs, **two pages whose text is identical but whose version paths differ are both kept**, because they answer different version intents. D3 dedup must treat the `code_facets` version interval as a cluster-splitting key (a delta to `23_D3`).

**Invariant.** INV-17 (one tier per doc); INV-4 (removal applies to the slice like any doc).

### 6.2 Version attribution (CT-I5-01)

**Mechanism: ordered evidence rules.** The first rule that fires sets the interval. Later rules can only raise a `conflict`, never override.

| Rule | Evidence | Interval | Confidence |
|---|---|---|---|
| **R1** versioned URL segment | a path segment parses as a version of the resolved package *and* that version exists in the catalogue (`/docs/1.0.0/…`, `/en/v2.1/…`) | `[v, v]`, or `[v.N, v.N+1)` for a minor-only segment | high |
| **R2** repository ref | `…/blob/<tag>/…`, `…/releases/tag/<tag>` where the tag maps to a release | `[v, v]` | high |
| **R3** alias slug | `latest`, `stable`, `next`, `main`, `master`, `dev` | `latest`/`stable` → `[v*, v*]` with `v*` = greatest non-pre-release at `t_fetch` (F8); `next`/`main`/`dev` → `(v*, ∞)` (unreleased) | medium; records `alias_name` and `resolved_at = t_fetch` |
| **R4** changelog headings | heading blocks that parse as versions | per section `[v, v]` (what changed *in* v) | high, section level |
| **R5** in-page banner | the first blocks contain "Version X", or a selector's selected item | `[v, v]` | medium; conflicts with R1 are flagged |
| **R6** unversioned official page | official host, no rule above | `[v*, v*]` at `t_fetch` | low |
| **R7** third-party text | explicit "in Pydantic v2" near the code, plus the **temporal bound**: `t_pub < t_release(v)` means the page cannot document features *introduced* in v | interval from the text ∩ `(−∞, greatest release at t_pub]` | low |
| — | nothing | `unknown` | — |

**The temporal bound is the cheapest strong signal for third-party pages.** A blog post published before 2.0.0 shipped cannot show 2.0.0's new API. D2 supplies `t_pub` with a precision and confidence (`22_D2`), and the catalogue supplies `t_release`. The bound is applied only when D2's date confidence is high (PROPOSED: precision ≤ day, confidence ≥ medium). It is a ceiling, never a point estimate.

**Package attribution** (`pkg_ref.via`), in order: the host or prefix is a registry `docs_root` of exactly one package; a repository URL equals the registry `repo_url`; an install command in the page (`pip install X`, `npm i X`, `cargo add X`) names a catalogue package; otherwise text mentions with code cues. A page may reference several packages. The doc-level `pkg_ref` is the dominant one, and examples carry their own `pkg_refs`.

**Registry metadata is a hint.** PyPI metadata "does not necessarily match the content of the uploaded files" (F9). A `docs_root` counts only after the host's pages confirm it: at least one page names the package in a title or heading. This blocks a malicious package from claiming another project's docs host.

**Invariant.** INV-I5-b (proposed): every version attribution carries its rule, its clock (`t_fetch` or `t_pub`) and the `catalogue_cut`. `unknown` is never coerced to a match or a mismatch (INV-15).

### 6.3 Version intent and match semantics (CT-I5-04)

**Mechanism.**
- **Parsing the intent** (H1 S2 detectors plus the catalogue): `v2` / `2.x` → `[2, 3)`; `2.5` → `[2.5, 2.6)`; `0.20.0-Beta` → exact, pre-release channel; `latest` / `latest stable` / no version → `[v*, v*]` at `R`'s catalogue cut; `>= 1.4` / `~= 1.4` → PEP 440 or SemVer ranges per ecosystem (F8); "migrate from 1 to 2" → task `migration` with two intervals.
- **Match state** per document or section: MATCH (intervals intersect), NEAR (same major, major ≥ 1, disjoint), MISMATCH (different major, or major 0 and disjoint), UNKNOWN.
- **Values for H4's feature:** +2 / +1 / 0 / −2 (PROPOSED; K1 tunes the scalars only, HD-9). An official `UNKNOWN` page competes on relevance and is labelled.
- **`best_effort` (default, Search and packs):** ranking plus labels. **`strict`** (only from an explicit caller signal: an I2 tool argument, or an `extended` hint, OQ-I5-1): MISMATCH items are excluded from the pack. If nothing MATCH or UNKNOWN-official survives, the pack carries the `VERSION_UNMATCHED` flag and a best NEAR item, labelled. Nothing is dropped silently (INV-8).
- **No version and the task is `migration` or `api_usage`:** the default intent is "latest stable at `R`", and items for older majors are labelled as such. That is the case where stale memorised knowledge does the most damage (F3, F7).

**Invariant.** INV-20 (inference never relaxes a hard constraint) and INV-21 (classification adds and reweights, never subtracts), because inferred version intent is never a filter on Search. INV-11, because the catalogue is part of `R`.

### 6.4 Example extraction and ranking (CT-I5-02)

**Extraction mechanism** (CPU, ingest, per content key):
- **Candidates** are D1 code blocks (verbatim, language from markup, F1 of D1) mapped to H5 `code_lines` units.
- **Kind:** `command` (prompt markers, package-manager verbs), `config` (TOML/YAML/JSON tags or shapes), `signature` (one-line definitions under reference headings), `diff`, `output` (preceded by "Output", or a console tag without commands), else `snippet` / `program`.
- **Context:** the lead-in is the preceding prose units in the same section, ≤ 64 tokens. The heading path comes from `heading_ref`.
- **Parse:** an error-tolerant incremental parser (F10) for languages with a grammar gives `parse_ok`, an error ratio and symbols: imports, dotted call targets, class and function names, config key paths. Without a grammar a lexical tokenizer runs, and `parse_ok` stays unset.
- **Package refs:** from install commands and manifests (`package.json`, `requirements`, `Cargo.toml` blocks), checked against the catalogue (`in_catalogue`). Bare `import yaml` does **not** resolve to a package name, because module ≠ distribution name and the registry metadata we read does not map them (OQ-I5-4).
- **Normalisation:** `norm_hash` = hash of the code with comments and whitespace stripped and identifiers kept. Exact duplicates share a `cluster_id`; near-duplicates use D3's shingle machinery at C2.
- **Flags:** `risky_command` (piping remote scripts to a shell, `sudo` installs), `self_contained` (imports present), `truncated_by_extractor`.

**Ranking mechanism** (serving, per window anchored on an example):

`value = p_light × ρ(rank) × w_version × w_kind × w_auth × w_parse × (1 + λ·symcov) × novelty`

- `p_light` is H5's calibrated light cross-encoder relevance for the window (heading path + lead-in + code), from the memo.
- `symcov` is the fraction of query symbols and packages present in the example's symbol set and lead-in (exact, after sub-token normalisation), with λ = 1.
- `w_version` ∈ {1.0 MATCH, 0.8 NEAR, 0.7 UNKNOWN, 0.2 MISMATCH} under best-effort.
- `w_kind`: snippet, program, config and signature 1.0, command 0.9, diff 0.7, output 0.3 (1.0 for `error` tasks).
- `w_auth`: official_docs and api_reference 1.0, repo_examples 0.95, changelog 0.9 (1.0 for migration), issue_pr 0.8, qa 0.75, tutorial_blog 0.7.
- `w_parse` = 1.0 if `parse_ok`, 0.8 if unset, and down to 0.5 by error ratio.
- `novelty` is H5's 5-gram Jaccard novelty, and clusters are collapsed to their best member.

All weights are PROPOSED scalars that K1 fits on S-QC09, with no model training (HD-9; `23_D3` REQ-D3-17 pattern).

**Why this ensemble.** Each factor targets a failure that a single cross-encoder cannot see:
- The light model (English MS MARCO, `43_H4`) is weak on code tokens (F5: code retrieval is hard), so `symcov` supplies the exact-literal signal that lexical retrieval found (F4).
- `w_version` carries version, which relevance models ignore (F7).
- `w_parse` and `w_kind` filter extraction noise (F3: chrome and sidebars).
- `novelty` collapses copied examples (F10: content-address dedup).

**Invariant.** INV-5 (an example is a unit range with D1 locators); INV-2 (the columns are keyed by definition and inputs); INV-24 (no re-annotation of byte-identical refreshes: the key includes `content_key`).

### 6.5 Policy `code@1` (CT-I5-05): example-first, doc fallback, omit rather than pad

**Mechanism** (extends H5 §6.5/§6.8; token costs in the consumer's tokenizer):
1. **Candidates:** all scored windows of the ranked results (≤ 128). Up to 8 per document are reserved for windows anchored on example records, so code is never crowded out by prose in the prefilter.
2. **Pass 1, coverage:** for each detected query symbol or package (≤ 4), take the best window by `value` among results 1–5 whose `p_light ≥ 0.5` and whose state is not MISMATCH.
3. **Sufficiency test:** examples suffice if every detected symbol is covered by a selected example *and* the best example's `p_light ≥ 0.6` (PROPOSED). Queries with no detected symbols (`concept`, `discovery`) skip straight to step 5.
4. **Sufficient → example fill.** Greedy by `value / tokens` over example windows until the budget is spent or `value` falls below the floor (`p_light ≥ 0.3`). Up to 20% of the budget may go to the lead prose window of the top official result.
5. **Insufficient → documentation fallback.** Up to 60% of the remaining budget goes to prose windows from `api_reference` / `official_docs` results, in document order. A short section (≤ 600 tokens) is taken whole, the budgeted form of exa-code's "return full documentation pages" (F2). The rest is filled greedily from examples.
6. **Selective omission:** if no window clears `p_light ≥ 0.35`, the pack holds only the top result's best window and carries `LOW_CONFIDENCE_CONTEXT`. The consumer (I1, I2) decides whether to search again or answer from memory with a caveat. This is CloudAPIBench's "trigger retrieval only when needed" lesson applied to packs (F6).
7. **Per-item caps:** an example longer than its share (default ≤ 400 tokens) is reduced to the `code_lines` units that contain matched symbols plus the import lines, joined by a verbatim elision marker `… [N lines omitted] …`. Elision is labelled and never silent, units are never split (REQ-H5-02), and the result stays checkable through locators.
8. **Item header** (≈ 12 tokens beyond H5's ≈ 24): `pkg@version (rule) · source_kind · MATCH|NEAR|UNKNOWN|MISMATCH · t_fetch`.
9. **Order:** items by rank. Within an item, the lead-in comes before the code.

**Search `compat` (FR-1).** For QC-09, `highlights: true` uses steps 1–7 *per URL*, so a result's highlight is its best example plus lead-in, or its best prose window. The response is strings only (INV-18). `extended` adds `codeContext` and provenance.

**Invariant.** INV-5 (citations ⊆ pack ⊆ hydrated results); INV-4 (the pack is built after the deny re-check); INV-I5-a (proposed: every package name and code line in a pack is verbatim from a cited source).

### 6.6 Release-triggered freshness (CT-I5-06)

**Mechanism.**
- **Registry adapters** poll change signals: PyPI `last_serial`, npm `time.modified`, crates.io index updates. Polling is per ecosystem, every 60 s for the demand-scoped set and hourly for the long tail (PROPOSED). The adapters run under F2's acceptance (CT-F2-4) on lane **L2** (vendor feed → indexed).
- **A new release** updates the KE (`software_release`). The catalogue is republished at the next G5 release (Δ ≈ 60 s), and one `ReleaseEvent` per `(pkg_id, version)` is emitted. It is idempotent (INV-16).
- **C2** turns the event into `RecrawlRequest`s for the docs root (and the `stable`/`latest` alias pages), the changelog, the release page and the README, with priority from package demand. C3 politeness applies per host. Monorepo storms that publish many packages to one docs host are coalesced per `docs_root` (§9 FD-6).
- **Composite lane metric** `LR` (release → docs retrievable) runs from the registry `t_accept` to `t_act` of the recrawled docs root's new observation. Its population is demand-scoped packages with an existing docs root. Targets: p50 ≤ 2 h, p99 ≤ 24 h (PROPOSED). It is reported by K2 as a derived lane, with clocks named (INV-7).
- **Stale alias detection:** a doc attributed `alias(latest → v_old)` whose package now has `v* > v_old` is *known stale*. Its match state for a "latest" intent is computed against `v_old`, not `v*`, so the staleness shows up as NEAR or MISMATCH rather than being hidden.

**Invariant.** INV-7 (named clocks), INV-12 (catalogue publication is forward-only), INV-16.

### 6.7 Repository content acquisition and licensing

**Mechanism.**
- Repository pages (README, `docs/`, `examples/`, releases, issues, PRs) are fetched as web pages by C4 under C3 politeness and robots. API bulk ingestion is not used: 5,000 requests/hour per token (F12) would need ≈ 80 tokens for 10⁷ pages/day, and multiplying tokens to raise a limit is the wrong posture.
- Scope: repositories linked from catalogue entries in the demand-scoped set, plus repositories that appear in QC-09 results.
- **Licence flag** per repository: SPDX identifier from the repository's licence file when detected, else `none_detected`. It is carried into `extended` through a CT-F2-5-style licence record. Serving excerpts from `none_detected` repositories follows the same snippet posture as any web page until the operator rules (q-candidate). Repository *source files* (C2) are gated on that ruling.

### 6.8 Hallucination-aware evaluation (CT-I5-07)

**Sub-slices** (each ≥ 300 tasks for a ±5.7-point interval, §1.3): `api_usage`, `version_specific` (post-cutoff releases), `migration`, `error`, `config`, `discovery`.

**Metrics, cheapest and most deterministic first:**

| Layer | Metric | How | Owner |
|---|---|---|---|
| Contents | code recall, edit similarity, table recall | rendered-gold (D1 D9) | D1 |
| Retrieval | groundedness@10, citation precision | discriminative judge sees results, never answers (F3) | I5 / K1 |
| Pack | pack groundedness; tokens per grounded pack; version correctness (share of items MATCH or official-UNKNOWN when the task names a version); wrong-version exposure | discriminative judge plus deterministic version state | I5 |
| Downstream | **H-PKG** (package not in catalogue: deterministic); **H-API** (non-existent symbol or parameter: an LLM classifier given the source docs, as exa-code did (F2); C2: a deterministic symbol table per release); **H-VER** (exists in another version); **H-DEP** (deprecated usage) | a fixed off-the-shelf test model generates code with and without the pack | I5 / K1 |
| Execution | pass rate on version-conditioned sandbox tasks | WebCode-e2e-style generation, stub-fails check (F3) | K1 |
| Harm | **context harm** = P(fail with pack ∣ pass without) | paired runs | I5 / K1 |

**Negative controls (DI-151, made concrete):** NC-none (no context); NC-irrelevant (a random pack of equal token size from another package); NC-wrong-version (the best pack built from the previous major's docs); NC-nonce (a fixture docs host serving a synthetic renamed API; only grounded systems can pass, which defeats parametric memory as D1's NC-3 does). The fixture host lives in an eval-only index and never in serving releases.

**Task generation:** from releases after the test model's training cutoff, with a knowledge check (drop the task if the model already knows it) and a stub-fails check, following WebCode's seeding (F3). Judges and test models are off-the-shelf, pinned by id in M, and budgeted through I4 (INV-6).

**Gates** (per release of any I5 definition, the catalogue builder, policy `code@v` or the QC-09 routing; REQ-B4-12 style): no sub-slice regresses beyond its interval on pack groundedness; wrong-version exposure and context harm do not increase; **H-PKG introduced by context = 0** (no pack item may introduce a package name absent from both the catalogue and the cited source); the worst sub-slice is reported, never only the mean.

### 6.9 Supply-chain and injection safety

**Mechanism.**
- Packs are **extractive**. The policy never writes code or package names (INV-I5-a).
- Package refs in examples are annotated `in_catalogue` and `first_release` age. In `extended` and in pack headers for I1/I2, an install command for a package that is absent or very new (≤ 30 days, PROPOSED) carries `UNVERIFIED_PACKAGE`.
- `risky_command` examples are never boosted (`w_kind` × 0.5) and are flagged.
- Prompt-injection text in READMEs and docs is page text inside H5's delimiters, never interleaved with instructions (H5 §6.8). Hidden text yields no units.

---

## 7. Decisions

### D1 — No endpoint: I5 is a QC-09 policy bundle over Search plus ContextPack policy `code`, with a documented client recipe

**Decision:** I5 ships no endpoint. `/context` returns 410 (B1). The capability consists of QC-09 behaviour on `/search` (FR-1), policy `code` for internal consumers, and CT-I5-08 for clients.
**Options considered:** (a) revive `/context` in `extended`; (b) an MCP-only code tool; (c) policy bundle plus recipe (chosen).
**Why not the others:** (a) contradicts Exa's documented migration (F1) and B1 D14, and creates a second product contract over the same machinery. (b) MCP tools are adapters over the API (CT-B1-24), and Exa's own `get_code_context_exa` is deprecated and was only `lite` + highlights (`09_A8`).
**Invariant:** INV-18 (compat unchanged).
**Failure mode:** clients migrating from `tokensNum` over-fill context. *Mitigation:* the recipe's budgeted assembler (CT-I5-08) and documentation.

### D2 — Registry metadata enters the KE as a vendor-like source and is served as a published `PackageCatalogue` component

**Decision:** registry adapters (F2) produce `software_package` / `software_release` entities (F1). FC-4 projects them into `PackageCatalogue@gen`, published in the G5 manifest and bound to `R`.
**Options considered:** (a) parse registry *web pages* as ordinary documents only; (b) an I5-owned package database outside the KE, queried over the network at read time; (c) KE plus a published component (chosen).
**Why not the others:**
- (a) loses typed release lists and dates, the very predicates version matching needs, and the KE boundary rule says typed attribute predicates belong to the KE (`12_B4` D8).
- (b) adds a network hop and a second source of truth, and breaks INV-11 (it is not part of the read set).
- (c) keeps one truth, enables Websets-style questions ("Python libraries released after X"), and costs ≈ 3 GB of RAM per node (§1.2).
**Invariant:** INV-11, INV-12, INV-7 (watermark per ecosystem).
**Failure mode:** registry outage → a stale catalogue → "latest" resolves to an old version. *Mitigation:* the watermark age is checked per request. Past 6 h (PROPOSED), packs carry `CATALOGUE_STALE:<ecosystem>` and "latest" items are labelled with the watermark time (FD-1).

### D3 — Version attribution is ordered evidence over intervals, with alias resolution at `t_fetch` and a temporal bound

**Decision:** rules R1–R7 (§6.2) produce `Interval | alias | unknown` with rule, clock and catalogue cut. First firing rule wins, and conflicts are recorded.
**Options considered:** (a) an LLM labels each page's version; (b) URL regexes only; (c) ordered evidence rules (chosen); (d) treat unversioned pages as all-versions.
**Why not the others:** (a) costs GPU on 2×10⁹ documents, is non-deterministic, and is unauditable (INV-2). (b) misses changelog sections, banners and third-party pages; 20.5% of WebCode RAG URLs carry a version or alias segment (F3), so URLs are necessary but not sufficient. (d) asserts compatibility without evidence (INV-15).
**Invariant:** INV-I5-b; INV-15; INV-2.
**Failure mode:** a docs site changes its URL scheme, and R1 stops firing or misfires. *Mitigation:* a per-host attribution-rule override in the I5 definition (versioned), K1's per-host version-correctness metric, and a cheap CPU backfill of `code_facets` for that host (FD-2).

### D4 — Version intent is a ranking feature and a label on Search; `strict` only from an explicit caller signal

**Decision:** best-effort by default (§6.3), with feature values +2/+1/0/−2. `strict` excludes MISMATCH from packs, with a `VERSION_UNMATCHED` flag when nothing compatible remains.
**Options considered:** (a) an inferred hard version filter; (b) best-effort only; (c) best-effort plus explicit strict (chosen).
**Why not the others:** (a) violates INV-20/INV-21 and drops UNKNOWN-version official docs, which are often the only source. (b) leaves agents that hold a lockfile unable to prevent wrong-version context.
**Invariant:** INV-20, INV-21, INV-8.
**Failure mode:** a NEAR item for a major-0 package breaks the agent. *Mitigation:* major 0 collapses NEAR to MISMATCH (F8).

### D5 — Code-aware lexical analysis and an implicit package resolution step in H1

**Decision:** G1 indexes identifier sub-tokens *and* whole identifiers, dotted paths and version strings, plus a `code_symbols` field. H1 resolves packages through the catalogue dictionary only with corroborating code cues: a symbol shape, a version literal, an install verb, or a co-occurring known package.
**Options considered:** (a) default analysers; (b) a trigram/ngram index (Blackbird, Zoekt); (c) identifier-aware word index (chosen); (d) explicit client-side library resolution (Context7's `resolve-library-id`).
**Why not the others:** (a) dense and default lexical miss limited-overlap literals (F4). (b) suits regex over source trees (F10) but costs a new index family over 10¹¹ docs for a workload that is NL plus identifiers. Revisit for repository source at C2+. (d) adds a round trip that Exa's single-call contract does not have (F1, F11).
**Invariant:** INV-21 (package detection adds boosts, never removes generators).
**Failure mode:** a package named like an English word ("requests", "click", "express") is falsely detected and boosts the wrong docs. *Mitigation:* the corroboration rule, a confidence threshold, and the S-router regret metric on QC-09.

### D6 — Examples are annotations over H5 units (CT-I5-02); a dedicated example index is C2, gated by S-QC09

**Decision:** C1 selects examples inside retrieved documents. The example records exist from C1, so a C2 index is a G5 build from an existing column.
**Options considered:** (a) a dedicated example index from day one (Exa 2025-09, F2); (b) no example records, just highlights; (c) records now, index gated (chosen).
**Why not the others:** (a) adds a generator, a publication component and a removal surface (FD-8) before any slice shows document retrieval failing. B4 D7a set the same gate. Its cost (≈ 20 GB of RAM, demand-scoped) is not the blocker. (b) cannot implement symbol coverage, kind weighting, dedup or example-first packing.
**Invariant:** INV-5, INV-2.
**Failure mode:** document-level retrieval misses pages whose only relevant content is one example deep in a long page. *Detection:* S-QC09 "example recall at document level" (gold example in a document outside the top 10). *Switch:* build the C2 index when that recall falls below the gate.

### D7 — An error-tolerant incremental parser for example quality and symbols; AST chunking only for repository source (C2)

**Decision:** parse code blocks for `parse_ok` and symbols (F10), and fall back to lexical tokenisation without a grammar. Use AST chunking (cAST-style, F5) only when repository source files are indexed.
**Options considered:** (a) no parsing; (b) LLM-based symbol extraction; (c) a parser (chosen).
**Why not the others:** (a) loses the symbol-coverage and parse-health signals. (b) costs GPU and is non-deterministic, and the parser costs ≈ 556 vCPU-h per full backfill.
**Invariant:** INV-2 (the grammar versions are in the definition digest).
**Failure mode:** a grammar upgrade shifts symbol sets. *Mitigation:* it is a definition change with a backfill, shadow-diffed (D1 D9 pattern).

### D8 — Example ranking is a CPU ensemble over light scores; no heavy reranker over examples at C1

**Decision:** the §6.4 formula, with scalars fitted on S-QC09.
**Options considered:** (a) the light cross-encoder alone; (b) heavy rerank of 20 examples per `auto` request; (c) LLM selection of examples; (d) the CPU ensemble (chosen).
**Why not the others:** (a) is blind to version, kind and exact literals (§6.4). (b) costs 19.5 GPU-ms per request, ≈ +33 provisioned GPUs and ≈ $166k/month (§1.3). (c) is reserved for deep and agent tiers, where an LLM reads the pack anyway.
**Invariant:** HD-9 (off-the-shelf; scalars only), INV-25 (no candidate is returned on a compressed-code score alone; examples carry light scores).
**Failure mode:** weights over-fit one ecosystem. *Mitigation:* per-ecosystem sub-slice reporting, and the worst slice gates.

### D9 — Policy `code@1`: example-first, sufficiency test, documentation fallback, selective omission, labelled elision

**Decision:** §6.5.
**Options considered:** (a) concatenate the top highlights; (b) examples only; (c) whole docs pages (exa-code's fallback); (d) budgeted example-first with fallback (chosen).
**Why not the others:** (a) is ≈ 14k tokens with duplicates (§1.3), and generators do not integrate more context (F4). (b) fails prose-only API pages (F2's own reason for the fallback). (c) blows the budget on long pages; WebCode pages reach "millions of characters" (F3).
**Invariant:** INV-5, INV-4, INV-I5-a.
**Failure mode:** the sufficiency threshold is mis-set, so examples crowd out the prose that holds the constraint (e.g. "this parameter is keyword-only"). *Detection:* pack groundedness on the `api_usage` sub-slice. *Recovery:* re-fit the threshold (a policy version bump).

### D10 — Freshness is release-triggered, with a composite lane `LR`

**Decision:** §6.6.
**Options considered:** (a) rely on C2's change model alone; (b) release-triggered recrawl plus demand (chosen); (c) recrawl all docs daily.
**Why not the others:** (a) learns change rates per URL and cannot anticipate a release. (c) wastes fetches on unchanged pages; the triggered path costs ≤ 0.026% of fetches.
**Invariant:** INV-7, INV-16.
**Failure mode:** a release storm overwhelms one docs host. *Mitigation:* coalescing per `docs_root` plus C3 politeness (FD-6).

### D11 — Repository content via crawl, scoped by registry links and demand; licence flags; source files at C2

**Decision:** §6.7.
**Options considered:** (a) bulk API ingestion; (b) a full mirror of public repositories; (c) scoped crawl (chosen).
**Why not the others:** (a) is rate-bound at 5,000/h per token (F12). (b) is a 115 TB-class corpus (F10) of mostly unrequested code, with licensing exposure.
**Invariant:** INV-4 (repository takedowns via K3), HD-11.
**Failure mode:** missing issues or PRs for a hot breaking change. *Mitigation:* demand-triggered recrawl of a repository's issue list when QC-09 intents for the package spike.

### D12 — Evaluation is hallucination-aware, deterministic first, with negative controls and a context-harm metric

**Decision:** §6.8.
**Options considered:** (a) correctness-only end-to-end; (b) LLM-judge everything; (c) layered and deterministic first (chosen).
**Why not the others:** (a) is masked by memorisation, with correctness clustering at ≈ 86% (F3). (b) pays for, and adds noise to, checks a catalogue answers exactly (H-PKG, F6).
**Invariant:** INV-6 (eval spend is owned and reserved).
**Failure mode:** contamination as models learn the tasks. *Mitigation:* post-cutoff regeneration every quarter, the knowledge check, and NC-nonce.

### D13 — Package-reference verification and extractive-only packs

**Decision:** §6.9.
**Options considered:** (a) no annotation; (b) drop any example that names an unknown package; (c) annotate and flag (chosen).
**Why not the others:** (a) leaves the package-confusion vector open (F6). (b) silently degrades (INV-8) and deletes legitimate examples for private or new packages.
**Invariant:** INV-I5-a, INV-8.
**Failure mode:** the catalogue lags a genuine new package, and a false `UNVERIFIED_PACKAGE` appears. *Mitigation:* the watermark-aware message ("not in catalogue as of t").

---

## 8. Trade-offs and alternatives (by mechanism)

| Concern | Chosen | Alternatives compared | Why | Switch when | Exa (labelled) |
|---|---|---|---|---|---|
| Surface | policy bundle over Search + packs | revive `/context`; MCP tool | one contract (F1) | never at C1 | **DOCUMENTED** (living docs, 2026-11-30): `/context` deprecated, recipe over Search (F1) |
| Code index | example records over units; index gated (C2) | dedicated example index; ngram/sparse-gram code index (Blackbird); trigram + symbols (Zoekt) | slice not yet failing; ngram suits regex over source | S-QC09 document-level example recall below gate | **DISCLOSED** (2025-09-25): "dedicated code-example index sourced from GitHub and Exa's web index" (F2) |
| Retrieval models | general off-the-shelf space + code-aware lexical | an off-the-shelf code-capable embedding space for the code slice (C2) | HD-9; CoIR says code retrieval is hard (F5) | a code-capable model wins the S-QC09 bake-off | **DISCLOSED** (2025-09-25): "code-specific retrieval models" (in-house; not reproducible under HD-9) |
| Example rerank | CPU ensemble over light scores | heavy cross-encoder; LLM selection | 19.5 GPU-ms ≈ +12% read GPUs (§1.3) | ensemble plateaus below gate and budget allows | **DISCLOSED** (2025-09-25): "ensemble method that maximizes recall and quality"; internals UNKNOWN |
| Fallback | prose API sections within budget | whole docs pages | budget, long pages (F3) | — | **DISCLOSED** (2025-09-25): "Otherwise, we return full documentation pages" |
| Version | interval evidence + intent feature + labels | LLM page labels; hard filters; ignore | determinism, INV-20 | — | **DOCUMENTED**: "Include the release channel or version" (F1); mechanism UNKNOWN |
| Package resolution | implicit in H1 via catalogue | explicit two-step tool (Context7) | single-call contract | never for compat | **UNKNOWN** |
| Freshness | release-triggered recrawl + demand | change model only; daily sweep | cheapest strong signal | — | **DISCLOSED** (2026-03-23): "dedicated ingestion pipeline focused on fresh, clean results" (F3) |
| Evaluation | layered, deterministic first, controls, harm | correctness-only; judge-everything | memorisation masking (F3) | — | **DISCLOSED** (2026-03-23): WebCode four layers, groundedness vs correctness; (2025-09-25) hallucination score via an LLM classifier |

---

## 9. Failure modes and drills

| # | Fault | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | Registry adapter outage; catalogue watermark ages | watermark age per ecosystem (K2); `CATALOGUE_STALE` rate | packs flag staleness; "latest" labelled with the watermark time; adapter replays from last `serial` idempotently | INV-7, INV-8, INV-16 |
| FD-2 | Docs site changes its version URL scheme; R1 misfires | per-host version-correctness drop; R1-vs-R5 conflict rate spike | per-host rule override (definition bump), CPU backfill of `code_facets` for the host, shadow diff | INV-2, INV-I5-b |
| FD-3 | Extractor regression mangles code (gutters, lost indentation) | `parse_ok` rate per host drops; D1 code-recall gate | D1 fix + backfill; examples re-derive from new `content_key` | INV-2 |
| FD-4 | New major release; agents get old-major context | `LR` lane p99 breach; wrong-version exposure on `version_specific` | priority recrawl via CT-I5-06; stale-alias items show NEAR/MISMATCH; demand-boost | INV-7 |
| FD-5 | Context harm: packs hurt high-frequency APIs | context-harm metric on paired runs | raise omission floor (policy bump); K1 gate blocks the release | INV-8 |
| FD-6 | Release storm (monorepo publishes hundreds of packages) | `RecrawlRequest` rate per docs host | coalesce per `docs_root`; C3 per-host budget; dedupe events by `(pkg_id, version)` | INV-16 |
| FD-7 | Typosquat or hallucinated package in an example | H-PKG metric; `UNVERIFIED_PACKAGE` flags | annotate, never boost; K3 policy suppression for confirmed malicious pages | INV-I5-a, INV-4 |
| FD-8 | Removal of a repository or doc whose example is a cluster representative (C2 index) | deny epoch advance; representative's doc in the deny set | deny bitmap at query time hides it; next build re-elects the next live member; hydration deny re-check prevents serving removed text | INV-4 |
| FD-9 | Prompt injection in a README targets the coding agent | K1 injection fixtures; I1 grounding check anomalies | delimiters, no instruction interleaving; hidden text yields no units; flagged pages demoted by D3 spam signals | INV-4 (policy), INV-5 |
| FD-10 | Package-name false positive in H1 ("click", "express") | S-router regret on QC-09; boost-without-hit rate | tighten corroboration rule (router release), INV-21 keeps baseline generators | INV-21 |

**Drill (FD-8, the subtle one).** *Inject:* suppress a docs page that is the representative of an example cluster of 40 copies. *Expect:* within RM1 (p99 ≤ 15 min), no Search response, pack or C2 example-index hit returns its text. Pack builds and highlights select another live cluster member, if any. *Check:* the K3 leak test over the fixture cluster, and re-render from locators shows no unit from the suppressed `content_key`.

---

## 10. Evolution (v0 → design point)

| Stage | What exists | What deliberately does not |
|---|---|---|
| **v0** (one host, 5×10⁶ docs) | catalogue for ≈ 10³ packages from PyPI/npm/crates JSON; R1/R3/R6 rules; example records; policy `code@1`; S-QC09 with ≈ 300 tasks/sub-slice and all four controls; H-PKG deterministic | no release triggers (daily poll), no repository issues, no C2 index |
| **C1** | demand-scoped slice (≈ 10⁶ packages), R1–R7, release-triggered recrawl with `LR` lane, repository README/docs/examples/releases/issues, `extended` `codeContext`, `UNVERIFIED_PACKAGE` | no dedicated example index, no source files, no second embedding space, no heavy example rerank |
| **C2** | dedicated example index (demand-scoped, ≈ 20 GB RAM/replica) if the gate requires; repository source with AST chunking (licence-gated); per-release symbol tables for deterministic H-API; optional code-capable embedding space for the slice | no training (HD-9); no regex/ngram index unless exact-substring queries fail their slice |
| **Design point** | the same contracts; ecosystems added as source mappings; catalogue ≤ 3 GB/node | no per-ecosystem special services: every ecosystem is data (a source mapping and precedence rules) |

---

## 11. Invariants upheld

- **INV-2:** `code_facets` and `code_examples` keys include the definition digest, `content_key`, `seg_def_digest` and the catalogue cut. Grammar and rule versions are in the digest.
- **INV-4:** examples are document units. The deny re-check at hydration covers packs, highlights and the C2 index (FD-8).
- **INV-5:** every example and pack item resolves to D1 locators through H5 units. Version attribution records its evidence rule.
- **INV-7:** alias resolution names `t_fetch`, the temporal bound names `t_pub`, and the catalogue watermark names `t_accept`.
- **INV-8:** `VERSION_UNMATCHED`, `LOW_CONFIDENCE_CONTEXT`, `CATALOGUE_STALE` and labelled elision. Nothing degrades silently.
- **INV-11:** the catalogue is a release component inside `R`.
- **INV-15:** unknown version is unknown.
- **INV-18:** compat responses are unchanged, and everything new is `extended`.
- **INV-20 / INV-21:** inferred version and package never filter and never remove generators.
- **INV-24:** no re-annotation of byte-identical refreshes.
- **Proposed:**
  - **INV-I5-a:** every code line and package name in a pack or highlight is verbatim from a cited source.
  - **INV-I5-b:** every version attribution carries rule, clock and catalogue cut. `unknown` is never coerced.
  - **INV-I5-c:** removal of a document removes its examples from every derived structure, including cluster representatives, within RM1.

---

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-I5-01, 2025-09-25): hybrid search over "1B+ webpages", examples "extracted … and reranked … using an ensemble", "a few hundred tokens", "Otherwise, we return full documentation pages", a dedicated code-example index, code-specific retrieval models.
> - **DOCUMENTED** (S-I5-03/04, living docs, 2026-11-30): `/context` deprecated; "Use `/search` with `contents.highlights` and assemble `results[]` into context".
> - **DISCLOSED** (S-I5-02, 2026-03-23): dedicated fresh ingestion; groundedness over correctness.

---

## Open questions

1. **OQ-I5-1: an explicit version policy on Search.** Should `extended` accept a request hint (`codeVersionPolicy: strict | best_effort`, plus an optional `{package: version}` map), or should version stay inferred from query text as Exa advises? *Hedge:* C1 ships best-effort only on Search. Strict exists for I1/I2 internal callers. *§Q candidate* (q_candidates 1).
2. **OQ-I5-2: licence posture for repositories without a licence.** Do we serve excerpts and Contents for `none_detected` repositories, and may repository source files be indexed at C2? *Hedge:* the same snippet posture as other web pages, with source files gated. *§Q candidate* (q_candidates 2).
3. **OQ-I5-3: a code-capable embedding space.** Does any off-the-shelf code-capable embedding beat the general space on S-QC09 by enough to justify a second space over the code slice? G2 owns the bake-off. *Hedge:* none at C1.
4. **OQ-I5-4: module → package mapping.** Bare imports cannot be resolved to distribution names from the registry metadata read here. Is there an affordable source (wheel metadata `top_level` files, package manifests in repositories)? *Hedge:* resolve only install commands and manifests.
5. **OQ-I5-5: Markdown variants and llms.txt.** C1/D1 must decide whether a `.md` variant is an alternate representation of the HTML URL (served under the HTML URL after an equivalence check) or a separate document. *Hedge:* alternate representation, with D3 dedup preventing double serving.
6. **OQ-I5-6: assumptions A-I5-1…5** (code-doc share, examples per doc, QC-09 share, ecosystem sizes, releases per day) need measurement. K1 measures the first two on a corpus sample at v0. CT-I5-09 measures the third. Registry stats measure the last two.
7. **OQ-I5-7: dedicated example index (fidelity).** Exa disclosed one in 2025. Is it a C1 fidelity commitment, or C2 gated by S-QC09 as proposed? *§Q candidate* (q_candidates 3).
8. **OQ-I5-8:** `23_D3` must treat the version interval as a cluster-splitting key for versioned docs (§6.1). This is a delta for X2.
9. **CF-I5-1:** WebCode's blog says 317 RAG queries, while the published `rag.jsonl` has 307 rows (at `a6a9590`). Use the dataset count.
10. **CF-I5-2:** Exa says deprecated APIs "remain available unless otherwise noted", while B1 returns 410 for `/context`. Keep B1's 410 (an intentional non-goal), and record it as a known divergence.
11. **G1 note absent at writing:** the analyser requirements in §2 are stated as requirements on G1. X2 reconciles them.

## Spec requirements emitted

1. **REQ-I5-01 (MUST)** `/context` stays omitted (410, per REQ-B1-49). QC-09 behaviour on `/search` with `contents.highlights` is the code-context product, and the client recipe CT-I5-08 is documented with a token-budgeted assembler. *Acceptance:* a 410 test; a recipe doc test that assembles ≤ budget from a fixture response.
2. **REQ-I5-02 (MUST)** `PackageCatalogue@gen` is built from KE `software_package` / `software_release` entities, published as a G5 manifest component, and bound to `R` in every read set. *Acceptance:* a manifest checker; two requests on one read set resolve "latest" identically.
3. **REQ-I5-03 (MUST)** Every catalogue release has a per-ecosystem `order_key` that implements that ecosystem's precedence (SemVer 2.0.0 §11; PEP 440), and pre-releases are excluded from `latest`/`stable` unless a channel is named. *Acceptance:* property tests on precedence fixtures from both specifications.
4. **REQ-I5-04 (MUST)** `code_facets` is a derived column keyed `H(def@v, content_key, catalogue_cut)` that applies rules R1–R7 in order and records `evidence_rule`, its clock and conflicts. Absence of evidence yields `unknown`. *Acceptance:* fixtures for each rule (Docusaurus-style, Read-the-Docs-style, repo ref, changelog, banner, temporal bound, none); replay byte-identity.
5. **REQ-I5-05 (MUST)** The alias rules resolve `latest`/`stable` against the catalogue *as of `t_fetch`* and store `alias_name`, the resolved order key and `resolved_at`. A later release never rewrites a stored attribution. *Acceptance:* fixture with a release after fetch; attribution unchanged, match state NEAR/MISMATCH for a new "latest" intent.
6. **REQ-I5-06 (MUST)** H1 emits `CodeIntent` (CT-I5-04) for QC-09, and package detection requires a corroborating code cue. *Acceptance:* a router fixture set including English-word package names; false-positive rate reported in S-router.
7. **REQ-I5-07 (MUST)** The H4 QC-09 version-match feature takes +2 MATCH, +1 NEAR, 0 UNKNOWN, −2 MISMATCH (scalars tunable by K1), and NEAR is treated as MISMATCH for major-0 packages. *Acceptance:* unit tests on interval fixtures.
8. **REQ-I5-08 (MUST)** Inferred version or package intent is never applied as a filter on Search. `strict` applies only on an explicit caller signal, and every exclusion it causes is disclosed (`VERSION_UNMATCHED`). *Acceptance:* a config audit; a strict fixture with no compatible items returns the flag and a labelled NEAR item.
9. **REQ-I5-09 (MUST)** `code_examples` records reference H5 unit ranges of one code block plus lead-in units, and carry kind, language, `parse_ok`, symbols, package refs, `norm_hash` and flags. They never split a `code_lines` unit. *Acceptance:* property tests over D1 fixtures; re-render from locators is byte-identical.
10. **REQ-I5-10 (MUST)** Example parsing uses an error-tolerant parser whose grammar versions are in the definition digest. Without a grammar it falls back to lexical tokenisation with `parse_ok` unset. *Acceptance:* a fixture with a syntax error still yields symbols; changing a grammar version changes the key.
11. **REQ-I5-11 (MUST)** H5 reserves up to 8 prefilter windows per document for example-anchored windows on QC-09, within the 24/128 caps. *Acceptance:* a long prose page with one code block yields that block's window among the candidates.
12. **REQ-I5-12 (MUST)** Example ranking uses the §6.4 ensemble on CPU over memoised light scores, with no extra model call at `lite`/`auto` at C1. *Acceptance:* a trace audit shows no added GPU calls for QC-09 `lite`/`auto`; the CPU time of the stage at p99 is ≤ 3 ms.
13. **REQ-I5-13 (MUST)** Policy `code@v` implements pass 1 coverage, the sufficiency test, the example fill or documentation fallback, selective omission with `LOW_CONFIDENCE_CONTEXT`, and labelled elision, and emits the item header `pkg@version · source_kind · match state · t_fetch`. *Acceptance:* golden-pack fixtures per branch; header present in every item.
14. **REQ-I5-14 (MUST)** Packs and QC-09 highlights are extractive: every code line and package name is verbatim from a cited source's units. *Acceptance:* a K1 audit re-renders sampled items from locators; zero mismatches.
15. **REQ-I5-15 (MUST)** QC-09 `compat` responses validate against the pinned schema. `codeContext{package, version, matchState, sourceKind, evidence}` and package-verification flags appear only in `extended`. *Acceptance:* schema tests in both profiles.
16. **REQ-I5-16 (MUST)** Registry adapters poll change signals, are accepted idempotently by `(ecosystem, serial)`, and emit one `ReleaseEvent` per `(pkg_id, version)`, which C2 turns into `RecrawlRequest`s coalesced per `docs_root`. *Acceptance:* a replay test (duplicate deliveries yield one event); a storm fixture yields bounded requests per host.
17. **REQ-I5-17 (SHOULD)** K2 reports the lane `LR` (registry `t_accept` → docs root `t_act`), with target p50 ≤ 2 h and p99 ≤ 24 h for demand-scoped packages. *Acceptance:* lane histogram present with population and clocks named.
18. **REQ-I5-18 (MUST)** The catalogue watermark per ecosystem is checked per request. Past the staleness threshold, packs carry `CATALOGUE_STALE:<ecosystem>` and "latest" items are labelled with the watermark time. *Acceptance:* an adapter-outage drill (FD-1).
19. **REQ-I5-19 (MUST)** D3 dedup treats the `code_facets` version interval as a cluster-splitting key, so identical pages for different versions are both retained. *Acceptance:* a fixture pair of versioned identical pages survives selection.
20. **REQ-I5-20 (MUST)** S-QC09 (CT-I5-07) runs six sub-slices of ≥ 300 tasks, with the metrics of §6.8, the four negative controls and the context-harm metric. Every gated release reports every sub-slice and the worst one. *Acceptance:* the K1 report schema; gate refusal on regression.
21. **REQ-I5-21 (MUST)** H-PKG is computed deterministically against the catalogue, and no gated release may introduce a pack item whose package name is absent from both the catalogue and the cited source. *Acceptance:* an H-PKG fixture; gate test.
22. **REQ-I5-22 (MUST)** Eval tasks for `version_specific` and `migration` are generated from releases after the test model's cutoff, with a knowledge check and a stub-fails sandbox check, and regenerated at least quarterly. *Acceptance:* task metadata records release dates and check outcomes.
23. **REQ-I5-23 (MUST)** Repository pages are acquired by crawl under C3 politeness and HD-11 identity, scoped to catalogue-linked and demand-observed repositories. A per-repository licence flag is recorded. *Acceptance:* a crawl audit shows no bulk API ingestion; licence flag present on repository documents.
24. **REQ-I5-24 (MUST)** Removal of a document removes its example records from packs, highlights and any example index (including cluster representatives) within RM1. *Acceptance:* the FD-8 drill passes.
25. **REQ-I5-25 (SHOULD)** CT-I5-09 `package_demand` is aggregated per `(pkg_id, day, region)` with ZDR and region-pinned tenants excluded and no raw query text. *Acceptance:* a privacy audit of the aggregate schema.
26. **REQ-I5-26 (MAY, C2)** A demand-scoped dedicated example index is built from `code_examples` when S-QC09's document-level example recall falls below its gate. *Acceptance:* the gate report id is recorded on activation.

## Register deltas

**Sources** (title · kind · domain · E-class · published · retrieved · URL · status):
- S-I5-01 · exa-code · post · exa · E1 · 2025-09-25 · 2026-11-30T00:30:44Z · https://exa.ai/blog/exa-code.md · read (re-read of S-092)
- S-I5-02 · WebCode: Search Evals for Coding Agents · post · exa · E1 · 2026-03-23 (per 04_A4) · 2026-11-30T00:30:44Z · https://exa.ai/blog/webcode.md · read
- S-I5-03 · API Deprecations · docs · exa · E2 · living · 2026-11-30T00:30:45Z · https://exa.ai/docs/reference/deprecations.md · read
- S-I5-04 · Code & Docs (incl. migrating from the Context endpoint) · docs · exa · E2 · living · 2026-11-30T00:30:45Z · https://exa.ai/docs/search/data/code.md · read (re-read of S-H5-10)
- S-I5-05 · `docs/reference/context.md` (serves the Code & Docs page) · docs · exa · E2 · living · 2026-11-30T00:31:00Z · https://exa.ai/docs/reference/context.md · read; `…/get-code-context.md` · INACCESSIBLE (HTTP 404, 2026-11-30T00:31:00Z)
- S-I5-06 · exa-labs/benchmarks (WebCode data and graders) @ a6a9590 · OSS code/data · exa · E1/E4 · 2026-11-02 (last commit) · 2026-11-30T00:31:12Z · https://github.com/exa-labs/benchmarks · read (`data/webcode/*.jsonl`, `benchmarks/graders/rag.py`); `raw…/main/README.md` · INACCESSIBLE (HTTP 404; default branch is `master`)
- S-I5-07 · Exa changelog · docs · exa · E2 · living · 2026-11-30T00:32:41Z · https://exa.ai/docs/changelog.md · read (no `/context` entry found)
- S-I5-08 · DocPrompting: Generating Code by Retrieving the Docs · paper · code-rag · E4 · 2022-07-13 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2207.05987 · read (abstract)
- S-I5-09 · CodeRAG-Bench · paper · code-rag · E4 · 2024-06-20 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2406.14497 · read (abstract)
- S-I5-10 · cAST: structural chunking via AST · paper · code-rag · E4 · 2025-06-18 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2506.15655 · read (abstract)
- S-I5-11 · VersiCode · paper · code-gen/version · E4 · 2024-06-11 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2406.07411 · read (abstract)
- S-I5-12 · GitChameleon · paper · code-gen/version · E4 · 2024-11-05 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2411.05830 · read (abstract)
- S-I5-13 · We Have a Package for You! (package hallucinations) · paper · security/code-gen · E4 · 2024-06-12 · 2026-11-30T00:31:38Z · https://arxiv.org/abs/2406.10279 · read (abstract)
- S-I5-14 · On Mitigating Code LLM Hallucinations with API Documentation (CloudAPIBench) · paper · code-rag · E4 · 2024-07-13 · 2026-11-30T00:31:48Z · https://arxiv.org/abs/2407.09726 · read (abstract)
- S-I5-15 · CoIR benchmark · paper · ir/eval · E4 · 2024-07-03 · 2026-11-30T00:32:44Z · https://arxiv.org/abs/2407.02883 · read (abstract; re-read of S-B4-29)
- S-I5-16 · The technology behind GitHub's new code search · engineering write-up · code search · E4 · 2023-02-06 · 2026-11-30T00:31:48Z · https://github.blog/engineering/architecture-optimization/the-technology-behind-githubs-new-code-search/ · read
- S-I5-17 · Zoekt README · OSS docs · code search · E4 · — · 2026-11-30T00:31:49Z · https://github.com/sourcegraph/zoekt · read
- S-I5-18 · Tree-sitter introduction · OSS docs · parsing · E4 · — · 2026-11-30T00:31:51Z · https://tree-sitter.github.io/tree-sitter/ · read
- S-I5-19 · Context7 README · OSS README · docs-context tool (competitor) · E4 · — · 2026-11-30T00:31:48Z · https://github.com/upstash/context7 · read
- S-I5-20 · The /llms.txt file, v2.1 · proposal · agent docs · E4 · 2024-09-03 (v2.1 revision) · 2026-11-30T00:31:49Z · https://llmstxt.org/index.md · read
- S-I5-21 · PyPI JSON API · docs · registry · E4 · living · 2026-11-30T00:31:49Z · https://docs.pypi.org/api/json/ · read
- S-I5-22 · npm registry API · docs · registry · E4 · — · 2026-11-30T00:31:49Z · https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md · read
- S-I5-23 · PEP 440 · standard · versioning · E4 · — · 2026-11-30T00:31:49Z · https://peps.python.org/pep-0440/ · read
- S-I5-24 · Semantic Versioning 2.0.0 · standard · versioning · E4 · — · 2026-11-30T00:31:50Z · https://semver.org/spec/v2.0.0.html · read
- S-I5-25 · Read the Docs: Versions · docs · docs tooling · E4 · living · 2026-11-30T00:32:41Z · https://docs.readthedocs.io/en/stable/versions.html · read
- S-I5-26 · Docusaurus: Versioning · docs · docs tooling · E4 · living · 2026-11-30T00:32:42Z · https://docusaurus.io/docs/versioning · read
- S-I5-27 · GitHub REST API rate limits · docs · code host · E4 · living · 2026-11-30T00:32:58Z · https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api · read
- S-I5-28 · GitHub: Licensing a repository · docs · code host/legal · E4 · living · 2026-11-30T00:32:58Z · https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository · read
- S-I5-29 · PyPI front page (project and release counts) · registry page · registry · E4 measurement · living · 2026-11-30T00:35:10Z · https://pypi.org/ · read
- S-I5-30 · crates.io summary API · registry API · registry · E4 measurement · living · 2026-11-30T00:35:10Z · https://crates.io/api/v1/summary · read
- S-I5-31 · CodeNav · paper · code agents · E4 · 2024-06-18 · 2026-11-30T00:31:48Z · https://arxiv.org/abs/2406.12276 · read (abstract; background, not cited for a claim)

**Claims:**
- CL-I5-01 · `/context` deprecated; replacement is Search with highlights assembled client-side; `tokensNum` → application-enforced budget · E2 · code context · 2026-11-30 · VERIFIED · S-I5-03, S-I5-04
- CL-I5-02 · exa-code (2025-09): examples extracted and ensemble-reranked, "a few hundred tokens", full-docs fallback, dedicated code-example index (GitHub + web), code-specific retrieval models · E1 · code context · 2025-09-25 · VERIFIED (disclosure) · S-I5-01
- CL-I5-03 · WebCode data: rag.jsonl 307 rows (blog: 317); e2e 33 tasks; 77% of 124 e2e citations are issues/PRs/releases/changelogs · E1 data, E5 count · eval · 2026-11-30 · VERIFIED · S-I5-02, S-I5-06
- CL-I5-04 · Package hallucination rates ≥ 5.2% (commercial) / 21.7% (open-source); 205,474 unique hallucinated names · E4 · eval/security · 2024-06 · VERIFIED · S-I5-13
- CL-I5-05 · DAG improves low-frequency API validity 38.58% → 47.94% (GPT-4o) but can drop high-frequency by 39.02 points with sub-optimal retrievers · E4 · code-rag · 2024-07 · VERIFIED · S-I5-14
- CL-I5-06 · GPT-4o pass@10 39.9% on version-conditioned problems (GitChameleon) · E4 · eval · 2024-11 · VERIFIED · S-I5-12
- CL-I5-07 · PyPI 954,896 projects / 10,353,773 releases; crates.io 391,458 crates (2026-11-30) · E4 measurement · registry · 2026-11-30 · VERIFIED · S-I5-29, S-I5-30
- CL-I5-08 · Read the Docs `stable` = greatest stable semver release, pre-releases excluded; Docusaurus routes versions as `/docs/<version>/…` · E4 · docs tooling · VERIFIED · S-I5-25, S-I5-26
- CL-I5-09 · GitHub code search: ngram/sparse-gram index, blob-id sharding, 115 TB → ≈ 28 TB unique, commit-level consistency, ≈ 640 QPS per 64-core host upper bound · E4 · code search · 2023-02-06 · VERIFIED · S-I5-16
- CL-I5-10 · GitHub REST primary rate limit 5,000 requests/hour per user token · E4 · code host · VERIFIED · S-I5-27
- CL-I5-11 · Heavy rerank over 20 examples per `auto` QC-09 request ≈ 19.5 GPU-ms ≈ +33 provisioned read GPUs · E5 · serving cost · 2026-11-30 · derived · worksheet rows

**Glossary:**
- *Code slice*: the demand-scoped, registry-anchored subset of the general corpus with code facets. Not a separate index.
- *Version interval*: a closed or half-open range over per-ecosystem release order keys attributed to a document or section.
- *Evidence rule (R1–R7)*: the rule that produced a version attribution.
- *Match state*: MATCH | NEAR | MISMATCH | UNKNOWN between a query version spec and a document interval.
- *Example record*: an annotation over H5 `code_lines` units plus lead-in units (CT-I5-02).
- *Documentation fallback*: allocation of pack budget to prose API sections when examples fail the sufficiency test.
- *Context harm*: P(fail with pack ∣ pass without pack) on paired runs.
- *H-PKG / H-API / H-VER / H-DEP*: hallucination classes (nonexistent package / API or parameter / wrong version / deprecated usage).
- *`LR` lane*: release → docs retrievable.
- Alias: "Exa Code" = `/context` = exa-code.

**Contracts:**
- CT-I5-01 `CodeFacets` · I5 def, E2 exec → G4, H4, H5, H1, K1 · new
- CT-I5-02 `ExampleUnits` · I5 def, E2 exec → H5, C2 index, K1 · new
- CT-I5-03 `PackageCatalogue@gen` · KE FC-4 → G5 component → H1, H4, H5, I5, K1 · new
- CT-I5-04 `CodeIntent` (facet of CT-B4-1) · H1 → H3, H4, H5, I1, I2 · refines CT-B4-1
- CT-I5-05 policy `code@v` · I5 → H5 (CT-H5-05 `policy@v`) · new values for an existing slot
- CT-I5-06 `ReleaseEvent` → CT-C2-03 `RecrawlRequest` · F2 adapter → C2 · new
- CT-I5-07 S-QC09 suite · I5 → K1 · refines `12_B4` S-QC09
- CT-I5-08 code-context recipe + SDK helper · I5 → J2 · new
- CT-I5-09 `package_demand` · H1/H5 → C2, D3, K1 · refines CT-018 / CT-C2-05
- Deltas requested: CT-F1-1 (types `software_package`, `software_release`); CT-F2-4 (registry acceptance); G1 analyser + `code_symbols` field; G4 facet postings; G5 component; H4 feature values; H5 reserved code windows, headers, elision marker.

**Invariants:**
- INV-2, INV-4, INV-5, INV-7, INV-8, INV-11, INV-15, INV-18, INV-20, INV-21, INV-24 confirmed for the code slice (§11).
- INV-I5-a (proposed): every code line and package name in a pack or highlight is verbatim from a cited source.
- INV-I5-b (proposed): every version attribution carries rule, clock and catalogue cut. `unknown` is never coerced.
- INV-I5-c (proposed): removal of a document removes its examples from every derived structure, including cluster representatives, within RM1.

**Conflicts:**
- CF-I5-1 · WebCode RAG count: blog 317 vs `rag.jsonl` 307 rows (@ a6a9590) · use the dataset count · S-I5-02, S-I5-06
- CF-I5-2 · Exa: deprecated APIs "remain available unless otherwise noted" (`/context` deprecated, not removed) vs our B1 410 · keep B1 (non-goal) · S-I5-03, `11_B1` §4.8

**Open questions:** OQ-I5-1…8 as listed above (OQ-I5-1, -2, -7 are §Q candidates).

**Risks:**
- RK-I5-1 · Version mis-attribution at scale produces confident wrong-version context · per-host version-correctness metric, rule overrides, labels (D3, FD-2)
- RK-I5-2 · Context harm on high-frequency APIs · omission floor, harm gate (D9, FD-5)
- RK-I5-3 · Supply-chain exposure via typosquatted packages in examples · extractive packs, catalogue verification (D13, FD-7)
- RK-I5-4 · Licence exposure for repository content · operator ruling (OQ-I5-2)
- RK-I5-5 · Lens staleness: Exa's code surface changed from an endpoint to a recipe within ≈ 7 months · dated lens labels (RK-005)

**Design inputs:**
- DI-I5-1 · Worksheet assumptions A-I5-1…A-I5-5 (code-doc share 2%, examples/doc 5, QC-09 share 15%, ≤ 10⁷ packages / ≤ 10⁸ releases, 10⁴–10⁵ releases/day) → B2 worksheet as new rows
- DI-I5-2 · Storage lines: `code_facets` ≈ 128 GB/region, `code_examples` ≈ 0.96 TB/region, catalogue ≈ 3 GB/node, C2 example index ≈ 20 GB RAM/replica → K4
- DI-I5-3 · D3 delta: version interval as a cluster-splitting key (REQ-I5-19)
- DI-I5-4 · H5 delta: reserve ≤ 8 code windows per doc on QC-09 (REQ-I5-11)
- DI-I5-5 · K2: lane `LR` and catalogue watermark age per ecosystem
- DI-151 disposition: discharged by §6.3 (strict vs best-effort), §6.4 (complementary evidence via novelty and clusters), D5 (exact-identifier path) and §6.8 (wrong-version / no-context / irrelevant-context controls, plus nonce and harm). Its 1.2288 TB fp32 figure is superseded by §1.2's binary-code arithmetic.
