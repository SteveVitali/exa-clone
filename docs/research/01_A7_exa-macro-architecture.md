# 01_A7 — Exa macro-architecture: web index vs. Knowledge Engine, verticals, data platform, hot vs. cold

**Stream:** A
**Ledger rows covered:** A7
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker)
**Depends on notes:** none in this program. A prior private research corpus (not redistributed) was read as **LEAD** only. Every claim relied on below was re-fetched.
**Confidence overall:** medium. Shared acquisition, a separately named knowledge team and query engine, and the delivery patterns for the verticals are all disclosed. Whether the knowledge stack shares the web index's data platform is **not** disclosed, and HD-1 hinges on exactly that.

> Dates: blogs use `datePublished`; roles use Ashby `publishedAt` (possibly a re-publication); the talk uses its event date. Retrievals were on 2026-11-29 UTC.

## Verdict

**1. Separation: partly separate, not "one corpus".** Confidence: **high** for a shared crawl and for a separate team and query engine; **low** on any data-platform sharing. The Knowledge Engine (KE) is a named, greenfield system of the "Knowledge Platform team". It has its own construction pipelines and its own query engine (graph, vector, full-text, time-series, geo), distinct from web-index serving (F1, F3). It consumes "a 100k docs/s web crawl" plus vendor feeds, so acquisition is shared (F2). Platform sharing is undisclosed and the signals conflict (F4). No source derives either system from the other. Its purpose is precise entity and fact answers; no product is named and its production status is unclear (F5). The prior "separate stacks" stance was inference (F6).

**2. Verticals: documents in one search surface, backed by separate stores and indexes that predate the KE.** Confidence: **high** for delivery, **medium** for backing. Exa renders "public and licensed records" as structured pages that "live in the same index as the open web" under `exa.ai/library/…` (F7). Flights are "built on request from our own flight graph", with changes arriving in under a minute (F8). Places listings are generated per area and cannot be fetched again reliably (F9). Publications use "a dedicated publication index" fused with "its web index", and a "people index" exists (F10). People and company search have their own pipelines and typed `entities` (F11). Podcasts include partner data (F12). Websets and Monitors are workflows over search, and Connect is federation (F13). Nothing says the KE produces any vertical.

**3. Data platform: streaming by default into versioned columnar tables; batch is the backfill mode of the same engine.** Confidence: **high** for the web-index path, **unknown** for the KE. The sequence was exa-d, then Spark Structured Streaming, then Skeleton (F14, F15). Queues carry metadata, and Lance tables hold state. Appends continue during backfills, and crawl-to-retrievable p50 is about 3 minutes (F15, F18). The state-store and exa-d-timeline conflicts are preserved (F16, F17). No separate fresh index is described (F19).

**4. Hot vs. cold: value-tiered serving indexes, a content store on object storage, and a crawl history.** Confidence: **medium**. Orion and Andromeda are "mutually exclusive indices" with different value and serving stacks. Nebula is a Lance content cache read from S3, and Cosmos holds about 700B crawl rows (F20). Serving structures are compressed and in memory (F21). About 100B served pages sit against 2T tracked URLs, 700B crawls, 400B snapshots and 35 PB of Lance data; these are distinct populations. All search types share one index (F22).

## Findings

### Sub-question 1: separation of the web index and the Knowledge Engine

### F1 — The KE is a separately named, greenfield team and system with two halves

**Claim:** "The Knowledge Platform team builds Exa's knowledge engine". Its work has "two halves: construction pipelines that decide what to trust, and retrieval engines that decide how best to search it", and it is "greenfield work". The web index has its own named "index teams".
**Status:** VERIFIED (role text; LEAD D32, D40, C48–C51)
**Evidence class:** E3 (role text); E1 (team naming in the talk)
**Evidence:** Read via the official board JSON at `api.ashbyhq.com/posting-api/job-board/exa`; direct `jobs.ashbyhq.com/exa/<id>` pages return a JS shell.
- KE–Data Infrastructure: `1f90ebb9…` (SF, 2026-06-14) and `aafbd05e…` (Zurich, 2026-11-09).
- KE–Query: `d785f622…` (SF, 2026-10-22) and `352ee095…` (Zurich, 2026-10-29).
- `exa.ai/careers` lists both.
- The talk bio calls Jan van der Vegt "tech lead for two of the index teams".
**Retrieved:** 2026-11-29T19:34:26Z (Ashby, careers); 2026-11-29T19:32:18Z (talk)
**Implication for the spec:** A knowledge plane with its own construction and query subsystems is a faithful reading of Exa's organisation.
**Outline delta:** EXTENDS §3.2 (the KNOWLEDGE ENGINE box). The separation is shown for the organisation and for serving, not for the corpus.

