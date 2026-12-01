# 12_B4 — Agent query taxonomy: query classes, what each needs, and the routing, index-set and evaluation-slice implications

**Stream:** B
**Ledger rows covered:** B4
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:** 03_A3 (product contracts: search types, categories, filters, freshness), 01_A7 (macro-architecture, verticals, tiers), 04_A4 (disclosure chronology: routing, hybrid, evals, demand). A prior private research corpus (not redistributed): only its operations chapter mentions query classes (as a tracing concern). It is read as **LEAD**, and nothing here rests on it.
**Confidence overall:** medium-high. The class boundaries, signals and result shapes rest on two to four independent source families each: the classic IR intent literature, agent-traffic log studies, public QA, retrieval and agentic benchmarks, and Exa's own contracts and evals. The **traffic mix** of an Exa-like API is unknown, because no source gives one. Latency, rerank-depth and candidate-count numbers are **PROPOSED** (E5) and still need sizing by B2, H3 and H4.

> **As-of rule (Q-20).** Facts are pinned to 2026-11-29. External sources were fetched 2026-11-29T20:33:16Z–20:38:01Z (stamps per finding).
> **Evidence labels.** E1 to E6 per meta-plan §5.1. "Benchmark" means a dataset paper (E4). The two agent-log studies are E4 measurements of **non-Exa** traffic. They describe agent populations, not Exa's.
> **Status of this note.** This is a **design** note. Decisions D1–D10 are PROPOSED for Y2/HLD v1 and do not bind until synthesis and the gates adopt them.

---

## Verdict

1. **An agent query has two parts: a primary class and a facet vector.** The primary class says what is being sought and in what shape. There are 14 classes (QC-01…QC-14). The facets are orthogonal constraints: time, geo, hard filters, entity type, literal spans, synthesis and horizon. "Recency" and "structured-filter-heavy" become **classes** only when their constraint dominates the retrieval plan. Otherwise they are facets on another class (D1). This follows the literature's finding that about 25% of queries are vague or multi-intent (Jansen et al., F1). A single-label scheme cannot route those queries safely.
2. **Agent traffic differs measurably from human traffic, and the differences change the design, not only the tuning.** Agents send longer queries (7.6–12.7 terms by intent class) and run fast multi-step sessions (89% of inter-step gaps are under 1 min). They also reuse terms from what they just retrieved (54%). Repetition is common: 32% of moves in one study, while a second study found agents repeat exact queries less often than humans (5% vs 12%). Agents also make fewer spelling errors (5% vs 16%) (F2). Consequences: (a) query-intent classifiers trained on human logs are suspect; (b) spelling correction should be off by default for API traffic; (c) a normalised-request cache plus a semantic cache are first-class; (d) list-building and multi-hop are a large share of agent work, where for humans they were niche. Rose and Levinson found "list" goals in only 2.1–2.9% of human queries. In ATLAS, 74% of tasks ask for ≥ 10 entities (F1, F7).
3. **Hybrid matters most where a rare literal token meets descriptive semantics.** That means exact identifiers, entity names, code, and filtered descriptive search. It matters least for long-tail descriptive queries and URL-to-URL similarity (D6). Dense retrievers lose to sparse on rare entities and salient phrases (EntityQuestions, SPAR, Luan et al.). BM25 is a robust zero-shot baseline (BEIR). Single-vector embeddings provably cannot express every top-k subset (LIMIT) (F4). This refines thesis **T4**: the hybrid gain is class-conditional and testable per slice in K1.
4. **Five classes need the Knowledge Engine query engine, not the web index** (D8). These are entity-attribute lookups, entity enumeration with structured predicates, attribute-qualified people/company/place discovery, relation multi-hop, and the claim-backed part of factual lookup. A sixth class, live state, needs **live stores** behind render-on-request views. The remaining classes are served by the web-index stack. This sharpens HD-1: the boundary is set by **whether the answer depends on typed attributes or relations with predicates, completeness or provenance**. Document topic does not set it.
5. **Routing must be safe by default.** Every class starts from the hybrid baseline. The class may **add** candidate generators, change fusion weights, rerank depth and tier, and attach verification. It may **never drop** a hard constraint, and it may never remove the baseline generators unless the class's eval slice shows no loss (D3, D4). Classification is a cascade: explicit parameters first, then lexical detectors, then an exemplar-kNN over the query embedding (no extra model call), then an LLM only in deep tiers. Under HD-9 none of these stages trains a model (D2; Q-candidate on linear probes).
6. **Each class has its own failure-cost ordering, and that ordering sets its eval metric and its abstention behaviour.** For exact identifiers, *wrong* (a near-miss presented as a match) is worse than *missing*. Exa discloses this with a `RESTRICTIONS_RELAXED` notice (F12). For enumeration, *missing* is the primary failure (row recall). For live state and recency, *stale* is the primary failure. For factual lookup, *wrong* is worse than *not attempted* (the SimpleQA grading) (D9).

---

## Requirements framing (order: requirements → numbers → interfaces)

**What the taxonomy is for.** The taxonomy is a shared vocabulary for three consumers:
- the router (H1), which needs a class and facets per request within the lite budget;
- the index set (G), which must justify each index by the classes it serves;
- evaluation (K1), whose release gates are per slice, never only global (a prior private research corpus (not redistributed) agrees: "report slices and worst important cohorts", LEAD).

**Numbers we can and cannot state.**

| Quantity | Value | Basis |
|---|---|---|
| Classic human web-log intent shares | informational 80.6%, navigational 10.2%, transactional 9.2% (1.52M Dogpile queries); navigational 11.7–15.3% (AltaVista sets); Broder's survey 24.5% navigational | F1 (E4) |
| Human "list" goal share | 2.1–2.9% | F1 (E4) |
| Geo-intent share (human, AOL 2006) | ~13% of queries | F9 (E4) |
| Agent declarative / reasoning / procedural (non-Exa API, 3.97M sessions) | 88.64% / 7.41% / 3.96% of multi-turn sessions | F2 (E4) |
| Agent query length by intent | 7.59 / 12.69 / 10.58 whitespace terms | F2 (E4) |
| Agent retrieval depth | concentrated at K ∈ {1, 5, 10}; 1.35% of sessions vary K | F2 (E4) |
| Exa's own class mix | **unknown** (no source) | Q-candidate; K1 must measure from aggregate demand (04_A4 F14) |
| Tier latency role targets | lite ~0.2 s · auto ~1 s · deep-lite ~4 s · deep 4–15 s (Exa claims, medians or approximations, not p99) | 03_A3 F9 (E2) |

Every share above belongs to a different population: human web search (2002–2008), human prompts to answer engines (2025), and agent tool calls on a research API (2025). These shares are never combined or ratioed (CONVENTIONS rule 5).

---

## Findings (evidence)

### F1 — The classic intent trichotomy and its extensions: navigational queries are a minority, list goals were rare for humans, and about a quarter of queries are multi-intent

**Claim:** Broder's navigational/informational/transactional trichotomy was refined in two later studies:
- Rose and Levinson (2004) replaced "transactional" with "resource" and subdivided informational goals into directed (closed, open), undirected, advice, locate and **list**. Over three AltaVista sets they measured navigational at 15.3%, 11.7% and 13.5%; informational at 63.0%, 61.3% and 61.5%; resource at 21.7%, 27.0% and 25.0%; and "list" at 2.7%, 2.9% and 2.1%. Their Figure 2 reports Broder's estimates as 24.5% navigational in his survey and 20% in his log analysis.
- Jansen, Booth and Spink (2008) auto-classified 1,523,793 Dogpile queries as 80.6% informational, 10.2% navigational and 9.2% transactional. Their classifier was 74% accurate against 400 manual labels. They state that "the remaining 25% of the queries, the user intent is vague or multi-faceted, pointing to the need for probabilistic classification", and that "about 70–80% of the queries can be classified into one category with a high degree of confidence".

Rose and Levinson define navigational strictly: "the query must have a single authoritative web site that the user already has in mind".
**Status:** VERIFIED (Broder's figures are read through Rose and Levinson's Figure 2 and Jansen's text. Broder's own PDF was INACCESSIBLE: ACM returned 403, and the HKUST mirror returned 404.)
**Evidence class:** E4
**Evidence:** Rose & Levinson, "Understanding User Goals in Web Search", WWW 2004, PDF `https://courses.ischool.berkeley.edu/i141/f05/readings/rose_www04.pdf` (Table 1 goal hierarchy; Table 3 shares; Figure 2). Jansen, Booth & Spink, "Determining the informational, navigational, and transactional intent of Web queries", IP&M 44 (2008) 1251–1266, PDF `https://faculty.ist.psu.edu/jjansen/academic/pubs/jansen_user_intent.pdf` (abstract; Table 4; §5). The Broder 2002 DOI `10.1145/792550.792552` returned 403 and the mirror `cse.hkust.edu.hk/…/ATaxonomyOfWebSearch.pdf` returned 404.
**Retrieved:** 2026-11-29T20:34:23Z (both PDFs); Broder attempts 2026-11-29T20:33:40Z–20:34:00Z
**Implication for the spec:**
- Class assignment must be **probabilistic and multi-label** (a class distribution), not a single hard label (D1, D3).
- The "list" goal was a niche for humans but is central for agents (F7). The taxonomy must therefore give enumeration its own class, result shape and metric.
- The strict definition of navigational ("a single authoritative site") is a usable labelling rule for the QC-01 eval slice.

**Outline delta:** EXTENDS ledger thesis T1 (agents change the objective) with a population shift: list and multi-hop goals move from the tail to the core.

### F2 — Agent search traffic: long queries, fast iterative sessions, heavy term reuse and repetition, few typos, small fixed K

**Claim:** Two independent 2026 studies of agent-issued queries agree on the shape of agent traffic. They disagree on the repetition figure because they define it differently.
- **Ning et al. (SIGIR 2026), "Agentic Search in the Wild".** The data are 14.44M requests in 3.97M sessions from 558 client IPs on the open DeepResearchGym API, collected 2025-06 to 2025-12.
  - **Sessions:** 47.77% are single-query (the paper cites ~77.6% for human logs, with ~1.7 queries per session). Median session duration is 26–40 s, and 89.21% of inter-step intervals are under one minute.
  - **Intents (multi-turn sessions):** declarative 88.64%, reasoning 7.41%, procedural 3.96%.
  - **Query length (whitespace terms):** declarative 7.59, procedural 10.58, reasoning 12.69.
  - **Moves:** exploration 37.07%, **repetition 32.15%**, specialization 21.76%, generalization 9.02%.
  - **Term reuse:** context-term adoption averages 54.35%.
  - **Retrieval depth:** K is concentrated at {1, 5, 10}.
- **Pezzuti et al. (2026), "A Picture of Agentic Search".** This is a controlled setting: Search-R1 and AutoRefine agents running over BM25 or BM25 plus a reranker, on HotpotQA, Researchy Questions and MS MARCO.
  - Agents repeat exact queries 5% of the time, against 12% for humans (on Researchy Questions).
  - Spelling errors appear in about 5% of synthetic queries, against about 16% of organic ones.
  - WH-words are 25–50% rarer in synthetic queries.
  - Traces reach up to 186 calls.
  - The authors draw these implications: "exact-match caching becomes less effective", semantic caching is "a significant opportunity", spelling correction "may add unnecessary latency", and "intent classifiers trained on organic queries may degrade on synthetic ones".

**Status:** VERIFIED (both papers read in HTML). **Conflict:** "repetition" is a move type in Ning et al. (it includes near-identical resubmission within a session) and exact duplication in Pezzuti et al. The two figures are not comparable (CF candidate).
**Evidence class:** E4 (measurements of non-Exa agent populations)
**Evidence:** `https://arxiv.org/html/2601.17617v2` (Ning, Coelho, Kong, Long, Martins, Magalhães, Callan, Xiong; v2 2026-02-03). `https://arxiv.org/html/2602.17518` (Pezzuti, Frieder, Silvestri, MacAvaney, Tonellotto; v1 2026-02-19). Pezzuti's text says synthetic and organic lengths are "comparable", but its Table 1 (organic HotpotQA 15.72 terms) exceeds every synthetic HotpotQA value in Table 2. The note records that discrepancy and does not rely on it.
**Retrieved:** 2026-11-29T20:33:16Z–20:34:00Z (window)
**Implication for the spec:**
- **Per-call latency matters even in research loops.** Agents iterate on a sub-minute cadence, so the auto and lite budgets compound across 4–10 calls per session.
- **Caching is two-level.** One level is exact-normalised (a design choice; Q-51; ADR-081). The other is a session-aware or semantic cache, with correctness rules: it must respect `maxAgeHours`, filters and removal (INV-4).
- **No default spelling correction or "did you mean"** on API traffic.
- **The router's classifier must not be trained on human logs.** Under HD-9 it is not trained at all (D2).
- **Small fixed K** means precision at 1, 5 and 10 is the metric, matching T1.

