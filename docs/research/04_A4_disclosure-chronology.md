# 04_A4 — Exa engineering-disclosure chronology (fresh re-verify)

**Stream:** A
**Ledger rows covered:** A4
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v1)
**Depends on notes:** 01_A7 (macro-architecture; cited as `01_A7 F<n>` and not redone). A prior private research corpus (not redistributed) was read as **LEAD** only. Every claim relied on below was re-fetched in this row.
**Confidence overall:** high for the dated record. All 96 live blog posts in the sitemap, the docs changelog, the core docs, the crawler policies, the Skeleton transcript and the public `exa-labs` repos were fetched fresh. Confidence is medium for what the record implies about system shape, because Exa discloses serving, data-platform and agentic internals but nothing first-party about the Knowledge Engine. The KE is visible only in role postings (01_A7 F1–F5).

> **Dates.** *Published* is the article's `datePublished` (JSON-LD) or the changelog entry date. *Event* is the talk date. *Retrieved* is when this row fetched the source (UTC).
> **Fetch windows.** Blog Markdown variants (`<post>.md`, the agent-facing copies Exa publishes alongside `llms.txt`), 96 posts, one read-only request each: 2026-11-29T20:12:09Z–20:12:45Z. Blog HTML for dates: by 20:13:38Z. Docs, changelog and `llms.txt`: 20:15:14Z–20:15:21Z. External pages: 20:15:55Z–20:15:59Z. GitHub API: 20:16:41Z–20:17:10Z. YouTube: 20:17:55Z–20:18:18Z. Skeleton transcript: 20:18:27Z. Crawler policies and API docs: 20:19:09Z–20:19:11Z; spot re-checks until 20:21:27Z.
> **No paid calls.** The brief does not grant the Exa API key, so no probe was made. Spend: $0.

## Verdict

1. **The disclosed shape matches §3.2, with two missing boxes and two missing connections.** Over three years Exa has described the same three-part backbone: crawl, then process (neural preprocessing into embeddings and derived columns), then serve (its own vector and lexical engines behind one search surface). Agentic products are layered on top as consumers (F2, F7, F12). Nothing disclosed contradicts HD-1…HD-12 (see the HD table).
   - **Missing box 1:** a shared GPU model-serving plane. It is used both at ingest (embedding backfills on up to 4,000 GPUs) and per request (query embedding, rerankers, a per-request highlights model under 100 ms). The EU region replicates it (F6, F8, F18).
   - **Missing box 2:** an evaluation plane seeded from aggregate, anonymized query demand (F13, F14).
   - **Missing connection 1:** serving reads the **crawl history**, because Snapshot discovers candidates over the current index and returns the newest stored version at or before a date (F15).
   - **Missing connection 2:** query demand drives index growth and vertical expansion, and not only crawl priority (F14).
2. **There is no first-party engineering disclosure of the Knowledge Engine.** Across 96 posts, the changelog and the talks, the KE, which is known only from Exa's public job postings (S-001, dated), never appears. Entity capabilities ship as vertical indexes and pipelines: people (1B+), company (entity matching), publications (OCR, 350M, plus about 30M authors added to the people index), places, flights, podcasts and code. All are fused into one search surface (F10, F11; 01_A7 F7–F12). CF-001 (the KE's substrate) stays open. No source resolves OQ-001 or OQ-002.
3. **Internals form a coherent, dated lineage that supports the reference-product notes.** It runs from the link-prediction model (2023) to a 4096-d Matryoshka embedding with binary 256-d serving, clustered IVF-style search and a C++ lookup-table kernel (2024). Then come in-memory compressed BM25 with pruning (2025), Canon's typed request DAG (2026-04), exa-d on Ray Data plus Lance (2026-01, still presented 2026-08), Skeleton (2026-11), and the highlights model going from per-document to cross-document (2024 to 2026). Every one of these is E1 and dated, and none is a default for our internals (Q-5).
4. **Exa's evaluations are themselves architecture evidence.** They show what Exa optimizes: groundedness separated from correctness, contents separated from retrieval, completeness (row-F1), and cost per task. Exa also uses Snapshot to stop eval leakage (F13, F15). These belong in the K-stream design.
5. **Re-verification.** All 205 prior C/D/Q ids were triaged:

   | Status | Count |
   |---|---|
   | VERIFIED fresh (incl. re-confirmed "still unknown") | 140 |
   | PARTIAL (C22, C33, D29, Q46) | 4 |
   | CORRECTED (C27, Q43) | 2 |
   | Carried via 01_A7 | 20 |
   | LEAD (owned by A3, A5 or E-stream rows) | 22 |
   | E5 inferences, not re-verifiable | 17 |

   C09–C11 also carry a date correction. The material changes are three. The recommended search types changed on 2026-10-19 (C27, Q43). ExaUser's policy was last updated 2026-11-02, not 2026-11-13 (C09–C11). The transcript's batch-size wording is ambiguous (D29).

## Chronology table

E-class per meta-plan §5.1. *Shape* means stack or connection relevance under Q-21. *Lens* means internals relevance under Q-14. Numbers keep the source's unit, population and quantile. Source paths are under `https://exa.ai/blog/` unless stated otherwise.