### F2 — The KE consumes the shared web crawl plus vendor and off-web sources

**Claim:** The KE's construction input is Exa's live crawl plus vendor deliveries and APIs, so acquisition is shared.
**Status:** VERIFIED (LEAD D39, C48)
**Evidence class:** E3; E2 (crawler pages)
**Evidence:** The KE–DI posting says "turning everything from a 100k docs/s web crawl to vendor datasets into a graph" and "Continuously synthesize the live web crawl, vendor deliveries and APIs, and other off-the-web sources into one typed graph". The Data Partnerships posting (`faf3340f…`, 2025-11-05) hands licensed data "to the data engineering team for ingestion, schema mapping, QA, and ongoing freshness/quality SLAs". `crawler.exa.ai` and `exauser.crawler.exa.ai` publish only ExaSearchBot (background), ExaUser (user-triggered) and image variants. A separate knowledge crawler is **unknown**, not absent.
**Retrieved:** 2026-11-29T19:34:26Z; 2026-11-29T19:39:49Z
**Implication for the spec:** Knowledge construction must accept vendor deliveries as first-class observations, including corrections, late records and replayable cursors, next to crawl observations.
**Outline delta:** CONFIRMS HD-1 (shared acquisition, common to both options) and HD-11.

### F3 — The KE query side is a separate multi-backend engine with its own consistency contract

**Claim:** The KE query engine searches "hundreds of billions of claims across … a distributed graph database to vector, full-text, time-series and geospatial indexes". It takes bulk snapshot builds and live ingest, and it owns "consistent snapshot promotion, ordered application of live updates and stable pagination across versions".
**Status:** VERIFIED (LEAD C51)
**Evidence class:** E3
**Evidence:** The KE–Query postings mention "cost-based planning from cardinality estimates", "thousands of queries per second" and "Make new knowledge queryable seconds after it's synthesized". The public Search API has no pagination cursor (`docs/reference/search.md`).
**Retrieved:** 2026-11-29T19:34:26Z; 2026-11-29T19:35:18Z
**Implication for the spec:** Knowledge serving is its own engine with its own publication contract. It is not a set of filters over the web index.
**Outline delta:** EXTENDS HD-1. The separate knowledge query engine holds under either HD-1 option.

### F4 — Data-platform sharing between the KE and the web index is undisclosed, and the evidence conflicts

**Claim:** The index lead describes company-wide consolidation on Lance, with Skeleton feeding all indices. The KE posting requires Spark over a lakehouse format. No source states the KE's platform.
**Status:** UNVERIFIED (open conflict; LEAD D38, D64, D68; an open question of the prior corpus)
**Evidence class:** E1 vs. E3
**Evidence:**
- Skeleton transcript (≈23:44): "At Exa, we've really consolidated everything related to storing data and processing data around Lance".
- Skeleton transcript (≈21:39): "few-minute latency ingestion into all our different indices".
- Skeleton transcript (≈04:11): Exa moved *off* Spark/Databricks.
- KE–DI posting: "Spark over a lakehouse format (Delta Lake, Iceberg, Hudi)" and "read and tune Spark query plans", with "Lance or other columnar/vector-native formats" listed only as a bonus.
**Retrieved:** 2026-11-29T19:32:18Z; 2026-11-29T19:34:26Z
**Implication for the spec:** Exa's evidence cannot settle HD-1's choice between one corpus and crawler-only sharing. Requirements must settle it (Q-5).
**Outline delta:** CORRECTS the HD-1 rationale: it must not imply that Exa shares a platform.

### F5 — The KE targets precise factual and entity answers; whether it is in production is unclear

**Claim:** The postings say "give agents answers to any factual question" and name canonical "people, companies, places and publications". They use present tense ("We continuously synthesize … hundreds of billions of evidence-backed claims") alongside "greenfield". No product is named.
**Status:** PARTIALLY VERIFIED (purpose verified; production state unknown)
**Evidence class:** E3; E6 (indexed copies)
**Evidence:**
- KE examples: "knows every company and person in the world, with one evidence-backed record each".
- The older "Software Engineer, Knowledge Systems" role: builtin 9731243 now carries the KE text. Other copies returned 403 (startup.jobs, tealhq, theladders) or 410 (choppingblock), so they are **INACCESSIBLE** and not relied on.
- The "Software Engineer, Distributed Data Systems" posting (builtin 8034416, "removed … Oct 22, 2026") asked for a "lakehouse for 100+ PB of web crawl data" and "streaming pipelines … for real-time indexing".
**Retrieved:** 2026-11-29T19:34:26Z; builtin pages in the 19:37:23Z–19:39:49Z window
**Implication for the spec:** The knowledge plane's surface is entity- and fact-shaped. Exa's claim count is an E3 target, not telemetry.
**Outline delta:** CONFIRMS §3.5's "hundreds of billions of claims (E3)" note.