**Outline delta:** CONFIRMS T1; EXTENDS H1 (classifier provenance) and H2 (cache tiers).

### F3 — In human prompts to search-augmented LLMs, factual lookup is a minority and search helps most on factual lookup and synthesis

**Claim:** Search Arena (24k+ multi-turn interactions, about 12k preference votes) uses nine intent categories: Factual Lookup, Information Synthesis, Analysis, Recommendation, Explanation, Creative Generation, Guidance, Text Processing and Other. "Factual lookup queries account for only 19.3% of user prompts." Users preferred the search model for Factual Lookup (p = 0.012) and Info Synthesis (p = 0.095). Citation counts per response averaged 5.7 (Factual Lookup), 6.8 (Info Synthesis) and 6.9 (Recommendation). Users rewarded citation count "even when the cited content does not directly support the attributed claims".
**Status:** VERIFIED (only the 19.3% share is stated in the text; the other shares are in a figure that was not extracted)
**Evidence class:** E4
**Evidence:** `https://arxiv.org/abs/2506.05334` (abstract, via the arXiv API) and `https://arxiv.org/html/2506.05334v2` (Table B.1 intent definitions, §4 results).
**Retrieved:** 2026-11-29T20:33:16Z (abstract); 2026-11-29T20:36:28Z–20:38:01Z (HTML window)
**Implication for the spec:** The human-to-answer-engine population (Answer, Search with `outputSchema`) is dominated by synthesis, analysis and recommendation, not single facts. Grounding must be evaluated for **support**, not citation count, because preference is fooled by unsupporting citations. This argues for K1's groundedness metric (04_A4 F13) over human preference.
**Outline delta:** CONFIRMS 04_A4 F13 (groundedness separated from correctness).

### F4 — Dense retrieval is weak on rare entities and salient literal phrases; BM25 is a robust zero-shot baseline; single vectors cannot represent every top-k set

**Claim:** Four independent results:
- **EntityQuestions:** "dense retrievers drastically underperform sparse methods" on simple entity-rich questions, and "can only generalize to common entities".
- **SPAR:** dense retrievers "lag behind sparse methods such as BM25 in their ability to reliably match salient phrases and rare entities". Adding a dense lexical model closes the gap.
- **Luan et al.:** fixed-length encodings have limited capacity "to support precise retrieval of long documents". Sparse-dense hybrids "capitalize on the precision of sparse retrieval".
- **BEIR:** across 18 datasets, "BM25 is a robust baseline", and re-ranking and late interaction score best "at high computational costs".

**LIMIT** adds a formal limit: "the number of top-k subsets of documents capable of being returned as the result of some query is limited by the dimension of the embedding", and state-of-the-art models fail even on simple LIMIT queries.
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API abstracts for `2109.08535` (Sciavolino et al. 2021), `2110.06918` (Chen et al. 2021), `2005.00181` (Luan et al. 2020), `2104.08663` (Thakur et al. 2021) and `2508.21038` (Weller et al. 2025). Exa's own corroboration is E1: hybrid "the most powerful search architecture" and people search on "hybrid retrieval" (04_A4 F3).
**Retrieved:** 2026-11-29T20:33:16Z; 2026-11-29T20:36:19Z
**Implication for the spec:**
- Every class whose query carries a rare literal (an identifier, a name, a code symbol, a quoted phrase) needs a lexical generator. In those classes dense-only retrieval is a correctness risk, not just a quality trade-off.
- Enumeration ("all X with P") is a combinatorial top-k set. LIMIT says a single vector cannot express it reliably. Enumeration must therefore be served by **predicate evaluation over structured attributes** (the KE) or by iterative retrieval with verification, never by one kNN call (D8).
- Exa's people and company categories use "dedicated indices that only support semantic search" (03_A3 F10). By EntityQuestions, that is a likely weak point for lookups of rare names. Our internal design adds a lexical name/alias generator on the entity side, which keeps the contract compatible (D7, Q-candidate).

**Outline delta:** CONFIRMS HD-3 and T4. EXTENDS T4: the gain is class-conditional (D6).

### F5 — Fusion functions behave differently, and the best one is calibrated per domain

**Claim:** Bruch et al. compared convex combination (CC) of lexical and semantic scores against Reciprocal Rank Fusion (RRF). They found "RRF to be sensitive to its parameters", "CC outperforms RRF in in-domain and out-of-domain settings", and CC is "sample efficient, requiring only a small set of training examples to tune its only parameter to a target domain". Exa's Canon demo fuses dense and sparse lists by RRF (04_A4 F3, E1).
**Status:** VERIFIED (abstract)
**Evidence class:** E4, E1
**Evidence:** arXiv API abstract `2210.11934` (Bruch, Gai, Ingber 2022); 04_A4 F3.
**Retrieved:** 2026-11-29T20:36:19Z
**Implication for the spec:**
- **Fusion parameters are per class.** The default is RRF, because it needs no score calibration and works across heterogeneous generators such as entity, geo and live sources. Classes may switch to CC once their K1 slice has enough labelled data to fit one weight.
- Fitting one scalar weight on frozen off-the-shelf scores is parameter tuning, not model training, so it is allowed under HD-9. That reading is flagged for the coordinator.

**Outline delta:** EXTENDS H3 (per-class fusion policy).

### F6 — Multi-hop and agentic benchmarks: multi-step retrieval and retriever quality move end-to-end accuracy by large margins

**Claim:**
- **HotpotQA:** 113k Wikipedia questions that "require finding and reasoning over multiple supporting documents".
- **MuSiQue:** composes single-hop questions so that they "require proper multihop reasoning". A single-hop model drops 30 F1 points.
- **FRAMES:** accuracy is 0.40 without retrieval and 0.66 with a multi-step retrieval pipeline.
- **BrowseComp:** 1,266 questions needing "persistently navigating the internet in search of hard-to-find, entangled information", with short verifiable answers.
- **BrowseComp-Plus:** fixes the corpus for reproducibility. GPT-5 scores 55.9% with BM25 and 70.1% with a stronger embedding retriever "with fewer search calls".
- **GAIA:** humans 92% against 15% for GPT-4 with plugins.
- **Exa ATLAS:** "with the harness fixed, the search backend alone shifted scores by up to 16%".
- **Adaptive-RAG:** routes each query to no-retrieval, single-step or multi-step strategies with a small classifier, which improves both efficiency and accuracy.

**Status:** VERIFIED (abstracts; ATLAS post read)
**Evidence class:** E4, E1
**Evidence:** arXiv API abstracts for `1809.09600`, `2108.00573`, `2409.12941`, `2504.12516`, `2508.06600`, `2311.12983` and `2403.14403`; `https://exa.ai/blog/atlas-benchmark`.
**Retrieved:** 2026-11-29T20:33:16Z; 2026-11-29T20:36:28Z; 2026-11-29T20:35:43Z–20:36:19Z (ATLAS window)
**Implication for the spec:**
- **Multi-hop needs an iterative tier.** That is deep in-request, or Agent asynchronously. It is a different execution horizon, not a better reranker.
- **Retriever quality still matters inside agent loops.** A better first-stage retriever cuts the number of calls, which is cost (BrowseComp-Plus) and backs T7.
- **Routing by complexity is established practice** (Adaptive-RAG). Our router does it with the off-the-shelf cascade of D2.
- **Reproducible multi-hop evals need a fixed corpus,** which is Snapshot or a frozen slice (04_A4 F13, F15).

**Outline delta:** CONFIRMS T7 and 03_A3 F13 (deep as a bounded synchronous loop).

### F7 — Enumeration (entity-list) tasks are scored on completeness, and every current system does badly at them

**Claim:**
- **QAMPARI:** list answers spread across many paragraphs; best F1 is 32.8.
- **WideSearch:** 200 tasks "grounded in real user queries" that require collecting "large-scale atomic information". Most systems have "overall success rates near 0%", with the best at 5%.
- **Exa ATLAS** (2026-10): 547 tasks seeded from "clustering of anonymized search demand" across 300+ topics in 23 categories. Each task asks for every entity meeting precise conditions, enriched with 2–10 multi-hop attributes, and "74% of tasks ask for 10 or more entities". The metrics are row F1, discovery F1 and item F1. The best system reaches 0.66 row F1 at $8.92 and 18 min per task. "No system costing under $1 per task exceeded 0.5 row F1", and even the most expensive agents "missed about one-third of golden results".

**Status:** VERIFIED
**Evidence class:** E4, E1
**Evidence:** arXiv API abstracts `2205.12665` (QAMPARI) and `2508.07999` (WideSearch); `https://exa.ai/blog/atlas-benchmark`.
**Retrieved:** 2026-11-29T20:33:16Z; 2026-11-29T20:35:43Z–20:36:19Z
**Implication for the spec:**
- Enumeration is a **durable, budgeted job** class: Websets, or Agent with `outputSchema` (03_A3 F27, F24). Its primary failure is *missing*, so its gate metric is row and discovery recall at a stated cost.
- A recall estimate must be part of the result. The Websets contract already has `recall{expected, reasoning}` (03_A3 F27).
- Cost per task is a first-class slice metric alongside F1.

**Outline delta:** CONFIRMS T6 and 03_A3 F27. EXTENDS K1 (cost-normalised completeness metrics).

### F8 — Recency is its own ranking regime, and the clock must be named: "newer publications" and "fresh copy of a changing page" are different needs

**Claim:**
- **Dong et al. (WSDM 2010):** detects "recency sensitive queries" with a high-precision classifier and applies a separate recency ranking model. The companion WWW 2010 paper says "each query class may require a different ranking strategy". It defines recency-sensitive queries as those "where the user expects documents which are both topically relevant as well as fresh", and uses a real-time stream to find uncrawled fresh URLs.
- **FreshQA:** "all models (regardless of model size) struggle on questions that involve fast-changing knowledge and false premises", and search augmentation helps.
- **Exa's docs separate two needs.** For "newer publications", put the window in the query or use publication-date filters and avoid `maxAgeHours`. For "fresh content from pages that change", use `contents.maxAgeHours` and avoid date filters. News is "searchable within minutes of publication".

**Status:** VERIFIED (the Dong WSDM paper via its abstract summary only; the WWW 2010 companion PDF was read)
**Evidence class:** E4, E2
**Evidence:** Dong et al., "Time is of the Essence: Improving Recency Ranking Using Twitter Data", WWW 2010, `https://archives.iw3c2.org/www2010/proceedings/www/p331.pdf`. The WSDM 2010 "Towards recency ranking in web search" was seen only through search-result abstracts and is **not relied on** beyond its existence. FreshQA abstract `2310.03214`. `https://exa.ai/docs/search/best-practices.md` ("Tips for common use cases"); `https://exa.ai/docs/search/data/news.md`.
**Retrieved:** 2026-11-29T20:35:12Z (WWW 2010 PDF); 2026-11-29T20:33:16Z (FreshQA); 2026-11-29T20:35:37Z (Exa docs)
**Implication for the spec:** The time facet has distinct kinds, each mapped to a different mechanism and clock (INV-7):
- `window` (publication-date range): a hard filter on the publication clock;
- `recency` (prefer newest): a ranking prior plus the fresh lane;
- `copyAge` (`maxAgeHours`): the observation clock and the on-demand fetch;
- `asOf` (`snapshotAsOf`): the historical version index;
- `live`: the live-feed clock.

Recency-sensitive detection is a router output, and it changes ranking (a freshness feature weight) and the generators (adding the fresh-lane segments).