| # | Date (pub / event) | Component · plane | Mechanism disclosed | Numbers (unit · population · quantile · scope) | E | Caveats | Source |
|---|---|---|---|---|---|---|---|
| 1 | 2023-08-08 | Retrieval model · serving | Neural network trained to predict the link that follows text ("search as if you're about to share the link"); find-similar by link | — | E1 | Historical (Metaphor era); later "moved beyond" (#9) | building-search-for-the-post-chatgpt-world |
| 2 | 2024-01-25 | Highlights · serving | Live chunk-and-embed of full pages with a "paragraph prediction model"; customizable length and count | — | E1 | Superseded by #26, #34 | announcing-exa |
| 3 | 2024-02-21 | Highlights server · serving/model plane | Python multiprocessing replaced by Rust (rayon, tch-rs); serial CUDA calls to avoid OOM | 4× throughput; target "one 8xA100 node"; GIL capped use at 1 of 128 CPUs | E1 | Point-in-time; single node | scaling-our-highlights-server |
| 4 | 2024-07-12 / 07-16 | Mission · whole system | "Superknowledge" = complex retrieval requests; embeddings over web pages | — | E1 | Vision post | superknowledge; series-a |
| 5 | 2024-12-11 | Routing · serving | Auto becomes the default and routes each query to the best search method | — | E2 | Contract | docs/changelog |
| 6 | 2024-12-17 | Vector DB · serving | Matryoshka 4096→256 dims; binary docs, float queries; 16-entry LUT per 4-dim subvector held in registers (C++); 100k clusters with near-cluster probing; over-retrieve then rerank uncompressed; inverted filter lists; shard by cluster; own query language for multi-stage pipelines | Requirement: billions of vectors, <100 ms, >500 QPS; "~1000×" throughput from clustering; "20×" memory from truncation (4096→256 alone gives 16×; the rest is unstated; LEAD Q21); "10×" cheaper than cloud vector DB quotes | E1 | Requirement figures are not measured percentiles; 2024 state (01_A7 F21) | building-web-scale-vector-db |
| 7 | 2025-01-07 | Product vision · agentic | "Perfect search": comprehensive, controllable, compute-scalable per query | — | E1 | Vision post | perfect-search |
| 8 | 2025-01-10 | Whole system · all | Three systems: crawler, AI processing, serving (vector DB); LLMs run offline, rerank over 10–1,000 at query time; inference split between own cluster and AWS | "one or two people each" per system | E1 (podcast, first-person) | Podcast episode; Latent Space page | latent.space/p/exa |
| 9 | 2025-01-24 / 2025-02-19 | Evals · platform | LLM-as-judge black-box evals (SimpleQA, MSMARCO 1,000 sampled); Websets "army of agents" over embedding search, criteria judged per result | Websets: 66 vs 320 correct results per query (low vs high compute), Google 16 | E1 | Small samples, self-run | api-evals; websets-evals |
| 10 | 2025-03-11 | Crawl/process/serve · all | Find URLs, crawl over a "distributed network of machines and IPs", custom HTML parser, store in S3. Identifying the best URLs from mostly low-quality documents is "a difficult challenge". Neural preprocessing into "an embedding or set of embeddings". Own vector DB with variable compute per query. Search and Websets as two products | "billions of documents"; 144 H200s | E1 | High level | how-to-build-nextgen-search |
| 11 | 2025-05-05 | BM25 · serving | Rare-term candidate set plus WAND-inspired pruning; postings grouped by tf; delta plus varint doc ids; zstd for large lists; consolidated buffers; singleton special case | >1.8 TB per 1B docs before; −50% memory; −10% mean latency; "sub-500ms latencies to retrieve 1000s of top results"; doc id 4→1.3 bytes on average | E1 | Mean, not p99; 2025 state (01_A7 F21) | bm25-optimization |
| 12 | 2025-05-15 | Training/batch cluster · model plane | Pulumi, then Kubespray, then NVIDIA operators, Alluxio NVMe cache with S3 authoritative, then Flyte (KubeRay for batch); cloud burst | 10×8 A100 (2021) + 18×8 H200; 350 TB NVMe; rebuild <1 h; "embedding billions of pages" | E1 | Training and research cluster, not serving | meet-the-exacluster |
| 13 | 2025-05-22 | Contents · serving | Per-URL `statuses` with error tags (CRAWL_NOT_FOUND, CRAWL_TIMEOUT, SOURCE_NOT_AVAILABLE) | — | E2 | Contract | docs/changelog |
| 14 | 2025-05-30 | Evals · platform | Open evals (query lists over any index, LLM-graded); in-the-wild queries "de-identified"; verification gap acknowledged | 5,000 real queries; 10,000 MS MARCO; ~500 "Olympiad" | E1 | Self-reported | evals-at-exa |
| 15 | 2025-06-30 (partner) | Research agent · agentic | LangGraph planner → parallel tasks → observer; tasks see only cleaned outputs; snippets first, full content on demand; structured JSON at every level; token observability | "hundreds of research queries daily"; 15 s–3 min | E1/E6 (partner-written) | The `/research` endpoint was retired 2026-04-01 (#29) | langchain.com/blog/exa |
| 16 | 2025-07-21 | Auto ranking · serving | "A new Auto search architecture can no longer produce meaningful relevance scores"; `score` removed | — | E2 | Implies a non-score-calibrated (e.g. LLM or listwise) final stage; inference | docs/changelog |
| 17 | 2025-07-29 | Fast tier · serving | Streamlined models; "same Exa index" | p50 <425 ms, client-side from us-west-1 (~50 ms network) | E1/E2 | Client-measured | fastest-search-api; changelog |
| 18 | 2025-08-18 | ZDR · platform | Query data deleted after search; possible only without a third-party SERP subprocessor | — | E1 | Policy | zdr-search-engine |
| 19 | 2025-09-25 | Code vertical · indexing/serving | Hybrid search over web pages; code examples extracted and reranked by an ensemble; "dedicated code-example index sourced from GitHub and Exa's web index"; code-specific retrieval models | "1B+ webpages"; "few hundred tokens" | E1 | `/context` (exa-code) is now deprecated in favour of highlights (docs/search/data/code) | exa-code |
| 20 | 2025-10-10 | Index, embedding, vector DB | "crawl + parse tens of billions of webpages and refresh them every minute"; embedding pretrained and finetuned for over a month on 144 H200s; new clustering, lexical compression, assembly optimizations in Rust | Fast <350 ms e2e p50 (us-west-2); Deep 3.5 s p50 | E1 | "Refresh every minute" lacks a denominator (LEAD C54) | exa-api-2-0 |
| 21 | 2025-11-20 / 11-24 | Deep · agentic/serving | Query expansion (`additionalQueries`), parallel search over the variations, per-result summaries; pre-training and test-time compute "scaled by an order of magnitude" | Fast "sub 500ms" | E1/E2 | — | exa-api-2-1; changelog |
| 22 | 2025-12-17 / 12-19 | People vertical | Hybrid retrieval with fine-tuned embeddings; ingestion "built for 50M+ updates per week"; `linkedin` category → `people` | 1B+ people; 1,400-query benchmark | E1/E2 | Count conflicts with Library 300M+ (CF-005) | people-search-benchmark; changelog |
| 23 | 2026-01-13 | exa-d · data platform | Typed column DAG; Lance fragments on S3 with partial schemas; atomic manifest commit with rebase; topological planner; Ray Data stages; actors keep models warm; "Backfills and incremental updates follow the same codepath"; "new iterations" underway | "billions of documents" | E1 | See #36 and #41 (01_A7 F14, F17) | exa-d |
| 24 | 2026-01-21 / 01-22 | Company vertical | Fine-tuned retriever plus an "entity-matching pipeline"; typed company data; static vs dynamic facts benchmarked separately (dynamic ±20%) | ~800 queries (605 retrieval, 201 RAG) | E1/E2 | — | company-search-benchmarks; changelog |
| 25 | 2026-02-02 / 02-05 / 02-12 | Contents freshness; Instant tier | `maxAgeHours` replaces boolean livecrawl (0 live, −1 cache only, N hours); Instant "sub-150ms" (changelog) vs "sub-200ms" (blog) | Instant p50 not stated as a quantile; benchmark queries salted "to avoid any caching" | E1/E2 | Two figures disagree (CF-A4-2) | changelog; exa-instant |
| 26 | 2026-03-04 | Deep revamp · agentic | Uses Instant plus LLM reasoning; "multiple search agents in parallel"; structured outputs with field-level grounding and confidence | deep 4–12 s; deep-reasoning 12–50 s; schema ≤10 properties, 2 levels | E1/E2 | — | exa-deep; changelog |
| 27 | 2026-03-23 | Code ingestion; evals | "dedicated ingestion pipeline focused on fresh, clean results over full-page chrome"; golden extraction rendered in Browserbase plus a multimodal model; groundedness (discriminative) vs correctness (generative) | 250 contents URLs; 317 RAG queries; 33 end-to-end tasks | E1 | Benchmark repo exports lack licensed gold content (Q60) | webcode |
| 28 | 2026-03-30 | Monitors · agentic | Scheduled searches delivered to a webhook, deduplicated against previous runs | interval ≥1 h | E2 | — | changelog |
| 29 | 2026-04-01 | API | `/research` retired; `startCrawlDate`/`endCrawlDate` ignored; `resolvedSearchType` removed | — | E2 | Crawl dates no longer exposed as filters | changelog |
| 30 | 2026-04-17 | Canon · serving | Request as a typed, serializable DAG; pull-based lazy runtime; parallel independent nodes; cancellation cascades; memoized diamonds; retry from the failed node; trace at every boundary; typestate and totality checks; races several indexes, then reranks | "Serving a query in 250ms"; "20+ node types"; "Billions of search requests" | E1 | Demo graph illustrative (01_A7 F10) | composing-a-search-engine |
| 31 | 2026-04-20 / 04-22 | Deep Max; Highlights · agentic/serving | Dozens of parallel search and contents calls; highlights model per request, "not cached", <100 ms; highlights are the substrate inside `/answer`, Deep and Websets | 500 chars of highlights ≈ first 8,000 chars of the page on SimpleQA; "~94% fewer tokens on some evals"; Deep Max "tens of seconds" | E1 | Self-reported evals | deep-max; highlights-for-agents |
| 32 | 2026-04-28 | Google Cloud | Grounding with Exa on the Gemini platform; Exa Agent in the Gemini marketplace runs "against the same retrieval stack Exa ships publicly" | — | E1/E2 | Partnership | exa-google-cloud |
| 33 | 2026-05-13 | Evals/RL · platform | RL-trained small agents (LoRA, Dr. GRPO) with Exa vs SERP backends | e.g. SimpleQA 0.767 vs 0.692 (4B+RL) | E1 | Research post; 5 results per call, ≤2,000-char snippets | rl-search-outcomes |
| 34 | 2026-05-20 | Scale; verticals; code | "comprehensive indexes over these verticals"; finetuned code-search embeddings; "fast text extraction models"; target "100s of thousands of searches per second" | 500B tracked URLs; sub-200 ms; >20× token reduction | E1 | Target, not load | announcing-series-c |
| 35 | 2026-06-16 / 06-24 / 07-01 | Exa Agent; Connect · agentic | Task split into subtasks and subagents; "fusion of frontier and cost-effective models"; effort tiers; `outputSchema`; `input.data`; Connect partners attached via `dataSources` at runtime | effort `minimal` $0.012 … `xhigh` $1.00 per request | E1/E2 | — | exa-agent; changelog |
| 36 | 2026-06-14 → 10-22 (publishedAt) | Knowledge Engine | Construction and query engines (postings only) | 100k docs/s input; "hundreds of billions" of claims | E3 | Not E1; see 01_A7 F1–F5 | Ashby (via 01_A7) |
| 37 | 2026-07-23 | Publications vertical | OCR and document-parsing ingestion; dedicated index; ~30M authors added "to our people index"; web index and publication index searched and jointly reranked; `research paper` → `publication`; `pdf`/`github`/`tweet` categories deprecated | ~350M publications; 1,866-query benchmark | E1/E2 | (01_A7 F10) | publications-search; changelog |
| 38 | 2026-08-17 | Firefox · serving | Firefox calls `/search` to retrieve, rank and extract passages; domain restriction; ZDR | — | E1 | Customer integration | exa-firefox |
| 39 | Event 2026-08-24..26 (video published 2026-09-17) | exa-d talk | Video description: dependency graphs drive execution, fragment-level patching avoids write amplification, Ray actors give stateful model reuse | "hundreds of billions of web pages" | E1 (description only) | Captions fetch returned 0 bytes: content INACCESSIBLE | youtube.com/watch?v=fbbNmhWBS3Q |
| 40 | 2026-08-28 | Dynamic highlights · serving | One forward pass over all retrieved documents concatenated; tokens allocated by relevance and redundancy | −95% tokens vs full page; changelog: about 49% token efficiency, +2.4% quality (single turn); about −30% agent tokens | E1/E2 | Blog and changelog figures differ slightly | dynamic-highlights; changelog |
| 41 | 2026-09-17 | Snapshot · serving/history | Results "from the web as it was"; docs: "discovers candidate URLs, then keeps only pages with a stored version at or before `snapshotAsOf`"; rejects live-fetch options | ">400 billion webpage snapshots spanning 2 decades"; dev plan "rolling 5-month index window" at 10 QPS | E1/E2 | Research preview | exa-snapshot; docs/search/snapshot |
| 42 | 2026-09-24 / 09-25 | Agent Ultra · agentic | Highest effort mode; cost and duration budgets; stop endpoint keeps findings | $1–$100 cap (default $20); 300–10,800 s | E1/E2 | — | exa-agent-ultra; docs/agent/agent-ultra |
| 43 | 2026-10-05 | Places | Geolocation read from the query; per-area listing | 211M places | E1/E2 | (01_A7 F9) | places-search |
| 44 | 2026-10-08 | ATLAS · evals | Tasks seeded from "clustering of anonymized search demand"; committee of agents over a provider-neutral search tool; row-F1; refreshed every 3–6 months | 547 tasks; median 8 agent-hours and ~1,200 searches per task; gold error ~0.9% (95% CI 0.6–1.4%) | E1 | Self-built benchmark | atlas-benchmark; another-search-benchmark |
| 45 | 2026-10-13 | Load · platform | — | "2 billion requests a month from 200k+ teams" | E1 | ≈770 req/s on average (E5 arithmetic); peak unknown | 100m-run-rate |
| 46 | 2026-10-19 | Exa 3.0; Lite | Larger embedding model; Dynamic Highlights GA; "billions of documents" added (products, local businesses, flights, events, sports, weather); index "grows around what our customers search for"; Lite on the same index as Auto, Auto spends more compute on candidates, highlights and ranking; Lite is cache-only and runs "the same search as `fast`" | 2T tracked URLs, 100B served; 1.27B e-commerce listings; Lite $4/1k | E1/E2 | — | exa-3; changelog |
| 47 | 2026-10-22 | Rerankers · serving | Multi-objective rerankers (navigational, freshness, authority, adversarial, coding, instruction); production "Fast" model; not offered as an API | nDCG@10 with CIs on BEIR, MIRACL, MAIR plus 4 internal sets | **E6** | Original URL redirects to /research; only a syndicated excerpt and a Plushcap summary were read | plushcap.com…/exa-relevance-isnt-enough…; article.wn.com |
| 48 | 2026-10-29 | Monitors v2; Podcasts | Retrieve (time window = cadence) → judge (seen-set, relevance, legitimacy, novelty, timing) → compose; podcasts with a partner (Particle) | Monitors $2/1k runs; 3.2M episodes; 130B+ web pages | E1/E2 | (01_A7 F12–F13) | monitors-v2; podcast-search |
| 49 | Event 2026-11-05 | Skeleton · data platform | KEDA scaling on queue pressure; DLQ redrive; atto-batches; accumulators plus a shared committer; Polars/Rust transforms on CPU or GPU nodes incl. moderation classifiers; DynamoDB as an index over Lance tables plus Simhashes; Valkey for in-flight and idempotency; S3 Express for low latency; feature store of domain and URL scores | p50 crawl→retrievable ≈3 min; 35 PB Lance; ~700B crawl rows; 100B pages; dual-write backfill on "up to 4,000 GPUs" | E1 | State-store conflict (CF-002); see 01_A7 F15–F20 | lancedb.com/reverie/…skeleton |
| 50 | 2026-11-13 | EU region · topology | Main web index replicated "in real time"; API routers, vector DBs, inference, rerankers and highlights on own GPUs in Stockholm; Contents fetched via EU endpoints; region-locked keys; refusal with no fallback; `x-exa-processing-region` header | EU vs US benchmark deltas ≤3 pp; >100 ms saved from the EU | E1 | auto and lite only at launch | eu-data-residency |
| 51 | 2026-11-17 | Websets V2 · agentic | Usage metering of compute and search; cost accrues even with few matches | 454 candidates→100 matches; >6,000→19; 514/613 verified matches on 20 queries | E1 | (01_A7 F13) | websets-v2 |
| 52 | 2026-11-23 | Flights | Render on request from the flight graph; fixed template, no LLM | 37M flights; 4M daily statuses; <1 min | E1 | (01_A7 F8) | flights |
| 53 | 2026-11-24 (Learn) | Private data; tier latencies | "On Enterprise plans, we can also index proprietary, private, or domain-specific sources alongside the public web"; Monitors "intervals of an hour or longer and can be delayed up to 30 minutes"; Lite "about 450 ms" | — | E1 (non-technical explainer) | Lite ~450 ms here vs ~200 ms in the quickstart (CF-A4-2) | what-is-enterprise-search; how-to-build-a-web-data-pipeline; agentic-workflow-patterns |
| 54 | rolling (retrieved 2026-11-29) | Crawler identities | ExaSearchBot: RFC 9421 Web Bot Auth, Ed25519 key directory, robots group precedence, per-site rate limits, noindex honoured on next re-fetch; Images bot: single GET, thumbnails ≤560 px; ExaUser: user-initiated, robots "may not apply" | — | E2 | ExaSearchBot and Images updated 2026-11-13; ExaUser updated 2026-11-02 | crawler.exa.ai; exauser.crawler.exa.ai; images.crawler.exa.ai |
| 55 | rolling | Data Index | "public web and select private data sources"; per-vertical guides (finance, legal and public records, research, code, people and companies, security, sports/weather/places) | — | E2 | — | docs/search/data/overview; what-is-web-indexing |
| 56 | repo HEAD 2026-11-02 | Benchmarks repo · evals | Scout harness: fixed agent loop, swappable search adapters; RAG, retrieval and extraction modes; 95% bootstrap CIs; historical tables without CIs | 12 suites; WebCode 840; People 1,400; Company 839; Publication 1,866; ATLAS 547 | E1 (code) | Pinned `exa-labs/benchmarks@a6a9590b` | github.com/exa-labs/benchmarks |
| 57 | repo HEAD 2026-02-05 | Latency bench · evals | Client-side percentile timing; SealQA queries with randomized dates and numbers "to reduce cache hits" | 250 MS MARCO sample queries | E1 (code) | Pinned `exa-labs/search-latency-bench@54c8dfd0` | github.com/exa-labs/search-latency-bench |
| 58 | 2025-05 → 2026-11 (forks) | Tooling signals · platform | Forks with Exa commits: fastText (+19, "--no-eos option for short text performance"), kuberay (+34), htmldate (+3), milvus-sdk-rust (+3). Forks with no Exa commits: franz-go, librdkafka, lopdf, volcano. AWS Neuron and vLLM-Neuron forks | — | E6 | A fork is not evidence of production use | GitHub API, org `exa-labs` |

**Not located or INACCESSIBLE.**
- *AI Engineer World's Fair 2024, "How Exa serves billion-scale vector search".* A 2024 listing of the talk was found (LEAD), but no public recording or transcript was located. Not read.
- *SuperAI 2026, a16z (2026-06-04) and the 2025-05-10 media interview.* The watch-page metadata was read, but the captions endpoint returned 0 bytes. Content INACCESSIBLE.
- *Reranking post.* The original now redirects to `/research`; only secondary summaries were read (row 47).

## Findings

Findings already established in 01_A7 are cited and not restated. F1–F22 below are new evidence or new syntheses.

### F1 — Exa's founding retrieval model was link prediction; it is historical, not current

**Claim:** Exa's first model was trained "to take text like this and predict the link that comes afterward". The CEO later described it as predicting the *document*, not the URL, and as a "neural PageRank" that encodes canonicity. He also said "we've moved beyond that".
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `blog/building-search-for-the-post-chatgpt-world` (2023-08-08). `latent.space/p/exa` (2025-01-10; transcript at [00:05:38], [00:07:09] and [00:22:51]).
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z (blog); 2026-11-29T20:15:55Z (Latent Space)
**Implication for the spec:** Lens material only. It explains why Exa's query style is "describe the page you want" and why find-similar is native. It is not a design input under HD-9 (off-the-shelf models).
**Outline delta:** none (lens, appendix F).

### F2 — Three stated subsystems (crawl, process, serve) plus a hard corpus-selection problem

**Claim:** Exa describes web search as crawl → preprocess → serve. Crawling "across a distributed network of machines and IPs" feeds "a custom-built html parser" and S3. "Most of the documents are low-quality", and "identifying the best urls" is a core challenge. Preprocessing turns each document into "an embedding or set of embeddings". Serving is its own vector database, which allows "a variable amount of compute per query".
**Status:** VERIFIED (re-fetch of LEAD C01–C03)
**Evidence class:** E1
**Evidence:** `blog/how-to-build-nextgen-search` (2025-03-11). Latent Space [00:08:23] names the same three systems, each staffed by "one or two people" at the time. Skeleton (event 2026-11-05) adds: "We only want to serve maybe like 100 billion, but we're crawling way more. So we want to have some kind of gates".
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:15:55Z; 2026-11-29T20:18:27Z
**Implication for the spec:** Corpus selection (admission gates between crawl and serve) is a first-class stage with its own quality signals. It is distinct from crawl scheduling.
**Outline delta:** CONFIRMS §3.2 (acquisition → web-index stack → serving) and HD-12.

### F3 — Retrieval has been hybrid (lexical and dense) since at least 2025, with fusion and reranking

**Claim:** Exa calls "a hybrid approach that combines both keyword and embedding methods" "the most powerful search architecture" (2025-05). exa-code "hybrid searches over 1B+ webpages" (2025-09). People search uses "hybrid retrieval" (2025-12). Canon's demo fuses `dense` (web index) and `sparse` (inverted index) results by RRF (2026-04). Rerankers choose 10 out of about 50 candidates, reading content from Nebula (Skeleton, 2026-11).
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `blog/bm25-optimization`; `blog/exa-code`; `blog/people-search-benchmark`; `blog/composing-a-search-engine`. Skeleton transcript: "our re-rankers need access to the content to decide out of the 50 candidates … which 10". Latent Space [00:54:52]: rerank "over like, you know, 10, 30, a hundred … a thousand" with different transformer sizes.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:18:27Z; 2026-11-29T20:15:55Z
**Implication for the spec:** The read path has (a) at least two candidate generators, (b) a fusion step and (c) a reranker that reads document content from the content store, not from the index. That is the connection serving → content store.
**Outline delta:** CONFIRMS HD-3. EXTENDS §3.2: the reranker depends on the WARM content store on the critical path.

### F4 — Vector-engine internals (2024): truncated Matryoshka, binary quantization, a register-resident LUT kernel and cluster probing

**Claim:** Document vectors are cut from 4096 to 256 dimensions (Matryoshka training) and binarized. Queries stay in floating point. Dot products use a 16-entry lookup table per 4-dimensional query subvector, held in CPU registers. This kernel is written in C++ "instead of Rust". About 100,000 clusters are probed selectively, for "roughly 1000x" throughput. Results are over-retrieved, then reranked with uncompressed vectors. Filters are inverted lists from value to doc ids. Data is sharded by cluster because graph indexes like HNSW "can't be partitioned easily". A custom query language defines multi-stage scoring pipelines.
**Status:** VERIFIED (re-fetch of LEAD Q11–Q20). Q21: 4096→256 alone gives 16×; the post says "20x", and the rest of the saving is unstated.
**Evidence class:** E1 (2024-12-17)
**Evidence:** `blog/building-web-scale-vector-db`. Stated requirements: billions of 4096-d vectors, filters, <100 ms, >500 QPS. Exa 2.0 (2025-10-10) adds "new clustering algorithms, new lexical compression, and several assembly optimizations. All in Rust".
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** This is the reference-product note for G-stream ANN: clustered or IVF-style search with filter-first candidate restriction and two-stage precision recovery. It is a compared option, not a default (Q-5). The ">500 QPS" figure is a 2024 per-deployment requirement, not system QPS.
**Outline delta:** none (lens). Supports HD-4 as an "Exa built custom" data point.

### F5 — Lexical-engine internals (2025): in-memory postings with pruning and bit-level compaction

**Claim:** The BM25 engine selects candidates from the rarest (highest-IDF) query terms, then prunes WAND-style. It returns "1000s of top results" in "sub-500ms". Its memory layout groups postings by term frequency (1–15), stores doc ids as delta plus varint (average 4 → 1.3 bytes), applies zstd to large lists, flattens everything into one buffer with (offset, len) pointers, and special-cases singleton terms. Memory fell from ">1.8TB per 1 billion indexed documents" by over 50%, and mean latency by 10%.
**Status:** VERIFIED (re-fetch of LEAD Q25–Q31). Q32 holds as our inference: rare-term candidate selection is exact only with valid score upper bounds.
**Evidence class:** E1 (2025-05-05)
**Evidence:** `blog/bm25-optimization`. It also lists "Faster cold starts" as a benefit, which implies serving nodes load their posting lists into memory at start.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** This is the reference-product note for the lexical index. The cost model must price the lexical index in RAM bytes per document (01_A7 F21). Cold-start load time counts in the failover design.
**Outline delta:** none (lens).

### F6 — Highlights are a per-request GPU model service on the read path, and the substrate of every agentic product

**Claim:** The lineage runs as follows.
- 2024-01: live chunk-and-embed with a paragraph-prediction model.
- 2024-02: a Rust server sized to "one 8xA100 node".
- 2026-04: a trained highlights model that runs "for every request … (not cached!)" in "under 100ms". Highlights are "the retrieval substrate inside Exa's own agentic endpoints: `/answer`, Deep, and Websets".
- 2026-08: Dynamic Highlights selects tokens across the concatenated results in one forward pass.
- 2026-10-19: generally available in Exa 3.0.

The EU deployment lists "highlights services" next to vector DBs, inference and rerankers.
**Status:** VERIFIED (LEAD Q36–Q40 re-fetched)
**Evidence class:** E1, E2
**Evidence:** `blog/announcing-exa`; `blog/scaling-our-highlights-server`; `blog/highlights-for-agents`; `blog/dynamic-highlights`; `blog/exa-3`; `blog/eu-data-residency`; changelog 2026-08-28.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:15:20Z
**Implication for the spec:** Highlights are an interactive-latency model inference that depends on the query, after retrieval and reranking. They cannot be precomputed per document. They need GPU capacity on the read path and a token budget shared across results (cross-document). The agentic plane calls the same service.
**Outline delta:** EXTENDS §3.2. The "hydrate contents & highlights" step is a model-serving call, and model serving is a missing shared plane (F8).

### F7 — Request execution: a typed request DAG over routed tiers, with dated latency figures

**Claim:**
- **Routing:** Auto has routed each query "to the best search method" since 2024-12.
- **Execution:** Canon (2026-04) represents each request as a typed, serializable DAG of "20+ node types", with a 250 ms budget, pull-based laziness, cascading cancellation, memoization, per-node retry and full tracing. It "races several search indexes", with the reranker run once and memoized.
- **Ranking:** a "new Auto search architecture" (2025-07) can no longer produce meaningful scores.
- **Tiers:** they share one index and differ in compute (01_A7 F22). Dated figures:

| Tier | Figure | Date and basis |
|---|---|---|
| Fast | p50 <425 ms | 2025-07, client-measured |
| Fast | <350 ms e2e p50 | 2025-10 |
| Instant | "sub-150ms" (changelog) or "sub-200ms" (blog) | 2026-02 |
| Lite | "~200 ms" (quickstart) vs "about 450 ms" (Learn) | 2026-11 |
| Auto | "~1 second" | quickstart |
| deep-lite | "~4 seconds" | quickstart |
| Deep | 3.5 s p50 | 2025-10 |
| deep | 4–12 s | 2026-03 |
| deep | 4–15 s | current docs |
| deep-reasoning | 12–50 s | 2026-03 |
| Deep Max | "tens of seconds" | 2026-04 |
| Agent Ultra | 5 min–3 h budgets | 2026-09 |

**Status:** VERIFIED (LEAD Q01–Q07 re-fetched; Q34 re-fetched)
**Evidence class:** E1, E2
**Evidence:** `blog/composing-a-search-engine`; changelog entries of 2024-12-11, 2025-07-21, 2025-07-29 and 2026-02-05; `blog/fastest-search-api`; `blog/exa-api-2-0`; `blog/exa-instant`; `blog/exa-deep`; `blog/deep-max`; `docs/search/quickstart.md` (type table); `blog/agentic-workflow-patterns`.
**Retrieved:** 2026-11-29T20:12:09Z–20:13:38Z; 2026-11-29T20:15:20Z; 2026-11-29T20:19:10Z
**Implication for the spec:** Tier SLOs must be stated per quantile and per measurement point (client e2e including ~50 ms network, or server-side). Exa's figures are mostly client-side p50s. The DAG runtime must own routing, racing and cancellation. Our tier targets in §3.5 remain design inputs. Exa's figures are E1 context, not commitments (§5.1).
**Outline delta:** CONFIRMS HD-5. EXTENDS §3.5 with the latency-figure provenance and a conflict (CF-A4-2).

### F8 — Exa runs a GPU model plane shared by ingest and serving

**Claim:**
- **Ingest:** Exa embeds "billions of pages" on its own clusters (80 A100s since 2021; 144 H200s since 2025), using Flyte and KubeRay with an Alluxio cache over authoritative S3. It ran a dual-write embedding backfill on "up to 4,000 GPUs" "over our whole index" (2026-11).
- **Serving:** inference is "a mix of our cluster and like AWS inference" (2025-01). The EU region runs "vector databases, inference, rerankers and highlights services … on our own GPUs in Stockholm" (2026-11).
- **Models:** Exa trains its own embedding models (2.0: pretrained and finetuned for over a month; 3.0: "a larger embedding model"; 2026-05: finetuned code embeddings) and rerankers.
**Status:** VERIFIED (LEAD D41–D43, Q23–Q24, Q33, Q52 re-fetched)
**Evidence class:** E1
**Evidence:** `blog/meet-the-exacluster` (2025-05-15); `latent.space/p/exa` [00:53:16]; Skeleton transcript ("scale up to 4,000 GPUs to rip the new embedding model over our whole index while dual writing into the new column"); `blog/eu-data-residency`; `blog/exa-api-2-0`; `blog/exa-3`; `blog/announcing-series-c`.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:15:55Z; 2026-11-29T20:18:27Z
**Implication for the spec:** Under HD-9 we use off-the-shelf models, but the **shape** still needs a model-serving plane. That plane serves the write path (document embedding, extraction, classifiers, backfills at fleet scale) and the read path (query embedding, reranking, highlights), with isolation between the two. A model change is an index migration (dual-write, then backfill, then switch). Training infrastructure is out of scope by ruling.
**Outline delta:** EXTENDS §3.2 (a missing shared box). EXTENDS HD-9 (registry and gateway, plus self-hosted inference capacity as a shape element). Adds a fidelity risk: Exa's quality claims rest on trained models (RK candidate).

### F9 — Scale and load figures by date (adds to 01_A7 F22)

**Claim:** New dated figures, each in its own population:

| Population | Figure | Date |
|---|---|---|
| Indexed documents | "billions of documents" | 2025-03 |
| Pages crawled and parsed | "tens of billions" ("refresh them every minute") | 2025-10 |
| Web pages behind exa-code's hybrid search | "1B+" | 2025-09 |
| Requests | "2 billion requests a month" from "200k+ teams" | 2026-10-13 |
| Searches per second | "100s of thousands" (a target) | 2026-05-20 |
| Snapshot versions | ">400 billion" over two decades | 2026-09 |

**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `blog/how-to-build-nextgen-search`; `blog/exa-api-2-0`; `blog/exa-code`; `blog/100m-run-rate`; `blog/announcing-series-c`; `blog/exa-snapshot`. As an E5 calculation, 2×10⁹ requests per month ÷ 2.59×10⁶ s ≈ 770 requests/s on average across all endpoints. The peak-to-mean ratio is unknown.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** §3.5's "10³–10⁴ sustained" search QPS is consistent with an average of about 770 req/s over all endpoints as of 2026-10, plus burst headroom. The "100s of thousands" figure is an E1 target and must not be used as a sizing input without a label.
**Outline delta:** CONFIRMS §3.5 (QPS row). EXTENDS it with dated load evidence.

### F10 — Non-crawl and private data are first-class ingestion classes

**Claim:** Exa "searches the public web and select private data sources". It adds licensed and partner data: podcasts with Particle; "1.27B ecommerce listings"; "Real-time news, sports, weather, and market data"; flights, events and transit. Exa 3.0 says it "prioritized expanding our index and data partnerships". On Enterprise plans, Exa "can also index proprietary, private, or domain-specific sources alongside the public web". The Data Index organizes sources by vertical: SEC filings, earnings calls, patents, clinical trials, court opinions, sanctions lists, vulnerability advisories and package registries.
**Status:** VERIFIED (LEAD C64 re-fetched)
**Evidence class:** E2, E1 (Learn explainers are first-party non-technical explainers; medium weight)
**Evidence:** `docs/search/data/overview.md`; `blog/exa-3`; `blog/what-is-web-indexing`; `blog/what-is-enterprise-search` (2026-11-24); `blog/podcast-search`.
**Retrieved:** 2026-11-29T20:15:20Z; 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** The observation layer must admit vendor deliveries and live feeds (already in REQ-A7-01). It now also faces a possible **tenant-scoped private corpus** indexed next to the public web. That is an isolation, removal and ACL concern which §3.2 lacks. Whether this is in scope is an operator question (q_candidate 1).
**Outline delta:** CONFIRMS HD-1 (observation layer with vendor and live-feed lanes). EXTENDS §3.2 (a private or tenant corpus is a candidate missing stack).

### F11 — Verticals are built by dedicated pipelines that write into shared entity indexes; the KE has no blog footprint

**Claim:**
- Publications run "OCR and document-parsing models" and "added around 30 million authors to our people index" (2026-07).
- Company search uses an "entity-matching pipeline" (2026-01).
- People ingestion is "built for 50M+ updates per week" (2025-12).
- Code has "a dedicated code-example index sourced from GitHub and Exa's web index" (2025-09) and "a dedicated ingestion pipeline" (2026-03).

None of the 96 posts, the changelog or the Skeleton talk mentions a "knowledge engine", a "knowledge graph" product or claims.
**Status:** VERIFIED (presence). The absence is an observation about this source set; the KE is **unknown**, not absent.
**Evidence class:** E1, E2
**Evidence:** `blog/publications-search`; `blog/company-search-benchmarks`; `blog/people-search-benchmark`; `blog/exa-code`; `blog/webcode`. A case-insensitive search of all 96 post Markdown files (plus the Learn index), the changelog and the Skeleton transcript gave these results:
- "knowledge engine": no hits.
- "evidence-backed claims", "claims graph", "entity revision": no hits.
- "knowledge graph": hits in 4 posts. One is the 2026-04 Canon sentence "Queries hit a knowledge graph, product index or both? Add a classifier" (01_A7 F10). The other three are generic Learn explainers about third-party systems (`what-is-llm-grounding`, `what-is-semantic-search`, `what-is-deep-search`).
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z (fetch); search run 2026-11-29T20:27:55Z
**Implication for the spec:** In disclosed production, cross-vertical entity joining (authors to people) happens in vertical pipelines and shared vertical indexes. Exa's public job postings (S-001, dated; E3 only) describe the KE as the greenfield unification. The spec should model vertical pipelines as producers into the KE's construction inputs, or as interim view producers. It must not assume the KE already serves them.
**Outline delta:** EXTENDS HD-1 (view shape (d), a dedicated index, may be **shared across verticals**: the people index takes writes from the publication pipeline). Leaves OQ-001 and OQ-002 open.

### F12 — The agentic lineage: consumers of search with their own job state, budgets and per-job memory

**Claim:**
- 2025-02: Websets deploys "an army of agents" on embedding search.
- 2025-06: the research agent uses a LangGraph planner, parallel tasks and an observer. Tasks see only cleaned outputs. Snippets come first, with full content only on demand. Output is structured JSON throughout. It served "hundreds of research queries daily" at 15 s–3 min.
- 2026-03: Deep spawns parallel search agents on Instant.
- 2026-06: Agent splits tasks into subagents with "fusion of frontier and cost-effective models", effort tiers, `outputSchema`, `input.data` and Connect `dataSources`.
- 2026-09: Ultra adds cost and duration budgets plus a stop endpoint that keeps partial findings.
- 2026-10: Monitors runs retrieve → judge → compose, with a per-monitor seen-set ("Every run remembers what it's already seen"). The interval is ≥1 h, and runs "can be delayed up to 30 minutes".
- 2026-11: Websets meters compute and searches.
- All agentic products read highlights (F6). Agent in Gemini runs "against the same retrieval stack Exa ships publicly".
**Status:** VERIFIED (LEAD C32, C37–C39, C41–C42 re-fetched)
**Evidence class:** E1, E2, E6 (partner-written case study)
**Evidence:** `blog/websets-evals`; `langchain.com/blog/exa`; `blog/exa-deep`; `blog/exa-agent`; `docs/agent/agent-ultra.md`; `blog/monitors-v2`; `blog/how-to-build-a-web-data-pipeline`; `blog/websets-v2`; `blog/exa-google-cloud`; changelog.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:15:55Z; 2026-11-29T20:19:11Z
**Implication for the spec:** The agentic plane owns no index (01_A7 F13). It does own durable per-job state: seen-sets, candidate and verification ledgers, budgets and partial results. It is a heavy consumer of the highlights and model planes. Monitors' scheduling slack (≤30 min) is an explicit product contract.
**Outline delta:** CONFIRMS HD-7. EXTENDS it (per-job dedupe memory and scheduling slack as part of the contract).

### F13 — Exa's evaluation platform is a disclosed subsystem with its own data flows

**Claim:**
- **Method:** "open evals": query lists over any index, graded by an LLM (2025-05). Sets include 5,000 "real de-identified queries", 10,000 MS MARCO queries and about 500 "Olympiad" queries.
- **WebCode** separates contents quality from retrieval quality. It builds gold extractions by rendering pages (Browserbase plus a multimodal model) and scores groundedness (does the context contain the answer?) separately from correctness (2026-03).
- **People and company** benchmarks separate lookup from discovery and static from dynamic facts.
- **ATLAS** seeds tasks from "clustering of anonymized search demand", has agents build gold answers, scores row-F1 and refreshes every 3–6 months (2026-10).
- **RL study:** search quality is tested by RL outcomes (2026-05).
- **Snapshot** is pitched to "Prevent web leakage and run reproducible evaluations" (2026-09).
- **Public harness:** `exa-labs/benchmarks@a6a9590b` (Scout with a fixed agent loop and swappable search adapters; 95% bootstrap CIs). `exa-labs/search-latency-bench@54c8dfd0` measures client-side percentiles with cache-busting query salting.
**Status:** VERIFIED (LEAD Q53–Q61, C43–C45 re-fetched)
**Evidence class:** E1 (posts and code)
**Evidence:** `blog/evals-at-exa`; `blog/webcode`; `blog/people-search-benchmark`; `blog/company-search-benchmarks`; `blog/atlas-benchmark`; `blog/another-search-benchmark`; `blog/rl-search-outcomes`; `blog/exa-snapshot`. GitHub raw files at the pinned commits (README; `harness/searchers/exa.py`).
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:16:41Z–20:17:10Z
**Implication for the spec:** K1 (evaluation) needs four things:
- separate metrics for extraction fidelity, in-document groundedness, retrieval groundedness and answer correctness;
- completeness metrics (row-F1) for Websets and Agent;
- point-in-time (Snapshot) eval reproducibility;
- a privacy-safe pipeline that turns query demand into aggregate topics (compatible with ZDR, F18).
**Outline delta:** EXTENDS §3.2 (the evaluation plane is cross-cutting but has concrete inputs: aggregate demand and the snapshot store).

### F14 — Query demand drives index growth and vertical expansion

**Claim:** Exa says its index "grows around what our customers search for", and that it "prioritized expanding our index and data partnerships" after usage from personal AI assistants grew (2026-10). ATLAS topics come from Exa's "aggregate, anonymized search demand", and Exa says "We use aggregate topic names and never read raw queries" (2026-10).
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `blog/exa-3`; `blog/atlas-benchmark`; `blog/another-search-benchmark`.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** The demand → crawl priority loop (§3.3) has an E1 basis. It also feeds corpus admission, vertical prioritization and eval seeding, and it must work on aggregates under ZDR (no raw query retention).
**Outline delta:** CONFIRMS §3.3 (feedback loop). EXTENDS it (demand also drives corpus selection and the eval plane, under a ZDR constraint).

### F15 — Snapshot is served by joining current candidate discovery to the crawl history

**Claim:** The docs say "Exa discovers candidate URLs, then keeps only pages with a stored version at or before `snapshotAsOf`". Contents returns "the newest stored version at or before that datetime". Live-fetch options are rejected. Coverage is ">400 billion webpage snapshots spanning 2 decades"; the developer plan has "a rolling 5-month index window" at 10 QPS.
**Status:** VERIFIED (LEAD C21, C23). C22 PARTIALLY: the "current retrieval signals" wording was not found verbatim; the current text is "discovers candidate URLs, then keeps only pages with a stored version…".
**Evidence class:** E2, E1
**Evidence:** `docs/search/snapshot.md`; `blog/exa-snapshot`. Skeleton: Cosmos persists "every page that gets ingested … even if we filter it out" since about 2026-04, and pruning of low-value rows has started (01_A7 F20).
**Retrieved:** 2026-11-29T20:19:11Z; 2026-11-29T20:12:09Z–20:12:45Z
**Implication for the spec:** The crawl history is reachable from serving. Historical reads need (a) a version index keyed by (URL, observed-at) and (b) removal enforcement on historical reads (INV-4). The "two decades" population predates Exa's own crawl history (about 2026-04 onward) and the 700B crawl rows, so it probably includes external archive sources. That is an inference (CF-005).
**Outline delta:** EXTENDS §3.2 (a missing connection: SERVING → OBSERVATION LAYER for historical content). Bears on the Snapshot depth in §3.1 (q_candidate 3).

### F16 — Acquisition disclosures: identities, verification, robots precedence, removal on re-fetch and change detection

**Claim:**
- **Identities:** ExaSearchBot (background), ExaUser (user-initiated; "robots.txt rules may not apply") and ExaSearchBot-Images (one GET per image; thumbnails ≤560 px). Each signs requests with RFC 9421 Web Bot Auth and publishes Ed25519 key directories.
- **Robots:** precedence is ExaSearchBot group, then major-search-engine rules, then `*`. Requests are rate-limited per site. Robots "controls crawling, not indexing"; `noindex` removes a page "after ExaSearchBot's next re-fetch".
- **Change detection:** Simhashes from the previous crawl decide whether to re-embed (Skeleton). A feature store holds domain and URL scores.
**Status:** VERIFIED (LEAD C04–C13 re-fetched; D30 re-fetched)
**Evidence class:** E2, E1
**Evidence:** `crawler.exa.ai` (updated 2026-11-13); `exauser.crawler.exa.ai` (updated **2026-11-02**); `images.crawler.exa.ai` (2026-11-13); Skeleton transcript.
**Retrieved:** 2026-11-29T20:19:09Z–20:19:10Z; 2026-11-29T20:18:27Z
**Implication for the spec:** Removal is re-fetch-driven at acquisition and must then dominate every derived artifact (INV-4). The scheduler needs a cheap change signal (a near-duplicate fingerprint) to gate expensive re-embedding. Fetch identity is cryptographically verifiable.
**Outline delta:** CONFIRMS HD-11 and INV-4. No crawler internals (frontier, leases, egress) are disclosed: LEAD C55 and C58 are re-confirmed as unknown in this sweep.

### F17 — Data-platform lineage refined: exa-d was presented in the present tense in August 2026, and Skeleton's operational mechanisms are confirmed

**Claim:**
- **exa-d:** the Ray Summit 2026 video (published 2026-09-17; event 2026-08-24..26) describes exa-d as "Exa's data framework built on Lance and Ray Data", with dependency-graph execution, fragment-level patching and stateful Ray actors. The 2026-01 post says "exa-d remains our answer" while "new iterations" are built.
- **Skeleton (2026-11-05):** exa-d led to Spark Structured Streaming (about "a billion pages a day") and then to Skeleton (target "10 billion pages a day"). Mechanisms: KEDA scaling on queue pressure; a dead-letter queue with redrive; atto-batches; accumulators feeding a shared committer; transforms in Python or Rust via Polars, on CPU or GPU nodes (including moderation classifiers); DynamoDB "as an index on top of our Lance tables" and for Simhashes; Valkey for in-flight coordination and idempotency; at-least-once delivery ("close to 100% exactly once"; no loss "since July"); S3 Express for very low latency.
**Status:** VERIFIED (LEAD D01–D19, D22–D28, D30, D58, D71–D73 re-fetched). D29 PARTIALLY ("a batch is typically between 1,000 thousands of rows sometimes" is ambiguous; the 1,000–5,000 figure is not confirmed verbatim).
**Evidence class:** E1
**Evidence:** `blog/exa-d`; `youtube.com/watch?v=fbbNmhWBS3Q` (title and description only; captions INACCESSIBLE: the caption URL returned 0 bytes); Skeleton transcript.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:17:58Z–20:18:05Z; 2026-11-29T20:18:27Z
**Implication for the spec:** CF-003 is refined, not resolved. exa-d was still publicly presented as current in August 2026. The November talk tells the migration as a history. The defensible reading is "succession with overlap": lens text must date each mechanism. Skeleton's secondary-index-over-tables (a key-value index over a columnar table) is an internals lens for E-stream row identity and lookup.
**Outline delta:** CONFIRMS HD-2 (01_A7 F15). EXTENDS 01_A7 F17 (presented in August 2026 as current).

### F18 — Regionalization is a full serving replica with region-pinned tenancy and region-local fetch

**Claim:** The post says Exa replicated its main web index into the EU ("petabytes of data, maintained in real time"). API routers, vector DBs, inference, rerankers and highlights run on Exa's own GPUs in Stockholm, and Contents are retrieved and fetched through EU endpoints. EU keys work only on the EU endpoint. Unavailable features are refused before metering, with "no silent fallback". Each response carries `x-exa-processing-region`. ZDR is the default for EU teams. Account and identity metadata and aggregated service metrics may stay outside the EU. Cloudflare blocks sanctioned regions at the edge.
**Status:** VERIFIED
**Evidence class:** E1, E2
**Evidence:** `blog/eu-data-residency` (2026-11-13); `docs/admin/security/overview.md`; `blog/zdr-search-engine`.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:15:21Z
**Implication for the spec:**
- A read region holds index, model, rerank and highlights replicas **and** a region-local live-fetch path, so the user-fetch identity egresses regionally.
- Tenancy is pinned to a region at team creation.
- The control plane (accounts, aggregate metrics) may stay global.
**Outline delta:** CONFIRMS HD-10 (01_A7 F22). EXTENDS HD-10 and HD-11 (regional user-fetch egress; region-locked tenancy; refuse rather than fall back).

### F19 — Contract evolution that reveals architecture

**Claim:** Several API changes reveal the architecture behind them:
- per-URL Contents statuses with crawl error tags (2025-05);
- Markdown as the default extraction (2025-06);
- `score` removed from Auto because of a new architecture (2025-07);
- automatic language detection and filtering (2025-11);
- domain-path filters (2025-08);
- `livecrawl` → `maxAgeHours` (2026-02; current maximum 720 h);
- crawl-date filters ignored (2026-04);
- categories reshaped (`linkedin` → `people`, `research paper` → `publication`; `pdf`/`github`/`tweet` deprecated; 2025-12 and 2026-07);
- Lite is cache-only and "runs the same search as `fast`" (2026-10);
- response `warnings` and `notices` explain how results were produced (2026-10).
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `docs/changelog.md`; `docs/reference/get-contents.md` (`maxAgeHours` maximum 720; `livecrawlTimeout` maximum 90,000 ms, default 10,000).
**Retrieved:** 2026-11-29T20:15:20Z; 2026-11-29T20:19:10Z
**Implication for the spec:** Categories behave as routing hints to vertical indexes, not as filters over one field, and they change over time. Crawl-time metadata is internal. "Cache-only" tiers depend on the content store's hit rate, so missing content is omitted (C25). These feed A3 and B1. A4 records them only as shape evidence.
**Outline delta:** EXTENDS HD-1 (category = view routing) and HD-12 (a cache-only tier over the same served set).

### F20 — Reranking is multi-objective (secondary evidence only)

**Claim:** Per secondary summaries (E6), an Exa post of 2026-10-22, now redirected to `/research`, compared Exa's "production rerankers" with commercial rerankers on BEIR, MIRACL, MAIR and four internal sets (coding, navigation, freshness, authority). It argued that ranking must optimize navigational intent, freshness, source authority and adversarial robustness as well as topical relevance. Exa does not plan a standalone reranker API.
**Status:** PARTIALLY VERIFIED (the original is unavailable; secondary summaries only)
**Evidence class:** E6 (Plushcap summary; WN syndication header confirming title, author role and date)
**Evidence:** `plushcap.com/content/exa/blog/exa-relevance-isnt-enough-what-it-takes-to-rerank-the-web`; `article.wn.com/view/2026/10/23/Relevance_isn_t_enough…` (header "100B URLs → 8 candidates"); `exa.ai/blog/sota-reranking` redirects to `exa.ai/research`.
**Retrieved:** 2026-11-29T20:15:56Z–20:15:59Z
**Implication for the spec:** H-stream ranking objectives should include freshness, authority and navigational features, not relevance alone. This rests on E4 reasoning, with this finding as a weak corroborating lens.
**Outline delta:** none (lens). HD-3 is unchanged.

### F21 — Public repos reveal APIs and evals, not engines; forks are weak tooling signals only

**Claim:** `exa-labs` has 108 repos. The originals are SDKs, MCP, integrations, the OpenAPI spec (`openapi-spec@ebdf275f`), benchmarks and the latency bench. No source for exa-d, Skeleton, Canon, the vector DB or BM25 is published.
- **Forks with Exa commits:** `fastText` (+19 commits, incl. "Add fork with --no-eos option for short text performance"); `kuberay` (+34); `htmldate` (+3; a publication-date extractor); `milvus-sdk-rust` (+3).
- **Forks with no Exa commits:** Kafka clients (`franz-go`, `librdkafka`), `lopdf`, `volcano`, `flyte`.
- **Other forks:** AWS Neuron inference forks.
**Status:** VERIFIED (inventory). Any production use is UNVERIFIED.
**Evidence class:** E1 (code inventory) / E6 (inference from forks)
**Evidence:** GitHub API `orgs/exa-labs/repos`; `repos/<parent>/compare/<base>...exa-labs:<branch>` for 9 forks.
**Retrieved:** 2026-11-29T20:16:41Z–20:17:10Z
**Implication for the spec:** Re-confirms LEAD D59 and Q62 (no engine source) as still unknown. Fork signals may be named in reference-product notes only with an E6 label. For example: "Exa forked a short-text classifier library, consistent with language or quality classification at ingest". Kafka forks with no commits must not be read as contradicting the SQS-based Skeleton.
**Outline delta:** none.

### F22 — Freshness lanes, extended

**Claim:** The dated freshness disclosures, each with its own clock:
- crawl→retrievable p50 ≈3 min (Skeleton);
- news searchable "within minutes of publication" (Learn and docs);
- flights <1 min (01_A7 F8);
- podcasts "added soon after they air";
- people ingestion "50M+ updates per week";
- Monitors runs every ≥1 h with up to 30 min delay;
- live fetch per `maxAgeHours` (0 = fetched within the last 60 s; N ≤ 720 h; −1 = cache only).

The 2025-10 "refresh them every minute" (tens of billions of pages) has no denominator.
**Status:** VERIFIED (LEAD C14–C17, C54 re-fetched)
**Evidence class:** E1, E2
**Evidence:** Skeleton transcript; `blog/best-media-monitoring-software` and `blog/what-is-enterprise-search` ("searchable within minutes"); changelog (podcasts); `blog/people-search-benchmark`; `blog/how-to-build-a-web-data-pipeline`; `docs/reference/get-contents.md`; `blog/exa-api-2-0`.
**Retrieved:** 2026-11-29T20:12:09Z–20:12:45Z; 2026-11-29T20:18:27Z; 2026-11-29T20:19:10Z
**Implication for the spec:** Add two lanes to REQ-A7-04's three clocks: vendor feed → indexed (podcasts, people updates) and scheduled-job slack (Monitors). Each lane names its clock (INV-7).
**Outline delta:** CONFIRMS HD-2 ("several named freshness lanes"). EXTENDS the lane list.

## Per-plane evidence summaries

These summaries are starting points for the stream syntheses. Each line is dated and labelled.

**Acquisition (C-stream).**
- Disclosed: a distributed crawl over many machines and IPs, a custom HTML parser and S3 (E1, 2025-03; F2).
- Three signed identities with published robots precedence and removal on re-fetch (E2, 2026-11; F16).
- Corpus selection: "best urls" (2025-03), "gates" (2026-11).
- Change detection by Simhash before re-embedding (E1, 2026-11).
- Regional user-fetch egress (E1, 2026-11; F18).
- Rendering is used for eval gold (Browserbase, 2026-03). The production renderer is undisclosed.
- Unknown: frontier store, scheduling, host leases, render classifier, egress topology (C55, C58 re-confirmed).
- Scale: 500B tracked URLs (2026-05) → 2T (2026-10). The ">100M pages daily" role example is E3 LEAD (C46; A5).

**Processing (D-stream).**
- Disclosed: custom HTML parsing (2025-03); OCR and document parsing for PDFs (2026-07); Markdown extraction by default, boilerplate stripped (2025-06); code-specific "fresh, clean" ingestion (2026-03); moderation classifiers in the stream graph (2026-11); language detection (2025-11 contract); entity matching for companies (2026-01); people updates at 50M+ per week (2025-12).
- Weak signals (E6): forks of `fastText` and `htmldate`.

**Data platform (E-stream).**
- exa-d (2026-01; still presented 2026-08) leads to Spark Structured Streaming (about 1B pages/day) and then Skeleton (2026-11; 10B/day target).
- Lance on S3 is the table substrate, with atomic manifest commits.
- Queues carry pointers; a shared committer writes.
- A KV index over the tables; idempotency in an in-memory store.
- DLQ and redrive; autoscaling on queue pressure.
- Dual-write embedding backfills on up to 4,000 GPUs.
- 35 PB Lance; 700B crawl rows (F17; 01_A7 F14–F17).
- The KE platform is unknown (CF-001).

**Knowledge Engine (F-stream).**
- No E1 disclosure (F11). Everything is E3 (01_A7 F1–F5).
- Production entity capability is per-vertical: people 1B+ (hybrid, finetuned), company (entity matching, typed payloads, static and dynamic facts), publications (350M plus 30M authors into the people index), places (211M), flights (graph), podcasts (partner).
- Evals separate static from dynamic facts (F11; F13).

**Indexing (G-stream).**
- Vector: binary 256-d Matryoshka prefix, clustered (100k), filter inverted lists, LUT kernel, uncompressed rerank (2024); then new clustering and compression (2025-10); then a larger model (2026-10) (F4).
- Lexical: in-memory BM25 with pruning and compaction (2025-05) (F5).
- Value-tiered mutually exclusive indexes (Orion, Andromeda) and a Nebula content cache (01_A7 F20).
- Dedicated vertical indexes (code examples, publications, people) (F11).
- Snapshot version history reachable from serving (F15).

**Serving and ranking (H-stream).**
- Auto routing (2024-12).
- Canon typed DAG: racing indexes, fusion (RRF in the demo), memoized rerank, cancellation, tracing (2026-04) (F7).
- Rerankers choose ~10 of ~50 with content from Nebula (2026-11) (F3).
- Multi-objective rerankers (E6, 2026-10) (F20).
- Per-request highlights model under 100 ms and Dynamic Highlights (F6).
- Tiers over one index; latency figures dated and mostly client-side p50 (F7).
- Lite is cache-only (F19).
- EU replica (F18).

**Agentic (I-stream).**
- Websets agents (2025-02); the LangGraph research agent (2025-06; endpoint retired 2026-04); Deep (parallel agents on Instant; field grounding); Agent (subagents, model fusion, effort tiers, Connect federation); Ultra budgets and stop; Monitors retrieve, judge, compose with a seen-set and ≥1 h cadence; Websets usage metering (F12).
- Every loop reads highlights (F6).

**Platform, ops and evals (J/K-streams).**
- GPU clusters and Flyte, KubeRay and Alluxio for batch and training (2025-05).
- Mixed own and AWS inference (2025-01). Own GPUs in the EU (2026-11) (F8).
- ZDR (2025-08). SOC 2 Type II. Cloudflare edge blocks (F18).
- Load: 2B requests/month (2026-10) (F9).
- Eval: open LLM-graded evals; WebCode; People, Company and Publication benchmarks; ATLAS seeded from aggregate demand; RL-outcome study; Snapshot for leakage control; public Scout harness and latency bench (F13).

## Prior-claim re-verification table

The ids are the prior corpus's claim ids (DX* are suggested design edits, not claims). Status key:
- **VERIFIED**: re-fetched in this row.
- **PARTIAL**: re-fetched, with a gap or wording change.
- **CORRECTED**: re-fetched, and the claim needs a change.
- **via A7**: re-fetched in 01_A7 and not repeated.
- **LEAD**: not re-fetched here (another row owns it).

| Prior id(s) | Topic | Status | Fresh evidence (this row) |
|---|---|---|---|
| C01–C03 | Distributed crawl, custom parser, S3; URL selection challenge | VERIFIED | blog/how-to-build-nextgen-search |
| C04–C08 | ExaSearchBot identity, robots precedence, Web Bot Auth/Ed25519, noindex on re-fetch, no paywall bypass | VERIFIED | crawler.exa.ai (updated 2026-11-13) |
| C09–C11 | ExaUser user-initiated, robots may not apply, signed, public only | VERIFIED; **date CORRECTED** to "updated 2026-11-02" | exauser.crawler.exa.ai |
| C12–C13 | Images bot one GET per image; ≤560 px thumbnails | VERIFIED | images.crawler.exa.ai |
| C14–C17 | Contents cache semantics (default any-age; positive N with stale fallback; 0 = within 60 s; −1 cache-only) | VERIFIED (adds: maximum 720 h) | docs/reference/get-contents.md |
| C18 | livecrawlTimeout default 10 s, maximum 90 s | VERIFIED | docs/reference/get-contents.md |
| C19 | 1–100 ids/urls; per-item status | VERIFIED | docs/reference/get-contents.md; changelog 2025-05-22 |
| C20 | JS rendering, PDFs, output formats | LEAD (A3) | — |
| C21, C23 | Snapshot newest version ≤ T; rejects live options | VERIFIED | docs/search/snapshot.md |
| C22 | Snapshot candidates from current retrieval | PARTIAL (now "discovers candidate URLs, then keeps only pages with a stored version…") | docs/search/snapshot.md |
| C24 | Default Search content path cache-only | LEAD (A3) | — |
| C25 | Lite never live-fetches; missing content omitted | VERIFIED (rejection of maxAgeHours=−1 not re-checked) | docs/search/quickstart.md; changelog 2026-10-19 |
| C26 | ≤100 results, no pagination | VERIFIED | docs/search/quickstart.md |
| C27 | Recommended modes "auto, lite, deep-lite, deep" | **CORRECTED**: the changelog (2026-10-19) recommends `lite`, `auto`, `deep`; the quickstart type table still lists `deep-lite` (~4 s) | docs/changelog.md; docs/search/quickstart.md |
| C28 | Places 211M (2026-10-05) | VERIFIED | blog/places-search |
| C29–C31 | Places listing ≤10; not re-fetchable; Library | via A7 (01_A7 F7, F9) | — |
| C32 | Websets search → verify → enrich; async delivery | VERIFIED | docs/websets/quickstart.md |
| C33 | Count is a target; may end below it | PARTIAL ("target item count" confirmed; the "exhausts candidates" wording not found) | docs/websets/quickstart.md |
| C34–C36 | Item evaluations, enrichment states, recall estimates | LEAD (A3) | — |
| C37–C38 | Websets V2 454→100, >6,000→19; metering | VERIFIED | blog/websets-v2 |
| C39 | Ultra budgets; wrap-up at limit; stop keeps results | VERIFIED | docs/agent/agent-ultra.md; changelog 2026-09-24 |
| C40 | stopReason taxonomy | LEAD (not found in the quickstart text fetched; A3) | — |
| C41–C42 | LangGraph planner/tasks/observer; snippet-first; LangSmith tokens | VERIFIED | langchain.com/blog/exa |
| C43–C45 | WebCode dedicated pipeline; Browserbase gold; 250 URLs | VERIFIED | blog/webcode |
| C46–C47 | Web Crawling role (>100M pages/day; skills) | LEAD (A5) | — |
| C48–C51 | KE postings | via A7 (01_A7 F1–F5) | — |
| C52–C53 | 2T URLs (Oct 2026); 100B served (Aug 2026) | VERIFIED | blog/web-crawlers-explained; docs/admin/faqs.md |
| C54 | "refresh them every minute", tens of billions | VERIFIED (denominator still absent) | blog/exa-api-2-0 |
| C55–C56, C58, C61 | Crawler and Websets internals undisclosed | VERIFIED as still unknown (no disclosure in 96 posts, changelog or repos) | full blog sweep; GitHub inventory |
| C57, C59, C60, C62, C63 | Inferences in the prior reference design | not re-verifiable (E5) | — |
| C64 | Public and select private sources | VERIFIED | docs/search/data/overview.md |
| C65 | Result id = temporary document id | VERIFIED | docs/reference/get-contents.md |
| D01–D11 | exa-d (typed DAG, Lance on S3, fragment patches, planner, shared codepath, Ray Data, actors, manifest rebase, new iterations) | VERIFIED | blog/exa-d |
| D12–D19, D22–D28, D30 | Skeleton mechanisms and numbers | VERIFIED | lancedb.com/reverie/…skeleton (transcript) |
| D20–D21 | DynamoDB/Valkey vs ScyllaDB | VERIFIED (conflict persists, CF-002) | same |
| D29 | Batches of 1,000–5,000 rows | PARTIAL (transcript: "a batch is typically between 1,000 thousands of rows sometimes") | same |
| D31 | Reverie scheduled 2026-11-05 | via A7 (01_A7 F15) | — |
| D32–D40 | KE–DI posting details | via A7 / LEAD | — |
| D41–D43 | Exacluster Flyte; Alluxio with S3 authoritative; Ray/KubeRay | VERIFIED | blog/meet-the-exacluster |
| D44–D55, D57 | Upstream Lance, AWS and Ray docs; LanceDB customer page | LEAD (E4; E-stream rows) | — |
| D56 | exa-labs publishes SDKs and integrations | VERIFIED | GitHub API |
| D58 | Ray Summit exa-d recording exists | VERIFIED (title and description; captions INACCESSIBLE) | youtube.com/watch?v=fbbNmhWBS3Q |
| D59 | No public exa-d/Skeleton repo | VERIFIED (absent from the 108 repos) | GitHub API |
| D60–D62, D68, D70 | Undisclosed protocols, versions, KE relationship | VERIFIED as still unknown | sweep |
| D63–D67, D69 | Prior inferences | not re-verifiable (E5) | — |
| D71–D73 | 10B/day target; ~1B/day on Spark; Python/Rust via Polars | VERIFIED | Skeleton transcript |
| Q01–Q07 | Canon DAG, memoization, cancellation, tracing, RRF demo, retry, totality | VERIFIED | blog/composing-a-search-engine |
| Q08 | Canon implementation language | VERIFIED as unknown | same |
| Q10 | exa-d summary | VERIFIED | blog/exa-d |
| Q11–Q20 | Vector DB mechanisms; C++ kernel | VERIFIED | blog/building-web-scale-vector-db |
| Q21 | 16× not 20× | VERIFIED (arithmetic, E5) | same |
| Q22 | Online storage hierarchy unknown | VERIFIED as unknown (partly addressed by 01_A7 F20) | — |
| Q23–Q24 | 2.0 vector DB updates; embedding trained on H200s | VERIFIED | blog/exa-api-2-0 |
| Q25–Q31 | BM25 mechanisms and numbers | VERIFIED | blog/bm25-optimization |
| Q32 | Exactness needs score bounds | E5 inference (unchanged) | — |
| Q33–Q35, Q38 | 3.0 larger embedding; Lite/Auto same index; 2T/100B; Dynamic Highlights GA | VERIFIED | blog/exa-3 |
| Q36–Q37 | Dynamic highlights joint selection; one forward pass | VERIFIED | blog/dynamic-highlights |
| Q39–Q40 | Highlights server Rust 4×; rayon, tch-rs | VERIFIED | blog/scaling-our-highlights-server |
| Q41–Q42 | POST /search; ≤100 results, no pagination | VERIFIED | docs/search/quickstart.md |
| Q43 | Recommended types | **CORRECTED** (as C27) | docs/changelog.md |
| Q44 | Lite cache-only | VERIFIED | docs/search/quickstart.md |
| Q45 | resolvedSearchType deprecated or empty | VERIFIED (the example response shows `"resolvedSearchType": ""`; the changelog says removed 2026-05-01) | docs; changelog |
| Q46 | snapshotAsOf semantics | VERIFIED / PARTIAL (as C22) | docs/search/snapshot.md |
| Q09, Q47, Q51, Q63, Q64 | Prior inferences | not re-verifiable (E5) | — |
| Q48–Q49 | Deep plans, expands, synthesizes; numResults ≠ search count; field grounding | VERIFIED | docs/search/deep-search.md |
| Q50 | JS SDK types and cancellation | LEAD (A3) | — |
| Q52–Q55 | Own embedding and reranker models; open LLM-graded evals; verification gap | VERIFIED | blog/evals-at-exa |
| Q56–Q57 | WebCode tracks; groundedness vs correctness | VERIFIED | blog/webcode |
| Q58–Q60 | Benchmarks repo modes; CIs; missing gold exports | VERIFIED | exa-labs/benchmarks@a6a9590b README |
| Q61 | Latency utility | VERIFIED | exa-labs/search-latency-bench@54c8dfd0 README |
| Q62 | No public engine source | VERIFIED as still unknown | GitHub API |
| Q65–Q67 | KE–Query posting | via A7 (01_A7 F3) | — |

**Counts (all 205 ids):**

| Status | C | D | Q | Total |
|---|---|---|---|---|
| VERIFIED (incl. "still unknown" re-confirmations; C09–C11 also carry a date correction) | 42 | 43 | 55 | 140 |
| PARTIAL (C22, C33, D29, Q46) | 2 | 1 | 1 | 4 |
| CORRECTED (C27, Q43) | 1 | 0 | 1 | 2 |
| via A7 | 7 | 10 | 3 | 20 |
| LEAD | 8 | 13 | 1 | 22 |
| E5 inferences, not re-verifiable | 5 | 6 | 6 | 17 |
| **Total** | **65** | **73** | **67** | **205** |

## HD macro-consistency re-check

The question per HD is whether the broader disclosure record contradicts or adds to the agreed HD (meta-plan §3.6, §3.6.1).

| HD | Verdict | Evidence (this note) | What changes |
|---|---|---|---|
| HD-1 Shared substrate, separate stacks; four view shapes | **EXTENDS** | F10, F11, F15, F19. No E1 evidence on the KE (CF-001 open) | (1) View shape (d) can be a **shared** vertical index (the people index takes writes from the publication pipeline). (2) Category is a routing hint to view indexes. (3) A possible tenant-scoped private corpus (q_candidate 1). (4) Crawl history is reachable from serving (Snapshot). Nothing contradicts the shared substrate |
| HD-2 Table-centric truth; one streaming and backfill engine; named lanes | **CONFIRMS** (+EXTENDS lanes) | F17, F22 | Adds vendor-feed → indexed and scheduled-job slack lanes. exa-d was "presented as current" in Aug 2026 (CF-003 refined) |
| HD-3 Hybrid candidates → fusion → multi-stage rerank, routed | **CONFIRMS** | F3, F7, F20 | Rerank reads content from the content store (≈50 → 10). Objectives are multi-objective (E6) |
| HD-4 Engines at the contract level; custom vs off-the-shelf in X3 | **EXTENDS** | F4, F5, F21 | Exa's option is custom in-memory Rust/C++ engines (an X3 data point). No published engine source |
| HD-5 Typed request DAG runtime | **CONFIRMS** (strongly) | F7 | Canon matches HD-5 almost feature for feature, plus typestate and totality checking of graphs |
| HD-6 Observation → claim → entity revision | **EXTENDS** (weak) | F11, F13, F12 | Static vs dynamic facts with tolerance windows (company benchmark); field-level grounding with confidence in Deep, Agent and Monitors outputs. No E1 on claims or entity revisions |
| HD-7 Durable workflows isolated from serving; LLM gateway | **CONFIRMS** | F12, F6 | Agentic jobs own per-job memory (seen-sets) and budgets, and consume highlights and model planes. Isolation itself is not disclosed (no evidence either way) |
| HD-8 Agent write-back (extension) | **NO EVIDENCE** | sweep | Websets read "Exa's database"; nothing says job outputs are written back. ATLAS builds gold answers with agents offline (eval, not write-back) |
| HD-9 Off-the-shelf models only | **EXTENDS** (divergence by ruling, not a shape contradiction) | F8 | Exa trains its own embeddings and rerankers on its own clusters. The shape still needs a self-hosted **model-serving plane** for ingest and serving; training stays out (RK candidate: fidelity of "neural search" quality with off-the-shelf models) |
| HD-10 Single write region; replicated read regions | **CONFIRMS** + EXTENDS | F18 | Read regions include model, rerank and highlights replicas and **region-local live fetch**; region-pinned tenancy; refuse rather than fall back; global control-plane metadata |
| HD-11 Separate crawl and user-fetch identities | **CONFIRMS** + EXTENDS | F16, F18 | Cryptographic verification (RFC 9421); per-identity robots policy; regional egress for user fetch |
| HD-12 Value-tiered served set ⊂ crawled set | **CONFIRMS** | F2, F14, F19; 01_A7 F20 | Admission "gates"; index "grows around" demand; Lite is a cache-only compute tier over the same set |

**What the §3.2 shape lacks (the brief's question):**
1. A **model-serving (GPU inference) plane** shared by the write path (embedding, extraction, classifiers, fleet-scale backfills) and the read path (query embedding, rerank, highlights) (F6, F8, F18).
2. A **serving → crawl-history** edge for Snapshot reads (F15).
3. **Demand aggregation → corpus selection, vertical prioritization and eval seeding**, under ZDR (F13, F14).
4. **Reranker → content store** on the interactive critical path (F3).
5. A candidate **tenant-scoped private corpus** next to the public web (F10). This is a scope decision.

Items 1–4 are additive and do not reopen any HD.

## Open questions

1. **Private or enterprise corpora (§Q candidate).** Exa indexes "proprietary, private, or domain-specific sources alongside the public web" on Enterprise plans (F10). Is a tenant-scoped private index in scope, as C1 or later, or a non-goal? *Hedge:* keep the observation layer and view publication tenant-aware (a tenant id in the identity and the ACL at query time), so it can be added without a redesign.
2. **Model-serving plane (§Q candidate, HD-9 amendment).** §3.2 should show a shared GPU inference plane with write and read isolation, plus "a model change = index migration". Decide whether off-the-shelf models are served self-hosted (Exa-consistent shape) or through external APIs. *Hedge:* a model gateway contract that admits both.
3. **Snapshot depth (§Q candidate).** Snapshot is "contract only" in §3.1. The disclosures show it as a real read path over version history. Should it get full depth (a version index, removal on historical reads, the eval-reproducibility use case)?
4. **The KE remains invisible in E1.** OQ-001 and OQ-002 stay open. *Watch:* any Exa post or talk that mentions claims, entity revisions or a knowledge graph.
5. **Latency conflicts (CF-A4-2).** Instant "sub-150ms" (changelog) vs "sub-200ms" (blog); Lite "~200 ms" (quickstart) vs "about 450 ms" (Learn). The spec should cite neither as a target. A3 or B1 should settle the measurement points.
6. **"Two decades" of snapshots vs crawl history since about 2026-04.** The snapshot population probably includes external archives. This is unknown and joins CF-005.
7. **Reranking post.** The original is unavailable. If it reappears, re-read it and promote F20 from E6.
8. **YouTube talk contents** (Ray Summit exa-d, SuperAI, a16z) are INACCESSIBLE without captions. A manual transcript read could add lens detail but is not needed for shape.

## Spec requirements emitted

1. **REQ-A4-01 (MUST)** The HLD shows a **model-serving plane** used by the write path and the read path, with workload isolation between ingest backfills and interactive inference. *Acceptance:* §3.2 v0.2 has the box and both edges. B2 sizes interactive GPU capacity for query embedding, rerank and highlights per tier (F6, F8).
2. **REQ-A4-02 (MUST)** Highlights are specified as per-request, query-dependent inference with a shared token budget across results, not as precomputed per-document data. *Acceptance:* the Contents/Highlights contract states the budget semantics and the latency budget (F6).
3. **REQ-A4-03 (MUST)** The read path's reranker reads finalist content from the content store, and the store's latency is budgeted inside each tier's SLO. *Acceptance:* the request DAG has a content-hydration edge before the final rerank, with a per-tier budget (F3).
4. **REQ-A4-04 (MUST)** Historical (Snapshot) reads resolve candidates from current retrieval to the newest stored version ≤ T via a version index over observations. Removal policy applies to historical reads, and live-fetch options are rejected. *Acceptance:* a version-index contract plus a test that a removed URL is absent from a snapshot read (F15; INV-4).
5. **REQ-A4-05** — removed (Q-43(c), EU de-scope)
6. **REQ-A4-06 (SHOULD)** Query-demand aggregation is a privacy-safe (ZDR-compatible, aggregate-only) contract feeding crawl priority, corpus admission, vertical prioritization and eval seeding. *Acceptance:* a contract with no raw-query retention and named consumers (F13, F14).
7. **REQ-A4-07 (MUST)** Every freshness claim names one of at least five lanes: crawl→retrievable, vendor feed→indexed, live feed→rendered, request-time fetch, and scheduled-job slack. *Acceptance:* the HD-2 text and B1 contracts list the lanes and their clocks (F22; extends REQ-A7-04).
8. **REQ-A4-08 (MUST)** The evaluation design reports extraction fidelity, in-document groundedness, retrieval groundedness, answer correctness and list completeness (row-F1) separately, and supports point-in-time replay. *Acceptance:* K1 metric catalogue (F13).
9. **REQ-A4-09 (SHOULD)** Every reference-product note ("how Exa appears to do it") cites a dated E1 row from this chronology and labels superseded mechanisms (e.g. link prediction 2023; exa-d vs Skeleton). E6 items (F20, F21) are labelled as such. *Acceptance:* a lint of reference-product notes against the chronology ids (Q-14).
10. **REQ-A4-10 (SHOULD)** Latency targets state the quantile and measurement point (client end-to-end vs server). Exa's published figures are context only. *Acceptance:* the B1 tier table has a "measured at" column (F7).

## Register deltas

**Sources** (new; title · kind · domain · E-class · published · retrieved · URL · status):
- Exa blog, full sweep of 96 sitemap posts (Markdown variants) · post · exa · E1 · 2023-08-08…2026-11-26 · 2026-11-29T20:12:09Z–20:12:45Z · https://exa.ai/blog/<slug>.md · read (the `learn/page/2.md` variant 404; listing only)
- Building Search for the Post-ChatGPT World · post · exa · E1 · 2023-08-08 · 2026-11-29 · https://exa.ai/blog/building-search-for-the-post-chatgpt-world · read
- Announcing Exa · post · exa · E1 · 2024-01-25 · 2026-11-29 · https://exa.ai/blog/announcing-exa · read
- Scaling our highlights server · post · exa · E1 · 2024-02-21 · 2026-11-29 · https://exa.ai/blog/scaling-our-highlights-server · read
- We need superknowledge before superintelligence · post · exa · E1 · 2024-07-12 · 2026-11-29 · https://exa.ai/blog/superknowledge · read
- Exa raises Series A · post · exa · E1 · 2024-07-16 · 2026-11-29 · https://exa.ai/blog/series-a · read
- A Perfect Search Engine · post · exa · E1 · 2025-01-07 · 2026-11-29 · https://exa.ai/blog/perfect-search · read
- State-of-the-art web search API (evals) · post · exa · E1 · 2025-01-24 · 2026-11-29 · https://exa.ai/blog/api-evals · read
- Search that's >20x better than Google (Websets evals) · post · exa · E1 · 2025-02-19 · 2026-11-29 · https://exa.ai/blog/websets-evals · read
- How we're building the next generation of search · post · exa · E1 · 2025-03-11 · 2026-11-29 · https://exa.ai/blog/how-to-build-nextgen-search · read
- Meet the Exacluster · post · exa · E1 · 2025-05-15 · 2026-11-29 · https://exa.ai/blog/meet-the-exacluster · read
- How we do evals at Exa · post · exa/eval · E1 · 2025-05-30 · 2026-11-29 · https://exa.ai/blog/evals-at-exa · read
- The world's fastest search API (Fast) · post · exa · E1 · 2025-07-29 · 2026-11-29 · https://exa.ai/blog/fastest-search-api · read
- Zero Data Retention across Exa Search Products · post · exa · E1 · 2025-08-18 · 2026-11-29 · https://exa.ai/blog/zdr-search-engine · read
- Exa raises $85M Series B · post · exa · E1 · 2025-09-03 · 2026-11-29 · https://exa.ai/blog/announcing-series-b · read
- exa-code · post · exa · E1 · 2025-09-25 · 2026-11-29 · https://exa.ai/blog/exa-code · read
- Introducing Exa 2.1 · post · exa · E1 · 2025-11-24 · 2026-11-29 · https://exa.ai/blog/exa-api-2-1 · read
- Introducing Exa Deep · post · exa · E1 · 2026-03-04 · 2026-11-29 · https://exa.ai/blog/exa-deep · read
- WebCode: Search Evals for Coding Agents · post · exa/eval · E1 · 2026-03-23 · 2026-11-29 · https://exa.ai/blog/webcode · read
- Introducing Deep Max · post · exa · E1 · 2026-04-20 · 2026-11-29 · https://exa.ai/blog/deep-max · read
- Exa Highlights: Quality, Token-Efficient Search · post · exa · E1 · 2026-04-22 · 2026-11-29 · https://exa.ai/blog/highlights-for-agents · read
- Exa and Google Partnership · post · exa · E1 · 2026-04-28 · 2026-11-29 · https://exa.ai/blog/exa-google-cloud · read
- How Search Quality Shapes RL Outcomes · post · exa/eval · E1 · 2026-05-13 · 2026-11-29 · https://exa.ai/blog/rl-search-outcomes · read
- Introducing Exa Agent · post · exa/agents · E1 · 2026-06-16 · 2026-11-29 · https://exa.ai/blog/exa-agent · read
- Exa is now powering search in Firefox · post · exa · E1 · 2026-08-17 · 2026-11-29 · https://exa.ai/blog/exa-firefox · read
- Dynamic Highlights · post · exa · E1 · 2026-08-28 · 2026-11-29 · https://exa.ai/blog/dynamic-highlights · read
- Introducing Exa Agent Ultra · post · exa/agents · E1 · 2026-09-25 · 2026-11-29 · https://exa.ai/blog/exa-agent-ultra · read
- ATLAS: Evaluating Agents on Search-Intensive Tasks · post · exa/eval · E1 · 2026-10-08 · 2026-11-29 · https://exa.ai/blog/atlas-benchmark · read
- Does the AI world really need another search benchmark? · post · exa/eval · E1 · 2026-10-08 · 2026-11-29 · https://exa.ai/blog/another-search-benchmark · read
- Exa Crosses $100M in Annualized Revenue · post · exa · E1 · 2026-10-13 · 2026-11-29 · https://exa.ai/blog/100m-run-rate · read
- Exa Ranks #1 on the Artificial Analysis Search Index · post · exa · E1 · 2026-10-19 · 2026-11-29 · https://exa.ai/blog/artificial-analysis-exa-3-best-search-api · read
- Learn explainers (what-is-web-indexing 2026-10-06; what-is-deep-search 2026-10-06; how-to-build-a-web-data-pipeline, agentic-workflow-patterns, what-is-enterprise-search, structured-outputs-search-api 2026-11-24) · post · exa · E1 (non-technical explainer) · as listed · 2026-11-29 · https://exa.ai/blog/<slug> · read
- Exa docs changelog · doc · exa · E2 · entries 2024-12-11…2026-11-13 · 2026-11-29T20:15:20Z · https://exa.ai/docs/changelog.md · read
- Exa docs index (llms.txt) · doc · exa · E2 · — · 2026-11-29T20:15:14Z · https://exa.ai/docs/llms.txt · read
- Data Index overview; Code & Docs; Companies & People · doc · exa · E2 · — · 2026-11-29T20:15:20Z · https://exa.ai/docs/search/data/{overview,code,companies-people}.md · read
- Security Overview · doc · exa · E2 · — · 2026-11-29T20:15:21Z · https://exa.ai/docs/admin/security/overview.md · read
- Contents API reference · doc · exa · E2 · — · 2026-11-29T20:19:10Z · https://exa.ai/docs/reference/get-contents.md · read
- Search quickstart (type table) · doc · exa · E2 · — · 2026-11-29T20:19:10Z · https://exa.ai/docs/search/quickstart.md · read
- Deep Search guide · doc · exa · E2 · — · 2026-11-29T20:19:11Z · https://exa.ai/docs/search/deep-search.md · read
- Agent Ultra; Agent quickstart · doc · exa · E2 · — · 2026-11-29T20:19:11Z · https://exa.ai/docs/agent/{agent-ultra,quickstart}.md · read
- ExaSearchBot-Images crawler policy · doc · exa · E2 · updated 2026-11-13 · 2026-11-29T20:19:10Z · https://images.crawler.exa.ai/ · read
- (update S-026) ExaUser policy · doc · exa · E2 · **updated 2026-11-02** · 2026-11-29T20:19:10Z · https://exauser.crawler.exa.ai/ · read
- Beating Google at Search with Neural PageRank (Latent Space podcast page and transcript) · talk · exa · E1 · 2025-01-10 · 2026-11-29T20:15:55Z · https://www.latent.space/p/exa · read
- How Exa built a Web Research Multi-Agent System with LangGraph and LangSmith · post · exa/agents · E1/E6 (partner-written) · 2025-06-30 · 2026-11-29T20:15:55Z · https://www.langchain.com/blog/exa · read
- Exa Research index page · doc · exa · E1 · — · 2026-11-29T20:15:56Z · https://exa.ai/research · read
- Relevance isn't enough: what it takes to rerank the web (original) · post · exa · E1 · 2026-10-22 · 2026-11-29T20:15:56Z · https://exa.ai/blog/sota-reranking · INACCESSIBLE (redirects to /research)
- Same, secondary: Plushcap summary; WN syndication header · post · exa · E6 · 2026-10-23 · 2026-11-29T20:15:59Z · https://www.plushcap.com/content/exa/blog/exa-relevance-isnt-enough-what-it-takes-to-rerank-the-web ; https://article.wn.com/view/2026/10/23/Relevance_isn_t_enough_what_it_takes_to_rerank_the_web_Exa_L/ · read
- (update S-029) Ray Summit 2026 exa-d talk · talk · exa · E1 · published 2026-09-17 · 2026-11-29T20:17:58Z · https://www.youtube.com/watch?v=fbbNmhWBS3Q · title and description read; captions INACCESSIBLE (0-byte response)
- SuperAI 2026 talk (published 2026-06-17); a16z Deep Dives (2026-06-04); "Building AI Search Engine for the GPT-5 Era" (2025-05-10) · talk · exa · E1/E6 · as listed · 2026-11-29T20:17:55Z–20:17:57Z · https://www.youtube.com/watch?v={nxAyBRGqMfY,k6OkMkDdbUY,GG77NdMC3kk} · metadata only; content INACCESSIBLE
- AI Engineer World's Fair 2024 "How Exa serves billion-scale vector search" · talk · exa · E1 · 2024-06-27 (listing) · — · — · not located (LEAD)
- exa-labs GitHub org inventory (108 repos; fork comparisons) · repo · exa/infra · E1/E6 · — · 2026-11-29T20:16:41Z–20:17:10Z · https://api.github.com/orgs/exa-labs/repos · read
- exa-labs/benchmarks @ a6a9590b1634fd4bf6f6ea7fd80b0084489c8e2b · repo · eval · E1 · commit 2026-11-02 · 2026-11-29 · https://github.com/exa-labs/benchmarks · read (README, harness/searchers/exa.py)
- exa-labs/search-latency-bench @ 54c8dfd06f2f91ec38c79198a8acb819ae17c3e4 · repo · eval · E1 · commit 2026-02-05 · 2026-11-29 · https://github.com/exa-labs/search-latency-bench · read (README)
- exa-labs/openapi-spec @ ebdf275f7272274a8d8592d62c80f7dd0196e6aa · repo · exa · E2 · commit 2026-11-02 · 2026-11-29 · https://github.com/exa-labs/openapi-spec · commit pinned; contents not read (A3)
- (re-read) S-003 Skeleton transcript · talk · exa · E1 · event 2026-11-05 · 2026-11-29T20:18:27Z · as S-003 · read; adds KEDA, DLQ, atto-batches, Polars, Dynamo-as-index, Valkey idempotency, S3 Express, 4,000 GPUs
- (re-read) S-004, S-005, S-007…S-014, S-016…S-025, S-031…S-033 · re-fetched 2026-11-29T20:12–20:19Z · read
- Prior private research corpus (not redistributed), read as LEAD · dataset · prior-corpus · LEAD · 2026-11 · 2026-11-29 · prior private research corpus (not redistributed) · read

**Claims** (load-bearing; provisional local ids):
- A4-CL-1 · Exa's stated backbone is crawl → neural preprocessing (embeddings) → own vector/lexical serving, with a hard URL-selection problem · E1 · whole system · 2025-03-11 · VERIFIED · how-to-build-nextgen-search, latent.space
- A4-CL-2 · Retrieval is hybrid (lexical and dense) with fusion and a reranker that reads ~50 finalists' content from the content cache to pick 10 · E1 · serving · 2025-05…2026-11 · VERIFIED · bm25-optimization, composing-a-search-engine, Skeleton
- A4-CL-3 · Highlights are a per-request, uncached model under 100 ms and the substrate of /answer, Deep and Websets; Dynamic Highlights use one forward pass across results · E1 · serving/model · 2026-04-22; 2026-08-28 · VERIFIED · highlights-for-agents, dynamic-highlights
- A4-CL-4 · Exa runs its own GPU fleets for embedding at ingest (dual-write backfill on up to 4,000 GPUs) and for serving inference, rerankers and highlights (incl. EU) · E1 · model plane · 2025-01…2026-11 · VERIFIED · latent.space, Skeleton, eu-data-residency
- A4-CL-5 · Snapshot discovers candidates, then keeps pages with a stored version ≤ T; >400B snapshots over two decades · E1/E2 · serving/history · 2026-09-17 · VERIFIED · exa-snapshot, docs/search/snapshot
- A4-CL-6 · The EU region replicates the main web index in real time plus vector DBs, inference, rerankers and highlights; Contents fetched via EU endpoints; region-locked keys; no fallback · E1 · topology · 2026-11-13 · VERIFIED · eu-data-residency
- A4-CL-7 · Exa handles about 2B requests per month (≈770 req/s average, E5) from 200k+ teams · E1 · load · 2026-10-13 · VERIFIED · 100m-run-rate
- A4-CL-8 · The index "grows around what our customers search for"; eval tasks are seeded from aggregate, anonymized demand · E1 · corpus/eval · 2026-10 · VERIFIED · exa-3, atlas-benchmark
- A4-CL-9 · Exa indexes select private and enterprise sources alongside the public web · E2/E1 · ingestion · rolling; 2026-11-24 · VERIFIED · docs/search/data/overview, what-is-enterprise-search
- A4-CL-10 · Canon executes each request as a typed DAG (~250 ms budget; 20+ node types) with racing, cancellation, memoization, retry and tracing · E1 · serving · 2026-04-17 · VERIFIED · composing-a-search-engine
- A4-CL-11 · No first-party (E1) disclosure of the Knowledge Engine exists in the blog, changelog or talks as of 2026-11-29 · E1 (absence in a source set) · KE · 2026-11-29 · VERIFIED (scoped) · full sweep
- A4-CL-12 · The publication pipeline (OCR) feeds a dedicated publication index and adds ~30M authors to the shared people index · E1 · verticals · 2026-07-23 · VERIFIED · publications-search
- A4-CL-13 · Monitors run at ≥1 h intervals and may be delayed up to 30 min; each run deduplicates against a per-monitor seen-set · E1/E2 · agentic · 2026-03-30; 2026-10-29; 2026-11-24 · VERIFIED · changelog, monitors-v2, how-to-build-a-web-data-pipeline
- (update) CL-012 freshness: add "news searchable within minutes", "podcasts soon after air", "people 50M+ updates/week" as separately clocked lanes (F22)

**Glossary** (terms and internal names):
- *Canon*: Exa's search-pipeline orchestrator (typed request DAG) · alias: request DAG runtime (ours, HD-5)
- *Cosmos / Orion / Andromeda / Nebula*: as in 01_A7 (crawl history; value-tiered serving indexes; content cache)
- *exa-d*: typed derived-column framework on Lance and Ray Data (2026-01) · *Skeleton*: streaming and backfill engine (2026-11) · *atto-batch*: Skeleton's sub-fragment work unit
- *Exacluster* (also "Hephaestus"): Exa's 144×H200 training and batch cluster
- *Highlights / Dynamic Highlights*: per-request query-dependent excerpt selection (per document / across documents)
- *Open eval*: a query-list eval over any index, graded by an LLM (Exa usage) · *Groundedness (discriminative)* vs *Correctness (generative)*: WebCode metric pair · *Row-F1*: completeness metric for list tasks (ATLAS, WideSearch)
- *Scout*: Exa's neutral benchmark agent harness · *Lite*: cache-only search tier (same search as Fast)
- *ExaSearchBot / ExaUser / ExaSearchBot-Images*: crawler identities (Web Bot Auth, RFC 9421)
- *Data Index*: Exa's term for its vertical source catalogue · *Exa Connect*: runtime federation of partner data sources into Agent runs

**Contracts:**
- CT-candidate: *model gateway* (producers: model-serving plane; consumers: processing derived columns, query encoder, reranker, highlights, agentic LLM calls). Key semantics: a model version is part of derived-artifact identity, and a version switch requires a column migration.
- CT-candidate: *version index* (producer: observation layer; consumers: Snapshot search and contents). Key semantics: (url, observed_at) → payload ref; removal-filtered.
- CT-candidate: *demand aggregate feed* (producer: gateway/serving, aggregate only; consumers: crawl scheduler, corpus admission, vertical planning, eval seeding). Key semantics: no raw query retention (ZDR).

**Invariants:**
- INV-4 refined: removal applies to historical (Snapshot) reads, and acquisition-side removal is re-fetch-driven (F15, F16).
- INV-7 refined: the five named freshness lanes (F22).
- Proposed INV-8 *Region confinement*: a region-pinned tenant's request content, results and fetched pages never leave its region; unavailable features are refused, not failed over (F18).

**Conflicts:**
- CF-003 (update): exa-d was presented as current at Ray Summit (event Aug 2026; video description published 2026-09-17). The Nov 2026 talk describes it as superseded. Resolution stays "date every mechanism".
- CF-A4-1 (new): Exa "refresh them every minute" (2025-10, tens of billions of pages) vs crawl→retrievable p50 ≈3 min (2026-11). Different clocks or denominators; not reconcilable from the sources. Keep separate (INV-7).
- CF-A4-2 (new): Instant "sub-150ms" (changelog 2026-02-05) vs "sub-200ms" (blog 2026-02-12); Lite "~200 ms" (quickstart) vs "about 450 ms" (Learn 2026-11-24). Measurement points are unstated.
- CF-A4-3 (new): Snapshot ">400B snapshots spanning 2 decades" vs Cosmos crawl history since about 2026-04 (~700B rows). Populations or sources differ (join to CF-005).
- CF-A4-4 (new, minor): ExaUser policy "Last Updated" is 2026-11-02 vs S-026's recorded 2026-11-13.

**Open questions:**
- OQ-candidate: is a tenant-scoped private corpus in scope? (q_candidate 1)
- OQ-candidate: does Snapshot get full depth? (q_candidate 3)
- OQ-candidate: what are the measurement points behind Exa's published tier latencies? (A3/B1)
- OQ-001 and OQ-002: unchanged (no E1 evidence); keep A4's watch.

**Risks:**
- RK-candidate: *Model-fidelity gap.* Exa attributes quality to trained embeddings and rerankers (F8). Under HD-9 (off-the-shelf only), the clone's "neural search" quality may not track Exa's. Mitigation: design the eval plane (REQ-A4-08) to measure the gap, and keep models pluggable.
- RK-candidate: *Lens staleness.* Exa's mechanisms churn (exa-d → Skeleton; Fast/Instant → Lite; /research and /context retired), so reference-product notes go stale. Mitigation: REQ-A4-09 (dated citations) and the Q-20 delta round.

**Design inputs:**
- DI-candidate: §3.2 v0.2 adds a model-serving plane, a serving→crawl-history edge, a demand-aggregation loop and a reranker→content-store edge (HD table).
- DI-candidate: B2 capacity adds interactive GPU inference (query embedding, rerank, highlights) per tier, and burst backfill GPU capacity (Exa reference: up to 4,000 GPUs for a whole-index re-embed).
- DI-candidate: §3.5 QPS row gains the E1 evidence of ≈770 req/s average (2B/month, Oct 2026).