### F6 — The prior corpus's "separate stacks" stance was inference

**Claim:** The prior reference design uses Skeleton lessons "without declaring the two systems identical". The corpus's ledger classes the separation as *inference* (D64) and the relationship as *unknown* (D68).
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:** prior private research corpus (not redistributed): the prior reference design and its claim ledger, read locally.
**Retrieved:** local read, 2026-11-29
**Implication for the spec:** Do not import "Exa separates the stacks" as a fact.
**Outline delta:** CORRECTS the imported prior-design stance.

### Sub-question 2: verticals

### F7 — Verticals are materialized as structured pages in the shared search surface (the Library)

**Claim:** Exa "uses public and licensed records to create structured pages for commonly requested information … All available from a standard search call". Its 30 collections cross-link, and each collection page says its records "live in the same index as the open web".
**Status:** VERIFIED (LEAD C31)
**Evidence class:** E2 (official product pages)
**Evidence:**
- `exa.ai/library`: "a person page lists their employers and a company page lists its filings".
- `/library/person`: 300M+ profiles; "add includeDomains: ["exa.ai/library/person"]" to keep results to people pages.
- `/library/organization`: "Each company has one page"; 30M+ pages; sources include "SEC EDGAR … Companies House … Wikidata".
- `/library/publication` (about 500M) and `/library/podcast` use the same "same index" wording.
**Retrieved:** 2026-11-29T19:36:12Z; 2026-11-29T19:40:02Z–19:40:11Z
**Implication for the spec:** The contract is one search surface. Entity records appear as addressable documents (a URL, text and an `entities` payload) that can be filtered by domain path.
**Outline delta:** CONFIRMS §2.3 ("verticals are views"). EXTENDS it: the view is document-shaped and served through `/search` and `/contents`.

### F8 — Flights are rendered on request from a separate flight graph, with canonical URLs and sub-minute freshness

**Claim:** "Each flight response is a structured page Exa builds on request from our own flight graph. A fixed template renders each page", with no LLM. Each airport, flight or route "has one URL, which always serves the most current information". "Live flight changes reach Exa in under a minute." Itineraries are calculated on request.
**Status:** VERIFIED
**Evidence class:** E1 (post dated 2026-11-23)
**Evidence:** `exa.ai/blog/flights`: about 37M flights over a rolling 12 months and 4M daily live statuses, returned "at the top of the normal web results". `/library/flights`: URLs such as `exa.ai/library/flights/flight/UA599`; "Fetch that URL again with /contents".
**Retrieved:** 2026-11-29T19:32:52Z; 2026-11-29T19:40:02Z
**Implication for the spec:** Some views are rendered at read time from a live structured store. Their freshness equals that store's lag, and nothing is re-indexed.
**Outline delta:** EXTENDS HD-1 (a render-on-request view) and HD-2 (a live-feed freshness lane).

### F9 — Places listings are generated per query area from a geo-capable store

**Claim:** "Today we're adding 211 million places to Exa's index" (2026-10-05). A place query "returns one listing page for the search area, with up to ten matching places", and that page cannot be fetched again reliably.
**Status:** VERIFIED (LEAD C28–C30)
**Evidence class:** E1, E2
**Evidence:**
- `exa.ai/blog/places-search`: "Exa understands the geolocation in your query".
- `/library/place`: "When the query is about a place, Exa adds a Places listing"; "Not reliably" (on re-fetching); "200M+".
- `docs/search/data/sports-weather-places.md`: weather returns "one page per day".
**Retrieved:** 2026-11-29T19:32:52Z; 2026-11-29T19:36:12Z; 2026-11-29T19:35:18Z
**Implication for the spec:** Intent and geo routing feed a geospatial backend, and an ephemeral listing document is fused into the results. This is a different mode from F8's canonical pages.
**Outline delta:** EXTENDS HD-1 (an ephemeral view type) and HD-3 (geo candidates).

### F10 — Some verticals have physically separate indexes, fused at query time