**Outline delta:** CONFIRMS INV-7 and 01_A7 F18. EXTENDS H1 (time-facet kinds).

### F9 — Geographic intent is a sizeable facet, and Exa routes it to a geo backend that returns listing documents

**Claim:**
- Gan et al. (LocWeb 2008) analysed 36M AOL queries and found that about **13%** "pursue a geographically focused task", which they call a lower bound because the engine had no geo features. Their figure is decoded from the PDF's font-encoded digits, and the same decoding gives "36 million", which matches the abstract.
- Exa docs: "Name the location or team precisely and include a date whenever the answer changes over time". Weather returns "one page per day, up to 16 days ahead or 60 days back".
- Place queries such as "late-night ramen in Shoreditch with outdoor seating" are served as listing documents (01_A7 F9), and `userLocation` coordinates are used "only for 'near me' queries" (03_A3 F7).

**Status:** VERIFIED (13% read from the PDF text through a consistent digit decoding)
**Evidence class:** E4, E2 (live-API citations omitted, Q-51; ADR-081)
**Evidence:** `https://research.engineering.nyu.edu/~suel/papers/geolog.pdf` (§3, Table 3.1 text); `https://exa.ai/docs/search/data/sports-weather-places.md`; 03_A3 F7; 01_A7 F9.
**Retrieved:** 2026-11-29T20:35:12Z; 2026-11-29T20:35:43Z
**Implication for the spec:**
- **Geo is a facet,** extracted as `{kind: none | explicit-region | near-me, region}`.
- **It adds the place generator** (a geo index in the KE, view (c) listing) to the plan.
- **"Near me" without `userLocation`** has no region, so the plan must not invent one. It falls back to the descriptive route and emits a notice.

**Outline delta:** CONFIRMS HD-1 view (c). EXTENDS H1 (geo facet).

### F10 — Code and docs queries mix exact identifiers, versions and reasoning, and their failures are freshness and extraction noise

**Claim:**
- **CodeSearchNet** frames semantic code search as bridging "the language used in code (often abbreviated and highly technical) and natural language". It provides 99 queries with about 4k expert labels over about 6M functions.
- **CoIR:** ten datasets and eight retrieval tasks, with "significant difficulties … even with state-of-the-art systems".
- **BRIGHT:** "finding documentation for a coding question requires understanding the logic and syntax of the functions involved". The MTEB-leading model drops from 59.0 to 18.3 nDCG@10, and explicit query reasoning adds up to 12.2 points.
- **Exa WebCode** evaluates four things: contents quality (250 URLs), highlights, RAG retrieval (317 queries; groundedness and citation precision) and end-to-end coding pass rate. It reports that docs, changelogs and issues "update constantly", that extractions include sidebar noise (up to ~13× length variance), and that groundedness separates providers better than correctness (~86% clustered).
- **Exa's Code & Docs guidance:** "Include the release channel or version when compatibility matters". Code context is now a recipe over `/search` (03_A3 F29).

**Status:** VERIFIED
**Evidence class:** E4, E1, E2
**Evidence:** arXiv API abstracts `1909.09436`, `2407.02883` and `2407.12883`; `https://exa.ai/blog/webcode`; `https://exa.ai/docs/search/data/code.md`.
**Retrieved:** 2026-11-29T20:33:16Z; 2026-11-29T20:36:19Z; 2026-11-29T20:35:43Z–20:36:19Z (WebCode); 2026-11-29T20:35:37Z (docs)
**Implication for the spec:**
- **QC-09 is a hybrid-critical class.** Identifiers and error strings need lexical retrieval with code-aware tokenisation that splits camelCase and snake_case and keeps dotted paths and version strings. Descriptions need dense retrieval.
- **Version** is a facet. It is extracted from the query and matched against per-document version metadata (package-registry corpus, D3).
- **Freshness** for docs runs on the crawl lane, with a demand-driven recrawl priority for docs hosts (C2).
- **Extraction fidelity is part of the class's quality** (D-stream). WebCode-style contents metrics belong in its slice.

**Outline delta:** CONFIRMS 03_A3 F29 (code as a query class). EXTENDS G1 (code-aware analysers) and D3 (registry corpus).

### F11 — Entity search splits into lookup, attribute filtering, composite, semantic discovery and fact lookup, with static vs dynamic facts

**Claim:**
- **Exa's people benchmark** (2025-12-17) separates three query types:
  - targeted lookup ("VP Operations at [company]"), scored by recall@k and NDCG;
  - role-based search;
  - discovery ("mid-level onboarding specialists based in San Diego"), scored by an LLM judge that checks each result page, which is precision-like.

  It has 1,400 queries, chosen after analysing "10,000 historical people queries". The index covers 1B+ people, with "50M+ updates per week" and "hybrid retrieval".
- **Exa's company benchmark** (2026-01-22) has a retrieval track of 605 queries:
  - named lookup ("Sakana AI company");
  - attribute filtering ("fintech companies in Switzerland");
  - funding;
  - composite ("Israeli security companies founded after 2015");
  - semantic.

  Its RAG track has 201 queries over static and dynamic facts. Static facts are exact-matched, while dynamic facts need "temporal anchoring or tolerance windows". The structured constraints it names include `hq_country`, `employee_count (gte)` and `founded_year (eq)`.
- **Exa's guidance:** "Qualify people by company traits … This works better than building a company list first"; "use Exa Agent to find and verify companies or people that match your criteria".

**Status:** VERIFIED
**Evidence class:** E1, E2
**Evidence:** `https://exa.ai/blog/people-search-benchmark`; `https://exa.ai/blog/company-search-benchmarks`; `https://exa.ai/docs/search/data/companies-people.md`; 03_A3 F10; 01_A7 F11.
**Retrieved:** 2026-11-29T20:35:43Z–20:36:19Z (blogs window); 2026-11-29T20:35:43Z (docs)
**Implication for the spec:**
- Entity lookup (QC-05), entity discovery (QC-10) and entity enumeration (QC-06) are **separate classes** with different metrics: recall@k and NDCG for lookup, precision@k for discovery, row recall for enumeration.
- Attribute predicates (`eq`, `gte`, country) are **structured filters over KE claims**, not text.
- Dynamic facts (headcount, funding) need an as-of on the claim. That is the KE's bitemporal model (HD-6), and it makes the time facet relevant to entity classes.

**Outline delta:** CONFIRMS HD-6 and T6. EXTENDS F5 (the KE query engine must evaluate typed predicates).

### F12 — Exa's contract encodes class signals implicitly and is moving from explicit `category` toward inference from the query

**Claim:** Several contract features carry query-class signals:
- **Search Best Practices** (current):
  - "Do not use `category` to narrow a search. It is a legacy parameter"; describe the page type in the query instead.
  - Quoted phrases "favor results that contain it. Quotes don't guarantee a match".
  - A `RESTRICTIONS_RELAXED` notice reports when `site:` operators or quoted phrases matched nothing and were removed, while body filters still apply.
  - "Use `includeDomains` … only when a result that violates the constraint cannot be used".
  - The "prefer primary sources" prefix should be added only to research questions. "On lookups of a specific page, local, product or how-to questions and quick facts, it replaces the page that answers with a generic official one".
  - List building and multi-hop enrichment go to Agent.
  - `objective` carries "the broader goal behind a search".
- **Auto routing:** Auto has routed each query "to the best search method" since 2024-12 (04_A4 F7).
- **Canon demo:** asks "Queries hit a knowledge graph, product index or both? Add a classifier" (01_A7 F10).
- **Dedicated category indices:** `category: people/company` route to dedicated, semantic-only indices with their own filter matrix (03_A3 F10).
- **Places listing:** a place listing is added "when the query is about a place" (01_A7 F9).

**Status:** VERIFIED
**Evidence class:** E2, E1
**Evidence:** `https://exa.ai/docs/search/best-practices.md` (sections "Ask for primary sources", "Find exact mentions", "Notice codes", "When to use another endpoint"); 04_A4 F7; 01_A7 F9, F10; 03_A3 F10.
**Retrieved:** 2026-11-29T20:35:37Z
**Implication for the spec:**
- **The router must infer class from `query` plus `objective`,** with explicit parameters acting as overrides (D2).
- **Per-class query-rewriting rules are a real product mechanism.** Exa's primary-source rule helps research questions but hurts lookups. Any rewrite or expansion in H1 must therefore be **gated by class**.
- **Relaxation must be disclosed.** When an exact-literal constraint is softened, the response carries a notice. This is the contract form of the QC-02 failure-cost ordering (D9).

**Outline delta:** CONFIRMS 03_A3 F38(d) (notices disclose relaxation). EXTENDS H1 (class-gated rewriting).

### F13 — Structured filters change the retrieval algorithm, because filtered ANN degrades with selectivity