**Claim:** For publications, Exa "built a dedicated index of roughly 350 million publications and added around 30 million authors to our people index". "At query time, Exa searches both its web index and the dedicated publication index, then combines and reranks the results."
**Status:** VERIFIED. This conflicts at the abstraction level with F7's "same index" wording; both are kept.
**Evidence class:** E1
**Evidence:**
- `exa.ai/blog/publications-search` (2026-07-23): uses "OCR and document-parsing models".
- `exa.ai/blog/composing-a-search-engine` (2026-04-17): "retrieval, and ranking across multiple indexes concurrently". Its demo races `web_index`, `inverted_index` and `news_index`, and asks: "Queries hit a knowledge graph, product index or both? Add a classifier."
**Retrieved:** 2026-11-29T19:32:52Z
**Implication for the spec:** "Same index" is a statement about the contract. The read path must run retrieval in parallel over separate indexes and rerank the results jointly.
**Outline delta:** CONFIRMS HD-3 and HD-5. EXTENDS HD-1: a view can be a separate physical index.

### F11 — People and company search have their own pipelines, retrievers and typed entity payloads

**Claim:** People search "indexed 1B+ people using hybrid retrieval", and its "ingestion pipeline is built for 50M+ updates per week" (2025-12-17). Company search has "an ingestion pipeline optimized for entity matching" (2026-01-22). Results carry `entities` with a "Stable company entity identifier" and an "Entity schema version".
**Status:** VERIFIED
**Evidence class:** E1, E2
**Evidence:**
- `blog/people-search-benchmark`; `blog/company-search-benchmarks`.
- `blog/announcing-series-c` (2026-05-20): "we built comprehensive indexes over these verticals".
- `docs/reference/search.md`: `category` values include company, people, publication, news, personal site and financial report. `entities` are "Returned for supported entity-backed categories".
- The Websets imports doc: a URL "resolved to 'PERSOL Vietnam Japan Desk' in the entity data".
- Counts conflict: 1B+ vs. 300M+ people, and 70M+ (Websets V2) vs. 30M+ companies.
**Retrieved:** 2026-11-29T19:32:51Z; 2026-11-29T19:35:18Z
**Implication for the spec:** Entity resolution and stable entity IDs already exist in the product, and they predate the greenfield KE postings.
**Outline delta:** EXTENDS HD-6 (a stable entity id and schema version in the public contract).

### F12 — Podcasts are indexed with partner-contributed data and continuous updates

**Claim:** Exa added "3.2 million episodes from 119,000 shows, with full transcripts". "We update it constantly", and "Our data partner Particle contributes to the Exa Podcasts index."
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `exa.ai/blog/podcast-search` (2026-10-29). The changelog says episodes are "added soon after they air".
**Retrieved:** 2026-11-29T19:32:52Z; 2026-11-29T19:35:18Z
**Implication for the spec:** Partner feeds are an ingestion class next to the crawl, with their own provenance and clock.
**Outline delta:** EXTENDS HD-1.

### F13 — Websets and Monitors are workflows over search; Connect federates partner data

**Claim:** Monitors run "A fast search across the full Exa index, which is always fresh, with a time window matched to the monitor's cadence", followed by judge and compose stages. Websets search, verify and enrich over "live web data and Exa's database of 1B+ people, 70M+ companies, 1.2B+ products, and 500M+ research papers". Connect queries a partner's database at agent runtime.
**Status:** VERIFIED (LEAD C37, C38)
**Evidence class:** E1, E2
**Evidence:**
- `blog/monitors-v2` (2026-10-29): "covers our entire index, including 211M businesses, 3.2M podcast episodes, 1.27B product listings and 130B+ web pages".
- `blog/websets-v2` (2026-11-17).
- `docs/websets/quickstart.md`: entity types are company, person, article, research_paper and custom.
- The PM posting (`fd65f37b…`) groups "Exa Agent, Monitors, Websets" as Agentic Search.
- `docs/agent/connect/overview.md`.
**Retrieved:** 2026-11-29T19:32:51Z; 2026-11-29T19:35:18Z; 2026-11-29T19:41:29Z
**Implication for the spec:** The agentic plane consumes serving and owns no index. Federation is a fourth access pattern, after crawled, ingested and live-rendered data.
**Outline delta:** CONFIRMS HD-7. EXTENDS HD-1 (federated data sits outside the corpus).

### Sub-question 3: data-platform style and freshness

### F14 — exa-d (January 2026): a typed derived-column DAG over Lance on S3, executed on Ray Data

**Claim:** exa-d represents the index as "typed columns with declared dependencies". It patches columns per fragment and plans work by diffing the ideal state against the actual state. "Backfills and incremental updates follow the same codepath". The post adds: "We are in the process of building new iterations of this framework."
**Status:** VERIFIED (LEAD D01–D11)
**Evidence class:** E1
**Evidence:** `exa.ai/blog/exa-d` (2026-01-13; Yuan, Sridhar) says "Data lives in Lance on S3" and that a manifest commit is atomic, with rebase on conflict. Derived fields include "structured extractions".
**Retrieved:** 2026-11-29T19:32:52Z
**Implication for the spec:** This is a reference mechanism for typed derived columns. Under Q-5 it is an alternative to compare against, not a default.
**Outline delta:** CONFIRMS HD-2 (typed derived columns).

### F15 — Skeleton (November 2026): one engine for streaming ingestion and backfills; queues carry metadata, tables hold state

**Claim:** Skeleton compiles Python graphs into Kubernetes deployments, SQS queues and S3 buffers. Lance files on S3 carry the data while SQS carries pointers and row masks, and a key-value store replaces joins. Its sources include a live S3 drop from the crawler and static tables. Its sinks are Lance tables plus "very low latency ingestion that is more API based". A shared committer writes the tables, and appends continue during backfills.
**Status:** VERIFIED (LEAD D12–D19, D22–D30, D71–D73)
**Evidence class:** E1 (first-person talk; event 2026-11-05, confirmed by the Reverie announcement of 2026-08-11)
**Evidence:** Transcript at `lancedb.com/reverie/managing-an-index-of-100s-of-billions-of-pages-with-exa-skeleton`:
- ≈02:07–04:11: ExaD ("Ray and Lance") gave way to "Spark with structured streaming" (about 1B pages/day; "didn't scale linearly"). Skeleton targets "10 billion pages a day".
- ≈10:31: the engine is both a batch framework and "a constantly streaming engine", fed by an S3 location into which the crawler keeps dropping files (paraphrased).
- ≈12:46: the same tables back the database that serves customers (paraphrased).
- ≈14:58: "20 to 50 million rows a second"; S3 routing costs about 20 seconds of latency.
- ≈21:39: appends continue during backfills, with "few-minute latency ingestion" into every index; an embedding change is dual-written, backfilled, then switched in production (paraphrased).
- Delivery is at-least-once, with no data loss "since July".
**Retrieved:** 2026-11-29T19:32:18Z; 2026-11-29T19:37:23Z (announcement)
**Implication for the spec:** In Exa's design, streaming is the default ingestion mode and batch is the backfill mode of the same engine. Versioned tables, not a log, are the durable truth.
**Outline delta:** CORRECTS HD-2's "batch-first" as a description of Exa. Exa's design is neither batch-first nor Kappa.

### F16 — The two Skeleton sources disagree on the state store

**Claim:** The abstract names "ScyllaDB". The transcript names DynamoDB ("at the moment, DynamoDB based") for global state and Valkey for in-flight coordination and idempotency.
**Status:** CONTRADICTED (source vs. source; LEAD D20, D21, C07 preserved)
**Evidence class:** E1 vs. E1 (same work, so not independent)
**Evidence:** Same page: the abstract ("Lance, queues, S3, ScyllaDB, and Kubernetes") vs. the transcript at ≈12:46 and ≈17:05.
**Retrieved:** 2026-11-29T19:32:18Z
**Implication for the spec:** Specify the role: a low-latency key-value store for crawl state, Simhashes and domain features. Do not name the technology.
**Outline delta:** none (left to X3).

### F17 — exa-d was presented in August 2026, then described as superseded in November 2026

**Claim:** At Ray Summit 2026 (24–26 August), Exa presented exa-d "across hundreds of billions of web pages". The November talk says exa-d gave way to Spark and then Skeleton. Whether they coexist or one replaced the other is unresolved.
**Status:** PARTIALLY VERIFIED
**Evidence class:** E1 vs. E1
**Evidence:** `lancedb.com/blog/newsletter-september-2026` lists "How Exa Indexes the Entire Web: Ray Data and Lance at Billion-Document Scale". For YouTube `fbbNmhWBS3Q` only the title was retrievable; the content is **INACCESSIBLE**.
**Retrieved:** 2026-11-29T19:40:51Z; YouTube in the 19:40:51Z–19:41:29Z window
**Implication for the spec:** Never present one platform as Exa's only runtime.
**Outline delta:** none.

### F18 — Freshness rests on several mechanisms, each with its own clock

**Claim:** The disclosed freshness figures are:
- crawl to retrievable at a p50 of about 3 minutes ("less than five minutes");
- news "searchable within minutes of publication";
- flight changes in under a minute;
- the 2025 statement "refresh them every minute" (denominator and quantile not given).