**Claim:** ACORN notes that hybrid vector-plus-predicate methods "either suffer from poor performance or support a severely restricted set of search predicates", and reports "2-1,000x higher throughput at a fixed recall" with predicate-subgraph traversal. The NeurIPS'23 Big-ANN competition made **filtered search** one of its four tracks.
**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv API abstracts `2403.04871` (ACORN) and `2409.17424` (Big-ANN NeurIPS'23).
**Retrieved:** 2026-11-29T20:36:19Z
**Implication for the spec:**
- A filter-heavy query (QC-13) needs a **selectivity estimate** at routing time. At high selectivity, the plan runs pre-filter then exact or brute-force scoring over the small set, or the lexical/metadata index first. At medium selectivity it uses filter-aware ANN. At low selectivity it uses ANN with a post-filter and over-fetch.
- **Filter correctness is absolute:** no result may violate a hard filter (03_A3 F7).

**Outline delta:** EXTENDS G3/H2 (selectivity-driven filter strategy) and REQ for the KE planner (A5: "cost-based planning from cardinality estimates").

### F14 — Document-to-document similarity is its own representation and task family, and Exa is retiring the endpoint

**Claim:** SPECTER argues that token- and sentence-level objectives "limit [the] document-level representation power" of language models. It introduces SciDocs, whose document-level tasks include citation prediction and recommendation. Exa's `/findSimilar` is deprecated (Q-51; ADR-081: no live-API observation is cited), and Exa's migration advice is "Search with a query that describes the source page" (03_A3 F22; best practices).
**Status:** VERIFIED
**Evidence class:** E4, E2
**Evidence:** arXiv API abstract `2004.07180`; 03_A3 F22; `https://exa.ai/docs/search/best-practices.md` ("Common mistakes").
**Retrieved:** 2026-11-29T20:36:19Z; 2026-11-29T20:35:37Z
**Implication for the spec:** QC-12 is served by kNN on the **stored document-level vector**, with no query encoder. It is the cheapest class. The class remains even if the endpoint is dropped, because agents still ask "more like this URL" in text. The router can then rewrite it to a description of the page and run QC-04, which is Exa's own migration (D5).
**Outline delta:** CONFIRMS 03_A3 F22. Informs B1's fidelity decision.

---

## Decisions

### D1 — A two-level taxonomy: one primary class plus a facet vector, each with a probability

**Decision:** Each request receives a `QueryClassification`:
- a distribution over the 14 primary classes, of which the top-1 is "primary";
- a **facet vector**: time `{none | window | recency | copyAge | asOf | live}`, geo `{none | region | nearMe}`, entity type, hard filters with an estimated selectivity, literal spans and typed identifiers, language, synthesis (`outputSchema`, field count), horizon `{sync | async | scheduled}`, and objective present;
- a provenance tag per field (`explicit | rule | knn | llm`).

Recency (QC-07) and filter-heavy (QC-13) are primary classes only when the constraint dominates the plan. That means a time window narrower than the base-refresh horizon with no other strong class, or a filter selectivity below a threshold (e.g. under 10⁻⁴ of the served set, to be set by G3/H2). Otherwise they are facets.
**Invariant:** routing is a deterministic function of (classification, tier, tenant policy, router version). The same inputs always produce the same plan, which makes the plan reproducible and debuggable.
**Failure mode:** a misclassified primary class gives a suboptimal plan. This is bounded by D3: the baseline generators are always present, so the result is degraded, not wrong.
**Options considered:** (a) a flat single-label taxonomy; (b) Broder's three classes; (c) two-level class plus facets (chosen); (d) no taxonomy, with an LLM planning every query.
**Why not the others:**
- (a) and (b) cannot express "entity list + time window + geo". Jansen measured 25% of queries as multi-intent (F1).
- (b) is also too coarse to choose indexes.
- (d) breaks the lite budget (~200 ms) and makes routing non-reproducible. It is kept only for the deep tiers.

**Evidence:** F1, F2, F8, F9, F13; E5.

### D2 — Classification is an off-the-shelf cascade that fits the lite budget

**Decision:** The classifier runs four stages in order, stopping at the first confident stage:
1. **Explicit parameters** are deterministic and override everything. Examples: `category` → entity class and index; `snapshotAsOf` → QC-14 facet; `contents.maxAgeHours` → copyAge facet; `includeDomains` and dates → filters; `userLocation` → geo; `type` → tier; `outputSchema` → synthesis.
2. **Lexical detectors** are pattern rules. They catch URLs and hosts, quoted spans, `site:`, typed identifiers (CVE, DOI, arXiv id, ISBN, ticker, flight number, semantic version, stack-trace shape, code symbols in camelCase, snake_case or dotted form) and temporal expressions ("today", "this month", explicit dates).
3. **Exemplar kNN.** The query embedding that dense retrieval computes anyway is compared with a small labelled exemplar set per class (10²–10³ exemplars, held in memory). This costs **no extra model call**.
4. **LLM classification and decomposition**, only in `deep-lite`, `deep`, Agent and Websets, where a planner LLM already runs.

**Invariant:** no stage trains or fine-tunes a model (HD-9). Exemplar sets and rules are versioned config artifacts released through the eval gate (K1).
**Failure mode:** exemplar drift. Agent query styles shift as models change (F2), so an exemplar set goes stale. The control is to refresh exemplars from aggregate, anonymised demand clusters (ZDR-safe, 04_A4 F14) and to gate them per slice.
**Options considered:** (a) a trained intent classifier; (b) an LLM per query; (c) the off-the-shelf cascade (chosen); (d) rules only.
**Why not the others:**
- (a) is excluded by HD-9 and is also suspect on agent traffic (F2: "classifiers trained on organic queries may degrade").
- (b) costs too much latency and money for lite and auto.
- (d) cannot separate descriptive from entity discovery.

A linear probe on frozen embeddings is a possible middle ground, but it may count as "training" under HD-9. That is a Q-candidate.
**Evidence:** F2, F6 (Adaptive-RAG uses a small classifier; ours avoids training it), F12; E5.

### D3 — Safe-default routing: classes add, never subtract

**Decision:** Every Search plan contains the **baseline** generators: lexical over the web index, dense over the web index, and the fresh-lane segments. Hard filters always apply. The classification may do the following:
- add generators (entity, geo, live, version index, doc-vector kNN);
- reweight fusion;
- change rerank depth and hydrate policy;
- escalate the tier when policy allows;
- attach verification.

A class may remove a baseline generator only when its K1 slice shows no loss at a gated confidence level. QC-12 (doc-vector kNN only) and QC-08 (live render) are the expected cases. When the top-2 class margin is small, the plan takes the **union** of both classes' generators within a fan-out cap.
**Invariant:** hard constraints (filters, `snapshotAsOf`, region, compliance profile, the lite capability allow-list of 03_A3 F8) are never relaxed by inference. Any relaxation of a *soft* literal constraint, such as quotes or `site:` in the query text, is disclosed with a notice.
**Failure mode:** fan-out blow-up under uncertainty. The control is a per-tier cap on total candidates and generators, with deadline propagation (HD-5).
**Options considered:** (a) hard routing to one route per class; (b) safe-default additive routing (chosen); (c) always run everything.
**Why not the others:** (a) makes misclassification catastrophic, for example a rare-name lookup sent to a dense-only index (F4). (c) wastes the budget and the reranker's attention on irrelevant generators.
**Evidence:** F1 (multi-intent), F4, F12; HD-3, HD-5.

### D4 — The routing table (below) is the H1 starting policy; its numbers are PROPOSED

**Decision:** Adopt the routing table in §"Routing table" as H1's initial policy. Its candidate counts, rerank depths and tiers are E5 proposals to be sized by B2, H3 and H4 and tuned per slice under K1 gates. The anchors are Exa's disclosed rerank of about 50 candidates down to 10 from the content store (04_A4 F3) and the tier targets (03_A3 F9).
**Invariant:** the routing policy is a versioned artifact. Each change ships through the per-slice release gate (REQ-B4-12).
**Failure mode:** policy overfitting to the eval mix. The control is to gate per slice and to report the worst slice, not only the mean.

### D5 — Class-to-endpoint mapping: some classes change endpoint or horizon, not only route

**Decision:**
- QC-06 (enumeration) and long QC-11 (research) default to the **async horizon**: Websets, or Agent with `outputSchema`, as Exa advises (F12). When they arrive on synchronous Search, the plan runs a bounded deep loop and returns what it found plus a notice that completeness is not guaranteed, rather than pretending to enumerate.
- QC-01 with a known URL belongs on **Contents**. The router does not search for a URL the caller already has.
- QC-12 maps to doc-vector kNN, or to Exa's own migration (describe the page, then QC-04) if B1 omits `/findSimilar`.
- QC-08 resolves to a render-on-request document keyed by (entity, date) (01_A7 F8).

**Invariant:** a synchronous response never implies completeness for an enumeration request. Completeness claims appear only with an explicit recall estimate (Websets `recall`).
**Failure mode:** silent truncation, where a caller treats the top-10 as "all". The control is the notice plus the documented semantics.

### D6 — T4 refined: where hybrid matters most (class-conditional hypothesis for K1)

**Decision:** Treat the hybrid gain as a **per-class hypothesis**, tested by a lexical-only vs dense-only vs hybrid ablation on every slice:

| Expected hybrid gain | Classes | Reason |
|---|---|---|
| **Highest** (lexical rescues dense) | QC-02 exact identifier, QC-05 entity lookup (rare names), QC-09 code and docs, QC-13 filtered descriptive | rare literals and salient phrases (F4); identifiers plus semantics (F10) |
| **High** (both contribute) | QC-01 navigational, QC-03 factual lookup, QC-07 recency, QC-10 entity discovery | titles, URLs and names plus descriptive qualifiers; fresh items with little dense context |
| **Lower** (dense dominates) | QC-04 long-tail descriptive, QC-11 multi-hop sub-queries | descriptive paraphrase, where lexical adds diversity only |
| **None** (single generator) | QC-12 similarity (doc-vector), QC-08 live state (live store), QC-14 (inherits the class it decorates) | no query text, or a deterministic source |

**Invariant:** no class removes the lexical generator without a slice result (D3).
**Failure mode:** the hypothesis is wrong for a class, for example if off-the-shelf embeddings handle names well. The K1 ablation then updates the table, and that is the point of stating it.
**Evidence:** F4, F5, F10; 04_A4 F3.

### D7 — Which classes justify which indexes (input to the G stream)

**Decision:** The index set and its justifying classes are in §"Index justification". Two non-obvious calls:
- **(a) No separate code index at the design point.** Code and docs live in the main web index, with code-aware analysers, version metadata and a registry corpus slice. A dedicated index (view (d)) is reconsidered if the QC-09 slice cannot reach its gate. This matches Exa's current shape, where code is "a data category of the general index" (03_A3 F29).
- **(b) A lexical name/alias index on the entity side,** next to entity vectors. This may differ **internally** from the reference's per-category indexes, which 03_A3 F10 infers (E5) to be separate with narrower capabilities (Q-51; ADR-081), and it stays contract-compatible: the filter matrix can still reject unsupported filters.

**Invariant:** every index names the classes it serves and has an eval slice that would regress without it. An index with no class is removed.
**Failure mode:** index sprawl, which costs memory (T5). The control is this justification table, re-checked in G5.

### D8 — HD-1 boundary by class: when the KE query engine is required

**Decision:** The KE query engine (graph, entity vectors, FTS over names and claims, time-series and geo) is **required** when the answer depends on at least one of:
- typed attribute **predicates** (`eq`, `range`, geo containment);
- **relations or joins** ("founders of YC-backed devtools companies");
- **completeness** over a typed population (enumeration);
- **provenance-bearing attribute values** (a claim with its sources and as-of time).

The web index suffices when **a document answers**. The mapping is in §"KE vs web index". When both apply, the plan queries both in parallel, and entity pages (view (a)) let the web index return entities as documents.
**Invariant:** a typed predicate is never evaluated by text matching alone. If the KE cannot evaluate it, the request either goes to a verification job or is answered with an explicit "unverified" label. It is never silently approximated.
**Failure mode:** KE coverage gaps, where an entity is missing from the KE. Results then fall back to the web-index candidates, with LLM verification in async tiers (T6, the pragmatic bridge).
**Evidence:** F4 (LIMIT: no single vector for set queries), F7, F11; 01_A7 F3, F5; A5.

### D9 — Failure-cost ordering per class sets abstention, notices and the gate metric

**Decision:** Each class declares its order among **wrong**, **missing** and **stale** (taxonomy table). The order drives three behaviours:
- **Abstention.** QC-02 and QC-03 prefer an empty or "not found" answer to a near-miss. This follows SimpleQA's correct / incorrect / not-attempted grading (F6 family; `2411.04368`).
- **Disclosure.** Relaxed literals, stale-cache fallbacks (03_A3 F15) and non-exhaustive enumerations each carry a notice.
- **The primary gate metric** of the class's eval slice.

**Invariant:** for any class whose top-ranked failure is *wrong*, an answer that the system knows violated a stated constraint is never returned without a notice.
**Failure mode:** over-abstention, which shows up as recall loss. The slice reports abstention rate alongside precision.

### D10 — Agent-traffic serving rules that follow from the taxonomy

**Decision:**
- **(a) No spelling correction by default.** A correction is offered only as a notice, never applied silently (F2).
- **(b) Two cache levels.** One is an exact-normalised request cache (a design choice; Q-51; ADR-081). The other is a session-scoped semantic cache for near-repeat queries within an agent session (F2: 32% repetition moves). Both are keyed on (normalised query, all hard parameters, freshness policy, index release, removal epoch), so that INV-3 and INV-4 hold.
- **(c) `objective` is a second text channel.** It goes to the reranker and the class detector, but not to lexical candidate generation, to avoid query drift. This matches Exa's own guidance: "the query says what to retrieve; the objective says what that task needs".
- **(d) K is small.** Precision at K ∈ {1, 5, 10} is the primary interactive metric (F2).

**Invariant:** no cache hit may serve content older than the request's freshness policy allows, or content that a later removal has suppressed.
**Failure mode:** semantic-cache false hits, where a different question gets the same answer. The control is a conservative similarity threshold, session scoping and per-class enablement: never for QC-02, QC-07 or QC-08.

---

## The taxonomy table

Tiers are Exa's contract names (03_A3 F9): `lite` (~0.2 s, cache-only), `auto` (~1 s), `deep-lite` (~4 s), `deep` (4–15 s), **Agent** (async, minutes to hours), **Websets** (durable collection), **Monitors** (scheduled). Freshness lanes follow 01_A7 F18 and 04_A4 F22:
- **FL-crawl:** crawl→retrievable, minutes p50 (Exa ~3 min);
- **FL-news:** publication→searchable, minutes;
- **FL-live:** feed→rendered, < 1 min;
- **FL-fetch:** request-time fetch (`maxAgeHours`);
- **FL-vendor:** vendor or partner feed→indexed (e.g. people "50M+ updates/week");
- **FL-base:** slow base refresh (days–weeks; our assumption, to be set by C2);
- **FL-hist:** a frozen historical version.

Failure-cost order: W = wrong, M = missing, S = stale, most severe first.

| id | Class | Example query (agent-style) | Retrieval signals needed | Latency tolerance → natural tier | Freshness need (lane) | Result shape | Failure cost | Primary metric (dataset family) |
|---|---|---|---|---|---|---|---|---|
| **QC-01** | Navigational / known-item | "Stripe webhook signature verification documentation" · "Exa Snapshot docs page" | lexical on title, URL tokens, anchor/host; authority and homepage priors; dense as backup | tight (one step in a loop) → **lite** | FL-base (pages are stable) | 1–3 documents; success = the authoritative page at rank 1 | W > M > S | success@1, MRR (known-item sets labelled by the Rose–Levinson rule) |
| **QC-02** | Exact identifier / literal string | `"CVE-2024-3094"` · `"TypeError: Cannot read properties of undefined (reading 'map')"` · DOI · SKU · quoted phrase | lexical **exactness**: phrase and positions, identifier-aware tokens; dense only to rank among exact hits | tight → **lite / auto** | FL-crawl (new identifiers appear daily); FL-news for CVEs | documents or passages containing the literal; empty is acceptable | **W** > M > S (a near-miss presented as a match is the worst outcome) | literal-containment precision@k and recall@k; abstention rate (EntityQuestions-style rare tokens; WebCode issues) |
| **QC-03** | Factual lookup (closed answer) | "When was Sakana AI founded?" · "What is the current federal funds target range?" | hybrid over passages; **entity/claim** lookup when the fact is a KE attribute; time facet for dynamic facts | moderate → **auto** (lite when cached) | static: none; dynamic: FL-crawl, FL-news or FL-vendor | 1–5 passages with highlights, or a typed claim with provenance; via Answer or `outputSchema` | **W** > S > M (not-attempted beats wrong) | SimpleQA correct / incorrect / not-attempted; retrieval groundedness (answer in context); FreshQA for fast-changing facts |
| **QC-04** | Long-tail semantic / descriptive | "engineering blog posts about migrating from Postgres to ClickHouse" · "podcast episodes where founders discuss pricing mistakes" | **dense semantics** dominant; lexical for diversity; source-type priors (blog, paper, podcast) | moderate → **auto** | FL-base | ranked documents (10) with highlights | M ≈ W > S (low precision@10 wastes agent tokens) | nDCG@10 or LLM-judge precision@10 (BEIR-style; BRIGHT for reasoning-heavy) |
| **QC-05** | Entity lookup (a named entity → its record) | "Sakana AI company" · "VP of product at Figma" · arXiv 1706.03762 → publication | **entity name and alias lexical** match plus disambiguators (company, role, location); entity vector; the doc→entity link | tight → **lite / auto** | FL-vendor (entity records); FL-crawl for the source page | entity record(s): `entities[]` with a stable id and version, plus the source URL | **W** (wrong entity: a merge or homonym error) > M > S | recall@k and NDCG (Exa people and company lookup tracks); disambiguation accuracy |
| **QC-06** | Entity list / enumeration | "all Israeli security companies founded after 2015" · "every podcast episode in 2026 where X was a guest" | **structured predicates over typed attributes** (KE); iterative retrieval plus LLM verification for criteria not in the KE; dedup by entity id | loose → **Websets / Agent** (deep with a notice if synchronous) | FL-vendor + FL-crawl; dynamic predicates need as-of | a **listing**: a set of entities with per-criterion verdicts (yes / no / unclear) and references, plus a recall estimate | **M** > W > S (completeness first; wrong rows are filtered by verification) | row, discovery and item F1 at a stated cost (ATLAS); QAMPARI F1; WideSearch success |
| **QC-07** | Recency / news / event | "coverage of the EU AI Act enforcement timeline published this month" · "what did Nvidia announce today" | time facet (window or recency prior); fresh-lane segments; lexical for new named events (little dense context); publication-date extraction quality | moderate → **auto** | **FL-news / FL-crawl** (minutes) | ranked documents ordered by relevance × recency; `publishedDate` labelled with its clock | **S** > M > W | time-sliced nDCG@10 with a stale-demotion penalty (Dong-style recency ranking); publication→searchable lag p50/p99; FreshQA |
| **QC-08** | Live state (volatile fact rendered from a live store) | "UA599 status today" · "NBA scores last night" · "weather in Austin this weekend" | intent plus entity extraction (flight number, team, place, date); **no retrieval** over pages, a keyed lookup in a live store; geo/date resolution | tight → **lite / auto** | **FL-live** (< 1 min) | one render-on-request document keyed by (entity, date) (01_A7 F8), at the top of the results | **S** > W > M | state correctness against the source of truth at t; feed→rendered lag p50/p99 (no public dataset; synthetic replay) |
| **QC-09** | Code / docs | "breaking changes in the latest stable release of Pydantic v2" · "how to paginate with the Stripe list API in Python" | **hybrid-critical**: code-aware lexical (identifiers, versions) plus dense; version facet matched to document version metadata; source-type priors (docs, changelog, issues, registry) | tight to moderate → **lite / auto** | FL-crawl with demand-driven recrawl of docs hosts | passages (highlights) assembled client-side as context (03_A3 F29) | S ≈ W > M (stale API docs mislead agents) | WebCode groundedness, citation precision and contents quality; end-to-end pass rate; CoIR / CodeSearchNet nDCG |
| **QC-10** | People / company / place discovery (attribute-qualified, top-k) | "senior ML engineers in Seattle with PyTorch experience" · "companies selling AI voice agents to dental practices" · "late-night ramen in Shoreditch with outdoor seating" | entity vector (descriptive), attribute and geo predicates (KE, geo index), relation hops (person→company); lexical for skill and product terms | moderate → **auto** (Websets when it becomes "all") | FL-vendor; places and hours FL-vendor or live | entities (typed `entities[]`) or a **place listing document** (01_A7 F9) | W (non-matching entity) > M > S | LLM-judge precision@10 (Exa people discovery); attribute and composite tracks (Exa company benchmark) |
| **QC-11** | Multi-hop / research | "Which of the authors of the original Transformer paper later founded companies that raised a Series B?" · "Compare H100 hourly pricing across major clouds for a cost report" | decomposition into sub-queries (each routed as its own class), iterative retrieval, entity and relation hops (KE), synthesis with per-field grounding | loose → **deep-lite / deep** (sync, bounded) or **Agent** (async) | mixed, per sub-query | a synthesised answer or structured output with per-field citations (03_A3 F12, F24) plus the supporting documents | W > M > S (ungrounded synthesis is the worst outcome) | FRAMES / HotpotQA / MuSiQue accuracy; BrowseComp(-Plus) accuracy; search calls, cost and latency per task |
| **QC-12** | Similarity / find-similar | "pages similar to https://…/post" · "more papers like arXiv:2005.00181" | **stored document vector** kNN (no query encoder); exclude the source host or entity; optional filters | tight → **lite** | FL-base | ranked documents | M ≈ W > S | precision@10 by LLM judge; SciDocs-style citation-prediction and recommendation sets |
| **QC-13** | Structured-filter-heavy | `includeDomains: ["sec.gov"]`, dates 2026-01..2026-06: "10-K risk factors mentioning dependency on third-party AI models" | metadata and filter postings (domain or path prefix, published date, language, category) with a **selectivity estimate**; filter-aware ANN or pre-filtered exact scoring; lexical | moderate → **auto** | as the decorated class | ranked documents; **zero filter violations** | **W** (a filter violation) > M > S | filter-violation rate = 0 (hard gate); recall@k by selectivity bucket (Big-ANN filtered-track style) |
| **QC-14** | Historical / point-in-time (Snapshot) | `snapshotAsOf: 2026-06-30`: "what did the OpenAI pricing page say about GPT-4o" | candidates from the **current** index (03_A3 F30), then the **version index** lookup (URL, latest observedAt ≤ t); removal check on historical reads | moderate → **auto / lite** (not deep, per 03_A3 F30) | **FL-hist** | the documents' stored versions ≤ t; `CONTENT_NOT_CACHED` for misses | **W** (a version after t, or a removed page) > M > S | version-bound violations = 0; removal enforcement = 0 leaks; coverage rate (BrowseComp-Plus-style fixed-corpus reproducibility) |

**Facets that decorate any class** (D1). The facet vector also feeds the demand→corpus loop as ZDR-safe aggregates.

| Facet | Values | Mechanism it switches on |
|---|---|---|
| time | none · window · recency · copyAge · asOf · live | publication-date filter · recency prior + fresh-lane segments · on-demand fetch (FL-fetch) · version index · live store |
| geo | none · region · nearMe | geo index / place listing; `userLocation` needed for nearMe, else no region (notice) |
| entityType | person · company · place · publication · product · … | KE indexes and entity payload schema (Q-13 verticals) |
| filters | domains · dates · category · language + selectivity estimate | filter strategy (F13); per-index capability matrix (03_A3 F10) |
| literals | quoted spans · `site:` · typed identifiers (CVE, DOI, version, symbol) | phrase and position matching; relaxation notice (F12) |
| synthesis | none · `outputSchema` (field count) · Answer | synthesis node; deep recommended for 3+ fields (best practices) |
| horizon | sync · async · scheduled | Search vs Agent/Websets vs Monitors (D5) |
| objective | present / absent | reranker second channel (D10c) |

---

## Routing table (class → candidate generators → fusion → rerank depth → tier)

All counts are **PROPOSED (E5)** starting points for H1, H3 and H4, sized by B2. "Base" means the baseline lexical and dense web-index generators plus the fresh-lane segments (D3). The rerank anchor is Exa's disclosed "50 candidates … which 10" (04_A4 F3).

| Class | Candidate generators (top-n each) | Fusion | Rerank depth | Post-stages | Default tier → escalation |
|---|---|---|---|---|---|
| QC-01 navigational | Base (lexical 100 with title, URL and anchor fields boosted; dense 100) + host/homepage lookup | RRF with a lexical-weighted prior; authority feature | light reranker 30 → k | highlights optional | lite → auto |
| QC-02 exact identifier | **lexical phrase/position 200** (identifier analyser) + dense 50 (rank-only) + fresh segments | containment-gated: exact hits first, then the others behind a relaxation notice | cross-encoder 50 → k, over exact hits only | literal verification against stored text; `RESTRICTIONS_RELAXED`-style notice | lite → auto |
| QC-03 factual lookup | Base (passage-level 200 + 200) + KE claim lookup if the entity and attribute are detected | RRF; a KE claim, if present, is pinned as an extra item with provenance | cross-encoder 50 → 10 | highlights (query-dependent); optional synthesis | auto (lite if cached) → deep-lite |
| QC-04 long-tail descriptive | Base (dense 300, lexical 100) | RRF, dense-weighted (or CC when calibrated) | cross-encoder 100 → 10 | highlights | auto → deep-lite |
| QC-05 entity lookup | **entity name/alias lexical 50** + entity vector 50 + Base (100 + 100) for source pages | RRF with entity-id dedup (doc and entity aliases collapse; a design choice) | light reranker 50 → k (disambiguation features) | attach `entities[]` | lite → auto |
| QC-06 enumeration | KE predicate scan (all matches, paged) ∪ entity vector 1,000 ∪ Base 300 per sub-query | set union + dedup by entity id (no rank fusion; completeness) | per-candidate **LLM verification** of each criterion (yes/no/unclear) | enrichment; recall estimate | **Websets / Agent**; sync = deep with a non-exhaustive notice |
| QC-07 recency | Base restricted or boosted to the window + **fresh-lane segments 200** + news-source prior | RRF + recency feature (relevance × freshness) | cross-encoder 50 → 10 with freshness features (04_A4 F20, comparison only) | `publishedDate` with a named clock | auto → deep-lite |
| QC-08 live state | **live-store keyed lookup** (flight graph, sports, weather) + Base 50 for surrounding reporting | the rendered document pinned at rank 1 | none for the pinned item; light reranker for the rest | render-on-request (template, no LLM, 01_A7 F8) | lite / auto |
| QC-09 code / docs | **code-aware lexical 200** + dense 200 + registry/version metadata filter or boost | RRF (balanced) or CC per slice | cross-encoder 100 → 10 | highlights for context assembly; version check | lite → auto |
| QC-10 entity discovery | entity vector 300 + KE attribute/geo predicates + relation hop + Base 200 (profiles, homepages) | RRF over the entity-dedup'd union; hard predicates applied as filters | cross-encoder or LLM-judge 50 → 10 (async only for LLM) | `entities[]`; place listing (view (c)) | auto → Websets when the request becomes "all" |
| QC-11 multi-hop | planner decomposes → each sub-query routed by its own class; KE relation traversal | per-hop fusion; evidence pooling across hops | per hop 50 → 10; final LLM selection | synthesis with field grounding; stop by budget or schema | deep-lite / deep (sync) → Agent |
| QC-12 similarity | **doc-vector kNN 200** (stored vector of the source URL) | none | light reranker 50 → k (optional) | exclude the source host or entity | lite |
| QC-13 filter-heavy | strategy by selectivity: pre-filter + exact scoring (very selective) · filter-aware ANN (medium) · ANN + post-filter with over-fetch (broad); lexical on the filtered set | RRF | cross-encoder 50 → 10 | filter re-check before response | auto |
| QC-14 historical | the decorated class's generators over the **current** index → version-index lookup ≤ t | as the decorated class | as the decorated class, but on **historical** content (the reranker reads version ≤ t) | removal filter on historical reads (INV-4) | auto / lite (deep not supported, per 03_A3 F30) |

Routing table invariants:
- **R-1.** Hard filters and the lite allow-list are applied in every row (D3).
- **R-2.** The union of generators under classification uncertainty is capped per tier.
- **R-3.** The reranker reads content from the content store (or the version store for QC-14), never from index postings (04_A4 F3).
- **R-4.** LLM verification and LLM rerank run only in deep, Agent and Websets.

---

## Index justification (which classes justify which indexes) — input to G

| Index / store | Serves classes | Why it is needed (evidence) | Would any slice regress without it? |
|---|---|---|---|
| **Lexical inverted index** (fields: body, title, URL tokens, anchor; positions; identifier- and code-aware analysers) | QC-01, 02, 03, 05 (source pages), 07, 09, 13 | rare literals, phrases, identifiers (F4, F10); Exa BM25 (01_A7 F21) | yes: QC-02, QC-09 and QC-05 by hypothesis D6 |
| **Dense passage/document vector index** (value-tiered, HD-12) | QC-03, 04, 07, 09, 10, 11, 13 | descriptive semantics (F4, BEIR); Exa vector DB (01_A7 F21) | yes: QC-04 above all |
| **Stored document-level vector** (may be the same index if it is document-level) | QC-12 | doc-to-doc similarity without a query encoder (F14) | yes: QC-12 |
| **Metadata/filter columns + filter postings** (domain, path prefix, publishedDate, language, category) | QC-07, 13, plus filters on every class | hard filters with selectivity-aware strategy (F13; 03_A3 F7) | yes: QC-13 (filter violations or recall loss) |
| **Fresh-lane segments** (recently crawled; base + delta or streaming, G5 decides) | QC-02, 07, 09 | FL-news / FL-crawl minutes lane (F8; 01_A7 F18, F19) | yes: QC-07 |
| **KE entity indexes**: name/alias lexical, entity vectors, attribute columns, relation graph | QC-03 (claims), 05, 06, 10, 11 | typed predicates, joins, completeness, provenance (F7, F11; D8) | yes: QC-06 and QC-10 cannot be served by documents alone |
| **Geo index** (KE or places backend) | QC-10 (places), QC-08 (weather by place), geo facet | ~13% geo intent (F9); Exa places listing (01_A7 F9) | yes: place discovery |
| **Live stores** (flight graph, sports, weather) | QC-08 | sub-minute state (01_A7 F8) | yes: QC-08 (stale) |
| **Version index over crawl history** (URL, observedAt) | QC-14 | Snapshot "newest stored version at or before" (03_A3 F30; 04_A4 F15) | yes: QC-14 |
| **Dedicated vertical indexes** (publications, podcasts; view (d)) | QC-04, 05, 10 within those verticals | Exa's dedicated publication index fused at query time (01_A7 F10) | per vertical; justified only by its slice |
| **Exact-normalised result cache + session semantic cache** | all interactive classes except QC-02, 07, 08 for the semantic tier | agent repetition (F2) | cost and latency, not quality |
| *No separate code index* (D7a) | QC-09 | code as a category of the general index (03_A3 F29) | revisit if the QC-09 slice fails |

---

## Where hybrid matters most (T4)

D6 gives the class-conditional hypothesis. In one line: **hybrid earns its cost when a query carries a rare literal that the embedding blurs**. Identifiers, names, code symbols, version strings, new event names and filter-narrowed descriptive queries all have one. The lexical side guarantees the literal is matched, and the dense side ranks by meaning. For purely descriptive queries the dense side does the work, and the lexical side adds diversity at low marginal benefit. For URL-to-URL similarity there is no query text, so hybrid does not apply. The K1 ablation (REQ-B4-10) turns this into a measured table per release.

---

## KE vs web index by class (HD-1)

| Class | Web-index stack | KE query engine | Live / geo backends | Notes |
|---|---|---|---|---|
| QC-01, 02, 04, 07, 09, 12, 13 | **primary** | — | — | a document answers |
| QC-14 | **primary** (+ version index over the observation layer) | — | — | Snapshot reads the crawl history (§3.2.1) |
| QC-03 factual lookup | passages | **when the fact is a typed KE attribute** (founding year, HQ, funding) | — | both in parallel; a KE claim carries provenance and as-of |
| QC-05 entity lookup | entity pages (view (a)) + source pages | **primary** (name/alias resolution → entity id) | — | the doc↔entity alias collapses duplicates |
| QC-06 enumeration | candidate discovery for criteria not in the KE | **primary** (predicate scan, completeness) | geo when places | durable job verifies the rest (T6) |
| QC-10 discovery | profiles and homepages | **primary** for attribute, relation and geo predicates | geo index; place listing | |
| QC-11 multi-hop | per document-answerable hop | **relation hops** | as needed | the KE–Query posting's "precise multi-hop questions" (A5) |
| QC-08 live state | surrounding reporting | — | **primary** (render-on-request, view (b)) | |

---

## Evaluation-slice table (K1 input)

One slice per class, plus facet slices. Every release of a model, index or routing policy reports **each slice and the worst slice**, never only the mean (REQ-B4-12). Exa's ATLAS and benchmark posts seed sets from **aggregate, anonymised demand** (04_A4 F13, F14), and we do the same under ZDR.

| Slice | Primary metric (gate) | Secondary | Public dataset family (E4/E1) | Our set construction (E5) | Negative control |
|---|---|---|---|---|---|
| S-QC01 | success@1 | MRR, latency p50/p99 | known-item labelling per Rose & Levinson | entity homepages from KE company records; docs-page lookups | queries with no single authoritative site (labelled non-navigational) |
| S-QC02 | literal precision@10 (= 1.0 target), literal recall@10 | abstention rate; relaxation-notice rate | EntityQuestions (rare tokens) | CVE ids, error strings from issue trackers, DOIs, SKUs | identifiers that do not exist (must return empty or relaxed + notice) |
| S-QC03 | correct / incorrect / not-attempted (SimpleQA grading) | groundedness (answer in retrieved context) | SimpleQA, FreshQA, FRAMES (single-hop subset) | KE static facts with known values; dynamic facts with as-of | false-premise questions (FreshQA) |
| S-QC04 | nDCG@10 / LLM-judge precision@10 | diversity | BEIR, BRIGHT | demand-cluster descriptive queries | — |
| S-QC05 | recall@k, NDCG | disambiguation accuracy (homonyms) | Exa people/company lookup tracks | name + affiliation from KE records | ambiguous names with withheld disambiguator |
| S-QC06 | row F1 and discovery recall **at a stated cost** | item F1, cost and latency per task, recall-estimate calibration | ATLAS, QAMPARI, WideSearch | KE-backed populations with known membership | criteria with known-empty answers |
| S-QC07 | time-sliced nDCG@10 with stale demotion | publication→searchable lag p50/p99 | FreshQA; recency-ranking method (Dong et al.) | replayed news windows; Snapshot-pinned judgements | queries whose correct answer is an older item |
| S-QC08 | state correctness at t | feed→rendered lag p50/p99 | (none public) | replay of a recorded live feed | an entity on a date with no state (must error; a design choice) |
| S-QC09 | groundedness + citation precision | contents quality (completeness, code recall); pass-rate uplift | WebCode, CoIR, CodeSearchNet, BRIGHT (coding) | version-specific API-change queries after a cutoff | queries about removed APIs |
| S-QC10 | LLM-judge precision@10 | attribute-predicate accuracy | Exa people discovery; Exa company attribute/composite tracks | KE attribute combos; place queries per geo cell | predicates with no match |
| S-QC11 | answer accuracy | search calls, cost and latency per task; per-field grounding | FRAMES, HotpotQA, MuSiQue, BrowseComp, BrowseComp-Plus, GAIA | decomposable questions over KE relations | unanswerable contrast questions (MuSiQue-Full style) |
| S-QC12 | LLM-judge precision@10 | source-exclusion correctness | SciDocs (recommendation, citation prediction) | URL seeds from demand clusters | seed URL not in the index |
| S-QC13 | **filter violations = 0** (hard) | recall@10 by selectivity bucket | Big-ANN filtered track, ACORN datasets | domain and date filters over demand queries at 10⁻²…10⁻⁶ selectivity | filters with an empty intersection |
| S-QC14 | **version-bound violations = 0; removal leaks = 0** (hard) | coverage (`CONTENT_NOT_CACHED` rate) | BrowseComp-Plus (fixed corpus) | Snapshot-pinned re-runs of other slices | removed URLs under historical reads |
| S-facet-geo / time / multi-intent | per-facet precision | router accuracy against labels | — | facet-labelled demand samples | "near me" without `userLocation` |
| **S-router** | class-accuracy and **routing regret** (quality of the chosen plan vs the best plan on the same query) | fan-out and cost per query | Adaptive-RAG-style complexity labels | exemplar hold-out | — |

---

## Reference product — how Exa appears to do it (non-normative, dated, evidence-labelled; Q-14)

- **Routing.** Auto has routed "to the best search method" since 2024-12 (E2/E1, 04_A4 F7). Canon races several indexes, and its demo suggests a classifier for "knowledge graph, product index or both" (E1, 2026-04, 01_A7 F10). The router's internals are not disclosed.
- **Explicit category.** `people` and `company` have their own documented filter restrictions, which suggest separate indexes with narrower capabilities (E2, with an E5 inference; 03_A3 F10; Q-51; ADR-081). Exa now calls `category` "legacy" and advises describing the page type in the query (E2, best practices). The direction is **inference over explicit routing parameters**.
- **Literals.** Quotes favour containment without guaranteeing it, and `RESTRICTIONS_RELAXED` discloses relaxation (E2). Text include/exclude filters are deprecated and "approximate (word-level rather than exact phrase)" (03_A3 F7).
- **Per-class rewriting.** The "prefer primary or official" prefix is advised for research questions only, because it hurts lookups (E2).
- **Verticals as listings and pinned documents.** Places listings are added "when the query is about a place", and flights appear "at the top of the normal web results" (E1, 01_A7 F8, F9).
- **Evaluation by class.** Exa evaluates people lookup separately from discovery, company retrieval separately from RAG (static vs dynamic), code (WebCode) separately, and enumeration with ATLAS (row F1). Its eval taxonomy is effectively a query-class taxonomy (E1, F7, F10, F11).

---

## Failures and evolution

- **Misclassification under multi-intent** (F1: about 25%). Mitigated by safe-default additive routing and the top-2 union (D3). Monitored by S-router regret.
- **Classifier drift as agent models change** (F2). Mitigated by refreshing exemplars from demand clusters and gating per slice (D2).
- **Semantic-cache false hits on time-sensitive classes.** Mitigated by per-class enablement and freshness and removal keys (D10).
- **KE coverage gaps** for QC-06 and QC-10. Mitigated by falling back to web-index discovery plus verification (D8, T6). Coverage itself becomes a tracked metric.
- **Silent non-exhaustive lists.** Mitigated by notices and a recall estimate (D5).
- **Evolution.**
  - v0 (reference build): the classes QC-01, 02, 04, 07 (crawl lane only), 09, 12 and 13 over lexical + dense + metadata.
  - C1: add the KE classes (05, 06, 10, 11).
  - C2: add QC-08 live stores and QC-14 Snapshot (Q-32).
  - Exemplar kNN can later be replaced by a richer off-the-shelf zero-shot model, through the same versioned-artifact gate.

---

## Open questions

1. **Traffic mix.** No source gives an Exa-like API's class mix (F2 is a research API, F3 is human prompts). K1 needs a declared **prior mix** to weight the aggregate. *Hedge:* report per slice and the worst slice, never a weighted mean, until aggregate demand is measured. *§Q candidate:* Q-B4-1.
2. **HD-9 boundary.** Do a linear probe on frozen embeddings (for class detection) and a fitted CC fusion weight (F5) count as "training"? *Hedge:* D2 uses exemplar kNN and rules, which need no fit. CC fusion is treated as parameter tuning pending a ruling. *§Q candidate:* Q-B4-2.
3. **`category` fidelity.** Should explicit `category` hard-route to dedicated indices and reject unsupported filters, as Exa does today, or act as a soft hint, as Exa's best practices suggest? *Hedge:* honour the documented behaviour (compatible) and infer otherwise. B1 decides (03_A3 F10 conflict). *§Q candidate:* Q-B4-3.
4. **Lexical name index on entity indices** (D7b). This may diverge internally from the reference's per-category indexes (INFERRED, 03_A3 F10), and stays contract-compatible. *§Q candidate:* Q-B4-4 (low stakes; coordinator may rule).
5. **QC-08 depth.** Flights, sports and weather appear in Exa's contract. Per Q-13, live verticals are worked extension examples. Confirm that QC-08 is in the taxonomy but its stores are extension-tier. *§Q candidate:* Q-B4-5.
6. **Classification exposure.** Should the response expose the inferred class or route? Exa deprecated `resolvedSearchType`, and it returns `""` (03_A3 F9). *Hedge:* internal and traced only. A notice is emitted only when the route changes semantics (relaxation, non-exhaustive results, near-me without a location). B1 confirms.
7. **The Dong WSDM 2010 recency paper** was not read in full (only search abstracts). The recency-classifier claim rests on the WWW 2010 companion paper. A K1 or H1 worker may re-fetch it.

---

## Spec requirements emitted

1. **REQ-B4-01 (MUST)** The router produces a `QueryClassification` per request: a class distribution over QC-01…QC-14, a facet vector (time, geo, entityType, filters with selectivity, literals, synthesis, horizon, objective) and per-field provenance, with a versioned classifier id. *Acceptance:* every traced request carries the record. Schema validation passes.
2. **REQ-B4-02 (MUST)** Explicit request parameters override inferred classification (`category`, `snapshotAsOf`, `maxAgeHours`, domain and date filters, `userLocation`, `type`, `outputSchema`). *Acceptance:* a property test confirms that no inferred field contradicts an explicit one.
3. **REQ-B4-03 (MUST)** Inference never relaxes a hard constraint: filters, snapshot bound, region, compliance profile, lite allow-list. *Acceptance:* filter-violation and version-bound-violation counts are 0 on S-QC13 and S-QC14.
4. **REQ-B4-04 (MUST)** Every interactive Search plan includes the baseline lexical and dense generators unless the class's eval slice has passed a removal gate. Under top-2 margin below a threshold, the plan takes the union of both classes' generators, within a per-tier fan-out cap. *Acceptance:* plan audit, and an S-router regret report.
5. **REQ-B4-05 (MUST)** Classification adds no model call in `lite` and `auto` beyond the query embedding already used for retrieval. *Acceptance:* the trace shows classifier spans are CPU-only and below a budget set by B2 (proposed ≤ 5 ms p99).
6. **REQ-B4-06 (MUST)** No classification component is trained or fine-tuned (HD-9). Exemplar sets and rules are versioned artifacts released through the eval gate. *Acceptance:* artifact registry entries; release-gate record.
7. **REQ-B4-07 (MUST)** When a soft literal constraint (quoted phrase, `site:` in the query) yields no match and is relaxed, the response carries a machine-readable notice naming what was relaxed. *Acceptance:* the S-QC02 negative control returns either empty or relaxed results with a notice.
8. **REQ-B4-08 (MUST)** A synchronous response to an enumeration-class request (QC-06) carries a notice that completeness is not guaranteed. Completeness or recall estimates are reported only by async collection jobs. *Acceptance:* S-QC06 synchronous runs include the notice.
9. **REQ-B4-09 (MUST)** Typed attribute predicates are evaluated by the KE query engine or by verification jobs, never by text matching alone. *Acceptance:* the S-QC10 and S-QC06 predicate-accuracy controls.
10. **REQ-B4-10 (MUST)** K1 runs a lexical-only vs dense-only vs hybrid ablation on every class slice at each retrieval-model or index release, and publishes the per-class hybrid gain. *Acceptance:* the ablation table is attached to the release record.
11. **REQ-B4-11 (MUST)** Each class declares a failure-cost order (wrong, missing, stale) that sets its primary gate metric and its abstention and notice behaviour. *Acceptance:* the taxonomy registry has an order for all 14 classes, and the slice metrics match it.
12. **REQ-B4-12 (MUST)** Releases of models, indexes, routing policy and exemplar sets report every class slice and the worst slice. A regression beyond tolerance on any gated slice blocks the release. *Acceptance:* the gate log.
13. **REQ-B4-13 (MUST)** The time facet distinguishes `window`, `recency`, `copyAge`, `asOf` and `live`, and each maps to its own mechanism and named clock (INV-7). *Acceptance:* unit tests on temporal-expression parsing, and a check that each kind changes the plan as specified.
14. **REQ-B4-14 (SHOULD)** Spelling correction is not applied to API traffic by default. A suggested correction may appear only as a notice. *Acceptance:* an S-QC02 identifier sample shows no rewriting.
15. **REQ-B4-15 (SHOULD)** The service keeps an exact-normalised result cache and a session-scoped semantic cache. Cache keys include all hard parameters, the freshness policy, the index release and the removal epoch. The semantic cache is disabled for QC-02, QC-07 and QC-08. *Acceptance:* cache-correctness tests (a stale or removed item is never served); per-class enablement config.
16. **REQ-B4-16 (SHOULD)** Query rewriting and expansion (including LLM-based) are gated by class. For example, "prefer primary sources" style rewrites apply to research classes, not to QC-01, 02, 05 or 08. *Acceptance:* a per-class rewrite-policy table, and S-QC01 and S-QC05 show no regression.
17. **REQ-B4-17 (SHOULD)** `objective` is consumed by the reranker and the class detector, not by lexical candidate generation. *Acceptance:* plan audit; S-QC04 with and without objective.
18. **REQ-B4-18 (SHOULD)** Filter-heavy plans choose a filter strategy (pre-filter + exact, filter-aware ANN, or post-filter with over-fetch) from a selectivity estimate. *Acceptance:* S-QC13 recall by selectivity bucket meets the H2/G3 targets.
19. **REQ-B4-19 (MAY)** The service exposes document-to-document similarity (QC-12) as kNN on the stored document vector, or rewrites it to a descriptive query, depending on B1's fidelity decision for `/findSimilar`. *Acceptance:* the S-QC12 slice passes on whichever path ships.
20. **REQ-B4-20 (SHOULD)** Aggregate class and facet counts (never raw queries) feed the demand→corpus loop and eval seeding, and are compatible with ZDR. *Acceptance:* a privacy review of the aggregate schema; ZDR-mode test showing no raw query retention.

---

## Register deltas

### Sources (provisional ids)

- S-B4-01 · Rose & Levinson, "Understanding User Goals in Web Search" (WWW 2004) · paper · ir · E4 · 2004 · 2026-11-29T20:34:23Z · https://courses.ischool.berkeley.edu/i141/f05/readings/rose_www04.pdf · read
- S-B4-02 · Jansen, Booth & Spink, "Determining the informational, navigational, and transactional intent of Web queries" (IP&M 44, 2008) · paper · ir · E4 · 2008 · 2026-11-29T20:34:23Z · https://faculty.ist.psu.edu/jjansen/academic/pubs/jansen_user_intent.pdf · read
- S-B4-03 · Broder, "A taxonomy of web search" (SIGIR Forum 36(2), 2002) · paper · ir · E4 · 2002 · 2026-11-29T20:34:00Z · https://dl.acm.org/doi/10.1145/792550.792552 (403); cse.hkust.edu.hk mirror (404) · INACCESSIBLE (figures read via S-B4-01 Fig. 2 and S-B4-02)
- S-B4-04 · Ning et al., "Agentic Search in the Wild: Intents and Trajectory Dynamics from 14M+ Real Search Requests" (SIGIR 2026) · paper · agents · E4 · 2026-02-03 (v2) · 2026-11-29T20:33:16Z–20:34:00Z · https://arxiv.org/html/2601.17617v2 · read (first 100k chars)
- S-B4-05 · Pezzuti et al., "A Picture of Agentic Search" · paper · agents · E4 · 2026-02-19 · 2026-11-29T20:33:16Z–20:34:00Z · https://arxiv.org/html/2602.17518 · read
- S-B4-06 · Search Arena: Analyzing Search-Augmented LLMs · paper · agents/eval · E4 · 2025-06-05 · 2026-11-29T20:33:16Z; 20:36:28Z–20:38:01Z · https://arxiv.org/abs/2506.05334 ; https://arxiv.org/html/2506.05334v2 · read (first 100k chars)
- S-B4-07 · SimpleQA (Measuring short-form factuality) · paper · eval · E4 · 2024-11-07 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2411.04368 · read (abstract)
- S-B4-08 · FRAMES (Fact, Fetch, and Reason) · paper · eval · E4 · 2024-09-19 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2409.12941 · read (abstract)
- S-B4-09 · BrowseComp · paper · eval · E4 · 2025-04-16 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2504.12516 · read (abstract)
- S-B4-10 · BrowseComp-Plus · paper · eval · E4 · 2025-08-08 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2508.06600 · read (abstract)
- S-B4-11 · HotpotQA · paper · eval · E4 · 2018-09-25 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/1809.09600 · read (abstract)
- S-B4-12 · MuSiQue · paper · eval · E4 · 2021-08-02 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2108.00573 · read (abstract)
- S-B4-13 · GAIA · paper · eval · E4 · 2023-11-21 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2311.12983 · read (abstract)
- S-B4-14 · FreshLLMs / FreshQA · paper · eval · E4 · 2023-10-05 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2310.03214 · read (abstract)
- S-B4-15 · QAMPARI · paper · eval · E4 · 2022-05-25 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2205.12665 · read (abstract)
- S-B4-16 · WideSearch · paper · eval · E4 · 2025-08-11 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2508.07999 · read (abstract)
- S-B4-17 · WebWalker · paper · eval · E4 · 2025-01-13 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2501.07572 · read (abstract; background only)
- S-B4-18 · BEIR · paper · ir/eval · E4 · 2021-04-17 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2104.08663 · read (abstract)
- S-B4-19 · Simple Entity-Centric Questions Challenge Dense Retrievers (EntityQuestions) · paper · ir · E4 · 2021-09-17 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2109.08535 · read (abstract)
- S-B4-20 · Sparse, Dense, and Attentional Representations for Text Retrieval (Luan et al.) · paper · ir · E4 · 2020-05-01 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2005.00181 · read (abstract)
- S-B4-21 · SPAR: Salient Phrase Aware Dense Retrieval · paper · ir · E4 · 2021-10-13 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2110.06918 · read (abstract)
- S-B4-22 · On the Theoretical Limitations of Embedding-Based Retrieval (LIMIT) · paper · ir · E4 · 2025-08-28 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2508.21038 · read (abstract)
- S-B4-23 · An Analysis of Fusion Functions for Hybrid Retrieval (Bruch et al.) · paper · ir · E4 · 2022-10-21 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2210.11934 · read (abstract)
- S-B4-24 · BRIGHT: reasoning-intensive retrieval · paper · ir/eval · E4 · 2024-07-16 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2407.12883 · read (abstract)
- S-B4-25 · ACORN: predicate-agnostic filtered vector search · paper · ann · E4 · 2024-03-07 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2403.04871 · read (abstract)
- S-B4-26 · Results of the Big ANN: NeurIPS'23 competition · paper · ann · E4 · 2024-09-25 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2409.17424 · read (abstract)
- S-B4-27 · SPECTER / SciDocs · paper · ir · E4 · 2020-04-15 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2004.07180 · read (abstract)
- S-B4-28 · CodeSearchNet Challenge · paper · ir/eval · E4 · 2019-09-20 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/1909.09436 · read (abstract)
- S-B4-29 · CoIR: code information retrieval benchmark · paper · ir/eval · E4 · 2024-07-03 · 2026-11-29T20:33:16Z · https://arxiv.org/abs/2407.02883 · read (abstract)
- S-B4-30 · Adaptive-RAG (routing by question complexity) · paper · agents/ir · E4 · 2024-03-21 · 2026-11-29T20:36:28Z · https://arxiv.org/abs/2403.14403 · read (abstract)
- S-B4-31 · Survey of LLM-based Deep Search Agents · paper · agents · E4 · 2025-08-03 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2508.05668 · read (abstract; background only)
- S-B4-32 · DeepResearch Bench · paper · eval · E4 · 2025-06-13 · 2026-11-29T20:36:19Z · https://arxiv.org/abs/2506.11763 · read (abstract; background only)
- S-B4-33 · Dong et al., "Time is of the Essence: Improving Recency Ranking Using Twitter Data" (WWW 2010) · paper · ir · E4 · 2010-04 · 2026-11-29T20:35:12Z · https://archives.iw3c2.org/www2010/proceedings/www/p331.pdf · read
- S-B4-34 · Dong et al., "Towards recency ranking in web search" (WSDM 2010) · paper · ir · E4 · 2010-02 · 2026-11-29T20:34:23Z–20:35:12Z (window) · search-result abstracts only (videolectures, liner) · UNVERIFIED (not read in full; not relied on)
- S-B4-35 · Gan, Attenberg, Markowetz & Suel, "Analysis of geographic queries in a search engine log" (LocWeb 2008) · paper · ir · E4 · 2008-04-22 · 2026-11-29T20:35:12Z · https://research.engineering.nyu.edu/~suel/papers/geolog.pdf · read (digits font-encoded; decoded consistently)
- S-B4-36 · Exa Search Best Practices · doc · exa · E2 · rolling · 2026-11-29T20:35:37Z · https://exa.ai/docs/search/best-practices.md · read (re-read of S-A3-12 component)
- S-B4-37 · Exa Data Index docs: overview, code, news, companies-people, sports-weather-places · doc · exa · E2 · rolling · 2026-11-29T20:35:37Z–20:35:43Z · https://exa.ai/docs/search/data/{overview,code,news,companies-people,sports-weather-places}.md · read (re-read of S-A3-13 / S-018)
- S-010 (existing) · People Search Benchmarks · re-read 2026-11-29T20:35:43Z–20:36:19Z (query types, metrics)
- S-011 (existing) · Company Search Benchmarks · re-read 2026-11-29T20:35:43Z–20:36:19Z (tracks, structured constraints)
- S-B4-38 · Exa WebCode blog · post · exa · E1 · after 2026-02-09 (undated page) · 2026-11-29T20:35:43Z–20:36:19Z · https://exa.ai/blog/webcode · read (fetched fresh; A4 cited it)
- S-B4-39 · Exa ATLAS benchmark blog · post · exa · E1 · 2026-10-08 · 2026-11-29T20:35:43Z–20:36:19Z · https://exa.ai/blog/atlas-benchmark · read (fetched fresh; A4 cited it)

### Claims (load-bearing)

- CL-B4-1 · Human web queries: informational 80.6%, navigational 10.2%, transactional 9.2% (Dogpile, 1.52M); ~25% vague or multi-intent · E4 · query understanding · 2008 · VERIFIED · S-B4-02
- CL-B4-2 · Human "list" goals: 2.1–2.9% of AltaVista queries; navigational 11.7–15.3% · E4 · query understanding · 2004 · VERIFIED · S-B4-01
- CL-B4-3 · Agent sessions on an open research API: 47.77% single-query; 32.15% repetition moves; 54.35% context-term reuse; query length 7.59–12.69 terms; K ∈ {1, 5, 10} · E4 · serving/caching · 2025-06…12 data · VERIFIED · S-B4-04
- CL-B4-4 · Agents repeat exact queries less than humans (5% vs 12%) and misspell less (5% vs 16%) in a controlled setting · E4 · serving/caching · 2026 · VERIFIED · S-B4-05
- CL-B4-5 · Dense retrievers underperform sparse on rare-entity questions; BM25 is a robust zero-shot baseline · E4 · retrieval · 2021 · VERIFIED · S-B4-18, S-B4-19, S-B4-21
- CL-B4-6 · Single-vector embeddings cannot represent all top-k subsets; this bounds by embedding dimension · E4 · retrieval · 2025 · VERIFIED · S-B4-22
- CL-B4-7 · Enumeration tasks: best ATLAS row F1 0.66 at $8.92/task; WideSearch best 5% success; QAMPARI best F1 32.8 · E1/E4 · agentic eval · 2022–2026 · VERIFIED · S-B4-15, S-B4-16, S-B4-39
- CL-B4-8 · ~13% of AOL queries had geographic intent (lower bound) · E4 · query understanding · 2008 · VERIFIED · S-B4-35
- CL-B4-9 · Exa calls `category` legacy and advises query-described page types; quotes are not guaranteed; `RESTRICTIONS_RELAXED` discloses relaxation · E2 · serving contract · as of 2026-11-29 · VERIFIED · S-B4-36
- CL-B4-10 · Exa evaluates people lookup and discovery, company attribute and composite queries, and static and dynamic facts as separate query types · E1 · eval · 2025-12, 2026-01 · VERIFIED · S-010, S-011

### Glossary

- **Query class (primary class)** · the routing unit QC-01…QC-14: what is sought and in what result shape · aliases: intent (Broder), user goal (Rose & Levinson), search type (Exa uses this word for **tiers**, not classes: avoid the collision) · serving · 12_B4
- **Facet (query facet)** · an orthogonal constraint decorating any class: time, geo, entityType, filters, literals, synthesis, horizon, objective · alias: query modifier · serving · 12_B4
- **Time-facet kinds** · `window` (publication range), `recency` (prefer newest), `copyAge` (`maxAgeHours`), `asOf` (`snapshotAsOf`), `live` · serving · 12_B4
- **Safe-default (additive) routing** · classes add generators and reweight, never drop the baseline or hard constraints · serving · 12_B4
- **Routing regret** · the quality loss of the chosen plan against the best available plan on the same query · eval · 12_B4
- **Enumeration** · a request for all entities satisfying predicates; scored by completeness (row F1) · aliases: list goal (Rose & Levinson), wide search (WideSearch), list building (Exa docs), FindAll (Parallel) · knowledge/agentic · 12_B4
- **Known-item / navigational** · a query with a single authoritative target the requester has in mind (Rose & Levinson rule) · serving · 12_B4
- **Live state** · a volatile fact rendered on request from a live store (flight status, scores, weather) · alias: render-on-request view (HD-1 view (b)) · knowledge/serving · 12_B4
- **Failure-cost order** · a per-class ranking of wrong / missing / stale that sets the metric and abstention · eval · 12_B4

### Contracts

- CT-B4-1 · **`QueryClassification` record** (internal) · producer: H1 router · consumers: H2 request-DAG builder (plan), H3 fusion and H4 rerank (parameters), K1 (slice labels, router regret), observability traces, C2/D3 demand→corpus (aggregates only) · fields: `classProbs[{class, p}]` (top-3), `primary`, `facets{time{kind, window?, asOf?}, geo{kind, region?}, entityType?, filters{…, selectivityEst}, literals[{span, kind}], identifiers[{kind, value}], language, synthesis{schema?, fieldCount}, horizon, objectivePresent}`, `provenance{field → explicit|rule|knn|llm}`, `classifierVersion`, `exemplarSetVersion` · versioning: additive fields only; the class set is versioned (adding a class = minor, splitting or renaming = major with a mapping) · owner 12_B4 → H1 · proposed
- CT-B4-2 · **Routing policy artifact** · producer: H1 · consumers: H2, K1 gate · semantics: a deterministic map (classification, tier, tenant policy) → plan template (generators with top-n, fusion function and weights, rerank depth, post-stages, fan-out cap) · versioned and released through per-slice gates · owner H1 · proposed
- CT-B4-3 · **Search notice codes (additions)** · producer: serving · consumers: API clients (models) · proposed codes: `RESTRICTIONS_RELAXED` (Exa-compatible), `RESULTS_NOT_EXHAUSTIVE` (QC-06 sync), `LOCATION_UNRESOLVED` (near-me without `userLocation`), `SPELLING_SUGGESTION` (optional) · open code set (03_A3 F3) · owner B1 decides fidelity · proposed

### Invariants

- INV-B4-a (proposed; refines HD-3 and INV-4) · **Inference never relaxes a hard constraint**: filters, snapshot bound, region, compliance and the tier capability allow-list hold regardless of classification.
- INV-B4-b (proposed) · **Additive routing**: a classification can add generators but cannot remove the baseline without a passed slice gate.
- INV-B4-c (proposed; refines INV-5) · **A completeness claim requires a recall estimate**: no synchronous response asserts exhaustiveness.
- INV-7 (confirmed and extended) · time-facet kinds each map to a named clock.

### Conflicts

- CF-B4-1 · "Repetition" in agent query logs: 32.15% repetition moves (S-B4-04) vs exact-repeat 5% agent / 12% human (S-B4-05). Different definitions and populations, not a contradiction. Record both with their definitions.
- CF-B4-2 · Exa `category`: the reference docs present per-category filter restrictions that suggest dedicated indexes (03_A3 F10, INFERRED), while best practices call it "legacy" and advise against using it. This carries 03_A3's conflict into routing. B1 resolves fidelity.
- CF-B4-3 · Pezzuti et al.: the text says organic and synthetic query lengths are "comparable" and agents are "slightly longer" on HotpotQA, but Table 1 (organic 15.72) exceeds every synthetic HotpotQA value. Not relied on.

### Open questions

- OQ-B4-1 · What is the class and facet mix of an Exa-like API's traffic? · resolver K1 (aggregate demand) · not blocking · §Q candidate Q-B4-1
- OQ-B4-2 · Does a linear probe or a fitted fusion weight count as training under HD-9? · resolver coordinator/operator · not blocking · Q-B4-2
- OQ-B4-3 · `category` as a hard route vs a soft hint · resolver B1 · not blocking · Q-B4-3
- OQ-B4-4 · Is per-class hybrid gain (D6) as hypothesised with off-the-shelf models? · resolver K1 + H3 · not blocking
- OQ-B4-5 · Exposure of inferred class or route in responses · resolver B1 · not blocking

### Risks

- RK-B4-1 · Router misclassification on multi-intent queries (~25%) degrades quality · likelihood high · impact medium · mitigation: additive routing, top-2 union, S-router regret gate · owner H1
- RK-B4-2 · Entity lookup on dense-only entity indices fails on rare names (EntityQuestions) · likelihood medium · impact high (wrong entity) · mitigation: lexical name/alias index (D7b), the S-QC05 homonym control · owner F5/G1
- RK-B4-3 · Semantic-cache false hits return the wrong or a stale answer · likelihood medium · impact high on time-sensitive classes · mitigation: per-class enablement, freshness and removal keys (D10) · owner H2
- RK-B4-4 · Eval mix is not representative of real agent traffic (no Exa mix) · likelihood high · impact medium · mitigation: per-slice and worst-slice reporting; demand-seeded sets · owner K1

### Design inputs

- DI-B4-1 · Taxonomy table (14 classes × signals, tier, lane, shape, failure cost, metric) · origin 12_B4 · accepted (proposed) · target H1, G-stream, K1
- DI-B4-2 · Routing table (PROPOSED counts; rerank anchor 50 → 10) · origin 12_B4 · accepted for sizing · target H1, H3, H4, B2
- DI-B4-3 · Index justification table · origin 12_B4 · target G1–G5
- DI-B4-4 · Evaluation-slice table with negative controls · origin 12_B4 · target K1
- DI-B4-5 · *(omitted from the public edition)*