Simhash decides whether a page is re-embedded. For `maxAgeHours`, `0` means "fetched within the last 60 seconds", a positive value sets a cache age with fallback to the cached copy, and `-1` means cache only. Lite "serves content directly from Exa's regularly refreshed search index, without fetching pages at query time".
**Status:** VERIFIED (LEAD D24, D30, C54)
**Evidence class:** E1, E2
**Evidence:** Skeleton ≈02:07 and ≈17:05; `docs/search/data/news.md`; `blog/flights`; `blog/exa-api-2-0` (2025-10-10); `docs/reference/search.md`; `docs/contents/quickstart.md`.
**Retrieved:** 2026-11-29T19:32:18Z–19:35:18Z
**Implication for the spec:** Every freshness claim must name its clock: crawl→retrievable, publication→searchable, feed→rendered, or request-time fetch.
**Outline delta:** CONFIRMS INV-7. EXTENDS HD-2 (more than one freshness lane).

### F19 — No separate fresh or real-time index tier is disclosed

**Claim:** No source describes a fresh delta index merged with a base index. Skeleton streams appends "into all our different indices" and has an API-based low-latency sink whose target is not named.
**Status:** UNVERIFIED (unknown, not "absent")
**Evidence class:** E5 over E1
**Evidence:** The F15 and F10 sources; Canon's `news_index` node is illustrative only.
**Retrieved:** 2026-11-29T19:32:18Z; 2026-11-29T19:32:52Z
**Implication for the spec:** A base-plus-delta index is our own design choice and must be justified from requirements.
**Outline delta:** EXTENDS HD-2 (the "fresh lane" is a proposal, not an observation of Exa).

### Sub-question 4: hot vs. cold

### F20 — Named tiers: value-partitioned serving indexes, a content cache read from object storage, and a crawl-history table

**Claim:** The talk names four stores:
- "Cosmos is our crawl history": almost 700B rows, persisting every ingested page "even if we filter it out", roughly from April 2026 onward, with pruning now starting.
- "Orion and Andromeda are mutually exclusive indices that have a different value, and they have a different serving stack with different kind of cost and quality attributes".
- "Nebula is our content cache … also a Lance table". It serves contents requests and the rerankers ("out of the 50 candidates … which 10"), and it serves "parsed content directly from S3 or S3 Express without having to duplicate the data".
**Status:** VERIFIED (LEAD D22)
**Evidence class:** E1
**Evidence:** Skeleton ≈17:05–19:09 and ≈23:44. Lance is "the interface between the index system and our databases", and a feature store holds domain and URL scores.
**Retrieved:** 2026-11-29T19:32:18Z
**Implication for the spec:** Model at least four storage roles: (a) a hot retrieval index partitioned by document value; (b) a content store with random access over object storage; (c) an immutable crawl history; (d) features.
**Outline delta:** EXTENDS §3.2 and §3.5.

### F21 — Serving retrieval structures are memory-resident and compressed

**Claim:** The vector DB uses binary 256-d Matryoshka vectors, 100k clusters, inverted indexes for filters and uncompressed reranking. It handles "billions of vectors in under 100ms … using less memory than a gaming PC". BM25 is an "in-memory inverted list" that cost "over 1.8TB per 1 billion indexed documents" before a 50% cut.
**Status:** VERIFIED
**Evidence class:** E1 (2024-12-17; 2025-05-05)
**Evidence:** `blog/building-web-scale-vector-db`; `blog/bm25-optimization`. The `blog/exa-api-2-0` post adds "new lexical compression … All in Rust".
**Retrieved:** 2026-11-29T19:32:51Z; 2026-11-29T19:41:52Z
**Implication for the spec:** Cost the hot set in memory bytes per document per structure. As an E5 estimate, BM25 at the halved figure over 100B documents is about 90 TB of RAM, so tiering the served set is forced by cost.
**Outline delta:** EXTENDS §3.5.

### F22 — Corpus populations by date and unit; search types share one index

**Claim:** The following are distinct populations and must never be turned into ratios of one another. The search types share one index and differ in compute.

| Population | Figure | Date |
|---|---|---|
| Tracked URLs | 500B | 2026-05-20 |
| Tracked URLs | 2T | 2026-10 |
| Served pages | "tens of billions" | 2025-10, 2026-02 |
| Served pages | 100B | 2026-08 to 2026-11-05 |
| Web pages (Monitors post) | "130B+" | 2026-10-29 |
| Historical crawls | about 700B | 2026-11-05 |
| Snapshots | "over 400 billion … spanning 2 decades"; docs show a "rolling 5-month index window" | 2026-09-17 |
| Lance tables | about 35 PB | 2026-11-05 |

The Skeleton speaker adds: "We only want to serve maybe like 100 billion, but we're crawling way more".
**Status:** VERIFIED (LEAD C52, C53, C63, D23)
**Evidence class:** E1, E2
**Evidence:**
- Sources for the figures: `blog/announcing-series-c`, `blog/web-crawlers-explained`, `docs/admin/faqs.md`, `blog/exa-instant`, `blog/monitors-v2`, `blog/exa-snapshot`, `docs/search/snapshot.md`, and Skeleton ≈00:00–02:07 and ≈12:46.
- `blog/exa-3` (2026-10-19): "Lite runs on the same index as Exa Auto". The changelog for 2025-07-29 says Fast uses the "Same Exa index".
- `blog/eu-data-residency` (2026-11-13): "We replicated our main web index into the EU. Petabytes of data".
**Retrieved:** 2026-11-29T19:32:51Z–19:37:23Z
**Implication for the spec:** Keep these populations separate. Latency tiers are compute tiers over one served set, while value tiers are partitions of that set.
**Outline delta:** CORRECTS §3.5's single "Indexed documents" row. CONFIRMS HD-10 (replicated read region).

## Dated architecture map

| Component | Disclosed | Date | Class | Source |
|---|---|---|---|---|
| Vector DB | Binary 256-d, clustered, filterable, in memory; uncompressed rerank | 2024-12-17 | E1 | blog/building-web-scale-vector-db |
| BM25 | In-memory postings, 1.8 TB per 1B docs, then −50% | 2025-05-05 | E1 | blog/bm25-optimization |
| People vertical | 1B+ people, hybrid retrieval, 50M+ updates/week | 2025-12-17 | E1 | blog/people-search-benchmark |
| Company vertical | Fine-tuned retriever, entity matching, typed entities | 2026-01-21/22 | E1/E2 | blog/company-search-benchmarks; changelog |
| exa-d | Typed column DAG, Lance on S3, Ray Data | 2026-01-13 (talk 2026-08) | E1 | blog/exa-d; LanceDB newsletter |
| Canon | Request DAG fanning out across several indexes | 2026-04-17 | E1 | blog/composing-a-search-engine |
| KE – Data Infra | Greenfield claims graph fed by the 100k docs/s crawl and vendors; Spark/lakehouse | publishedAt 2026-06-14 | E3 | Ashby API |
| Publications | Dedicated 350M index plus people index, fused with web | 2026-07-23 | E1 | blog/publications-search |
| Places | 211M; ephemeral per-area listing | 2026-10-05 | E1/E2 | blog/places-search; library/place |
| KE – Query | Graph, vector, FTS, time-series, geo; snapshot promotion; pagination | publishedAt 2026-10-22 | E3 | Ashby API |
| Skeleton | Streaming and backfill engine; Lance and API sinks; p50 ≈3 min | event 2026-11-05 | E1 | lancedb.com/reverie/…skeleton |
| Orion / Andromeda / Nebula / Cosmos | Value-tiered indexes; content cache; crawl history | event 2026-11-05 | E1 | same |
| State store | ScyllaDB (abstract) vs. DynamoDB + Valkey (transcript) | event 2026-11-05 | E1 (conflict) | same |
| EU region | Main web index replicated; regional vector DBs and rerankers | 2026-11-13 | E1 | blog/eu-data-residency |
| Flights | Render-on-request pages from a flight graph; canonical URLs; < 1 min | 2026-11-23 | E1 | blog/flights |
| Library | 30 cross-linked collections as pages "in the same index" | rolling | E2 | exa.ai/library/* |

## What this means for HD-1 and HD-2 (E5, inference)

**Options against the evidence:**

- **A. A fully separate knowledge stack.** *Contradicted* for acquisition, because the KE consumes "the live web crawl" (F2).
- **B. Shared acquisition; separate platform and serving** (HD-1's main alternative). *Consistent* with the separate team, query engine and Spark requirement (F1, F3, F4). *In tension* with "consolidated everything … around Lance" (F4, F15).
- **C. Shared acquisition and a shared versioned corpus; per-view serving** (HD-1's recommendation). *Consistent* with one engine writing many tables, "structured extractions" as derived fields, and verticals delivered as documents (F14, F15, F7). *Not demonstrated* for the KE (F4). *Incomplete*: flights, podcasts and vendor data bypass the crawl (F8, F12), and Connect is federated (F13).
- **D. An evolving hybrid (most consistent).** The crawl and a Skeleton/Lance web-index pipeline are shared. Per-vertical pipelines and stores (people, company matcher, publication OCR, flight graph, places) surface as documents and are fused at query time. A greenfield KE is being built to unify the entity verticals into one claims graph with its own query engine, on an undetermined substrate.

**Why D:**
1. Entity IDs predate the KE postings (F11 vs. F1).
2. The KE's entities match the Library's core collections (F5, F7).
3. The KE consumes the shared crawl (F2).
4. Nothing ties the KE to Orion or Andromeda.

**Falsifiers:**
- A separate KE crawl would favour A.
- The KE reading Skeleton tables, or emitting the Library pages, would favour C.
- Vertical stores that share no observation layer would favour B.

**HD-1 (our design, Q-5).** "One corpus, many derived views" is defensible with three amendments:
1. The shared unit is the *observation*, so vendor deliveries and live feeds enter with their own clocks.
2. Views take three shapes: published indexes, entity-graph revisions, and pages rendered on request from live stores.
3. The knowledge query engine is separate.

Exa's evidence cannot choose between B and C. Requirements can: lineage, removal propagation and build-ladder cost favour C.

**HD-2.** Exa treats versioned tables as truth and runs one engine for streaming appends and backfills. Queues are transport (F15), and the KE role adds incremental computation over change feeds with committed versions (F3). Neither current label fits:
- "Batch-first plus a bounded fresh lane" understates the streaming default.
- "Kappa" wrongly places the truth in the log.

A truer option is "table-centric truth; one streaming-and-backfill engine; several freshness lanes". Adopting it is a B1/B2 decision.

## Open questions

1. **Decisive:** does the KE build on Skeleton's Lance tables or on a separate Spark/lakehouse? The spec should hedge by making the platform boundary an observation-feed contract, so that both B and C stay buildable. **§Q candidate:** amend HD-1 to "shared observations; three view shapes; a separate KE query engine".
2. Do the vertical pipelines or the KE emit the Library pages? Who owns the flight graph and the places store?
3. What criterion partitions Orion from Andromeda? Does every query hit both?
4. Is there a delta or fresh index? What does the API sink feed?
5. The state store (F16) and the exa-d/Skeleton coexistence question (F17) remain unresolved.
6. Several counts need reconciling:
   - people: 1B+ vs. 300M+;
   - companies: 70M+ vs. 30M+;
   - papers: 350M vs. 500M;
   - pages: 100B vs. 130B+;
   - history: 400B snapshots vs. 700B crawl rows.
7. A probe, if Q-12 is approved:
   - Run `/search` with `category: "people"`. Check whether the URLs fall under `exa.ai/library/person/` and whether `entities[].id` stays stable.
   - Re-fetch a flight's canonical URL through `/contents` twice.
8. **§Q candidate:** relabel HD-2 as "table-centric truth, one streaming-and-backfill engine, several freshness lanes".

## Spec requirements emitted

These are constraints on the HD-1 and HD-2 decisions.

1. **REQ-A7-01 (MUST)** The decomposition admits non-crawl observations with their own identities and clocks: vendor deliveries with corrections, live feeds and federated calls. *Acceptance:* the HLD shows vendor and live-feed paths that bypass the web-document table (F2, F8, F12, F13).
2. **REQ-A7-02 (MUST)** Vertical results reach Search/Contents as pre-materialized pages or as render-on-request pages (canonical or ephemeral), each with typed entity payloads. *Acceptance:* each vertical's mode and re-fetch semantics are specified (F7–F9, F11).
3. **REQ-A7-03 (MUST)** The read path retrieves in parallel from at least two physically separate indexes, then runs one fusion and rerank stage. *Acceptance:* the request DAG has a retrieval node per index and a joint rerank (F10).
4. **REQ-A7-04 (SHOULD)** HD-2 supports concurrent streaming appends and column backfills on the same tables. It names at least three freshness clocks: crawl→retrievable, feed→rendered and request-time fetch. *Acceptance:* the HD-2 text names the two modes and the three clocks (F15, F18).
5. **REQ-A7-05 (MUST)** The capacity model separates the served set (memory bytes per document per structure), the content store, the crawl history and the snapshots, with units. *Acceptance:* B2 has these four rows (F20–F22).
6. **REQ-A7-06 (MUST)** The knowledge query engine is a separate serving subsystem with its own publication contract (snapshot promotion, ordered live updates, stable pagination) under either HD-1 option. *Acceptance:* the HLD has a separate KE serving box (F3).
7. **REQ-A7-07 (MUST)** The HD-1 and HD-2 rationales must not assert that Exa shares or separates its data platform, because this is unknown (F4, F6). *Acceptance:* §Q argues from requirements, and every Exa reference carries an E1 or E3 label.
